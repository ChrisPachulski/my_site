// The light version of somebody near, worked out of their own finished file and its pictures, which are not touched: fewer triangles over corners they have already, fewer and thicker hairs, smaller pictures.
// It is written as a near file is (pack.py) and read by the same words (near-shapes.js), so it is drawn by the same light. By it whoever has a near body is drawn from far off: nobody turns into somebody else.
//   node world-models/town/near/light.mjs OUT WHO [WHO ...]      FOLDER=public/world/near  FACES=6000  SHEET=256    writes OUT/WHO.light (near-light.js) and its pieces beside it, OUT/WHO.near and OUT/WHO-cloth.avif ...; WHERE=1 says where the outline is off
// The reducer is meshoptimizer's (Arseny Kapoulkine, MIT; vendor/), which weighs which way a corner looks and its place on the sheet as well as the shape.
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import { createHash } from 'node:crypto';
import * as THREE from 'three';
import { read, rows, shapes } from '../../../src/world/village/near-shapes.js';
import { lightFile } from '../../../src/world/village/near-light.js';
import { MeshoptSimplifier } from './vendor/meshopt_simplifier.js';
import { lightMaker } from './seal.mjs';

const FACES = Number(process.env.FACES ?? 6000);
const SHARE = { cloth: 0.52, skin: 0.28, hair: 0.40 };                 // of those triangles, and half of the hair's and the cords on top of them
const SHEET = Number(process.env.SHEET ?? 256);                        // pixels across the smaller pictures
const SAMPLE = 0.004;                                                  // metres between the spots at which the surface is asked
const STEP = 0.0004;                                                   // what a corner's place is told in, metres
const START = [-1.3, -0.05, -1.3];
const [LEAN, PLACE] = [Number(process.env.LEAN ?? 0.006), Number(process.env.PLACE ?? 0.3)];      // what a whole turn away and a metre on the sheet weigh, against metres of shape

// ---- what they are ----
const at3 = (A, i) => [A[i * 3], A[i * 3 + 1], A[i * 3 + 2]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a) => { const l = Math.hypot(...a) || 1; return a.map((v) => v / l); };

// Triangles as plain lists: P corners, F threes of them, and what each corner has besides, from a BufferGeometry.
function plain(g) {
  const n = g.attributes.position.count;
  return { n, P: Float64Array.from(g.attributes.position.array), N: g.attributes.normal.array, UV: g.attributes.nfAt.array, who: g.attributes.nfWho.array, much: g.attributes.nfMuch?.array, sort: g.attributes.nfSort.array, give: g.attributes.nfGive?.array, F: Uint32Array.from(g.index.array) };
}

// ---- what of it can be seen: from all round and a little from above and below, in the pose they hold and with the arm's cloth gone after it ----
function seen(sets) {
  const keep = sets.map(({ F }) => new Uint8Array(F.length / 3));
  const SIZE = 620;
  const [wide, mid] = [2.1, [0, 0.95, 0]];
  for (const up of [-0.35, 0.05, 0.45, 0.95]) for (let k = 0; k < 16; k += 1) {
    const a = ((k + (up > 0.2 ? 0.5 : 0)) * Math.PI) / 8;
    const ahead = unit([-Math.sin(a), -up, -Math.cos(a)]);
    const right = unit(cross(ahead, [0, 1, 0]));
    const over = cross(right, ahead);
    const deep = new Float32Array(SIZE * SIZE).fill(1e9);
    const whose = new Int32Array(SIZE * SIZE).fill(-1);
    let base = 0;
    for (const { P, F } of sets) {
      const S = new Float32Array(P.length);
      for (let i = 0; i < P.length; i += 3) { const d = [P[i] - mid[0], P[i + 1] - mid[1], P[i + 2] - mid[2]]; S[i] = (dot(d, right) / wide + 0.5) * SIZE; S[i + 1] = (0.5 - dot(d, over) / wide) * SIZE; S[i + 2] = dot(d, ahead); }
      for (let t = 0; t < F.length; t += 3) {
        const [p, q, r] = [F[t] * 3, F[t + 1] * 3, F[t + 2] * 3];
        const area = (S[q] - S[p]) * (S[r + 1] - S[p + 1]) - (S[r] - S[p]) * (S[q + 1] - S[p + 1]);
        if (Math.abs(area) < 1e-9) continue;
        const [x0, x1, y0, y1] = [Math.max(0, Math.floor(Math.min(S[p], S[q], S[r]))), Math.min(SIZE - 1, Math.ceil(Math.max(S[p], S[q], S[r]))), Math.max(0, Math.floor(Math.min(S[p + 1], S[q + 1], S[r + 1]))), Math.min(SIZE - 1, Math.ceil(Math.max(S[p + 1], S[q + 1], S[r + 1])))];
        for (let y = y0; y <= y1; y += 1) for (let x = x0; x <= x1; x += 1) {
          const u = ((S[q] - x) * (S[r + 1] - y) - (S[r] - x) * (S[q + 1] - y)) / area; const v = ((S[r] - x) * (S[p + 1] - y) - (S[p] - x) * (S[r + 1] - y)) / area; const w = 1 - u - v;
          if (u < 0 || v < 0 || w < 0) continue;
          const z = u * S[p + 2] + v * S[q + 2] + w * S[r + 2];
          if (z < deep[y * SIZE + x]) { deep[y * SIZE + x] = z; whose[y * SIZE + x] = base + t / 3; }
        }
      }
      base += F.length / 3;
    }
    for (const t of whose) { if (t < 0) continue; let [s, k_] = [0, t]; while (k_ >= keep[s].length) { k_ -= keep[s].length; s += 1; } keep[s][k_] = 1; }
  }
  return keep;
}


// On squares of more than three millimetres the smallest triangles are met by none: of the ball of an eye and from between the lips so many were taken for hidden that one looked through them, into the veil behind.
// So on a head and on hands whoever lies next to what is seen stays too, RINGS times over, on cloth once, and the balls of the eyes whole.
const RINGS = 2;
function besides(m, keep, whose, rings) {
  const spot = new Map(); const at = Int32Array.from({ length: m.n }, (_, i) => { const k = at3(m.P, i).map((v) => Math.round(v * 20000)).join(); if (!spot.has(k)) spot.set(k, i); return spot.get(k); });
  const much = (i) => [0, 1, 2, 3].reduce((s, k) => s + (whose.includes(m.who[i * 4 + k]) ? m.much[i * 4 + k] : 0), 0) / [0, 1, 2, 3].reduce((s, k) => s + m.much[i * 4 + k], 0);
  const own = keep.map((_, t) => (!whose || much(m.F[t * 3]) > 0.5 ? 1 : 0));
  for (let r = 0; r < rings; r += 1) { const met = new Uint8Array(m.n); keep.forEach((v, t) => { if (v && own[t]) for (let k = 0; k < 3; k += 1) met[at[m.F[t * 3 + k]]] = 1; }); keep.forEach((v, t) => { if (!v && own[t] && [0, 1, 2].some((k) => met[at[m.F[t * 3 + k]]])) keep[t] = 1; }); }
  keep.forEach((v, t) => { if (m.sort[m.F[t * 3] * 2] > 5.5) keep[t] = 1; });
}

function spotsOn(m, keep, of) {
  const out = [];
  for (let t = 0; t < m.F.length; t += 3) {
    if (!keep[t / 3]) continue;
    const three = [m.F[t], m.F[t + 1], m.F[t + 2]]; const [a, b, c] = three.map((i) => at3(m.P, i)); const area = Math.hypot(...cross(sub(b, a), sub(c, a))) / 2;
    const k = Math.max(1, Math.round(Math.sqrt(area) / SAMPLE));
    for (let i = 0; i < k; i += 1) for (let j = 0; j < k - i; j += 1) { const [u, v] = [(i + 1 / 3) / k, (j + 1 / 3) / k]; const w = 1 - u - v; out.push(of(three, [w, u, v], [0, 1, 2].map((e) => a[e] * w + b[e] * u + c[e] * v), area / ((k * (k + 1)) / 2))); }
  }
  return out;
}
function nearest(P, a, b, c) {                                        // the spot of a triangle nearest P: its weights and how far
  const [ab, ac, ap] = [sub(b, a), sub(c, a), sub(P, a)]; const [d1, d2] = [dot(ab, ap), dot(ac, ap)]; let w;
  if (d1 <= 0 && d2 <= 0) w = [1, 0, 0]; else {
    const bp = sub(P, b); const [d3, d4] = [dot(ab, bp), dot(ac, bp)];
    if (d3 >= 0 && d4 <= d3) w = [0, 1, 0]; else {
      const cp = sub(P, c); const [d5, d6] = [dot(ab, cp), dot(ac, cp)]; const vc = d1 * d4 - d3 * d2;
      if (vc <= 0 && d1 >= 0 && d3 <= 0) { const v = d1 / (d1 - d3); w = [1 - v, v, 0]; } else if (d6 >= 0 && d5 <= d6) w = [0, 0, 1]; else {
        const vb = d5 * d2 - d1 * d6;
        if (vb <= 0 && d2 >= 0 && d6 <= 0) { const v = d2 / (d2 - d6); w = [1 - v, 0, v]; } else { const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { const v = (d4 - d3) / (d4 - d3 + (d5 - d6)); w = [0, 1 - v, v]; } else { const k = 1 / (va + vb + vc); w = [1 - (vb + vc) * k, vb * k, vc * k]; } }
      }
    }
  }
  const q = [0, 1, 2].map((e) => a[e] * w[0] + b[e] * w[1] + c[e] * w[2]); return [w, Math.hypot(...sub(P, q))];
}

// What is not see-through as it is drawn from sixteen sides, in squares of two millimetres: triangles whole, hair by how much of the square it covers, looked at over HAZE squares, which is a dot from 14 m.
const [SIZE, WIDE, HAZE] = [1050, 2.1, 7];
function outline(sets, hair, under) {
  const out = [];
  for (let k = 0; k < 16; k += 1) {
    const a = (k * Math.PI) / 8; const right = [Math.cos(a), 0, -Math.sin(a)]; const on = under ? Uint8Array.from(under[k]) : new Uint8Array(SIZE * SIZE); const at = (p) => [(dot(p, right) / WIDE + 0.5) * SIZE, (0.95 - (p[1] - 0.05) / WIDE) * SIZE];
    const fill = (three, spot) => { const [p, q, r] = three; const area = (q[0] - p[0]) * (r[1] - p[1]) - (r[0] - p[0]) * (q[1] - p[1]); if (Math.abs(area) < 1e-9) return; const [y0, y1, x0, x1] = [Math.max(0, Math.floor(Math.min(p[1], q[1], r[1]))), Math.min(SIZE - 1, Math.ceil(Math.max(p[1], q[1], r[1]))), Math.max(0, Math.floor(Math.min(p[0], q[0], r[0]))), Math.min(SIZE - 1, Math.ceil(Math.max(p[0], q[0], r[0])))]; for (let y = y0; y <= y1; y += 1) for (let x = x0; x <= x1; x += 1) { const u = ((q[0] - x) * (r[1] - y) - (r[0] - x) * (q[1] - y)) / area; const v = ((r[0] - x) * (p[1] - y) - (p[0] - x) * (r[1] - y)) / area; if (u >= 0 && v >= 0 && u + v <= 1) spot(y * SIZE + x, u, v); } };
    for (const { P, F } of sets) { const px = P.map(at); for (const t of F) fill(t.map((i) => px[i]), (i) => { on[i] = 1; }); }
    if (hair) hazed(hair, at, fill, on);
    out.push(on);
  }
  return out;
}
function hazed(h, at, fill, on) {
  const [P, A, fat, F] = [h.attributes.position.array, h.attributes.nfAt.array, h.attributes.nfFat.array, h.index.array]; const much = new Float32Array(SIZE * SIZE); const px = Array.from({ length: P.length / 3 }, (_, i) => at(at3(P, i))); const soft = (lo, hi, v) => { const k = Math.min(1, Math.max(0, (v - lo) / (hi - lo))); return k * k * (3 - 2 * k); }; const mm = (WIDE / SIZE) * 1000;
  for (let t = 0; t < F.length; t += 3) {
    const three = [F[t], F[t + 1], F[t + 2]];
    if (fat[three[0]] > 0) {                                             // a single hair: two triangles to a step, each half of it
      const ends = three.reduce((s, i) => { const k = A[i * 2 + 1]; return k < s[0][0] ? [[k, i], s[1]] : k > s[1][0] ? [s[0], [k, i]] : s; }, [[9, 0], [-9, 0]]); const [p, q] = ends.map(([, i]) => px[i]); if (!p || !q) continue; const long = Math.hypot(q[0] - p[0], q[1] - p[1]); const n = Math.max(1, Math.ceil(long)); const add = (0.5 * long * fat[three[0]] * 1000 * (1 - 0.55 * ends[1][0] ** 2)) / mm / n;
      for (let s = 0; s < n; s += 1) { const [x, y] = [0, 1].map((e) => Math.floor(p[e] + ((q[e] - p[e]) * (s + 0.5)) / n)); if (x >= 0 && y >= 0 && x < SIZE && y < SIZE) much[y * SIZE + x] += add; }
    } else fill(three.map((i) => px[i]), (i, u, v) => { const w = [u, v, 1 - u - v]; const [x, y] = [0, 1].map((e) => w.reduce((s, k, j) => s + k * A[three[j] * 2 + e], 0)); much[i] += 0.66 * soft(0.02, 0.35, y) * (1 - soft(0.5, 0.92, y)) * (1 - soft(0.3, 0.5, Math.abs(x - 0.5))); });
  }
  const sum = new Float64Array((SIZE + 1) * (SIZE + 1)); for (let y = 0; y < SIZE; y += 1) { let line = 0; for (let x = 0; x < SIZE; x += 1) { line += on[y * SIZE + x] ? 1 : 1 - Math.exp(-much[y * SIZE + x]); sum[(y + 1) * (SIZE + 1) + x + 1] = sum[y * (SIZE + 1) + x + 1] + line; } }
  const r = HAZE >> 1; const add = []; for (let y = r; y < SIZE - r; y += 1) for (let x = r; x < SIZE - r; x += 1) if (much[y * SIZE + x] && !on[y * SIZE + x]) { const [a, b, c, d] = [(y - r) * (SIZE + 1) + x - r, (y - r) * (SIZE + 1) + x + r + 1, (y + r + 1) * (SIZE + 1) + x - r, (y + r + 1) * (SIZE + 1) + x + r + 1]; if (sum[d] - sum[b] - sum[c] + sum[a] > 0.5 * HAZE * HAZE) add.push(y * SIZE + x); }
  for (const i of add) on[i] = 1;
}
// How far every spot of the one's outline is from the other, both ways, in millimetres; but: the same without what is asked about, whose outline does not count. at: what 99 % of it is better than.
const ROUND = (() => { const R = 20; const ring = []; for (let y = -R; y <= R; y += 1) for (let x = -R; x <= R; x += 1) ring.push([Math.hypot(x, y), x, y]); return ring.sort((p, q) => p[0] - q[0]); })();
function apart(one, two, but) {
  const mm = (WIDE / SIZE) * 1000; const all = []; const bins = {}; const R = 20;
  one.forEach((a, k) => { const b = two[k]; for (const [p, q, not] of [[a, b, but?.[0][k]], [b, a, but?.[1][k]]]) for (let y = R; y < SIZE - R; y += 1) for (let x = R; x < SIZE - R; x += 1) {
    const i = y * SIZE + x; if (!p[i] || not?.[i] || (p[i - 1] && p[i + 1] && p[i - SIZE] && p[i + SIZE])) continue; const hit = q[i] ? [0] : ROUND.find(([, u, v]) => q[i + v * SIZE + u]); const d = (hit ? hit[0] : R) * mm; all.push(d);
    if (process.env.WHERE && d > 5) { const s = (p === a ? 'missing' : 'too much') + ' side ' + k + ' high ' + (Math.round(((0.95 - y / SIZE) * WIDE + 0.05) * 20) / 20).toFixed(2) + ' across ' + (Math.round((x / SIZE - 0.5) * WIDE * 20) / 20).toFixed(2); bins[s] = (bins[s] ?? 0) + 1; }
  } });
  if (process.env.WHERE) console.log(Object.entries(bins).sort((p, q) => q[1] - p[1]).slice(0, 12).map(([q, n]) => '   ' + n + ' ' + q).join('\n'));
  all.sort((p, q) => p - q); const share = (v) => (100 * all.filter((d) => d > v).length) / Math.max(1, all.length); return { at: all[Math.floor(0.99 * (all.length - 1))] ?? 0, most: all.at(-1) ?? 0, over: share(5), ten: share(10), n: all.length };
}


// ---- the file: as pack.py tells it ----
function told(T) {
  const beside = new Map(); const key = (a, b) => a * 65536 + b;
  T.forEach((t, i) => { for (let k = 0; k < 3; k += 1) { const q = key(t[k], t[(k + 1) % 3]); if (!beside.has(q)) beside.set(q, []); beside.get(q).push([i, t[(k + 2) % 3]]); } });
  const [done, met, order, around, steps, older, sides, open, begins] = [new Uint8Array(T.length), new Map(), [], [], [], [], [], [], new Map()];
  const meet = (v, three) => { met.set(v, order.length); order.push(v); around.push(three); };
  const side = (u, v, behind, before, after) => { const k = sides.length; sides.push([u, v, behind, before, after, true]); begins.set(u, k); if (before !== null) sides[before][4] = k; if (after !== null) sides[after][3] = k; open.push(k); return k; };
  let [first, left] = [0, T.length];
  while (left) {
    while (open.length && !sides[open.at(-1)][5]) open.pop();
    if (!open.length) {
      while (done[first]) first += 1;
      done[first] = 1; left -= 1; steps.push(6);
      for (const v of T[first]) { if (met.has(v)) older.push(order.length - met.get(v)); else { older.push(0); meet(v, Array(3).fill(Math.max(0, order.length - 1))); } }
      const [a, b, c] = T[first]; const p = side(a, b, c, null, null); const q = side(b, c, a, p, null); side(c, a, b, q, p); continue;
    }
    const h = open.pop(); const [u, v, behind, before, after] = sides[h]; const far = (beside.get(key(v, u)) ?? []).find(([i]) => !done[i]);
    if (!far) { steps.push(0); continue; }
    const [i, w] = far; done[i] = 1; left -= 1; sides[h][5] = false;
    const lefts = sides[before][5] && sides[before][0] === w && sides[before][1] === u; const rights = sides[after][5] && sides[after][0] === v && sides[after][1] === w;
    if (lefts && rights && before !== after) { steps.push(4); sides[before][5] = sides[after][5] = false; const [p, q] = [sides[before][3], sides[after][4]]; sides[p][4] = q; sides[q][3] = p; }
    else if (lefts) { steps.push(2); sides[before][5] = false; side(w, v, u, sides[before][3], after); }
    else if (rights) { steps.push(3); sides[after][5] = false; side(u, w, v, before, sides[after][4]); }
    else {
      const k = met.has(w) ? begins.get(w) : undefined;
      if (met.has(w)) { steps.push(5); older.push(order.length - met.get(w)); } else { steps.push(1); meet(w, [met.get(u), met.get(v), met.get(behind)]); }
      if (k !== undefined && sides[k][5]) { const last = sides[k][3]; side(u, w, v, before, k); side(w, v, u, last, after); } else side(w, v, u, side(u, w, v, before, after), after);
    }
  }
  return { steps, older, order, around };
}

function teller() {
  const blobs = []; let long = 0;
  const put = (b) => { const at = long; blobs.push(Buffer.from(b)); long += b.length; return at; };
  // each what it differs by from what its neighbours lead one to expect
  const grown = (list, wide, from) => { const top = 1 << (8 * wide); const [n, c] = [list.length, list[0].length]; const out = new Uint8Array(n * c * wide); list.forEach((r, i) => { const [a, b, d] = from[i]; for (let k = 0; k < c; k += 1) { let e = i ? r[k] - (list[a][k] + list[b][k] - list[d][k]) : r[k]; e = ((((e + top / 2) % top) + top) % top) - top / 2; const z = e >= 0 ? 2 * e : -2 * e - 1; out[k * n + i] = z & 255; if (wide === 2) out[(c + k) * n + i] = z >> 8; } }); return out; };
  // or from the one before it
  const after = (list, wide) => { const [n, c] = [list.length, list[0].length]; const out = new Uint8Array(n * c * wide); list.forEach((r, i) => { for (let k = 0; k < c; k += 1) { const d = (r[k] - (i ? list[i - 1][k] : 0)) & (wide === 2 ? 65535 : 255); out[k * n + i] = d & 255; if (wide === 2) out[(c + k) * n + i] = d >> 8; } }); return out; };
  return { put, grown: (...a) => put(grown(...a)), after: (...a) => put(after(...a)), all: () => Buffer.concat(blobs) };
}
const square = (n) => { const s = Math.abs(n[0]) + Math.abs(n[1]) + Math.abs(n[2]) || 1; let [x, y] = [n[0] / s, n[1] / s]; if (n[2] < 0) [x, y] = [(1 - Math.abs(y)) * (x >= 0 ? 1 : -1), (1 - Math.abs(x)) * (y >= 0 ? 1 : -1)]; return [x, y].map((v) => Math.min(255, Math.max(0, Math.round((v * 127) / 4) * 4 + 128))); };
const bytes4 = (A, i) => [...A.subarray(i * 4, i * 4 + 4)];
const placed = (p) => p.map((v, e) => Math.round((v - START[e]) / STEP));

// ---- fewer triangles over the corners there are ----
// What hangs together and is no larger than a leaf, a buckle or a sandal's strap is made fewer by itself, each to within SMALL of its shape: among all the rest the leaves of a wreath were the first to go.
// SMALL is less than a band about the wrist stands off the skin: at four millimetres the forearm came through it in jags. And what is small and lies on the skin is set off it by AWAY, for the skin under it has fewer corners too; all the rest by SMALL, for the two sides of a book are no further apart than each may be off.
// A belt is larger, up to BELT across, and lies on cloth: what of the cloth is nearer to it than BY is made fewer by itself, to FOLDS triangles, or a blouse's folds lay over the belt in points.
// Braces and a man's belt are longer than TINY, and are known by how little cloth is in them: BAND, square metres. Lids as near the ball as LID, the lips and the nose's wings are made fewer to within half of ROUND_.
// What has less cloth than CORD is a cord, a ring, a pin: to within ROUND_, or a cord is a wedge.
const [TINY, SMALL, ROUND_, AWAY] = [0.65, 0.001, 0.0004, 0.0015]; const [BAND, LID, CORD] = [0.10, 0.010, 0.0006]; const [BELT, BY, FOLDS] = [[0.25, 0.50], 0.020, 900];
function smallApart(m, F, flesh) {
  const spot = new Map(); const up = Int32Array.from({ length: m.n }, (_, i) => i); const top = (i) => { while (up[i] !== i) { up[i] = up[up[i]]; i = up[i]; } return i; };
  for (const i of F) { const k = at3(m.P, i).map((v) => Math.round(v * 5000)).join(); if (spot.has(k)) up[top(i)] = top(spot.get(k)); else spot.set(k, i); }
  for (let t = 0; t < F.length; t += 3) { up[top(F[t + 1])] = top(F[t]); up[top(F[t + 2])] = top(F[t]); }
  const box = new Map(); for (const i of F) { const k = top(i); const p = at3(m.P, i); const b = box.get(k); if (!b) box.set(k, [[...p], [...p]]); else for (let e = 0; e < 3; e += 1) { b[0][e] = Math.min(b[0][e], p[e]); b[1][e] = Math.max(b[1][e], p[e]); } }
  const wide = new Map(); for (let t = 0; t < F.length; t += 3) { const [a, b, c] = [0, 1, 2].map((k) => at3(m.P, F[t + k])); const k = top(F[t]); wide.set(k, (wide.get(k) ?? 0) + Math.hypot(...cross(sub(b, a), sub(c, a))) / 2); }
  // a head that a collar cuts off from the rest is no small thing: of skin only the balls of the eyes are
  const tiny = (t) => { const k = top(F[t]); const b = box.get(k); return Math.hypot(...sub(b[1], b[0])) < (flesh ? 0 : TINY) || m.sort[F[t] * 2] > 5.5 || (!flesh && wide.get(k) < BAND); }; const [big, few] = [[], []]; for (let t = 0; t < F.length; t += 3) (tiny(t) ? few : big).push(F[t], F[t + 1], F[t + 2]);
  // but the balls of the eyes to within ROUND_: four millimetres off, a ball lay half under its lids
  const [balls, rest] = [[], []]; for (let t = 0; t < few.length; t += 3) (m.sort[few[t] * 2] > 5.5 ? balls : rest).push(few[t], few[t + 1], few[t + 2]);
  const made = (F_, most) => (F_.length ? [...MeshoptSimplifier.simplify(new Uint32Array(F_), Float32Array.from(m.P), 3, 0, most, ['ErrorAbsolute'])[0]] : []);
  const thin = (A, k) => wide.get(top(A[k - (k % 3)])) < CORD;
  const belt = new Set(rest.filter((i) => { const b = box.get(top(i)); return Math.hypot(...sub(b[1], b[0])) > BELT[0]; }));
  const tied = [...new Set(rest)].map((i) => at3(m.P, i));
  return [new Uint32Array(big), new Uint32Array([...made(rest.filter((_, k) => !thin(rest, k)), SMALL), ...made(rest.filter((_, k) => thin(rest, k)), ROUND_), ...made(balls, ROUND_)]), belt, tied];
}
function fewer(m, keep, faces, stay = null) {
  const [F, small, belt, tied] = smallApart(m, new Uint32Array([...keep].flatMap((v, t) => (v ? [m.F[t * 3], m.F[t * 3 + 1], m.F[t * 3 + 2]] : []))), !!stay); faces = Math.max(faces / 2, faces - small.length / 3);
  if (!stay && belt.size) {
    const cells = new Map(); const cell = (p) => p.map((v) => Math.floor(v / BY)); for (const i of belt) { const k = cell(at3(m.P, i)).join(); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(at3(m.P, i)); }
    stay = new Uint8Array(m.n); for (const i of new Set(F)) { const p = at3(m.P, i); const o = cell(p); for (let x = -1; x < 2 && !stay[i]; x += 1) for (let y = -1; y < 2 && !stay[i]; y += 1) for (let z = -1; z < 2 && !stay[i]; z += 1) if ((cells.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []).some((q) => Math.hypot(...sub(q, p)) < BY)) stay[i] = 4; }
  }
  const more = new Float32Array(m.n * 5); for (let i = 0; i < m.n; i += 1) more.set([m.N[i * 3], m.N[i * 3 + 1], m.N[i * 3 + 2], (m.UV[i * 2] / 65535) * 2.88, (m.UV[i * 2 + 1] / 65535) * 2.78], i * 5);
  // who is of the face stands still while the rest is made fewer, and comes after
  const mine = (A, t) => (stay && stay[A[t]] === stay[A[t + 1]] && stay[A[t]] === stay[A[t + 2]] ? stay[A[t]] : 0); let many = 0; if (stay) for (let t = 0; t < F.length; t += 3) if (stay[F[t]] && stay[F[t + 1]] && stay[F[t + 2]]) many += 1; faces += many;
  const X = Float32Array.from(m.P); const given = process.env.KEEP ? MeshoptSimplifier.simplifyWithAttributes : MeshoptSimplifier.simplifyWithUpdate;
  const [had, error] = given(F, X, 3, more, 5, [LEAN, LEAN, LEAN, PLACE, PLACE], stay, Math.min(F.length, Math.round(faces) * 3), 1, ['ErrorAbsolute', ...(process.env.WHOLE ? [] : ['Prune']), ...(process.env.FLAGS?.split(',') ?? [])]);
  let big = [...(typeof had === 'number' ? F.slice(0, had) : had)];
  if (many) {
    const sets = [[], [], [], [], [], [], []]; for (let t = 0; t < big.length; t += 3) sets[mine(big, t)].push(big[t], big[t + 1], big[t + 2]);
    big = sets.flatMap((q, k) => (k && q.length ? [...MeshoptSimplifier.simplifyWithAttributes(new Uint32Array(q), Float32Array.from(m.P), 3, more, 5, [LEAN, LEAN, LEAN, PLACE, PLACE], null, Math.min(q.length, [0, FACE, HAND, HAND, FOLDS, 0, 0][k] * 3), [1, 1, 1, 1, 1, ROUND_ / 2, SMALL][k], ['ErrorAbsolute', 'LockBorder'])[0]] : q));
  }
  const I = Uint32Array.from([...big, ...small]);
  if (!process.env.KEEP) {                                             // the corners that are left are moved a little, to where the surface they stand for is met best
    m.P = Float64Array.from(X); m.N = Float32Array.from(m.N); m.UV = Uint16Array.from(m.UV);
    for (let i = 0; i < m.n; i += 1) { m.N.set(unit([...more.subarray(i * 5, i * 5 + 3)]), i * 3); m.UV.set([more[i * 5 + 3] / 2.88, more[i * 5 + 4] / 2.78].map((v) => Math.min(65535, Math.max(0, Math.round(v * 65535)))), i * 2); }
  }
  return { I, error, small, tied };
}
function setOff(m, small, skin) {
  const cells = new Map(); const cell = (p) => p.map((v) => Math.floor(v / 0.008)); for (let i = 0; i < skin.n; i += 1) { const k = cell(at3(skin.P, i)).join(); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(i); }
  for (const i of new Set(small)) { const p = at3(m.P, i); const o = cell(p); let [far, near] = [0.008, -1]; for (let x = -1; x < 2; x += 1) for (let y = -1; y < 2; y += 1) for (let z = -1; z < 2; z += 1) for (const s of cells.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []) { const d = Math.hypot(...sub(at3(skin.P, s), p)); if (d < far) [far, near] = [d, s]; } const out = near >= 0 ? at3(skin.N, near).map((v) => v * AWAY) : m.sort[i * 2] > 5.5 ? [0, 0, 0] : unit(at3(m.N, i)).map((v) => v * SMALL); for (let e = 0; e < 3; e += 1) m.P[i * 3 + e] += out[e]; }
}
// How high over a spot, along n, the nearest thing lies, if that is nearer than FAR_, or 0. tris: triangles as nine numbers each; but: told a triangle's number, whether it does not count
function roof(tris, FAR_) {
  const cells = new Map(); const c = (v) => Math.floor(v / FAR_) + 512; const key = (x, y, z) => (x * 1024 + y) * 1024 + z;
  for (let t = 0; t < tris.length; t += 9) { const lo = [0, 0, 0]; const hi = [0, 0, 0]; for (let e = 0; e < 3; e += 1) { lo[e] = c(Math.min(tris[t + e], tris[t + 3 + e], tris[t + 6 + e])); hi[e] = c(Math.max(tris[t + e], tris[t + 3 + e], tris[t + 6 + e])); } for (let x = lo[0]; x <= hi[0]; x += 1) for (let y = lo[1]; y <= hi[1]; y += 1) for (let z = lo[2]; z <= hi[2]; z += 1) { const k = key(x, y, z); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(t); } }
  return (p, n, from = 0, but = null, tell = null) => {
    let near = FAR_; const s = [0, 1, 2].map((e) => p[e] + n[e] * from); const q = [0, 1, 2].map((e) => s[e] + n[e] * FAR_); const [l, h] = [s.map((v, e) => c(Math.min(v, q[e]))), s.map((v, e) => c(Math.max(v, q[e])))];
    for (let x = l[0]; x <= h[0]; x += 1) for (let y = l[1]; y <= h[1]; y += 1) for (let z = l[2]; z <= h[2]; z += 1) for (const t of cells.get(key(x, y, z)) ?? []) {
      const [ux, uy, uz, vx, vy, vz] = [tris[t + 3] - tris[t], tris[t + 4] - tris[t + 1], tris[t + 5] - tris[t + 2], tris[t + 6] - tris[t], tris[t + 7] - tris[t + 1], tris[t + 8] - tris[t + 2]];
      const [rx, ry, rz] = [n[1] * vz - n[2] * vy, n[2] * vx - n[0] * vz, n[0] * vy - n[1] * vx]; const d = ux * rx + uy * ry + uz * rz; if (Math.abs(d) < 1e-12) continue;
      const [sx, sy, sz] = [s[0] - tris[t], s[1] - tris[t + 1], s[2] - tris[t + 2]]; const i = (sx * rx + sy * ry + sz * rz) / d; if (i < 0 || i > 1) continue; const [wx, wy, wz] = [sy * uz - sz * uy, sz * ux - sx * uz, sx * uy - sy * ux]; const j = (n[0] * wx + n[1] * wy + n[2] * wz) / d; if (j < 0 || i + j > 1) continue;
      const far = (vx * wx + vy * wy + vz * wz) / d; if (far > 0 && far < near && !but?.(t / 9)) { near = far; tell?.(t / 9); }
    }
    return near < FAR_ ? near : 0;
  };
}
// Straps, belts, a cloth over another, the two sides of a book: wherever a spot of them was in sight, and something with fewer corners now lies over it, it is brought out by so much and HAIR more.
// Only what lies flat on something is asked, not a strap's edges, and none goes further than MOST. was: the whole body's cloth and skin; now: the lighter skin
// Nearer than OVERHEAD it was covered; what lies deeper than DEEP is not there by having fewer corners.
// A band comes out by no more than PROUD, or a rolled book was twice as thick.
const [OVERHEAD, HAIR, MOST, APART_, DEEP, PROUD] = [0.012, 0.0005, 0.005, 0.005, 0.006, 0.002];
function broughtOut(m, I, was, now, small) {
  const flat = (q, F) => { const out = new Float64Array(F.length * 3); F.forEach((i, k) => { for (let e = 0; e < 3; e += 1) out[k * 3 + e] = q.P[i * 3 + e]; }); return out; }; const both = (a, b) => { const out = new Float64Array(a.length + b.length); out.set(a); out.set(b, a.length); return out; };
  const before = roof(both(flat(was[0], was[0].F), flat(was[1], was[1].F)), OVERHEAD); const at0 = new Map(); for (const i of new Set(I)) at0.set(i, at3(m.P, i));
  const spot = new Map([...at0].map(([i, p]) => [i, p.map((v) => Math.round(v * 20000)).join()])); const clear = new Map(); for (const i of at0.keys()) clear.set(i, !before(at3(was[0].P, i), unit(at3(was[0].N, i)), 0.0003));
  const meets = new Map(); for (let t = 0; t < I.length; t += 1) { const k = spot.get(I[t]); if (!meets.has(k)) meets.set(k, new Set()); meets.get(k).add(Math.floor(t / 3)); }
  const seen_ = new Uint8Array(I.length / 3); const way = []; const band = new Set(small);
  const spots = []; for (let t = 0; t < I.length; t += 3) {
    const three = [I[t], I[t + 1], I[t + 2]]; const [a, b, c] = three.map((i) => at0.get(i)); const n = unit(cross(sub(b, a), sub(c, a))); const all = three.every((i) => clear.get(i) && dot(unit(at3(was[0].N, i)), n) > 0.3); seen_[t / 3] = all ? 1 : 0; way.push(n); const s = Math.min(40, Math.max(1, Math.ceil(Math.max(Math.hypot(...sub(b, a)), Math.hypot(...sub(c, a)), Math.hypot(...sub(c, b))) / APART_)));
    for (let i = 0; i <= s; i += 1) for (let j = 0; i + j <= s; j += 1) { const w = [1 - (i + j) / s, i / s, j / s]; const p = [0, 1, 2].map((e) => a[e] * w[0] + b[e] * w[1] + c[e] * w[2]); if (!before(p, n, all ? 0.0025 : 0.0003) && before(p, n.map((v) => -v), 0.0025)) spots.push([t / 3, three, w, n]); }
  }
  // What nobody sees goes in under what is seen; only where all of it is seen does the covered spot come out. Two layers that were both in sight and look the same way are folds side by side, and leave one another alone.
  const skin = new Map(); for (const i of new Set(now.I)) skin.set(i, { p: at3(now.m.P, i), name: 's' + at3(now.m.P, i).map((v) => Math.round(v * 20000)).join(), clear: !before(at3(now.m.P, i), unit(at3(now.m.N, i)), 0.0003) });
  const all = [...[...at0].map(([i, p]) => ({ m, i, p, name: spot.get(i) })), ...[...skin].map(([i, q]) => ({ m: now.m, i, p: q.p, name: q.name }))];
  let [much, left, first, best, had, moved] = [0, 0, 0, null, new Map(), new Map()]; const still = new Set();      // a corner that lies under more, or over more, than before goes back, and stays
  for (let go = 0; go < 8; go += 1) {
    const after = roof(both(flat(m, I), flat(now.m, now.I)), DEEP); const [at, hits] = [new Map(), new Map()]; left = 0; const asks = (name, d, way_) => { hits.set(name, (hits.get(name) ?? 0) + 1); if ((at.get(name)?.[0] ?? 0) < d) at.set(name, [d, way_]); };
    for (const [t, three, w, n] of spots) {
      const p = [0, 1, 2].map((e) => three.reduce((s, i, k) => s + m.P[i * 3 + e] * w[k], 0)); let over = -1;
      const skips = (o) => o === t || (o < way.length && ((dot(way[o], n) > 0 && (band.has(three[0]) ? band.has(I[o * 3]) : seen_[o])) || three.some((i) => meets.get(spot.get(i)).has(o)))); const d = after(p, n, 0, skips, (o) => { over = o; }); if (!d) continue; left += 1;
      const free = (over < way.length ? [0, 1, 2].map((k) => I[over * 3 + k]).filter((i) => !clear.get(i)).map((i) => spot.get(i)) : [0, 1, 2].map((k) => skin.get(now.I[(over - way.length) * 3 + k])).filter((q) => !q.clear).map((q) => q.name));
      for (const name of free) asks(name, d + HAIR, n.map((v) => -v)); if (!free.length || go > 3) three.forEach((i, k) => { if (w[k] >= 0.1) asks(spot.get(i), d + HAIR, n); });
    }
    if (!go) first = left; if (!best || left < best.left) best = { left, P: Float64Array.from(m.P), S: Float64Array.from(now.m.P) }; if (!left || go === 7) break;
    const back = new Set([...moved.keys()].filter((name) => !still.has(name) && (hits.get(name) ?? 0) > (had.get(name) ?? 0))); const old = moved; moved = new Map(); had = hits; for (const name of back) still.add(name);
    for (const { m: m_, i, p, name } of all) { if (back.has(name)) m_.P.set(old.get(name), i * 3); const up = at.get(name); if (!up || still.has(name)) continue; if (!moved.has(name)) moved.set(name, at3(m_.P, i)); const q = at3(m_.P, i).map((v, e) => v + up[0] * up[1][e] - p[e]); const k = Math.min(1, (m_ === m && band.has(i) ? PROUD : MOST) / (Math.hypot(...q) || 1)); for (let e = 0; e < 3; e += 1) m_.P[i * 3 + e] = p[e] + q[e] * k; }
  }
  m.P = best.P; now.m.P = best.S; for (const { m: m_, i, p } of all) much = Math.max(much, Math.hypot(...sub(at3(m_.P, i), p)));
  // and what still lies over something, though no corner of it was ever in sight, is left out
  const gone = new Set(); const last = roof(both(flat(m, I), flat(now.m, now.I)), DEEP); left = 0;
  for (const [t, three, w, n] of spots) {
    const p = [0, 1, 2].map((e) => three.reduce((s, i, k) => s + m.P[i * 3 + e] * w[k], 0));
    for (let more = 0; more < 4; more += 1) { let over = -1; const d = last(p, n, 0, (o) => o === t || gone.has(o) || (o < way.length && ((dot(way[o], n) > 0 && (band.has(three[0]) ? band.has(I[o * 3]) : seen_[o])) || three.some((i) => meets.get(spot.get(i)).has(o)))), (o) => { over = o; }); if (!d) break; if (over < way.length ? [0, 1, 2].some((k) => clear.get(I[over * 3 + k])) : [0, 1, 2].some((k) => skin.get(now.I[(over - way.length) * 3 + k]).clear)) { left += 1; break; } gone.add(over); }
  }
  const kept = (F, from) => Uint32Array.from([...F].filter((_, i) => !gone.has(from + Math.floor(i / 3)))); return { much, left, first, of: spots.length, gone: gone.size, cloth: kept(I, 0), skin: kept(now.I, way.length) };
}
function meshed(to, name, m, I) {
  const T = []; for (let t = 0; t < I.length; t += 3) T.push([I[t], I[t + 1], I[t + 2]]);
  const { steps, older, order, around } = told(T); const same = around.map(([a]) => [a, a, a]); const of = (f) => order.map(f);
  const q = { name, corners: order.length, faces: T.length, steps: steps.length, olds: older.length, walk: to.put(steps), older: to.put([...older.map((v) => v & 255), ...older.map((v) => v >> 8)]) };
  q.place = to.grown(of((i) => placed(at3(m.P, i))), 2, around);
  q.spot = to.grown(of((i) => [0, 1].map((e) => Math.round((m.UV[i * 2 + e] * 8191) / 65535))), 2, around);
  q.lean = to.grown(of((i) => square(at3(m.N, i))), 1, same);
  q.who = to.grown(of((i) => bytes4(m.who, i)), 1, same); q.much = to.grown(of((i) => bytes4(m.much, i)), 1, same);
  q.sort = to.grown(of((i) => [Math.round(m.sort[i * 2]), Math.round(m.sort[i * 2 + 1] * 31)]), 1, same);
  if (m.give) { const some = order.flatMap((i, k) => (Math.hypot(...at3(m.give, i)) > 0.001 ? [[k, at3(m.give, i)]] : [])); if (some.length) { q.gives = some.length; q.which = to.after(some.map(([k]) => [k]), 2); q.give = to.after(some.map(([, g]) => g.map((v) => Math.round(v / 0.0005) + 32768)), 2); } }
  return q;
}

// ---- cords: a hem's trim lies on its cloth and is no outline, and goes; a fringe is left, each of it three-sided and in three or four points, and a fifth thicker, for three sides are so much less broad than a round ----
function cords({ doc, data }, to, lying) {
  const L = doc.lines; if (!L) return null;
  const row = (at, n, wide) => rows(data, at, L.points, n, wide); const [P, fat, who, much, sort, give] = [row(L.place, 3, 2), row(L.fat, 1, 1), row(L.who, 4, 1), row(L.much, 4, 1), row(L.sort, 2, 1), row(L.give, 3, 2)];
  const [each, points] = [[], []]; let at = 0;
  for (const [n, , kind, u0, u1] of L.each) {
    const at_ = (i) => [0, 1, 2].map((e) => P[i * 3 + e] * doc.step + doc.start[e]); const mine = Array.from({ length: n }, (_, i) => at + i); at += n;
    if (mine.filter((i) => lying(at_(i))).length > 0.999 * n) continue;
    const long = mine.slice(1).reduce((s, i) => s + Math.hypot(...sub(at_(i), at_(i - 1))), 0); 
    const many = Math.min(n, long < 0.06 ? 3 : Math.max(4, Math.round(long / 0.04))); const pick = Array.from({ length: many }, (_, k) => mine[Math.round((k * (n - 1)) / (many - 1))]);
    each.push([many, 3, kind, u0, u1]); for (const i of pick) points.push(i);
  }
  if (!each.length) return null;
  const of = (f) => points.map(f); const row3 = (A, n) => of((i) => [...A.subarray(i * n, i * n + n)]);
  return { points: points.length, across: L.across, each, place: to.after(of((i) => placed([0, 1, 2].map((e) => P[i * 3 + e] * doc.step + doc.start[e]))), 2), fat: to.after(of((i) => [Math.min(255, Math.round(fat[i] * 1.21))]), 1), who: to.after(row3(who, 4), 1), much: to.after(row3(much, 4), 1), sort: to.after(row3(sort, 2), 1), give: to.after(row3(give, 3), 2), drawn: each.reduce((s, [n]) => s + (n - 1) * 6, 0) };
}

// ---- the hair: of every so many guides one is left with one flat lock, which lets through as much as what it stands for ----
// A single hair made as thick as thirty is a white straw: a flat lock is drawn as many hairs side by side with gaps between them. LETS: how much of its breadth it covers, over its whole length, as near.js draws it
// (HAIR: its fading ends and edges and the gaps). FAR: as many of the single hairs as the page draws from 14 m, one.js hairShare(), each thicker by its power.
// REACH: a flat lock has faded to half at seven tenths of its guide, where the single hairs go on to the end and past it.
const [LETS, FAR, REACH] = [Number(process.env.LETS ?? 0.21), 0.55, Number(process.env.REACH ?? 1.33)];
const ALONE = [0.012, 5, 22];      // metres about its end, so many others there, and its breadth then, tenths of a millimetre
function thinned({ doc, data }, to, faces, OLD, clings, bare) {
  const n = doc.hair.locks; const kinds = doc.hair.grown ?? OLD; const ends = rows(data, doc.hair.ends, n, 9, 2); const [side, up, sort, who] = [rows(data, doc.hair.side, n, 2, 1), rows(data, doc.hair.up, n, 2, 1), rows(data, doc.hair.sort, n, 2, 1), rows(data, doc.hair.who, n, 1, 1)];
  const kind = (i) => sort[i * 2 + 1] & 7; const deep = (i) => (sort[i * 2 + 1] >> 3) & 3; const thick = (i) => sort[i * 2] > (kind(i) === 2 ? (deep(i) ? 60 : 85) : 55);
  let shorn_ = 0; const sorts = new Map(); for (let i = 0; i < n; i += 1) { if (kind(i) === 4 || kind(i) === 5 || clings([0, 1, 2].map((c) => [0, 1, 2].map((e) => ends[i * 9 + c * 3 + e] * doc.step + doc.start[e])))) { shorn_ += kind(i) < 4 ? 1 : 0; continue; } const q = kind(i) * 8 + deep(i); if (!sorts.has(q)) sorts.set(q, []); sorts.get(q).push(i); }      // no lashes, and none on the arms
  if (!sorts.size) for (let i = 0; i < n && shorn_ > 0; i += Math.ceil(n / 12)) { if (kind(i) === 4 || kind(i) === 5) continue; const q = kind(i) * 8 + deep(i); if (!sorts.has(q)) sorts.set(q, []); sorts.get(q).push(i); }      // the file has to have some
  const all = Array.from({ length: n }, (_, i) => i).reduce((s, i) => s + (thick(i) ? kinds[kind(i)].flat * 16 : 0) + kinds[kind(i)].hairs * kinds[kind(i)].steps * 2, 0);
  const some = [...sorts.values()].reduce((s, q) => s + q.length, 0); const by = Math.max(1, (some * 4) / faces);
  const key = (i) => { const p = [0, 1, 2].map((e) => Math.floor(ends[i * 9 + e] / 90)); let k = 0; for (let b = 9; b >= 0; b -= 1) for (let e = 0; e < 3; e += 1) k = k * 2 + ((p[e] >> b) & 1); return k; };      // near one another in space, near in the list
  // where a lock ends over the skin it is nobody's outline, and longer it lay over the brows
  const short = new Map(); const ends_ = (i) => { if (!short.has(i)) short.set(i, bare([0, 1, 2].map((e) => (ends[i * 9 + e] + (ends[i * 9 + 6 + e] - ends[i * 9 + e]) * REACH) * doc.step + doc.start[e]))); return short.get(i); };
  const reach = (i) => ((deep(i) && sort[i * 2 + 1] < 32) || ends_(i) ? 1 : REACH);
  const point = (i) => [3, 4, 5].map((e) => (ends[i * 9 + e] * 2 + ends[i * 9 + 3 + e]) / 3); const heart = [0, 1, 2].map((e) => Array.from({ length: n }, (_, i) => ends[i * 9 + e]).filter((_, i) => kind(i) === 2 || kind(i) === 0).reduce((s, v, _, q) => s + v / q.length, 0));
  const outer = (q) => q.reduce((a, b) => (Math.hypot(...sub(point(b), heart)) > Math.hypot(...sub(point(a), heart)) ? b : a));      // the outermost: it is the outline that is missed
  // a lock whose end stands alone is a wisp, and as broad as the rest it was a feather
  const air = new Map(); const ak = (p) => p.map((v) => Math.floor(v / ALONE[0])); const spotsOf = (i) => [0.5, 0.75, 1].map((t) => [0, 1, 2].map((e) => (ends[i * 9 + (t < 1 ? 3 : 6) + e] * (t === 0.75 ? 0.5 : 1) + (t === 0.75 ? 0.5 * ends[i * 9 + 6 + e] : 0)) * doc.step + doc.start[e])); for (let i = 0; i < n; i += 1) if (kind(i) < 4) for (const p of spotsOf(i)) { const k = ak(p).join(); if (!air.has(k)) air.set(k, []); air.get(k).push([i, p]); }
  const alone = (i) => { const p = spotsOf(i)[2]; const o = ak(p); const who_ = new Set(); for (let x = -1; x < 2; x += 1) for (let y = -1; y < 2; y += 1) for (let z = -1; z < 2; z += 1) for (const [j, q] of air.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []) if (j !== i && Math.hypot(...sub(p, q)) < ALONE[0]) who_.add(j); return who_.size < ALONE[1]; }; let wisps = 0;
  const left = []; const table = kinds.map((s) => ({ ...s, flat: 1, hairs: 0, grid: [3, 2] }));
  for (const list of sorts.values()) {
    const k = kind(list[0]); const sorted = [...list].sort((a, b) => key(a) - key(b)); const s = kinds[k]; const go = Math.min(by, Math.max(1, list.length / 6));
    for (let q = 0; q < sorted.length; q += go) {
      const these = sorted.slice(Math.floor(q), Math.floor(q + go) || 1); if (!these.length) continue; const mid = outer(these);
      const broad = these.reduce((m, i) => m + (thick(i) ? s.flat * sort[i * 2] : 0) + (s.hairs * s.fat * 10 * FAR) / (1.15 * LETS * reach(mid)), 0);      // in tenths of a millimetre
      const thin = alone(mid) && !thick(mid); wisps += thin ? 1 : 0; left.push([mid, thin ? ALONE[2] : Math.min(255, Math.max(90, Math.round(broad)))]);
    }
    if (!deep(list[0])) { const [lo, hi] = s.tone; table[k].hue = Number(Math.min(1.9, Math.max(0.02, ((lo + hi) / 2) * (1 - (s.odd ?? 0)) + 0.3 * (s.odd ?? 0))).toFixed(3)); }
  }
  const of = (A, w, f = (v) => v) => left.map(([i]) => [...A.subarray(i * w, i * w + w)].map(f));
  const told_ = left.map(([i]) => [0, 1, 2].flatMap((c) => placed([0, 1, 2].map((e) => (ends[i * 9 + e] + (ends[i * 9 + c * 3 + e] - ends[i * 9 + e]) * reach(i)) * doc.step + doc.start[e]))));
  const round8 = (v) => Math.min(255, Math.round(v / 8) * 8);
  const hair = { locks: left.length, who: to.after(of(who, 1), 1), ends: to.after(told_, 2), side: to.after(of(side, 2, round8), 1), up: to.after(of(up, 2, round8), 1), sort: to.after(left.map(([i, w]) => [w, sort[i * 2 + 1]]), 1), grown: table, ...(doc.hair.dye && { dye: doc.hair.dye }) };
  return { hair, drawn: left.length * 4, all, by, shorn: shorn_, wisps };
}
const OLD = [{ flat: 1, hairs: 9, steps: 3, wide: 1.7, long: [0.55, 1.35], fat: 0.12, wave: 0.075, tone: [0.70, 1.0], odd: 0.07 }, { flat: 1, hairs: 11, steps: 3, wide: 1.6, long: [0.60, 1.30], fat: 0.115, wave: 0.060, tone: [0.66, 1.0], odd: 0.07 }, { flat: 1, hairs: 10, steps: 3, wide: 1.7, long: [0.60, 1.40], fat: 0.08, wave: 0.060, tone: [0.72, 1.0], odd: 0.05 }, { flat: 0, hairs: 4, steps: 4, wide: 1.6, long: [0.45, 1.25], fat: 0.10, wave: 0.080, tone: [0.55, 1.0], odd: 0.22 }, { flat: 0, hairs: 2, steps: 3, wide: 1.0, long: [0.70, 1.10], fat: 0.07, wave: 0.0, tone: [0.03, 0.22], odd: 0 }, { flat: 0, hairs: 3, steps: 2, wide: 1.6, long: [0.55, 1.15], fat: 0.055, wave: 0.050, tone: [0.18, 0.62], odd: 0.2 }];      // near-shapes.js GROWN, for the old man's file brings none

// ---- what the corners no longer say about which way the surface looks is told by the second picture ----
// The whole body's folds are in its corners more than in its picture. With fewer corners they were lost: a mantle's sunny side was even, and paler. So each spot of the picture is asked which way the whole body looks there,
// picture and all, and is given the lean that brings the light body's own corners to that, by the same words as near.js LEAN has it.
const BAKE = 1024;
function frames({ P, UV, F }, t) {                                     // along and down the sheet on the surface
  const [a, b, c] = [F[t], F[t + 1], F[t + 2]]; const [e, f] = [sub(at3(P, b), at3(P, a)), sub(at3(P, c), at3(P, a))]; const s = [b, c].map((i) => [0, 1].map((k) => (UV[i * 2 + k] - UV[a * 2 + k]) / 65535)); const n = cross(e, f); const l = dot(n, n); if (l < 1e-18) return null;
  const [p, q] = [cross(f, n), cross(n, e)]; const t_ = [0, 1].map((k) => p.map((v, i) => (v * s[0][k] + q[i] * s[1][k]) / l)); return Math.max(dot(t_[0], t_[0]), dot(t_[1], t_[1])) > 0 ? t_ : null;
}
const onTo = (v, n) => { const k = dot(v, n); return v.map((x, i) => x - n[i] * k); };
function square3([u, v], n) { const [t, d] = [onTo(u, n), onTo(v, n)]; const k = 1 / Math.sqrt(Math.max(dot(t, t), dot(d, d)) || 1); return [t.map((x) => x * k), d.map((x) => x * k)]; }
function drawn(m, wide, high, spot) {
  for (let t = 0; t < m.F.length; t += 3) {
    const way = frames(m, t); if (!way) continue; const three = [m.F[t], m.F[t + 1], m.F[t + 2]]; const q = three.map((i) => [(m.UV[i * 2] / 65535) * wide - 0.5, (m.UV[i * 2 + 1] / 65535) * high - 0.5]);
    const area = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1]); if (Math.abs(area) < 1e-9) continue; const [xs, ys] = [q.map((p) => p[0]), q.map((p) => p[1])];
    for (let y = Math.max(0, Math.ceil(Math.min(...ys))); y <= Math.min(high - 1, Math.max(...ys)); y += 1) for (let x = Math.max(0, Math.ceil(Math.min(...xs))); x <= Math.min(wide - 1, Math.max(...xs)); x += 1) {
      const u = ((q[1][0] - x) * (q[2][1] - y) - (q[2][0] - x) * (q[1][1] - y)) / area; const v = ((q[2][0] - x) * (q[0][1] - y) - (q[0][0] - x) * (q[2][1] - y)) / area; const w = [u, v, 1 - u - v]; if (w.some((k) => k < -1e-6)) continue;
      const of = (A) => [0, 1, 2].map((e) => w.reduce((s, k, i) => s + k * A[three[i] * 3 + e], 0)); spot(y * wide + x, of(m.P), unit(of(m.N)), way);
    }
  }
}
function leans(near, small, sheet, wide, high) {                       // sheet: the whole body's second picture, three bytes a spot
  const n = wide * high; const [place, look, way, far] = [new Float32Array(n * 3), new Float32Array(n * 3), new Array(n), new Float32Array(n).fill(0.03)]; const lean = new Float32Array(n * 2); const known = new Uint8Array(n);
  drawn(small, wide, high, (i, P, N, W) => { place.set(P, i * 3); look.set(N, i * 3); way[i] = W; });
  drawn(near, wide, high, (i, P, N, W) => {
    if (!way[i]) return; const d = Math.hypot(...sub(P, at3(place, i))); if (d >= far[i]) return; far[i] = d;      // two things on one spot of the sheet: the one that is meant is the nearer
    const g = [0, 1].map((k) => Math.min(0.9, Math.max(-0.9, (sheet[i * 3 + k] / 255) * 2 - 1))); const [t, e] = square3(W, N); const whole = unit(N.map((v, k) => t[k] * g[0] + e[k] * g[1] + v * Math.sqrt(Math.max(0.05, 1 - g[0] * g[0] - g[1] * g[1]))));
    const mine = at3(look, i); const up = Math.max(0.2, dot(whole, mine)); const [a, b] = square3(way[i], mine); const [aa, ab, bb, wa, wb] = [dot(a, a), dot(a, b), dot(b, b), dot(whole, a) / up, dot(whole, b) / up]; const det = aa * bb - ab * ab; if (det < 0.02) return;
    const s = [(wa * bb - wb * ab) / det, (wb * aa - wa * ab) / det]; const k = 1 / Math.sqrt(1 + s[0] * s[0] + s[1] * s[1]); lean[i * 2] = s[0] * k; lean[i * 2 + 1] = s[1] * k; known[i] = 1;
  });
  return { lean, known };
}
// ---- short hair is painted on the skin ----
// What lies as close to the skin as a brow, a stubble or a cropped nape was a few dark leaves on a bare cheek, seen from two metres. It is laid on the skin's first picture, as thick as the whole body's hairs lie there and in their own dye; longer hair
// has its own colour under it in the same way, and no skin between its locks. CLING: metres from the skin within which a lock is no outline, and is left out.
const [CLING, OVER] = [0.0075, 0.014];
const DYES = [[0.050, 0.034, 0.024], [0.36, 0.30, 0.235], [1.0, 0.93, 0.80]];      // near-shapes.js, for who brings none
const grey = (v) => { const k = v / 255; return k <= 0.04045 ? k / 12.92 : ((k + 0.055) / 1.055) ** 2.4; };
const told8 = (v) => Math.round(255 * Math.min(1, Math.max(0, v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055)));
function scalp(skin, hair, high) {
  const P = hair.attributes.position.array; const [lo, hi] = [[9, 9, 9], [-9, -9, -9]]; for (let i = 0; i < P.length; i += 1) { const e = i % 3; lo[e] = Math.min(lo[e], P[i] - OVER); hi[e] = Math.max(hi[e], P[i] + OVER); }
  const cells = new Map(); const cell = (p) => p.map((v) => Math.floor(v / OVER)); const spots = []; const lid = []; for (let t = 0; t < skin.F.length; t += 3) if (!(skin.sort[skin.F[t] * 2] > 5.5)) lid.push(skin.F[t], skin.F[t + 1], skin.F[t + 2]);      // not the balls of the eyes, which are of the same sheet
  drawn({ ...skin, F: lid }, BAKE, high, (i, p, n, way) => { if (p.some((v, e) => v < lo[e] || v > hi[e])) return; const k = cell(p).join(); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(spots.length); spots.push([i, p, n, Math.hypot(...cross(...way)) / (BAKE * high)]); });
  const under = (p) => { const o = cell(p); let best = null; let far = OVER; for (let x = -1; x < 2; x += 1) for (let y = -1; y < 2; y += 1) for (let z = -1; z < 2; z += 1) for (const s of cells.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []) { const d = Math.hypot(...sub(spots[s][1], p)); if (d < far) [far, best] = [d, spots[s]]; } return best && { spot: best[0], area: best[3], far }; };
  return { under, spots };
}
function shorn(from, to, hair, high, { under, spots }, dyes) {
  const sheet = execFileSync('magick', [from, '-filter', 'box', '-resize', BAKE + 'x' + high + '!', '-depth', '8', 'rgb:-'], { maxBuffer: 1 << 28 }); const much = new Float32Array(BAKE * high); const hue = new Float32Array(BAKE * high * 3);
  const [P, A, S, fat, F] = [...['position', 'nfAt', 'nfSort', 'nfFat'].map((k) => hair.attributes[k].array), hair.index.array];
  for (let t = 0; t < F.length; t += 3) {
    const three = [F[t], F[t + 1], F[t + 2]]; const one = fat[three[0]] > 0; if (one && S[three[0] * 2] > 5.5) continue;      // no lashes, and none on the arms
    const [p, q, r] = three.map((i) => at3(P, i)); const mid = [0, 1, 2].map((e) => (p[e] + q[e] + r[e]) / 3); const hit = under(mid); if (!hit) continue;
    const size = one ? 0.5 * fat[three[0]] * Math.max(Math.hypot(...sub(q, p)), Math.hypot(...sub(r, q)), Math.hypot(...sub(p, r))) : 0.5 * Math.hypot(...cross(sub(q, p), sub(r, p))) * LETS; const [a, lane] = [A[three[0] * 2 + 1], S[three[0] * 2 + 1]];
    const level = Math.floor(lane * 0.5); const tone = one ? lane - 2 * level : 0.6; const open_ = level > 0.5 ? 0.5 : 0.13 + 0.87 * Math.min(1, a / 0.75); const k = (size * (1 - Math.max(0, (hit.far - CLING) / (OVER - CLING)))) / hit.area;
    much[hit.spot] += k; for (let e = 0; e < 3; e += 1) hue[hit.spot * 3 + e] += k * (0.58 + 0.42 * open_) * (tone < 0.5 ? dyes[0][e] + (dyes[1][e] - dyes[0][e]) * tone * 2 : dyes[1][e] + (dyes[2][e] - dyes[1][e]) * (tone * 2 - 1));
  }
  // each spot with those about it, for hairs are fewer than spots; on the sheet what is beside it may be another part of them altogether: only what is near on their skin too
  const out = Buffer.from(sheet); const matt = new Float32Array(BAKE * high); const R = 5; const where = new Map(spots.map((s) => [s[0], s[1]]));
  for (const [i, p] of where) {
    const sum = [0, 0, 0, 0]; let all = 0;
    for (let y = -R; y <= R; y += 1) for (let x = -R; x <= R; x += 1) { const o = i + y * BAKE + x; const q = where.get(o); if (!q || Math.hypot(...sub(p, q)) > OVER) continue; const w = Math.exp(-(x * x + y * y) / 8); all += w; sum[3] += w * much[o]; for (let e = 0; e < 3; e += 1) sum[e] += w * hue[o * 3 + e]; }
    const m = sum[3] / all; if (m < 0.01) continue; const k = 0.92 * (1 - Math.exp(-m)); matt[i] = k; for (let e = 0; e < 3; e += 1) out[i * 3 + e] = told8(grey(sheet[i * 3 + e]) * (1 - k) + (sum[e] / sum[3]) * k);
  }
  execFileSync('magick', ['-size', BAKE + 'x' + high, '-depth', '8', 'rgb:-', to], { input: out }); return matt;
}
// matt: where hair is painted, and how much: it does not shine as the skin does, in the blue of the picture, or a veiled woman's hair was pale blue under the sky
function relief(from, to, near, small, matt = null) {                               // both pictures as files
  const ask = execFileSync('magick', [from, '-format', '%w %h', 'info:']).toString().split(' ').map(Number); const [wide, high] = [BAKE, Math.round((ask[1] * BAKE) / ask[0])]; const [w, h] = [SHEET, Math.round((high * SHEET) / BAKE)];
  const sheet = execFileSync('magick', [from, '-filter', 'box', '-resize', wide + 'x' + high + '!', '-depth', '8', 'rgb:-'], { maxBuffer: 1 << 28 }); const { lean, known } = leans(near, small, sheet, wide, high); const out = Buffer.alloc(w * h * 3); let told_ = 0;
  for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) {
    const sum = [0, 0, 0, 0, 0, 0]; let all = 0; const [x0, x1, y0, y1] = [Math.floor((x * wide) / w), Math.ceil(((x + 1) * wide) / w), Math.floor((y * high) / h), Math.min(high, Math.ceil(((y + 1) * high) / h))];
    for (let j = y0; j < y1; j += 1) for (let i = x0; i < x1; i += 1) { const k = j * wide + i; all += 1; for (let e = 0; e < 3; e += 1) sum[e] += sheet[k * 3 + e] * (e === 2 && matt ? 1 - 0.95 * matt[k] : 1); if (known[k]) { sum[3] += 1; sum[4] += lean[k * 2]; sum[5] += lean[k * 2 + 1]; } }
    const o = (y * w + x) * 3; for (let e = 0; e < 2; e += 1) out[o + e] = sum[3] ? Math.min(255, Math.max(0, Math.round((sum[4 + e] / sum[3] + 1) * 127.5))) : Math.round(sum[e] / all); out[o + 2] = Math.round(sum[2] / all); if (sum[3]) told_ += 1;
  }
  execFileSync('magick', ['-size', w + 'x' + h, '-depth', '8', 'rgb:-', to], { input: out }); return told_ / (w * h);
}

// ---- the face ----
// The head is made fewer by itself, to FACE triangles, and each hand to HAND (a staff came through the fingers), and every corner that is left is one that was there: made fewer with all the rest and moved to where the surface is met best, a corner of the mouth took the
// dark from between the lips and a lid the black of its own inside (check-close.mjs). Their edge stays, and so the two fit. As wide and high as their eyes are apart, times these:
const [FACE, HAND] = [1500, 450]; const STRAP = 0.012; const LIPS = [0.62, -0.42, -1.60, -0.45];      // the nose's wings and the lips: between the eyes' middles and down, aside, over, under and ahead, in distances between the eyes
 const [BESIDE, OVER_, UNDER_, BEHIND] = [1.7, 2.6, 1.75, 3.4];
function faced(m, hands, straps) {
  const own = new Uint8Array(m.n); const ball = []; const tied = new Map(); const tie = (p) => p.map((v) => Math.floor(v / STRAP)); for (const p of straps) { const k = tie(p).join(); if (!tied.has(k)) tied.set(k, []); tied.get(k).push(p); }      // and the skin beside a strap to within SMALL, or the leg stood out through it
  const strapped = (p) => { const o = tie(p); for (let k = 0; k < 27; k += 1) if ((tied.get([o[0] + (k % 3) - 1, o[1] + (Math.floor(k / 3) % 3) - 1, o[2] + Math.floor(k / 9) - 1].join()) ?? []).some((q) => Math.hypot(...sub(q, p)) < STRAP)) return true; return false; }; for (let i = 0; i < m.n; i += 1) if (m.sort[i * 2] > 5.5) ball.push(i);
  for (let i = 0; i < m.n; i += 1) hands.forEach((h, s) => { const [all, hers] = [0, 1, 2, 3].reduce(([a, b], k) => [a + m.much[i * 4 + k], b + (m.who[i * 4 + k] === h ? m.much[i * 4 + k] : 0)], [0, 0]); if (hers > 0.5 * all) own[i] = 2 + s; });
  for (let i = 0; i < m.n; i += 1) if (!own[i] && strapped(at3(m.P, i))) own[i] = 6;
  if (!ball.length) return own;
  const cells = new Map(); const cell = (p) => p.map((v) => Math.floor(v / LID)); for (const i of ball) { const k = cell(at3(m.P, i)).join(); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(at3(m.P, i)); }
  const mean = (list, A) => [0, 1, 2].map((e) => list.reduce((s, i) => s + A[i * 3 + e], 0) / list.length); let sides = [1, -1].map((s) => { const x = mean(ball, m.P)[0]; return ball.filter((i) => (m.P[i * 3] - x) * s > 0); });
  for (let k = 0; k < 4; k += 1) { const mids = sides.map((l) => mean(l, m.P)); sides = [0, 1].map((s) => ball.filter((i) => (Math.hypot(...sub(at3(m.P, i), mids[0])) < Math.hypot(...sub(at3(m.P, i), mids[1]))) === (s === 0))); }      // a head may be turned a good way
  const [a, b] = sides.map((l) => mean(l, m.P)); const d = Math.hypot(...sub(a, b)); const aside = unit(sub(a, b)); const mid = [0, 1, 2].map((e) => (a[e] + b[e]) / 2);
  let up = sub([0, 1, 0], aside.map((v) => v * aside[1])); const ahead = unit(cross(aside, unit(up))); up = m.up ? unit(sub(m.up, aside.map((v) => v * dot(m.up, aside)))) : cross(ahead, aside); const front = unit(cross(aside, up));
  for (let i = 0; i < m.n; i += 1) { const q = sub(at3(m.P, i), mid); const [x, y, z] = [dot(q, aside) / d, dot(q, up) / d, dot(q, front) / d]; if (Math.abs(x) < BESIDE && y < OVER_ && y > -UNDER_ && z > -BEHIND && !own[i]) own[i] = Math.abs(x) < LIPS[0] && y < LIPS[1] && y > LIPS[2] && z > LIPS[3] ? 5 : 1; }
  for (let i = 0; i < m.n; i += 1) if (own[i] === 1) { const p = at3(m.P, i); const o = cell(p); for (let k = 0; k < 27 && own[i] === 1; k += 1) if ((cells.get([o[0] + (k % 3) - 1, o[1] + (Math.floor(k / 3) % 3) - 1, o[2] + Math.floor(k / 9) - 1].join()) ?? []).some((q) => Math.hypot(...sub(q, p)) < LID)) own[i] = 5; }
  return own;
}

// which way is up in the head of who was made in a pose: a turn is x, then y, then z, by degrees
function upOf({ bones, pose }) {
  let [v, i] = [[0, 1, 0], bones.findIndex(([b]) => b === 'head')];
  while (i >= 0) { const [x, y, z] = (pose[bones[i][0]] ?? [0, 0, 0]).map((w) => (w * Math.PI) / 180); v = [v[0], v[1] * Math.cos(x) - v[2] * Math.sin(x), v[1] * Math.sin(x) + v[2] * Math.cos(x)]; v = [v[0] * Math.cos(y) + v[2] * Math.sin(y), v[1], v[2] * Math.cos(y) - v[0] * Math.sin(y)]; v = [v[0] * Math.cos(z) - v[1] * Math.sin(z), v[0] * Math.sin(z) + v[1] * Math.cos(z), v[2]]; i = bones[i][1]; }
  return v;
}

// ---- one person ----
async function light(who, folder, out, more, locks) {
  const bytes = readFileSync(folder + '/' + who + '.near'); const what = await read(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length)); const { doc } = what;
  const bare = { doc: { ...doc, lines: undefined }, data: what.data }; const made = shapes(THREE, bare, true); const whole = shapes(THREE, what);
  const parts = { cloth: plain(made.cloth), skin: plain(made.skin) }; const first = { cloth: { ...parts.cloth }, skin: plain(whole.skin) }; const keep = seen([parts.cloth, parts.skin]); const [skull, ...hands] = ['head', 'hand.L', 'hand.R'].map((n) => doc.bones.findIndex(([b]) => b === n)); besides(parts.cloth, keep[0], null, 1); besides(parts.skin, keep[1], [skull, ...hands], RINGS); const to = teller();
  const near = new Map(); const nk = (p) => p.map((v) => Math.floor(v / 0.006)).join(); for (const p of spotsOn(parts.cloth, keep[0], (three, w, q) => q)) { const k = nk(p); if (!near.has(k)) near.set(k, []); near.get(k).push(p); }
  const lying = (p) => { const o = p.map((v) => Math.floor(v / 0.006)); for (let x = -1; x < 2; x += 1) for (let y = -1; y < 2; y += 1) for (let z = -1; z < 2; z += 1) for (const q of near.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []) if (Math.hypot(...sub(q, p)) < 0.006) return true; return false; };
  const head = { light: true, error: 0, step: STEP, start: START, bones: doc.bones, pose: doc.pose, act: doc.act, meshes: [], ...(doc.eyes && { eyes: doc.eyes }), ...(doc.shadeAt && { shadeAt: doc.shadeAt }) }; const said = [];
  const less = []; ['cloth', 'skin'].forEach((name, k) => { less[k] = fewer(parts[name], keep[k], Math.round(FACES * SHARE[name]) + Math.round(k ? more / 3 : more), k ? faced(Object.assign(parts.skin, { up: upOf(doc) }), hands, less[0].tied) : null); });
  setOff(parts.cloth, less[0].small, first.skin); const out_ = broughtOut(parts.cloth, less[0].I, [first.cloth, first.skin], { m: parts.skin, I: less[1].I }, less[0].small); less[0].I = out_.cloth; less[1].I = out_.skin; said.push('brought out by at most ' + (1000 * out_.much).toFixed(1) + ' mm, were under ' + out_.first + ', are ' + out_.left + ' of ' + out_.of + ' spots, ' + out_.gone + ' triangles nobody saw left out');
  ['cloth', 'skin'].forEach((name, k) => { const { I, error } = less[k]; head.meshes.push(meshed(to, name, parts[name], I)); said.push(name + ' ' + I.length / 3 + ' of ' + parts[name].F.length / 3 + ' off ' + (1000 * error).toFixed(1)); });
  const lines = cords(what, to, lying); if (lines) { const { drawn, ...rest } = lines; head.lines = rest; said.push('cords ' + rest.each.length + ' of ' + doc.lines.each.length + ', ' + drawn); }
  const dir = mkdtempSync(join(tmpdir(), 'light-')); process.once('exit', () => rmSync(dir, { recursive: true, force: true })); execFileSync('avifdec', ['--no-strict', folder + '/' + who + '-skin.avif', dir + '/skin.png'], { stdio: 'ignore' });
  const sides = execFileSync('magick', [dir + '/skin.png', '-format', '%w %h', 'info:']).toString().split(' ').map(Number); const high = Math.round((sides[1] * BAKE) / sides[0]); const head_ = scalp(first.skin, whole.hair, high);
  // A lock is left out too where a veil lies over it: from its root outward there is cloth within six centimetres, and its end is under it as well or has just come through it, for the fewer corners of the cloth lie a little deeper.
  const mid = [0, 1, 2].map((e) => head_.spots.reduce((s, q) => s + q[1][e], 0) / head_.spots.length); const way = (p) => unit(sub(p, mid));
  const over = (p) => { const d = way(p); for (let t = 0.002; t < 0.06; t += 0.005) if (lying(p.map((v, e) => v + d[e] * t))) return true; return false; }; const through = (p) => { const d = way(p); for (let t = 0; t < 0.02; t += 0.005) if (lying(p.map((v, e) => v - d[e] * t))) return true; return false; };
  const clings = (ends) => ends.every((p) => { const q = head_.under(p); return q && q.far < CLING; }) || (over(ends[0]) && (over(ends[2]) || through(ends[2])));
  const { hair, drawn: drawn_, all, by, shorn: short, wisps } = thinned(what, to, Math.round(FACES * SHARE.hair * locks), OLD, clings, (p) => !!head_.under(p)); head.hair = hair; said.push('hair ' + drawn_ + ' of ' + all + ', one guide for ' + by.toFixed(1) + ', ' + short + ' of ' + doc.hair.locks + ' painted, ' + wisps + ' wisps');
  const write_ = (h) => { const text = Buffer.from(JSON.stringify(h)); const pad = Buffer.alloc((4 - (text.length % 4)) % 4, 32); const long = Buffer.alloc(4); long.writeUInt32LE(text.length + pad.length); return Buffer.concat([long, text, pad, to.all()]); };
  const mine = write_(head); const back = shapes(THREE, await read(mine.buffer.slice(mine.byteOffset, mine.byteOffset + mine.length)));
  const mine_ = await read(mine.buffer.slice(mine.byteOffset, mine.byteOffset + mine.length)); const noCords = shapes(THREE, { doc: { ...mine_.doc, lines: undefined }, data: mine_.data });
  const flat = (g) => ({ P: Array.from({ length: g.attributes.position.count }, (_, i) => at3(g.attributes.position.array, i)), F: Array.from({ length: g.index.count / 3 }, (_, t) => [...g.index.array.subarray(t * 3, t * 3 + 3)]) });
  const at = (made_, cords_, hair_) => { const skin = flat(made_.skin); const body = outline([flat(cords_.cloth), skin]); const tied = outline([flat(made_.cloth)], null, body); return { body, tied, hairy: outline([], hair_, tied) }; };
  const [a, b] = [at(whole, made, whole.hair), at(back, noCords, back.hair)]; const off = { body: apart(a.body, b.body), fringe: apart(a.tied, b.tied, [a.body, b.body]), hair: apart(a.hairy, b.hairy, [a.tied, b.tied]) };
  for (const [k, to_] of [['error', 'body'], ['fringe', 'fringe'], ['tress', 'hair']]) head[k] = Number((off[to_].at / 1000).toFixed(4)); const sent = gzipSync(write_(head), { level: 9 }); writeFileSync(out + '/' + who + '.near', sent);
  let [pictures, matt] = [0, null];
  try { for (const s of ['cloth', 'cloth-n', 'skin', 'skin-n']) { execFileSync('avifdec', ['--no-strict', folder + '/' + who + '-' + s + '.avif', dir + '/a.png'], { stdio: 'ignore' }); if (s === 'skin') matt = shorn(dir + '/a.png', dir + '/a.png', whole.hair, high, head_, doc.hair.dye ?? DYES); const colour = !s.endsWith('-n'); if (!colour && !process.env.NOBAKE) { const k = s.slice(0, -2); relief(dir + '/a.png', dir + '/b.png', first[k], plain(k === 'cloth' ? noCords.cloth : back.skin), k === 'cloth' ? null : matt); } else execFileSync('magick', [dir + '/a.png', ...(colour ? ['-colorspace', 'RGB'] : []), '-filter', 'box', '-resize', SHEET + 'x', ...(colour ? ['-colorspace', 'sRGB'] : []), '-depth', '8', dir + '/b.png']); execFileSync('avifenc', ['-s', '3', '-q', process.env.Q ?? (colour ? '60' : '45'), '-y', colour ? '444' : '444', ...(colour ? [] : ['--cicp', '1/8/0']), dir + '/b.png', out + '/' + who + '-' + s + '.avif'], { stdio: 'ignore' }); pictures += statSync(out + '/' + who + '-' + s + '.avif').size; } } finally { rmSync(dir, { recursive: true }); }
  const pieces = Object.fromEntries([['body', sent], ...['cloth', 'cloth-n', 'skin', 'skin-n'].map((s) => [s, readFileSync(out + '/' + who + '-' + s + '.avif')])]);
  writeFileSync(out + '/' + who + '.light', lightFile({ near: createHash('sha1').update(bytes).digest('hex'), error: head.error, fringe: head.fringe, tress: head.tress, by: lightMaker(), pieces }));
  console.log(who + ': ' + said.join('; ')); console.log(who, 'SENT', sent.length, '+ pictures', pictures, '=', sent.length + pictures, 'bytes; triangles', back.cloth.index.count / 3 + back.skin.index.count / 3 + back.hair.index.count / 3);
  for (const [k, o] of Object.entries(off)) console.log(who, 'OUTLINE', k + ':', '99 % better than', o.at.toFixed(1), 'mm, most', o.most.toFixed(1), 'over 5 on', o.over.toFixed(2), '%, over 10 on', o.ten.toFixed(2), '% of', o.n);
  if (off.body.at > 10) { console.error(who + ': body and cloth are ' + off.body.at.toFixed(1) + ' mm off, which is a bad reduction'); process.exitCode = 1; }
  return off;
}

const [out, ...people] = process.argv.slice(2);
if (!people.length) { console.error('light.mjs OUT WHO [WHO ...]'); process.exit(2); }
await MeshoptSimplifier.ready; mkdirSync(out, { recursive: true });
const NEED = Number(process.env.NEED ?? 5);
// Whose body and cloth are more than that off, millimetres, or hair more than 8, which is a quarter of a dot from 30 m, is made again with more triangles there.
for (const who of people) for (let [more, locks, go] = [0, 1, 0]; go < 4; go += 1) { process.exitCode = 0; const off = await light(who, process.env.FOLDER ?? 'public/world/near', out, more, locks); if (off.body.at <= NEED && off.hair.at <= 8) break; if (off.body.at > NEED) more += 1500; if (off.hair.at > 8) locks += 0.3; }
