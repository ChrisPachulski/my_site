// Somebody who has no place in the town's files yet, seen from all round in the page itself, dressed as plain.py dresses them:
//   DEV=<address> node world-models/town/near/shoot-turn.mjs WHO LIKE FOLDER OUTFOLDER
// FOLDER holds WHO.near and its four pictures; LIKE is the figure of the town in whose place they stand. The page is told so on its way here: nothing of it is in the code.
// Everything else is left undrawn. OUTFOLDER/grey-*.png: all of one grey; full-*.png: as they are. SHOTS=face,cheek MODES=full takes only those; SQUEEZED=1 the pictures as they are sent.
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, readFileSync } from 'node:fs';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const [who, like, folder, out] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
try {
  const page = await browser.newPage({ viewport: { width: 1200, height: 1000 }, deviceScaleFactor: 2 });
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/vite|preload|DevTools/.test(m.text())) console.log(m.type(), m.text().slice(0, 900)); });
  page.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await page.route('**/src/world/village/index.js*', async (route) => {
    const res = await route.fetch();
    await route.fulfill({ response: res, body: (await res.text()).replace(/const NEAR = new Set\([^;]*\);/, () => 'const NEAR = new Set(' + JSON.stringify([like]) + ');') });
  });
  await page.route('**/world/near/' + like + '*', (route) => {
    const file = folder + '/' + who + new URL(route.request().url()).pathname.split('/near/' + like)[1];
    const raw = folder + '/../sheets/' + file.split(who + '-').pop().replace('.avif', '.png');      // not squeezed yet: as it was painted
    if (!process.env.SQUEEZED && file.endsWith('.avif') && existsSync(raw)) return route.fulfill({ body: readFileSync(raw), contentType: 'image/png' });
    return existsSync(file) ? route.fulfill({ body: readFileSync(file), contentType: file.endsWith('.avif') ? 'image/avif' : 'application/octet-stream' }) : route.abort();
  });
  await page.route('**/world/near/relief-*', (route) => {
    const file = folder + '/' + new URL(route.request().url()).pathname.split('/').pop();
    return existsSync(file) ? route.fulfill({ body: readFileSync(file), contentType: 'image/avif' }) : route.abort();
  });
  await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  for (let go = 0; ; go += 1) {
    try { await page.waitForSelector('html[data-world="live"]', { timeout: 50000 }); break; } catch (e) { if (go > 3) throw e; await page.reload({ waitUntil: 'domcontentloaded' }); }
  }
  await page.locator('.walk-enter').click({ timeout: 60000 });
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
  await page.evaluate(() => window.__village.settled());
  await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
  const view = (deg, d, look, eye, fov) => page.evaluate(([id, deg_, d_, look_, eye_, fov_]) => {
    const f = window.__village.probe().figures.find((q) => q.id === id);
    let mesh = null;
    window.__world.inspect().scene.traverse((o) => { if (o.name === 'near-skin') mesh = o; });
    const yaw = mesh ? Math.atan2(mesh.matrixWorld.elements[8], mesh.matrixWorld.elements[10]) : 0;
    const a = yaw + (deg_ * Math.PI) / 180;
    window.__walk.debug().run({ from: { x: f.x + Math.sin(a) * 1.2, z: f.z + Math.cos(a) * 1.2, level: 'town', stair: false, pitch: 0 }, yaw: a, held: [], dt: 0, frames: 0 });
    const c = window.__world.inspect().camera.clone();
    c.clearViewOffset();
    const y = mesh ? mesh.matrixWorld.elements[13] : f.y;
    c.position.set(f.x + Math.sin(a) * d_, y + eye_, f.z + Math.cos(a) * d_);
    c.lookAt(f.x, y + look_, f.z);
    window.__world.setView({ pos: c.position.clone(), quat: c.quaternion.clone(), fov: fov_ }, 0);
  }, [like, deg, d, look, eye, fov]);
  await view(20, 1.2, 1, 1.5, 40);
  await page.waitForFunction(() => { let n = 0; window.__world.inspect().scene.traverse((o) => { n += o.name === 'near-skin' ? 1 : 0; }); return n === 1; }, null, { timeout: 90000 });
  const high = await page.evaluate(() => {
    const { scene, renderer } = window.__world.inspect();
    // the rooms seen through doors are scenes of their own
    const draw = renderer.render.bind(renderer);
    renderer.render = (s, c) => {
      let n = 0;
      if (s !== scene) s.traverse((o) => { n += o.isMesh ? 1 : 0; });
      if (n < 5) draw(s, c);
    };
    // and no shade of the town's falls on them: its map is looked up beside itself
    scene.traverse((o) => { if (/^near-/.test(o.name)) for (const { uniforms } of [o.material].flat()) if (uniforms?.vlShadowM) { const m = uniforms.vlShadowM.value.clone(); m.elements[12] += 50; uniforms.vlShadowM = { value: m }; } });
    let top = 0;
    scene.traverse((o) => {
      if (o.name === 'near-skin') { const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i += 1) top = Math.max(top, p.getY(i)); }
    });
    return top;
  });
  console.log('HIGH', high.toFixed(3));
  // hidden anew before each picture: rooms and whoever stands about come in as one walks
  const alone = () => page.evaluate(() => {
    const { scene } = window.__world.inspect();
    const theirs = new Set();
    scene.traverse((o) => { if (/^near-/.test(o.name)) for (let q = o; q; q = q.parent) theirs.add(q); });
    scene.traverse((o) => {
      if (!(o.isMesh || o.isPoints || o.isLine || o.isSprite)) return;
      if (theirs.has(o)) { if (!/^near-/.test(o.name)) o.layers.disableAll(); return; }
      if (!o.userData.nfGone) { o.userData.nfGone = true; o.layers.disableAll(); Object.defineProperty(o, 'visible', { get: () => false, set() {}, configurable: true }); }
    });
  });
  const face = high - 0.115 * (high > 1.4 ? 1 : 0.95);
  const shots = [['front', 15, 3.0, high * 0.52, high * 0.62, 32 * (high / 1.75)], ['side', 100, 3.0, high * 0.52, high * 0.62, 32 * (high / 1.75)], ['back', 195, 3.0, high * 0.52, high * 0.62, 32 * (high / 1.75)], ['face', 12, 0.62, face, face + 0.02, 30], ['cheek', 62, 0.62, face, face + 0.03, 30], ['nape', 160, 0.68, face, face + 0.05, 30]];
  let settled = false;
  for (const mode of (process.env.MODES ?? 'full,grey').split(',')) {
    if (mode === 'grey') await page.evaluate(() => {
      const canvas = Object.assign(document.createElement('canvas'), { width: 4, height: 4 });
      const g = canvas.getContext('2d');
      g.fillStyle = '#a8a8a8';
      g.fillRect(0, 0, 4, 4);
      window.__world.inspect().scene.traverse((o) => {
        if (!/^near-/.test(o.name ?? '') || !o.material) return;
        for (const { uniforms } of [o.material].flat()) {
          if (uniforms?.nfColour?.value) { const was = uniforms.nfColour.value; const plain = new was.constructor(canvas); plain.colorSpace = was.colorSpace; plain.needsUpdate = true; uniforms.nfColour.value = plain; }
          if (uniforms?.nfDye) uniforms.nfDye.value.forEach((v, i) => v.setScalar([0.12, 0.34, 0.6][i]));
        }
      });
    });
    for (const [name, ...at] of shots.filter(([n]) => !process.env.SHOTS || process.env.SHOTS.split(',').includes(n))) {
      await view(...at);
      if (name === shots[0][0] || !settled) { await page.waitForTimeout(2500); await view(...at); settled = true; }      // they may still be turning to whoever has come
      await page.waitForTimeout(500);
      await alone();
      await page.waitForTimeout(300);
      const clad = await page.evaluate(() => {
        let far = NaN;
        window.__world.inspect().scene.traverse((o) => { if (o.name === 'near-cloth') far = o.visible && o.parent.visible ? o.material.uniforms.nfFar.value : NaN; });
        return Number.isFinite(far);
      });
      if (!clad) throw new Error('no clothes drawn: no picture taken of ' + name);
      await page.screenshot({ path: out + '/' + mode + '-' + name + '.png', clip: { x: 100, y: 0, width: 1000, height: 1000 } });
    }
  }
} finally { await browser.close(); }
