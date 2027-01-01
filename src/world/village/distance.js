// What is too far off to walk to: the mountains, in both registers, and by day the clouds and the air. Each is painted once by the
// card, when a register is built, into a panorama laid out by bearing and height, and a frame reads it back with one look a pixel: so a
// cloud may be marched through and a mountain worn by water, and a frame pays for neither. Nothing of it is fetched.
//
//   ranges(ctx, table, sun, pace)   the mountains: { mesh, dispose }
//   clouds(ctx, table, sun, pace)   by day, cloud and air over the room's sky (sky.js): { mesh, dispose }
//
// table: index.js randoms(). pace: awaited between strips of a panorama, so the painting is shared out over the build.
// Both are looked up by the way a pixel is seen, not by where it lies on its mesh: they stand as far off from the wall as from the piazza.
import { skyClock } from '../aurora.js';
import { TABLED } from './finish.js';

const TAU = Math.PI * 2;
const RANGES = { width: 8192, height: 640, low: -0.026, high: 0.300, strips: 16 };      // radians up from level: what the strip holds
const CLOUDS = { width: 4096, height: 1024, strips: 32 };
const glsl = (v) => (Number.isInteger(v) ? v + '.0' : String(v));

// Value noise with its slope, worked out in full: the card's own blending of a table has too few steps for a hillside.
const TERRAIN = `
uniform sampler2D vlTable;
float at(ivec2 p) { return texelFetch(vlTable, p & 255, 0).r; }
vec3 noised(vec2 x) {
  ivec2 i = ivec2(floor(x)); vec2 f = fract(x);
  vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0); vec2 du = 30.0 * f * f * (f * (f - 2.0) + 1.0);
  float a = at(i), b = at(i + ivec2(1, 0)), c = at(i + ivec2(0, 1)), d = at(i + ivec2(1, 1));
  return vec3(a + (b - a) * u.x + (c - a) * u.y + (a - b - c + d) * u.x * u.y, du * (vec2(b - a, c - a) + (a - b - c + d) * u.yx));
}
const mat2 TURN = mat2(0.8, -0.6, 0.6, 0.8);
// Kilometres up, at p kilometres from the piazza. Steep ground takes less of the finer noise, so ridges stay sharp and valleys fill.
float land(vec2 p, int octaves) {
  float r = length(p);
  if (r < 2.4) return 0.0;
  vec2 q = p * 0.42 + vec2(11.3, 4.7);
  q += 0.55 * (vec2(noised(q * 0.7).x, noised(q * 0.7 + 17.0).x) - 0.5);
  float sum = 0.0, amp = 1.0; vec2 slope = vec2(0.0);
  for (int i = 0; i < octaves; i++) {
    vec3 n = noised(q);
    if (i < 3) { float s = 1.0 - sqrt((2.0 * n.x - 1.0) * (2.0 * n.x - 1.0) + 0.012); sum += amp * mix(n.x, s, 0.46); slope += n.yz * amp * 0.45; }
    else { slope += n.yz * amp * 1.2; sum += amp * (i < 5 ? 0.62 : 0.40) * (n.x - 0.30) / (1.0 + dot(slope, slope) * 1.3); }
    amp *= i < 3 ? 0.42 : 0.48; q = TURN * q * 2.03 + 3.7;
  }
  float mass = noised(p * 0.105 + vec2(5.2, 23.1)).x;                    // where the ranges stand high, and where the country opens
  float mass2 = noised(p * 0.072 + vec2(41.7, 9.4)).x;
  float near = smoothstep(2.6, 7.0, r) * (1.0 - 0.6 * smoothstep(7.6, 10.5, r)) * mix(0.46, 1.0, smoothstep(0.22, 0.78, mass));
  float back = smoothstep(9.5, 16.5, r) * mix(0.34, 1.52, smoothstep(0.30, 0.74, mass2));
  return max(0.0, sum - 0.30) * (1.45 * near + 2.55 * back);
}`;

// A panorama's target, and a quad or a mesh drawn into it a strip at a time.
function panorama({ THREE }, { width, height }, depth) {
  return new THREE.WebGLRenderTarget(width, height, { depthBuffer: depth, colorSpace: 'srgb', generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, wrapS: 1000 });      // three's RepeatWrapping
}
async function paint({ THREE, renderer }, target, mesh, strips, pace, each) {
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera();
  mesh.frustumCulled = false;
  scene.add(mesh);
  const before = renderer.getRenderTarget();                           // its program is made off the thread: drawn at once, the page waited for it
  renderer.setRenderTarget(target);
  const made = renderer.compileAsync(scene, camera);
  renderer.setRenderTarget(before);
  await made;
  const color = new THREE.Color();
  for (let i = 0; i < strips; i += 1) {
    each(i);
    const was = { target: renderer.getRenderTarget(), auto: renderer.autoClear, alpha: renderer.getClearAlpha() };
    renderer.getClearColor(color);
    renderer.autoClear = false;
    renderer.setRenderTarget(target);
    if (!i) {
      renderer.setClearColor(0x000000, 0);
      renderer.clear();
    }
    renderer.render(scene, camera);
    renderer.setRenderTarget(was.target);
    renderer.autoClear = was.auto;
    renderer.setClearColor(color, was.alpha);
    await pace();
  }
  mesh.geometry.dispose();
  mesh.material.dispose();
}

export async function ranges(ctx, table, sun, pace) {
  const { THREE, mode, renderer } = ctx;
  const day = mode === 'day';
  const size = { ...RANGES, width: Math.min(RANGES.width, renderer.capabilities.maxTextureSize) };
  const target = panorama(ctx, size, true);
  // One strip's ground, near to far, set out by the vertex shader: [across, out], 0 to 1 each.
  const [across, out] = [160, 220];
  const P = new Float32Array((across + 1) * (out + 1) * 3);
  const I = new Uint32Array(across * out * 6);
  for (let j = 0, v = 0; j <= out; j += 1) for (let i = 0; i <= across; i += 1, v += 1) P.set([i / across, j / out, 0], v * 3);
  for (let j = 0, k = 0; j < out; j += 1) for (let i = 0; i < across; i += 1, k += 6) {
    const a = j * (across + 1) + i;
    I.set([a, a + 1, a + across + 2, a, a + across + 2, a + across + 1], k);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3));
  g.setIndex(new THREE.BufferAttribute(I, 1));
  // The light on them comes in lower than the sun's own, which stands so high at this hour that a mountain has no shaded side.
  const low = sun.clone();
  low.y = Math.min(low.y, 0.62 * Math.hypot(low.x, low.z));
  const strip = { value: new THREE.Vector2() };
  const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
    uniforms: { vlTable: { value: table.texture }, strip, sun: { value: low.normalize() } },
    vertexShader: `uniform vec2 strip; varying vec3 vAt;${TERRAIN}
void main() {
  float a = (strip.x + position.x * strip.y) * ${glsl(TAU)} - ${glsl(Math.PI)};
  float r = 2.4 * pow(24.0 / 2.4, position.y);
  vec2 p = vec2(sin(a), cos(a)) * r;
  float h = land(p, 7) - 0.0000785 * r * r;                             // and the world is round
  vAt = vec3(p.x, h, p.y);
  float up = atan(h - 0.004, r);
  gl_Position = vec4((strip.x + position.x * strip.y) * 2.0 - 1.0, (up - ${glsl(size.low)}) / ${glsl(size.high - size.low)} * 2.0 - 1.0, position.y * 1.9 - 0.95, 1.0);
}`,
    fragmentShader: `uniform vec3 sun; varying vec3 vAt;${TERRAIN}
float soft(vec2 p) { return 0.55 * noised(p).x + 0.29 * noised(p * 2.1 + 3.1).x + 0.16 * noised(p * 4.3 + 9.2).x; }
void main() {
  vec2 p = vAt.xz; float r = length(p);
  float e = 0.0045 * r / 3.0;
  float h = land(p, 10);
  vec3 n = normalize(vec3(h - land(p + vec2(e, 0.0), 10), e, h - land(p + vec2(0.0, e), 10)));
  float lit = max(dot(n, sun), 0.0);
  float shut = 0.0;                                                      // the next spur's shadow
  for (int i = 1; i <= 7; i++) { float s = 0.055 * float(i * i) * 0.55 + 0.04; vec3 q = vec3(p.x, h, p.y) + sun * s; shut = max(shut, smoothstep(0.0, 0.10 + 0.05 * s, (land(q.xz, 6) - q.y))); }
  lit *= 1.0 - 0.85 * shut;
  float hollow = clamp((land(p + vec2(0.16, 0.0), 5) + land(p - vec2(0.16, 0.0), 5) + land(p + vec2(0.0, 0.16), 5) + land(p - vec2(0.0, 0.16), 5) - 4.0 * h) * 2.6, -0.5, 1.0);
  float steep = 1.0 - n.y;
  float patch_ = soft(p * 3.1); float fine = soft(p * 14.0);
  // Woods in the folds and on the lower slopes, thin turf over them, bare limestone where it is steep or high.
  vec3 wood = vec3(0.050, 0.066, 0.033) * (0.65 + 0.7 * fine);
  vec3 turf = mix(vec3(0.135, 0.138, 0.066), vec3(0.235, 0.190, 0.105), patch_) * (0.80 + 0.40 * fine);
  vec3 rock = mix(vec3(0.255, 0.240, 0.205), vec3(0.375, 0.355, 0.310), fine);
  float high = h + 0.35 * (patch_ - 0.5);
  vec3 c = mix(wood, turf, smoothstep(0.42, 0.62, patch_ + 0.32 * smoothstep(0.35, 1.0, high) - 0.45 * hollow - 0.10));
  float run = soft(vec2(dot(p, normalize(vec2(n.z, -n.x) + 1e-4)) * 26.0, h * 5.0));                                     // screes, down the way the slope goes
  c = mix(c, rock, clamp(0.80 * smoothstep(0.38, 0.62, steep + 0.42 * (fine - 0.5)) * smoothstep(0.55, 1.25, high) + 0.90 * smoothstep(1.45, 2.05, high + 0.25 * (fine - 0.5) + 0.7 * (run - 0.5)), 0.0, 1.0));
  c *= 1.0 - 0.45 * clamp(hollow, 0.0, 1.0);
  float d = r;
${day ? `  float shade = mix(0.66, 1.0, smoothstep(0.34, 0.60, soft(p * 0.30 + 8.0)));                 // clouds over some of them
  c *= vec3(2.70, 2.48, 2.06) * lit * shade + vec3(0.36, 0.45, 0.60) * (0.55 + 0.45 * n.y);
  float facing = 0.5 + 0.5 * dot(normalize(vec2(p)), normalize(sun.xz));
  vec3 air = mix(vec3(0.375, 0.485, 0.640), vec3(0.56, 0.63, 0.70), 0.75 * facing * facing);                              // what the air adds, and what it takes: blue first, so the far ones pale and the near keep their own colours
  vec3 past = exp(-(d + 1.0) * vec3(0.038, 0.048, 0.066) * mix(1.30, 0.84, smoothstep(0.05, 1.5, h)));
  c = c * past + air * (1.0 - past);
  c = mix(c, vec3(0.60, 0.68, 0.75), 0.50 * exp(-max(h, 0.0) * 6.0) * smoothstep(2.6, 9.0, d));                              // haze lies in the valleys` : `  c = mix(c, vec3(dot(c, vec3(0.33))), 0.92) * (vec3(0.060, 0.115, 0.290) * lit * 1.5 + vec3(0.018, 0.030, 0.115) * (0.5 + 0.5 * n.y));
  float thick = 1.0 - exp(-(d + 2.0) * mix(0.105, 0.062, smoothstep(0.05, 1.5, h)));
  c = mix(c, vec3(0.0115, 0.0150, 0.0600), clamp(thick, 0.0, 0.90));
  // The aurora's light along the crests, where it hangs: the north and the south-east (aurora.js).
  vec2 way = p / r; float hung = smoothstep(0.25, -0.65, way.y) + 0.4 * smoothstep(0.55, 0.95, dot(way, vec2(0.66, 0.75)));
  float w = 0.16 * r / 5.0; float h5 = land(p, 4);                      // on the slopes that are turned up to it, by their broad shape: soft, and never a line
  vec3 broad = normalize(vec3(h5 - land(p + vec2(w, 0.0), 4), w, h5 - land(p + vec2(0.0, w), 4)));
  float rim = smoothstep(0.55, -0.15, -dot(broad, normalize(vec3(p.x, h, p.y)))) * smoothstep(0.25, -0.30, hollow) * smoothstep(0.20, 1.10, h) * (0.35 + 0.65 * n.y);
  // Mist: it fills the valleys, and lies in a bank half way up the far range, so one ridge parts from the next.
  float bank = soft(p * 0.42 + 5.0);
  vec3 mist = mix(vec3(0.048, 0.072, 0.180), vec3(0.046, 0.108, 0.182), 0.7 * min(hung, 1.0));
  float lies = mix(0.10, 0.42, smoothstep(6.5, 11.0, d)) + 0.45 * (bank - 0.5);
  c = mix(c, mist, 0.90 * smoothstep(0.34, -0.10, h - lies) * smoothstep(2.4, 4.6, d));
  float veil = soft(vec2(atan(p.x, p.y) * 9.0, h * 3.0) + 21.0);           // drawn out along the range, its edges frayed
  c = mix(c, mist * 1.05, 0.40 * exp(-pow((h - 0.85 - 0.9 * (bank - 0.5) - 0.7 * (veil - 0.5) - 0.30 * (fine - 0.5)) / 0.24, 2.0)) * smoothstep(9.0, 13.0, d) * smoothstep(0.36, 0.72, veil));
  c += vec3(0.007, 0.066, 0.060) * hung * rim * (0.35 + 0.65 * patch_ + 0.5 * fine);
  // Three towns, far off, each close about its own hill: walls and roofs just to be made out, a window here and there, thickest at the middle.
  vec2 t1 = (p - vec2(-1.55, -5.3)) / vec2(0.26, 0.20); vec2 t2 = (p - vec2(-5.4, 1.1)) / vec2(0.17, 0.22); vec2 t3 = (p - vec2(-1.4, 5.6)) / vec2(0.22, 0.17);
  float town = exp(-dot(t1, t1)) + 0.8 * exp(-dot(t2, t2)) + 0.8 * exp(-dot(t3, t3)); town *= smoothstep(0.30, 0.62, soft(p * 6.5 + 2.0)) * 1.15;
  vec2 cell = floor(gl_FragCoord.xy / vec2(4.0, 5.0)); vec3 luck = fract(sin(vec3(dot(cell, vec2(12.99, 78.23)), dot(cell, vec2(39.35, 11.13)), dot(cell, vec2(73.16, 52.24)))) * 43758.55);
  vec2 from = (gl_FragCoord.xy - (cell + 0.3 + 0.4 * luck.xy) * vec2(4.0, 5.0)) * vec2(1.5, 1.0); float spot = dot(from, from);      // a pixel here is half as wide again as it is high
  c = mix(c, vec3(0.040, 0.036, 0.074) * (0.45 + 1.1 * luck.y), 0.75 * smoothstep(0.22, 0.50, town * (0.7 + 0.6 * luck.x)));
  c += vec3(0.030, 0.014, 0.005) * smoothstep(0.05, 0.9, town);
  c += vec3(1.0, 0.55, 0.20) * step(luck.z + 0.002, 0.26 * smoothstep(0.08, 0.95, town) + 0.004 * smoothstep(7.5, 6.5, d) * smoothstep(0.5, 0.3, h)) * (0.12 + 0.88 * luck.x * luck.x) * (0.85 * exp(-spot / 1.1) + 0.10 * exp(-spot / 9.0));`}
  gl_FragColor = vec4(c, 1.0);
}`,
    toneMapped: false, fog: false, side: THREE.DoubleSide,
  }));
  await paint(ctx, target, mesh, size.strips, pace, (i) => strip.value.set(i / size.strips, 1 / size.strips));

  // Round the hills and inside the stars, which stand 570 m from the eye (sky.js).
  // After hours something keeps a fire beyond one pass, ten degrees east of north: an ember's light in the sky behind it, the crest dark before it, that comes and goes as slowly as a breath.
  const wall = new THREE.CylinderGeometry(308, 308, 190, 64, 1, true);
  wall.translate(0, 65, 50);
  const far = new THREE.Mesh(wall, new THREE.ShaderMaterial({
    uniforms: { far: { value: target.texture }, ...(day ? {} : { time: skyClock }) },
    vertexShader: 'varying vec3 vWay; void main() { vWay = position - cameraPosition; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D far; varying vec3 vWay;${day ? '' : ' uniform float time;'}
void main() {
  float up = atan(vWay.y, length(vWay.xz));
  if (up > ${glsl(size.high)}) discard;
  vec4 c = textureLod(far, vec2(atan(vWay.x, vWay.z) / ${glsl(TAU)} + 0.5, clamp((up - ${glsl(size.low)}) / ${glsl(size.high - size.low)}, 0.03, 0.999)), 0.0);
${day ? '  if (c.a < 0.03) discard;\n  gl_FragColor = vec4(c.rgb / c.a, c.a);' : `  vec2 off = vec2(atan(vWay.x, -vWay.z) - 0.180, up - 0.100) / vec2(0.115, 0.036);
  float glow = exp(-dot(off, off)) * (0.78 + 0.22 * sin(time * 0.33));
  if (c.a < 0.03 && glow < 0.01) discard;
  gl_FragColor = vec4(mix(vec3(0.95, 0.42, 0.15), c.rgb / max(c.a, 0.03) + vec3(0.95, 0.40, 0.13) * 0.012 * glow, step(0.03, c.a)), mix(0.72 * glow, 1.0, c.a));`}
  #include <colorspace_fragment>
  gl_FragColor.rgb += (fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(0.0671, 0.00584)))) - 0.5) / 200.0;
}`,
    blending: 5, blendSrc: 204, blendDst: 205, blendSrcAlpha: 200, blendDstAlpha: 201,      // three's CustomBlending, SrcAlphaFactor and OneMinusSrcAlphaFactor, which rig.js does not hand on
    side: THREE.BackSide, toneMapped: false, fog: false,
  }));
  far.name = 'village-ranges';
  far.renderOrder = -10.6;                                             // after the town, so only what is left pays for it, and before the stars
  far.frustumCulled = false;
  return { mesh: far, dispose: () => target.dispose() };
}

export async function clouds(ctx, table, sun, pace) {
  const { THREE, renderer } = ctx;
  const size = { ...CLOUDS, width: Math.min(CLOUDS.width, renderer.capabilities.maxTextureSize) };
  const target = panorama(ctx, size, false);
  const strip = { value: new THREE.Vector2() };
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({
    uniforms: { vlTable: { value: table.texture }, vlCorners: { value: table.corners }, strip, sun: { value: sun.clone().normalize() } },
    vertexShader: 'uniform vec2 strip; varying vec2 vAt; void main() { vAt = vec2(strip.x + (position.x + 0.5) * strip.y, position.y + 0.5); gl_Position = vec4(vAt * 2.0 - 1.0, 0.0, 1.0); }',
    // Fair-weather cumulus, kilometres: flat feet at one height, heaped heads as high as the air under them rose, cut into lumps by folded
    // noise. Marched from the piazza, and from each spot a little way toward the sun.
    fragmentShader: `uniform vec3 sun; varying vec2 vAt;${TABLED}
const float FEET = 1.45; const float TALL = 1.25;
float rose(vec2 p) {                                                   // how hard the air rises: over nought there is cloud
  vec2 w = p + 0.35 * (vec2(vlN2(p * 0.9), vlN2(p * 0.9 + 31.0)) - 0.5);
  float a = vlN2(w * 0.43 + 3.7); float b = vlN2(w * 1.05 + 11.0); float c = vlN2(w * 2.6 + 5.0);
  return (0.50 * a + 0.36 * b + 0.14 * c - 0.592) * 3.9 - 1.15 * exp(-dot(p, p) / 10.0) - 0.9 * exp(-dot(p - vec2(2.9, -4.1), p - vec2(2.9, -4.1)) / 1.6);      // open sky overhead: a cloud straight above is a flat foot and nothing else
}
float lumps(vec3 p, int n) { float s = 0.0; float a = 0.5; for (int i = 0; i < n; i++) { s += a * abs(2.0 * vlNoise(p) - 1.0); p = p.zxy * 2.17 + 7.3; a *= 0.5; } return s; }
float thick(vec3 p, float up, int n) {
  float h = (p.y - FEET - 0.11 * vlN2(p.xz * 1.6 + 9.0) - 0.05 * vlN2(p.xz * 4.7)) / TALL;      // their feet at one height, and no two quite
  if (h < 0.0 || h > 1.0) return 0.0;
  float body = up - 1.15 * pow(h, 1.35);
  if (body < -0.05) return 0.0;
  body = body * 1.5 - (0.20 + 0.42 * smoothstep(0.0, 0.25, h)) * (0.78 - 1.25 * lumps(p * vec3(2.6, 3.0, 2.6), n)) ;
  return clamp(body * 4.6, 0.0, 1.0) * smoothstep(0.0, 0.13, h + 0.05 * (vlNoise(p * vec3(7.0, 3.0, 7.0)) - 0.5));
}
void main() {
  float a = vAt.x * ${glsl(TAU)} - ${glsl(Math.PI)}; float e = vAt.y * ${glsl(Math.PI / 2)};
  vec3 d = vec3(sin(a) * cos(e), sin(e), cos(a) * cos(e));
  float s0 = FEET / max(d.y, 0.022); float s1 = min((FEET + TALL) / max(d.y, 0.022), s0 + 16.0);
  if (s0 > 62.0) { gl_FragColor = vec4(0.0); return; }
  float jit = vlH(gl_FragCoord.xy);
  float step_ = max(0.030, (s1 - s0) / 110.0);
  float left = 1.0; vec3 sum = vec3(0.0); float way = 0.0; float seen = 0.0;
  float s = s0 + step_ * jit;
  float toward = dot(d, sun);
  float gleam = 0.62 + 0.55 * pow(max(toward, 0.0), 8.0);
  for (int i = 0; i < 130; i++) {
    if (s > s1 || left < 0.02) break;
    vec3 p = d * s;
    float up = rose(p.xz);
    if (up < -0.02) { s += step_ * 1.5; continue; }
    float k = thick(p, up, 4);
    if (k > 0.004) {
      float over = 0.0; float t = 0.05;
      for (int j = 0; j < 5; j++) { vec3 q = p + sun * t; over += thick(q, rose(q.xz), 2) * t * 0.75; t *= 1.75; }
      float h = clamp((p.y - FEET) / TALL, 0.0, 1.0);
      float direct = 0.80 * exp(-over * 9.0) + 0.24 * exp(-over * 1.8);
      vec3 foot = mix(vec3(0.60, 0.635, 0.68), vec3(0.235, 0.275, 0.355), smoothstep(-0.02, 0.75, up));                  // underneath: dark where the most of it is overhead, thin and light round the rim
      foot += vec3(0.060, 0.048, 0.022) * exp(-h * 9.0);                                                                  // and a little of the dry ground's own light
      vec3 c = vec3(1.02, 0.975, 0.90) * direct * gleam * 1.10 + mix(foot, vec3(0.44, 0.52, 0.63), smoothstep(0.04, 0.55, h)) * (0.62 + 0.38 * (1.0 - k));
      float a_ = 1.0 - exp(-k * step_ * 26.0);
      sum += left * a_ * c; way += left * a_ * s; seen += left * a_; left *= 1.0 - a_;
    }
    s += step_;
  }
  float cover = 1.0 - left;
  if (seen > 0.0) { sum /= seen; way /= seen; }
  float haze = 1.0 - exp(-way / 21.0);
  sum = mix(sum, vec3(0.66, 0.735, 0.80), haze);
  cover *= 1.0 - smoothstep(30.0, 60.0, way);
  sum *= cover;
  // Over them, much higher, ice drawn out by the wind: thin, and only here and there.
  vec2 w = d.xz * min(9.0 / max(d.y, 0.05), 60.0); w += 1.6 * (vec2(vlN2(w * 0.12), vlN2(w * 0.12 + 40.0)) - 0.5);
  vec2 along = vec2(dot(w, vec2(0.86, 0.51)), dot(w, vec2(-0.51, 0.86)));
  float drawn = 0.40 * vlN2(along * vec2(0.13, 0.50)) + 0.26 * vlN2(along * vec2(0.34, 1.3) + 7.0) + 0.20 * vlN2(along * vec2(0.9, 3.4) + 19.0) + 0.14 * vlN2(along * vec2(2.3, 8.0) + 3.0);
  float ice = max(0.0, 0.46 * smoothstep(0.42, 0.95, drawn) * smoothstep(0.52, 0.76, vlN2(w * 0.055 + 21.0)) * smoothstep(0.12, 0.36, d.y) - 0.03);
  sum += (1.0 - cover) * ice * vec3(0.93, 0.95, 0.97); cover += (1.0 - cover) * ice;
  gl_FragColor = vec4(sum, cover);
}`.replace('void main()', 'float vlH(vec2 p) { return fract(52.9829 * fract(dot(p, vec2(0.06711, 0.00584)))); }\nvoid main()'),
    depthTest: false, depthWrite: false, toneMapped: false, fog: false,
  }));
  await paint(ctx, target, quad, size.strips, pace, (i) => strip.value.set(i / size.strips, 1 / size.strips));

  const dome = new THREE.Mesh(new THREE.SphereGeometry(700, 48, 16, 0, TAU, 0, Math.PI * 0.53), new THREE.ShaderMaterial({
    uniforms: { sun: { value: sun.clone().normalize() }, vlTable: { value: table.texture }, vlCorners: { value: table.corners }, far: { value: target.texture } },
    vertexShader: 'varying vec3 vAt; void main() { vAt = position; gl_Position = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.0); }',
    fragmentShader: `uniform vec3 sun; uniform sampler2D far; varying vec3 vAt;${TABLED}
void main() {
  vec3 d = normalize(vAt);
  float up = max(d.y, 0.0);
  vec2 at = vec2(atan(d.x, d.z) / ${glsl(TAU)} + 0.5, asin(up) / ${glsl(Math.PI / 2)});
  vec4 c = textureLod(far, clamp(at, vec2(-1.0, 0.0005), vec2(2.0, 0.9995)), 0.0);
  float a = c.a;
  if (a > 0.02) {                                                      // finer than the panorama is: its edges curled and frayed by noise of the frame's own
    vec3 q = d * 46.0; float e = vlNoise(q) - 0.5; float g = vlNoise(q * 2.7 + 3.0) - 0.5; float h = vlNoise(q * 6.1 + 7.0) - 0.5;
    c = textureLod(far, clamp(at + vec2(e + 0.5 * g, g - 0.5 * e) * vec2(0.0019, 0.0048), vec2(-1.0, 0.0005), vec2(2.0, 0.9995)), 0.0);
    a = c.a;
    float edge = 4.0 * a * (1.0 - a);
    a = clamp(a + edge * (0.30 * g + 0.12 * h) * (1.0 - 0.7 * smoothstep(0.25, 0.65, d.y)), 0.0, 1.0);
    c.rgb *= (1.0 + 0.07 * g + 0.03 * h) * a / max(c.a, 0.004);
  }
  vec3 cloud = c.rgb / max(a, 0.004);
  float toward = max(dot(normalize(d.xz + 1e-4), normalize(sun.xz)), 0.0);
  vec3 air = mix(vec3(0.50, 0.63, 0.77), vec3(0.062, 0.182, 0.440), pow(clamp(up * 1.25, 0.0, 1.0), 0.56));      // the room's sky goes grey toward the ground
  air = mix(air, vec3(0.74, 0.765, 0.765), (0.66 + 0.22 * pow(toward, 3.0)) * exp(-up * 5.5));                    // the dust and damp of the whole plain lie along the horizon
  float veil = mix(0.96, 0.80, smoothstep(0.0, 0.6, up));
  float both = 1.0 - (1.0 - a) * (1.0 - veil);
  gl_FragColor = vec4((cloud * a + air * veil * (1.0 - a)) / both, both);
  #include <colorspace_fragment>
  gl_FragColor.rgb += (fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(0.0671, 0.00584)))) - 0.5) / 160.0;      // so its blue does not go down in steps
}`,
    blending: 5, blendSrc: 204, blendDst: 205,
    side: THREE.BackSide, depthWrite: false, toneMapped: false, fog: false,
  }));
  dome.name = 'village-clouds';                                        // past the hills and inside what a camera sees, so a near far-plane cuts it off (render-door-stills.mjs)
  dome.renderOrder = -10.65;                                           // behind the mountains
  dome.frustumCulled = false;
  return { mesh: dome, dispose: () => target.dispose() };
}
