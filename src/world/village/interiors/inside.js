// The inside of a building, fetched (with this file) when a visitor comes near its door (index.js): its .room file read, its things drawn, what is in its air, and
// what its own file (smithy.js) makes of it.
//
//   openRoom(ctx, o)      o: { plan, mode, maps, state } -> { group, update(t, dt, v), press(id), verb(id), says(id), dispose() } or throws
//
// A .room (world-models/town/interiors/pack.py) is gzip over: 'ROOM', the length of a JSON head, the head, each mesh's numbers, and the light map as WebP.
import { GROUND } from '../plan.js';
import { lookOf } from './look.js';
import { makeSmithy, LOOK as SMITHY } from './smithy.js';

const ROOMS = { smithy: [makeSmithy, SMITHY] };

async function bytesOf(path) {
  const res = await fetch(import.meta.env.BASE_URL + path);
  if (!res.ok) throw new Error(path + ' ' + res.status);
  const raw = await res.arrayBuffer();
  const head = new Uint8Array(raw, 0, 2);
  return head[0] === 0x1f && head[1] === 0x8b ? new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : raw;
}

// Numbers as pack.py steps() laid them: a column at a time, each how far it is from the one before, zigzag; two-byte ones as low bytes, then high.
function reader(bytes, at) {
  const take = (rows, columns, wide, out, scale = 1, each = columns, first = 0) => {
    const n = rows * columns;
    const bits = wide ? 65536 : 256;
    for (let c = 0; c < columns; c += 1) {
      let v = 0;
      for (let i = 0; i < rows; i += 1) {
        const k = at + c * rows + i;
        const z = wide ? bytes[k] | (bytes[k + n] << 8) : bytes[k];
        v += z & 1 ? -((z + 1) >> 1) : z >> 1;
        const w = ((v % bits) + bits) % bits;
        out[i * each + first + c] = (c < columns && !wide && scale < 0 && w > 127 ? w - 256 : w) * Math.abs(scale);
      }
    }
    at += n * (wide ? 2 : 1);
    return out;
  };
  return { take, indices(n, out) {
    let next = 0;
    for (let i = 0; i < n; i += 1) {
      const back = bytes[at + i] | (bytes[at + n + i] << 8);
      out[i] = next - back;
      if (!back) next += 1;
    }
    at += n * 2;
    return out;
  } };
}

async function read(THREE, path) {
  const raw = await bytesOf(path);
  const bytes = new Uint8Array(raw);
  if (String.fromCharCode(...bytes.subarray(0, 4)) !== 'ROOM') throw new Error(path + ' is not a room');
  const long = new DataView(raw).getUint32(4, true);
  const head = JSON.parse(new TextDecoder().decode(bytes.subarray(8, 8 + long)));
  let at = 8 + long;
  const meshes = {};
  for (const m of head.meshes) {
    const r = reader(bytes, at);
    const n = m.corners;
    const g = new THREE.BufferGeometry();
    const P = r.take(n, 3, true, new Float32Array(n * 3), m.step);
    const pivot = head.pivots[m.name] ?? [0, 0, 0];
    for (let i = 0; i < n; i += 1) for (let k = 0; k < 3; k += 1) P[i * 3 + k] += m.at[k] - pivot[k];
    const N = r.take(n, 3, false, new Float32Array(n * 3), -1 / 63);
    const U = r.take(n, 2, true, new Float32Array(n * 2));
    const O = r.take(n, 3, false, new Float32Array(n * 4), 1, 4);
    const L = r.take(n, 3, false, new Float32Array(n * 3), 1 / 255);
    for (let i = 0; i < n; i += 1) {
      const k = O[i * 4 + 2] > 0.5 ? 1 / 4095 : 1 / 1024;
      U[i * 2] *= k;
      U[i * 2 + 1] *= k;
      O[i * 4 + 1] /= 255;
    }
    g.setAttribute('position', new THREE.BufferAttribute(P, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
    g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
    g.setAttribute('aOwn', new THREE.BufferAttribute(O, 4));
    g.setAttribute('aLight', new THREE.BufferAttribute(L, 3));
    g.setIndex(new THREE.BufferAttribute(r.indices(m.indices, new Uint16Array(m.indices)), 1));
    g.computeBoundingSphere();
    meshes[m.name] = { geometry: g, pivot };
    at += m.bytes;
  }
  const map = new THREE.CanvasTexture(await createImageBitmap(new Blob([bytes.subarray(at, at + head.map[0])], { type: 'image/webp' }), { imageOrientation: 'flipY', colorSpaceConversion: 'none' }));
  map.flipY = false;
  map.generateMipmaps = false;
  map.minFilter = map.magFilter = THREE.LinearFilter;
  return { meshes, map, top: head.top, spots: head.spots, size: head.map[1] };
}

export async function openRoom(ctx, { plan, mode, maps, state }) {
  const { THREE, renderer, scene } = ctx;
  const [make, LOOK] = ROOMS[plan.id];
  const set = { ...LOOK[mode], ground: GROUND };
  const got = await read(THREE, 'world/village/interiors/' + plan.id + '-' + mode + '.room');
  const { material, uniforms } = lookOf(ctx, { mode, plan, maps, light: got, set });
  const group = new THREE.Group();
  group.name = 'inside-' + plan.id;
  group.position.y = 0;
  const parts = {};
  for (const [name, { geometry, pivot }] of Object.entries(got.meshes)) {
    const m = new THREE.Mesh(geometry, material);
    m.name = 'inside-' + name;
    m.position.set(pivot[0], pivot[1] + GROUND, pivot[2]);
    m.renderOrder = -10.9;
    parts[name] = m;
    group.add(m);
  }
  const room = make(ctx, { plan, mode, set, parts, uniforms, group, spots: got.spots, state });
  await renderer.compileAsync?.(group, new THREE.PerspectiveCamera(), scene);
  return {
    group,
    triangles: Object.values(got.meshes).reduce((n, m) => n + m.geometry.index.count / 3, 0),
    update(t, dt, v) {
      uniforms.uTime.value = t % 600;
      return room.update(t, dt, v);
    },
    press: room.press,
    verb: room.verb,
    says: room.says,
    dispose() {
      group.removeFromParent();
      group.traverse((o) => { o.geometry?.dispose(); if (o.material && o.material !== material) o.material.dispose(); });
      material.dispose();
      got.map.dispose();
    },
  };
}
