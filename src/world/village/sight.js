// What of the town a frame leaves out. three leaves out what is outside the view; this, what stands behind a house, what is too
// far off to tell, and, from inside the room, what the door does not show. No DOM.
//
//   makeSight(ctx, hides, mode)   hides: boxes nothing is seen through (plan.js HIDES, a district's hides)
//   sight(meshes, eye, planes, camera, high, whole)   sets what is drawn of each mesh, for an eye at { x, y, z }; planes: the door as seen from it, or null
//                                 outdoors; high: the canvas in CSS pixels; whole: with what
//                                 nobody outside can see (buried.js), for an eye inside a house. Of a bundle (bundle.js) it picks the chunks that show, the nearest first and the ground last,
//                                 and each one's level
//   sight.behind(box, eye)        whether a house hides a box
//   sight.inView(box)             whether any of a box is in the last frame sight() was asked for
//
// A box hides another when all eight corners of that one are behind it: what a solid shape hides from one point is itself without a dent,
// so with its corners in it a box is in it whole.
import { GROUND } from './plan.js';
import { KIND, SIDES, STEP } from './bundle.js';

const ROOF = 96;                                                      // metres at which a roof's tiles give way to its slopes in one paint (export_site.py, SKIN), and a house's small things to their boxes (batch.js)
const AWAY = 60;                                                      // where one of the cast gives way to a still likeness: it is thirty pixels tall. One of a crowd says from where itself (figures.js, far)
const THIN = [60, 90, 130, 200];                                       // and at which a crown goes to its next level (bundle.js): thinner, and thinner
const HIGH = 5;                                                       // up on the wall the whole town's trees are in one view: there from nearer
const INDOORS = 45;                                                   // from further off nobody sees into a shop; its shut door shows from anywhere (judge())
const LEAF = 0.12;                                                    // how deep a shut door stands behind the wall's face, to its width, and a little less
const ROUGH = 1.15;                                                   // pixels a corner may be out by
const ASIDE = { off: 105, by: 22 };                                    // from inside the room, what is this far off and this far to a side of the street is a hair's breadth between two houses
const MOVED = 0.05;                                                   // an eye that has gone less than this sees what it saw

const order = (p, q) => p.flat - q.flat || p.bed - q.bed || p.near - q.near;      // the ground last, and last of it what the stones lie on: under them it is then never shaded

const farthest = ({ min, max }, eye) => Math.hypot(Math.max(eye.x - min.x, max.x - eye.x), Math.max(eye.y - min.y, max.y - eye.y), Math.max(eye.z - min.z, max.z - eye.z));

// Whether every face of a chunk that looks along an axis (1 x, 2 z, 0 neither), and up by from least to most, has its back to the eye, wherever in the chunk's box it is.
function away(axis, least, most, { box: { min, max }, near }, eye) {
  const along = axis === 1 ? eye.x - min.x : axis === 2 ? eye.z - min.z : axis === -1 ? max.x - eye.x : axis === -2 ? max.z - eye.z : 0;
  const seen = (up) => Math.sqrt(Math.max(0, 1 - up * up)) * along + up * (up > 0 ? eye.y - min.y : eye.y - max.y);
  const least_ = -0.07 * near;                                          // by more than a face counted square may lean
  return seen(least) < least_ && seen(most) < least_;
}

// The lamps a wet floor in the view can show, for the loop over them in its every pixel (finish.js, vlGlints()): a floor gives back what lies beyond a spot in the
// direction it is seen in, so a lamp behind the eye or well aside of the view is in no pixel of it. ASLANT: how far aside of a spot's own direction a lamp may
// still be, in radians: its light broken wide by the water, on a stone that leans; NEARBY: and in metres.
const ASLANT = 0.55;
const NEARBY = 0.9;
const at = { x: 0, z: 0, half: 0 };
function facing({ matrixWorld: { elements: m }, projectionMatrix: { elements: p } }) {
  const level = Math.hypot(m[8], m[10]);                               // it looks down its own -z
  const least = level - Math.abs(m[9]) / p[5];                         // how far ahead, on the plan, the corner of the view goes that goes least
  Object.assign(at, { x: -m[8] / level, z: -m[10] / level, half: least > 0.05 ? Math.atan(1 / p[0] / least) + ASLANT : Math.PI });
}
function mirrored({ vlGlintAt: { value: to }, vlGlintOf: { value: of }, vlLampAt: { value: lamps }, vlLampOf: { value: lit } }, eye) {
  let n = 0;
  for (let i = 0; i < lamps.length && lamps[i + 3] > 0; i += 4) {
    const x = lamps[i] - eye.x;
    const z = lamps[i + 2] - eye.z;
    const far = Math.hypot(x, z);
    if (far > NEARBY && Math.acos(Math.max(-1, Math.min(1, (x * at.x + z * at.z) / far))) > at.half + Math.asin(NEARBY / far)) continue;
    for (let k = 0; k < 4; k += 1) {
      to[n + k] = lamps[i + k];
      of[n + k] = lit[i + k];
    }
    n += 4;
  }
  to.fill(0, n);
}

let place = 0;                                                        // goes up as an eye moves, whichever sight's: what a chunk was last judged by

export function makeSight({ THREE }, hides, mode) {
  const walls = hides.map(({ at, half, top }) => ({ x: [at[0] - half[0], at[0] + half[0]], y: [GROUND - 1, GROUND + top[mode === 'day' ? 0 : 1]], z: [at[1] - half[1], at[1] + half[1]] }));
  const last = new THREE.Vector3(Infinity, 0, 0);
  const c = new THREE.Vector3();
  const sides = new Float64Array(20);                                  // the view's four sides and what is behind it, four numbers a plane
  const shown = [];
  const m4 = new THREE.Matrix4();
  let known = null;
  let grain = 0;
  let inside = null;
  // Whether the way from the eye to a point goes through a wall's box: asked thousands of times a step, so an axis at a time and by hand.
  let near = 0;
  let far = 1;
  function between(o, d, lo, hi) {
    if (d < 1e-9 && d > -1e-9) return o >= lo && o <= hi;
    const a = (lo - o) / d;
    const b = (hi - o) / d;
    near = Math.max(near, Math.min(a, b));
    far = Math.min(far, Math.max(a, b));
    return near <= far;
  }
  function through(w, eye, x, y, z) {
    near = 0;
    far = 1;
    return between(eye.x, x - eye.x, w.x[0], w.x[1]) && between(eye.z, z - eye.z, w.z[0], w.z[1]) && between(eye.y, y - eye.y, w.y[0], w.y[1]);
  }
  function hidden(b, eye, counts = () => true, off = 0) {
    for (const w of walls) {
      if (!counts(w)) continue;
      if (eye.x > w.x[0] && eye.x < w.x[1] && eye.z > w.z[0] && eye.z < w.z[1] && eye.y < w.y[1]) continue;
      if (off < INDOORS && b.min.x < w.x[1] && b.max.x > w.x[0] && b.min.z < w.z[1] && b.max.z > w.z[0]) continue;      // what stands in a house, or is of it, shows through its arches: a shop's shelves, its inner walls
      let all = through(w, eye, (b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2, (b.min.z + b.max.z) / 2);
      for (let i = 0; i < 8 && all; i += 1) all = through(w, eye, i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z);
      if (all) return true;
    }
    return false;
  }
  const apart = (w) => w.z[0] > 20 || Math.min(Math.abs(w.x[0]), Math.abs(w.x[1])) > 20;      // from inside the room: not the Workshop itself, whose door the town is seen by
  // behind(b, eye): a box hidden by a house, whatever of the walls it is itself a part of.
  const behind = (b, eye) => hidden(b, eye, (w) => b.max.x < w.x[0] || b.min.x > w.x[1] || b.max.z < w.z[0] || b.min.z > w.z[1]);
  return Object.assign(sight, { behind, inView });

  // What an eye in a new place makes of a chunk: how far it is, whether a house hides it, and the level it is drawn at.
  function judge(k, cards, eye, planes) {
    k.asked = place;
    k.near = k.box.distanceToPoint(eye);
    k.hidden = (k.kind === KIND.near && k.near > ROOF) || (k.kind === KIND.far && farthest(k.box, eye) <= ROOF);     // so nothing is left out between the two
    if (k.who) k.hidden = !(k.who.away = k.near > (k.who.far ?? AWAY));
    if (k.hidden) return;
    const { min, max } = k.box;
    // A door's leaves stand a hand's breadth inside the house's box (interiors/index.js, hung()): to whoever is before them they are not in the house. Seen too much from the side (LEAF) the jamb hides them.
    const off = k.door && (eye.x - k.door.front) * k.door.out[0] + (eye.z - k.door.front) * k.door.out[1] > LEAF * k.near ? 0 : k.near;
    if (planes) k.hidden = max.z < planes.past || (k.near > ASIDE.off && Math.min(Math.abs(min.x), Math.abs(max.x)) > ASIDE.by) || !planes.every((p) => p.dot(c.set(p.x > 0 ? max.x : min.x, p.y > 0 ? max.y : min.y, p.z > 0 ? max.z : min.z).sub(eye)) > 0) || hidden(k.box, eye, apart, off);
    else if (k.near > 0) k.hidden = hidden(k.box, eye, undefined, off);
    k.level = 0;
    if (cards) while (k.level < THIN.length && k.near > THIN[k.level] * (eye.y > HIGH ? 0.65 : 1)) k.level += 1;
    else while (k.level < STEP.length && STEP[k.level] < k.near * grain * ROUGH) k.level += 1;
  }
  function inView({ min, max }) {
    for (let i = 0; i < 20; i += 4) if (sides[i] * (sides[i] > 0 ? max.x : min.x) + sides[i + 1] * (sides[i + 1] > 0 ? max.y : min.y) + sides[i + 2] * (sides[i + 2] > 0 ? max.z : min.z) + sides[i + 3] < 0) return false;
    return true;
  }
  function look(mesh, eye, planes, camera, whole) {
    const { chunks, bytes, cards } = mesh.userData;
    shown.length = 0;
    for (const k of chunks) {
      const on = inView(k.box);
      if ((on || k.who) && k.asked !== place) judge(k, cards, eye, planes);
      if (on && !k.hidden && (k.levels[k.level][1] || (whole && k.backs?.[k.level]))) shown.push(k);
    }
    let n = 0;
    const run = (from, to) => {
      if (to <= from) return;
      mesh._multiDrawStarts[n] = from * bytes;
      mesh._multiDrawCounts[n] = to - from;
      n += 1;
    };
    for (const k of shown.sort(order)) {
      const [from, count] = k.levels[k.level];
      const sides_ = k.sides?.[k.level];
      const back = whole && k.backs?.[k.level];
      if (back) run(back[0], back[0] + back[1]);
      if (!sides_) {
        run(from, from + count);
        continue;
      }
      // The sides that look away from the eye, each a run of the chunk's triangles, are left out (bundle.js, sided()).
      let since = 0;
      for (let i = 0; i < SIDES.length; i += 1) {
        if (!SIDES[i] || !away(SIDES[i][0], sides_.least[i], sides_.most[i], k, eye)) continue;
        run(from + since, from + (i ? sides_.ends[i - 1] : 0));
        since = sides_.ends[i];
      }
      run(from + since, from + count);
    }
    mesh._multiDrawCount = n;
    mesh.userData.camera = camera;
    mesh.userData.near = shown[0]?.near ?? 0;
    mesh.visible = shown.length > 0;
  }
  function sight(meshes, eye, planes, camera, high, whole = false) {
    const fine = 2 / (camera.projectionMatrix.elements[5] * high);     // metres a pixel, a metre off
    const still = known && known.length === meshes.length && known.every((m, i) => m === meshes[i]) && inside === !!planes && !planes && Math.abs(fine - grain) < 1e-6 && last.distanceTo(eye) < MOVED;
    grain = fine;
    if (!still) {
      place += 1;
      last.copy(eye);
      known = meshes;
      inside = !!planes;
    }
    const e = m4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).elements;
    const row = (i, k) => e[3 + 4 * i] + (k < 4 ? (k % 2 ? 1 : -1) * e[(k >> 1) + 4 * i] : 0);
    for (let k = 0; k < 5; k += 1) for (let i = 0; i < 4; i += 1) sides[k * 4 + i] = row(i, k);
    facing(camera);
    for (const m of meshes) {
      const own = m.material.userData?.uniforms;
      if (own?.vlGlintAt && 'VL_OF_FLOOR' in m.material.defines) mirrored(own, eye);
      if (m.userData.gone) {
        m.visible = false;
        continue;
      }
      look(m, eye, planes, camera, whole);
    }
  }
}
