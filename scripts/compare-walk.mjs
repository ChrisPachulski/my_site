// Two builds of the walk side by side: the same stands photographed from each with the clock held, and laid over each other by pixels.
// For a change that is to cost less and show the same.
//
//   node scripts/compare-walk.mjs <url before> <url after> <outdir> [--mode day|night] [--only name,name] [--size 1440x900] [--twice]
//
// Both urls are dev servers (window.__walk is not in a build). At each stand the page's clock is set to the same moment and run on by a
// fixed number of frames, so the water, the breath and the lamps are at the same point in both. What differs by more than STEP of 255 in
// some channel is counted; it prints the largest difference, how many pixels, and the box they lie in, and saves both pictures and, where
// they differ, a third with the difference brightened. The companion and its friends wander and are the one thing that need not match:
// --twice compares the first url with itself, which shows how much that is.
import { chromium } from '@playwright/test';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const [before, after] = args.includes('--twice') ? [args[0], args[0]] : args;
const out = path.resolve(args[2]);
const only = flag('only')?.split(',');
const [WIDE, HIGH] = flag('size', '1440x900').split('x').map(Number);
const STEP = 8;                                                      // of 255: under this nobody sees it
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const from = (level, at, look, y = 1.6) => ({ level, at, look, y });
const STANDS = {
  card: from('floor', [0, 6], [0, 0], 2.6),
  dome: from('floor', [0, 2.5], [0, -1], 17),
  floor: from('floor', [3, 4], [0, 0], 0),
  east: from('floor', [4, 0], [13, 0], 2.2),
  'from-card': from('floor', [0, 3.4], [0, 20], 1.6),
  steps: from('town', [0, 31.3], [0, 60], 1.8),
  piazza: from('town', [0, 40], [0, 80], 3),
  back: from('town', [-5.6, 63.6], [-0.6, 26], 9.4),
  west: from('town', [-18.6, 68.2], [-27.5, 55], 2.4),
  street: from('town', [1.6, 107.6], [-1.6, 130], 2),
};
const HELD = 600000;                                                 // ms: the moment the clock is set to
const FRAMES = 90;

function hold() {
  const real = performance.now.bind(performance);
  const raf = window.requestAnimationFrame.bind(window);
  let held = null;
  performance.now = () => held ?? real();
  window.requestAnimationFrame = (fn) => raf((t) => fn(held ?? t));
  window.__hold = async (at, frames) => {
    held = at;
    for (let i = 0; i < frames; i += 1) {
      held += 1000 / 30;
      window.__world.wake();
      await new Promise((go) => raf(go));
    }
  };
}
const put = ({ level, at, look, y }) => {
  const g = level === 'town' ? window.__village.ground.height : () => 0;
  const [dx, dz] = [look[0] - at[0], look[1] - at[1]];
  window.__walk.debug().run({ from: { x: at[0], z: at[1], level, stair: false, pitch: Math.atan2(g(...look) + y - g(...at) - 1.6, Math.hypot(dx, dz)) }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
};
// In a page of its own: both pictures' pixels, one against the other.
const differ = async ([a, b, step]) => {
  const read = async (data) => {
    const picture = await createImageBitmap(await (await fetch('data:image/png;base64,' + data)).blob());
    const c = new OffscreenCanvas(picture.width, picture.height);
    const g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(picture, 0, 0);
    return { c, g, d: g.getImageData(0, 0, c.width, c.height) };
  };
  const [p, q] = [await read(a), await read(b)];
  const seen = { most: 0, at: null, n: 0, of: p.c.width * p.c.height, sum: 0, box: [Infinity, Infinity, -Infinity, -Infinity] };
  const w = p.c.width;
  for (let i = 0; i < p.d.data.length; i += 4) {
    const d = Math.max(...[0, 1, 2].map((k) => Math.abs(p.d.data[i + k] - q.d.data[i + k])));
    const [x, y] = [(i / 4) % w, Math.floor(i / 4 / w)];
    seen.sum += d;
    if (d > seen.most) Object.assign(seen, { most: d, at: [x, y] });
    if (d > step) {
      seen.n += 1;
      seen.box = [Math.min(seen.box[0], x), Math.min(seen.box[1], y), Math.max(seen.box[2], x), Math.max(seen.box[3], y)];
    }
    for (let k = 0; k < 3; k += 1) p.d.data[i + k] = Math.min(255, 6 * Math.abs(p.d.data[i + k] - q.d.data[i + k]));
  }
  p.g.putImageData(p.d, 0, 0);
  const bytes = new Uint8Array(await (await p.c.convertToBlob()).arrayBuffer());
  let text = '';
  for (const v of bytes) text += String.fromCharCode(v);
  return { ...seen, picture: btoa(text) };
};

mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ headless: true, args: GPU, executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  const desk = await browser.newPage();
  for (const mode of flag('mode') ? [flag('mode')] : ['day', 'night']) {
    const names = Object.keys(STANDS).filter((n) => !only || only.includes(n));
    for (const [side, url] of [['before', before], ['after', after]]) {
      const page = await browser.newPage({ viewport: { width: WIDE, height: HIGH } });
      page.setDefaultTimeout(300000);                                // a busy machine is slow, not broken
      page.on('pageerror', (e) => console.log(side + ': ' + e.message));
      await page.addInitScript(hold);
      await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
      await page.goto(new URL('#walk', url).href, { waitUntil: 'commit' });
      await page.waitForFunction(() => window.__village?.probe().built);
      await page.evaluate(() => window.__village.settled());
      await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
      for (const name of names) {
        await page.evaluate(put, STANDS[name]);
        await page.evaluate(([at, n]) => window.__hold(at, n), [HELD, FRAMES]);
        await page.screenshot({ path: path.join(out, [name, mode, side].join('-') + '.png'), timeout: 300000 });
      }
      await page.close();
    }
    for (const name of names) {
      const [a, b] = ['before', 'after'].map((side) => readFileSync(path.join(out, [name, mode, side].join('-') + '.png')).toString('base64'));
      const d = await desk.evaluate(differ, [a, b, STEP]);
      if (d.n) writeFileSync(path.join(out, [name, mode, 'difference'].join('-') + '.png'), Buffer.from(d.picture, 'base64'));
      console.log((name + ', ' + mode).padEnd(18) + 'largest difference ' + String(d.most).padStart(3) + ' of 255' + (d.at ? ' at ' + d.at.join(', ') : '') + '; mean ' + (d.sum / d.of).toFixed(3) + '; over ' + STEP + ': ' + d.n + ' pixels of ' + d.of + (d.n ? ', between ' + d.box.slice(0, 2).join(', ') + ' and ' + d.box.slice(2).join(', ') : ''));
    }
  }
} finally {
  await browser.close();
}
