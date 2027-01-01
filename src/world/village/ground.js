// Where a visitor, and the companion, may stand outside the door (SPEC.md, "Engine", 4 and 8), from
// plan.js and districts/ alone: plain data and arithmetic, no three and no DOM, so the unit tests and walk.js read
// the same field. The room's own collision is by grids rasterized from its meshes (walk.js); out
// here everything solid is a circle, a box, a bar or an arc in a plan, so the clearance is computed, not stored.
//
//   makeGround()          { clear, height, outside, line, path, step, snap, solids, companion, dress }
//   clear(x, z)           metres from a point to the nearest solid thing or edge of the ground, CAP at
//                         most; negative outside it
//   height(x, z)          the ground underfoot: the porch, the steps (a ramp), the town, and what each district lays over it
//   outside(x, z)         past the door's middle, or anywhere round the rotunda
//   line(ax, az, bx, bz, r)  nothing nearer than r along a straight walk
//   path(from, to, r)     the way round, as [x, z] points from one to the other, or null
//   step(p, dx, dz, r)    p ({ x, z }) moved by a short step, sliding along what it meets
//   dress(mode)           the register the town is in: a few things stand in one alone (only)
//   mode                  which that is, or null before it has been told
//   solids                what stops a visitor, and after those the slopes that close what is too narrow for one (joinsOf)
//   companion             a circle that blocks while its r is over 0: the companion, where it sits
//   rooms                 the insides (interiors/plan.js), by id: { open }. Its floor and its doorway are ground while open is true, less what
//                         stands in it; shut, the building is solid
//
// The ground is three kinds of place laid over each other, and a spot is as clear as the clearest of them says: the door's reveal
// and passage, the open town less everything solid, and the ways over something solid (a wall's walk with its stairs), each of which is an
// outline. Where two meet they overlap, so nobody is stopped between them.
import { ANTAE, CAST, COLUMNS, DRUM, FOUNTAIN, GROUND, PASSAGE, PLACES, PROPS, STEPS, STYLOBATE, SURFACES, TOWN, WINGS } from './plan.js';
import { DISTRICTS } from './districts/index.js';
import { sliced, whole } from '../pace.js';
import { INTERIORS, outlineOf } from './interiors/plan.js';

// The door's reveal (shell.js ROOM.door): its half width, where it starts and ends, and the line
// across it where the room's own floor hands the visitor over to this one.
export const DOOR = { half: 2.5, h: 4.2, from: 12.76, to: 15.76, hand: 14.3 };
export const BODY = 0.34;                               // a figure's footprint, but for who has a room of their own (plan.js, ROOM)
const INSIDE = 11;                                      // the ground overlaps the room's floor this far in, so the hand-over is in the open

// The reveal and the passage between the wings, down the east side and back up the west.
const EAST = [[DOOR.half, INSIDE], [DOOR.half, DOOR.to], [PASSAGE.x[1], DOOR.to], [PASSAGE.x[1], PASSAGE.z[1]]];
const REVEAL = [...EAST, ...EAST.map(([x, z]) => [-x, z]).reverse()];
const RAD = Math.PI / 180;
const CAP = 6;                                          // no clearance is told further than this
const TILE = 4;                                         // the plan is read by tiles this wide, each with a list of what is near it

export const FOLK = [...CAST, ...DISTRICTS.flatMap((d) => d.cast)];     // everybody, wherever they stand
export const actorAt = (id) => FOLK.find((a) => a.id === id);
export const KEEPERS = [...new Set(FOLK.map((a) => a.keeper).filter(Boolean))].map((project) => ({ project, actor: FOLK.find((a) => a.keeper === project) }));

const between = (deg, from, to) => (((deg - from) % 360) + 360) % 360 <= to - from;
// Whether a surface (districts/index.js) is under a spot, and how high: metres over the open ground, or null.
function over(s, x, z) {
  if (s.ramp) {
    const [[ax, az, ay], [bx, bz, by]] = s.ramp;
    const l = Math.hypot(bx - ax, bz - az);
    const [ux, uz] = [(bx - ax) / l, (bz - az) / l];
    const t = (x - ax) * ux + (z - az) * uz;
    return t < 0 || t > l || Math.abs((x - ax) * uz - (z - az) * ux) > s.wide / 2 ? null : ay + ((by - ay) * t) / l;
  }
  const dx = x - s.at[0];
  const dz = z - s.at[1];
  if (s.ring) {
    const r = Math.hypot(dx, dz);
    return r >= s.ring[0] && r < s.ring[1] && between(Math.atan2(dx, dz) / RAD, s.from, s.to) ? s.y : null;
  }
  return Math.abs(dx) <= s.half[0] && Math.abs(dz) <= s.half[1] ? s.y : null;
}
const boxOf = (s) => (s.ramp ? [Math.min(s.ramp[0][0], s.ramp[1][0]) - s.wide, Math.max(s.ramp[0][0], s.ramp[1][0]) + s.wide, Math.min(s.ramp[0][1], s.ramp[1][1]) - s.wide, Math.max(s.ramp[0][1], s.ramp[1][1]) + s.wide]
  : [s.at[0] - (s.ring?.[1] ?? s.half[0]), s.at[0] + (s.ring?.[1] ?? s.half[0]), s.at[1] - (s.ring?.[1] ?? s.half[1]), s.at[1] + (s.ring?.[1] ?? s.half[1])]);
const keyOf = (x, z) => Math.floor(x / TILE) * 4096 + Math.floor(z / TILE);
const LAID = new Map();                                 // tile -> the surfaces that reach it
const RAISED = INTERIORS.filter((it) => it.floor).map(({ floor, door, room: { x, z } }) => {      // a room whose floor is over the open ground: as far as its wall's outer face
  const [xs, zs] = door.out[0] ? [[...x, door.front], z] : [x, [...z, door.front]];
  const [x0, x1, z0, z1] = [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)];
  return { at: [(x0 + x1) / 2, (z0 + z1) / 2], half: [(x1 - x0) / 2, (z1 - z0) / 2], y: floor };
});
for (const s of [...SURFACES, ...RAISED, ...DISTRICTS.flatMap((d) => d.surfaces)]) {
  const [x0, x1, z0, z1] = boxOf(s);
  for (let i = Math.floor(x0 / TILE); i <= Math.floor(x1 / TILE); i += 1) for (let j = Math.floor(z0 / TILE); j <= Math.floor(z1 / TILE); j += 1) {
    const k = i * 4096 + j;
    if (!LAID.has(k)) LAID.set(k, []);
    LAID.get(k).push(s);
  }
}

export function height(x, z) {
  if (z < PASSAGE.z[1] - 0.2 ? Math.abs(x) <= DOOR.half + 0.1 && z > 0 : Math.abs(x) <= STYLOBATE.x[1] && z <= STEPS.z[1]) {
    if (z <= STEPS.z[0]) return STYLOBATE.y;
    return STYLOBATE.y + ((GROUND - STYLOBATE.y) * (z - STEPS.z[0])) / (STEPS.z[1] - STEPS.z[0]);
  }
  let y = null;
  for (const s of LAID.get(keyOf(x, z)) ?? []) {
    const h = over(s, x, z);
    if (h !== null && (y === null || h > y)) y = h;
  }
  return GROUND + (y ?? 0);
}
export const outside = (x, z) => Math.hypot(x, z) > DRUM.outer - 0.1 || (z > DOOR.hand && Math.abs(x) < DOOR.half + 0.5);

// A plan's entry as what stops a visitor.
function solidOf(p) {
  const only = p.only ?? null;
  if (p.arc) return { id: p.id, only, x: p.at[0], z: p.at[1], arc: p.arc };
  if (p.from) return { id: p.id, only, x: (p.from[0] + p.to[0]) / 2, z: (p.from[1] + p.to[1]) / 2, bar: [...p.from, ...p.to], r: p.r };
  return { id: p.id, only, x: p.at[0], z: p.at[1], ...(p.half ? { hx: p.half[0], hz: p.half[1], ...(p.yaw ? { turn: [Math.cos(p.yaw * RAD), Math.sin(p.yaw * RAD)] } : {}) } : { r: p.r }) };
}
function solidThings() {
  const out = COLUMNS.at.map(([x, z]) => ({ id: 'column', x, z, hx: COLUMNS.base, hz: COLUMNS.base }));
  for (const [x, z] of ANTAE.at) out.push({ id: 'anta', x, z, hx: ANTAE.half[0], hz: ANTAE.half[1] });
  out.push({ id: 'rotunda', x: 0, z: 0, r: DRUM.foot });
  for (const s of [-1, 1]) out.push({ id: 'wing', x: (s * (WINGS.x[0] + WINGS.x[1])) / 2, z: (WINGS.z[0] + WINGS.z[1]) / 2, hx: (WINGS.x[1] - WINGS.x[0]) / 2, hz: (WINGS.z[1] - WINGS.z[0]) / 2 });
  out.push({ id: 'fountain', x: FOUNTAIN.at[0], z: FOUNTAIN.at[1], r: FOUNTAIN.r });
  for (const p of PLACES) {
    if (p.id === 'fountain') continue;
    const side = Math.abs(Math.sin(p.yaw)) > 0.5;                    // its front runs along z
    out.push({ id: p.id, x: p.at[0], z: p.at[1], hx: p.size[side ? 1 : 0] / 2, hz: p.size[side ? 0 : 1] / 2 });
  }
  for (const p of [...PROPS, ...DISTRICTS.flatMap((d) => d.solids)]) out.push(solidOf(p));
  // Whom one register has not is solid in the other alone.
  const only = (a) => (a.day.kind === 'nobody' ? 'night' : a.night.kind === 'nobody' ? 'day' : undefined);
  for (const a of FOLK) if (a.verb !== 'call') out.push({ id: a.id, x: a.at[0], z: a.at[1], r: a.room ?? BODY, only: only(a) });
  return out;
}

const toBox = (dx, dz, hx, hz) => {
  const qx = Math.abs(dx) - hx;
  const qz = Math.abs(dz) - hz;
  return Math.hypot(Math.max(qx, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qz), 0);
};
const toBar = ([ax, az, bx, bz], x, z) => {
  const ex = bx - ax;
  const ez = bz - az;
  const t = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez)));
  return Math.hypot(x - ax - ex * t, z - az - ez * t);
};
function toArc({ r, from, to, half }, dx, dz) {
  if (between(Math.atan2(dx, dz) / RAD, from, to)) return Math.abs(Math.hypot(dx, dz) - r) - half;
  return Math.min(...[from, to].map((a) => Math.hypot(dx - Math.sin(a * RAD) * r, dz - Math.cos(a * RAD) * r))) - half;
}
function toThing(s, x, z) {
  if (s.hull) return -toOutline(s.hull, x, z);
  if (s.arc) return toArc(s.arc, x - s.x, z - s.z);
  if (s.bar) return toBar(s.bar, x, z) - s.r;
  if (s.r !== undefined) return Math.hypot(x - s.x, z - s.z) - s.r;
  const dx = x - s.x;
  const dz = z - s.z;
  return s.turn ? toBox(dx * s.turn[0] - dz * s.turn[1], dx * s.turn[1] + dz * s.turn[0], s.hx, s.hz) : toBox(dx, dz, s.hx, s.hz);
}
function toOutline(outline, x, z) {
  let d = Infinity;
  let inside = false;
  for (let i = 0, j = outline.length - 1; i < outline.length; j = i, i += 1) {
    const [ax, az] = outline[j];
    const [bx, bz] = outline[i];
    d = Math.min(d, toBar([ax, az, bx, bz], x, z));
    if (az > z !== bz > z && x < ((bx - ax) * (z - az)) / (bz - az) + ax) inside = !inside;
  }
  return inside ? d : -d;
}

// Two solids that leave less between them than a visitor is wide are a trap: whoever walks at the gap with a key held goes into it and is stopped dead, in front of
// what looks like a way. So they are joined: the hull of what each has near the gap, an outline like any other solid, along which one slides to either side. It
// takes nothing that could be walked on but the pocket itself. Where things are drawn thinner than they are solid, thin them
// (plan.js) in its place: a gap that is open is better than one that is filled. A slope longer than NEAR reaches into the doors beside it.
const GAP = [0.15, 0.61];                               // narrower than the first nobody takes for a way; the second is a visitor (walk.js, CLEAR)
const NEAR = 0.8;                                       // how far from the gap a solid is still part of the slope
// Where a door stands a wall has no edge: a slope does not begin in a doorway.
const inDoorway = (x, z) => INTERIORS.some(({ door: d }) => { const [front, along] = d.out[0] ? [x, z] : [z, x]; return Math.abs(front - d.front) < 0.3 && Math.abs(along - d.mid) < d.w / 2; });
const spanOf = (s) => (s.bar ? Math.hypot(s.bar[2] - s.bar[0], s.bar[3] - s.bar[1]) / 2 + s.r : s.r ?? Math.hypot(s.hx, s.hz));
// Points along a solid's edge, a hand apart; of a long one those within r of a spot.
function edgeOf(s, at = null, r = Infinity) {
  const out = [];
  const put = (x, z) => { if (!at || (Math.hypot(x - at[0], z - at[1]) <= r && !inDoorway(x, z))) out.push([x, z]); };
  const side = ([ax, az], [bx, bz]) => { const n = Math.ceil(Math.hypot(bx - ax, bz - az) / 0.15); for (let i = 0; i < n; i += 1) put(ax + ((bx - ax) * i) / n, az + ((bz - az) * i) / n); };
  if (s.r !== undefined) {
    const ends = s.bar ? [s.bar.slice(0, 2), s.bar.slice(2)] : [[s.x, s.z]];
    for (const [x, z] of ends) for (let k = 0; k < 16; k += 1) put(x + Math.sin((k * Math.PI) / 8) * s.r, z + Math.cos((k * Math.PI) / 8) * s.r);
    if (s.bar) side(...ends);
    return out;
  }
  const [c, n] = s.turn ?? [1, 0];
  const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => [s.x + i * s.hx * c + j * s.hz * n, s.z - i * s.hx * n + j * s.hz * c]);
  corners.forEach((p, i) => side(p, corners[(i + 1) % 4]));
  return out;
}
function hullOf(points) {
  const half = (list) => {
    const h = [];
    for (const [x, z] of list) {
      while (h.length > 1 && (h.at(-1)[0] - h.at(-2)[0]) * (z - h.at(-2)[1]) <= (h.at(-1)[1] - h.at(-2)[1]) * (x - h.at(-2)[0]) + 1e-9) h.pop();
      h.push([x, z]);
    }
    return h.slice(0, -1);
  };
  const sorted = [...points].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  return [...half(sorted), ...half(sorted.reverse())];
}
export function joinsOf(solids) {
  const all = solids.filter((s) => !s.arc).map((s) => ({ s, span: spanOf(s) })).sort((a, b) => a.span - b.span);
  const out = [];
  all.forEach(({ s: a, span }, i) => {
    for (const { s: b, span: wide } of all.slice(i + 1)) {
      if (Math.hypot(a.x - b.x, a.z - b.z) > span + wide + GAP[1] || (a.only && b.only && a.only !== b.only) || toThing(b, a.x, a.z) > span + GAP[1]) continue;
      const only = a.only ?? b.only ?? null;
      const from = edgeOf(a).map((p) => [toThing(b, ...p), p]).sort((p, q) => p[0] - q[0]);
      if (from[0][0] < GAP[0]) continue;
      const mine = [];
      for (const [w, p] of from) {
        if (w >= GAP[1]) break;
        const [dx, dz] = [toThing(b, p[0] + 0.01, p[1]) - toThing(b, p[0] - 0.01, p[1]), toThing(b, p[0], p[1] + 0.01) - toThing(b, p[0], p[1] - 0.01)];
        const half = w / 2 / (Math.hypot(dx, dz) || 1);
        const mid = [p[0] - dx * half, p[1] - dz * half];
        if (mine.some((h) => toThing(h, ...mid) <= 0) || all.some(({ s: c, span: r }) => c !== a && c !== b && Math.abs(c.x - mid[0]) <= r && (!c.only || c.only === only) && toThing(c, ...mid) <= 0)) continue;       // closed already, or something stands in it: then its ends
        const hull = hullOf([...edgeOf(a, mid, NEAR), ...edgeOf(b, mid, NEAR)]);
        mine.push({ id: a.id + ' to ' + b.id, only, x: mid[0], z: mid[1], hull });
      }
      out.push(...mine);
    }
  });
  return out;
}

export function makeGround() {
  const solids = solidThings();
  solids.push(...joinsOf(solids));
  const companion = { id: 'companion', x: 0, z: 0, r: 0 };
  const outlines = [REVEAL, ...DISTRICTS.flatMap((d) => d.ways.map((w) => w.outline))].map((outline) => ({ outline, x: [Math.min(...outline.map((p) => p[0])), Math.max(...outline.map((p) => p[0]))], z: [Math.min(...outline.map((p) => p[1])), Math.max(...outline.map((p) => p[1]))] }));
  const rooms = Object.fromEntries(INTERIORS.map((it) => {
    const outline = outlineOf(it);
    const [xs, zs] = [0, 1].map((k) => outline.map((p) => p[k]));
    return [it.id, { open: false, outline, x: [Math.min(...xs), Math.max(...xs)], z: [Math.min(...zs), Math.max(...zs)], solids: it.solids.map(solidOf) }];
  }));
  const inner = Object.values(rooms);
  let mode = null;                                                   // null: both registers' things at once
  const tiles = new Map();                                           // what is within CAP of a tile, worked out the first time somebody is on it
  function near(x, z) {
    const k = keyOf(x, z);
    let list = tiles.get(k);
    if (!list) {
      const [mx, mz] = [(Math.floor(x / TILE) + 0.5) * TILE, (Math.floor(z / TILE) + 0.5) * TILE];
      list = solids.filter((s) => toThing(s, mx, mz) < CAP + TILE * 0.71);
      tiles.set(k, list);
    }
    return list;
  }
  function still(x, z) {                                             // the ground without the companion on it
    let d = Math.min(CAP, x - TOWN.x[0], TOWN.x[1] - x, z - TOWN.z[0], TOWN.z[1] - z);
    for (const s of near(x, z)) if (!s.only || !mode || s.only === mode) d = Math.min(d, toThing(s, x, z));
    if (d < CAP) for (const w of outlines) if (x > w.x[0] && x < w.x[1] && z > w.z[0] && z < w.z[1]) d = Math.max(d, Math.min(CAP, toOutline(w.outline, x, z)));
    for (const w of inner) if (w.open && x > w.x[0] && x < w.x[1] && z > w.z[0] && z < w.z[1]) d = Math.max(d, w.solids.reduce((least, s) => (s.only && mode && s.only !== mode ? least : Math.min(least, toThing(s, x, z))), toOutline(w.outline, x, z)));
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

  // The way round: a lattice over the porch, the piazza and the town beyond, joined wherever nothing is between.
  const lattices = new Map();                                        // a register each
  function* lattice(r) {
    const at = [[0, 12.4], [0, DOOR.hand], [0, 17], [0, 20.5]];
    for (let i = -3; i <= 3; i += 1) for (const z of [22.4, 25.5, 28.8, 32.2]) at.push([2.9 * i, z]);
    for (let x = -25; x <= 25; x += 5) for (let z = 35; z <= 79; z += 4.4) at.push([x, z]);
    for (let x = -60; x <= 54; x += 6) for (let z = -30; z <= 148; z += 6) if (!(Math.abs(x) < 27.5 && z > 13 && z < 82)) at.push([x, z]);
    at.push(...DISTRICTS.flatMap((d) => d.via), [27.6, 34.4], [-27.6, 34.4], [0, 81.5], [0, 87], [15, 28], [-15, 28], [15, 22], [-15, 22], [13, 80.6], [16, 81.2], [16, 83.8], [16, 87.2]);
    const list = [];
    for (const [x, z] of at) {
      yield;
      if (still(x, z) >= r + 0.05) list.push({ x, z, to: [] });
    }
    for (let a = 0; a < list.length; a += 1) {
      yield;
      for (let b = a + 1; b < list.length; b += 1) {
        const d = Math.hypot(list[a].x - list[b].x, list[a].z - list[b].z);
        if (d > 8 || !line(list[a].x, list[a].z, list[b].x, list[b].z, r)) continue;
        list[a].to.push([b, d]);
        list[b].to.push([a, d]);
      }
    }
    return list;
  }
  // The same ahead of the first call for it, with a turn for the page at each pace(). What it found is dropped if the register changed under it.
  async function ways(pace) {
    const of = mode;
    if (lattices.has(of)) return;
    const made = await sliced(lattice(NODE_R), pace);
    if (mode === of) lattices.set(of, made);
  }
  const NODE_R = 0.32;                                               // wide enough for the visitor, and so for the companion
  function path(from, to, r = NODE_R) {
    if (line(from[0], from[1], to[0], to[1], r)) return [from, to];
    if (!lattices.has(mode)) lattices.set(mode, whole(lattice(NODE_R)));
    const nodes = lattices.get(mode);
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
  const dress = (next) => { mode = next; };
  // What is nearest a spot, by its id: for the checks.
  const which = (x, z) => near(x, z).filter((s) => !s.only || !mode || s.only === mode).map((s) => [toThing(s, x, z), s.id]).sort((a, b) => a[0] - b[0])[0]?.[1] ?? 'the edge of the ground';
  return { clear, still, height, outside, line, path, ways, step, snap, solids, rooms, companion, dress, which, get mode() { return mode; } };
}
