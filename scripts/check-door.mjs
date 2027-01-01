// The door's view and the flights (src/world/doorway.js, flight.js), driven in a headless browser against a running
// server: what the page without walk mode asks for, the hand-over to the town and back, one flight a switch and
// no frames after it. Each check prints ok or FAILED with what it measured; the exit code is 1 if any failed.
//
//   node scripts/check-door.mjs [--url http://127.0.0.1:5191/] [--mode day|night]
//
// Against a dev server it runs everything; against a build ('npx vite preview') only the requests, since
// window.__world is not in one. CHROMIUM_PATH names the browser; without it Playwright's own is used.
import { chromium } from '@playwright/test';
import process from 'node:process';
import { COMING, clocked, rest, told, until as comes } from './village/clock.mjs';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const url = flag('url', 'http://127.0.0.1:5191/');
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
// The village's chunk and models, as a dev server and as a build name them.
const OF_VILLAGE = /\/world\/village\/|\/assets\/(models\/)?village-/;
const WALK = /\/world\/walk\.js|\/assets\/walk-[^/]+\.js/;
const STILL = /\/world\/door-(day|night)\.webp/;

let DEV = false;                                                     // whether the server is a dev server, which has window.__world
let passed = 0;
let failed = 0;
function check(what, ok, seen = '') {
  if (ok) passed += 1;
  else failed += 1;
  console.log((ok ? '  ok      ' : '  FAILED  ') + what + (seen === '' ? '' : ' (' + seen + ')'));
  if (!ok) for (const line of told()) console.log('          ' + line);
}

async function run(browser, mode) {
  console.log(mode);
  const page = await clocked(await browser.newPage({ viewport: { width: 1440, height: 900 } }));
  const other = mode === 'day' ? 'night' : 'day';
  const asked = [];
  const errors = [];
  page.on('request', (r) => asked.push(new URL(r.url()).pathname));
  page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
  // As a visitor who saves data: the town is then not built ahead (World.jsx), and all below is of the first entry. ahead() is of the others.
  await page.addInitScript(() => Object.defineProperty(navigator, 'connection', { configurable: true, value: { saveData: true } }));
  const until = (fn, arg = null, ms = 60000) => comes(page, fn, arg, ms);
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => document.documentElement.getAttribute('data-world') === 'live', null, { timeout: COMING });
  await page.evaluate(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += 500) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } window.scrollTo(0, 0); });
  await rest(page, 3000);
  const of = (re) => asked.filter((p) => re.test(p));
  check('the page read from top to bottom asks for nothing of the village', of(OF_VILLAGE).length === 0, asked.length + ' requests, ' + of(OF_VILLAGE).length + ' of them the village\'s');
  check('nor for walk mode', of(WALK).length === 0);
  check('it asks for one still for the door, this register\'s', of(STILL).length === 1 && of(STILL)[0].includes('door-' + mode), of(STILL).join(' '));
  const label = (m) => (m === 'day' ? 'Office hours' : 'After hours');
  const change = async (m) => {
    const it = page.getByRole('radio', { name: label(m) });
    await it.hover({ force: true });
    await rest(page, 400);
    await it.click({ force: true });
  };
  DEV = await page.evaluate(() => !!window.__world);
  if (!DEV) {
    await change(other);
    await rest(page, 6000);
    check('a switch asks for the other still and nothing of the village', of(STILL).length === 2 && of(OF_VILLAGE).length === 0, of(STILL).join(' '));
    check('no console error, no fallback', errors.length === 0, errors.join(' | ').slice(0, 400) || '0');
    await page.close();
    return;
  }

  const door = () => page.evaluate(() => { const g = window.__world.inspect().scene.getObjectByName('doorway'); return g ? { shown: g.visible ? g.children[0].material.uniforms.shown.value : 0 } : null; });
  check('the door shows it', (await door())?.shown === 1, JSON.stringify(await door()));
  const rate = (ms) => page.evaluate(async (t) => { const a = window.__world.stats().frames; const t0 = performance.now(); await new Promise((r) => setTimeout(r, t)); return ((window.__world.stats().frames - a) * 1000) / (performance.now() - t0); }, ms);
  const still = await rate(3000);
  check('at rest only the breath draws', still <= 13, still.toFixed(1) + ' a second');

  // Each switch, there and back: a flight comes, goes, and leaves the room as it was.
  for (const next of [other, mode]) {
    await page.evaluate(() => {
      window.__seen = { came: 0, up: false, from: 0, to: 0 };
      window.__off?.();
      window.__off = window.__world.on('frame', () => { const on = !!window.__world.inspect().scene?.getObjectByName('crossing'); const s = window.__seen; if (on && !s.up) { s.came += 1; s.from = performance.now(); } if (!on && s.up) s.to = performance.now(); s.up = on; });
    });
    await change(next);
    const came = await until((m) => window.__world.inspect().mode === m && window.__seen.came > 0 && !window.__seen.up, next, 90000);
    await rest(page, 400);
    const seen = await page.evaluate(() => window.__seen);
    check('the switch to ' + next + ' brings one flight, which ends', came && seen.came === 1, seen.came + ' in ' + Math.round(seen.to - seen.from) + ' ms');
    const after = await rate(3000);
    check('  and then only the breath draws', after <= 13, after.toFixed(1) + ' a second');
    check('  the door shows its town', (await door())?.shown === 1);
  }
  check('both switches asked for nothing of the village', of(OF_VILLAGE).length === 0);
  check('no still is fetched for a register that has not been reached for', of(STILL).length <= 3, of(STILL).length + ' requests');

  // Into walk mode: the still stays until the town stands, then gives way; on leaving it is back.
  await page.evaluate(() => {
    window.__gap = [];
    window.__world.on('frame', () => { const { scene, annex } = window.__world.inspect(); const g = scene?.getObjectByName('doorway'); window.__gap.push([performance.now(), g?.visible ? g.children[0].material.uniforms.shown.value : 0, !!annex && annex.group.visible]); });
  });
  await page.locator('.walk-enter').click();
  await until(() => window.__village?.probe().built, null, 180000);
  await until(() => { const g = window.__world.inspect().scene.getObjectByName('doorway'); return !g.visible; }, null, 20000);
  // The town is drawn only while the door is in the frame: turn to it.
  await page.evaluate(() => window.__walk.debug().run({ from: { x: 0, z: 4, level: 'floor', stair: false, pitch: 0 }, yaw: Math.PI, held: [], dt: 0, frames: 0 }));
  await rest(page, 800);
  const gone = await page.evaluate(() => { const { scene, annex } = window.__world.inspect(); return { still: scene.getObjectByName('doorway').visible, town: annex.group.visible }; });
  check('in walk mode the town takes its place', !gone.still && gone.town, JSON.stringify(gone));
  // The lamps the engine burns before the town has come (engine.js PORCH) are the town's that reach into the door's passage, one for one.
  const lamps = await page.evaluate(async () => {
    const { PORCH } = await import('/src/world/engine.js');
    const { annex, mode } = window.__world.inspect();
    const say = (color, candela, distance, at) => [color, candela, distance, ...at.map((v) => +v.toFixed(2))].join(' ');
    const town = annex.lights.filter((l) => Math.hypot(Math.max(0, Math.abs(l.pos.x) - 2.5), Math.max(0, l.pos.y - 4.2), Math.max(0, l.pos.z - 19)) < l.distance).map((l) => say(l.color, l.candela, l.distance, l.pos.toArray()));
    return { town: town.sort(), ours: (mode === 'night' ? PORCH : []).map((l) => say(...l)).sort() };
  });
  check('the passage is lit the same before the town stands as after', JSON.stringify(lamps.town) === JSON.stringify(lamps.ours), lamps.town.join(' | ') || 'no lamp by day');
  const steps = await page.evaluate(() => window.__gap);
  const fade = steps.filter(([, k]) => k > 0 && k < 1).length;
  check('by a fade', fade > 0, fade + ' frames between');
  check('the still never went before there was a town', !steps.some(([, k], i) => k < 1 && i > 0 && !steps.slice(i).some((s) => s[2])));
  await page.locator('.walk-exit').click();
  await rest(page, 1600);
  check('back on the page the door shows the still again', (await door()).shown === 1);
  const end = await rate(3000);
  check('and only the breath draws', end <= 13, end.toFixed(1) + ' a second');
  check('no console error, no fallback', errors.length === 0, errors.join(' | ').slice(0, 400) || '0');
  await page.close();
}

// Anybody else: the town is built while the page is read, and the door is open when they come to walk.
async function ahead(browser, mode) {
  console.log(mode + ', built ahead');
  const page = await clocked(await browser.newPage({ viewport: { width: 1440, height: 900 } }));
  const asked = [];
  const errors = [];
  page.on('request', (r) => { if (OF_VILLAGE.test(new URL(r.url()).pathname)) asked.push(r.url()); });
  page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
  await page.addInitScript(() => performance.setResourceTimingBufferSize(5000));      // a dev server's modules alone fill the usual 250
  await page.addInitScript(() => new MutationObserver((_, o) => { if (document.documentElement?.getAttribute('data-world') === 'live') { window.__up = performance.now(); o.disconnect(); } }).observe(document, { subtree: true, childList: true, attributes: true }));
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => window.__up, null, { timeout: COMING });
  // By the clock down to where the hand comes on the button: the engine counts a hand's rest by it, and left longer alone it would finish the town.
  // Its files come and its pieces are laid meanwhile, but what holds the card, and with it the page, waits for a hand to rest (engine.js, HANDS_OFF_MS).
  for (let i = 0; i < 100; i += 1) {
    await page.mouse.move(400 + 200 * Math.sin(i / 9), 420 + 120 * Math.cos(i / 7));
    await page.waitForTimeout(60);
  }
  const busy = await page.evaluate(() => !!window.__world.inspect().annex);
  const models = await page.evaluate(() => performance.getEntriesByType('resource').filter((r) => /world\/village\/.*\.glb/.test(r.name)).map((r) => r.startTime >= window.__up));
  check('no model of the village is asked for before the room is up', models.length > 0 && models.every(Boolean), models.filter((after) => !after).length + ' of ' + models.length + ' before');
  check('while a hand moves over the page its files come and the town does not', asked.length > 0 && !busy, asked.length + ' requests');
  // Once it rests the small things of it are drawn for the card; what holds the card longest goes one at a time, each after two seconds' rest (engine.js, REST_MS).
  await page.waitForTimeout(4000);
  check('while the page is read the last of it waits', !(await page.evaluate(() => !!window.__world.inspect().annex)));
  // The page scrolled under a hand that rests is no hand on the button, though the button passes beneath it.
  const button = await page.locator('.walk-enter').boundingBox();
  const middle = [button.x + button.width / 2, button.y + button.height / 2];
  await page.mouse.move(middle[0], middle[1] - 120);
  await page.evaluate(() => document.addEventListener('pointerover', (e) => { if (e.target.closest?.('.walk-enter')) window.__under = true; }));
  await page.mouse.wheel(0, 120);
  const under = await page.waitForFunction(() => window.__under, null, { timeout: 5000 }).then(() => true, () => false);
  await page.waitForTimeout(3000);                                    // a hurried town stands within two
  check('a scroll that brings the walk button under a resting hand hurries nothing', under && !(await page.evaluate(() => !!window.__world.inspect().annex)), under ? '' : 'the button never came under it');
  await page.mouse.wheel(0, -120);
  await rest(page, 400);
  await page.locator('.walk-enter').hover();
  const built = await comes(page, () => window.__world?.inspect().annex, null, 180000);
  check('a hand on the walk button finishes the town, with nobody walking yet', built && !(await page.evaluate(() => document.documentElement.hasAttribute('data-walk'))));
  await rest(page, 1500);
  const seen = await page.evaluate(async () => { const a = window.__world.stats().frames; const t0 = performance.now(); await new Promise((r) => setTimeout(r, 3000)); const { scene, annex } = window.__world.inspect(); return { rate: ((window.__world.stats().frames - a) * 1000) / (performance.now() - t0), town: annex.group.visible, still: scene.getObjectByName('doorway').visible }; });
  check('the page does not draw it: the door keeps its still, and only the breath draws', !seen.town && seen.still && seen.rate <= 13, JSON.stringify(seen));
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => document.documentElement.getAttribute('data-walk') === 'on');
  const at = await page.evaluate(() => window.__walk.debug().run({ from: { x: 0, z: 11, level: 'floor', stair: false }, yaw: Math.PI, held: ['KeyW'], dt: 0.016, frames: 240 }).ends.at(-1)[1]);
  check('the visitor walks straight out through the door', at > 20, 'z ' + at.toFixed(1));
  check('no console error, no fallback', errors.length === 0, errors.join(' | ').slice(0, 400) || '0');
  await page.close();
}

// And who only reads finds it finished: nobody touches the page, and the door is open before anybody reaches for the button.
async function alone(browser, mode) {
  console.log(mode + ', left alone');
  const page = await clocked(await browser.newPage({ viewport: { width: 1440, height: 900 } }));
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => document.documentElement.getAttribute('data-world') === 'live', null, { timeout: COMING });
  const from = Date.now();
  const built = await comes(page, () => window.__world?.inspect().annex, null, 60000);
  check('the town is finished beside a page nobody touches', built && !(await page.evaluate(() => document.documentElement.hasAttribute('data-walk'))), ((Date.now() - from) / 1000).toFixed(1) + ' s after the page');
  check('no console error, no fallback', errors.length === 0, errors.join(' | ').slice(0, 400) || '0');
  await page.close();
}

const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: GPU });
try {
  for (const mode of flag('mode') ? [flag('mode')] : ['day', 'night']) {
    await run(browser, mode);
    if (DEV) await ahead(browser, mode);
    if (DEV) await alone(browser, mode);
  }
} catch (e) {
  check('it is checked to the end', false, e.message.split('\n')[0]);
} finally {
  await browser.close();
}
console.log((failed ? 'FAILED: ' + failed + ' of ' : 'passed all ') + (passed + failed) + ' checks');
if (failed) process.exitCode = 1;
