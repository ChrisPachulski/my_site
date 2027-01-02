// Are two who stand together drawn close as they should be? DEV=<address> node world-models/town/near/check-two.mjs OUTFOLDER [ONE OTHER]
// The two stand alone: with a third of public/world/near beside them, as in the knot of four, that one may have a place and this fails. ONE and OTHER are in public/world/near, each with "cost" in their person.json. The visitor stands before the one's face, before the other's, and before both; turns their head; walks past; goes
// away and comes back. At each step it is written down who is drawn close and what that costs by those numbers. Pictures and two films go to OUTFOLDER.
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync, renameSync } from 'node:fs';
import { asDrawn, costs, TIME, total } from '../../../src/world/village/one.js';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const [out, one = 'talk-a', other = 'talk-b'] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const table = Object.fromEntries([one, other].map((who) => [who, asDrawn(JSON.parse(readFileSync(new URL(`people/${who}/person.json`, import.meta.url))))]));
const dear = (far) => total(Object.entries(far).map(([id, d]) => ({ id, ms: costs(table[id], d), far: d })));
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
let failed = 0;
const say = (ok, what) => { if (!ok) failed += 1; console.log(ok ? 'ok  ' : 'FAIL', what); };
const size = { width: 1280, height: 960 };
async function entered(film) {
  const context = await browser.newContext({ viewport: size, ...(film ? { recordVideo: { dir: out, size } } : {}) });
  const page = await context.newPage();
  page.on('pageerror', (e) => say(false, 'the page: ' + e.message));
  page.on('console', (m) => { if (/nobody nearer|near:|THREE/.test(m.text())) say(false, 'the page: ' + m.text().slice(0, 300)); });
  await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  for (let go = 0; ; go += 1) {
    try { await page.waitForSelector('html[data-world="live"]', { timeout: 50000 }); break; } catch (e) { if (go > 3) throw e; await page.reload({ waitUntil: 'domcontentloaded' }); }
  }
  await page.locator('.walk-enter').click({ timeout: 60000 });
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
  await page.evaluate(() => window.__village.settled());
  await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
  await page.evaluate(([a, b]) => {
    const where = () => [a, b].map((id) => window.__village.probe().figures.find((f) => f.id === id));
    // x, z in metres from the middle of the two: x along the line from the one to the other, z before them; look: the spot looked at, or a yaw
    window.__stand = (x, z, look) => {
      const [p, q] = where();
      const l = Math.hypot(q.x - p.x, q.z - p.z);
      const [ux, uz] = [(q.x - p.x) / l, (q.z - p.z) / l];
      const at = (s, t) => [(p.x + q.x) / 2 + ux * s + uz * t, (p.z + q.z) / 2 + uz * s - ux * t];
      const [ex, ez] = at(x, z);
      const [lx, lz] = at(...look);
      window.__walk.debug().run({ from: { x: ex, z: ez, level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(ex - lx, ez - lz), held: [], dt: 0, frames: 0 });
      window.__eye = { x: ex, z: ez };
    };
    window.__half = (() => { const [p, q] = where(); return Math.hypot(q.x - p.x, q.z - p.z) / 2; })();
    window.__close = () => {
      const all = where();
      const list = {};
      let kept = 0;
      window.__world.inspect().scene.traverse((o) => {
        if (o.name !== 'near-cloth') return;
        const { x, z } = o.parent.parent.position;
        const i = all.findIndex((f) => Math.hypot(f.x - x, f.z - z) < 0.3);
        if (i < 0) return;
        kept += 1;
        if (o.parent.visible) list[[a, b][i]] = o.material.uniforms.nfShown.value;
      });
      return { list, kept, far: Object.fromEntries(all.map((f, i) => [[a, b][i], Math.hypot(f.x - window.__eye.x, f.z - window.__eye.z)])) };
    };
    window.__log = [];
    // from(t), t from 0 to 1 over so many seconds, a stand each frame
    window.__move = (seconds, x0, z0, x1, z1, look0, look1) => new Promise((done) => {
      const from = performance.now();
      const step = () => {
        const t = Math.min(1, (performance.now() - from) / 1000 / seconds);
        const x = x0 + (x1 - x0) * t;
        const z = z0 + (z1 - z0) * t;
        const turn = look0 + (look1 - look0) * t;
        window.__stand(x, z, [x + Math.sin(turn), z - Math.cos(turn)]);      // 0: straight at the line between them; above 0 toward the other
        window.__log.push(window.__close());
        if (t < 1) requestAnimationFrame(step); else done();
      };
      requestAnimationFrame(step);
    });
  }, [one, other]);
  return { page, context };
}
try {
  let { page, context } = await entered(false);
  const half = await page.evaluate(() => window.__half);
  console.log('they stand', (half * 2).toFixed(2), 'm apart; costs', JSON.stringify(table));
  const stand = async (name, x, z, look) => {
    await page.evaluate((q) => window.__stand(...q), [x, z, look]);
    await page.waitForFunction(() => window.__close().kept === 2, null, { timeout: 90000 });
    await page.waitForTimeout(2500);
    await page.evaluate((q) => window.__stand(...q), [x, z, look]);
    await page.waitForTimeout(700);
    const now = await page.evaluate(() => window.__close());
    await page.screenshot({ path: out + '/' + name + '.png' });
    const whole = Object.keys(now.list).filter((who) => now.list[who] === 1);
    console.log('    ' + name, 'close:', whole.join(' and ') || 'nobody', JSON.stringify(now.far), dear(Object.fromEntries(whole.map((who) => [who, now.far[who]]))).toFixed(2), 'ms');
    return { whole, far: now.far };
  };
  // before a face one stands a little aside of the line between them, 0.85 m off
  for (const [who, side] of [[one, -1], [other, 1]]) {
    const { whole } = await stand('face-' + who, side * (half - 0.70), 0.48, [side * half, 0]);
    say(whole.includes(who), 'before ' + who + '\'s face ' + who + ' is drawn close');
  }
  const { whole: both, far } = await stand('both', 0, 2, [0, 0]);
  say(both.length === 2, 'from 2 m before the two both are, for ' + dear(far).toFixed(2) + ' ms');
  await page.evaluate(() => {
    const [p] = window.__village.probe().figures.map((f) => ({ f, d: Math.hypot(f.x - window.__eye.x, f.z - window.__eye.z) })).filter(({ d }) => d > 34).sort((a, b) => a.d - b.d);
    window.__walk.debug().run({ from: { x: p.f.x + 1, z: p.f.z + 1, level: 'town', stair: false, pitch: 0 }, yaw: 0, held: [], dt: 0, frames: 0 });
  });
  await page.waitForFunction(() => window.__close().kept === 0, null, { timeout: 20000 }).catch(() => {});
  say((await page.evaluate(() => window.__close().kept)) === 0, 'from far off neither is kept');
  say((await stand('back', 0, 2, [0, 0])).whole.length === 2, 'and both are there again on coming back');
  await context.close();
  // who comes and goes while the visitor moves, frame by frame
  const films = { 'turn-of-the-head': [[7, 0, 2, 0, 2, -2.4, 2.4], [7, 0, 2, 0, 2, 2.4, -2.4]], 'walking-past': [[9, -5, 1.6, 5, 1.6, 0.9, 0.9], [9, 5, 1.6, -5, 1.6, -0.9, -0.9]] };
  for (const [name, moves] of Object.entries(films)) {
    ({ page, context } = await entered(true));
    await page.evaluate((q) => window.__stand(...q), [moves[0][1], moves[0][2], [0, 0]]);
    await page.waitForFunction(() => window.__close().kept === 2, null, { timeout: 90000 });
    await page.waitForTimeout(1500);
    for (const move of moves) await page.evaluate((q) => window.__move(...q), move);
    const log = await page.evaluate(() => window.__log);
    let [changes, over, most] = [{ [one]: 0, [other]: 0 }, 0, 0];
    let last = null;
    for (const { list, far: off } of log) {
      const whole = Object.keys(list).filter((who) => list[who] === 1);
      const sum = dear(Object.fromEntries(whole.map((who) => [who, off[who]])));
      most = Math.max(most, whole.length > 1 ? sum : 0);
      if (whole.length > 1 && sum > TIME + 0.03) over += 1;            // where they stood a frame ago
      for (const who of [one, other]) if (last && (list[who] === 1) !== (last[who] === 1)) changes[who] += 1;
      last = list;
    }
    console.log('   ', name, log.length, 'frames; comings and goings', JSON.stringify(changes), 'dearest pair', most.toFixed(2), 'ms');
    say(log.length > 100 && over === 0, name + ': no two are drawn for more than ' + TIME + ' ms');
    say(Object.values(changes).every((n) => n <= 6), name + ': nobody flickers');
    const video = page.video();
    await context.close();
    renameSync(await video.path(), out + '/' + name + '.webm');
  }
} finally { await browser.close(); }
console.log(failed ? failed + ' FAILED' : 'ALL OK');
process.exitCode = failed ? 1 : 0;
