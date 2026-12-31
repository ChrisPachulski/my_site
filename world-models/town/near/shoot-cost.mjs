// What the old man costs to draw, in milliseconds: DEV=<address> node world-models/town/near/shoot-cost.mjs
// Each thing is drawn 2 and 6 times into a picture of 2880 x 2000, the difference divided by 4, the least of 30: other programs on the card can only add time.
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
const errors = [];
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 2 });
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  for (let go = 0; ; go += 1) {
    try { await page.waitForSelector('html[data-world="live"]', { timeout: 60000 }); break; } catch (e) { if (go > 3) throw e; await page.reload({ waitUntil: 'domcontentloaded' }); }
  }
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
  await page.evaluate(() => window.__village.settled());
  await page.evaluate(() => {
    const { renderer } = window.__world.inspect();
    const was = renderer.render.bind(renderer);
    renderer.render = (scene, camera) => {
      if (camera.isOrthographicCamera && scene.children?.[0]?.name === 'near-cloth') window.__cast = { scene, camera, children: [...scene.children], target: renderer.getRenderTarget() };
      return was(scene, camera);
    };
    const f = window.__village.probe().figures.find((q) => q.id === 'talk-a');
    window.__him = f;
    window.__walk.debug().run({ from: { x: f.x, z: f.z - 2, level: 'town', stair: false, pitch: 0 }, yaw: Math.PI, held: [], dt: 0, frames: 0 });
  });
  await page.waitForFunction(() => window.__cast, null, { timeout: 60000 });
  await page.waitForTimeout(2000);
  const said = await page.evaluate(async () => {
    const { renderer, camera } = window.__world.inspect();
    const f = window.__him;
    const cast = window.__cast;
    const group = cast.children[0].parent;
    const RT = cast.target.constructor;
    const gl = renderer.getContext();
    const big = new RT(2880, 2000);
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
      for (let i = 0; i < 30; i += 1) { few = Math.min(few, timed(draw, target, 2)); many = Math.min(many, timed(draw, target, 6)); }
      return +((many - few) / 4).toFixed(3);
    };
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    const out = { card: gl.getParameter(info.UNMASKED_RENDERER_WEBGL), triangles: group.children.map((m) => [m.name, m.geometry.index.count / 3]) };
    const children = [...group.children];
    out.shadow = least(() => { cast.scene.children = cast.children; renderer.render(cast.scene, cast.camera); cast.scene.children = []; }, cast.target);
    const cam = camera.clone();
    cam.clearViewOffset();
    cam.fov = 50; cam.aspect = 1.44; cam.updateProjectionMatrix();
    for (const d of [0.6, 0.9, 2.2]) {
      const a = 195 * Math.PI / 180;
      cam.position.set(f.x + Math.sin(a) * d, f.y + 1.6, f.z + Math.cos(a) * d);
      cam.lookAt(f.x, f.y + (d < 1 ? 1.3 : 1), f.z);
      cam.updateMatrixWorld(true);
      const row = { all: least(() => renderer.render(group, cam), big) };
      for (const m of children.filter((c) => !/first/.test(c.name))) { group.children = [...children.filter((c) => c.name === m.name.replace('near-', 'near-first-')), m]; row[m.name] = least(() => renderer.render(group, cam), big); }
      group.children = children;
      out[d] = row;
    }
    return out;
  });
  console.log(JSON.stringify(said, null, 1));
  if (errors.length) console.log('ERRORS', errors);
} finally { await browser.close(); }
