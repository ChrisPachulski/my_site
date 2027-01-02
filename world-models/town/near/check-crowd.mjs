// Can a visitor see that somebody of the town without a body of their own (near.js) is drawn otherwise from afar than from close by? From inside a worktree, its dev server up:
//   DEV=<address> node world-models/town/near/check-crowd.mjs OUT [--mode day|night] [--only crier,mason] [--part 2/3] [--at 4,7,10,14.5,16,22,30,45,62] [--sides 3] [--own | --whole] [--lights FOLDER]
// --own: instead those who have a body of their own, held light: as the page has them, against the same with all their triangles (near.js, fewer.js). --whole: the same, held whole. --lights: their light files from there.
// The clock stands. From each distance and side the same moment is drawn three times by the same camera: as the page has it; with the town told that the eye is a step before them (so they are drawn as they are from there); and
// that again with everybody set half a dot aside. The first and second are compared with FLIP, over their box and by the worst patch of 8 x 8 dots, and the third says how much is too much: who differs by more than half a dot does is SEEN.
// (A sixth of a dot is what fewer.js allows by its numbers; half of one is what a picture can tell.) A side where they are hidden says nothing. Nothing is asked of the page but where somebody stands, so it finds what the page does not know of.
// What the town has for who is far is not known here by name but for the HOOKS: the first must be there, the others only as long as the code has them.
// One who walks is moved by the page in every frame and cannot be set aside: theirs is the middle one of the limits all others had from so far off.
// Exit 1: somebody is seen to change; 2: nothing was compared; 3: somebody could not be looked at.
import { chromium } from '@playwright/test';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { DISTRICTS } from '../../../src/world/village/districts/index.js';
import { CAST } from '../../../src/world/village/plan.js';

const PAIR = fileURLToPath(new URL('flip-look.py', import.meta.url));      // what an eye can tell between two pictures (Nvidia's FLIP), as check-seamless.mjs asks it
const [OUT, ...more] = process.argv.slice(2);
const said = (n, other) => (more.includes('--' + n) ? more[more.indexOf('--' + n) + 1] : other);
if (!OUT || !process.env.DEV) { console.error('DEV=<address> check-crowd.mjs OUT'); process.exit(2); }
const MODE = said('mode', 'day');
const FAR = said('at', '4,7,10,14.5,16,22,30,45,57,62').split(',').map(Number);
const SIDES = Number(said('sides', 3));
const WHOLE = more.includes('--whole');
const OWN = WHOLE || more.includes('--own');
const [W, H] = [1920, 1080];
const HOOKS = [
  ['index.js', 'f.show(eye, out', 'f.show(window.__eye ?? eye, out', true],
  ['sight.js', 'k.who.away = k.near >', 'k.who.away = !window.__eye && k.near >'],
  ['figures.js', 'stepAt(runs[i].offs,', 'stepAt(window.__eye ? [] : runs[i].offs,'],      // since January 2027: fewer triangles of the same body (fewer.js)
  ['figures.js', 'mesh.visible = near < CROWD.gone', 'mesh.visible = !!window.__eye || near < CROWD.gone'],
  ['figures.js', 'steps.mesh.visible = near < CROWD.small', 'steps.mesh.visible = !!window.__eye || near < CROWD.small'],
  ['figures.js', 'levels[level(near)]', 'levels[level(window.__eye ? 0 : near)]'],      // the first is a walker's; who stands goes by the eye above
  ['figures.js', 'mesh.visible = far < (', 'mesh.visible = !!window.__eye || far < ('],
  ['figures.js', 'levels[FLOCK_STEPS.filter((s) => far > s / FINE).length]', 'levels[window.__eye ? 0 : FLOCK_STEPS.filter((s) => far > s / FINE).length]'],
  ['figures.js', 'shades.mesh.visible = far < FEET', 'shades.mesh.visible = !!window.__eye || far < FEET'],
];

function hold() {
  const real = performance.now.bind(performance);
  const raf = window.requestAnimationFrame.bind(window);
  let held = null;
  performance.now = () => held ?? real();
  window.requestAnimationFrame = (fn) => raf(() => fn(performance.now()));
  window.__tick = async (ms, n = 1) => { held ??= real(); for (let i = 0; i < n; i += 1) { held += ms; window.__world.wake(); await new Promise((go) => raf(go)); } };
  window.__put = ([x, z, tx, tz, ty]) => { const g = window.__village.ground.height; window.__walk.debug().run({ from: { x, z, level: 'town', stair: false, pitch: Math.atan2(ty - g(x, z) - 1.6, Math.hypot(tx - x, tz - z)) }, yaw: Math.atan2(x - tx, z - tz), held: [], dt: 0, frames: 0 }); };
  window.__of = (id) => window.__village.probe().figures.find((q) => q.id === id);
  window.__box = (id) => {
    const { camera } = window.__world.inspect();
    const f = window.__of(id);
    const m = camera.projectionMatrix.clone().multiply(camera.matrixWorldInverse).elements;
    const [xs, ys] = [[], []];
    const tall = Math.max(0.3, f.h || 1) + 0.15;
    for (const dx of [-0.5, 0.5]) for (const dz of [-0.5, 0.5]) for (const y of [-0.1, tall]) {
      const p = [f.x + dx, f.y + y, f.z + dz];
      const q = [0, 1, 3].map((r) => m[r] * p[0] + m[4 + r] * p[1] + m[8 + r] * p[2] + m[12 + r]);
      if (q[2] <= 0.05) return null;
      xs.push(((q[0] / q[2] + 1) / 2) * innerWidth);
      ys.push(((1 - q[1] / q[2]) / 2) * innerHeight);
    }
    return [Math.max(0, Math.min(...xs)), Math.max(0, Math.min(...ys)), Math.min(innerWidth, Math.max(...xs)), Math.min(innerHeight, Math.max(...ys))].map(Math.round);
  };
  // everybody set aside to the right of the picture, each so many dots; 0 puts them back. All of them, for all of a picture are drawn whole in the second one: with only the one asked for set aside, who stood
  // behind another was told from themselves by what that other did (30 of 1,906 looks, 2 Jan 2027). False if the one asked for is not among them.
  let put = [];
  window.__aside = (id, dots) => {
    for (const [o, p] of put) { o.position.copy(p); o.updateMatrixWorld(true); }
    put = [];
    if (!dots) return true;
    const { scene, camera, renderer } = window.__world.inspect();
    const f = window.__of(id);
    const e = camera.matrixWorld.elements;
    let found = false;
    scene.traverse((o) => {
      if (!o.userData.turns) return;
      found ||= Math.hypot(o.position.x - f.x, o.position.z - f.z) < 0.001;
      put.push([o, o.position.clone()]);
    });
    for (const [o, { x, y, z }] of put) {
      const s = (dots * 2 * Math.hypot(e[12] - x, e[14] - z)) / (camera.projectionMatrix.elements[5] * renderer.domElement.height);
      o.position.set(x + e[0] * s, y + e[1] * s, z + e[2] * s);
      o.updateMatrixWorld(true);
    }
    return found;
  };
}

const ALL = [...CAST, ...DISTRICTS.flatMap((d) => d.cast)].filter((a) => a[MODE] && a[MODE].kind !== 'nobody' && a.verb !== 'call');
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
const shots = [];
const blind = [];
let wrong = 0;                                                         // what the page said went wrong: never a pass
let fewer = 0;                                                         // looks at who have a body of their own in which some of them were drawn with fewer triangles: with none of those nothing is proved
try {
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  page.setDefaultTimeout(240000);
  page.on('pageerror', (e) => { wrong += 1; console.log('PAGE', e.message); });
  page.on('console', (m) => { if (/^world:/.test(m.text())) { wrong += 1; console.log('SAID ' + m.text().slice(0, 300)); } });
  const met = new Set();
  await page.route(/\/world\/village\/(index|sight|figures)\.js/, async (r) => {
    const res = await r.fetch();
    let t = await res.text();
    const name = r.request().url().match(/(\w+\.js)/)[1];
    for (const [file, a, b, must] of HOOKS) if (file === name) {
      if (t.includes(a)) { t = t.replace(a, () => b); met.add(a); } else if (must) { console.error(file + ' no longer has: ' + a + '. See HOOKS'); process.exit(2); }
    }
    await r.fulfill({ response: res, body: t });
  });
  const files = said('lights');
  if (files) await page.route(/\/world\/near\/[^/]+\.light/, (r) => { const file = files + '/' + new URL(r.request().url()).pathname.split('/').pop(); return existsSync(file) ? r.fulfill({ body: readFileSync(file) }) : r.continue(); });
  await page.addInitScript(hold);
  await page.addInitScript((m) => localStorage.setItem('display-mode', m), MODE === 'day' ? 'office-hours' : 'after-hours');
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]');
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built);
  await page.evaluate(() => window.__village.settled());
  await page.waitForFunction((n) => window.__village.probe().landed.length >= n, DISTRICTS.length);
  await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
  await page.waitForTimeout(3000);
  console.log('hooks found: ' + met.size + ' of ' + HOOKS.length + (met.size < HOOKS.length ? ', without: ' + HOOKS.filter(([, a]) => !met.has(a)).map(([file, a]) => file + ' ' + a.slice(0, 40)).join(' | ') : ''));
  const near = new Set(await page.evaluate(() => { const ids = []; window.__world.inspect().scene.traverse((o) => { if (/^(near|light)-cloth$/.test(o.name)) { const m = (o.parent.parent ?? o.parent).matrixWorld.elements; const f = window.__village.probe().figures.find((q) => Math.hypot(q.x - m[12], q.z - m[14]) < 0.2); if (f) ids.push(f.id); } }); return ids; }));
  let who = ALL.filter((a) => near.has(a.id) === OWN).map((a) => a.id);
  if (OWN) await page.evaluate(() => { for (const { id } of window.__near()) window.__near.force[id] = 'light'; });
  if (said('only')) who = who.filter((id) => said('only').split(',').includes(id));
  if (said('part')) { const [k, n] = said('part').split('/').map(Number); who = who.filter((_, i) => i % n === k - 1); }
  // whole, and with pictures of one size, so that nothing but the triangles can differ
  if (WHOLE) {
    await page.evaluate((ids) => { window.__near.room = 1e10; for (const id of ids) { window.__near.force[id] = 'whole'; window.__near.sides[id] = [1024, 1024, 1024, 1024]; } window.__put([0, 17, 0, 60, 1.6]); window.__on = setInterval(() => window.__world.wake(), 30); }, who);
    await page.waitForFunction((ids) => window.__near().filter((q) => ids.includes(q.id)).every((q) => q.body === 'whole' && q.sides?.every((s) => s === 1024)), who);
    await page.evaluate(() => clearInterval(window.__on));
  }
  mkdirSync(OUT, { recursive: true });
  for (const id of who) {
    let taken = 0;
    for (const far of FAR) {
      const stands = await page.evaluate(([who_, d, many]) => {
        const f = window.__of(who_);
        const out = [];
        const hidden = [];
        for (let k = 0; k < 24 && out.length < many; k += 1) {
          const a = ((k * 7) % 24) * (Math.PI / 12);
          const [x, z] = [f.x + Math.sin(a) * d, f.z + Math.cos(a) * d];
          const v = window.__village.ground;
          if (!v.outside(x, z) || v.clear(x, z) < 0.31) continue;
          let free = true;
          for (let s = 1; s < d - 0.8 && free; s += 0.5) free = v.clear(f.x + Math.sin(a) * s, f.z + Math.cos(a) * s) > -0.6;      // no house between; what stands lower or is thin is no matter
          (free ? out : hidden).push([x, z]);
        }
        return out.length ? out : hidden.slice(0, many);                 // one in a vat has its rim in the way from everywhere, by the ground's book; the picture tells
      }, [id, far, SIDES]);
      for (const [n, [x, z]] of stands.entries()) {
        const box = await page.evaluate(async ([who_, at]) => {
          const f = window.__of(who_);
          window.__eye = null;
          window.__put([...at, f.x, f.z, f.y + Math.max(0.3, f.h || 1) * 0.6]);
          await window.__tick(100, 14);                                  // a house's door opens to who comes, and was taken for a change
          await window.__tick(0, 3);
          return window.__box(who_);
        }, [id, [x, z]]);
        if (!box || box[2] - box[0] < 9 || box[3] - box[1] < 9) continue;
        const clip = { x: Math.max(0, box[0] - 24), y: Math.max(0, box[1] - 24) };
        Object.assign(clip, { width: Math.min(W, box[2] + 24) - clip.x, height: Math.min(H, box[3] + 24) - clip.y });
        const name = (b) => OUT + '/' + [MODE, id, far, n, b].join('_') + '.png';
        const shoot = (b) => page.screenshot({ path: name(b), clip });
        await shoot('page');
        const many = () => page.evaluate(() => { let n = 0; window.__world.inspect().scene.traverse((o) => { if (/^many-/.test(o.name)) for (let i = 0; i < o._multiDrawCount; i += 1) n += o._multiDrawCounts[i] / 3; else if (/^near-(cloth|skin)$/.test(o.name) && o.parent.visible && o.geometry.drawRange.count < Infinity) n += o.geometry.drawRange.count / 3; }); return n; });
        const few = OWN ? await many() : 0;
        if (OWN) await page.evaluate(async () => { window.__near.every = true; await window.__tick(0, 3); });
        else await page.evaluate(async ([who_, at]) => { const f = window.__of(who_); const d = Math.hypot(at[0] - f.x, at[1] - f.z); window.__eye = window.__world.inspect().camera.position.clone().set(f.x + (at[0] - f.x) / d, f.y + 1.6, f.z + (at[1] - f.z) / d); await window.__tick(0, 3); }, [id, [x, z]]);
        await shoot('close');
        if (OWN && few < await many()) fewer += 1;
        const moved = await page.evaluate(async (who_) => { const ok = window.__aside(who_, 0.5); await window.__tick(0, 3); const f = window.__of(who_); return ok && f; }, id);
        await shoot('aside');
        await page.evaluate(async (who_) => { window.__aside(who_, 0); window.__eye = null; if (window.__near) window.__near.every = false; await window.__tick(0, 1); }, id);
        shots.push({ id, far, n, at: [x, z], walks: !moved || !!ALL.find((a) => a.id === id).path || ALL.find((a) => a.id === id).pose === 'flock', names: ['page', 'close', 'aside'].map(name), box: [box[0] - clip.x, box[1] - clip.y, box[2] - clip.x, box[3] - clip.y] });
        taken += 1;
      }
    }
    if (!taken) blind.push(id);
    console.log('     ' + id + ': ' + taken + ' looks');
  }
} finally { await browser.close(); }

const pairs = shots.flatMap(({ names: [a, b, c], box }) => [{ a: b, b: a, box }, { a: b, b: c, box }]);
const run = spawnSync('uv', ['run', '-q', '--no-project', '--with', 'flip-evaluator', '--with', 'numpy', '--with', 'pillow', 'python', PAIR], { input: JSON.stringify(pairs), encoding: 'utf8', maxBuffer: 1e9 });
if (run.status) { console.error(run.stderr.slice(-800)); process.exit(2); }
const got = JSON.parse(run.stdout);
const rows = shots.map((s, i) => ({ ...s, is: got[2 * i], most: got[2 * i + 1] }));
const middle = (a) => a.sort((p, q) => p - q)[a.length >> 1];
const usual = (far) => { const all = rows.filter((r) => !r.walks && r.far === far && r.most.worst > 0.1).map((r) => r.most); return all.length ? { worst: middle(all.map((m) => m.worst)), mean: middle(all.map((m) => m.mean)) } : null; };      // who is half hidden has next to none
if (OWN) { console.log('with fewer triangles in ' + fewer + ' of ' + shots.length + ' looks'); if (!fewer) { console.log('NOT RUN: nobody was drawn with fewer triangles'); process.exit(2); } }
let [looked, seen] = [0, 0];
for (const id of new Set(rows.map((r) => r.id))) {
  const bad = [];
  let n = 0;
  for (const r of rows.filter((q) => q.id === id)) {
    const most = r.walks ? usual(r.far) : r.most;
    if (!most || most.worst === null || most.worst <= 0.02 || r.is.worst === null) continue;
    n += 1;
    if (r.is.worst > most.worst || r.is.mean > most.mean) bad.push(r.far + ' m: ' + r.is.worst.toFixed(3) + ' of ' + most.worst.toFixed(3));
  }
  looked += n;
  if (!n) blind.push(id);
  if (bad.length) seen += 1;
  console.log((!n ? 'NOT CHECKED ' : bad.length ? 'SEEN        ' : 'ok          ') + id.padEnd(14) + n + ' looks' + (bad.length ? ', ' + bad.length + ' over: ' + bad.join('  ') : ''));
}
writeFileSync(OUT + '/rows-' + MODE + (said('part') ? '-' + said('part').replace('/', '-') : '') + '.json', JSON.stringify(rows));
if (wrong) { console.log('FAILED check-crowd: the page said ' + wrong + ' times that something went wrong'); process.exit(1); }
console.log(!looked ? 'NOT RUN: nothing was compared' : (seen ? 'FAILED' : blind.length ? 'NOT ALL CHECKED' : 'PASSED') + ' check-crowd, ' + MODE + ': ' + looked + ' looks at ' + new Set(rows.map((r) => r.id)).size + ' of the town, ' + seen + ' are seen to change' + (blind.length ? ', not checked: ' + [...new Set(blind)].join(' ') : ''));
process.exit(!looked ? 2 : seen ? 1 : blind.length ? 3 : 0);
