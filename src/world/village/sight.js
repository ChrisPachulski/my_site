// What of the town a frame leaves out. three leaves out what is outside the view; this, what stands behind a house, what is too
// far off to tell, and, from inside the room, what the door does not show. No DOM.
//
//   makeSight(ctx, hides, mode)   hides: boxes nothing is seen through (plan.js HIDES, a district's hides)
//   sight(meshes, eye, planes, camera, high)   sets what is drawn of each mesh, for an eye at { x, y, z }; planes: the door as seen from it, or null
//                                 outdoors; high: the canvas in CSS pixels. Of a bundle (bundle.js) it picks the chunks that show, the nearest first and the ground last,
//                                 and each one's level
//   sight.behind(box, eye)        whether a house hides a box
//   sight.inView(box)             whether any of a box is in the last frame sight() was asked for
//
// A box hides another when all eight corners of that one are behind it: what a solid shape hides from one point is itself without a dent,
// so with its corners in it a box is in it whole.
import { GROUND } from './plan.js';
import { KIND, STEP } from './bundle.js';

const ROOF = 70;                                                      // metres at which a roof's tiles give way to its slopes in one paint (export_site.py, SKIN), and a house's small things to their boxes (batch.js)
const AWAY = 60;                                                      // where one of the cast gives way to a still likeness: it is thirty pixels tall
const THIN = [24, 48, 90, 150];                                       // and at which a crown goes to its next level (bundle.js): thinner, and thinner
const HIGH = 5;                                                       // up on the wall the whole town's trees are in one view: there from nearer
const ROUGH = 1.15;                                                   // pixels a corner may be out by
const MOVED = 0.05;                                                   // an eye that has gone less than this sees what it saw

export function makeSight({ THREE }, hides, mode) {
  const walls = hides.map(({ at, half, top }) => ({ x: [at[0] - half[0], at[0] + half[0]], y: [GROUND - 1, GROUND + top[mode === 'day' ? 0 : 1]], z: [at[1] - half[1], at[1] + half[1]] }));
  const last = new THREE.Vector3(Infinity, 0, 0);
  const c = new THREE.Vector3();
  const sides = Array.from({ length: 5 }, () => new THREE.Vector4());    // the view's four sides and what is behind it
  const m4 = new THREE.Matrix4();
  let known = null;
  let grain = 0;
  let inside = null;
  // Whether the way from the eye to a point goes through a wall's box.
  function through(w, eye, x, y, z) {
    let near = 0;
    let far = 1;
    for (const [o, d, [lo, hi]] of [[eye.x, x - eye.x, w.x], [eye.y, y - eye.y, w.y], [eye.z, z - eye.z, w.z]]) {
      if (Math.abs(d) < 1e-9) {
        if (o < lo || o > hi) return false;
        continue;
      }
      const a = (lo - o) / d;
      const b = (hi - o) / d;
      near = Math.max(near, Math.min(a, b));
      far = Math.min(far, Math.max(a, b));
      if (near > far) return false;
    }
    return true;
  }
  function hidden(b, eye, counts = () => true) {
    for (const w of walls) {
      if (!counts(w)) continue;
      if (eye.x > w.x[0] && eye.x < w.x[1] && eye.z > w.z[0] && eye.z < w.z[1] && eye.y < w.y[1]) continue;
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

  // From a new place: how far each chunk is, whether a house hides it, the level it is drawn at, and the order, the nearest first.
  function settle(mesh, eye, planes) {
    const { chunks, cards } = mesh.userData;
    for (const k of chunks) {
      k.near = k.box.distanceToPoint(eye);
      k.hidden = (k.kind === KIND.near && k.near > ROOF) || (k.kind === KIND.far && k.near <= ROOF);
      if (k.who) k.hidden = !(k.who.away = k.near > AWAY);
      if (k.hidden) continue;
      const { min, max } = k.box;
      if (planes) k.hidden = max.z < planes.past || !planes.every((p) => p.dot(c.set(p.x > 0 ? max.x : min.x, p.y > 0 ? max.y : min.y, p.z > 0 ? max.z : min.z).sub(eye)) > 0) || hidden(k.box, eye, apart);
      else if (k.near > 0) k.hidden = hidden(k.box, eye);
      let level = 0;
      if (cards) while (level < THIN.length && k.near > THIN[level] * (eye.y > HIGH ? 0.5 : 1)) level += 1;
      else while (level < STEP.length && STEP[level] < k.near * grain * ROUGH) level += 1;
      k.level = level;
    }
    chunks.sort((p, q) => p.flat - q.flat || p.near - q.near);        // the ground last
  }
  function inView({ min, max }) {
    return sides.every((s) => s.x * (s.x > 0 ? max.x : min.x) + s.y * (s.y > 0 ? max.y : min.y) + s.z * (s.z > 0 ? max.z : min.z) + s.w >= 0);
  }
  function look(mesh, camera) {
    const { chunks, bytes } = mesh.userData;
    let n = 0;
    for (const k of chunks) {
      if (k.hidden || !inView(k.box)) continue;
      const [from, count] = k.levels[k.level];
      if (!count) continue;
      mesh._multiDrawStarts[n] = from * bytes;
      mesh._multiDrawCounts[n] = count;
      n += 1;
    }
    mesh._multiDrawCount = n;
    mesh.userData.camera = camera;
    mesh.visible = n > 0;
  }
  function sight(meshes, eye, planes, camera, high) {
    const fine = 2 / (camera.projectionMatrix.elements[5] * high);     // metres a pixel, a metre off
    const still = known && known.length === meshes.length && known.every((m, i) => m === meshes[i]) && inside === !!planes && !planes && Math.abs(fine - grain) < 1e-6 && last.distanceTo(eye) < MOVED;
    grain = fine;
    if (!still) {
      last.copy(eye);
      known = meshes;
      inside = !!planes;
    }
    const e = m4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).elements;
    const row = (i, k) => e[3 + 4 * i] + (k < 4 ? (k % 2 ? 1 : -1) * e[(k >> 1) + 4 * i] : 0);
    sides.forEach((s, k) => s.set(row(0, k), row(1, k), row(2, k), row(3, k)));
    for (const m of meshes) {
      if (m.userData.gone) {
        m.visible = false;
        continue;
      }
      if (!still) settle(m, eye, planes);
      look(m, camera);
    }
  }
}
