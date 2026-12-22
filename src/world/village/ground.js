// Where a visitor, and the companion, may stand outside the door (SPEC.md, "Engine", 4 and 8), from
// plan.js alone: plain data and arithmetic, no three and no DOM, so the unit tests and walk.js read
// the same field. The room's own collision is by grids rasterized from its meshes (walk.js); out
// here everything solid is a circle or a box in the plan, so the clearance is computed, not stored.
//
//   makeGround()          { clear, height, line, path, step, snap, solids, companion }
//   clear(x, z)           metres from a point to the nearest solid thing or edge of the ground;
//                         negative outside it
//   height(z)             the ground underfoot: the stylobate, the steps (a ramp), the town
//   line(ax, az, bx, bz, r)  nothing nearer than r along a straight walk
//   path(from, to, r)     the way round, as [x, z] points from one to the other, or null
//   step(p, dx, dz, r)    p ({ x, z }) moved by a short step, sliding along what it meets
//   companion             a circle that blocks while its r is over 0: the companion, where it sits
import { ANTAE, BOUNDS, CAST, COLUMNS, FOUNTAIN, GROUND, PASSAGE, PLACES, PROPS, STEPS, STYLOBATE } from './plan.js';

// The door's reveal (shell.js ROOM.door): its half width, where it starts and ends, and the line
// across it where the room's own floor hands the visitor over to this one.
export const DOOR = { half: 2.5, h: 4.2, from: 12.76, to: 15.76, hand: 14.3 };
const BODY = 0.34;                                      // a figure's footprint
const INSIDE = 11;                                      // the ground overlaps the room's floor this far in, so the hand-over is in the open

// The ground's outline: the reveal, the passage between the wings, the stylobate, the steps and the
// piazza, down the east side and back up the west.
const EAST = [
  [DOOR.half, INSIDE], [DOOR.half, DOOR.to], [PASSAGE.x[1], DOOR.to], [PASSAGE.x[1], PASSAGE.z[1]], [STYLOBATE.x[1], PASSAGE.z[1]],
  [STYLOBATE.x[1], STEPS.z[0]], [STEPS.x[1], STEPS.z[0]], [STEPS.x[1], 33], [BOUNDS.x[1], 33], [BOUNDS.x[1], BOUNDS.z[1]],
];
const OUTLINE = [...EAST, ...EAST.map(([x, z]) => [-x, z]).reverse()].filter(([x, z], i, all) => i === 0 || x !== all[i - 1][0] || z !== all[i - 1][1]);   // the steps are as wide as the stylobate: no corner twice

export const actorAt = (id) => CAST.find((a) => a.id === id);
export const KEEPERS = [...new Set(CAST.map((a) => a.keeper).filter(Boolean))].map((project) => ({ project, actor: CAST.find((a) => a.keeper === project) }));

export function height(z) {
  if (z <= STEPS.z[0]) return STYLOBATE.y;
  if (z >= STEPS.z[1]) return GROUND;
  return STYLOBATE.y + ((GROUND - STYLOBATE.y) * (z - STEPS.z[0])) / (STEPS.z[1] - STEPS.z[0]);
}

function solidThings() {
  const out = COLUMNS.at.map(([x, z]) => ({ id: 'column', x, z, hx: COLUMNS.base, hz: COLUMNS.base }));
  for (const [x, z] of ANTAE.at) out.push({ id: 'anta', x, z, hx: ANTAE.half[0], hz: ANTAE.half[1] });
  out.push({ id: 'fountain', x: FOUNTAIN.at[0], z: FOUNTAIN.at[1], r: FOUNTAIN.r });
  for (const p of PLACES) {
    if (p.id === 'fountain') continue;
    const side = Math.abs(Math.sin(p.yaw)) > 0.5;                    // its front runs along z
    out.push({ id: p.id, x: p.at[0], z: p.at[1], hx: p.size[side ? 1 : 0] / 2, hz: p.size[side ? 0 : 1] / 2 });
  }
  for (const p of PROPS) out.push({ id: p.id, x: p.at[0], z: p.at[1], ...(p.half ? { hx: p.half[0], hz: p.half[1] } : { r: p.r }) });
  for (const a of CAST) if (a.verb !== 'call') out.push({ id: a.id, x: a.at[0], z: a.at[1], r: BODY });
  return out;
}

const toBox = (dx, dz, hx, hz) => {
  const qx = Math.abs(dx) - hx;
  const qz = Math.abs(dz) - hz;
  return Math.hypot(Math.max(qx, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qz), 0);
};
function toOutline(x, z) {
  let d = Infinity;
  let inside = false;
  for (let i = 0, j = OUTLINE.length - 1; i < OUTLINE.length; j = i, i += 1) {
    const [ax, az] = OUTLINE[j];
    const [bx, bz] = OUTLINE[i];
    const ex = bx - ax;
    const ez = bz - az;
    const t = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez)));
    d = Math.min(d, Math.hypot(x - ax - ex * t, z - az - ez * t));
    if (az > z !== bz > z && x < ((bx - ax) * (z - az)) / (bz - az) + ax) inside = !inside;
  }
  return inside ? d : -d;
}

export function makeGround() {
  const solids = solidThings();
  const companion = { id: 'companion', x: 0, z: 0, r: 0 };
  const toThing = (s, x, z) => (s.r === undefined ? toBox(x - s.x, z - s.z, s.hx, s.hz) : Math.hypot(x - s.x, z - s.z) - s.r);
  function still(x, z) {                                             // the ground without the companion on it
    let d = toOutline(x, z);
    for (const s of solids) d = Math.min(d, toThing(s, x, z));
    return d;
  }
  const clear = (x, z) => (companion.r > 0 ? Math.min(still(x, z), toThing(companion, x, z)) : still(x, z));
  const line = (ax, az, bx, bz, r) => {
    const len = Math.hypot(bx - ax, bz - az);
    for (let s = 0; s <= len;) {                                     // each clear stand is a stride that far
      const t = len ? s / len : 0;
      const d = still(ax + (bx - ax) * t, az + (bz - az) * t);
      if (d < r) return false;
      s += Math.max(0.05, d - r);
    }
    return still(bx, bz) >= r;
  };

  // The way round: a lattice over the porch and the piazza, joined wherever nothing is between.
  let nodes = null;
  function lattice(r) {
    const at = [[0, 12.4], [0, DOOR.hand], [0, 17], [0, 20.5]];
    for (let i = -3; i <= 3; i += 1) for (const z of [22.4, 25.5, 28.8, 32.2]) at.push([2.9 * i, z]);
    for (let x = -25; x <= 25; x += 5) for (let z = 35; z <= 79; z += 4.4) at.push([x, z]);
    const list = at.filter(([x, z]) => still(x, z) >= r + 0.05).map(([x, z]) => ({ x, z, to: [] }));
    for (let a = 0; a < list.length; a += 1) {
      for (let b = a + 1; b < list.length; b += 1) {
        const d = Math.hypot(list[a].x - list[b].x, list[a].z - list[b].z);
        if (d > 8 || !line(list[a].x, list[a].z, list[b].x, list[b].z, r)) continue;
        list[a].to.push([b, d]);
        list[b].to.push([a, d]);
      }
    }
    return list;
  }
  const NODE_R = 0.32;                                               // wide enough for the visitor, and so for the companion
  function path(from, to, r = NODE_R) {
    if (line(from[0], from[1], to[0], to[1], r)) return [from, to];
    nodes ??= lattice(NODE_R);
    const join = (p) => nodes.map((n, i) => [i, Math.hypot(n.x - p[0], n.z - p[1])]).filter(([i, d]) => d < 12 && line(p[0], p[1], nodes[i].x, nodes[i].z, r));
    const ends = new Map(join(to));
    const dist = new Map();
    const back = new Map();
    const open = new Map(join(from));
    let last = -1;
    let best = Infinity;
    while (open.size) {
      let u = -1;
      let du = Infinity;
      for (const [k, d] of open) if (d < du) [u, du] = [k, d];
      open.delete(u);
      dist.set(u, du);
      if (du >= best) break;
      if (ends.has(u) && du + ends.get(u) < best) {
        best = du + ends.get(u);
        last = u;
      }
      for (const [v, w] of nodes[u].to) {
        if (dist.has(v) || du + w >= (open.get(v) ?? Infinity)) continue;
        open.set(v, du + w);
        back.set(v, u);
      }
    }
    if (last < 0) return null;
    const chain = [to];
    for (let k = last; k !== undefined; k = back.get(k)) chain.unshift([nodes[k].x, nodes[k].z]);
    chain.unshift(from);
    const out = [from];                                               // pulled straight: a corner goes where the next one is in sight
    for (let i = 0; i < chain.length - 1;) {
      let j = chain.length - 1;
      while (j > i + 1 && !line(chain[i][0], chain[i][1], chain[j][0], chain[j][1], r)) j -= 1;
      out.push(chain[j]);
      i = j;
    }
    return out;
  }

  // The way off what is nearest, at a point.
  function away(x, z) {
    const e = 0.02;
    const nx = still(x + e, z) - still(x - e, z);
    const nz = still(x, z + e) - still(x, z - e);
    const l = Math.hypot(nx, nz) || 1;
    return [nx / l, nz / l];
  }
  function step(p, dx, dz, r) {
    let x = p.x + dx;
    let z = p.z + dz;
    if (still(x, z) < r) {
      const [nx, nz] = away(x, z);
      const into = Math.min(0, dx * nx + dz * nz);
      x = p.x + dx - nx * into;
      z = p.z + dz - nz * into;
      const d = still(x, z);
      if (d < r) {
        const [mx, mz] = away(x, z);
        x += mx * (r - d);
        z += mz * (r - d);
      }
      if (still(x, z) < r - 1e-3) return false;
    }
    p.x = x;
    p.z = z;
    return true;
  }
  // The nearest stand to a point with r to spare, within three metres of it.
  function snap(x, z, r) {
    if (still(x, z) >= r) return [x, z];
    for (let d = 0.1; d <= 3; d += 0.1) {
      for (let k = 0; k < 24; k += 1) {
        const a = (Math.PI * k) / 12;
        const px = x + Math.cos(a) * d;
        const pz = z + Math.sin(a) * d;
        if (still(px, pz) >= r) return [px, pz];
      }
    }
    return null;
  }
  return { clear, still, height, line, path, step, snap, solids, companion };
}
