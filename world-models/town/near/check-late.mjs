// Whoever's whole body is late stays light, and whose larger pictures are late does not sharpen before anybody's eyes: DEV=<dev server> node world-models/town/near/check-late.mjs [WHO ...]
// Their whole files are held back while a visitor walks up to them from as far as they can be seen, to two metres; then they are let go while the visitor looks on, and last the visitor turns away and back. In every frame up to the turn they must be
// drawn light, and once only; after it whole. What is drawn is asked of the scene and not of window.__near. The files' `look` is set to 6 mm where there is none yet, or the quarter of a dot would never be met and nothing proved by it.
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const people = process.argv.slice(2).length ? process.argv.slice(2) : ['talk-a', 'talk-b', 'dabble'];
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
let wrong = 0;
const looked = (bytes) => {
  const n = bytes.readUInt32LE(0);
  const said = JSON.parse(bytes.subarray(4, 4 + n));
  if (said.look > 0) return bytes;
  const head = Buffer.from(JSON.stringify({ ...said, look: 0.006 }));
  const long = Buffer.alloc(4);
  long.writeUInt32LE(head.length);
  return Buffer.concat([long, head, bytes.subarray(4 + n)]);
};
try {
  for (const who of people) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
    page.setDefaultTimeout(240000);
    page.on('pageerror', (e) => { console.log('PAGE', e.message); wrong += 1; });
    await page.addInitScript(() => { localStorage.setItem('display-mode', 'office-hours'); window.__many = true; });      // without the limit on memory and time: others, nearer, would have their place while they are still far off
    await page.route(/world\/near\/.*\.light/, async (r) => { const got = await r.fetch(); await r.fulfill({ response: got, body: looked(await got.body()) }); });
    let let_go = null;
    const held = new Promise((go) => { let_go = go; });
    await page.route((url) => url.pathname.endsWith('/world/near/' + who + '.near'), async (r) => { await held; await r.continue().catch(() => {}); });
    await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('html[data-world="live"]');
    await page.locator('.walk-enter').click();
    await page.waitForFunction((id) => window.__village?.probe().built && window.__near?.().find((q) => q.id === id)?.light, who);
    await page.evaluate(() => window.__village.settled());
    const walked = await page.evaluate((id) => {
      const f = window.__village.probe().figures.find((q) => q.id === id);
      const own = () => {
        const all = [];
        window.__world.inspect().scene.traverse((o) => {
          if (o.name !== 'light-cloth' && o.name !== 'near-cloth') return;
          const e = o.parent.parent?.matrixWorld.elements;
          if (!e || Math.hypot(e[12] - f.x, e[14] - f.z) > 0.3) return;
          for (let q = o; q; q = q.parent) if (!q.visible) return;
          all.push(o.name === 'near-cloth' ? 'whole' : 'light');
        });
        return all.join('+') || 'nobody';
      };
      // the side with the longest free way to them
      const debug = window.__walk.debug();
      let [side, far] = [0, 0];
      for (let deg = 0; deg < 360; deg += 5) {
        const a = (deg * Math.PI) / 180;
        let d = 2;
        while (d < 60 && debug.room('town', f.x + Math.sin(a) * d, f.z + Math.cos(a) * d) >= debug.CLEAR) d += 0.25;
        if (d > far) [side, far] = [a, d];
      }
      const put = (d, turned = 0) => debug.run({ from: { x: f.x + Math.sin(side) * d, z: f.z + Math.cos(side) * d, level: 'town', stair: false, pitch: 0 }, yaw: side + turned, held: [], dt: 0, frames: 0 });
      const frame = () => new Promise((go) => { window.__world.wake(); requestAnimationFrame(() => setTimeout(go)); });
      const say = () => { const q = window.__near().find((p) => p.id === id); return { far: q.far, seen: q.seen, near: q.off <= q.dot / 4, ready: q.ready, own: own() }; };
      window.__late = { put, frame, say, far };
      return (async () => {
        put(far);
        for (let i = 0; i < 10; i += 1) await frame();
        const rows = [];
        for (let d = far; d > 2; d -= 9 / 30) { put(d); await frame(); rows.push(say()); }
        put(2);
        await frame();
        return { far, rows };
      })();
    }, who);
    let_go();
    await page.waitForFunction((id) => { window.__world.wake(); return window.__near().find((q) => q.id === id).ready; }, who, { polling: 100, timeout: 120000 });
    const after = await page.evaluate(async () => {
      const { put, frame, say } = window.__late;
      const rows = [];
      for (let i = 0; i < 60; i += 1) { await frame(); rows.push(say()); }
      put(2, Math.PI);
      for (let i = 0; i < 20; i += 1) await frame();
      put(2);
      await frame();
      await frame();
      return { rows, back: say() };
    });
    // And their pictures: whole already, they are walked up to from as far again while every larger picture comes SLOW ms late. One may take the place of a smaller one only while the smaller one would still do (sheets.js), or while nobody looks;
    // after the turn away and back they are as large as they should be.
    const grown = await page.evaluate(async ([id, slow]) => {
      const { sideFor } = await import('/src/world/village/sheets.js');
      const { put, frame, far } = window.__late;
      const now = () => window.__near().find((q) => q.id === id);
      const needs = (q) => q.sheets.map((sheet, i) => sideFor(sheet, q.near, i ? 256 : 512));
      const wait = async (ok, most) => { const t = performance.now(); while (!ok() && performance.now() - t < most) await frame(); return ok(); };
      put(far);
      await wait(() => now().body === 'whole' && now().sides?.every((side, i) => side <= 2 * Math.max(needs(now())[i], 1024)), 30000);
      window.__near.force[id] = 'whole';
      window.__near.slow = slow;
      const rows = [];
      let was = now().sides;
      let [put_in, bad] = [0, []];
      const look = () => {
        const q = now();
        rows.push(q.sides?.join('/'));
        if (!q.sides || !was) { was = q.sides; return; }
        q.sides.forEach((side, i) => { if (side > was[i]) { put_in += 1; if (q.seen && needs(q)[i] > was[i]) bad.push(was[i] + ' to ' + side + ' at ' + q.far.toFixed(1) + ' m'); } });
        was = q.sides;
      };
      const from = was.join('/');
      for (let d = far; d > 2; d -= 9 / 30) { put(d); await frame(); look(); }
      put(2);
      for (let i = 0; i < 400; i += 1) { await frame(); look(); }
      const [there, lacking] = [was.join('/'), needs(now()).filter((side, i) => side > was[i]).length];
      put(2, Math.PI);
      window.__near.slow = 0;
      const since = performance.now();
      await wait(() => now().sides?.every((side, i) => side >= needs(now())[i]), 120000);
      const took = (performance.now() - since) / 1000;
      put(2);
      await frame();
      await frame();
      const back = now();
      return { took, from, there, lacking, put_in, bad, back: back.sides.join('/'), full: back.sides.every((side, i) => side >= needs(back)[i]), frames: rows.length };
    }, [who, 8000]);
    const sharp = !grown.bad.length && grown.full;
    if (!sharp) wrong += 1;
    console.log((sharp ? 'PASSED ' : 'FAILED ') + who + ', late pictures: ' + grown.frames + ' frames from ' + grown.from + ' to ' + grown.there + ' (' + grown.lacking + ' of 4 too small at 2 m, and left so while looked at); ' + grown.put_in + ' put in, in view and too late: ' + (grown.bad.join(', ') || 'none') + '; after turning away and back ' + grown.back + ', there in ' + grown.took.toFixed(1) + ' s' + (grown.lacking || grown.put_in ? '' : ' (NOTHING CAME: proves nothing)'));
    const all = [...walked.rows, ...after.rows];
    const not = all.filter((q) => q.own !== 'light');
    const past = walked.rows.findLast((q) => q.near)?.far;      // the nearest at which the change would have been too small to see
    const unseen = all.filter((q) => !q.seen).length;
    const early = walked.rows.some((q) => q.ready);
    const ok = !not.length && !early && past > 2 && after.rows.every((q) => q.ready && q.seen) && after.back.own === 'whole';
    if (!ok) wrong += 1;
    console.log((ok ? 'PASSED ' : 'FAILED ') + who + ': ' + walked.rows.length + ' frames from ' + walked.far.toFixed(0) + ' m to 2 m without their whole files' + (early ? ' (THEY CAME ALL THE SAME)' : '') + ', ' + after.rows.length + ' looking on with them there; not light in ' + not.length + (not.length ? ' (' + not[0].own + ' at ' + not[0].far.toFixed(1) + ' m)' : '') + '; the quarter of a dot ends at ' + (past?.toFixed(1) ?? 'no distance') + ' m; out of view in ' + unseen + '; after turning away and back: ' + after.back.own);
    await page.close();
  }
} finally { await browser.close(); }
process.exit(wrong ? 1 : 0);
