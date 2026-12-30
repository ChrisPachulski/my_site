// A trial: real-time fur on the dogs by the steps, by day (branch tardis/fur-trial). Not for landing.
//
// A furred dog is four files, fetched after the town stands, never in the first entry:
//   public/world/fur/<name>.glb           nodes 'skin' and 'cards', in the dog's bind frame, metres
//     both    POSITION, NORMAL, TEXCOORD_0, JOINTS_0 and WEIGHTS_0 (four bones, by the rig's own order), COLOR_0 (red: how much light reaches the spot),
//             _COMB (four signed bytes: the way the hair lies along the skin; its length, 1 for scene extras.full metres)
//     cards   TEXCOORD_1 besides (across, along): a ribbon's corners all stand on its root, and are put in their places here
//     scene extras  sheet: metres the sheet is wide; full; skin and cards: how many indices are of the body it lies in, of what is there either way, of the one it stands in
//   <name>-colour.webp    sRGB, no light in it
//   <name>-normal.webp    tangent space, +Y up
//   <name>-comb.webp      red, green: the way the hair lies on the sheet, +Y up, 0.5 is none; blue: its length, 1 for full
// The bones are the drawn dog's (f.turns). Its own mesh keeps its eyes, nose and strap; the coat of it is left out while the fur is there.
//
// Shells: the skin drawn some times over in one instanced draw, each copy further out. A hair is a spot of one tile (strands()) that every copy looks up where the hair's root is,
// so that the hair leans the way it is combed. From inside to outside they are blended in the order they are drawn.
export const FURRED = 1;                                              // how many of the three: --try three=... in scripts/time-village.mjs times all
const LAYERS = [[1.3, 17], [2.4, 13], [4.2, 9], [8, 5]];              // nearer than so many metres, so many copies, the skin itself among them
const CELLS = 64;                                                     // hairs along a tile's side
const HAIR = 0.00078;                                                 // metres from one to the next

const LIGHT = `
uniform vec3 fuSun; uniform vec3 vlSun; uniform vec3 vlSunDir; uniform vec3 vlSky; uniform vec3 vlEarth;
// n: the skin's; t: along the hair; h: 0 at its root, 1 at its tip; ao: how open the spot is
vec3 fuLit(vec3 c, vec3 n, vec3 t, vec3 eye, float h, float ao, float sunny, float stray) {
  vec3 sun = fuSun * vlSun * 1.16; float nl = dot(n, vlSunDir);
  float open = clamp((nl + 0.22) / 1.22, 0.0, 1.0); float tl = dot(t, vlSunDir); float te = dot(t, eye);
  float deep = mix(0.52, 1.0, h);                                      // hairs over it shut the light out
  vec3 sum = sun * (sunny * open * deep * mix(1.0, sqrt(max(0.0, 1.0 - tl * tl)) * 1.12, 0.6));
  float shaded = 1.0 - 0.80 * sunny * open;
  sum += (mix(vlEarth, vlSky, 0.5 + 0.5 * n.y) + shaded * (sun * vec3(0.40, 0.335, 0.255) * (0.5 - 0.5 * n.y) + mix(vlSky, vec3(dot(vlSky, vec3(0.3, 0.6, 0.1))), 0.5) * (0.62 * max(n.y, 0.0) + 0.2 * (1.0 - abs(n.y))))) * (ao * mix(0.55, 1.0, h));
  float s = tl + te + stray; float r = (s + 0.10) / 0.16; float q = (s - 0.14) / 0.30;      // hair's two lights: a faint white one, and a broad one of its own colour (Marschner, as Karis has it)
  vec3 sheen = (0.020 * exp(-0.5 * r * r) * vec3(1.0, 0.93, 0.84) + 0.17 * exp(-0.5 * q * q) * pow(c, vec3(0.75))) * (sunny * smoothstep(-0.05, 0.45, nl) * h * h);
  return c * sum * 0.3183 + sun * sheen;
}`;
const BONES = `
uniform mat4 vlParts[32]; attribute vec4 skinIndex; attribute vec4 skinWeight; attribute vec4 _comb; attribute vec4 color;
uniform highp sampler2DShadow vlShadow; uniform mat4 vlShadowM;
mat4 fuSkin() { ivec4 j = ivec4(skinIndex + 0.5); return vlParts[j.x] * skinWeight.x + vlParts[j.y] * skinWeight.y + vlParts[j.z] * skinWeight.z + vlParts[j.w] * skinWeight.w; }
float fuSunny(vec3 p) { vec3 s = (vlShadowM * vec4(p, 1.0)).xyz; return all(greaterThan(s.xy, vec2(0.004))) && all(lessThan(s.xy, vec2(0.996))) && s.z < 1.0 ? textureLod(vlShadow, vec3(s.xy, s.z - 0.0006), 0.0) : 1.0; }`;

const SKIN_V = `${BONES}
attribute float layer; uniform float fuLayers; uniform float fuFull;
varying vec2 vUv_; varying vec3 vW; varying vec3 vN; varying vec3 vT; varying vec2 vMore; flat varying float vH;
void main() {
  mat4 m = modelMatrix * fuSkin(); vH = layer / fuLayers;
  vN = normalize(mat3(m) * normal.xyz); vT = normalize(mat3(m) * _comb.xyz + 1e-6);
  vec4 p = m * vec4(position, 1.0); float up = _comb.w * fuFull * vH;
  p.xyz += vN * (up * mix(0.42, 0.26, vH)); p.y -= up * vH * 0.05;      // it lies down toward its tip
  vW = p.xyz; vUv_ = uv; vMore = vec2(color.r, fuSunny(m[3].xyz + vec3(0.0, 0.25, 0.0)));
  gl_Position = projectionMatrix * viewMatrix * p;
}`;
const SKIN_F = `${LIGHT}
uniform sampler2D fuColour; uniform sampler2D fuNormal; uniform sampler2D fuComb; uniform sampler2D fuHair; uniform float fuFull; uniform float fuSheet; uniform float fuTile;
varying vec2 vUv_; varying vec3 vW; varying vec3 vN; varying vec3 vT; varying vec2 vMore; flat varying float vH;
void main() {
  vec3 comb = texture2D(fuComb, vUv_).rgb; float len = comb.b * fuFull; vec2 way = vec2(comb.r, 1.0 - comb.g) * 2.0 - vec2(1.0);
  vec2 cell = vUv_ * fuTile * ${CELLS}.0; float small = length(fwidth(cell)) * 0.7;      // hairs to a pixel
  if (vH > 0.0 && len < 0.0012) discard;
  vec2 root = vUv_ - way * (len * 0.92 * vH / fuSheet);
  vec4 hair = texture2D(fuHair, root * fuTile);
  float a = 1.0;
  if (vH > 0.0) {
    float w = clamp(fwidth(hair.r) * 0.8, 0.03, 0.35);
    a = mix(smoothstep(vH - w, vH + w, hair.r), 0.80 * pow(1.0 - vH, 1.15), smoothstep(0.45, 1.5, small)) * smoothstep(0.0012, 0.0035, len);
    if (a < 0.04) discard;
  }
  vec3 eye = normalize(cameraPosition - vW); vec3 n = normalize(vN);
  vec3 px = dFdx(vW), py = dFdy(vW); vec2 ux = dFdx(vUv_), uy = dFdy(vUv_); float det = ux.x * uy.y - ux.y * uy.x;
  vec3 tu = (px * uy.y - py * ux.y) * sign(det); vec3 tv = (px * uy.x - py * ux.x) * sign(det); vec3 bump = texture2D(fuNormal, root).xyz * 2.0 - 1.0;
  n = normalize(n + (normalize(tu + 1e-9) * bump.x + normalize(tv + 1e-9) * bump.y) * 0.8);
  vec3 c = texture2D(fuColour, root).rgb; float bare = smoothstep(0.0035, 0.0010, len);
  c *= mix(mix(0.84, 1.24, vH) * mix(1.0, 0.84 + 0.32 * hair.g, 1.0 - smoothstep(0.5, 2.0, small)), 1.0, bare);
  gl_FragColor = vec4(fuLit(c, n, normalize(vT - n * dot(vT, n) + n * 0.22), eye, mix(vH, 0.7, bare), vMore.x, vMore.y, (hair.g - 0.5) * 0.30 + bump.x * 0.2), a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const CARD_V = `${BONES}
uniform float fuFull; uniform float fuWide; attribute vec2 uv1;
varying vec2 vUv_; varying vec3 vW; varying vec3 vN; varying vec3 vT; varying vec2 vMore; varying vec3 vCard;
void main() {
  mat4 m = modelMatrix * fuSkin(); vN = normalize(mat3(m) * normal.xyz); vec3 d = normalize(mat3(m) * _comb.xyz);
  vec4 p = m * vec4(position, 1.0); float len = _comb.w * fuFull; float v = uv1.y; float id = fract(dot(position, vec3(917.0, 613.0, 389.0)));
  vec3 eye = normalize(cameraPosition - p.xyz); vec3 side = normalize(cross(d, eye) + 1e-5);
  p.xyz += d * (len * v) + vN * (len * (0.06 + (0.20 + 0.16 * id) * v)); p.y -= len * 0.14 * v * v;
  p.xyz += side * ((uv1.x - 0.5) * fuWide * (1.0 - 0.35 * v));
  vT = normalize(d + vN * 0.2); vW = p.xyz; vUv_ = uv; vCard = vec3(uv1, id); vMore = vec2(color.r, fuSunny(m[3].xyz + vec3(0.0, 0.25, 0.0)));
  gl_Position = projectionMatrix * viewMatrix * p;
}`;
const CARD_F = `${LIGHT}
uniform sampler2D fuColour;
varying vec2 vUv_; varying vec3 vW; varying vec3 vN; varying vec3 vT; varying vec2 vMore; varying vec3 vCard;
void main() {
  float x = vCard.x * 5.0; float k = floor(x); float one = fract(sin(k * 41.7 + vCard.z * 97.0) * 437.5);
  float wide = 0.42 * (1.0 - 0.75 * vCard.y); float off = abs(fract(x) - 0.5 - 0.22 * (one - 0.5) * vCard.y); float px = fwidth(x) * 0.7;
  float a = smoothstep(wide + px, wide - px, off) * min(1.0, 0.6 / max(px, 0.6)) * smoothstep(0.0, 0.30, vCard.y) * smoothstep(1.0, 0.72, vCard.y + 0.25 * one);
  if (a < 0.03) discard;
  vec3 c = texture2D(fuColour, vUv_).rgb * (1.02 + 0.30 * one);
  gl_FragColor = vec4(fuLit(c, normalize(vN), normalize(vT), normalize(cameraPosition - vW), 0.55 + 0.45 * vCard.y, vMore.x, vMore.y, (one - 0.5) * 0.4), a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

// One tile of hairs: red is how far up each spot of it there is still hair (its middle reaches furthest), green a tone of its own.
function strands(THREE) {
  const size = CELLS * 8;
  const data = new Uint8Array(size * size * 4);
  let seed = 7;
  const next = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const all = Array.from({ length: CELLS * CELLS }, () => [0.22 + 0.56 * next(), 0.22 + 0.56 * next(), 0.55 + 0.45 * next(), next()]);
  for (let y = 0; y < size; y += 1) for (let x = 0; x < size; x += 1) {
    const [u, v] = [(x + 0.5) / 8, (y + 0.5) / 8];
    let [best, tone] = [0, 0.5];
    for (let j = -1; j <= 1; j += 1) for (let i = -1; i <= 1; i += 1) {
      const [a, b] = [Math.floor(u) + i, Math.floor(v) + j];
      const [p, q, tall, t] = all[((b + CELLS) % CELLS) * CELLS + ((a + CELLS) % CELLS)];
      const up = tall * (1 - ((a + p - u) ** 2 + (b + q - v) ** 2) / 0.30);
      if (up > best) [best, tone] = [up, t];
    }
    data.set([best * 255, tone * 255, 0, 255], (y * size + x) * 4);
  }
  const map = new THREE.DataTexture(data, size, size);
  Object.assign(map, { wrapS: 1000, wrapT: 1000, magFilter: 1006, minFilter: 1008, generateMipmaps: true, anisotropy: 4, needsUpdate: true });      // three's RepeatWrapping, LinearFilter, LinearMipmapLinearFilter
  return map;
}

const picture = async (THREE, name, colour) => {
  const res = await fetch(import.meta.env.BASE_URL + 'world/fur/' + name + '.webp', { priority: 'low' });
  const map = new THREE.CanvasTexture(await createImageBitmap(await res.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
  Object.assign(map, { flipY: false, anisotropy: 8, colorSpace: colour ? THREE.SRGBColorSpace : THREE.NoColorSpace });
  return map;
};

// dogs: [{ f, drawn }], the figure (figures.js) and the mesh it is drawn by. Gives update(eye), called once a frame.
export async function makeFur(ctx, dogs, name = 'poppy') {
  const { THREE, rig, scene } = ctx;
  const path = 'world/fur/' + name + '.glb';
  const [model, colour, normal, comb] = await Promise.all([rig.loadGlb(path, path), picture(THREE, name + '-colour', true), picture(THREE, name + '-normal'), picture(THREE, name + '-comb')]);
  if (!model) return null;
  const { sheet, full, skin: skins, cards: ribbons, bones } = model.userData;
  const hair = strands(THREE);
  let lamp = null;
  scene.traverse((o) => { if (o.isDirectionalLight && !lamp) lamp = o; });
  const fuSun = { value: lamp.color.clone().multiplyScalar(lamp.intensity) };
  const laid = bones.indexOf('laid') * 16;
  const list = [...dogs].reverse().slice(0, FURRED).map(({ f, drawn }, i) => {
    const lit = Object.fromEntries(['vlSun', 'vlSunDir', 'vlSky', 'vlEarth', 'vlShadow', 'vlShadowM'].map((k) => [k, f.lit[k]]));
    const turns = i ? dogs[dogs.length - 1].f.turns : f.turns;         // the trial has the one dog's shape: the other two are the same one again where they lie
    const uniforms = { ...lit, fuSun, vlParts: { value: turns }, fuColour: { value: colour }, fuNormal: { value: normal }, fuComb: { value: comb }, fuHair: { value: hair }, fuFull: { value: full }, fuSheet: { value: sheet }, fuTile: { value: sheet / (HAIR * CELLS) }, fuLayers: { value: 1 }, fuWide: { value: 0.0030 } };
    const part = (node, vertexShader, fragmentShader, side, depthWrite) => {
      const { geometry: from } = model.getObjectByName(node);
      const g = new THREE.BufferGeometry();
      for (const [k, a] of Object.entries(from.attributes)) g.setAttribute(k, a);
      g.setIndex(from.index);
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader, side, transparent: true, depthWrite, fog: false }));
      Object.assign(m, { name: 'fur-' + node, frustumCulled: false, visible: false, renderOrder: node === 'skin' ? -10 : -9.9 });
      f.mesh.add(m);
      return m;
    };
    const skin = part('skin', SKIN_V, SKIN_F, THREE.FrontSide, true);
    skin.geometry.setAttribute('layer', new THREE.InstancedBufferAttribute(Float32Array.from({ length: 24 }, (_, k) => k), 1));
    Object.assign(skin.geometry, { isInstancedBufferGeometry: true, instanceCount: 1 });
    const cards = part('cards', CARD_V, CARD_F, THREE.DoubleSide, false);
    // What the drawn dog keeps: its faces that are no coat, after its own in the one list.
    const { index, attributes: { vlAux } } = drawn.geometry;
    const whole = index.array;
    const range = f.geometry.drawRange;
    const [from, to] = [range.start, Math.min(whole.length, range.start + range.count)];
    const bare = [];
    for (let k = from; k < to; k += 3) if (vlAux.getZ(whole[k]) < 71) bare.push(whole[k], whole[k + 1], whole[k + 2]);
    const both = new Uint32Array(whole.length + bare.length);
    both.set(whole);
    both.set(bare, whole.length);
    drawn.geometry.setIndex(new THREE.BufferAttribute(both, 1));
    const before = drawn.onBeforeRender;
    drawn.onBeforeRender = (...a) => {
      before(...a);
      if (skin.visible && drawn._multiDrawCount) [drawn._multiDrawStarts[0], drawn._multiDrawCounts[0]] = [whole.length * 4, bare.length];
    };
    const mid = new THREE.Vector3();
    skin.onBeforeRender = (_, __, camera) => {
      const n = LAYERS.find(([d]) => mid.setFromMatrixPosition(f.mesh.matrixWorld).distanceTo(camera.position) < d)?.[1] ?? LAYERS.at(-1)[1];
      skin.geometry.instanceCount = n;
      uniforms.fuLayers.value = n;
    };
    return { f, skin, cards, turns };
  });
  const range = (g, [a, b, c], flat) => g.setDrawRange(flat ? 0 : a, flat ? a + b : b + c);
  return {
    list,
    update(eye) {
      for (const { f, skin, cards, turns } of list) {
        const { x, y, z } = f.mesh.position;
        const far = eye ? Math.hypot(eye.x - x, (eye.y ?? y) - y, eye.z - z) : 99;
        skin.visible = far < LAYERS.at(-1)[0] && f.mesh.visible;
        cards.visible = skin.visible && far < 5;
        if (!skin.visible) continue;
        const flat = turns[laid] !== 0;
        range(skin.geometry, skins, flat);
        range(cards.geometry, ribbons, flat);
      }
    },
  };
}
