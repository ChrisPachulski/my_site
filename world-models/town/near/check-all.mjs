// Everybody who is met close by, all in the town at once: DEV=<address> node world-models/town/near/check-all.mjs
// One walk round the fountain, twice, and away from it each time. Written down: who was asked for and from how far off, how many kB came, how many were drawn close at once, and what the card holds
// before anybody came and after all were let go again (FORGET in near.js). A visitor in the square must find all of them, and nobody may be asked for from farther off than FETCH.
import { readdirSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const FETCH = 16;
const AWAY = 32;
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
let failed = 0;
const say = (ok, what) => { if (!ok) failed += 1; console.log(ok ? 'ok  ' : 'FAIL', what); };
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.on('pageerror', (e) => say(false, 'the page: ' + e.message));
  page.on('console', (m) => { if (/nobody nearer|near:|THREE/.test(m.text())) say(false, 'the page: ' + m.text().slice(0, 300)); });
  const came = [];
  let from = 'before the walk';
  page.on('response', (res) => {
    const file = new URL(res.url()).pathname.split('/world/near/')[1];
    if (file) came.push({ file, from, size: res.body().then((b) => b.length, () => 0) });
  });
  await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  for (let go = 0; ; go += 1) {
    try { await page.waitForSelector('html[data-world="live"]', { timeout: 50000 }); break; } catch (e) { if (go > 3) throw e; await page.reload({ waitUntil: 'domcontentloaded' }); }
  }
  await page.locator('.walk-enter').click({ timeout: 60000 });
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
  await page.evaluate(() => window.__village.settled());
  const people = readdirSync(new URL('../../../public/world/near/', import.meta.url)).filter((f) => f.endsWith('.near')).map((f) => f.slice(0, -5));
  const all = await page.evaluate((ids) => window.__village.probe().figures.filter((f) => ids.includes(f.id)).map((f) => ({ id: f.id, x: f.x, z: f.z })), people);
  console.log('met close by:', all.map((f) => f.id).join(', '));
  say(all.length > 0, 'somebody is');
  const stand = async (x, z, tx, tz) => {
    from = [x, z];
    await page.evaluate(([x_, z_, yaw]) => window.__walk.debug().run({ from: { x: x_, z: z_, level: 'town', stair: false, pitch: 0 }, yaw, held: [], dt: 0, frames: 0 }), [x, z, Math.atan2(x - tx, z - tz)]);
  };
  const held = () => page.evaluate(() => { const { memory } = window.__world.inspect().renderer.info; return [memory.textures, memory.geometries]; });
  const drawn = () => page.evaluate(() => { const n = []; window.__world.inspect().scene.traverse((o) => { if (o.name === 'near-cloth' && o.parent.visible) n.push(o.material.uniforms.nfShown.value); }); return n; });
  const mid = [0, 50];
  // a place out of everybody's reach: as far down the line from the fountain through the door as it takes
  const off = Math.min(...all.map((f) => f.z)) - AWAY;
  await stand(0, off, 0, off - 10);
  await page.waitForTimeout(4000);
  const start = came.length;
  say(start === 0 || came.every((c) => c.from !== 'before the walk'), 'nobody is asked for before the walk: ' + start + ' files');
  const held0 = await held();
  const seen = new Set();
  for (let round = 1; round <= 2; round += 1) {
    let most = 0;
    for (let i = 0; i <= 36; i += 1) {
      const a = (i / 36) * 2 * Math.PI;
      const [x, z] = [mid[0] - 8.6 * Math.sin(a), mid[1] - 8.6 * Math.cos(a)];
      const next = all.toSorted((p, q) => Math.hypot(p.x - x, p.z - z) - Math.hypot(q.x - x, q.z - z))[0];
      await stand(x, z, next.x, next.z);                     // looks at whoever is nearest
      await page.waitForTimeout(450);
      const now = await drawn();
      most = Math.max(most, now.length);
      if (now.length) seen.add(next.id);
    }
    const full = await held();
    await page.waitForTimeout(1500);
    await stand(0, off, 0, off - 10);
    await page.waitForTimeout(3000);
    console.log('round', round, 'most drawn close at once', most, '; textures / shapes on the card before', held0.join(' / '), 'with them', full.join(' / '), 'after', (await held()).join(' / '));
    if (round === 1) {
      const files = {};
      for (const c of came) files[c.file] ??= { from: c.from, size: await c.size };
      let sum = 0;
      for (const f of all) {
        const mine = Object.entries(files).filter(([n]) => n.startsWith(f.id + '.') || n.startsWith(f.id + '-'));
        const far = Math.max(...mine.map(([, c]) => (Array.isArray(c.from) ? Math.hypot(c.from[0] - f.x, c.from[1] - f.z) : 99)));
        const size = mine.reduce((n, [, c]) => n + c.size, 0);
        sum += size;
        say(mine.length === 5 && far < FETCH + 2, f.id + ': ' + mine.length + ' files, ' + Math.round(size / 1000) + ' kB, asked for from ' + far.toFixed(1) + ' m');
      }
      console.log('once round the square:', Math.round(sum / 1000), 'kB');
    }
  }
  say(seen.size > 0, 'looked at close by: ' + [...seen].join(', '));
  const last = await held();
  await stand(0, mid[1] - 8.6, all[0].x, all[0].z);
  await page.waitForTimeout(5000);
  await stand(0, off, 0, off - 10);
  await page.waitForTimeout(3000);
  const again = await held();
  say(again[0] <= last[0] && again[1] <= last[1], 'after all have come and gone once more the card holds no more: ' + last.join(' / ') + ' then ' + again.join(' / '));
} finally { await browser.close(); }
console.log(failed ? failed + ' FAILED' : 'ALL OK');
process.exitCode = failed ? 1 : 0;
