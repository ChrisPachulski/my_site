// The village's geometry, gathered: every mesh of every model that stands still, painted by its
// material's name and joined into a few large meshes (index.js groups them by where they stand, so
// the frustum still leaves out what is behind the visitor). A figure's parts are gathered the same
// way, each vertex numbered with the part it turns with.
import { GLOW, PAINT, TUNED } from './paint.js';
import { FINISH } from './material.js';

const FINISH_OF = {
  tile: 'tile', tileDark: 'tile', slate: 'tile', slateCool: 'tile',
  stucco: 'plaster', stuccoRose: 'plaster', stuccoPale: 'plaster', plaster: 'plaster', plasterCool: 'plaster', dado: 'plaster',
  grass: 'earth', dirt: 'earth', hill: 'earth', hillFar: 'earth',
};

// The paint a material name stands for in a register: { color, rough, light, finish }. own: a figure's
// colours by key (plan.js CAST), over the village's.
export function painter({ rig, palette, mode, own = {} }) {
  const made = new Map();
  const read = (name) => {
    const [kind, key] = String(name).split(/-(.*)/);
    if (own[key]) return [own[key], kind === 'glow' ? 0.9 : key === 'cloth' || key === 'drape' ? 0.92 : 0.78, 0, 'none'];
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

export function gather({ THREE }) {
  const pieces = [];
  let verts = 0;
  let count = 0;
  const v = new THREE.Vector3();
  const flat = new THREE.Matrix4();
  return {
    // One mesh, placed by matrix, in a paint (painter()), its vertices numbered with part.
    add(mesh, matrix, paint, part = 0) {
      const { position, normal, color } = mesh.geometry.attributes;
      const index = mesh.geometry.index;
      pieces.push({ position, normal, color, index, matrix: matrix.clone(), paint, part });
      verts += position.count;
      count += index ? index.count : position.count;
    },
    size: () => count / 3,
    // soft: how much of the baked shade is kept. A wall is a few large triangles, over which a corner's
    // shade runs in long smears; under an open sky they read as dirt.
    build({ parts = false, soft = parts ? 1 : 0.68 } = {}) {
      const P = new Float32Array(verts * 3);
      const N = new Int8Array(verts * 4);
      const C = new Float32Array(verts * 3);
      const A = new Uint8Array(verts * 4);
      const K = parts ? new Uint8Array(verts * 4) : null;
      const I = verts > 65535 ? new Uint32Array(count) : new Uint16Array(count);
      let o = 0;
      let e = 0;
      for (const { position, normal, color, index, matrix, paint, part } of pieces) {
        flat.copy(matrix).invert().transpose();                      // normals under a matrix that also scales
        for (let i = 0; i < position.count; i += 1) {
          const k = o + i;
          v.fromBufferAttribute(position, i).applyMatrix4(matrix).toArray(P, k * 3);
          v.fromBufferAttribute(normal, i).transformDirection(flat);
          N[k * 4] = v.x * 127;
          N[k * 4 + 1] = v.y * 127;
          N[k * 4 + 2] = v.z * 127;
          const shaded = color && paint.light < 60;                  // the model's baked shade; a light has none
          const shade = shaded ? 1 - soft * (1 - color.getX(i)) : 1;  // a grey (world-models/kit.py)
          C[k * 3] = paint.color.r * shade;
          C[k * 3 + 1] = paint.color.g * shade;
          C[k * 3 + 2] = paint.color.b * shade;
          A[k * 4] = paint.rough;
          A[k * 4 + 1] = paint.light;
          A[k * 4 + 2] = paint.finish;
          if (K) K[k * 4] = part;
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
