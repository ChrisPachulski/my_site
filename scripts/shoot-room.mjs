// The room's frames from where a walker stands: enters walk mode on a running dev server, stands at each place below and
// saves what the screen shows, in both registers, with each frame's draw calls and triangles. For a person to judge.
//
//   node scripts/shoot-room.mjs <outdir> [--url http://localhost:5191/] [--mode day|night] [--only name,name] [--size 1600x1000]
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
    for (const [name, s] of Object.entries(SHOTS)) {
      if (only && !only.includes(name)) continue;
      await page.evaluate(PUT, s);
      await page.waitForTimeout(1100);
      const st = await page.evaluate(() => window.__world.stats());
      await page.screenshot({ path: path.join(out, name + '-' + mode + '.png') });
      console.log((name + '-' + mode).padEnd(22) + String(st.calls).padStart(5) + ' calls ' + String(st.triangles).padStart(8) + ' tris');
    }
    if (errors.length) console.log('console: ' + errors.slice(0, 5).join(' | ').slice(0, 800));
    await page.close();
  }
} finally { await browser.close(); }
