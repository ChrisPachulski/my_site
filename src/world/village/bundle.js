// A district's still things as a few large meshes that are drawn by the piece of ground (chunk): of each, a frame draws only the pieces in
// the view, not behind a house, and each at the level its distance asks for. One bundle is one draw call, however many of its pieces show
// (WEBGL_multi_draw; without it, a call a piece).
//
//   const b = makeBundle(ctx, { cards, whole })    cards: leaves and grass, cut out of cards (finish.js, CUTOUT). whole: it has no levels
//   b.add(mesh, matrix, paint, o)           a mesh, placed. o.laid: the instance's own { shade, sky, tone }, over the mesh's
//                                           o.own: it is one of many of its kind and the shader is to know it from the others (finish.js, vVlOwn)
//                                           o.kind: KIND, which distances it is drawn at. o.card: which laying of its card this is, 0 the first
//                                           o.vast: large, or a whole tree far off on one card: never thinned
//                                           o.who: of the kind away, whose likeness it is (figures.js): a chunk of its own
//                                           o.flat: the ground and what lies in it: drawn last, and throws no shade
//                                           o.dyed: its corners' own colours, three floats each, for the paint's
//                                           o.gone: { list, at }, its triangles that nobody can see, a byte each (buried.js): they are drawn for an eye inside a house alone
//   b.tree(leaves, matrix, paint, laid)     a tree's leaves (batch.js, leaves()): a chunk of their own
//   await b.build(pace) -> mesh             or null, when nothing was added
//   look(mesh, view)                        what the next frame draws of it (sight.js makes the view)
//
// Levels. A chunk's triangles are in the index once as they are, and again for each of STEP: every corner moved to the first one found in
// its cell of a grid that wide, and the triangles that are then none left out. The corners are the same ones, so a level costs only its
// index. What is not drawn has its corners all the same, and is left out of a level after it is made: so nothing that shows stands otherwise for its being gone.
// It stands at the index's end, each level's by itself: from inside a house the town is seen as no eye outside sees it, and is drawn whole (sight.js).
// A level is drawn from where its grid is about a pixel (sight.js). A chunk of cards has its cards in an order in which any first
// part of them is a thinner crown.
import { ROWS, outline, seedOf, tuftAt } from './blades.js';
import { FINISH, GRAINED, SOWN } from './finish.js';
import { hems, hungAt } from './wind.js';

export const KIND = { all: 0, near: 1, far: 2, away: 3 };            // near: left out past sight.js's ROOF; far: drawn past it alone; away: one of the cast, still, from where it is too small to be seen to move
const LIT = 0.035;                                                   // metres: the bulbs on a string are smaller than a further level's cell, and seen from the far wall
const LEAN = 0.045;                                                   // how far off an axis a face may look and still count as square to it
export const STEP = [0.028, 0.07, 0.16, 0.36];                       // metres
const SIDE = { solid: 6, cards: 7, vast: 64 };                                 // a chunk's side
const WORTH = 0.86;                                                  // a level that keeps more than this of the one before is that one
const BED = 1.5;                                                      // square metres: a face of the ground as large as this is no stone but what stones lie on
const KNOWN = new Set(['tile', 'slate', 'slab', 'basalt', 'granite', 'leaf', 'clay'].map((k) => FINISH[k]));      // painted by the piece: two of them are never joined
const CREASE = (shade) => 1 - 0.62 * (1 - shade);                    // the baked crevice shade at full strength is soot round every window
const TONE = 128;                                                    // COLOR_0's third byte: a piece of no tone of its own
const UNIT = 1000;                                                   // vlOwn is in millimetres

// Where an attribute's numbers lie, and what each is multiplied by when they are whole numbers for nought to one (three's getX(), a call a number, was
// a tenth of the town's building).
const LARGEST = new Map([[Int8Array, 127], [Uint8Array, 255], [Uint8ClampedArray, 255], [Int16Array, 32767], [Uint16Array, 65535], [Int32Array, 2147483647], [Uint32Array, 4294967295]]);
function laidOut(a) {
  const array = a.isInterleavedBufferAttribute ? a.data.array : a.array;
  return { array, stride: a.isInterleavedBufferAttribute ? a.data.stride : a.itemSize, offset: a.offset ?? 0, scale: a.normalized && LARGEST.has(array.constructor) ? 1 / LARGEST.get(array.constructor) : 0 };
}

// A geometry's numbers as floats, once a bundle.
function numbers(geometry, known) {
  if (known.has(geometry)) return known.get(geometry);
  const { position, normal, color } = geometry.attributes;
  const n = position.count;
  const P = new Float32Array(n * 3);
  const N = new Float32Array(n * 3);
  const C = new Float32Array(n * 4);
  const four = color?.itemSize === 4;
  const from = (attribute, k, to, size, at) => {                     // the attribute's kth number, of every corner, straight off its array
    const { array, stride, offset, scale } = laidOut(attribute);
    for (let i = 0, a = offset + k, b = at; i < n; i += 1, a += stride, b += size) to[b] = scale ? Math.max(array[a] * scale, -1) : array[a];
  };
  for (let k = 0; k < 3; k += 1) {
    from(position, k, P, 3, k);
    from(normal, k, N, 3, k);
  }
  for (let k = 0; k < 4; k += 1) {
    if (four || (color && !k)) from(color, k, C, 4, k);
    else for (let i = k; i < C.length; i += 4) C[i] = [1, 1, TONE / 255, 0][k];
  }
  const I = geometry.index ? geometry.index.array : Uint32Array.from({ length: n }, (_, i) => i);
  const out = { n, P, N, C, I, four };
  known.set(geometry, out);
  return out;
}

// A colour's part as the card's 16 bit float: none is under nought or as much as 65504, and less than a sixteen-thousandth is nothing.
const bits = new Float32Array(1);
const raw = new Uint32Array(bits.buffer);
function half(v) {
  bits[0] = v;
  return v < 6.2e-5 ? 0 : (raw[0] >>> 13) - 0x1c000;
}

function drop() {
  this.array = new this.array.constructor(0);
}

const SLOPES = new Set([FINISH.tile, FINISH.slate]);
const LIFT = 0.08;                                                    // metres
const OPEN = new Map([[FINISH.tile, 0.62], [FINISH.slate, 0.43]]);      // the shade of one in the open, by and large

// Whether a triangle is larger than a stone of the paving.
function broad(P, a, b, c) {
  const [ux, uy, uz, vx, vy, vz] = [P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2], P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]];
  return Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) > 2 * BED;
}

export function makeBundle({ THREE }, { cards = false, whole: plain = false } = {}) {
  const items = [];
  const known = new Map();
  let verts = 0;
  let corners = 0;
  let trees = 0;
  let any = false;                                                   // whether anything is not drawn
  return {
    size: () => corners / 3,
    add(mesh, matrix, paint, o = {}) {
      const data = numbers(mesh.geometry, known);
      const it = { data, matrix: matrix.elements.slice(), paint, kind: KIND.all, soft: 0.68, ...o };
      // The slopes under a roof's tiles are dark as the tiles keep them, and on a gabled house under its boards: from where they are seen in the tiles'
      // place they are in the open, and stand as high as the tiles did.
      const under = !it.own && it.kind === KIND.all && SLOPES.has(paint.finish);
      if (under || cards || plain) it.gone = null;
      if (it.gone) any = true;
      for (const one of under ? [{ ...it, kind: KIND.near }, { ...it, matrix: it.matrix.map((v, i) => (i === 13 ? v + LIFT : v)), kind: KIND.far, open: true }] : [it]) {
        items.push(one);
        verts += data.n;
        corners += data.I.length;
      }
    },
    tree(leaves, matrix, paint, laid, o = {}) {
      items.push({ data: leaves, matrix: matrix.elements.slice(), paint, kind: KIND.all, laid, sown: true, tree: (trees += 1), ...o });
      verts += leaves.n;
      corners += leaves.I.length;
    },
    async build(pace = async () => {}) {
      if (!corners) return null;
      const P = new Float32Array(verts * 3);
      const N = new Int8Array(verts * 4);
      const C = new Uint16Array(verts * 4);
      const A = new Uint8Array(verts * 4);
      const O = new Int16Array(verts * 4);
      const S = new Int16Array(verts * 4);                          // of one of many, where it is laid, in sixteenths of a metre, and how far up it a corner is; or, its fourth under nought, the two numbers themselves (material.js)
      const I = new Uint32Array(corners);
      const of = new Uint32Array(corners / 3);                       // which chunk each triangle is of
      const lost = any ? new Uint8Array(corners / 3) : null;         // whether it is not drawn
      const whose = new Uint16Array(verts);                          // which laid piece a corner is of, or which paint: neither is joined to another
      const deepness = new Uint8Array(verts);                       // how dark a crease it is in, in four: near by, corners of two are not joined, or the shade runs out over the wall
      const chunks = [];
      const found = new Map();
      const chunkAt = (it, x, z, bed = false) => {
        const side = it.vast ? SIDE.vast : cards ? SIDE.cards : SIDE.solid;
        const key = it.who ? it.who : it.tree ? -it.tree : ((Math.floor(x / side) + 256) * 512 + Math.floor(z / side) + 256) * 16 + it.kind + (it.vast ? 4 : 0) + (it.flat ? 8 : 0) + (bed ? 0.5 : 0);
        let c = found.get(key);
        if (c === undefined) {
          c = chunks.length;
          found.set(key, c);
          chunks.push({ who: it.who, kind: it.kind, vast: !!it.vast, flat: !!it.flat, bed, count: 0, once: it.tree ? it.data.once / 6 : 0, cards: 0, runs: [], min: [Infinity, Infinity, Infinity], max: [-Infinity, -Infinity, -Infinity], levels: [] });
        }
        return c;
      };
      // Every card once, then every card again; and among those of one laying no order, so that half of them are half of every bush.
      if (cards) {
        items.forEach((it, i) => { it.turn = Math.imul(i + 1, 2654435761) >>> 0; });
        items.sort((p, q) => (p.card ?? 0) - (q.card ?? 0) || p.turn - q.turn);
      }
      let o = 0;
      let e = 0;
      let own = 0;
      const stray = [];
      const paints = new Map();
      let since = 0;
      for (const it of items) {
        const { data, matrix: m, paint, laid } = it;
        const { light, rough, finish } = paint;
        let { color } = paint;
        // Normals under a matrix that also scales: each of its columns over the square of its length (no piece is sheared).
        const l0 = m[0] * m[0] + m[1] * m[1] + m[2] * m[2];
        const l1 = m[4] * m[4] + m[5] * m[5] + m[6] * m[6];
        const l2 = m[8] * m[8] + m[9] * m[9] + m[10] * m[10];
        const dark = light < 60;                                       // a light has no shade
        const lay = laid ? CREASE(laid.shade) * laid.tone : 1;
        const spot = [m[12], m[13], m[14]].map((v) => Math.floor(v * 16 + 0.5));
        const wide = Math.sqrt(l0);
        const deep = Math.sqrt(l2);
        const tuft = it.rows ? tuftAt(spot) : 0;
        const sheet = it.rows ? outline(tuft, paint.color.r > paint.color.g) : null;      // grass: its card cut to its blades
        const grained = data.four && !laid && finish === FINISH.wood;
        if (!paints.has(paint)) paints.set(paint, paints.size);
        const id = it.own && KNOWN.has(finish) ? 512 + (own = (own + 1) % 65000) : paints.get(paint);
        let up = null;
        if (it.card !== undefined) {                                                   // a card takes the light as the crown it stands on does, not as a card
          const l = Math.sqrt(l1) || 1;
          up = [m[4] / l + 1e-4, (0.5 * m[5]) / l + 1e-4, m[6] / l + 1e-4];
          const s = 127 / Math.hypot(...up);
          up = up.map((v) => v * s);
        }
        for (let i = 0; i < data.n; i += 1) {
          const k = o + i;
          let x = data.P[i * 3];
          let y = data.P[i * 3 + 1];
          let z = data.P[i * 3 + 2];
          if (sheet) {
            const [t, left, right] = sheet[y];
            // On whole millimetres, as vlOwn has them, and up it on vlSeed's own steps: or its blades would stand a hair from where they do on a whole sheet.
            const to = (v, size) => { const all = 2 * Math.trunc((size / 2) * UNIT); return (Math.sign(v) * Math.min(Math.round(Math.abs(v) * all), Math.ceil((x + z < 0 ? left : right) * all))) / (all || 1); };
            [x, y, z] = [to(x, wide), Math.ceil(t * 32766) / 32766, to(z, deep)];
          }
          P[k * 3] = m[0] * x + m[4] * y + m[8] * z + m[12];
          P[k * 3 + 1] = m[1] * x + m[5] * y + m[9] * z + m[13];
          P[k * 3 + 2] = m[2] * x + m[6] * y + m[10] * z + m[14];
          if (up) {
            N[k * 4] = up[0];
            N[k * 4 + 1] = up[1];
            N[k * 4 + 2] = up[2];
          } else {
            const a = data.N[i * 3] / l0;
            const b = data.N[i * 3 + 1] / l1;
            const c = data.N[i * 3 + 2] / l2;
            const nx = m[0] * a + m[4] * b + m[8] * c;
            const ny = m[1] * a + m[5] * b + m[9] * c;
            const nz = m[2] * a + m[6] * b + m[10] * c;
            const s = 127 / (Math.sqrt(nx * nx + ny * ny + nz * nz) || 1);
            N[k * 4] = nx * s;
            N[k * 4 + 1] = ny * s;
            N[k * 4 + 2] = nz * s;
          }
          let shade = lay;
          let sky = laid ? laid.sky : 1;
          if (it.sown) {
            shade *= 2 * data.C[i * 4];
            sky *= data.C[i * 4 + 3];
          } else if (it.own) shade *= CREASE(data.C[i * 4]);
          else if (data.four) {
            shade *= (CREASE(data.C[i * 4]) * (data.C[i * 4 + 2] * 255)) / TONE;
            sky *= data.C[i * 4 + 1];
          } else shade *= 1 - it.soft * (1 - data.C[i * 4]);
          if (!dark) shade = sky = 1;
          else if (it.open) [shade, sky] = [OPEN.get(finish), 1];
          if (it.dyed) color = { r: it.dyed[i * 3], g: it.dyed[i * 3 + 1], b: it.dyed[i * 3 + 2] };
          C[k * 4] = half(color.r * shade);
          C[k * 4 + 1] = half(color.g * shade);
          C[k * 4 + 2] = half(color.b * shade);
          C[k * 4 + 3] = 0x3c00;                                       // one
          A[k * 4] = rough;
          A[k * 4 + 1] = light;
          const lies = grained ? Math.round((data.C[i * 4 + 3] * 255) / 64) % 4 : 0;
          A[k * 4 + 2] = lies ? GRAINED + lies : finish + (it.sown ? SOWN : 0);
          A[k * 4 + 3] = Math.min(1, sky) * 255;
          S[k * 4] = 16384;
          S[k * 4 + 3] = -16384;
          if (it.sown) {
            O[k * 4] = (data.C[i * 4 + 1] - 0.5) * UNIT;
            O[k * 4 + 2] = UNIT / 2;
            O[k * 4 + 3] = (UNIT / 2) * (1 + (paint.leaf ?? 0));           // and which leaf is cut out of it (paint.js)
            S[k * 4] = data.K[i * 2 + 1] * 32767;
            S[k * 4 + 3] = -1 - data.K[i * 2] * 32766;
          } else if (it.own) {
            O[k * 4] = x * wide * UNIT;
            O[k * 4 + 1] = z * deep * UNIT;
            O[k * 4 + 2] = (wide / 2) * UNIT;
            O[k * 4 + 3] = (deep / 2) * UNIT;
            S[k * 4] = spot[0];
            S[k * 4 + 1] = spot[1];
            S[k * 4 + 2] = spot[2];
            S[k * 4 + 3] = Math.min(1, Math.max(0, y)) * 32767;
            if (sheet) {
              O[k * 4] = Math.round(x * 2 * O[k * 4 + 2]);
              O[k * 4 + 1] = Math.round(z * 2 * O[k * 4 + 3]);
              S[k * 4] = seedOf(tuft) * 32767;
              S[k * 4 + 3] = -1 - Math.round(y * 32766);
            }
          }
          if (finish === FINISH.hung) {                                // its place under its line, for the wind, and how far in from its hem it is (wind.js); its number is its own still
            const on = hungAt(P[k * 3], P[k * 3 + 1], P[k * 3 + 2]);
            if (on) O.set([on[0] * UNIT, (data.hems ??= hems(data, wide))[i] * UNIT, on[1] * UNIT, on[2] * UNIT], k * 4);
            else O.fill(0, k * 4, k * 4 + 4);
            if (!on) stray.push([P[k * 3], P[k * 3 + 1], P[k * 3 + 2]].map((n) => n.toFixed(1)).join(' '));
          }
          whose[k] = id;
          const lit = shade * (0.4 + 0.6 * sky);
          deepness[k] = lit < 0.45 ? 3 : lit < 0.68 ? 2 : lit < 0.86 ? 1 : 0;
        }
        // One of many is of the chunk it stands in, whole; a wall is cut up, a triangle at a time.
        const one = it.own || it.sown || it.who ? chunkAt(it, m[12], m[14]) : -1;
        if (cards && one >= 0) {                                         // how many cards it is, and how many corners of the index each has
          const each = it.rows ? (ROWS - 1) * 6 : 6;
          chunks[one].runs.push([data.I.length / each, each]);
          chunks[one].cards += data.I.length / each;
          if (!it.tree && !it.card) chunks[one].once += data.I.length / each;
        }
        let same = -1;
        let [cx, cz] = [Infinity, Infinity];
        let was = false;
        const side = it.vast ? SIDE.vast : cards ? SIDE.cards : SIDE.solid;
        for (let i = 0; i < data.I.length; i += 3, e += 3) {
          const a = o + data.I[i];
          const b = o + data.I[i + 1];
          const c = o + data.I[i + 2];
          I[e] = a;
          I[e + 1] = b;
          I[e + 2] = c;
          let at = one;
          if (one < 0) {
            const x = (P[a * 3] + P[b * 3] + P[c * 3]) / 3;
            const z = (P[a * 3 + 2] + P[b * 3 + 2] + P[c * 3 + 2]) / 3;
            const [gx, gz] = [Math.floor(x / side), Math.floor(z / side)];
            const bed = !!it.flat && !cards && broad(P, a * 3, b * 3, c * 3);
            if (gx !== cx || gz !== cz || bed !== was) {
              [cx, cz, was] = [gx, gz, bed];
              same = chunkAt(it, x, z, bed);
            }
            at = same;
          }
          of[e / 3] = at;
          if (it.gone && it.gone.list[it.gone.at + i / 3]) lost[e / 3] = 1;
          chunks[at].count += 3;
        }
        o += data.n;
        since += data.n;
        if (since > 6000) {
          since = 0;
          await pace();
        }
      }
      // The chunks one after another, first what throws shade, then the ground, and what is drawn from far off alone last: what reads the mesh
      // without look() (its shadow, the survey) reads the first part of it, or the first two.
      const rank = (c) => (c.kind >= KIND.far ? 2 : c.flat ? 1 : 0);
      const order = chunks.map((_, i) => i).sort((p, q) => rank(chunks[p]) - rank(chunks[q]) || p - q);
      let start = 0;
      let whole = 0;
      let shades = 0;
      for (const c of order) {
        chunks[c].from = chunks[c].fill = start;
        start += chunks[c].count;
        if (rank(chunks[c]) < 2) whole = start;
        if (rank(chunks[c]) < 1) shades = start;
      }
      const sorted = new Uint32Array(corners);
      const gone = lost && new Uint8Array(corners / 3);              // the same in that order
      for (let t = 0; t < of.length; t += 1) {
        const c = chunks[of[t]];
        for (let k = 0; k < 3; k += 1) {
          const v = I[t * 3 + k];
          sorted[c.fill + k] = v;
          for (let j = 0; j < 3; j += 1) {
            const p = P[v * 3 + j];
            if (p < c.min[j]) c.min[j] = p;
            if (p > c.max[j]) c.max[j] = p;
          }
        }
        if (lost) gone[c.fill / 3] = lost[t];
        c.fill += 3;
        if (t % 20000 === 19999) await pace();
      }
      if (stray.length) console.warn('world: ' + stray.length + ' corners of wash are under no line of wind.js, the first at ' + stray[0] + ', the last at ' + stray.at(-1));
      items.length = 0;
      known.clear();
      await pace();
      const more = [];
      const left = [];                                                // what is not drawn, a chunk's level after another
      let far = corners;
      let first = null;                                              // the triangles as they are that are drawn, where some are not
      if (plain) for (const c of chunks) c.levels = Array.from({ length: STEP.length + 1 }, () => [c.from, c.count]);
      else if (cards) {
        // As many of a chunk's cards as a level wants: every card and its doubles, then every card once, then half of them, then a quarter.
        for (const c of chunks) {
          const cut = (n) => {                                          // so many of its cards, in corners of the index
            let [left, at] = [Math.max(1, Math.round(n)), 0];
            for (const [many, each] of c.runs) {
              at += Math.min(left, many) * each;
              left -= many;
              if (left <= 0) break;
            }
            return at;
          };
          c.levels = (c.vast ? Array(STEP.length + 1).fill(c.cards) : [c.cards, Math.max(c.once, c.cards / 2), c.once, c.once * 0.6, c.once * 0.36]).map((n) => [c.from, cut(n)]);
        }
      } else {
        const weld = welder(P, N, A, whose, deepness);
        if (lost) {
          far = whole = shades = 0;
          for (const c of order.map((i) => chunks[i])) {
            for (let t = c.from / 3; t < (c.from + c.count) / 3; t += 1) if (!gone[t]) far += 3;
            if (rank(c) < 2) whole = far;
            if (rank(c) < 1) shades = far;
          }
          first = new Uint32Array(far);
        }
        let fill = 0;
        let since = 0;
        const back = (list) => {
          if (!list) return null;
          left.push(list);
          since += list.length;
          return [since - list.length, list.length];                   // from where they begin, till that is known
        };
        for (const c of order.map((i) => chunks[i])) {
          let from = sorted.subarray(c.from, c.from + c.count);
          let out = lost && gone.subarray(c.from / 3, (c.from + c.count) / 3);
          let shown = less(from, out, sided(P, from, out));
          first?.set(shown.list, fill);
          let last = [fill, shown.list.length];
          fill += shown.list.length;
          c.sides = [shown.sides];
          if (lost) c.backs = [back(shown.left)];
          c.levels.push(last);
          for (const step of STEP) {                                    // each from the one before: fewer corners to go through every time
            await pace();
            const got = weld(from, step, out);
            if (got.list.length < from.length * WORTH) {
              [from, out] = [got.list, got.out];
              shown = less(from, out, sided(P, from, out));
              c.sides.push(shown.sides);
              c.backs?.push(back(shown.left));
              more.push(shown.list);
              last = [far, shown.list.length];
              far += shown.list.length;
            } else {
              c.sides.push(c.sides.at(-1));
              c.backs?.push(c.backs.at(-1));
            }
            c.levels.push(last);
          }
        }
      }
      for (const c of chunks) c.backs = c.backs?.map((b) => b && [far + b[0], b[1]]);
      const index = new (verts > 65535 ? Uint32Array : Uint16Array)(left.reduce((n, l) => n + l.length, far));
      index.set(first ?? sorted);
      far = (first ?? sorted).length;
      for (const m of [...more, ...left]) {
        index.set(m, far);
        far += m.length;
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(P, 3));
      g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true));
      g.setAttribute('color', Object.assign(new THREE.BufferAttribute(C, 4), { isFloat16BufferAttribute: true }));
      g.setAttribute('vlAux', new THREE.BufferAttribute(A, 4));
      g.setAttribute('vlOwn', new THREE.BufferAttribute(O, 4));
      g.setAttribute('vlSeed', new THREE.BufferAttribute(S, 4));
      g.setIndex(new THREE.BufferAttribute(index, 1));
      g.setDrawRange(0, whole);
      g.boundingBox = new THREE.Box3(new THREE.Vector3(...[0, 1, 2].map((j) => Math.min(...chunks.map((c) => c.min[j])))), new THREE.Vector3(...[0, 1, 2].map((j) => Math.max(...chunks.map((c) => c.max[j])))));
      g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere());
      // The card has its copy: of a wall the places, the index and what is lit are kept, for whoever asks what stands where (scripts/village/survey.mjs).
      for (const [name, a] of Object.entries(g.attributes)) if (cards || (name !== 'position' && name !== 'vlAux')) a.onUpload(drop);
      if (cards) g.index.onUpload(drop);
      return Object.assign(meshOf({ THREE }, g, chunks.map((c) => ({ who: c.who, kind: c.kind, flat: c.flat, bed: c.bed, box: new THREE.Box3(new THREE.Vector3(...c.min), new THREE.Vector3(...c.max)), levels: c.levels, sides: c.sides, backs: c.backs, near: 0, hidden: false, level: 0, asked: -1 })), index.BYTES_PER_ELEMENT, whole, cards), { shades });
    },
  };
}

// A chunk's triangles in the order of the way they face, in place, and what sight.js needs to leave out the sides that look away: where each side ends in the
// index, and the least and the most any face of it looks up. Down; +x and +z, each leaning down, upright and leaning up; any other way; up; -z and -x. A
// house, its roof with it, is square to the axes: an eye sees half its sides, and in this order they are mostly next to one another.
export const SIDES = [[0, -1], [1, -1], [1, 0], [1, 1], [2, -1], [2, 0], [2, 1], null, [0, 1], [-2, 1], [-2, 0], [-2, -1], [-1, 1], [-1, 0], [-1, -1]];     // along x 1, along z 2, neither 0; and down, level or up
const OTHER = SIDES.indexOf(null);
const SIDE_OF = new Map(SIDES.map((s, i) => [s ? (s[0] + 2) * 3 + s[1] + 1 : -1, i]));
function sided(P, index, out = null) {
  const n = index.length / 3;
  const of = new Uint8Array(n);
  const ends = new Uint32Array(SIDES.length);
  const least = new Float32Array(SIDES.length).fill(1);
  const most = new Float32Array(SIDES.length).fill(-1);
  for (let t = 0; t < n; t += 1) {
    const a = index[t * 3] * 3;
    const b = index[t * 3 + 1] * 3;
    const c = index[t * 3 + 2] * 3;
    const ux = P[b] - P[a];
    const uy = P[b + 1] - P[a + 1];
    const uz = P[b + 2] - P[a + 2];
    const vx = P[c] - P[a];
    const vy = P[c + 1] - P[a + 1];
    const vz = P[c + 2] - P[a + 2];
    let x = uy * vz - uz * vy;
    let y = uz * vx - ux * vz;
    let z = ux * vy - uy * vx;
    const l = Math.sqrt(x * x + y * y + z * z) || 1;
    x /= l;
    y /= l;
    z /= l;
    let way = -1;
    const [ax, az] = [Math.abs(x), Math.abs(z)];
    if (ax < LEAN && az < LEAN) way = 6 + (y > 0 ? 2 : 0);
    else if (az < LEAN) way = (x > 0 ? 9 : 3) + (y > LEAN ? 2 : y < -LEAN ? 0 : 1);
    else if (ax < LEAN) way = (z > 0 ? 12 : 0) + (y > LEAN ? 2 : y < -LEAN ? 0 : 1);
    const s = SIDE_OF.get(way) ?? OTHER;
    of[t] = s;
    ends[s] += 3;
    if (y < least[s]) least[s] = y;
    if (y > most[s]) most[s] = y;
  }
  for (let i = 1; i < SIDES.length; i += 1) ends[i] += ends[i - 1];
  const at = [0, ...ends];
  const was = index.slice();
  const were = out?.slice();
  for (let t = 0; t < n; t += 1) {
    const to = at[of[t]];
    index[to] = was[t * 3];
    index[to + 1] = was[t * 3 + 1];
    index[to + 2] = was[t * 3 + 2];
    if (out) out[to / 3] = were[t];
    at[of[t]] += 3;
  }
  return { ends, least, most };
}

// A level without what is not drawn of it (out, a byte a triangle), and its sides as they end then; left: what is not drawn.
function less(list, out, sides) {
  if (!out || !out.includes(1)) return { list, sides };
  const shown = new Uint32Array(list.length);
  const left = [];
  const ends = new Uint32Array(sides.ends.length);
  let n = 0;
  let t = 0;
  sides.ends.forEach((end, s) => {
    for (; t < end; t += 3) if (out[t / 3]) left.push(list[t], list[t + 1], list[t + 2]);
    else {
      shown[n] = list[t];
      shown[n + 1] = list[t + 1];
      shown[n + 2] = list[t + 2];
      n += 3;
    }
    ends[s] = n;
  });
  return { list: shown.slice(0, n), sides: { ...sides, ends }, left };
}

// Corners brought together: weld(index, step, out) is those triangles with every corner moved to the first in its cell that faces its way
// and is of its finish and its paint, without those that come to nothing.
function welder(P, N, A, whose, deepness) {
  const at = new Uint32Array(P.length / 3);                          // where each corner went, for the pass it was asked in
  const pass = new Uint32Array(P.length / 3);
  let turn = 0;
  let size = 0;
  let slot;                                                          // the corner that has a place in the table, the pass it was put there in, and its cell
  let when;
  let keys;
  const way = (v) => (v > 42 ? 2 : v < -42 ? 0 : 1);
  function wide(a, b, c, least) {
    const ux = P[b * 3] - P[a * 3];
    const uy = P[b * 3 + 1] - P[a * 3 + 1];
    const uz = P[b * 3 + 2] - P[a * 3 + 2];
    const vx = P[c * 3] - P[a * 3];
    const vy = P[c * 3 + 1] - P[a * 3 + 1];
    const vz = P[c * 3 + 2] - P[a * 3 + 2];
    const x = uy * vz - uz * vy;
    const y = uz * vx - ux * vz;
    const z = ux * vy - uy * vx;
    return x * x + y * y + z * z > 4 * least * least;
  }
  function to(v, step, mask) {
    if (pass[v] === turn) return at[v];
    pass[v] = turn;
    const cell = A[v * 4 + 1] > 60 ? Math.min(step, LIT) : step;
    const x = Math.floor(P[v * 3] / cell);
    const y = Math.floor(P[v * 3 + 1] / cell);
    const z = Math.floor(P[v * 3 + 2] / cell);
    const w = way(N[v * 4]) + 3 * way(N[v * 4 + 1]) + 9 * way(N[v * 4 + 2]) + 27 * A[v * 4 + 2] + 6912 * whose[v] + (deepness && step < 0.1 ? 452984832 * deepness[v] : 0);
    let h = Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791) ^ Math.imul(w, 40503);
    h = (h ^ (h >>> 15)) & mask;
    while (when[h] === turn && (keys[h * 4] !== x || keys[h * 4 + 1] !== y || keys[h * 4 + 2] !== z || keys[h * 4 + 3] !== w)) h = (h + 1) & mask;
    if (when[h] !== turn) {
      when[h] = turn;
      slot[h] = v;
      keys[h * 4] = x;
      keys[h * 4 + 1] = y;
      keys[h * 4 + 2] = z;
      keys[h * 4 + 3] = w;
    }
    return (at[v] = slot[h]);
  }
  return (index, step, gone = null) => {
    turn += 1;
    const wants = 1 << Math.ceil(Math.log2(index.length * 1.5 + 2));
    if (wants > size) {
      size = wants;
      slot = new Uint32Array(size);
      when = new Uint32Array(size);
      keys = new Int32Array(size * 4);
    }
    const out = new Uint32Array(index.length);
    const lost = gone && new Uint8Array(gone.length);
    let n = 0;
    for (let i = 0; i < index.length; i += 3) {
      const a = to(index[i], step, wants - 1);
      const b = to(index[i + 1], step, wants - 1);
      const c = to(index[i + 2], step, wants - 1);
      if (a === b || b === c || c === a) {
        // A window's bar is thinner than a cell and as long as twenty: what covers a cell and more stays, where it was.
        if (!wide(index[i], index[i + 1], index[i + 2], step * step * (step < 0.1 ? 1 : 6))) continue;
        out[n] = index[i];
        out[n + 1] = index[i + 1];
        out[n + 2] = index[i + 2];
        if (gone) lost[n / 3] = gone[i / 3];
        n += 3;
        continue;
      }
      out[n] = a;
      out[n + 1] = b;
      out[n + 2] = c;
      if (gone) lost[n / 3] = gone[i / 3];
      n += 3;
    }
    return { list: out.slice(0, n), out: lost && lost.slice(0, n / 3) };
  };
}

// The mesh three draws by the piece: to it this is a BatchedMesh whose pieces all stand where they are (material.js takes the batching out of
// the shader again). Drawn by a camera look() has not seen, it is drawn whole.
function meshOf({ THREE }, geometry, chunks, bytes, whole, cards) {
  const mesh = new THREE.Mesh(geometry);
  const most = chunks.length * (Math.ceil(SIDES.length / 2) + 1);             // a chunk's sides that show are so many runs at the most, and what is not drawn is one
  Object.assign(mesh, { isBatchedMesh: true, _matricesTexture: null, _indirectTexture: null, _colorsTexture: null, _multiDrawStarts: new Int32Array(most), _multiDrawCounts: new Int32Array(most), _multiDrawCount: 0 });
  mesh.frustumCulled = false;
  mesh.userData.chunks = chunks;
  mesh.userData.cards = cards;
  mesh.userData.camera = null;
  mesh.userData.bytes = bytes;
  mesh.onBeforeRender = (renderer, scene, camera) => {
    if (camera === mesh.userData.camera) return;
    mesh._multiDrawStarts[0] = 0;
    mesh._multiDrawCounts[0] = whole;
    mesh._multiDrawCount = 1;
  };
  return mesh;
}

// A figure's levels, over its own bones: its index grown by one a step, and [[from, count], ...], the whole first.
export function levelsOf({ THREE }, geometry, steps) {
  const { position, normal, color, vlAux, vlPart } = geometry.attributes;
  // Two dyes are not joined, or a hem runs up the cloth: a corner's part, and its hue and how light it is in coarse steps.
  const kinds = new Map();
  const own = Uint16Array.from({ length: position.count }, (_, i) => {
    const [r, g, b] = [color.getX(i), color.getY(i), color.getZ(i)];
    const all = r + g + b + 1e-4;
    const key = [vlPart.array[i * 4], Math.round((r / all) * 7), Math.round((g / all) * 7), Math.round(Math.sqrt(all / 3) * 3)].join();
    if (!kinds.has(key)) kinds.set(key, kinds.size);
    return kinds.get(key);
  });
  const weld = welder(position.array, normal.array, vlAux.array, own);
  const whole = geometry.index.array;
  const all = [[0, whole.length]];
  const lists = [whole];
  let far = whole.length;
  for (const step of steps) {
    const got = weld(whole, step).list;
    all.push([far, got.length]);
    lists.push(got);
    far += got.length;
  }
  const index = new whole.constructor(far);
  let at = 0;
  for (const l of lists) {
    index.set(l, at);
    at += l.length;
  }
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  geometry.setDrawRange(0, whole.length);
  return all;
}
