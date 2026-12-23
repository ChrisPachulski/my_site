// What of the town a frame leaves out. three leaves out what is outside the view; this, what stands behind a house, what is too
// far off to tell, and, from inside the room, what the door does not show. No DOM.
//
//   makeSight(ctx, hides, mode)   hides: boxes nothing is seen through (plan.js HIDES, a district's hides)
//   sight(meshes, eye, planes)    sets each mesh's visible, for an eye at { x, y, z }; planes: the door as seen from it, or null
//                                 outdoors. Each mesh's box is kept in its userData the first time
//   sight.behind(box, eye)        whether a house hides a box
//
// A box hides another when all eight corners of that one are behind it: what a solid shape hides from one point is itself without a dent,
// so with its corners in it a box is in it whole.
import { GROUND } from './plan.js';

const SMALL = 600;                                                    // a piece is left out this many times its own size away: a pixel and a half on a screen 1080 tall
const ROOF = 70;                                                      // metres at which a roof's tiles give way to its slopes in one paint (export_site.py, SKIN), and a house's small things to their boxes (batch.js)
const THIN = 60;                                                      // and at which a tree has half its cards; at twice that a quarter
const HIGH = 5;                                                       // up on the wall the whole town's trees are in one view: there from half as far
const MOVED = 0.05;                                                   // an eye that has gone less than this sees what it saw

export function makeSight({ THREE }, hides, mode) {
  const walls = hides.map(({ at, half, top }) => ({ x: [at[0] - half[0], at[0] + half[0]], y: [GROUND - 1, GROUND + top[mode === 'day' ? 0 : 1]], z: [at[1] - half[1], at[1] + half[1]] }));
  const last = new THREE.Vector3(Infinity, 0, 0);
  const c = new THREE.Vector3();
  let count = -1;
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
      let all = true;
      for (let i = 0; i < 8 && all; i += 1) all = through(w, eye, i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z);
      if (all) return true;
    }
    return false;
  }
  // behind(b, eye): a box hidden by a house, whatever of the walls it is itself a part of.
  const behind = (b, eye) => hidden(b, eye, (w) => b.max.x < w.x[0] || b.min.x > w.x[1] || b.max.z < w.z[0] || b.min.z > w.z[1]);
  return Object.assign(sight, { behind });
  function sight(meshes, eye, planes) {
    if (count === meshes.length && inside === !!planes && !planes && last.distanceTo(eye) < MOVED) return;
    last.copy(eye);
    count = meshes.length;
    inside = !!planes;
    const thin = eye.y > HIGH ? THIN / 2 : THIN;
    for (const m of meshes) {
      const b = (m.userData.box ??= m.boundingBox ?? (m.geometry.boundingBox ?? (m.geometry.computeBoundingBox(), m.geometry.boundingBox)));
      const { size, roof, part, cards, crown } = m.userData;
      const near = b.distanceToPoint(eye);
      let seen = !(size && near > size * SMALL) && !((roof || part === 'fine') && near > ROOF) && !(part === 'far' && near <= ROOF);
      if (cards) m.count = near > thin * 2 ? cards : near > thin ? Math.max(cards, m.instanceMatrix.count >> 1) : m.instanceMatrix.count;
      if (crown) m.geometry.setDrawRange(0, near > thin * 2 ? crown : near > thin ? Math.max(crown, 6 * Math.floor(m.geometry.index.count / 12)) : Infinity);
      if (seen && planes) {
        b.getCenter(c).sub(eye);
        const r = b.min.distanceTo(b.max) / 2;
        seen = planes.every((p) => p.dot(c) > -r);
      } else if (seen && near > 0) seen = !hidden(b, eye);
      m.visible = seen && !m.userData.gone;
    }
  }
}
