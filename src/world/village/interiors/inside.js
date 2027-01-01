// The inside of a building, fetched (with this file) when a visitor comes near its door (index.js): its .room file read, its things drawn, what is in its air, and
// what its own file (smithy.js, shrine.js) makes of it.
//
//   openRoom(ctx, o)      o: { plan, mode, maps, state } -> { group, update(t, dt, v), press(id), verb(id), says(id), dispose() } or throws
//                         verb: 'work' while F works the thing, 'read' once it opens its post
//
// Its programs are made while its file is on the way (ctx.prime, ../../engine.js): what is in it is not needed for that, only what kind of thing it is.
//
// A .room (world-models/town/interiors/pack.py) is gzip over: 'ROOM', the length of a JSON head, the head, each mesh's numbers, and the light map as WebP.
import { GROUND } from '../plan.js';
import { lookOf } from './look.js';
import { strips } from '../strips.js';
import { PAINTS } from './paints.js';
import { photographed } from './sets.js';

// Each room's own file, fetched with it: LOOK, how it is lit, and make(), what its things do.
const ROOMS = {
  smithy: () => import('./smithy.js'),
  tavern: () => import('./tavern.js'),
  assay: () => import('./assay.js'),
  library: () => import('./library.js'),
  shrine: () => import('./shrine.js'),
  'counting-house': () => import('./counting-house.js'),
  domus: () => import('./domus.js'),
  bakery: () => import('./bakery.js'),
  tenement: () => import('./tenement.js'),
  gatehouse: () => import('./gatehouse.js'),
  odeon: () => import('./odeon.js'),
  post: () => import('./post.js'),
  bellhall: () => import('./bellhall.js'),
  watch: () => import('./watch.js'),
  customs: () => import('./customs.js'),
};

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
  // Triangles as pack.py edged() wrote them: each stands on one of the last edges, or spells its corners out.
  const triangles = (n, far, out) => {
    const edges = [];
    const near = [];
    const more = at + n;
    let [next, k] = [0, 0];
    const spelled = () => { const v = next - (bytes[more + k] | (bytes[more + far + k] << 8)); k += 1; return v; };
    for (let i = 0; i < n; i += 1) {
      const code = bytes[at + i];
      if (code >= 240) {
        const t = [];
        for (let j = 0; j < 3; j += 1) {
          const v = spelled();
          if (v === next) next += 1;
          near.unshift(v);
          t.push(v);
        }
        out.set(t, i * 3);
        edges.unshift([t[0], t[1]], [t[1], t[2]], [t[2], t[0]]);
      } else {
        const [q, p] = edges[code >> 4];
        const low = code & 15;
        let r;
        if (low === 0) { r = next; next += 1; near.unshift(r); } else if (low < 15) r = near[low - 1];
        else { r = spelled(); near.unshift(r); }
        out[i * 3] = p;
        out[i * 3 + 1] = q;
        out[i * 3 + 2] = r;
        edges.unshift([q, r], [r, p]);
      }
      if (edges.length > 24) edges.length = 24;
      if (near.length > 24) near.length = 24;
    }
    at += n + far * 2;
    return out;
  };
  return { take, triangles };
}

const IDS = Object.keys(PAINTS);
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
    const flat = r.take(n, 2, false, new Float32Array(n * 2), -1 / 60);
    const N = new Float32Array(n * 3);
    for (let i = 0; i < n; i += 1) {                                  // the square folded back to a ball
      let [x, y] = [flat[i * 2], flat[i * 2 + 1]];
      const z = 1 - Math.abs(x) - Math.abs(y);
      if (z < 0) [x, y] = [(1 - Math.abs(y)) * (x >= 0 ? 1 : -1), (1 - Math.abs(x)) * (y >= 0 ? 1 : -1)];
      const l = Math.hypot(x, y, z);
      N[i * 3] = x / l;
      N[i * 3 + 1] = y / l;
      N[i * 3 + 2] = z / l;
    }
    const U = r.take(n, 2, true, new Float32Array(n * 2));
    const O = r.take(n, 3, false, new Float32Array(n * 4), 1, 4);
    if (head.paints) for (let i = 0; i < n; i += 1) O[i * 4] = Math.max(0, IDS.indexOf(head.paints[O[i * 4]]));      // by name: a paint may have another number since the file was made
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
    g.setIndex(new THREE.BufferAttribute(r.triangles(m.indices / 3, m.far, new Uint16Array(m.indices)), 1));
    g.computeBoundingSphere();
    meshes[m.name] = { geometry: g, pivot };
    at += m.bytes;
  }
  const map = await createImageBitmap(new Blob([bytes.subarray(at, at + head.map[0])], { type: 'image/webp' }), { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  return { meshes, map, top: head.top, spots: head.spots, size: head.map[1] };
}

// A corner of each kind that a room's meshes have, laid out as they are: for the card to make its code of a room's shader before anything of the room is there.
function corner(THREE, material) {
  const sample = new THREE.BufferGeometry();
  for (const [name, size] of [['position', 3], ['normal', 3], ['uv', 2], ['aOwn', 4], ['aLight', 3]]) sample.setAttribute(name, new THREE.BufferAttribute(new Float32Array(size * 3), size));
  sample.setIndex(new THREE.BufferAttribute(new Uint16Array([0, 1, 2]), 1));
  return new THREE.Mesh(sample, material);
}
// The shader all rooms share (look.js), made while the town comes in, and kept for as long as this card draws: three lets go of one that no material has any more.
let kept = null;
export async function ahead(ctx, { plan, mode, maps }) {
  if (kept?.renderer === ctx.renderer) return;
  const LOOK = { tint: [['#ffffff', 1], ['#ffffff', 1], ['#ffffff', 1]], sources: [{ at: [0, 2, 0], size: 1, tint: ['#ffffff', 1] }], ambient: ['#ffffff', 0.1], fire: [0, 1, 0, 0], outside: ['#ffffff', 1], louvre: [0, 3, 0, 1], dado: ['#ffffff', 1], band: ['#ffffff', 1], tub: [0, 0], ground: 0, photos: photographed({}) };
  const { shared } = lookOf(ctx, { mode, plan, maps, set: LOOK });
  kept = { renderer: ctx.renderer, shared };
  const first = corner(ctx.THREE, shared);
  await ctx.prime?.(first);
  first.geometry.dispose();
}

// A room's own shaders before anybody is near it, for index.js: asked of the card first, which goes on beside the page, and each drawn with once by now(), for which the page stands still a moment. Kept, and so found there by openRoom(), until gone().
//   left(light)   how many are still to be drawn with; light: of those that hold the page shortly
//   now(light)    one of them
export async function codeOf(ctx, { plan, mode, maps }) {
  const { LOOK } = await ROOMS[plan.id]();
  const { own, shared } = lookOf(ctx, { mode, plan, maps, set: { ...LOOK[mode], ground: GROUND + (plan.floor ?? 0) } });
  shared.dispose();
  const all = own.map((m) => corner(ctx.THREE, m));
  for (const one of all) await ctx.link?.(one);
  const todo = [...all];
  const fit = (light) => todo.filter((o) => !light || !o.material.userData.heavy);
  return {
    left: (light) => fit(light).length,
    async now(light) { const [one] = fit(light); if (one) { todo.splice(todo.indexOf(one), 1); await ctx.prime?.(one); } },
    gone() { for (const one of all) { one.geometry.dispose(); one.material.dispose(); } },
  };
}

export async function openRoom(ctx, { plan, mode, maps, state }) {
  const { THREE } = ctx;
  // The pictures a room draws for itself, its papers and lettering: given back with it. One that hangs on nothing when the room goes (a slip's other faces) is known here alone.
  const drawn = [];
  const own = (texture) => { drawn.push(texture); return texture; };
  const rig = Object.create(ctx.rig, { canvasTex: { value: (w, h, draw, o) => own(ctx.rig.canvasTex(w, h, draw, { ...o, beside: true })) } });
  const coming = read(THREE, 'world/village/interiors/' + plan.id + '-' + mode + '.room');
  coming.catch(() => {});                                              // it is waited for below; till then a failure is nobody's
  const { make, LOOK } = await ROOMS[plan.id]();
  const ground = GROUND + (plan.floor ?? 0);                           // the room's own floor: its heights are over that
  const set = { ...LOOK[mode], ground };
  const { material, own: sorts, shared, split, uniforms, lit } = lookOf(ctx, { mode, plan, maps, set });
  for (const m of sorts) {                                             // one after another: each is a stop of the page
    const first = corner(THREE, m);
    await ctx.prime?.(first);
    first.geometry.dispose();
  }
  const [got] = await Promise.all([coming, set.photos?.load(ctx, uniforms)]).catch((e) => { for (const m of [...sorts, shared]) m.dispose(); throw e; });
  const light = await strips(ctx, got.map, { mipmaps: false });
  lit({ ...got, map: light });
  const group = new THREE.Group();
  group.name = 'inside-' + plan.id;
  group.position.y = 0;
  const parts = {};
  for (const [name, { geometry, pivot }] of Object.entries(got.meshes)) {
    const m = new THREE.Mesh(geometry, material);
    m.name = 'inside-' + name;
    m.position.set(pivot[0], pivot[1] + ground, pivot[2]);
    m.renderOrder = -10.9;
    parts[name] = m;
    group.add(m);
  }
  const room = make({ ...ctx, rig }, { plan, mode, set, parts, uniforms, group, spots: got.spots, state, own });
  group.traverse((o) => { if (o.material === material) split(o); });      // what make() laid out is as it stays
  // A leaf of the door as the town's file has it, in the room's paints and lit as it lies when open: by the fire across the room, and a little by the door.
  const PAINT = { 'stone-timber': 'oak', 'stone-timber-dark': 'oakdark', 'stone-iron': 'iron', 'stone-bronze': plan.door.leaf ?? 'bronze', 'stone-gold': 'bronze', 'stone-wood-red': 'walnut', 'stone-wood-worn': 'deal', 'stone-paint-green': 'domus-green', 'lit-window': 'shade', 'stone-dark': 'soot' };
  // turned: how far round it stands open, and which way; hinge: where it turns.
  function leaf(top, k, turned, hinge) {
    const [P, N, U, O, L, I] = [[], [], [], [], [], []];
    const v = new THREE.Vector3();
    const n = new THREE.Vector3();
    const at = new THREE.Vector3();
    const turn = new THREE.Matrix4().makeRotationY(turned);
    const lamp = set.leaf ?? 1;                                        // how strong the room's first light is, beside the smithy's fire
    const fire = new THREE.Vector3(...set.sources[0].at).add(new THREE.Vector3(0, ground, 0));
    const [along, off] = plan.door.out[0] ? ['z', 'x'] : ['x', 'z'];     // along the front, and through it
    const from0 = along === 'z' ? hinge[2] : hinge[0];
    top.updateMatrixWorld(true);
    top.traverse((o) => {
      if (!o.isMesh) return;
      const { position, normal, color } = o.geometry.attributes;
      const from = P.length / 3;
      const id = IDS.indexOf(PAINT[o.userData.paint] ?? 'oak');
      const lies = o.userData.paint === 'stone-wood-worn';                // the rail at its foot: its grain runs across the leaf, and it is one piece
      for (let i = 0; i < position.count; i += 1) {
        v.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld);
        n.fromBufferAttribute(normal, i).transformDirection(o.matrixWorld);
        if (o.userData.paint === 'stone-iron' || o.userData.paint === 'stone-gold') v[off] += plan.door.out[off === 'x' ? 0 : 1] * 0.007;      // straps and plates lie millimetres off the boards, which is less than the file's step
        P.push(v.x, v.y, v.z);
        N.push(n.x, n.y, n.z);
        const over = Math.abs(v[along] - from0);
        if (lies) U.push(1 + over, 1 + v.y - ground + 0.4 * Math.abs(v[off])); else U.push(1 + v.y - ground, 1 + over + 0.4 * Math.abs(v[off]));
        const board = lies ? 1 : Math.floor(over / 0.23);
        O.push(id, 0.2 + 0.6 * ((board * 0.381) % 1), 0, 0);
        at.set(v.x - hinge[0], 0, v.z - hinge[2]).applyMatrix4(turn);
        at.set(at.x + hinge[0], v.y, at.z + hinge[2]);
        n.applyMatrix4(turn);
        const to = fire.clone().sub(at);
        const d2 = to.lengthSq();
        const shade = 0.35 + 0.65 * (color ? color.getX(i) : 1);
        L.push(Math.min(1, Math.sqrt(((Math.max(0, n.dot(to)) / Math.sqrt(d2) + 0.12) * shade * 1.9 * lamp) / d2)), 0.12 * lamp, 0.20 * shade);
      }
      // A large flat face looks one way all over: its corners' ways lean toward its bevels, and across half a metre of plate that reads as a worn edge.
      const index = o.geometry.index.array;
      const spot = (k) => new THREE.Vector3(P[(from + k) * 3], P[(from + k) * 3 + 1], P[(from + k) * 3 + 2]);
      for (let i = 0; i < index.length; i += 3) {
        const three = [index[i], index[i + 1], index[i + 2]];
        const [a, b, c] = three.map(spot);
        const flat = b.clone().sub(a).cross(c.clone().sub(a));
        if (flat.length() < 0.004) { I.push(...three.map((k) => from + k)); continue; }
        flat.normalize();
        for (const k of three) {
          const j = from + k;
          I.push(P.length / 3);
          P.push(...P.slice(j * 3, j * 3 + 3)); N.push(flat.x, flat.y, flat.z); U.push(...U.slice(j * 2, j * 2 + 2)); O.push(...O.slice(j * 4, j * 4 + 4)); L.push(...L.slice(j * 3, j * 3 + 3));
        }
      }
    });
    const g = new THREE.BufferGeometry();
    for (const [name, list, size] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2], ['aOwn', O, 4], ['aLight', L, 3]]) g.setAttribute(name, new THREE.Float32BufferAttribute(list, size));
    g.setIndex(I);
    const m = new THREE.Mesh(g, material);
    m.name = 'inside-leaf-' + k;
    m.matrixAutoUpdate = false;
    m.frustumCulled = false;
    m.renderOrder = -10.9;
    split(m);
    return m;
  }
  return {
    group, leaf,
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
      group.traverse((o) => { o.geometry?.dispose(); if (o.material && !Array.isArray(o.material) && o.material !== shared && !sorts.includes(o.material)) o.material.dispose(); });
      for (const m of [...sorts, shared]) m.dispose();
      light.dispose();
      for (const t of drawn) t.dispose();
      set.photos?.dispose(uniforms);
    },
  };
}
