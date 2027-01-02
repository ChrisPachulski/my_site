// What of somebody near (near.js) is numbers alone: how their file is read, the shapes made of it, and the tiles of weave, nap, pores and hairs. It takes a tenth of a second and more, which in the page was
// a jerk in the walk, so it is worked out beside it (near-worker.js). THREE here is as much of it as they need: Vector3, and a BufferGeometry and a BufferAttribute that only hold what is put in.

// The file, as it was fetched.
export async function read(bytes) {
  const [a, b] = new Uint8Array(bytes, 0, 2);
  if (a === 0x1f && b === 0x8b) bytes = await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const long = new DataView(bytes).getUint32(0, true);
  return { doc: JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 4, long))), data: new Uint8Array(bytes, 4 + long) };
}
// Rows of n numbers, each what it differs by from the last, byte by byte.
export function rows(data, at, count, n, wide) {
  const out = wide === 2 ? new Uint16Array(count * n) : new Uint8Array(count * n);
  for (let c = 0; c < n; c += 1) {
    const low = at + c * count;
    const high = low + n * count;
    let v = 0;
    for (let i = 0; i < count; i += 1) out[i * n + c] = v = (v + data[low + i] + (wide === 2 ? data[high + i] << 8 : 0)) & (wide === 2 ? 0xffff : 0xff);
  }
  return out;
}
function leaning(q) {
  const out = new Float32Array((q.length / 2) * 3);
  for (let i = 0; i < q.length / 2; i += 1) {
    let x = (q[i * 2] - 128) / 127;
    let y = (q[i * 2 + 1] - 128) / 127;
    const z = 1 - Math.abs(x) - Math.abs(y);
    if (z < 0) [x, y] = [(1 - Math.abs(y)) * (x < 0 ? -1 : 1), (1 - Math.abs(x)) * (y < 0 ? -1 : 1)];
    const l = Math.hypot(x, y, z) || 1;
    out.set([x / l, y / l, z / l], i * 3);
  }
  return out;
}
// The triangles, told as a walk from one to the next across an open side (pack.py, walked, says the steps), and for each corner the three it is expected from.
export function walked(data, { corners, faces, walk, older, olds }) {
  const face = new Uint16Array(faces * 3);
  const around = new Uint16Array(corners * 3);
  const [from, to, behind, before, after, there] = [0, 1, 2, 3, 4, 5].map(() => new Int32Array(faces * 3));      // the sides
  const begins = new Int32Array(corners).fill(-1);                     // the newest side that begins at a corner
  const open = [];
  let [many, made, sides, step, old] = [0, 0, 0, walk, 0];
  const met = (a, b, c) => { around.set([a, b, c], many * 3); many += 1; return many - 1; };
  const side = (u, v, w, p, q) => {
    const k = sides;
    sides += 1;
    [from[k], to[k], behind[k], before[k], after[k], there[k]] = [u, v, w, p, q, 1];
    begins[u] = k;
    if (p >= 0) after[p] = k;
    if (q >= 0) before[q] = k;
    open.push(k);
    return k;
  };
  const back = () => { const b = data[older + old] + (data[older + olds + old] << 8); old += 1; return b; };
  while (made < faces) {
    while (open.length && !there[open[open.length - 1]]) open.pop();
    const s = data[step];
    step += 1;
    if (s === 6) {
      const [a, b, c] = [0, 1, 2].map(() => { const b_ = back(); const last = Math.max(0, many - 1); return b_ ? many - b_ : met(last, last, last); });
      face.set([a, b, c], made * 3);
      made += 1;
      const p = side(a, b, c, -1, -1);
      side(c, a, b, side(b, c, a, p, -1), p);
      continue;
    }
    const h = open.pop();
    if (!s) continue;
    const [u, v, p, q] = [from[h], to[h], before[h], after[h]];
    there[h] = 0;
    const w = s === 1 ? met(u, v, behind[h]) : s === 5 ? many - back() : s === 3 ? to[q] : from[p];
    face.set([v, u, w], made * 3);
    made += 1;
    if (s === 2 || s === 4) there[p] = 0;
    if (s === 3 || s === 4) there[q] = 0;
    if (s === 4) { after[before[p]] = after[q]; before[after[q]] = before[p]; }
    else if (s === 2) side(w, v, u, before[p], q);
    else if (s === 3) side(u, w, v, p, after[q]);
    else {
      const k = s === 5 && begins[w] >= 0 && there[begins[w]] ? begins[w] : -1;      // the rim is pinched in two there
      const last = k < 0 ? 0 : before[k];
      const one = side(u, w, v, p, k < 0 ? q : k);
      side(w, v, u, k < 0 ? one : last, q);
    }
  }
  return { face, around };
}
// Rows of n numbers, each what it differs by from what the corners round it lead one to expect: a + b - c of a place, a's own of anything else.
export function grown(data, at, count, n, wide, around, places) {
  const out = wide === 2 ? new Uint16Array(count * n) : new Uint8Array(count * n);
  for (let c = 0; c < n; c += 1) {
    const low = at + c * count;
    for (let i = 0; i < count; i += 1) {
      const z = data[low + i] + (wide === 2 ? data[low + n * count + i] << 8 : 0);
      const [a, b, d] = [around[i * 3], around[i * 3 + 1], around[i * 3 + 2]];
      const was = !i ? 0 : places ? out[a * n + c] + out[b * n + c] - out[d * n + c] : out[a * n + c];
      out[i * n + c] = was + (z & 1 ? -(z + 1) / 2 : z / 2);      // it wraps round at 16 bits, or 8
    }
  }
  return out;
}
const placed = (q, { step, start }) => Float32Array.from(q, (v, i) => v * step + start[i % 3]);

// ---- the tiles ----

const chance = (seed) => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function tile(w, h, high, strong) {
  const data = new Uint8Array(w * h * 4);
  const at = (x, y) => high[((y + h) % h) * w + ((x + w) % w)];
  for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) {
    const gx = (at(x + 1, y) - at(x - 1, y)) * strong;
    const gy = (at(x, y + 1) - at(x, y - 1)) * strong;
    const l = Math.hypot(gx, gy, 1);
    data.set([127.5 - 127.5 * (gx / l), 127.5 - 127.5 * (gy / l), Math.min(255, 255 * at(x, y)), 255], (y * w + x) * 4);
  }
  return { data, w, h };
}
// A weave: over(i, j), whether the end i lies over the pick j. Threads are round, spun, thick and thin, and each goes under where another goes over.
function weave(threads, each, over, seed) {
  const size = threads * each;
  const next = chance(seed);
  const waves = () => { const w = [1, 2, 3, 5].map((k) => [k, next() * 6.283, next() / Math.sqrt(k)]); return (t) => w.reduce((s, [k, p, a]) => s + a * Math.sin(6.283 * k * t + p), 0); };
  const make = () => Array.from({ length: threads }, () => ({ fat: 0.86 + 0.22 * next(), off: 0.16 * (next() - 0.5), way: waves(), tone: next(), twist: next() * 6.283 }));
  const [ends, picks] = [make(), make()];
  const high = new Float32Array(size * size);
  const one = (thread, u, v, t, up) => {                             // u: across it from its middle, half a thread is 0.5; v: along it, in threads
    const wide = 0.52 * thread.fat * (1 + 0.10 * thread.way(t));
    const x = (u - thread.off * 0.6 - 0.05 * thread.way(t * 1.0 + 0.37)) / wide;
    if (Math.abs(x) >= 1) return 0;
    const round = Math.sqrt(1 - x * x);
    const fibre = 0.055 * Math.sin((x * 1.6 + v * 1.9) * 6.283 + thread.twist) + 0.03 * Math.sin((x * 3.1 + v * 3.3) * 6.283 + 2 * thread.twist);      // it is spun to one side
    return Math.max(0, 0.18 + 0.44 * up + 0.34 * round + fibre * round + 0.05 * thread.tone);
  };
  for (let y = 0; y < size; y += 1) for (let x = 0; x < size; x += 1) {
    const [u, v] = [(x + 0.5) / each, (y + 0.5) / each];
    const [i, j] = [Math.floor(u), Math.floor(v)];
    let best = 0.05;
    for (const di of [-1, 0, 1]) {
      const n = (i + di + threads) % threads;
      const lift = (jj) => (over(n, (jj + threads) % threads) ? 1 : 0);
      const f = v - j - 0.5; const k = Math.abs(f); const o = lift(f < 0 ? j - 1 : j + 1);
      best = Math.max(best, one(ends[n], u - i - di - 0.5, v, v / threads, lift(j) * (1 - k) + ((lift(j) + o) / 2) * k * 1.0));
      const m = (j + di + threads) % threads;
      const lie = (ii) => (over((ii + threads) % threads, m) ? 0 : 1);
      const g = u - i - 0.5; const q = Math.abs(g); const p = lie(g < 0 ? i - 1 : i + 1);
      best = Math.max(best, one(picks[m], v - j - di - 0.5, u, u / threads, lie(i) * (1 - q) + ((lie(i) + p) / 2) * q * 1.0));
    }
    high[y * size + x] = best;
  }
  return tile(size, size, high, 2.1);
}
// Loose short fibres on fulled wool, some lying one way and some another: a tile five centimetres wide.
function nap(seed) {
  const size = 512;
  const next = chance(seed);
  const high = new Float32Array(size * size);
  for (let k = 0; k < 9000; k += 1) {
    let [x, y, way] = [next() * size, next() * size, next() * 6.283];
    const [long, bend, up] = [8 + 26 * next() ** 2, 0.09 * (next() - 0.5), 0.25 + 0.75 * next()];
    for (let t = 0; t < long; t += 0.8) {
      x += 0.8 * Math.cos(way);
      y += 0.8 * Math.sin(way);
      way += bend;
      const [i, j] = [Math.floor(x), Math.floor(y)];
      const tall = up * Math.sin((3.1416 * t) / long);
      for (let q = 0; q < 4; q += 1) {
        const [a, b] = [i + (q & 1), j + (q >> 1)];
        const at = ((b + size * 4) % size) * size + ((a + size * 4) % size);
        high[at] = Math.max(high[at], tall * (1 - Math.abs(x - a)) * (1 - Math.abs(y - b)));
      }
    }
  }
  return tile(size, size, high.map((v) => 0.12 + 0.88 * v), 1.8);
}
// Skin at a hand's breadth: small cells with creases between them, pores in some.
function pores(seed) {
  const size = 256;
  const many = 34;
  const next = chance(seed);
  const spot = Array.from({ length: many * many }, () => [next(), next(), next()]);
  const high = new Float32Array(size * size);
  for (let y = 0; y < size; y += 1) for (let x = 0; x < size; x += 1) {
    const [u, v] = [(x / size) * many, (y / size) * many];
    let [a, b, who] = [9, 9, 0];
    for (let j = -1; j < 2; j += 1) for (let i = -1; i < 2; i += 1) {
      const [p, q] = [Math.floor(u) + i, Math.floor(v) + j];
      const s = spot[((q + many) % many) * many + ((p + many) % many)];
      const d = Math.hypot(p + s[0] - u, q + s[1] - v);
      if (d < a) [b, a, who] = [a, d, s[2]]; else if (d < b) b = d;
    }
    high[y * size + x] = 0.5 + 0.40 * Math.min(1, (b - a) * 2.4) - (who > 0.72 ? 0.45 * Math.max(0, 1 - a * 3.2) : 0);
  }
  return tile(size, size, high, 0.9);
}
// Four locks side by side, each of many hairs that run together to a point: red, how light a hair is; green, how much of the spot is hair.
function hairs(seed) {
  const [w, h] = [256, 256];
  const next = chance(seed);
  const data = new Uint8Array(w * h * 4);
  const [tone, much] = [new Float32Array(w * h).fill(0.45), new Float32Array(w * h)];
  for (let k = 0; k < 4; k += 1) for (let n = 0; n < 38; n += 1) {
    const from = 5 + 54 * ((n + next()) / 38);
    const to = 32 + (from - 32) * (0.45 + 0.50 * next()) + 12 * (next() - 0.5);
    const [long, bow, p, light, fat] = [0.45 + 0.55 * next(), 9 * (next() - 0.5), next() * 6.283, next(), 0.55 + 0.65 * next()];
    for (let y = 0; y < h * long; y += 1) {
      const t = y / h;
      const x = k * 64 + from + (to - from) * t ** 1.25 + bow * Math.sin(3.14 * t) + 1.1 * Math.sin(t * 9 + p);
      const r = fat * (1 - 0.75 * (t / long) ** 3);
      for (let i = Math.floor(x - 2); i <= x + 2; i += 1) {
        const a = Math.min(1, Math.max(0, r + 0.5 - Math.abs(i + 0.5 - x))) * Math.min(1, y / 6 + 0.4);
        if (i < k * 64 + 1 || i >= k * 64 + 63 || a <= 0) continue;
        const at = y * w + i;
        tone[at] += (0.15 + 0.85 * light - tone[at]) * a;
        much[at] = Math.max(much[at], a);
      }
    }
  }
  for (let i = 0; i < w * h; i += 1) data.set([tone[i] * 255, much[i] * 255, 0, 255], i * 4);
  return { data, w, h };
}

// ---- the shapes ----

// Rounded: where a side of a triangle spans a bend it is given a corner in its middle, out where a round through both its ends would have it, so that
// his outline has no corners to be seen against what is behind him. It is worked out here and not sent. Corners at one spot go by one normal, or a seam opened.
const BENDS = 0.00025;      // how far out a middle has to be to be worth a corner, in metres
function rounded(THREE, g) {
  const old = Object.entries(g.attributes);
  const P = g.attributes.position.array;
  const n = P.length / 3;
  const face = g.index.array;
  const spots = new Map();
  const of = new Uint32Array(n);
  for (let i = 0; i < n; i += 1) {
    const key = P[i * 3] + ' ' + P[i * 3 + 1] + ' ' + P[i * 3 + 2];
    if (!spots.has(key)) spots.set(key, spots.size);
    of[i] = spots.get(key);
  }
  // which way each spot looks by the triangles round it; the edge of a lid or a nail, where they look all ways, is left as it is
  const lean = new Float32Array(spots.size * 3);
  const round = new Float32Array(spots.size);
  const [p, q, r] = [0, 1, 2].map(() => new THREE.Vector3());
  for (let t = 0; t < face.length; t += 3) {
    p.fromArray(P, face[t] * 3);
    q.fromArray(P, face[t + 1] * 3).sub(p);
    r.fromArray(P, face[t + 2] * 3).sub(p);
    q.cross(r);
    const much = q.length();
    for (let c = 0; c < 3; c += 1) { const s = of[face[t + c]]; lean[s * 3] += q.x; lean[s * 3 + 1] += q.y; lean[s * 3 + 2] += q.z; round[s] += much; }
  }
  for (let s = 0; s < round.length; s += 1) round[s] = Math.hypot(lean[s * 3], lean[s * 3 + 1], lean[s * 3 + 2]) > 0.80 * round[s] ? 1 : 0;
  // and then the way it was sent with, which is the body's own from before it was thinned
  lean.fill(0);
  for (let i = 0; i < n; i += 1) for (let c = 0; c < 3; c += 1) lean[of[i] * 3 + c] += g.attributes.normal.array[i * 3 + c];
  for (let s = 0; s < lean.length; s += 3) { const l = Math.hypot(lean[s], lean[s + 1], lean[s + 2]) || 1; for (let c = 0; c < 3; c += 1) lean[s + c] /= l; }
  const made = Object.fromEntries(old.map(([name]) => [name, []]));
  const middles = new Map();
  let many = n;
  const middle = (i, j) => {
    const [a, b] = i < j ? [i, j] : [j, i];
    const key = a * n + b;
    if (middles.has(key)) return middles.get(key);
    const e = [0, 1, 2].map((c) => P[b * 3 + c] - P[a * 3 + c]);
    const [u, v] = [of[a] * 3, of[b] * 3];
    const [x, y] = [u, v].map((s) => e[0] * lean[s] + e[1] * lean[s + 1] + e[2] * lean[s + 2]);
    const out = [0, 1, 2].map((c) => (y * lean[v + c] - x * lean[u + c]) / 8);
    const [far, long] = [Math.hypot(...out), Math.hypot(...e)];
    let at = -1;
    if (far > BENDS && round[of[a]] && round[of[b]]) {
      const k = Math.min(1, (0.07 * long) / far);
      at = many;
      many += 1;
      for (const [name, { array, itemSize }] of old) {
        if (name === 'nfWho' || name === 'nfMuch') continue;
        for (let c = 0; c < itemSize; c += 1) made[name].push((array[a * itemSize + c] + array[b * itemSize + c]) / 2 + (name === 'position' ? out[c] * k : 0));
      }
      const t = made.normal.length - 3;
      const l = Math.hypot(made.normal[t], made.normal[t + 1], made.normal[t + 2]) || 1;
      for (let c = 0; c < 3; c += 1) made.normal[t + c] /= l;
      // the four bones that have most of the two of them
      const who = new Map();
      for (const q of [a, b]) for (let c = 0; c < 4; c += 1) { const bone = g.attributes.nfWho.array[q * 4 + c]; who.set(bone, (who.get(bone) ?? 0) + g.attributes.nfMuch.array[q * 4 + c]); }
      const best = [...who].sort((p, q) => q[1] - p[1] || p[0] - q[0]).slice(0, 4);
      const sum = best.reduce((s, [, w]) => s + w, 0);
      for (let c = 0; c < 4; c += 1) { made.nfWho.push(best[c]?.[0] ?? 0); made.nfMuch.push(best[c] ? (best[c][1] / sum) * 255 : 0); }
    }
    middles.set(key, at);
    return at;
  };
  const I = [];
  for (let t = 0; t < face.length; t += 3) {
    let [a, b, c] = face.subarray(t, t + 3);
    let [x, y, z] = [middle(a, b), middle(b, c), middle(c, a)];
    const cuts = (x >= 0) + (y >= 0) + (z >= 0);
    // turned until the sides that are cut come first
    while ((cuts === 1 && x < 0) || (cuts === 2 && z >= 0)) [a, b, c, x, y, z] = [b, c, a, y, z, x];
    if (cuts === 0) I.push(a, b, c);
    else if (cuts === 1) I.push(a, x, c, x, b, c);
    else if (cuts === 2) I.push(x, b, y, a, x, y, a, y, c);
    else I.push(a, x, z, x, b, y, z, y, c, x, y, z);
  }
  const whole = new THREE.BufferGeometry();
  for (const [name, { array, itemSize, normalized }] of old) {
    const all = new array.constructor(many * itemSize);
    all.set(array);
    all.set(made[name], array.length);
    whole.setAttribute(name, new THREE.BufferAttribute(all, itemSize, normalized));
  }
  whole.setIndex(I);
  return whole;
}

// Which way each corner of the cloths looks, from the triangles round its spot. Those that turn more than 60 degrees from its own are left out: that is an edge of leather or bronze.
function facing(P, face) {
  const n = P.length / 3;
  const own = new Float32Array(n * 3);
  for (let t = 0; t < face.length; t += 3) {
    const [a, b, c] = [face[t] * 3, face[t + 1] * 3, face[t + 2] * 3];
    const [ux, uy, uz, vx, vy, vz] = [P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2], P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]];
    const [x, y, z] = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx];
    for (const k of [a, b, c]) { own[k] += x; own[k + 1] += y; own[k + 2] += z; }
  }
  const spots = new Map();
  for (let i = 0; i < n; i += 1) {
    const key = P[i * 3] + ' ' + P[i * 3 + 1] + ' ' + P[i * 3 + 2];
    if (spots.has(key)) spots.get(key).push(i * 3); else spots.set(key, [i * 3]);
  }
  const out = new Float32Array(n * 3);
  const long = (A, i) => Math.hypot(A[i], A[i + 1], A[i + 2]) || 1;
  for (const all of spots.values()) for (const i of all) {
    for (const j of all) {
      const same = own[i] * own[j] + own[i + 1] * own[j + 1] + own[i + 2] * own[j + 2];
      if (i === j || same > 0.5 * long(own, i) * long(own, j)) for (let c = 0; c < 3; c += 1) out[i + c] += own[j + c];
    }
    const l = long(out, i);
    for (let c = 0; c < 3; c += 1) out[i + c] /= l;
  }
  return out;
}

// The cords along the tunic's edges and the mantle's fringe, spun round the lines they were sent as, and put to the cloths they hang from.
function spun(THREE, g, { doc, data }) {
  const L = doc.lines;
  if (!L) return g;                                                    // no cords and no fringe
  const row = (at, n, wide) => rows(data, at, L.points, n, wide);
  const [P, fat, who, much, sort, give] = [placed(row(L.place, 3, 2), doc), row(L.fat, 1, 1), row(L.who, 4, 1), row(L.much, 4, 1), row(L.sort, 2, 1), row(L.give, 3, 2)];
  const more = { position: [], normal: [], nfAt: [], nfWho: [], nfMuch: [], nfSort: [], nfGive: [] };
  const face = [...g.index.array];
  const first = g.attributes.position.count;
  const [p, way, a, b, ring] = [0, 1, 2, 3, 4].map(() => new THREE.Vector3());
  let at = 0;
  let many = first;
  for (const [points, sides, kind, u0, u1] of L.each) {
    const [v0, dv] = L.across[kind];
    a.set(0.3, 0.9, 0.2);
    for (let i = 0; i < points; i += 1) {
      const k = at + i;
      const [before, after] = [at + Math.max(0, i - 1), at + Math.min(points - 1, i + 1)];
      way.fromArray(P, after * 3).sub(p.fromArray(P, before * 3)).normalize();
      p.fromArray(P, k * 3);
      if (!i) a.cross(way);
      a.addScaledVector(way, -a.dot(way)).normalize();
      b.crossVectors(way, a);
      for (let s = 0; s <= sides; s += 1) {
        const t = (s / sides) * 2 * Math.PI;
        ring.copy(a).multiplyScalar(Math.cos(t)).addScaledVector(b, Math.sin(t));
        more.normal.push(...ring);
        more.position.push(...ring.multiplyScalar(fat[k] * 0.00002).add(p));
        more.nfAt.push((u0 + ((u1 - u0) * i) / (points - 1)) * 65535, (v0 + (dv * s) / sides) * 65535);
        for (let c = 0; c < 4; c += 1) { more.nfWho.push(who[k * 4 + c]); more.nfMuch.push(much[k * 4 + c]); }
        more.nfSort.push(sort[k * 2], sort[k * 2 + 1] / 31);
        for (let c = 0; c < 3; c += 1) more.nfGive.push((give[k * 3 + c] - 32768) * 0.0005);
        const q = many + i * (sides + 1) + s;
        if (i && s) face.push(q - sides - 2, q - sides - 1, q, q - sides - 2, q, q - 1);
      }
    }
    for (const [i, turn] of [[0, 1], [points - 1, 0]]) {               // its two ends are shut
      const q = many + i * (sides + 1);
      for (let s = 2; s < sides; s += 1) face.push(q, q + s - turn, q + s - 1 + turn);
    }
    many += points * (sides + 1);
    at += points;
  }
  const whole = new THREE.BufferGeometry();
  for (const [name, { array, itemSize, normalized }] of Object.entries(g.attributes)) {
    const all = new array.constructor(many * itemSize);
    all.set(array);
    all.set(more[name], array.length);
    whole.setAttribute(name, new THREE.BufferAttribute(all, itemSize, normalized));
  }
  whole.setIndex(face);
  return whole;
}

// The corners laid down as they are asked for, so that the card finds those of one triangle beside each other.
function inOrder(THREE, g) {
  const I = g.index.array;
  const n = g.attributes.position.count;
  const to = new Uint32Array(n).fill(n);
  let many = 0;
  for (let i = 0; i < I.length; i += 1) { if (to[I[i]] === n) { to[I[i]] = many; many += 1; } I[i] = to[I[i]]; }
  for (const [name, { array, itemSize, normalized }] of Object.entries(g.attributes)) {
    const out = new array.constructor(many * itemSize);
    for (let i = 0; i < n; i += 1) if (to[i] < n) for (let c = 0; c < itemSize; c += 1) out[to[i] * itemSize + c] = array[i * itemSize + c];
    g.setAttribute(name, new THREE.BufferAttribute(out, itemSize, normalized));
  }
  return g;
}

// The triangles of a cloth or a skin one beside another (Sander, Nehab and Barczak 2007): a corner that the card has just worked out is not worked out again for the next triangle it is in.
const KEPT = 16;      // corners a card remembers, at the least
function besides(THREE, g) {
  const I = g.index.array;
  const n = g.attributes.position.count;
  const from = new Uint32Array(n + 1);
  for (const i of I) from[i + 1] += 1;
  for (let i = 0; i < n; i += 1) from[i + 1] += from[i];
  const [left, fill] = [Uint32Array.from({ length: n }, (_, i) => from[i + 1] - from[i]), from.slice(0, n)];
  const at = new Uint32Array(I.length);
  for (let k = 0; k < I.length; k += 1) { at[fill[I[k]]] = (k / 3) | 0; fill[I[k]] += 1; }
  const [when, done, out] = [new Int32Array(n).fill(-KEPT - 1), new Uint8Array(I.length / 3), new (n < 65536 ? Uint16Array : Uint32Array)(I.length)];      // half the bytes to fetch where they do
  const back = [];
  let [now, filled, next, one] = [0, 0, 0, 0];
  while (one >= 0) {
    const round = [];
    for (let k = from[one]; k < from[one + 1]; k += 1) {
      const t = at[k];
      if (done[t]) continue;
      done[t] = 1;
      for (let c = 0; c < 3; c += 1) {
        const i = I[t * 3 + c];
        out[filled] = i;
        filled += 1;
        round.push(i);
        back.push(i);
        left[i] -= 1;
        if (now - when[i] > KEPT) { when[i] = now; now += 1; }
      }
    }
    let best = -1;
    one = -1;
    for (const i of round) if (left[i]) { const age = now - when[i]; const worth = age + 2 * left[i] <= KEPT ? age : 0; if (worth > best) [best, one] = [worth, i]; }
    while (one < 0 && back.length) { const i = back.pop(); if (left[i]) one = i; }
    while (one < 0 && next < n) { if (left[next]) one = next; next += 1; }
  }
  g.setIndex(new THREE.BufferAttribute(out, 1));
  return inOrder(THREE, g);
}

// The same triangles for who asks only where they are, the look for depth and the sun's: corners in one place that go with the same bones are one.
function bare(g) {
  const list = ['position', 'nfWho', 'nfMuch', 'nfGive'].map((name) => g.attributes[name]).filter(Boolean);
  const met = new Map();
  const same = Uint32Array.from({ length: g.attributes.position.count }, (_, i) => {
    let key = '';
    for (const { array, itemSize } of list) for (let c = 0; c < itemSize; c += 1) key += array[i * itemSize + c] + ' ';
    if (!met.has(key)) met.set(key, i);
    return met.get(key);
  });
  return g.index.array.map((i) => same[i]);
}

// How big a ball has room in their head, { at, r }: what is behind it is behind their skin (CORNERS). Held against every triangle of the skin, the mouth's inside and the eyes too.
function skullOf(THREE, { attributes: { position, nfWho, nfMuch }, index }, bone) {
  const P = position.array;
  const [lo, hi, p] = [new THREE.Vector3(9, 9, 9), new THREE.Vector3(-9, -9, -9), new THREE.Vector3()];
  for (let i = 0; i < position.count; i += 1) { let much = 0; for (let c = 0; c < 4; c += 1) if (nfWho.array[i * 4 + c] === bone) much += nfMuch.array[i * 4 + c]; if (much > 250) { p.fromArray(P, i * 3); lo.min(p); hi.max(p); } }
  const best = { at: lo.clone().add(hi).multiplyScalar(0.5), r: 0 };
  if (hi.x < lo.x) return { at: [0, 0, 0], r: 0 };
  const near = [];
  for (let t = 0; t < index.count; t += 3) {
    const three = [0, 1, 2].map((c) => index.array[t + c] * 3);
    if (Math.hypot(P[three[0]] - best.at.x, P[three[0] + 1] - best.at.y, P[three[0] + 2] - best.at.z) > 0.25) continue;
    near.push([...three, Math.max(...three.map((a, c) => { const b = three[(c + 1) % 3]; return (P[a] - P[b]) ** 2 + (P[a + 1] - P[b + 1]) ** 2 + (P[a + 2] - P[b + 2]) ** 2; })) / 3]);
  }
  // no spot of a triangle is further from the nearest of its corners than its longest side by the root of three
  const room = ({ x, y, z }) => { let least = 1; for (const [a, b, c, off] of near) for (const k of [a, b, c]) least = Math.min(least, (P[k] - x) ** 2 + (P[k + 1] - y) ** 2 + (P[k + 2] - z) ** 2 - off); return Math.sqrt(Math.max(0, least)); };
  best.r = room(best.at);
  for (let go = 0.02; go > 0.002; go /= 2) for (let more = true; more;) {
    more = false;
    for (const way of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) { p.set(...way).multiplyScalar(go).add(best.at); const r = room(p); if (r > best.r + 1e-4) { best.at.copy(p); best.r = r; more = true; } }
  }
  return { at: best.at.toArray(), r: best.r };
}

// What grows round each guide that is sent, by what it is of: flat locks that fill the depth, and single hairs over them: how many, in how many steps, how far round
// the guide (of its width) and how much longer or shorter; how thick in mm; how it waves, of its length; and its tones, 0 dark, 1 white.
const GROWN = [
  { flat: 1, hairs: 9, steps: 3, wide: 1.7, long: [0.55, 1.35], fat: 0.12, wave: 0.075, tone: [0.70, 1.0], odd: 0.07 },      // beard
  { flat: 1, hairs: 11, steps: 3, wide: 1.6, long: [0.60, 1.30], fat: 0.115, wave: 0.060, tone: [0.66, 1.0], odd: 0.07 },      // moustache
  { flat: 1, hairs: 10, steps: 3, wide: 1.7, long: [0.60, 1.40], fat: 0.08, wave: 0.060, tone: [0.72, 1.0], odd: 0.05 },      // round the back
  { flat: 0, hairs: 4, steps: 4, wide: 1.6, long: [0.45, 1.25], fat: 0.10, wave: 0.080, tone: [0.55, 1.0], odd: 0.22 },       // brows
  { flat: 0, hairs: 2, steps: 3, wide: 1.0, long: [0.70, 1.10], fat: 0.07, wave: 0.0, tone: [0.03, 0.22], odd: 0 },           // lashes
  { flat: 0, hairs: 3, steps: 2, wide: 1.6, long: [0.55, 1.15], fat: 0.055, wave: 0.050, tone: [0.18, 0.62], odd: 0.2 },      // arms
];
// Its darkest, its middle and its lightest colour, where a file brings none: white hair with some dark in it, which in shade is grey.
export const DYES = [[0.050, 0.034, 0.024], [0.36, 0.30, 0.235], [1.0, 0.93, 0.80]];
function grownHair(THREE, { doc, data }) {
  const { locks, grown: kinds = GROWN } = doc.hair;                    // whose hair is not the old man's brings its own table (near/hair.py)
  const ends = placed(rows(data, doc.hair.ends, locks, 9, 2), doc);
  const [side, up, sort, who] = [leaning(rows(data, doc.hair.side, locks, 2, 1)), leaning(rows(data, doc.hair.up, locks, 2, 1)), rows(data, doc.hair.sort, locks, 2, 1), rows(data, doc.hair.who, locks, 1, 1)];
  // a lock told in several guides: the rest of its second number says how deep in the hair each lies, 1 to 3, for such a one has no root of its own to be dark at; and 32 more, that it is the last of its lock
  const deep = (k) => (sort[k * 2 + 1] >> 3) & 3;
  const last = (k) => sort[k * 2 + 1] > 31;
  const kind = (k) => sort[k * 2 + 1] & 7;
  const thick = (k) => sort[k * 2] > (kind(k) === 2 ? (deep(k) ? 60 : 85) : 55);      // where hair begins it is thin, and only single
  let [corners, many] = [0, 0];
  for (let k = 0; k < locks; k += 1) { const s = kinds[kind(k)]; const flats = thick(k) ? s.flat : 0; const [u_, v_] = s.grid ?? [5, 3]; corners += flats * u_ * v_ + s.hairs * (s.steps + 1) * 2; many += flats * (u_ - 1) * (v_ - 1) * 6 + s.hairs * s.steps * 6; }
  const [P, N, D] = [0, 1, 2].map(() => new Float32Array(corners * 3));
  const [A, S] = [0, 1].map(() => new Float32Array(corners * 2));
  const fat = new Float32Array(corners);
  const whose = new Uint8Array(corners * 4);
  const step = new Float32Array(corners);                              // how far off the next spots of the same hair or lock are, at most
  const [flat, hairs] = [[], []];
  const next = chance(99);
  const some = ([lo, hi]) => lo + (hi - lo) * next();
  const [p, d, s, u, a, b, c, e, f] = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(() => new THREE.Vector3());
  let at = 0;
  const put = (x, t, lane, tone, wide, bone) => {
    p.toArray(P, at * 3);
    d.toArray(D, at * 3);
    A.set([x, t], at * 2);
    S.set([lane, tone], at * 2);
    fat[at] = wide;
    whose[at * 4] = bone;
    at += 1;
  };
  const steps = (from, row) => {
    for (let i = from; i < at; i += 1) for (let j = Math.max(from, i - 2 * row); j < i; j += 1) { const far = Math.hypot(P[i * 3] - P[j * 3], P[i * 3 + 1] - P[j * 3 + 1], P[i * 3 + 2] - P[j * 3 + 2]); step[i] = Math.max(step[i], far); step[j] = Math.max(step[j], far); }
  };
  const bow = (t) => { p.copy(a).multiplyScalar((1 - t) ** 2).addScaledVector(b, 2 * t * (1 - t)).addScaledVector(c, t * t); d.copy(b).sub(a).multiplyScalar(1 - t).addScaledVector(c, t).addScaledVector(b, -t).normalize(); };
  for (let k = 0; k < locks; k += 1) {
    const how = kinds[kind(k)];
    const [level, end] = [deep(k), last(k)];
    const wide = sort[k * 2] / 10000;
    s.fromArray(side, k * 3);
    u.fromArray(up, k * 3);
    const guide = [0, 3, 6].map((o) => new THREE.Vector3().fromArray(ends, k * 9 + o));
    const long = guide[2].distanceTo(guide[0]);
    for (let n = 0; n < (thick(k) ? how.flat : 0); n += 1) {
      const from = at;
      [a, b, c].forEach((v, i) => v.copy(guide[i]).addScaledVector(u, -0.0012 * i));
      const [lane, tone] = [Math.floor(next() * 4) / 4 + 0.01, next()];
      // grid, hue: a light file's flat locks (light.mjs) are of fewer corners, and each has the tone of the hairs it stands for
      const [rows_, across] = how.grid ?? [5, 3];
      for (let i = 0; i < rows_; i += 1) for (let j = 0; j < across; j += 1) {
        const [t, x] = [i / (rows_ - 1), j / (across - 1) - 0.5];
        bow(t);
        p.addScaledVector(s, x * wide * 1.15).addScaledVector(u, -Math.abs(x) * wide * 0.45);
        e.copy(u).addScaledVector(s, x * 0.45).addScaledVector(d, 0.2).normalize().toArray(N, at * 3);
        if (i && j) flat.push(at - across - 1, at - across, at - 1, at - 1, at - across, at);
        put(x + 0.5, level ? (end ? 0.12 + 0.86 * t : 0.06 + 0.5 * t) : t, lane, how.hue ? -how.hue : tone + 2 * level, 0, who[k]);
      }
      steps(from, across);
    }
    for (let n = 0; n < how.hairs; n += 1) {
      const [x, y, more] = [(next() - 0.5) * wide * how.wide, (next() - 0.5) * wide * 0.7, some(how.long)];
      const stray = (next() < 0.12 ? 0.55 : 0.16) * (how.stray ?? 1);                       // one in eight goes its own way
      a.copy(guide[0]);
      d.copy(guide[1]).sub(guide[0]).normalize();
      a.addScaledVector(s, x).addScaledVector(d, y);
      e.set(next() - 0.5, next() - 0.5, next() - 0.5).multiplyScalar(long * stray);
      f.set(next() - 0.5, next() - 0.5, next() - 0.5).multiplyScalar(long * stray * 1.6);
      if (e.dot(u) < 0) e.addScaledVector(u, -e.dot(u));
      if (f.dot(u) < 0) f.addScaledVector(u, -f.dot(u));
      b.copy(guide[1]).sub(guide[0]).multiplyScalar(more).addScaledVector(s, level ? 0 : -x * 0.25).add(e).add(a);
      c.copy(guide[2]).sub(guide[0]).multiplyScalar(more).addScaledVector(s, level && !end ? -x * 0.08 : -x * 0.65).add(f).add(a);
      const [turn, over] = [next() * 6.283, 3 + 5 * next()];
      const tone = next() < how.odd ? 0.10 + 0.4 * next() : some(how.tone);
      const mine = [];
      const from = at;
      for (let i = 0; i <= how.steps; i += 1) {
        const t = i / how.steps;
        bow(t);
        p.addScaledVector(s, Math.sin(turn + over * t) * how.wave * long * t).addScaledVector(u, Math.cos(turn * 1.7 + over * t) * how.wave * 0.7 * long * t);
        for (const j of [0, 1]) {
          e.copy(u).addScaledVector(s, 0.5 * Math.sin(turn)).normalize().toArray(N, at * 3);
          if (i && j) mine.push(at - 3, at - 2, at - 1, at - 1, at - 2, at);
          put(j, level ? (end ? 0.3 + 0.7 * t : 0.15 + 0.3 * t) : t, 2 + kind(k), tone + 2 * level, how.fat / 1000, who[k]);
        }
      }
      steps(from, 2);
      hairs.push(mine);
    }
  }
  // the single hairs in no order, so that the first half of them is a thinner beard and not half a one
  for (let i = hairs.length - 1; i > 0; i -= 1) { const j = Math.floor(next() * (i + 1)); [hairs[i], hairs[j]] = [hairs[j], hairs[i]]; }
  const face = new Uint32Array(many);
  face.set(flat);
  let filled = flat.length;
  for (const h of hairs) { face.set(h, filled); filled += h.length; }
  const h = new THREE.BufferGeometry();
  for (const [name, array, size] of [['position', P, 3], ['normal', N, 3], ['nfWay', D, 3], ['nfAt', A, 2], ['nfSort', S, 2], ['nfFat', fat, 1], ['nfStep', step, 1]]) h.setAttribute(name, new THREE.BufferAttribute(array, size));
  h.setAttribute('nfWho', new THREE.BufferAttribute(whose, 4));
  h.setIndex(new THREE.BufferAttribute(face, 1));
  inOrder(THREE, h);
  h.addGroup(0, flat.length, 0);
  h.addGroup(flat.length, many - flat.length, 1);
  h.userData = { flat: flat.length, all: many };
  return h;
}

// doc.light: the light version (world-models/town/near/light.mjs), which is as it is sent. bare: without the corners that are only made here, for the scripts.
export function shapes(THREE, { doc, data }, bare_ = doc.light) {
  const out = {};
  for (const m of doc.meshes) {
    const g = new THREE.BufferGeometry();
    const n = m.corners;
    const { face, around } = walked(data, m);
    g.setAttribute('position', new THREE.BufferAttribute(placed(grown(data, m.place, n, 3, 2, around, true), doc), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(m.lean === undefined ? facing(g.attributes.position.array, face) : leaning(grown(data, m.lean, n, 2, 1, around)), 3));
    g.setAttribute('nfAt', new THREE.BufferAttribute(grown(data, m.spot, n, 2, 2, around, true).map((v) => (v * 65535) / 8191), 2, true));
    g.setAttribute('nfWho', new THREE.BufferAttribute(grown(data, m.who, n, 4, 1, around), 4));
    g.setAttribute('nfMuch', new THREE.BufferAttribute(grown(data, m.much, n, 4, 1, around), 4, true));
    g.setAttribute('nfSort', new THREE.BufferAttribute(Float32Array.from(grown(data, m.sort, n, 2, 1, around), (v, i) => (i % 2 ? v / 31 : v)), 2));
    g.setIndex(new THREE.BufferAttribute(face, 1));
    if (m.gives) {
      const far = new Float32Array(n * 3);
      const which = rows(data, m.which, m.gives, 1, 2);
      rows(data, m.give, m.gives, 3, 2).forEach((v, i) => { far[which[(i / 3) | 0] * 3 + (i % 3)] = (v - 32768) * 0.0005; });
      g.setAttribute('nfGive', new THREE.BufferAttribute(far, 3));
    }
    out[m.name] = besides(THREE, m.name === 'skin' ? (bare_ ? g : rounded(THREE, g)) : spun(THREE, g, { doc, data }));      // thin things with sharp edges, his belt and his hems, are only crumpled by it
  }
  out.hair = grownHair(THREE, { doc, data });
  for (const g of [out.cloth, out.skin]) g.userData.spots = bare(g);
  out.skin.userData.skull = skullOf(THREE, out.skin, doc.bones.findIndex(([b]) => b === 'head'));
  return out;
}

// What everybody uses, each { data, w, h }.
export const tiles = () => ({ tabby: weave(32, 8, (i, j) => (i + j) % 2 === 0, 5), twill: weave(32, 8, (i, j) => (i + j) % 4 < 2, 17), fluff: nap(23), pores: pores(3), hairs: hairs(41) });
