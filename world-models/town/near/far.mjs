// The light version of somebody near, worked out of their own finished file and its pictures, which are not touched: the same outline, folds and colours with a tenth of the corners and a colour at each corner in
// place of the pictures. By it whoever has a near body is drawn from far off, so that nobody turns into somebody else when a visitor comes nearer.
//   node world-models/town/near/light.mjs OUT WHO [WHO ...]        FOLDER=public/world/near   FACES=6000   writes OUT/WHO.light.json.gz and says how far the outline is off
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import * as THREE from 'three';
import { DYES, read, shapes } from '../../../src/world/village/near-shapes.js';

const FACES = Number(process.env.FACES ?? 6000);
const HUE = Number(process.env.HUE ?? 0.01);                           // how dear a change of colour is, against the shape
const EDGE = Number(process.env.EDGE ?? 3);                            // and the free edge of a cloth, against its face
const SAMPLE = 0.004;                                                  // metres between the spots at which colour is asked
const CELL = 0.005;                                                    // of the grid the hair's outline is found in, metres
const linear = Float32Array.from({ length: 256 }, (_, i) => { const v = i / 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });

// ---- what they are ----
function painted(path) {
  const dir = mkdtempSync(join(tmpdir(), 'light-'));
  try {
    let png = path;
    if (path.endsWith('.avif')) { png = join(dir, 'a.png'); execFileSync('avifdec', ['--no-strict', path, png], { stdio: 'ignore' }); }
    const [w, h] = execFileSync('magick', ['identify', '-format', '%w %h', png]).toString().split(' ').map(Number);
    return { w, h, data: execFileSync('magick', [png, '-depth', '8', 'rgb:-'], { maxBuffer: 1 << 28 }) };
  } finally { rmSync(dir, { recursive: true }); }
}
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

// ---- one surface out of corners that lie at one spot ----
function welded({ P, F, n }, keep) {
  const spots = new Map(); const of = new Int32Array(n); const from = [];
  for (let i = 0; i < n; i += 1) { const key = Math.round(P[i * 3] * 5000) + ',' + Math.round(P[i * 3 + 1] * 5000) + ',' + Math.round(P[i * 3 + 2] * 5000); if (!spots.has(key)) { spots.set(key, from.length); from.push(i); } of[i] = spots.get(key); }
  // and what lies beside something that is seen, two triangles wide
  let on = Uint8Array.from(keep);
  for (let go = 0; go < 2; go += 1) { const near = new Uint8Array(from.length); for (let t = 0; t < on.length; t += 1) if (on[t]) for (let c = 0; c < 3; c += 1) near[of[F[t * 3 + c]]] = 1; if (go) break; on = on.map((v, t) => (v || [0, 1, 2].filter((c) => near[of[F[t * 3 + c]]]).length > 1 ? 1 : 0)); }
  const T = []; const met = new Set(); for (let t = 0; t < on.length; t += 1) { if (!on[t]) continue; const three = [0, 1, 2].map((c) => of[F[t * 3 + c]]); if (new Set(three).size < 3) continue; const key = [...three].sort((a, b) => a - b).join(); if (met.has(key)) continue; met.add(key); T.push(three); }
  return { X: from.map((i) => at3(P, i)), from, T };
}

// ---- fewer corners: the side whose going moves the surface least goes first (Garland and Heckbert's quadrics), an edge of cloth and a change of colour held as they are ----
function fewer({ X, T, from }, paint, faces, thin = false) {          // thin: cords, whose surface is next to nothing: every triangle counts as much as another
  const n = X.length;
  const Q = Array.from({ length: n }, () => new Float64Array(10));
  const add = (q, [a, b, c], d, w) => { [a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d].forEach((v, i) => { q[i] += w * v; }); };
  const of = Array.from({ length: n }, () => new Set());
  const sides = new Map();
  const alive = new Uint8Array(T.length).fill(1);
  T.forEach((t, k) => {
    const [a, b, c] = t.map((i) => X[i]); const m = cross(sub(b, a), sub(c, a)); const area = thin ? 1e-5 : Math.hypot(...m) / 2; const u = unit(m);
    for (const i of t) { add(Q[i], u, -dot(u, a), area); of[i].add(k); }
    for (let e = 0; e < 3; e += 1) { const key = [t[e], t[(e + 1) % 3]].sort((p, q) => p - q).join(); if (!sides.has(key)) sides.set(key, []); sides.get(key).push([k, u]); }
  });
  for (const [key, list] of sides) if (list.length === 1) { const [i, j] = key.split(',').map(Number); const e = sub(X[j], X[i]); const u = unit(cross(e, list[0][1])); const w = EDGE * dot(e, e); for (const k of [i, j]) add(Q[k], u, -dot(u, X[i]), w); }
  const cost = (q, [x, y, z]) => q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9];
  const C = from.map((i) => paint(i)); const own = from.map((i) => i); const stamp = new Int32Array(n); const gone = new Uint8Array(n);
  const heap = []; const less = (a, b) => a[0] < b[0];
  const push = (h) => { heap.push(h); let i = heap.length - 1; while (i) { const p = (i - 1) >> 1; if (!less(heap[i], heap[p])) break; [heap[i], heap[p]] = [heap[p], heap[i]]; i = p; } };
  const pop = () => { const top = heap[0]; const last = heap.pop(); if (heap.length) { heap[0] = last; let i = 0; for (;;) { let m = i; for (const c of [2 * i + 1, 2 * i + 2]) if (c < heap.length && less(heap[c], heap[m])) m = c; if (m === i) break; [heap[i], heap[m]] = [heap[m], heap[i]]; i = m; } } return top; };
  const ask = (i, j) => {
    const q = Q[i].map((v, k) => v + Q[j][k]);
    const spots = [X[i], X[j], X[i].map((v, c) => (v + X[j][c]) / 2)];
    const [a, b, c, d, e, f, g, h, l] = [q[0], q[1], q[2], q[1], q[4], q[5], q[2], q[5], q[7]]; const det = a * (e * l - f * h) - b * (d * l - f * g) + c * (d * h - e * g);
    if (Math.abs(det) > 1e-16) { const r = [-q[3], -q[6], -q[8]]; const s = [(r[0] * (e * l - f * h) - b * (r[1] * l - f * r[2]) + c * (r[1] * h - e * r[2])) / det, (a * (r[1] * l - f * r[2]) - r[0] * (d * l - f * g) + c * (d * r[2] - r[1] * g)) / det, (a * (e * r[2] - r[1] * h) - b * (d * r[2] - r[1] * g) + r[0] * (d * h - e * g)) / det]; if (Math.hypot(...sub(s, spots[2])) < 1.2 * Math.hypot(...sub(X[i], X[j]))) spots.push(s); }
    let best = [Infinity, null]; for (const s of spots) { const v = cost(q, s); if (v < best[0]) best = [v, s]; }
    const long = sub(X[i], X[j]); const l2 = dot(long, long); const hue = C[i].reduce((s, v, k) => s + (v - C[j][k]) ** 2, 0);
    push([Math.max(0, best[0]) + HUE * l2 * hue + 2e-7 * l2, i, j, stamp[i], stamp[j], best[1]]);
  };
  for (const key of sides.keys()) { const [i, j] = key.split(',').map(Number); ask(i, j); }
  let many = T.length;
  while (many > faces && heap.length) {
    const [, i, j, si, sj, spot] = pop();
    if (gone[i] || gone[j] || stamp[i] !== si || stamp[j] !== sj) continue;
    const round = (v) => { const s = new Set(); for (const k of of[v]) for (const c of T[k]) if (c !== v) s.add(c); return s; };
    const [ri, rj] = [round(i), round(j)]; const both = [...ri].filter((v) => rj.has(v)); const shared = [...of[i]].filter((k) => of[j].has(k));
    if (both.length > shared.length) continue;                         // it would fold two sheets into one
    let bad = false;
    for (const [v, other] of [[i, j], [j, i]]) for (const k of of[v]) { if (T[k].includes(other)) continue; const was = T[k].map((c) => X[c]); const now = T[k].map((c) => (c === v ? spot : X[c])); const [a, b] = [was, now].map(([p, q, r]) => cross(sub(q, p), sub(r, p))); if (dot(a, b) < 0.25 * Math.hypot(...a) * Math.hypot(...b)) { bad = true; break; } }
    if (bad) continue;
    const t = (() => { const e = sub(X[j], X[i]); return Math.min(1, Math.max(0, dot(sub(spot, X[i]), e) / (dot(e, e) || 1))); })();
    if (t > 0.5) own[i] = own[j];
    C[i] = C[i].map((v, k) => v * (1 - t) + C[j][k] * t); X[i] = spot; Q[i] = Q[i].map((v, k) => v + Q[j][k]); gone[j] = 1; stamp[i] += 1;
    for (const k of shared) { alive[k] = 0; many -= 1; for (const c of T[k]) of[c].delete(k); }
    for (const k of of[j]) { T[k] = T[k].map((c) => (c === j ? i : c)); of[i].add(k); }
    of[j].clear();
    for (const v of round(i)) { stamp[v] += 0; ask(i, v); }
  }
  const at = new Map(); const P = []; const mine = []; const F = [];
  T.forEach((t, k) => { if (!alive[k]) return; F.push(t.map((i) => { if (!at.has(i)) { at.set(i, P.length); P.push(X[i]); mine.push(own[i]); } return at.get(i); })); });
  return { P, F, own: mine };
}

// ---- what each corner is given: of all the spots of the full surface that lie nearest a triangle, the best colour, opening and lean at its three corners ----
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
function given({ P, F }, spots, own) {
  const BOX = 0.03; const grid = new Map(); const key = (x, y, z) => (x + 200) * 1e6 + (y + 200) * 1e3 + z + 200;
  F.forEach((t, k) => { const [lo, hi] = [Math.min, Math.max].map((f) => [0, 1, 2].map((e) => Math.floor(f(...t.map((i) => P[i][e])) / BOX))); for (let x = lo[0]; x <= hi[0]; x += 1) for (let y = lo[1]; y <= hi[1]; y += 1) for (let z = lo[2]; z <= hi[2]; z += 1) { const q = key(x, y, z); if (!grid.has(q)) grid.set(q, []); grid.get(q).push(k); } });
  const faceN = F.map((t) => unit(cross(sub(P[t[1]], P[t[0]]), sub(P[t[2]], P[t[0]]))));
  const wide = spots[0].v.length; const rows = []; let worst = [];
  for (const s of spots) {
    const c = s.p.map((v) => Math.floor(v / BOX)); let best = [Infinity]; const met = new Set();
    for (let r = 0; r < 2 && best[0] === Infinity; r += 1) for (let x = -r; x <= r; x += 1) for (let y = -r; y <= r; y += 1) for (let z = -r; z <= r; z += 1) for (const k of grid.get(key(c[0] + x, c[1] + y, c[2] + z)) ?? []) { if (met.has(k)) continue; met.add(k); const [w, d] = nearest(s.p, ...F[k].map((i) => P[i])); const d_ = d + 0.01 * (1 - dot(faceN[k], s.n)); if (d_ < best[0]) best = [d_, k, w, d]; }
    if (best[1] === undefined) continue; rows.push([best[1], best[2], s]); worst.push(best[3]);
  }
  const A = P.map(() => new Float64Array(wide)); const M = new Float64Array(P.length);
  for (const [k, w, s] of rows) F[k].forEach((i, c) => { M[i] += w[c] * s.a; for (let e = 0; e < wide; e += 1) A[i][e] += w[c] * s.a * s.v[e]; });
  const back = P.map((_, i) => { const [v] = [own(i)]; return v; });
  A.forEach((a, i) => { if (M[i] > 1e-9) for (let e = 0; e < wide; e += 1) a[e] /= M[i]; else A[i] = Float64Array.from(back[i]); });
  for (let go = 0; go < 12; go += 1) {                                 // and nearer to the best, a few steps
    const D = P.map(() => new Float64Array(wide)); const W = new Float64Array(P.length);
    for (const [k, w, s] of rows) { const t = F[k]; for (let e = 0; e < wide; e += 1) { const off = s.v[e] - (A[t[0]][e] * w[0] + A[t[1]][e] * w[1] + A[t[2]][e] * w[2]); for (let c = 0; c < 3; c += 1) D[t[c]][e] += w[c] * s.a * off; } for (let c = 0; c < 3; c += 1) W[t[c]] += w[c] * s.a; }
    D.forEach((d, i) => { if (W[i] > 1e-9) for (let e = 0; e < wide; e += 1) A[i][e] += (0.9 * d[e]) / W[i]; });
  }
  worst = Float64Array.from(worst).sort(); return { A, off: [worst[Math.floor(worst.length * 0.5)], worst[Math.floor(worst.length * 0.99)], worst.at(-1)] };
}

// ---- the hair: what it fills, as a shell ----
function shell(h, doc, faces) {
  const { position: P, nfAt: at, nfSort: sort, nfWho: who, normal: N } = h.attributes; const dyes = doc.hair.dye ?? DYES; const { flat } = h.userData; const index = h.index.array;
  const spots = [];
  for (let t = 0; t < index.length; t += 3) {
    const three = [0, 1, 2].map((c) => index[t + c]); const one = t >= flat; const i = three[0]; const of = one ? Math.round(sort.array[i * 2]) - 2 : 0;
    const [a, b, c] = three.map((k) => at3(P.array, k)); const area = Math.hypot(...cross(sub(b, a), sub(c, a))) / 2;
    const level = Math.floor(sort.array[i * 2 + 1] / 2); const tone = one ? sort.array[i * 2 + 1] - 2 * level : level ? 0.45 + 0.4 * ((sort.array[i * 2 + 1] / 2) % 1) : 0.72; const along = at.array[i * 2 + 1];
    const ss = (p, q, x) => { const k = Math.min(1, Math.max(0, (x - p) / (q - p))); return k * k * (3 - 2 * k); };
    let open = !one ? 0.55 * (0.2 + 0.8 * ss(0.1, 0.9, along)) : of > 2.5 ? 0.9 : 0.13 + 0.87 * ss(0, 0.75, along); if (level) open = [0, 0.22, 0.58, 0.95][level] * (one ? 1 : 0.62);
    const c_ = dyes[0].map((_, e) => { const k = tone * 2; const m = dyes[0][e] + (dyes[1][e] - dyes[0][e]) * Math.min(1, k); return (m + (dyes[2][e] - m) * Math.max(0, k - 1)) * (0.58 + 0.42 * open); });
    spots.push({ p: [0, 1, 2].map((e) => (a[e] + b[e] + c[e]) / 3), n: unit([0, 1, 2].map((e) => N.array[i * 3 + e])), a: one ? Math.hypot(...sub(c, a)) * h.attributes.nfFat.array[i] * 0.7 / 2 : area * 0.35, of, one, v: [...c_, open], bone: who.array[i * 4] });
  }
  return spots;
}
// A shell round where a grid of cells is filled: each cell the surface goes through gives one corner (surface nets).
function netted(full, [nx, ny, nz], lo, cell, level) {
  const at = (x, y, z) => full[(x * ny + y) * nz + z]; const P = []; const of = new Map(); const F = [];
  for (let x = 0; x < nx - 1; x += 1) for (let y = 0; y < ny - 1; y += 1) for (let z = 0; z < nz - 1; z += 1) {
    const v = []; for (let k = 0; k < 8; k += 1) v.push(at(x + (k & 1), y + ((k >> 1) & 1), z + (k >> 2)) - level); const ins = v.filter((q) => q > 0).length; if (!ins || ins === 8) continue;
    const s = [0, 0, 0]; let m = 0; for (let a = 0; a < 8; a += 1) for (const b of [1, 2, 4]) { if (a & b) continue; const [p, q] = [v[a], v[a | b]]; if (p > 0 === q > 0) continue; const t = p / (p - q); s[0] += (a & 1) + (b === 1 ? t : 0); s[1] += ((a >> 1) & 1) + (b === 2 ? t : 0); s[2] += (a >> 2) + (b === 4 ? t : 0); m += 1; }
    of.set((x * ny + y) * nz + z, P.length); P.push([lo[0] + (x + s[0] / m) * cell, lo[1] + (y + s[1] / m) * cell, lo[2] + (z + s[2] / m) * cell]);
  }
  const quad = (a, b, c, d, turn) => { const q = [a, b, c, d].map((k) => of.get(k)); if (q.some((k) => k === undefined)) return; F.push(...(turn ? [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] : [[q[0], q[2], q[1]], [q[0], q[3], q[2]]])); };
  const id = (x, y, z) => (x * ny + y) * nz + z;
  for (let x = 1; x < nx - 1; x += 1) for (let y = 1; y < ny - 1; y += 1) for (let z = 1; z < nz - 1; z += 1) { const a = at(x, y, z) > level; if (a !== at(x + 1, y, z) > level) quad(id(x, y - 1, z - 1), id(x, y, z - 1), id(x, y, z), id(x, y - 1, z), a); if (a !== at(x, y + 1, z) > level) quad(id(x - 1, y, z - 1), id(x - 1, y, z), id(x, y, z), id(x, y, z - 1), a); if (a !== at(x, y, z + 1) > level) quad(id(x - 1, y - 1, z), id(x, y - 1, z), id(x, y, z), id(x - 1, y, z), a); }
  return { X: P, T: F };
}

// ---- how far the outline is off, in millimetres: seen level from sixteen sides, how far any spot of the one outline is from the other ----
function outline(sets) {
  const SIZE = 1050; const wide = 2.1; const out = [];
  for (let k = 0; k < 16; k += 1) {
    const a = (k * Math.PI) / 8; const right = [Math.cos(a), 0, -Math.sin(a)]; const on = new Uint8Array(SIZE * SIZE);
    for (const { P, F } of sets) { const px = P.map((p) => [(dot(p, right) / wide + 0.5) * SIZE, (0.95 - (p[1] - 0.05) / wide) * SIZE]); for (const t of F) { const [p, q, r] = t.map((i) => px[i]); const area = (q[0] - p[0]) * (r[1] - p[1]) - (r[0] - p[0]) * (q[1] - p[1]); if (Math.abs(area) < 1e-9) continue; const [y0, y1, x0, x1] = [Math.max(0, Math.floor(Math.min(p[1], q[1], r[1]))), Math.min(SIZE - 1, Math.ceil(Math.max(p[1], q[1], r[1]))), Math.max(0, Math.floor(Math.min(p[0], q[0], r[0]))), Math.min(SIZE - 1, Math.ceil(Math.max(p[0], q[0], r[0])))]; for (let y = y0; y <= y1; y += 1) for (let x = x0; x <= x1; x += 1) { const u = ((q[0] - x) * (r[1] - y) - (r[0] - x) * (q[1] - y)) / area; const v = ((r[0] - x) * (p[1] - y) - (p[0] - x) * (r[1] - y)) / area; if (u >= 0 && v >= 0 && u + v <= 1) on[y * SIZE + x] = 1; } } }
    out.push(on);
  }
  return { out, SIZE, mm: (wide / SIZE) * 1000 };
}
function apart(one, two) {
  const { SIZE, mm } = one; let [far, all] = [0, []]; const spots_ = [];
  const R = 12; const ring = []; for (let y = -R; y <= R; y += 1) for (let x = -R; x <= R; x += 1) ring.push([Math.hypot(x, y), x, y]); ring.sort((p, q) => p[0] - q[0]);
  one.out.forEach((a, k) => { const b = two.out[k]; for (const [p, q] of [[a, b], [b, a]]) for (let y = R; y < SIZE - R; y += 1) for (let x = R; x < SIZE - R; x += 1) { const i = y * SIZE + x; if (!p[i] || q[i]) continue; if (p[i - 1] && p[i + 1] && p[i - SIZE] && p[i + SIZE]) continue; const hit = ring.find(([, u, v]) => q[i + v * SIZE + u]); const d = (hit ? hit[0] : R) * mm; spots_.push([d, k, y, x, p === a ? 'missing' : 'too much']); far = Math.max(far, d); all.push(d); } });
  if (process.env.WHERE) { const bins = {}; for (const [d, k, y, x, sort] of spots_) if (d > 5) { const q = sort + ' side ' + k + ' high ' + (Math.round(((0.95 - y / SIZE) * 2.1 + 0.05) * 20) / 20).toFixed(2) + ' across ' + (Math.round((x / SIZE - 0.5) * 2.1 * 20) / 20).toFixed(2); bins[q] = (bins[q] ?? 0) + 1; } console.log(Object.entries(bins).sort((p, q) => q[1] - p[1]).slice(0, 14).map(([q, n]) => '   ' + n + ' ' + q).join('\n')); }
  all.sort((p, q) => p - q); let long = 0; for (const a of one.out) for (let i = SIZE; i < a.length - SIZE; i += 1) if (a[i] && !(a[i - 1] && a[i + 1] && a[i - SIZE] && a[i + SIZE])) long += 1;
  return { most: far, over: (100 * all.filter((d) => d > 5).length) / (2 * long), ten: (100 * all.filter((d) => d > 10).length) / (2 * long) };
}

// ---- the file: one mesh a person, told as near.js's own are (pack.py walked, grown, square; near-shapes.js reads them) ----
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
const STEP = 0.0004; const START = [-1.3, -0.05, -1.3];                // metres
const grey = (v) => { const c = Math.min(1, Math.max(0, v)); return 255 * (c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055); };
const coarse = (v, by) => Math.min(255, Math.round(v / by) * by);
function closed(doc, parts) {
  const [V, F] = [[], []];
  for (const [name, p] of Object.entries(parts)) { const from = V.length; for (const t of p.F) F.push(t.map((i) => i + from)); p.P.forEach((q, i) => V.push({ p: q, v: p.v[i], kind: p.kind[i] + (name === 'skin' ? 10 : 0), who: p.who[i], much: p.much[i], give: p.give?.[i] })); }
  const { steps, older, order, around } = told(F); const blobs = []; let long = 0; const put = (b) => { const at = long; blobs.push(Buffer.from(b)); long += b.length; return at; };
  const grown = (rows, wide, from) => { const top = 1 << (8 * wide); const n = rows.length; const c = rows[0].length; const out = new Uint8Array(n * c * wide); rows.forEach((r, i) => { const [a, b, d] = from[i]; for (let k = 0; k < c; k += 1) { let e = i ? r[k] - (rows[a][k] + rows[b][k] - rows[d][k]) : r[k]; e = ((((e + top / 2) % top) + top) % top) - top / 2; const z = e >= 0 ? 2 * e : -2 * e - 1; out[k * n + i] = z & 255; if (wide === 2) out[(c + k) * n + i] = z >> 8; } }); return out; };
  const same = around.map(([a]) => [a, a, a]); const all = order.map((i) => V[i]); const m = { corners: all.length, faces: steps.filter((s) => s).length, steps: steps.length, olds: older.length };
  const square = (n) => { const s = Math.abs(n[0]) + Math.abs(n[1]) + Math.abs(n[2]) || 1; let [x, y] = [n[0] / s, n[1] / s]; if (n[2] < 0) [x, y] = [(1 - Math.abs(y)) * (x >= 0 ? 1 : -1), (1 - Math.abs(x)) * (y >= 0 ? 1 : -1)]; return [x, y].map((v) => Math.round((v * 127) / 6) * 6 + 128).map((v) => Math.min(255, Math.max(0, v))); };
  m.walk = put(steps); m.older = put([...older.map((v) => v & 255), ...older.map((v) => v >> 8)]);
  const size = {}; const was = (name, b) => { size[name] = gzipSync(b, { level: 9 }).length; return put(b); };
  m.place = was('place', grown(all.map((c) => c.p.map((v, e) => Math.round((v - START[e]) / STEP))), 2, around));
  m.paint = was('paint', grown(all.map((c) => [0, 1, 2].map((e) => coarse(grey(c.v[e]), 3))), 1, same));
  m.lean = was('lean', grown(all.map((c) => square(c.v.slice(4, 7))), 1, same));
  m.sort = was('sort', grown(all.map((c) => [c.kind, Math.round(Math.min(1, Math.max(0, c.v[3])) * 15) * 2]), 1, same));
  m.who = was('who', grown(all.map((c) => c.who), 1, same)); m.much = was('much', grown(all.map((c) => { const q = c.much.map((v) => Math.floor(v / 25) * 25); q[c.much.indexOf(Math.max(...c.much))] += 255 - q.reduce((s, v) => s + v, 0); return q; }), 1, same));
  const gives = all.flatMap((c, i) => (c.give && Math.max(...c.give.map(Math.abs)) > 0.001 ? [[i, c.give]] : []));
  if (gives.length) { m.gives = gives.length; const rows = (list, wide) => { const c = list[0].length; const out = new Uint8Array(list.length * c * wide); list.forEach((r, i) => { for (let k = 0; k < c; k += 1) { const d = (r[k] - (i ? list[i - 1][k] : 0)) & (wide === 2 ? 65535 : 255); out[k * list.length + i] = d & 255; if (wide === 2) out[(c + k) * list.length + i] = d >> 8; } }); return out; }; m.which = put(rows(gives.map(([i]) => [i]), 2)); m.give = was('give', rows(gives.map(([, g]) => g.map((v) => Math.round(v / 0.0005) + 32768)), 2)); }
  return { head: { step: STEP, start: START, bones: doc.bones, pose: doc.pose, act: doc.act, mesh: m }, data: Buffer.concat(blobs), size };
}

// ---- one person ----
async function light(who, folder) {
  const bytes = readFileSync(folder + '/' + who + '.near'); const what = await read(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length)); const { doc } = what; const made = shapes(THREE, what);
  const sheet = Object.fromEntries(['cloth', 'cloth-n', 'skin', 'skin-n'].map((s) => [s, painted([folder + '/' + who + '-' + s + '.avif', folder + '/../sheets/' + s + '.png'].find((f) => existsSync(f)))]));
  const pick = ({ w, h, data }, u, v) => { const i = (Math.min(h - 1, Math.max(0, Math.floor(v * h))) * w + Math.min(w - 1, Math.max(0, Math.floor(u * w)))) * 3; return [data[i], data[i + 1], data[i + 2]]; };
  const [cloth, skin] = [plain(made.cloth), plain(made.skin)]; const hair = shell(made.hair, doc); const names = doc.bones.map(([b]) => b);
  const keep = seen([cloth, skin]);
  // sent as lines and spun into cords by the page: seams, hems, fringes. They are made fewer by themselves, or the first thing to go is a fringe
  const sent = doc.meshes.find((q) => q.name === 'cloth').corners; 
  const most = (M, i) => { let k = 0; for (let c = 1; c < 4; c += 1) if (M.much[i * 4 + c] > M.much[i * 4 + k]) k = c; return names[M.who[i * 4 + k]]; };
  // straps of leather on foot and shin are painted on the skin there
  const skins = new Map(); const sk = (p) => p.map((v) => Math.floor(v / 0.01)).join(); for (let i = 0; i < skin.n; i += 1) { if (skin.P[i * 3 + 1] > 0.6) continue; const k = sk(at3(skin.P, i)); if (!skins.has(k)) skins.set(k, []); skins.get(k).push(at3(skin.P, i)); }
  const lies = (p) => { const o = p.map((v) => Math.floor(v / 0.01)); for (let x = -1; x < 2; x += 1) for (let y = -1; y < 2; y += 1) for (let z = -1; z < 2; z += 1) for (const q of skins.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []) if (Math.hypot(...sub(q, p)) < 0.0095) return true; return false; };
  const strap = (i) => lies(at3(cloth.P, i)) && Math.round(cloth.sort[i * 2]) >= 3 && /foot|shin/.test(most(cloth, i)) && cloth.P[i * 3 + 1] > 0.028;
  const leather = (t) => [0, 1, 2].every((c) => { const i = cloth.F[t * 3 + c]; return Math.round(cloth.sort[i * 2]) >= 3 && /foot|shin/.test(most(cloth, i)) && cloth.P[i * 3 + 1] > 0.028; });
  // a seam or a hem's trim lies on its cloth and is no outline; a fringe hangs free, and so does a strap that is tied in a bow
  const woven_ = keep[0].map((v, t) => (v && cloth.F[t * 3] < sent && !leather(t) ? 1 : 0)); const near_ = new Map(); const nk_ = (p) => p.map((v) => Math.floor(v / 0.006)).join(); for (const p of spotsOn(cloth, woven_, (three, w, q) => q)) { const k = nk_(p); if (!near_.has(k)) near_.set(k, []); near_.get(k).push(p); }
  const free = (p) => { const o = p.map((v) => Math.floor(v / 0.006)); for (let x = -1; x < 2; x += 1) for (let y = -1; y < 2; y += 1) for (let z = -1; z < 2; z += 1) for (const q of near_.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []) if (Math.hypot(...sub(q, p)) < 0.006) return false; return true; };
  const middle = (t) => [0, 1, 2].map((e) => (cloth.P[cloth.F[t * 3] * 3 + e] + cloth.P[cloth.F[t * 3 + 1] * 3 + e] + cloth.P[cloth.F[t * 3 + 2] * 3 + e]) / 3);
  const ofLines = keep[0].map((v, t) => (v && (cloth.F[t * 3] >= sent ? free(middle(t)) : leather(t) && ![0, 1, 2].every((c) => strap(cloth.F[t * 3 + c]))) ? 1 : 0));
  keep[0] = woven_;
  const colour = (name, m, three, w) => { const [u, v] = [0, 1].map((e) => three.reduce((s, i, c) => s + (m.UV[i * 2 + e] / 65535) * w[c], 0)); const c = pick(sheet[name], u, v).map((q) => linear[q]); return { c, n: pick(sheet[name + '-n'], u, v) }; };
  const parts = {};
  const straps = { ...cloth, F: cloth.F }; const strapped = Uint8Array.from({ length: cloth.F.length / 3 }, (_, t) => ([0, 1, 2].every((c) => strap(cloth.F[t * 3 + c])) ? 1 : 0));
  for (const [sort, m, keep_, share] of [['cloth', cloth, keep[0], 0.52], ['lines', cloth, ofLines, 0.10], ['skin', skin, keep[1], 0.25]]) {
    const name = sort === 'skin' ? 'skin' : 'cloth'; if (!keep_.some((v) => v)) continue;
    const one = welded(m, keep_);
    const value = (three, w, p, a) => {
      const kind = Math.round(m.sort[three[0] * 2]); const { c, n } = colour(name, m, three, w); const wool = name === 'cloth' && kind < 2.5; const open = wool ? n[2] / 255 : three.reduce((s, i, k) => s + m.sort[i * 2 + 1] * w[k], 0);
      const lean = unit([0, 1, 2].map((e) => three.reduce((s, i, k) => s + m.N[i * 3 + e] * w[k], 0)));
      return { p, n: lean, a, v: [...c, open, ...lean, n[2] / 255], kind };
    };
    const spots = spotsOn(m, keep_, value);
    if (name === 'skin') {                                             // brows, stubble and lashes are too thin for a shell: they darken the skin they stand on
      const R = 0.004; const box = new Map(); const key = (p) => p.map((v) => Math.floor(v / R)).join(); for (const h of hair) { const k = key(h.p); if (!box.has(k)) box.set(k, []); box.get(k).push(h); }
      const S_ = 0.007; const lea = new Map(); const at_ = (p) => p.map((v) => Math.floor(v / S_)).join(); if (strapped.some((v) => v)) for (const h of spotsOn(straps, strapped, (three, w, p, a) => ({ p, a, c: colour('cloth', cloth, three, w).c }))) { const k = at_(h.p); if (!lea.has(k)) lea.set(k, []); lea.get(k).push(h); }
      if (lea.size) for (const s of spots) { const o = s.p.map((v) => Math.floor(v / S_)); let best = [S_]; for (let x = -1; x < 2; x += 1) for (let y = -1; y < 2; y += 1) for (let z = -1; z < 2; z += 1) for (const h of lea.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []) { const d = sub(h.p, s.p); const up = dot(d, s.n); const l = Math.sqrt(Math.max(0, dot(d, d) - up * up)) * 2.2 + Math.abs(up) * 0.4; if (up > -0.002 && l < best[0]) best = [l, h.c]; } if (best[1]) for (let e = 0; e < 3; e += 1) s.v[e] = best[1][e]; }
      for (const s of spots) { let [sum, c] = [0, [0, 0, 0]]; const o = s.p.map((v) => Math.floor(v / R)); for (let x = -1; x < 2; x += 1) for (let y = -1; y < 2; y += 1) for (let z = -1; z < 2; z += 1) for (const h of box.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []) { if (h.of === 5) continue; sum += h.a; for (let e = 0; e < 3; e += 1) c[e] += h.a * h.v[e]; } const much = 1 - Math.exp(-sum / (4 * R * R)); if (sum > 0) for (let e = 0; e < 3; e += 1) s.v[e] = s.v[e] * (1 - much) + (c[e] / sum) * much; }
    }
    const near = new Map(); const nk = (p) => p.map((v) => Math.floor(v / 0.006)).join(); for (const s of spots) { const k = nk(s.p); if (!near.has(k)) near.set(k, []); near.get(k).push(s); }
    const paint = (i) => { const p = at3(m.P, i); const o = p.map((v) => Math.floor(v / 0.006)); let best = [Infinity, null]; for (let x = -1; x < 2; x += 1) for (let y = -1; y < 2; y += 1) for (let z = -1; z < 2; z += 1) for (const s of near.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []) { const d = sub(s.p, p); const l = dot(d, d); if (l < best[0]) best = [l, s]; } return (best[1]?.v.slice(0, 3) ?? colour(name, m, [i, i, i], [1, 0, 0]).c).map((v) => Math.sqrt(v)); };
    const less = fewer(one, paint, Math.round(FACES * share), sort === 'lines');
    const g = given(less, spots, (i) => { const k = less.own[i]; return value([k, k, k], [1, 0, 0], at3(m.P, k), 1).v; });
    parts[sort] = { ...less, v: g.A, kind: less.own.map((i) => m.sort[i * 2]), who: less.own.map((i) => [...m.who.subarray(i * 4, i * 4 + 4)]), much: less.own.map((i) => [...m.much.subarray(i * 4, i * 4 + 4)]), give: m.give ? less.own.map((i) => [...m.give.subarray(i * 3, i * 3 + 3)]) : null };
    console.log(who, sort, m.F.length / 3, 'triangles,', one.T.length, 'seen, now', less.F.length, 'with', less.P.length, 'corners; surface off, mm: half', (1000 * g.off[0]).toFixed(1), '99 of 100', (1000 * g.off[1]).toFixed(1), 'most', (1000 * g.off[2]).toFixed(1));
  }
  // the shell
  const heads = hair.filter((h) => h.of < 2.5); const lo = [0, 1, 2].map((e) => Math.min(...[heads.reduce((m, h) => Math.min(m, h.p[e]), 9)]) - 4 * CELL); const hi = [0, 1, 2].map((e) => heads.reduce((m, h) => Math.max(m, h.p[e]), -9) + 4 * CELL); const size = [0, 1, 2].map((e) => Math.ceil((hi[e] - lo[e]) / CELL) + 1);
  let full = new Float32Array(size[0] * size[1] * size[2]);
  const spread = (p, a) => { const g = p.map((v, e) => (v - lo[e]) / CELL); const i = g.map(Math.floor); for (let k = 0; k < 8; k += 1) { const q = [i[0] + (k & 1), i[1] + ((k >> 1) & 1), i[2] + (k >> 2)]; const w = [0, 1, 2].reduce((s, e) => s * (1 - Math.abs(g[e] - q[e])), 1); full[(q[0] * size[1] + q[1]) * size[2] + q[2]] += a * w; } };
  for (const h of heads) spread(h.p, h.a / (CELL * CELL));
  const raw = Float32Array.from(full);
  full = full.map((v) => 1 - Math.exp(-3 * v));
  const blur = (F) => { let G = F; for (const st of [size[1] * size[2], size[2], 1]) { const H = new Float32Array(G.length); for (let i = st; i < G.length - st; i += 1) H[i] = 0.5 * G[i] + 0.25 * (G[i - st] + G[i + st]); G = H; } return G; };
  full = blur(full);
  const net = netted(full, size, lo, CELL, Number(process.env.LEVEL ?? 0.5));
  const own = net.X.map(() => 0); const less = fewer({ X: net.X, T: net.T, from: own }, () => [0, 0, 0], Math.round(FACES * 0.13));
  const box = new Map(); const key = (p) => p.map((v) => Math.floor(v / 0.008)).join(); for (const h of heads) { const k = key(h.p); if (!box.has(k)) box.set(k, []); box.get(k).push(h); }
  const N = less.P.map(() => [0, 0, 0]); for (const t of less.F) { const m = cross(sub(less.P[t[1]], less.P[t[0]]), sub(less.P[t[2]], less.P[t[0]])); for (const i of t) for (let e = 0; e < 3; e += 1) N[i][e] += m[e]; }
  const mean = heads.reduce((s, h) => s.map((v, e) => v + h.a * h.v[e]), [0, 0, 0, 0]).map((v) => v / heads.reduce((s, h) => s + h.a, 0)); const headBone = doc.bones.findIndex(([b]) => b === 'head');
  const face = parts.skin; const bare_ = (p) => { let best = [Infinity, null]; face.P.forEach((q, i) => { const d = sub(q, p); const l = dot(d, d); if (l < best[0]) best = [l, i]; }); return face.v[best[1]]; }; const THIN = Number(process.env.THIN ?? 0.22);
  const v = less.P.map((p, i) => { const o = p.map((q) => Math.floor(q / 0.008)); const n = unit(N[i]); let [m, s] = [0, [0, 0, 0, 0]]; const bone = {}; for (let x = -1; x < 2; x += 1) for (let y = -1; y < 2; y += 1) for (let z = -1; z < 2; z += 1) for (const h of box.get([o[0] + x, o[1] + y, o[2] + z].join()) ?? []) { const d = sub(h.p, p); const w = h.a * Math.exp(-dot(d, d) / (2 * 0.006 ** 2) + 60 * dot(d, n)); m += w; for (let e = 0; e < 4; e += 1) s[e] += w * h.v[e]; bone[h.bone] = (bone[h.bone] ?? 0) + w; } const sheer = m > 0 ? s.map((q) => q / m) : mean; let sum = 0; for (let deep = 0; deep < 5; deep += 1) { const q = p.map((w, e) => w - n[e] * deep * CELL); const g = q.map((w, e) => Math.round((w - lo[e]) / CELL)); sum += raw[(g[0] * size[1] + g[1]) * size[2] + g[2]] ?? 0; } const much = 1 - Math.exp(-THIN * sum); const under = bare_(p); for (let e = 0; e < 3; e += 1) sheer[e] = sheer[e] * much + under[e] * (1 - much);
    return { v: [...sheer, ...n, 0], bone: Number(Object.entries(bone).sort((a, b) => b[1] - a[1])[0]?.[0] ?? headBone) }; });
  parts.hair = { P: less.P, F: less.F, v: v.map((q) => q.v), kind: less.P.map(() => 8), who: v.map((q) => [q.bone, 0, 0, 0]), much: v.map(() => [255, 0, 0, 0]), give: null };
  console.log(who, 'hair', made.hair.index.count / 3, 'triangles, a shell of', net.T.length, 'now', less.F.length);
  // how far off the outline is: with the hair as it is seen from some way off, every strand and lock
  const whole = (m) => ({ P: Array.from({ length: m.n }, (_, i) => at3(m.P, i)), F: Array.from({ length: m.F.length / 3 }, (_, t) => [...m.F.subarray(t * 3, t * 3 + 3)]) });
  const woven = { ...cloth, F: cloth.F.filter((_, k) => cloth.F[k - (k % 3)] < sent) }; const body = apart(outline([whole(woven), whole(skin)]), outline([parts.cloth, parts.skin])); console.log(who, 'OUTLINE without cords, mm: most', body.most.toFixed(1), 'over 5 mm', body.over.toFixed(2) + ' %, over 10', body.ten.toFixed(2) + ' % of its length');
  const bare = apart(outline([whole(cloth), whole(skin)]), outline([parts.cloth, parts.lines, parts.skin].filter(Boolean))); console.log(who, 'OUTLINE of cloth and skin off, mm: most', bare.most.toFixed(1), 'over 5 mm', bare.over.toFixed(2) + ' %, over 10', bare.ten.toFixed(2) + ' % of its length');
  return { doc, parts };
}

const [out, ...people] = process.argv.slice(2);
if (!people.length) { console.error('light.mjs OUT WHO [WHO ...]'); process.exit(2); }
mkdirSync(out, { recursive: true });
for (const who of people) {
  const from = Date.now(); const { doc, parts } = await light(who, process.env.FOLDER ?? 'public/world/near');
  writeFileSync(out + '/' + who + '.light.json', JSON.stringify(parts, (k, v) => (ArrayBuffer.isView(v) ? [...v] : typeof v === 'number' ? Number(v.toFixed(5)) : v)));
  const { head, data, size } = closed(doc, parts); const text = Buffer.from(JSON.stringify(head)); const pad = Buffer.alloc((4 - (text.length % 4)) % 4, 32); const long = Buffer.alloc(4); long.writeUInt32LE(text.length + pad.length);
  const sent = gzipSync(Buffer.concat([long, text, pad, data]), { level: 9 }); writeFileSync(out + '/' + who + '.light', sent); console.log(who, 'SENT', sent.length, 'bytes,', head.mesh.faces, 'triangles,', head.mesh.corners, 'corners', JSON.stringify(size));
  console.log(who, ((Date.now() - from) / 1000).toFixed(0) + ' s', doc.shadeAt ?? '');
}
