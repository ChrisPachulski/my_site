// What a whole body costs from farther off, by the card's own clock: DEV=<dev server> node world-models/town/near/shoot-far.mjs [WHO ...]      MANY=1: and what all in view cost whole against all light, where most are to be seen at once
// With and without them by turns in neighbouring frames, many times over, and the middle of the differences: that stands other work on the card far better than the length of a frame. What is written into one.js (AFAR) is the share of what the same
// person costs at 2.2 metres in the same run. On a shared card it is provisional.
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const asked = process.argv.slice(2);
const people = asked.length ? asked : ['talk-a', 'knot-a', 'chat-a'];
const FAR = [2.2, 10, 20, 30];
const PAIRS = Number(process.env.PAIRS ?? 150);
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
const middle = (list, p = 0.5) => list.toSorted((a, b) => a - b)[Math.floor((list.length - 1) * p)];
try {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.setDefaultTimeout(300000);
  page.on('pageerror', (e) => { console.log('PAGE', e.message); process.exitCode = 1; });
  page.on('console', (m) => { if (/world|WebGL|GL_|THREE|near:/.test(m.text())) console.log(m.text().slice(0, 300)); });
  await page.addInitScript(() => {
    localStorage.setItem('display-mode', 'office-hours');
    window.__many = true;
    const raf = window.requestAnimationFrame.bind(window);
    window.__clock = null;
    window.requestAnimationFrame = (fn) => raf((t) => (window.__clock ? window.__clock(() => fn(t)) : fn(t)));
  });
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]');
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built && window.__near?.().length);
  await page.evaluate(() => window.__village.settled());
  const has = await page.evaluate(() => {
    const gl = window.__world.inspect().renderer.getContext();
    const ext = gl.getExtension('EXT_disjoint_timer_query_webgl2');
    if (!ext) return false;
    const spot = (id) => { const f = window.__village.probe().figures.find((q) => q.id === id); return [f.x, f.z]; };
    window.__put = (x, z, yaw) => window.__walk.debug().run({ from: { x, z, level: 'town', stair: false, pitch: 0 }, yaw, held: [], dt: 0, frames: 0 });
    window.__side = (id) => { const [x, z] = spot(id); const d = window.__walk.debug(); let best = [0, 0]; for (let deg = 0; deg < 360; deg += 5) { const a = (deg * Math.PI) / 180; let far = 1.5; while (far < 31 && d.room('town', x + Math.sin(a) * far, z + Math.cos(a) * far) >= d.CLEAR) far += 0.25; if (far > best[0]) best = [far, a]; } return [x, z, ...best]; };
    // one frame, and what the card says it took, milliseconds; null where its clock was disturbed
    window.__timed = () => new Promise((go) => {
      let q = null;
      const sum = [];
      window.__clock = (fn) => { q = gl.createQuery(); gl.beginQuery(ext.TIME_ELAPSED_EXT, q); fn(); gl.endQuery(ext.TIME_ELAPSED_EXT); sum.push(q); };
      window.__world.wake();
      requestAnimationFrame(() => {});
      setTimeout(() => {
        window.__clock = null;
        const ask = () => { if (!sum.every((one) => gl.getQueryParameter(one, gl.QUERY_RESULT_AVAILABLE))) { setTimeout(ask, 2); return; } const bad = gl.getParameter(ext.GPU_DISJOINT_EXT); const ms = sum.reduce((s, one) => s + gl.getQueryParameter(one, gl.QUERY_RESULT), 0) / 1e6; for (const one of sum) gl.deleteQuery(one); go(bad ? null : ms); };
        ask();
      }, 40);
    });
    window.__turns = async (set, a, b, n) => { const gaps = []; const both = [[], []]; for (let i = 0; i < n; i += 1) { const got = []; for (const k of i % 2 ? [1, 0] : [0, 1]) { set(k ? b : a); got[k] = await window.__timed(); } if (got[0] !== null && got[1] !== null) { gaps.push(got[1] - got[0]); both[0].push(got[0]); both[1].push(got[1]); } } return { gaps, both }; };
    return true;
  });
  if (!has) { console.log('NOT TIMED: this browser gives no clock of the card'); process.exit(2); }
  const ready = (ids) => page.waitForFunction((list) => { window.__world.wake(); const all = window.__near(); return list.every((id) => all.find((q) => q.id === id).ready); }, ids, { polling: 200 });
  for (const who of people) {
    const [x, z, reach, a] = await page.evaluate((id) => window.__side(id), who);
    const row = [];
    for (const far of FAR.filter((d) => d <= reach)) {
      await page.evaluate(([px, pz, yaw, id]) => { for (const q of window.__near()) window.__near.force[q.id] = q.id === id ? 'whole' : 'light'; window.__put(px, pz, yaw); }, [x + Math.sin(a) * far, z + Math.cos(a) * far, a, who]);
      await ready([who]);
      await page.waitForTimeout(6000);                                // their pictures come to the size of that distance
      const { gaps, both } = await page.evaluate(([id, n]) => window.__turns((v) => { window.__near.force[id] = v; }, 'nobody', 'whole', n), [who, PAIRS]);
      const q = await page.evaluate((id) => { const one = window.__near().find((r) => r.id === id); return [one.sides?.join('/'), (one.bytes / 1e6).toFixed(0) + ' MB']; }, who);
      row.push([far, middle(gaps)]);
      console.log(who + ' ' + far + ' m: ' + middle(gaps).toFixed(3) + ' ms (half of them between ' + middle(gaps, 0.25).toFixed(3) + ' and ' + middle(gaps, 0.75).toFixed(3) + ', ' + gaps.length + ' pairs; the frame ' + middle(both[1]).toFixed(1) + '); pictures ' + q.join(', '));
    }
    if (!(row[0]?.[1] > 0.1)) console.log('  NOT TIMED: at 2.2 m the clock gives ' + row[0]?.[1].toFixed(3) + ' ms, where the quiet card gave some tenths (seal.mjs): it is too coarse beside other work');
    else console.log('  share of 2.2 m: ' + row.map(([d, ms]) => d + ' m ' + (ms / row[0][1]).toFixed(2)).join(', '));
    await page.evaluate((id) => { window.__near.force[id] = 'light'; }, who);
  }
  if (process.env.MANY) {
    await page.evaluate(() => window.__put(-25.6, 47, 0));
    const near = await page.evaluate(async () => { let best = [0, 0]; for (let deg = 0; deg < 360; deg += 10) { window.__put(-25.6, 47, (deg * Math.PI) / 180); for (let i = 0; i < 3; i += 1) { window.__world.wake(); await new Promise((go) => requestAnimationFrame(go)); } const n = window.__near().filter((q) => q.seen && q.far < 34).length; if (n > best[0]) best = [n, deg]; } window.__put(-25.6, 47, (best[1] * Math.PI) / 180); for (let i = 0; i < 3; i += 1) { window.__world.wake(); await new Promise((go) => requestAnimationFrame(go)); } return window.__near().filter((q) => q.seen && q.far < 34).sort((p, q) => p.far - q.far).map((q) => [q.id, +q.far.toFixed(1)]); });
    console.log('in view nearer than 34 m: ' + near.length + ': ' + near.map((q) => q.join(' ')).join(', '));
    for (const n of [3, 13, 15, 17].filter((k) => k <= near.length)) {
      const ids = near.slice(0, n).map((q) => q[0]);
      await page.evaluate((list) => { for (const q of window.__near()) window.__near.force[q.id] = list.includes(q.id) ? 'whole' : 'light'; }, ids);
      await ready(ids);
      await page.waitForTimeout(8000);
      const { gaps, both } = await page.evaluate(([list, k]) => window.__turns((v) => { for (const id of list) window.__near.force[id] = v; }, 'light', 'whole', k), [ids, PAIRS]);
      const mb = await page.evaluate(() => window.__near().reduce((s, q) => s + q.bytes, 0) / 1e6);
      console.log('the nearest ' + n + ' whole against light: ' + middle(gaps).toFixed(2) + ' ms (half of them between ' + middle(gaps, 0.25).toFixed(2) + ' and ' + middle(gaps, 0.75).toFixed(2) + '); the frame ' + middle(both[0]).toFixed(1) + ' and ' + middle(both[1]).toFixed(1) + '; all whole bodies here ' + mb.toFixed(0) + ' MB');
    }
  }
} finally { await browser.close(); }
