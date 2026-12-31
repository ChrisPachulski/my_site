// A switch of the register by a visitor who is outdoors, driven in a headless browser against a running dev server: at once after they have come out,
// again while the first is on its way, and one whose town cannot be built. The town's chunk is held back a while, so that they click into the walk
// before it has come, as on a slow line. The visitor never stands in a register without its town, and no error drops the world.
// Each check prints ok or FAILED with what it measured; the exit code is 1 if any failed.
//
//   node scripts/check-switch.mjs [--url http://127.0.0.1:5191/] [--mode day|night] [--rounds 5]
//
// It needs the dev server ('npx vite --port 5191 --strictPort'). CHROMIUM_PATH names the browser; without it Playwright's own is used.
import { chromium } from '@playwright/test';
import process from 'node:process';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const url = flag('url', 'http://127.0.0.1:5191/');
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const LATE = 2500;                                                    // ms the town's chunk is held back
const BETWEEN = [60, 250, 700, 1500, 3000];                           // ms from one switch to the next, a round each
let [passed, failed] = [0, 0];
const check = (what, ok, seen = '') => { console.log((ok ? '  ok      ' : '  FAILED  ') + what + (seen === '' ? '' : ' (' + seen + ')')); if (ok) passed += 1; else failed += 1; };

// A visitor who has just come out, by the smithy.
async function outdoors(browser, mode, without = null) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.setDefaultTimeout(120000);
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text().replace(/\s+/g, ' ').slice(0, 160)); });
  await page.route('**/src/world/village/index.js*', async (r) => { await new Promise((go) => setTimeout(go, LATE)); await r.continue(); });
  if (without) await page.route(without, (r) => r.abort());
  await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]');
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built && window.__walk?.state().on);
  await page.evaluate(() => {
    window.__walk.debug().run({ from: { x: 18, z: 47, level: 'town', stair: false, pitch: 0 }, yaw: -Math.PI / 2, held: [], dt: 0, frames: 0 });
    window.__bare = 0;                                                // frames in which they stand outdoors in a register without a town
    const look = () => { if (window.__walk?.state().on && window.__walk.state().level === 'town' && !window.__world.inspect().annex) window.__bare += 1; requestAnimationFrame(look); };
    look();
  });
  // Pressed by script: while the page's wipe runs the browser gives a pointer's click to nobody.
  const turn = (m) => page.getByRole('radio', { name: m === 'day' ? 'Office hours' : 'After hours' }).evaluate((b) => b.click());
  const state = () => page.evaluate(() => ({ world: document.documentElement.dataset.world ?? 'the page', on: !!window.__walk?.state().on, level: window.__walk?.state().level, mode: window.__world?.inspect().mode, page: localStorage.getItem('display-mode'), town: !!window.__world?.inspect().annex, bare: window.__bare }));
  // Once the register asked for last is up, and has been for two seconds.
  const settled = async (m) => {
    await page.evaluate(() => { window.__since = null; });
    await page.waitForFunction((want) => {
      if (!window.__walk?.state().on) return true;
      if (window.__world.inspect().mode !== want) window.__since = null;
      else window.__since ??= performance.now();
      return window.__since !== null && performance.now() - window.__since > 2000;
    }, m, { timeout: 40000 }).catch(() => {});
    const s = await state();
    return { ok: s.world === 'live' && s.on && s.level === 'town' && s.mode === m && s.page === (m === 'day' ? 'office-hours' : 'after-hours') && s.town && s.bare === 0 && !errors.length, said: JSON.stringify(s) + (errors.length ? ' ' + errors.join(' | ').slice(0, 300) : '') };
  };
  return { page, errors, turn, state, settled };
}

async function run(browser, mode) {
  const other = mode === 'day' ? 'night' : 'day';
  for (let i = 0; i < +flag('rounds', 5); i += 1) {
    const ms = BETWEEN[i % BETWEEN.length];
    const first = await outdoors(browser, mode);
    await first.turn(other);
    const once = await first.settled(other);
    check(mode + ' to ' + other + ' at once after coming out: its town is there', once.ok, once.ok ? '' : once.said);
    await first.turn(mode);
    const back = await first.settled(mode);
    check('  and back', back.ok, back.ok ? '' : back.said);
    await first.page.close();
    const second = await outdoors(browser, mode);
    await second.turn(other);
    await second.page.waitForTimeout(ms);
    const under = (await second.state()).mode === mode;
    await second.turn(mode);
    await second.page.waitForTimeout(ms);
    await second.turn(other);
    const again = await second.settled(other);
    check('  another visitor, back and there again, ' + ms + ' ms between' + (under ? ', the first still on its way' : ''), again.ok, again.ok ? '' : again.said);
    await second.turn(mode);
    await second.page.waitForTimeout(ms);
    await second.turn(other);
    await second.page.waitForTimeout(ms);
    await second.turn(mode);
    const last = await second.settled(mode);
    check('  and three more, with both kept', last.ok, last.ok ? '' : last.said);
    await second.page.close();
  }
  const { page, turn, state, errors } = await outdoors(browser, mode, '**/world/village/town-' + other + '.glb*');
  await turn(other);
  await page.waitForFunction((want) => window.__world?.inspect().mode === want || !window.__walk?.state().on, other, { timeout: 60000 }).catch(() => {});
  await page.waitForTimeout(6000);
  const s = await state();
  check('a town that cannot be built: the visitor is back in the room, and the world stands', s.world === 'live' && s.on && s.mode === other && s.level === 'floor' && s.bare === 0 && !errors.some((e) => /falling back/.test(e)), JSON.stringify(s) + ' ' + errors.join(' | ').slice(0, 500));
  await page.close();
}

const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: GPU });
try {
  for (const mode of flag('mode') ? [flag('mode')] : ['day', 'night']) await run(browser, mode);
} finally {
  await browser.close();
}
console.log((failed ? 'FAILED: ' + failed + ' of ' : 'passed all ') + (passed + failed) + ' checks');
if (failed) process.exitCode = 1;
