// What the resolution that follows the frames (src/world/steady.js) is worth and what it costs, on a dev server, for a screen of two device pixels.
//
//   node scripts/check-steady.mjs --url $DEV [--mode day|night] [--size 1440x900] [--ratios 2,1.75,1.5] [--shots dir] [--only steps|change|walk] [--stand name]
//
// steps: a frame's milliseconds at each ratio at three stands (drawn and waited for until the card is done), and what a change between them adds; with --shots a picture of each.
// change: what a change does to the frames that follow it, on the screen.
// walk: the same path by keys with the picture held whole (engine.hold) and with it following the frames, by turns: the time between frames while the visitor moves,
// the ratios drawn with and how often they changed, whether the picture is whole again at rest; and the engine's own clock beside one that waits for the card.
// Exit 1: it is not whole at rest, or changed more than once a second.
import { chromium } from '@playwright/test';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const url = flag('url', 'http://127.0.0.1:5191/');
const [width, height] = flag('size', '1440x900').split('x').map(Number);
const shots = flag('shots');
const RATIOS = flag('ratios', '2,1.75,1.5').split(',').map(Number);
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
