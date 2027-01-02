// Does somebody near have skin out of the cloth it should be under, however far out? No browser, a minute or so. Run from anywhere:
//   node world-models/town/near/check-skin.mjs WHO [FILE.near]        FILE.near: as they were just packed; else public/world/near/WHO.near
// check-person.py counts skin that stands at most 6 mm before its cloth: an arm that had broken right through a sleeve's hem was none of that. Here nothing is asked of how far: between a limb's bone and its skin
// there is never a cloth. Where there is one, that skin is outside, and what of it is seen is measured, as the largest spot from any place, in square millimetres. Where a bone itself goes through cloth, the skin
// round that place is measured too: a limb that goes straight through a wall of cloth has none between. At rest, with the head turned to both sides, and with the arm at the other end of what it does, the cloth going after it as the page has it. Hands, feet and the head are not asked:
// what is held in a fist lies between its bones and its skin. check-person.py asks about forearm and hand against cloth in another way.
// How it was seen that this refuses, on all of the thirteen signed: NOTCH=mm takes the skin just above the right sleeve's hem that far out through it, at the end of what they do alone, as an arm once came out of a real
// one: refused at 8, 15, 25 and 40 mm. OUT=degrees turns the whole right arm out of its clothes: refused at 15 degrees.
// KNOWN: an arm that is out whole is not always seen. At 25 and 40 degrees the fair child passes and at 40 the schoolmaster: no cloth is left between its bone and its skin, and where it leaves the sleeve is hidden. It is
// not for want of skin, which the files have under the sleeve too. At 8 degrees the old man's arm passes; whether it is out of his wide sleeve at all there was not looked at.
// The real build with the fault (the dealer's, fd796642) is gone; this was never tried on it. Exit 1: over a limit; 2: nothing could be measured.
import { existsSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { risen } from '../../../src/world/village/one.js';

const ROOT = new URL('../../../', import.meta.url);
const LIMIT = { spot: 25, bone: 80 };                                   // square millimetres seen. The furthest of the thirteen signed: 17, where the turned-in neckline of the woman with the jar lies in her neck; and 58,
                                                                       // inside the neckline of the woman with the loaves: cloth tucked into an armpit crosses the bone just under it
const SHALLOW = 0.006;                                                 // metres out: so far check-person.py has it
const LEAVES = Math.cos(Math.PI / 4);                                  // the line from the bone goes out through that skin, not along it: inside an open neckline it lies along the skin and through the edge
const SQUARE = 0.5;                                                    // or, on a limb, through the cloth's wall and not along it: the skin of a sharp notch faces anywhere, and 17 of 52 passed by the line above alone
const ROUND = 0.03;                                                    // metres along the bone to both sides of where it goes through
const [EYES, OFF, SIDES, TURN] = [[1.60, 1.15], [0.6, 0.9, 2.2], 8, 1.15];      // as check-person.py has them
const [DOTS, WIDE] = [500, 1.0];                                       // of a picture, and metres across it: two millimetres a dot
const LIMBS = { pelvis: 'spine', spine: 'chest', chest: 'neck', 'upperarm.L': 'forearm.L', 'upperarm.R': 'forearm.R', 'forearm.L': 'hand.L', 'forearm.R': 'hand.R', 'thigh.L': 'shin.L', 'thigh.R': 'shin.R', 'shin.L': 'foot.L', 'shin.R': 'foot.R' };      // each bone goes to where the next begins
const V = THREE.Vector3;
const [who, source] = process.argv.slice(2);
if (!who) { console.error('check-skin.mjs WHO [FILE.near]'); process.exit(2); }
const path = source ?? new URL('public/world/near/' + who + '.near', ROOT).pathname;
if (!existsSync(path)) { console.error('no file ' + path); process.exit(2); }

// how the page reads a file, in its own words: they are in near-shapes.js, or still in near.js
function reader() {
  const text = ['near-shapes.js', 'near.js'].map((f) => new URL('src/world/village/' + f, ROOT)).filter((f) => existsSync(f)).map((f) => readFileSync(f, 'utf8')).join('\n').replaceAll('\nexport function ', '\nfunction ');
  const take = (name) => { const from = text.indexOf('\nfunction ' + name + '('); const to = text.indexOf('\n}\n', from); if (from < 0 || to < 0) throw new Error('the page has no ' + name + '() any more: check-skin.mjs reads by it'); return text.slice(from, to + 3); };
  return new Function(['rows', 'walked', 'grown'].map(take).join('') + 'return { rows, walked, grown };')();
}
const posed = (bones, pose) => {
  const all = []; const euler = new THREE.Euler();
  for (const [name, up, at] of bones) {
    const [x, y, z] = (pose[name] ?? [0, 0, 0]).map((a) => (a * Math.PI) / 180);
    const m = new THREE.Matrix4().makeRotationFromEuler(euler.set(x, y, z, 'ZYX')).setPosition(...at).multiply(new THREE.Matrix4().makeTranslation(-at[0], -at[1], -at[2]));
    all.push(up < 0 ? m : all[up].clone().multiply(m));
  }
  return all;
};

let bytes = readFileSync(path); if (bytes[0] === 0x1f) bytes = gunzipSync(bytes);
const long = bytes.readUInt32LE(0); const doc = JSON.parse(bytes.subarray(4, 4 + long)); const data = new Uint8Array(bytes.subarray(4 + long));
const { rows, walked, grown } = reader();
const names = doc.bones.map(([n]) => n);
const mesh = Object.fromEntries(doc.meshes.map((m) => {
  const { face, around } = walked(data, m); const n = m.corners;
  const P = Float64Array.from(grown(data, m.place, n, 3, 2, around, true), (v, i) => v * doc.step + doc.start[i % 3]);
  const [W, H, K] = [grown(data, m.who, n, 4, 1, around), grown(data, m.much, n, 4, 1, around), grown(data, m.sort, n, 2, 1, around)];
  const G = new Float64Array(n * 3);
  if (m.gives) { const which = rows(data, m.which, m.gives, 1, 2); rows(data, m.give, m.gives, 3, 2).forEach((v, i) => { G[which[(i / 3) | 0] * 3 + (i % 3)] = (v - 32768) * 0.0005; }); }
  const bone = Array.from({ length: n }, (_, i) => { let k = 0; for (let c = 1; c < 4; c += 1) if (H[i * 4 + c] > H[i * 4 + k]) k = c; return W[i * 4 + k]; });
  return [m.name, { face, n, P, W, H, G, bone, at: m.name === 'cloth' && doc.lining ? grown(data, m.spot, n, 2, 2, around, true) : null, kind: Array.from({ length: n }, (_, i) => K[i * 2]) }];
}));
const { skin, cloth } = mesh;
const wool = []; for (let t = 0; t < cloth.face.length; t += 3) { const k = cloth.kind[cloth.face[t]]; if (k === 1 || k === 2) wool.push(cloth.face[t], cloth.face[t + 1], cloth.face[t + 2]); }      // not belts, sandals, cords of leather
const limbs = [...wool];                                               // what a limb's own bone must not go through: without the lining, which begins at the root of the arm
// A lining (pack.py says where on the sheet it lies): skin may lie over the 20 mm in from its free edge, as in check-person.py. Those triangles are left out; the rest of it counts as any cloth.
if (doc.lining) {
  const { P, at } = cloth; const under = (i) => doc.lining.some(([a, b, c, d]) => { const [u, v] = [at[i * 2] / 8191, at[i * 2 + 1] / 8191]; return u > a - 0.0003 && v > b - 0.0003 && u < c + 0.0003 && v < d + 0.0003; });
  const key = (i) => [0, 1, 2].map((c) => Math.round(P[i * 3 + c] * 5000)).join(); const many = new Map(); const sides = [];
  for (let t = 0; t < wool.length; t += 3) { const ids = [wool[t], wool[t + 1], wool[t + 2]]; if (!ids.every(under)) continue; ids.forEach((i, c) => { const e = [key(i), key(ids[(c + 1) % 3])].sort().join('|'); many.set(e, (many.get(e) ?? 0) + 1); sides.push([e, i]); }); }
  for (let t = limbs.length - 3; t >= 0; t -= 3) if (under(limbs[t]) && under(limbs[t + 1]) && under(limbs[t + 2])) limbs.splice(t, 3);
  const edge = sides.filter(([e]) => many.get(e) === 1).map(([, i]) => [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]]); const kept = []; let left = 0;
  for (let t = 0; t < wool.length; t += 3) {
    const ids = [wool[t], wool[t + 1], wool[t + 2]]; const mid = [0, 1, 2].map((c) => ids.reduce((s, i) => s + P[i * 3 + c] / 3, 0));
    if (ids.every(under) && edge.some((e) => Math.hypot(e[0] - mid[0], e[1] - mid[1], e[2] - mid[2]) < 0.02)) left += 1; else kept.push(...ids);
  }
  wool.splice(0, wool.length, ...kept); console.log('lining: ' + left + ' triangles at its edge are not asked');
}
if (!wool.length) { console.error(who + ': no cloth'); process.exit(2); }

const back = posed(doc.bones, doc.pose).map((m) => m.invert());
const angle = (B) => { const m = B[names.indexOf('chest')].clone().invert().multiply(B[names.indexOf('forearm.R')]); const e = m.elements; return Math.acos(Math.min(1, Math.max(-1, (e[0] + e[5] + e[10] - 1) / 2))); };
const by = (pose) => posed(doc.bones, pose).map((m, i) => m.multiply(back[i]));
const act = { ...doc.pose, ...doc.act }; const most = angle(by(act));
const turned = (yaw) => ({ ...doc.pose, ...Object.fromEntries([['neck', 0.32], ['head', 0.62]].map(([n, k]) => { const [x, y, z] = doc.pose[n] ?? [0, 0, 0]; return [n, [x, y + (yaw * k * 180) / Math.PI, z]]; })) });
const POSES = { rest: doc.pose, left: turned(TURN), right: turned(-TURN), act };
function moved({ n, P, W, H, G }, B, rise) {
  const out = new Float64Array(n * 3); const E = B.map((m) => m.elements);
  for (let i = 0; i < n; i += 1) {
    const [x, y, z] = [0, 1, 2].map((c) => P[i * 3 + c] + G[i * 3 + c] * rise); let sum = 0;
    for (let c = 0; c < 4; c += 1) { const h = H[i * 4 + c]; if (!h) continue; sum += h; const e = E[W[i * 4 + c]]; for (let r = 0; r < 3; r += 1) out[i * 3 + r] += h * (e[r] * x + e[4 + r] * y + e[8 + r] * z + e[12 + r]); }
    for (let r = 0; r < 3; r += 1) out[i * 3 + r] /= sum;
  }
  return out;
}

// The triangles of the cloth in boxes of five centimetres, so that a short line asks only those it comes by.
const BOX = 0.05;
const met_ = { square: 0 };                                       // how squarely the line asked last went through it: 1 straight, 0 along it
function boxed(C, wool) {
  const boxes = new Map(); const key = (x, y, z) => (x + 512) * 1048576 + (y + 512) * 1024 + z + 512;
  for (let t = 0; t < wool.length; t += 3) {
    const [lo, hi] = [Math.min, Math.max].map((f) => [0, 1, 2].map((c) => Math.floor(f(C[wool[t] * 3 + c], C[wool[t + 1] * 3 + c], C[wool[t + 2] * 3 + c]) / BOX)));
    for (let x = lo[0]; x <= hi[0]; x += 1) for (let y = lo[1]; y <= hi[1]; y += 1) for (let z = lo[2]; z <= hi[2]; z += 1) { const k = key(x, y, z); if (!boxes.has(k)) boxes.set(k, []); boxes.get(k).push(t); }
  }
  // how far from b the first cloth between a and b is, metres, or -1
  return (a, b) => {
    const d = [0, 1, 2].map((c) => b[c] - a[c]); const size = Math.hypot(...d); let furthest = -1; const met = new Set();
    const [lo, hi] = [Math.min, Math.max].map((f) => [0, 1, 2].map((c) => Math.floor(f(a[c], b[c]) / BOX)));
    for (let x = lo[0]; x <= hi[0]; x += 1) for (let y = lo[1]; y <= hi[1]; y += 1) for (let z = lo[2]; z <= hi[2]; z += 1) for (const t of boxes.get(key(x, y, z)) ?? []) {
      if (met.has(t)) continue; met.add(t);
      const [p, q, r] = [wool[t] * 3, wool[t + 1] * 3, wool[t + 2] * 3];
      const [ux, uy, uz, vx, vy, vz] = [C[q] - C[p], C[q + 1] - C[p + 1], C[q + 2] - C[p + 2], C[r] - C[p], C[r + 1] - C[p + 1], C[r + 2] - C[p + 2]];
      const [hx, hy, hz] = [d[1] * vz - d[2] * vy, d[2] * vx - d[0] * vz, d[0] * vy - d[1] * vx]; const e = ux * hx + uy * hy + uz * hz; if (Math.abs(e) < 1e-14) continue;
      const [sx, sy, sz] = [a[0] - C[p], a[1] - C[p + 1], a[2] - C[p + 2]]; const u = (sx * hx + sy * hy + sz * hz) / e; if (u < 0 || u > 1) continue;
      const [qx, qy, qz] = [sy * uz - sz * uy, sz * ux - sx * uz, sx * uy - sy * ux]; const v = (d[0] * qx + d[1] * qy + d[2] * qz) / e; if (v < 0 || u + v > 1) continue;
      const w = (vx * qx + vy * qy + vz * qz) / e; if (w < 0 || w > 1) continue;
      if ((1 - w) * size <= furthest) continue; furthest = (1 - w) * size; met_.square = Math.abs(e) / (size * Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx));
    }
    return furthest;
  };
}

// Which triangle is nearest at each dot, seen from eye; of: how many come first that are skin.
function drawn(eye, to, sets) {
  const near = new Float64Array(DOTS * DOTS); const which = new Int32Array(DOTS * DOTS).fill(-1);
  const ahead = to.clone().sub(eye); const off = ahead.length(); ahead.divideScalar(off); const right = new V().crossVectors(ahead, new V(0, 1, 0)).normalize(); const up = new V().crossVectors(right, ahead); const k = (DOTS / WIDE) * off;
  let base = 0;
  for (const [Q, face] of sets) {
    const n = Q.length / 3; const S = new Float64Array(n * 3);
    for (let i = 0; i < n; i += 1) { const [x, y, z] = [Q[i * 3] - eye.x, Q[i * 3 + 1] - eye.y, Q[i * 3 + 2] - eye.z]; const f = x * ahead.x + y * ahead.y + z * ahead.z; S[i * 3 + 2] = f > 0.02 ? 1 / f : -1; S[i * 3] = DOTS / 2 + ((x * right.x + y * right.y + z * right.z) * k) / f; S[i * 3 + 1] = DOTS / 2 - ((x * up.x + y * up.y + z * up.z) * k) / f; }
    for (let t = 0; t < face.length; t += 3) {
      const [a, b, c] = [face[t] * 3, face[t + 1] * 3, face[t + 2] * 3]; if (S[a + 2] < 0 || S[b + 2] < 0 || S[c + 2] < 0) continue;
      const [x0, x1] = [Math.max(0, Math.ceil(Math.min(S[a], S[b], S[c]))), Math.min(DOTS - 1, Math.floor(Math.max(S[a], S[b], S[c])))]; const [y0, y1] = [Math.max(0, Math.ceil(Math.min(S[a + 1], S[b + 1], S[c + 1]))), Math.min(DOTS - 1, Math.floor(Math.max(S[a + 1], S[b + 1], S[c + 1])))];
      const d = (S[b] - S[a]) * (S[c + 1] - S[a + 1]) - (S[c] - S[a]) * (S[b + 1] - S[a + 1]); if (x0 > x1 || y0 > y1 || Math.abs(d) < 1e-12) continue;
      for (let y = y0; y <= y1; y += 1) for (let x = x0; x <= x1; x += 1) {
        const u = ((S[b] - x) * (S[c + 1] - y) - (S[c] - x) * (S[b + 1] - y)) / d; const v = ((S[c] - x) * (S[a + 1] - y) - (S[a] - x) * (S[c + 1] - y)) / d; const w = 1 - u - v; if (u < 0 || v < 0 || w < 0) continue;
        const z = u * S[a + 2] + v * S[b + 2] + w * S[c + 2]; const at = y * DOTS + x; if (z > near[at]) { near[at] = z; which[at] = base + t / 3; }
      }
    }
    base += face.length / 3;
  }
  return { which, size: (at) => ((1 / near[at]) * WIDE / DOTS / off * 1000) ** 2 };
}
// the largest spot of dots that touch, in square millimetres, and a dot of it
function largest(on, size) {
  let best = [0, -1]; const met = new Uint8Array(on.length);
  for (let s = 0; s < on.length; s += 1) { if (!on[s] || met[s]) continue; let sum = 0; let many = 0; const open = [s]; met[s] = 1; while (open.length) { const i = open.pop(); sum += size(i); many += 1; for (const j of [i - 1, i + 1, i - DOTS, i + DOTS]) if (on[j] && !met[j]) { met[j] = 1; open.push(j); } } if (many > 2 && sum > best[0]) best = [sum, s]; }
  return best;
}

const found = { spot: [0, 'nowhere'], bone: [0, 'nowhere'] }; let asked = 0;
for (const [pose, angles] of Object.entries(POSES)) {
  const B = by(angles); const rise = risen(angle(B), most); const now = posed(doc.bones, angles); const J = Object.fromEntries(doc.bones.map(([n, , at], i) => [n, new V(...at).applyMatrix4(now[i])]));
  const S = moved(skin, B, 0); const C = moved(cloth, B, rise);
  if (process.env.OUT) { const q = new THREE.Quaternion().setFromAxisAngle(new V(0, 0, 1), (-process.env.OUT * Math.PI) / 180); const o = J['upperarm.R'].clone(); const p = new V(); const arm = ['upperarm.R', 'forearm.R', 'hand.R']; for (let i = 0; i < skin.n; i += 1) if (arm.includes(names[skin.bone[i]])) { p.fromArray(S, i * 3).sub(o).applyQuaternion(q).add(o).toArray(S, i * 3); } for (const n of ['forearm.R', 'hand.R']) J[n].sub(o).applyQuaternion(q).add(o); }
  const between = boxed(C, wool); const across = doc.lining ? boxed(C, limbs) : between; const line = new THREE.Line3(); const a = new V(); const p = new V();
  if (process.env.NOTCH && pose === 'act') {                           // the skin that lies under the last of the right sleeve, 4 cm round its front, goes out through it
    const o = J['upperarm.R']; const dir = J['forearm.R'].clone().sub(o); const size = dir.length(); dir.normalize(); const under = [];
    for (let i = 0; i < skin.n; i += 1) {
      if (names[skin.bone[i]] !== 'upperarm.R' || skin.kind[i] !== 0) continue;
      const q = new V().fromArray(S, i * 3); const up = q.clone().sub(o).dot(dir); const u = q.clone().sub(o).addScaledVector(dir, -up).normalize(); const d = between(q.toArray(), q.clone().addScaledVector(u, 0.1).toArray());
      if (d >= 0 && up > 0.25 * size) under.push({ i, q, u, up, gap: 0.1 - d });
    }
    under.sort((s, t) => (t.u.z > 0.3) - (s.u.z > 0.3) || t.up - s.up); const hem = under[0]?.q.clone(); if (!hem) { console.error(who + ': nothing of the right arm is under a sleeve'); process.exit(2); }
    for (const { i, q, u, gap } of under) if (q.distanceTo(hem) < 0.04) q.addScaledVector(u, gap + process.env.NOTCH / 1000).toArray(S, i * 3);
  }
  const out = new Float64Array(skin.n).fill(-1); const along = new Float64Array(skin.n).fill(-1);
  const N = new Float64Array(skin.n * 3); const e1 = new V(); const e2 = new V(); const q0 = new V();
  for (let t = 0; t < skin.face.length; t += 3) { const ids = [0, 1, 2].map((c) => skin.face[t + c] * 3); q0.fromArray(S, ids[0]); e1.fromArray(S, ids[1]).sub(q0).cross(e2.fromArray(S, ids[2]).sub(q0)); for (const i of ids) { N[i] += e1.x; N[i + 1] += e1.y; N[i + 2] += e1.z; } }
  for (let i = 0; i < skin.n; i += 1) {
    const from = names[skin.bone[i]]; if (!LIMBS[from] || skin.kind[i] !== 0) continue;
    line.set(J[from], J[LIMBS[from]]).closestPointToPoint(p.fromArray(S, i * 3), true, a); along[i] = a.distanceTo(J[from]); asked += 1;
    const d = (/^upperarm/.test(from) ? across : between)(a.toArray(), p.toArray()); if (d < 0) continue;      // an upper arm comes out of a lining, which ends there
    if (e1.fromArray(N, i * 3).normalize().dot(e2.copy(p).sub(a).normalize()) > LEAVES || (/^(upperarm|forearm|thigh|shin)/.test(from) && met_.square > SQUARE)) out[i] = d;
  }
  const through = {};                                                  // how far along each limb's bone a cloth crosses it, by centimetres
  for (const [from, to] of Object.entries(LIMBS)) {
    if (!J[from] || !J[to] || /^(pelvis|spine|chest)$/.test(from)) continue; const size = J[from].distanceTo(J[to]); const many = Math.ceil(size / 0.01); const at = (k) => J[from].clone().lerp(J[to], k / many).toArray();
    for (let k = 0; k < many; k += 1) if (across(at(k), at(k + 1)) >= 0) (through[from] ??= []).push(((k + 0.5) / many) * size);
  }
  const far = []; const beside = [];
  for (let t = 0; t < skin.face.length; t += 3) {
    const ids = [0, 1, 2].map((c) => skin.face[t + c]); far.push(ids.filter((i) => out[i] > SHALLOW).length > 1);
    beside.push(ids.every((i) => skin.kind[i] === 0 && through[names[skin.bone[i]]]?.some((w) => Math.abs(w - along[i]) < ROUND)));
  }
  if (!far.includes(true) && !beside.includes(true)) continue;
  for (const mid of [J.chest.clone().lerp(J.neck, 0.5), J.pelvis.clone(), J['shin.L'].clone().lerp(J['shin.R'], 0.5)]) for (const high of EYES) for (const d of OFF) for (let side = 0; side < SIDES; side += 1) {
    const w = (2 * Math.PI * side) / SIDES; const eye = new V(mid.x + d * Math.sin(w), high, mid.z + d * Math.cos(w));
    const { which, size } = drawn(eye, mid, [[S, skin.face], [C, cloth.face]]);
    for (const [key, these] of [['spot', far], ['bone', beside]]) {
      const on = new Uint8Array(DOTS * DOTS); for (let i = 0; i < on.length; i += 1) on[i] = which[i] >= 0 && which[i] < these.length && these[which[i]] ? 1 : 0;
      const [much, at] = largest(on, size); if (much <= found[key][0]) continue;
      const ids = [0, 1, 2].map((c) => skin.face[which[at] * 3 + c]); const deep = Math.max(...ids.map((i) => out[i]));
      found[key] = [much, pose + ', ' + names[skin.bone[ids[0]]] + (key === 'spot' ? ', ' + Math.round(deep * 1000) + ' mm out' : '') + ', eye at ' + high + ', ' + d + ' m, ' + 45 * side + ' degrees, at ' + [0, 1, 2].map((c) => S[ids[0] * 3 + c].toFixed(2)).join(' ')];
    }
  }
}
if (!asked) { console.error(who + ': no skin to ask about'); process.exit(2); }
let failed = 0;
for (const [name, key, unit] of [['skin far out of its cloth', 'spot', 'mm2'], ['skin where a bone goes through', 'bone', 'mm2']]) { const [much, where] = found[key]; const over = much > LIMIT[key]; failed += over; console.log((over ? 'FAILED ' : 'ok     ') + name.padEnd(32) + much.toFixed(1).padStart(8) + ' ' + unit + '   limit ' + LIMIT[key] + '   ' + where); }
console.log((failed ? 'FAILED ' : 'PASSED ') + 'check-skin ' + who + ': ' + asked + ' spots of skin asked in ' + Object.keys(POSES).length + ' poses');
process.exit(failed ? 1 : 0);
