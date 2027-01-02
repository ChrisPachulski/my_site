// The village's behaviour (SPEC.md, "Gates", G3), driven in a headless browser against a running dev
// server, in both registers: what a page load asks for, the walk out by keys and back, what stops the
// visitor, the companion, the post that each figure and thing opens, a register switch outdoors, the frames drawn at rest;
// and the town past the forecourt: how its districts come in, each one's walks and stops (scripts/village/<id>.mjs), and every spot of
// it against what is drawn there (scripts/village/survey.mjs).
// Each check prints ok or FAILED with what it measured; the exit code is 1 if any failed.
//
//   node scripts/check-village.mjs [--url http://127.0.0.1:5191/] [--mode day|night] [--town | --district id | --switch]
//
// --town leaves out the forecourt's own checks; --district too, and every other district's. --switch: the switches of the register alone (scripts/village/switch.mjs).
//
// It needs the dev server ('npx vite --port 5191 --strictPort'): window.__walk and window.__village are
// not in a build. Headless Chromium grants no pointer lock, so the mouse looks by its own travel, and
// it draws few frames a second, so waits are for a state, not a time. CHROMIUM_PATH names the
// browser; without it Playwright's own is used.
import { chromium } from '@playwright/test';
import process from 'node:process';
import { CAST, COLUMNS, FOUNTAIN, GROUND, PASSAGE, PROPS, THINGS } from '../src/world/village/plan.js';
import { postOf } from '../src/world/village/posts.js';
import { DISTRICTS } from '../src/world/village/districts/index.js';
import { INTERIORS } from '../src/world/village/interiors/plan.js';
import { COMING, clocked, own, rest, told, until as comes } from './village/clock.mjs';
import { DISTRICT_CHECKS } from './village/index.mjs';
import { survey } from './village/survey.mjs';
import { switches } from './village/switch.mjs';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const url = flag('url', 'http://127.0.0.1:5191/');
const EXE = process.env.CHROMIUM_PATH || undefined;            // undefined: the browser Playwright installed
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const EYE = 1.6;
const DISTRICT = flag('district');
const TOWN_ONLY = args.includes('--town') || !!DISTRICT;
const OF_VILLAGE = /\/world\/village\//;                             // its chunk's modules (src/world/village/) and its models (world/village/)

let passed = 0;
let failed = 0;
function check(what, ok, seen = '') {
  if (ok) passed += 1;
  else failed += 1;
  console.log((ok ? '  ok      ' : '  FAILED  ') + what + (seen === '' ? '' : ' (' + seen + ')'));
  if (!ok) for (const line of told()) console.log('          ' + line);
}
const f2 = (v) => Number(v).toFixed(2);
const WHOLE = { x: [-64, 58.5], z: [-35, 156] };                      // the survey's ground: a little past the walls
const few = (list) => list.slice(0, 4).map((g) => g.n + ' at ' + g.at.map((v) => v.toFixed(1)) + ' ' + g.what).join(' | ');

async function run(browser, mode) {
  console.log(mode);
  const page = await clocked(await browser.newPage({ viewport: { width: 1440, height: 900 } }));
  const errors = [];
  const asked = [];
  page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text() + ' ' + (m.location()?.url ?? '')); });
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('request', (r) => { if (OF_VILLAGE.test(r.url())) asked.push(new URL(r.url()).pathname); });
  await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');

  const state = () => page.evaluate(() => { const s = window.__walk.state(); return { x: s.x, z: s.z, yaw: s.yaw, level: s.level, stair: s.stair, eye: s.eyeY, near: s.near, speed: s.speed, gliding: s.gliding, panel: s.panel }; });
  const probe = () => page.evaluate(() => window.__village.probe());
  const until = (fn, arg = null, ms = 30000) => comes(page, fn, arg, ms);
  // Set down somewhere, looking at a point at a height over the ground there.
  const put = (x, z, to, up = 1.1) => page.evaluate(([px, pz, lx, lz, y]) => {
    const g = window.__village.ground.height;
    window.__walk.debug().run({ from: { x: px, z: pz, level: 'town', stair: false, pitch: Math.atan2(g(lx, lz) + y - g(px, pz) - 1.6, Math.hypot(lx - px, lz - pz)) }, yaw: Math.atan2(px - lx, pz - lz), held: [], dt: 0, frames: 0 });
  }, [x, z, to[0], to[1], up]);
  // The view turned by the mouse, as a visitor turns it: across the room in strokes.
  async function face(yaw) {
    for (let i = 0; i < 24; i += 1) {
      const off = await page.evaluate((to) => { const d = to - window.__walk.state().yaw; return Math.atan2(Math.sin(d), Math.cos(d)); }, yaw);
      if (Math.abs(off) < 0.012) return;
      const px = Math.max(-500, Math.min(500, -off / 0.0022));
      await page.evaluate(() => document.querySelector('.world-stage canvas').dispatchEvent(new PointerEvent('pointerleave')));
      await page.mouse.move(720 - px / 2, 500);
      await page.mouse.move(720 + px / 2, 500, { steps: 4 });
      await rest(page, 60);
    }
  }
  // W held until the visitor is past a line, or stops getting nearer to it.
  async function walk(there) {
    await page.keyboard.down('KeyW');
    let mark = null;                                                  // a place, and the frame it was seen on: stopped is eight frames in one place
    const [from, began] = [await own(page), Date.now()];
    while ((await own(page)) - from < 30000 && Date.now() - began < 240000) {
      await page.waitForTimeout(25);
      const s = { ...(await state()), frame: await page.evaluate(() => window.__world.stats().frames) };
      if (there(s)) break;
      if (!mark || Math.hypot(s.x - mark.x, s.z - mark.z) > 1e-3) mark = s;
      else if (s.frame - mark.frame >= 8) break;
    }
    await page.keyboard.up('KeyW');
    await until(() => window.__walk.state().speed === 0);
    return state();
  }

  await page.addInitScript(() => Object.defineProperty(navigator, 'connection', { configurable: true, value: { saveData: true } }));  // who saves data gets no town ahead of the walk (World.jsx): the first entry is measured here
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => document.documentElement.getAttribute('data-world') === 'live', null, { timeout: COMING });
  // The whole page read, as a visitor who never walks would.
  await page.evaluate(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += 700) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } window.scrollTo(0, 0); });
  await rest(page, 1500);
  check('a page load without walk mode asks for nothing of the village', asked.length === 0, asked.length + ' requests');
  await page.locator('.walk-enter').click();
  const built = await until(() => window.__village?.probe().built, null, 180000);
  const glbs = asked.filter((p) => p.endsWith('.glb'));
  // From the first frame it stands, every district is there: its models, or what stands for them.
  await page.evaluate(() => {
    window.__came = { from: performance.now(), frames: 0, bare: [], ms: {} };
    const ids = Object.keys(window.__village.probe().waiting);
    window.__world.on('frame', () => {
      const { landed, waiting } = window.__village.probe();
      window.__came.frames += 1;
      for (const id of ids) if (landed.includes(id)) window.__came.ms[id] ??= Math.round(performance.now() - window.__came.from); else if (!waiting[id]) window.__came.bare.push(id);
    });
  });
  const early = await page.evaluate(() => window.__village.probe());
  const first = early.landed.length ? null : await page.evaluate('(' + survey.toString() + ')(' + JSON.stringify({ bounds: WHOLE, holes: true }) + ')');
  check('entering walk mode loads its chunk and its models', built && asked.some((p) => p.endsWith('/village/index.js')) && glbs.length > 0, glbs.length + ' models, stand-ins for ' + ((await probe()).missing.join(' ') || 'none'));
  check('the register is ' + mode, (await probe()).mode === mode);
  await until(() => !window.__walk.state().gliding);
  await rest(page, 1200);

  await town({ page, mode, state, probe, until, put, face, asked, glbs, first });
  if (TOWN_ONLY) {
    check('no console error, no fallback', errors.length === 0, errors.slice(0, 3).join(' | ').slice(0, 600) || '0');
    await page.close();
    return;
  }

  // Out by keys: from the card, round to the door, through it, down the steps, to the fountain.
  const start = await state();
  await face(Math.PI);
  const porch = await walk((s) => s.z > 20);
  check('out through the door by keys', porch.level === 'town' && porch.z > 20, 'from z ' + f2(start.z) + ' to ' + f2(porch.z));
  check('the eye on the porch is at eye height', Math.abs(porch.eye - EYE) < 0.02, f2(porch.eye) + ' m');
  await page.evaluate(() => { const s = window.__walk.state(); window.__walk.debug().run({ from: { x: 0, z: s.z }, yaw: Math.PI, held: [], dt: 0, frames: 0 }); });
  const well = await walk((s) => s.z > 60);
  check('to the fountain, which stops the visitor', Math.abs(well.z - (FOUNTAIN.at[1] - FOUNTAIN.r)) < 1.2 || Math.hypot(well.x, well.z - FOUNTAIN.at[1]) < FOUNTAIN.r + 1.5, 'at ' + f2(well.x) + ', ' + f2(well.z));
  check('the eye on the piazza is 0.45 m lower', Math.abs(porch.eye - well.eye + GROUND) < 0.02, f2(porch.eye - well.eye) + ' m');
  check('the HUD names the place', (await page.locator('.walk-station-name').textContent()) === 'The forecourt');

  // What stops a visitor at a run, by the walker's own strides.
  const into = (...a) => runAt(page, ...a);
  const stall = PROPS.find((p) => p.id === 'stall');
  const [cx, cz] = COLUMNS.at[2];
  const smith = CAST.find((a) => a.id === 'smith').at;
  const runs = [
    ['a column', await into(cx, cz + 6, cx, cz), (s) => s.z > cz + COLUMNS.base],
    ['the fountain', await into(FOUNTAIN.at[0] + 0.01, FOUNTAIN.at[1] + 12, ...FOUNTAIN.at), (s) => Math.hypot(s.x - FOUNTAIN.at[0], s.z - FOUNTAIN.at[1]) > FOUNTAIN.r],
    ['a building front (the counting house)', await into(20, 56, 40, 56), (s) => s.x < 26.6],
    ['a stall', await into(stall.at[0] + 6, stall.at[1], ...stall.at), (s) => Math.hypot(s.x - stall.at[0], s.z - stall.at[1]) > stall.r],
    ["the cart beside the street's mouth", await into(3.3, 74, 3.3, 99), (s) => s.z < 82.7 || Math.abs(s.x - 3.3) > 0.85],
    ['the cypress beside the north corner\'s path', await into(24, 32.2, 40, 32.2), (s) => Math.hypot(s.x - 28.4, s.z - 32.2) > 0.5],
    ['a wing beside the passage', await into(0, 17.4, 9, 17.4), (s) => s.x < PASSAGE.x[1]],
    ['a figure (the smith)', await into(smith[0] - 4.2, smith[1], ...smith), (s) => Math.hypot(s.x - smith[0], s.z - smith[1]) > 0.34],
  ];
  for (const [name, s, held] of runs) check(name + ' stops the visitor', held(s) && s.clear > 0.3, 'at ' + f2(s.x) + ', ' + f2(s.z) + ', never nearer than ' + f2(s.clear) + ' m over ' + s.steps + ' steps');
  // Pushing at a wall saves up no pace and opens no lens; along one a jog stays a jog.
  const push = (yaw, x, z, frames) => page.evaluate(([y, px, pz, n]) => { const r = window.__walk.debug().run({ from: { x: px, z: pz, level: 'town', stair: false, pitch: 0 }, yaw: y, held: ['KeyW'], dt: 1 / 60, frames: n }); return { speed: r.speeds.at(-1), lens: r.lens.at(-1) }; }, [yaw, x, z, frames]);
  const head = await push(-Math.PI / 2, 20, 53, 240);
  check('four seconds against a wall leave a walk\'s pace and a closed lens', Math.abs(head.speed - 9) < 0.2 && head.lens < 0.1, f2(head.speed) + ' m/s, ' + f2(head.lens) + ' degrees wider');
  // Shift from rest is a run within a sixth of a second, and W to S turns about within a tenth, without a jolt.
  const weight = await page.evaluate(() => {
    const d = window.__walk.debug();
    const from = (z) => ({ x: 0, z, level: 'town', stair: false, pitch: 0 });
    const { speeds } = d.run({ from: from(84), yaw: Math.PI, held: ['KeyW', 'ShiftLeft'], dt: 1 / 60, frames: 20 });
    const { ends } = d.run({ from: from(95), yaw: Math.PI, held: (k) => [k < 20 ? 'KeyW' : 'KeyS'], speed: 18, dt: 1 / 60, frames: 40 });
    const v = ends.slice(1).map(([, z], i) => (z - ends[i][1]) * 60);
    return { first: speeds[0], run: speeds.findIndex((s) => s >= 30) + 1, back: v.findIndex((s) => s < 0) - 18, jolt: Math.max(...v.slice(1).map((s, i) => Math.abs(s - v[i]))), end: v.at(-1) };
  });
  check('Shift and a change of keys have a little weight', weight.first < 5 && weight.run > 0 && weight.run <= 10 && weight.back > 0 && weight.back <= 6 && weight.jolt < 13 && weight.end < -17, 'a run after ' + weight.run + ' frames, backwards after ' + weight.back + ', ' + f2(weight.jolt) + ' m/s in one frame at most');
  const command = await page.evaluate(async () => {
    const send = (type, code, key, metaKey = false) => window.dispatchEvent(new KeyboardEvent(type, { code, key, metaKey }));
    window.__walk.debug().run({ from: { x: 0, z: 40, level: 'town', stair: false, pitch: 0 }, yaw: 0, held: [], dt: 0, frames: 0 });
    send('keydown', 'KeyW', 'w');
    const walks = window.__walk.state().moving;
    send('keydown', 'MetaLeft', 'Meta', true);                         // and the release of W never comes
    await window.__rest(400);
    return { walks, still: !window.__walk.state().moving };
  });
  check('Command pressed over a held W stops the walk, for a Mac never says that the W was let go', command.walks && command.still);
  const slant = await push((3 * Math.PI) / 4, -26, 40, 110);
  check('along a wall at 45 degrees a jog is kept', slant.speed > 17.5, f2(slant.speed) + ' m/s');
  const over = await page.evaluate(() => { const d = window.__walk.debug(); d.run({ from: { x: 5, z: 40, level: 'town', stair: false, pitch: 0 }, yaw: 0, held: [], dt: 0, frames: 0 }); return window.__walk.state().eyeY; });
  await rest(page, 300);
  await page.keyboard.press('Space');
  const top = await page.evaluate(async () => { let y = 0; for (const end = window.__own + 1000; window.__own < end;) { y = Math.max(y, window.__walk.state().eyeY); await new Promise((r) => { requestAnimationFrame(r); }); } return y; });
  check('Space jumps outdoors', top - over > 0.4, f2(top - over) + ' m');
  // The jump itself, by the walker's own frames: as high and as long at any rate, and a Space pressed just before the ground is another.
  const hops = await page.evaluate(() => [30, 60, 144].map((fps) => {
    const jump = (...at) => window.__walk.debug().run({ from: { x: 5, z: 40, level: 'town', stair: false, pitch: 0 }, yaw: 0, held: [], dt: 1 / fps, frames: Math.round(1.5 * fps), jumps: at.map((t) => Math.round(t * fps)) }).eyes;
    const stood = window.__village.ground.height(5, 40) + 1.6;
    const one = jump(0);
    const later = (list) => Math.max(...list.slice(Math.round(0.75 * fps))) - stood;
    return { fps, high: Math.max(...one) - stood, down: (one.findIndex((y, i) => i > 2 && y <= stood) + 1) / fps, dip: stood - Math.min(...one), left: Math.abs(one[Math.round(0.96 * fps)] - stood), early: later(jump(0, 0.556)), tooEarly: later(jump(0, 0.436)) };
  }));
  check('a jump is 1.22 m high and 0.64 s long at 30, 60 and 144 frames a second', hops.every((h) => Math.abs(h.high - 1.225) < 0.01 && h.down - 0.636 > -1e-3 && h.down - 0.636 < 1 / h.fps + 1e-3), hops.map((h) => f2(h.high) + ' m, ' + h.down.toFixed(3) + ' s').join('; '));
  check('the landing dips the eye 4 cm at most, and is over in a third of a second', hops.every((h) => h.dip > 0.03 && h.dip < 0.0405 && h.left < 0.004), hops.map((h) => (h.dip * 100).toFixed(1) + ' cm').join(', '));
  check('Space 80 ms before the ground jumps again on landing, 200 ms before it does not', hops.every((h) => h.early > 1 && h.tooEarly < 0.01), hops.map((h) => f2(h.early) + ' and ' + f2(h.tooEarly) + ' m').join('; '));

  // Frames at rest: outdoors the figures idle, inside with the door behind only the halo breathes.
  const rate = (ms) => page.evaluate(async (t) => { const a = window.__world.stats().frames; const t0 = performance.now(); await new Promise((r) => setTimeout(r, t)); return ((window.__world.stats().frames - a) * 1000) / (performance.now() - t0); }, ms);
  await put(0, 40, [0, 60]);
  await rest(page, 1200);
  const outside = await rate(3000);
  check('at rest outdoors at most 30 frames a second are drawn', outside > 3 && outside <= 31, f2(outside) + ' a second');

  // The companion.
  const pet = CAST.find((a) => a.verb === 'call');
  await put(pet.at[0] + 1.2, pet.at[1] + 4.4, pet.at, 0.35);
  const call = await until(() => /call/i.test(document.querySelector('.walk-aim')?.textContent ?? ''), null, 8000);
  check('"Call" shows with the companion under the dot', call, await page.evaluate(() => document.documentElement.getAttribute('data-walk-aim') ?? 'nothing'));
  await page.keyboard.press('KeyF');
  check('F calls it', (await probe()).companion.mode === 'follow');
  await face(Math.PI * 1.25);
  const from = await state();
  const went = await walk((s) => Math.hypot(s.x - from.x, s.z - from.z) > 15);
  const gone = Math.hypot(went.x - from.x, went.z - from.z);
  await until(() => { const p = window.__village.probe().companion; const s = window.__walk.state(); return p.speed === 0 && Math.hypot(p.x - s.x, p.z - s.z) < 3; }, null, 6000);
  const heel = await page.evaluate(() => { const p = window.__village.probe().companion; const s = window.__walk.state(); return { d: Math.hypot(p.x - s.x, p.z - s.z), clear: window.__village.ground.still(p.x, p.z) }; });
  check('it follows: within 3 m once the visitor has gone 15 m', gone > 14 && heel.d < 3, f2(heel.d) + ' m behind after ' + f2(gone) + ' m');
  const led = await until(() => window.__village.probe().companion.mode === 'lead', null, 12000);
  const arrived = led && await until(() => {
    const { companion: p, figures } = window.__village.probe();
    const s = window.__walk.state();
    return p.speed === 0 && figures.some((f) => f.keeper && Math.hypot(f.x - p.x, f.z - p.z) < 3) && Math.cos(p.yaw - Math.atan2(s.x - p.x, s.z - p.z)) > 0.9;
  }, null, 40000);
  const lead = await page.evaluate(() => { const v = window.__village.probe(); const p = v.companion; const near = v.figures.filter((f) => f.keeper).map((f) => ({ id: f.id, d: Math.hypot(f.x - p.x, f.z - p.z) })).sort((a, b) => a.d - b.d)[0]; const s = window.__walk.state(); return { ...near, back: Math.cos(p.yaw - Math.atan2(s.x - p.x, s.z - p.z)), clear: window.__village.ground.still(p.x, p.z) }; });
  check('while the visitor stands it leads to a keeper, stops short and looks back', arrived && lead.d > 1 && lead.d < 3 && lead.back > 0.8, lead.id + ', ' + f2(lead.d) + ' m short');
  check('it stands in nothing solid', heel.clear > 0.2 && lead.clear > 0.2, f2(Math.min(heel.clear, lead.clear)) + ' m clear');
  // By day its two friends come along; after hours it is alone.
  if (mode === 'day') await until(() => window.__village.probe().companion.friends.every((f) => f.speed === 0), null, 8000);
  const pack = await page.evaluate(() => { const { companion: p, figures } = window.__village.probe(); return { far: p.friends.map((f) => Math.hypot(f.x - p.x, f.z - p.z)), clear: Math.min(...p.friends.map((f) => window.__village.ground.still(f.x, f.z))), apart: p.friends.length === 2 ? Math.hypot(p.friends[0].x - p.friends[1].x, p.friends[0].z - p.friends[1].z) : 0, drawn: figures.filter((f) => f.id.startsWith('companion') && f.h > 0).length }; });
  if (mode === 'day') check('its two friends came too, and stand in nothing solid nor in each other', pack.drawn === 3 && pack.apart >= 0.5 && pack.far.every((d) => d < 2.5) && pack.clear > 0.15, pack.far.map(f2).join(' and ') + ' m from it, ' + f2(pack.clear) + ' m clear, ' + f2(pack.apart) + ' m apart');
  else check('it comes alone', pack.drawn === 1, pack.drawn + ' drawn');
  await page.keyboard.press('KeyF');
  const sat = (await probe()).companion;
  check('F again: it sits and stays', sat.mode === 'sit', sat.mode);

  // A hand on the beasts that take one (touch): from somewhere open by each the dot says Stroke, and F gets an answer.
  const beasts = await page.evaluate((ids) => ids.map((id) => {
    const { ground, aim, verb, probe } = window.__village;
    const f = probe().figures.find((q) => q.id === id);
    for (let d = 1.1; f && d < 2.5; d += 0.2) for (let k = 0; k < 32; k += 1) for (const up of [0.3, 0.6, 0.9]) {
      const [x, z] = [f.x + Math.sin((k * Math.PI) / 16) * d, f.z + Math.cos((k * Math.PI) / 16) * d];
      if (ground.clear(x, z) < 0.4) continue;
      const way = [f.x - x, f.y + up - ground.height(x, z) - 1.6, f.z - z];
      const l = Math.hypot(...way);
      const hit = aim({ x, y: ground.height(x, z) + 1.6, z }, { x: way[0] / l, y: way[1] / l, z: way[2] / l });
      if (hit?.id === id && verb(hit) === 'stroke') return { id, at: [x, z], look: [f.x, f.z], up: f.y + up - ground.height(f.x, f.z) };
    }
    return { id };
  }), DISTRICTS.flatMap((d) => d.cast).filter((a) => a.touch && a[mode].kind !== 'nobody').map((a) => a.id));
  const shy = beasts.filter((q) => !q.at).map((q) => q.id);
  check('every beast that takes a hand can be reached', beasts.length > 1 && shy.length === 0, shy.join(' ') || beasts.length + ' beasts');
  for (const { id, at, look, up } of [beasts.find((q) => q.id === 'draught'), beasts.find((q) => q.id !== 'draught')].filter((q) => q?.at)) {
    await put(...at, [2 * at[0] - look[0], 2 * at[1] - look[1]], 1.6);          // away from it first, so that the word is not the last one's
    await until(() => !/stroke/i.test(document.querySelector('.walk-aim')?.textContent ?? ''), null, 8000);
    await put(...at, look, up);
    const word = await until(() => /stroke/i.test(document.querySelector('.walk-aim')?.textContent ?? ''), null, 8000);
    await page.keyboard.press('KeyF');
    const gave = await until((k) => window.__village.probe().figures.find((q) => q.id === k).gave > 0, id, 6000);
    check('"Stroke" shows at ' + id + ', and F gets an answer', word && gave, 'word ' + word + ', answer ' + gave);
  }

  // Who sleeps, or lies in a basket that tells a story, stirs when somebody comes up to it.
  for (const id of ['sleeper', ...(mode === 'day' ? ['pup-red'] : ['hatch-feeler'])]) {
    const by = await page.evaluate((k) => {
      const f = window.__village.probe().figures.find((q) => q.id === k);
      for (let i = 0; f && i < 32; i += 1) {
        const [x, z] = [f.x + Math.sin((i * Math.PI) / 16) * 1.9, f.z + Math.cos((i * Math.PI) / 16) * 1.9];
        if (window.__village.ground.clear(x, z) > 0.3) return { at: [x, z], look: [f.x, f.z] };
      }
      return null;
    }, id);
    if (by) await put(...by.at, by.look, 0.4);
    const stirred = !!by && await until((k) => window.__village.probe().figures.find((q) => q.id === k).gave > 0, id, 8000);
    check(id + ' stirs when somebody comes up to it', stirred, by ? 'from ' + by.at.map(f2).join(', ') : 'nowhere to stand');
  }

  // The writing: everything that can be asked, from an open spot before it. Its sign shows, F opens its post in the
  // reader, and Escape gives the visitor back the spot they stood on. Where several share a post (the braziers, the jars)
  // the first is asked and the others show their sign.
  const all = [...CAST.filter((a) => a.verb === 'ask'), ...THINGS];
  const opened = new Set();
  const spot = () => page.evaluate(() => { const s = window.__walk.state(); return [s.x, s.z, s.yaw, s.pitch, s.eyeY, s.level]; });
  const signless = [];
  // The sign as drawn: whether each corner of its card is inside the view, and where they are, in the view's own -1 to 1.
  const card = () => page.evaluate(() => {
    const { scene, camera } = window.__world.inspect();
    const m = scene.getObjectByName('village-sign');
    const half = m.geometry.parameters.width / 2;
    const at = [[-half, 0], [half, 0], [half, m.userData.tall], [-half, m.userData.tall]].map(([x, y]) => m.position.clone().set(x, y, 0).applyMatrix4(m.matrixWorld).project(camera));
    return { inside: m.visible && at.every((p) => Math.abs(p.x) <= 1 && Math.abs(p.y) <= 1 && p.z < 1), at: at.map((p) => p.x.toFixed(2) + ',' + p.y.toFixed(2)).join(' ') };
  });
  const cut = [];
  for (const { id, kind } of all) {
    const post = postOf(kind ?? id);
    const place = await page.evaluate((k) => window.__village.stand(k), id);
    if (place) await put(...place.at, [place.look.x, place.look.z], place.look.y - await page.evaluate((at) => window.__village.ground.height(...at), [place.look.x, place.look.z]));
    const sign = !!place && await until(([k, verb]) => window.__village.probe().line === k && document.documentElement.getAttribute('data-walk-aim') === verb + ' forecourt', [id, CAST.some((a) => a.id === id) ? 'ask' : 'read'], 12000);
    if (!sign) signless.push(id);
    else {
      const c = await card();
      if (!c.inside) cut.push(id + ' ' + c.at);
    }
    if (opened.has(kind ?? id)) continue;
    opened.add(kind ?? id);
    const from = await spot();
    await page.keyboard.press('KeyF');
    const open = await until(([slug, title]) => window.location.pathname === '/writing/' + slug + '/' && document.querySelector('.article-modal-panel #article-title')?.textContent.trim() === title, [post.slug, post.title], 15000);
    await page.keyboard.press('Escape');                             // once: a second, with nothing open, would hand the visitor the cursor
    const back = await until((k) => !document.querySelector('.article-modal-panel') && window.location.hash === '#walk' && window.__walk.state().look === 'mouse' && window.__village.probe().line === k, id, 12000);
    const to = await spot();
    const same = from.every((v, i) => (typeof v === 'number' ? Math.abs(v - to[i]) < 1e-6 : v === to[i]));
    check(id + ' opens ' + post.slug + ', and Escape gives the spot back', sign && open && back && same, 'at ' + f2(to[0]) + ', ' + f2(to[1]) + (sign && open && back && same ? '' : ': sign ' + sign + ', open ' + open + ', back ' + back + ', same ' + same));
  }
  check('a sign shows at each of the ' + all.length + ' that can be asked', signless.length === 0, signless.join(' ') || opened.size + ' asked, ' + new Set([...opened].map((k) => postOf(k).slug)).size + ' posts');
  check('each of those signs is whole inside the view', cut.length === 0 && signless.length < all.length, cut.join(' | ') || all.length - signless.length + ' signs');
  // The signs that stand beside their thing: from close by, from 4.5 m and from far off, at its left edge, its middle
  // and its right edge, with the view lowered, level and raised, in two shapes of window.
  const wasSize = page.viewportSize();
  const beside = THINGS.filter((t) => t.sign?.side);
  for (const [width, height] of [[1920, 1080], [2576, 1079]]) {
    await page.setViewportSize({ width, height });
    const off = [];
    let looks = 0;
    for (const { id, at, reach } of beside) {
      const poses = await page.evaluate(([k, [tx, tz], far]) => {
        const { ground, aim } = window.__village;
        const found = [];
        const from = (d) => {                                         // everything a visitor could aim at it from the first open spot d metres off
          for (let i = 0; i < 48; i += 1) {
            const [x, z] = [tx + Math.sin((Math.PI * i) / 24) * d, tz + Math.cos((Math.PI * i) / 24) * d];
            if (z < 33 || ground.clear(x, z) < 0.31) continue;
            const hits = [];
            for (const pitch of [-0.2, 0, 0.6]) {
              const row = [];
              for (let turn = -60; turn <= 60; turn += 3) {
                const yaw = Math.atan2(x - tx, z - tz) + (turn * Math.PI) / 180;
                const way = { x: -Math.sin(yaw) * Math.cos(pitch), y: Math.sin(pitch), z: -Math.cos(yaw) * Math.cos(pitch) };
                if (aim({ x, y: ground.height(x, z) + 1.6, z }, way)?.id === k) row.push({ x, z, yaw, pitch });
              }
              if (row.length) hits.push(row[0], row[row.length >> 1], row[row.length - 1]);
            }
            if (hits.length) return hits;
          }
          return [];
        };
        for (let d = 1; d < far && !found.length; d += 0.25) found.push(...from(d));
        return [...found, ...from(4.5), ...from(far - 1.5)];
      }, [id, at, reach]);
      for (const pose of poses) {
        const n = await page.evaluate(({ x, z, yaw, pitch }) => { window.__walk.debug().run({ from: { x, z, level: 'town', stair: false, pitch }, yaw, held: [], dt: 0, frames: 0 }); return window.__world.stats().frames; }, pose);
        const drawn = await until(([k, was]) => window.__village.probe().line === k && window.__world.stats().frames > was + 2, [id, n], 12000);
        const c = await card();
        looks += 1;
        if (!drawn || !c.inside) off.push(id + ' from ' + f2(pose.x) + ', ' + f2(pose.z) + (drawn ? ' ' + c.at : ' no sign'));
      }
      if (!poses.length) off.push(id + ' cannot be looked at');
    }
    check('a sign beside its thing is whole inside a ' + width + ' x ' + height + ' view from near and far, whichever part is looked at', off.length === 0, off.slice(0, 4).join(' | ') || looks + ' looks at ' + beside.map((t) => t.id).join(', '));
  }
  await page.setViewportSize(wasSize);
  const met = (await probe()).companion.met;
  check('the three keepers count as met', met.length === 3, met.join(' '));

  // How many textures the card holds with a house open, which draws pictures of its own; and which they are, by whose. Asked again after the switch there and back.
  const house = INTERIORS.find((r) => r.id === 'counting-house');
  const held = async () => {
    await put(house.door.front + house.door.out[0] * 2, house.door.mid, [house.door.front - house.door.out[0] * 3, house.door.mid]);
    const open = await until((id) => { const all = window.__village.probe().interiors; return all[id].state === 'open' && Object.values(all).every((r) => r.state !== 'coming'); }, house.id, 90000);
    await rest(page, 1500);
    return page.evaluate((opened) => {
      const { scene, renderer } = window.__world.inspect();
      const now = new Map();
      scene.traverse((o) => { for (const m of [o.material].flat()) if (m) for (const set of [m, m.uniforms, ...Object.values(m.userData ?? {})]) if (set && typeof set === 'object') for (const v of Object.values(set)) for (const t of [v?.isTexture ? v : v?.value].flat()) if (t?.isTexture && !now.has(t)) { let of = o; for (let q = o; q; q = q.parent) if (/^inside-/.test(q.name) || !of.name) of = q; now.set(t, of.name || m.name || 'nameless'); } });
      const left = [...(window.__held ?? [])].filter(([t]) => !now.has(t) && renderer.properties.get(t).__webglTexture).map(([, name]) => name);
      window.__held = now;
      return { opened, count: renderer.info.memory.textures, left };
    }, open);
  };

  // A register switch outdoors, and back, twice: the first time some of the town is drawn that had not been yet, and the card holds five or so more for it (31 Dec 2026: 175, 180, 180, 180).
  // What the second leaves behind is a leak.
  let before = null;
  for (const [round, next] of [[0, mode === 'day' ? 'night' : 'day'], [0, mode], [1, mode === 'day' ? 'night' : 'day'], [1, mode]]) {
    if (round && !before) before = await held();
    await put(6, 45, [20, 60]);
    await rest(page, 400);
    const was = await state();
    await page.getByRole('radio', { name: next === 'day' ? 'Office hours' : 'After hours' }).click({ force: true });
    const pressed = Date.now();
    const swapped = await until((m) => window.__village.probe().mode === m && window.__village.probe().built, next, 90000);
    const took = f2((Date.now() - pressed) / 1000) + ' s by the clock';
    await rest(page, 900);
    const now = await state();
    const v = await probe();
    check('switched to ' + next + ' outdoors, the visitor stays put', swapped && now.level === 'town' && Math.hypot(now.x - was.x, now.z - was.z) < 0.01 && Math.abs(now.yaw - was.yaw) < 0.35 && v.seen, 'at ' + f2(now.x) + ', ' + f2(now.z) + (swapped ? ', built in ' : ', not built in 90 s of its own frames, ') + took + (v.seen ? '' : ', the town not drawn') + ', turned ' + f2(Math.abs(now.yaw - was.yaw)));
    check('  the companion is where it was told to stay', v.companion.mode === 'sit' && Math.hypot(v.companion.x - sat.x, v.companion.z - sat.z) < 0.01, v.figures.find((f) => f.id === 'companion')?.kind);
    await rest(page, 12000);                                  // the register left is kept for 10 s after the switch was last reached for (engine.js HOLD_MS), and only then given up
  }
  const after = await held();
  check('a second switch there and back leaves no texture behind', before.opened && after.opened && after.left.length === 0 && after.count <= before.count, before.count + ' before, ' + after.count + ' after' + (after.left.length ? ', left of ' + [...new Set(after.left)].join(' ') : '') + (before.opened && after.opened ? '' : ', the house did not open'));

  // Back in by keys, and up the stair.
  await put(0, 36, [0, 10], 1.6);
  await rest(page, 600);
  const inside = await walk((s) => s.z < 9);
  check('back in through the door by keys', inside.level === 'floor' && inside.z < 12.5 && Math.abs(inside.eye - EYE) < 0.02, 'at z ' + f2(inside.z) + ', eye ' + f2(inside.eye) + ' m');
  const stair = await page.evaluate(() => {
    const d = window.__walk.debug();
    const u = d.lane.from + 1;
    const span = d.span(u);
    const r = (span[0] + span[1]) / 2;
    const rad = Math.PI / 180;
    let at = { x: Math.sin(u * rad) * r, z: -Math.cos(u * rad) * r, level: 'floor', stair: false, pitch: 0 };
    for (let k = 0; k < 60; k += 1) {                                 // W held, the view kept along the wall
      const b = (Math.atan2(at.x, -at.z) / rad + 360) % 360;
      d.run({ from: at, yaw: Math.atan2(-Math.cos(b * rad), -Math.sin(b * rad)), held: ['KeyW'], dt: 1 / 60, frames: 8 });
      const s = window.__walk.state();
      at = { x: s.x, z: s.z, level: s.level, stair: s.stair, pitch: 0 };
      if (s.level === 'path' && !s.stair) break;
    }
    return window.__walk.state();
  });
  check('the stair still climbs to the first landing', stair.level === 'path' && Math.abs(stair.eyeY - 6.6) < 0.15, 'eye ' + f2(stair.eyeY) + ' m');
  await page.evaluate(() => window.__walk.debug().run({ from: { x: 0, z: 9, level: 'floor', stair: false, pitch: 0 }, yaw: 0, held: [], dt: 0, frames: 0 }));
  await rest(page, 2000);                                     // by night the page draws at full rate for 1.5 s after an arrival
  const within = await rate(3000);
  check('inside, the door behind, only the breath draws', within <= 13, f2(within) + ' a second');
  // Home by the nav from the piazza, and out of walk mode from it.
  await put(-12, 50, [0, 40]);
  await page.locator('.nav a[href="/#about"]').first().click();
  const home = await until(() => !window.__walk.state().gliding && window.__walk.state().near === 'about', null, 15000);
  check('a nav link brings the visitor in from the piazza', home && (await state()).level === 'floor');
  await put(0, 45, [0, 60]);
  await page.locator('.walk-exit').click();
  await until(() => !document.documentElement.hasAttribute('data-walk'));
  await rest(page, 900);
  const shut = await page.evaluate(() => { const { scene } = window.__world.inspect(); return { drawn: scene.getObjectByName('village')?.visible ?? false, apron: scene.getObjectByName('door-apron').visible, near: window.__world.inspect().camera.near, masked: (() => { let n = 0; scene.traverse((o) => { if (o.layers.mask !== 1) n += 1; }); return n; })() }; });
  check('back on the page nothing of the village is drawn and the room is whole', !shut.drawn && shut.apron && shut.near === 0.05 && shut.masked === 0, JSON.stringify(shut));
  check('no console error, no fallback', errors.length === 0, errors.slice(0, 3).join(' | ').slice(0, 600) || '0');
  await page.close();
}

// A run from one spot toward another, W and Shift held for two seconds, by the walker's own strides: where it ended, and how near it came to
// anything solid on the way.
function runAt(page, x, z, tx, tz, held = ['KeyW', 'ShiftLeft']) {
  return page.evaluate(([px, pz, lx, lz, keys]) => {
    const d = window.__walk.debug();
    const { steps } = d.run({ from: { x: px, z: pz, level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(px - lx, pz - lz), held: keys, dt: 1 / 30, frames: 60 });
    const s = window.__walk.state();
    return { x: s.x, z: s.z, level: s.level, steps: steps.length, clear: Math.min(...steps.map((p) => (p[2] === 'town' ? window.__village.clear(p[0], p[1]) : 1))) };
  }, [x, z, tx, tz, held]);
}

// The town past the forecourt.
async function town({ page, mode, state, probe, until, put, face, asked, glbs, first }) {
  const ids = DISTRICTS.map((d) => d.id);
  const lists = Object.entries(DISTRICT_CHECKS).filter(([id]) => !DISTRICT || id === DISTRICT);
  check('entering walk mode fetches the forecourt and none of the other districts', !glbs.some((p) => ids.some((id) => p.includes('/' + id + '-'))), glbs.map((p) => p.split('/').pop()).join(' '));
  if (first) check('until they are in, the plan is drawn plain: ground wherever a visitor may stand, at its height', first.hole.length === 0 && first.feet.reduce((n, g) => n + g.n, 0) < 60, first.stood + ' spots; ' + (few(first.hole) || 'no hole') + '; ' + (few(first.feet) || 'none off its height'));
  const all = await until((n) => window.__village.probe().landed.length === n, ids.length, 240000);
  await page.evaluate(() => window.__village.settled());
  const came = await page.evaluate(() => window.__came);
  check('every district comes in by itself, and on no frame was one neither in nor stood for', all && came.bare.length === 0 && came.frames > 0, Object.entries(came.ms).map(([id, ms]) => id + ' after ' + (ms / 1000).toFixed(1) + ' s').join(', ') + ', ' + came.frames + ' frames');
  check('  from its own files', ids.every((id) => asked.some((p) => p.endsWith('/' + id + '-shell.glb'))) && (await probe()).missing.length === 0, asked.filter((p) => p.endsWith('.glb')).length + ' models');

  // By keys, as a visitor walks: toward each point in turn, at a run where it is far. A point may say how near is near enough
  // ([x, z, metres], 0.9 without): the turn on to a wall walk a metre wide has to be made on it, not 0.9 m short of it.
  async function go(points) {
    const seen = { low: Infinity, high: -Infinity, clear: Infinity, metres: 0, trail: [] };   // trail: where it went, printed when a walk fails
    let was = await state();
    for (const [x, z, near = 0.9] of points) {
      for (let tries = 0; tries < 6; tries += 1) {
        const s = await state();
        const left = Math.hypot(x - s.x, z - s.z);
        if (left < near + 0.4) break;
        await face(Math.atan2(s.x - x, s.z - z));
        const fast = left > 14;
        await page.keyboard.down('KeyW');
        if (fast) await page.keyboard.down('ShiftLeft');
        let still = 0;
        for (let i = 0; i < 2400; i += 1) {
          await page.waitForTimeout(20);
          const n = await page.evaluate(() => { const q = window.__walk.state(); return { x: q.x, z: q.z, eye: q.eyeY, frame: window.__world.stats().frames, clear: window.__village.ground.still(q.x, q.z) }; });
          seen.low = Math.min(seen.low, n.eye);
          seen.high = Math.max(seen.high, n.eye);
          seen.clear = Math.min(seen.clear, n.clear);
          const gone = Math.hypot(n.x - was.x, n.z - was.z);
          seen.metres += gone;
          still = gone < 1e-3 ? still + (n.frame - (was.frame ?? n.frame)) : 0;      // in frames: a loaded machine may draw none for a second
          was = n;
          if (i % 40 === 0) seen.trail.push([n.x, n.z, n.eye].map((v) => +v.toFixed(1)));
          const ahead = (x - n.x) * (x - s.x) + (z - n.z) * (z - s.z);
          if (still >= 8 || ahead <= 0 || Math.hypot(x - n.x, z - n.z) < (fast ? 9 : near)) break;
        }
        if (fast) await page.keyboard.up('ShiftLeft');
        await page.keyboard.up('KeyW');
        await until(() => window.__walk.state().speed === 0);
      }
    }
    // Up a row the eye is eased, not jerked: it is read again once it stands where it should.
    await until(() => { const q = window.__walk.state(); return Math.abs(q.eyeY - 1.6 - window.__village.ground.height(q.x, q.z)) < 0.01; }, null, 5000);
    const at = await state();
    return { ...seen, high: Math.max(seen.high, at.eye), at };
  }
  for (const [id, { WALKS, STOPS }] of lists) {
    for (const { name, from, by, high = 0 } of WALKS) {
      await put(...from, by[0]);
      const w = await go(by);
      const [x, z] = by[by.length - 1];
      const off = Math.hypot(w.at.x - x, w.at.z - z);
      const top = EYE + GROUND + high;
      const held = off < 2 && w.at.level === 'town' && w.clear > 0.27 && w.low > EYE + GROUND - 0.6 && Math.abs(w.high - Math.max(top, name.includes('door') ? EYE : 0)) < 0.35;
      if (!held) console.log('          its trail (x, z, eye): ' + JSON.stringify(w.trail));
      check(id + ': ' + name + ', by keys', held, f2(off) + ' m from its end after ' + w.metres.toFixed(0) + ' m, the eye ' + f2(w.low) + ' to ' + f2(w.high) + ' m, never nearer anything than ' + f2(w.clear) + ' m');
    }
    for (const { name, from, to, held } of STOPS) {
      const s = await runAt(page, ...from, ...to);
      check(id + ': ' + name + ' stops the visitor', held(s) && s.clear > 0.3, 'at ' + f2(s.x) + ', ' + f2(s.z) + ', never nearer than ' + f2(s.clear) + ' m over ' + s.steps + ' steps');
    }
  }
  // Up and down the three stairs outdoors at each pace, the eye is carried over the steps: neither through them nor left hanging over them.
  if (!DISTRICT) for (const [name, low, high, far] of [["the wall's stair", [-26, 150.35], [-12.2, 150.35], 12], ["the shrine's steps", [18.5, 79], [18.5, 86.5], 6.5], ["the odeon's rows", [46.5, 14], [52, 14], 5]]) {
    const over = await page.evaluate(([a, b, l]) => {
      const { ground } = window.__village;
      return [9, 18, 30].map((speed) => {
        const seen = { low: Infinity, high: -Infinity, went: Infinity };
        for (const [from, to] of [[a, b], [b, a]]) {
          const { ends, eyes } = window.__walk.debug().run({ from: { x: from[0], z: from[1], level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(from[0] - to[0], from[1] - to[1]), held: speed === 30 ? ['KeyW', 'ShiftLeft'] : ['KeyW'], speed, dt: 1 / 60, frames: 300 });
          const gone = ends.map(([x, z]) => Math.hypot(x - from[0], z - from[1]));
          const past = gone.findIndex((d) => d >= l);
          ends.slice(0, past < 0 ? undefined : past + 1).forEach(([x, z], i) => { const up = eyes[i] - ground.height(x, z); seen.low = Math.min(seen.low, up); seen.high = Math.max(seen.high, up); });
          seen.went = Math.min(seen.went, Math.max(...gone));
        }
        return seen;
      });
    }, [low, high, far]);
    check('over ' + name + ' the eye keeps 1.0 to 2.2 m from the step at 9, 18 and 30 m/s', over.every((s) => s.low >= 1 && s.high <= 2.2 && s.went >= far), over.map((s) => f2(s.low) + ' to ' + f2(s.high) + (s.went < far ? ' STOPPED after ' + f2(s.went) + ' m' : '')).join(', '));
  }
  // The HUD says where: each district by its own name, at the end of its last walk.
  const said = [];
  for (const d of DISTRICTS) {
    const [from, to] = DISTRICT_CHECKS[d.id].WALKS.at(-1).by.slice(-2);
    await put(...from, to);
    await go([to]);
    said.push([d.name, await page.locator('.walk-station-name').textContent()]);
  }
  check('the HUD names each district', said.every(([name, shown]) => name === shown), said.map(([, shown]) => shown).join(', '));
  // Every spot.
  const reads = Date.now();                                            // the page stands still while it is read
  const r = await page.evaluate('(' + survey.toString() + ')(' + JSON.stringify({ bounds: DISTRICT ? DISTRICTS.find((d) => d.id === DISTRICT).bounds : WHOLE }) + ')');
  const took = ((Date.now() - reads) / 1000).toFixed(1);
  const sum = (list) => list.reduce((n, g) => n + g.n, 0);
  const of = r.stood + ' spots stood on and ' + r.refused + ' refused, ' + r.triangles + ' triangles read in ' + took + ' s';
  check('nobody stands in anything solid', sum(r.through) <= 6 && r.stood > 1000, of + '; ' + (few(r.through) || 'none'));
  // A shut door of a house that is walked into is drawn as the cast is from afar (bundle.js KIND.away), which the survey does not read: its doorway is set aside by name.
  const doorway = (g) => INTERIORS.some(({ door: d }) => Math.hypot(g.at[0] - (d.out[0] ? d.front : d.mid), g.at[1] - (d.out[0] ? d.mid : d.front)) < d.w / 2 + 1);
  // Nor does it read the cast. A spot is set aside for one of them only if they are to be seen there, a visitor standing by, and it is within their own radius and the
  // visitor's of where they are solid: both are read from what stops the visitor (ground.js, walk.js). Who walks or flies is solid nowhere they are drawn: not they.
  // One person's spots are fewer than the limit, so somebody solid who is not seen there fails it whatever the count.
  const standing = Date.now();
  const people = await page.evaluate(async () => {
    const { ground, probe } = window.__village;
    const { CLEAR } = window.__walk.debug();
    const { scene } = window.__world.inspect();
    const { x, z, yaw } = window.__walk.state();
    const doors = () => Object.entries(ground.rooms).filter(([, r]) => r.open).map(([id]) => id).join();
    const were = doors();
    const put = (px, pz, turn) => window.__walk.debug().run({ from: { x: px, z: pz, level: 'town', stair: false, pitch: 0 }, yaw: turn, held: [], dt: 0, frames: 0 });
    const seen = (s) => {
      const m = scene.getObjectByName('actor-' + s.id);
      if (!m?.isMesh || !(Math.min(m.geometry.index.count, m.geometry.drawRange.count) > 0)) return false;
      for (let o = m; o; o = o.parent) if (!o.visible) return false;
      if (!m.material.visible && !m.getObjectByName('light-cloth')?.parent.visible && !m.getObjectByName('near-cloth')?.parent.visible && !['village-throng', 'village-roamer'].flatMap((n) => scene.getObjectsByProperty('name', n)).some((t) => t.visible && t.userData.drawn?.includes(s.id))) return false;      // drawn with the rest of its district
      return Math.hypot(m.matrixWorld.elements[12] - s.x, m.matrixWorld.elements[14] - s.z) < s.r;
    };
    const there = [];
    const gone = [];
    for (const f of probe().figures.filter((q) => q.h > 0)) for (const s of ground.solids.filter((q) => q.id === f.id && q.r)) {
      const by = [1.2, 1.6, 2.2, 3, 4, 5].flatMap((d) => Array.from({ length: 24 }, (_, k) => [s.x + d * Math.sin((k * Math.PI) / 12), s.z + d * Math.cos((k * Math.PI) / 12)])).find(([a, b]) => ground.still(a, b) >= CLEAR);
      if (by) put(...by, Math.atan2(by[0] - s.x, by[1] - s.z));
      for (let n = 0; n < 12; n += 1) await new Promise((go) => requestAnimationFrame(go));     // drawn as they are from here, not as they were from afar
      if (by && seen(s)) there.push([s.x, s.z, s.r + CLEAR]);
      else gone.push(s.id + ' at ' + [s.x, s.z].map((v) => v.toFixed(1)));
    }
    put(x, z, yaw);
    await window.__rest(900);
    // Whoever stands by a door had it opened, and with it shut again the town is as the first survey found it: a leaf's swing is counted in frames, and a slow machine draws few.
    for (let n = 0; n < 600 && doors() !== were; n += 1) await new Promise((go) => requestAnimationFrame(go));
    return { there, gone, doors: doors() === were };
  });
  const again = Date.now();
  const without = await page.evaluate('(' + survey.toString() + ')(' + JSON.stringify({ bounds: DISTRICT ? DISTRICTS.find((d) => d.id === DISTRICT).bounds : WHOLE, soft: people.there }) + ')');
  const [stood, twice] = [again - standing, Date.now() - again].map((ms) => (ms / 1000).toFixed(1) + ' s');
  const open = without.nothing.filter((g) => !doorway(g));
  check('nobody is stopped by nothing', sum(open) <= 24 && people.gone.length === 0 && people.doors, (few(open) || 'none') + '; ' + (sum(r.nothing) - sum(without.nothing)) + ' set aside for ' + people.there.length + ' people who are seen there' + (people.gone.length ? ' (solid and NOT SEEN: ' + people.gone.join('; ') + ')' : '') + ', ' + (sum(without.nothing) - sum(open)) + ' at shut doors; the people stood by in ' + stood + ', read again in ' + twice);
  check('the ground is under their feet, at its height', r.hole.length === 0 && sum(r.feet) <= 40, (few(r.hole) || 'no hole') + '; ' + (few(r.feet) || 'none off its height'));
  // Whoever has something lit in their hands has its glow in the air (figures.js, shining()), and is lit by it: the row they are drawn from (throng()) says where that
  // light is and of what colour. Read with a visitor beside them, for a row is written as it is drawn.
  if (mode === 'night') {
    const bearers = await page.evaluate(async () => {
      const { scene } = window.__world.inspect();
      const { x, z, yaw } = window.__walk.state();
      const put = (px, pz, turn) => window.__walk.debug().run({ from: { x: px, z: pz, level: 'town', stair: false, pitch: 0 }, yaw: turn, held: [], dt: 0, frames: 0 });
      const lit = [];
      const dark = [];
      for (const f of window.__village.probe().figures) {
        const m = scene.getObjectByName('actor-' + f.id);
        if (!m?.children.some((o) => o.name === 'village-shining')) continue;
        let row = null;
        for (let n = 0; n < 90 && !(n > 12 && row?.near < 0.5 && row.w > 0); n += 1) {
          const at = m.position;                                         // of them now: some walk
          if (n % 30 === 0) put(at.x + 2 * Math.sin(m.rotation.y), at.z + 2 * Math.cos(m.rotation.y), m.rotation.y);
          await new Promise((go) => requestAnimationFrame(go));
          row = null;
          for (const t of scene.getObjectsByProperty('name', 'village-throng')) {
            const { data, width, height } = t.material.userData.fg.fgBook.value.image;
            for (let i = 0; i < height; i += 1) {                          // a row ends: how it stands (4), its face (6), its light, the light's colour, how its head differs from the one lent
              const o = (i * width + width - 13) * 4;
              const near = Math.hypot(data[o + 12] - at.x, data[o + 13] - at.y, data[o + 14] - at.z);
              if (!(near >= (row?.near ?? Infinity))) row = { near, w: data[o + 43], off: Math.hypot(data[o + 40] - at.x, data[o + 41] - at.y, data[o + 42] - at.z), tint: Math.max(...data.subarray(o + 44, o + 47)) };
            }
          }
        }
        (row && row.near < 0.5 && row.w > 0 && row.tint > 0.01 && row.off < 2.6 ? lit : dark).push(f.id + (row ? ' ' + [row.w, row.tint, row.off].map((v) => v.toFixed(2)).join('/') : ' not drawn'));
      }
      put(x, z, yaw);
      await window.__rest(900);
      return { lit, dark };
    });
    check('whoever carries a light is lit by it', bearers.lit.length > 0 && bearers.dark.length === 0, bearers.lit.length + ' are' + (bearers.dark.length ? '; NOT: ' + bearers.dark.join(', ') : '') + ' (' + bearers.lit.join(', ') + ')');
  }
  // And as a visitor stands on it: a spot every three metres.
  const tried = Date.now();
  const stands = await page.evaluate(({ x, z }) => {
    const { ground } = window.__village;
    const bad = [];
    let n = 0;
    for (let a = x[0]; a <= x[1]; a += 3) for (let b = z[0]; b <= z[1]; b += 3) {
      if (Math.hypot(a, b) < 16 || ground.still(a, b) < 0.31) continue;
      n += 1;
      const h = ground.height(a, b);
      window.__walk.debug().run({ from: { x: a, z: b, level: 'town', stair: false, pitch: 0 }, yaw: 0, held: [], dt: 0, frames: 0 });
      const eye = window.__walk.state().eyeY;
      if (!Number.isFinite(h) || h < -0.5 || h > 6.2 || Math.abs(eye - h - 1.6) > 0.01) bad.push(a + ',' + b + ' eye ' + eye);
    }
    return { n, bad };
  }, WHOLE);
  check('and the eye is 1.6 m over it, at a spot every 3 m', stands.n > 400 && stands.bad.length === 0, stands.n + ' spots in ' + ((Date.now() - tried) / 1000).toFixed(1) + ' s ' + stands.bad.slice(0, 4).join(' | '));
  const back = await page.evaluate(async () => {
    window.__walk.debug().run({ from: { x: -30, z: 0, level: 'town', stair: false, pitch: 0 }, yaw: Math.PI / 2, held: [], dt: 0, frames: 0 });
    await window.__rest(900);
    const { scene, camera } = window.__world.inspect();
    let room = 0;
    let ours = 0;
    scene.traverseVisible((o) => { if (!o.isMesh || !(o.layers.mask & 1)) return; let p = o; while (p.parent && p.parent !== scene) p = p.parent; if (p.name === 'village') ours += 1; else if (o.geometry.boundingSphere && o.geometry.boundingSphere.radius < 100 && p.name !== 'lights') room += 1; });
    return { room, ours, near: camera.near, blind: scene.getObjectByName('village-blind').visible };
  });
  check('round the back of the rotunda nothing of the room is drawn', back.room <= 2 && back.ours > 20 && !back.blind && back.near > 0.1, JSON.stringify(back));
  // Back to where the rest of the checks begin.
  await page.evaluate(() => window.__walk.debug().run({ from: { x: 0, z: 9, level: 'floor', stair: false, pitch: 0 }, yaw: Math.PI, held: [], dt: 0, frames: 0 }));
  await rest(page, 600);
}

const browser = await chromium.launch({ headless: true, executablePath: EXE, args: GPU });
try {
  for (const mode of flag('mode') ? [flag('mode')] : ['day', 'night']) {
    if (!args.includes('--switch')) await run(browser, mode);
    if (!TOWN_ONLY) await switches(browser, { url, mode, check });
  }
} catch (e) {
  check('it is checked to the end', false, e.message.split('\n')[0]);
} finally {
  await browser.close();
}
console.log((failed ? 'FAILED: ' + failed + ' of ' : 'passed all ') + (passed + failed) + ' checks');
if (failed) process.exitCode = 1;
