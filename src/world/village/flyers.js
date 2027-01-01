// What flies and what roosts. After hours: bats over the porch, the street and the dovecote, fireflies in the garden, three young drakes asleep on the
// aqueduct (dragon.js makes and moves those). By day: swallows over the square and down the street. In both: the dovecote's doves, coming and going, and the
// hens, about the coop's door by day and gone in to sleep at dusk.
//
// index.js makes this once a register, hands it each group 'roost-<what>' of the districts' files as they come (take(); world-models/town/roost.py sculpts
// them), and calls update() with the rest of the town. All of it goes by a clock of its own that counts the time between frames, a tenth of a second at the
// most: a page that slept, or a tab that was hidden, goes on from where it was. Under reduced motion nothing here moves: whoever was in the air is put away,
// and the birds stand or sit where they are.
//
// Bats and swallows are one draw each, and where one is comes of the clock alone, in the vertex shader: sums of waves that do not come round together, with
// darts on top of them. A dove or a hen has a mind (below), so those are worked out here, a few numbers a bird, and the shader turns its neck, legs and wings.
import { GROUND } from './plan.js';
import { height } from './ground.js';

const TAU = Math.PI * 2;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const ramp = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const dice = (s) => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };

// ---- where they fly: [the middle, half of it each way, how many, how quick] ----
//
// Every box is clear of walls, of the great dragon (over 16 m, north of z 32) and of a visitor's head: nothing comes under 3.3 m over the ground.
const BATS = [
  [[0, 7.4, 40.5], [10.5, 3.4, 4.6], 4, 0.86],                        // before the porch, round its lamps
  [[0, 8.0, 103], [2.0, 3.4, 12], 4, 0.62],                           // the street's upper half, between the houses
  [[0, 8.0, 124], [2.0, 3.2, 10], 3, 0.70],
  [[-1.6, 7.6, 142.6], [3.0, 3.2, 3.8], 3, 1.05],                     // round the dovecote's face
  [[64, 6.8, 53], [4.0, 3.0, 11], 3, 0.80],                           // past the aqueduct, seen through its arches
];
const SWALLOWS = [
  [[0, 11.0, 57], [13, 3.6, 17], 5, 0.62],                            // the square, over the trees
  [[0, 9.6, 108], [2.0, 3.4, 24], 4, 0.55],                           // down the street and back
];

const AIR_V = `
attribute vec2 limb; attribute vec4 mid; attribute vec4 span; attribute vec4 seed;
uniform float fyTime; uniform vec3 fyEye; uniform vec4 fyBeat;
varying vec3 vN; varying vec3 vAt; varying vec3 vRest;
float fyN(float x, float k) { float i = floor(x); float f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(fract(sin(i * 12.9898 + k * 78.233) * 43758.5453), fract(sin((i + 1.0) * 12.9898 + k * 78.233) * 43758.5453), f) * 2.0 - 1.0; }
vec3 fyWay(float t) {
  float a = t * mid.w + seed.w * 40.0;
  vec3 w = vec3(0.58 * sin(a + seed.x) + 0.42 * sin(a * 2.39 + seed.y * 2.0), 0.55 * sin(a * 0.83 + seed.z) + 0.45 * sin(a * 1.93 + seed.x * 5.0), 0.64 * sin(a * 0.618 + seed.y) + 0.36 * sin(a * 1.71 + seed.z * 3.0));
  vec3 dart = vec3(fyN(t * fyBeat.z, seed.x), 0.7 * fyN(t * fyBeat.z * 1.13, seed.y + 3.0), fyN(t * fyBeat.z * 0.91, seed.z + 7.0));      // the sudden turns
  vec3 p = mid.xyz + span.xyz * w + fyBeat.w * dart;
  vec3 off = p - fyEye; float d = length(off);
  return p + off / max(d, 0.01) * 2.4 * exp(-d / 1.1);                  // round whoever stands there, not through them
}
void main() {
  float h = 0.07;
  vec3 a = fyWay(fyTime - h); vec3 at = fyWay(fyTime); vec3 b = fyWay(fyTime + h);
  vec3 fwd = normalize(b - a + vec3(0.0, 0.0, 1e-4)); vec3 pull = (a + b - 2.0 * at) / (h * h);
  vec3 up = normalize(vec3(0.0, 11.0, 0.0) + clamp(length(pull), 0.0, 16.0) * normalize(pull + vec3(0.0, 1e-3, 0.0)));      // it leans into its turns
  vec3 side = normalize(cross(up, fwd)); up = cross(fwd, side);
  float beat = fyTime * fyBeat.x * (0.9 + 0.2 * seed.w) + seed.x * 3.0;
  float work = mix(1.0, smoothstep(-0.25, 0.25, fyN(fyTime * 0.7, seed.w * 9.0) + 0.12 * fwd.y), fyBeat.y);      // a swallow beats a while and glides a while; a bat never glides
  float s1 = sin(beat * 6.2832); float s2 = sin(beat * 6.2832 - 0.9);
  vec3 p = position; float sgn = sign(p.x); float x = abs(p.x);
  float arm = (0.16 + 0.80 * s1) * work + 0.10 * (1.0 - work); float hand = 0.62 * s2 * work - 0.10;
  float shut = max(-cos(beat * 6.2832 - 0.4), 0.0) * work * 0.42;        // drawn in as they come up
  float wrist = limb.y;
  vec3 n = normal;
  if (limb.x > 0.5) {
    float x1 = min(x, wrist); float x2 = max(x - wrist, 0.0) * (1.0 - shut); float a2 = arm + hand;
    p.x = sgn * (x1 * cos(arm) + x2 * cos(a2)); p.y += x1 * sin(arm) + x2 * sin(a2); p.z -= x2 * shut * 0.8;
    float turn = x > wrist ? a2 : arm; n = vec3(-sgn * sin(turn), cos(turn), 0.0);
  }
  p *= span.w;
  vAt = at + side * p.x + up * p.y + fwd * p.z; vN = side * n.x + up * n.y + fwd * n.z; vRest = vec3(position.xy, position.z) + vec3(0.0, 0.0, 0.0);
  gl_Position = projectionMatrix * viewMatrix * vec4(vAt, 1.0);
}`;
const BAT_F = `
varying vec3 vN; varying vec3 vAt; varying vec3 vRest; uniform vec3 fySkyC; uniform vec3 fyLampC;
void main() {
  vec3 n = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0);
  float body = 1.0 - smoothstep(0.03, 0.05, abs(vRest.x));
  vec3 col = mix(vec3(0.0050, 0.0030, 0.0085), vec3(0.016, 0.009, 0.014), body);      // black against the aurora
  col += fyLampC * max(-n.y, 0.0) * (0.35 + 0.65 * body) * smoothstep(9.0, 3.4, vAt.y) + fySkyC * max(n.y, 0.0);
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const SWALLOW_F = `
varying vec3 vN; varying vec3 vAt; varying vec3 vRest; uniform vec3 fySkyC; uniform vec3 fyKeyC; uniform vec3 fyEarthC; uniform vec3 fyKey;
void main() {
  vec3 n = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0); float body = 1.0 - smoothstep(0.020, 0.026, abs(vRest.x));
  float under = smoothstep(0.004, -0.004, vRest.y) * body; float throat = smoothstep(0.052, 0.062, vRest.z) * under;
  vec3 paint = mix(vec3(0.012, 0.016, 0.040), vec3(0.66, 0.60, 0.50), under); paint = mix(paint, vec3(0.26, 0.055, 0.025), throat);
  vec3 col = paint * (fyKeyC * max(dot(n, fyKey), 0.0) + mix(fyEarthC, fySkyC, 0.5 + 0.5 * n.y));
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

// A bat, 0.76 m across as it is laid out below: skin from the shoulder to the tail on an arm and three long fingers, its edge hollow between them; ears. A swallow, a third less:
// scythes for wings, two streamers for a tail. limb: whether it is a wing's, and how far out the wrist is.
function shapeOf({ THREE }, kind) {
  const [P, L, I] = [[], [], []];
  const wrist = kind === 'bat' ? 0.115 : 0.060;
  const corner = (p, wing) => { P.push(...p); L.push(wing, wrist); return P.length / 3 - 1; };
  const rings = kind === 'bat' ? [[-0.075, 0.004, 0], [-0.045, 0.022, 0], [0.005, 0.030, 0.002], [0.050, 0.022, 0.008], [0.068, 0.021, 0.012], [0.098, 0.005, 0.006]] : [[-0.080, 0.004, 0], [-0.040, 0.015, 0], [0.010, 0.021, 0], [0.050, 0.018, 0.003], [0.070, 0.014, 0.005], [0.092, 0.002, 0.003]];
  const round = rings.map(([z, r, y]) => Array.from({ length: 6 }, (_, k) => corner([r * Math.sin((k / 6) * TAU), y + r * Math.cos((k / 6) * TAU), z], 0)));
  round.slice(1).forEach((ring, i) => ring.forEach((_, k) => { const j = (k + 1) % 6; I.push(round[i][k], ring[k], ring[j], round[i][k], ring[j], round[i][j]); }));
  for (const s of [-1, 1]) {
    const flat = (pts, wing, fan) => { const at = pts.map(([x, z]) => corner([s * x, 0.004, z], wing)); for (const t of fan) I.push(...t.map((k) => at[k])); };
    if (kind === 'bat') {
      flat([[0.018, 0.045], [0.115, 0.062], [0.262, -0.012], [0.205, -0.030], [0.192, -0.092], [0.140, -0.062], [0.112, -0.108], [0.072, -0.070], [0.030, -0.092], [0.012, -0.04], [0.205, 0.036], [0.066, 0.020]], 1,
        [[1, 10, 3], [10, 2, 3], [1, 3, 4], [1, 4, 5], [1, 5, 6], [1, 6, 7], [11, 1, 7], [0, 1, 11], [0, 11, 9], [11, 7, 9], [7, 8, 9]]);
      const ear = [[0.006, 0.030, 0.070], [0.022, 0.026, 0.068], [0.020, 0.060, 0.074]].map(([x, y, z]) => corner([s * x, y, z], 0));
      I.push(...ear);
    } else {
      flat([[0.010, 0.040], [0.060, 0.052], [0.120, 0.020], [0.192, -0.062], [0.118, -0.022], [0.060, -0.010], [0.010, -0.022]], 1, [[0, 1, 5], [0, 5, 6], [1, 2, 4], [1, 4, 5], [2, 3, 4]]);
      flat([[0.0, -0.060], [0.012, -0.070], [0.044, -0.170], [0.018, -0.102], [0, -0.092]], 0, [[0, 1, 3], [1, 2, 3], [0, 3, 4]]);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('limb', new THREE.Float32BufferAttribute(L, 2));
  g.setIndex(I);
  g.computeVertexNormals();
  return g;
}

// ---- a bird with a mind ----
//
// The model comes in parts a metre apart (roost.py): 0 the body, 1 the neck and head, 2 what a dove shuts and a cock shows, 3 its left leg; the right one is
// its mirror image, and a dove's open wings, 4, are made here. place: x, y, z, size. pose: yaw, pitch, roll, how far it has sat down. look: the head's yaw, its
// nod, its thrust, the size of part 2. limb: the left leg's swing, the right one's, the wing's beat, the hand's. sort: whether its wings are open, its coat.
const BIRD_V = `
attribute vec2 part; attribute vec4 place; attribute vec4 pose; attribute vec4 look; attribute vec4 limb; attribute vec2 sort;
uniform vec4 fyNeck; uniform vec4 fyHip; uniform vec4 fyMore; uniform vec3 fyWing; uniform vec3 fyCoat[COATS * 7];
varying vec3 vN; varying vec3 vAt; varying vec3 vRest; varying vec3 vPaint; varying vec2 vPart;
mat3 fyX(float a) { float s = sin(a); float c = cos(a); return mat3(1.0, 0.0, 0.0, 0.0, c, s, 0.0, -s, c); }
mat3 fyY(float a) { float s = sin(a); float c = cos(a); return mat3(c, 0.0, -s, 0.0, 1.0, 0.0, s, 0.0, c); }
mat3 fyZ(float a) { float s = sin(a); float c = cos(a); return mat3(c, s, 0.0, -s, c, 0.0, 0.0, 0.0, 1.0); }
void main() {
  float k = part.x; vec3 p = position; vec3 n = normal; float sit = pose.w;
  vRest = p; vPart = part; vPaint = fyCoat[int(sort.y + 0.5) * 7 + int(part.y + 0.5)];
  if (k > 0.5 && k < 1.5) {                                             // the neck bends along its length; the head goes with its end
    vec3 base = vec3(0.0, fyNeck.xy); vec3 q = p - base; float s = clamp(q.y / fyNeck.z, 0.0, 1.0);
    q -= vec3(0.0, 0.62, 0.30) * (sit * s * fyNeck.z);                   // asleep it is drawn down into the shoulders
    mat3 r = fyX(look.y * s) * fyY(look.x * s * s); p = base + r * q; p.z += look.z * s; n = r * n;
  } else if (k > 1.5 && k < 2.5) {
    vec3 base = vec3(0.0, fyMore.xy); p = base + (p - base) * look.w;
  } else if (k > 2.5 && k < 3.5) {
    float swing = p.x > 0.0 ? limb.x : limb.y; vec3 hip = vec3(0.0, fyHip.xy);
    mat3 r = fyX(swing); p = hip + r * ((p - hip) * vec3(1.0, 1.0 - 0.96 * sit, 1.0 - 0.6 * sit)); n = r * n;
  } else if (k > 3.5) {
    float s = sign(p.x); float x = abs(p.x); float x1 = min(x, fyWing.z); float x2 = max(x - fyWing.z, 0.0) * (1.0 - 0.35 * max(limb.w, 0.0)); float a2 = limb.z + limb.w;
    vec3 root = vec3(s * 0.034, fyWing.xy);
    p = (root + vec3(s * (x1 * cos(limb.z) + x2 * cos(a2)), x1 * sin(limb.z) + x2 * sin(a2) + p.y, p.z)) * sort.x + root * (1.0 - sort.x);
    float turn = x > fyWing.z ? a2 : limb.z; n = vec3(-s * sin(turn), cos(turn), 0.0);
  }
  if (k < 2.5 || k > 3.5) { vec3 hip = vec3(0.0, fyHip.xy); mat3 r = fyZ(pose.z) * fyX(pose.y); p = hip + r * (p - hip); n = r * n; p.y -= sit * fyHip.z; }
  mat3 way = fyY(pose.x);
  vAt = place.xyz + way * p * place.w; vN = way * n;
  gl_Position = projectionMatrix * viewMatrix * vec4(vAt, 1.0);
}`;
const BIRD_F = `
varying vec3 vN; varying vec3 vAt; varying vec3 vRest; varying vec3 vPaint; varying vec2 vPart;
uniform vec3 fySkyC; uniform vec3 fyKeyC; uniform vec3 fyEarthC; uniform vec3 fyKey; uniform vec4 fyLamp; uniform vec3 fyLampC; uniform vec4 fyMore;
float fyH(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
// Feathers lapped like tiles, their tips toward the tail: darker in the gap under a tip, paler along it.
float fyLaps(vec2 p) {
  float px = max(fwidth(p.x), fwidth(p.y)); float r = floor(p.y); float y = fract(p.y); float x = fract(p.x + 0.5 * mod(r, 2.0)) - 0.5;
  float tip = 0.75 * (1.0 - 4.0 * x * x); float id = fyH(vec2(floor(p.x + 0.5 * mod(r, 2.0)), r));
  float d = y - tip; float v = (d > 0.0 ? -0.24 * exp(-d * 4.5) : 0.12 * exp(d * 7.0)) + 0.16 * (id - 0.5);
  return 1.0 + v * (1.0 - smoothstep(0.25, 0.7, px));
}
void main() {
  vec3 n = normalize(vN); vec3 to = normalize(cameraPosition - vAt); if (vPart.x > 3.5 && dot(n, to) < 0.0) n = -n;
  vec3 paint = vPaint; float slot = floor(vPart.y + 0.5); float hen = fyMore.z; float gloss = 0.05;
  if (slot < 3.5) {
    float fine = mix(74.0, 46.0, hen);
    vec2 on = vPart.x < 0.5 || vPart.x > 1.5 ? vec2((vRest.y + abs(vRest.x) * 0.6) * fine, -vRest.z * fine * 0.62) : vec2(atan(vRest.x, vRest.z - 0.09) * 3.4, -vRest.y * fine * 0.55);
    paint *= fyLaps(on);
    if (hen < 0.5 && slot > 1.5) {                                      // a dove's wing: two bars, dark ends
      float bar = vPart.x > 3.5 ? max(smoothstep(-0.030, -0.036, vRest.z) * smoothstep(-0.050, -0.044, vRest.z) * step(abs(vRest.x), 0.17), smoothstep(0.19, 0.27, abs(vRest.x))) : smoothstep(-0.118, -0.150, vRest.z);
      float slant = vRest.z + 0.62 * (vRest.y - 0.110); if (vPart.x < 3.5) for (int i = 0; i < 2; i++) bar = max(bar, smoothstep(0.0075, 0.0045, abs(slant + 0.044 + 0.030 * float(i))));
      paint = mix(paint, paint * vec3(0.22, 0.22, 0.26), bar);
    }
    if (hen < 0.5 && slot > 0.5 && slot < 1.5) paint = mix(paint, paint * mix(vec3(0.7, 1.35, 1.0), vec3(1.4, 0.8, 1.35), 0.5 + 0.5 * dot(n, to)), 0.55 * smoothstep(0.205, 0.180, vRest.y));      // the neck's green and violet
    if (hen > 0.5 && slot > 0.5 && slot < 1.5) paint *= 0.86 + 0.28 * smoothstep(-0.2, 0.6, sin(atan(vRest.x, vRest.z - 0.10) * 22.0)) * smoothstep(0.37, 0.33, vRest.y);      // her hackles
  } else if (slot > 4.5 && slot < 5.5) gloss = 1.4;
  float under = mix(0.62, 1.0, smoothstep(-0.8, 0.5, n.y));
  vec3 lamp = fyLamp.xyz - vAt; float d2 = dot(lamp, lamp); vec3 lampWay = lamp / sqrt(d2);
  vec3 light = fyKeyC * max(dot(n, fyKey) * 0.92 + 0.08, 0.0) + mix(fyEarthC, fySkyC, 0.5 + 0.5 * n.y) * under + fyLampC * (max(dot(n, lampWay) * 0.75 + 0.25, 0.0) * fyLamp.w / (d2 + 0.4));
  vec3 half1 = normalize(fyKey + to); vec3 half2 = normalize(lampWay + to);
  vec3 col = paint * light + gloss * (fyKeyC * pow(max(dot(n, half1), 0.0), 40.0) + fyLampC * fyLamp.w / (d2 + 0.4) * pow(max(dot(n, half2), 0.0), 24.0));
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const SLOTS = { 'stone-fur-white': 0, 'stone-fur-tan': 1, 'stone-fur-grey': 2, 'stone-fur-black': 3, 'stone-beak': 4, 'stone-eye': 5, 'stone-fruit-red': 6 };      // body, neck, wing, tail, horn, eye, comb
// neck: where it leaves the body, y and z, and its length. hip: y, z, and how far down it sits. more: where part 2 has its root.
const KINDS = {
  dove: {
    neck: [0.135, 0.060, 0.080, 0], hip: [0.090, 0.0, 0.052, 0], more: [0.118, 0.0, 0, 0], wing: [0.134, 0.030, 0.115], blob: [0.075, 0.13],
    coats: [['#ddd8cc', '#ddd8cc', '#e4dfd4', '#ddd8cc', '#c4645a', '#120c0c', '#c4645a'], ['#8f96a2', '#4f5a66', '#a9afba', '#7f8794', '#b8584e', '#140c0a', '#b8584e'], ['#ece6da', '#8a6e60', '#c09a7c', '#ece6da', '#c4645a', '#120c0c', '#c4645a'], ['#6a6f7a', '#3c4450', '#8b92a0', '#6a6f7a', '#a85048', '#140c0a', '#a85048']],
  },
  hen: {
    neck: [0.245, 0.095, 0.150, 0], hip: [0.140, 0.0, 0.098, 0], more: [0.262, -0.118, 1, 0], wing: [0, 0, 1], blob: [0.12, 0.17],
    coats: [['#c0854a', '#dca552', '#a56c38', '#4a3020', '#d49a34', '#0c0808', '#b8281e'], ['#d6cebd', '#e2dbca', '#cbc3b1', '#8d8d94', '#d9a23a', '#0c0808', '#c22c20'], ['#6a4630', '#b9803f', '#573822', '#221c1e', '#c08a30', '#0c0808', '#b0261c'], ['#262024', '#d0672a', '#7e3218', '#173f3e', '#d49a34', '#0c0808', '#d02a1c']],
  },
};

// What a flock is drawn with: its birds as one instanced mesh, and the soft dark under each as another. source: a group 'roost-dove' or 'roost-hen'.
function flockOf({ THREE, rig }, kind, source, many, light) {
  const { neck, hip, more, wing, blob, coats } = KINDS[kind];
  const [P, N, K, I] = [[], [], [], []];
  const v = new THREE.Vector3();
  let home = null;
  source.traverse((o) => { if (o.isMesh && !home) home = o; });
  if (!home) return null;
  const AT = kind === 'dove' ? [-1, 60, 120] : [-40, 60, 52];        // roost.py AT
  source.traverse((o) => {
    const slot = o.isMesh ? SLOTS[o.userData.paint ?? o.material.name] : undefined;
    if (slot === undefined) return;
    const { position, normal } = o.geometry.attributes;
    const first = P.length / 3;
    const parts = [];
    for (let i = 0; i < position.count; i += 1) {
      v.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld);
      const part = clamp(Math.round(v.x - AT[0]), 0, 3);
      P.push(v.x - AT[0] - part, v.y - AT[1], v.z - AT[2]);
      v.fromBufferAttribute(normal, i).transformDirection(o.matrixWorld);
      N.push(v.x, v.y, v.z);
      K.push(part, slot);
      parts.push(part);
    }
    const list = Array.from(o.geometry.index.array);
    I.push(...list.map((i) => i + first));
    if (parts.includes(3)) {                                            // the right leg
      const second = P.length / 3;
      for (let i = 0; i < position.count; i += 1) { const j = (first + i) * 3; P.push(-P[j], P[j + 1], P[j + 2]); N.push(-N[j], N[j + 1], N[j + 2]); K.push(parts[i], slot); }
      for (let k = 0; k < list.length; k += 3) if (parts[list[k]] === 3) I.push(second + list[k], second + list[k + 2], second + list[k + 1]);
    }
  });
  if (kind === 'dove') {                                                // its wings, open: from the shoulder, x along the wing, z along the bird
    for (const s of [-1, 1]) {
      const lead = [[0, 0.012], [0.055, 0.034], [0.115, 0.040], [0.175, 0.026], [0.235, 0.000], [0.285, -0.036]];
      const back = [[0, -0.090], [0.055, -0.094], [0.115, -0.088], [0.170, -0.088], [0.222, -0.076], [0.268, -0.062]];
      const first = P.length / 3;
      for (const row of [lead, back]) for (const [x, z] of row) { P.push(s * x, 0.012 * Math.sin(x * 12), z); N.push(0, 1, 0); K.push(4, 2); }
      for (let i = 0; i < 5; i += 1) I.push(first + i, first + i + 1, first + 7 + i, first + i, first + 7 + i, first + 6 + i);
      const tail = P.length / 3;                                        // and its tail, fanned
      for (const [x, z] of [[0, -0.075], [s * 0.072, -0.198], [s * 0.036, -0.212], [0, -0.216]]) { P.push(x, 0.052, z); N.push(0, 1, 0); K.push(4, 0); }
      I.push(tail, tail + 1, tail + 2, tail, tail + 2, tail + 3);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('part', new THREE.Float32BufferAttribute(K, 2));
  g.setIndex(I);
  const each = Object.fromEntries([['place', 4], ['pose', 4], ['look', 4], ['limb', 4], ['sort', 2]].map(([name, n]) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(many * n), n); g.setAttribute(name, a); return [name, a]; }));
  const four = (a) => ({ value: new THREE.Vector4(...a) });
  const m = new THREE.ShaderMaterial({
    uniforms: { ...light, fyNeck: four(neck), fyHip: four(hip), fyMore: four(more), fyWing: { value: new THREE.Vector3(...wing) }, fyCoat: { value: coats.flat().map((css) => rig.color(css)) } },
    defines: { COATS: coats.length }, vertexShader: BIRD_V, fragmentShader: BIRD_F, side: THREE.DoubleSide, fog: false,
  });
  const mesh = new THREE.InstancedMesh(g, m, many);
  mesh.name = 'flock-' + kind;
  mesh.renderOrder = -10.97;
  mesh.frustumCulled = false;
  const sg = new THREE.PlaneGeometry(2, 2);
  const spot = new THREE.InstancedBufferAttribute(new Float32Array(many * 4), 4);
  const wide = new THREE.InstancedBufferAttribute(new Float32Array(many * 3), 3);
  sg.setAttribute('spot', spot);
  sg.setAttribute('wide', wide);
  const under = new THREE.InstancedMesh(sg, new THREE.ShaderMaterial({
    vertexShader: 'attribute vec4 spot; attribute vec3 wide; varying vec3 vAt; void main() { vAt = vec3(position.xy, wide.z); vec2 q = position.xy * wide.xy; float s = sin(spot.w); float c = cos(spot.w); vec4 p = viewMatrix * vec4(spot.x + q.x * c + q.y * s, spot.y + 0.008, spot.z - q.x * s + q.y * c, 1.0); p.xyz *= 0.9985; gl_Position = projectionMatrix * p; }',
    fragmentShader: 'varying vec3 vAt; void main() { float r = length(vAt.xy); gl_FragColor = vec4(vec3(1.0 - vAt.z * pow(max(1.0 - r * r, 0.0), 1.5)), 1.0); }',
    blending: 4, premultipliedAlpha: true, transparent: true, side: THREE.DoubleSide, depthWrite: false, toneMapped: false, fog: false,      // 4: three's MultiplyBlending
  }), many);
  under.name = 'flock-shade-' + kind;
  under.renderOrder = -10.58;
  under.frustumCulled = false;
  return {
    meshes: [mesh, under],
    set(i, b) {
      each.place.setXYZW(i, b.x, b.y, b.z, b.size);
      each.pose.setXYZW(i, b.yaw, b.pitch, b.roll, b.sit);
      each.look.setXYZW(i, b.turn, b.nod, b.thrust, b.open ? 0.001 : b.more);
      each.limb.setXYZW(i, b.left, b.right, b.arm, b.hand);
      each.sort.setXY(i, b.open ? 1 : 0, b.coat);
      spot.setXYZW(i, b.x, b.floor, b.z, b.yaw);
      wide.setXYZ(i, blob[0] * b.size * 1.3, blob[1] * b.size * 1.3, b.size > 0.1 ? 0.62 * (1 - ramp(0, 0.7, b.y - b.floor)) : 0);
    },
    sent() { for (const a of [...Object.values(each), spot, wide]) a.needsUpdate = true; },
  };
}
const bird = (o) => ({ x: 0, y: 0, z: 0, size: 1, yaw: 0, pitch: 0, roll: 0, sit: 0, turn: 0, nod: 0, thrust: 0, more: 1, left: 0, right: 0, arm: 0, hand: 0, open: false, coat: 0, floor: 0, face: 0, until: 0, does: 'stand', ...o });
const soft = (now, to, dt, s) => now + (to - now) * (1 - Math.exp(-dt / s));

// The dovecote's: on the ledges, in and out of the nests, and off over the street and back. The front's ledges and nests are where polish/south/gate.py has
// them; TAKEN, [y, z], is where its birds that never move sit (birds() there).
const FRONT = { ledge: -6.31, nest: -6.62, foot: 4.4 + GROUND, row: 0.95 };
const TAKEN = [[5.35, 143.72], [6.3, 145.46], [6.3, 144.51], [7.25, 143.97], [8.2, 141.49], [4.4, 144.52]];
const PERCHES = Array.from({ length: 25 }, (_, k) => { const [i, j] = [k % 5, Math.floor(k / 5)]; const u = -3.1 + 6.2 * ((i + 0.5) / 5) + 0.25 * (j % 2); return { y: 4.4 + 0.95 * j, z: 143 - u - 0.30, nest: 143 - u }; })
  .filter((p) => p.z > 140.3 && !TAKEN.some(([y, z]) => Math.abs(y - p.y) < 0.1 && (Math.abs(z - p.z) < 0.32 || Math.abs(z - p.nest) < 0.3)))
  .map((p) => ({ ...p, y: p.y + GROUND }));
function doves(ctx, source, day, light) {
  const many = day ? 9 : 5;
  const flock = flockOf(ctx, 'dove', source, many, light);
  if (!flock) return null;
  const r = dice(day ? 4711 : 1213);
  const V3 = ctx.THREE.Vector3;
  const perches = PERCHES.map((p) => ({ ...p, who: null }));            // one bird a perch, whether it is there or on its way
  const all = Array.from({ length: many }, (_, i) => {
    const free = perches.filter((q) => q.who === null);
    const p = free[Math.floor(r() * free.length)];
    p.who = i;
    return bird({ i, perch: p, x: FRONT.ledge, y: p.y, z: p.z, floor: p.y, yaw: Math.PI / 2 + (r() - 0.5) * 2.2, size: 0.98 + 0.14 * r(), coat: [0, 1, 0, 2, 0, 3, 1, 0, 2][i], until: 1 + 5 * r(), does: !day && i > 1 ? 'sleep' : 'stand' });
  });
  let next = 1.2;                                                       // when the next goes up
  const from = new V3();
  function leave(b) {
    const free = perches.filter((p) => p.who === null);
    const to = free[Math.floor(r() * free.length)];
    if (!to) return;
    b.perch.who = null;
    to.who = b.i;
    const side = r() < 0.5 ? -1 : 1;
    const turn = () => [-2.6 + 4.6 * r(), 6.5 + 4.5 * r()];
    const [[x1, y1], [x2, y2], [x3, y3]] = [turn(), turn(), turn()];
    const far = day ? 10 + 12 * r() : 5 + 5 * r();                      // up the street: the gate is the other way
    const pts = [[b.x, b.y, b.z], [-5.0, b.y + 0.15, b.z + side * 0.3], [x1 * 0.6 - 1, y1, 142 - 0.25 * far], [x2, y2, 143 - far], [side * 1.6, y3, 144 - far * 0.55], [x3 * 0.4, y3 * 0.5 + to.y * 0.5, 142.5], [-4.9, to.y + 0.05, to.z * 0.8 + 142.6 * 0.2], [FRONT.ledge, to.y, to.z]];
    const line = new ctx.THREE.CatmullRomCurve3(pts.map((p) => new V3(...p)), false, 'centripetal');
    Object.assign(b, { perch: to, line, long: line.getLength(), gone: 0, pace: 0, does: 'fly', beat: r() * TAU, open: true });
  }
  let came = false;                                                    // whether somebody has come under them
  function one(b, t, dt, calm, eye) {
    b.floor = b.perch.y;
    if (b.does === 'fly') {
      const left = b.long - b.gone;
      const want = Math.min(6.4, 1.1 + 2.6 * b.gone + 0.6, 0.55 + 1.5 * left);
      b.pace = soft(b.pace, want, dt, 0.16);
      b.gone = Math.min(b.long, b.gone + b.pace * dt);
      from.set(b.x, b.y, b.z);
      const p = b.line.getPointAt(b.gone / b.long);
      const go = p.clone().sub(from);
      if (go.lengthSq() > 1e-8) {
        const yaw = Math.atan2(go.x, go.z);
        const d = left < 0.5 ? 0 : wrap(yaw - b.yaw);
        b.yaw += d * (1 - Math.exp(-dt / 0.10));
        b.roll = soft(b.roll, clamp(-d * 2.6, -0.9, 0.9), dt, 0.12);
        b.pitch = soft(b.pitch, left < 1.4 || b.gone < 0.7 ? -0.85 : clamp(-go.y / Math.max(go.length(), 1e-3), -0.5, 0.5) * 0.7, dt, 0.10);
      }
      [b.x, b.y, b.z] = [p.x, p.y, p.z];
      const glide = ramp(4, 6, b.gone) * ramp(3, 5, left) * ramp(0.15, 0.5, Math.sin(b.gone * 0.55 + b.i));      // claps up, then sails and beats by turns
      b.beat += dt * TAU * (left < 1.6 || b.gone < 1.5 ? 7.2 : 5.4);
      b.arm = (1 - glide) * (0.10 + 0.92 * Math.sin(b.beat)) + glide * 0.22;
      b.hand = (1 - glide) * 0.60 * Math.sin(b.beat - 1.0) - 0.06;
      b.left = b.right = left < 0.9 ? 0.2 : 1.35;
      b.nod = soft(b.nod, 0.35 - b.pitch * 0.5, dt, 0.1);
      b.turn = b.thrust = 0;
      if (left < 0.012) { Object.assign(b, { does: 'stand', open: false, pitch: 0, roll: 0, left: 0, right: 0, x: FRONT.ledge, y: b.perch.y, z: b.perch.z, until: t + 1 + 3 * r(), face: b.yaw }); }
      return;
    }
    if (b.does === 'in' || b.does === 'out') {                          // along the ledge to its nest, and into the wall; and the same again backward
      const u = clamp((t - b.since) / 2.1, 0, 1);
      const s = b.does === 'in' ? u : 1 - u;
      const [z, x] = [b.perch.z + (b.perch.nest - b.perch.z) * ramp(0, 0.6, s), FRONT.ledge + (FRONT.nest - FRONT.ledge) * ramp(0.5, 1, s)];
      const yaw = Math.atan2((x - b.x) || 0, (z - b.z) || 0);
      if (Math.hypot(x - b.x, z - b.z) > 1e-4) b.yaw += wrap(yaw - b.yaw) * (1 - Math.exp(-dt / 0.12));
      [b.x, b.z] = [x, z];
      b.left = 0.5 * Math.sin(t * 16);
      b.right = -b.left;
      b.thrust = 0.014 * Math.sin(t * 16);
      b.size = b.full * (s > 0.985 ? 0.001 : 1);
      if (u >= 1) { b.left = b.right = 0; Object.assign(b, b.does === 'in' ? { does: 'home', until: t + 5 + 9 * r() } : { does: 'stand', until: t + 1 + 2 * r(), face: b.yaw }); }
      return;
    }
    if (b.does === 'home') { if (t > b.until && !calm) Object.assign(b, { does: 'out', since: t, yaw: Math.PI / 2 }); return; }
    if (b.does === 'sleep') { b.sit = 1; b.nod = 0.25; b.turn = 0.5 * Math.sin(b.i * 2.1); return; }
    if (t > b.until && !calm) {                                         // it stands: its head goes in jerks, now and then it shifts its feet, preens or bows
      const k = r();
      b.until = t + 0.35 + 1.5 * r();
      b.want = k < 0.7 ? [(r() - 0.5) * 2.4, (r() - 0.35) * 0.5] : k < 0.86 ? [(r() < 0.5 ? -1 : 1) * 2.5, 0.55] : [0, 1.0];
      if (eye && r() < 0.75) {                                          // who is that: one eye on them, and then the other
        const to = wrap(Math.atan2(eye.x - b.x, eye.z - b.z) - b.yaw);
        const far = Math.hypot(eye.x - b.x, eye.z - b.z);
        b.want = [clamp(to + (r() < 0.5 ? -0.75 : 0.75), -2.2, 2.2), clamp(Math.atan2(b.y - eye.y, far), 0, 1.0) * 0.8];
        b.until = t + 0.5 + 0.9 * r();
      } else if (r() < 0.22) b.face = Math.PI / 2 + (r() - 0.5) * 2.6;
      if (r() < 0.07) Object.assign(b, { does: 'in', since: t, full: b.size });
    }
    const [turn, nod] = b.want ?? [0, 0];
    b.turn = soft(b.turn, turn, dt, 0.045);
    b.nod = soft(b.nod, nod, dt, 0.05);
    const d = wrap((b.face || b.yaw) - b.yaw);
    b.yaw += clamp(d, -3 * dt, 3 * dt);
    b.left = Math.abs(d) > 0.05 ? 0.3 * Math.sin(t * 18) : 0;
    b.right = -b.left;
    b.thrust = 0;
  }
  function update(t, dt, calm, eye) {
    const far = eye ? Math.hypot(eye.x - FRONT.ledge, eye.z - 143) : 99;
    const by = far < 11 ? eye : null;                                   // from the street they are seen; from under them the ledges hide them
    if (!came && far < 7) { came = true; next = Math.min(next, t + 0.25); }      // and one of them had rather be elsewhere
    else if (far > 12) came = false;
    if (!calm && t > next) {
      next = t + (day ? 1.6 + 2.6 * r() : 4 + 5 * r());
      const up = all.filter((b) => b.does === 'stand');
      if (up.length && all.filter((b) => b.does === 'fly').length < (day ? 4 : 2)) leave(up[Math.floor(r() * up.length)]);
    }
    for (const b of all) {
      if (calm && b.does === 'fly') Object.assign(b, { does: 'stand', open: false, pitch: 0, roll: 0, left: 0, right: 0, x: FRONT.ledge, y: b.perch.y, z: b.perch.z, yaw: Math.PI / 2, face: 0, nod: 0 });
      if (!calm || b.settled !== true) one(b, t, dt, calm, by);
      b.settled = calm;
      flock.set(b.i, b);
    }
    flock.sent();
  }
  return { meshes: flock.meshes, update };
}

// The coop's. Its place, its ramp and its trough are districts/west.py's SPOTS and polish/west/backs.py coop().
const COOP = { x: -40.1, z: 52.2 };                                   // it looks along -x
const ROOM = 0.6;                                                     // no nearer to a visitor than this, in metres
const YARD = { x: -42.0, z: 51.7, r: 1.9 };
const BLOCKED = [[-41.24, 52.86, 0.52], [-41.2, 52.2, 0.42], [-41.6, 52.2, 0.36], [-40.7, 52.2, 1.15]];      // the trough, the ramp, the coop: x, z, how near
// After hours, on the coop's own marks: across it, up, out before it, which way it looks, size, coat, the wing it wakes with.
const ROOSTS = [[0.02, 0.775, 0.50, 0.12, 0.96, 0], [0.015, 0.36, 1.055, 1.15, 1.0, 2], [0.93, 0.875, -0.283, 1.45, 0.94, 1]];
function hens(ctx, source, day, light) {
  const many = day ? 7 : ROOSTS.length;
  const flock = flockOf(ctx, 'hen', source, many, light);
  if (!flock) return null;
  const r = dice(day ? 90210 : 77);
  const clear = (x, z) => BLOCKED.every(([a, b, q]) => Math.hypot(x - a, z - b) > q);
  const spot = () => { for (let k = 0; k < 30; k += 1) { const [a, d] = [r() * TAU, YARD.r * Math.sqrt(r())]; const [x, z] = [YARD.x + Math.sin(a) * d, YARD.z + Math.cos(a) * d]; if (clear(x, z)) return [x, z]; } return [YARD.x, YARD.z]; };
  const onCoop = (x, y, z) => [COOP.x - z, y + GROUND, COOP.z + x];
  const all = Array.from({ length: many }, (_, i) => {
    if (!day || i === many - 1) {                                       // by day one looks out of the door
      const [x, y, z, yaw, size, coat] = day ? [-0.01, 0.775, 0.50, -0.25, 0.94, 2] : ROOSTS[i];
      const at = onCoop(x, y, z);
      return bird({ i, x: at[0], y: at[1], z: at[2], floor: at[1], yaw: -Math.PI / 2 + yaw, size, coat, does: day ? 'peer' : 'sleep', until: 1 + 2 * r() });
    }
    const [x, z] = spot();
    const cock = i === 1;
    return bird({ i, x, z, y: height(x, z), floor: height(x, z), yaw: r() * TAU, size: cock ? 1.2 : 0.98 + 0.12 * r(), coat: cock ? 3 : [0, 3, 1, 2, 0, 1][i], more: cock ? 1.55 : 1, until: 3 * r(), step: r() * 6 });
  });
  // Nothing solid stands where a hen does, so it is for her to give way: aside from the line a visitor walks, not along it in front of them.
  const last = { x: 0, z: 0, seen: false };
  const way = [0, 0];                                                 // the visitor's, a unit long, or nothing while they stand
  function watch(eye) {
    if (!eye) { last.seen = false; return; }
    const [dx, dz] = [eye.x - last.x, eye.z - last.z];
    const d = Math.hypot(dx, dz);
    [way[0], way[1]] = last.seen && d > 0.004 && d < 3 ? [dx / d, dz / d] : [0, 0];
    Object.assign(last, { x: eye.x, z: eye.z, seen: true });
  }
  function aside(b, eye, far) {                                       // where she would be, far from them: to the side she is on, or the other if something stands there
    const [rx, rz] = [b.x - eye.x, b.z - eye.z];
    const d = Math.hypot(rx, rz) || 1;
    const moves = Math.hypot(...way) > 0.5;
    const side = moves ? (way[1] * rx - way[0] * rz < 0 ? -1 : 1) : 1;
    const base = moves ? Math.atan2(side * way[1], -side * way[0]) : Math.atan2(rx / d, rz / d);
    for (const a of [base, base + 0.7, base - 0.7, base + 1.5, base - 1.5, base + Math.PI]) {
      const to = [eye.x + Math.sin(a) * far, eye.z + Math.cos(a) * far];
      if (clear(...to)) return to;
    }
    return [b.x, b.z];
  }
  function hop(b, eye) {                                              // the least that leaves them ROOM, and to the side
    const [rx, rz] = [b.x - eye.x, b.z - eye.z];
    if (Math.hypot(...way) > 0.5) {
      const along = rx * way[0] + rz * way[1];
      const wide = (way[1] * rx - way[0] * rz < 0 ? -1 : 1) * Math.sqrt(Math.max(0, ROOM * ROOM - along * along));
      const to = [eye.x + way[0] * along + way[1] * wide, eye.z + way[1] * along - way[0] * wide];
      if (clear(...to)) return to;
    }
    let [best, least] = [[b.x, b.z], Infinity];                         // against the coop: the nearest free place about them
    for (let k = 0; k < 32; k += 1) {
      const to = [eye.x + Math.sin((k / 32) * TAU) * ROOM, eye.z + Math.cos((k / 32) * TAU) * ROOM];
      const d = Math.hypot(to[0] - b.x, to[1] - b.z);
      if (d < least && clear(...to)) [best, least] = [to, d];
    }
    return best;
  }
  function walk(b, dt, pace) {
    const [dx, dz] = [b.to[0] - b.x, b.to[1] - b.z];
    const d = wrap(Math.atan2(dx, dz) - b.yaw);
    const quick = pace > 1;
    b.yaw += clamp(d, -(quick ? 14 : 4.5) * dt, (quick ? 14 : 4.5) * dt);
    const go = Math.min(pace * dt * clamp(1.3 - Math.abs(d), 0, 1), Math.hypot(dx, dz));
    const [x, z] = [b.x + Math.sin(b.yaw) * go, b.z + Math.cos(b.yaw) * go];
    if (!clear(x, z) || (!quick && all.some((o) => o !== b && o.does !== 'peer' && Math.hypot(o.x - x, o.z - z) < 0.42 && Math.hypot(o.x - x, o.z - z) < Math.hypot(o.x - b.x, o.z - b.z)))) { b.until = 0; return; }
    b.x = x;
    b.z = z;
    b.step += go * 21;
    b.left = 0.62 * Math.sin(b.step);
    b.right = -b.left;
    b.thrust = 0.030 * Math.sin(b.step * 2 + 0.6);                      // the head stays where it is while she walks on under it, then catches up
    if (Math.hypot(dx, dz) < 0.06) b.until = 0;
  }
  function one(b, t, dt, eye) {
    b.sit = 0;
    if (b.does === 'peer') {
      if (t > b.until) { b.until = t + 0.5 + 1.8 * r(); b.want = [(r() - 0.5) * 2.2, (r() - 0.4) * 0.5]; }
    } else {
      const near = eye ? Math.hypot(eye.x - b.x, eye.z - b.z) : 99;
      if (near < 2 && (b.does !== 'run' || t > b.until - 0.5)) Object.assign(b, { does: 'run', until: t + 0.9, to: aside(b, eye, 2.3 + 0.4 * r()) });
      if (t > b.until) {
        const k = r();
        const cock = b.coat === 3;
        b.does = k < (cock ? 0.2 : 0.50) ? 'peck' : k < 0.76 ? 'walk' : 'stand';
        b.until = t + (b.does === 'peck' ? 1.6 + 2.6 * r() : b.does === 'walk' ? 2 + 3 * r() : 1 + 2.2 * r());
        if (b.does === 'walk') b.to = spot();
        b.look = 0;
      }
      if (b.does === 'walk' || b.does === 'run') walk(b, dt, b.does === 'run' ? 2.8 : 0.36);
      else {
        b.left = soft(b.left, 0, dt, 0.08);
        b.right = soft(b.right, 0, dt, 0.08);
        b.thrust = soft(b.thrust, 0, dt, 0.08);
        if (b.does === 'stand' && t > (b.look || 0)) { b.look = t + 0.4 + 1.1 * r(); b.want = [(r() - 0.5) * 2.0, (r() - 0.45) * 0.5]; }
      }
      if (eye && Math.hypot(eye.x - b.x, eye.z - b.z) < ROOM) {        // they are quicker than any hen: a hop out of the way
        [b.x, b.z] = hop(b, eye);
        b.step += dt * 40;
      }
      b.y = b.floor = height(b.x, b.z);
    }
    const dab = Math.max(0, Math.sin(t * 7.4 + b.i * 1.9)) ** 2 * (Math.sin(t * 1.3 + b.i * 2.4) > -0.35 ? 1 : 0.15);      // at the grain, a few quick ones and a look
    const [turn, nod] = b.does === 'peck' ? [0.3 * Math.sin(t * 0.9 + b.i), 1.62 + 0.42 * dab] : b.does === 'walk' || b.does === 'run' ? [0, 0.12] : (b.want ?? [0, 0]);
    b.turn = soft(b.turn, turn, dt, 0.05);
    b.nod = soft(b.nod, nod, dt, b.does === 'peck' ? 0.055 : 0.09);
    b.pitch = soft(b.pitch, b.does === 'peck' ? 0.42 + 0.10 * dab : b.does === 'run' ? 0.12 : 0, dt, 0.12);
  }
  function update(t, dt, calm, eye) {
    watch(eye);
    for (const b of all) {
      if (b.does === 'sleep') {                                         // sunk, a slow breath; now and then the first of them lifts her head and looks who is there
        const wake = b.i === 1 ? ramp(0.55, 0.60, (t % 23) / 23) * (1 - ramp(0.80, 0.86, (t % 23) / 23)) : 0;
        const breath = Math.sin(t * 1.3 + b.i * 2);
        b.sit = (b.i === 1 ? 0.30 : 1) * (1 - 0.55 * wake);               // the one on the ramp sleeps on her feet
        b.nod = 0.30 * (1 - wake) + 0.02 * breath;
        b.turn = (b.i === 2 ? 0.7 : -0.35) * (1 - wake) + wake * 0.7 * Math.sign(Math.sin(t * 2.2));
        b.turnNow = soft(b.turnNow ?? b.turn, b.turn, dt, 0.06);
        b.turn = b.turnNow;
        b.y = b.floor + 0.004 * breath;
      } else if (!calm || !b.settled) one(b, t, calm ? 1 : dt, eye);
      b.settled = calm;
      flock.set(b.i, b);
    }
    flock.sent();
  }
  return { meshes: flock.meshes, update };
}

// ---- the garden's fireflies ----

const FLIES = 46;
const FLY_V = `
attribute vec3 at; attribute vec4 seed; uniform float fyTime; varying vec2 vAt; varying float vGlow;
void main() {
  float t = fyTime;
  vec3 p = at + vec3(0.9 * sin(t * (0.11 + 0.07 * seed.w) + seed.x) + 0.22 * sin(t * 0.9 + seed.y), 0.34 * sin(t * (0.19 + 0.08 * seed.x / 6.3) + seed.z) + 0.08 * sin(t * 1.3 + seed.x), 0.9 * cos(t * (0.13 + 0.06 * seed.w) + seed.y) + 0.22 * cos(t * 0.8 + seed.z));
  float pulse = 0.5 + 0.5 * sin(t * (0.7 + 0.8 * seed.w) + seed.x * 3.0);
  vGlow = 0.10 + 0.90 * pulse * pulse; vAt = position.xy;
  vec4 v = viewMatrix * vec4(p, 1.0); float d = -v.z; v.xy += position.xy * (0.050 + 0.0016 * d); gl_Position = projectionMatrix * v;
}`;
const FLY_F = `
varying vec2 vAt; varying float vGlow; uniform vec3 fyFlyC;
void main() {
  float r = length(vAt); if (r > 1.0) discard;
  float core = smoothstep(0.24, 0.10, r); float halo = pow(1.0 - r, 2.6) * 0.42;
  gl_FragColor = vec4(fyFlyC * vGlow * (core * 1.5 + halo), 1.0);
  #include <colorspace_fragment>
}`;

// ctx: what index.js builds with. sun: which way it is. -> { group, take(top) whether it is one of its models, update(dt, eye), dispose() }
export function makeFlyers(ctx, { day, sun, makeDrakes }) {            // makeDrakes: dragon.js's, after hours and when it came (index.js)
  const { THREE, rig } = ctx;
  const c = (css, k = 1) => ({ value: rig.color(css, k) });
  const group = new THREE.Group();
  group.name = 'village-flyers';
  const time = { value: 0 };
  const eyeAt = { value: new THREE.Vector3(0, -99, 0) };
  const key = { value: day ? sun.clone().normalize() : new THREE.Vector3(-0.62, 0.64, 0.45).normalize() };
  const light = day ? { fyKey: key, fyKeyC: c('#fff3e0', 1.05), fySkyC: c('#c3d4f0', 0.52), fyEarthC: c('#cdb894', 0.34) } : { fyKey: key, fyKeyC: c('#b8bcf2', 0.30), fySkyC: c('#8f86d8', 0.26), fyEarthC: c('#6a5488', 0.14) };
  const lamp = (x, y, z, w) => ({ fyLamp: { value: new THREE.Vector4(x, y, z, day ? 0 : w) }, fyLampC: c('#ffb468', 1) });
  const airs = [];
  function air(kind, boxes, size, beat, fragmentShader, own) {
    const g = shapeOf(ctx, kind);
    const each = boxes.flatMap(([mid, half, many, rate]) => Array.from({ length: many }, () => [mid, half, rate]));
    const r = dice(kind === 'bat' ? 31337 : 2718);
    const put = (name, f) => g.setAttribute(name, new THREE.InstancedBufferAttribute(new Float32Array(each.flatMap(f)), 4));
    put('mid', ([mid, , rate]) => [...mid, rate * (0.85 + 0.3 * r())]);
    put('span', ([, half]) => [...half, size * (0.9 + 0.25 * r())]);
    put('seed', () => [r() * TAU, r() * TAU, r() * TAU, r()]);
    const mesh = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ uniforms: { fyTime: time, fyEye: eyeAt, fyBeat: { value: new THREE.Vector4(...beat) }, ...light, ...own }, vertexShader: AIR_V, fragmentShader, side: THREE.DoubleSide, fog: false }), each.length);
    mesh.name = 'flyers-' + kind;
    mesh.frustumCulled = false;
    mesh.renderOrder = -10.59;
    group.add(mesh);
    airs.push(mesh);
  }
  // beat: strokes a second, whether it glides between them, darts a second, and how far a dart goes
  if (day) air('swallow', SWALLOWS, 1.6, [6.4, 1, 0.55, 0.9], SWALLOW_F, {});
  else air('bat', BATS, 1.45, [7.6, 0, 1.25, 0.62], BAT_F, { fyLampC: c('#ffa85c', 0.014), fySkyC: c('#8a6ae0', 0.012) });
  if (!day) {
    const g = new THREE.PlaneGeometry(2, 2);
    const r = dice(1009);
    g.setAttribute('at', new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: FLIES }, () => [15.7 + 15.6 * (r() - 0.5), GROUND + 0.6 + 1.6 * r(), 128 + 14.8 * (r() - 0.5)]).flat()), 3));      // inside the garden's walls (layout.py)
    g.setAttribute('seed', new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: FLIES }, () => [r() * TAU, r() * TAU, r() * TAU, r()]).flat()), 4));
    const flies = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ uniforms: { fyTime: time, fyFlyC: c('#ffe89a', 1.5) }, vertexShader: FLY_V, fragmentShader: FLY_F, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false, fog: false }), FLIES);
    flies.name = 'flyers-fireflies';
    flies.frustumCulled = false;
    flies.renderOrder = -10.5;
    group.add(flies);
  }

  const minds = [];
  const made = [];
  const come = [];                                                     // taken, and not in the air yet: index.js land() has them made ready first (come), then lets them in (enter())
  function take(top) {
    if (!top.name.startsWith('roost-')) return false;
    const kind = top.name.slice(6).split('@')[0];
    const one = kind === 'drake' ? makeDrakes?.(ctx, top) : kind === 'dove' ? doves(ctx, top, day, { ...light, ...(day ? {} : { fyKeyC: c('#c4c8f6', 0.52), fySkyC: c('#a49ce4', 0.42) }), ...lamp(-6.0, 3.0, 145.6, 1.6) }) : kind === 'hen' ? hens(ctx, top, day, { ...light, ...lamp(-39.7, 2.1, 54.6, 1.6) }) : null;
    if (!one) return true;
    come.push(...(one.meshes ?? [one.group]));
    if (one.group) made.push(one);
    one.update(...(kind === 'drake' ? [0] : [time.value, 0, false, null]));
    minds.push(kind === 'drake' ? (t, dt) => one.update(dt) : one.update);
    return true;
  }
  const still = window.matchMedia('(prefers-reduced-motion: reduce)');
  function update(dt, eye) {
    const calm = still.matches;
    if (!calm) time.value += dt;
    if (eye) eyeAt.value.set(eye.x, eye.y, eye.z);
    for (const m of airs) m.visible = !calm;
    for (const f of minds) f(time.value, dt, calm, eye);
  }
  return {
    group, take, update, come,
    enter: () => { if (come.length) group.add(...come.splice(0)); },
    dispose() {
      for (const m of made) m.dispose();
      for (const o of group.children) if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); }
    },
  };
}
