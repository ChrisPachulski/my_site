// How long a frame of the town takes, against another commit's: both are open in one browser and drawn by turns, so whatever else slows the machine slows both.
// The limit and what to do when a branch is over it: src/world/README.md, "The limit in milliseconds".
//
//   git archive <commit> | tar -x -C time-base --exclude world-models --exclude docs      (mkdir time-base before, rm -rf it after; master, for a landing)
//   git rev-parse <commit> <commit>:src <commit>:public/world > time-base/commit.txt
//   node scripts/time-village.mjs --base time-base [--url $DEV] [--limit 1.0] [--mode day|night] [--stand name] [--rounds 60]
//        [--try name=path/finish.js]...     one page more of this worktree, with that file in place of its namesake in src/world/village/ (not index.js)
//        [--off name=part,part]...          and this worktree again with parts not drawn: a sort of finish (floor, stone, wall, cut, soft), PIXELS, or a mesh's name or a piece of it
//        [--pixels 2]                       on a screen of so many device pixels to one of the page (1), the resolution held there (steady.js; an older commit has none to hold)
//        [--at 1.5]                         and with --pixels 2 this worktree once more held at that ratio: what a visitor has while moving, when frames are short of time
//        [--proof]                          the base against itself, in two pages as the two are: it has to come out under SAME, or the clock tells nothing that day
//        [--turned]                         the second of the two opened first: a page may be slower for having come up before the other
//        [--minutes 9]                      and no longer: what it has by then it says
//        [--list]                           triangles by mesh, where the two differ
//
// It needs a dev server on this worktree and starts the base's own, on a port that is free. Built models are taken as they lie in each one's public/world/village/.
// It stops when the base's files are not those of the commit in its commit.txt, or when a page is sent other files than lie in its folder.
//
// On the deathstar hold my_site-wt/ds-lanes/card.lock while it runs (mkdir; a file in it with your name; rmdir after), so that no two lanes time at once. Never stop another lane's.
//
// To read it. Each page draws blocks of 20 frames, all of them by turns. Other programs on the card can only add time, so of each page's blocks the quickest quarter is taken, and its mean: "ms".
// "wide" is how far apart the blocks of that quarter lie, in hundredths of a frame: over WIDE the page was not left alone long enough and the rounds are drawn again, up to MOST times.
// A line says how each try went. A stand that stays too wide says nothing (exit 2: again, later). Exit 1: a stand is over the limit, or the proof over SAME.
// One load is good to about 0.2 ms, no better: master against itself came out at 0.16 on the piazza, and the page opened first was mostly the slower. So each stand is timed in both
// orders of opening, once with --turned, and the mean of the two is its number.
// One page each: four towns at once did not fit the deathstar beside four films being rendered (1 Jan 2027).
// The clock is that of world-models/town/near/shoot-cost.mjs, which gave the same within a hundredth with four other programs drawing on the card (1 Jan 2027).
import { chromium } from '@playwright/test';
import { spawn } from 'node:child_process';
import { existsSync, readFileSync, symlinkSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { freePort, ofFolder, treeOf } from './village/served.mjs';

const STANDS = {
  'street-mouth': { at: [-1.6, 78], look: [2, 100], y: 2.6 },
  piazza: { at: [0, 40], look: [0, 80], y: 3 },
  dogs: { at: [-0.2, 33.93], look: [-0.9, 34.7], y: 0.1 },
  'look-back': { at: [-5.6, 63.6], look: [-0.6, 26], y: 9.4 },
  'shrine-steps': { at: [14.2, 78.4], look: [16.4, 90], y: 4.6 },
  'rotunda-side': { at: [-28, 4], look: [0, 6], y: 8 },
  stage: { at: [41, 14], look: [52, 14], y: 1.4 },
  'fountain-edge': { at: [-4.9, 54], look: [-1.6, 54.4], y: 1 },
  'w-beds': { at: [-50.4, 59], look: [-53.6, 64], y: 0.5 },
};
const SAME = 0.1;                                                     // ms
const WIDE = 10;                                                      // hundredths of a frame
const MOST = 4;                                                       // times --rounds
const FRAMES = 20;                                                    // a block, after two that are not counted
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'];

const args = process.argv.slice(2);
const all = (name) => args.flatMap((a, i) => (a === '--' + name ? [args[i + 1]] : []));
const flag = (name, or) => all(name)[0] ?? or;
const pairs = (name) => all(name).map((v) => [v.slice(0, v.indexOf('=')), v.slice(v.indexOf('=') + 1)]);
const url = flag('url', 'http://127.0.0.1:5191/');
const base = flag('base');
const limit = Number(flag('limit', 1));
const rounds = Number(flag('rounds', 60));
const pixels = Number(flag('pixels', 1));
const proof = args.includes('--proof');
const began = Date.now();
const end = began + Number(flag('minutes', 9)) * 60000;
const gone = () => ((Date.now() - began) / 60000).toFixed(1) + ' min';
const stands = Object.entries(STANDS).filter(([n]) => !flag('stand') || all('stand').includes(n));
if (!base || !stands.length) throw new Error('usage: node scripts/time-village.mjs --base <folder of the other commit> [--stand ' + Object.keys(STANDS).join('|') + ']');

// In the page, before anything of it runs: its frames can be held, so that only the page whose turn it is draws.
const hold = () => {
  const raf = window.requestAnimationFrame.bind(window);
  const caf = window.cancelAnimationFrame.bind(window);
  const held = new Map();
  let on = false;
  let id = -1;
  window.requestAnimationFrame = (f) => {
    if (!on) return raf(f);
    for (const [k, g] of held) if (g === f) return k;
    id -= 1;
    held.set(id, f);
    return id;
  };
  window.cancelAnimationFrame = (i) => (i < 0 ? held.delete(i) : caf(i));
  window.__hold = (yes) => {
    on = yes;
    const waiting = yes ? [] : [...held.values()];
    if (!yes) held.clear();
    for (const f of waiting) raf(f);
  };
};
const put = ({ at, look, y }) => {
  const { ground } = window.__village;
  const up = ground.height(...look) + y - ground.height(...at) - 1.6;
  const [dx, dz] = [look[0] - at[0], look[1] - at[1]];
  window.__walk.debug().run({ from: { x: at[0], z: at[1], level: 'town', stair: false, pitch: Math.atan2(up, Math.hypot(dx, dz)) }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
};
// A block: some frames one after the other, and the card waited for at the end.
const turn = ({ n, off }) => {
  const { scene, renderer } = window.__world.inspect();
  const gl = renderer.getContext();
  const px = new Uint8Array(4);
  const hid = [];
  if (off) {
    scene.traverse((o) => {
      if (!o.isMesh && !o.isPoints && !o.isLine && !o.isSprite) return;
      const m = [o.material].flat()[0];
      let name = m?.name ?? '';
      for (let p = o; p; p = p.parent) name += '/' + p.name;
      if (!off.some((x) => 'VL_OF_' + x.toUpperCase() in (m?.defines ?? {}) || 'VL_' + x.toUpperCase() in (m?.defines ?? {}) || name.includes(x))) return;
      hid.push([o, o.layers.mask]);
      o.layers.mask = 0;
    });
    if (off.includes('PIXELS')) gl.enable(gl.RASTERIZER_DISCARD);
  }
  const draw = (many) => {
    const { frames } = window.__world.stats();
    const from = performance.now();
    for (let i = 0; i < many; i += 1) window.__world.render();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    const took = performance.now() - from;
    if (window.__world.stats().frames !== frames + many) throw new Error('the page drew ' + (window.__world.stats().frames - frames) + ' frames of ' + many);
    return took / many;
  };
  draw(2);
  const took = draw(n);
  gl.disable(gl.RASTERIZER_DISCARD);
  for (const [o, mask] of hid) o.layers.mask = mask;
  const { calls, triangles } = window.__world.stats();
  return { took, calls, triangles, hid: hid.length };
};
const list = () => {
  window.__world.render();
  const out = {};
  const walk = (o) => {
    if (!o.visible) return;
    const g = o.geometry;
    if ((o.isMesh || o.isPoints) && g && [o.material].flat()[0]?.visible !== false) {
      let n = 0;
      if (o._multiDrawCounts) for (let r = 0; r < o._multiDrawCount; r += 1) n += o._multiDrawCounts[r];
      else n = Math.min(g.drawRange.count, g.index?.count ?? g.attributes.position?.count ?? 0) * (o.isInstancedMesh ? o.count : Number.isFinite(g.instanceCount) ? g.instanceCount : 1);
      const k = o.name || '(' + ([o.material].flat()[0]?.name || 'unnamed') + ')';
      out[k] = (out[k] ?? 0) + Math.round(n / 3);
    }
    o.children.forEach(walk);
  };
  walk(window.__world.inspect().scene);
  return out;
};

async function open(browser, { name, at, file, folder, ratio = pixels }, mode) {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: pixels });
  page.setDefaultTimeout(600000);                                      // a loaded machine takes minutes to bring four towns up, and it is the frames after that which are timed
  await page.addInitScript(hold);
  await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
  if (file) await page.route((u) => u.pathname === '/src/world/village/' + path.basename(file), (r) => r.fulfill({ body: readFileSync(file, 'utf8'), contentType: 'text/javascript' }));
  page.on('pageerror', (e) => console.log(name + ': ' + e.message.slice(0, 400)));
  page.on('console', (m) => { if (/^world:/.test(m.text())) console.log(name + ': ' + m.text().slice(0, 400)); });
  await page.goto(at, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]', { timeout: 600000 });
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 600000 });
  await page.evaluate(() => window.__village.settled());
  await page.evaluate((r) => window.__world.hold?.(r), ratio);
  if (!file) await ofFolder(page, folder);
  await page.waitForTimeout(1500);
  await page.evaluate(() => window.__hold(true));
  return page;
}
// The quickest quarter of a page's blocks: their mean, and how far apart they lie.
const level = (blocks) => { const q = [...blocks].sort((a, b) => a - b).slice(0, Math.max(2, blocks.length >> 2)); const ms = q.reduce((a, b) => a + b, 0) / q.length; return { ms, wide: (100 * (q.at(-1) - q[0])) / ms }; };

const said = existsSync(path.join(base, 'commit.txt')) ? readFileSync(path.join(base, 'commit.txt'), 'utf8').trim().split(/\s+/) : [];
const trees = (dir) => ['src', 'public/world'].map((d) => treeOf(path.join(dir, d)));
const [lies, own] = [trees(base), trees('.')];
if (said.length !== 3) throw new Error('no commit in ' + path.join(base, 'commit.txt') + ': git rev-parse <commit> <commit>:src <commit>:public/world > ' + path.join(base, 'commit.txt'));
if (lies.join() !== said.slice(1).join()) throw new Error(base + ' is not ' + said[0].slice(0, 8) + ': its src is ' + lies[0].slice(0, 8) + ' for ' + said[1].slice(0, 8) + ', its models ' + lies[1].slice(0, 8) + ' for ' + said[2].slice(0, 8));
console.log('base ' + said[0].slice(0, 8) + '; here src ' + own[0].slice(0, 8) + ', models ' + own[1].slice(0, 8) + ' (git rev-parse --short=8 <commit>:src <commit>:public/world)');
if (!existsSync(path.join(base, 'node_modules'))) symlinkSync(path.resolve('node_modules'), path.join(base, 'node_modules'));
const port = await freePort();
const server = spawn('npx', ['vite', '--port', String(port), '--strictPort'], { cwd: base, stdio: 'ignore', detached: true });
server.on('exit', (code) => { if (code !== null) { console.log('the base\'s dev server ended by itself (' + code + '), port ' + port); process.exit(3); } });
const there = 'http://localhost:' + port + '/';
for (let i = 0; i < 80 && !(await fetch(there).then((r) => r.ok, () => false)); i += 1) await new Promise((go) => setTimeout(go, 500));
const browser = await chromium.launch({ headless: true, args: GPU, executablePath: process.env.CHROMIUM_PATH || undefined });
let over = 0;
let noisy = 0;
// A page that is still coming up when the time is over does not keep the card.
const late = setTimeout(async () => { console.log('the time is over, ' + gone() + ': stopped'); await browser.close().catch(() => {}); server.removeAllListeners('exit'); if (server.exitCode === null) process.kill(-server.pid); process.exit(2); }, end + 45000 - Date.now());
try {
  for (const mode of flag('mode') ? [flag('mode')] : ['day', 'night']) {
    const views = [{ name: 'base', at: there, folder: base }, proof ? { name: 'base again', at: there, folder: base } : { name: 'here', at: url, folder: '.' }, ...pairs('try').map(([name, file]) => ({ name, at: url, file })), ...all('at').map((r) => ({ name: 'held at ' + r, at: url, folder: '.', ratio: Number(r) }))];
    for (const v of args.includes('--turned') ? [...views].reverse() : views) { v.page = await open(browser, v, mode); console.log(mode + ', ' + v.name + ' is up, ' + gone()); }
    const runs = [...views, ...pairs('off').map(([name, parts]) => ({ name: 'less ' + name, page: views[1].page, off: parts.split(',') }))];
    for (const [stand, s] of stands) {
      for (const { page } of views) {
        await page.evaluate(() => window.__hold(false));
        await page.evaluate(put, s);
        await page.waitForTimeout(900);
        await page.evaluate(() => window.__hold(true));
      }
      const [a, here] = runs;
      let best = null;
      for (let tries = 1; tries <= MOST && !(best?.wide <= WIDE) && Date.now() < end; tries += 1) {
        for (const r of runs) r.blocks = [];
        for (let k = 0; k < rounds && Date.now() < end; k += 1) for (let i = 0; i < runs.length; i += 1) {
          const r = runs[(i + k) % runs.length];
          r.last = await r.page.evaluate(turn, { n: FRAMES, off: r.off });
          r.blocks.push(r.last.took);
        }
        const now = new Map(runs.map((r) => [r, level(r.blocks)]));
        const ms = (r) => now.get(r).ms;
        const it = { now, drawn: a.blocks.length, wide: Math.max(now.get(a).wide, now.get(here).wide), from: ms(a), more: ms(here) - ms(a) };
        console.log('  ' + mode + ' ' + stand + ', try ' + tries + ': ' + runs.map((r) => r.name + ' ' + ms(r).toFixed(2) + ' ms, ' + now.get(r).wide.toFixed(1) + ' % wide').join('; ') + '; ' + it.more.toFixed(2) + ' more; ' + it.drawn + ' rounds, ' + gone());
        if (it.drawn >= rounds / 2 && !(best?.wide <= it.wide)) best = it;
      }
      if (!best) { noisy += 1; console.log(mode + ' ' + stand + ': the time is over, NOTHING said'); continue; }
      const { now, wide, drawn, from, more } = best;
      const bad = wide > WIDE;
      const most = proof ? Math.abs(more) >= SAME : more > limit;
      noisy += bad ? 1 : 0;
      over += most && !bad ? 1 : 0;
      console.log(mode + ' ' + stand + ': ' + more.toFixed(2) + ' ms over the base' + (proof ? ', which it is itself' : '') + ', ' + wide.toFixed(1) + ' % wide, ' + drawn + ' rounds' + (bad ? '  NOISY, says nothing' : most ? '  OVER THE LIMIT of ' + (proof ? SAME : limit) : '  ok'));
      for (const r of runs) console.log('    ' + r.name.padEnd(18) + now.get(r).ms.toFixed(2).padStart(6) + ' ms  wide ' + now.get(r).wide.toFixed(1).padStart(5) + ' %  over ' + (now.get(r).ms - from).toFixed(2).padStart(6) + String(r.last.calls).padStart(5) + ' draws' + String(r.last.triangles).padStart(9) + ' triangles' + (r.last.hid ? '  ' + r.last.hid + ' not drawn' : ''));
      if (args.includes('--list')) {
        const [p, q] = [await a.page.evaluate(list), await here.page.evaluate(list)];
        for (const k of [...new Set([...Object.keys(p), ...Object.keys(q)])].sort((x, y) => Math.abs((q[y] ?? 0) - (p[y] ?? 0)) - Math.abs((q[x] ?? 0) - (p[x] ?? 0)))) if (Math.abs((q[k] ?? 0) - (p[k] ?? 0)) > 500) console.log('      ' + k.padEnd(40) + String(p[k] ?? 0).padStart(9) + ' -> ' + (q[k] ?? 0));
      }
    }
    for (const { page } of views) await page.close();
  }
} finally {
  clearTimeout(late);
  await browser.close();
  server.removeAllListeners('exit');
  if (server.exitCode === null) process.kill(-server.pid);
}
console.log(noisy ? noisy + ' stands were noisy: run it again' : over ? over + ' stands over the limit' : 'every stand within ' + limit + ' ms');
process.exit(noisy ? 2 : over ? 1 : 0);
