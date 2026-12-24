// The room's frames from where a walker stands: enters walk mode on a running dev server, stands at each place below and
// saves what the screen shows, in both registers, with each frame's draw calls and triangles. For a person to judge.
//
//   node scripts/shoot-room.mjs <outdir> [--url http://localhost:5191/] [--mode day|night] [--only name,name] [--close] [--size 1600x1000]
import { chromium } from '@playwright/test';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
const args = process.argv.slice(2);
const flag = (n, or = null) => { const i = args.indexOf('--' + n); return i < 0 ? or : args[i + 1]; };
const out = path.resolve(args[0]);
const url = flag('url', 'http://localhost:5191/');
const only = flag('only')?.split(',');
const [W, H] = flag('size', '1600x1000').split('x').map(Number);
const MODES = flag('mode') ? [flag('mode')] : ['day', 'night'];
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const from = (at, look, y = 1.6) => ({ at, look, y });
export const SHOTS = {
  enter: from([0, 10.5], [0, -13], 2.6),
  'dome-up': from([0, 2.5], [0, -1], 17),
  'north-bay': from([0, -4.5], [0, -13], 2.1),
  'bay-close': from([0.8, -9.2], [0, -13], 1.7),
  'pier-close': from([3.6, -8.7], [4.97, -12.0], 1.5),
  'pier-foot': from([4.2, -10.2], [4.97, -12.0], 0.3),
  floor: from([3, 4], [0, 0], 0),
  'floor-close': from([1.2, -1.5], [2.6, -3.2], 0),
  east: from([4, 0], [13, 0], 2.2),
  west: from([-4, 0], [-13, 0], 2.2),
  'gallery-up': from([0, 0], [-9.2, -9.2], 7.2),
  cornice: from([0, 6], [0, -13], 9.8),
  stair: from([-1.5, 6.5], [-5.2, 11.6], 2.4),
  'stair-foot': from([-2.2, 9.6], [-4.4, 12.2], 1.0),
  'door-out': from([0, 4], [0, 30], 1.9),
  'door-jamb': from([1.2, 9.5], [2.6, 12.6], 1.6),
  table: from([2.6, 3.2], [0, 0], 0.9),
  'floor-down': from([6.2, -1.6], [7.0, -2.3], -0.2),
  'door-floor': from([0.9, 10.9], [1.6, 14.6], -0.6),
};
// One stand close to each station's furniture, taken with --close (or by name, with --only). Those of a bay are given in its own
// frame: across its mouth, and in from it (below nought).
const bay = (deg, at, look, y) => {
  const [s, c] = [Math.sin((deg * Math.PI) / 180), Math.cos((deg * Math.PI) / 180)];
  const m = Math.sqrt(13 * 13 - 2.5 * 2.5);
  const world = ([x, z]) => [s * m + c * x - s * z, -c * m + s * x + c * z];
  return from(world(at), world(look), y);
};
export const CLOSE = {
  'about-close': bay(270, [0.75, -0.25], [0, -1.55], 1.15),
  'dogs-close': bay(270, [0.55, -2.2], [0, -3.35], 2.15),
  'skills-close': bay(90, [-0.35, -1.5], [-0.85, -3.1], 1.5),
  'scale-close': bay(45, [1.0, -0.2], [0, -1.95], 2.3),
  'scale-foot': bay(45, [0.9, -0.1], [0, -1.95], 0.5),
  'frames-close': bay(0, [-0.7, -2.0], [0.2, -3.5], 1.45),
  'writing-close': bay(315, [0.5, -1.4], [0.8, -3.3], 3.3),
  'contact-close': bay(135, [1.1, 0.7], [0.32, -0.9], 0.55),
  'edu-close': bay(225, [0.6, -2.1], [0, -3.5], 1.35),
  'table-top': from([3.1, 8.05], [3.4, 6.4], 0.62),
  'table-side': from([5.3, 7.9], [3.4, 6.4], 0.35),
  'chair-close': from([4.5, 8.6], [3.54, 7.48], 0.4),
  'stele-close': from([-2.9, 7.3], [-4.2, 9.0], 0.45),
  'sign-close': from([-7.2, 0.6], [-10.8, 0], 6.2),
  'graph-close': from([1.2, 6.5], [0, 12.4], 6.2),
  'sign-under': from([-7.9, 1.6], [-11.2, 0.2], 5.2),
  'console-close': from([-8.13, -2.49], [-11.76, -3.6], 5.45),
  'newel-close': from([-1.35, 9.75], [-2.25, 10.85], 1.25),
  'rail-close': from([-2.6, 9.2], [-3.45, 10.4], 1.75),
  'tread-close': from([-1.75, 11.75], [-3.5, 11.75], 0.62),
  'capital-close': from([2.2, -10.7], [2.845, -12.6], 3.92),
  'frame-close': from([0.9, -14.2], [0.55, -16.2], 2.75),
  'table-foot': from([4.7, 8.1], [3.3, 6.7], 0.3),
};
const PUT = ({ at, look, y }) => {
  const dx = look[0] - at[0]; const dz = look[1] - at[1];
  window.__walk.debug().run({ from: { x: at[0], z: at[1], level: 'floor', stair: false, pitch: Math.atan2(y - 1.6, Math.hypot(dx, dz)) }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
};
mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ headless: true, args: GPU, executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  for (const mode of MODES) {
    const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    page.setDefaultTimeout(180000);                                  // a busy machine is slow, not broken
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(e.message));
    await page.addInitScript((theme) => localStorage.setItem('display-mode', theme), mode === 'day' ? 'office-hours' : 'after-hours');
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('html[data-world="live"]', { timeout: 180000 });
    await page.locator('.walk-enter').click();
    await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
    await page.evaluate(() => window.__village.settled());
    await page.waitForTimeout(1500);
    await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
    for (const [name, s] of Object.entries(only ? { ...SHOTS, ...CLOSE } : args.includes('--close') ? CLOSE : SHOTS)) {
      if (only && !only.includes(name)) continue;
      await page.evaluate(PUT, s);
      await page.waitForTimeout(1100);
      const st = await page.evaluate(() => window.__world.stats());
      await page.screenshot({ path: path.join(out, name + '-' + mode + '.png'), timeout: 180000 });
      console.log((name + '-' + mode).padEnd(22) + String(st.calls).padStart(5) + ' calls ' + String(st.triangles).padStart(8) + ' tris');
    }
    if (errors.length) console.log('console: ' + errors.slice(0, 5).join(' | ').slice(0, 800));
    await page.close();
  }
} finally { await browser.close(); }
