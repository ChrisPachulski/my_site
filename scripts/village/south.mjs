// The south's stands and checks: index.mjs beside this says what each entry is. The first ones are the storyboard's boards
// (world-models/town/layout.py CAMERAS). check-village.mjs asks for the forecourt's posts only; run by itself, this file asks for this
// district's: each figure and thing shows its post's title when it is faced, F opens the post, and Escape gives the spot back.
//   node scripts/village/south.mjs [--url http://127.0.0.1:5191/]
import { pathToFileURL } from 'node:url';

export const STANDS = {
  'south-side': { at: [1.4, 63], look: [0, 110], y: 3.4 },            // 08
  cardo: { at: [1, 98.5], look: [0, 140], y: 3.3 },                   // 09
  garden: { at: [1.9, 128.3], look: [16, 127.8], y: 1.45 },           // 12
  'library-shrine': { at: [-8.6, 69.6], look: [-17.6, 79.4], y: 2.9 },  // 16
  gate: { at: [1.2, 136.6], look: [-0.4, 152], y: 4.6 },              // 17
  follow: { at: [0.6, 89.2], look: [0.2, 130], y: 2.6 },              // 18
  'garden-inside': { at: [23.9, 126.0], look: [12, 129], y: 1.2 },
  dovecote: { at: [2.9, 137.6], look: [-9.6, 143], y: 5.4 },
  'street-back': { at: [0, 147], look: [0, 60], y: 6 },
  'street-mouth': { at: [-1.6, 78], look: [2, 100], y: 2.6 },
  'card-seller': { at: [0.2, 102.2], look: [-4.3, 106], y: 1.7 },
  door: { at: [0.4, 112.6], look: [-4.6, 110.2], y: 1.7 },
  draper: { at: [0.6, 131.2], look: [-4.6, 134.6], y: 1.7 },
  notices: { at: [2.6, 136.2], look: [5.6, 132.6], y: 1.5 },
  toll: { at: [-0.6, 141.4], look: [4.0, 146], y: 1.6 },
  'garden-bed': { at: [15.2, 124.7], look: [21.6, 122], y: 0.7 },
};
export const WALKS = [
  { name: 'from the door down the street to the gate, and back', from: [0, 14.6], by: [[0, 33], [8, 47], [8, 62], [0, 78], [0.2, 100], [0.2, 125], [0.3, 151.6], [0.2, 110], [0, 80], [8, 62], [8, 47], [0, 33], [0, 20]] },
  { name: 'into the garden and round its pool', from: [0.3, 128], by: [[8.4, 128], [13.2, 125.9], [18.2, 125.9], [18.2, 130.1], [13.2, 130.1], [8.4, 128]] },
  { name: 'along the west footway, past what is set out on it', from: [-2.9, 97], by: [[-2.7, 107], [-2.75, 113.6], [-2.75, 124], [-2.9, 131], [-3, 139.4]], high: 0.15 },
  { name: 'along the east footway, past the crier and the baskets', from: [3.2, 96], by: [[3.6, 101], [2.3, 103.3], [3.2, 105.4], [3.2, 114], [3.4, 121]], high: 0.15 },
  { name: 'to the bench at the end of the garden', from: [13.2, 130.1], by: [[18.4, 130.2], [18.6, 128], [23.4, 128]] },
];
export const STOPS = [
  { name: 'the portcullis', from: [0.6, 140], to: [0.6, 170], held: (s) => s.z > 151 && s.z < 152.2 },
  { name: 'a house on the street (the domus)', from: [0.6, 112.9], to: [-30, 112.9], held: (s) => s.x < -3 && s.x > -4.1 },
  { name: "the garden's pool", from: [9, 128], to: [30, 128], held: (s) => s.x < 14 },
  { name: 'the card seller\'s tray', from: [0.4, 104.1], to: [-20, 104.1], held: (s) => s.x < -2 && s.x > -3 },
  { name: 'the toll\'s table', from: [0.4, 144.75], to: [20, 144.75], held: (s) => s.x > 2 && s.x < 2.9 },
  { name: 'the auction\'s urn', from: [0.4, 120.05], to: [-20, 120.05], held: (s) => s.x < -2 && s.x > -3 },
];

async function signs(url) {
  const { chromium } = await import('@playwright/test');
  const { south } = await import('../../src/world/village/districts/south.js');
  const { postOf } = await import('../../src/world/village/posts.js');
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
  let failed = 0;
  let passed = 0;
  for (const mode of ['day', 'night']) {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    const until = (fn, arg = null, ms = 15000) => page.waitForFunction(fn, arg, { timeout: ms }).then(() => true, () => false);
    await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await until(() => document.documentElement.getAttribute('data-world') === 'live', null, 180000);
    await page.locator('.walk-enter').click();
    await until(() => window.__village?.probe().built, null, 180000);
    await page.evaluate(() => window.__village.settled());
    for (const { id, verb } of [...south.cast, ...south.things]) {
      const post = postOf(id);
      const stood = await page.evaluate((k) => {
        const place = window.__village.stand(k);
        if (!place) return false;
        const g = window.__village.ground.height;
        const [x, z] = place.at;
        window.__walk.debug().run({ from: { x, z, level: 'town', stair: false, pitch: Math.atan2(place.look.y - g(x, z) - 1.6, Math.hypot(place.look.x - x, place.look.z - z)) }, yaw: Math.atan2(x - place.look.x, z - place.look.z), held: [], dt: 0, frames: 0 });
        return true;
      }, id);
      const aimed = stood && await until(([k, word]) => window.__village.probe().line === k && (document.documentElement.getAttribute('data-walk-aim') ?? '').startsWith(word + ' '), [id, verb ?? 'read']);
      const whole = aimed && await page.evaluate(() => {
        const { scene, camera } = window.__world.inspect();
        const m = scene.getObjectByName('village-sign');
        const half = m.geometry.parameters.width / 2;
        return m.visible && [[-half, 0], [half, 0], [half, m.userData.tall], [-half, m.userData.tall]].every(([x, y]) => { const p = m.position.clone().set(x, y, 0).applyMatrix4(m.matrixWorld).project(camera); return Math.abs(p.x) <= 1 && Math.abs(p.y) <= 1 && p.z < 1; });
      });
      if (aimed) await page.keyboard.press('KeyF');
      const open = aimed && await until(([slug, title]) => window.location.pathname === '/writing/' + slug + '/' && document.querySelector('.article-modal-panel #article-title')?.textContent.trim() === title, [post.slug, post.title]);
      if (open) await page.keyboard.press('Escape');
      const back = open && await until((k) => !document.querySelector('.article-modal-panel') && window.location.hash === '#walk' && window.__village.probe().line === k, id);
      const ok = stood && aimed && whole && open && back;
      if (ok) passed += 1;
      else failed += 1;
      console.log((ok ? '  ok      ' : '  FAILED  ') + mode + ': ' + id + ' opens ' + post.slug + (ok ? '' : ' ' + JSON.stringify({ stood, aimed, whole, open, back })));
    }
    await page.close();
  }
  await browser.close();
  console.log(passed + ' passed, ' + failed + ' failed');
  process.exitCode = failed || !passed ? 1 : 0;
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  const i = process.argv.indexOf('--url');
  await signs(i < 0 ? 'http://127.0.0.1:5191/' : process.argv[i + 1]);
}
