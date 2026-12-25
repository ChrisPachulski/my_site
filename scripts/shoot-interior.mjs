// Pictures of the insides (src/world/village/interiors/), from where a visitor stands: walks into the live page in a headless
// browser against a running dev server, sets the visitor down at each stand below, waits for the inside to be in and its door
// open, and saves what the screen shows, in both registers. The frames are for a person to judge; nothing here passes or fails them.
//
//   node scripts/shoot-interior.mjs <outdir> [--url http://localhost:5261/] [--id smithy] [--only name,name] [--mode day|night]
//                                   [--size 1600x1000] [--hud] [--work id,id [--wait ms]] [--at x,z,lx,lz,y]
//
// --work: things worked (as F works them) two seconds before the picture is taken, or --wait. --at: one picture from a spot of your own.
// CHROMIUM_PATH names the browser; without it Playwright's own is used.
import { chromium } from '@playwright/test';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const out = path.resolve(args[0] && !args[0].startsWith('--') ? args[0] : 'interior-frames');
const url = flag('url', 'http://localhost:5261/');
const id = flag('id', 'smithy');
const only = flag('only')?.split(',') ?? null;
const [width, height] = flag('size', '1600x1000').split('x').map(Number);
const MODES = flag('mode') ? [flag('mode')] : ['day', 'night'];
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];

// [x, z] of the stand, [x, z] of what it looks at, and how high over the ground there.
const from = (at, look, y = 1.6, more = {}) => ({ at, look, y, ...more });
const STANDS = {
  smithy: {
    piazza: from([17.2, 47.6], [27, 43.4], 2.4),
    'piazza-near': from([21.4, 43.8], [30, 44.0], 1.9),
    front: from([23.2, 43.9], [30, 44.2], 1.8),
    doorway: from([27.0, 44.0], [34, 44.1], 1.55),
    hearth: from([32.9, 44.9], [35.3, 43.9], 1.35),
    bellows: from([33.4, 42.6], [35.2, 41.2], 0.9),
    anvil: from([31.0, 44.3], [32.0, 43.55], 0.85),
    mould: from([30.4, 46.3], [31.0, 47.75], 0.85),
    balance: from([31.3, 41.4], [29.9, 41.3], 1.25),
    north: from([31.4, 41.6], [30.6, 38.7], 1.35),
    south: from([33.4, 44.9], [30.4, 49.2], 1.3),
    'from-back': from([34.0, 42.0], [27.2, 44.6], 1.5),
    'from-corner': from([28.0, 40.0], [35.5, 46.6], 1.5),
    east: from([31.0, 44.8], [36.0, 41.6], 1.4),
    up: from([29.2, 43.0], [33.4, 45.6], 6.2),
  },
  tavern: {
    piazza: from([-17.0, 45.2], [-27, 47.0], 1.8),
    front: from([-23.2, 45.0], [-30.5, 47.3], 1.4),
    doorway: from([-26.9, 46.95], [-34, 46.95], 1.35),
    table: from([-30.0, 48.75], [-31.1, 46.9], 0.80),
    hand: from([-31.25, 49.05], [-31.05, 47.3], 0.86),
    lifted: from([-31.25, 49.05], [-31.05, 47.3], 0.90, { work: ['tavern-hand'], wait: 1500 }),
    far: from([-31.0, 44.75], [-31.05, 46.9], 0.86),
    cabinet: from([-32.45, 48.2], [-34.4, 46.95], 1.55),
    turned: from([-32.2, 47.6], [-34.4, 46.95], 1.55, { work: ['tavern-cabinet'], wait: 6500 }),
    deck: from([-31.5, 45.0], [-30.9, 43.2], 1.45),
    counter: from([-32.0, 48.6], [-32.2, 50.5], 1.25),
    jar: from([-32.2, 49.2], [-32.5, 50.4], 0.98, { work: ['tavern-jar'], wait: 2450 }),
    'from-back': from([-33.9, 45.3], [-27.2, 47.4], 1.4),
    'from-corner': from([-27.9, 44.3], [-33.8, 49.6], 1.2),
    east: from([-33.5, 48.9], [-28, 44.0], 1.2),
    up: from([-28.6, 45.6], [-32.0, 47.4], 3.8),
  },
  assay: {
    piazza: from([-17.0, 71.2], [-27, 71.6], 1.8),
    front: from([-22.6, 71.9], [-30.5, 71.2], 1.4),
    doorway: from([-26.9, 71.6], [-34, 70.6], 1.35),
    cup: from([-29.55, 71.05], [-30.95, 70.85], 1.08),
    wheel: from([-31.0, 69.0], [-30.95, 67.5], 1.55),
    ten: from([-31.0, 69.1], [-30.95, 67.5], 1.62, { work: ['assay-wheel'], wait: 2400 }),
    bench: from([-33.6, 71.9], [-32.6, 70.7], 1.05),
    pour: from([-33.75, 70.5], [-32.6, 70.95], 1.05, { work: ['assay-cup'], wait: 2000 }),
    compared: from([-33.8, 70.95], [-31.0, 70.85], 1.12, { wait: 4200 }),
    ledger: from([-30.95, 72.35], [-30.75, 73.9], 1.05),
    furnace: from([-32.7, 69.75], [-33.42, 68.4], 1.05, { work: ['assay-furnace'], wait: 1800 }),
    vials: from([-32.2, 72.6], [-34.0, 73.0], 1.2),
    judge: from([-29.3, 73.3], [-30.05, 72.4], 0.95),
    'from-back': from([-33.6, 72.0], [-27.2, 70.6], 1.4),
    'from-corner': from([-27.9, 68.7], [-33.8, 72.6], 1.2),
    up: from([-28.6, 70.2], [-32.0, 71.2], 3.8),
  },
};
const PUT = ({ at, look, y }) => {
  const g = window.__village.ground;
  const [dx, dz] = [look[0] - at[0], look[1] - at[1]];
  window.__walk.debug().run({ from: { x: at[0], z: at[1], level: 'town', stair: false, pitch: Math.atan2(g.height(...look) + y - g.height(...at) - 1.6, Math.hypot(dx, dz)) }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
};

mkdirSync(out, { recursive: true });
const own = flag('at')?.split(',').map(Number);
const shots = own ? { [flag('name', 'at')]: from([own[0], own[1]], [own[2], own[3]], own[4]) } : STANDS[id];
const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: GPU });
let bad = 0;
try {
  for (const mode of MODES) {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(e.message));
    await page.addInitScript((theme) => localStorage.setItem('display-mode', theme), mode === 'day' ? 'office-hours' : 'after-hours');
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('html[data-world="live"]', { timeout: 240000 });
    await page.locator('.walk-enter').click();
    await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 240000 });
    if (!args.includes('--soon')) await page.evaluate(() => window.__village.settled());
    if (!args.includes('--hud')) await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
    for (const [name, s] of Object.entries(shots)) {
      if ((only && !only.includes(name)) || (s.mode && s.mode !== mode)) continue;
      await page.evaluate(PUT, s);
      if (!args.includes('--before')) await page.waitForFunction((which) => { const i = window.__village.probe().interiors?.[which]; return !i || i.state === 'open' || (i.state === 'far' && i.far > 14) || (i.state === 'shut' && i.far > 12); }, id, { timeout: 120000 });
      for (const w of flag('work')?.split(',') ?? s.work ?? []) await page.evaluate((k) => window.__world.inspect().annex.village.indoors.press(k), w);
      await page.waitForTimeout(Number(flag('wait')) || (s.wait ?? 2200));
      const seen = await page.evaluate(() => window.__world.stats());
      const file = name + '-' + mode + '.png';
      await page.screenshot({ path: path.join(out, file), timeout: 180000 });
      console.log(file.padEnd(36) + String(seen.calls).padStart(5) + ' draw calls ' + String(seen.triangles).padStart(8) + ' triangles');
    }
    if (errors.length) {
      bad += 1;
      console.log('console: ' + errors.slice(0, 6).join(' | ').slice(0, 2500));
    }
    await page.close();
  }
} finally {
  await browser.close();
}
console.log('frames in ' + out);
if (bad) process.exitCode = 1;
