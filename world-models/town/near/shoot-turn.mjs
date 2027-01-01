// Somebody who has no place in the town's files yet, seen from all round in the page itself, dressed as plain.py dresses them:
//   DEV=<address> node world-models/town/near/shoot-turn.mjs WHO LIKE FOLDER OUTFOLDER
// FOLDER holds WHO.near and its four pictures; LIKE is the figure of the town in whose place they stand. The page is told so on its way here: nothing of it is in the code.
// Everything else is left undrawn. OUTFOLDER/grey-*.png: all of one grey; full-*.png: as they are. SHOTS=face,cheek MODES=full takes only those; SQUEEZED=1 the pictures as they are sent. FAR=1: each at the far end of what they do; FAR=0.4: so much of the way.
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync } from 'node:fs';
import { sent, stamp } from './stamp.mjs';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const [who, like, folder, out] = process.argv.slice(2);
// which of the town's bones are the two of an arm: for the elbow
const arm = process.env.SHOTS?.includes('elbow') ? ['upperarm.R', 'forearm.R'].map((q) => JSON.parse(execFileSync('node', ['world-models/town/near/figure.mjs', like])).bones.findIndex(([b]) => b === q)) : [];
mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
try {
  const page = await browser.newPage({ viewport: { width: 1200, height: 1000 }, deviceScaleFactor: 2 });
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/vite|preload|DevTools/.test(m.text())) console.log(m.type(), m.text().slice(0, 900)); });
  page.on('pageerror', (e) => console.log('PAGEERR', e.message));
  const files = sent(page);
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
  await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  for (let go = 0; ; go += 1) {
    try { await page.waitForSelector('html[data-world="live"]', { timeout: 50000 }); break; } catch (e) { if (go > 3) throw e; await page.reload({ waitUntil: 'domcontentloaded' }); }
  }
  await page.locator('.walk-enter').click({ timeout: 60000 });
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
  await page.evaluate(() => window.__village.settled());
  await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
  // Where they are at this moment, by their own bones: the lowest and the highest spot of all they are and wear, wherever the ground under them is (a step, a bench), and the middle of
  // their eyes, wherever they turn or stoop. deg: round them from the front.
  const view = (deg, d, what, fov) => page.evaluate(([id, deg_, d_, what_, fov_, arm_]) => {
    const f = window.__village.probe().figures.find((q) => q.id === id);
    const meshes = [];
    window.__world.inspect().scene.traverse((o) => { if (o.name === 'near-skin' || o.name === 'near-cloth') meshes.push(o); });
    const { atan2, cos, sin, min, max, PI } = Math;
    const yaw = meshes.length ? atan2(meshes[0].matrixWorld.elements[8], meshes[0].matrixWorld.elements[10]) : 0;
    const a = yaw + (deg_ * PI) / 180;
    window.__walk.debug().run({ from: { x: f.x + sin(a) * 1.2, z: f.z + cos(a) * 1.2, level: 'town', stair: false, pitch: 0 }, yaw: a, held: [], dt: 0, frames: 0 });
    let [low, top] = [Infinity, -Infinity];
    const eyes = [0, 0, 0, 0];
    const bend = [0, 0, 0, 0];
    for (const mesh of meshes) {
      const { position: p, nfWho: who, nfMuch: much, nfSort: sort } = mesh.geometry.attributes;
      const parts = mesh.material.uniforms.vlParts.value;
      const through = (m, o, v) => [0, 1, 2].map((r) => m[o + r] * v[0] + m[o + 4 + r] * v[1] + m[o + 8 + r] * v[2] + m[o + 12 + r]);
      for (let i = 0; i < p.count; i += 1) {
        let k = 0;
        for (let c = 1; c < 4; c += 1) if (much.getComponent(i, c) > much.getComponent(i, k)) k = c;
        const v = through(mesh.matrixWorld.elements, 0, through(parts, who.getComponent(i, k) * 16, [p.getX(i), p.getY(i), p.getZ(i)]));
        low = min(low, v[1]);
        top = max(top, v[1]);
        const of = (b) => [0, 1, 2, 3].reduce((n, c) => n + (Math.round(who.getComponent(i, c)) === b ? much.getComponent(i, c) : 0), 0);
        if (what_ === 'elbow' && mesh.name === 'near-skin' && of(arm_[0]) > 0.3 && of(arm_[1]) > 0.3) { v.forEach((q, c) => { bend[c] += q; }); bend[3] += 1; }
        if (mesh.name === 'near-skin' && sort.getX(i) > 5.5) { v.forEach((q, c) => { eyes[c] += q; }); eyes[3] += 1; }
      }
    }
    if (!meshes.length) [low, top] = [f.y, f.y + 1.7];
    const tall = top - low;
    const eye = eyes[3] ? eyes.slice(0, 3).map((q) => q / eyes[3]) : [f.x, top - 0.115, f.z];
    const [at, up, open] = what_ === 'whole' ? [[f.x, low + tall * 0.52, f.z], tall * 0.10, fov_ * (tall / 1.75)] : what_ === 'feet' ? [[f.x, low + 0.05, f.z], 0.10, fov_] : what_ === 'elbow' ? [bend.slice(0, 3).map((q) => q / bend[3]), 0.10, fov_] : [eye, what_, fov_];
    const c = window.__world.inspect().camera.clone();
    c.clearViewOffset();
    c.position.set(at[0] + sin(a) * d_, at[1] + up, at[2] + cos(a) * d_);
    c.lookAt(...at);
    window.__world.setView({ pos: c.position.clone(), quat: c.quaternion.clone(), fov: open }, 0);
    return `stands at ${(low - f.y).toFixed(2)} tall ${tall.toFixed(2)} eyes at ${(eye[1] - low).toFixed(3)}`;
  }, [like, deg, d, what, fov, arm]);
  await view(20, 1.2, 'whole', 40);
  await page.waitForFunction(() => { let n = 0; window.__world.inspect().scene.traverse((o) => { n += o.name === 'near-skin' ? 1 : 0; }); return n === 1; }, null, { timeout: 90000 });
  await page.evaluate(() => {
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
  });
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
  const shots = [['front', 15, 3.0, 'whole', 32], ['side', 100, 3.0, 'whole', 32], ['back', 195, 3.0, 'whole', 32], ['face', 12, 0.62, 0.02, 30], ['cheek', 62, 0.62, 0.03, 30], ['nape', 160, 0.68, 0.05, 30]];      // name, degrees, metres, all of them or how far over their eyes, how wide
  if (process.env.SHOTS?.includes('feet')) shots.push(['feet', 40, 0.9, 'feet', 34], ['feet-in', -75, 0.9, 'feet', 34], ['feet-out', 100, 0.9, 'feet', 34]);      // only when asked for
  if (process.env.SHOTS?.includes('eyes')) shots.push(['eyes', 12, 0.62, 0.02, 11], ['eyes-left', 40, 0.62, 0.02, 11], ['eyes-right', -20, 0.62, 0.02, 11]);
  if (process.env.SHOTS?.includes('elbow')) shots.push(['elbow', -10, 0.42, 'elbow', 30], ['elbow-out', -70, 0.42, 'elbow', 30], ['elbow-in', 45, 0.42, 'elbow', 30]);      // their right one, at the far end of what they do
  if (process.env.SHOTS?.includes('jaw')) shots.push(['jaw', 50, 0.55, -0.24, 34], ['jaw-right', -50, 0.55, -0.24, 34]);      // and from below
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
      if (name === shots[0][0]) console.log('HIGH', await view(...at));
      await page.waitForTimeout(500);
      await alone();
      await page.waitForTimeout(300);
      if (name.startsWith('elbow') || process.env.FAR) {
        await page.waitForFunction((at_) => { let far = 0; window.__world.inspect().scene.traverse((o) => { if (o.name === 'near-cloth') far = o.material.uniforms.nfFar.value; }); return at_ ? Math.abs(far - at_) < 0.04 : far > 0.9; }, process.env.FAR < 1 ? Number(process.env.FAR) : 0, { timeout: 60000, polling: 50 }).catch(() => console.log('their arm never goes far'));
        await view(...at);
      }
      const clad = await page.evaluate(() => {
        let far = NaN;
        window.__world.inspect().scene.traverse((o) => { if (o.name === 'near-cloth') far = o.visible && o.parent.visible ? o.material.uniforms.nfFar.value : NaN; });
        return Number.isFinite(far);
      });
      if (!clad) throw new Error('no clothes drawn: no picture taken of ' + name);
      const text = await stamp(page, files, like, { left: 100, names: { [like]: who } });
      if (name === shots[0][0]) console.log('STAMP', text);
      await page.screenshot({ path: out + '/' + mode + '-' + name + '.png', clip: { x: 100, y: 0, width: 1000, height: 1000 } });
    }
  }
} finally { await browser.close(); }
