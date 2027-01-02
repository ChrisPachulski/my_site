// Does whoever turns quickly find the town whole at the edge of the picture, in the very frame? From inside a worktree, its dev server up:
//   DEV=<address> node world-models/town/near/check-edge.mjs [--mode day|night]
// At each place the visitor turns once round, 9 degrees a frame. What the frame drew of each of the town's meshes, piece by piece, is held against what it draws of them when that view has stood for two frames more:
// a piece that comes only then was missing. Until 2 January 2027 the pieces were chosen by the camera of the frame before (engine.js), and the bronze line ended in a cut.
// Exit 1: pieces came late; 2: nothing was compared.
import { chromium } from '@playwright/test';
import process from 'node:process';

const more = process.argv.slice(2);
const MODE = more.includes('--mode') ? more[more.indexOf('--mode') + 1] : 'day';
if (!process.env.DEV) { console.error('DEV=<address> check-edge.mjs'); process.exit(2); }
const PLACES = [[3.9, 43.5], [-1, 43.5], [0, 70], [-16, 72], [1, 100], [44, 14]];
const STEP = Math.PI / 20;

const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
let [turns, late] = [0, 0];
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  page.setDefaultTimeout(240000);
  page.on('pageerror', (e) => console.log('PAGE', e.message));
  await page.addInitScript((m) => localStorage.setItem('display-mode', m), MODE === 'day' ? 'office-hours' : 'after-hours');
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]');
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built);
  await page.evaluate(() => window.__village.settled());
  await page.waitForFunction(() => window.__village.probe().landed.length >= 3);
  await page.waitForTimeout(3000);
  for (const at of PLACES) {
    const got = await page.evaluate(async ([[x, z], step]) => {
      if (!window.__village.ground.outside(x, z) || window.__village.ground.clear(x, z) < 0.31) return null;
      const frame = () => new Promise((go) => { window.__world.wake(); requestAnimationFrame(() => go()); });
      const look = (yaw) => window.__walk.debug().run({ from: { x, z, level: 'town', stair: false, pitch: 0 }, yaw, held: [], dt: 0, frames: 0 });
      const { scene } = window.__world.inspect();
      const drawn = () => { const all = new Map(); scene.traverse((o) => { if (!o.userData.sort || !o.isBatchedMesh) return; let n = 0; if (o.visible) for (let i = 0; i < o._multiDrawCount; i += 1) n += o._multiDrawCounts[i]; all.set(o, n); }); return all; };
      // what a frame was drawn with is read as its crowd is drawn: afterwards the page may have made another
      let [seen, told] = [null, null];
      const crowd = []; scene.traverse((o) => { if (o.name === 'village-throng') crowd.push(o); });
      const own = crowd.map((o) => o.onBeforeRender);
      crowd.forEach((o, i) => { o.onBeforeRender = function (r, s, c) { const e = c.matrixWorld.elements; told = Math.atan2(e[8], e[10]); seen = drawn(); return own[i].call(this, r, s, c); }; });
      const out = [];
      look(0); for (let i = 0; i < 20; i += 1) await frame();
      for (let k = 1; k <= 40; k += 1) {
        const yaw = k * step; look(yaw); seen = null;
        for (let i = 0; i < 5 && !(seen && Math.abs(Math.sin((told - yaw) / 2)) < 0.01); i += 1) { seen = null; await frame(); }
        const first = seen; await frame(); await frame(); const then = seen;
        if (!first || !then) continue;
        let n = 0; const who = []; for (const [o, many] of then) { const more_ = (many - (first.get(o) ?? 0)) / 3; if (more_ > 0) { n += more_; who.push((o.name || o.userData.sort) + ' ' + Math.round(more_)); } }
        out.push([Math.round(n), k, who]);
      }
      crowd.forEach((o, i) => { o.onBeforeRender = own[i]; });
      return out;
    }, [at, STEP]);
    if (!got) { console.log('NOT CHECKED ' + at + ': nobody can stand there'); continue; }
    const bad = got.filter(([n]) => n > 0);
    turns += got.length; late += bad.length;
    console.log((bad.length ? 'LATE ' : 'ok   ') + at + ': ' + got.length + ' turns, pieces missing at first in ' + bad.length + (bad.length ? ', up to ' + Math.max(...bad.map(([n]) => n)) + ' triangles; the first at turn ' + bad[0][1] + ': ' + bad[0][2].join(', ') : ''));
  }
} finally { await browser.close(); }
console.log((!turns ? 'NOT RUN' : late ? 'FAILED' : 'PASSED') + ' check-edge, ' + MODE + ': ' + turns + ' turns of 9 degrees in a frame, ' + late + ' with pieces of the town missing at first');
process.exit(!turns ? 2 : late ? 1 : 0);
