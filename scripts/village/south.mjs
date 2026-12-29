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
  // Who is out in the open: li- the pigeons and the people of the piazza and the street.
  'li-pigeons': { at: [6.9, 62.2], look: [9.6, 59.0], y: 0 },
  'li-pigeons-far': { at: [4.4, 65.6], look: [9.6, 59.0], y: 0.4 },
  'li-water': { at: [6.4, 57.6], look: [4.0, 55.0], y: 1.0 },
  'li-bench': { at: [-4.9, 56.6], look: [-7.5, 54.7], y: 0.7 },
  'li-reader': { at: [-4.2, 35.2], look: [-6.2, 32.1], y: 1.1 },
  'li-seller-c': { at: [10.8, 63.6], look: [13.4, 66.7], y: 1.1 },
  'li-buyer': { at: [-1.3, 107.4], look: [-3.6, 105.2], y: 0.9 },
  'li-kids': { at: [-0.2, 121], look: [0.95, 117], y: 0.6 },
  // Every place and kind of thing of the street, from where a visitor walks up to it: st- the houses and what stands before them, gt- the gate,
  // the toll and the post, gd- the garden (village-refs/census-south.md goes by these).
  'st-mouth': { at: [1.2, 74], look: [0.4, 100], y: 2.4 },
  'st-cart': { at: [1.5, 80.4], look: [3.3, 83.3], y: 0.8 },
  'st-old-olive': { at: [4.2, 77.6], look: [7.9, 81.8], y: 1.8 },
  'st-ancestors': { at: [4.0, 87.6], look: [8.6, 85.6], y: 1.1 },
  'st-library-back': { at: [-5.2, 99.4], look: [-13, 92.6], y: 3.2 },
  'st-shrine-back': { at: [5.4, 98.0], look: [14, 92.4], y: 3.2 },
  'st-jars': { at: [3.3, 98.3], look: [5, 99.6], y: 0.5 },
  'st-jars-west': { at: [-3.4, 98.6], look: [-5, 97], y: 0.5 },
  'st-shop-cards': { at: [0.4, 103.0], look: [-4.3, 103.9], y: 1.6 },
  'st-cards': { at: [-2.1, 104.3], look: [-3.62, 104.1], y: 0.9 },
  'st-slate': { at: [-2.5, 102.7], look: [-3.8, 102.92], y: 0.8 },
  'st-window-low': { at: [-1.6, 107.4], look: [-4.3, 107.1], y: 2.5 },
  'st-burrow': { at: [-1.2, 110.4], look: [-4.3, 110.5], y: 1.3 },
  'st-cradle': { at: [-2.5, 108.9], look: [-3.82, 108.25], y: 0.4 },
  'st-shop-far': { at: [0.2, 116.6], look: [-4.3, 117.3], y: 1.5 },
  'st-urn': { at: [-2.0, 120.8], look: [-3.55, 120.05], y: 1.0 },
  'st-bread': { at: [-2.4, 117.3], look: [-3.96, 118.2], y: 0.4 },
  'st-shop-w1': { at: [-0.6, 122.2], look: [-4.3, 122.9], y: 1.5 },
  'st-door-w': { at: [-1.6, 126.2], look: [-4.3, 126.6], y: 1.4 },
  'st-shop-w3': { at: [-0.2, 129.6], look: [-4.3, 130.4], y: 1.5 },
  'st-shop-draper': { at: [-0.4, 135.2], look: [-4.3, 134.1], y: 1.5 },
  'st-cloth': { at: [-2.4, 134.7], look: [-3.95, 134.1], y: 1.0 },
  'st-door-e': { at: [1.2, 101.6], look: [4.3, 102.8], y: 1.5 },
  'st-shop-e1': { at: [0.4, 105.6], look: [4.3, 106.5], y: 1.5 },
  'st-shop-e2': { at: [0.4, 111.3], look: [4.3, 110.3], y: 1.5 },
  'st-shop-e3': { at: [0.4, 114.9], look: [4.3, 114.0], y: 1.5 },
  'st-fruit': { at: [2.5, 109.4], look: [3.95, 108.2], y: 0.5 },
  'st-baskets': { at: [2.6, 111.7], look: [3.97, 112.33], y: 0.35 },
  'st-awnings': { at: [-1.4, 103.4], look: [3.2, 110], y: 2.7 },
  'st-up-west': { at: [1.6, 118.4], look: [-4.8, 110.5], y: 7.6 },
  'st-up-east': { at: [-1.8, 101.2], look: [4.8, 108.4], y: 7.6 },
  'st-lines': { at: [0.4, 98.6], look: [0, 104.4], y: 6.2 },
  'st-load': { at: [1.0, 115.0], look: [-1.2, 117.4], y: 0.8 },
  'st-road': { at: [0.5, 124.6], look: [1.3, 127.2], y: 0 },
  'st-foot': { at: [-2.5, 114.9], look: [-4.3, 113.9], y: 0.3 },
  'st-news': { at: [3.5, 122.9], look: [5.6, 122.4], y: 1.5 },
  'st-ads': { at: [3.0, 132.6], look: [5.6, 133.9], y: 1.4 },
  'st-paints': { at: [4.2, 136.9], look: [5.39, 136], y: 0.6 },
  'st-door-se': { at: [1.4, 140.4], look: [4.3, 141.8], y: 1.6 },
  'gt-near': { at: [0.8, 144.8], look: [0, 149.6], y: 3.4 },
  'gt-portcullis': { at: [0.9, 149.9], look: [0.1, 152.3], y: 1.4 },
  'gt-banner': { at: [-1.4, 142.4], look: [-6.2, 148], y: 7.4 },
  'gt-rack': { at: [-3.2, 145.2], look: [-4.95, 147.5], y: 0.9 },
  'gt-table': { at: [1.7, 145.4], look: [3.36, 144.75], y: 0.8 },
  'gt-chest': { at: [2.3, 142.3], look: [3.62, 143.35], y: 0.4 },
  'gt-bar': { at: [1.4, 147.7], look: [2.63, 146.4], y: 1.2 },
  'gt-post': { at: [-3.2, 143.4], look: [-6.8, 143], y: 1.9 },
  'gt-letters': { at: [-5.1, 142.6], look: [-7.6, 143], y: 1.5 },
  'gt-cages': { at: [-4.6, 144.3], look: [-6.16, 145], y: 0.4 },
  'gt-doves-near': { at: [-3.9, 141.8], look: [-4.75, 142.7], y: -0.35 },
  'gt-doves': { at: [-3.0, 140.0], look: [-7, 142.8], y: 6.4 },
  'gt-crier': { at: [1.5, 102.2], look: [3.05, 103.3], y: 0.6 },
  'gd-gate': { at: [2.8, 126.4], look: [6, 128], y: 1.6 },
  'gd-pool': { at: [12.0, 126.2], look: [15.7, 128], y: 0.5 },
  'gd-pergola': { at: [8.9, 129.4], look: [15.7, 127.2], y: 2.6 },
  'gd-bed': { at: [13.6, 123.6], look: [10.4, 122.6], y: 0.4 },
  'gd-bed-roses': { at: [18.0, 131.6], look: [21.0, 133.4], y: 0.6 },
  'gd-urn': { at: [8.3, 121.4], look: [6.7, 119.5], y: 0.7 },
  'gd-niche': { at: [22.4, 127.6], look: [25.2, 128], y: 1.4 },
  'gd-wall': { at: [15.4, 121.8], look: [15.9, 118.8], y: 1.4 },
  'gd-lemon': { at: [23.0, 131.0], look: [24.72, 129.62], y: 0.9 },
  'gd-back': { at: [23.0, 130.8], look: [6, 126.4], y: 1.8 },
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
  // Some of the cast are there to be seen and have nothing to ask. Whoever has a post has to be asked: one who has lost the verb is missed here.
  const all = [...south.cast, ...south.things];
  const asked = [...south.cast.filter((a) => a.verb), ...south.things];
  const expected = all.filter(({ id }) => postOf(id));
  const lost = expected.filter((a) => !asked.includes(a)).map(({ id }) => id);
  if (asked.length === expected.length && !lost.length) passed += 1;
  else failed += 1;
  console.log((asked.length === expected.length && !lost.length ? '  ok      ' : '  FAILED  ') + asked.length + ' are asked of ' + expected.length + ' who have a post' + (lost.length ? ': not ' + lost.join(', ') : '') + '; ' + (all.length - expected.length) + ' have nothing to ask');
  for (const mode of ['day', 'night']) {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    const until = (fn, arg = null, ms = 15000) => page.waitForFunction(fn, arg, { timeout: ms }).then(() => true, () => false);
    await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await until(() => document.documentElement.getAttribute('data-world') === 'live', null, 180000);
    await page.locator('.walk-enter').click();
    await until(() => window.__village?.probe().built, null, 180000);
    await page.evaluate(() => window.__village.settled());
    for (const { id, verb } of asked) {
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
      const whole = aimed && await until(() => {                      // the sign is placed as it is next drawn, a frame after the aim
        const { scene, camera } = window.__world.inspect();
        const m = scene.getObjectByName('village-sign');
        const half = m.geometry.parameters.width / 2;
        return m.visible && [[-half, 0], [half, 0], [half, m.userData.tall], [-half, m.userData.tall]].every(([x, y]) => { const p = m.position.clone().set(x, y, 0).applyMatrix4(m.matrixWorld).project(camera); return Math.abs(p.x) <= 1 && Math.abs(p.y) <= 1 && p.z < 1; });
      }, null, 2000);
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
