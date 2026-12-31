// What somebody costs to draw, in milliseconds: DEV=<address> node world-models/town/near/shoot-cost.mjs WHO [LIKE FOLDER]
// WHO: one of public/world/near; with LIKE and FOLDER somebody who has no place there yet, in LIKE's place, as in shoot-turn.mjs. The three numbers go into "cost" in their person.json.
// WHO+OTHER: both of them together, as they stand in the town, seen from 2.2 m before the middle of them.
// Drawn in the town's own scene, with its sun and its surroundings, everything else out of sight; the same without him is taken off. (Drawn by himself he had no sun: a cheaper
// shader, and numbers a good deal too low, up to 31 Dec 2026 02:30.) Each is drawn 2 and 18 times into a picture of 2880 x 2000, the difference divided by 16, the least of 24:
// other programs on the card can only add time.
import { readFileSync } from 'node:fs';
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
    const least = (draw, target) => {
      let [few, many] = [1e9, 1e9];
      for (let i = 0; i < 24; i += 1) { few = Math.min(few, timed(draw, target, 2)); many = Math.min(many, timed(draw, target, 18)); }
      return +((many - few) / 16).toFixed(3);
    };
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    const out = { card: gl.getParameter(info.UNMASKED_RENDERER_WEBGL), triangles: group.children.map((m) => [m.name, m.geometry.index.count / 3]) };
    const children = [...group.children];
    // out of sight: all that is drawn but him. Lights stay.
    const hid = [];
    scene.traverse((o) => { if ((o.isMesh || o.isPoints || o.isLine || o.isSprite) && !own.flat().includes(o)) hid.push([o, o.layers.mask]); });
    out.shadow = least(() => { cast.scene.children = cast.children; renderer.render(cast.scene, cast.camera); cast.scene.children = []; }, cast.target);
    const cam = camera.clone();
    cam.clearViewOffset();
    cam.fov = 50; cam.aspect = 1.44; cam.updateProjectionMatrix();
    for (const d of window.__pair ? [2.2] : at) {
      const a = 195 * Math.PI / 180;
      cam.position.set(f.x + Math.sin(a) * d, f.y + 1.6, f.z + Math.cos(a) * d);
      cam.lookAt(f.x, f.y + (d < 1 ? 1.3 : 1), f.z);
      if (window.__pair) { const { mx, mz, nx, nz } = window.__pair; cam.position.set(mx + nx * d, f.y + 1.6, mz + nz * d); cam.lookAt(mx, f.y + 1, mz); }
      cam.updateMatrixWorld(true);
      for (const [o] of hid) o.layers.mask = 0;
      const seen = [];
      for (const g of groups) for (let o = g; o; o = o.parent) if (!o.visible) { seen.push(o); o.visible = true; }
      const without = (() => { groups.forEach((g) => { g.children = []; }); const t = least(() => renderer.render(scene, cam), big); groups.forEach((g, i) => { g.children = own[i]; }); return t; })();
      const mine = () => +(least(() => renderer.render(scene, cam), big) - without).toFixed(3);
      const row = { empty: without, all: mine() };
      if (!window.__pair) for (const m of children.filter((c) => !/first/.test(c.name))) { group.children = [...children.filter((c) => c.name === m.name.replace('near-', 'near-first-')), m]; row[m.name] = mine(); }
      groups.forEach((g, i) => { g.children = own[i]; });
      for (const [o, mask] of hid) o.layers.mask = mask;
      for (const o of seen) o.visible = false;
      out[d] = row;
    }
    return out;
  }, [Number(process.env.SIZE ?? 1), process.env.AT ? [Number(process.env.AT)] : [0.6, 0.9, 2.2]]);
  console.log(JSON.stringify(said, null, 1));
  if (errors.length) console.log('ERRORS', errors);
} finally { await browser.close(); }
