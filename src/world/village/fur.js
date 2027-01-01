/* global __FUR_MODELS__ */
// A trial: the dogs by the steps in real-time fur, by day (branch tardis/fur-trial). Not for landing.
//
// A dog is four files, fetched after the town stands, never in the first entry:
//   public/world/fur/<name>.glb           nodes 'skin' (triangles: the hide, the strap, the eyes and their lids) and 'cards' (a ribbon's root each), as it stands
//     POSITION in steps of scene extras.grain metres; NORMAL, its fourth byte how much light reaches the spot; TEXCOORD_0; JOINTS_0 and WEIGHTS_0 (four bones, by the rig's
//     own order); _COMB (four signed bytes: the way the hair lies along the skin; its length, 1 for scene extras.full metres; -1: this is an eyeball, and TEXCOORD_0 is
//     where on it, round the way it looks); _SIT, how far a corner is moved before its bones when the dog sits; _SITN, NORMAL as it is then
//     _SIT's fourth number is how much closer than on the body the sheet's texels lie there, in thousandths: twice as close on the head
//     a root (rooted()): _ROOT, its triangle, how much of that's second and third corner is in it, how long the ribbon is (65535: full); _LEAN, how far off the hair's way it stands
//     scene extras  tint: what its colours are drawn with, 1 where there is none; iris: its colour and its edge's; sheet: metres the sheet is wide, on the body; full; grain; joints and poses, which its figure takes on (figures.js, adopt())
//   <name>-colour.webp    sRGB, no light in it
//   <name>-normal.webp    tangent space, +Y up; in place of its blue, which follows from the rest, 1 less how wet the skin is (lid rims)
//   <name>-comb.webp      red, green: the way the hair lies on the sheet, +Y up, 0.5 is none; blue: its length, 1 for full
// and four more as <name>-lying, the body it lies in: its _SIT is how far its ribs go with a breath, it has no _SITN, and it has six bones of its own (BEDDED). The one gives way to the other,
// a quarter of a second long, when the dog is all but down (figures.js, nap.flat and nap.fade).
// world-models/town/dog_body.py makes the skin, dog_move.py its bones and shapes, dog_lie.py the lying one, dog_pack.py these files.
// The bones of the one that stands are the figure's (f.turns). What the town's own file has for the dog is not drawn once this is there.
//
// Shells: the skin drawn some times over in one instanced draw, each copy further out. A hair is a spot of one tile (strands()) that every copy looks up where the hair's root is,
// so that the hair leans the way it is combed. From inside to outside they are blended in the order they are drawn.
const NAMES = ['ruby', 'moose', 'poppy'];                             // the companion, and its friends in their order
const MOST = 17;                                                      // copies of the skin at the most, itself among them, and at the least; between them it goes by how many
const LEAST = 4;                                                      // pixels of the page a hair of COAT metres covers, whatever the distance, the screen or the zoom
const COAT = 0.008;
const [NEAR, FAR] = [6, 8];                                           // from the one to the other the hair goes in, and past that it is the bare skin in its colours
const CELLS = 64;                                                     // hairs along a tile's side
const HAIR = 0.00056;                                                 // metres from one to the next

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
uniform mat4 vlParts[32]; uniform float fuGrain; attribute vec4 skinIndex; attribute vec4 skinWeight; attribute vec4 _comb; attribute vec4 way4;
uniform highp sampler2DShadow vlShadow; uniform mat4 vlShadowM;
attribute vec4 _sit; attribute vec4 _sitn; uniform vec3 fuRest;      // how far it sits, how far it lies, its breath
vec3 fuAt() { return (position + _sit.xyz * fuRest.x) * fuGrain; }
vec4 fuWay4() { return way4 * (1.0 - fuRest.x) + _sitn * fuRest.x; }
vec3 fuCombed() { vec3 a = way4.xyz, b = normalize(fuWay4().xyz); return _comb.xyz - (a + b) * (dot(_comb.xyz, b) / max(1.0 + dot(a, b), 0.05)); }      // the hair turns with the skin under it
vec4 fuPut(mat4 s) {
  vec4 p = s * vec4(fuAt(), 1.0);
  p.y *= 1.0 + 0.014 * fuRest.z * fuRest.y;                            // lying it breathes from the ground up
  return modelMatrix * p;
}
mat4 fuSkin() { ivec4 j = ivec4(skinIndex + 0.5); return vlParts[j.x] * skinWeight.x + vlParts[j.y] * skinWeight.y + vlParts[j.z] * skinWeight.z + vlParts[j.w] * skinWeight.w; }
float fuSunny(vec3 p) { vec3 s = (vlShadowM * vec4(p, 1.0)).xyz; return all(greaterThan(s.xy, vec2(0.004))) && all(lessThan(s.xy, vec2(0.996))) && s.z < 1.0 ? textureLod(vlShadow, vec3(s.xy, s.z - 0.0006), 0.0) : 1.0; }`;

// While one body gives way to the other each has the pixels the other leaves out, by an even noise over the screen.
const SHARE = `
uniform vec2 fuPart;
void fuShare() { if (fuPart.y - fuPart.x < 1.0) { float d = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))); if (d < fuPart.x || d >= fuPart.y) discard; } }`;
const SKIN_V = `${BONES}
attribute float layer; uniform float fuLayers; uniform float fuFull; uniform float fuFade;
varying vec2 vUv_; varying vec3 vW; varying vec3 vN; varying vec3 vT; varying vec2 vMore; flat varying float vH; flat varying float vEye; flat varying float vClose;
void main() {
  vClose = _sit.w * 0.001;
  mat4 s = fuSkin(), m = modelMatrix * s; vec4 w4 = fuWay4(); vH = layer / fuLayers; vEye = step(_comb.w, -0.5);
  if (vEye > 0.5 && layer > 0.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  vN = normalize(mat3(m) * w4.xyz); vT = normalize(mat3(m) * fuCombed() + 1e-6);
  vec4 p = fuPut(s); float up = max(_comb.w, 0.0) * fuFull * vH * fuFade;
  p.xyz += vN * (up * mix(0.50, 0.34, vH)); p.y -= up * vH * 0.05;      // it lies down toward its tip
  vW = p.xyz; vUv_ = uv; vMore = vec2(w4.w, fuSunny(modelMatrix[3].xyz + vec3(0.0, 0.25, 0.0)));
  gl_Position = projectionMatrix * viewMatrix * p;
}`;
// The wet eye: a cornea that shows the sky, the houses' dark band and the paving, and under it, deeper, the iris and a wide pupil; dark past it, for a dog shows no white.
const EYE = `
uniform vec3 fuIris; uniform vec3 fuEdge;
vec3 fuSeen(vec3 r) {                                                 // what stands round the steps, in a mirror
  vec3 c = mix(vlEarth * 0.42, vlEarth * vec3(0.10, 0.085, 0.07), smoothstep(-0.16, -0.02, r.y));
  return mix(c, vlSky * mix(0.80, 0.36, smoothstep(0.30, 0.85, r.y)), smoothstep(0.20, 0.34, r.y));
}
vec3 fuEye(vec2 q, vec3 n, vec3 x, vec3 y, vec3 eye, float sunny) {
  float nv = max(dot(n, eye), 0.05); vec2 p = q - vec2(dot(eye, x), dot(eye, y)) * (0.17 / max(nv, 0.4)); float r = length(p); float a = atan(p.y, p.x);
  float thread = 0.5 + 0.25 * sin(a * 31.0 + 2.0 * sin(a * 7.0)) + 0.25 * sin(a * 53.0 + r * 14.0);
  vec2 from = vec2(dot(vlSunDir, x), dot(vlSunDir, y));
  vec3 c = mix(fuEdge, fuIris * 1.35, thread * smoothstep(0.80, 0.52, r)) * (1.0 + 1.3 * max(0.0, -dot(p, from)));      // the light that falls in lights the far side of the iris
  c = mix(c, vec3(0.0018, 0.001, 0.001), smoothstep(0.51, 0.45, r)); c = mix(c, fuEdge * 0.8, smoothstep(0.66, 0.80, r));
  c *= mix(0.35, 1.0, smoothstep(0.62, 0.10, q.y));                    // under the upper lid
  vec3 sun = fuSun * vlSun; vec3 sum = c * (sun * sunny * (0.25 + 0.75 * max(dot(n, vlSunDir), 0.0)) + 0.7 * mix(vlEarth, vlSky, 0.5 + 0.5 * n.y)) * 0.3183;
  vec3 back = reflect(-eye, n); float f = 0.022 + 0.978 * pow(1.0 - nv, 5.0);
  return sum + fuSeen(back) * f * mix(0.35, 1.0, smoothstep(0.50, -0.05, q.y)) + sun * sunny * (0.9 * pow(max(dot(back, vlSunDir), 0.0), 1400.0) + 0.012 * pow(max(dot(back, vlSunDir), 0.0), 60.0));
}`;
const SKIN_F = `${LIGHT}${EYE}${SHARE}
uniform sampler2D fuColour; uniform vec3 fuTint; uniform sampler2D fuNormal; uniform sampler2D fuComb; uniform sampler2D fuHair; uniform float fuFull; uniform float fuSheet; uniform float fuTile; uniform float fuFade; uniform float fuLayers;
varying vec2 vUv_; varying vec3 vW; varying vec3 vN; varying vec3 vT; varying vec2 vMore; flat varying float vH; flat varying float vEye; flat varying float vClose;
void main() {
  fuShare();
  vec3 eye = normalize(cameraPosition - vW); vec3 n = normalize(vN);
  vec3 px = dFdx(vW), py = dFdy(vW); vec2 ux = dFdx(vUv_), uy = dFdy(vUv_); float det = ux.x * uy.y - ux.y * uy.x;
  vec3 tu = normalize((px * uy.y - py * ux.y) * sign(det) + 1e-9); vec3 tv = normalize((px * uy.x - py * ux.x) * sign(det) + 1e-9);      // tv: up the sheet
  if (vEye > 0.5) {
    gl_FragColor = vec4(fuEye(vec2(vUv_.x, 1.0 - vUv_.y) * 2.0 - 1.0, n, tu, tv, eye, vMore.y), 1.0);
  } else {
    vec3 comb = texture2D(fuComb, vUv_).rgb; float len = comb.b * fuFull; vec2 way = vec2(comb.r, 1.0 - comb.g) * 2.0 - vec2(1.0);
    if (vH > 0.0 && len < 0.0006) discard;
    float tile = fuTile / vClose; vec2 cell = vUv_ * tile * ${CELLS}.0; float foot = length(vec4(dFdx(cell), dFdy(cell))) * 0.7;      // hairs to a pixel
    float reach = len * 0.92 * vClose / fuSheet; vec2 root = vUv_ - way * (reach * vH);
    // looked up along the hair as far as from one copy to the next, or its copies stood apart as a row of dots
    // and hairs too thin for a pixel are looked up as locks of two, four and more: the tile again at half the scale, one size going over into the next
    float size = clamp(log2(max(foot, 0.01) / 0.40), 0.0, 2.0); float k = floor(size); float less = exp2(-k);
    vec2 along = way * (reach * tile * 0.9 / fuLayers); vec2 over = vec2(-way.y, way.x) * (max(foot, 0.10) * 0.8 / ${CELLS}.0);
    vec4 hair = mix(textureGrad(fuHair, root * tile * less + 0.37 * k, along * less, over * less), textureGrad(fuHair, root * tile * less * 0.5 + 0.37 * (k + 1.0), along * less * 0.5, over * less * 0.5), size - k);
    foot *= exp2(-size);
    float a = 1.0;
    if (vH > 0.0) {
      float w = clamp(foot * 0.45, 0.05, 0.35);
      a = mix(smoothstep(vH - w, vH + w, hair.r * 1.18), 0.78 * pow(1.0 - vH, 1.15), max(smoothstep(0.55, 1.7, foot), 0.75 * smoothstep(0.5, 1.9, size))) * smoothstep(0.0006, 0.0016, len);
      if (a < 0.04) discard;
    }
    vec3 map = texture2D(fuNormal, root).xyz; vec2 bump = map.xy * 2.0 - 1.0; float wet = smoothstep(0.55, 0.10, map.z);
    n = normalize(n + (tu * bump.x + tv * bump.y) * 0.7);
    vec3 c = texture2D(fuColour, root).rgb * fuTint; float bare = smoothstep(0.0016, 0.0006, len);
    c *= mix(mix(0.80 + 0.10 * size, 1.26, vH) * mix(1.0, 0.70 + 0.60 * hair.g, (1.0 - smoothstep(0.7, 2.6, foot)) * (1.0 - 0.36 * size)), 1.0, bare);
        vec3 along_ = tu * way.x - tv * way.y + vT * 0.02;                  // as the sheet has it: a shape turns the skin more than its bones do
    vec3 sum = fuLit(c, n, normalize(along_ - n * dot(along_, n) + n * 0.22), eye, mix(vH, 0.7, bare), vMore.x, vMore.y, (hair.g - 0.5) * 0.34 * (1.0 - 0.4 * size) + bump.x * 0.2);
    if (wet > 0.0 && vH == 0.0) {                                    // the skin is wet, not the hairs on it: they went grey
      vec3 back = reflect(-eye, n); sum += wet * (fuSeen(back) * (0.05 + 0.5 * pow(1.0 - max(dot(n, eye), 0.0), 4.0)) + fuSun * vlSun * vMore.y * 0.10 * pow(max(dot(back, vlSunDir), 0.0), 90.0)); }
    gl_FragColor = vec4(sum, a * (vH == 0.0 ? 1.0 : fuFade));
  }
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const CARD_V = `${BONES}
uniform float fuFull; uniform float fuWide; attribute vec2 uv1;      // a ribbon's corner: across, along
varying vec2 vUv_; varying vec3 vW; varying vec3 vN; varying vec3 vT; varying vec2 vMore; varying vec3 vCard;
void main() {
  mat4 s = fuSkin(), m = modelMatrix * s; vec4 w4 = fuWay4(); vN = normalize(mat3(m) * w4.xyz); vec3 d = normalize(mat3(m) * fuCombed());
  vec4 p = fuPut(s); float len = _comb.w * fuFull; float v = uv1.y; float id = fract(dot(position, vec3(0.0917, 0.0613, 0.0389)));
  vec3 eye = normalize(cameraPosition - p.xyz); vec3 side = normalize(cross(d, eye) + 1e-5);
  p.xyz += d * (len * v) + vN * (len * (0.05 + (0.22 + 0.22 * id) * v)); p.y -= len * 0.14 * v * v;
  p.xyz += side * ((uv1.x - 0.5) * fuWide * (1.0 - 0.35 * v));
  vT = normalize(d + vN * 0.2); vW = p.xyz; vUv_ = uv; vCard = vec3(uv1, id); vMore = vec2(w4.w, fuSunny(modelMatrix[3].xyz + vec3(0.0, 0.25, 0.0)));
  gl_Position = projectionMatrix * viewMatrix * p;
}`;
const CARD_F = `${LIGHT}${SHARE}
uniform sampler2D fuColour; uniform vec3 fuTint; uniform float fuFade;
varying vec2 vUv_; varying vec3 vW; varying vec3 vN; varying vec3 vT; varying vec2 vMore; varying vec3 vCard;
void main() {
  fuShare();
  float x = vCard.x * 4.0; float k = floor(x); float one = fract(sin(k * 41.7 + vCard.z * 97.0) * 437.5);
  float wide = 0.42 * (1.0 - 0.75 * vCard.y); float off = abs(fract(x) - 0.5 - 0.22 * (one - 0.5) * vCard.y); float px = fwidth(x) * 0.7;
  float a = smoothstep(wide + px, wide - px, off) * min(1.0, 0.6 / max(px, 0.6)) * smoothstep(0.0, 0.30, vCard.y) * smoothstep(1.0, 0.72, vCard.y + 0.25 * one);
  a *= fuFade * mix(1.0, 0.16, smoothstep(0.20, 0.62, abs(dot(normalize(vN), normalize(cameraPosition - vW)))));      // for the outline: over the coat they were tufts
  if (a < 0.03) discard;
  vec3 c = texture2D(fuColour, vUv_).rgb * fuTint * (1.02 + 0.30 * one);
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
  Object.assign(map, { flipY: false, anisotropy: 4, colorSpace: colour ? THREE.SRGBColorSpace : THREE.NoColorSpace });
  return map;
};

// dogs: [{ f, drawn }], the figure (figures.js) and the mesh it is drawn by, in the order of NAMES. Gives { list, update(eye) }, called once a frame.
export async function makeFur(ctx, dogs) {
  const { THREE, scene } = ctx;
  const hair = strands(THREE);
  let lamp = null;
  scene.traverse((o) => { if (o.isDirectionalLight && !lamp) lamp = o; });
  const fuSun = { value: lamp.color.clone().multiplyScalar(lamp.intensity) };
  const list = (await Promise.all(dogs.map((dog, i) => (__FUR_MODELS__[NAMES[i]] ? furred(ctx, dog, NAMES[i], hair, fuSun) : null)))).filter(Boolean);
  // Made ready before any of it is seen: the ribbons are first drawn from 5 m off, and on a first visit that frame held the page for a quarter of a second, in the porch's mouth.
  await ctx.prime?.(Object.assign(new THREE.Group(), { children: list.flatMap(({ up, bed }) => [up, bed].filter(Boolean).flatMap((coat) => [coat.skin, coat.cards])) }));
  list.forEach(worn);
  return {
    list,
    update(eye) {
      for (const { f, up, bed } of list) {
        const { x, y, z } = f.mesh.position;
        const far = eye ? Math.hypot(eye.x - x, (eye.y ?? y) - y, eye.z - z) : 99;
        const over = bed ? f.nap.fade ?? 0 : 0;
        for (const coat of [up, bed]) {
          if (!coat) continue;
          const { skin, cards } = coat;
          skin.visible = f.mesh.visible && (coat === bed ? over > 0 : over < 1);
          coat.uniforms.fuPart.value.set(coat === bed ? 0 : over, coat === bed ? over : 1);
          cards.renderOrder = (skin.renderOrder = -10 - Math.min(far, 90) / 100) + 0.0001;      // the furthest first: hair of the one before it lies over it
          cards.visible = skin.visible && far < 5;
        }
        up.uniforms.fuRest.value.set(f.nap.sit, f.nap.lie, f.nap.breath);
        if (bed?.skin.visible) bed.stir(f.nap);
      }
    },
  };
}

const BEDDED = ['laid', 'head', 'ear.L', 'ear.R', 'tail', 'lids'];
// What moves of one that lies: its matrices, and stir(nap), which writes them.
function bedded(THREE, { joints, head: h }) {
  const parts = new Float32Array(32 * 16);
  const [left, , ahead] = [0, 1, 2].map((k) => new THREE.Vector3(h[0][k], h[1][k], h[2][k]));
  const at = joints.map(([, ...p]) => new THREE.Vector3(...p));
  const q = new THREE.Quaternion();
  const one = new THREE.Quaternion();
  const all = BEDDED.map(() => new THREE.Matrix4());
  const [there, back] = [new THREE.Matrix4(), new THREE.Matrix4()];
  const put = (i, from, ...turns) => {
    q.identity();
    for (const [axis, by] of turns) q.multiply(one.setFromAxisAngle(axis, by));
    there.makeRotationFromQuaternion(q).setPosition(at[i]).multiply(back.makeTranslation(-at[i].x, -at[i].y, -at[i].z));
    all[i].multiplyMatrices(all[from], there);
  };
  const y = new THREE.Vector3(0, 1, 0);
  const stir = (nap, rest) => {
    put(1, 0, [y, nap.yaw], [left, nap.pitch], [ahead, nap.roll]);
    put(2, 1, [ahead, nap.ears]);
    put(3, 1, [ahead, -nap.ears]);
    put(4, 0, [y, 0.18 * nap.wag]);                                       // lying, further than this folds it where it bends
    put(5, 1, [left, nap.lids]);
    all.forEach((m, i) => m.toArray(parts, i * 16));
    rest.set(nap.breath, 0, 0);
  };
  return { parts, stir };
}

const files = (THREE, rig, name) => Promise.all([rig.loadGlb(__FUR_MODELS__[name], 'world/fur/' + name + '.glb'), picture(THREE, name + '-colour', true), picture(THREE, name + '-normal'), picture(THREE, name + '-comb')]);

async function furred({ THREE, rig }, { f, drawn }, name, hair, fuSun) {
  const [stands, lies] = await Promise.all([files(THREE, rig, name), __FUR_MODELS__[name + '-lying'] ? files(THREE, rig, name + '-lying') : [null]]);
  if (!stands[0]) return null;
  const up = clad(THREE, f, stands, hair, fuSun, f.turns);
  let bed = null;
  if (lies[0]) {
    const { parts, stir } = bedded(THREE, lies[0].userData);
    bed = clad(THREE, f, lies, hair, fuSun, parts);
    bed.stir = (nap) => stir(nap, bed.uniforms.fuRest.value);
  }
  return { f, up, bed, drawn, joints: stands[0].userData, poses: lies[0]?.userData.poses };
}
// In one step: its own joints, its own skin, and nothing of the old one.
function worn({ f, up, bed, drawn, joints, poses }) {
  f.adopt(joints, poses);
  for (const coat of [up, bed]) if (coat) f.mesh.add(coat.skin, coat.cards);
  // It stays in the scene with nothing to draw. Hidden (visible = false) the whole frame took 0.9 ms longer beside the rotunda, at two pixels to one, on the deathstar's Radeon; why is not known.
  const was = drawn.onBeforeRender;
  drawn.onBeforeRender = (...a) => { was(...a); drawn._multiDrawCount = 0; };
}

// What each ribbon stands on, out of its triangle's corners: { name: numbers }. It goes with the first corner's bones, and so with that one's shape too.
function rooted({ index, attributes }, { _root: root, _lean: lean }) {
  const out = {};
  for (const [k, a] of Object.entries(attributes)) {
    if (k === 'layer') continue;
    const size = k === 'uv' ? 2 : 4;
    const to = (out[k] = new Float32Array(root.count * size));
    const mixed = ['position', 'way4', 'uv', '_comb'].includes(k);
    for (let i = 0; i < root.count; i += 1) {
      const [t, b, c] = [root.getX(i) * 3, root.getY(i) / 65535, root.getZ(i) / 65535];
      const [p, q, r] = [index.getX(t), index.getX(t + 1), index.getX(t + 2)];
      for (let n = 0; n < size; n += 1) to[i * size + n] = mixed && !(k === 'way4' && n === 3) ? a.getComponent(p, n) * (1 - b - c) + a.getComponent(q, n) * b + a.getComponent(r, n) * c : a.getComponent(p, n);
      if (k === '_comb') {
        const l = Math.hypot(to[i * 4], to[i * 4 + 1], to[i * 4 + 2]) || 1;
        for (let n = 0; n < 3; n += 1) to[i * 4 + n] = to[i * 4 + n] / l + lean.getComponent(i, n);
        to[i * 4 + 3] = root.getW(i) / 65535;
      }
      if (k === '_sit') to[i * 4 + 3] = 1000;
    }
  }
  return out;
}

// One body in its coat: { skin, cards, uniforms }.
function clad(THREE, f, [model, colour, normal, comb], hair, fuSun, parts) {
  const { sheet, full, grain, iris = ['#24120b', '#0d0705'], tint = [1, 1, 1] } = model.userData;
  const lit = Object.fromEntries(['vlSun', 'vlSunDir', 'vlSky', 'vlEarth', 'vlShadow', 'vlShadowM'].map((k) => [k, f.lit[k]]));
  const uniforms = { ...lit, fuSun, vlParts: { value: parts }, fuColour: { value: colour }, fuTint: { value: new THREE.Vector3(...tint) }, fuPart: { value: new THREE.Vector2(0, 1) }, fuNormal: { value: normal }, fuComb: { value: comb }, fuHair: { value: hair }, fuFull: { value: full }, fuSheet: { value: sheet }, fuTile: { value: sheet / (HAIR * CELLS) }, fuLayers: { value: 1 }, fuWide: { value: 0.0016 }, fuFade: { value: 1 }, fuRest: { value: new THREE.Vector3() }, fuGrain: { value: grain }, fuIris: { value: new THREE.Color(iris[0]) }, fuEdge: { value: new THREE.Color(iris[1]) } };
  const part = (node, g, vertexShader, fragmentShader, side, depthWrite) => {
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader, side, transparent: true, depthWrite, fog: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }));
    Object.assign(m, { name: 'fur-' + node, visible: false, renderOrder: node === 'skin' ? -10 : -9.9 });
    return m;
  };
  const named = (k) => (k === 'normal' ? 'way4' : k);                  // three has a normal of three numbers: this one's fourth is wanted
  const { index, attributes } = model.getObjectByName('skin').geometry;
  const hide = new THREE.BufferGeometry();
  for (const [k, a] of Object.entries(attributes)) hide.setAttribute(named(k), a);
  if (!attributes._sitn) hide.setAttribute('_sitn', attributes.normal);
  hide.setIndex(index);
  hide.setAttribute('layer', new THREE.InstancedBufferAttribute(Float32Array.from({ length: MOST }, (_, k) => k), 1));
  Object.assign(hide, { isInstancedBufferGeometry: true, instanceCount: 1 });
  const skin = part('skin', hide, SKIN_V, SKIN_F, THREE.FrontSide, true);
  const strip = new THREE.BufferGeometry();
  const roots = rooted(hide, model.getObjectByName('cards').geometry.attributes);
  strip.setAttribute('uv1', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 0, 0.5, 1, 0.5, 0, 1, 1, 1]), 2));
  strip.setIndex([0, 1, 2, 2, 1, 3, 2, 3, 4, 4, 3, 5]);
  for (const [k, array] of Object.entries(roots)) strip.setAttribute(k, new THREE.InstancedBufferAttribute(array, k === 'uv' ? 2 : 4));
  Object.assign(strip, { isInstancedBufferGeometry: true, instanceCount: roots.position.length / 4 });
  const cards = part('cards', strip, CARD_V, CARD_F, THREE.DoubleSide, false);
  hide.boundingSphere = strip.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.15, 0), 0.65);      // whatever it does it is within that: out of the view it is not drawn
  const mid = new THREE.Vector3();
  skin.onBeforeRender = (renderer, _, camera) => {
    const d = mid.setFromMatrixPosition(f.mesh.matrixWorld).distanceTo(camera.position);
    const pixels = (COAT * camera.projectionMatrix.elements[5] * renderer.domElement.height) / (2 * d * renderer.getPixelRatio());      // the page's, not the screen's: a sharper one took half as many copies more, for nothing anybody saw
    const n = d > FAR ? 1 : Math.min(MOST, Math.max(LEAST, Math.round(3 + pixels * 0.95)));
    skin.geometry.instanceCount = n;
    uniforms.fuLayers.value = n;
    const k = Math.min(1, Math.max(0, (FAR - d) / (FAR - NEAR)));
    uniforms.fuFade.value = k * k * (3 - 2 * k);
  };
  return { skin, cards, uniforms };
}
