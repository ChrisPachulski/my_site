// What a whole body costs from farther off: DEV=<dev server> node world-models/town/near/shoot-far.mjs [WHO ...]
// Timed as shoot-cost.mjs does it: twenty pictures at one go and then one dot read back, so that the card has done them all; with them and without by turns, in sixty blocks each; of each side the quickest quarter, for other programs can only add time.
// Up to 2 January 2027 it asked the card's own clock for single frames: on the deathstar that jumped by a whole frame, fifteen milliseconds, for a thing of some tenths.
// The page stands them at each distance as it does for a visitor (pictures, hair, triangles): first looking away, for a larger picture is only put in where nobody sees it change, and whoever is set down before somebody has them as they were; then at them. Said for each: milliseconds, and how wide the quickest quarter lies, in hundredths. What is written into one.js (AFAR) is the share of what the same person costs at 2.2 metres in the same run.
// The first is timed again at the end: NOT TIMED, exit 2, if one is wider than WIDE or the first has moved by more than SAME.
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const asked = process.argv.slice(2);
const people = asked.length ? asked : ['talk-a', 'knot-a', 'chat-a'];
const FAR = [2.2, 10, 20, 30];
const [WIDE, SAME] = [10, 0.05];
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
const rows = [];
let wrong = 0;
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 2 });
  page.setDefaultTimeout(200000);
  page.on('pageerror', (e) => { wrong += 1; console.log('PAGE', e.message); });
  page.on('console', (m) => { if (/^world:/.test(m.text())) { wrong += 1; console.log('SAID ' + m.text().slice(0, 300)); } });
  await page.addInitScript(() => { localStorage.setItem('display-mode', 'office-hours'); window.__many = true; });
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]');
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built && window.__near?.().length);
  await page.evaluate(() => window.__village.settled());
  await page.evaluate(() => {
    const debug = window.__walk.debug();
    window.__spot = (id) => window.__village.probe().figures.find((q) => q.id === id);
    window.__side = (id) => { const f = window.__spot(id); let best = [0, 0]; for (let deg = 0; deg < 360; deg += 5) { const a = (deg * Math.PI) / 180; let far = 1.5; while (far < 31 && debug.room('town', f.x + Math.sin(a) * far, f.z + Math.cos(a) * far) >= debug.CLEAR) far += 0.25; if (far > best[0]) best = [far, a]; } return best; };
    window.__put = (id, a, far, off = 0) => { const f = window.__spot(id); debug.run({ from: { x: f.x + Math.sin(a) * far, z: f.z + Math.cos(a) * far, level: 'town', stair: false, pitch: 0 }, yaw: a + off, held: [], dt: 0, frames: 0 }); };
    window.__cost = (id, a, far) => {
      const { renderer, scene, camera } = window.__world.inspect();
      const gl = renderer.getContext();
      const f = window.__spot(id);
      let group = null;
      scene.traverse((o) => { if (o.name === 'near-cloth') { const e = o.matrixWorld.elements; if (Math.hypot(e[12] - f.x, e[14] - f.z) < 0.3) group = o.parent; } });
      if (!group) return { error: id + ' is not there whole' };
      const own = [...group.children];
      const Big = window.__big ??= new (renderer.getRenderTarget()?.constructor ?? window.__Target)(2880, 2000);
      const cam = camera.clone();
      cam.clearViewOffset();
      Object.assign(cam, { fov: 50, aspect: 1.44 });
      cam.updateProjectionMatrix();
      cam.position.set(f.x + Math.sin(a) * far, f.y + 1.6, f.z + Math.cos(a) * far);
      cam.lookAt(f.x, f.y + 1, f.z);
      cam.updateMatrixWorld(true);
      const hid = [];
      scene.traverse((o) => { if ((o.isMesh || o.isPoints || o.isLine || o.isSprite) && !own.includes(o)) { hid.push([o, o.layers.mask]); o.layers.mask = 0; } });
      const tall = own.find((m) => m.name === 'near-hair').material[0].uniforms.nfTall;
      const [was, auto, visible] = [tall.value, renderer.autoClear, group.visible];
      tall.value = 2000;
      renderer.autoClear = true;
      group.visible = true;
      const px = new Uint8Array(4);
      const block = (n) => { const from = performance.now(); for (let i = 0; i < n; i += 1) { renderer.setRenderTarget(Big); renderer.render(scene, cam); } gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return performance.now() - from; };
      const took = [[], []];
      for (let i = 0; i < 60; i += 1) for (const k of i % 2 ? [1, 0] : [0, 1]) { group.children = k ? own : []; block(2); took[k].push(block(20) / 20); }
      const level = (all) => { const q = all.sort((p, r) => p - r).slice(0, 15); return { ms: q.reduce((p, r) => p + r, 0) / q.length, wide: q.at(-1) - q[0] }; };
      const [empty, full] = took.map(level);
      group.children = own;
      group.visible = visible;
      tall.value = was;
      renderer.autoClear = auto;
      renderer.setRenderTarget(null);
      for (const [o, mask] of hid) o.layers.mask = mask;
      const drawn = own.filter((m) => !/first/.test(m.name)).reduce((n, m) => n + Math.min(m.geometry.index.count, m.geometry.drawRange.count) / 3, 0);
      const q = window.__near().find((p) => p.id === id);
      return { ms: full.ms - empty.ms, empty: empty.ms, wide: (100 * Math.max(full.wide, empty.wide)) / full.ms, apart: Math.max(full.wide, empty.wide), drawn, sides: q.sides.join('/') };
    };
  });
  // what the town itself draws into, for a picture to time in
  await page.evaluate(async () => { const { renderer } = window.__world.inspect(); const set = renderer.setRenderTarget.bind(renderer); renderer.setRenderTarget = (t, ...r) => { if (t) window.__Target ??= t.constructor; return set(t, ...r); }; for (let i = 0; i < 600 && !window.__Target; i += 1) { window.__world.wake(); await new Promise((go) => requestAnimationFrame(go)); } renderer.setRenderTarget = set; });
  const time = async (who, distances) => {
    const [reach, a] = await page.evaluate((id) => window.__side(id), who);
    const row = [];
    for (const far of distances.filter((d) => d <= reach)) {
      await page.evaluate((id) => { for (const q of window.__near()) window.__near.force[q.id] = q.id === id ? 'whole' : 'light'; }, who);
      // stands there with their back to them until they are whole with the pictures of that distance, and then looks at them for two seconds
      await page.waitForFunction(([id, side, d]) => { window.__put(id, side, d, window.__since ? 0 : Math.PI); window.__world.wake(); const q = window.__near().find((p) => p.id === id); const done = q.body === 'whole' && q.sides && q.goal && q.sides.every((s, i) => s <= 2 * q.goal[i] && s >= Math.min(q.goal[i], q.sheets[i].full ?? 2048)); window.__since = done ? window.__since ?? performance.now() : null; return done && q.seen && performance.now() - window.__since > 2000; }, [who, a, far], { polling: 50 }).catch(async (e) => { console.log('NOT THERE ' + await page.evaluate((id) => { const all = window.__near(); const q = all.find((p) => p.id === id); return JSON.stringify({ ...q, others: all.map((p) => [p.id, p.stage, p.coming, p.ready, p.may].join(' ')) }); }, who)); throw e; });
      await page.evaluate(() => { window.__since = null; });
      const got = await page.evaluate(([id, side, d]) => window.__cost(id, side, d), [who, a, far]);
      if (got.error) throw new Error(got.error);
      row.push({ far, ...got });
      console.log(who + ' ' + far + ' m: ' + got.ms.toFixed(3) + ' ms, the quickest quarter within ' + got.apart.toFixed(3) + ' ms (' + got.wide.toFixed(1) + ' %); without them ' + got.empty.toFixed(3) + '; ' + Math.round(got.drawn) + ' triangles, pictures ' + got.sides);
    }
    return row;
  };
  for (const who of people) { const row = await time(who, FAR); rows.push([who, row]); console.log('  share of 2.2 m: ' + row.map((r) => r.far + ' m ' + (r.ms / row[0].ms).toFixed(3)).join(', ')); }
  const again = (await time(people[0], [2.2]))[0].ms;
  const first = rows[0][1][0].ms;
  const moved = Math.abs(again / first - 1);
  const wide = rows.flatMap(([who, row]) => row.filter((r) => !(r.ms > 0) || r.wide > WIDE).map((r) => who + ' ' + r.far + ' m'));
  const bad = wrong || moved > SAME || wide.length || rows.some(([, row]) => row.length < FAR.length);
  console.log((bad ? 'NOT TIMED: ' : 'TIMED: ') + 'the first again ' + (100 * moved).toFixed(1) + ' % off' + (wide.length ? '; too wide or nothing: ' + wide.join(', ') : '') + (rows.some(([, row]) => row.length < FAR.length) ? '; somebody has no free line of 30 m' : ''));
  if (!bad) console.log('AFAR, the dearest of them: ' + FAR.map((d, i) => d + ' m ' + Math.max(...rows.map(([, row]) => row[i].ms / row[0].ms)).toFixed(3)).join(', '));
  process.exitCode = bad ? 2 : 0;
} finally { await browser.close(); }
