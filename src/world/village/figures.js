// The cast: plan.js's slots, each with its register's occupant. A figure comes from its register's file
// (fig-<name>, world-models/town/forecourt.py) sculpted in its clothes, every vertex in the bind frame of the one
// bone it is rigid to, with its bones and the pose it holds. Here it is gathered into one mesh, numbered by
// bone, and moved by turning the bones: one draw call a figure. The bones are plain Object3Ds nobody
// draws; their matrices are the material's vlParts.
//
// A pose is { bone: [rx, ry, rz] } in degrees, about the bone's own head, x first, then y, then z. A figure at
// work has two: the one it holds, and act, the other end of what it does over and over.
//
// What a figure is painted with is its own: each primitive has a ramp of [day, night] colours, each vertex a
// place on it, and a finish (WEAR) the shader gives its grain by: fur that lies down the body, cloth with a
// thread, skin, a wet eye. dress() adds that to the village's material; the rest of its light is the town's.
import { gather, painter, rows } from './batch.js';
import { PARTS, villageMaterial } from './material.js';
import { height } from './ground.js';
import { levelsOf } from './bundle.js';

const TURN = 1.15;                                                    // how far a head turns to a visitor, radians
const NOTICE = 6;                                                     // and from how near
const RAD = Math.PI / 180;
const STEPS = [0.012, 0.03, 0.07];                                    // metres its corners are brought together by, further off
const FROM = [11, 26, 60];                                             // and from how far
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const smooth = (x) => x * x * (3 - 2 * x);

// The poses a beast moves between (cast.py: Q_SIT, Q_STAND, D_ALERT, wing_pose()). waits: the one it keeps
// until it is first called.
const wings = (fold, lift, sweep = 0) => Object.fromEntries([['R', -1], ['L', 1]].flatMap(([side, s]) => [
  ['wing.' + side, [0, s * (-sweep - 50 * fold), s * (lift + 30 * fold)]],
  ['wing-fore.' + side, [0, s * 110 * fold, s * -30 * fold]],
  ['wing-hand.' + side, [0, s * -150 * fold, s * 10 * fold]],
]));
const BEAST = {
  // A dachshund's poses come with it (companions.py puts its paws on the ground): stand, run, sit and lie, and how far each lets it down.
  dog: { neck: ['neck'], tail: ['tail', 'tail2'], stride: 15, waits: 'sit' },
  wyrmling: {
    stand: { ...wings(0.45, 22), neck0: [-14, 0, 0], neck1: [-10, 0, 0], head: [18, 0, 0], tail1: [-8, -16, 0], tail2: [-10, -20, 0], tail3: [-8, -20, 0] },
    sit: { ...wings(0.95, -2), body: [-20, 0, 0], 'hind.L': [-40, 0, 0], 'hind-low.L': [64, 0, 0], 'hind.R': [-40, 0, 0], 'hind-low.R': [64, 0, 0], 'fore.L': [20, 0, 0], 'fore.R': [20, 0, 0], neck0: [6, 0, 0], neck2: [12, 0, 0], head: [20, 0, 0], tail0: [18, 0, 0], tail1: [6, 30, 0], tail2: [0, 34, 0], tail3: [0, 34, 0] },
    run: { ...wings(0.35, 34), neck0: [12, 0, 0], neck1: [6, 0, 0], head: [4, 0, 0], tail1: [-8, 0, 0], tail2: [-4, 0, 0] },
    neck: ['neck0', 'neck2'], tail: ['tail0', 'tail1', 'tail2', 'tail3'], stride: 9, down: { sit: -0.05 }, waits: 'stand',
  },
};

// What a figure's skin is: a number for the shader, how rough, how much it gives light of itself (60 is its own colour).
const WEAR = {
  plain: [50, 0.72], skin: [51, 0.52], nail: [50, 0.30], fur: [52, 0.86], coat: [53, 0.50], longfur: [54, 0.66], hair: [55, 0.58], weave: [56, 0.94], hide: [57, 0.62],
  scale: [58, 0.42], sail: [59, 0.7], eye: [60, 0.10], glow: [60, 0.10, 34], wet: [61, 0.24], metal: [62, 0.34], wood: [50, 0.8], lit: [50, 0.9, 72],
};
const FACE = `
// A person's face, drawn on the skin a pixel at a time by the curves it was sculpted to (world-models/town/polish/faces.py: brow_y(), LID, lips()): the brows
// hair by hair, the lashes, the lips and their seam, blood in the cheeks, stubble, what years leave. Nothing of it is downloaded.
// q: the spot off the head's joint, a grown head's metres; px: a pixel's width there. Gives the skin's relief; fgGloss, how much smoother it is.
uniform vec4 fgHead; uniform float fgHeadPart; uniform vec3 fgAt[4]; uniform vec3 fgHairs;
varying float vFgPart;
float fgGloss = 0.0;
float fgFace(vec3 q, float px, inout vec3 paint) {
  float ew = fgAt[0].x; float wide = fgAt[0].y; float brow = fgAt[0].z; float old = fgAt[1].x; float smile = fgAt[1].y; float beard = fgAt[1].z; float red = fgAt[2].x; float bald = fgAt[2].y; float tall = fgAt[2].z;
  float ax = abs(q.x); float front = smoothstep(0.040, 0.062, q.z); float relief = 0.0;
  float blot = vlNoise(q * 130.0 + 5.0); float fine = vlNoise(q * 420.0);
  float cloud = vlNoise(q * 46.0 + 13.0); float pore = vlNoise(q * 780.0);
  paint *= 1.0 + (0.17 * (blot - 0.5) + 0.16 * (cloud - 0.5)) * vec3(0.55, 1.0, 1.15) + (0.10 * (fine - 0.5)) * fgFade(0.0024, px) - 0.10 * smoothstep(0.60, 0.80, pore) * fgFade(0.0014, px);
  relief += 0.30 * (fine - 0.5) * fgFade(0.0024, px) - 0.22 * smoothstep(0.58, 0.80, pore) * fgFade(0.0014, px);
  vec3 left = fgAt[3];
  // blood: cheeks, the nose's end, ears, chin; and paler over the brow's bone
  vec3 c = (vec3(ax, q.yz) - vec3(0.046 * wide, 0.060, 0.062)) / vec3(0.017, 0.015, 0.022);
  float warm = 0.75 * exp(-dot(c, c)) + 0.85 * exp(-dot(q - vec3(0.0, 0.052, 0.112), q - vec3(0.0, 0.052, 0.112)) / 0.00018) + 0.35 * exp(-dot(q - vec3(0.0, -0.006, 0.090), q - vec3(0.0, -0.006, 0.090)) / 0.00020) + 0.6 * smoothstep(0.080, 0.088, ax) * step(q.z, 0.02);
  paint *= mix(vec3(1.0), vec3(1.03, 0.76, 0.69), clamp(warm * (0.8 + 0.9 * left.y), 0.0, 1.2) * (0.70 + 0.6 * blot));
  paint *= mix(vec3(1.0), vec3(0.80, 0.70, 0.62), left.z * smoothstep(0.60, 0.72, vlNoise(q * 300.0 + 3.0)) * smoothstep(0.044, 0.056, q.y) * smoothstep(0.110, 0.092, q.y) * front * fgFade(0.0034, px));
  // the pale of a brow a hat or the hair keeps the sun from, the darker hollow under each eye
  paint *= 1.0 + 0.07 * smoothstep(0.128, 0.150, q.y) * front;
  vec2 bag = vec2(ax - ew + 0.002, q.y - 0.0765) / vec2(0.0140, 0.0052); paint *= mix(vec3(1.0), vec3(0.82, 0.74, 0.76), (0.45 + 0.4 * old) * exp(-dot(bag, bag)) * front);
  // soot from the forge or dust from the yard: wiped across the brow and the cheek with the back of a hand, thick in the creases
  float smear = smoothstep(0.50, 0.78, vlNoise(vec3(q.x * 30.0 + q.y * 14.0, q.y * 62.0, q.z * 24.0) + 4.0) + 0.16 * (fine - 0.5));
  paint = mix(paint, paint * vec3(0.36, 0.31, 0.30), left.x * 0.72 * smear);
  // stubble, or the shadow a razor leaves; its dots go before a pixel covers one
  float jaw = max(smoothstep(0.050, 0.030, q.y - 0.60 * max(0.0, ax - 0.034)), 0.85 * smoothstep(0.036, 0.018, ax) * smoothstep(0.0460, 0.036, q.y)) * smoothstep(-0.016, 0.016, q.z) * smoothstep(-0.050, -0.022, q.y);
  // the lips
  float w = 0.0252 * wide; float u = clamp(ax / w, 0.0, 1.0);
  float seam = 0.0212 + 0.0052 * smile * u * u - 0.0006 * cos(u * 9.0) * (1.0 - u);
  float top = seam + 0.0076 * (1.0 - pow(u, 1.7)) * (1.0 - 0.16 * exp(-(q.x * q.x) / 0.0000068));
  float low = seam - 0.0094 * (1.0 - pow(u, 2.4));
  float lip = smoothstep(-0.0008, 0.0009, min(top - q.y, q.y - low)) * (1.0 - smoothstep(0.93, 1.02, ax / w)) * front;
  float dots = mix(0.5, smoothstep(0.45, 0.70, vlNoise(q * 950.0)), fgFade(0.0011, px));
  paint *= mix(vec3(1.0), vec3(0.55, 0.57, 0.62), jaw * (1.0 - lip) * beard * (0.45 + 0.75 * dots));
  float cracks = vlNoise(vec3(q.x / 0.0010, q.y / 0.0075, 2.0)) - 0.5;
  paint *= mix(vec3(1.0), (q.y > seam ? vec3(0.80, 0.47, 0.44) : vec3(0.95, 0.60, 0.56)) * (1.0 + 0.22 * cracks * fgFade(0.0020, px)), lip * red);
  relief += lip * cracks * 0.22 * fgFade(0.0020, px);
  paint *= 1.0 - 0.72 * (1.0 - smoothstep(0.0002, 0.0013, abs(q.y - seam))) * (1.0 - smoothstep(0.97, 1.06, ax / w)) * front;
  fgGloss += 0.16 * lip + 0.10 * exp(-dot(q - vec3(0.0, 0.052, 0.112), q - vec3(0.0, 0.052, 0.112)) / 0.00020) + 0.07 * smoothstep(0.118, 0.140, q.y) * front + 0.10 * bald * smoothstep(0.150, 0.175, q.y);
  // the eyes: a line of lashes on the upper lid, a thin one under, the lid itself darker and a little red, the fold over it
  float e = (ax - ew) / 0.0146; float y = q.y - 0.0880 - 0.0014 * e; float open_ = clamp(1.0 - pow(abs(e), 2.3), 0.0, 1.0);
  float up = y - 0.0046 * tall * open_; float dn = -y - 0.0037 * open_; float by = (1.0 - smoothstep(1.00, 1.16, abs(e))) * front;
  paint *= mix(vec3(1.0), vec3(0.86, 0.72, 0.70), by * (smoothstep(0.0085, 0.0010, up) * step(0.0, up) + 0.7 * smoothstep(0.0060, 0.0008, dn) * step(0.0, dn)));
  paint = mix(paint, vec3(0.022, 0.013, 0.010), by * 0.92 * (1.0 - smoothstep(0.0006, 0.0017, abs(up - 0.0004))));
  paint = mix(paint, paint * vec3(0.40, 0.28, 0.26), by * 0.75 * (1.0 - smoothstep(0.0003, 0.0011, abs(dn - 0.0003))));
  paint *= 1.0 - 0.30 * by * (1.0 - smoothstep(0.0003, 0.0014, abs(up - 0.0056 + 0.0020 * e * e)));
  // the brows
  float t = (ax - 0.0090) / (0.0435 * wide); float tc = clamp(t, 0.0, 1.0);
  float over = q.y - (0.1040 + 0.0076 * sin(2.2 * tc) - 0.0070 * tc * tc * tc);
  vec2 way = normalize(vec2(0.50 + 0.70 * tc, 0.62 - 0.90 * tc)); vec2 at = vec2(ax - 0.030, over);
  float hair = vlNoise(vec3(dot(at, vec2(-way.y, way.x)) / 0.00062, dot(at, way) / 0.0060, q.x > 0.0 ? 3.0 : 11.0));
  hair = mix(0.5, hair, fgFade(0.0013, px));
  float thick = 0.0060 * brow * (1.0 - 0.55 * tc);
  float line = (1.0 - smoothstep(thick * 0.50, thick * 1.25, abs(over) + (hair - 0.5) * thick * 1.3)) * smoothstep(-0.07, 0.10, t) * (1.0 - smoothstep(0.90, 1.05, t)) * front;
  paint = mix(paint, fgHairs * (0.55 + 0.9 * hair), line * (0.93 - 0.25 * old));
  relief += line * (hair - 0.5) * 0.9;
  // years: lines over the brow, at the eyes' corners, spots
  float lines = pow(0.5 + 0.5 * sin((q.y + 0.0016 * vlNoise(vec3(q.x * 55.0, q.y * 60.0, 1.0))) * 640.0), 5.0) * smoothstep(0.119, 0.124, q.y) * smoothstep(0.158, 0.146, q.y) * smoothstep(0.052, 0.034, ax) * front;
  vec2 feet = vec2(ax - ew - 0.0150, q.y - 0.0870); float far_ = length(feet);
  float crow = pow(0.5 + 0.5 * cos(atan(feet.y, max(feet.x, 1e-4)) * 8.0 + 0.4), 5.0) * smoothstep(0.0030, 0.0060, far_) * smoothstep(0.0170, 0.0100, far_) * step(0.0, feet.x);
  relief -= old * (0.75 * lines + 0.22 * crow); paint *= 1.0 - old * (0.13 * lines + 0.03 * crow);
  paint *= mix(vec3(1.0), vec3(0.90, 0.84, 0.80), old * smoothstep(0.62, 0.86, vlNoise(q * 62.0 + 21.0)) * smoothstep(0.110, 0.140, q.y));
  return relief;
}
// Hair from the crown out and down, and a beard straight down: strands across the way they lie.
vec2 fgStrands(vec3 q, float px, out vec3 lie) {
  vec3 d = q - vec3(0.006, 0.206, -0.052);
  bool chin = q.y < 0.076 && q.z > 0.004;
  lie = normalize(chin ? vec3(-3.0 * q.x, -1.0, 0.2) : normalize(d) + vec3(0.0, -0.35, 0.10));
  float round_ = atan(d.x, d.z + 0.0001); float fall = length(d);
  vec3 s = chin ? vec3(q.x / 0.0019 + q.y * 60.0, q.y / 0.0130, q.z / 0.0032) : vec3(round_ * 38.0, fall / 0.0130, length(q - vec3(0.0, 0.1, -0.02)) / 0.0040);
  float a = vlNoise(s) - 0.5; float b = vlNoise(s * vec3(0.31, 0.6, 0.4) + 7.0) - 0.5;
  return vec2(a * fgFade(0.0026, px), b * fgFade(0.0075, px));
}`;
const GRAIN = `
varying vec3 vFg; varying vec3 vFgN;
float fgFade(float each, float px) { return 1.0 - smoothstep(0.22, 0.85, px / each); }       // a pattern goes before a pixel covers one of it
// Hair: noise drawn out along the way it lies.
float fgHair(vec3 p, vec3 lie, float each, float px) {     // lie is one way for a whole coat: turned with the surface, the lines broke up into dots
  vec3 f = normalize(lie);
  vec3 q = p - f * dot(p, f) * 0.94;
  return (vlNoise(q / each) - 0.5) * fgFade(each, px) + 0.6 * (vlNoise(q / (each * 0.42) + 9.0) - 0.5) * fgFade(each * 0.42, px);
}
float fgCells(vec3 p) {                                              // scales: how near the edge of its cell a spot is
  vec3 i = floor(p); float a = 9.0; float b = 9.0;
  for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) for (int z = -1; z < 2; z++) {
    vec3 c = i + vec3(x, y, z);
    vec3 d = c + 0.5 + 0.80 * (vec3(vlHash(c), vlHash(c + 31.0), vlHash(c + 57.0)) - 0.5) - p;
    float l = dot(d, d);
    if (l < a) { b = a; a = l; } else if (l < b) b = l;
  }
  return sqrt(b) - sqrt(a);
}
// The relief of a spot, in millimetres or so, and how much lighter or darker its paint is for it.
vec2 fgRelief(float kind, vec3 p, vec3 n, float px) {
  if (kind == 51.0) { float h = 0.10 * (vlNoise(p * 620.0) - 0.5) * fgFade(0.0016, px) + 0.25 * (vlNoise(p * 95.0) - 0.5) * fgFade(0.010, px); return vec2(h, 0.35 * h); }
  if (kind == 52.0) {                                                 // hairs, and the clumps they lie in
    float h = fgHair(p, vec3(0.0, -1.0, -0.45), 0.0052, px);
    float c = fgHair(p + 3.0, vec3(0.0, -1.0, -0.45), 0.017, px);
    return vec2(h + 3.0 * c, 0.62 * h + 0.36 * c);
  }
  if (kind == 53.0) { float h = fgHair(p, vec3(0.0, -0.32, -1.0), 0.0034, px); float b = vlNoise(p * 55.0) - 0.5; return vec2(0.55 * h + 0.5 * b, 0.24 * h + 0.16 * b); }      // short and close: a sheen that breaks over the muscle
  if (kind == 54.0) { float h = fgHair(p, vec3(0.0, -0.80, -0.75), 0.0085, px); return vec2(1.9 * h, 0.90 * h); }
  if (kind == 55.0) { float h = fgHair(p, vec3(0.0, -1.0, 0.35), 0.0056, px); return vec2(1.5 * h, 0.85 * h); }
  if (kind == 56.0) {                                                 // a thread, and the small folds between those that are modelled
    float turn = n.x * n.x / max(n.x * n.x + n.z * n.z, 0.001);        // the warp hangs, the weft goes round: across it is x before and behind, z at the sides
    float over = mix(sin(p.x * 2620.0), sin(p.z * 2620.0), turn) * sin(p.y * 2620.0) * fgFade(0.0024, px);
    float slub = (1.20 * mix(vlNoise(vec3(p.x * 480.0, p.y * 110.0, 3.0)), vlNoise(vec3(p.z * 480.0, p.y * 110.0, 5.0)), turn) + 0.55 * mix(vlNoise(vec3(p.x * 150.0, p.y * 480.0, 7.0)), vlNoise(vec3(p.z * 150.0, p.y * 480.0, 9.0)), turn) - 0.875) * fgFade(0.0028, px);      // thick and thin places of the yarn, the weft's fainter: at a metre it read as scan lines
    float w = vlNoise(p * vec3(26.0, 5.0, 26.0) + 2.2 * vlNoise(p * 7.0));
    float fold = exp(-22.0 * (w - 0.5) * (w - 0.5));                    // a round crest: a crease here drew a leaf with a hard edge in the sun
    fold *= fgFade(0.05, px);
    float worn = vlNoise(p * 9.0) + 0.5 * vlNoise(p * 31.0) - 0.75;    // washed and faded, never evenly
    float mud = smoothstep(0.62, 0.10, p.y) * smoothstep(0.35, 0.75, vlNoise(p * vec3(14.0, 6.0, 14.0)) + 0.3 * smoothstep(0.30, 0.12, p.y));
    return vec2(0.035 * over + 0.13 * slub + 2.0 * fold, 0.034 * over + 0.12 * slub + 0.09 * (fold - 0.45) + 0.09 * worn - 0.26 * mud);
  }
  if (kind == 57.0) {                                                 // hide: pores, the wrinkles between them, and where it is rubbed pale
    float pore = (vlNoise(p * 420.0) - 0.5) * fgFade(0.0024, px);
    float crack = (smoothstep(0.0, 0.22, fgCells(p * vec3(150.0, 110.0, 150.0) + 1.5 * vlNoise(p * 40.0))) - 0.8) * fgFade(0.007, px);
    float rub = smoothstep(0.52, 0.80, vlNoise(p * 19.0) * 0.6 + vlNoise(p * vec3(75.0, 40.0, 75.0)) * 0.4);
    return vec2(0.30 * pore + 0.13 * crack + 0.8 * (vlNoise(p * 28.0) - 0.5), 0.16 * pore + 0.030 * crack + 0.38 * (vlNoise(p * 28.0) - 0.5) + 0.45 * rub);
  }
  if (kind == 58.0) { float h = (smoothstep(0.02, 0.34, fgCells(p / 0.0085)) - 0.7) * fgFade(0.0085, px); return vec2(0.8 * h, 0.36 * h); }      // the grain between the plates that are laid
  if (kind == 59.0) {                                                  // thin skin: veins that branch, and the slack of it between them
    float a = abs(vlNoise(p * 34.0 + 0.6 * vlNoise(p * 90.0)) - 0.5);
    float v = 1.0 - smoothstep(0.0, 0.10, a);
    float s = vlNoise(p * vec3(60.0, 60.0, 18.0)) - 0.5;
    v *= fgFade(0.010, px); s *= fgFade(0.016, px);
    return vec2(0.14 * v + 0.6 * s, 0.34 * s - 0.24 * v * v);
  }
  return vec2(0.0);
}` + FACE;

const need = (source, find, put) => {
  if (!source.includes(find)) throw new Error('village/figures.js: the material no longer has ' + JSON.stringify(find));
  return source.replace(find, () => put);
};
// face: what the figure's file says of its face (faces.py, card()), if it has one; head: the number of its head's bone.
function dress(material, { rig, mode }, face, head) {
  const [at, hair] = face ? [face.at, rig.color(mode === 'day' ? face.hair[0][0] : face.hair[0][1])] : [Array(12).fill(0), { r: 0, g: 0, b: 0 }];
  const own = { fgHead: { value: face?.head ?? [0, 0, 0, 0] }, fgHeadPart: { value: head }, fgAt: { value: at }, fgHairs: { value: [hair.r, hair.g, hair.b] } };
  const base = material.onBeforeCompile;
  material.customProgramCacheKey = () => 'village-figure-2';
  material.onBeforeCompile = (shader, renderer) => {
    base(shader, renderer);
    Object.assign(shader.uniforms, own);
    shader.vertexShader = need(need(shader.vertexShader, 'attribute float vlPart;', 'attribute float vlPart;\nvarying vec3 vFg; varying vec3 vFgN; varying float vFgPart;'), 'vVl = vlAux;', 'vVl = vlAux;\nvFg = position; vFgN = normal; vFgPart = vlPart;');
    let f = need(shader.fragmentShader, 'uniform highp sampler2DShadow vlShadow;', GRAIN + '\nuniform highp sampler2DShadow vlShadow;');
    f = need(f, 'vec3 vlPaint = diffuseColor.rgb;', `float fgKind = floor(vVl.z + 0.5);
float fgPx = length(fwidth(vFg));
vec2 fgUp = fgRelief(fgKind, vFg, normalize(vFgN), fgPx);
vec3 fgLie = vec3(0.0, -1.0, 0.0); float fgSheen = 0.0;
if (fgHead.w > 0.0 && abs(vFgPart - fgHeadPart) < 0.5) {
  vec3 q = (vFg - fgHead.xyz) / fgHead.w; float px = fgPx / fgHead.w;
  if (fgKind == 51.0) fgUp = vec2(fgUp.x + fgFace(q, px, diffuseColor.rgb), fgUp.y);
  else if (fgKind == 60.0) diffuseColor.rgb *= mix(1.0, 0.42, smoothstep(-0.0020, 0.0048, q.y - 0.0880)) * mix(1.0, 0.72, smoothstep(0.0070, 0.0140, abs(abs(q.x) - fgAt[0].x)));      // the upper lid's shade on the ball
  else if (fgKind == 55.0) { vec2 s = fgStrands(q, px, fgLie); fgUp = vec2(0.9 * s.x + 0.9 * s.y, 1.25 * s.x + 0.70 * s.y); fgSheen = max(0.0, 1.0 + 2.6 * s.x); }
}
diffuseColor.rgb *= max(0.25, 1.0 + fgUp.y);
vec3 vlPaint = diffuseColor.rgb;`);
    f = need(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{
  float h = fgUp.x * 0.0011;
  vec3 sx = dFdx(-vViewPosition); vec3 sy = dFdy(-vViewPosition);
  vec3 r1 = cross(sy, normal); vec3 r2 = cross(normal, sx);
  float det = dot(sx, r1);
  normal = normalize(abs(det) * normal - sign(det) * (dFdx(h) * r1 + dFdy(h) * r2));
}`);
    f = need(f, 'float roughnessFactor = vVl.x / 255.0;', 'float roughnessFactor = clamp(vVl.x / 255.0 - fgGloss, 0.08, 1.0);');
    f = need(f, '#include <aomap_fragment>', `#include <aomap_fragment>
{
  float edge = 1.0 - abs(dot(normal, normalize(vViewPosition)));       // a normal that leans past the edge is as near it as one that does not: taken as none, it had the whole of the light in teeth
  if (fgKind == 55.0 && fgSheen > 0.0) reflectedLight.directSpecular *= 0.8 * fgSheen;                 // the ring of light on combed hair, broken by its strands
  if (fgKind == 52.0 || fgKind == 54.0 || fgKind == 56.0) reflectedLight.directSpecular *= 0.2;        // by the forge black fur shone white
  vec3 lit = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
  // Fur and wool catch the light along their edge; blood shows through skin where it turns away.
  if (fgKind >= 52.0 && fgKind <= 56.0) reflectedLight.indirectDiffuse += lit * edge * edge * edge * (fgKind == 53.0 ? 0.25 : fgKind == 56.0 ? 0.6 : 0.4);
  else if (fgKind == 51.0) reflectedLight.indirectDiffuse += lit * vec3(0.30, 0.05, 0.02) * edge * edge + diffuseColor.rgb * vec3(0.030, 0.010, 0.006);
  else if (fgKind == 60.0 || fgKind == 61.0) {                       // a window's worth of sky in a wet eye, wherever the sun is
    vec3 r = reflect(-normalize(vViewPosition), normal);
    float w = pow(max(dot(r, normalize(vec3(-0.42, 0.62, 0.66))), 0.0), fgKind == 60.0 ? 420.0 : 26.0);
    reflectedLight.directSpecular += vec3(fgKind == 60.0 ? 1.5 : 0.22) * w;
  }
}`);
    shader.fragmentShader = f;
  };
  return material;
}

// A figure's vertices are stored as steps from one to the next (export_site.py, STEPS): turned back, once, in place.
function unpack(source) {
  if (source.userData.unpacked) return;
  source.userData.unpacked = true;
  source.traverse((o) => {
    const { grain, twist, planes } = o.geometry?.userData ?? {};
    if (!grain) return;
    for (const [name, times] of [['position', grain], ['normal', twist], ['color', 1]]) {
      const attribute = o.geometry.attributes[name];
      if (planes) rows(attribute, false);                             // its bytes were column by column (planes())
      const a = attribute.isInterleavedBufferAttribute ? attribute.data.array : attribute.array;
      const wide = attribute.isInterleavedBufferAttribute ? attribute.data.stride : attribute.itemSize;
      const mask = a.BYTES_PER_ELEMENT === 2 ? 0xffff : 0xff;
      const half = (mask + 1) / 2;
      const at = new Array(attribute.itemSize).fill(0);
      for (let i = 0; i < a.length; i += wide) {
        for (let k = 0; k < at.length; k += 1) {
          const v = a[i + k] & mask;
          at[k] = (at[k] + ((v & 1) ? -((v + 1) >> 1) : v >> 1)) & mask;
          a[i + k] = (name !== 'color' && at[k] >= half ? at[k] - mask - 1 : at[k]) * times;
        }
      }
    }
  });
}

// source: the figure's node in its file (index.js), or a stand-in's.
export async function makeFigure(ctx, actor, uniforms, source, pace = async () => {}) {
  const { THREE, mode, rig } = ctx;
  const who = actor[mode];
  if (who.kind === 'nobody') return nobody(THREE, actor);
  const { bones, pose: held, lift = 0, act = {}, poses = null, calm = 1 } = source.userData;      // calm: how much of its head it gives a visitor
  if (bones.length > PARTS) throw new Error('village: ' + who.figure + ' has ' + bones.length + ' bones, the material turns ' + PARTS);

  const paint = painter(ctx);
  const mass = gather(ctx);
  unpack(source);
  await pace();
  source.updateMatrixWorld(true);
  const ramps = [];                                                  // a primitive's colours, and each of its vertices' place on them
  source.traverse((o) => {
    if (!o.isMesh) return;
    const { ramp, finish } = o.geometry.userData;
    if (!ramp) return void mass.add(o, o.matrixWorld, paint(o.userData.paint));      // a stand-in's
    const [kind, rough, light = 0] = WEAR[finish];
    const { color, position, normal } = o.geometry.attributes;
    const plain = { itemSize: 4, getX: (i) => color.getX(i), getY: (i) => color.getY(i), getZ: () => 128 / 255, getW: (i) => color.getW(i) };
    mass.add({ geometry: { attributes: { position, normal, color: plain }, index: o.geometry.index } }, o.matrixWorld, { color: { r: 1, g: 1, b: 1 }, rough: Math.round(rough * 255), light, finish: kind });
    ramps.push({ at: color, stops: ramp.map((c) => rig.color(c[mode === 'day' ? 0 : 1])) });
  });
  const turns = new Float32Array(PARTS * 16);
  const geometry = mass.build();
  await pace();
  let done = 0;
  for (const { at, stops } of ramps) {
    const c = geometry.attributes.color.array;
    for (let i = 0; i < at.count; i += 1, done += 1) {
      const k = at.getZ(i) * (stops.length - 1);
      const a = stops[Math.min(stops.length - 1, Math.floor(k))];
      const b = stops[Math.min(stops.length - 1, Math.floor(k) + 1)];
      for (const [j, key] of ['r', 'g', 'b'].entries()) c[done * 3 + j] *= a[key] + (b[key] - a[key]) * (k % 1);
    }
  }
  const mesh = new THREE.Mesh(geometry, dress(villageMaterial(ctx, mode, uniforms, { parts: turns }), ctx, source.userData.face, bones.findIndex(([name]) => name === 'head')));
  mesh.name = 'actor-' + actor.id;

  const root = new THREE.Group();
  const rest = new Map();
  const joints = bones.map(([name, parent, head]) => {
    const o = new THREE.Object3D();
    const from = parent < 0 ? [0, 0, 0] : bones[parent][2];
    o.position.set(head[0] - from[0], head[1] - from[1], head[2] - from[2]);
    rest.set(name, { o, y: o.position.y, base: held[name] ?? [0, 0, 0] });
    return { o, parent, back: new THREE.Matrix4().makeTranslation(-head[0], -head[1], -head[2]) };
  });
  for (const { o, parent } of joints) (parent < 0 ? root : joints[parent].o).add(o);
  const trunk = bones.find(([, parent]) => parent < 0)[0];
  const skin = new THREE.Matrix4();
  function settle() {
    root.updateMatrixWorld(true);
    joints.forEach(({ o, back }, i) => skin.multiplyMatrices(o.matrixWorld, back).toArray(turns, i * 16));
  }

  const [x, z] = actor.at;
  const yaw = Math.atan2(actor.faces[0] - x, actor.faces[1] - z);
  mesh.position.set(x, height(x, z), z);
  mesh.rotation.y = yaw;
  const euler = new THREE.Euler();
  // A bone at a pose's angles (degrees), and over them a turn of its own (radians).
  const turn = (name, base = null, dx = 0, dy = 0, dz = 0) => {
    const r = rest.get(name);
    if (!r) return;
    const b = base ?? r.base;
    r.o.quaternion.setFromEuler(euler.set(b[0] * RAD + dx, b[1] * RAD + dy, b[2] * RAD + dz, 'ZYX'));
  };
  const raise = (y) => { const r = rest.get(trunk); r.o.position.y = r.y + y; };
  const between = (a, b, k) => [0, 1, 2].map((i) => (a?.[i] ?? 0) + ((b?.[i] ?? 0) - (a?.[i] ?? 0)) * k);
  const phase = (x * 7.3 + z * 3.1) % 6.283;
  const look = { yaw: 0, pitch: 0, on: 0 };

  // How tall it stands in its pose, and how high its head is.
  for (const name of rest.keys()) turn(name);
  raise(lift);
  settle();
  const { position, vlPart } = geometry.attributes;
  const v = new THREE.Vector3();
  let top = 0;
  for (let i = 0; i < position.count; i += 1) top = Math.max(top, v.fromBufferAttribute(position, i).applyMatrix4(skin.fromArray(turns, vlPart.getX(i) * 16)).y);
  const headY = v.setFromMatrixPosition(rest.get('head')?.o.matrixWorld ?? root.matrixWorld).y;
  const beastly = who.kind in BEAST;
  const box = { h: top, r: beastly ? 0.24 : actor.pose === 'sit' ? 0.31 : 0.27 };
  geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, top * 0.5, 0), top * 0.5 + 0.9);
  await pace();
  const levels = levelsOf(ctx, geometry, STEPS);
  await pace();
  const around_ = new THREE.Box3();
  const span = new THREE.Vector3(1.2, top, 1.2);
  const mid = new THREE.Vector3();

  // The head toward the visitor (eye { x, y, z }), or back to what the figure does.
  function regard(eye, facing, up, dt, reach) {
    let ty = 0;
    let tp = 0;
    let on = 0;
    if (eye) {
      const dx = eye.x - mesh.position.x;
      const dz = eye.z - mesh.position.z;
      const d = Math.hypot(dx, dz);
      const to = wrap(Math.atan2(dx, dz) - facing);
      if (d < reach && Math.abs(to) < 2.3) {
        ty = clamp(to, -TURN, TURN);
        tp = clamp(-Math.atan2(eye.y - (mesh.position.y + up), d), -0.6, 0.5);
        on = 1;
      }
    }
    const k = 1 - Math.exp(-dt / 0.22);
    look.yaw += (ty - look.yaw) * k;
    look.pitch += (tp - look.pitch) * k;
    look.on += (on - look.on) * k;
  }

  function people(t, dt, eye) {
    const s = t + phase;
    const breath = Math.sin(s * 1.5);
    const sway = Math.sin(s * 0.43);
    regard(eye, yaw, headY, dt, NOTICE);
    const on = look.on * calm;
    const p = (name) => rest.get(name)?.base ?? [0, 0, 0];
    // How far it is toward the other end of its work.
    let k = 0;
    if (actor.pose === 'strike') {
      const beat = (s / 1.9) % 1;                                    // up slowly, a held breath, down fast, a rest on the iron
      k = 1 - (beat < 0.5 ? smooth(beat / 0.5) : beat < 0.62 ? 1 : beat < 0.7 ? 1 - ((beat - 0.62) / 0.08) ** 2 : 0);
    } else if (actor.pose === 'hold') k = 0.5 - 0.5 * Math.cos(s * 2.1);                    // the bellows
    else k = smooth(clamp(Math.sin(s * (actor.pose === 'point' ? 0.9 : 0.6)) * 3 - 1.6, 0, 1));   // a counter put down, a finger on the sum, a hand opened
    const now = (name) => (act[name] ? between(p(name), act[name], k) : p(name));
    const spine = now('spine');
    const chest = now('chest');
    raise(lift);
    turn('spine', spine, 0, 0.02 * sway, 0.008 * sway);
    turn('chest', chest, 0.010 * breath, 0, 0);                      // its hands are on what it works at: only the neck and the head turn to a visitor
    turn('neck', null, 0, 0.32 * calm * look.yaw, 0);
    // Looking up from the work: the pose's own tilt of the head and the back is given back.
    const h = p('head');
    turn('head', [h[0] * (1 - on), h[1] * (1 - on), h[2]], (look.pitch - (spine[0] + chest[0]) * RAD) * on + 0.015 * breath, calm * look.yaw * 0.62 - (spine[1] + chest[1]) * RAD * on + 0.05 * calm * sway, 0.03 * Math.sin(s * 0.31));
    for (const side of ['L', 'R']) {
      turn('upperarm.' + side, now('upperarm.' + side), (side === 'L' ? 0.008 : -0.008) * breath);
      turn('forearm.' + side, now('forearm.' + side));
      turn('hand.' + side, now('hand.' + side));
    }
    turn('tail', null, 0, 0.2 * Math.sin(s * 1.1), 0);
    turn('tail2', null, 0, 0.28 * Math.sin(s * 1.1 - 0.7), 0);
  }

  // The companion, as companion.js has it: { x, z, yaw, speed, gait, mode, look }, its friends each with a rest of their own.
  const kin = { ...BEAST[who.kind], ...poses };
  const bends = [...new Set(['stand', 'run', 'sit', 'lie'].flatMap((name) => Object.keys(kin[name] ?? {})))];
  let down = null;                                                   // how far into each rest it is
  let fast = 0;
  let step = 0;
  const ears = { swing: 0, speed: 0 };
  function beast(t, dt, eye, whole) {
    const at = actor.friend === undefined ? whole : whole.friends[actor.friend];
    const s = t + phase;
    const ease = 1 - Math.exp(-dt / 0.14);
    const moving = at.speed > 0.05;
    const rest = moving ? null : at.rest ?? (at.mode === 'sit' || (at.mode === 'home' && kin.waits === 'sit') ? 'sit' : null);
    const to = { sit: rest === 'sit' ? 1 : 0, lie: rest === 'lie' && kin.lie ? 1 : 0 };
    down ??= { ...to };
    for (const name of ['sit', 'lie']) down[name] += (to[name] - down[name]) * (moving ? ease : 1 - Math.exp(-dt / 0.22));
    fast += ((moving ? clamp(0.25 + at.speed / 8, 0, 1) : 0) - fast) * ease;
    step += Math.min(at.speed * kin.stride * (1 - 0.55 * fast), 21) * dt;     // no leg goes round faster than an eye can follow
    const small = who.kind === 'dog';
    const swing = moving ? (small ? 0.42 : 0.3) + 0.4 * clamp(at.speed / 6, 0, 1) : 0;
    const bound = small ? smooth(clamp((fast - 0.55) / 0.35, 0, 1)) : 0;                   // from a trot into a gallop: both fore, then both hind
    mesh.position.set(at.x, height(at.x, at.z) + (moving ? Math.abs(Math.sin(step)) * (small ? 0.012 + 0.05 * bound : 0.03) * (1 + fast) : 0), at.z);
    mesh.rotation.y = at.yaw;
    regard(at.look ? eye : null, at.yaw, headY, dt, 9);
    raise((kin.down?.sit ?? 0) * down.sit + (kin.down?.lie ?? 0) * down.lie);
    const now = {};
    for (const name of bends) now[name] = between(between(between(kin.stand[name], kin.run[name], fast), kin.sit[name], down.sit), kin.lie?.[name], down.lie);
    const p = (name) => now[name] ?? [0, 0, 0];
    const breath = Math.sin(s * (small ? 2.6 : 1.4));
    turn('body', p('body'), 0.04 * fast * Math.sin(step * 2) + 0.16 * bound * Math.sin(step));
    turn('chest', p('chest'), 0.008 * breath - 0.22 * bound * Math.sin(step + 0.5), small ? 0.05 * fast * Math.sin(step) * (1 - bound) : 0);
    for (const [end, side, way] of [['fore', 'L', 1], ['hind', 'R', 1], ['fore', 'R', -1], ['hind', 'L', -1]]) {
      const beat = step * 1 + (way < 0 ? Math.PI * (1 - bound) : 0) + (end === 'hind' ? bound * 2.4 : 0) + (side === 'R' ? 0.35 * bound : 0);
      turn(end + '.' + side, p(end + '.' + side), swing * Math.sin(beat));
      turn(end + '-low.' + side, p(end + '-low.' + side), swing * 0.9 * Math.max(0, Math.cos(beat)) * (end === 'fore' ? 1 : -0.6));
      turn(end + '-paw.' + side, p(end + '-paw.' + side), swing * 0.5 * Math.max(0, Math.cos(beat)));
    }
    const wag = at.look ? 1 : at.rest === 'lie' ? 0.12 : 0.35;
    kin.tail.forEach((name, i) => turn(name, p(name), 0, wag * ((small ? 0.62 : 0.36) / kin.tail.length ** 0.4) * Math.sin(s * (at.look && small ? 11 : 2.2) - i * 0.6), 0));
    const share = 0.55 / kin.neck.length;
    for (const name of ['neck0', 'neck1', 'neck2', 'neck3', 'neck']) turn(name, p(name), kin.neck.includes(name) ? look.pitch * share * 0.8 + 0.02 * Math.sin(s * 1.3) + (at.sniff ?? 0) * 0.9 : 0, kin.neck.includes(name) ? look.yaw * share : 0);
    const tilt = small && at.look ? 0.20 * smooth(clamp(Math.sin(s * 0.7) * 3 - 1.7, 0, 1)) * (phase > 3 ? 1 : -1) : 0;    // the head to one side, at being spoken to
    turn('head', p('head'), look.pitch * 0.5 + (at.sniff ?? 0) * 0.35, look.yaw * 0.45, 0.05 * Math.sin(s * 0.5) + tilt);
    turn('jaw', [at.look && !small ? 5 : 0, 0, 0], small ? (0.03 + 0.20 * fast) * (0.6 + 0.4 * Math.sin(s * 9)) : at.look ? 0.05 * (1 + Math.sin(s * 3)) : 0);
    // Ears hang by their roots: they lag what the head does.
    const pull = 0.35 * fast + 0.40 * bound * Math.sin(step + 1.9) + tilt * 0.8 + (at.sniff ?? 0) * -0.7;
    ears.speed += ((pull - ears.swing) * 90 - ears.speed * 9) * Math.min(dt, 0.04);
    ears.swing += ears.speed * Math.min(dt, 0.04);
    turn('ear.L', p('ear.L'), -look.pitch * 0.4, 0, clamp(ears.swing, -0.3, 1.1) * 0.8);
    turn('ear.R', p('ear.R'), -look.pitch * 0.4, 0, -clamp(ears.swing, -0.3, 1.1) * 0.8);
    const beat = fast * 0.42 * Math.sin(step * 1.2) + 0.035 * Math.sin(s * 1.4);
    turn('wing.L', p('wing.L'), 0, 0, beat);
    turn('wing.R', p('wing.R'), 0, 0, -beat);
    for (const name of ['wing-fore.L', 'wing-fore.R', 'wing-hand.L', 'wing-hand.R']) turn(name, p(name));
  }

  function update(t, dt, eye, at = null) {
    if (at) beast(t, dt, eye, at);
    else people(t, dt, eye);
    settle();
  }
  // What an eye sees of it: nothing behind a house, and from further off fewer corners.
  const around = () => around_.setFromCenterAndSize(mid.copy(mesh.position).setY(mesh.position.y + top / 2), span);
  function show(eye, hidden) {
    mesh.visible = !hidden && !this.away;
    const far = mesh.position.distanceTo(eye);
    geometry.setDrawRange(...levels[FROM.filter((d) => far > d).length]);
  }
  // It as it stands now, in the town's axes, for a bundle to draw from far off (bundle.js KIND.away): [{ geometry, paint, dyed }], one for each strength
  // its parts shine at.
  function likeness() {
    mesh.updateMatrixWorld(true);
    const { normal, color, vlAux } = geometry.attributes;
    const [from, count] = levels.at(-1);
    const by = new Map();
    for (let i = from; i < from + count; i += 3) {
      const light = vlAux.getY(geometry.index.getX(i));
      if (!by.has(light)) by.set(light, []);
      by.get(light).push(geometry.index.getX(i), geometry.index.getX(i + 1), geometry.index.getX(i + 2));
    }
    return [...by].map(([light, list]) => {
      const used = [...new Set(list)];
      const at = new Map(used.map((i, k) => [i, k]));
      const [P, N, dyed] = [0, 1, 2].map(() => new Float32Array(used.length * 3));
      used.forEach((i, k) => {
        skin.fromArray(turns, vlPart.getX(i) * 16).premultiply(mesh.matrixWorld);
        v.fromBufferAttribute(position, i).applyMatrix4(skin).toArray(P, k * 3);
        v.fromBufferAttribute(normal, i).transformDirection(skin).toArray(N, k * 3);
        dyed.set([color.getX(i), color.getY(i), color.getZ(i)], k * 3);
      });
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(P, 3));
      g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
      g.setIndex(list.map((i) => at.get(i)));
      return { geometry: g, dyed, paint: { color: { r: 1, g: 1, b: 1 }, rough: 205, light, finish: 0 } };
    });
  }
  return { id: actor.id, actor, mesh, box, away: false, around, show, likeness, update, dispose: () => root.clear() };
}

// A place nobody has in this register: the dachshund's friends after hours, when the wyrmling comes alone.
function nobody(THREE, actor) {
  const mesh = new THREE.Mesh(new THREE.BufferGeometry().setIndex([]));
  mesh.name = 'actor-' + actor.id;
  mesh.visible = false;
  mesh.position.y = -1e3;
  mesh.geometry.boundingSphere = new THREE.Sphere();
  return { id: actor.id, actor, mesh, box: { h: 0, r: 0 }, update: () => {}, dispose: () => { mesh.geometry.dispose(); mesh.material.dispose(); } };
}
