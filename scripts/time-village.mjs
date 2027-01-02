// How long a frame of the town takes, against another commit's: each by itself in a browser of its own, five times, in the order base, here, here, base, here, base, base, here, base, here.
// The limit and what to do when a branch is over it: src/world/README.md, "The limit in milliseconds".
//
//   git archive <commit> | tar -x -C time-base --exclude world-models --exclude docs      (mkdir time-base before, rm -rf it after; master, for a landing)
//   git rev-parse <commit> <commit>:src <commit>:public/world > time-base/commit.txt
//   node scripts/time-village.mjs --base time-base [--url $DEV] [--limit 1.0] [--mode day|night] [--stand name|all] [--rounds 60]
//        [--try name=path/finish.js]...     one page more of this worktree, with that file in place of its namesake in src/world/village/ (not index.js)
//        [--off name=part,part]...          and this worktree again with parts not drawn: a sort of finish (floor, stone, wall, cut, soft), PIXELS, or a mesh's name or a piece of it
//        [--pixels 2]                       on a screen of so many device pixels to one of the page (1), the resolution held there (steady.js; an older commit has none to hold)
//        [--at 1.5]                         and with --pixels 2 this worktree once more held at that ratio: what a visitor has while moving, when frames are short of time
//        [--reads]                          instead: this worktree alone, its exact noise (finish.js vlExact(): the water, the fountain's drips) and the table's by turns in one page
//        [--pages 5]                        of each side; three is the least that says anything
//        [--minutes 45]                     and no longer: what it has by then it says. Half of them are the day's, and the night has the rest, whatever the day leaves over too
//        [--list]                           triangles by mesh, where the two differ
//
// It needs a dev server on this worktree and starts the base's own, on a port that is free. Built models are taken as they lie in each one's public/world/village/.
// It stops when the base's files are not those of the commit in its commit.txt, or when a page is sent other files than lie in its folder.
//
// On the deathstar hold my_site-wt/ds-lanes/card.lock while it runs (mkdir; a file in it with your name; rmdir after), so that no two lanes time at once. Never stop another lane's.
//
// To read it. At each stand a page draws --rounds blocks of 20 frames. Other programs on the card can only add time, so the quickest quarter of the blocks is taken, and its mean: "ms".
// "wide" is how far apart the blocks of that quarter lie, in hundredths of a frame: over WIDE the page was not left alone long enough, and is opened and timed again, once.
// A side has a number a page at a stand; the middle one of here against the middle one of base is the stand's, and what the clock can tell is how far the middle half of a side's pages lies
// apart (village/verdict.mjs). "over" is said only where the difference is larger than that, "ok" only where that is within the limit, and else nothing: another program that draws all the
// while makes every block of a page longer alike, which is narrow and still wrong (36 ms at 7 % wide for 12). The load of the machine is read before each page; if it doubles or halves while
// the run lasts and is over 12 then, the run is refused and ends there. Exit 1: a stand is over the limit; 2: nothing said of one, or refused: again, later.
// Never two towns at once: with both open the order of opening told more than the code did, 0.0 ms one way and 2.1 the other, on a card that had other work (1 Jan 2027).
import { chromium } from '@playwright/test';
import { spawn } from 'node:child_process';
import { existsSync, readFileSync, symlinkSync } from 'node:fs';
import { loadavg } from 'node:os';
import path from 'node:path';
import process from 'node:process';
import { freePort, ofFolder, treeOf } from './village/served.mjs';
import { changed, side, verdict } from './village/verdict.mjs';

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
const USUAL = ['street-mouth', 'piazza', 'look-back', 'rotunda-side'];      // where nothing is said: with all nine the day once took fifty minutes, and the night was never reached (1 Jan 2027)
const WIDE = 10;                                                      // hundredths of a frame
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
const pages = Number(flag('pages', 5));                                // of each side
const began = Date.now();
const finish = began + Number(flag('minutes', 45)) * 60000;
let end = finish;                                                     // of the mode that is being timed
const gone = () => ((Date.now() - began) / 60000).toFixed(1) + ' min';
const stands = Object.entries(STANDS).filter(([n]) => all('stand').includes('all') || (flag('stand') ? all('stand') : USUAL).includes(n));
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
const turn = ({ n, off, plain }) => {
  const { scene, renderer } = window.__world.inspect();
  const gl = renderer.getContext();
  const px = new Uint8Array(4);
  // three knows nothing of this one, so it stays as it is set here
  if (plain !== undefined) {
    const was = gl.getParameter(gl.CURRENT_PROGRAM);
    let set = 0;
    for (const { program } of renderer.info.programs) { const at = gl.getUniformLocation(program, 'vlPlain'); if (at) { gl.useProgram(program); gl.uniform1f(at, plain ? 1 : 0); set += gl.getUniform(program, at) === (plain ? 1 : 0) ? 1 : 0; } }
    if (!set) throw new Error('no program has the switch for the exact reads');
    gl.useProgram(was);
  }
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

async function open(browser, { name, at, file, body, folder, ratio = pixels }, mode) {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: pixels });
  page.setDefaultTimeout(600000);                                      // a loaded machine takes minutes to bring four towns up, and it is the frames after that which are timed
  await page.addInitScript(hold);
  await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
  if (file) await page.route((u) => u.pathname === '/src/world/village/' + path.basename(file), (r) => r.fulfill({ body: readFileSync(file, 'utf8'), contentType: 'text/javascript' }));
  if (body) await page.route((u) => u.pathname === '/src/world/village/finish.js', (r) => r.fulfill({ body, contentType: 'text/javascript' }));
  page.on('pageerror', (e) => console.log(name + ': ' + e.message.slice(0, 400)));
  page.on('console', (m) => { if (/^world:/.test(m.text())) console.log(name + ': ' + m.text().slice(0, 400)); });
  await page.goto(at, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]', { timeout: 600000 });
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 600000 });
  await page.evaluate(() => window.__village.settled());
  await page.evaluate((r) => window.__world.hold?.(r), ratio);
  if (!file && !body) await ofFolder(page, folder);
  await page.waitForTimeout(1500);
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
let browser = null;
const stop = () => { server.removeAllListeners('exit'); if (server.exitCode === null) process.kill(-server.pid); };
const late = setTimeout(async () => { console.log('the time is over, ' + gone() + ': stopped'); await browser?.close().catch(() => {}); stop(); process.exit(2); }, finish + 60000 - Date.now());
const held = () => { const { memory, programs } = window.__world.inspect().renderer.info; return { ...memory, programs: programs.length, heap: Math.round((performance.memory?.usedJSHeapSize ?? 0) / 1048576) }; };
// One view in a browser of its own, at each of these stands: of every run in it (the whole, less a part, other reads), by turns, the quickest quarter.
async function timed(view, mode, where, runs) {
  browser = await chromium.launch({ headless: true, args: GPU, executablePath: process.env.CHROMIUM_PATH || undefined });
  const got = {};
  try {
    const page = await open(browser, view, mode);
    for (const [stand, s] of where) {
      if (Date.now() > end) break;
      await page.evaluate(() => window.__hold(false));
      await page.evaluate(put, s);
      await page.waitForTimeout(900);
      await page.evaluate(() => window.__hold(true));
      const blocks = runs.map(() => []);
      let last = [];
      for (let k = 0; k < rounds; k += 1) for (let j = 0; j < runs.length; j += 1) { const r = (j + k) % runs.length; last[r] = await page.evaluate(turn, { n: FRAMES, off: runs[r].off, plain: runs[r].plain }); blocks[r].push(last[r].took); }
      got[stand] = runs.map((r, j) => ({ name: r.name, ...level(blocks[j]), calls: last[j].calls, triangles: last[j].triangles, hid: last[j].hid }));
      console.log('  ' + mode + ' ' + stand + ', ' + view.name + ': ' + got[stand].map((r) => (r.name ? r.name + ' ' : '') + r.ms.toFixed(2) + ' ms, ' + r.wide.toFixed(1) + ' % wide').join('; ') + ', ' + got[stand][0].calls + ' draws ' + got[stand][0].triangles + ' triangles, ' + gone());
    }
    if (args.includes('--list')) view.list = await page.evaluate(list);
    const m = await page.evaluate(held);
    console.log('  ' + view.name + ' holds ' + m.geometries + ' geometries, ' + m.textures + ' textures, ' + m.programs + ' programs, ' + m.heap + ' MB of script');
  } finally { await browser.close(); browser = null; }
  return got;
}
const wideOf = (rs) => Math.max(...rs.map((r) => r.wide));
// and again, once, where it was too wide; the narrower counts
async function sure(view, mode, runs) {
  const got = await timed(view, mode, stands, runs);
  const again = stands.filter(([n]) => got[n] && wideOf(got[n]) > WIDE);
  if (again.length && Date.now() < end) for (const [n, rs] of Object.entries(await timed(view, mode, again, runs))) if (wideOf(rs) < wideOf(got[n])) got[n] = rs;
  return got;
}
let over = 0;
let noisy = 0;
const two = (v) => v.toFixed(2);
try {
  const modes = flag('mode') ? [flag('mode')] : ['day', 'night'];
  for (const [i, mode] of modes.entries()) {
    end = began + ((finish - began) * (i + 1)) / modes.length;
    const views = [{ name: 'base', at: there, folder: base }, { name: 'here', at: url, folder: '.' }, ...pairs('try').map(([name, file]) => ({ name, at: url, file })), ...all('at').map((r) => ({ name: 'held at ' + r, at: url, folder: '.', ratio: Number(r) }))];
    if (args.includes('--reads')) {
      const was = readFileSync('src/world/village/finish.js', 'utf8');
      const head = 'float vlExact(vec2 p) {\n';
      if (was.split(head).length !== 2) throw new Error('finish.js has no vlExact() as this knows it');
      const view = { name: 'here', at: url, body: was.replace(head, () => 'uniform float vlPlain;\n' + head + '  if (vlPlain > 0.5) return vlN2(p);\n') };
      const got = await sure(view, mode, [{ name: 'exact', plain: false }, { name: 'the table', plain: true }, { name: 'exact again', plain: false }]);
      for (const [stand] of stands) {
        if (!got[stand]) { noisy += 1; console.log(mode + ' ' + stand + ': the time is over, NOTHING said'); continue; }
        const [e, p, g] = got[stand];
        if (wideOf(got[stand]) > WIDE) noisy += 1;
        console.log(mode + ' ' + stand + ': the exact reads take ' + two((e.ms + g.ms) / 2 - p.ms) + ' ms; the same twice differs by ' + two(Math.abs(e.ms - g.ms)) + (wideOf(got[stand]) > WIDE ? '  TOO WIDE, says nothing' : ''));
      }
      continue;
    }
    for (const v of views) v.got = [];
    const back = [...views].reverse();
    const loads = [];
    let moved = null;
    for (let k = 0; k < pages && !moved; k += 1) for (const v of k % 4 === 1 || k % 4 === 2 ? back : views) {
      if (Date.now() >= end || moved) break;
      loads.push(loadavg()[0]);
      moved = changed(loads);
      if (moved) { console.log('REFUSED: the load of this machine went from ' + moved.low.toFixed(0) + ' to ' + moved.high.toFixed(0) + ' during the run, ' + gone() + ': what is timed now is another machine. Before each page: ' + loads.map((l) => l.toFixed(0)).join(' ')); break; }
      v.got.push(await sure(v, mode, [{ name: '' }, ...(v.name === 'here' ? pairs('off').map(([name, parts]) => ({ name: 'less ' + name, off: parts.split(',') })) : [])]));
    }
    console.log('load before each page: ' + loads.map((l) => l.toFixed(0)).join(' '));
    for (const [stand] of stands) {
      for (const v of views) v.ms = v.got.flatMap((g) => (g[stand] && g[stand][0].wide <= WIDE ? [g[stand][0].ms] : []));      // a page that was not left alone long enough, twice, is none
      const [a, here] = views;
      const all_ = [...a.ms, ...here.ms].length ? views.map((v) => '    ' + v.name.padEnd(18) + side(v.ms.length ? v.ms : [NaN]).ms.map(two).join('  ')).join('\n') : '';
      const { more, clock, word, why } = a.ms.length && here.ms.length ? verdict(a.ms, here.ms, limit, pages) : { word: 'nothing', why: 'a side has no page' };
      if (moved || word === 'nothing') noisy += 1; else if (word === 'over') over += 1;
      console.log(mode + ' ' + stand + ': ' + (more === undefined ? '' : two(more) + ' ms over the base, and this clock can tell ' + two(clock) + '  ') + (moved ? 'the machine changed, NOTHING said' : word === 'over' ? 'OVER THE LIMIT of ' + limit : word === 'ok' ? 'ok' : 'NOTHING said: ' + why));
      if (all_) console.log(all_);
    }
    if (moved) break;
    if (args.includes('--list')) { const [p, q] = [views[0].list, views[1].list]; for (const k of [...new Set([...Object.keys(p), ...Object.keys(q)])].sort((x, y) => Math.abs((q[y] ?? 0) - (p[y] ?? 0)) - Math.abs((q[x] ?? 0) - (p[x] ?? 0)))) if (Math.abs((q[k] ?? 0) - (p[k] ?? 0)) > 500) console.log('      ' + k.padEnd(40) + String(p[k] ?? 0).padStart(9) + ' -> ' + (q[k] ?? 0)); }
  }
} finally {
  clearTimeout(late);
  stop();
}
console.log(noisy ? noisy + ' stands say nothing: run it again' : over ? over + ' stands over the limit' : args.includes('--reads') ? 'done' : 'every stand within ' + limit + ' ms');
process.exit(noisy ? 2 : over ? 1 : 0);
