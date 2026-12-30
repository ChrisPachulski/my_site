// The village's geometry, gathered: every mesh painted by its material's name and joined into a few large ones, which are drawn by the
// piece of ground (bundle.js); a piece that the files lay many times is written out as often as it stands (lays()). A figure's parts are
// gathered into a mesh of its own, each vertex numbered with the bone it turns with (gather()).
//
// A model's COLOR_0 is four numbers (world-models/town/export_site.py): the crevice shade, how much of the
// open sky the spot sees, the piece's own tone, and a figure's bone or the way a board's grain runs. The backdrop's (world-models/village)
// is a grey: the shade alone.
import { GLOW, LEAF, PAINT, TOWN, TUNED } from './paint.js';
import { inRows } from './blades.js';
import { FINISH } from './finish.js';
import { KIND } from './bundle.js';
import { sliced, whole } from '../pace.js';

const FINISH_OF = {
  tile: 'tile', tileDark: 'tile', slate: 'tile', slateCool: 'tile',
  stucco: 'plaster', stuccoRose: 'plaster', stuccoPale: 'plaster', plaster: 'plaster', plasterCool: 'plaster', dado: 'plaster',
  grass: 'hill', dirt: 'earth', hill: 'hill', inlay: 'inlay',
};
const ROUGH = { stone: 0.88, brick: 0.92, metal: 0.42, plaster: 0.94, earth: 1, tile: 0.86, slate: 0.72, wood: 0.8, cloth: 0.95, sacking: 0.98, leaf: 0.95, flat: 0.82, scale: 0.5, gloss: 0.25, glass: 0.2, lamp: 0.4, water: 0.14, beam: 1, marble: 0.7, granite: 0.6, slab: 0.86, basalt: 0.8, bronze: 0.46, brass: 0.46, dado: 0.9, infill: 0.94, window: 0.35, ashlar: 0.9, drum: 0.94, clay: 0.86, glaze: 0.17, phial: 0.2, wicker: 0.82, straw: 0.9, leather: 0.62, painted: 0.66, bread: 0.86, ware: 0.72, room: 0.95, flame: 0.9, counter: 0.5, seal: 0.45, frond: 0.95, sprig: 0.85, blaze: 1, fall: 0.3, spray: 0.3, splash: 0.5, mote: 1, char: 0.95, needle: 0.9, broad: 0.8, blade: 0.95, crown: 1, bark: 0.95, hay: 0.92, grit: 1 };
const CREASE = (shade) => 1 - 0.62 * (1 - shade);                     // the baked crevice shade at full strength is soot round every window
const TONE = 128;                                                     // COLOR_0's third byte: a piece of no tone of its own

// The paint a material name stands for in a register: { color, rough, light, finish }.
export function painter({ rig, palette, mode }) {
  const made = new Map();
  const read = (name) => {
    const town = TOWN[name];
    if (town) return [town[mode === 'day' ? 0 : 1], ROUGH[town[2]] ?? 0.88, town[mode === 'day' ? 3 : 4], FINISH[town[2]] ? town[2] : 'none'];
    const [kind, key] = String(name).split(/-(.*)/);
    if (kind === 'stone' && palette.stone[key]) return [palette.stone[key], key === 'floor' || key === 'inset' ? 0.8 : 0.88, 0, key === 'floor' || key === 'inset' ? 'paving' : 'stone'];
    if (kind === 'lit' && palette.role[key]) return [palette.role[key], 0.9, 1, 'none'];
    const spec = TUNED[mode][name] ?? (kind === 'glow' ? GLOW[mode][key] ?? GLOW.day[key] : kind === 'paint' ? PAINT[mode][key] ?? PAINT.day[key] : null);
    return spec ? [...spec, FINISH_OF[key] ?? 'none'] : [palette.stone.massing, 0.9, 0, 'stone'];
  };
  const paint = (name) => {
    if (!made.has(name)) {
      const [css, rough, light, finish] = read(name);
      made.set(name, { color: rig.color(css), rough: Math.round(rough * 255), light: Math.min(255, Math.round(light * 60)), finish: FINISH[finish], leaf: LEAF[name] ?? 0 });
    }
    return made.get(name);
  };
  paint.mode = mode;
  return paint;
}

// Where the piazza's things stand on its paving, seen from above: a map of their feet, soft at the edge, that the paving takes its contact shade from
// (finish.js, 'slab'). A paving stone has no corners under a jar's foot to carry the shade itself.
export const FOOT_MAP = true;                                         // false: no map is drawn and the paving has no contact shade
export const FOOT = { x: -28.8, z: 28.0, across: 57.6, dots: 768, low: [-0.475, -0.35] };
// The same of the street and its garden (districts/south.js), whose footways lie a kerb higher.
export const STREET = { id: 'street', x: -31.0, z: 90.0, across: 62.0, dots: 768, low: [-0.475, -0.35], raised: (x) => (Math.abs(x) < 4.35 ? 0.14 : 0) };
const feet = {};
export function footing({ THREE }, mode_, F = FOOT) {
  const mode = F.id ? mode_ + '-' + F.id : mode_;
  if (!feet[mode]) {
    const n = F.dots;
    const texture = new THREE.DataTexture(new Uint8Array(n * n), n, n, 1028);      // three's RedFormat
    Object.assign(texture, { magFilter: 1006, minFilter: 1006, needsUpdate: true });
    feet[mode] = { texture, raw: new Uint8Array(n * n) };
  }
  return feet[mode];
}
const LIES = new Set(['slab', 'basalt', 'earth', 'hill', 'brass', 'inlay', 'seal', 'ware', 'straw', 'beam', 'water', 'paving', 'none', 'lamp', 'glow', 'flame', 'frond', 'sprig', 'needle', 'broad', 'blade', 'crown', 'blaze', 'fall', 'spray', 'splash', 'grit'].map((k) => FINISH[k]));      // flat on the ground, or no weight on it
function treads(raw, geometry, matrix, F = FOOT) {
  const { position } = geometry.attributes;
  const { index } = geometry;
  const e = matrix.elements;
  const n = F.dots;
  const per = n / F.across;
  const low = new Int32Array(position.count).fill(-1);
  let some = 0;
  for (let i = 0; i < position.count; i += 1) {
    const x = position.getX(i);
    const y = position.getY(i);
    const z = position.getZ(i);
    const up = e[1] * x + e[5] * y + e[9] * z + e[13];
    const lift = F.raised?.(e[0] * x + e[4] * y + e[8] * z + e[12]) ?? 0;
    if (up - lift < F.low[0] || up - lift > F.low[1]) continue;
    const s = Math.floor((e[0] * x + e[4] * y + e[8] * z + e[12] - F.x) * per);
    const t = Math.floor((e[2] * x + e[6] * y + e[10] * z + e[14] - F.z) * per);
    if (s < 1 || t < 1 || s > n - 2 || t > n - 2) continue;
    low[i] = t * n + s;
    some += 1;
  }
  if (some < 2) return;
  for (let i = 0; i < index.count; i += 3) for (let k = 0; k < 3; k += 1) {
    const a = low[index.getX(i + k)];
    const b = low[index.getX(i + ((k + 1) % 3))];
    if (a < 0 || b < 0) continue;
    const [s, t, ds, dt] = [a % n, Math.floor(a / n), (b % n) - (a % n), Math.floor(b / n) - Math.floor(a / n)];
    const steps = Math.max(Math.abs(ds), Math.abs(dt), 1);
    for (let j = 0; j <= steps; j += 1) raw[Math.round(t + (dt * j) / steps) * n + Math.round(s + (ds * j) / steps)] = 255;
  }
}
// The map as the paving reads it: the feet, spread three times over a dot's neighbours.
function* soften({ raw, texture }) {
  const n = FOOT.dots;
  let from = raw;
  for (let turn = 0; turn < 3; turn += 1) {
    const to = turn === 2 ? texture.image.data : new Uint8Array(n * n);
    for (let t = 1; t < n - 1; t += 1) {
      if (t % 64 === 0) yield;
      for (let s = 1; s < n - 1; s += 1) {
        const i = t * n + s;
        to[i] = (from[i] * 4 + (from[i - 1] + from[i + 1] + from[i - n] + from[i + n]) * 2 + from[i - n - 1] + from[i - n + 1] + from[i + n - 1] + from[i + n + 1]) >> 4;
      }
    }
    from = to;
  }
  texture.needsUpdate = true;
}

// One list of a file as rows again, in place: it is stored column by column, byte by byte, and points and normals as the steps from one to
// the next (export_site.py, planes() and steps()).
export function rows(attribute, stepped) {
  const a = attribute.isInterleavedBufferAttribute ? attribute.data.array : attribute.array;
  const n = attribute.count;
  const bytes = new Uint8Array(a.buffer, a.byteOffset, a.byteLength);
  const wide = bytes.length / n;
  const from = bytes.slice();
  for (let c = 0, k = 0; c < wide; c += 1) for (let i = c; i < bytes.length; i += wide) bytes[i] = from[k++];
  if (!stepped) return;
  const across = a.length / n;
  for (let c = 0; c < across; c += 1) {
    let at = 0;
    for (let i = c; i < a.length; i += across) {
      const v = a.BYTES_PER_ELEMENT === 2 ? a[i] & 0xffff : a[i] & 0xff;
      at += (v & 1) ? -((v + 1) >> 1) : v >> 1;
      a[i] = at;
      at = a[i];
    }
  }
}

// The town's index lists are stored as the steps between their numbers (export_site.py, STEPS), and all that stands still as rows() says:
// turned back into numbers, once, in place. A figure's points are figures.js's.
// A mesh the south's files hold without its corners' ways and with its points foretold (world-models/town/polish/south/__init__.py, foretold() and creased(),
// which these two undo and match): each new corner is how far it lies from the parallelogram its neighbour makes, and which way it looks is worked out from the faces round it.
const EDGE = Math.cos((68 * Math.PI) / 180);                          // faces that meet at more are an edge: a pot of eight sides is a round pot, and a block's bevel its soft edge
const edges = { keys: new Float64Array(65536).fill(-1), over: new Uint16Array(65536) };      // left clear by each shape for the next
function foretold(g) {
  const step = g.userData.foretold;
  const { position, color } = g.attributes;
  const from = position.isInterleavedBufferAttribute ? position.data.array : position.array;
  const wide = from.length / position.count;
  const I = new Uint32Array(g.index.array);
  const P = new Int32Array(position.count * 3);
  const K = new Uint8Array(color.array);
  const { keys, over } = edges;
  const t = [0, 0, 0];
  let fresh = 0;
  for (let i = 0; i < I.length; i += 3) {
    for (let k = 0; k < 3; k += 1) {
      const v = fresh - I[i + k];
      I[i + k] = v;
      t[k] = v;
      if (v < fresh) continue;
      fresh += 1;
      const near = k ? t[k - 1] : v - 1;
      let d = -1;
      if (k === 2) {
        const h = ((t[1] * 40503 + t[0]) >>> 0) & 65535;
        if (keys[h] === t[1] * 65536 + t[0]) d = over[h];
      }
      for (let c = 0; c < 3; c += 1) {
        const u = from[v * wide + c] & 0xffff;
        P[v * 3 + c] = ((((u & 1) ? -((u + 1) >> 1) : u >> 1) + (near < 0 ? 0 : d < 0 ? P[near * 3 + c] : P[t[0] * 3 + c] + P[t[1] * 3 + c] - P[d * 3 + c])) << 16) >> 16;
      }
      if (near >= 0) for (let c = 0; c < 4; c += 1) K[v * 4 + c] += K[near * 4 + c];
    }
    for (let k = 0; k < 3; k += 1) {
      const a = t[k];
      const b = t[(k + 1) % 3];
      const h = ((a * 40503 + b) >>> 0) & 65535;
      keys[h] = a * 65536 + b;
      over[h] = t[(k + 2) % 3];
    }
  }
  for (let i = 0; i < I.length; i += 3) for (let k = 0; k < 3; k += 1) keys[((I[i + k] * 40503 + I[i + ((k + 1) % 3)]) >>> 0) & 65535] = -1;
  const Attribute = g.index.constructor;
  const made = creased(P, K, I);
  const Q = new Int16Array(made.P.length);
  for (let i = 0; i < Q.length; i += 1) Q[i] = made.P[i] * step;
  g.setAttribute('position', new Attribute(Q, 3, true));
  g.setAttribute('normal', new Attribute(made.N, 3, true));
  g.setAttribute('color', new Attribute(made.K, 4, true));
  g.setIndex(new Attribute(made.P.length / 3 > 65535 ? made.I : new Uint16Array(made.I), 1));
}
const slots = new Int32Array(1 << 18);                               // where each place's number is, by a hash of the place: cleared before each shape
function creased(P, K, I) {
  const n = I.length;
  const count = P.length / 3;
  const place = new Uint32Array(count);
  const of = slots;
  let mask = 1023;
  while (mask < count * 2) mask = mask * 2 + 1;
  of.fill(0, 0, mask + 1);
  let places = 0;
  const at_ = new Uint32Array(count);                                 // a corner of the file that is at each place
  for (let v = 0; v < count; v += 1) {
    const x = P[v * 3];
    const y = P[v * 3 + 1];
    const z = P[v * 3 + 2];
    let h = (Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791));
    h = Math.imul(h ^ (h >>> 15), 2246822507);
    h = (h ^ (h >>> 13)) & mask;
    for (;;) {
      const k = of[h] - 1;
      if (k < 0) {
        of[h] = places + 1;
        at_[places] = v;
        place[v] = places;
        places += 1;
        break;
      }
      const o = at_[k] * 3;
      if (P[o] === x && P[o + 1] === y && P[o + 2] === z) {
        place[v] = k;
        break;
      }
      h = (h + 1) & mask;
    }
  }
  const F = new Float32Array(n);                                      // each face's way
  const W = new Float32Array(n);                                      // each corner's weight: the face's size by how wide it opens there
  const first = new Int32Array(places).fill(-1);
  const next = new Int32Array(n);
  for (let i = 0; i < n; i += 3) {
    const a = I[i] * 3;
    const b = I[i + 1] * 3;
    const c = I[i + 2] * 3;
    const ux = P[b] - P[a];
    const uy = P[b + 1] - P[a + 1];
    const uz = P[b + 2] - P[a + 2];
    const vx = P[c] - P[b];
    const vy = P[c + 1] - P[b + 1];
    const vz = P[c + 2] - P[b + 2];
    const wx = P[a] - P[c];
    const wy = P[a + 1] - P[c + 1];
    const wz = P[a + 2] - P[c + 2];
    const x = uy * vz - uz * vy;
    const y = uz * vx - ux * vz;
    const z = ux * vy - uy * vx;
    const size = Math.sqrt(x * x + y * y + z * z) || 1e-9;
    F[i] = x / size;
    F[i + 1] = y / size;
    F[i + 2] = z / size;
    const u = Math.sqrt(ux * ux + uy * uy + uz * uz) || 1e-9;
    const v = Math.sqrt(vx * vx + vy * vy + vz * vz) || 1e-9;
    const w = Math.sqrt(wx * wx + wy * wy + wz * wz) || 1e-9;
    W[i] = size * Math.acos(Math.max(-1, Math.min(1, -(ux * wx + uy * wy + uz * wz) / (u * w))));
    W[i + 1] = size * Math.acos(Math.max(-1, Math.min(1, -(vx * ux + vy * uy + vz * uz) / (v * u))));
    W[i + 2] = size * Math.acos(Math.max(-1, Math.min(1, -(wx * vx + wy * vy + wz * vz) / (w * v))));
    for (let k = i; k < i + 3; k += 1) {
      const at = place[I[k]];
      next[k] = first[at];
      first[at] = k;
    }
  }
  const same = new Int32Array(count).fill(-1);                        // the corners made of a corner of the file, each to the next
  const later = new Int32Array(n);
  const from = new Uint32Array(n);
  const N = new Int8Array(n * 3);
  const J = new Uint32Array(n);
  let made = 0;
  for (let i = 0; i < n; i += 1) {
    const f = i - (i % 3);
    const fx = F[f];
    const fy = F[f + 1];
    const fz = F[f + 2];
    let x = 0;
    let y = 0;
    let z = 0;
    for (let o = first[place[I[i]]]; o >= 0; o = next[o]) {
      const h = o - (o % 3);
      if (h !== f && fx * F[h] + fy * F[h + 1] + fz * F[h + 2] <= EDGE) continue;
      x += F[h] * W[o];
      y += F[h + 1] * W[o];
      z += F[h + 2] * W[o];
    }
    const by = 126 / (Math.sqrt(x * x + y * y + z * z) || 1);
    x = Math.round(x * by);
    y = Math.round(y * by);
    z = Math.round(z * by);
    const v = I[i];
    let at = same[v];
    while (at >= 0 && (N[at * 3] !== x || N[at * 3 + 1] !== y || N[at * 3 + 2] !== z)) at = later[at];
    if (at < 0) {
      at = made;
      made += 1;
      later[at] = same[v];
      same[v] = at;
      from[at] = v;
      N[at * 3] = x;
      N[at * 3 + 1] = y;
      N[at * 3 + 2] = z;
    }
    J[i] = at;
  }
  const out = { P: new Int32Array(made * 3), N: N.slice(0, made * 3), K: new Uint8Array(made * 4), I: J };
  for (let i = 0; i < made; i += 1) {
    const v = from[i];
    for (let c = 0; c < 3; c += 1) out.P[i * 3 + c] = P[v * 3 + c];
    for (let c = 0; c < 4; c += 1) out.K[i * 4 + c] = K[v * 4 + c];
  }
  return out;
}

// unstep() at one go; unstepped() with a turn for the page wherever pace() gives it one, and once for whoever else asks for the same model meanwhile.
export function unstep(model) {
  whole(unstepping(model));
}
const jobs = new WeakMap();
export function unstepped(model, pace) {
  if (!jobs.has(model)) jobs.set(model, sliced(unstepping(model), pace));
  return jobs.get(model);
}
function* unstepping(model) {
  if (model.userData.whole) return;
  model.userData.whole = true;
  const { planes } = model.userData;
  const done = new Set();
  const all = [];
  model.traverse((o) => { if (o.geometry) all.push(o); });
  for (const o of all) {
    yield;
    if (o.geometry.userData.foretold) {
      if (done.has(o.geometry)) continue;
      done.add(o.geometry);
      for (const list of [...Object.values(o.geometry.attributes), o.geometry.index]) rows(list, false);
      foretold(o.geometry);
      continue;
    }
    if (planes && !o.geometry.userData.grain) {
      for (const [name, attribute] of Object.entries(o.geometry.attributes)) if (!done.has(attribute)) {
        done.add(attribute);
        rows(attribute, o.isMesh && (name === 'position' || name === 'normal'));
      }
    }
    const { index } = o.geometry;
    if (!index || done.has(index)) continue;
    done.add(index);
    const { grain, planes: own } = o.geometry.userData;                // a figure says so for itself
    if (grain ? own : planes) rows(index, false);
    const a = index.array;
    let at = 0;
    for (let i = 0; i < a.length; i += 1) {
      at += (a[i] & 1) ? -((a[i] + 1) >> 1) : a[i] >> 1;
      a[i] = at;                                                      // a Uint16Array: modulo 65536
      at = a[i];
    }
  }
}

// A mesh as several over the same points, by where each triangle's middle is: { key: mesh }. to(x, z) names the key.
export function divide({ THREE }, mesh, to) {
  const { index, attributes } = mesh.geometry;
  const by = new Map();
  const v = new THREE.Vector3();
  const mid = new THREE.Vector3();
  for (let i = 0; i < index.count; i += 3) {
    mid.set(0, 0, 0);
    for (let k = 0; k < 3; k += 1) mid.add(v.fromBufferAttribute(attributes.position, index.getX(i + k)));
    mid.divideScalar(3).applyMatrix4(mesh.matrixWorld);
    const key = to(mid.x, mid.z);
    if (!by.has(key)) by.set(key, []);
    by.get(key).push(index.getX(i), index.getX(i + 1), index.getX(i + 2));
  }
  return [...by].map(([key, list]) => {
    const g = new THREE.BufferGeometry();
    for (const [name, a] of Object.entries(attributes)) g.setAttribute(name, a);
    g.setIndex(list);
    return [key, new THREE.Mesh(g, mesh.material)];
  });
}

// A mesh of the backdrop's with its facets smoothed over: every corner at one place takes the sum of the faces that meet there.
export function smoothed({ THREE }, mesh) {
  const g = (mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry.clone());
  const { position } = g.attributes;
  const [a, b, c] = [0, 1, 2].map(() => new THREE.Vector3());
  const at = new Map();
  const keys = [];
  for (let i = 0; i < position.count; i += 3) {
    [a, b, c].forEach((v, k) => v.fromBufferAttribute(position, i + k).multiply(mesh.scale));
    const three = [a, b, c].map((v) => Math.round(v.x * 20) + ',' + Math.round(v.y * 20) + ',' + Math.round(v.z * 20));
    const n = b.sub(a).cross(c.sub(a));                               // as long as the face is large: a sliver counts for little
    for (const key of three) {
      keys.push(key);
      at.set(key, (at.get(key) ?? new THREE.Vector3()).add(n));
    }
  }
  const N = new Float32Array(position.count * 3);
  keys.forEach((key, i) => b.copy(at.get(key)).normalize().toArray(N, i * 3));
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
  return new THREE.Mesh(g, mesh.material);
}

export function gather({ THREE }) {
  const pieces = [];
  let verts = 0;
  let count = 0;
  const v = new THREE.Vector3();
  const flat = new THREE.Matrix4();
  return {
    // One mesh, placed by matrix, in a paint (painter()).
    add(mesh, matrix, paint) {
      const { position, normal, color } = mesh.geometry.attributes;
      const index = mesh.geometry.index;
      pieces.push({ position, normal, color, index, matrix: matrix.clone(), paint });
      verts += position.count;
      count += index ? index.count : position.count;
    },
    build() {
      const P = new Float32Array(verts * 3);
      const N = new Int8Array(verts * 4);
      const C = new Float32Array(verts * 3);
      const A = new Uint8Array(verts * 4);
      const K = new Uint8Array(verts * 4);
      const I = verts > 65535 ? new Uint32Array(count) : new Uint16Array(count);
      let o = 0;
      let e = 0;
      for (const { position, normal, color, index, matrix, paint } of pieces) {
        flat.copy(matrix).invert().transpose();                      // normals under a matrix that also scales
        const four = color?.itemSize === 4;
        for (let i = 0; i < position.count; i += 1) {
          const k = o + i;
          v.fromBufferAttribute(position, i).applyMatrix4(matrix).toArray(P, k * 3);
          v.fromBufferAttribute(normal, i).transformDirection(flat);
          N[k * 4] = v.x * 127;
          N[k * 4 + 1] = v.y * 127;
          N[k * 4 + 2] = v.z * 127;
          let shade = 1;
          let sky = 1;
          if (color && paint.light < 60) {                           // a light has no shade
            if (four) {
              shade = CREASE(color.getX(i)) * (color.getZ(i) * 255) / TONE;
              sky = color.getY(i);
            } else shade = 1 - 0.68 * (1 - color.getX(i));
          }
          C[k * 3] = paint.color.r * shade;
          C[k * 3 + 1] = paint.color.g * shade;
          C[k * 3 + 2] = paint.color.b * shade;
          A[k * 4] = paint.rough;
          A[k * 4 + 1] = paint.light;
          A[k * 4 + 2] = paint.finish;
          A[k * 4 + 3] = sky * 255;
          K[k * 4] = color ? Math.round(color.getW(i) * 255) : 0;
        }
        const n = index ? index.count : position.count;
        for (let i = 0; i < n; i += 1) I[e + i] = o + (index ? index.getX(i) : i);
        o += position.count;
        e += n;
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(P, 3));
      g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true));
      g.setAttribute('color', new THREE.BufferAttribute(C, 3));
      g.setAttribute('vlAux', new THREE.BufferAttribute(A, 4));
      g.setAttribute('vlPart', new THREE.BufferAttribute(K, 4));
      g.setIndex(new THREE.BufferAttribute(I, 1));
      g.computeBoundingSphere();
      return g;
    },
  };
}

// The pieces a model file lays more than once: its part-<key> meshes and its lay-<n> points, one point an
// instance. Each is written out into its group's pile (index.js), a leaf's or a blade's card into the cards'. A piece laid often keeps what the
// shader is to know of it, its place on itself and a number of its own (finish.js, vVlOwn); one laid a few times is as the wall it stands by.
const ENOUGH = { times: 24, triangles: 1400 };
const CUT = new Set(['frond', 'sprig', 'needle', 'broad', 'blade', 'crown'].map((k) => FINISH[k]));
const OWN = new Set(['tile', 'slate', 'basalt', 'slab'].map((k) => FINISH[k]));
const KNOWS = new Set(['hung', 'glaze', 'glass', 'phial', 'wicker', 'flame', 'lamp', 'bread', 'leather', 'painted', 'clay', 'char', 'fruit', 'cap'].map((k) => FINISH[k]));      // these are drawn by where on the piece a spot is, however few of it there are
const SOFT = new Set(['blaze', 'fall', 'spray', 'splash'].map((k) => FINISH[k]));      // fire and falling water: laid over what is behind them
// A tree's leaves are one mesh of cards (flora.py, Leafage; userData.sown), written out tree by tree in a material that knows each card by
// its corners. Of other cards (scrub, pots, grass) the file has a third or so: each is laid again here, turned about its own stalk and set
// a little aside, which costs a visitor nothing to fetch. [turn, aside along x and z, up, size], in the card's own size.
const AGAIN = [[2.1, 0.22, 0.13, 0.05, 0.92], [4.0, -0.17, -0.21, -0.12, 0.84], [5.3, 0.06, -0.26, -0.24, 0.94]];
const TWICE = new Map([['frond', 3], ['needle', 3], ['sprig', 3], ['broad', 3], ['blade', 2], ['crown', 0]].map(([k, n]) => [FINISH[k], n]));
// A tree's leaves the same way: each card of its mesh is laid again beside itself, [turn, aside, out, up, size], where the crown is
// open enough to need it.
const THICK = new Map([['frond', 1], ['needle', 2], ['sprig', 2]].map(([k, n]) => [FINISH[k], n]));
const BESIDE = [[1.25, 0.34, -0.10, 0.16, 0.94], [-1.05, -0.36, -0.16, -0.14, 1.02]];
// What bundle.js tree() takes: C a corner's shade, side of its card and open sky, K how far up its card it is and the card's number. The cards are
// in an order of no meaning, every card once before any again, so any first part of them is a thinner crown.
function leaves({ THREE }, mesh, more) {
  const { position, normal, color } = mesh.geometry.attributes;
  const cards = position.count / 4;                                   // export_site.py writes a card's corners together, round it from its foot
  const n = cards * 4 * (1 + more);
  const out = { n, P: new Float32Array(n * 3), N: new Float32Array(n * 3), C: new Float32Array(n * 4), K: new Float32Array(n * 2), I: new Uint32Array(cards * 6 * (1 + more)), once: cards * 6 };
  const p = [0, 1, 2, 3].map(() => new THREE.Vector3());
  const [foot, up, side, away, q] = [0, 1, 2, 3, 4].map(() => new THREE.Vector3());
  let stride = Math.max(1, Math.round(cards * 0.618));
  const shares = (a, b) => (b ? shares(b, a % b) : a);
  while (shares(stride, cards) !== 1) stride += 1;
  let v = 0;
  for (let k = 0; k <= more; k += 1) for (let at = 0; at < cards; at += 1) {
    const c = (at * stride) % cards;
    p.forEach((a, j) => a.fromBufferAttribute(position, c * 4 + j).applyMatrix4(mesh.matrixWorld));
    foot.addVectors(p[0], p[1]).multiplyScalar(0.5);
    up.addVectors(p[2], p[3]).multiplyScalar(0.5).sub(foot);
    side.subVectors(p[1], p[0]).multiplyScalar(0.5);
    away.crossVectors(up, side).multiplyScalar(1 / up.length());
    const [turn, aside, off, high, size] = k ? BESIDE[k - 1] : [0, 0, 0, 0, 1];
    out.I.set([v, v + 1, v + 2, v, v + 2, v + 3], (v / 4) * 6);
    for (let j = 0; j < 4; j += 1, v += 1) {
      const i = c * 4 + j;
      const right = j === 1 || j === 2;
      const s = (right ? size : -size);
      q.copy(foot).addScaledVector(side, 2 * aside + s * Math.cos(turn)).addScaledVector(away, 2 * off + s * Math.sin(turn)).addScaledVector(up, high + (j > 1 ? size : 0)).toArray(out.P, v * 3);
      out.N.set([normal.getX(i), normal.getY(i), normal.getZ(i)], v * 3);
      out.C.set([color.getX(i) * color.getZ(i), right ? 1 : 0, 0, color.getY(i)], v * 4);        // its shade, times half its tone (128 is none)
      out.K.set([j > 1 ? 1 : 0, ((((Math.round(color.getW(i) * 255) >> 2) + 23 * k) % 64) * 4) / 255], v * 2);
    }
  }
  return out;
}

// A laid piece in its own size.
function seated({ THREE }, mesh) {
  const g = mesh.geometry.clone();
  const { position } = mesh.geometry.attributes;
  const P = new Float32Array(position.count * 3);
  const v = new THREE.Vector3();
  for (let i = 0; i < position.count; i += 1) v.fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld).toArray(P, i * 3);
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  return { geometry: g };
}
// The same in a box a metre each way, its middle over nought and its foot on it, with what makes that its own size again: so the shader knows how far
// up and across any piece a spot is, whatever size it was made (finish.js, vVlOwn, vVlSeed.y).
const ACROSS = new Set([...[...KNOWS].filter((k) => k !== FINISH.hung), ...['wood', 'painted', 'stone', 'clay', 'metal', 'bronze'].map((k) => FINISH[k])]);
function boxed({ THREE }, geometry) {
  geometry.computeBoundingBox();
  const size = geometry.boundingBox.getSize(new THREE.Vector3()).max(new THREE.Vector3(1e-4, 1e-4, 1e-4));
  const mid = geometry.boundingBox.getCenter(new THREE.Vector3());
  const unit = new THREE.Matrix4().makeScale(size.x, size.y, size.z).setPosition(mid.x, geometry.boundingBox.min.y, mid.z);
  const g = geometry.clone().applyMatrix4(unit.clone().invert());
  const { normal } = geometry.attributes;
  const N = new Float32Array(normal.count * 3);
  for (let i = 0; i < normal.count; i += 1) N.set([normal.getX(i) * size.x, normal.getY(i) * size.y, normal.getZ(i) * size.z], i * 3);
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
  return { geometry: g, unit };
}
// From afar (sight.js) a house's small things are not worth their triangles. A laid piece no thicker than FINE is drawn near by alone, and one
// that is much like a box (a shutter, a bracket, a jar) has its box drawn for it from there on.
const FINE = 0.12;
const BOXY = { most: 1.5, least: 40, full: 0.6 };                     // metres, triangles, and how much of its box's surface its own must be
const WHOLE = /^(until-.*|porch|middle|drum.*)$/;                            // the Workshop's front and the fountain are looked at from everywhere
function boxFor({ THREE }, mesh) {
  const { position, color } = mesh.geometry.attributes;
  const { index } = mesh.geometry;
  mesh.geometry.computeBoundingBox();
  const size = mesh.geometry.boundingBox.getSize(new THREE.Vector3());
  const [a, b, c] = [0, 1, 2].map(() => new THREE.Vector3());
  let area = 0;
  for (let i = 0; i < index.count; i += 3) {
    [a, b, c].forEach((v, k) => v.fromBufferAttribute(position, index.getX(i + k)));
    area += b.sub(a).cross(c.sub(a)).length() / 2;
  }
  if (index.count / 3 < BOXY.least || area < BOXY.full * 2 * (size.x * size.y + size.y * size.z + size.z * size.x)) return null;
  const g = new THREE.BoxGeometry(size.x, size.y, size.z);
  const mid = mesh.geometry.boundingBox.getCenter(new THREE.Vector3());
  g.translate(mid.x, mid.y, mid.z);
  let shade = 0;
  for (let i = 0; i < color.count; i += 1) shade += color.getX(i) / color.count;
  g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(24 * 4).map((_, i) => (i % 4 === 0 ? shade : i % 4 === 2 ? TONE / 255 : 1)), 4));
  return new THREE.Mesh(g);
}

// pile(sort, group): where a group's 'solid' pieces go, its 'cards' (leaves and grass) and its 'soft' (fire and falling water). apart(group): the groups that
// count together for how often a piece is laid have one name here.
// A light adrift: a round 'lit-wisp' that is laid, which the files hold as a ball of fourteen or twenty faces and near the eye was a white polygon. It is drawn
// as a card about its middle, turned to the eye (material.js; finish.js, CUTOUT). What is laid of the same ball pressed flat is a mushroom's spot, and stays.
const MOTE = { paint: 'lit-wisp', wide: 5.5, least: 0.075, most: 0.05 };      // its card, in radii each way, and at least so many metres; and the largest ball that drifts
function moteCard({ THREE }) {
  const g = new THREE.BufferGeometry();
  const four = (list, n) => new THREE.BufferAttribute(new Float32Array(list), n);
  g.setAttribute('position', four([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0], 3));
  g.setAttribute('normal', four([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3));
  g.setAttribute('color', four(Array(16).fill(1), 4));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  return { geometry: g };
}
// What of a model stands by itself: its meshes, but for the groups named.
function standing(model, but) {
  const out = [];
  for (const o of model.children) if (!but.test(o.name)) o.traverse((m) => { if (m.isMesh && m.geometry.index) out.push(m); });
  return out;
}
export const lays = (ctx, model, paint, pile, apart, pace) => sliced(laying(ctx, model, paint, pile, apart), pace);
function* laying(ctx, model, paint, pile, apart) {
  const { THREE } = ctx;
  const of = new Map();
  for (const o of model.children) if (o.name.startsWith('part-')) of.set(o.name.slice(5), { mesh: o, uses: [] });
  for (const o of model.children) if (o.name.startsWith('lay-')) of.get(o.userData.part)?.uses.push(o);
  const M = new THREE.Matrix4();
  const at = new THREE.Matrix4();
  const read = ({ position, _x: x, _y: y, _z: z }, i) => M.set(
    x.getX(i), y.getX(i), z.getX(i), position.getX(i),
    x.getY(i), y.getY(i), z.getY(i), position.getY(i),
    x.getZ(i), y.getZ(i), z.getZ(i), position.getZ(i), 0, 0, 0, 1);
  const gone = (u, i, triangles) => (u.userData.gone ? { list: u.userData.gone.list, at: u.userData.gone.at + i * triangles } : null);      // buried.js
  const own = (color, i) => ({ shade: color.getX(i), sky: color.getY(i), tone: (color.getZ(i) * 255) / TONE });
  // One shade for a whole paving stone would darken it to its edges under a table's leg or a jar.
  // A stone inside one of the piazza's shops sees no sky: raised with the rest it had the aurora on it.
  const shop = () => Math.abs(M.elements[12]) > 27.5 && Math.abs(M.elements[12]) < 36 && M.elements[14] > 38 && M.elements[14] < 78;
  const open = (o, finish) => (finish === FINISH.slab ? { ...o, shade: Math.max(o.shade, 0.86), sky: shop() ? Math.min(o.sky, 0.25) : Math.max(o.sky, 0.8) } : o);
  const count = (uses) => uses.reduce((n, u) => n + u.geometry.attributes.position.count, 0);
  const foot = FOOT_MAP && model.children.some((o) => o.name.startsWith('fc-') || o.name === 'west' || o.name === 'east' || o.name.startsWith('west_') || o.name.startsWith('east_')) && paint.mode ? footing(ctx, paint.mode) : null;
  if (foot) {
    model.updateMatrixWorld(true);
    for (const m of standing(model, /^(part|lay|fig|until)-|^(ground|line)$/)) {
      yield;
      if (LIES.has(paint(m.material.name).finish)) continue;
      m.geometry.computeBoundingBox();
      const box = m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld);
      if (box.min.y < FOOT.low[1] && box.max.y > FOOT.low[1]) treads(foot.raw, m.geometry, m.matrixWorld);
    }
    for (const { mesh, uses } of of.values()) {
      yield;
      if (mesh.userData.sown === true) continue;
      mesh.geometry.computeBoundingSphere();
      const { center, radius } = mesh.geometry.boundingSphere;
      for (const u of uses) if (!LIES.has(paint(u.material.name).finish)) for (let i = 0; i < u.geometry.attributes.position.count; i += 1) {
        at.multiplyMatrices(read(u.geometry.attributes, i), mesh.matrixWorld);
        const r = radius * at.getMaxScaleOnAxis();
        const y = at.elements[1] * center.x + at.elements[5] * center.y + at.elements[9] * center.z + at.elements[13];
        if (r > 0.045 && y - r < FOOT.low[1] && y + r > FOOT.low[1]) treads(foot.raw, mesh.geometry, at);
      }
    }
    yield* soften(foot);
  }
  const street = FOOT_MAP && paint.mode && model.children.some((o) => o.name === 'street') ? footing(ctx, paint.mode, STREET) : null;
  if (street) {
    const top = STREET.low[1] + 0.14;
    model.updateMatrixWorld(true);
    for (const m of standing(model, /^(part|lay|fig|until)-|^(ground|line|verge)$/)) {
      yield;
      if (LIES.has(paint(m.material.name).finish)) continue;
      m.geometry.computeBoundingBox();
      if (m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld).min.y < top) treads(street.raw, m.geometry, m.matrixWorld, STREET);
    }
    for (const { mesh, uses } of of.values()) {
      yield;
      if (mesh.userData.sown === true) continue;
      mesh.geometry.computeBoundingSphere();
      const { center, radius } = mesh.geometry.boundingSphere;
      for (const u of uses) if (!LIES.has(paint(u.material.name).finish)) for (let i = 0; i < u.geometry.attributes.position.count; i += 1) {
        at.multiplyMatrices(read(u.geometry.attributes, i), mesh.matrixWorld);
        const r = radius * at.getMaxScaleOnAxis();
        const y = at.elements[1] * center.x + at.elements[5] * center.y + at.elements[9] * center.z + at.elements[13];
        if (r > 0.045 && y - r < top && y + r > STREET.low[0]) treads(street.raw, mesh.geometry, at, STREET);
      }
    }
    yield* soften(street);
  }
  for (const { mesh, uses } of of.values()) {
    yield;
    mesh.updateMatrixWorld(true);
    const tris = mesh.geometry.index.count / 3;
    const all = count(uses);
    const by = new Map();                                             // one card shape serves leaves and water alike, one shape several groups
    for (const u of uses) {
      const { finish } = paint(u.material.name);
      const key = finish + '|' + u.userData.group;
      by.set(key, [...(by.get(key) ?? []), u]);
    }
    // The card's place if a piece is a light adrift, else null.
    let ball = 0;
    if (uses.some((u) => u.material.name === MOTE.paint)) {
      mesh.geometry.computeBoundingSphere();
      ball = mesh.geometry.boundingSphere.radius * mesh.scale.x;
    }
    const adrift = (u, i) => {
      if (!ball || u.material.name !== MOTE.paint) return null;
      const e = read(u.geometry.attributes, i).elements;
      const [a, b, c] = [0, 4, 8].map((k) => Math.hypot(e[k], e[k + 1], e[k + 2]));
      const r = ball * a;
      if (b < a * 0.8 || c < a * 0.8 || r > MOTE.most) return null;
      const d = 2 * Math.max(MOTE.least, r * MOTE.wide);
      return at.makeScale(d, d, r * 20).setPosition(e[12], e[13] - d / 2, e[14]);
    };
    if (ball) {
      const card = moteCard(ctx);
      for (const u of uses) for (let i = 0; i < u.geometry.attributes.position.count; i += 1) {
        const place = adrift(u, i);
        if (place) pile('soft', u.userData.group).add(card, place, { ...paint(MOTE.paint), finish: FINISH.mote }, { laid: own(u.geometry.attributes.color, i), own: true, card: 0 });
      }
    }
    let like = null;
    let own_ = null;
    let rowed_ = null;
    let box_ = null;
    const grown = new Map();
    for (const some of by.values()) {
      const { finish } = paint(some[0].material.name);
      const group = some[0].userData.group;
      if (mesh.userData.sown === true) {
        const more = THICK.get(paint(uses[0].material.name).finish) ?? 0;      // a mesh is thickened once, for whatever is laid of it first
        if (!grown.has(more)) grown.set(more, leaves(ctx, mesh, more));
        for (const u of some) for (let i = 0; i < u.geometry.attributes.position.count; i += 1) pile('cards', group).tree(grown.get(more), read(u.geometry.attributes, i), paint(u.material.name), own(u.geometry.attributes.color, i), paint(u.material.name).leaf ? { tree: 0 } : {});      // a climber's is no tree: a hundred of them are of the ground they stand on
        continue;
      }
      if (SOFT.has(finish)) {
        own_ ??= seated(ctx, mesh);
        for (const u of some) for (let i = 0; i < u.geometry.attributes.position.count; i += 1) pile('soft', group).add(own_, read(u.geometry.attributes, i), paint(u.material.name), { laid: own(u.geometry.attributes.color, i), own: true, card: finish === FINISH.spray ? undefined : 0 });      // a rope of water is round
        continue;
      }
      if (CUT.has(finish)) {
        own_ ??= seated(ctx, mesh);
        const again = [null, ...AGAIN.slice(0, TWICE.get(finish)).map(([turn, x, z, y, s]) => new THREE.Matrix4().makeRotationY(turn).scale(new THREE.Vector3(s, s, s)).setPosition(x, y, z))];
        const rows = finish === FINISH.blade;                          // grass: each card is cut to its blades (blades.js)
        if (rows) rowed_ ??= inRows(ctx, own_);
        for (const [card, turned] of again.entries()) for (const u of some) for (let i = 0; i < u.geometry.attributes.position.count; i += 1) {
          read(u.geometry.attributes, i);
          pile('cards', group).add(rows ? rowed_ : own_, turned ? at.multiplyMatrices(M, turned) : M, paint(u.material.name), { laid: own(u.geometry.attributes.color, i), own: true, card, rows, vast: finish === FINISH.crown });
        }
        continue;
      }
      const often = OWN.has(finish) ? all : count(uses.filter((u) => apart(u.userData.group) === apart(group) && !CUT.has(paint(u.material.name).finish) && !SOFT.has(paint(u.material.name).finish)));      // the first are painted by the piece (finish.js): one that is laid often stays a piece in every group
      if (KNOWS.has(finish) || (often >= ENOUGH.times && (often * tris >= ENOUGH.triangles || finish === FINISH.basalt))) {
        own_ ??= seated(ctx, mesh);
        const kind = finish === FINISH.tile || finish === FINISH.slate ? KIND.near : KIND.all;      // a roof's covering lies on its slopes in one paint
        const across = ACROSS.has(finish) ? (box_ ??= boxed(ctx, own_.geometry)) : null;
        for (const u of some) for (let i = 0; i < u.geometry.attributes.position.count; i += 1) if (!adrift(u, i)) pile('solid', group).add(across ?? own_, across ? at.multiplyMatrices(read(u.geometry.attributes, i), across.unit) : read(u.geometry.attributes, i), paint(u.material.name), { laid: open(own(u.geometry.attributes.color, i), finish), own: true, kind, gone: gone(u, i, tris) });
        continue;
      }
      mesh.geometry.computeBoundingBox();
      const [wide, thick] = mesh.geometry.boundingBox.getSize(new THREE.Vector3()).multiply(mesh.scale).toArray().sort((p, q) => q - p);    // its second side: a slat is as fine as it is narrow
      const whole = WHOLE.test(group);
      for (const u of some) for (let i = 0; i < u.geometry.attributes.position.count; i += 1) {
        if (adrift(u, i)) continue;
        const scale = read(u.geometry.attributes, i).getMaxScaleOnAxis();
        const box = !whole && wide * scale < BOXY.most ? (like ??= boxFor({ THREE }, mesh) ?? 'none') : null;
        const laid = open(own(u.geometry.attributes.color, i), finish);
        at.multiplyMatrices(M, mesh.matrixWorld);
        if (box?.isMesh) pile('solid', group).add(box, at, paint(u.material.name), { laid, kind: KIND.far });
        pile('solid', group).add(mesh, at, paint(u.material.name), { laid, kind: !whole && (box?.isMesh || thick * scale < FINE) ? KIND.near : KIND.all, gone: gone(u, i, tris) });
      }
    }
  }
}
