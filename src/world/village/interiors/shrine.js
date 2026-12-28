// The shrine: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/shrine.py what they look like).
//
//   tree      a lamp is carried along the boughs, and each of the 167 leaves shows what is known of that person: a record burns solid, a copy of
//             somebody else's tree is pale, a guess is a dashed line, and what was not found stays an empty ring. From then on it opens the post
//   threads   eleven threads, one for each place the family came from: every pull lights the next one's bough and all its leaves
//   lens      swung over the marriage act of 1923, it reads the village again: Horeszówka goes from the page, and the way to it from the map
//   blank     the last cupboard: a frame with "[not found]" in it. From then on it opens the post
//
// The leaves are glass and are drawn here, not fetched: shrine.py says where each hangs, the counts are not-found-beats-a-guess's own.
import { flames, shaft, sparks, steam } from './air.js';
import { many, paper, wicks } from './many.js';
import { KIND } from './paints.js';
import { photographed } from './sets.js';

// Two things in the room are real and old (world-models/town/SOURCES.md). At the tree's left, by the marriage act, a head of Hera, who has marriages in her care: a museum's scan; its few
// triangles take the way its surface looks, and its hollows, from the scan itself, laid out round its axis, as domus.js has it. At the tree's right a wall painted about 50 to 40 BC:
// a woman with a shield, a man's image in it, looking up to where the leaves hang. It lies in its panel as wide as it is, 0.924 m, with the plaster it was set in round it.
const BUST = { high: 0.580, gaze: (212 * Math.PI) / 180 };             // shrine.py GODDESS, scan.py SCANS
const OLD = { x: 13.0, y: 1.73, w: 0.924, h: 1.584 };                  // its middle on the back wall, and its size; the panel it is let into: shrine.py trim()
const HIGH_ = BUST.high.toFixed(4);
const REAL = (day) => ({
  laid: `  bool bust_ = kind == ${KIND.carved} && dot(vO.xz, vO.xz) < 0.16; vec3 cast_ = n0; float true_ = 0.0; float deep_ = 1.0;      // the other ancestors are not on an axis of their own
  if (bust_) {
    float r2_ = max(dot(vO.xz, vO.xz), 1e-5); float turn_ = atan(vO.x, vO.z); vec2 at_ = vec2(fract(0.5 + (turn_ - ${BUST.gaze.toFixed(4)}) / 6.2831853), vO.y / ${HIGH_});
    vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); vec2 gx = vec2((vO.z * ox.x - vO.x * ox.z) / r2_ / 6.2831853, ox.y / ${HIGH_}); vec2 gy = vec2((vO.z * oy.x - vO.x * oy.z) / r2_ / 6.2831853, oy.y / ${HIGH_});
    vec3 m_ = textureGrad(uBust, at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));
    cast_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); true_ = smoothstep(0.42, 0.78, dot(cast_, n0)) * uPhotos;
    true_ *= 1.0 - smoothstep(0.004, 0.009, abs(m_.z * 0.16 - min(sqrt(r2_), 0.163)));      // what stands behind a lock of hair does not wear the lock
    { float up_ = vO.y / ${HIGH_}; float ahead_ = dot(vO.xz, vec2(${Math.sin(BUST.gaze).toFixed(4)}, ${Math.cos(BUST.gaze).toFixed(4)})); true_ *= max(smoothstep(0.49, 0.53, up_) * max(smoothstep(0.61, 0.65, up_), smoothstep(-0.02, 0.03, ahead_)), smoothstep(0.19, 0.17, up_));      // round her neck and breast the picture ends raggedly
      deep_ = mix(1.0, smoothstep(-0.0070, -0.0008, (textureLod(uBust, at_, 1.5).z - textureLod(uBust, at_, 5.0).z) * 0.16), true_ * smoothstep(0.70, 0.735, up_) * smoothstep(0.835, 0.80, up_)); }      // between two locks it is dark
    ${day ? '' : 'L3.z *= 0.40; L3.y *= 0.55; L3.x *= 1.12; '}float vein_ = smoothstep(0.035, 0.0, abs(fbm(vO.zy * 5.0 + vO.x * 4.0 + 3.0) - 0.47)); col = vPaint.rgb * ${day ? 'vec3(1.12, 1.13, 1.14)' : 'vec3(1.36, 1.50, 1.16)'} * (0.90 + 0.12 * fbm(vO.xy * 9.0 + vO.z * 7.0) + 0.10 * (1.0 - smoothstep(0.0008, 0.003, px)) * noise(vO.xy * 420.0 + vO.zz * 310.0)) * (1.0 - 0.10 * vein_);      // her marble
    col *= mix(vec3(0.40, 0.35, 0.31), vec3(1.10), smoothstep(0.10, 0.62, tone_)) * mix(vec3(0.54, 0.47, 0.43), vec3(1.04), deep_); rough = ${day ? '0.38' : '0.54'}; coat = ${day ? '0.25' : '0.08'};
  }
  { vec2 foot_ = p.xz - vec2(19.0288, 94.3155); if (n0.y > 0.8 && abs(p.y - 1.24) < 0.006 && dot(foot_, foot_) < 0.09) col *= 1.0 - 0.62 * smoothstep(0.155, 0.088, length(foot_ - vec2(0.012, 0.016)));      // her shadow: on the stand she is on, and on the red stone behind her
    if (n0.z < -0.7 && p.z > HI.z - 0.028 && p.x > 18.4) { float at2_ = min(length((p.xy - vec2(19.26, 1.70)) * vec2(1.0, 0.82)) - 0.125, length((p.xy - vec2(19.26, 1.42)) * vec2(0.92, 1.25)) - 0.155); float dark_ = 1.0 - 0.60 * smoothstep(0.075, -0.05, at2_); col *= dark_; coat *= dark_; } }
  if (uPhotos > 0.5 && p.z > HI.z - 0.028 && n0.z < -0.7 && abs(p.x - ${OLD.x.toFixed(4)}) < 0.506 && abs(p.y - ${OLD.y.toFixed(4)}) < 0.856) {      // the old wall
    vec2 big = vec2(${OLD.w.toFixed(4)}, ${OLD.h.toFixed(4)}); vec2 w = vec2(${OLD.x.toFixed(4)} - p.x, p.y - ${OLD.y.toFixed(4)}) + 0.5 * big; vec2 in2 = min(w, big - w);
    float e = min(in2.x, in2.y) + 0.026 * (fbm(s * 5.0 + 2.0) - 0.60) + 0.004 * (noise(s * 53.0) - 0.5); e = max(e, 0.004 * smoothstep(0.70, 0.76, noise(s * 31.0 + 4.0)) - 0.4 * max(0.0, -0.012 - e)); float kept_ = smoothstep(-0.001 - px * 0.5, 0.001 + px * 0.5, e) * step(0.0, min(in2.x, in2.y));
    vec3 old_ = texture2D(uPainting, w / big).rgb; vec3 bed_ = ${day ? 'vec3(1.00, 0.67, 0.36)' : 'vec3(0.58, 0.42, 0.28)'} * (0.62 + 0.22 * mix(0.5, noise(s * 260.0), 1.0 - smoothstep(0.001, 0.004, px)) + 0.34 * grime + 0.5 * ga.r);
    col = mix(bed_, pow(old_, vec3(1.12)) * ${day ? '1.55' : '1.20'}, kept_); col *= 1.0 - 0.26 * smoothstep(0.0034 + px, 0.0004, abs(e));
    h = 0.0016 * ga.g + 0.0012 * kept_ * dot(old_, vec3(0.33)) + 0.0010 * kept_; rough = 0.94; coat = 0.0; metal = 0.0;
  }
`,
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
});
const real = (day) => photographed({ lay: [], pictures: { uPainting: { file: 'shield-bearer/color.webp', srgb: true }, uBust: { file: 'hera-barberini/relief.webp', round: true } }, ...REAL(day) });

export const LOOK = {
  day: {
    photos: real(true),
    tint: [['#ff9a4c', 1], ['#fff1d6', 1], ['#c9daf2', 1]], gain: [2.0, 1.9, 1.7],
    sources: [{ at: [16, 1.2, 91.75], size: 0.4, tint: ['#ff9a4c', 1] }, { at: [16.4, 6.2, 95.3], size: 0.6, tint: ['#fff1d6', 1] }, { at: [16, 2.2, 88.9], size: 1.3, tint: ['#c9daf2', 1] }],
    leaf: 0.24, ambient: ['#a89684', 0.095], fire: [16, 1.1, 91.75, 0.4], hearth: false, outside: ['#dfe6ee', 1.5], louvre: [16, 5.9, 94.9, 5], dado: ['#7c2f20', 1], band: ['#3a1d18', 1], tub: [16, 91.75], shown: 1, deeper: 0.25,
  },
  night: {
    photos: real(false),
    tint: [['#ff9440', 1], ['#8f9cf0', 1], ['#7a78e0', 1]], gain: [2.6, 2.2, 1.6],
    sources: [{ at: [16, 1.2, 91.75], size: 0.4, tint: ['#ff9440', 1] }, { at: [14.0, 7.0, 96.2], size: 0.5, tint: ['#8f9cf0', 1] }, { at: [16, 2.2, 88.9], size: 1.3, tint: ['#7a78e0', 1] }, { at: [14.05, 2.85, 91.55], size: 0.2, tint: ['#ffb060', 1], strength: 0.35 }, { at: [17.95, 2.85, 91.55], size: 0.2, tint: ['#ffb060', 1], strength: 0.35 }],
    leaf: 0.20, ambient: ['#6a5a90', 0.085], fire: [16, 1.1, 91.75, 0.4], hearth: false, outside: ['#5a56a8', 0.9], louvre: [16, 5.9, 94.9, 1.2], dado: ['#3c2440', 1], band: ['#c08a3e', 1], tub: [16, 91.75], shown: 1, deeper: 0.25,
  },
};

// Left to right over the tree, as shrine.py COUNTS has them: [place, how many of the 167, its glass].
export const ORIGINS = [['Germany', 3, '#e8d25a'], ['Poland', 37, '#ff4a5e'], ['Ireland', 5, '#38e08a'], ['Scotland', 46, '#4a86ff'], ['England', 10, '#f2f0ff'], ['Canada', 18, '#ff8a3a'], ['USA', 15, '#7a5cff'], ['China', 6, '#ffc23a'], ['Korea', 7, '#2fd6e6'], ['Japan', 12, '#ff6fb4'], ['Tahiti', 3, '#b6ff4a']];
// By what is known of them, over the whole tree: 107 rest on a record, 52 on somebody's copy of one, 3 are probable, 2 inferred, 3 not found (src/content/projects.js).
const GRADES = [[0, 107], [1, 52], [2, 5], [3, 3]];
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));
const TONED = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';

const LEAF_V = `
attribute vec3 aAt; attribute vec4 aOf; attribute vec3 aTint; attribute float aEdge;
uniform vec4 uLamp; uniform float uLit; uniform float uPulled[12];
varying vec3 vP; varying vec3 vN; varying vec3 vTint; varying vec4 vOf; varying float vEdge; varying vec2 vS; varying float vGlow; varying float vNear;
void main() {
  float c = cos(aOf.w); float s = sin(aOf.w); vec3 q = position * aOf.z;
  vec3 p = vec3(q.x * c - q.y * s, q.x * s + q.y * c, q.z) + aAt;
  vec4 w = modelMatrix * vec4(p, 1.0); vP = w.xyz;
  vN = vec3(normal.x * c - normal.y * s, normal.x * s + normal.y * c, normal.z);
  vTint = aTint; vOf = aOf; vEdge = aEdge; vS = position.xy;
  vNear = uLamp.w * exp(-dot(w.xyz - uLamp.xyz, w.xyz - uLamp.xyz) * 7.0);
  int i = int(aOf.x + 0.5);
  vGlow = uPulled[i];
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
const LEAF_F = `
uniform float uTime; uniform float uShown; uniform vec3 uKey; uniform vec3 uSky; uniform vec3 uWarm; uniform float uFlick; uniform float uIdle;
varying vec3 vP; varying vec3 vN; varying vec3 vTint; varying vec4 vOf; varying float vEdge; varying vec2 vS; varying float vGlow; varying float vNear;
float h1(float n) { return fract(sin(n * 91.7) * 43758.5); }
void main() {
  vec3 n = normalize(vN); vec3 way = normalize(vP - cameraPosition); vec3 r = reflect(way, n);
  float seed = h1(vOf.y * 7.0 + vOf.w * 3.1 + vP.x); float grade = floor(vOf.y + 0.5);
  float rec = step(grade, 0.5); float copy = step(0.5, grade) * step(grade, 1.5); float guess = step(1.5, grade) * step(grade, 2.5); float none = step(2.5, grade);
  float shown = clamp(uShown, 0.0, 1.0);
  float on = max(vGlow, shown * (rec * 0.95 + copy * 0.34)) + vNear * (rec * 1.7 + copy * 0.9 + guess * 0.5);
  float nv = abs(dot(n, way)); float rim = pow(1.0 - nv, 1.6);
  vec3 key = normalize(vec3(-0.25, 0.75, -0.6)); vec3 door = normalize(vec3(0.0, -0.12, -1.0));
  float hi = pow(max(dot(r, key), 0.0), 90.0) * 2.6 + pow(max(dot(r, normalize(vec3(0.45, 0.2, -0.85))), 0.0), 40.0) * 0.5;
  float win = smoothstep(0.90, 0.97, dot(r, door));
  vec3 outc;
  if (vEdge > 0.5) {                                                    // the bezel
    vec3 gold = vec3(0.62, 0.36, 0.10);
    float gap = guess > 0.5 ? step(0.45, fract(atan(vS.y, vS.x) * 2.2282)) : 1.0;
    if (gap < 0.5) discard;
    outc = gold * (uWarm * (0.35 + 0.65 * max(dot(n, normalize(vec3(0.0, -0.55, -0.8))), 0.0)) * uFlick + uKey * max(n.y, 0.0) * 0.7 + uSky * (0.25 + max(-n.z, 0.0) * 0.5)) + gold * hi * (uKey + uWarm) + vTint * on * 0.10;
  } else {
    if (guess + none > 0.5) discard;
    // Glass: dark through its middle, its colour gathered at its edges, a bright skin of light over it, and something slow moving in it.
    float swirl = 0.5 + 0.5 * sin(vS.x * 46.0 + 3.0 * sin(vS.y * 31.0 + uTime * 0.5 + seed * 20.0) + seed * 40.0);
    float vein = smoothstep(0.86, 0.98, swirl);
    float deep = smoothstep(-0.075, 0.07, -vS.y);                       // fuller toward its foot, as if poured
    vec3 rich = pow(vTint, vec3(1.55));                                 // the colour through its thickness
    float edge_ = smoothstep(0.55, 1.0, length(vS / vec2(0.047, 0.066))); float well = 1.0 - 0.72 * exp(-dot(vS * vec2(34.0, 24.0), vS * vec2(34.0, 24.0)));
    vec3 body = rich * (0.12 + 0.75 * edge_ + 0.22 * deep + 0.20 * vein) * well * (uKey * 0.6 + uSky * 0.8 + uWarm * 0.5 * uFlick + uIdle);
    vec3 fire = rich * (0.30 + 0.85 * edge_ + 0.40 * deep + 0.35 * vein) * mix(well, 1.0, 0.35) + vTint * (0.10 * deep + 0.30 * vein * edge_);
    outc = mix(body, body * 0.6, copy * 0.4) + fire * on * 1.15 * (0.93 + 0.07 * sin(uTime * (1.1 + seed) + seed * 30.0));
    float streak = smoothstep(0.0055, 0.0020, abs(vS.x + 0.021 + 6.0 * vS.y * vS.y)) * smoothstep(0.044, 0.026, abs(vS.y - 0.004)); float spot_ = smoothstep(0.008, 0.002, length(vS - vec2(0.019, -0.030)));
    outc += (streak * 0.62 + spot_ * 0.35) * (uKey * 0.8 + uSky * 0.9 + uWarm * 0.9 * uFlick + vTint * on * 0.6);
    outc += (uKey * hi + uSky * win * 0.4 + uWarm * uFlick * hi * 0.6) * (0.4 + 0.4 * rim);
  }
  gl_FragColor = vec4(outc, 1.0);
  ${TONED}
}`;

export function make(ctx, { plan, mode, parts, uniforms, group, spots, state, set }) {
  const { THREE, rig } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const css = (c, k = 1) => { const v = rig.color(c, k); return new THREE.Vector3(v.r, v.g, v.b); };
  const done = (state.done ??= {});
  const kept = (state.kept ??= { pulled: 0, turned: false });
  const now = { carry: -99, pull: -99, turn: -99, open: -99 };
  let clock = 0;

  // ---- the leaves ----

  const L = spots.leaves;
  const n = L.length / 3;
  const pick = rig.seeded(1923);
  const deck = GRADES.flatMap(([g, k]) => Array.from({ length: k }, () => g));
  for (let i = deck.length - 1; i > 0; i -= 1) { const j = Math.floor(pick() * (i + 1)); [deck[i], deck[j]] = [deck[j], deck[i]]; }
  const last = deck.lastIndexOf(3);                                    // the lead at the tree's edge is one of those not found; the four at the root are known
  [deck[n - 1], deck[last]] = [deck[last], deck[n - 1]];
  for (let i = n - 5; i < n - 1; i += 1) if (deck[i] !== 0) { const j = deck.indexOf(0); [deck[i], deck[j]] = [deck[j], deck[i]]; }
  const [aAt, aOf, aTint] = [new Float32Array(n * 3), new Float32Array(n * 4), new Float32Array(n * 3)];
  const who = ORIGINS.flatMap(([, k], i) => Array.from({ length: k }, () => i));
  for (let i = 0; i < n; i += 1) {
    const root = i >= n - 5;
    const of = who[i] ?? 11;
    aAt.set([L[i * 3], L[i * 3 + 1] + G, L[i * 3 + 2]], i * 3);
    aOf.set([of, deck[i], root ? 0.86 : 0.92 + 0.26 * pick(), root ? 0 : (pick() - 0.5) * 0.7 - (L[i * 3] - 16) * 0.28], i * 4);
    aTint.set(css(ORIGINS[of]?.[2] ?? '#ffe2a8').toArray(), i * 3);
  }
  const each = [['aAt', aAt, 3], ['aOf', aOf, 4], ['aTint', aTint, 3]];
  const leaf = many(THREE, leafShape(), n, each);
  const shared = {
    uTime: { value: 0 }, uLamp: { value: new THREE.Vector4(16, 2, 94, 0) }, uShown: { value: done['shrine-tree'] ? 1 : 0 }, uPulled: { value: new Float32Array(12) }, uFlick: { value: 1 },
    uRest: { value: day ? 0.05 : 0.26 },                               // what light they throw before anything is worked
    uKey: { value: css(day ? '#fff1d6' : '#8f9cf0', day ? 0.75 : 0.22) }, uSky: { value: css(day ? '#c9daf2' : '#7a78e0', day ? 0.75 : 0.22) }, uWarm: { value: css('#ff9a4c', day ? 0.35 : 0.8) }, uIdle: { value: day ? 0.12 : 0.62 },
  };
  shared.uPulled.value[11] = 0.35;
  const glass = new THREE.Mesh(leaf, new THREE.ShaderMaterial({ uniforms: shared, vertexShader: LEAF_V, fragmentShader: LEAF_F, side: THREE.DoubleSide }));
  glass.name = 'leaves';
  glass.frustumCulled = false;
  glass.renderOrder = -10.85;
  // What each throws on the wall behind it, and round itself.
  const pool = many(THREE, { position: [[-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3], index: [0, 2, 1, 0, 3, 2] }, n, each);
  const halo = new THREE.Mesh(pool, new THREE.ShaderMaterial({
    uniforms: shared, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: `attribute vec3 aAt; attribute vec4 aOf; attribute vec3 aTint; uniform vec4 uLamp; uniform float uShown; uniform float uRest; uniform float uPulled[12]; varying vec2 vS; varying vec3 vC;
void main() { float g = floor(aOf.y + 0.5); float rec = step(g, 0.5); float copy = step(0.5, g) * step(g, 1.5);
  vec4 w = modelMatrix * vec4(aAt + vec3(position.xy * 0.21, 0.05), 1.0); float d2 = dot(aAt - uLamp.xyz, aAt - uLamp.xyz);
  float on = (rec + copy) * max(max(uPulled[int(aOf.x + 0.5)], uShown * (rec + 0.25 * copy)), uRest) + uLamp.w * exp(-d2 * 7.0) * (rec + 0.5 * copy);
  vS = position.xy; vC = pow(aTint, vec3(1.4)) * on; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: 'varying vec2 vS; varying vec3 vC; void main() { float r = length(vS); float a = pow(max(1.0 - r, 0.0), 2.2); gl_FragColor = vec4(vC * a * 0.55, a); ' + TONED + ' }',
  }));
  halo.name = 'leaf-halos';
  halo.frustumCulled = false;
  halo.renderOrder = 4;

  // ---- the threads: from a weight over the shelf's edge to the trunk, and then as light along the bough ----

  const lines = ORIGINS.map((_, i) => {
    const [x, y, z] = plan0(spots, i);
    const over = [x, 0.95 + 0.093, z + 0.09];
    const B = spots['bough-' + i];
    const bough = Array.from({ length: B.length / 3 }, (_, k) => [B[k * 3], B[k * 3 + 1], B[k * 3 + 2] - 0.012]);
    // From the ring on the bar it falls slack to the marble, lies there, and goes up among the roots.
    const slack = [0.14, 0.32, 0.52, 0.72, 0.88].map((t, k) => [over[0] + (bough[1][0] - over[0]) * t + 0.02 * Math.sin(i * 2.4 + k * 1.3), Math.max(0.956, over[1] - 0.62 * t + 0.6 * t * t * t), over[2] + (bough[1][2] - over[2]) * t]);
    return [[x, y + 0.03, z], [x, 0.98, z + 0.006], [x, 1.028, z + 0.034], over, ...slack, ...bough.slice(1)];
  });
  const T = { uOn: { value: new Float32Array(11) }, uTo: { value: new Float32Array(11) }, uDrop: { value: new Float32Array(11) }, uTime: shared.uTime, uBase: { value: day ? 0.42 : 0.30 } };
  const cords = new THREE.Mesh(cord(THREE, lines, ORIGINS.map(([, , c]) => css(c)), G, 4), new THREE.ShaderMaterial({
    uniforms: T, transparent: true, depthWrite: false,
    vertexShader: 'attribute vec4 aGo; attribute vec3 aTint; uniform float uDrop[11]; uniform float uOn[11]; uniform float uTo[11]; varying vec4 vGo; varying vec3 vN2; varying vec3 vC; void main() { int i = int(aGo.w + 0.5); vGo = vec4(aGo.xyz, uTo[i]); vN2 = vec3(normal.y, uOn[i], 0.0); vC = aTint; vec3 p = position; p.y -= uDrop[i] * (1.0 - smoothstep(0.0, aGo.z * 0.35, aGo.x)); gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }',
    fragmentShader: 'uniform float uTime; uniform float uBase; varying vec4 vGo; varying vec3 vN2; varying vec3 vC; void main() { float to = vGo.w; float cord = 1.0 - smoothstep(vGo.z * 0.96, vGo.z, vGo.x); float twist = 0.72 + 0.28 * sin(vGo.y * 900.0); float lit = vN2.y * smoothstep(to, to - 0.06, vGo.x); float d = (vGo.x - to) * 22.0; float head = vN2.y * exp(-d * d) * step(to, 0.999); float a = max(cord, clamp(lit * 0.8 + head, 0.0, 1.0)); vec3 c = vC * (cord * uBase * twist * (0.6 + 0.4 * vN2.x) + lit * (0.75 + 0.15 * sin(vGo.y * 14.0 - uTime * 3.0)) + head * 2.2) + vec3(1.0) * head * 0.8; gl_FragColor = vec4(c, a); ' + TONED + ' }',
  }));
  cords.name = 'threads';
  cords.frustumCulled = false;
  cords.renderOrder = 3;
  group.add(cords);
  const weights = ORIGINS.map((_, i) => parts['weight-' + i]);
  const rests = weights.map((w) => w.position.y);

  // ---- what is written: the act, the map, the cupboard's one label ----

  const written = (at, u, v, w, h, draw, px = 900) => { const m = paper(ctx, [at[0], at[1] + G, at[2]], u, v, w, h, draw, px); group.add(m); return m; };
  const ink = day ? '#2a1a10' : '#1c1018';
  written(spots.act, spots['act-u'], spots['act-v'], 0.62, 0.36, act(rig, ink));
  const chart = written(spots.map, [0, 0, 1], [0, 1, 0], 1.18, 0.92, chartOf(rig, ink, null), 760);
  const roads = [0, 1].map((k) => { const m = written(spots.map, [0, 0, 1], [0, 1, 0], 1.18, 0.92, chartOf(rig, ink, k), 760); m.position.x -= 0.004; m.material.blending = THREE.AdditiveBlending; m.renderOrder = 2.5; return m; });
  void chart;
  const word = [0, 1].map((k) => {                                    // what the glass shows of the page, before and after
    const m = written(spots.lens, spots['act-u'], spots['act-v'], 0.25, 0.25, lensOf(rig, ink, k), 1400);
    m.name = 'inside-word-' + k;
    parts.lens.updateMatrix();
    m.position.set(spots.lens[0], spots.lens[1] + G, spots.lens[2]).sub(parts.lens.position);
    parts.lens.add(m);
    return m;
  });
  written(spots.blank, [0, 0, 1], [0, 1, 0], 0.48, 0.18, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.fillStyle = '#e9c27a';
    g.font = rig.font('serif', h * 0.42, { italic: true });
    g.textAlign = 'center';
    g.fillText('[not found]', w / 2, h * 0.62);
  });

  written(spots.name, spots['name-u'], [0, 1, 0], 0.19, 0.12, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.fillStyle = day ? '#e2b25c' : '#d9a052';
    g.textAlign = 'center';
    g.font = rig.font('serif', h * 0.36);
    g.fillText('HERA', w / 2, h * 0.38);
    g.font = rig.font('serif', h * 0.20);
    g.fillText('BARBERINI', w / 2, h * 0.76);
  }, 1800);

  // ---- the air ----

  const [fx, , fz] = LOOK[mode].fire;
  const fire = flames(ctx, [[fx, 0.86 + G, fz, 0.20, 0.52, 0.1], [fx + 0.07, 0.86 + G, fz + 0.05, 0.15, 0.40, 0.37], [fx - 0.08, 0.86 + G, fz - 0.03, 0.15, 0.44, 0.61], [fx, 0.86 + G, fz - 0.09, 0.12, 0.30, 0.83]]);
  const up = sparks(ctx, 26, { size: 0.010, life: 2.4, drift: true, fall: 0 });
  up.uniforms.uAt.value.set(fx, 1.0 + G, fz);
  up.uniforms.uWay.value.set(0, 0.95, 0);
  up.uniforms.uSpread.value = 0.16;
  const breath = steam(ctx, 16, { size: 0.32, life: 5.0, tint: day ? [0.86, 0.84, 0.80] : [0.55, 0.50, 0.80], strength: 0.05 });
  // The eye's light in the smoke: by day down to the floor before the flame, after hours across to the map.
  const way = day ? [-0.167, -0.872, -0.46] : [0.62, -0.64, -0.45];
  const beam = shaft(ctx, { corner: [16 - 0.50, 5.60 - 0.50 + G, 94.62], u: [1.0, 0, 0], v: [0, 1.0, 0], way, long: day ? 6.2 : 5.6, tint: day ? [1.0, 0.9, 0.72] : [0.46, 0.50, 1.0], strength: day ? 0.20 : 0.10 });
  const air = [fire, up, breath, beam, wicks(ctx, spots.flames, G)];
  group.add(glass, halo, ...air.map((a) => a.mesh));
  // The lamp that is carried: a flame with no hand to it, a ball of light round it.
  const carried = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ uniforms: { uUp: { value: 0 }, uTime: shared.uTime }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 vS; void main() { vS = uv * 2.0 - 1.0; vec4 e = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0); e.xy += position.xy * 0.62; gl_Position = projectionMatrix * e; }', fragmentShader: 'uniform float uUp; uniform float uTime; varying vec2 vS; void main() { float r = length(vS); float core = exp(-dot(vS * vec2(9.0, 5.5) + vec2(0.0, 0.4), vS * vec2(9.0, 5.5) + vec2(0.0, 0.4))); float a = pow(max(1.0 - r, 0.0), 2.6) * (0.9 + 0.1 * sin(uTime * 17.0)); gl_FragColor = vec4((vec3(1.0, 0.55, 0.20) * a * 0.8 + vec3(1.0, 0.86, 0.60) * core * 2.4) * uUp, a); ' + TONED + ' }' }));
  carried.name = 'inside-carried';
  carried.renderOrder = 6;
  carried.frustumCulled = false;
  group.add(carried);

  // ---- what moves ----

  const doors = [parts['blank-a'], parts['blank-b']];
  const CARRY = 7.0;
  const path = (k) => {                                               // over the crown from its left foot to its right, a little in and out
    const a = Math.PI * (1.08 - 1.16 * k);
    const r = 1.18 + 0.22 * Math.sin(k * Math.PI * 5);
    return [16 + r * Math.cos(a) * 1.12, 2.55 + r * Math.sin(a) * 1.32, 94.28];
  };
  const thing = (id) => plan.things.find((q) => q.id === id);

  return {
    verb: (id) => (done[id] && thing(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && thing(id).post) return null;
      if (id === 'shrine-threads' && kept.pulled) { const [name, many] = ORIGINS[(kept.pulled - 1) % 11]; return name + ': ' + many + ' of the 167'; }
      if (id === 'shrine-lens' && done[id]) return kept.turned ? 'Marriage act 115: the village is Korczówka' : 'Marriage act 115: a first reading, Horeszówka';
      return thing(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && thing(id).post) return thing(id).post;
      if (id === 'shrine-tree') now.carry = t;
      if (id === 'shrine-threads') { kept.pulled = (kept.pulled % 11) + 1; now.pull = t; }
      if (id === 'shrine-lens') { kept.turned = !kept.turned; now.turn = t; }
      if (id === 'shrine-blank') now.open = t;
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const a of air) a.uniforms.uTime.value = time;
      shared.uTime.value = time;
      if (t - (now.puff ?? -99) > 4.6) { now.puff = t; breath.burst([fx, 1.3 + G, fz], [0.02, 0.55, 0.05], 0.05); }
      const flick = 1 + 0.06 * Math.sin(time * 9.1) * Math.sin(time * 3.7 + 1) + 0.04 * Math.sin(time * 17.3 + Math.sin(time * 5));
      glow.x = flick;
      shared.uFlick.value = flick;
      fire.uniforms.uUp.value = 0.96 + 0.08 * Math.sin(time * 6);
      // The lamp along the boughs.
      const c = (t - now.carry) / CARRY;
      const going = now.carry > 0 && c < 1;
      const light = going ? span(c, 0, 0.06) * (1 - span(c, 0.92, 1)) : 0;
      const p = path(going ? ease(c) * 0.4 + c * 0.6 : 0);
      carried.visible = going;
      carried.position.set(p[0], p[1] + G, p[2]);
      carried.material.uniforms.uUp.value = light;
      shared.uLamp.value.set(p[0], p[1] + G, p[2] + 0.2, light * 1.2);
      uniforms.uExtra.value.set(p[0], p[1] + G, p[2] - 0.05, light * 0.16);
      shared.uShown.value = done['shrine-tree'] ? (now.carry > 0 ? span(c, 0.1, 1.0) : 1) : 0;
      // The threads.
      const s = t - now.pull;
      weights.forEach((weight, i) => {
        const mine = kept.pulled - 1 === i;
        const down = mine ? (now.pull > 0 ? 0.20 * (span(s, 0, 0.35) - 0.55 * span(s, 0.6, 1.5)) : 0.09) : 0;
        T.uDrop.value[i] += (down - T.uDrop.value[i]) * Math.min(1, dt * 14);
        weight.position.y = rests[i] - T.uDrop.value[i];
        T.uOn.value[i] += ((mine ? 1 : 0) - T.uOn.value[i]) * Math.min(1, dt * (mine ? 12 : 2.5));
        if (mine) T.uTo.value[i] = now.pull > 0 ? span(s, 0.25, 1.7) * 1.06 : 1.06;
        const to = mine && (now.pull < 0 || s > 1.2) ? 1.15 : 0;
        shared.uPulled.value[i] += (to - shared.uPulled.value[i]) * Math.min(1, dt * 2.6);
      });
      // The lens: out over the page's edge and back, and what is read in it is another word.
      const q = now.turn > 0 ? Math.min(1, (t - now.turn) / 2.2) : 1;
      parts.lens.rotation.y = 0.85 * Math.sin(Math.PI * ease(q));
      const read = kept.turned ? span(q, 0.45, 0.55) : 1 - span(q, 0.45, 0.55);
      word[0].material.opacity = 1 - read;
      word[1].material.opacity = read;
      const known = done['shrine-lens'] ? (kept.turned ? span(q, 0.6, 1) : 1 - span(q, 0.6, 1)) : 0;
      roads[0].material.opacity = (1 - known) * (0.75 + 0.1 * Math.sin(time * 2.1));
      roads[1].material.opacity = known * (0.85 + 0.1 * Math.sin(time * 2.1));
      // The last cupboard.
      const o = done['shrine-blank'] ? (now.open > 0 ? span(t - now.open, 0, 1.5) : 1) : 0;
      doors[0].rotation.y = -1.95 * o;
      doors[1].rotation.y = 1.95 * o;
    },
  };
}

const plan0 = (spots, i) => [16 - 0.875 + 0.175 * i, 0.56, 93.84 - 0.045];      // where shrine.py threads() hangs each weight

// A leaf of glass in its bezel: a pointed oval 0.15 high, domed toward the visitor (-z).
function leafShape() {
  const N = 16;
  const [P, Q, E, I] = [[], [], [], []];
  const rim = Array.from({ length: N }, (_, k) => { const a = (Math.PI * 2 * k) / N; const y = Math.sin(a); return [Math.cos(a) * 0.050 * (1 - 0.28 * Math.max(0, y) ** 2), y * 0.070 + (y > 0.95 ? 0.010 : 0)]; });
  const add = (rings, edge) => {
    const from = P.length / 3;
    rings.forEach(([k, z, nz]) => rim.forEach(([x, y]) => { const l = Math.hypot(x, y); const s = Math.sqrt(1 - nz * nz); P.push(x * k, y * k, -z); Q.push((x / l) * s, (y / l) * s, -nz); E.push(edge); }));
    for (let r = 0; r < rings.length - 1; r += 1) for (let i = 0; i < N; i += 1) { const [a, b] = [from + r * N + i, from + r * N + ((i + 1) % N)]; I.push(a, a + N, b, b, a + N, b + N); }
    return from;
  };
  const mid = add([[0.94, 0.006, 0.25], [0.80, 0.020, 0.60], [0.45, 0.032, 0.92]], 0) + 2 * N;
  P.push(0, 0, -0.036); Q.push(0, 0, -1); E.push(0);
  for (let i = 0; i < N; i += 1) I.push(mid + i, P.length / 3 - 1, mid + ((i + 1) % N));
  add([[1.20, 0.000, 0.1], [1.17, 0.010, 0.7], [1.02, 0.013, 0.95], [0.92, 0.004, 0.5]], 1);
  return { position: [P, 3], normal: [Q, 3], aEdge: [E, 1], index: I };
}

// Cords through points, all in one mesh. aGo: how far along it a corner is, by its points (0 to 1) and in metres, where the thread ends and the bough begins, and whose it is.
const CORD = 9;                                                       // of a thread's points, how many are cord: past them it is light along a bough
function cord(THREE, lines, tints, up, seg) {
  const [P, Q, U, C, I] = [[], [], [], [], []];
  const [d, a, b] = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
  lines.forEach((line, who) => {
    const pts = line.map((p) => new THREE.Vector3(p[0], p[1] + up, p[2]));
    const from = P.length / 3;
    let far = 0;
    pts.forEach((p, i) => {
      if (i) far += p.distanceTo(pts[i - 1]);
      d.subVectors(pts[Math.min(i + 1, pts.length - 1)], pts[Math.max(i - 1, 0)]).normalize();
      a.set(0, 0, -1).addScaledVector(d, d.z).normalize();
      b.crossVectors(d, a);
      const r = i < CORD ? 0.0042 : 0.0070;
      for (let k = 0; k < seg; k += 1) {
        const c = (Math.PI * 2 * k) / seg;
        const v = a.clone().multiplyScalar(Math.cos(c)).addScaledVector(b, Math.sin(c));
        P.push(p.x + v.x * r, p.y + v.y * r, p.z + v.z * r);
        Q.push(v.x, v.y, v.z);
        U.push(i / (pts.length - 1), far, CORD / (pts.length - 1), who);
        C.push(...tints[who].toArray());
      }
      if (i) for (let k = 0; k < seg; k += 1) { const [q, s] = [from + (i - 1) * seg + k, from + (i - 1) * seg + ((k + 1) % seg)]; I.push(q, s, q + seg, s, s + seg, q + seg); }
    });
  });
  const g = new THREE.BufferGeometry();
  for (const [name, list, size] of [['position', P, 3], ['normal', Q, 3], ['aGo', U, 4], ['aTint', C, 3]]) g.setAttribute(name, new THREE.Float32BufferAttribute(list, size));
  g.setIndex(I);
  return g;
}

// ---- drawn on paper ----

// Two pages of a parish register: a hand's lines, the act's number, and the village as it was first read.
const act = (rig, ink) => (g, w, h) => {
  g.clearRect(0, 0, w, h);
  const r = rig.seeded(115);
  g.strokeStyle = ink;
  g.fillStyle = ink;
  g.lineCap = 'round';
  for (const page of [0, 1]) {
    const [x0, x1] = [w * (0.03 + 0.51 * page), w * (0.46 + 0.51 * page)];
    if (page) { g.font = rig.font('serif', h * 0.075, { italic: true }); g.fillText('No. 115', x0, h * 0.115); g.fillText('8 Sep 1923', x0 + (x1 - x0) * 0.48, h * 0.115); }
    for (let k = page ? 2 : 0; k < 14; k += 1) {
      const y = h * (0.10 + 0.062 * k);
      if (!page && k > 11) break;
      let x = x0 + (k % 6 === 0 ? w * 0.03 : 0);
      g.globalAlpha = 0.62 + 0.25 * r();
      while (x < x1 - w * 0.03) {                                      // words as a pen makes them: loops, no letters
        const long = w * (0.018 + 0.05 * r());
        g.lineWidth = h * (0.0045 + 0.003 * r());
        g.beginPath();
        g.moveTo(x, y);
        for (let q = 0; q < long; q += w * 0.0055) g.quadraticCurveTo(x + q + w * 0.0015, y - h * (r() < 0.2 ? 0.040 : 0.020) * (0.5 + 0.5 * r()), x + q + w * 0.0055, y + (r() < 0.1 ? h * 0.018 : 0));
        g.stroke();
        x += long + w * 0.012;
      }
    }
  }
  g.globalAlpha = 1;
};

// The country round Biala Podlaska, not to any scale. road: null the land and its names, 0 the way first taken, 1 the right one: light on it, to be added.
const chartOf = (rig, ink, road) => (g, w, h) => {
  g.clearRect(0, 0, w, h);
  const at = (x, y) => [x * w, y * h];
  const line = (pts, wide, css, dash = []) => { g.strokeStyle = css; g.lineWidth = wide * h; g.setLineDash(dash.map((d) => d * h)); g.lineCap = 'round'; g.beginPath(); g.moveTo(...at(...pts[0])); for (let i = 1; i < pts.length - 1; i += 1) g.quadraticCurveTo(...at(...pts[i]), ...at((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)); g.lineTo(...at(...pts.at(-1))); g.stroke(); g.setLineDash([]); };
  const [town, first, right] = [[0.40, 0.42], [0.80, 0.24], [0.66, 0.80]];
  const roads = [[town, [0.52, 0.30], [0.66, 0.36], first], [town, [0.44, 0.60], [0.58, 0.62], right]];
  if (road !== null) {
    for (const [wide, a] of [[0.055, 0.10], [0.030, 0.22], [0.012, 0.9]]) line(roads[road], wide, 'rgba(255, 176, 72, ' + a + ')');
    const [x, y] = at(...[first, right][road]);
    const s = g.createRadialGradient(x, y, 0, x, y, h * 0.10);
    s.addColorStop(0, 'rgba(255, 200, 110, 0.95)');
    s.addColorStop(1, 'rgba(255, 150, 60, 0)');
    g.fillStyle = s;
    g.fillRect(x - h * 0.1, y - h * 0.1, h * 0.2, h * 0.2);
    return;
  }
  const r = rig.seeded(35);
  g.globalAlpha = 0.85;
  line([[0.02, 0.62], [0.16, 0.52], [0.30, 0.50], [0.38, 0.46], [0.52, 0.48], [0.70, 0.52], [0.86, 0.46], [0.99, 0.50]], 0.022, '#37637a');
  line([[0.44, 0.02], [0.46, 0.14], [0.40, 0.26], [0.42, 0.40]], 0.010, '#37637a');
  for (let k = 0; k < 90; k += 1) {                                     // woods and hills
    const [x, y] = at(0.04 + 0.92 * r(), 0.06 + 0.88 * r());
    if ([town, first, right].some(([a, b]) => Math.hypot(x / w - a, y / h - b) < 0.11)) continue;
    g.strokeStyle = k % 3 ? '#3f5a34' : ink;
    g.lineWidth = h * 0.004;
    g.beginPath();
    if (k % 3) { g.moveTo(x, y); g.lineTo(x, y - h * 0.018); g.moveTo(x + h * 0.012, y - h * 0.024); g.arc(x, y - h * 0.026, h * 0.012, 0, 6.29); } else { g.moveTo(x - h * 0.03, y); g.quadraticCurveTo(x, y - h * 0.045, x + h * 0.03, y); }
    g.stroke();
  }
  for (const road_ of roads) line(road_, 0.007, ink, [0.022, 0.016]);
  for (const [[x, y], name, big] of [[town, 'Biała Podlaska', 1.25], [first, 'Horeszówka', 1], [right, 'Korczówka', 1]]) {
    const [px, py] = at(x, y);
    g.fillStyle = '#8e2f20';
    g.fillRect(px - h * 0.014, py - h * 0.014, h * 0.028, h * 0.028);
    if (big > 1) g.fillRect(px - h * 0.006, py - h * 0.05, h * 0.012, h * 0.05);
    g.fillStyle = ink;
    g.font = rig.font('serif', h * 0.058 * big, { italic: true });
    g.textAlign = 'center';
    if (big > 1) g.fillText(name, px - h * 0.16, py - h * 0.075); else g.fillText(name, px, py + h * 0.078);
  }
  g.strokeStyle = '#8e2f20';
  g.lineWidth = h * 0.006;
  g.strokeRect(w * 0.02, h * 0.025, w * 0.96, h * 0.95);
  g.lineWidth = h * 0.002;
  g.strokeRect(w * 0.032, h * 0.040, w * 0.936, h * 0.92);
  g.globalAlpha = 1;
};

// The page through the glass: the village's name, drawn large, and the page's own lines over and under it.
const lensOf = (rig, ink, k) => (g, w, h) => {
  g.clearRect(0, 0, w, h);
  g.save();
  g.beginPath();
  g.arc(w / 2, h / 2, w * 0.495, 0, 6.29);
  g.clip();
  const s = g.createRadialGradient(w * 0.42, h * 0.38, w * 0.05, w / 2, h / 2, w * 0.5);
  s.addColorStop(0, '#f6e8c4');
  s.addColorStop(0.8, '#dcc492');
  s.addColorStop(1, '#7c6238');
  g.fillStyle = s;
  g.fillRect(0, 0, w, h);
  g.fillStyle = ink;
  g.textAlign = 'center';
  g.font = rig.font('serif', h * (k ? 0.185 : 0.165), { italic: true });
  if (!k) g.filter = 'blur(' + (h * 0.006).toFixed(1) + 'px)';
  g.fillText(k ? 'Korczówka' : 'Horeszówka', w / 2, h * 0.56);
  g.filter = 'none';
  g.globalAlpha = 0.55;
  g.font = rig.font('serif', h * 0.12, { italic: true });
  g.fillText('we wsi', w * 0.40, h * 0.32);
  g.fillText('parafii', w * 0.60, h * 0.80);
  g.globalAlpha = 0.5;
  g.strokeStyle = '#ffffff';
  g.lineWidth = w * 0.012;
  g.beginPath();
  g.arc(w / 2, h / 2, w * 0.44, 3.6, 4.6);
  g.stroke();
  g.restore();
};
