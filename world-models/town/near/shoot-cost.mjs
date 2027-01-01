// What somebody costs to draw, in milliseconds: DEV=<address> node world-models/town/near/shoot-cost.mjs WHO [LIKE FOLDER]
// WHO: one of public/world/near; with LIKE and FOLDER somebody who has no place there yet, in LIKE's place, as in shoot-turn.mjs. FOLDER: hd-out/WHO/near.
// WHO+OTHER: both of them together, as they stand in the town: from so many metres (AT) off the nearer of them, from all round each and looking at the one, the other and between them, and of all those places
// the dearest. SAY=FILE.json writes it down for seal.mjs pair, which puts it into src/world/village/pairs.js.
// SAY=FILE.json of one person alone is for set-cost.mjs, which takes nothing else: the three numbers, the sum of the file that was timed, the card, and how many of the single hairs were drawn from each distance.
// At each distance they have as many as the page gives them there (one.js, hairShare()); up to 1 Jan 2027 they had those of 2.2 m at every one, and every cost of before then is too low.
// Drawn in the town's own scene, with its sun and its surroundings, everything else out of sight; the same without him is taken off. (Drawn by himself he had no sun: a cheaper
// shader, and numbers a good deal too low, up to 31 Dec 2026 02:30.) Each is drawn 2 and 18 times into a picture of 2880 x 2000, the difference divided by 16, the least of 24:
// other programs on the card can only add time.
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
const errors = [];
const [who, like = who, folder] = process.argv.slice(2);
if (!who) { console.error('shoot-cost.mjs WHO [LIKE FOLDER], or WHO+OTHER: more than one person is in public/world/near'); process.exit(1); }
const names = like.split('+');
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 2 });
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
  // TRY='[["from", "to"], ...]' puts other words into near.js on its way to the page, to see what they would save; SIZE=0.75 draws into a smaller picture; AT=0.6 only from there
  if (process.env.TRY) await page.route('**/src/world/village/near.js*', async (route) => {
    const res = await route.fetch();
    let body = await res.text();
    for (const [a, b] of JSON.parse(process.env.TRY)) { if (!body.includes(a)) throw new Error('not in near.js: ' + a); body = body.replaceAll(a, () => b); }
    await route.fulfill({ response: res, body });
  });
  {
    await page.route('**/src/world/village/index.js*', async (route) => {
      const res = await route.fetch();
      await route.fulfill({ response: res, body: (await res.text()).replace(/const NEAR = new Set\([^;]*\);/, () => 'const NEAR = new Set(' + JSON.stringify(names) + ');') });
    });
    if (folder) await page.route('**/world/near/' + like + '*', (route) => {
      const end = new URL(route.request().url()).pathname.split('/near/' + like)[1];
      const raw = folder + '/../sheets/' + end.slice(1).replace('.avif', '.png');
      return end.endsWith('.avif') ? route.fulfill({ body: readFileSync(raw), contentType: 'image/png' }) : route.fulfill({ body: readFileSync(folder + '/' + who + end), contentType: 'application/octet-stream' });
    });
  }
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  for (let go = 0; ; go += 1) {
    try { await page.waitForSelector('html[data-world="live"]', { timeout: 60000 }); break; } catch (e) { if (go > 3) throw e; await page.reload({ waitUntil: 'domcontentloaded' }); }
  }
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
  await page.evaluate(() => window.__village.settled());
  await page.evaluate(([id, other]) => {
    const { renderer } = window.__world.inspect();
    const was = renderer.render.bind(renderer);
    renderer.render = (scene, camera) => {
      if (scene.isScene && !window.__sun) scene.traverse((o) => { if (o.isDirectionalLight) (window.__sun ??= []).push([o.visible, o.intensity, o.color.getHexString(), o.parent?.name, o.parent?.type]); });
      if (camera.isOrthographicCamera && scene.children?.[0]?.name === 'near-cloth') window.__cast = { scene, camera, children: [...scene.children], target: renderer.getRenderTarget() };
      return was(scene, camera);
    };
    const f = window.__village.probe().figures.find((q) => q.id === id);
    window.__him = f;
    const g = window.__village.probe().figures.find((q) => q.id === other) ?? f;
    // before the middle of them, square to the line between two
    const [mx, mz, l] = [(f.x + g.x) / 2, (f.z + g.z) / 2, Math.hypot(g.x - f.x, g.z - f.z)];
    const [nx, nz] = l ? [(g.z - f.z) / l, -(g.x - f.x) / l] : [0, -1];
    window.__pair = l ? { mx, mz, nx, nz } : null;
    window.__walk.debug().run({ from: { x: mx + nx * 2.2, z: mz + nz * 2.2, level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(nx, nz), held: [], dt: 0, frames: 0 });
  }, names);
  await page.waitForFunction((many) => { let n = 0; window.__world.inspect().scene.traverse((o) => { n += o.name === 'near-cloth' && o.parent.visible && o.material.uniforms.nfShown.value === 1 ? 1 : 0; }); return window.__cast && n === many; }, names.length, { timeout: 60000 });
  await page.waitForTimeout(2000);
  const said = await page.evaluate(async ([size, at]) => {
    const { renderer, camera, scene } = window.__world.inspect();
    const f = window.__him;
    const cast = window.__cast;
    const groups = [];
    scene.traverse((o) => { if (o.name === 'near-cloth' && o.parent.visible) groups.push(o.parent); });
    const group = window.__pair ? groups[0] : cast.children[0].parent;
    if (!window.__pair) groups.splice(0, 9, group);
    const own = groups.map((g) => [...g.children]);
    const RT = cast.target.constructor;
    const gl = renderer.getContext();
    const big = new RT(Math.round(2880 * size), Math.round(2000 * size));
    const px = new Uint8Array(4);
    const timed = (draw, target, n) => {
      const auto = renderer.autoClear;
      renderer.autoClear = true;
      const from = performance.now();
      for (let i = 0; i < n; i += 1) { renderer.setRenderTarget(target); draw(); }
      renderer.setRenderTarget(big);
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
      const took = performance.now() - from;
      renderer.setRenderTarget(null);
      renderer.autoClear = auto;
      return took;
    };
    const least = (draw, target, times = 24) => {
      let [few, many] = [1e9, 1e9];
      for (let i = 0; i < times; i += 1) { few = Math.min(few, timed(draw, target, 2)); many = Math.min(many, timed(draw, target, 18)); }
      return +((many - few) / 16).toFixed(3);
    };
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    const out = { card: gl.getParameter(info.UNMASKED_RENDERER_WEBGL), triangles: group.children.map((m) => [m.name, m.geometry.index.count / 3]) };
    const children = [...group.children];
    // out of sight: all that is drawn but him. Lights stay.
    const hid = [];
    const hidden = () => { hid.length = 0; scene.traverse((o) => { if ((o.isMesh || o.isPoints || o.isLine || o.isSprite) && !own.flat().includes(o)) hid.push([o, o.layers.mask]); }); };
    hidden();
    out.shadow = least(() => { cast.scene.children = cast.children; renderer.render(cast.scene, cast.camera); cast.scene.children = []; }, cast.target);
    const cam = camera.clone();
    cam.clearViewOffset();
    cam.fov = 50; cam.aspect = 1.44; cam.updateProjectionMatrix();
    const { hairShare } = await import('/src/world/village/one.js');      // the page's own
    // as many hairs as at so many metres, and back again
    const hairy = (g, far) => {
      const mesh = g.children.find((m) => m.name === 'near-hair'); if (!mesh) return () => {};
      const { flat, all } = mesh.geometry.userData; const { nfMore } = [mesh.material].flat()[0].uniforms; const was = [mesh.geometry.drawRange.count, nfMore.value];
      const part = hairShare(far);
      mesh.geometry.setDrawRange(0, flat + Math.floor(((all - flat) * part) / 36) * 36); nfMore.value = part ** -0.6;
      return () => { mesh.geometry.setDrawRange(0, was[0]); nfMore.value = was[1]; };
    };
    if (window.__pair) {
      const spots = groups.map((g) => g.getWorldPosition(camera.position.clone()));
      const cost = (p, times) => {
        cam.position.set(p.x, f.y + 1.6, p.z); cam.lookAt(p.lx, f.y + (p.d < 1 ? 1.3 : 1), p.lz); cam.updateMatrixWorld(true);
        for (const [o] of hid) o.layers.mask = 0;
        const back = groups.map((g, i) => hairy(g, Math.hypot(p.x - spots[i].x, p.z - spots[i].z)));
        groups.forEach((g) => { g.children = []; });
        const without = least(() => renderer.render(scene, cam), big, times);
        groups.forEach((g, i) => { g.children = own[i]; });
        const ms = least(() => renderer.render(scene, cam), big, times) - without;
        for (const b of back) b();
        for (const [o, mask] of hid) o.layers.mask = mask;
        return +ms.toFixed(3);
      };
      out.apart = +Math.hypot(spots[0].x - spots[1].x, spots[0].z - spots[1].z).toFixed(2);
      out.pair = at.map((d) => {
        const all = [];
        spots.forEach((s, i) => { const q = spots[1 - i]; for (let k = 0; k < 12; k += 1) {
          const [x, z] = [s.x + Math.sin((k * Math.PI) / 6) * d, s.z + Math.cos((k * Math.PI) / 6) * d]; if (Math.hypot(x - q.x, z - q.z) < d - 0.001) continue;
          for (const t of [0, 0.5, 1]) all.push({ d, x, z, lx: s.x + (q.x - s.x) * t, lz: s.z + (q.z - s.z) * t, before: i, deg: k * 30, toward: t });
        } });
        for (const p of all) p.rough = cost(p, 4);
        const few = all.sort((p, q) => q.rough - p.rough).slice(0, 5); for (const p of few) p.ms = cost(p);
        const { ms, before, deg, toward } = few.sort((p, q) => q.ms - p.ms)[0];
        return { d, ms, before, deg, toward, places: all.length };
      });
    }
    // Somebody alone is drawn as the page has them: the visitor goes to each distance and the page does with them what it does there, their hair, arms, clothes and eyes; then the clock.
    for (const d of window.__pair ? [] : at) {
      const a = 195 * Math.PI / 180;
      const hair = children.find((m) => m.name === 'near-hair');
      const { flat, all } = hair.geometry.userData; const { nfMore, nfTall, nfShown } = hair.material[0].uniforms;
      const part = () => (hair.geometry.drawRange.count - flat) / (all - flat);
      window.__walk.debug().run({ from: { x: f.x + Math.sin(a) * d, z: f.z + Math.cos(a) * d, level: 'town', stair: false, pitch: 0 }, yaw: a, held: [], dt: 0, frames: 0 });
      const since = performance.now(); let n = 0;
      while (n < 40) {
        await new Promise((r) => requestAnimationFrame(r));
        const right = group.visible && nfShown.value === 1 && Math.abs(part() - hairShare(d)) < 0.01 && Math.abs(nfMore.value - hairShare(d) ** -0.6) < 0.01 && children.every((m) => !m.userData.whole || m.material === m.userData.whole);
        n = right ? n + 1 : 0;
        if (performance.now() - since > 60000) throw new Error('from ' + d + ' m the page does not draw them whole with ' + hairShare(d).toFixed(3) + ' of their hairs, but shown ' + nfShown.value + ' with ' + part().toFixed(3));
      }
      hidden();
      const [share, tall] = [+part().toFixed(3), nfTall.value];
      nfTall.value = big.height;
      cam.position.set(f.x + Math.sin(a) * d, f.y + 1.6, f.z + Math.cos(a) * d);
      cam.lookAt(f.x, f.y + (d < 1 ? 1.3 : 1), f.z);
      cam.updateMatrixWorld(true);
      for (const [o] of hid) o.layers.mask = 0;
      const seen = [];
      for (const g of groups) for (let o = g; o; o = o.parent) if (!o.visible) { seen.push(o); o.visible = true; }
      const without = (() => { groups.forEach((g) => { g.children = []; }); const t = least(() => renderer.render(scene, cam), big); groups.forEach((g, i) => { g.children = own[i]; }); return t; })();
      const mine = () => +(least(() => renderer.render(scene, cam), big) - without).toFixed(3);
      const row = { hair: share, empty: without, all: mine() };
      for (const m of children.filter((c) => !/first/.test(c.name))) { group.children = [...children.filter((c) => c.name === m.name.replace('near-', 'near-first-')), m]; row[m.name] = mine(); }
      groups.forEach((g, i) => { g.children = own[i]; });
      for (const [o, mask] of hid) o.layers.mask = mask;
      for (const o of seen) o.visible = false;
      nfTall.value = tall;
      out[d] = row;
    }
    return out;
  }, [Number(process.env.SIZE ?? 1), process.env.AT ? process.env.AT.split(',').map(Number) : names.length > 1 ? [0.6, 0.75, 0.9, 1.2, 1.5, 2.2, 4] : [0.6, 0.9, 2.2]]);
  console.log(JSON.stringify(said, null, 1));
  if (said.pair && process.env.SAY) {
    const ms = said.pair.map((p) => p.ms);      // nearer is never cheaper: between two distances the page goes by the nearer
    writeFileSync(process.env.SAY, JSON.stringify({ who: names, near: names.map((n) => createHash('sha1').update(readFileSync(new URL('../../../public/world/near/' + n + '.near', import.meta.url))).digest('hex')), at: said.pair.map((p) => p.d), cost: ms.map((_, i) => Math.max(...ms.slice(i))), card: said.card }) + '\n');
  }
  if (!said.pair && process.env.SAY) {
    const at = Object.keys(said).filter((k) => said[k].all !== undefined).map(Number).sort((p, q) => p - q);
    const file = folder ? folder + '/' + who + '.near' : new URL('../../../public/world/near/' + who + '.near', import.meta.url);
    writeFileSync(process.env.SAY, JSON.stringify({ who, near: createHash('sha1').update(readFileSync(file)).digest('hex'), at, cost: at.map((k) => said[k].all), hair: at.map((k) => said[k].hair), card: said.card }) + '\n');
  }
  if (errors.length) console.log('ERRORS', errors);
} finally { await browser.close(); }
