// The shade people and beasts throw: one kind for everybody, at every distance, from the first picture on.
//
// Each has a small picture of their own, all side by side in one: the ground about them as the sun (the moon) sees them over it. A spot of it is a spot of ground at height 0, and somebody over it is drawn to where the
// light throws them; what it holds is how high they are there, so whatever lies lower on the same ray is in their shade, a step or a wall as well as the paving (material.js, vlFolkLit()). Which of them lie over a spot of the
// town is told by a grid of cells, a metre each: where there is nobody that is one look and no more.
// One map of the whole town was tried first (2 Jan 2027): to change one person in it the card of a Mac fetches and puts back all of it, 75 megabytes a frame.
//
// Who stands still costs nothing. Who has moved by more than STEP is drawn again, alone. Their picture keeps to a grid that lies still on the ground, or its edges would swim as they walk.
//
// A family is drawn out of one geometry, or out of two that go together: { light, shapes(): [geometry], who: [{ f, turns, follow(), runs(): [[first corner, how many]] }] }, a run for each shape.
//   f       the town's own figure of them (figures.js): mesh.matrixWorld, turns and geometry are read, to tell who has moved and where they lie
//   turns   the bones they are drawn by, as the corners of that geometry want them
//   light   whether it is a light body's (near.js: nfWho, nfMuch, nfOne) or a plain one's (vlPart, fgWho)

const SIDE = 144;                                                     // of somebody's own picture, spots
const ROW = 11;                                                       // pictures beside one another
const SPOT = 0.02;                                                    // metres a spot, for somebody of a man's size; half of it for a dog, twice for an ox
const GROUND = { x: [-64, 59], z: [-35, 153] };                       // what of the town the cells cover, metres, a cell each
const FULL = 8;                                                       // so many may lie over one cell
const HIGH = [-2, 14];                                                // heights the pictures hold
const STEP = 0.010;                                                   // metres somebody may move before they are drawn again: half a spot
const ROOM = 1.15;                                                    // how much wider than their plain figure a body may be

// How the town asks (material.js). lit: how much of the sun the spot at p has for all who stand about.
export const FOLK_LIT = `
uniform highp sampler2DShadow vlFolk; uniform highp usampler2D vlFolkOf; uniform highp sampler2D vlFolkAt; uniform vec2 vlFolkSlant;
float vlFolkOne(int who, vec2 g, float high) {
  vec3 at = texelFetch(vlFolkAt, ivec2(who, 0), 0).xyz; vec2 s = (g - at.xy) / at.z;
  if (any(lessThan(s, vec2(2.0))) || any(greaterThan(s, vec2(${SIDE - 2}.0)))) return 1.0;
  vec2 corner = vec2(float(who % ${ROW}), float(who / ${ROW})) * ${SIDE}.0; vec2 texel = 1.0 / vec2(textureSize(vlFolk, 0));
  s -= 0.5; vec2 f = fract(s); vec2 base = corner + floor(s) + 0.5; vec2 w0 = 3.0 - 2.0 * f; vec2 w1 = 1.0 + 2.0 * f;
  vec4 k = vec4(base + (2.0 - f) / w0 - 1.0, base + f / w1 + 1.0) * texel.xyxy;
  return (w0.x * w0.y * textureLod(vlFolk, vec3(k.xy, high), 0.0) + w1.x * w0.y * textureLod(vlFolk, vec3(k.zy, high), 0.0)
    + w0.x * w1.y * textureLod(vlFolk, vec3(k.xw, high), 0.0) + w1.x * w1.y * textureLod(vlFolk, vec3(k.zw, high), 0.0)) / 16.0;
}
float vlFolkLit(vec3 p) {
  vec2 g = p.xz - vlFolkSlant * p.y; ivec2 cell = ivec2(floor(g - vec2(${GROUND.x[0]}.0, ${GROUND.z[0]}.0)));
  if (any(lessThan(cell, ivec2(0))) || any(greaterThanEqual(cell, ivec2(${GROUND.x[1] - GROUND.x[0]}, ${GROUND.z[1] - GROUND.z[0]})))) return 1.0;
  float lit = 1.0; float high = (${HIGH[1]}.0 - p.y - 0.012) / ${HIGH[1] - HIGH[0]}.0;
  for (int t = 0; t < ${FULL / 4}; t++) {
    uvec4 who = texelFetch(vlFolkOf, ivec2(cell.x * ${FULL / 4} + t, cell.y), 0);
    for (int k = 0; k < 4; k++) { if (who[k] == 0u) return lit; lit = min(lit, vlFolkOne(int(who[k]) - 1, g, high)); }
  }
  return lit;
}`;

// drawn to their own picture: foAt has whose it is, where its corner lies on the ground and how large a spot of it is
const IN_BOOK = (who) => `precision highp int; uniform highp sampler2D foBook; uniform highp sampler2D foAt; uniform vec2 foSize; uniform float foFrom; uniform vec2 foSlant; attribute float ${who}; varying vec2 vAt;
mat4 foPart(float i) { int at = int(i + 0.5) * 4; int row = int(${who} + foFrom + 0.5); return mat4(texelFetch(foBook, ivec2(at, row), 0), texelFetch(foBook, ivec2(at + 1, row), 0), texelFetch(foBook, ivec2(at + 2, row), 0), texelFetch(foBook, ivec2(at + 3, row), 0)); }
void lie(vec3 p) {
  int row = int(${who} + foFrom + 0.5); vec3 at = texelFetch(foAt, ivec2(row, 0), 0).xyz; vAt = (p.xz - foSlant * p.y - at.xy) / at.z;
  gl_Position = vec4((vec2(float(row % ${ROW}), float(row / ${ROW})) * ${SIDE}.0 + vAt) / foSize * 2.0 - 1.0, (${HIGH[1]}.0 - p.y) / ${HIGH[1] - HIGH[0]}.0 * 2.0 - 1.0, 1.0);
}`;
const PLAIN = `${IN_BOOK('fgWho')} attribute float vlPart; void main() { lie((foPart(vlPart) * vec4(position, 1.0)).xyz); }`;
const LIGHT = `${IN_BOOK('nfOne')} attribute vec4 nfWho; attribute vec4 nfMuch; void main() { vec4 p = (foPart(nfWho.x) * nfMuch.x + foPart(nfWho.y) * nfMuch.y + foPart(nfWho.z) * nfMuch.z + foPart(nfWho.w) * nfMuch.w) * vec4(position, 1.0); lie(p.xyz / p.w); }`;
const WITHIN = `varying vec2 vAt; void main() { if (any(lessThan(vAt, vec2(0.0))) || any(greaterThan(vAt, vec2(${SIDE}.0)))) discard; gl_FragColor = vec4(1.0); }`;      // never on another's picture

// The middle of what hangs on each bone, and how far it reaches from there: [where the bone's turn begins, x, y, z, reach].
function lumps({ attributes: { position, vlPart } }) {
  const by = new Map();
  for (let i = 0; i < position.count; i += 1) {
    const k = vlPart.getX(i);
    const p = [position.getX(i), position.getY(i), position.getZ(i)];
    const b = by.get(k) ?? by.set(k, { lo: [...p], hi: [...p] }).get(k);
    for (let j = 0; j < 3; j += 1) { b.lo[j] = Math.min(b.lo[j], p[j]); b.hi[j] = Math.max(b.hi[j], p[j]); }
  }
  return [...by].map(([k, { lo, hi }]) => [k * 16, ...lo.map((v, j) => (v + hi[j]) / 2), (Math.hypot(...hi.map((v, j) => v - lo[j])) / 2) * ROOM]);
}

// The triangles of a body whose corners are brought together by COARSE, for its shade: each corner goes with the first of its bone in the same cell.
const COARSE = 0.016;                                                 // metres, under a spot
export function roughly({ index, attributes: { position, vlPart } }) {
  const first = new Map();
  const to = new Uint32Array(position.count);
  for (let i = 0; i < to.length; i += 1) {
    const [x, y, z] = [position.getX(i), position.getY(i), position.getZ(i)].map((v) => Math.floor(v / COARSE) + 512);
    const key = ((vlPart.getX(i) * 1024 + x) * 1024 + y) * 1024 + z;
    if (!first.has(key)) first.set(key, i);
    to[i] = first.get(key);
  }
  const out = [];
  const had = new Set();
  for (let t = 0; t < index.count; t += 3) {
    const [a, b, c] = [to[index.getX(t)], to[index.getX(t + 1)], to[index.getX(t + 2)]];
    if (a === b || b === c || c === a) continue;
    const low = Math.min(a, b, c);
    const high = Math.max(a, b, c);
    const key = (low * 65536 + high) * 65536 + (a + b + c - low - high);      // whichever way round: it is drawn from both sides
    if (to.length < 65536 && had.has(key)) continue;
    had.add(key);
    out.push(a, b, c);
  }
  return out;
}

// PARTS: how many bones a figure may have (material.js, which reads this file and is not read by it).
export function makeFolk({ THREE, renderer }, toSun, PARTS) {
  const slant = new THREE.Vector2(toSun.x / toSun.y, toSun.z / toSun.y);
  const spans = [Math.hypot(1, slant.x), Math.hypot(1, slant.y)];       // how wide a ball of one metre lies on the ground
  const [x0, z0, across, deep] = [GROUND.x[0], GROUND.z[0], GROUND.x[1] - GROUND.x[0], GROUND.z[1] - GROUND.z[0]];
  // three's numbers, names rig.js does not hand on: RGBAIntegerFormat, UnsignedByteType; RGBAFormat, FloatType; UnsignedShortType
  const cells = new THREE.DataTexture(new Uint8Array(across * FULL * deep), (across * FULL) / 4, deep, 1033, 1009);
  Object.assign(cells, { internalFormat: 'RGBA8UI', unpackAlignment: 1, needsUpdate: true });
  const uniforms = { vlFolk: { value: null }, vlFolkOf: { value: cells }, vlFolkAt: { value: null }, vlFolkSlant: { value: slant } };
  const book = { value: null };
  const size = { value: new THREE.Vector2(1, 1) };
  const scene = new THREE.Scene();
  scene.matrixWorldAutoUpdate = false;
  const camera = new THREE.OrthographicCamera();
  const families = new Map();
  let people = [];
  let target = null;

  const quads = new THREE.BufferGeometry();
  const wiper = new THREE.Mesh(quads, new THREE.ShaderMaterial({ depthFunc: 1, side: THREE.DoubleSide, vertexShader: 'void main() { gl_Position = vec4(position.xy, 1.0, 1.0); }', fragmentShader: 'void main() { gl_FragColor = vec4(1.0); }' }));      // AlwaysDepth
  Object.assign(wiper, { frustumCulled: false, renderOrder: -1 });
  scene.add(wiper);

  // Room for so many. What was drawn is gone with it.
  function room(many) {
    const [w, h] = [ROW * SIDE, Math.ceil(many / ROW) * SIDE];
    if (!target || target.height < h) {
      target?.depthTexture.dispose();
      target?.dispose();
      const map = new THREE.DepthTexture(w, h, 1012);
      map.compareFunction = 515;                                      // three's LessEqualCompare, as the town's own map has it
      map.minFilter = map.magFilter = THREE.LinearFilter;
      target = new THREE.WebGLRenderTarget(w, h, { format: THREE.RedFormat, depthTexture: map });
      uniforms.vlFolk.value = map;
      size.value.set(w, h);
    }
    book.value?.dispose();
    book.value = new THREE.DataTexture(new Float32Array(PARTS * 16 * many), PARTS * 4, many, 1023, 1015);
    uniforms.vlFolkAt.value?.dispose();
    uniforms.vlFolkAt.value = new THREE.DataTexture(new Float32Array(many * 4), many, 1, 1023, 1015);
    quads.dispose();
    quads.setAttribute('position', new THREE.BufferAttribute(new Float32Array(many * 12), 3));
    quads.setIndex(Array.from({ length: many }, (_, i) => [0, 1, 2, 0, 2, 3].map((k) => i * 4 + k)).flat());
  }
  // Everybody anew: somebody has come, or has another body.
  function seated(now) {
    for (const { meshes } of families.values()) for (const m of meshes) { scene.remove(m); m.material.dispose(); }
    families.clear();
    const was = new Map(people.filter((p) => p.one).map((p) => [p.one.f.id, p.spot]));
    people = now.flatMap((family) => family.who.map((one) => ({ one, family })));
    if (people.length > 255) throw new Error('village: ' + people.length + ' have a shade, and a cell of the grid can name 255');
    room(Math.max(1, people.length));
    let from = 0;
    for (const family of now) {
      const meshes = family.shapes().map((geometry) => {
        const material = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { foBook: book, foAt: uniforms.vlFolkAt, foSize: size, foFrom: { value: from }, foSlant: { value: slant } }, vertexShader: '#undef USE_BATCHING\n' + (family.light ? LIGHT : PLAIN), fragmentShader: WITHIN });
        const mesh = new THREE.Mesh(geometry, material);
        Object.assign(mesh, { frustumCulled: false, isBatchedMesh: true, _matricesTexture: null, _indirectTexture: null, _colorsTexture: null, _multiDrawStarts: new Int32Array(family.who.length), _multiDrawCounts: new Int32Array(family.who.length), _multiDrawCount: 0 });
        scene.add(mesh);
        return mesh;
      });
      families.set(family, { meshes });
      from += family.who.length;
    }
    people.forEach((p, row) => {
      const of = p.one ? lumps(p.one.f.geometry) : [];
      Object.assign(p, { row, lumps: of, now: new Float32Array(of.length * 3), were: new Float32Array(of.length * 3), stood: null, over: null, spot: (p.one && was.get(p.one.f.id)) ?? 0 });
    });
  }

  const [m, v] = [new THREE.Matrix4(), new THREE.Vector3()];
  // Where their limbs are now, in their own axes; whether any has gone farther than STEP since they were drawn, or all of them with the ground they stand on.
  function stirred(p) {
    const { f: { turns, mesh: { position: o, quaternion: q } } } = p.one;
    const { lumps: of, now, were, stood } = p;
    let far = stood && Math.abs(o.x - stood[0]) < STEP && Math.abs(o.y - stood[1]) < STEP && Math.abs(o.z - stood[2]) < STEP && Math.abs(q.y - stood[3]) < STEP / 2 && Math.abs(q.w - stood[4]) < STEP / 2 ? 0 : Infinity;
    for (let i = 0, j = 0; i < of.length; i += 1, j += 3) {
      const [e, x, y, z] = of[i];
      const a = turns[e] * x + turns[e + 4] * y + turns[e + 8] * z + turns[e + 12];
      const b = turns[e + 1] * x + turns[e + 5] * y + turns[e + 9] * z + turns[e + 13];
      const c = turns[e + 2] * x + turns[e + 6] * y + turns[e + 10] * z + turns[e + 14];
      far = Math.max(far, Math.abs(a - were[j]), Math.abs(b - were[j + 1]), Math.abs(c - were[j + 2]));
      now[j] = a; now[j + 1] = b; now[j + 2] = c;
    }
    return far > STEP;
  }
  // What of the ground their shade may lie on: [from x, from z, to x, to z].
  function lies(p) {
    const r = [Infinity, Infinity, -Infinity, -Infinity];
    p.lumps.forEach(([, , , , reach], i) => {
      const { x, y, z } = v.fromArray(p.now, i * 3).applyMatrix4(p.one.f.mesh.matrixWorld);
      const [gx, gz] = [x - slant.x * y, z - slant.y * y];
      r[0] = Math.min(r[0], gx - reach * spans[0]); r[1] = Math.min(r[1], gz - reach * spans[1]);
      r[2] = Math.max(r[2], gx + reach * spans[0]); r[3] = Math.max(r[3], gz + reach * spans[1]);
    });
    return r;
  }
  // Their picture's place under that: the middle of it, on the still grid. Its spots are as large as they have to be, and never get smaller again: that would be seen.
  function laid(p, r) {
    const wide = Math.max(r[2] - r[0], r[3] - r[1]) + 0.1;
    if (!p.spot) p.spot = wide < SPOT * SIDE * 0.42 ? SPOT / 2 : SPOT;
    while (wide > (SIDE - 4) * p.spot) p.spot *= 2;
    const on = [0, 1].map((k) => (Math.round((r[k] + r[k + 2]) / 2 / p.spot) - SIDE / 2) * p.spot);
    uniforms.vlFolkAt.value.image.data.set([...on, p.spot], p.row * 4);
  }
  // Whose picture may have something for which cell.
  function told_() {
    const all = cells.image.data.fill(0);
    for (const { over, row } of people) {
      if (!over) continue;
      for (let z = Math.max(0, over[1]); z <= Math.min(deep - 1, over[3]); z += 1) for (let x = Math.max(0, over[0]); x <= Math.min(across - 1, over[2]); x += 1) {
        const at = (z * across + x) * FULL;
        let k = 0;
        while (k < FULL && all[at + k]) k += 1;
        if (k < FULL) all[at + k] = row + 1;
        else told.crowded += 1;
      }
    }
    cells.needsUpdate = true;
  }
  const told = { drawn: 0, moved: 0, people: 0, crowded: 0 };

  return {
    uniforms, told,
    // families: as they are now, the same object for as long as nothing of it changes; all: who besides is to be drawn again, for who times it
    update(now, all = null) {
      const anew = now.length !== families.size || now.some((f) => !families.has(f));
      if (anew) seated(now);
      let moved = 0;
      let other = anew;
      for (const { meshes } of families.values()) for (const mesh of meshes) mesh._multiDrawCount = 0;
      const P = quads.attributes.position;
      for (const p of people) {
        if (!p.one || !(stirred(p) || all?.(p))) continue;
        p.one.f.mesh.updateWorldMatrix(true, false);
        const r = lies(p);
        laid(p, r);
        const over = [Math.floor(r[0] - 0.1 - x0), Math.floor(r[1] - 0.1 - z0), Math.floor(r[2] + 0.1 - x0), Math.floor(r[3] + 0.1 - z0)];
        if (!p.over || over.some((c, k) => c !== p.over[k])) [p.over, other] = [over, true];
        p.were.set(p.now);
        const { position: o, quaternion: q } = p.one.f.mesh;
        p.stood = [o.x, o.y, o.z, q.y, q.w];
        p.one.follow?.();
        for (let i = 0; i < PARTS; i += 1) m.fromArray(p.one.turns, i * 16).premultiply(p.one.f.mesh.matrixWorld).toArray(book.value.image.data, (p.row * PARTS + i) * 16);
        const { meshes } = families.get(p.family);
        p.one.runs().forEach(([from, count], i) => { const mesh = meshes[i]; mesh._multiDrawStarts[mesh._multiDrawCount] = from * 4; mesh._multiDrawCounts[mesh._multiDrawCount++] = count; });
        const [a, b] = [(p.row % ROW) * SIDE, Math.floor(p.row / ROW) * SIDE];
        [[a, b], [a + SIDE, b], [a + SIDE, b + SIDE], [a, b + SIDE]].forEach(([x, y], k) => P.setXY(moved * 4 + k, (x / size.value.x) * 2 - 1, (y / size.value.y) * 2 - 1));
        moved += 1;
      }
      Object.assign(told, { moved, people: people.length });
      if (other) told_();
      if (!moved) return;
      book.value.needsUpdate = uniforms.vlFolkAt.value.needsUpdate = P.needsUpdate = true;
      quads.setDrawRange(0, moved * 6);
      for (const { meshes } of families.values()) for (const mesh of meshes) mesh.visible = mesh._multiDrawCount > 0;
      const [was, auto] = [renderer.getRenderTarget(), renderer.autoClear];
      renderer.autoClear = anew;
      renderer.setRenderTarget(target);
      renderer.render(scene, camera);
      renderer.setRenderTarget(was);
      renderer.autoClear = auto;
      told.drawn += 1;
    },
    dispose() {
      for (const { meshes } of families.values()) for (const one of meshes) one.material.dispose();
      for (const one of [wiper.material, quads, book.value, uniforms.vlFolkAt.value, cells, target?.depthTexture, target]) one?.dispose();
    },
  };
}
