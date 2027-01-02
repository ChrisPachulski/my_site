// The forecourt's frames (SPEC.md, "Gates", G4), from where a visitor stands: walks into the live page in
// a headless browser against a running dev server, stands at each place below, and saves what the
// screen shows, in both registers and at both sizes. Prints each frame's draw calls and triangles
// (the scene pass) and what the village cost in textures and geometries. The frames are for a
// person to judge; nothing here passes or fails them.
//
//   node scripts/shoot-village.mjs <outdir> [--url http://127.0.0.1:5191/] [--only name,name | --district id | --forecourt] [--mode day|night]
//                                  [--size 2576x1079] [--hud] [--door] [--cast] [--cost [n]] [--models dir]
//
// --cost times the frame at each stand instead of saving it: n frames (40) drawn one after another, each waited for (a pixel
// is read back), look-back before each stand and after it, so a machine that slows down slows both. It prints the
// middle frame and the quickest, and each as a share of look-back's. It shows what a frame costs the processor and the card together, one at a
// time; not the frame rate, which hides a frame's cost behind the screen's own pace, nor a laptop's slower card.
//
// --door takes the door and the oculus instead (src/world/doorway.js, flight.js): the door as the page without walk
// mode shows it from three places, the same view from the card and from near the door before and after the town
// has taken the still's place, and three frames of each register's flight, from under the oculus and across the floor.
//
// --models dir: a .glb in it takes the place of the one of its name in public/world/village/, to see a build (export_site.py --out dir)
// before it is put there.
//
// --cast shoots the figures instead, each from 2 m and from 6 m, or --far 1.2,3 (1500x1000 unless --size says otherwise),
// --turn 40 stands that many degrees further round each (its other side, its back). With --district id that district's own people, and --only takes
// their ids too (--only shepherd,mason).
//
// --spots file.json: places of your own instead, { name: { at: [x, z], look: [x, z], y: how high over the ground there, mode: 'day' or 'night' or neither } }.
//
// --stands only prints them all, for another script.
//
// CHROMIUM_PATH names the browser; without it Playwright's own is used.
import { chromium } from '@playwright/test';
import { existsSync, mkdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { BOUNDS, CAST } from '../src/world/village/plan.js';
import { DISTRICTS } from '../src/world/village/districts/index.js';
import { DISTRICT_CHECKS } from './village/index.mjs';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const out = path.resolve(args[0] && !args[0].startsWith('--') ? args[0] : 'village-frames');
const url = flag('url', 'http://127.0.0.1:5191/');
const people = args.includes('--cast');
const only = flag('only')?.split(',') ?? (people ? null : flag('district') ? Object.keys(DISTRICT_CHECKS[flag('district')].STANDS) : args.includes('--forecourt') ? ['fc-'] : null);     // a district's stands (scripts/village/)
const wants = (name) => !only || only.includes(name) || (people && only.includes(name.replace(/-[\d.]+m$/, ''))) || (only[0] === 'fc-' && name.startsWith('fc-'));
const EXE = process.env.CHROMIUM_PATH || undefined;            // undefined: the browser Playwright installed
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const SIZES = (flag('size') ? [flag('size')] : people ? ['1500x1000'] : ['2576x1079', '1440x900']).map((s) => s.split('x').map(Number));
const MODES = flag('mode') ? [flag('mode')] : ['day', 'night'];

// A stand and what it looks at: [x, z] each, the look's height over the ground there.
const from = (at, look, y = 1.6) => ({ at, look, y });
const keeper = (project, at) => {
  const a = CAST.find((c) => c.keeper === project);
  return from(at, a.at, a.pose === 'sit' ? 0.75 : 1.15);
};
// Every place of the forecourt, from where a visitor first sees it, from about a metre before it, and up (--forecourt takes these alone).
const FORECOURT = {
  'fc-row-long': from([-20.5, 38.4], [-27, 60], 2.6),
  ...Object.fromEntries([71.6, 65.45, 59.28, 53.1, 46.95, 40.78].map((z, i) => ['fc-row-bay-' + (i + 1), from([-21.6, z + 1.2], [-27, z], 1.7)])),
  'fc-row-counter': from([-24.9, 64.2], [-27, 65.45], 1.0),
  'fc-row-up': from([-22.4, 56.4], [-27, 53.1], 5.4),
  'fc-smithy': from([18.6, 42.6], [27, 44.4], 2.4),
  'fc-smithy-near': from([23.1, 42.4], [27, 41.2], 1.4),
  'fc-forge': from([22.6, 47.3], [25.9, 49.2], 1.1),
  'fc-counting': from([18.8, 57], [27, 58.6], 2.4),
  'fc-counting-near': from([23.4, 55.6], [27, 55], 1.5),
  'fc-table': from([22.6, 59.9], [24.3, 58.4], 0.8),
  'fc-bakery': from([18.6, 73.4], [27, 71.6], 2.4),
  'fc-bakery-near': from([23.4, 72.6], [27, 73.4], 1.5),
  'fc-oven': from([21.9, 65.4], [24.9, 66.8], 1.1),
  'fc-loaves': from([21.4, 70.3], [22.9, 69.2], 0.8),
  'fc-fountain': from([4.6, 62.6], [0, 55], 1.8),
  'fc-fountain-near': from([1.6, 60], [0.3, 57.4], 0.7),
  'fc-stall-cream': from([-12.6, 46.4], [-15.4, 44.6], 1.2),
  'fc-stall-red': from([-11.9, 63.7], [-14.6, 65.4], 1.2),
  'fc-stall-violet': from([11.9, 64.8], [14.6, 66.4], 1.2),
  'fc-goods': from([-13.6, 45.6], [-15.4, 44.6], 0.85),
  'fc-tavern': from([-21.6, 48.9], [-23.6, 47.4], 0.7),
  'fc-spare-table': from([-21.6, 61.9], [-23.9, 60.5], 0.7),
  'fc-bench': from([-9.3, 56.6], [-7.5, 55], 0.4),
  'fc-brazier': from([-20.4, 37.7], [-22, 36.5], 0.9),
  'fc-amphora': from([-24.1, 58.2], [-25.6, 56.86], 0.4),
  'fc-pot': from([24.3, 54.2], [26, 53], 0.6),
  'fc-paving': from([-6.4, 45.4], [-8.2, 47.6], 0),
  'fc-cypress': from([25.2, 38.4], [28.4, 36.3], 1.6),
  'fc-rotunda': from([-16.5, 42], [-5, 14], 8),
  'fc-rotunda-side': from([19.6, 33.6], [13, 13], 5.5),
  'fc-mouth': from([1.2, 71.4], [0, 86], 2.2),
  'fc-library': from([-10.4, 72.4], [-17, 80.6], 2.2),
  'fc-scrolls': from([-21.6, 78.5], [-22.4, 80.4], 1.35),
  'fc-desk': from([-8.4, 78.5], [-7.6, 79.55], 1.1),
  'fc-altar': from([14.4, 76.6], [16, 79.1], 1.0),
  'fc-beds': from([15.4, 33.7], [18.6, 30.6], 0.2),
  'fc-companion': from([-2.7, 36.2], [-1.3, 34.8], 0.3),
  'fc-square-west': from([12.5, 47.4], [-27, 58], 2.6),
  'fc-square-east': from([-12.5, 60], [27, 57], 2.6),
  // What the census still called weak on its second look: each shop from its own threshold, the roofs and gables, the open paving, the shrine's
  // porch from its steps and up at its ceiling, the backs of the library and the shrine, and the way line's two steps.
  ...Object.fromEntries([71.6, 65.45, 59.28, 53.1, 46.95, 40.78].map((z, i) => ['fc-shop-' + (i + 1), from([-25.1, z + 0.35], [-30, z - 0.2], 1.35)])),
  'fc-roof-west': from([-14.6, 57.6], [-27, 54], 7.4),
  'fc-roof-east': from([15.6, 62.4], [27, 58.6], 7.2),
  'fc-paving-open': from([9.4, 47.2], [12.6, 53.4], 0),
  'fc-jars': from([-24.7, 45.7], [-25.6, 44.52], 0.4),
  'fc-olive': from([14.6, 33.4], [20, 27.5], 2.2),
  'fc-rotunda-front': from([8.8, 41.6], [2.4, 22], 6.4),
  'fc-shrine-steps': from([14.2, 78.4], [16.4, 90], 4.6),
  'fc-shrine-porch': from([16.9, 86.4], [15.6, 90], 5.2),
  'fc-library-back': from([-5.0, 99.2], [-13, 94], 2.8),
  'fc-shrine-back': from([5.6, 98.6], [15, 95.6], 2.8),
  'fc-line-kerb': from([0.7, 126.6], [2.6, 128], 0),
  'fc-line-end': from([-1.9, 141.4], [-4.5, 143], 0),
};
const pet = CAST.find((c) => c.id === 'companion');
// One of the cast, d metres off, a few degrees round from the way it faces: what it works at is then not before it.
const ROUND = { companion: 25, 'player-a': 38, 'player-b': -38, watcher: 60, smith: -35, apprentice: 40, banker: 30, client: -50, treader: 90, clerk: -125, laundress: 142, mason: 30, 'pipe-joiner': 55 };
const LOOK = { sit: 0.78, wait: 0.24 };
const OVER = { treader: 1.5, laundress: 1.5, 'hatch-feeler': 0.1, 'hatch-antler': 0.15 };                       // who stands on something: how high to look
const FAR = flag('far', '2,6').split(',').map(Number);
const HOME = people && flag('district') ? DISTRICTS.find((d) => d.id === flag('district')) : null;
const CROWD = HOME ? HOME.cast : [...CAST, ...DISTRICTS.flatMap((d) => d.cast ?? [])];
const [WIDE_X, WIDE_Z] = ['x', 'z'].map((k) => [Math.min(...[BOUNDS, ...DISTRICTS.map((d) => d.bounds)].map((b) => b[k][0])), Math.max(...[BOUNDS, ...DISTRICTS.map((d) => d.bounds)].map((b) => b[k][1]))]);
function portrait(a, d) {
  const round = a.id === 'companion' && d > 4 ? 150 : ROUND[a.id] ?? 0;     // six metres before it a column stands
  const turn = Math.atan2(a.faces[0] - a.at[0], a.faces[1] - a.at[1]) + ((round + Number(flag('turn', 0))) * Math.PI) / 180;
  const within = (v, [lo, hi]) => Math.min(hi, Math.max(lo, v));
  const only_ = ['day', 'night'].filter((m) => a[m].kind !== 'nobody');
  return { ...from([within(a.at[0] + Math.sin(turn) * d, WIDE_X), within(a.at[1] + Math.cos(turn) * d, WIDE_Z)], a.at, OVER[a.id] ?? LOOK[a.pose] ?? (d < 4 ? 1.0 : 0.9)), ...(only_.length === 1 ? { mode: only_[0] } : {}) };
}
const SHOTS = flag('spots') ? JSON.parse(readFileSync(flag('spots'), 'utf8')) : people ? Object.fromEntries(CROWD.filter((a) => a.friend === undefined).flatMap((a) => FAR.map((d) => [a.id + '-' + d + 'm', portrait(a, d)]))) : {
  'from-card': { ...from([0, 3.4], [0, 20], 1.6), level: 'floor' },
  'door-jamb': { ...from([1.2, 9.5], [2.6, 12.6], 1.6), level: 'floor' },   // shoot-room.mjs's, for --cost
  threshold: from([0, 29.4], [0, 60], 2.6),
  steps: from([0, 31.3], [0, 60], 1.8),
  // The Workshop's front from its own floor: the door looked back at, the paving underfoot, the shafts, the way line over the threshold and
  // down the steps.
  'porch-back': from([1.3, 28.6], [-0.4, 15], 1.5),
  'porch-floor': from([1.5, 26.6], [0.5, 23.6], 0),
  'porch-shafts': from([-1.2, 20.4], [4.6, 27.4], 2.6),
  'porch-shaft': from([3.4, 24.6], [4.63, 26.4], 1.1),
  'porch-line': from([0.8, 18.6], [0.2, 15.2], 0),
  'porch-steps': from([1.6, 35.4], [0, 28], 0.9),
  'porch-front': from([-4.6, 39.5], [0.6, 22], 3.2),
  // The way line from the foot of the steps to its ends: down the piazza and back up at the steps, where a branch leaves it, at the fountain's ring,
  // round a corner, on a node, and where it goes up onto the street and over its kerb.
  'line-foot': from([0.9, 33.2], [0.1, 37.4], 0),
  'line-steps': from([1.3, 36.4], [0, 32.2], 0),
  'line-piazza': from([0.7, 37.2], [0, 50], 0.4),
  'line-branch': from([-1.4, 41.3], [1.5, 43.9], 0),
  'line-ring': from([1.5, 47.4], [0.3, 50.2], 0),
  'line-round': from([7.6, 56.8], [4.4, 52.6], 0),
  'line-corner': from([-14.2, 73.7], [-16, 76], 0),
  'line-node': from([22, 41.9], [24.3, 43.6], 0),
  'line-street': from([1.3, 76.8], [0, 82], 0),
  'line-kerb': from([1.6, 107.6], [-1.6, 110.9], 0),
  piazza: from([0, 40], [0, 80], 3),
  'look-back': from([-5.6, 63.6], [-0.6, 26], 9.4),                     // the storyboard's board 04
  dome: from([-20.6, 41.2], [-2.5, 13], 13.6),
  'west-row': from([-18.6, 68.2], [-27.5, 55], 2.4),
  'east-row': from([15.5, 49.5], [27, 45.5], 2.2),
  companion: from([-2.6, 37.2], pet.at, 0.45),
  'keeper-grandline': keeper('grandline', [-20.3, 45.2]),
  'keeper-recask': keeper('recask', [20.4, 46.4]),
  'keeper-mortgage-ops': keeper('mortgage-ops', [21.6, 60.6]),
  // The sign of what the view is on, with its post's title (posts.js), from where a visitor would ask.
  'sign-smith': from([19.4, 49.3], CAST.find((c) => c.id === 'smith').at, 1.15),
  'sign-hoard': from([19.7, 59.2], [24.2, 59.75], 0.7),
  'sign-fountain': from([0.7, 62.4], [0, 55], 1.8),
  'sign-library': from([-15.3, 74.6], [-16, 80.6], 1.8),
  'sign-eagle': { ...from([7.2, 57.5], [0, 30.5], 18), mode: 'day' },
  'sign-dragon': { ...from([9, 66], [0, 11], 27.5), mode: 'night' },
  // Close to: a cypress from the paving's edge, a stone pine from the porch, the nearest a visitor comes to one, and
  // from beneath one by the town's wall (off the paving: only the camera goes there), a lion's mask from the fountain's step.
  'near-cypress': from([20.4, 34.4], [21.4, 30.4], 4.2),
  'near-pine': from([-11.7, 21.4], [-34, -2], 6),
  'under-pine': from([-50.5, 31.5], [-58, 27], 6.4),
  'near-lion': from([0.75, 60.25], [0, 58.4], 0.78),
  ...FORECOURT,
  ...Object.assign({}, ...Object.values(DISTRICT_CHECKS).map((d) => d.STANDS)),
};
if (args.includes('--stands')) {
  console.log(JSON.stringify(SHOTS));
  process.exit(0);
}

// The door's frames. A view is a place on the document's rail, or an eye and what it looks at.
const VIEWS = {
  card: { at: [0, 1.6, 3.4], look: [0, 1.6, 20], fov: 60 },
  near: { at: [2.6, 1.6, 8.2], look: [-0.4, 1.6, 17], fov: 60 },
  contact: { rail: 6.6 },                                             // the camera's way from the writing to the contact section
  oculus: { at: [0, 1.7, 5.2], look: [0, 17, -0.4], fov: 46 },
  'floor-day': { at: [-5.6, 2.2, -0.6], look: [-3.1, 0, -9], fov: 60 },
  'floor-night': { at: [3.2, 2.6, 6.2], look: [-0.6, 0.6, 0], fov: 60 },
};
const FLIGHT = { day: [0.36, 0.48, 0.6], night: [0.36, 0.45, 0.54] };
const view = (page, v) => page.evaluate(({ rail, at, look, fov }) => {
  const c = window.__world.inspect().camera.clone();
  c.clearViewOffset();
  const p = rail == null ? null : window.__world.probe.poseAt(rail);
  if (p) { c.position.set(...p.pos); c.quaternion.set(...p.quat); } else { c.position.set(...at); c.lookAt(...look); }
  window.__world.setView({ pos: c.position.clone(), quat: c.quaternion.clone(), fov: p?.fov ?? fov }, 0);
}, v);
async function doorFrames(page, mode, width) {
  const shot = async (name) => {
    const file = name + '-' + mode + '-' + width + '.png';
    await page.screenshot({ path: path.join(out, file) });
    console.log(file);
  };
  const until = (fn) => page.waitForFunction(fn, null, { timeout: 180000 });
  await until(() => window.__world.inspect().scene.getObjectByName('doorway')?.visible);
  await page.evaluate(() => window.scrollTo({ top: document.getElementById('resume').getBoundingClientRect().top + window.scrollY - 80, behavior: 'instant' }));
  await page.waitForTimeout(3500);
  await shot('page-resume');                                         // the one section where the page rests with the door in view
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(3000);
  await page.addStyleTag({ content: '#root > *:not(.world-stage), main, .nav, footer, .walk-hud, .walk-shade { visibility: hidden !important; } .world-stage { visibility: visible !important; }' });
  for (const name of ['contact', 'card', 'near']) {
    await view(page, VIEWS[name]);
    await page.waitForTimeout(900);
    await shot(name === 'contact' ? 'page-contact' : 'handover-' + name + '-1-before');
  }
  for (const [name, v] of [['oculus', VIEWS.oculus], ['floor', VIEWS['floor-' + mode]]]) {
    await view(page, v);
    await page.waitForTimeout(700);
    for (const [i, k] of FLIGHT[mode].entries()) {
      await page.evaluate(async (at) => {                              // the crossing held at one moment
        const [{ THREE }, rig, { fly }, { sunDir, DEFAULT_HOUR }] = await Promise.all(['engine', 'rig', 'flight', 'sky'].map((m) => import('/src/world/' + m + '.js')));
        const { renderer, camera, scene, mode: m } = window.__world.inspect();
        let step;
        window.__stop = await fly({ THREE, rig, renderer, camera, room: { scene, mode: m }, sun: sunDir(DEFAULT_HOUR), tween: (ms, fn) => { step = fn; return () => {}; }, gone: () => false });
        step(at);
        renderer.shadowMap.needsUpdate = true;
        window.__world.render();
      }, k);
      await page.waitForTimeout(250);
      await shot('flight-' + name + '-' + (i + 1));
      await page.evaluate(() => { window.__stop(); window.__world.inspect().renderer.shadowMap.needsUpdate = true; });
    }
  }
  await page.evaluate(() => document.querySelector('.walk-enter').click());
  await until(() => window.__village?.probe().built);
  await page.evaluate(() => window.__village.settled());
  await until(() => !window.__world.inspect().scene.getObjectByName('doorway').visible);
  await page.waitForTimeout(1200);
  for (const name of ['card', 'near']) {
    await view(page, VIEWS[name]);
    await page.waitForTimeout(1200);
    await shot('handover-' + name + '-2-after');
  }
}

// Set the visitor down at a stand, looking where it looks.
const PUT = ({ at, look, y, level }) => {
  const ground = level === 'floor' ? 0 : window.__village.ground.height(...at);
  const target = (level === 'floor' ? 0 : window.__village.ground.height(...look)) + y;
  const dx = look[0] - at[0];
  const dz = look[1] - at[1];
  window.__walk.debug().run({ from: { x: at[0], z: at[1], level: level ?? 'town', stair: false, pitch: Math.atan2(target - ground - 1.6, Math.hypot(dx, dz)) }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
};

async function cost(page, mode, shots) {
  const n = Number(flag('cost')) || 40;
  const time = async (s) => {
    await page.evaluate(PUT, s);
    await page.waitForTimeout(1300);
    return page.evaluate((times) => {
      const { renderer } = window.__world.inspect();
      const gl = renderer.getContext();
      const px = new Uint8Array(4);
      const took = [];
      for (let i = 0; i < times; i += 1) {
        const t = performance.now();
        window.__world.render();
        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
        took.push(performance.now() - t);
      }
      took.sort((a, b) => a - b);
      return { mid: took[times >> 1], least: took[Math.floor(times / 10)], ...window.__world.stats() };
    }, n);
  };
  let was = await time(shots['look-back']);
  console.log(mode + ' look-back'.padEnd(28) + was.mid.toFixed(1).padStart(7) + ' ms, quickest ' + was.least.toFixed(1).padStart(6) + String(was.calls).padStart(6) + ' draw calls ' + String(was.triangles).padStart(8) + ' triangles');
  for (const [name, s] of Object.entries(shots)) {
    if (name === 'look-back' || !wants(name) || (s.mode && s.mode !== mode)) continue;
    const got = await time(s);
    const now = await time(shots['look-back']);
    const mid = (was.mid + now.mid) / 2;
    const least = (was.least + now.least) / 2;
    console.log((mode + ' ' + name).padEnd(28 + mode.length) + got.mid.toFixed(1).padStart(7) + ' ms, quickest ' + got.least.toFixed(1).padStart(6) + String(got.calls).padStart(6) + ' draw calls ' + String(got.triangles).padStart(8) + ' triangles   ' + (got.mid / mid).toFixed(2) + ' and ' + (got.least / least).toFixed(2) + ' of look-back (' + mid.toFixed(1) + ', ' + least.toFixed(1) + ')');
    was = now;
  }
}

mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ headless: true, executablePath: EXE, args: GPU });
let bad = 0;
try {
  for (const mode of MODES) {
    for (const [width, height] of SIZES) {
      const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
      if (flag('models')) await page.route('**/world/village/*.glb*', (r) => {
        const file = path.join(path.resolve(flag('models')), path.basename(new URL(r.request().url()).pathname));
        return existsSync(file) ? r.fulfill({ path: file, contentType: 'model/gltf-binary' }) : r.continue();
      });
      const errors = [];
      page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text()); });
      page.on('pageerror', (e) => errors.push(e.message));
      await page.addInitScript((theme) => localStorage.setItem('display-mode', theme), mode === 'day' ? 'office-hours' : 'after-hours');
      await page.goto(url, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('html[data-world="live"]', { timeout: 180000 });
      const was = await page.evaluate(() => { const { renderer, mode: m } = window.__world.inspect(); return { mode: m, ...renderer.info.memory }; });
      if (was.mode !== mode) throw new Error('the room came up as ' + was.mode + ', not ' + mode);
      if (args.includes('--door')) {
        await doorFrames(page, mode, width);
        if (errors.length) {
          bad += 1;
          console.log('console: ' + errors.slice(0, 6).join(' | ').slice(0, 1500));
        }
        await page.close();
        continue;
      }
      await page.locator('.walk-enter').click();
      await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
      await page.evaluate(() => window.__village.settled());            // every district in
      await page.waitForTimeout(1500);
      if (!args.includes('--hud')) await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
      if (args.includes('--cost')) {
        await cost(page, mode, SHOTS);
        await page.close();
        continue;
      }
      for (const [name, s] of Object.entries(SHOTS)) {
        if (!wants(name) || (s.mode && s.mode !== mode)) continue;
        await page.evaluate(PUT, s);
        await page.waitForTimeout(1400);
        const seen = await page.evaluate(() => window.__world.stats());
        const file = name + '-' + mode + '-' + width + '.png';
        await page.screenshot({ path: path.join(out, file) });
        console.log(file.padEnd(40) + String(seen.calls).padStart(5) + ' draw calls ' + String(seen.triangles).padStart(8) + ' triangles');
      }
      const end = await page.evaluate(() => { const { renderer } = window.__world.inspect(); const p = window.__village.probe(); return { ...renderer.info.memory, programs: renderer.info.programs.length, missing: p.missing, still: p.still, lights: p.lights.length, figures: p.figures.reduce((n, f) => n + f.tris, 0) }; });
      console.log(mode + ' ' + width + ': textures ' + was.textures + ' -> ' + end.textures + ', geometries ' + was.geometries + ' -> ' + end.geometries + ', programs ' + end.programs + '; still ' + end.still.triangles + ' triangles in ' + end.still.meshes + ' meshes, figures ' + end.figures + ' triangles, ' + end.lights + ' lights; stand-ins: ' + (end.missing.join(' ') || 'none'));
      if (errors.length) {
        bad += 1;
        console.log('console: ' + errors.slice(0, 6).join(' | ').slice(0, 1500));
      }
      await page.close();
    }
  }
} finally {
  await browser.close();
}
console.log('frames in ' + out);
if (bad) process.exitCode = 1;
