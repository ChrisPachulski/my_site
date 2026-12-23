// The village's geometry, gathered: every mesh that is drawn once, painted by its material's name and
// joined into a few large meshes (by where they stand, so the frustum still leaves out what is behind
// the visitor). A piece laid many times is one instanced mesh instead (lays()). A figure's parts are
// gathered like a wall, each vertex numbered with the bone it turns with.
//
// A model's COLOR_0 is four numbers (world-models/town/export_site.py): the crevice shade, how much of the
// open sky the spot sees, the piece's own tone, and a figure's bone or the way a board's grain runs. The backdrop's (world-models/village)
// is a grey: the shade alone.
import { GLOW, PAINT, TOWN, TUNED } from './paint.js';
import { FINISH } from './finish.js';

const FINISH_OF = {
  tile: 'tile', tileDark: 'tile', slate: 'tile', slateCool: 'tile',
  stucco: 'plaster', stuccoRose: 'plaster', stuccoPale: 'plaster', plaster: 'plaster', plasterCool: 'plaster', dado: 'plaster',
  grass: 'earth', dirt: 'earth', hill: 'hill', hillFar: 'hill', inlay: 'inlay',
};
const ROUGH = { stone: 0.88, brick: 0.92, metal: 0.42, plaster: 0.94, earth: 1, tile: 0.86, slate: 0.72, wood: 0.8, cloth: 0.95, leaf: 0.95, flat: 0.82, scale: 0.5, gloss: 0.25, glass: 0.4, water: 0.14, beam: 1, marble: 0.7, granite: 0.6, slab: 0.86, basalt: 0.8, bronze: 0.46, brass: 0.46, dado: 0.9, infill: 0.94, window: 0.35, ashlar: 0.9, drum: 0.94, clay: 0.86, room: 0.95, flame: 0.9, counter: 0.5, seal: 0.45, frond: 0.95, sprig: 0.85, blaze: 1, fall: 0.3, spray: 0.3, splash: 0.5, needle: 0.9, broad: 0.8, blade: 0.95, crown: 1, bark: 0.95 };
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
  return (name) => {
    if (!made.has(name)) {
      const [css, rough, light, finish] = read(name);
      made.set(name, { color: rig.color(css), rough: Math.round(rough * 255), light: Math.min(255, Math.round(light * 60)), finish: FINISH[finish] });
    }
    return made.get(name);
  };
}

// The town's index lists are stored as the steps between their numbers (export_site.py, STEPS): turned back
// into numbers, once, in place.
export function unstep(model) {
  if (model.userData.whole) return;
  model.userData.whole = true;
  const done = new Set();
  model.traverse((o) => {
    const index = o.geometry?.index;
    if (!index || done.has(index)) return;
    done.add(index);
    const a = index.array;
    let at = 0;
    for (let i = 0; i < a.length; i += 1) {
      at += (a[i] & 1) ? -((a[i] + 1) >> 1) : a[i] >> 1;
      a[i] = at;                                                      // a Uint16Array: modulo 65536
      at = a[i];
    }
  });
}

export function gather({ THREE }) {
  const pieces = [];
  let verts = 0;
  let count = 0;
  const v = new THREE.Vector3();
  const flat = new THREE.Matrix4();
  return {
    // One mesh, placed by matrix, in a paint (painter()). laid: the instance's own { shade, sky, tone },
    // over the mesh's.
    add(mesh, matrix, paint, laid = null) {
      const { position, normal, color } = mesh.geometry.attributes;
      const index = mesh.geometry.index;
      pieces.push({ position, normal, color, index, matrix: matrix.clone(), paint, laid });
      verts += position.count;
      count += index ? index.count : position.count;
    },
    size: () => count / 3,
    // soft: how much of a grey's baked shade is kept. A wall of the backdrop is a few large triangles, over
    // which a corner's shade runs in long smears; under an open sky they read as dirt.
    build({ parts = false, soft = 0.68 } = {}) {
      const P = new Float32Array(verts * 3);
      const N = new Int8Array(verts * 4);
      const C = new Float32Array(verts * 3);
      const A = new Uint8Array(verts * 4);
      const K = parts ? new Uint8Array(verts * 4) : null;
      const I = verts > 65535 ? new Uint32Array(count) : new Uint16Array(count);
      let o = 0;
      let e = 0;
      for (const { position, normal, color, index, matrix, paint, laid } of pieces) {
        flat.copy(matrix).invert().transpose();                      // normals under a matrix that also scales
        const four = color?.itemSize === 4;
        const grained = four && !parts && !laid;                     // a board's fourth byte: which way its grain runs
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
            } else shade = 1 - soft * (1 - color.getX(i));
            if (laid) {
              shade *= CREASE(laid.shade) * laid.tone;
              sky *= laid.sky;
            }
          }
          C[k * 3] = paint.color.r * shade;
          C[k * 3 + 1] = paint.color.g * shade;
          C[k * 3 + 2] = paint.color.b * shade;
          A[k * 4] = paint.rough;
          A[k * 4 + 1] = paint.light;
          A[k * 4 + 2] = paint.finish + (grained && paint.finish === FINISH.wood ? 64 * (Math.round(color.getW(i) * 255 / 64) % 4) : 0);
          A[k * 4 + 3] = sky * 255;
          if (K) K[k * 4] = Math.round(color.getW(i) * 255);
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
      if (K) g.setAttribute('vlPart', new THREE.BufferAttribute(K, 4));
      g.setIndex(new THREE.BufferAttribute(I, 1));
      g.computeBoundingSphere();
      return g;
    },
  };
}

// The pieces a model file lays more than once: its part-<key> meshes and its lay-<n> points, one point an
// instance. A piece laid often is drawn instanced; one laid a few times joins its group's mesh, whose
// triangles cost less than another draw call.
const ENOUGH = { times: 24, triangles: 1400 };
// Cards: always instanced, in a material of their own (finish.js, CUTOUT).
const CUT = new Set(['frond', 'sprig', 'needle', 'broad', 'blade', 'crown'].map((k) => FINISH[k]));
const SOFT = new Set(['blaze', 'fall', 'spray', 'splash'].map((k) => FINISH[k]));
// A tree's leaves are one mesh of cards (flora.py, Leafage; userData.sown), laid tree by tree in a material that knows each card by
// its corners. Of other cards (scrub, pots, grass) the file has a third or so: each is laid again here, turned about its own stalk and set
// a little aside, which costs a visitor nothing to fetch. [turn, aside along x and z, up, size], in the card's own size.
const AGAIN = [[2.1, 0.22, 0.13, 0.05, 0.92], [4.0, -0.17, -0.21, -0.12, 0.84], [5.3, 0.06, -0.26, -0.24, 0.94]];
const TWICE = new Map([['frond', 3], ['needle', 3], ['sprig', 3], ['broad', 3], ['blade', 2], ['crown', 1]].map(([k, n]) => [FINISH[k], n]));
// A tree's leaves the same way: each card of its mesh is laid again beside itself, [turn, aside, out, up, size], where the crown is
// open enough to need it. A corner knows its card (material.js, vlCard): which side, how far up, the card's number, the open sky.
const THICK = new Map([['frond', 1], ['needle', 2], ['sprig', 2]].map(([k, n]) => [FINISH[k], n]));
const BESIDE = [[1.25, 0.34, -0.10, 0.16, 0.94], [-1.05, -0.36, -0.16, -0.14, 1.02]];
function leaves({ THREE }, mesh, more) {
  const { position, normal, color } = mesh.geometry.attributes;
  const cards = position.count / 4;                                   // export_site.py writes a card's corners together, round it from its foot
  const n = cards * 4 * (1 + more);
  const P = new Float32Array(n * 3);
  const N = new Int8Array(n * 4);
  const C = new Uint8Array(n * 4);
  const K = new Uint8Array(n * 4);
  const I = new Uint16Array(cards * 6 * (1 + more));
  const p = [0, 1, 2, 3].map(() => new THREE.Vector3());
  const [foot, up, side, out, q] = [0, 1, 2, 3, 4].map(() => new THREE.Vector3());
  let v = 0;
  for (let c = 0; c < cards; c += 1) {
    p.forEach((a, j) => a.fromBufferAttribute(position, c * 4 + j).applyMatrix4(mesh.matrixWorld));
    foot.addVectors(p[0], p[1]).multiplyScalar(0.5);
    up.addVectors(p[2], p[3]).multiplyScalar(0.5).sub(foot);
    side.subVectors(p[1], p[0]).multiplyScalar(0.5);
    out.crossVectors(up, side).multiplyScalar(1 / up.length());
    for (let k = 0; k <= more; k += 1) {
      const [turn, aside, off, high, size] = k ? BESIDE[k - 1] : [0, 0, 0, 0, 1];
      I.set([v, v + 1, v + 2, v, v + 2, v + 3], (v / 4) * 6);
      for (let j = 0; j < 4; j += 1, v += 1) {
        const i = c * 4 + j;
        const right = j === 1 || j === 2;
        const s = (right ? size : -size);
        q.copy(foot).addScaledVector(side, 2 * aside + s * Math.cos(turn)).addScaledVector(out, 2 * off + s * Math.sin(turn)).addScaledVector(up, high + (j > 1 ? size : 0)).toArray(P, v * 3);
        for (const [e, get] of ['getX', 'getY', 'getZ'].entries()) N[v * 4 + e] = normal[get](i) * 127;
        C.fill(color.getX(i) * color.getZ(i) * 255, v * 4, v * 4 + 4);        // its shade, times half its tone (128 is none)
        K.set([right ? 255 : 0, j > 1 ? 255 : 0, (((Math.round(color.getW(i) * 255) >> 2) + 23 * k) % 64) * 4, color.getY(i) * 255], v * 4);
      }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true));
  g.setAttribute('color', new THREE.BufferAttribute(C, 4, true));
  g.setAttribute('vlCard', new THREE.BufferAttribute(K, 4, true));
  g.setIndex(new THREE.BufferAttribute(I, 1));
  return g;
}

// A piece in its own size, its self-shade a grey the instance's paint is multiplied by.
function piece({ THREE }, mesh) {
  const { position, normal, color } = mesh.geometry.attributes;
  const n = position.count;
  const g = new THREE.BufferGeometry();
  const P = new Float32Array(n * 3);
  const C = new Uint8Array(n * 4);
  const v = new THREE.Vector3();
  for (let i = 0; i < n; i += 1) {
    v.fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld).toArray(P, i * 3);
    C.fill(CREASE(color.getX(i)) * 255, i * 4, i * 4 + 4);
  }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setAttribute('normal', normal.clone());
  g.setAttribute('color', new THREE.BufferAttribute(C, 4, true));
  g.setIndex(mesh.geometry.index.clone());
  return g;
}

export function lays({ THREE }, model, paint, { material, cut, soft, sown }, massOf) {
  const of = new Map();
  for (const o of model.children) if (o.name.startsWith('part-')) of.set(o.name.slice(5), { mesh: o, uses: [] });
  for (const o of model.children) if (o.name.startsWith('lay-')) of.get(o.userData.part)?.uses.push(o);
  const out = [];
  const M = new THREE.Matrix4();
  const at = new THREE.Matrix4();
  const tint = new THREE.Color();
  const read = ({ position, _x: x, _y: y, _z: z }, i) => M.set(
    x.getX(i), y.getX(i), z.getX(i), position.getX(i),
    x.getY(i), y.getY(i), z.getY(i), position.getY(i),
    x.getZ(i), y.getZ(i), z.getZ(i), position.getZ(i), 0, 0, 0, 1);
  const own = (color, i) => ({ shade: color.getX(i), sky: color.getY(i), tone: (color.getZ(i) * 255) / TONE });
  // One shade for a whole paving stone would darken it to its edges under a table's leg or a jar.
  const open = (o, finish) => (finish === FINISH.slab ? { ...o, shade: Math.max(o.shade, 0.86), sky: Math.max(o.sky, 0.8) } : o);
  // One card shape serves leaves and water alike: each material its own mesh of it.
  const sorts = [...of.values()].flatMap(({ mesh, uses }) => {
    const by = new Map();
    for (const u of uses) {
      const { finish } = paint(u.material.name);
      const key = SOFT.has(finish) ? 'soft' : CUT.has(finish) ? 'cut' + (TWICE.get(finish) ?? 0) : '';
      by.set(key, [...(by.get(key) ?? []), u]);
    }
    return [...by.values()].map((some) => ({ mesh, uses: some }));
  });
  for (const { mesh, uses } of sorts) {
    const times = uses.reduce((n, u) => n + u.geometry.attributes.position.count, 0);
    const tris = mesh.geometry.index.count / 3;
    mesh.updateMatrixWorld(true);
    const { finish } = paint(uses[0]?.material.name);
    const whole = mesh.userData.sown === true;
    const card = whole ? sown : CUT.has(finish) ? cut : SOFT.has(finish) ? soft : null;
    if (!card && (times < ENOUGH.times || times * tris < ENOUGH.triangles)) {
      for (const u of uses) {
        const a = u.geometry.attributes;
        for (let i = 0; i < a.position.count; i += 1) massOf(u.userData.group).add(mesh, at.multiplyMatrices(read(a, i), mesh.matrixWorld), paint(u.material.name), open(own(a.color, i), finish));
      }
      continue;
    }
    const g = whole ? leaves({ THREE }, mesh, THICK.get(finish) ?? 0) : piece({ THREE }, mesh);
    const more = whole ? 0 : TWICE.get(finish) ?? 0;
    const aux = new Uint8Array(times * 4 * (1 + more));
    const again = AGAIN.slice(0, more).map(([turn, x, z, y, s]) => new THREE.Matrix4().makeRotationY(turn).scale(new THREE.Vector3(s, s, s)).setPosition(x, y, z));
    const each = 1 + again.length;
    const many = new THREE.InstancedMesh(g, card ?? material, times * each);
    let k = 0;
    for (const u of uses) {
      const a = u.geometry.attributes;
      const p = paint(u.material.name);
      for (let i = 0; i < a.position.count * each; i += 1, k += 1) {
        const j = Math.floor(i / each);
        const { shade, sky, tone } = open(own(a.color, j), p.finish);
        many.setMatrixAt(k, i % each ? at.multiplyMatrices(read(a, j), again[(i % each) - 1]) : read(a, j));
        many.setColorAt(k, tint.copy(p.color).multiplyScalar(p.light < 60 ? CREASE(shade) * tone * (whole ? 2 : 1) : 1));
        aux.set([p.rough, p.light, p.finish, sky * 255], k * 4);
      }
    }
    g.setAttribute('vlAux', new THREE.InstancedBufferAttribute(aux, 4));
    many.name = 'village-' + mesh.name;
    many.userData.group = uses[0].userData.group;
    many.userData.soft = card === soft;
    many.computeBoundingSphere();
    out.push(many);
  }
  return out;
}
