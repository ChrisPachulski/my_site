// The town's sound (src/world/village/sound.js), driven in a headless browser against a running dev server: that nothing of it is fetched or made before a visitor
// asks for it, not while the town is made ahead either, nor for one who left it on last time; then the button, the register's own files, how a sound grows, moves and
// dulls, how loud it all is at ten stands, a hidden tab, a switch of the register, and leaving. What it sounds like it cannot say.
// Each check prints ok or FAILED with what it measured; the exit code is 1 if any failed.
//
//   node scripts/check-sound.mjs [--url http://127.0.0.1:5191/] [--mode day|night]
//
// It needs the dev server ('npx vite --port 5191 --strictPort') and a browser that plays AAC, as Playwright's own Chromium does; CHROMIUM_PATH names another.
import { chromium } from '@playwright/test';
import process from 'node:process';
import { HEARD, SOUNDS } from '../src/world/village/sound.js';
import { COMING, clocked, rest, told, until as comes } from './village/clock.mjs';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const url = flag('url', 'http://127.0.0.1:5191/');
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const SOUND = /\/world\/village\/sound\/([^/]+)\.m4a/;
const MODEL = /\/world\/village\/[^/]+\.glb/;
const files = (mode) => Object.keys(SOUNDS).filter((name) => SOUNDS[name].modes.includes(mode)).sort();
const STEADY = Object.keys(SOUNDS).filter((name) => SOUNDS[name].loop);
// Where it is listened to: [what is there, x, z].
const STANDS = [['the fountain', 0, 48.6], ['the stalls', -13, 47], ['the smithy', 20, 46], ['the tavern\'s door', -23, 45], ['the oven', 21, 65], ['the street', 0, 120], ['the gate', 0, 147], ['the garden', 12, 128], ['the fold', -40, 20], ['the porch', 0, 28]];

let passed = 0;
let failed = 0;
function check(what, ok, seen = '') {
  if (ok) passed += 1;
  else failed += 1;
  console.log((ok ? '  ok      ' : '  FAILED  ') + what + (seen === '' ? '' : ' (' + seen + ')'));
  if (!ok) for (const line of told()) console.log('          ' + line);
}

// In the page, before anything of it: how many AudioContexts are made, and an ear at the end of the first.
function ears([mode, kept]) {
  if (!localStorage.getItem('display-mode')) localStorage.setItem('display-mode', mode === 'day' ? 'office-hours' : 'after-hours');
  if (kept) localStorage.setItem('town-sound', 'on');
  window.__made = 0;
  const Real = window.AudioContext;
  window.AudioContext = class extends Real { constructor(...a) { super(...a); window.__made += 1; window.__ctx = this; } };
  const connect = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (to, ...more) {
    if (to instanceof AudioDestinationNode && !window.__ears) {
      const split = this.context.createChannelSplitter(2);
      connect.call(this, split);
      window.__ears = [0, 1].map((k) => { const a = this.context.createAnalyser(); a.fftSize = 16384; connect.call(split, a, k); return a; });
    }
    return connect.call(this, to, ...more);
  };
  // look() called every so many ms, for so long.
  window.__watch = (ms, every, look) => new Promise((done) => { const timer = setInterval(look, every); setTimeout(() => { clearInterval(timer); done(); }, ms); });
  window.__ear = async (ms) => {                                      // left and right, dBFS, and the highest peak
    const sum = [0, 0];
    let [peak, n] = [0, 0];
    await window.__watch(ms, 300, () => {
      n += 1;
      window.__ears.forEach((a, k) => { const b = new Float32Array(a.fftSize); a.getFloatTimeDomainData(b); for (const v of b) { sum[k] += (v * v) / b.length; peak = Math.max(peak, Math.abs(v)); } });
    });
    const [l, r] = sum.map((s) => 10 * Math.log10(s / Math.max(n, 1) + 1e-12));
    return { l, r, peak };
  };
}

async function visit(browser, mode, kept = false) {
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await clocked(await context.newPage());
  const [asked, errors, models] = [[], [], []];
  page.on('request', (r) => { const name = SOUND.exec(r.url())?.[1]; if (name) asked.push(name); if (MODEL.test(r.url())) models.push(r.url()); });
  page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text()); });
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript(ears, [mode, kept]);
  const until = (fn, arg = null, ms = 60000) => comes(page, fn, arg, ms);
  const none = async () => ({ files: asked.length, contexts: await page.evaluate(() => window.__made) });
  const live = () => page.waitForFunction(() => document.documentElement.getAttribute('data-world') === 'live', null, { timeout: COMING }).then(() => true, () => false);
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  if (!(await live())) throw new Error('the room never came up');
  return { context, page, asked, errors, models, until, none, live };
}
const nothing = (n) => n.files === 0 && n.contexts === 0;
const said = (n) => n.files + ' files, ' + n.contexts + ' contexts';

// The town made ahead of a walk (engine.js): its files come while the page is read, the last of it when somebody reaches for the button. kept: sound left on last time.
async function ahead(browser, mode, kept) {
  const { context, page, models, until, none } = await visit(browser, mode, kept);
  await page.mouse.move(700, 500);
  await page.keyboard.press('Shift');                                 // a hand on the page: from here on a browser would let a sound start
  await rest(page, 12000);
  const [came, before] = [models.length, await none()];
  await page.locator('.walk-enter').hover();
  const built = await until(() => !!window.__world.inspect().annex, null, 180000);
  await page.keyboard.press('Shift');
  await rest(page, 3000);
  const n = await none();
  const walking = await page.evaluate(() => document.documentElement.hasAttribute('data-walk'));
  check('made ahead, sound left ' + (kept ? 'on' : 'off') + ' last time: the town stands, nobody walks, and there is nothing of sound', came > 0 && built && !walking && nothing(before) && nothing(n), came + ' models, ' + said(n) + (built ? '' : ', the town did not come'));
  await context.close();
}

async function run(browser, mode) {
  console.log(mode);
  const other = mode === 'day' ? 'night' : 'day';
  const { context, page, asked, errors, until, none, live } = await visit(browser, mode);
  let nudge = 0;
  const nudges = setInterval(() => { nudge = 1 - nudge; page.mouse.move(700 + nudge, 500).catch(() => {}); }, 9000);      // a page nobody touches sleeps after a minute, and is silent
  const put = (x, z, yaw, level = 'town') => page.evaluate(([px, pz, y, l]) => { window.__walk.debug().run({ from: { x: px, z: pz, level: l, stair: false, pitch: 0 }, yaw: y, held: [], dt: 0, frames: 0 }); }, [x, z, yaw, level]);
  const probe = () => page.evaluate(() => window.__village.probe().sound);
  // The fountain, heard from there.
  const from = async (x, z, yaw, level) => { await put(x, z, yaw, level); await rest(page, 3000); return (await probe()).voices.find((v) => v.name === 'fountain' && !v.over); };
  const button = page.getByRole('button', { name: 'Town sound' });
  const pressed = async () => (await button.getAttribute('aria-pressed')) === 'true';
  const state = (s) => until((want) => window.__ctx?.state === want, s, 5000);
  const walk = async () => { await page.locator('.walk-enter').click(); return until(() => !!window.__village && !!window.__walk?.state().on, null, 240000); };

  if (!(await walk())) throw new Error('the town never came');
  await page.evaluate(() => window.__village.settled());
  await put(0, 45, 0);
  await rest(page, 3000);
  const before = await none();
  check('outdoors, before the button, there is nothing of sound', nothing(before), said(before));
  check('the button says it is off', !(await pressed()) && /off/i.test(await button.innerText()));
  await button.focus();
  await page.keyboard.press('Enter');
  check('Enter on it, and it says it is on', (await pressed()) && /on$/i.test((await button.innerText()).trim()));
  const all = await until((n) => Object.values(window.__village.probe().sound.files).filter((d) => d > 0).length === n, files(mode).length, 20000);
  check('it asks for this register\'s files, once each, and no other', JSON.stringify([...asked].sort()) === JSON.stringify(files(mode)), asked.length + ' of ' + files(mode).length);
  check('all of them play, in one context', all && (await probe()).context === 'running' && (await none()).contexts === 1);

  const far = await from(0, 34, Math.PI);
  const near = await from(0, 48.6, Math.PI);
  check('the fountain grows as one walks to it', far?.level > 0 && near?.level > 2 * far.level, far?.level.toFixed(3) + ', then ' + near?.level.toFixed(3));
  const west = await from(0, 48.6, Math.PI / 2);
  const east = await from(0, 48.6, -Math.PI / 2);
  check('and moves over as one turns: on the left facing west, on the right facing east', west?.pan < -0.5 && east?.pan > 0.5, west?.pan.toFixed(2) + ', ' + east?.pan.toFixed(2));
  for (const [what, x, z] of STANDS) {
    await from(x, z, 0);
    const { l, r, peak } = await page.evaluate(() => window.__ear(3000));
    check('at ' + what + ' something is heard, and nothing clips', Math.max(l, r) > -60 && peak < 1, l.toFixed(0) + ' and ' + r.toFixed(0) + ' dB, peak ' + peak.toFixed(2) + ': ' + [...new Set((await probe()).voices.map((v) => v.name))].join(' '));
  }

  await put(20, 44, -Math.PI / 2);
  const open = await until(() => window.__village.probe().interiors.smithy.state === 'open', null, 40000);
  const outside = await from(20, 44, -Math.PI / 2);
  const inside = await from(31, 45.5, -Math.PI / 2);
  check('in the smithy the town is duller and lower', open && inside?.cut < 0.3 * outside?.cut && inside.level < outside.level, Math.round(outside?.cut) + ' Hz, then ' + Math.round(inside?.cut));
  const rotunda = await from(0, 8, Math.PI, 'floor');
  check('and in the rotunda', !rotunda || rotunda.cut < 2000, rotunda ? Math.round(rotunda.cut) + ' Hz' : 'out of reach');

  // What is heard is what is seen: the smith, seldom, at a blow; the dragon each time it breathes out. Both are looked at frame by frame, as sound.js does.
  const [who, x, z, yaw, secs, how] = mode === 'day' ? ['smith', 18, 47, -Math.PI / 2, 2 * HEARD.smith.every[1], 'strikes'] : ['dragon', 0, 48, 0, 50, 'breathes out'];
  await put(x, z, yaw);
  const seen = await page.evaluate(async ([name, ms, steady]) => {
    const { makeBlows } = await import('/src/world/village/sound.js');
    const [starts, does, twice, kinds] = [[], [], new Set(), new Set()];
    const blows = makeBlows();
    let was = false;
    let [breath, out, last] = [0, false, performance.now()];
    const off = window.__world.on('frame', () => {
      const t = performance.now();
      const { scene, annex } = window.__world.inspect();
      if (name === 'smith') { if (blows(annex.village.figures.find((f) => f.id === name).turns, Math.min(0.2, (t - last) / 1000))) does.push(t / 1000); } else {
        const now = scene.getObjectByName(name).material.uniforms.dgBreath.value;
        if (breath > 0.97 && now < breath && !out) { out = true; does.push(t / 1000); }
        if (now < 0.5) out = false;
        breath = now;
      }
      last = t;
    });
    await window.__watch(ms, 50, () => {
      const now = window.__village.probe().sound.voices.filter((v) => !v.over && !steady.includes(v.name)).map((v) => v.name);
      now.forEach((k, i) => { kinds.add(k); if (now.indexOf(k) !== i) twice.add(k); });
      if (now.includes(name) && !was) starts.push(performance.now() / 1000);
      was = now.includes(name);
    });
    off();
    const from = performance.now() / 1000 - ms / 1000 + 1;
    return { starts: starts.filter((t) => t > from), does, twice: [...twice], kinds: kinds.size };
  }, [who, secs * 1000, STEADY]);
  const apart = seen.starts.map((t) => Math.min(99, ...seen.does.map((d) => Math.abs(t - d))));
  const often = mode === 'day' ? seen.starts.length >= 1 && seen.starts.length <= 6 : seen.starts.length >= seen.does.length - 1;
  check('the ' + who + ' is heard as it ' + how + ', and at no other time', often && apart.every((d) => d < 0.4), 'in ' + secs + ' s seen ' + seen.does.length + ' times, heard ' + seen.starts.length + ', ' + apart.map((d) => d.toFixed(2)).join(' ') + ' s from it');
  check('no single sound is heard twice at once', seen.kinds > 0 && !seen.twice.length, seen.kinds + ' of them heard' + (seen.twice.length ? ', twice: ' + seen.twice.join(' ') : ''));

  const hide = (h) => page.evaluate((q) => { Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => (q ? 'hidden' : 'visible') }); document.dispatchEvent(new Event('visibilitychange')); }, h);
  await hide(true);
  check('a hidden tab stops it', await state('suspended'));
  await hide(false);
  check('and it comes back', await state('running'));

  const [was, more] = [asked.length, files(other).filter((name) => !files(mode).includes(name))];
  await page.getByRole('radio', { name: other === 'day' ? 'Office hours' : 'After hours' }).click({ force: true });
  const turned = await until((m) => window.__village.probe().sound.mode === m && window.__village.probe().sound.voices.some((v) => v.mode === m), other, 240000);
  check('a switch of the register asks for the other\'s files alone', turned && JSON.stringify(asked.slice(was).sort()) === JSON.stringify(more), asked.length - was + ' of ' + more.length);
  await rest(page, 3500);
  const { voices } = await probe();
  check('and the first one\'s sounds are gone', voices.length > 0 && voices.every((v) => v.mode === other), voices.length + ' heard');

  await page.keyboard.press('KeyM');
  check('M turns it off', !(await pressed()) && (await state('suspended')));
  await page.keyboard.press('KeyM');
  check('and on', (await pressed()) && (await state('running')));
  await page.locator('.walk-exit').click();
  check('leaving the walk stops it', await state('suspended'));
  check('no console error, no fallback', errors.length === 0, errors.join(' | ').slice(0, 400) || '0');
  await page.reload({ waitUntil: 'domcontentloaded' });
  await live();
  await walk();
  check('the next visit\'s walk has it on', (await pressed()) && (await until(() => window.__village.probe().sound.up)));
  clearInterval(nudges);
  await context.close();
  for (const kept of [false, true]) await ahead(browser, mode, kept);
}

const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: GPU });
try {
  for (const mode of flag('mode') ? [flag('mode')] : ['day', 'night']) await run(browser, mode);
} catch (e) {
  check('it is checked to the end', false, e.message.split('\n')[0]);
} finally {
  await browser.close();
}
console.log((failed ? 'FAILED: ' + failed + ' of ' : 'passed all ') + (passed + failed) + ' checks');
if (failed || !passed) process.exitCode = 1;
