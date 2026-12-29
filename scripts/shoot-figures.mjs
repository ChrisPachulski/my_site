// Every person and creature of the town, from the same written spots each time, for a before and an after to be laid side by side:
// its face from 1 m in front at its own eye height, the same from half round, its hands and what they hold, the whole of it from
// 2.6 m, and from where a visitor first sees it. A dev server must be running. The frames are for a person to judge.
//
//   node scripts/shoot-figures.mjs <outdir> [--url http://localhost:5274/] [--mode day|night] [--only id,id] [--shots face,half,hands,body,far]
//                                  [--size 1200x1000] [--models dir]
//
// The spots are worked out of the figure as it stands: its eyes and hands are found on its own mesh, so a taller head is still met eye to
// eye. Who walks is met where they are at that moment, the visitor set down before them again and again until they are near enough to be drawn at the level that belongs there. FAR has the ones first seen from somewhere other than before them, [degrees round from the way it faces, metres off].
// --models dir: a .glb in it takes the place of the one of its name in public/world/village/ (export_site.py --out dir).
// It needs a browser of Playwright's; CHROMIUM_PATH names another.
import { chromium } from '@playwright/test';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { CAST } from '../src/world/village/plan.js';
import { DISTRICTS } from '../src/world/village/districts/index.js';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const out = path.resolve(args[0] && !args[0].startsWith('--') ? args[0] : 'figure-frames');
const url = flag('url', 'http://localhost:5274/');
const [width, height] = flag('size', '1200x1000').split('x').map(Number);
const only = flag('only')?.split(',');
const shots = flag('shots', 'face,half,hands,body,far').split(',');
const models = flag('models') && path.resolve(flag('models'));
const VILLAGE = path.resolve('public/world/village');
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const FAR = { companion: [150, 5], 'companion-2': [150, 5], 'companion-3': [150, 5], 'player-a': [60, 5], 'player-b': [-60, 5], watcher: [150, 5], smith: [-60, 5], apprentice: [50, 5], banker: [25, 5], client: [-140, 5] };
// What stands before some: a mask held up, a sheet hung out to dry, the end of a tank.
const FACE = { laundress: 84 };
const HALF = { player: -52, 'water-drawer': -48, laundress: 112 };
const BODY = { 'water-drawer': -26, laundress: 104, 'player-a': 60, 'player-b': -60, watcher: 60, smith: -40, apprentice: 40, banker: 32, client: -50 };

const cast = [...CAST.map((a) => ({ a, file: 'town' })), ...DISTRICTS.flatMap((d) => d.cast.map((a) => ({ a, file: d.id })))].filter(({ a }) => !only || only.includes(a.id));
// The names of a file's figures' bones, in the order the material numbers them.
function bonesOf(name) {
  const own = models && path.join(models, name);
  const buf = readFileSync(own && existsSync(own) ? own : path.join(VILLAGE, name));
  const json = JSON.parse(buf.subarray(20, 20 + buf.readUInt32LE(12)).toString('utf8'));
  return Object.fromEntries(json.nodes.filter((n) => n.name.startsWith('fig-')).map((n) => [n.name.slice(4), n.extras.bones.map(([b]) => b)]));
}

mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: GPU });
try {
  await Promise.all((flag('mode') ? [flag('mode')] : ['day', 'night']).map(async (mode) => {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    page.setDefaultTimeout(300000);
    if (models) await page.route('**/world/village/*.glb*', (r) => {
      const file = path.join(models, path.basename(new URL(r.request().url()).pathname));
      return existsSync(file) ? r.fulfill({ path: file, contentType: 'model/gltf-binary' }) : r.continue();
    });
    await page.routeWebSocket(/.*/, () => {});                         // no reload under the shutter when a file is saved
    page.on('pageerror', (e) => console.log(mode + ' page error: ' + e.message));
    page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) console.log(mode + ' console: ' + m.text().slice(0, 600)); });
    await page.addInitScript((theme) => localStorage.setItem('display-mode', theme), mode === 'day' ? 'office-hours' : 'after-hours');
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 300000 });
    await page.waitForSelector('html[data-world="live"]', { timeout: 300000 });
    await page.locator('.walk-enter').click();
    await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 300000 });
    await page.evaluate(() => window.__village.settled());
    await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
    const names = {};
    for (const { a, file } of cast) {
      if (a[mode].kind === 'nobody') continue;
      const key = file + '-' + mode + '.glb';
      const bones = (names[key] ??= bonesOf(key))[a[mode].figure] ?? [];
      for (const shot of shots) {
        if (shot === 'hands' && !bones.includes('hand.L')) continue;
        const round = { face: FACE[a.id] ?? 0, half: HALF[a.id] ?? 52, hands: FACE[a.id] ?? 18, body: BODY[a.id] ?? 28, far: (FAR[a.id] ?? [30])[0] }[shot];
        const off = { face: 1, half: 1, hands: 1, body: 2.6, far: (FAR[a.id] ?? [0, 5])[1] }[shot];
        // The visitor is set down there first, so that the figure turns to them as it would.
        const settle = { at: a.at, faces: a.faces, walks: !!a.path, round, off, shot, id: a.id, bones };
        await page.evaluate(({ at, faces, round, off }) => {
          const turn = Math.atan2(faces[0] - at[0], faces[1] - at[1]) + (round * Math.PI) / 180;
          window.__walk.debug().run({ from: { x: at[0] + Math.sin(turn) * off, z: at[1] + Math.cos(turn) * off, level: 'town', stair: false, pitch: 0 }, yaw: turn, held: [], dt: 0, frames: 0 });
        }, settle);
        if (a.path) await page.evaluate(async ({ id, round, off }) => {        // half a dozen steps of theirs, the visitor kept as far off as the picture is taken from
          const mesh = window.__world.inspect().scene.getObjectByName('actor-' + id);
          for (let n = 0; mesh && n < 48; n += 1) {
            const turn = mesh.rotation.y + (round * Math.PI) / 180;
            if (n % 8 === 0) window.__walk.debug().run({ from: { x: mesh.position.x + Math.sin(turn) * off, z: mesh.position.z + Math.cos(turn) * off, level: 'town', stair: false, pitch: 0 }, yaw: turn, held: [], dt: 0, frames: 0 });
            await new Promise((go) => requestAnimationFrame(go));
          }
        }, settle);
        else await page.waitForTimeout(1500);
        const got = await page.evaluate(({ shot, id, round, off, faces, at, walks, bones }) => {
          const { scene, camera, renderer } = window.__world.inspect();
          const mesh = scene.getObjectByName('actor-' + id);
          if (!mesh) return null;
          mesh.updateMatrixWorld(true);
          const g = mesh.geometry.attributes;
          const turns = mesh.userData.turns ?? mesh.material.userData.uniforms.vlParts.value;
          const V = camera.position.constructor;
          const M = camera.matrixWorld.constructor;
          const own = new M();
          const middle = (pick) => {
            const sum = new V(); const v = new V(); let n = 0;
            for (let i = 0; i < g.position.count; i += 1) if (pick(i)) { sum.add(v.fromBufferAttribute(g.position, i).applyMatrix4(own.fromArray(turns, g.vlPart.getX(i) * 16)).applyMatrix4(mesh.matrixWorld)); n += 1; }
            return n ? sum.divideScalar(n) : null;
          };
          const head = bones.indexOf('head');
          const eyes = middle((i) => Math.round(g.vlAux.getZ(i)) === 60) ?? middle((i) => g.vlPart.getX(i) === head);
          const hands = ['hand.L', 'hand.R'].map((b) => middle((i) => g.vlPart.getX(i) === bones.indexOf(b)));
          const turn = (walks ? mesh.rotation.y : Math.atan2(faces[0] - at[0], faces[1] - at[1])) + (round * Math.PI) / 180;
          if (walks) at = [mesh.position.x, mesh.position.z];
          const way = new V(Math.sin(turn), 0, Math.cos(turn));
          let look = eyes.clone(); const eye = eyes.clone(); let fov = 34;
          if (shot === 'face' || shot === 'half') { eye.addScaledVector(way, 1); look.y -= 0.03; }
          else if (shot === 'hands') {
            look = hands[0].clone().add(hands[1]).multiplyScalar(0.5);
            const wide = hands[0].distanceTo(hands[1]);
            eye.copy(look).addScaledVector(way, 0.62 + wide * 0.6).add(new V(0, 0.34, 0)); fov = 44;
          } else { const ground = window.__village.ground.height(at[0] + way.x * off, at[1] + way.z * off); eye.set(at[0] + way.x * off, ground + 1.6, at[1] + way.z * off); look.set(at[0], shot === 'body' ? (eyes.y + ground) / 2 + 0.06 : eyes.y - 0.4, at[1]); fov = shot === 'body' ? 46 : 60; }
          const c = camera.clone(); c.clearViewOffset(); c.position.copy(eye); c.lookAt(look);
          window.__world.setView({ pos: c.position.clone(), quat: c.quaternion.clone(), fov }, 0);
          window.__world.render();
          return { png: renderer.domElement.toDataURL('image/jpeg', 0.92), eye: eye.toArray().map((v) => +v.toFixed(2)), look: look.toArray().map((v) => +v.toFixed(2)), fov };
        }, settle);
        if (!got) { console.log(mode + ' ' + a.id + ': not there'); break; }
        writeFileSync(path.join(out, a.id + '-' + shot + '-' + mode + '.jpg'), Buffer.from(got.png.split(',')[1], 'base64'));
        console.log((a.id + '-' + shot + '-' + mode).padEnd(32) + 'eye ' + got.eye.join(' ') + ' look ' + got.look.join(' ') + ' fov ' + got.fov);
      }
    }
    await page.close();
  }));
} finally {
  await browser.close();
}
console.log('frames in ' + out);
