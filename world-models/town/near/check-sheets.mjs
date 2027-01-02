// The pictures of somebody near are as large as the screen can show and no larger (src/world/village/sheets.js): DEV=<dev server> node world-models/town/near/check-sheets.mjs [WHO ...]
// 1. A smaller picture holds the very numbers the card made of the whole one: read back level by level, and none may differ.
// 2. At each distance each pair of pictures, cloth and skin, is drawn at every size in one frozen moment and laid over the same with both at full size. Said is the smallest size nobody could tell from it (no more than LOST of their dots off by more than SAME of 255), and what the rule gives:
//    the rule may never be under it.
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const asked = process.argv.slice(2);
const people = asked.length ? asked : ['talk-a'];
const [W, H] = [1920, 1080];
const SAME = 3;
const LOST = 0.001;                                                    // as sizes.mjs promises it: of all the dots they are drawn with
const FAR = [1.5, 2.5, 4, 6, 9, 13, 20, 30];
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
let wrong = 0;
try {
  for (const who of people) {
    const page = await browser.newPage({ viewport: { width: W, height: H } });
    page.setDefaultTimeout(240000);
    page.on('pageerror', (e) => { console.log('PAGE', e.message); wrong += 1; });
    page.on('console', (m) => { if (/world:|WebGL|GL_|THREE/.test(m.text())) console.log(m.text().slice(0, 400)); });
    await page.addInitScript(() => {
      localStorage.setItem('display-mode', 'office-hours');
      const real = performance.now.bind(performance);
      const raf = window.requestAnimationFrame.bind(window);
      let held = null;
      performance.now = () => held ?? real();
      window.requestAnimationFrame = (fn) => raf((t) => fn(held ?? t));
      window.__still = async (n = 1) => { held ??= real(); for (let i = 0; i < n; i += 1) { window.__world.wake(); await new Promise((go) => raf(go)); } };
    });
    await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('html[data-world="live"]');
    await page.locator('.walk-enter').click();
    await page.waitForFunction((id) => window.__village?.probe().built && window.__near?.().find((q) => q.id === id)?.light, who);
    await page.evaluate(() => window.__village.settled());
    await page.evaluate((id) => {
      const f = window.__village.probe().figures.find((q) => q.id === id);
      const debug = window.__walk.debug();
      const free = [];
      for (let deg = 0; deg < 360; deg += 5) { const a = (deg * Math.PI) / 180; let d = 1.5; while (d < 32 && debug.room('town', f.x + Math.sin(a) * d, f.z + Math.cos(a) * d) >= debug.CLEAR) d += 0.25; free.push([d, a]); }
      const [far, side] = free.sort((p, q) => q[0] - p[0])[0];
      window.__far = far;
      window.__to = (d) => debug.run({ from: { x: f.x + Math.sin(side) * d, z: f.z + Math.cos(side) * d, level: 'town', stair: false, pitch: 0 }, yaw: side, held: [], dt: 0, frames: 0 });
      window.__near.force[id] = 'whole';
      window.__near.sides[id] = [2048, 2048, 2048, 2048];
      window.__to(1.5);
    }, who);
    const fulls = await page.evaluate((id) => window.__near().find((q) => q.id === id).sheets.map((s) => s.full ?? 2048), who);
    const sized = (asked_) => { const sides = asked_.map((side, i) => Math.min(side, fulls[i])); return sizedTo(sides); };
    const sizedTo = (sides) => page.evaluate((s) => { window.__to(1.5);      /* larger pictures go to whoever the visitor is soonest at */ window.__near.sides[s[0]] = s[1]; }, [who, sides]).then(() => page.waitForFunction(([id, want]) => { window.__world.wake(); return window.__near().find((q) => q.id === id).sides?.join() === want; }, [who, sides.join()], { polling: 50 }));
    await page.waitForFunction((id) => { window.__world.wake(); return window.__near().find((q) => q.id === id).body === 'whole'; }, who, { polling: 100 });
    await sized([2048, 2048, 2048, 2048]);
    await page.evaluate(() => window.__still(3));
    // what is on the card, level by level
    const read = (i) => page.evaluate(([id, k]) => {
      const { renderer, scene } = window.__world.inspect();
      const gl = renderer.getContext();
      const f = window.__village.probe().figures.find((q) => q.id === id);
      let mesh = null;
      scene.traverse((o) => { if (o.name === (k < 2 ? 'near-cloth' : 'near-skin') && Math.hypot(o.matrixWorld.elements[12] - f.x, o.matrixWorld.elements[14] - f.z) < 0.3) mesh = o; });
      const map = mesh.material.uniforms[k % 2 ? 'nfLean' : 'nfColour'].value;
      const was = gl.getParameter(gl.READ_FRAMEBUFFER_BINDING);
      const fbo = gl.createFramebuffer();
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, fbo);
      const sums = {};
      const { width, height } = map.image;
      for (let level = 0; width >> level; level += 1) {
        const [w, h] = [width >> level, Math.max(1, height >> level)];
        gl.framebufferTexture2D(gl.READ_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, renderer.properties.get(map).__webglTexture, level);
        const px = new Uint8Array(w * h * 4);
        gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
        let [a, b, sum] = [1, 0, 0];
        for (const v of px) { a = (a + v) % 65521; b = (b + a) % 65521; sum += v; }
        sums[w] = [h, a, b, sum].join('.');
      }
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, was);
      gl.deleteFramebuffer(fbo);
      return sums;
    }, [who, i]);
    const full = [await read(0), await read(1), await read(2), await read(3)];
    await page.evaluate(() => {
      let Target = null;
      const { renderer } = window.__world.inspect();
      const was = renderer.setRenderTarget.bind(renderer);
      renderer.setRenderTarget = (t, ...r) => { if (t && !Target) Target = t.constructor; return was(t, ...r); };
      window.__kept = {};
      window.__shoot = async (d, w, h, keep) => {
        window.__to(d);
        await window.__still(6);
        const { scene, camera } = window.__world.inspect();
        const target = window.__rt ??= new Target(w, h, { type: 1015, format: 1023 });
        const before = renderer.getRenderTarget();
        renderer.setRenderTarget(target); renderer.clear(); renderer.render(scene, camera);
        const px = new Float32Array(w * h * 4);
        renderer.readRenderTargetPixels(target, 0, 0, w, h, px);
        renderer.setRenderTarget(before);
        const eye = (v) => 255 * Math.min(1, Math.max(0, v)) ** (1 / 2.2);
        if (keep === 'without') { window.__bare = px; return null; }
        // only the dots that are theirs: water runs and birds fly behind them whatever the clock says
        if (keep) { const mine = []; for (let i = 0; i < px.length; i += 4) if (Math.abs(px[i] - window.__bare[i]) + Math.abs(px[i + 1] - window.__bare[i + 1]) + Math.abs(px[i + 2] - window.__bare[i + 2]) > 0.01) mine.push(i); window.__kept[d] = { px, mine }; return mine.length; }
        const { px: own, mine } = window.__kept[d];
        let [most, off] = [0, 0];
        for (const i of mine) { const gap = Math.max(...[0, 1, 2].map((c) => Math.abs(eye(px[i + c]) - eye(own[i + c])))); if (gap > most) most = gap; if (gap > 3) off += 1; }
        return [most, off, mine.length];
      };
    });
    const far = FAR.filter((d) => d <= 32);
    const reach = await page.evaluate(() => window.__far);
    const at = far.filter((d) => d <= reach);
    for (const d of at) {
      for (const [body, keep] of [['nobody', 'without'], ['whole', 'with']]) { await page.evaluate(([id, k]) => { window.__near.force[id] = k; }, [who, body]); await page.evaluate(([q, w, h, k]) => window.__shoot(q, w, h, k), [d, W, H, keep]); }
    }
    // the same again with nothing changed: what the moment itself is off by
    const still = [];
    for (const d of at) still.push(await page.evaluate(([q, w, h]) => window.__shoot(q, w, h, ''), [d, W, H]));
    console.log(who + ': the same picture twice, on them: ' + at.map((d, i) => d + ' m ' + still[i][1] + ' of ' + still[i][2] + ' dots off by more than ' + SAME).join(', '));
    for (const [pair, k] of [['cloth', 0], ['skin', 2]]) {
      const need = Object.fromEntries(at.map((d) => [d, 2048]));
      const seen = Object.fromEntries(at.map((d) => [d, []]));
      for (const side of [1024, 512, ...(pair === 'skin' ? [256] : [])]) {
        await sized(k ? [2048, 2048, side, side] : [side, side, 2048, 2048]);
        for (const i of [k, k + 1]) { const got = await read(i); for (const [w, sum] of Object.entries(got)) if (sum !== full[i][w]) { wrong += 1; console.log('FAIL ' + who + ' ' + pair + ' at ' + side + ': level ' + w + ' is not what the card made of the whole one'); } }
        for (const d of at) { const [most, off, dots] = await page.evaluate(([q, w, h]) => window.__shoot(q, w, h, ''), [d, W, H]); seen[d].push(side + ': ' + most.toFixed(1) + ' (' + off + ' of ' + Math.round(dots) + ')'); if (off <= Math.max(1, LOST * dots) + still[at.indexOf(d)][1] && need[d] === side * 2) need[d] = side; }
      }
      await sized([2048, 2048, 2048, 2048]);
      const rule = await page.evaluate(async ([id, list, i]) => { const { sideFor } = await import('/src/world/village/sheets.js'); const out = {}; for (const d of list) { window.__to(d); await window.__still(2); const q = window.__near().find((p) => p.id === id); out[d] = Math.max(sideFor(q.sheets[i], q.near, i ? 256 : 512), sideFor(q.sheets[i + 1], q.near)); } return out; }, [who, at, k]);
      for (const d of at) { const bad = rule[d] < need[d]; if (bad) wrong += 1; console.log((bad ? 'FAIL ' : 'ok   ') + who + ' ' + pair + ' ' + d + ' m: needs ' + need[d] + ', the rule gives ' + rule[d] + '; most off, and dots off by more than ' + SAME + ', at ' + seen[d].join(', ')); }
    }
    await page.close();
  }
} finally { await browser.close(); }
console.log(wrong ? 'FAILED' : 'PASSED', 'check-sheets: ' + people.length + ' people');
process.exit(wrong ? 1 : 0);
