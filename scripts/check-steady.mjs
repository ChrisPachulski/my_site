// What the resolution that follows the frames (src/world/steady.js) is worth and what it costs, on a dev server, for a screen of two device pixels.
//
//   node scripts/check-steady.mjs --url $DEV [--mode day|night] [--size 1440x900] [--ratios 2,1.5] [--shots dir] [--only steps|change|walk|turns|strip] [--stand name]
//
// steps: a frame's milliseconds at each ratio at three stands (drawn and waited for until the card is done), and what a change between them adds; with --shots a picture of each.
// change: what a change does to the frames that follow it, on the screen.
// turns: at 1.5, the register switched there and back, the window made smaller, the card's context lost: a picture of each with --shots.
// strip: twelve frames drawn one after another at a slow walk over the piazza, six round a change down and six round the change up at the stand (needs --shots).
// walk: the same path by keys with the picture held whole (engine.hold) and with it following the frames, by turns: the time between frames while the visitor moves,
// the ratios drawn with and how often they changed, whether the picture is whole again at rest; and the engine's own clock beside one that waits for the card.
// Exit 1: it is not whole at rest, or changed more than once a second.
import { chromium } from '@playwright/test';
import { Buffer } from 'node:buffer';
import { mkdirSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const url = flag('url', 'http://127.0.0.1:5191/');
const [width, height] = flag('size', '1440x900').split('x').map(Number);
const shots = flag('shots');
const RATIOS = flag('ratios', '2,1.5').split(',').map(Number);
const STANDS = {
  piazza: { at: [0, 40], look: [0, 80], y: 3 },
  'street-mouth': { at: [-1.6, 78], look: [2, 100], y: 2.6 },
  'look-back': { at: [-5.6, 63.6], look: [-0.6, 26], y: 9.4 },
};
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'];
const mid = (a, k = 0.5) => (a.length ? [...a].sort((p, q) => p - q)[Math.min(a.length - 1, Math.floor(a.length * k))] : NaN);

const put = ({ at, look, y }) => {
  const { ground } = window.__village;
  const up = ground.height(...look) + y - ground.height(...at) - 1.6;
  const [dx, dz] = [look[0] - at[0], look[1] - at[1]];
  window.__walk.debug().run({ from: { x: at[0], z: at[1], level: 'town', stair: false, pitch: Math.atan2(up, Math.hypot(dx, dz)) }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
};
// The page's hands off the canvas (yes), or back on it: each frame is then drawn when this script says.
const alone = async (yes) => {
  window.__raf ??= window.requestAnimationFrame.bind(window);
  if (yes) {
    window.requestAnimationFrame = (f) => { window.__left = f; return 1; };
    return;
  }
  window.requestAnimationFrame = window.__raf;
  window.__world.hold(null);
  if (window.__left) window.__raf(window.__left);
  window.__left = null;
};
// Frame after frame, and every fortieth another size: the time to the next turn of the page for the four frames from the change on, beside the rest.
const change = async ({ ratios, times }) => {
  const next = () => new Promise((go) => window.__raf(go));
  const out = { plain: [], after: [[], [], [], []], set: [] };
  window.__world.hold(ratios[0]);
  for (let i = 0; i < 40; i += 1) { await next(); window.__world.render(); }
  for (let k = 1; k <= times; k += 1) for (let i = 0; i < 40; i += 1) {
    const t = performance.now();
    if (!i) { window.__world.hold(ratios[k % ratios.length]); out.set.push(performance.now() - t); }
    window.__world.render();
    await next();
    (out.after[i] ?? out.plain).push(performance.now() - t);
  }
  return out;
};
// Frames at each ratio in turn, each waited for; and the first frame after a change of the canvas.
const steps = ({ ratios, rounds }) => {
  const gl = window.__world.inspect().renderer.getContext();
  const px = new Uint8Array(4);
  const frame = () => {
    const t = performance.now();
    window.__world.render();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    return performance.now() - t;
  };
  const out = ratios.map((ratio) => ({ ratio, took: [], first: [], set: [] }));
  for (let k = 0; k < rounds; k += 1) for (const o of out) {
    const t = performance.now();
    window.__world.hold(o.ratio);
    o.set.push(performance.now() - t);
    o.first.push(performance.now() - t - o.set.at(-1) + frame());
    frame();
    for (let i = 0; i < 4; i += 1) o.took.push(frame());
  }
  return out;
};

// Turns, strides and steps aside with short stands between, as a visitor goes.
const PATH = [[['KeyE'], 1300], [['KeyW'], 1800], [[], 600], [['KeyW', 'KeyE'], 1300], [['KeyD'], 800], [[], 200], [['KeyA'], 800], [['KeyQ'], 1300], [[], 900], [['KeyS'], 1500], [['KeyW'], 900]];
// Each drawn frame: when, at which ratio, and whether the view had moved.
const watch = () => {
  const { camera } = window.__world.inspect();
  let was = '';
  window.__frames = [];
  window.__watched = window.__world.on('frame', () => {
    const is = [...camera.position.toArray(), ...camera.quaternion.toArray()].join();
    window.__frames.push({ t: performance.now(), ratio: window.__world.ratio(), moved: is !== was });
    was = is;
  });
};
// A visitor at 1.4 m/s until the picture goes down, on for half a second, then at a stand until it is whole again. What was drawn is kept from the frame itself:
// the three before each change and the three from it on, a piece of the middle at its full size.
const strip = ({ w, h }) => new Promise((go) => {
  const world = window.__world;
  const { camera } = world.inspect();
  const view = { pos: camera.position.clone(), quat: camera.quaternion.clone(), fov: camera.fov };
  const way = view.pos.clone().set(0, 0, -1).applyQuaternion(view.quat).setY(0).normalize();
  const last = [];
  const kept = [];
  let [was, after, last_, stop, from] = [world.ratio(), 0, 0, Infinity, performance.now()];
  const offWalk = world.drive((now) => {
    const s = last_ ? Math.min(0.1, (now - last_) / 1000) : 0;
    last_ = now;
    if (now > stop) return false;
    view.pos.addScaledVector(way, 1.4 * s);
    world.setView(view);
    return true;
  });
  const offFrame = world.on('frame', () => {
    const is = world.ratio();
    const c = document.createElement('canvas');
    [c.width, c.height] = [w, h];
    c.getContext('2d').drawImage(world.canvas, (world.canvas.width - w) / 2, (world.canvas.height - h) / 2, w, h, 0, 0, w, h);
    const one = { c, ratio: is, t: performance.now() };
    if (is !== was) {
      kept.push(...last.slice(-3));
      after = 3;
      if (is < was) stop = performance.now() + 500;
    }
    was = is;
    if (after) { kept.push(one); after -= 1; }
    last.push(one);
    if (last.length > 3) last.shift();
    if ((kept.length >= 12 && !after) || performance.now() - from > 20000) {
      offFrame();
      offWalk();
      go(kept.map((k) => ({ ratio: k.ratio, t: k.t, png: k.c.toDataURL('image/png').split(',')[1] })));
    }
  });
  world.wake();
});
const clocks = async () => {
  const { clock } = await import('/src/world/steady.js');
  const { renderer } = window.__world.inspect();
  const gl = renderer.getContext();
  const c = clock(gl);
  const out = { fence: [], wait: [] };
  for (let i = 0; i < 60; i += 1) await new Promise((go) => window.__raf(() => { c.begin(); window.__world.render(); c.end((t, ms) => out.fence.push(ms)); go(); }));
  await new Promise((go) => setTimeout(go, 300));
  const px = new Uint8Array(4);
  for (let i = 0; i < 40; i += 1) { const t = performance.now(); window.__world.render(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); out.wait.push(performance.now() - t); }
  return out;
};

const browser = await chromium.launch({ headless: true, args: GPU, executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  for (const mode of flag('mode') ? [flag('mode')] : ['day', 'night']) {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 2 });
    page.on('pageerror', (e) => console.log('page: ' + e.message.slice(0, 300)));
    page.on('console', (m) => { if (/^world:/.test(m.text())) console.log(m.text().slice(0, 300)); });
    await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('html[data-world="live"]', { timeout: 120000 });
    await page.locator('.walk-enter').click();
    await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 120000 });
    await page.evaluate(() => window.__village.settled());
    await page.waitForTimeout(1500);
    await page.evaluate((r) => window.__world.hold(r), RATIOS.at(-1));     // what lays the smaller picture over the canvas is there first
    await page.waitForFunction((r) => window.__world.ratio() === r, RATIOS.at(-1), { timeout: 30000 });
    await page.evaluate(() => window.__world.hold(2));
    const card = await page.evaluate(() => { const gl = window.__world.inspect().renderer.getContext(); const d = gl.getExtension('WEBGL_debug_renderer_info'); return { card: d && gl.getParameter(d.UNMASKED_RENDERER_WEBGL), timer: !!gl.getExtension('EXT_disjoint_timer_query_webgl2'), px: [gl.drawingBufferWidth, gl.drawingBufferHeight] }; });
    console.log(mode, JSON.stringify(card));
    if (!flag('only') || flag('only') === 'steps') for (const [stand, s] of Object.entries(STANDS).filter(([n]) => !flag('stand') || n === flag('stand'))) {
      await page.evaluate(put, s);
      await page.waitForTimeout(900);
      await page.evaluate(alone, true);
      const got = await page.evaluate(steps, { ratios: RATIOS, rounds: 12 });
      for (const o of got) console.log([mode, stand, o.ratio, 'middle ' + mid(o.took).toFixed(1), 'one in twenty ' + mid(o.took, 0.95).toFixed(1), 'the change ' + mid(o.set).toFixed(1), 'its first frame ' + mid(o.first).toFixed(1) + ' (worst ' + Math.max(...o.first).toFixed(1) + ', the ' + (o.first.indexOf(Math.max(...o.first)) + 1) + 'th)'].join('  '));
      if (shots) {
        mkdirSync(shots, { recursive: true });
        for (const ratio of RATIOS) {
          await page.evaluate((r) => { window.__world.hold(r); window.__world.render(); }, ratio);
          await page.waitForTimeout(400);
          await page.screenshot({ path: path.join(shots, [mode, stand, String(ratio)].join('-') + '.png') });
        }
      }
      await page.evaluate(alone, false);
    }
    if (!flag('only') || flag('only') === 'change') {
      await page.evaluate(put, STANDS.piazza);
      await page.waitForTimeout(900);
      await page.evaluate(alone, true);
      {
        const got = await page.evaluate(change, { ratios: [RATIOS[0], RATIOS.at(-1)], times: 20 });
        console.log(mode + ' a change: itself ' + mid(got.set).toFixed(1) + ', the frames from it on ' + got.after.map((a) => mid(a).toFixed(1) + ' (' + Math.max(...a).toFixed(0) + ')').join(', ') + ', the others ' + mid(got.plain).toFixed(1) + ' (' + Math.max(...got.plain).toFixed(0) + ')');
      }
      await page.evaluate(alone, false);
    }
    if (!flag('only') || flag('only') === 'turns') {
      const low = RATIOS.at(-1);
      const shoot = async (name) => { if (shots) { mkdirSync(shots, { recursive: true }); await page.screenshot({ path: path.join(shots, 'turns-' + mode + '-' + name + '.png') }); } };
      const good = async (name, want) => {
        const is = await page.evaluate(() => ({ ratio: window.__world.ratio(), mode: window.__world.stats().mode, live: document.documentElement.getAttribute('data-world') }));
        const ok = is.live === 'live' && Object.entries(want).every(([k, v]) => is[k] === v);
        console.log((ok ? '  ok      ' : '  FAILED  ') + mode + ' ' + name + ' ' + JSON.stringify(is));
        if (!ok) process.exitCode = 1;
        await shoot(name.replaceAll(' ', '-'));
      };
      await page.evaluate(put, STANDS['look-back']);
      await page.evaluate((r) => window.__world.hold(r), low);
      await page.waitForTimeout(800);
      const other = mode === 'day' ? 'night' : 'day';
      for (const to of [other, mode]) {
        await page.evaluate((m) => window.__world.setMode(m), to);
        await page.waitForFunction((m) => window.__world.stats().mode === m, to, { timeout: 90000 });
        await page.waitForTimeout(2500);
        await good('switched to ' + to, { ratio: low, mode: to });
      }
      await page.setViewportSize({ width: 1200, height: 760 });
      await page.waitForTimeout(800);
      await good('made smaller', { ratio: low });
      await page.setViewportSize({ width, height });
      await page.evaluate(() => { const x = window.__world.inspect().renderer.getContext().getExtension('WEBGL_lose_context'); x.loseContext(); setTimeout(() => x.restoreContext(), 300); });
      await page.waitForFunction(() => window.__village?.probe().built && window.__world.inspect().scene, null, { timeout: 90000 });
      await page.evaluate(() => window.__village.settled());
      await page.waitForTimeout(1500);
      await good('after a lost context', { ratio: low });
      await page.evaluate(() => window.__world.hold(null));
      await page.waitForTimeout(500);
      await good('let go', { ratio: 2 });
    }
    if (flag('only') === 'strip' && shots) {
      await page.evaluate(() => window.__world.hold(null));
      await page.evaluate(put, STANDS.piazza);
      await page.waitForTimeout(2500);
      const got = await page.evaluate(strip, { w: 960, h: 800 });
      mkdirSync(shots, { recursive: true });
      got.forEach((f, i) => writeFileSync(path.join(shots, 'strip-' + mode + '-' + String(i + 1).padStart(2, '0') + '-' + f.ratio + '.png'), Buffer.from(f.png, 'base64')));
      console.log(mode + ' strip: ' + got.map((f, i) => f.ratio + (i ? ' (+' + (f.t - got[i - 1].t).toFixed(0) + ' ms)' : '')).join(', '));
      if (got.length !== 12) process.exitCode = 1;
    }
    if (!flag('only') || flag('only') === 'walk') {
      await page.evaluate(put, STANDS.piazza);
      await page.waitForTimeout(900);
      await page.evaluate(alone, true);
      const told = await page.evaluate(clocks);
      await page.evaluate(alone, false);
      console.log(mode + ' the clock: the fence says ' + mid(told.fence).toFixed(1) + ', waiting for the card ' + mid(told.wait).toFixed(1));
      const all = { whole: [], follows: [] };
      for (let k = 0; k < 3; k += 1) for (const name of ['whole', 'follows']) {
        await page.evaluate((r) => window.__world.hold(r), name === 'whole' ? 2 : null);
        await page.evaluate(put, STANDS.piazza);
        await page.waitForTimeout(1200);
        await page.evaluate(watch);
        for (const [codes, ms] of PATH) {
          for (const code of codes) await page.keyboard.down(code);
          await page.waitForTimeout(ms);
          for (const code of codes) await page.keyboard.up(code);
        }
        const whole = await page.evaluate(async () => { const t = performance.now(); while (window.__world.ratio() !== 2 && performance.now() - t < 5000) await new Promise((go) => setTimeout(go, 10)); return performance.now() - t; });
        await page.waitForTimeout(500);
        const frames = await page.evaluate(() => { window.__watched(); return { list: window.__frames, rest: window.__world.ratio() }; });
        frames.whole = whole;
        all[name].push(frames);
      }
      for (const [name, runs] of Object.entries(all)) {
        const gaps = runs.flatMap(({ list }) => list.slice(1).flatMap((f, i) => (f.moved && list[i].moved ? [{ ms: f.t - list[i].t, changed: f.ratio !== list[i].ratio }] : [])));
        const ms = gaps.map((g) => g.ms);
        const changes = runs.map(({ list }) => list.slice(1).filter((f, i) => f.ratio !== list[i].ratio).length);
        const lasts = runs.map(({ list }) => (list.at(-1).t - list[0].t) / 1000);
        const share = {};
        for (const { list } of runs) for (const f of list) if (f.moved) share[f.ratio] = (share[f.ratio] ?? 0) + 1;
        const at = gaps.filter((g) => g.changed).map((g) => g.ms);
        console.log([mode, 'walk, ' + name, ms.length + ' frames', 'middle ' + mid(ms).toFixed(1), 'one in twenty ' + mid(ms, 0.95).toFixed(1), 'longest ' + Math.max(...ms).toFixed(1), 'changes a walk of ' + lasts[0].toFixed(0) + ' s: ' + changes.join(', '), 'frames at ' + JSON.stringify(share), 'at a change ' + (at.length ? mid(at).toFixed(1) + ' (longest ' + Math.max(...at).toFixed(1) + ')' : '-'), 'at rest ' + runs.map((r) => r.rest + ' after ' + r.whole.toFixed(0) + ' ms').join(', ')].join('  '));
        if (runs.some((r) => r.rest !== 2) || changes.some((n, i) => n > lasts[i])) process.exitCode = 1;
      }
    }
    await page.close();
  }
} finally {
  await browser.close();
}
