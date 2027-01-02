// Somebody drawn in full takes the place of the plain figure without anybody seeing it: their body first lies on the plain one, corner for corner, comes in over it, and then grows into its own shape while the plain
// one sinks into it (near.js). Where each corner lies, and where each of the plain one's sinks to, is worked out here once, from the two shapes alone: nothing of it is sent. In near-worker.js, beside the page.
//
//   lay(near, plain)   near: { cloth, skin, hair }, each { position, index, normal, bone } in the pose they hold, bone: which each corner goes with most; hair without an index
//                      plain: { position, part, index, pose }, its corners as they were made, the bone of each, and how each bone stands in that same pose, sixteen numbers each
//                      limbs: for each bone, which part of a body it is (limbOf())
//                      -> { lies: { cloth, skin, hair }: from each corner to where it lies, in UNIT, four numbers each: the way there, and 1 for one that goes late;
//                           sinks: for each of the plain one's corners where it goes, as position has it }
export const UNIT = 0.0005;                                            // metres: an Int16 reaches sixteen
const CELL = 0.03;
const SPACED = 0.008;                                                  // the plain one's surface is known by spots so far apart,
const CLOSE = 0.08;                                                    // and whoever finds none nearer than this on their own limb lies with the corners beside them
const PRESSED = [0.02, 0.05];                                          // cloth over cloth and cloth over skin keep their order where they lie: the further off the plain surface they stand the further they lie, but never so far as the first; half of it from the second
const UNDER = 0.003;                                                   // so far under the other's surface the plain one sinks

// trunk and legs are one: a skirt hangs from the hips over both knees
export const limbOf = (name) => (/^(head|neck)/.test(name) ? 1 : /^(upperarm|forearm|hand)\.L/.test(name) ? 2 : /^(upperarm|forearm|hand)\.R/.test(name) ? 3 : 0);

// Spots by the cell they are in, for asking which is nearest. limb: of each, a number; a spot is found by who is of the same one, or by all where either is ANY.
function near(P, limb) {
  const n = P.length / 3;
  const low = [Infinity, Infinity, Infinity];
  const high = [-Infinity, -Infinity, -Infinity];
  for (let i = 0; i < n; i += 1) for (let c = 0; c < 3; c += 1) { const v = P[i * 3 + c]; if (v < low[c]) low[c] = v; if (v > high[c]) high[c] = v; }
  const [w, h, d] = [0, 1, 2].map((c) => Math.floor((high[c] - low[c]) / CELL) + 1);
  const cell = (i) => Math.floor((P[i * 3] - low[0]) / CELL) + w * (Math.floor((P[i * 3 + 1] - low[1]) / CELL) + h * Math.floor((P[i * 3 + 2] - low[2]) / CELL));
  const first = new Uint32Array(w * h * d + 1);
  for (let i = 0; i < n; i += 1) first[cell(i) + 1] += 1;
  for (let k = 0; k < first.length - 1; k += 1) first[k + 1] += first[k];
  const put = first.slice();
  const list = new Uint32Array(n);
  for (let i = 0; i < n; i += 1) { const k = cell(i); list[put[k]] = i; put[k] += 1; }
  const found = { i: -1, far: Infinity };
  const all = (x, y, z, its, reach, each) => {
    const [a0, a1, b0, b1, c0, c1] = [x - reach - low[0], x + reach - low[0], y - reach - low[1], y + reach - low[1], z - reach - low[2], z + reach - low[2]].map((v) => Math.floor(v / CELL));
    for (let c = Math.max(0, c0); c <= Math.min(d - 1, c1); c += 1) for (let b = Math.max(0, b0); b <= Math.min(h - 1, b1); b += 1) for (let a = Math.max(0, a0); a <= Math.min(w - 1, a1); a += 1) {
      const k = a + w * (b + h * c);
      for (let q = first[k]; q < first[k + 1]; q += 1) { const i = list[q]; if (its === limb[i] && (P[i * 3] - x) ** 2 + (P[i * 3 + 1] - y) ** 2 + (P[i * 3 + 2] - z) ** 2 <= reach * reach) each(i); }
    }
  };
  return Object.assign((x, y, z, its, reach) => {
    const at = [Math.floor((x - low[0]) / CELL), Math.floor((y - low[1]) / CELL), Math.floor((z - low[2]) / CELL)];
    let least = reach * reach;
    found.i = -1;
    for (let r = 0; r * CELL <= reach + CELL; r += 1) {
      if (r > 1 && ((r - 1) * CELL) ** 2 > least) break;
      for (let c = Math.max(0, at[2] - r); c <= Math.min(d - 1, at[2] + r); c += 1) for (let b = Math.max(0, at[1] - r); b <= Math.min(h - 1, at[1] + r); b += 1) {
        const rim = Math.abs(c - at[2]) === r || Math.abs(b - at[1]) === r;      // only the shell of this size: what is in it was asked before
        for (let a = at[0] - r; a <= at[0] + r; a += rim || r === 0 ? 1 : 2 * r) {
          if (a < 0 || a >= w) continue;
          const k = a + w * (b + h * c);
          for (let q = first[k]; q < first[k + 1]; q += 1) {
            const i = list[q];
            if (its !== limb[i]) continue;
            const e = (P[i * 3] - x) ** 2 + (P[i * 3 + 1] - y) ** 2 + (P[i * 3 + 2] - z) ** 2;
            if (e < least) { least = e; found.i = i; }
          }
        }
      }
    }
    found.far = Math.sqrt(least);
    return found;
  }, { all });
}

// A surface as spots so far apart, each with the limb of its triangle and the way that looks.
function spotted(P, I, limbOfCorner) {
  const [out, limb, way, of] = [[], [], [], []];
  for (let t = 0; t < I.length; t += 3) {
    const [a, b, c] = [I[t] * 3, I[t + 1] * 3, I[t + 2] * 3];
    const [ux, uy, uz, vx, vy, vz] = [P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2], P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]];
    const [nx, ny, nz] = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx];
    const l = Math.hypot(nx, ny, nz);
    if (!(l > 1e-9)) continue;
    const many = Math.max(1, Math.ceil(l / 2 / (SPACED * SPACED)));
    for (let k = 0; k < many; k += 1) {
      let [u, v] = many === 1 ? [1 / 3, 1 / 3] : [(k * 0.7548777 + 0.5) % 1, (k * 0.5698403 + 0.5) % 1];
      if (u + v > 1) [u, v] = [1 - u, 1 - v];
      out.push(P[a] + ux * u + vx * v, P[a + 1] + uy * u + vy * v, P[a + 2] + uz * u + vz * v);
      limb.push(limbOfCorner(I[t]));
      way.push(nx / l, ny / l, nz / l);
      of.push(t, u, v);
    }
  }
  return { P: Float32Array.from(out), limb: Uint8Array.from(limb), way: Float32Array.from(way), of: Float32Array.from(of) };
}

// How each bone stands in the pose somebody was made in (doc.bones, doc.pose), sixteen numbers each, as near.js heldBack() has it before it is turned back. turns: the plain figure's bones as they are this moment, whose
// last few lie between two others and are in no list (figures.js JOINTS): they are taken as they stand to the chest. And the limb of each.
const BETWEEN = [2, 2, 2, 3, 3, 3, 2, 2, 3, 3];
const times = (a, i, b, j, out, k) => { for (let c = 0; c < 4; c += 1) for (let r = 0; r < 4; r += 1) out[k + c * 4 + r] = a[i + r] * b[j + c * 4] + a[i + 4 + r] * b[j + c * 4 + 1] + a[i + 8 + r] * b[j + c * 4 + 2] + a[i + 12 + r] * b[j + c * 4 + 3]; };
export function standing({ bones, pose }, turns) {
  const many = turns.length / 16;
  const all = new Float32Array(many * 16);
  const own = new Float32Array(16);
  bones.forEach(([name, up, at], i) => {
    const [x, y, z] = (pose[name] ?? [0, 0, 0]).map((v) => (v * Math.PI) / 180);
    const [a, b, c, d, e, f] = [Math.cos(x), Math.sin(x), Math.cos(y), Math.sin(y), Math.cos(z), Math.sin(z)];
    own.set([c * e, c * f, -d, 0, b * d * e - a * f, b * d * f + a * e, b * c, 0, a * d * e + b * f, a * d * f - b * e, a * c, 0, 0, 0, 0, 1]);      // about z, y and x
    for (let r = 0; r < 3; r += 1) own[12 + r] = at[r] - own[r] * at[0] - own[4 + r] * at[1] - own[8 + r] * at[2];
    if (up < 0) all.set(own, i * 16); else times(all, up * 16, own, 0, all, i * 16);
  });
  const limbs = Uint8Array.from({ length: many }, (_, i) => (i < bones.length ? limbOf(bones[i][0]) : BETWEEN[i - bones.length] ?? 0));
  const chest = bones.findIndex(([name]) => name === 'chest');
  if (chest >= 0) {
    const [t, still] = [turns.subarray(chest * 16, chest * 16 + 16), new Float32Array(16)];
    const to = new Float32Array(16);                                    // the chest as it is now, turned back
    for (let r = 0; r < 3; r += 1) for (let k = 0; k < 3; k += 1) to[k * 4 + r] = t[r * 4 + k];
    for (let r = 0; r < 3; r += 1) to[12 + r] = -(t[r * 4] * t[12] + t[r * 4 + 1] * t[13] + t[r * 4 + 2] * t[14]);
    to[15] = 1;
    times(all, chest * 16, to, 0, still, 0);
    for (let i = bones.length; i < many; i += 1) times(still, 0, turns, i * 16, all, i * 16);
  }
  return { pose: all, limbs };
}

const put = (m, o, x, y, z, out, at) => { for (let r = 0; r < 3; r += 1) out[at + r] = m[o + r] * x + m[o + 4 + r] * y + m[o + 8 + r] * z + m[o + 12 + r]; };
// The same way back: a bone turns and moves, and nothing else.
const back = (m, o, x, y, z, out, at) => { const [a, b, c] = [x - m[o + 12], y - m[o + 13], z - m[o + 14]]; for (let r = 0; r < 3; r += 1) out[at + r] = m[o + r * 4] * a + m[o + r * 4 + 1] * b + m[o + r * 4 + 2] * c; };

export function lay(body, { position, part, index, pose }, limbs) {
  const n = position.length / 3;
  const stands = new Float32Array(n * 3);
  for (let i = 0; i < n; i += 1) put(pose, part[i] * 16, position[i * 3], position[i * 3 + 1], position[i * 3 + 2], stands, i * 3);
  const on = spotted(stands, index, (i) => limbs[part[i]]);
  const find = near(on.P, on.limb);
  const lies = {};
  for (const [sort, { position: P, index: I, bone }] of Object.entries(body)) {
    const many = P.length / 3;
    const out = lies[sort] = new Int16Array(many * 4);
    const lost = [];
    const write = (i, x, y, z, late) => { out[i * 4] = Math.round((x - P[i * 3]) / UNIT); out[i * 4 + 1] = Math.round((y - P[i * 3 + 1]) / UNIT); out[i * 4 + 2] = Math.round((z - P[i * 3 + 2]) / UNIT); out[i * 4 + 3] = late; };
    let [mx, my, mz, last] = [NaN, NaN, NaN, -1];
    for (let i = 0; i < many; i += 1) {
      const [x, y, z] = [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]];
      if (last >= 0 && x === mx && y === my && z === mz) { for (let c = 0; c < 4; c += 1) out[i * 4 + c] = out[last * 4 + c]; continue; }
      const { i: k } = find(x, y, z, limbs[bone[i]], CLOSE);
      if (k < 0) { lost.push(i); last = -1; continue; }
      const [px, py, pz, nx, ny, nz] = [on.P[k * 3], on.P[k * 3 + 1], on.P[k * 3 + 2], on.way[k * 3], on.way[k * 3 + 1], on.way[k * 3 + 2]];
      const stood = (x - px) * nx + (y - py) * ny + (z - pz) * nz;
      const off = (PRESSED[0] * stood) / (Math.abs(stood) + PRESSED[1]);
      write(i, px + nx * off, py + ny * off, pz + nz * off, 0);
      [mx, my, mz, last] = [x, y, z, i];
    }
    // Who has nothing of the plain one near lies where the nearest corner of the same cloth lies that has: it grows out of the body, and flies from nowhere.
    if (lost.length) {
      const from = new Int32Array(many).fill(-1);
      if (I) {
        const open = new Uint8Array(many);
        for (const i of lost) open[i] = 1;
        for (let more = true, k = 0; more && k < 400; k += 1) {
          more = false;
          const met = [];
          for (let t = 0; t < I.length; t += 3) for (let c = 0; c < 3; c += 1) {
            const [a, b] = [I[t + c], I[t + ((c + 1) % 3)]];
            if (open[a] && !open[b] && from[a] < 0) { from[a] = from[b] < 0 ? b : from[b]; met.push(a); } else if (open[b] && !open[a] && from[b] < 0) { from[b] = from[a] < 0 ? a : from[a]; met.push(b); }
          }
          for (const i of met) { open[i] = 0; more = true; }
        }
      }
      for (const i of lost) {
        const k = from[i];
        if (k >= 0) { write(i, P[k * 3] + out[k * 4] * UNIT, P[k * 3 + 1] + out[k * 4 + 1] * UNIT, P[k * 3 + 2] + out[k * 4 + 2] * UNIT, 1); continue; }
        const got = find(P[i * 3], P[i * 3 + 1], P[i * 3 + 2], limbs[bone[i]], 0.5);      // a piece for itself, as the fringe is or a strand of hair: to the nearest there is
        if (got.i >= 0) write(i, on.P[got.i * 3], on.P[got.i * 3 + 1], on.P[got.i * 3 + 2], 1); else out[i * 4 + 3] = 1;
      }
    }
  }
  // And the plain one: what of it is outside goes just under the nearest spot of the other.
  const whole = ['cloth', 'skin'].filter((s) => body[s]).map((s) => spotted(body[s].position, body[s].index, (i) => limbs[body[s].bone[i]]));
  const all = { P: joined(whole.map((w) => w.P)), limb: joined(whole.map((w) => w.limb)), way: joined(whole.map((w) => w.way)) };
  const under = near(all.P, all.limb);
  const sinks = position.slice();
  for (let i = 0; i < n; i += 1) {
    const [x, y, z] = [stands[i * 3], stands[i * 3 + 1], stands[i * 3 + 2]];
    const { i: k } = under(x, y, z, limbs[part[i]], 0.3);
    if (k < 0) continue;
    const [qx, qy, qz, nx, ny, nz] = [all.P[k * 3], all.P[k * 3 + 1], all.P[k * 3 + 2], all.way[k * 3], all.way[k * 3 + 1], all.way[k * 3 + 2]];
    if ((x - qx) * nx + (y - qy) * ny + (z - qz) * nz < -UNDER) continue;
    back(pose, part[i] * 16, qx - nx * UNDER, qy - ny * UNDER, qz - nz * UNDER, sinks, i * 3);
  }
  return { lies, sinks };
}
function joined(lists) {
  const out = new lists[0].constructor(lists.reduce((s, l) => s + l.length, 0));
  let at = 0;
  for (const l of lists) { out.set(l, at); at += l.length; }
  return out;
}
// Which bone each corner goes with most.
export function mostly(who, much) {
  return Uint8Array.from({ length: who.length / 4 }, (_, i) => { let k = 0; if (much) for (let c = 1; c < 4; c += 1) if (much[i * 4 + c] > much[i * 4 + k]) k = c; return who[i * 4 + k]; });
}

// ---- colours ----
// The plain figure takes on the other's colours while it is still small, long before it gives way to them, so that no colour changes when they come. For each of its corners: what of the other is seen there, as
// they lie on it (the tunic under a mantle is in the dark, and its sheet says so), and the mean of their sheet round that spot, times what the one light makes brighter or darker than the other (GAINS: of each sort of stuff, red, green and blue, as both were drawn at 12 m: near-tints.mjs).
//   sheets: { cloth, skin, open }, each { data, w, h } as a canvas gives it, open: the second picture of the cloth, in whose blue is how open wool lies; body as for lay(), with at, the places on the sheet, 0 to 1, kind, and open, of what is not wool, one each; lies: what lay() gave; dye: the hair's colour
//   kind: of each plain corner, its finish (figures.js); lit: whether it shines   -> three numbers a corner; NaN: it stays as it is
const ROUND = 0.018;
const HAIRY = [52, 54, 55];
const EYES = [60, 61, 62];
export const GAINS = { skin: [1, 1, 1], wool: [1, 1, 1], twill: [1, 1, 1], thing: [1, 1, 1], hair: [1, 1, 1] };
export const stuffOf = (sort, kind) => (sort === 'skin' ? 'skin' : kind < 1.5 ? 'wool' : kind < 2.5 ? 'twill' : 'thing');
const straight = Float32Array.from({ length: 256 }, (_, i) => { const v = i / 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
export function tints(body, lies, { position, part, index, pose, kind, lit }, limbs, sheets, dye, gains = GAINS) {
  const n = position.length / 3;
  const stands = new Float32Array(n * 3);
  for (let i = 0; i < n; i += 1) put(pose, part[i] * 16, position[i * 3], position[i * 3 + 1], position[i * 3 + 2], stands, i * 3);
  const ways = new Float32Array(n * 3);
  for (let t = 0; t < index.length; t += 3) {
    const [a, b, c] = [index[t] * 3, index[t + 1] * 3, index[t + 2] * 3];
    const [ux, uy, uz, vx, vy, vz] = [stands[b] - stands[a], stands[b + 1] - stands[a + 1], stands[b + 2] - stands[a + 2], stands[c] - stands[a], stands[c + 1] - stands[a + 1], stands[c + 2] - stands[a + 2]];
    for (const q of [a, b, c]) { ways[q] += uy * vz - uz * vy; ways[q + 1] += uz * vx - ux * vz; ways[q + 2] += ux * vy - uy * vx; }
  }
  const parts = ['cloth', 'skin'].filter((s) => body[s]).map((sort) => {
    const { position: P, index: I, bone, at, kind: k, open } = body[sort];
    const s = spotted(Float32Array.from(P, (v, i) => v + lies[sort][Math.floor(i / 3) * 4 + (i % 3)] * UNIT), I, (i) => limbs[bone[i]]);
    const many = s.limb.length;
    const [paint, stuff, seen] = [new Float32Array(many * 3), new Array(many), new Float32Array(many)];
    const { data, w, h } = sheets[sort];
    for (let i = 0; i < many; i += 1) {
      const [t, u, v] = [s.of[i * 3], s.of[i * 3 + 1], s.of[i * 3 + 2]];
      const [a, b, c] = [I[t], I[t + 1], I[t + 2]];
      const on = [0, 1].map((q) => at[a * 2 + q] * (1 - u - v) + at[b * 2 + q] * u + at[c * 2 + q] * v);
      const px = (Math.min(h - 1, Math.max(0, Math.floor(on[1] * h))) * w + Math.min(w - 1, Math.max(0, Math.floor(on[0] * w)))) * 4;
      stuff[i] = stuffOf(sort, k[a]);
      seen[i] = sort === 'cloth' && k[a] < 2.5 ? sheets.open.data[px + 2] / 255 : open[a];
      for (let q = 0; q < 3; q += 1) paint[i * 3 + q] = straight[data[px + q]] * gains[stuff[i]][q];
    }
    return { ...s, paint, stuff, seen };
  });
  const all = { P: joined(parts.map((p) => p.P)), limb: joined(parts.map((p) => p.limb)), paint: joined(parts.map((p) => p.paint)), stuff: parts.flatMap((p) => p.stuff), seen: joined(parts.map((p) => p.seen)) };
  const find = near(all.P, all.limb);
  const out = new Float32Array(n * 3).fill(NaN);
  const some = [];
  for (let i = 0; i < n; i += 1) {
    if (lit?.[i] || EYES.includes(kind[i])) continue;
    if (HAIRY.includes(kind[i])) { for (let q = 0; q < 3; q += 1) out[i * 3 + q] = dye[q] * gains.hair[q]; continue; }
    const [x, y, z] = [stands[i * 3], stands[i * 3 + 1], stands[i * 3 + 2]];
    const l = Math.hypot(ways[i * 3], ways[i * 3 + 1], ways[i * 3 + 2]) || 1;
    some.length = 0;
    find.all(x, y, z, limbs[part[i]], ROUND, (k) => some.push(k));
    if (some.length < 4 || some.every((k) => all.seen[k] < 0.25)) { some.length = 0; find.all(x, y, z, limbs[part[i]], 3 * ROUND, (k) => some.push(k)); }      // only what lies in the dark: who covers it lies a little aside
    if (!some.length) { const { i: k } = find(x, y, z, limbs[part[i]], 0.3); if (k < 0) continue; some.push(k); }
    // of each sort of stuff there: how open it lies, how far out, and its colour, the open of it counting most
    const sums = {};
    for (const k of some) {
      const s = sums[all.stuff[k]] ??= { n: 0, seen: 0, up: 0, w: 0, paint: [0, 0, 0] };
      const w = 0.02 + all.seen[k] ** 2;
      s.n += 1;
      s.seen += all.seen[k];
      s.up += ((all.P[k * 3] - x) * ways[i * 3] + (all.P[k * 3 + 1] - y) * ways[i * 3 + 1] + (all.P[k * 3 + 2] - z) * ways[i * 3 + 2]) / l;
      s.w += w;
      for (let q = 0; q < 3; q += 1) s.paint[q] += w * all.paint[k * 3 + q];
    }
    const top = Object.values(sums).map((s) => [s.seen / s.n + (15 * s.up) / s.n + 0.3 * (s.n / some.length), s]).sort((p, q) => q[0] - p[0])[0][1];
    for (let q = 0; q < 3; q += 1) out[i * 3 + q] = top.paint[q] / top.w;
  }
  return out;
}
