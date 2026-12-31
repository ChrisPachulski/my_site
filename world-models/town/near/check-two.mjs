// Are two who are met close by drawn one at a time? DEV=<address> node world-models/town/near/check-two.mjs OUTFOLDER
// The page is told of a second name, somebody who stands by the old man, and is given his files for it: nothing of that is in the code. The visitor walks from one to the other and
// back, and it is written down who is drawn close up at each step, and what is left of either once the visitor has gone.
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const out = process.argv[2];
mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
let failed = 0;
const say = (ok, what) => { if (!ok) failed += 1; console.log(ok ? 'ok  ' : 'FAIL', what); };
try {
  const entered = async (page) => {
    await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
    await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
    for (let go = 0; ; go += 1) {
      try { await page.waitForSelector('html[data-world="live"]', { timeout: 50000 }); break; } catch (e) { if (go > 3) throw e; await page.reload({ waitUntil: 'domcontentloaded' }); }
    }
    await page.locator('.walk-enter').click({ timeout: 60000 });
    await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
    await page.evaluate(() => window.__village.settled());
    await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
  };
  // who stands nearest to him
  let page = await browser.newPage({ viewport: { width: 1200, height: 900 } });
  await entered(page);
  const other = await page.evaluate(() => {
    const all = window.__village.probe().figures;
    const him = all.find((f) => f.id === 'talk-a');
    return all.filter((f) => f.id !== 'talk-a').map((f) => ({ id: f.id, far: Math.hypot(f.x - him.x, f.z - him.z) })).filter((f) => f.far > 1.2 && f.far < 9).sort((a, b) => a.far - b.far)[0];
  });
  console.log('THE OTHER', JSON.stringify(other));
  await page.close();
  page = await browser.newPage({ viewport: { width: 1200, height: 900 } });
  page.on('console', (m) => { if (/nobody nearer|near:/.test(m.text())) console.log('PAGE', m.text().slice(0, 300)); });
  await page.route('**/src/world/village/index.js*', async (route) => {
    const res = await route.fetch();
    const was = await res.text();
    const body = was.replace(/const NEAR = new Set\([^;]*\);/, () => 'const NEAR = new Set(' + JSON.stringify(['talk-a', other.id]) + ');');
    say(body !== was, 'the page is told of two names');
    await route.fulfill({ response: res, body });
  });
  await page.route('**/world/near/' + other.id + '*', async (route) => route.fulfill({ response: await route.fetch({ url: route.request().url().replace('/near/' + other.id, '/near/talk-a') }) }));
  await entered(page);
  const stand = (t, off = 1.1) => page.evaluate(([id, t_, off_]) => {
    const all = window.__village.probe().figures;
    const [a, b] = ['talk-a', id].map((q) => all.find((f) => f.id === q));
    const [dx, dz] = [b.x - a.x, b.z - a.z];
    const l = Math.hypot(dx, dz);
    const [x, z] = [a.x + dx * t_ + (dz / l) * off_, a.z + dz * t_ - (dx / l) * off_];
    window.__walk.debug().run({ from: { x, z, level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(x - a.x - dx * t_, z - a.z - dz * t_), held: [], dt: 0, frames: 0 });
    return { a: Math.hypot(x - a.x, z - a.z), b: Math.hypot(x - b.x, z - b.z) };
  }, [other.id, t, off]);
  const seen = () => page.evaluate((id) => {
    const { scene } = window.__world.inspect();
    const all = window.__village.probe().figures;
    const list = [];
    let kept = 0;
    scene.traverse((o) => {
      if (o.name !== 'near-cloth') return;
      kept += 1;
      if (!o.parent.visible || o.material.uniforms.nfShown.value < 1) return;
      const { x, z } = o.parent.parent.position;
      list.push(['talk-a', id].map((q) => ({ q, f: all.find((f) => f.id === q) })).sort((p, r) => Math.hypot(p.f.x - x, p.f.z - z) - Math.hypot(r.f.x - x, r.f.z - z))[0].q);
    });
    return { list, kept };
  }, other.id);
  await stand(0.5);
  await page.waitForFunction(() => { let n = 0; window.__world.inspect().scene.traverse((o) => { n += o.name === 'near-cloth' ? 1 : 0; }); return n === 2; }, null, { timeout: 60000 });
  say(true, 'both are ready');
  // every frame: how long two are drawn at once, and how long each is in coming or going
  await page.evaluate(() => {
    window.__both = { now: 0, most: 0, last: 0 };
    const look = (at) => {
      const b = window.__both;
      let n = 0;
      window.__world.inspect().scene.traverse((o) => { n += o.name === 'near-cloth' && o.parent.visible ? 1 : 0; });
      b.now = n > 1 ? b.now + Math.min(200, at - b.last) : 0;
      b.most = Math.max(b.most, b.now);
      b.last = at;
      requestAnimationFrame(look);
    };
    requestAnimationFrame(look);
  });
  const steps = Array.from({ length: 21 }, (_, i) => i / 20);
  let last = null;
  let changes = 0;
  let most = 0;
  for (const t of [...steps, ...steps.toReversed()]) {
    const far = await stand(t);
    await page.waitForTimeout(450);
    const { list } = await seen();
    most = Math.max(most, list.length);
    if (!list.length) continue;      // caught between the two, which __both times
    if (list[0] !== last) { changes += 1; console.log('    at', t.toFixed(2), 'metres to him', far.a.toFixed(2), 'to the other', far.b.toFixed(2), '->', list.join(' and ')); }
    [last] = list;
  }
  const both = await page.evaluate(() => Math.round(window.__both.most));
  say(most === 1, 'never more than one wholly drawn close up: at most ' + most);
  say(both > 100 && both < 480, 'while they change places both are drawn for ' + both + ' ms at most');
  say(changes === 3, 'they change places once on the way there and once on the way back: ' + (changes - 1));
  for (const [t, name] of [[0, 'at-him'], [1, 'at-the-other']]) {
    await stand(t, 2.2);
    await page.waitForTimeout(700);
    await page.screenshot({ path: out + '/' + name + '.png' });
  }
  // and away
  await page.evaluate(() => {
    const him = window.__village.probe().figures.find((f) => f.id === 'talk-a');
    const far = window.__village.probe().figures.map((f) => ({ f, d: Math.hypot(f.x - him.x, f.z - him.z) })).filter(({ d }) => d > 34).sort((p, r) => p.d - r.d)[0];
    window.__walk.debug().run({ from: { x: far.f.x + 1, z: far.f.z + 1, level: 'town', stair: false, pitch: 0 }, yaw: 0, held: [], dt: 0, frames: 0 });
  });
  await page.waitForFunction(() => { let n = 0; window.__world.inspect().scene.traverse((o) => { n += o.name === 'near-cloth' ? 1 : 0; }); return n === 0; }, null, { timeout: 20000 }).catch(() => {});      // a busy machine may draw nothing for a second or two
  const gone = await seen();
  say(gone.kept === 0, 'from far off neither is kept: ' + gone.kept);
  await stand(0);
  await page.waitForFunction(() => { let n = 0; window.__world.inspect().scene.traverse((o) => { n += o.name === 'near-cloth' && o.parent.visible && o.material.uniforms.nfShown.value === 1 ? 1 : 0; }); return n === 1; }, null, { timeout: 30000 }).catch(() => {});
  const back = await seen();
  say(back.list.length === 1 && back.list[0] === 'talk-a', 'and he is there again on coming back: ' + back.list);
  await page.close();
  // the change itself, forty times slower, to be looked at
  page = await browser.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2 });
  await page.route('**/src/world/village/index.js*', async (route) => {
    const res = await route.fetch();
    await route.fulfill({ response: res, body: (await res.text()).replace(/const NEAR = new Set\([^;]*\);/, () => 'const NEAR = new Set(' + JSON.stringify(['talk-a', other.id]) + ');') });
  });
  await page.route('**/world/near/' + other.id + '*', async (route) => route.fulfill({ response: await route.fetch({ url: route.request().url().replace('/near/' + other.id, '/near/talk-a') }) }));
  await page.route('**/src/world/village/one.js*', async (route) => {
    const res = await route.fetch();
    const was = await res.text();
    const body = was.replace(/FADE = 0?\.3/, 'FADE = 12');
    say(body !== was, 'and once more slowly');
    await route.fulfill({ response: res, body });
  });
  await entered(page);
  await stand(0, 1.9);
  await page.waitForFunction(() => { let n = 0; window.__world.inspect().scene.traverse((o) => { n += o.name === 'near-cloth' && o.material.uniforms.nfShown.value > 0 ? 1 : 0; }); return n > 0; }, null, { timeout: 60000 });
  for (const part of [0.15, 0.5, 0.85, 1]) {
    await page.waitForFunction((p) => { let n = 0; window.__world.inspect().scene.traverse((o) => { if (o.name === 'near-cloth') n = Math.max(n, o.material.uniforms.nfShown.value); }); return n >= p; }, part, { timeout: 60000 });
    await page.screenshot({ path: out + '/coming-' + Math.round(part * 100) + '.png' });
  }
} finally { await browser.close(); }
console.log(failed ? failed + ' FAILED' : 'ALL OK');
process.exitCode = failed ? 1 : 0;
