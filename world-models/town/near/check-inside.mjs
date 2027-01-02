// Does anybody stand in something? node world-models/town/near/check-inside.mjs [ROOT]      ROOT: another checkout of the site, its built files and its plan
//   LOOK=folder: a picture of each who stands in something, from both sides of their front; on the right the town's other things are left out, and what they stand in is red
//   MOVE=-0.2,0.6,30   as if they stood so many metres along x and z from where the plan has them, turned so many degrees further round (with ONLY)
//   ONLY=seller-a,talk-a   these alone, by the plan's id        MODE=day    that register alone        ALL=1    what is allowed is listed too
// The town's built files against its cast, without a browser: each of the plan's people, by day and after hours, as the site puts them together (check-figure.mjs), with the work they do over and over, and who
// walks along the whole of their path, against every triangle of the town that stands still and against one another. Two things have to be so before it is said: the thing's faces cross
// the person's own, skin, hair, cloth or belt; and it goes more than AIR deep into the limb, taken as the closest round shape about it (its convex hull).
// "deep" is how far in the deepest spot of it lies, in millimetres. What somebody has in their hand is theirs and is not asked. What they sit on, lean on, hold or strike is allowed by name in inside.json:
// { id: [{ of: 'day' | 'night' or neither, thing: a word of its name, on: the limbs it may touch, where: [x, z, r] the thing's middle is within, most: millimetres, why }] }. Exit 1: somebody stands in something that is not allowed; 2: nobody was measured.
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import * as THREE from 'three';
import { ConvexHull } from 'three/examples/jsm/math/ConvexHull.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { height } from '../../../src/world/village/ground.js';
import { plainOf } from './check-figure.mjs';

const V = THREE.Vector3;
const M4 = THREE.Matrix4;
export const AIR = 0.008;                                              // metres: two that touch
const SOLE = 0.07;                                                    // what lies no higher than this over the soles is what they stand on: the paving's own swells, the line let into it
const [LONG, EACH] = [8, 0.25];                                       // seconds of their work, and between two looks at it
const PACE = 0.12;                                                    // metres between two looks at who walks
const THROUGH = /leaf|sprig|frond|needle|blade|petal|splash|fire|blaze|spray|wisp|ash$|crown|^lit-(ember|water)/;      // leaves, flowers, fire and water: a sleeve may go through them

// A mesh of several things, a stool and the table it stands at, as one list a thing: faces that share a corner are of one.
export function pieces(at) {
  const up = []; const top = (i) => { let k = i; while (up[k] !== k) { up[k] = up[up[k]]; k = up[k]; } return k; }; const seen = new Map();
  for (let n = 0; n < at.length; n += 9) { const f = up.push(up.length) - 1; for (const k of [0, 3, 6]) { const key = [0, 1, 2].map((c) => Math.round(at[n + k + c] * 2000)).join(); if (seen.has(key)) up[top(f)] = top(seen.get(key)); else seen.set(key, f); } }
  const by = new Map(); up.forEach((_, f) => { const t = top(f); if (!by.has(t)) by.set(t, []); const l = by.get(t); for (let c = 0; c < 9; c += 1) l.push(at[f * 9 + c]); });
  return [...by.values()];
}

// The town's still things, each a triangle list with a name: { name, box, at: Float64Array of nine a triangle }
export async function things(dir, mode, near) {
  const out = [];
  const { unstep } = await import('../../../src/world/village/batch.js');
  for (const file of readdirSync(dir).filter((f) => f.endsWith('-shell.glb') || f.endsWith('-' + mode + '.glb'))) {
    const bytes = readFileSync(new URL(file, dir));
    const { scene } = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '');
    unstep(scene);
    scene.updateMatrixWorld(true);
    const parts = new Map();
    for (const o of scene.children) if (o.name.startsWith('part-')) parts.set(o.name.slice(5), o);
    const box = new THREE.Box3();
    const put = (mesh, matrix, material, group) => {
      const g = mesh.geometry;
      if (!g.boundingBox) g.computeBoundingBox();
      if (!near(box.copy(g.boundingBox).applyMatrix4(matrix))) return;
      const { position } = g.attributes; const { index } = g; const at = []; const p = new V();
      const spot = Array.from({ length: position.count }, (_, i) => p.fromBufferAttribute(position, i).applyMatrix4(matrix).toArray());
      const one = new THREE.Box3();
      for (let t = 0; t < index.count; t += 3) {
        const c = [0, 1, 2].map((k) => spot[index.getX(t + k)]);
        one.makeEmpty(); for (const q of c) one.expandByPoint(p.set(...q));
        if (near(one)) at.push(...c[0], ...c[1], ...c[2]);
      }
      const name = material.replace(/^stone-/, '');
      if (at.length) for (const piece of pieces(at)) out.push({ name, group, piece: out.length, at: Float64Array.from(piece) });
    };
    const from = new M4();
    for (const o of scene.children) {
      if (/^(part|fig)-|^door-|^until|flyers|^(sky|line)$/.test(o.name) || /^(until|hills|line)/.test(o.userData.group ?? '')) continue;
      if (o.name.startsWith('lay-')) {
        const mesh = parts.get(o.userData.part);
        if (THROUGH.test(o.material.name) || mesh.userData.sown === true) continue;
        const { position, _x: x, _y: y, _z: z } = o.geometry.attributes;
        for (let i = 0; i < position.count; i += 1) {
          from.set(x.getX(i), y.getX(i), z.getX(i), position.getX(i), x.getY(i), y.getY(i), z.getY(i), position.getY(i), x.getZ(i), y.getZ(i), z.getZ(i), position.getZ(i), 0, 0, 0, 1);
          put(mesh, from.clone().multiply(mesh.matrixWorld), o.material.name, o.userData.group);
        }
      } else o.traverse((m) => { if (m.isMesh && !THROUGH.test(m.material.name)) put(m, m.matrixWorld, m.material.name, o.name); });
    }
  }
  return out;
}

// A limb: its own triangles as they are before it is turned, and the planes of the closest round shape about them. i: whose turn in made.turns it has.
function limbs({ tris, own, part, corners, bones }) {
  const by = new Map(); const spots = new Map(); const spot = (i) => { if (!spots.has(i)) spots.set(i, new V().fromBufferAttribute(own, i)); return spots.get(i); };
  tris.forEach((t, k) => { if (t.of === 'thing') return; const at = [0, 1, 2].map((c) => corners[k * 3 + c]); const i = part(at[0]); if (!by.has(i)) by.set(i, { bone: bones[i]?.[0] ?? t.bone, list: [] }); by.get(i).list.push(at.map(spot)); });
  return [...by].filter(([, { list }]) => list.length > 11).map(([i, { bone, list }]) => {
    const points = [...new Set(list.flat())];
    return { i, bone, list, box: new THREE.Box3().setFromPoints(points), planes: new ConvexHull().setFromPoints(points).faces.map((f) => [f.normal.x, f.normal.y, f.normal.z, f.constant]) };
  });
}
// How deep the deepest spot of a triangle lies behind all the planes: the most d for which something of it is left when each is moved in by d.
function deep(tri, planes, least) {
  const left = (d) => {
    let poly = tri;
    for (const [a, b, c, k] of planes) {
      const side = poly.map((p) => a * p[0] + b * p[1] + c * p[2] - k + d);
      if (side.every((s) => s <= 0)) continue;
      const next = [];
      for (let i = 0; i < poly.length; i += 1) { const j = (i + 1) % poly.length; if (side[i] <= 0) next.push(poly[i]); if (side[i] <= 0 !== side[j] <= 0) { const u = side[i] / (side[i] - side[j]); next.push(poly[i].map((v, n) => v + (poly[j][n] - v) * u)); } }
      if (!next.length) return null;
      poly = next;
    }
    return poly;
  };
  if (!left(least)) return null;
  let [lo, hi] = [least, 0.5];
  for (let i = 0; i < 12; i += 1) { const d = (lo + hi) / 2; if (left(d)) lo = d; else hi = d; }
  return { d: lo, at: left(lo)[0] };
}
// Whether an edge of the one goes through the other.
const [e1, e2, h_, s_, q_, r_] = Array.from({ length: 6 }, () => new V());
function pierced(p, q, a, b, c) {
  r_.subVectors(q, p); e1.subVectors(b, a); e2.subVectors(c, a); h_.crossVectors(r_, e2);
  const det = e1.dot(h_); if (Math.abs(det) < 1e-14) return false;
  s_.subVectors(p, a); const u = s_.dot(h_) / det; if (u < 0 || u > 1) return false;
  q_.crossVectors(s_, e1); const v = r_.dot(q_) / det; if (v < 0 || u + v > 1) return false;
  const t = e2.dot(q_) / det; return t >= 0 && t <= 1;
}
const crosses = (s, t) => [0, 1, 2].some((i) => pierced(s[i], s[(i + 1) % 3], ...t) || pierced(t[i], t[(i + 1) % 3], ...s));

const turned = (at, n, m) => [0, 3, 6].map((k) => { const [x, y, z] = [at[n + k], at[n + k + 1], at[n + k + 2]]; return [m[0] * x + m[4] * y + m[8] * z + m[12], m[1] * x + m[5] * y + m[9] * z + m[13], m[2] * x + m[6] * y + m[10] * z + m[14]]; });

// What of these things is in somebody: looks, [{ said, turns: a matrix a limb, in parts' order }]. Those near one another are taken together, so that a path is not asked of the whole town at each step.
const TOGETHER = 4;
export function inside(parts, list, looks, { far = false } = {}) {
  const found = new Map(); const box = new THREE.Box3(); const room = new THREE.Box3();
  for (let from = 0; from < looks.length; from += far ? TOGETHER : looks.length) {
    const some = looks.slice(from, from + (far ? TOGETHER : looks.length)).map((look) => {
      const limb = parts.map((l, k) => ({ l, m: look.turns[k], back: look.turns[k].clone().invert().elements, world: l.box.clone().applyMatrix4(look.turns[k]) }));
      return { look, limb, sole: Math.min(...limb.map((q) => q.world.min.y)) };
    });
    room.makeEmpty(); for (const { limb } of some) for (const q of limb) room.union(q.world);
    const close = [];
    for (const thing of list) {
      if (!thing.box.intersectsBox(room)) continue;
      const at = []; const a = thing.at;
      for (let n = 0; n < a.length; n += 9) {
        box.min.set(Math.min(a[n], a[n + 3], a[n + 6]), Math.min(a[n + 1], a[n + 4], a[n + 7]), Math.min(a[n + 2], a[n + 5], a[n + 8]));
        box.max.set(Math.max(a[n], a[n + 3], a[n + 6]), Math.max(a[n + 1], a[n + 4], a[n + 7]), Math.max(a[n + 2], a[n + 5], a[n + 8]));
        if (box.intersectsBox(room)) at.push({ n, lo: box.min.clone(), hi: box.max.clone() });
      }
      if (at.length) close.push({ thing, at });
    }
    for (const { look, limb, sole } of some) for (const { l, m, back, world } of limb) for (const { thing, at } of close) {
      const mid = world.getCenter(new V()); const key = [thing.name, thing.what, thing.piece, l.bone, far ? Math.round(mid.x / 2) + ',' + Math.round(mid.z / 2) : ''].join('|');
      const hit = at.filter(({ lo, hi }) => hi.y >= sole + SOLE && lo.x <= world.max.x && hi.x >= world.min.x && lo.y <= world.max.y && hi.y >= world.min.y && lo.z <= world.max.z && hi.z >= world.min.z).map(({ n }) => turned(thing.at, n, back));
      let best = null; const was = found.get(key)?.d ?? 0;
      for (const tri of hit) { const it = deep(tri, l.planes, Math.max(AIR, was, best?.d ?? 0)); if (it && it.d > (best?.d ?? was) + 1e-4) best = it; }
      if (!best) continue;
      const faces = hit.map((t) => t.map((c) => new V(...c)));         // the faces have to cross, for the round shape is more than the limb
      const boxes = faces.map((t) => new THREE.Box3().setFromPoints(t));
      const one = new THREE.Box3();
      if (!l.list.some((f) => { one.setFromPoints(f); return faces.some((t, k) => boxes[k].intersectsBox(one) && crosses(f, t)); })) continue;
      found.set(key, { d: best.d, at: new V(...best.at).applyMatrix4(m), up: 0, sole, bone: l.bone, thing, look });
    }
  }
  return [...found.values()].sort((a, b) => b.d - a.d);
}

// Every way somebody is seen: through their work, or once round their path. Nobody is there to wait for.
function looksOf(actor, { made }, parts, wayOf) {
  const out = []; const { mesh } = made; const last = new V(1e9, 0, 0);
  const look = (said) => { mesh.updateMatrixWorld(true); out.push({ said, turns: parts.map((l) => new M4().fromArray(made.turns, l.i * 16).premultiply(mesh.matrixWorld)) }); };
  if (!actor.path) { made.update(0, 0, null); for (let t = EACH; t <= LONG + 3; t += EACH) { made.update(t, EACH, null); if (t > 3) look(t.toFixed(1) + ' s'); } return out; }
  const long = wayOf(actor.path).long; let gone = 0; let t = 0;
  for (made.update(0, 0, null); gone < long && t < 900; t += 1 / 30) {
    const before = mesh.position.clone(); made.update(t, 1 / 30, null); gone += Math.hypot(mesh.position.x - before.x, mesh.position.z - before.z);
    if (mesh.position.distanceTo(last) > PACE) { last.copy(mesh.position); look('on their way at ' + last.x.toFixed(1) + ', ' + last.z.toFixed(1)); }
  }
  return out;
}

const args = process.argv.slice(2); const given = args.find((a) => !a.startsWith('--'));
const ROOT = given ? pathToFileURL(resolve(given) + '/') : new URL('../../../', import.meta.url);
const KEPT = new URL('inside.json', import.meta.url);

export async function everybody({ root = ROOT, modes = ['day', 'night'], only = null, say = () => {}, look = null, shifts = null, move = null } = {}) {
  const plan = await import(new URL('src/world/village/plan.js', root).href);
  const { DISTRICTS } = await import(new URL('src/world/village/districts/index.js', root).href);
  const { wayOf } = await import(new URL('src/world/village/figures.js', root).href);
  const cast = [...plan.CAST, ...DISTRICTS.flatMap((d) => d.cast)]; const home = new Map(DISTRICTS.flatMap((d) => d.cast.map((a) => [a.id, d.id])));
  const known = [...plan.PROPS.map((p) => ({ ...p })), ...DISTRICTS.flatMap((d) => [...d.things, ...(d.solids ?? [])])].filter((p) => p.at);
  // what the plan calls whatever is nearest there
  const called = (x, z) => { let best = ['', 1.2]; for (const p of known) { const d = p.half ? Math.hypot(Math.max(0, Math.abs(x - p.at[0]) - p.half[0]), Math.max(0, Math.abs(z - p.at[1]) - p.half[1])) : Math.hypot(x - p.at[0], z - p.at[1]) - (p.r ?? 0); if (d < best[1]) best = [p.id, d]; } return best[0]; };
  const out = [];
  for (const mode of modes) {
    const people = [];
    for (const actor of cast) {
      if (!actor[mode] || actor[mode].kind === 'nobody' || actor.pose === 'flock') continue;
      const it = await plainOf(actor.id, { dir: new URL('public/world/village/', root), cast, mode });
      if (!it) { out.push({ id: actor.id, mode, missing: true }); continue; }
      const parts = limbs(it); const looks = looksOf(actor, it, parts, wayOf); const room = new THREE.Box3();
      for (const l of looks) for (const [k, p] of parts.entries()) room.union(p.box.clone().applyMatrix4(l.turns[k]));
      const by = new M4(); if (move && only?.includes(actor.id)) { const [x, z] = actor.at; by.makeTranslation(x + move[0], height(x + move[0], z + move[1]) - height(x, z), z + move[1]).multiply(new M4().makeRotationY(((move[2] ?? 0) * Math.PI) / 180)).multiply(new M4().makeTranslation(-x, 0, -z)); for (const l of looks) l.turns = l.turns.map((m) => by.clone().multiply(m)); room.applyMatrix4(by); }
      people.push({ actor, it, parts, looks, room, by });
    }
    const asked = people.filter((p) => !only || only.includes(p.actor.id));
    say(mode + ': ' + people.length + ' are there, ' + asked.length + ' asked');
    const cells = asked.flatMap((p) => (p.actor.path ? p.looks.filter((_, i) => i % 6 === 0).map((l) => new THREE.Box3().setFromPoints(p.parts.map((q, k) => q.box.getCenter(new V()).applyMatrix4(l.turns[k]))).expandByScalar(0.9)) : [shifts ? p.room.clone().expandByScalar(Math.max(...shifts.map((s) => Math.hypot(...s)))) : p.room]));
    const still = await things(new URL('public/world/village/', root), mode, (b) => cells.some((c) => c.intersectsBox(b)));
    say(mode + ': ' + still.reduce((n, t) => n + t.at.length / 9, 0) + ' triangles of the town within reach');
    const boxed = still.map((t) => ({ name: t.name, what: t.group, piece: t.piece, at: t.at, box: new THREE.Box3().setFromArray(t.at) }));
    for (const p of asked) {
      const list = boxed.filter((t) => t.box.intersectsBox(p.room));
      for (const q of people) if (q !== p && !q.actor.path && q.room.intersectsBox(p.room)) { const at = Float64Array.from(stood(q)); list.push({ name: q.actor.id, what: 'somebody', at, box: new THREE.Box3().setFromArray(at) }); }
      if (shifts) { out.push({ id: p.actor.id, mode, clear: clearAt(p, boxed, people, shifts) }); continue; }
      const hits = inside(p.parts, list, p.looks, { far: !!p.actor.path });
      for (const h of hits) out.push({ id: p.actor.id, mode, district: home.get(p.actor.id) ?? 'forecourt', bone: h.bone, mm: Math.round(h.d * 1000), thing: h.thing.name, group: h.thing.what, piece: h.thing.piece, box: h.thing.box && [h.thing.box.min, h.thing.box.max].map((v) => v.toArray().map((n) => +n.toFixed(2))), place: h.thing.what === 'somebody' ? '' : called(h.at.x, h.at.z), at: h.at.toArray().map((v) => +v.toFixed(2)), up: +(h.at.y - h.sole).toFixed(2), look: h.look.said });
    }
    for (const p of look ? asked : []) { const mine = out.filter((h) => h.id === p.actor.id && h.mode === mode && !h.missing); if (mine.length || only) look(mine.length ? mine : [{ id: p.actor.id, mode }], pictured(p, boxed.concat(people.filter((q) => q !== p && !q.actor.path && q.room.intersectsBox(p.room)).map((q) => { const at = Float64Array.from(stood(q)); return { name: q.actor.id, what: 'somebody', at, box: q.room }; })), mine)); }
    out.asked = (out.asked ?? 0) + asked.length;
  }
  return out;
}
export const allowed = (allow, h) => (allow[h.id] ?? []).find((w) => (!w.of || w.of === h.mode) && (h.thing + ' ' + h.place + ' ' + h.group).includes(w.thing) && (!w.on || w.on.includes(h.bone)) && h.mm <= w.most
  && (!w.where || Math.hypot((h.box[0][0] + h.box[1][0]) / 2 - w.where[0], (h.box[0][2] + h.box[1][2]) / 2 - w.where[1]) <= w.where[2]));

// Of these [x, z] metres from where they stand, those at which they stand in nothing at all: for whoever looks for a better place. Six of their looks are enough to look for one.
function clearAt(p, still, people, shifts) {
  const others = people.filter((q) => q !== p && !q.actor.path).map((q) => { const at = Float64Array.from(stood(q)); return { name: q.actor.id, what: 'somebody', at, box: new THREE.Box3().setFromArray(at) }; });
  return shifts.filter(([x, z]) => {
    const by = new M4().makeTranslation(x, 0, z); const room = p.room.clone().translate(new V(x, 0, z));
    const looks = p.looks.filter((_, i) => i % 6 === 0).map((l) => ({ said: l.said, turns: l.turns.map((m) => by.clone().multiply(m)) }));
    return !inside(p.parts, [...still, ...others].filter((t) => t.box.intersectsBox(room)), looks).length;
  });
}

// Everything of somebody, and what is in their hands, where it is at the first look.
export function stood({ it, looks, parts, by }) {
  const turn = new Map(parts.map((l, k) => [l.i, looks[0].turns[k]])); const { mesh, turns } = it.made; const p = new V(); const out = [];
  for (const i of it.corners) { const b = it.part(i); if (!turn.has(b)) turn.set(b, new M4().fromArray(turns, b * 16).premultiply(mesh.matrixWorld).premultiply(by)); out.push(...p.fromBufferAttribute(it.own, i).applyMatrix4(turn.get(b)).toArray()); }
  return out;
}

// Four pictures in a row, no browser needed: from either side of their front, and the same two with nothing of the town but what they stand in.
const DOTS = 460;
function pictured(p, list, hits) {
  const red = new Set(hits.map((h) => h.thing + '|' + h.group + '|' + h.piece)); const { it, looks, parts } = p; const wide = Math.max(...p.room.getSize(new V()).toArray()) + 0.5;
  const mid = p.room.getCenter(new V()); const mine = stood(p); const { mesh } = it.made; const out = Buffer.alloc(DOTS * 4 * DOTS * 3, 235);   const around = new THREE.Box3().setFromCenterAndSize(mid, new V(wide, wide, wide)); const facing = mesh.rotation.y;
  for (let view = 0; view < 4; view += 1) {
    const a = facing + (view % 2 ? -1 : 1) * 0.95; const eye = new V(Math.sin(a) * 0.96, 0.28, Math.cos(a) * 0.96).normalize(); const right = new V(Math.cos(a), 0, -Math.sin(a)); const up = new V().crossVectors(eye, right);
    const deepest = new Float32Array(DOTS * DOTS).fill(-1e9); const scale = DOTS / wide; const q = new V(); const n = new V(); const [u, w] = [new V(), new V()];
    const draw = (A, i, colour) => {
      const s = [0, 3, 6].map((k) => { q.set(A[i + k], A[i + k + 1], A[i + k + 2]).sub(mid); return [DOTS / 2 + q.dot(right) * scale, DOTS / 2 - q.dot(up) * scale, q.dot(eye)]; });
      const det = (s[1][0] - s[0][0]) * (s[2][1] - s[0][1]) - (s[2][0] - s[0][0]) * (s[1][1] - s[0][1]); if (Math.abs(det) < 1e-6) return;
      n.crossVectors(u.set(A[i + 3] - A[i], A[i + 4] - A[i + 1], A[i + 5] - A[i + 2]), w.set(A[i + 6] - A[i], A[i + 7] - A[i + 1], A[i + 8] - A[i + 2])).normalize(); const lit = 0.45 + 0.55 * Math.abs(n.dot(eye));
      for (let y = Math.max(0, Math.ceil(Math.min(s[0][1], s[1][1], s[2][1]))); y <= Math.min(DOTS - 1, Math.max(s[0][1], s[1][1], s[2][1])); y += 1) for (let x = Math.max(0, Math.ceil(Math.min(s[0][0], s[1][0], s[2][0]))); x <= Math.min(DOTS - 1, Math.max(s[0][0], s[1][0], s[2][0])); x += 1) {
        const b = ((x - s[0][0]) * (s[2][1] - s[0][1]) - (s[2][0] - s[0][0]) * (y - s[0][1])) / det; const c = ((s[1][0] - s[0][0]) * (y - s[0][1]) - (x - s[0][0]) * (s[1][1] - s[0][1])) / det;
        if (b < 0 || c < 0 || b + c > 1) continue;
        const z = s[0][2] + b * (s[1][2] - s[0][2]) + c * (s[2][2] - s[0][2]); if (z <= deepest[y * DOTS + x]) continue;
        deepest[y * DOTS + x] = z; const o = (y * DOTS * 4 + view * DOTS + x) * 3; for (let k = 0; k < 3; k += 1) out[o + k] = Math.min(255, colour[k] * lit * 255);
      }
    };
    for (const t of list) { const bad = red.has(t.name + '|' + t.what + '|' + t.piece); if (!t.box.intersectsBox(around) || (view > 1 && !bad)) continue; for (let i = 0; i < t.at.length; i += 9) draw(t.at, i, bad ? [0.9, 0.2, 0.12] : [0.62, 0.66, 0.70]); }
    it.tris.forEach((t, k) => draw(mine, k * 9, t.colour.map((c) => 0.12 + 0.88 * c)));
  }
  return Buffer.concat([Buffer.from('P6 ' + DOTS * 4 + ' ' + DOTS + ' 255\n'), out]);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const allow = existsSync(KEPT) ? JSON.parse(readFileSync(KEPT)) : {};
  const found = await everybody({ modes: process.env.MODE ? [process.env.MODE] : undefined, only: process.env.ONLY?.split(',') ?? null, move: process.env.MOVE?.split(',').map(Number) ?? null, say: (s) => console.error(s), look: process.env.LOOK ? (hits, picture) => { mkdirSync(process.env.LOOK, { recursive: true }); writeFileSync(process.env.LOOK + '/' + hits[0].id + '-' + hits[0].mode + '.ppm', picture); } : null });
  if (!found.asked) { console.error('check-inside: nobody was measured'); process.exit(2); }
  const fine = (h) => allowed(allow, h);
  const bad = found.filter((h) => h.missing || !fine(h)); const who = new Map();
  for (const h of process.env.ALL ? found : bad) { const k = h.id + ' ' + h.mode; if (!who.has(k)) who.set(k, []); who.get(k).push(h); }
  for (const [k, list] of [...who].sort((a, b) => (b[1][0].mm ?? 1e9) - (a[1][0].mm ?? 1e9))) {
    console.log((list.some((h) => bad.includes(h)) ? 'FAILED ' : 'ok     ') + k + (list[0].district && list[0].district !== 'forecourt' ? ' (' + list[0].district + ')' : ''));
    for (const h of list) console.log(h.missing ? '         is in no file' : '         ' + String(h.mm).padStart(4) + ' mm  ' + h.bone.padEnd(12) + ' in ' + h.thing + (h.place ? ', ' + h.place : '') + ' (' + h.group + '), ' + h.up + ' m up, at ' + h.at.join(', ') + ', ' + h.look);
  }
  if (process.env.JSON_TO) writeFileSync(process.env.JSON_TO, JSON.stringify(found));
  console.log((bad.length ? 'FAILED' : 'PASSED') + ' check-inside: ' + new Set(bad.map((h) => h.id + h.mode)).size + ' of ' + found.asked + ' stand in something');
  process.exit(bad.length ? 1 : 0);
}
