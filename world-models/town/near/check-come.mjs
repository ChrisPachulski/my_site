// Does somebody met close by come whatever happens to their files? DEV=<address> node world-models/town/near/check-come.mjs [WHO]
// A file that fails once; one that never comes (given up after 3 s here); and the town put away and built again by the switch of office hours, there and back, twice.
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const [who = 'talk-a'] = process.argv.slice(2);
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
let failed = 0;
// They alone are met close by: with less patience the neighbours too take longer than it on a busy machine, and what the page said of them was once counted here (7 for 1).
const alone = (p) => p.route('**/src/world/village/index.js*', async (r) => { const res = await r.fetch(); const was = await res.text(); const body = was.replace(/const NEAR = new Set\([^;]*\);/, () => 'const NEAR = new Set(' + JSON.stringify([who]) + ');'); say(body !== was, 'they alone'); await r.fulfill({ response: res, body }); });
const say = (ok, what) => { if (!ok) failed += 1; console.log(ok ? 'ok  ' : 'FAIL', what); };
async function entered(prepare = () => {}) {
  const page = await browser.newPage({ viewport: { width: 1200, height: 800 } });
  page.warned = [];
  page.heard = [];
  page.on('console', (m) => { if (/warn|error/.test(m.type())) page.heard.push(m.text()); });
  page.on('console', (m) => { if (/nobody nearer/.test(m.text())) page.warned.push(m.text()); });
  page.on('pageerror', (e) => say(false, 'the page: ' + e.message));
  await prepare(page);
  await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  for (let go = 0; ; go += 1) {
    try { await page.waitForSelector('html[data-world="live"]', { timeout: 50000 }); break; } catch (e) { console.log('not live, try', go, page.heard.slice(0, 5).join(' | ').slice(0, 600)); if (go > 3) throw e; await page.reload({ waitUntil: 'domcontentloaded' }); }
  }
  await page.locator('.walk-enter').click({ timeout: 60000 });
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
  await page.evaluate(() => window.__village.settled());
  return page;
}
const stand = (page) => page.evaluate((id) => {
  const f = window.__village.probe().figures.find((q) => q.id === id);
  window.__walk.debug().run({ from: { x: f.x, z: f.z - 1.6, level: 'town', stair: false, pitch: 0 }, yaw: Math.PI, held: [], dt: 0, frames: 0 });
}, who);
// they themselves, and not whoever stands beside them
const close = (page, ms) => page.waitForFunction((id) => {
  const f = window.__village.probe().figures.find((q) => q.id === id);
  let n = 0;
  window.__world.inspect().scene.traverse((o) => { n += o.name === 'near-cloth' && o.parent.visible && o.material.uniforms.nfShown.value === 1 && Math.hypot(o.matrixWorld.elements[12] - f.x, o.matrixWorld.elements[14] - f.z) < 0.5 ? 1 : 0; });
  return n === 1;
}, who, { timeout: ms }).then(() => true, () => false);
try {
  let n = 0;
  let page = await entered(async (p) => { await alone(p); await p.route('**/world/near/' + who + '-skin.avif', (r) => { n += 1; return n === 1 ? r.abort() : r.continue(); }); });
  await stand(page);
  say(await close(page, 40000), 'a file fails once: they come all the same');
  say(n > 1 && page.warned.length === n - 1, 'and the page said so: asked ' + n + ' times, said ' + page.warned.length);
  await page.close();
  page = await entered(async (p) => {
    await p.route('**/src/world/village/one.js*', async (r) => { const res = await r.fetch(); const was = await res.text(); const body = was.replace('PATIENCE = 30', 'PATIENCE = 3'); say(body !== was, 'less patience'); await r.fulfill({ response: res, body }); });
    await alone(p);
    n = 0;
    await p.route('**/world/near/' + who + '.near', (r) => { n += 1; if (n > 1) return r.continue(); return undefined; });      // never answered
  });
  await stand(page);
  say(await close(page, 40000), 'a file never comes: they come all the same');
  say(n > 1 && page.warned.length === n - 1, 'and the page said so: asked ' + n + ' times, said ' + page.warned.length);
  await page.close();
  // Less patience from here on: what all share hangs (the worker's own file), and then a machine that is slow with files which came in time.
  const hurried = (p) => p.route('**/src/world/village/one.js*', async (r) => { const res = await r.fetch(); const was = await res.text(); const body = was.replace('PATIENCE = 30', 'PATIENCE = 3'); say(body !== was, 'less patience'); await r.fulfill({ response: res, body }); });
  page = await entered(async (p) => {
    await hurried(p);
    await alone(p);
    n = 0;
    await p.route('**/near-worker.js*', (r) => { n += 1; if (n > 1) return r.continue(); return undefined; });      // never answered
  });
  await stand(page);
  say(await close(page, 60000), 'what all share never comes: it is begun again, and they come all the same');
  say(n > 1 && page.warned.length > 0, 'and the page said so: the worker asked for ' + n + ' times, said ' + page.warned.length);
  await page.close();
  page = await entered(async (p) => {
    await hurried(p);
    await alone(p);
    n = 0;
    await p.route('**/world/near/' + who + '.near', (r) => { n += 1; return r.continue(); });
    await p.addInitScript(() => { const was = window.createImageBitmap.bind(window); window.createImageBitmap = async (from, ...more) => { if (window.__slow && from instanceof Blob) await new Promise((done) => { setTimeout(done, 6000); }); return was(from, ...more); }; });
  });
  await page.evaluate(() => { window.__slow = true; });
  await stand(page);
  say(await close(page, 60000), 'a slow machine: they come');
  say(n === 1 && page.warned.length === 0, 'and at the first try: asked ' + n + ' times, said ' + page.warned.length);
  await page.close();
  page = await entered();
  await stand(page);
  say(await close(page, 60000), 'they are there');
  const held = () => page.evaluate(() => { const { memory } = window.__world.inspect().renderer.info; return [memory.textures, memory.geometries]; });
  const before = await held();
  for (let i = 0; i < 2; i += 1) {
    for (const mode of ['after-hours', 'office-hours']) {
      const was = await page.evaluate(() => window.__village.probe().mode);
      await page.evaluate((to) => { const b = [...document.querySelectorAll('button, [role="radio"], [role="switch"]')].find((q) => new RegExp(to.replace('-', '.'), 'i').test(q.textContent + ' ' + (q.getAttribute('aria-label') ?? ''))); b.click(); }, mode);
      await page.waitForFunction((m) => window.__village.probe().mode !== m && window.__village.probe().built, was, { timeout: 120000 });
      await page.evaluate(() => window.__village.settled());
    }
    await stand(page);
    say(await close(page, 60000), 'the town built anew, ' + (i + 1) + ': they are there again');
  }
  console.log('textures and shapes on the card before', before.join(' / '), 'after', (await held()).join(' / '));
} finally { await browser.close(); }
console.log(failed ? failed + ' FAILED' : 'ALL OK');
process.exitCode = failed ? 1 : 0;
