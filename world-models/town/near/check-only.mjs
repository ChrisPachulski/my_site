// Whoever has a body of their own (src/world/village/near.js) is drawn from it and from nothing else, at every distance: DEV=<dev server> node world-models/town/near/check-only.mjs [WHO ...]
// It believes the picture and not the page. Of each person, from 3 to 70 m: their own bodies are taken out of the scene, and what is left is drawn twice, once from just before them on and once from just behind them on. Where the two differ on the
// upper half of where they stood, something else stands in their place: the town's plain figure. Half of it has to differ (the rim of a basin somebody leans on is there too, and is a fifth of it). That the eye of this check is open is proved each time with their own body left in: then the two must differ.
//   --count   instead: how many draws and triangles a frame is from the street's mouth and from the end of the street (scripts/time-village.mjs), with and without the bodies of their own
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const count = process.argv.includes('--count');
const shots = process.argv.find((a) => a.startsWith('--shots='))?.slice(8);      // a folder: a picture of every look with more than a fifth of somebody covered, and who stands within two metres of them
const asked = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const FAR = [3, 6, 10, 14, 18, 22, 30, 45, 60, 70];
const STANDS = { 'street-mouth': { at: [-1.6, 78], look: [2, 100] }, 'street-mouth, to the square': { at: [-1.6, 78], look: [0, 45] }, post: { at: [-2.3, 143.6], look: [-4.6, 144.5] }, piazza: { at: [0, 62], look: [0, 30] } };
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
let wrong = 0;
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.setDefaultTimeout(240000);
  page.on('pageerror', (e) => { console.log('PAGE', e.message); wrong += 1; });
  await page.addInitScript(() => {
    localStorage.setItem('display-mode', 'office-hours');
    const G = WebGL2RenderingContext.prototype;
    const sum = window.__drawn = { draws: 0, triangles: 0 };
    const wrap = (k, n) => { const was = G[k]; G[k] = function (...a) { sum.draws += 1; if (a[0] === 4) sum.triangles += n(a) / 3; return was.apply(this, a); }; };
    wrap('drawElements', (a) => a[1]);
    wrap('drawArrays', (a) => a[2]);
    const ext = G.getExtension;
    G.getExtension = function (name) { const e = ext.call(this, name); if (name === 'WEBGL_multi_draw' && e && !e.__counted) { e.__counted = true; const was = e.multiDrawElementsWEBGL.bind(e); e.multiDrawElementsWEBGL = (...a) => { sum.draws += 1; for (let i = 0; i < a[6]; i += 1) sum.triangles += a[1][a[2] + i] / 3; return was(...a); }; } return e; };
  });
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  for (let go = 0; ; go += 1) { try { await page.waitForSelector('html[data-world="live"]', { timeout: 60000 }); break; } catch (e) { if (go > 3) throw e; await page.reload({ waitUntil: 'domcontentloaded' }); } }
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built);
  // what is drawn the moment the door opens, before the rest of the town is there
  await page.waitForFunction(() => window.__near?.().length > 0);
  const first = await page.evaluate(() => window.__near().filter((q) => q.body === 'nobody').map((q) => q.id));
  if (first.length) { console.log('not there when the door opens: ' + first.join(' ')); wrong += 1; }
  await page.evaluate(() => window.__village.settled());
  await page.evaluate(() => {
    const frames = (n) => new Promise((go) => { let k = n; const on = () => { window.__world.wake(); k -= 1; if (k < 0) go(); else requestAnimationFrame(on); }; on(); });
    const put = (x, z, tx, tz) => window.__walk.debug().run({ from: { x, z, level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(x - tx, z - tz), held: [], dt: 0, frames: 0 });
    window.__to = async (x, z, tx, tz, n = 4) => { put(x, z, tx, tz); await frames(n); };
    const { renderer } = window.__world.inspect();
    let Target = null;
    const was = renderer.setRenderTarget.bind(renderer);
    renderer.setRenderTarget = (t, ...r) => { if (t && !Target) Target = t.constructor; return was(t, ...r); };
    const bodies = () => { const all = []; window.__world.inspect().scene.traverse((o) => { if (o.name === 'near-cloth' || o.name === 'light-cloth') all.push(o.parent); }); return all; };
    window.__bodies = bodies;
    window.__stands = (x, z, far) => {
      const { scene, camera } = window.__world.inspect();
      const [W, H] = [1280, 800];
      const target = window.__rt ??= new Target(W, H, { type: 1015, format: 1023 });
      const shoot = (near) => {
        const [n, t] = [camera.near, renderer.toneMapping];
        camera.near = near; camera.updateProjectionMatrix(); renderer.toneMapping = 0;
        const before = renderer.getRenderTarget();
        renderer.setRenderTarget(target); renderer.clear(); renderer.render(scene, camera);
        const px = new Float32Array(W * H * 4); renderer.readRenderTargetPixels(target, 0, 0, W, H, px);
        renderer.setRenderTarget(before); camera.near = n; camera.updateProjectionMatrix(); renderer.toneMapping = t;
        return px;
      };
      const differ = (p, q, i) => Math.abs(p[i * 4] - q[i * 4]) + Math.abs(p[i * 4 + 1] - q[i * 4 + 1]) + Math.abs(p[i * 4 + 2] - q[i * 4 + 2]) > 0.02;
      const mine = bodies().filter((g) => Math.hypot(g.matrixWorld.elements[12] - x, g.matrixWorld.elements[14] - z) < 0.3);
      const were = mine.map((g) => g.visible);
      const figures = [...new Set(mine.map((g) => g.parent))];
      const stood = figures.map((f) => f.visible);
      // whether their own body is drawn as the page has it; and then it is put there whether or not it is, to learn where they stand: a page that had hidden it once passed as one in which nobody could be seen
      const drawn = mine.filter((g) => { for (let o = g; o; o = o.parent) if (!o.visible) return false; return true; }).length;
      const light = mine.find((g) => g.getObjectByName('light-cloth'));
      if (!drawn && light) { light.visible = true; light.parent.visible = true; const many = window.__world.inspect().scene.getObjectByName('village-near-many'); if (many) many.visible = true; light.updateWorldMatrix(true, true); }
      const [before, behind] = [Math.max(0.1, far - 0.8), far + 0.8];
      const [own, past, page_] = [shoot(before), shoot(behind), shoot(camera.near)];
      for (const g of mine) g.visible = false;
      const gone = shoot(camera.near);
      figures.forEach((f, i) => { f.visible = stood[i]; });
      const [left, leftPast] = [shoot(before), shoot(behind)];
      mine.forEach((g, i) => { g.visible = were[i]; });
      let [rows, all] = [[], []];
      for (let i = 0; i < W * H; i += 1) if (differ(own, left, i)) { all.push(i); rows.push(Math.floor(i / W)); }
      if (!all.length) return { n: 0 };
      const clear = all.filter((i) => differ(page_, gone, i)).length / all.length;      // with everything that stands before them, which the other pictures cut away: a house hides them by right
      rows.sort((p, q) => p - q);
      const mid = rows[Math.floor(rows.length / 2)];      // the picture is read from below: over the middle is the upper half
      const upper = all.filter((i) => Math.floor(i / W) >= mid);
      return { n: upper.length, open: upper.filter((i) => differ(own, past, i)).length / upper.length, other: upper.filter((i) => differ(left, leftPast, i)).length / upper.length, drawn, clear };
    };
  });
  const people = (await page.evaluate(() => { const near = new Set(window.__near().map((q) => q.id)); return window.__village.probe().figures.filter((f) => near.has(f.id)).map((f) => ({ id: f.id, x: f.x, z: f.z })); })).filter((f) => !asked.length || asked.includes(f.id));
  if (count) {
    for (const [name, { at, look }] of Object.entries(STANDS)) {
      await page.evaluate(([a, l]) => window.__to(a[0], a[1], l[0], l[1], 30), [at, look]);
      const say = await page.evaluate(async () => {
        const one = async () => { const s = { ...window.__drawn }; for (let i = 0; i < 20; i += 1) { window.__world.wake(); await new Promise((go) => requestAnimationFrame(go)); } return { draws: (window.__drawn.draws - s.draws) / 20, triangles: (window.__drawn.triangles - s.triangles) / 20 }; };
        const all = await one();
        const own = window.__bodies();
        for (const g of own) for (const m of g.children) m.layers.mask = 0;
        const without = await one();
        for (const g of own) for (const m of g.children) m.layers.mask = 1;
        return { all, without, in: window.__near().filter((q) => q.seen).map((q) => q.id + ' ' + q.far.toFixed(0) + ' m ' + q.body) };
      });
      console.log(name + ': ' + say.all.draws.toFixed(1) + ' draws, ' + Math.round(say.all.triangles) + ' triangles; without their bodies ' + say.without.draws.toFixed(1) + ' and ' + Math.round(say.without.triangles) + '; in view ' + say.in.length + ': ' + say.in.join(', '));
    }
  } else {
    let [looked, hid, nowhere, most] = [0, 0, 0, 0];
    for (const f of people) for (const far of FAR) {
      let [best, stood] = [null, 0];
      for (const side of [0, 45, 90, 135, 180, 225, 270, 315]) {
        const a = (side * Math.PI) / 180;
        await page.evaluate((p) => window.__to(...p), [f.x + Math.sin(a) * far, f.z + Math.cos(a) * far, f.x, f.z]);
        if (!(await page.evaluate(([x, z]) => { const d = window.__walk.debug(); return d.room('town', x, z) >= d.CLEAR; }, [f.x + Math.sin(a) * far, f.z + Math.cos(a) * far]))) continue;      // nobody can stand there: out of the inside of a house everybody is hidden
        stood += 1;
        const got = await page.evaluate((p) => window.__stands(...p), [f.x, f.z, far]);
        if (got.n > 30000 / (far * far) && !(got.open < 0.5) && got.clear > 0.5 && !(best?.other < got.other)) {
          best = { side, ...got };
          if (got.drawn !== 1 || got.other <= 0.5) break;             // a neighbour shoulder to shoulder covers them from one side; somebody who stands in them does from all
        }
      }
      if (!best) { if (stood) hid += 1; else nowhere += 1; continue; }
      looked += 1;
      most = Math.max(most, best.other);
      if (shots && best.other > 0.2) {
        const a = (best.side * Math.PI) / 180;
        await page.evaluate((p) => window.__to(...p), [f.x + Math.sin(a) * far, f.z + Math.cos(a) * far, f.x, f.z]);
        const beside = await page.evaluate(([x, z, s, c]) => window.__village.probe().figures.map((q) => ({ id: q.id, far: Math.hypot(q.x - x, q.z - z), before: (q.x - x) * s + (q.z - z) * c })).filter((q) => q.far > 0.01 && q.far < 2).sort((p, q) => p.far - q.far).map((q) => q.id + ' ' + q.far.toFixed(2) + ' m off, ' + Math.abs(q.before).toFixed(2) + (q.before > 0 ? ' nearer' : ' farther')), [f.x, f.z, Math.sin(a), Math.cos(a)]);
        await page.screenshot({ path: shots + '/' + f.id + '-' + far + 'm.png' });
        console.log(f.id + ' from ' + far + ' m, side ' + best.side + ': ' + (100 * best.other).toFixed(0) + ' % covered; beside them ' + (beside.join(', ') || 'nobody'));
      }
      if (best.other > 0.5 || best.drawn !== 1) { wrong += 1; console.log('FAIL ' + f.id + ' from ' + far + ' m, side ' + best.side + ': ' + (100 * best.other).toFixed(0) + ' % of their upper half is still somebody without their own body; bodies of their own drawn: ' + best.drawn); }
    }
    console.log((wrong ? 'FAILED' : 'PASSED') + ' check-only: ' + people.length + ' people, ' + looked + ' looks between ' + FAR[0] + ' and ' + FAR.at(-1) + ' m, at most ' + (100 * most).toFixed(0) + ' % of anybody is something else, ' + hid + ' more where they cannot be seen from any of eight sides, ' + nowhere + ' where nobody can stand');
    if (!looked) wrong += 1;
  }
} finally { await browser.close(); }
process.exit(wrong ? 1 : 0);
