// Renders what the south door shows before walk mode: public/world/door-<day|night>.webp, one picture a
// register, from the town itself (src/world/village/). src/world/doorway.js says what each part of
// the picture is (CELLS) and draws the door with it.
//
//   node scripts/render-door-stills.mjs [--url http://127.0.0.1:5191/] [--mode day|night] [--png <dir>]
//
// Run by hand after the town changes, not in the build. With no --url it starts a dev server of its
// own. Each cell is drawn at three times its size and scaled down; the columns and the fountain are drawn over black
// and over white, which gives their outline. The quality is lowered until a file is under MAX_BYTES. --png also saves the
// picture uncompressed. CHROMIUM_PATH names the browser; without it Playwright's own is used.
import { chromium } from '@playwright/test';
import { mkdirSync, realpathSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const MAX_BYTES = 80_000;
const args = process.argv.slice(2);
const flag = (name) => { const i = args.indexOf('--' + name); return i < 0 ? null : args[i + 1]; };
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];

let server = null;
let url = flag('url');
if (!url) {
  server = await createServer({ root: ROOT, logLevel: 'error', server: { port: 0, fs: { allow: [ROOT, realpathSync(path.join(ROOT, 'node_modules'))] } } });
  await server.listen();
  url = server.resolvedUrls.local[0];
}
const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: GPU });
try {
  for (const mode of flag('mode') ? [flag('mode')] : ['day', 'night']) {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
    page.on('pageerror', (e) => { throw e; });
    await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('html[data-world="live"]', { timeout: 240000 });
    const { webp, png, quality } = await page.evaluate(draw, { max: MAX_BYTES, keep: !!flag('png') });
    await page.close();
    const bytes = Buffer.from(webp.slice(webp.indexOf(',') + 1), 'base64');
    if (!webp.startsWith('data:image/webp') || bytes.length > MAX_BYTES) throw new Error('FAILED: ' + mode + ' is ' + bytes.length + ' bytes at quality ' + quality);
    writeFileSync(path.join(ROOT, 'public', 'world', 'door-' + mode + '.webp'), bytes);
    if (png) {
      mkdirSync(flag('png'), { recursive: true });
      writeFileSync(path.join(flag('png'), 'door-' + mode + '.png'), Buffer.from(png.slice(png.indexOf(',') + 1), 'base64'));
    }
    console.log('wrote public/world/door-' + mode + '.webp (' + bytes.length + ' bytes, quality ' + quality + ')');
  }
} finally {
  await browser.close();
  await server?.close();
}

// In the page: the town built into the register on screen, then each cell drawn by the engine's own renderer.
async function draw({ max, keep }) {
  const { CELLS, EYE, PEOPLE, PICTURE } = await import('/src/world/doorway.js');
  const { KIND } = await import('/src/world/village/bundle.js');
  const { createVillage } = await import('/src/world/village/index.js');
  const engine = window.__world;
  engine.hurry(false);                                                // nobody comes to walk here, and the page's own building of it would wait for them with its last pieces
  const village = await createVillage(engine);
  await village.settled();                                           // the whole town: some of it shows over the forecourt's roofs
  const { renderer, scene, camera, annex } = engine.inspect();
  const { missing } = village.probe();
  if (missing.length) throw new Error('models missing: ' + missing.join(' '));
  // Stood at EYE, looking out: the lights as walk mode has them there, less the lamp the visitor carries.
  const at = camera.clone();
  at.position.set(...EYE);
  at.lookAt(0, EYE[1], 40);
  engine.setView({ pos: at.position.clone(), quat: at.quaternion.clone(), fov: 60, lamp: 0 }, 0);
  await new Promise((go) => setTimeout(go, 1500));
  engine.render();
  const town = annex.group;
  const named = (o, re) => re.test(o.userData.group ?? '') || re.test(o.name);
  for (const o of scene.children) if (!['village', 'lights'].includes(o.name) && !o.isLight) o.visible = false;
  const sky = scene.getObjectByName('sky-dome');
  const skyRoot = scene.children.find((o) => o !== town && !!o.getObjectByName('sky-dome'));
  const parts = [];
  town.traverse((o) => { if (o.isMesh) parts.push(o); });
  const blind = (o) => /^village-blind/.test(o.name) || (o.name === 'village-line' && o.renderOrder === 2);
  // Everybody is where the town has them when it comes: nobody has walked yet. Those at the fountain go with it.
  const figures = annex.village.figures.filter((f) => f.turns);
  const about = figures.filter((f) => f.mesh.position.z > PEOPLE.from && f.mesh.position.z < PEOPLE.to);
  const washing = figures.filter((f) => /^actor-(water|dabble)$/.test(f.mesh.name));
  const indoors = (o) => { for (let p = o; p && p !== town; p = p.parent) if (/^inside-/.test(p.name)) return true; return false; };       // seen from in there alone (interiors/)
  const middle = (o) => named(o, /^(village-)?middle$/) || o.name === 'actor-companion' || o.name === 'village-roamer' || washing.some((f) => f.mesh === o);
  // The doors of the houses one can go into are pieces apart (interiors/index.js hang()), which only the town's own culling draws.
  let hung = 0;
  for (const m of parts) {
    if (!m.userData.chunks) continue;
    const before = m.onBeforeRender;
    before(renderer, scene, null);
    const whole = m._multiDrawCounts[0];
    const doors = m.userData.chunks.filter((c) => c.kind === KIND.all && c.levels[0][0] >= whole);
    if (!doors.length) continue;
    hung += doors.length;
    m.onBeforeRender = (...of) => {
      before(...of);                                                 // all of it but such pieces, for a camera of ours (bundle.js meshOf())
      doors.forEach(({ levels: [[from, count]] }, i) => {
        m._multiDrawStarts[i + 1] = from * m.userData.bytes;
        m._multiDrawCounts[i + 1] = count;
      });
      m._multiDrawCount = doors.length + 1;
    };
  }
  if (!hung) throw new Error('no doors found to hang');
  // Which of the town's things and whether the sky are in a view.
  const show = (which, withSky = false) => {
    town.visible = true;
    for (const o of parts) o.visible = !blind(o) && !indoors(o) && !o.userData.gone && o.userData.part !== 'far' && which(o);
    skyRoot.visible = withSky;
    if (withSky) skyRoot.traverse((o) => { if (o.name === 'shaft') o.visible = false; });
    void sky;
  };
  const SS = 3;
  const canvas = renderer.domElement;
  const cam = camera.clone();
  cam.clearViewOffset();
  cam.matrixAutoUpdate = false;
  const shot = (size, clear, times = SS) => {
    renderer.setPixelRatio(1);
    renderer.setSize(size[0] * times, size[1] * times, false);
    renderer.setClearColor(clear ? 0xffffff : 0x000000, 1);
    cam.updateMatrixWorld(true);
    cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    renderer.render(scene, cam);
    const c = document.createElement('canvas');
    [c.width, c.height] = [size[0] * times, size[1] * times];
    c.getContext('2d', { willReadFrequently: true }).drawImage(canvas, 0, 0);
    return c;
  };
  const pose = (pos, look, up = [0, 1, 0]) => {
    cam.position.set(...pos);
    cam.up.set(...up);
    cam.updateMatrix();                                              // lookAt() reads the place from the matrix
    cam.lookAt(...look);
    cam.updateMatrix();
  };
  // From EYE, looking south: what lies between two distances from it.
  const seen = (c, near, far) => {
    pose(EYE, [EYE[0], EYE[1], EYE[2] + 1]);
    cam.projectionMatrix.makePerspective(c.x[0] * near, c.x[1] * near, c.y[1] * near, c.y[0] * near, near, far);
  };
  const out = document.createElement('canvas');
  [out.width, out.height] = PICTURE;
  const g = out.getContext('2d');
  g.imageSmoothingQuality = 'high';
  // A cell onto the picture, its edges drawn out into the gap round it, so a blurred read stays its own.
  const lay = (from, c, flip = false) => {
    const [x, y] = c.at;
    const [w, h] = c.size;
    const small = document.createElement('canvas');
    [small.width, small.height] = [w, h];
    const k = small.getContext('2d');
    k.imageSmoothingQuality = 'high';
    if (!flip) { k.translate(0, h); k.scale(1, -1); }                  // the picture's y runs with the cell's
    k.drawImage(from, 0, 0, w, h);
    g.imageSmoothingEnabled = false;
    for (const [dx, sx, ww, sw] of [[-3, 0, 3, 1], [w, w - 1, 3, 1], [0, 0, w, w]]) for (const [dy, sy, hh, sh] of [[-3, 0, 3, 1], [h, h - 1, 3, 1], [0, 0, h, h]]) g.drawImage(small, sx, sy, sw, sh, x + dx, y + dy, ww, hh);
    g.imageSmoothingEnabled = true;
  };
  const cutOut = (name) => {
    const c = CELLS[name];
    const black = shot(c.size, false);
    const white = shot(c.size, true);
    const b = black.getContext('2d').getImageData(0, 0, black.width, black.height);
    const w = white.getContext('2d').getImageData(0, 0, black.width, black.height);
    for (let i = 0; i < b.data.length; i += 4) {
      const a = 255 - Math.max(0, Math.min(255, ((w.data[i] - b.data[i]) + (w.data[i + 1] - b.data[i + 1]) + (w.data[i + 2] - b.data[i + 2])) / 3));
      w.data[i] = w.data[i + 1] = w.data[i + 2] = a;
    }
    white.getContext('2d').putImageData(w, 0, 0);
    lay(black, c);
    lay(white, CELLS[name + 'Cut']);
  };

  // What the still loses to being read between its pixels, put back: each pixel a little further from its neighbours.
  const crisp = (at, cells) => {
    for (const name of ['far', 'columns', 'floor']) {
      const { at: [x, y], size: [w, h] } = cells[name];
      const from = at.getImageData(x, y, w, h);
      const to = at.createImageData(w, h);
      to.data.set(from.data);
      const row = w * 4;
      for (let j = 1; j < h - 1; j += 1) for (let i = 1; i < w - 1; i += 1) for (let k = 0; k < 3; k += 1) {
        const p = j * row + i * 4 + k;
        const v = from.data[p];
        to.data[p] = v + 0.45 * (v - (from.data[p - 4] + from.data[p + 4] + from.data[p - row] + from.data[p + row]) / 4);
      }
      at.putImageData(to, x, y);
    }
  };

  // The town behind the porch, at its own size: some of its windows are lit or not by the size of a pixel. Twice, the
  // lighter of the two kept: once cut off before the porch, and once by a clipping plane under walk mode's own near
  // plane, since in the dormers the glow and the glass before it are millimetres apart and the depth buffer's grain decides.
  // Those with a layer of their own leave their shade on the ground here.
  const drawn = new Map([...about, ...washing].map((f) => [f, { ...f.geometry.drawRange }]));
  const stand = (these) => { for (const [f, r] of drawn) f.geometry.setDrawRange(r.start, these.includes(f) ? r.count : 0); };
  stand([]);
  show((o) => !middle(o), true);
  seen(CELLS.far, 31.2 - EYE[2], 900);
  const back = shot(CELLS.far.size, false, 1);
  show((o) => !middle(o) && o.name !== 'village-halos', true);
  seen(CELLS.far, 0.05, 1200);
  renderer.clippingPlanes = [{ normal: cam.position.clone().set(0, 0, 1), constant: -31.2 }];
  const again = shot(CELLS.far.size, false, 1);
  renderer.clippingPlanes = [];
  const both = back.getContext('2d');
  both.globalCompositeOperation = 'lighten';
  both.drawImage(again, 0, 0);
  both.globalCompositeOperation = 'source-over';
  // High up the porch's own cornice stands before the sky: from in front of it. (The canvas is upright here: its top is the cell's.)
  show((o) => !middle(o), true);
  seen(CELLS.far, 37 - EYE[2], 900);
  const [low, high] = CELLS.far.y;
  const rows = Math.round(((high - 0.33) / (high - low)) * CELLS.far.size[1]);
  const above = shot(CELLS.far.size, false, 1);
  both.clearRect(0, 0, above.width, rows);
  both.drawImage(above, 0, 0, above.width, rows, 0, 0, above.width, rows);
  lay(back, CELLS.far);
  // The people about on the piazza, nothing of theirs that lies on it.
  stand(about);
  show((o) => /^village-throng/.test(o.name) || about.some((f) => f.mesh === o));
  for (const f of figures) if (!about.includes(f)) f.mesh.visible = false;
  seen(CELLS.people, PEOPLE.from - EYE[2], PEOPLE.to - EYE[2]);
  cutOut('people');
  stand(washing);
  show((o) => middle(o) || o.name === 'village-halos');
  seen(CELLS.middle, 32.4 - EYE[2], 61 - EYE[2]);
  cutOut('middle');
  show((o) => !named(o, /ground$|line$|far$/));
  seen(CELLS.columns, 28.2 - EYE[2], 31.15 - EYE[2]);
  cutOut('columns');
  seen(CELLS.side, 25 - EYE[2], 27.9 - EYE[2]);
  cutOut('side');
  // The lamps between the inner columns, with the glow round them; there are none by day.
  show((o) => !named(o, /ground$|line$|far$/));
  seen(CELLS.lamp, 23.1 - EYE[2], 24.1 - EYE[2]);
  cutOut('lamp');
  // The flat ones, seen square on. The eye they are lit for is a visitor's, or for the floor the resume section's camera,
  // the one place where the page rests with the door in view: it decides what polished stone mirrors. Drawn at
  // their own size: the town's surfaces take their relief from the size of a pixel.
  let [ex, ey, ez] = EYE;
  const flat = (c, look, up, spans, near, far) => {
    pose([ex, ey, ez], [ex + look[0], ey + look[1], ez + look[2]], up);
    cam.projectionMatrix.makeOrthographic(...spans, near, far);
    return shot(c.size, false, 1);
  };
  show(() => true);
  // Looking down with south up: the picture's right is west, so x runs back along it. lay() mirrors it below.
  const mirror = (from) => { const c = document.createElement('canvas'); [c.width, c.height] = [from.width, from.height]; const k = c.getContext('2d'); k.translate(c.width, 0); k.scale(-1, 1); k.drawImage(from, 0, 0); return c; };
  const HIGH = [1, 6.7, 3];
  for (const name of ['floor', 'line']) {
    [ex, ey, ez] = HIGH;
    const c = CELLS[name];
    const y = name === 'line' ? 0.3 : 0.16;                          // over the slab, or under the columns' bases
    lay(mirror(flat(c, [0, -1, 0], [0, 0, 1], [ex - c.x[1], ex - c.x[0], c.y[1] - ez, c.y[0] - ez], ey - y, ey + 0.6)), c);
  }
  // The porch's floor as far aside as no line of sight through the passage reaches is left out of the picture.
  const f = CELLS.floor;
  const px = (x, z) => [f.at[0] + ((x - f.x[0]) / (f.x[1] - f.x[0])) * f.size[0], f.at[1] + ((z - f.y[0]) / (f.y[1] - f.y[0])) * f.size[1]];
  for (const s of [-1, 1]) {
    g.fillStyle = '#' + ['r', 'g', 'b'].map(() => '30').join('');
    g.beginPath();
    for (const [i, [x, z]] of [[2.9, 18.9], [7.65, 28.6], [7.65, 18.9]].entries()) g[i ? 'lineTo' : 'moveTo'](...px(s * x, z));
    g.fill();
  }
  crisp(g, CELLS);
  let quality = 0.9;
  let webp = '';
  for (;;) {
    webp = out.toDataURL('image/webp', quality);
    if ((webp.length - webp.indexOf(',') - 1) * 0.75 <= max || quality <= 0.2) break;
    quality = Math.round((quality - 0.02) * 100) / 100;
  }
  return { webp, png: keep ? out.toDataURL('image/png') : null, quality };
}
