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
import { height, makeGround } from './ground.js';
import { levelsOf } from './bundle.js';
import { glances } from './reads.js';

const TURN = 1.15;                                                    // how far a head turns to a visitor, radians
const NOTICE = [4.5, 6.5];                                             // and from how near: each has their own, and how long they take to (heeds())
const READS = new Set(['reader']);                                     // who has a book before them, and looks up from it only now and then (reads.js)
const LOOKERS = new WeakMap();                                        // a village's: who might look at the visitor, how near each is, and when the last of them began to
const RAD = Math.PI / 180;
const FEET = 16;                                                       // how far off the soft shade under a pigeon is still told
// Everybody's body has fewer corners the smaller it is on the screen, by one rule: corners nearer to each other than a step, in metres, are one from where that step is FINE of
// its distance, 3 pixels of a page 900 high. The dogs, who come close, keep finer ones (levelsOf()).
const FINE = 0.004;
const LEAN = [0.012, 0.02, 0.035, 0.06, 0.1];
const DOG = { steps: [0.012, 0.03, 0.07], from: [11, 26, 60] };
const CROWD = { still: 15, small: 20, gone: 55 };                       // those nobody asks. still: from where their likeness stands for them;
                                                                       // gone: one who walks is then 24 pixels tall, and is not drawn
const WALKERS = new WeakMap();                                        // a village's: where each who walks is
const SPOTS = new WeakMap();                                          // a district's (by its uniforms): the shade under those who stand in it
const PADS = new WeakMap();                                           // a village's: the shade under its dogs, one draw for the three
const STAND = 48;                                                     // and how many they may be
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
  // A dachshund's poses come with it (dachshunds.py puts its paws on the ground): stand, run, sit and lie, and how far each lets it down.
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
  plain: [50, 0.72], skin: [51, 0.52], nail: [50, 0.30], fur: [52, 0.86], coat: [53, 0.50], sleek: [71, 0.52], gloss: [71, 0.40], dusted: [72, 0.52], curled: [73, 0.52], longfur: [54, 0.66], hair: [55, 0.58], weave: [56, 0.94], pleat: [63, 0.94], sleeve: [64, 0.94], hide: [57, 0.62],
  scale: [58, 0.42], sail: [59, 0.7], eye: [60, 0.10], glow: [60, 0.10, 34], wet: [61, 0.24], metal: [62, 0.34], short: [68, 0.80], shell: [69, 0.26], wool: [70, 0.95], wood: [50, 0.8], lit: [50, 0.9, 72],
};
const FACE = `
// A person's face, drawn on the skin a pixel at a time by the curves it was sculpted to (world-models/town/polish/faces.py: brow_y(), LID, lips()): the brows
// hair by hair, the lashes, the lips and their seam, blood in the cheeks, stubble, what years leave. Nothing of it is downloaded.
// q: the spot off the head's joint, a grown head's metres; px: a pixel's width there. Gives the skin's relief; fgGloss, how much smoother it is.
uniform vec4 fgHead; uniform float fgHeadPart; uniform vec4 fgAt[4]; uniform vec3 fgHairs; uniform vec4 fgLamp; uniform vec3 fgTint; uniform float fgSize; uniform vec4 fgMien;
varying float vFgPart;
float fgGloss = 0.0;
// Pores as a hand's breadth away shows them: round pits a millimetre apart, none beside another in a row. 1 in the middle of one.
float fgPits(vec3 p) {
  vec3 i = floor(p - 0.5); float a = 9.0; float deep = 0.0;
  for (int x = 0; x < 2; x++) for (int y = 0; y < 2; y++) for (int z = 0; z < 2; z++) {
    vec3 c = i + vec3(x, y, z); vec3 d = c + 0.5 + 0.55 * (vec3(vlHash(c), vlHash(c + 31.0), vlHash(c + 57.0)) - 0.5) - p; float l = dot(d, d);
    if (l < a) { a = l; deep = vlHash(c + 11.0); }
  }
  return (1.0 - smoothstep(0.004, 0.110, a)) * (0.25 + 0.75 * deep);
}
float fgFace(vec3 q, float px, inout vec3 paint) {
  float ew = fgAt[0].x; float wide = fgAt[0].y; float brow = fgAt[0].z; float old = fgAt[1].x; float smile = fgAt[1].y; float beard = fgAt[1].z; float red = fgAt[2].x; float bald = max(0.0, fgAt[2].y); float cap = max(0.0, -fgAt[2].y); float tall = fgAt[2].z;
  float ax = abs(q.x); float front = smoothstep(0.040, 0.062, q.z); float relief = 0.0;
  float blot = vlNoise(q * 130.0 + 5.0); float fine = vlNoise(q * 420.0);
  float cloud = vlNoise(q * 46.0 + 13.0); float pore = vlNoise(q * 540.0);
  float close = smoothstep(0.00150, 0.00065, px);                      // the noise that is a skin's grain at a metre is a maze of worms at a third of one: it goes, and pits come in its place
  float pits = close > 0.0 ? close * fgPits(q * 900.0) * fgFade(0.0011, px) * (0.45 + 0.75 * smoothstep(0.040, 0.012, abs(q.x)) * smoothstep(0.030, 0.050, q.y)) : 0.0;
  paint *= 1.0 + (0.13 * (blot - 0.5) + 0.09 * (cloud - 0.5)) * vec3(0.45, 1.0, 1.15) + (0.10 * (fine - 0.5)) * fgFade(0.0024, px) * mix(1.0, 0.45, close) - 0.13 * smoothstep(0.58, 0.80, pore) * fgFade(0.0022, px) * (1.0 - close) - 0.10 * pits;
  relief += 0.30 * (fine - 0.5) * fgFade(0.0024, px) * mix(1.0, 0.12, close) - 0.34 * smoothstep(0.56, 0.80, pore) * fgFade(0.0022, px) * (1.0 - close) - 0.045 * pits;
  vec3 left = fgAt[3].xyz;
  bool made = fgAt[0].w > 0.0; vec3 kiss = made ? vec3(fgAt[0].w, fgAt[1].w, fgAt[2].w) : vec3(1.0); float hood = max(0.0, fgAt[3].w - 0.1);      // a face modelled for itself (faces.py, FORMS): its mouth's width and two lips, and how far the skin hangs on its lids
  // a face is not of one colour: yellower over the brow, redder across the middle, cooler round the mouth and the jaw; and none of it is even
  float high = smoothstep(0.104, 0.130, q.y); float low_ = smoothstep(0.046, 0.016, q.y);
  paint *= mix(vec3(1.0), vec3(1.02, 1.015, 0.93), high * front) * mix(vec3(1.0), vec3(0.955, 0.985, 1.03), low_ * smoothstep(-0.05, 0.02, q.z));
  float patch_ = vlNoise(q * 74.0 + 31.0); paint *= mix(vec3(1.0), vec3(1.0, 0.86, 0.82), 0.55 * smoothstep(0.52, 0.86, patch_)) * mix(vec3(1.0), vec3(1.05, 1.07, 1.05), 0.6 * smoothstep(0.46, 0.18, patch_));
  fgGloss += 0.10 * (vlNoise(q * 210.0 + 9.0) - 0.5) * fgFade(0.0048, px) - 0.09 * smoothstep(0.55, 0.80, pore) * fgFade(0.0022, px) * (1.0 - close) - 0.05 * pits;      // and shines unevenly, or it is wax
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
  float w = 0.0252 * wide * kiss.x; float u = clamp(ax / w, 0.0, 1.0);
  float seam = 0.0212 + 0.0052 * smile * u * u - 0.0006 * cos(u * 9.0) * (1.0 - u);
  float top = seam + 0.0076 * kiss.y * (1.0 - pow(u, 1.7)) * (1.0 - 0.16 * exp(-(q.x * q.x) / 0.0000068));
  float low = seam - 0.0094 * kiss.z * (1.0 - pow(u, 2.4));
  float lip = smoothstep(made ? -0.0013 : -0.0008, made ? 0.0015 : 0.0009, min(top - q.y, q.y - low)) * (1.0 - smoothstep(0.93, 1.02, ax / w)) * front;
  float dots = mix(0.5, smoothstep(0.45, 0.70, vlNoise(q * 950.0)), fgFade(0.0011, px));
  paint = mix(paint, mix(paint * vec3(0.60, 0.58, 0.60), fgHairs, 0.14), jaw * (1.0 - lip) * min(0.9, beard * (0.48 + 0.85 * dots)));
  float cracks = vlNoise(vec3(q.x / 0.0010, q.y / 0.0075, 2.0)) - 0.5;
  paint *= mix(vec3(1.0), (q.y > seam ? vec3(0.80, 0.47, 0.44) : vec3(0.95, 0.60, 0.56)) * (1.0 + 0.22 * cracks * fgFade(0.0020, px)), lip * red);
  relief += lip * cracks * 0.22 * fgFade(0.0020, px);
  if (made) {                                                          // what two rows of corners cannot round: the lips, the ridges over them, the corners, the crease and the hole of the nose, the fold beside it
    float s = q.y > seam ? (q.y - seam) / max(top - seam, 0.0004) : (seam - q.y) / max(seam - low, 0.0004);
    relief += lip * (q.y > seam ? 0.55 : 0.90) * (4.0 * s * (1.0 - s)) * (1.0 - 0.75 * u * u);
    paint *= 1.0 + lip * (q.y > seam ? -0.10 : 0.12 * exp(-(s - 0.45) * (s - 0.45) * 14.0) * (1.0 - u));
    float over_ = smoothstep(0.0005, 0.0050, q.y - top) * smoothstep(0.0420, 0.0360, q.y) * front;
    relief += over_ * (0.26 * exp(-(ax - 0.0052) * (ax - 0.0052) / 0.0000060) - 0.16 * exp(-ax * ax / 0.0000090));
    vec2 cor = vec2(ax - 1.03 * w, q.y - 0.0212 - 0.0052 * smile) / vec2(0.0034, 0.0030); paint *= mix(vec3(1.0), vec3(0.62, 0.52, 0.50), exp(-dot(cor, cor)) * front);
    float small = kiss.x < 0.86 ? 0.80 : 1.0;                         // a child's nose
    float ring = abs(length(vec2(ax - 0.0116 * small, (q.y - 0.0512) * 0.95)) - 0.0088 * small);
    float wing = (small < 1.0 ? 0.3 : 1.0) * (1.0 - smoothstep(0.0002, 0.0026, ring)) * smoothstep(0.0125 * small, 0.0165 * small, ax) * smoothstep(0.0415, 0.0460, q.y) * smoothstep(0.0630, 0.0570, q.y) * smoothstep(0.078, 0.086, q.z);
    relief -= 0.45 * wing; paint *= mix(vec3(1.0), vec3(0.72, 0.60, 0.57), 0.55 * wing);
    vec2 hole = vec2(ax - 0.0074, q.z - 0.1035) / vec2(0.0036, 0.0062); paint *= mix(vec3(1.0), vec3(0.34, 0.22, 0.20), 0.62 * smoothstep(1.3, 0.3, dot(hole, hole)) * smoothstep(0.0490, 0.0465, q.y) * smoothstep(0.0385, 0.0410, q.y));      // seen from under: before the face its floor hides it
    float down = clamp((0.0535 - q.y) / 0.0345, 0.0, 1.0); float groove = (1.0 - smoothstep(0.0002, 0.0036 + 0.0030 * old, abs(ax - 0.0205 - 0.0280 * down + 0.0155 * down * down))) * smoothstep(0.0, 0.10, down) * smoothstep(1.0, 0.70, down) * front;
    relief -= (0.15 + 0.65 * old) * groove; paint *= mix(vec3(1.0), vec3(0.78, 0.68, 0.64), (0.10 + 0.42 * old) * groove);      // broad and shallow: narrow and deep it was a scar
    if (old > 0.0) {                                                   // the skin has come loose: fine creases round the eyes and over the cheeks, two from the mouth's corners down
      float loose = vlNoise(vec3(q.x * 210.0 + q.y * 90.0, q.y * 420.0 - ax * 160.0, 6.0)) - 0.5; float where_ = smoothstep(0.100, 0.082, q.y) * smoothstep(0.018, 0.034, ax) * front;
      relief += old * 0.55 * where_ * loose * fgFade(0.0032, px); paint *= 1.0 + old * 0.16 * where_ * loose * fgFade(0.0032, px);
      float sad = (1.0 - smoothstep(0.0002, 0.0026, abs(ax - 1.06 * w - 0.0035 * (0.0212 - q.y) / 0.0212))) * smoothstep(0.0200, 0.0150, q.y) * smoothstep(-0.0060, 0.0030, q.y) * front;
      relief -= 0.8 * old * sad; paint *= 1.0 - 0.26 * old * sad;
    }
  }
  paint *= 1.0 - 0.72 * (1.0 - smoothstep(0.0002, 0.0013, abs(q.y - seam))) * (1.0 - smoothstep(0.97, 1.06, ax / w)) * front;
  fgGloss += 0.16 * lip + 0.10 * exp(-dot(q - vec3(0.0, 0.052, 0.112), q - vec3(0.0, 0.052, 0.112)) / 0.00020) + 0.04 * smoothstep(0.118, 0.140, q.y) * front + 0.02 * bald * smoothstep(0.150, 0.175, q.y);
  if (bald > 0.0) { float crown = smoothstep(0.140, 0.165, q.y); float spots = smoothstep(0.64, 0.80, vlNoise(q * 115.0 + 40.0)); relief += crown * 0.55 * (vlNoise(q * 60.0) - 0.5) * fgFade(0.016, px); paint *= mix(vec3(1.0), vec3(0.80, 0.70, 0.62), 0.55 * crown * spots); }
  // short hairs on the skin past the edge of what is modelled, so that nobody's hair is a cap set on, and where a beard ends on the cheek
  if (cap > 0.0 || beard > 0.29) {
    float gone = (cap - 1.0) * 0.04;                                    // faces.py, recede(): how far the line has gone back at the temples
    float off = min(min(0.140 + gone * (0.25 + exp(-(ax - 0.043) * (ax - 0.043) / 0.00029)) * smoothstep(0.02, 0.05, q.z) - q.y, max(max(0.066 - ax, 0.070 - q.y), q.z - 0.028)), max(0.018 - q.y, q.z + 0.020));
    float grown = cap > 0.0 ? smoothstep(0.0170, -0.0010, off + 0.012 * (cloud - 0.5)) * smoothstep(0.0805, 0.0772, ax) : 0.0;
    float cheek = beard > 0.29 && beard < 0.7 ? smoothstep(0.0680, 0.0340, q.y - 0.60 * max(0.0, ax - 0.034) + 0.016 * (cloud - 0.5)) * smoothstep(0.000, 0.016, q.z) * (1.0 - lip) * smoothstep(0.012, 0.026, ax + max(0.0, 0.030 - q.y)) : 0.0;
    vec3 d = q - vec3(0.006, 0.206, -0.052);
    vec3 s = cheek > grown ? vec3(q.x / 0.0010 + q.y * 90.0, q.y / 0.0070, q.z / 0.0016) : vec3(atan(d.x, d.z + 0.0001) * 85.0, length(d) / 0.0085, 5.0);
    float hairs = mix(0.5, vlNoise(s), fgFade(0.0016, px)); float much = max(grown, 0.62 * cheek);
    paint = mix(paint, fgHairs * (0.75 + 0.7 * hairs), 0.88 * much * smoothstep(0.70 - 0.62 * much, 0.84 - 0.50 * much, hairs));
  }
  // the eyes: a line of lashes on the upper lid, a thin one under, the lid itself darker and a little red, the fold over it
  float e = (ax - ew) / 0.0146; float y = q.y - 0.0880 - 0.0014 * e; float open_ = clamp(1.0 - pow(abs(e), 2.3), 0.0, 1.0);
  float up = y - 0.0046 * tall * open_; float dn = -y - 0.0037 * open_; float by = (1.0 - smoothstep(1.00, 1.16, abs(e))) * front;
  paint *= mix(vec3(1.0), vec3(0.86, 0.72, 0.70), by * (smoothstep(0.0085, 0.0010, up) * step(0.0, up) + 0.7 * smoothstep(0.0060, 0.0008, dn) * step(0.0, dn)));
  paint = mix(paint, vec3(0.022, 0.013, 0.010), by * 0.92 * (1.0 - smoothstep(0.0006, 0.0017, abs(up - 0.0004))));
  paint = mix(paint, paint * vec3(0.40, 0.28, 0.26), by * 0.75 * (1.0 - smoothstep(0.0003, 0.0011, abs(dn - 0.0003))));
  if (made) {                                                          // the fold where the lid goes in under the skin above it, and the wet edge of the lower one
    float fold = 1.0 - smoothstep(0.0001, 0.0024, abs(up - 0.0058 + 0.0030 * hood + 0.0022 * e * e + 0.0010 * hood * e));
    float reach = (1.0 - smoothstep(1.06, 1.34, abs(e))) * front;
    relief -= 0.45 * reach * fold; paint *= mix(vec3(1.0), vec3(0.60, 0.50, 0.49), 0.62 * reach * fold);
    float wet = by * (1.0 - smoothstep(0.0002, 0.0010, abs(dn - 0.0012))); paint = mix(paint, paint * vec3(1.22, 1.04, 1.02) + 0.02, 0.6 * wet); fgGloss += 0.22 * wet;
  } else paint *= 1.0 - 0.30 * by * (1.0 - smoothstep(0.0003, 0.0014, abs(up - 0.0056 + 0.0020 * e * e)));
  // the brows
  float t = (ax - 0.0090) / (0.0435 * wide); float tc = clamp(t, 0.0, 1.0);
  float over = q.y - (0.1040 + 0.0076 * sin(2.2 * tc) - 0.0070 * tc * tc * tc);
  vec2 way = normalize(vec2(0.50 + 0.70 * tc, 0.62 - 0.90 * tc)); vec2 at = vec2(ax - 0.030, over);
  float hair = vlNoise(vec3(dot(at, vec2(-way.y, way.x)) / 0.00062, dot(at, way) / 0.0060, q.x > 0.0 ? 3.0 : 11.0));
  hair = mix(0.5, hair, fgFade(0.0013, px));
  float thick = 0.0062 * brow * (1.0 - 0.52 * tc) * (0.80 + 0.20 * smoothstep(-0.05, 0.18, t));      // thin where it begins
  float line = (1.0 - smoothstep(thick * 0.50, thick * 1.25, abs(over) + (hair - 0.5) * thick * 1.3)) * smoothstep(-0.07, 0.10, t) * (1.0 - smoothstep(0.90, 1.05, t)) * front;
  paint = mix(paint, fgHairs * (0.55 + 0.9 * hair), line * (0.94 - 0.25 * old) * (0.86 + 0.14 * smoothstep(0.35, 0.60, hair)));
  relief += line * (hair - 0.5) * 0.9;
  // years: lines over the brow, at the eyes' corners, spots
  // three over the brow, bowed as the brows lift them, no two of one depth, each broken once or twice and gone before the temples; and two between the brows
  float lift_ = q.y - 0.0017 * (1.0 - cos(min(ax, 0.05) * 90.0)) - 0.0034 * (vlNoise(vec3(q.x * 30.0, 3.0, 1.0)) - 0.5);
  float at_ = (lift_ - 0.1205) / 0.0098; float which = floor(at_ + 0.5); float off_ = (at_ - which) * 0.0098;
  float deep_ = step(-0.5, which) * step(which, 2.5) * (0.55 + 0.45 * vlHash(vec3(which, 5.0, 2.0))) * smoothstep(0.22, 0.50, vlNoise(vec3(q.x * 40.0 + which * 7.0, which * 3.0, 4.0))) * smoothstep(0.052, 0.018, ax + 0.004 * which);
  float lines = (made ? 0.62 : 0.95) * deep_ * (1.0 - smoothstep(0.0002, made ? 0.0046 : 0.0028, abs(off_))) * front;      // on a modelled face a soft furrow and no line
  lines = max(lines, 0.8 * (1.0 - smoothstep(0.0002, 0.0014, abs(ax - 0.0062 - 0.05 * (q.y - 0.1)))) * smoothstep(0.094, 0.099, q.y) * smoothstep(0.116, 0.108, q.y) * front);
  vec2 feet = vec2(ax - ew - 0.0150, q.y - 0.0870); float far_ = length(feet);
  float crow = pow(0.5 + 0.5 * cos(atan(feet.y, max(feet.x, 1e-4)) * 8.0 + 0.4), 5.0) * smoothstep(0.0030, 0.0060, far_) * smoothstep(0.0170, 0.0100, far_) * step(0.0, feet.x);
  relief -= old * (0.62 * lines + 0.08 * crow); paint *= mix(vec3(1.0), vec3(0.84, 0.76, 0.74), old * lines) * (1.0 - 0.07 * old * crow);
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
#ifdef VL_DAY
#define FG_WASH 1.0
#else
#define FG_WASH 0.35                                                  // by lamplight the faded places of a dye were clouds
#endif
varying vec3 vFg; varying vec3 vFgN;
float fgFade(float each, float px) { return 1.0 - smoothstep(0.22, 0.85, px / each); }       // a pattern goes before a pixel covers one of it
// Hair: noise drawn out along the way it lies.
float fgHair(vec3 p, vec3 lie, float each, float px) {     // lie is one way for a whole coat: turned with the surface, the lines broke up into dots
  vec3 f = normalize(lie);
  vec3 q = p - f * dot(p, f) * 0.94;
  return (vlNoise(q / each) - 0.5) * fgFade(each, px) + 0.6 * (vlNoise(q / (each * 0.42) + 9.0) - 0.5) * fgFade(each * 0.42, px);
}
float fgShort(vec3 p, vec3 lie, float each, float px) {    // the same, hairs a fifth as long
  vec3 q = p - lie * dot(p, lie) * 0.80;
  return (vlNoise(q / each) - 0.5) * fgFade(each, px) + 0.5 * (vlNoise(q / (each * 0.5) + 9.0) - 0.5) * fgFade(each * 0.5, px);
}
float fgWorn = 0.0;                                                  // cloth: how far its dye has gone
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
  if (kind == 51.0) { float h = 0.10 * (vlNoise(p * 620.0) - 0.5) * fgFade(0.0016, px) * mix(1.0, 0.15, smoothstep(0.00150, 0.00065, px)) + 0.25 * (vlNoise(p * 95.0) - 0.5) * fgFade(0.010, px); return vec2(h, 0.35 * h); }
  if (kind == 52.0) {                                                 // hairs, the strands they lie in, and here and there a pale point: drawn, and hardly raised (raised, a coat was bark)
    vec3 lie = vec3(0.0, -0.955, -0.297);
    float h = fgHair(p, lie, 0.0030, px);
    float c = fgHair(p + 3.0, lie, 0.0105, px);
    float grey = px < 0.0018 ? smoothstep(0.60, 0.86, vlNoise((p - lie * dot(p, lie) * 0.955) / 0.0019 + 21.0)) * fgFade(0.0021, px) : 0.0;
    float coat = vlNoise(p * 17.0 + 2.0) - 0.5;
    return vec2(0.25 * h + 0.70 * c, 1.05 * h + 0.85 * c + 0.45 * grey + 0.22 * coat - 0.10);
  }
  if (kind == 53.0) { float h = fgHair(p, vec3(0.0, -0.32, -1.0), 0.0034, px); float b = vlNoise(p * 55.0) - 0.5; return vec2(0.55 * h + 0.5 * b, 0.24 * h + 0.16 * b); }      // short and close: a sheen that breaks over the muscle
  if (kind >= 71.0) { float h = fgHair(p, vec3(0.0, -0.32, -1.0), 0.0022, px); float s = (vlNoise(p * vec3(430.0, 430.0, 95.0)) - 0.5) * fgFade(0.0026, px); return vec2(0.20 * h + 0.10 * s, 0.15 * h + 0.20 * s); }      // a dachshund's: short, close and flat on the body, so that what shines is the body under it
  if (kind == 68.0) {                                                 // a donkey's: short, laid back along the neck and the trunk and down the legs, with a pale tip here and there, worn in patches
    vec3 back = vec3(0.0, -0.45, -0.89); vec3 down = vec3(0.0, -1.0, 0.06); float leg = smoothstep(0.60, 0.52, p.y);
    float h = 0.0; float c = 0.0;
    if (leg < 1.0) { h += (1.0 - leg) * fgShort(p, back, 0.0030, px); c += (1.0 - leg) * fgShort(p + 3.0, back, 0.0085, px); }
    if (leg > 0.0) { h += leg * fgShort(p, down, 0.0028, px); c += leg * fgShort(p + 3.0, down, 0.0075, px); }
    float tip = px < 0.0018 ? smoothstep(0.62, 0.88, vlNoise((p - back * dot(p, back) * 0.95) / 0.0021 + 21.0)) * fgFade(0.0023, px) : 0.0;
    float worn = vlNoise(p * vec3(15.0, 13.0, 9.0) + 2.0) - 0.5;
    return vec2(0.40 * h + 0.70 * c, 0.95 * h + 0.50 * c + 0.30 * tip + 0.26 * worn + 0.07);
  }
  if (kind == 70.0) {                                                 // a fleece: small locks, each wound round on itself, dark where they part
    if (px < 0.014) {                                                 // no lock has a straight side: where they lie is drawn off by a noise of their own size
      vec3 q = (p + 0.017 * (vec3(vlNoise(p * 52.0), vlNoise(p * 52.0 + 17.0), vlNoise(p * 52.0 + 31.0)) - 0.5)) / vec3(0.031, 0.036, 0.031); vec3 i = floor(q); float a = 9.0; float b = 9.0; vec3 to = vec3(0.0); float turn = 0.0;
      for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) for (int z = -1; z < 2; z++) {
        vec3 c = i + vec3(x, y, z); vec3 d = c + 0.5 + 0.90 * (vec3(vlHash(c), vlHash(c + 31.0), vlHash(c + 57.0)) - 0.5) - q; float l = dot(d, d);
        if (l < a) { b = a; a = l; to = d; turn = vlHash(c + 11.0) * 6.283; } else if (l < b) b = l;
      }
      vec3 u = normalize(cross(n, abs(n.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0))); vec3 v = cross(n, u);
      float near = fgFade(0.031, px); float dome = 1.0 - smoothstep(0.05, 0.85, sqrt(a)); float part = smoothstep(0.0, 0.62, sqrt(b) - sqrt(a));
      float wound = sin(sqrt(a) * 15.0 + atan(dot(to, u), dot(to, v)) + turn + 2.4 * (vlNoise(p * 130.0) - 0.5)) * smoothstep(0.0, 0.5, part) * fgFade(0.0125, px);
      float yarn = (vlNoise(p * vec3(300.0, 420.0, 300.0)) - 0.5) * fgFade(0.0028, px) + 0.5 * (vlNoise(p * 760.0) - 0.5) * fgFade(0.0013, px);
      return vec2((2.0 * dome + 0.9 * part) * near + 0.75 * wound + 0.5 * yarn, (0.36 * (dome - 0.45) + 0.42 * (part - 0.68)) * near + 0.24 * wound + 0.42 * yarn + 0.24 * (vlNoise(p * 9.0) - 0.5) - 0.05);
    }
    return vec2(0.0, 0.22 * (vlNoise(p * 9.0) - 0.5));
  }
  if (kind == 69.0) {                                                 // a beetle's back: rows of pits between fine lines along the wing cases (south_beasts.py: they part at z 0.15), pricks all over the shield
    if (p.z > 0.158) { float v = smoothstep(0.66, 0.80, vlNoise(p * 165.0)) * fgFade(0.0075, px); return vec2(-0.9 * v, -0.34 * v); }
    float row = atan(p.x, max(p.y - 0.42, 0.01)) * 13.0 / 3.14159 * 2.0; float n_ = floor(row); vec2 q = vec2(row - n_ - 0.5, fract(p.z / 0.017 + 0.37 * n_) - 0.5);
    float far_ = length(vec2(p.x, p.y - 0.42)) * 0.1208;                // how wide a row is there
    float v = (1.0 - smoothstep(0.0022, 0.0044, length(q * vec2(far_, 0.017)))) * fgFade(0.0080, px);
    float line = (1.0 - smoothstep(0.0005, 0.0017, (0.5 - abs(q.x)) * far_)) * fgFade(0.0040, px);
    float dust = vlNoise(p * 24.0) - 0.5;
    return vec2(-1.3 * v - 0.6 * line, -0.42 * v - 0.26 * line + 0.10 * dust);
  }
  if (kind == 54.0) { float h = fgHair(p, vec3(0.0, -0.80, -0.75), 0.0085, px); return vec2(1.9 * h, 0.90 * h); }
  if (kind == 55.0) { float h = fgHair(p, vec3(0.0, -1.0, 0.35), 0.0056, px); return vec2(1.5 * h, 0.85 * h); }
  if (kind == 56.0) {                                                 // a thread, the yarn's streaks, what sitting and carrying have creased, and the small folds between those that are modelled
    float turn = n.x * n.x / max(n.x * n.x + n.z * n.z, 0.001);        // the warp hangs, the weft goes round: across it is x before and behind, z at the sides
    float round_ = mix(p.x, p.z, step(0.5, turn));
    float over = 0.0; float slub = 0.0; float streak = 0.0;            // nothing is worked out that a pixel is too wide to show
    if (px < 0.0028) {
      over = mix(sin(p.x * 2620.0), sin(p.z * 2620.0), turn) * sin(p.y * 2620.0) * fgFade(0.0024, px);
      slub = (1.20 * mix(vlNoise(vec3(p.x * 480.0, p.y * 110.0, 3.0)), vlNoise(vec3(p.z * 480.0, p.y * 110.0, 5.0)), turn) + 0.55 * mix(vlNoise(vec3(p.x * 150.0, p.y * 480.0, 7.0)), vlNoise(vec3(p.z * 150.0, p.y * 480.0, 9.0)), turn) - 0.875) * fgFade(0.0032, px);      // thick and thin places of the yarn, the weft's fainter
    }
    if (px < 0.0102) streak = (mix(vlNoise(vec3(p.x * 135.0, p.y * 6.0, 11.0)), vlNoise(vec3(p.z * 135.0, p.y * 6.0, 13.0)), turn) + 0.35 * vlNoise(vec3(round_ * 5.0, p.y * 120.0, 15.0)) - 0.675) * fgFade(0.012, px);      // yarn of another spinning, a hand's breadth and more of it: what is left of the weave at three metres
    float w = vlNoise(p * vec3(26.0, 5.0, 26.0) + 2.2 * vlNoise(p * 7.0));
    float fold = exp(-22.0 * (w - 0.5) * (w - 0.5));                    // a round crest: a crease here drew a leaf with a hard edge in the sun
    fold *= fgFade(0.05, px);
    float crease = 0.0;
    if (px < 0.0255) { float s = vlNoise(p * vec3(24.0, 13.0, 24.0) + 1.1 * vlNoise(p * 9.0 + 4.0)) - 0.5; crease = (exp(-34.0 * s * s) - 0.45) * smoothstep(0.30, 0.65, vlNoise(p * 5.0 + 8.0)) * fgFade(0.030, px); }
    float worn = vlNoise(p * 9.0) + 0.5 * vlNoise(p * 31.0) - 0.75;    // washed and faded, never evenly, most where the sun lies on it
    fgWorn = clamp(0.30 + 0.9 * worn + 0.45 * smoothstep(0.25, 0.85, n.y) + 0.25 * crease, 0.0, 1.0);
    float mud = smoothstep(0.62, 0.10, p.y) * smoothstep(0.35, 0.75, vlNoise(p * vec3(14.0, 6.0, 14.0)) + 0.3 * smoothstep(0.30, 0.12, p.y));
    return vec2(0.05 * over + 0.20 * slub + 0.22 * streak + 1.8 * fold + 0.8 * crease, 0.06 * over + 0.21 * slub + 0.13 * streak + 0.09 * (fold - 0.45) + FG_WASH * (0.15 * crease + 0.14 * worn - 0.30 * mud));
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
}
// What hangs from two shoulders and is held by a belt: folds that fan from each shoulder down the breast, sag between the two, are pushed together over the belt, start narrow
// under it and fall wide to the hem. u: the spot at rest, of a figure of 1.72 m. A fold has a sharp crest and a broad hollow, steeper on one side.
float fgCrest(float t) { t = fract(t); float x = 1.0 - (t < 0.62 ? pow(t / 0.62, 1.7) : pow((1.0 - t) / 0.38, 1.25)); return 1.012 - sqrt(x * x + 0.024); }      // round at the top by a hair, or its line had teeth
vec2 fgPleats(vec3 u, float px, bool sleeve) {
  float w = vlNoise(vec3(u.x * 9.0, u.y * 2.3, u.z * 9.0)); float w2 = vlNoise(u * vec3(5.0, 3.0, 5.0) + 11.0); float ax = abs(u.x); float h = 0.0;
  if (sleeve) {                                                       // from the top of the shoulder down and a little round
    h = (0.35 + 0.7 * w2) * fgCrest(u.z * 13.0 + ax * 7.0 + 0.9 * w + u.y * 2.2) * smoothstep(1.30, 1.19, u.y);      // measured straight across: round the arm's middle line, which a lowered sleeve all but touches, it tore
  } else {
    float a = atan(u.x, u.z) / 6.2832;
    float wide = fgCrest(a * 12.0 + 1.1 * w); float tight = fgCrest(a * 27.0 + 0.9 * w2 + 0.3);
    float skirt = mix(0.34 * tight, (0.55 + 0.75 * w2) * wide, smoothstep(1.00, 0.76, u.y));
    vec2 d = vec2(ax - 0.150, 1.440 - u.y); float r = length(d);
    float fan = fgCrest(atan(d.x, d.y) * 2.3 + 0.9 * w + (u.x > 0.0 ? 0.35 : 0.0)) * smoothstep(0.03, 0.14, r) * smoothstep(0.44, 0.20, r) * smoothstep(0.004, 0.062, ax) * smoothstep(0.235, 0.180, ax) * (0.35 + 0.9 * w2);      // none at the middle, where the two would meet in a seam
    float sag = 0.5 - 0.5 * cos((u.y - 3.0 * u.x * u.x) * 78.0 + 3.0 * w); sag *= smoothstep(0.085, 0.020, ax) * smoothstep(1.21, 1.29, u.y) * smoothstep(0.02, 0.07, u.z);      // round ones: nothing pulls there
    float bag = exp(-(u.y - 1.105) * (u.y - 1.105) / 0.0016) * (0.35 + 0.9 * w2) + 0.42 * tight * smoothstep(1.17, 1.07, u.y);
    h = mix(skirt, min(1.2, fan + 0.40 * sag + bag), smoothstep(1.025, 1.050, u.y));
  }
  h *= fgFade(0.050, px);
  return vec2(7.0 * h, 0.34 * (h - 0.42));
}` + FACE;

const need = (source, find, put) => {
  if (!source.includes(find)) throw new Error('village/figures.js: the material no longer has ' + JSON.stringify(find));
  return source.replace(find, () => put);
};
// face: what the figure's file says of its face (faces.py, card()), if it has one; head: the number of its head's bone.
// What of a figure the shader is told besides its turned parts: its face. In a throng (throng()) it is read from the book, a row to each.
const FACE_OF = 'uniform vec4 fgHead; uniform float fgHeadPart; uniform vec4 fgAt[4]; uniform vec3 fgHairs; uniform vec4 fgLamp; uniform vec3 fgTint; uniform float fgSize; uniform vec4 fgMien;';
const FOUR = `uniform highp sampler2D fgBook; attribute float fgWho; flat varying float vFgWho;
mat4 fgFour(int at) { int row = int(fgWho + 0.5); return mat4(texelFetch(fgBook, ivec2(at, row), 0), texelFetch(fgBook, ivec2(at + 1, row), 0), texelFetch(fgBook, ivec2(at + 2, row), 0), texelFetch(fgBook, ivec2(at + 3, row), 0)); }`;
// The skirt of a short tunic gives way to the legs under it: what a thigh or a calf would come through goes out over it, with the cloth beside, and the hem rises a little.
// In the hips' own axes, before they are turned. fgLeg: a knee and how thick the leg is there (0: nothing gives), the other knee and how high the hip joints are, and how far
// each shin goes forward for a metre down, with the room between leg and cloth (walk() has them).
const GIVE = `
vec3 fgGive(vec3 p, vec4 a, vec4 b, vec3 shin) {
  vec2 sum = vec2(0.0); float low = 0.0;
  for (int i = 0; i < 2; i++) {
    vec3 knee = i == 0 ? a.xyz : b.xyz;
    float up = clamp((p.y - knee.y) / max(b.w - knee.y, 0.05), 0.0, 1.0);
    float r = a.w * (1.0 + 0.10 * up); float z = knee.z * (1.0 - up) + (i == 0 ? shin.x : shin.y) * clamp(knee.y - p.y, 0.0, 1.6 * a.w);
    float beside = max(0.0, abs(p.x - knee.x) / r - 0.9);
    vec2 in_ = vec2(z - p.z, p.z - z) + r + shin.z;                 // how deep in the leg the cloth is that lies before it, and that behind it
    in_ = 0.5 * (in_ + sqrt(in_ * in_ + 0.07 * a.w * a.w)) * exp(-0.45 * beside * beside);
    sum += in_ * in_; low = max(low, 1.0 - up);
  }
  vec2 out_ = 0.92 * sqrt(sum) * smoothstep(-0.6 * a.w, 1.2 * a.w, vec2(p.z, -p.z));
  return vec3(0.0, 0.20 * low * (out_.x + out_.y), out_.x - out_.y);
}`;
function dress(material, { rig, mode }, face, head, book = null) {
  const [at, hair] = face ? [[0, 1, 2, 3].flatMap((k) => [...face.at.slice(k * 3, k * 3 + 3), face.at[12 + k] ?? 0]), rig.color(mode === 'day' ? face.hair[0][0] : face.hair[0][1])] : [Array(16).fill(0), { r: 0, g: 0, b: 0 }];
  const own = { fgHead: { value: face?.head ?? [0, 0, 0, 0] }, fgHeadPart: { value: head }, fgAt: { value: at }, fgHairs: { value: [hair.r, hair.g, hair.b] }, fgLamp: { value: [0, 0, 0, 0] }, fgTint: { value: [0, 0, 0] }, fgSize: { value: 1 }, fgMien: { value: face?.mien ?? [1, 1, 1, 0] }, fgLegs: { value: new Float32Array(12) } };
  if (book) Object.assign(own, { fgBook: { value: book } });
  material.userData.fg = own;
  const base = material.onBeforeCompile;
  material.customProgramCacheKey = () => (book ? 'village-throng-11' : 'village-figure-13');
  material.onBeforeCompile = (shader, renderer) => {
    base(shader, renderer);
    Object.assign(shader.uniforms, own);
    if (book) shader.vertexShader = '#undef USE_BATCHING\n' + need(need(shader.vertexShader, 'uniform mat4 vlParts[VL_PARTS];', FOUR), 'mat4 vlTurn = vlParts[int(vlPart + 0.5)];', 'vFgWho = fgWho;\nmat4 vlTurn = fgFour(VL_PARTS * 4 + 3) * fgFour(4 * int(vlPart + 0.5));');
    shader.vertexShader = need(need(shader.vertexShader, 'attribute float vlPart;', 'attribute float vlPart;\nvarying vec3 vFg; varying vec3 vFgN; varying float vFgPart;'), 'vVl = vlAux;', 'vVl = vlAux;\nvFg = position; vFgN = normal; vFgPart = vlPart;');
    shader.vertexShader = need(need(need(shader.vertexShader, 'void main() {', (book ? 'vec4 fgLeg(int i) { return texelFetch(fgBook, ivec2(VL_PARTS * 4 + i, int(fgWho + 0.5)), 0); }' : 'uniform vec4 fgLegs[3];\nvec4 fgLeg(int i) { return fgLegs[i]; }') + GIVE + '\nvoid main() {'),
      'objectNormal = mat3(vlTurn) * objectNormal;', `vec3 fgGiven = vec3(0.0); float fgCloth = floor(vlAux.z + 0.5); vec4 fgA = vlPart < 0.5 && (fgCloth == 56.0 || fgCloth == 57.0 || fgCloth == 63.0) ? fgLeg(0) : vec4(0.0);
if (fgA.w > 0.0) {
  vec4 b = fgLeg(1); vec3 shin = fgLeg(2).xyz; fgGiven = fgGive(position, fgA, b, shin);
  float e = 0.004; vec3 dx = fgGive(position + vec3(e, 0.0, 0.0), fgA, b, shin) - fgGiven; vec3 dy = fgGive(position + vec3(0.0, e, 0.0), fgA, b, shin) - fgGiven; vec3 dz = fgGive(position + vec3(0.0, 0.0, e), fgA, b, shin) - fgGiven;
  float over = smoothstep(0.0, 0.02, abs(fgGiven.z));                 // pressed together its layers still lie as they did: the outside over the lining, an apron over all
  dx = dx / e + vec3(1.0, 0.0, 0.0); dy = dy / e + vec3(0.0, 1.0, 0.0); dz = dz / e + vec3(0.0, 0.0, 1.0);
  objectNormal = normalize(cross(dy, dz) * objectNormal.x + cross(dz, dx) * objectNormal.y + cross(dx, dy) * objectNormal.z);
  fgGiven.z += over * (0.005 * normal.z + (fgCloth == 57.0 ? 0.005 * sign(fgGiven.z) : 0.0));
}
objectNormal = mat3(vlTurn) * objectNormal;`), 'transformed = (vlTurn * vec4(transformed, 1.0)).xyz;', 'transformed = (vlTurn * vec4(transformed + fgGiven, 1.0)).xyz;');
    let f = need(shader.fragmentShader, 'uniform highp sampler2DShadow vlShadow;', (book ? need(GRAIN, FACE_OF, 'uniform highp sampler2D fgBook; flat varying float vFgWho; ' + FACE_OF.replaceAll('uniform ', '')) : GRAIN) + '\nuniform highp sampler2DShadow vlShadow;');
    // After hours, so that nobody is a hole in the dark: more of the sky's light than stone has, the aurora along every edge that is turned from the eye, teal to the north
    // and violet elsewhere, and along the same edges the light of the lamps behind them. Their cloth is a shade paler and warmer than its dye.
    f = need(f, 'irradiance += 2.9 * vlNorthern(vlN, vlOpen);', `irradiance += 2.9 * vlNorthern(vlN, vlOpen);
  vec3 fgTo = normalize(cameraPosition - vVlPos); float fgEdge = pow(1.0 - abs(dot(vlN, fgTo)), 2.4) * step(16.0, length(vVlPos.xz));
  irradiance *= 1.0 + 0.30 * step(16.0, length(vVlPos.xz));
  irradiance += mix(vec3(0.62, 0.40, 1.15), vec3(0.16, 1.05, 1.02), smoothstep(-0.35, 0.65, -vlN.z)) * (1.9 * fgEdge * smoothstep(-0.8, 0.4, vlN.y));
  if (fgLamp.w > 0.0) { vec3 to = fgLamp.xyz - vVlPos; float far_ = dot(to, to); irradiance += fgTint * (fgLamp.w * clamp((dot(vlN, to) / sqrt(far_ + 1e-4) + 0.30) / 1.30, 0.0, 1.0) / (0.45 + far_)); }      // the light they carry, on whoever carries it`);
    f = need(f, 'reflectedLight.directDiffuse += vlLamps(vlN) * diffuseColor.rgb * RECIPROCAL_PI;', `reflectedLight.directDiffuse += vlLamps(vlN) * diffuseColor.rgb * RECIPROCAL_PI;
  #ifndef VL_DAY
  { vec3 fgOff = normalize(cameraPosition - vVlPos); float fgRim = 1.0 - abs(dot(vlN, fgOff));
    if (fgRim > 0.3) reflectedLight.directDiffuse += vlLamps(normalize(vlN - 0.9 * fgOff)) * mix(diffuseColor.rgb, vec3(0.5), 0.35) * (3.06 * RECIPROCAL_PI * (fgRim - 0.3) * (fgRim - 0.3)); }
  #endif`);
    f = need(f, 'vec3 vlPaint = diffuseColor.rgb;', `${book ? `{ int row = int(vFgWho + 0.5); int at = VL_PARTS * 4 + 7;
  fgHead = texelFetch(fgBook, ivec2(at, row), 0); vec4 last = texelFetch(fgBook, ivec2(at + 5, row), 0); fgHairs = last.rgb; fgHeadPart = last.a;
  for (int i = 0; i < 4; i++) fgAt[i] = texelFetch(fgBook, ivec2(at + 1 + i, row), 0);
  fgLamp = texelFetch(fgBook, ivec2(at + 6, row), 0); vec4 tint = texelFetch(fgBook, ivec2(at + 7, row), 0); fgTint = tint.rgb; fgSize = tint.a; fgMien = texelFetch(fgBook, ivec2(at + 8, row), 0); }
` : ''}float fgKind = floor(vVl.z + 0.5); bool fgSleeve = fgKind == 64.0; bool fgHung = fgSleeve || fgKind == 63.0; if (fgHung) fgKind = 56.0;
#ifndef VL_DAY
float fgOff = smoothstep(3.0, 7.5, length(cameraPosition - vVlPos));
float fgFar = fgOff * step(abs(vFgPart - fgHeadPart), 0.5);          // on a face of twelve pixels a stripe is two and an eye is one: both the paler for it
if (fgKind == 56.0) diffuseColor.rgb = diffuseColor.rgb * vec3(1.14, 1.05, 0.96) + vec3(0.024, 0.018, 0.015);
else if (fgKind == 52.0 || fgKind == 54.0) {                          // a dark coat was a hole over a bright shirt, and a badger or a raccoon had no head at eight metres: its dark has grey in it, and the pale marks in it are paler (likeness() has the same)
  float coat = dot(diffuseColor.rgb, vec3(0.33));
  vec3 near_ = mix(diffuseColor.rgb, diffuseColor.rgb * 1.15 + vec3(0.007, 0.006, 0.008), smoothstep(0.34, 0.06, coat));      // from close by it is black, and the stripes are sharp in it
  diffuseColor.rgb = mix(near_, diffuseColor.rgb * (1.0 + 1.1 * smoothstep(0.10, 0.0, coat) + (1.0 + 0.8 * fgFar) * smoothstep(0.07, 0.22, coat)) + vec3(0.018, 0.016, 0.021) * (1.0 + 0.8 * fgFar) * smoothstep(0.20, 0.0, coat), fgOff);
} else if (fgKind == 60.0) diffuseColor.rgb *= 1.0 + 1.2 * fgFar;
#endif
float fgPx = length(fwidth(vFg));
vec2 fgUp = fgRelief(fgKind, vFg, normalize(vFgN), fgPx);
if (fgHung) fgUp += fgPleats(vFg / max(fgSize, 0.1), fgPx / max(fgSize, 0.1), fgSleeve);
vec3 fgLie = vec3(0.0, -1.0, 0.0); float fgSheen = 0.0;
if (fgKind == 56.0) {                                                 // a dark dye shows its yarn as a pale one does; and all of them go toward the wool they are on
  float grey = dot(diffuseColor.rgb, vec3(0.30, 0.55, 0.15));
  fgUp.y *= 1.0 + 0.6 * smoothstep(0.45, 0.08, grey);
  diffuseColor.rgb = mix(diffuseColor.rgb, (grey + 0.02) * vec3(1.12, 1.03, 0.90), 0.34 * FG_WASH * fgWorn);
} else if (fgKind == 51.0) {                                          // blood that comes and goes under it, and the street's dust on feet and shins
  float blood = vlNoise(vFg * 34.0 + 17.0) * 0.5 + vlNoise(vFg * 11.0 + 5.0) * 0.3 + vlNoise(vFg * 105.0) * 0.2;
  diffuseColor.rgb *= mix(vec3(0.99, 1.04, 1.09), vec3(1.00, 0.91, 0.88), smoothstep(0.30, 0.68, blood));
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.36, 0.29, 0.21), 0.42 * smoothstep(0.34, 0.03, vFg.y) * smoothstep(0.30, 0.62, vlNoise(vFg * vec3(60.0, 24.0, 60.0))));
}
if (fgHead.w > 0.0 && fgKind == 51.0) {                                // under the jaw, on the throat and the head's own root: a shade that grows, or the jaw's shadow was all there was, with its edge
  vec3 q = (vFg - fgHead.xyz) / fgHead.w;
  diffuseColor.rgb *= mix(vec3(1.0), vec3(0.66, 0.58, 0.55), smoothstep(-0.115, -0.030, q.y) * smoothstep(0.004, -0.014, q.y - 0.10 * max(0.0, 0.04 - q.z)) * smoothstep(-0.05, 0.0, q.z) * smoothstep(0.085, 0.045, abs(q.x)));
}
if (fgHead.w > 0.0 && abs(vFgPart - fgHeadPart) < 0.5) {
  vec3 q = (vFg - fgHead.xyz) / fgHead.w; float px = fgPx / fgHead.w;
  q.yz /= fgMien.yz; q.x /= fgMien.x * (1.0 + fgMien.w * clamp((0.070 - q.y) / 0.09, -0.6, 1.0));
  if (fgKind == 51.0) fgUp = vec2(fgUp.x + fgFace(q, px, diffuseColor.rgb), fgUp.y);
  else if (fgKind == 60.0) { diffuseColor.rgb *= mix(1.0, 0.80, smoothstep(0.28, 0.55, dot(diffuseColor.rgb, vec3(0.33)))) * mix(1.0, 0.42, smoothstep(-0.0020, 0.0048, q.y - 0.0880)) * mix(1.0, 0.72, smoothstep(0.0070, 0.0140, abs(abs(q.x) - fgAt[0].x)));      // the upper lid's shade on the ball
    if (fgAt[0].w > 0.0) { vec2 sky = vec2(q.x - sign(q.x) * fgAt[0].x - 0.0022, q.y - 0.0896); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.92, 0.95, 1.0), 0.85 * smoothstep(0.0015, 0.0007, length(sky))); }      // and the sky in it
  }
  else if (fgKind == 55.0) { vec2 s = fgStrands(q, px, fgLie); fgUp = vec2(0.9 * s.x + 0.9 * s.y, 1.45 * s.x + 0.80 * s.y);
    if (fgAt[0].z > 0.7) {                                            // the years go grey at the temples first, and at the chin
      float temple = smoothstep(0.048, 0.068, abs(q.x)) * smoothstep(0.155, 0.110, q.y) * smoothstep(-0.075, -0.020, q.z);
      float chin = 0.42 * smoothstep(0.034, 0.004, abs(q.x)) * smoothstep(0.034, -0.005, q.y) * step(0.02, q.z);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.36, 0.345, 0.325), smoothstep(0.12, 0.55, fgAt[1].x) * max(temple, chin) * smoothstep(-0.22, 0.16, s.x + 0.6 * s.y));
    } fgSheen = max(0.0, 1.0 + 2.6 * s.x); }
}
if (fgKind >= 72.0) {                                                 // and dark hairs among the red ones, along the back
  float dust = smoothstep(0.180, 0.232, vFg.y) * smoothstep(0.170, 0.070, vFg.z);
  if (fgKind == 73.0) dust = smoothstep(-0.006, 0.050, 0.80 * (vFg.y - 0.178) + 0.60 * (length(vFg.xz - vec2(0.033, -0.022)) - 0.1276));      // asleep in a ring its ridge is the ring's own, up and out
  dust *= (fgKind == 73.0 ? 1.25 : 1.0) * (0.30 + 0.70 * smoothstep(0.38, 0.66, 0.65 * vlNoise(vFg * 21.0) + 0.35 * vlNoise(vFg * 64.0 + 5.0)));
  float near = fgFade(0.0011, fgPx); diffuseColor.rgb *= 1.0 - dust * mix(0.32, 0.68 * smoothstep(0.46, 0.74, vlNoise(vFg * vec3(1700.0, 1700.0, 300.0))), near);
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
    f = need(f, 'float roughnessFactor = vVl.x / 255.0;', `#ifdef VL_DAY
if (fgKind >= 71.0) fgGloss = -0.26;                                  // nor does the sky stand in it as in lacquer
#endif
float roughnessFactor = clamp(vVl.x / 255.0 - fgGloss, 0.08, 1.0);`);
    f = need(f, '#include <aomap_fragment>', `#include <aomap_fragment>
{
  float edge = 1.0 - abs(dot(normal, normalize(vViewPosition)));       // a normal that leans past the edge is as near it as one that does not: taken as none, it had the whole of the light in teeth
  if (fgKind == 55.0 && fgSheen > 0.0) reflectedLight.directSpecular *= 0.8 * fgSheen;                 // the ring of light on combed hair, broken by its strands
  #if defined(VL_DAY) && NUM_DIR_LIGHTS > 0
  if (fgKind >= 71.0) {                                               // hair's two lights (Marschner, as Karis has it): a faint white one off its outside, moved toward the root, and a broad one from within, moved to the tip, of its own colour
    // the way they lie, from the shape it was made in to the one it has: the same steps along the skin in both. All of it here, or everybody's light carried it along
    vec3 fx = dFdx(vFg); vec3 fy = dFdy(vFg); vec3 lie = fgKind == 73.0 ? vec3(-0.022 - vFg.z, 0.0, vFg.x - 0.033) : vec3(0.0, -0.32, -1.0);
    float a = dot(fx, fx); float b = dot(fx, fy); float c = dot(fy, fy); float p = dot(fx, lie); float q = dot(fy, lie);
    vec3 way = (b * q - c * p) * dFdx(vViewPosition) + (b * p - a * q) * dFdy(vViewPosition); way -= normal * dot(way, normal); way /= max(length(way), 1e-9);
    float lock = (vlNoise(vFg * (fgKind == 73.0 ? vec3(110.0) : vec3(210.0, 210.0, 30.0))) - 0.5) * fgFade(0.0048, fgPx) * smoothstep(0.30, 0.75, length(cross(normalize(vFgN), normalize(lie))));      // one of hairs that cling together, seen from further off
    vec3 to = directionalLights[0].direction; vec3 eye = normalize(vViewPosition);
    float s = dot(way, to) + dot(way, eye) + 0.75 * lock;
    float r = (s + 0.08) / 0.17; float t = (s - 0.16) / 0.36;
    float open = sqrt(clamp(dot(normal, to), 0.0, 1.0) * clamp(dot(normal, eye), 0.0, 1.0)); open *= 0.35 + 0.65 * pow(clamp(dot(normal, normalize(to + eye)), 0.0, 1.0), 5.0);
    float shine = mix(1.0, 0.55, smoothstep(0.42, 0.50, vVl.x / 255.0));
    reflectedLight.directSpecular = directionalLights[0].color * vlSun * (vlSunny * open * shine) * (0.014 * exp(-0.5 * r * r) * vec3(0.86, 0.94, 1.0) + 0.050 * exp(-0.5 * t * t) * sqrt(diffuseColor.rgb));
    reflectedLight.indirectSpecular *= 0.45;                           // hairs shade one another from the sky
  }
  #else
  if (fgKind >= 71.0) reflectedLight.directSpecular *= mix(vec3(0.44, 0.55, 0.74), vec3(0.42), smoothstep(0.02, 0.16, dot(diffuseColor.rgb, vec3(0.33))));      // a black coat's gloss is the sky's, and cold
  #endif
  if (fgKind == 52.0 || fgKind == 54.0 || fgKind == 56.0 || fgKind == 68.0 || fgKind == 70.0) reflectedLight.directSpecular *= 0.2;        // by the forge black fur shone white
  vec3 lit = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
  // Fur and wool catch the light along their edge; blood shows through skin where it turns away.
  if ((fgKind >= 52.0 && fgKind <= 56.0) || fgKind == 68.0 || fgKind == 70.0 || fgKind >= 71.0) reflectedLight.indirectDiffuse += lit * edge * edge * edge * (fgKind == 53.0 || fgKind >= 71.0 ? 0.25 : fgKind == 56.0 ? 0.6 : 0.4);
  else if (fgKind == 51.0) reflectedLight.indirectDiffuse += lit * vec3(0.17, 0.055, 0.035) * edge * edge + diffuseColor.rgb * (vec3(0.030, 0.012, 0.008) + FG_WASH * 0.9 * vec3(0.105, 0.072, 0.052));      // and by day what the paving throws back
  else if (fgKind == 60.0 || fgKind == 61.0 || fgKind == 69.0) {                       // a window's worth of sky in a wet eye, wherever the sun is
    vec3 r = reflect(-normalize(vViewPosition), normal);
    float w = pow(max(dot(r, normalize(vec3(-0.42, 0.62, 0.66))), 0.0), fgKind == 60.0 ? 420.0 : 26.0);
    reflectedLight.directSpecular += vec3(fgKind == 60.0 ? 1.5 : 0.22) * w;
  }
}`);
    shader.fragmentShader = f;
  };
  return material;
}

// levelsOf() for those there are many of, who are seen from further off: a corner is joined to every other of its cell, part and finish that is much of its colour and
// looks the same way, front or back, where levelsOf() keeps nine ways and finer dyes apart; a face that is there already is left out. That leaves a third of a
// figure at twelve metres and a sixth at twenty-four. What is thinner than a cell and longer (a staff, a strap) stays as it was.
function thinned({ THREE }, geometry, steps, bones = [], neck = null, quick = false) {
  const head = bones.indexOf('head');
  const { position: P, normal: N, color: C, vlAux: A, vlPart: B } = geometry.attributes;
  const whole = geometry.index.array;
  const kinds = new Map();
  const own = Uint16Array.from({ length: P.count }, (_, i) => {
    const [r, g, b] = [C.getX(i), C.getY(i), C.getZ(i)];
    const all = r + g + b + 1e-4;
    const key = ((((Math.round(B.getX(i)) * 256 + Math.round(A.getZ(i))) * 2 + (N.getZ(i) > 0 ? 1 : 0)) * 8 + Math.round((r / all) * 5)) * 8 + Math.round((g / all) * 5)) * 8 + Math.round(Math.sqrt(all / 3) * 2);
    if (!kinds.has(key)) kinds.set(key, kinds.size);
    return kinds.get(key);
  });
  // Where two of those kinds meet, each has its own corner on the same spot: these come first, spot by spot, so that both sides of a seam are joined to one and it does not gape.
  const spots = new Map(); const at_ = new Uint32Array(P.count); const split = new Uint8Array(P.count);
  for (let i = 0; i < P.count && !quick; i += 1) {
    const key = ((Math.round(P.getX(i) * 5000) + 16384) * 32768 + Math.round(P.getY(i) * 5000) + 16384) * 32768 + Math.round(P.getZ(i) * 5000) + 16384;
    const on = spots.get(key);
    if (on === undefined) spots.set(key, i); else if (own[on] !== own[i]) split[on] = 1;
    at_[i] = on ?? i;
  }
  const by_ = new Map(); const rest = [];
  for (let i = 0; i < P.count; i += 1) if (quick || !split[at_[i]]) rest.push(i); else if (by_.has(at_[i])) by_.get(at_[i]).push(i); else by_.set(at_[i], [i]);
  const seams = [...by_.values()].flat(); const order = Uint32Array.from([...seams, ...rest]);
  const light = (i) => C.getX(i) + C.getY(i) + C.getZ(i);
  const to = new Uint32Array(P.count);
  const trim = new Uint8Array(P.count); if (neck) for (let i = 0; i < P.count; i += 1) if (A.getZ(i) === WEAR.pleat[0] && P.getY(i) > neck[1] - 0.20 && P.getY(i) < neck[1] + 0.08 && Math.hypot(P.getX(i), P.getZ(i) - neck[2]) < 0.16) trim[i] = 1;
  // Round the eyes (1) the cells grow five times slower: in a body's own the skin of a face closed over them, from six metres on. The rest of a head (2) has them half as wide:
  // in whole ones a mouth went askew at five metres, a muzzle's whiskers ran together into white blots and the clerk's spectacles were gone.
  const face = new Uint8Array(P.count);
  if (head >= 0) {
    const eyes = [[0, 0, 0, 0], [0, 0, 0, 0]];                         // left and right: the sum of its corners, and how many
    const its = (i) => B.getX(i) === head;
    for (let i = 0; i < P.count; i += 1) if (its(i) && A.getZ(i) === WEAR.eye[0]) { const e = eyes[P.getX(i) > 0 ? 1 : 0]; e[0] += P.getX(i); e[1] += P.getY(i); e[2] += P.getZ(i); e[3] += 1; }
    for (let i = 0; i < P.count; i += 1) if (its(i)) face[i] = eyes.some(([x, y, z, n]) => n && Math.hypot(P.getX(i) - x / n, P.getY(i) - y / n, P.getZ(i) - z / n) < 0.030) ? 1 : 2;
  }
  // Writing somebody holds, plain and all but black, stays whole: its lines are thinner than any cell.
  const ink = Uint8Array.from({ length: P.count }, (_, i) => (A.getZ(i) === WEAR.plain[0] && /^hand/.test(bones[B.getX(i)]) && Math.max(C.getX(i), C.getY(i), C.getZ(i)) < 0.03 ? 1 : 0));
  const cell = (v, step) => Math.floor(v / step) + 512;
  // A face whose corners moved past each other shows its back, dark, and nothing where backs are not drawn: it is turned round again.
  const [was, is] = [new Float32Array(3), new Float32Array(3)];
  const facing = (to, p, q, r) => {
    const [ux, uy, uz] = [P.getX(q) - P.getX(p), P.getY(q) - P.getY(p), P.getZ(q) - P.getZ(p)];
    const [vx, vy, vz] = [P.getX(r) - P.getX(p), P.getY(r) - P.getY(p), P.getZ(r) - P.getZ(p)];
    to[0] = uy * vz - uz * vy; to[1] = uz * vx - ux * vz; to[2] = ux * vy - uy * vx;
  };
  const turned = (p, q, r, a, b, c) => { facing(was, p, q, r); facing(is, a, b, c); return was[0] * is[0] + was[1] * is[1] + was[2] * is[2] < 0; };
  const lists = [whole];
  for (const step of steps) {
    const first = new Map(); const group = new Uint32Array(P.count); const stands = [];
    for (let n = 0; n < order.length; n += 1) {
      const i = order[n];
      if (ink[i]) { group[i] = stands.length; stands.push(-1 - i); continue; }
      const by = face[i] ? step * (face[i] === 1 ? 0.2 : 0.5) : A.getY(i) > 60 || trim[i] ? Math.min(step, 0.02) : step;      // a light keeps its shape, and so does the edge of a neckline
      const key = ((cell(P.getX(i), by) * 1024 + cell(P.getY(i), by)) * 1024 + cell(P.getZ(i), by)) * 4096 + own[i];
      let g = first.get(key);
      if (g === undefined) { first.set(key, g = stands.length); stands.push(n < seams.length ? -1 - i : i); }
      else if (stands[g] >= 0 && light(i) > light(stands[g])) stands[g] = i;      // the lightest, where no seam is: a sleeve's lining lies in one cell with its outside, and painted it dark
      group[i] = g;
    }
    for (let i = 0; i < P.count; i += 1) { const s = stands[group[i]]; to[i] = s < 0 ? -1 - s : s; }
    const got = [];
    const there = new Set();
    for (let t = 0; t < whole.length; t += 3) {
      const [p, q, r] = [whole[t], whole[t + 1], whole[t + 2]];
      let [a, b, c] = [to[p], to[q], to[r]];
      if (a === b || b === c || c === a) {
        const [ux, uy, uz] = [P.getX(q) - P.getX(p), P.getY(q) - P.getY(p), P.getZ(q) - P.getZ(p)];
        const [vx, vy, vz] = [P.getX(r) - P.getX(p), P.getY(r) - P.getY(p), P.getZ(r) - P.getZ(p)];
        if (Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) > 2 * step * step) got.push(p, q, r);
        continue;
      }
      if (turned(p, q, r, a, b, c)) [b, c] = [c, b];
      while (a > b || a > c) [a, b, c] = [b, c, a];
      const key = (a * 65536 + b) * 65536 + c;
      if (there.has(key)) continue;
      there.add(key);
      got.push(a, b, c);
    }
    lists.push(got);
  }
  const index = new whole.constructor(lists.reduce((n, l) => n + l.length, 0));
  let at = 0;
  const all = lists.map((l) => { index.set(l, at); at += l.length; return [at - l.length, l.length]; });
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  geometry.setDrawRange(...all[0]);
  return all;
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

// What a figure borrows: like, from its file (world-models/town/forecourt.py, like()), is { body, head, limbs: whose, of the same file (limbs: arms,
// hands and feet alone, for a body that is lent without); size: the head's against the
// body; shut: its eyes are; dye: [[the middle colour of a cloth's ramp by day, the ramp it wears instead], ...]; less: those colours, left off, and 'tail'; skin: the ramp of a face's skin, neck's and hands', instead of the head's own; iris, hair: its eyes' two colours, its hair's and beard's ramp }. Each part is rigid to one bone
// and the skeletons are one, joint for joint, so a part is taken from its own joint to this figure's and sized as this one is. What the lender holds stays
// with them, and the body's skin is the head's. Gives pieces as makeFigure() gathers them, and the face that comes with the head.
// build: [how broad, how deep, how far the belly stands out in metres, how thick the limbs, and how thick the neck where it does not go by them] of one whose body is not to be the lender's over again (built());
// years: how old the face is drawn, 0 to 1, whatever that head's are. less may also have 'arms' and 'feet', for who has its own.
const ramped = (x, a, b) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// Where a spot at rest goes for a build. s: the figure's size against 1.72 m; at: its joints; name: the bone the spot is on. Shoulders keep more of their own breadth than the waist, a belly
// hangs over the belt and holds the skirt off below it, a limb is thicker round its own bone and the same again at the wrist and the ankle.
function built([broad, deep, belly, limb, neck = 1 + (limb - 1) * 0.6], own, s, name, p) {
  const [x, y, z] = [p.x / s, p.y / s, p.z / s];
  if (/^(pelvis|spine|chest|neck)$/.test(name)) {
    if (name === 'neck') {                                              // as long as it is from the breast to the head, which is not the same for all
      const [n, h] = [own.get('neck').at[1], own.get('head').at[1]];
      p.y = n + (p.y - n) * ((h - n) / (0.07 * s));
    }
    const wide = name === 'neck' ? neck : 1 + (broad - 1) * (1 - 0.55 * ramped(y, 1.22, 1.42)) * (0.75 + 0.25 * ramped(y, 0.55, 0.92));
    const thick = name === 'neck' ? wide : 1 + (deep - 1) * (1 - 0.70 * ramped(y, 1.25, 1.42)) * (0.60 + 0.40 * ramped(y, 0.55, 0.92));
    const out = belly * (y > 1.06 ? Math.exp(-(((y - 1.06) / 0.135) ** 2)) : 0.42 + 0.58 * ramped(y, 0.82, 1.06)) * ramped(z, -0.01, 0.11) * Math.max(0, 1 - (x / 0.27) ** 2);
    const lap = 1 - ramped(z, 0.20, 0.30);                             // what lies over a sitter's thighs is neither thicker nor further out
    return p.set(p.x + (wide - 1) * Math.min(0.26, Math.max(-0.26, x)) * s, p.y, p.z + (thick - 1) * Math.min(0.18, Math.max(-0.20, z)) * s + (name === 'neck' ? 0 : out * lap * s));
  }
  const part = name.match(/^(upperarm|forearm|thigh|shin)/)?.[0];
  if (!part) return p;
  const { at } = own.get(name);
  const down = Math.min(1, Math.max(0, (at[1] - p.y) / (0.26 * s)));
  // A thin one's round ends, over the joints, are shorter too: the upper arm's stood out below the elbow of a bent one.
  const end = own.get(name.replace('upperarm', 'forearm').replace('thigh', 'shin'))?.at[1] ?? at[1];
  if (p.y > at[1]) p.y = at[1] + (p.y - at[1]) * Math.min(1, limb); else if (end < at[1] && p.y < end) p.y = end + (p.y - end) * Math.min(1, limb);
  const by = part === 'forearm' ? 1 + (limb - 1) * (1 - 0.8 * down) : part === 'shin' ? 1 + (limb - 1) * (1 - 0.7 * Math.min(1, (at[1] - p.y) / (0.40 * s))) : limb;
  return p.set(at[0] + (p.x - at[0]) * by, p.y, at[2] + (p.z - at[2]) * by);
}
// like.hem: [where the skirt or cloak lent ends, where it ends here, how much higher that is a metre to the left, and where the tunic under a cloak ends], metres at 1.72 m. What hangs is drawn out
// or up below the thigh. A cloak's lender has no tunic under it down there: the cloak's own foot, a little drawn in, is that too (under).
const HANGS = 0.80;
const FOOT = [0.50, 0.41];                                             // of a cloak: from here down it is its foot alone, and not what hangs from the forearm; and where its first row of corners below that is
function hemmed([was, to, left = 0, tunic = 0], s, p, under) {
  const y = p.y / s; const ends = Math.min(0.70, to + left * (p.x / s));
  if (under) { p.x *= 0.94; p.z *= 0.94; p.y = (tunic + ((y - was) / (FOOT[1] - was)) * (ends + 0.04 - tunic)) * s; return p; }      // no higher than is seen: it came through over a thigh
  if (y < HANGS) p.y = (HANGS - ((HANGS - y) / (HANGS - was)) * (HANGS - ends)) * s;
  return p;
}
// like.low: [how high a toga's upper edge is at the right hip, before the belly and at the left forearm, and how far to the left of the middle the end over the shoulder lies], metres at 1.72 m. A toga is
// lent as it was laid, across the breast; worn low, round the waist and over the left arm, what of it is above that edge in front is the tunic: cut along the edge, its folds laid flatter, a little nearer the body.
const LOW = [0.014, 0.030, 0.6];                                       // how much nearer, from how far above the edge, and how flat
function lowered({ THREE }, piece, [right, middle, left, strip], own, size, tunic) {
  const { position, normal, color, index, bone } = piece; const on = new Set(['spine', 'chest', 'neck'].map((name) => own.get(name)?.i)); const [, , deep] = own.get('spine').at;
  const spots = Array.from({ length: position.count }, (_, k) => ({ p: new THREE.Vector3().fromBufferAttribute(position, k), n: new THREE.Vector3().fromBufferAttribute(normal, k), c: [color.getX(k), color.getY(k), color.getZ(k)], b: bone(k) }));
  for (const s of spots) {                                             // over the edge, or beside the end that is over the shoulder: how far, metres at 1.72 m
    const [x, y, z] = [s.p.x / size, s.p.y / size, (s.p.z - deep) / size]; const a = Math.min(1, Math.max(0, (x + 0.17) / 0.29));
    const edge = (1 - a) * (1 - a) * right + 2 * a * (1 - a) * (2 * middle - (right + left) / 2) + a * a * left;
    const back = right + 0.02 + (1.45 - right) * Math.min(1, Math.max(0, (x + 0.17) / 0.24)) ** 2.2;      // behind it goes up to that shoulder, hanging a little
    s.over = on.has(s.b) ? Math.min(y - edge - (back - edge) * ramped(-z, 0, 0.05), strip + 0.10 * Math.max(0, 1.45 - y) - x) : -1;
  }
  const cuts = new Map();
  const cut = (i, j) => { const [a, b] = i < j ? [i, j] : [j, i]; const key = a * 1e6 + b; if (!cuts.has(key)) { const [s, q] = [spots[a], spots[b]]; const t = s.over / (s.over - q.over); cuts.set(key, spots.push({ p: s.p.clone().lerp(q.p, t), n: s.n.clone().lerp(q.n, t).normalize(), c: s.c.map((x, k) => x + (q.c[k] - x) * t), b: on.has(s.b) ? s.b : q.b, over: 0 }) - 1); } return cuts.get(key); };
  const sides = [[], []];
  for (let t = 0; t < index.count; t += 3) {
    const at = [0, 1, 2].map((k) => index.getX(t + k)); const up = at.map((i) => spots[i].over > 0); const many = up.filter(Boolean).length;
    if (many % 3 === 0) { sides[many / 3].push(...at); continue; }
    const k = up.indexOf(many === 1); const [a, b, c] = [at[k], at[(k + 1) % 3], at[(k + 2) % 3]]; const [ab, ca] = [cut(a, b), cut(c, a)];      // a: the one that is alone on its side
    sides[many === 1 ? 1 : 0].push(a, ab, ca); sides[many === 1 ? 0 : 1].push(ab, b, c, ab, c, ca);
  }
  return sides.flatMap((list, upper) => {
    if (!list.length) return [];
    const kept = new Map(); for (const i of list) if (!kept.has(i)) kept.set(i, kept.size);
    const got = [...kept.keys()].map((i) => { const s = spots[i]; if (!upper) return s; const by = ramped(s.over, 0, LOW[1]); const out = new THREE.Vector3(s.p.x, 0, s.p.z - deep).normalize(); return { ...s, p: s.p.clone().addScaledVector(out, -LOW[0] * size * by), n: s.n.clone().addScaledVector(out, LOW[2] * by).normalize() }; });
    const flat = (q) => new THREE.BufferAttribute(new Float32Array(got.flatMap((s) => s[q].toArray())), 3);
    return [{ ...piece, ...(upper ? tunic : {}), position: flat('p'), normal: flat('n'), index: new THREE.BufferAttribute(new Uint32Array(list.map((i) => kept.get(i))), 1), color: { itemSize: 4, count: got.length, getX: (k) => got[k].c[0], getY: (k) => got[k].c[1], getZ: (k) => got[k].c[2] }, bone: (k) => got[k].b }];
  });
}
// like.bent: one who leans far over from the waist. A lender stands straight, with the blouse, the belt and the skirt each rigid to a bone of its own, and bent they stood open: the belt and the
// blouse's edge go with the hips instead, and the cloth over them passes from there to the breast's place within a hand's breadth. Each corner is moved in its own bone's frame, to where that is in the pose held.
const GIRT = [1.085, 1.235];                                           // from the blouse's edge to where it is all the breast's, at 1.72 m
function girded({ THREE }, { position, normal, bone }, own, bones, pose) {
  const size = own.get('pelvis').at[1] / 0.98; const at = []; const turn = [];
  for (const [name, parent, [x, y, z]] of bones) {
    const q = bentBy(THREE, pose[name]); const m = new THREE.Matrix4().makeTranslation(x, y, z).multiply(new THREE.Matrix4().makeRotationFromQuaternion(q)).multiply(new THREE.Matrix4().makeTranslation(-x, -y, -z));
    at.push(parent < 0 ? m : at[parent].clone().multiply(m)); turn.push(parent < 0 ? q : turn[parent].clone().multiply(q));
  }
  const [hips, spine, chest] = ['pelvis', 'spine', 'chest'].map((name) => own.get(name).i); const back = new Map([spine, chest].map((i) => [i, [at[i].clone().invert(), turn[i].clone().invert()]]));
  const p = new THREE.Vector3(); const q = new THREE.Vector3(); const by = new THREE.Quaternion();
  for (let i = 0; i < position.count; i += 1) {
    const b = bone(i); if (!back.has(b)) continue;
    p.fromBufferAttribute(position, i); const up = b === spine ? 0 : ramped(p.y / size, ...GIRT); if (up === 1) continue;
    const [place, way] = back.get(b);
    q.copy(p).applyMatrix4(at[hips]); p.applyMatrix4(at[b]).sub(q).multiplyScalar(up).add(q).applyMatrix4(place); position.setXYZ(i, p.x, p.y, p.z);
    p.fromBufferAttribute(normal, i).applyQuaternion(by.slerpQuaternions(turn[hips], turn[b], up)).applyQuaternion(way); normal.setXYZ(i, p.x, p.y, p.z);
  }
}
// mien: [how broad, how high, how deep, how much broader at the jaw] a head is against the one lent, so that two who wear one head are not twins. The shader undoes it before it draws the face (fgMien).
const JAW = (y) => Math.min(1, Math.max(-0.6, (0.070 - y) / 0.09));
// The cloth a figure's tunic is of, by the middle colour of its ramp: the one its right sleeve is made of, for a toga is over the left.
const named = (s, o, i) => s.userData.bones[Math.round(o.geometry.attributes.color.getW(i) * 255)]?.[0] ?? '';
const TUNIC = new WeakMap();
function tunicOf(s) {
  if (TUNIC.has(s)) return TUNIC.get(s);
  let most = 0; let its = null;
  s.traverse((o) => {
    const { ramp, finish } = o.geometry?.userData ?? {};
    if (!ramp || finish !== 'weave') return;
    let n = 0; const on = new Set();
    for (let i = 0; i < o.geometry.attributes.color.count; i += 1) { const name = named(s, o, i); on.add(name); if (name === 'upperarm.R') n += 1; }
    if (n > most && on.has('chest')) [most, its] = [n, ramp[Math.min(1, ramp.length - 1)][0]];
  });
  TUNIC.set(s, its);
  return its;
}
// Who sits has the lap's own folds in the cloth: only what is above the belt is drawn on.
const sits = (pose) => Math.min(pose?.['thigh.L']?.[0] ?? 0, pose?.['thigh.R']?.[0] ?? 0) < -40;
const part_ = (name, seated) => (/arm/.test(name) ? 'sleeve' : seated && name === 'pelvis' ? 'weave' : 'pleat');
// A ball that shines is round, whatever its file has: [centre, radius] of the spots given, if they are a ball's.
function ballOf(THREE, spots) {
  const box = new THREE.Box3().setFromPoints(spots); const mid = box.getCenter(new THREE.Vector3()); const r = spots.reduce((n, p) => n + p.distanceTo(mid), 0) / spots.length;
  const { x, y, z } = box.getSize(new THREE.Vector3());               // and not a hoop's, which are all as far from its middle too
  return spots.length > 11 && Math.min(x, y, z) > 0.8 * Math.max(x, y, z) && spots.every((p) => Math.abs(p.distanceTo(mid) - r) < 0.06 * r) ? [mid, r] : null;
}
// A tunic is one surface from the breast down the arm. It comes as two, a yoke laid over the arm as its first wearer holds it and a sleeve set on; so both are cut back from the joint, the yoke by a
// ball about it and the sleeve straight across, and between the two rims a new shoulder is drawn: from each spot of the one to that of the other, leaving each the way its cloth goes. Its rows turn
// with the arm by thirds, each on a bone of its own after the figure's (makeFigure(), slings): between(w) of the way. cloth: [{ position, normal, color, index, bone, ramp, finish }]; joined: is given the names of the joints that were made.
const TAILOR = { yoke: 0.085, sleeve: 0.100, elbow: 0.050, lining: 0.030, round: 24 };
// The joints, both sides: the bone the one rim is on, the other's, how many rows, and what share of the turn the bones between them have (their numbers go on from the figure's own).
const JOINTS = ['L', 'R'].flatMap((side, n) => [
  { name: 'upperarm.' + side, of: 'chest', first: n * 3, share: [1 / 3, 2 / 3, 1], rows: 7 },
  { name: 'forearm.' + side, of: 'upperarm.' + side, first: 6 + n * 2, share: [1 / 2, 1], rows: 6 },
]);
const EXTRA = 10;
const bentBy = (THREE, turn = [0, 0, 0]) => new THREE.Quaternion().setFromEuler(new THREE.Euler(...turn.map((a) => a * RAD), 'ZYX'));
function tailored({ THREE }, cloth, bones, pose, quick, joined) {
  if (!cloth.length) return [];
  const own = new Map(bones.map(([name, , at], i) => [name, { i, at }]));
  const size = own.get('pelvis').at[1] / 0.98;
  const V = THREE.Vector3; const TAU = 2 * Math.PI; const M = TAILOR.round;
  // Each corner as [where, its normal, its colour, its bone].
  const all = cloth.map(({ position: p, normal: n, color: c, index, bone, ramp }) => ({ ramp, spots: Array.from({ length: p.count }, (_, i) => [new V(p.getX(i), p.getY(i), p.getZ(i)), new V(n.getX(i), n.getY(i), n.getZ(i)), [c.getX(i), c.getY(i), c.getZ(i)], bone(i)]), at: Array.from({ length: index.count }, (_, k) => index.getX(k)) }));
  const mixed = (a, b, k) => [a[0].clone().lerp(b[0], k), a[1].clone().lerp(b[1], k).normalize(), a[2].map((x, q) => x + (b[2][q] - x) * k)];
  for (const { name, of, first: slot, share, rows: many } of quick || bones.length + EXTRA > PARTS ? [] : JOINTS) {
    const { i: arm, at } = own.get(name); const { i: trunk } = own.get(of); const joint = new V(...at); const out = Math.sign(at[0]); const elbow = of !== 'chest';
    const on = bentBy(THREE, pose[name]);
    if (elbow && (on.angleTo(new THREE.Quaternion()) < 0.05 || !all.some(({ spots }) => spots.some((s) => s[3] === arm)))) continue;      // a sleeve that ends above it, or a straight arm
    const yoke = TAILOR.yoke + 0.032 * ramped(cloth[0].was?.[name]?.angleTo(on) ?? 0, 0.25, 0.70);      // made over a raised arm it stands high round it: more of it goes for a lowered one
    // Round each rim by an angle: about the way the one bone goes on, and the same frame turned to the other. hand: which way round that is.
    const way = elbow ? new V(0, -1, 0) : new V(out, 0, 0); const hand = elbow ? -1 : out; const down = new V(0, -1, 0).applyQuaternion(on); const turn = new THREE.Quaternion().setFromUnitVectors(way, down);
    
    // Where the first wearer held the arm out the flank went out with it: what of it is where this one's sleeve is goes back to the inner side of that.
    const inner = way.clone().negate().addScaledVector(down, way.dot(down)); const beside = ramped(inner.length(), 0.6, 0.9); inner.normalize();
    if (!elbow && beside) for (const { spots } of all) for (const [p, , , b] of spots) if (b === trunk && p.x * out > 0) {
      const d = p.clone().sub(joint).divideScalar(size); const along = d.dot(down); const m = d.dot(inner); d.addScaledVector(down, -along).addScaledVector(inner, -m);
      if (m < 0.064) p.addScaledVector(inner, size * (0.064 - m) * 0.9 * beside * ramped(along, 0.02, 0.07) * (1 - ramped(along, 0.16, 0.25)) * (1 - ramped(d.length(), 0.075, 0.120)));
    }
    const frames = [0, 1].map((k) => (elbow ? [new V(0, 0, 1), new V(1, 0, 0)] : [new V(0, 1, 0), new V(0, 0, 1)]).map((e) => (k ? e.applyQuaternion(turn) : e))); const q = new V();
    const rims = [new Map(), new Map()];                               // the cut's corners by where they are, on the one bone and on the other, each with those after it
    const node = (s, k) => {
      const key = s[0].toArray().map((x) => Math.round(x * 5000)).join(); const has = rims[k].get(key); if (has) { has.s[1].add(k ? s[1].clone().applyQuaternion(on) : s[1]); return has; }
      const p = s[0].clone(); const m = s[1].clone(); if (k) { p.sub(joint).applyQuaternion(on).add(joint); m.applyQuaternion(on); }
      q.copy(p).sub(joint); const [y, z] = frames[k].map((e) => q.dot(e)); const made = { s: [p, m, s[2]], a: Math.atan2(z, y), r: Math.hypot(y, z), next: [] }; rims[k].set(key, made); return made;
    };
    const kept = all.map(({ spots, at: at_ }) => {
      const made = new Map(); const left = [];
      const far = spots.map(([p, m, , b]) => {
        if (b !== arm && b !== trunk) return 1;
        const [x, y, z] = [(p.x - at[0]) / size, (p.y - at[1]) / size, (p.z - at[2]) / size];
        const lining = (b === arm || elbow) && x * m.x + z * m.z < -0.7 * Math.hypot(x, z) ? TAILOR.lining : 0;      // ends further off, or it would come through
        if (elbow) return Math.abs(y) - TAILOR.elbow - lining + (b === arm ? (y > 0 ? -1 : 0) : y < 0 ? -1 : 0);
        if (b === arm) return -y - TAILOR.sleeve - lining;
        return p.x * out <= 0 ? 1 : Math.min(Math.hypot(Math.min(x * out, 0), y, z) - yoke, Math.max(0.02 - x * out, -0.15 - y));      // and all that goes on outward along the arm
      });
      const between = (a, b) => { const key = Math.min(a, b) * 65536 + Math.max(a, b); if (!made.has(key)) { made.set(key, spots.length); spots.push([...mixed(spots[a], spots[b], far[a] / (far[a] - far[b])), spots[a][3]]); } return made.get(key); };
      for (let t = 0; t < at_.length; t += 3) {
        const three = at_.slice(t, t + 3);
        if (three.every((i) => far[i] >= 0)) { left.push(...three); continue; }
        if (three.every((i) => far[i] < 0)) continue;
        const poly = []; const edge = [];
        three.forEach((a, k) => { const b = three[(k + 1) % 3]; if (far[a] >= 0) poly.push(a); if (far[a] >= 0 !== far[b] >= 0) { const m = between(a, b); poly.push(m); edge[far[a] >= 0 ? 0 : 1] = m; } });
        for (let k = 2; k < poly.length; k += 1) left.push(poly[0], poly[k - 1], poly[k]);
        const [from, to] = edge.map((m) => node(spots[m], spots[three[0]][3] === arm ? 1 : 0)); if (from !== to) { from.next.push(to); to.led = true; }
      }
      return left;
    });
    const rings = rims.map((rim, k_) => {
      let best = null;                                                 // the line that goes once round, the way the outside does: the lining's goes the other
      const sense = k_ ? hand : -hand;
      const loose = [];                                                // where a shawl hides the yoke its cloth is left out, and the rim is in pieces
      for (const from of [...rim.values()].sort((p, q_) => !!p.led - !!q_.led)) while (from.next.length) {
        const line = []; let [s, sum, wide] = [from, 0, 0];
        while (s && !(line.length && s === from)) { line.push({ ...s }); const to = s.next.pop(); if (!to) { sum += wrap(from.a - s.a); break; } sum += wrap(to.a - s.a); wide += s.r; s = to; }
        wide /= line.length;
        if (sum * sense > 5.5 && (!best || wide > best.wide)) best = { line, wide }; else if (from !== s) loose.push({ line, sum: line.reduce((n_, p, i) => n_ + (i ? wrap(p.a - line[i - 1].a) : 0), 0) });
      }
      if (!best) {
        const own_ = loose.filter((l) => l.sum * sense > 0); if (own_.reduce((n_, l) => n_ + Math.abs(l.sum), 0) < 3) return null;
        best = { line: own_.sort((p, q_) => (p.line[0].a - q_.line[0].a) * sense).flatMap((l) => l.line) };
      }
      const { line } = best; if (sense < 0) line.reverse();
      // From its top on, its angle never going back where a fold does.
      const first = line.reduce((m, s, i) => (Math.abs(s.a) < Math.abs(line[m].a) ? i : m), 0); const rim_ = [...line.slice(first), ...line.slice(0, first)];
      let at_ = rim_[0].a; let last = at_; rim_.forEach((s, i) => { if (i) { at_ += wrap(s.a - line[(first + i - 1) % line.length].b); last = Math.max(last, Math.min(at_, rim_[0].a + TAU)); } s.b = s.a; s.a = last; s.s[1].normalize(); });
      const even = Array.from({ length: M }, (_, k) => {                // and as many spots as the joint has lines, evenly round it
        const a = rim_[0].a + (((k * TAU) / M - rim_[0].a) % TAU + TAU) % TAU; const i = Math.max(0, rim_.findLastIndex((s) => s.a <= a)); const [p, r] = [rim_[i], rim_[(i + 1) % rim_.length]]; const span = i + 1 < rim_.length ? r.a - p.a : rim_[0].a + TAU - p.a;
        return { s: mixed(p.s, r.s, span > 1e-6 ? (a - p.a) / span : 0) };
      });
      return { even, rim: rim_ };
    });
    if (!rings[1] && !elbow) { all.forEach((piece, i) => { piece.at = kept[i]; }); continue; }      // under a toga, where the tunic has no sleeve: nothing of it is over the arm
    if (rings.some((r) => !r)) continue;
    all.forEach((piece, i) => { piece.at = kept[i]; });
    // Every line of it is a curve between the two rims: it leaves each the way the cloth there goes, the less so the more that is away from the other.
    const lines = rings[0].even.map(({ s: a }, k) => {
      const b = rings[1].even[k].s; const to = b[0].clone().sub(a[0]); const long = to.length() || 1e-6; to.divideScalar(long);
      const close = 1 - ramped(long / size, 0.050, 0.100);              // in the pit of the arm the one rim lies behind the other: straight to it there, or the cloth stands off in a lip
      const along = (s, d, way_) => { d.addScaledVector(s[1], -d.dot(s[1])).normalize(); d.lerp(to, close * ramped(-way_ * to.dot(s[1]), -0.1, 0.4)).normalize(); return d.multiplyScalar(long * (elbow ? 1.35 : 1) * (0.15 + 0.85 * ramped(d.dot(to), -0.5, 0.5))); };      // round an elbow's point it goes further out, or the arm in it comes through
      const [ta, tb] = [along(a, elbow ? way.clone() : joint.clone().sub(a[0]), 1), along(b, down.clone(), -1)];
      return Array.from({ length: many - 1 }, (_, i) => { const t = (i + 1) / many; const [t2, t3] = [t * t, t * t * t]; const s = mixed(a, b, t); s[0].copy(a[0]).multiplyScalar(2 * t3 - 3 * t2 + 1).addScaledVector(ta, t3 - 2 * t2 + t).addScaledVector(b[0], 3 * t2 - 2 * t3).addScaledVector(tb, t3 - t2); return s; });
    });
    lines.forEach((line, k) => line.forEach((s, i) => { const row = (d) => (i + d < 0 ? rings[0].even[k].s : i + d >= line.length ? rings[1].even[k].s : line[i + d])[0]; const n_ = lines[(k + 1) % M][i][0].clone().sub(lines[(k + M - 1) % M][i][0]).cross(row(1).clone().sub(row(-1))).multiplyScalar(hand); if (n_.lengthSq() > 1e-12) s[1].copy(n_.normalize()); }));
    const rows = [rings[0].rim, ...Array.from({ length: many - 1 }, (_, i) => lines.map((line, k) => ({ s: line[i], a: (k * TAU) / M }))), rings[1].rim];
    const spots = []; const at_ = []; const starts = rows.map((row, i) => { const w = Math.round((share.length * i) / many); const from = spots.length; for (const { s } of row) spots.push([...s, w ? bones.length + slot + w - 1 : trunk]); return from; });
    for (let r = 0; r < rows.length - 1; r += 1) {
      const [a, b] = [rows[r], rows[r + 1]]; let [i, j] = [0, 0];
      const angle = (row, k) => (k < row.length ? row[k].a : row[k - row.length].a + TAU);
      while (i < a.length || j < b.length) {
        const [p, q] = [starts[r] + (i % a.length), starts[r + 1] + (j % b.length)];
        const first = j >= b.length || (i < a.length && angle(a, i + 1) <= angle(b, j + 1)); const next = first ? starts[r] + ((i + 1) % a.length) : starts[r + 1] + ((j + 1) % b.length);
        at_.push(...(hand > 0 ? [p, next, q] : [p, q, next]));
        if (first) i += 1; else j += 1;
      }
    }
    all.push({ ramp: all[0].ramp, spots, at: at_ }); joined?.add(name);
  }
  const seated = sits(pose); const part = (b) => part_(bones[b]?.[0] ?? (b - bones.length < 6 ? 'chest' : 'forearm'), seated);
  return all.flatMap(({ ramp, spots, at }) => ['pleat', 'sleeve', 'weave'].flatMap((finish) => {      // its sleeves have their folds round the arm and not round the body
    const mine = new Map(); const index = [];
    for (let t = 0; t < at.length; t += 3) if (part(spots[at[t]][3]) === finish) for (const k of at.slice(t, t + 3)) { if (!mine.has(k)) mine.set(k, mine.size); index.push(mine.get(k)); }
    if (!index.length) return [];
    const got = [...mine.keys()].map((k) => spots[k]); const flat = (q) => new THREE.BufferAttribute(new Float32Array(got.flatMap((s) => s[q].toArray())), 3);
    return [{ finish, ramp, position: flat(0), normal: flat(1), index: new THREE.BufferAttribute(new Uint32Array(index), 1), color: { itemSize: 4, count: got.length, getX: (k) => got[k][2][0], getY: (k) => got[k][2][1], getZ: (k) => got[k][2][2] }, bone: (k) => got[k][3] }];
  }));
}
const PLAIN = [1, 1, 0, 1];
const DRAWN = 0.36;                                                    // how much of a cloak's flare is left
function lent({ THREE }, source, bones, joined) {
  const { like, pose = {} } = source.userData;
  const own = new Map(bones.map(([name, , at], i) => [name, { i, at }]));
  const dye = new Map(like.dye);
  const v = new THREE.Vector3();
  const out = [];
  let face = null;
  const of = (name) => {
    const s = source.kin ? source.kin('fig-' + name) : source.parent.getObjectByName('fig-' + name);
    if (!s) throw new Error('village: ' + source.name + ' borrows from ' + name + ', who is not in its file');
    unpack(s);
    s.updateMatrixWorld(true);
    return s;
  };
  const [body, head, limbs, holds] = [like.body, like.head, like.limbs, like.holds].map((name) => name && of(name));
  // How every bone is turned in a pose, all the way from the ground; and by how much, seen from this one's bone, what hung from another's has to turn to hang as it did there.
  const stance = (list, held) => {
    const all = [];
    for (const [name, parent] of list) {
      const own_ = new THREE.Quaternion().setFromEuler(new THREE.Euler(...(held[name] ?? [0, 0, 0]).map((a) => a * RAD), 'ZYX'));
      all.push(parent < 0 ? own_ : all[parent].clone().multiply(own_));
    }
    return new Map(list.map(([name], i) => [name, all[i]]));
  };
  const mine = stance(bones, pose);
  const quick = !!source.kin;                                          // of the coarse copy, seen from eighteen metres: no folds, no shoulders put right, no normals of a build
  const tunic = body && !quick && tunicOf(body);
  const under_ = body && like.hem?.[3] && tunicOf(body);               // what a cloak drawn up shows, in the coarse copy too
  const cloth = [];                                                    // the tunic, for tailored()
  const plumb = (s) => { const theirs = stance(s.userData.bones, s.userData.pose ?? {}); return (name) => mine.get(name).clone().invert().multiply(theirs.get(name)); };
  const pelvis = (list) => list.find(([name]) => name === 'pelvis')[2][1];
  const leant = (normal, by, drawn = () => false) => {
    const N = new Float32Array(normal.count * 3);
    for (let i = 0; i < normal.count; i += 1) {
      v.set(normal.getX(i), normal.getY(i), normal.getZ(i)).applyQuaternion(by(i));
      if (drawn(i)) v.setZ(v.z / DRAWN).normalize();
      v.toArray(N, i * 3);
    }
    return new THREE.BufferAttribute(N, 3);
  };
  const flesh = (s, on) => { let r = null; s.traverse((o) => { const u = o.geometry?.userData; if (!r && u?.ramp && (u.finish === 'skin' || u.finish === 'fur' || u.finish === 'scale') && on(o)) r = u; }); return r; };
  // A normal, by how the spots about it are moved: here, and go(d) a little further along d.
  const turned_ = (n, here, go, e) => {
    const [dx, dy, dz] = [go('x'), go('y'), go('z')]; for (const d of [dx, dy, dz]) d.sub(here).divideScalar(e);
    const { x, y, z } = n;
    return n.set((dy.y * dz.z - dy.z * dz.y) * x + (dz.y * dx.z - dz.z * dx.y) * y + (dx.y * dy.z - dx.z * dy.y) * z, (dy.z * dz.x - dy.x * dz.z) * x + (dz.z * dx.x - dz.x * dx.z) * y + (dx.z * dy.x - dx.x * dy.z) * z, (dy.x * dz.y - dy.y * dz.x) * x + (dz.x * dx.y - dz.y * dx.x) * y + (dx.x * dy.y - dx.y * dy.x) * z).normalize();
  };
  const joints = (s) => s.userData.bones.map(([name, , at]) => ({ name, at }));
  const partOf = (o, i) => Math.round(o.geometry.attributes.color.getW(i) * 255);
  const has = (s, name) => { const n = joints(s).findIndex((b) => b.name === name); return (o) => { for (let i = 0; i < o.geometry.attributes.color.count; i += 1) if (partOf(o, i) === n) return true; return false; }; };
  const skin = flesh(head ?? source, has(head ?? source, 'head'));
  for (const [role, s] of [['body', body], ['head', head], ['limbs', limbs]]) {
    if (!s) continue;
    const top = role === 'head';
    const theirSkin = flesh(s, has(s, 'hand.L')) ?? flesh(s, has(s, 'neck'));      // a body whose arms are lent too has its skin at the neck alone
    const flesh_ = theirSkin?.finish;
    const bare = JSON.stringify(theirSkin?.ramp);
    const theirs = joints(s);
    const byName = new Map(theirs.map((b) => [b.name, b]));
    const times = pelvis(bones) / pelvis(s.userData.bones);
    const hang = like.plumb && role === 'body' ? plumb(s)('chest') : null;
    const behind = -0.19 * pelvis(bones);
    const size = pelvis(bones) / 0.98;
    const headSize = s.userData.face?.head[3] ?? 1;
    // Where the lender's other arm is held more as this one is, the sleeve is that side's, seen in a mirror.
    const euler = (held, side) => bentBy(THREE, held?.['upperarm.' + side]);
    const held_ = role === 'body' && Object.fromEntries(['L', 'R'].map((side) => ['upperarm.' + side, euler(s.userData.pose, side)]));
    const twins = role === 'body' && tunic ? ['L', 'R'].filter((side) => { const on = euler(pose, side); const same = euler(s.userData.pose, side).angleTo(on); const { x, y, z, w } = euler(s.userData.pose, side === 'L' ? 'R' : 'L'); return same > 0.6 && new THREE.Quaternion(x, -y, -z, w).angleTo(on) < same - 0.2; }) : [];
    const palm = role === 'body' && like.palm && (like.palm === 'R' ? 'R' : 'L');      // this hand of the lender's is closed round something, or open where a fist is wanted: its other one, in a mirror, instead
    const reach = (side) => { const [a, b] = ['upperarm.', 'forearm.'].map((n) => theirs.find((q) => q.name === n + side).at); return v.toArray().reduce((n, x, k) => n + (x - a[k]) * (b[k] - a[k]), 0) / a.reduce((n, x, k) => n + (b[k] - x) ** 2, 0); };      // how far down the upper arm the spot in v is
    const laidOn = (o, under = false, legs = false) => {
      if (!o.isMesh) return;
      const { ramp, finish } = o.geometry.userData;
      const middle = ramp[Math.min(1, ramp.length - 1)][0];
      if (!top && like.less.includes(middle)) return;
      const hangs = role === 'body' && finish === 'weave' && middle === tunic;
      const { position, normal, color } = o.geometry.attributes;
      const own_ = !top && JSON.stringify(ramp) === bare;               // arms, hands and feet: a frog's are a frog's, whoever the body is of
      const washed = like.clean && role === 'limbs' && own_;           // the street's dust (the shader's, on skin) is paler than a dark man: on him from far off it was pale feet
      const at = [];
      const kept = new Map();
      const asked = new Int8Array(position.count);                     // each corner is asked once: it is in half a dozen faces
      const took = (i) => (asked[i] ||= takes(i) ? 1 : -1) > 0;
      const takes = (i) => {
        const { name } = theirs[partOf(o, i)];
        if (/^(shin|foot)/.test(name) && role === 'body' && like.less.includes('feet') && (own_ || middle === '#cfc2b0' || finish === 'hide')) return false;      // and its boots
        if (/^(upperarm|forearm|hand)/.test(name) && role === 'limbs' && like.less.includes('feet') && !like.less.includes('arms')) return false;
        if (/^tail/.test(name) && like.less.includes('tail')) return false;
        if (palm && name === 'hand.' + palm) return false;
        if ((name === 'head' || /^tail/.test(name) || (name === 'pelvis' && finish === 'skin')) !== top || !own.has(name)) return false;      // the tail is the head's
        if (role === 'body' && like.less.includes('arms') && (own_ || middle === '#cfc2b0') && /^(upperarm|forearm|hand)/.test(name)) return false;      // who has wings has them of its own
        if (role === 'limbs' && !(/^(upperarm|forearm|hand|shin|foot)/.test(name) && (JSON.stringify(ramp) === bare || (finish === 'hide' && /^foot/.test(name))))) return false;
        if (/^hand/.test(name) && !own_ && finish !== 'nail' && middle !== '#cfc2b0') return false;         // but a paw's claws
        if (role === 'limbs' && /^upperarm/.test(name) && (v.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld), reach(name.at(-1))) < 0.45) return false;      // an arm thicker than the sleeve lent with it came through the cloth
        return !(name === 'chest' && finish === 'skin' && v.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld).y < pelvis(s.userData.bones) * 1.385);      // a child in the arm
      };
      const MIRROR = position.count;                                   // a corner's number with this over it is that corner in the mirror
      const whose = (i) => { const b = theirs[partOf(o, i % MIRROR)]; return i < MIRROR || !/[.][LR]$/.test(b.name) ? b : byName.get(b.name.slice(0, -1) + (b.name.endsWith('L') ? 'R' : 'L')); };
      const spot = (i) => { v.fromBufferAttribute(position, i % MIRROR).applyMatrix4(o.matrixWorld); if (i >= MIRROR) v.x = -v.x; return v; };
      const index = o.geometry.index;
      for (let t = 0; t < index.count; t += 3) {
        const three = [0, 1, 2].map((k) => index.getX(t + k));
        if (!(took(three[0]) && took(three[1]) && took(three[2]))) continue;
        if (washed && /^(shin|foot)/.test(theirs[partOf(o, three[0])].name) !== legs) continue;
        if (under && !three.every((i) => theirs[partOf(o, i)].name === 'spine' && spot(i).y * times < FOOT[0] * size)) continue;
        const add = (list) => { for (const i of list) { if (!kept.has(i)) kept.set(i, kept.size); at.push(kept.get(i)); } };
        const { name } = theirs[partOf(o, three[0])]; const side = hangs && /arm/.test(name) && name.at(-1);
        if (!twins.includes(side)) add(three);
        if ((palm && name === (palm === 'L' ? 'hand.R' : 'hand.L')) || (side && twins.includes(side === 'L' ? 'R' : 'L'))) add([three[0], three[2], three[1]].map((i) => i + MIRROR));
      }
      if (washed && !legs) laidOn(o, under, true);
      if (!at.length) return;
      const from = [...kept.keys()];
      const hung = hang && middle === like.plumb;                      // a cloak draped on one who bends over a table
      const draws = like.hem && role === 'body' && finish === 'weave';
      const P = new Float32Array(from.length * 3);
      const N = !top && (like.build || hangs || (palm && from.some((i) => i >= MIRROR))) ? new Float32Array(from.length * 3) : top && like.mien ? new Float32Array(from.length * 3) : null;
      from.forEach((i, k) => {
        const b = whose(i);
        const to = own.get(b.name).at;
        spot(i);
        if (role === 'limbs' && /^upperarm/.test(b.name)) { const f = 0.74 + 0.26 * ramped(reach(b.name.at(-1)), 0.60, 0.86); v.x = b.at[0] + (v.x - b.at[0]) * f; v.z = b.at[2] + (v.z - b.at[2]) * f; }      // drawn in where the sleeve is, and there when it rides up
        if (N && !top) {                                                       // moved to its build, and its normal by how the spots about it are moved
          const bone = b.name;
          const n = new THREE.Vector3(normal.getX(i % MIRROR) * (i < MIRROR ? 1 : -1), normal.getY(i % MIRROR), normal.getZ(i % MIRROR));
          v.sub(new THREE.Vector3(...b.at));
          if (hung) v.applyQuaternion(hang);
          v.multiplyScalar(times).add(new THREE.Vector3(...to));
          const shape = !like.build ? PLAIN : hangs || finish !== 'weave' ? like.build : like.build.map((x, k) => (k === 3 ? Math.max(1, x) : x));      // a mantle's sleeve is no thinner for a thin arm: it stood off from what hangs over it
          const moved = like.build || bone === 'neck'; const e = 0.004 * size;      // one of the lender's own build is where the lender is
          const go = (d) => { const q = v.clone(); if (d) q[d] += e; built(shape, own, size, bone, q); return draws && /^(pelvis|spine)$/.test(bone) ? hemmed(like.hem, size, q, under) : q; };
          const here = moved ? go() : v;
          if (hung) n.applyQuaternion(hang);
          (moved && !quick ? turned_(n, here, go, e) : n.normalize()).toArray(N, k * 3);
          here.toArray(P, k * 3);
          return;
        }
        const by = b.name === 'head' ? times * like.size : times;
        v.set(...[0, 1, 2].map((a) => (v.getComponent(a) - b.at[a]) * by));
        if (hung) {
          v.applyQuaternion(hang);
          if (v.z < behind) v.z = behind + (v.z - behind) * DRAWN;       // and cut wide, to clear a bent back: drawn in to a straight one
        }
        if (N && b.name === 'head') {
          const [broad, high, deep, jaw] = like.mien; const by_ = broad * (1 + jaw * JAW(v.y / (headSize * by)));
          v.set(v.x * by_, v.y * high, v.z * deep);
          new THREE.Vector3(normal.getX(i) / by_, normal.getY(i) / high, normal.getZ(i) / deep).normalize().toArray(N, k * 3);
        } else if (N) new THREE.Vector3(normal.getX(i), normal.getY(i), normal.getZ(i)).toArray(N, k * 3);
        P.set([0, 1, 2].map((a) => v.getComponent(a) + to[a]), k * 3);
      });
      const pick = (a, size) => ({ itemSize: size, count: from.length, getX: (k) => a.getX(from[k] % MIRROR), getY: (k) => a.getY(from[k] % MIRROR), getZ: (k) => a.getZ(from[k] % MIRROR) });
      // The shade was laid in the lender's pose: an armpit's is on the outside of a sleeve in another. So an arm keeps little of it, and the breast not all.
      // And the yoke of a tunic, laid over a raised arm, ends dark where a lowered one uncovers it.
      const out_ = Math.abs(theirs.find((b) => b.name === 'upperarm.L').at[0]) * 0.72;
      const least = from.map((i) => {
        const { name } = whose(i);
        const yoke = finish === 'weave' && name === 'chest' && Math.abs(spot(i).x) > out_;
        return top ? [0, 0] : hangs && (yoke || /arm/.test(name)) ? [0.92, 0.74] : yoke || /arm|hand/.test(name) ? [0.74, 0.5] : [0.5, 0.25];
      });
      const laid = { ...pick(color, 4), getX: (k) => Math.max(least[k][0], color.getX(from[k] % MIRROR)), getY: (k) => Math.max(least[k][1], color.getY(from[k] % MIRROR)), getZ: (k) => Math.max(finish === 'weave' && least[k][0] > 0.7 ? 0.27 : 0, color.getZ(from[k] % MIRROR)) };
      const shut = top && like.shut && (finish === 'eye' || finish === 'glow');      // asleep: the ball of the eye is the lid's
      const piece = {
        finish: washed && legs ? 'nail' : shut || (own_ && finish === flesh_) ? skin.finish : hangs ? 'pleat' : finish, color: laid, position: new THREE.BufferAttribute(P, 3), normal: N ? new THREE.BufferAttribute(N, 3) : hung ? leant(pick(normal, 3), () => hang, (k) => P[k * 3 + 2] - own.get('chest').at[2] < behind) : pick(normal, 3), index: new THREE.BufferAttribute(new Uint32Array(at), 1),
        bone: (k) => own.get(whose(from[k]).name).i,
        ramp: under ? dye.get(under_) : shut ? like.skin ?? skin.ramp : dye.get(middle) ?? (own_ || (!top && finish === 'nail') || (top && like.skin && JSON.stringify(ramp) === JSON.stringify(skin.ramp)) ? like.skin ?? skin.ramp : finish === 'eye' && like.iris ? [...ramp.slice(0, 2), ...like.iris, ...ramp.slice(4)] : top && finish === 'hair' && like.hair ? like.hair : ramp),
      };
      if (hangs) piece.was = held_;
      if (like.bent && role === 'body') { if (!N) piece.normal = leant(piece.normal, () => new THREE.Quaternion()); girded({ THREE }, piece, own, bones, pose); }
      if (like.low && role === 'body' && finish === 'weave' && !under && middle !== tunicOf(body)) { out.push(...lowered({ THREE }, piece, like.low, own, size, { ramp: dye.get(tunicOf(body)), finish: quick ? 'weave' : 'pleat' })); } else (piece.finish === 'pleat' ? cloth : out).push(piece);
      if (!under && role === 'body' && under_ && finish === 'weave' && middle !== under_) laidOn(o, true);      // and the tunic under a cloak
    };
    s.traverse((o) => laidOn(o));
    if (top && s.userData.face) face = { ...s.userData.face, hair: like.hair ?? s.userData.face.hair, at: s.userData.face.at.map((n, i) => (i === 9 ? 0 : i === 3 && like.years !== undefined ? like.years : i === 5 && like.beard !== undefined ? like.beard : n)), head: [...own.get('head').at, s.userData.face.head[3] * times * like.size], mien: like.mien };
  }
  out.push(...tailored({ THREE }, cloth, bones, pose, quick, joined));
  // What is in the hands, if another has the same.
  if (holds) {
    const theirs = joints(holds);
    const times = pelvis(bones) / pelvis(holds.userData.bones);
    const by = plumb(holds);
    const turned = theirs.map(({ name }) => by(name));
    holds.traverse((o) => {
      if (!o.isMesh) return;
      const { ramp, finish } = o.geometry.userData;
      const { position, normal, color } = o.geometry.attributes;
      const P = new Float32Array(position.count * 3);
      for (let i = 0; i < position.count; i += 1) {
        const b = theirs[partOf(o, i)];
        v.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld);
        v.set(...[0, 1, 2].map((a) => (v.getComponent(a) - b.at[a]) * times)).applyQuaternion(turned[partOf(o, i)]);
        if (/^(pelvis|spine)$/.test(b.name)) { const [mine_, his] = [like.build, holds.userData.like?.build].map((w) => w ?? PLAIN); v.x *= mine_[0] / his[0]; v.z *= mine_[1] / his[1]; }      // at the belt: as far out as the one is broad who wears it
        P.set([0, 1, 2].map((a) => v.getComponent(a) + own.get(b.name).at[a]), i * 3);
      }
      out.push({ finish, color: { itemSize: 4, count: color.count, getX: (i) => color.getX(i), getY: (i) => color.getY(i), getZ: (i) => color.getZ(i) }, ramp, position: new THREE.BufferAttribute(P, 3), normal: leant(normal, (i) => turned[partOf(o, i)]), index: o.geometry.index, bone: (i) => own.get(theirs[partOf(o, i)].name).i });
    });
  }
  return { parts: out, face };
}

// Each corner the colour of its place on its primitive's ramp. ramps: [{ at: the file's colour attribute, stops: [colour, ...] }], as they were gathered.
function dyed(geometry, ramps) {
  const c = geometry.attributes.color.array;
  let done = 0;
  for (const { at, stops } of ramps) for (let i = 0; i < at.count; i += 1, done += 1) {
    const k = at.getZ(i) * (stops.length - 1);
    const a = stops[Math.min(stops.length - 1, Math.floor(k))];
    const b = stops[Math.min(stops.length - 1, Math.floor(k) + 1)];
    for (const [j, key] of ['r', 'g', 'b'].entries()) c[done * 3 + j] *= a[key] + (b[key] - a[key]) * (k % 1);
  }
}

// Everybody of a district in one draw. They stand in one geometry, each at all its levels, and what sets one apart from the next (how its parts are turned, where it stands,
// its face) is a row of a small picture the shader reads, written anew for whoever is in the frame. Their own meshes stay in the scene undrawn, their material not visible: whether one is seen,
// and at which level, is asked of those as it always was, and what hangs on them (a shade, a glow) is drawn with them. userData.drawn: the ids in the last frame. breathe: awaited between one figure and the next, for whoever builds in slices.
const LAMP = 0.46;                                                    // how strong the light somebody carries is on themselves
export async function throng(ctx, uniforms, figures, breathe = async () => {}) {
  const { THREE, mode } = ctx;
  const all = figures.filter((f) => f.turns);
  if (!all.length) return null;
  await breathe();
  const verts = all.reduce((n, f) => n + f.geometry.attributes.position.count, 0);
  const geometry = new THREE.BufferGeometry();
  for (const [name, { array, itemSize, normalized }] of Object.entries(all[0].geometry.attributes)) {
    const whole = new array.constructor(verts * itemSize);
    let at = 0;
    for (const f of all) {
      const a = f.geometry.attributes[name];
      whole.set(a.array, at);
      a.array = whole.subarray(at, at + a.array.length);               // it is kept once
      at += a.array.length;
    }
    geometry.setAttribute(name, new THREE.BufferAttribute(whole, itemSize, normalized));
    await breathe();
  }
  const who = new Uint8Array(verts * 4);
  const index = new Uint32Array(all.reduce((n, f) => n + f.geometry.index.count, 0));
  const first = [];
  let base = 0;
  let at = 0;
  for (const [i, f] of all.entries()) {
    const { index: own, attributes } = f.geometry;
    for (let k = 0; k < attributes.position.count; k += 1) who[(base + k) * 4] = i;
    for (let k = 0; k < own.count; k += 1) index[at + k] = own.array[k] + base;
    first.push(at);
    base += attributes.position.count;
    at += own.count;
    await breathe();
  }
  geometry.setAttribute('fgWho', new THREE.BufferAttribute(who, 4));
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  const stands = PARTS * 4 + 3;                                       // a row: the bones, the legs under a tunic (GIVE), and from here how it stands, its face, its light
  const wide = stands + 13;
  const page = new Float32Array(wide * all.length * 4);
  const unseen = new THREE.MeshBasicMaterial({ visible: false });     // not their own, unseen: the card would make its program, for nobody
  const book = new THREE.DataTexture(page, wide, all.length, 1023, 1015);                 // three's RGBAFormat and FloatType, names rig.js does not hand on
  all.forEach((f, i) => {
    const row = (i * wide + stands + 4) * 4;
    page.set(f.fg.fgHead.value, row);
    page.set(f.fg.fgAt.value, row + 4);
    page.set([...f.fg.fgHairs.value, f.fg.fgHeadPart.value], row + 20);
    if (f.lamp) page.set(f.lamp.tint.toArray(), row + 28);
    page[row + 31] = f.fg.fgSize.value;
    page.set(f.fg.fgMien.value, row + 32);
    f.mesh.material.dispose();
    f.mesh.material = unseen;
  });
  const material = dress(villageMaterial(ctx, mode, uniforms, { parts: new Float32Array(PARTS * 16) }), ctx, null, -1, book);
  material.addEventListener('dispose', () => book.dispose());
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = 'village-throng';
  mesh.renderOrder = -11;
  mesh.frustumCulled = false;
  Object.assign(mesh, { isBatchedMesh: true, _matricesTexture: null, _indirectTexture: null, _colorsTexture: null, _multiDrawStarts: new Int32Array(all.length), _multiDrawCounts: new Int32Array(all.length), _multiDrawCount: 0 });
  const eye = new THREE.Matrix4();
  const mid = new THREE.Vector3();
  const outside = (e, { x, y, z }, r) => {
    for (let k = 0; k < 5; k += 1) {                                   // the frame's four sides, and what is behind the eye
      const [s, i] = k < 4 ? [k % 2 ? 1 : -1, k >> 1] : [0, 0];
      const [a, b, c, d] = [0, 4, 8, 12].map((q) => e[q + 3] + s * e[q + i]);
      if (a * x + b * y + c * z + d < -r * Math.hypot(a, b, c)) return true;
    }
    return false;
  };
  mesh.onBeforeRender = (renderer, scene, camera) => {
    eye.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    const seen = [];
    all.forEach((f, i) => {
      if (!f.mesh.visible || f.worn) return;                           // worn: they stand there in a body of their own (near.js)
      const { center, radius } = f.geometry.boundingSphere;
      if (!outside(eye.elements, mid.copy(center).applyMatrix4(f.mesh.matrixWorld), radius)) seen.push([mid.distanceToSquared(camera.position), i]);
    });
    seen.sort((p, q) => p[0] - q[0]).forEach(([, i], n) => {
      const { geometry: g, turns, mesh: { matrixWorld } } = all[i];
      page.set(turns, i * wide * 4);
      page.set(matrixWorld.elements, (i * wide + stands) * 4);
      page.set(all[i].fg.fgLegs.value, (i * wide + PARTS * 4) * 4);
      if (all[i].lamp) page.set([...mid.copy(all[i].lamp.position).applyMatrix4(matrixWorld).toArray(), LAMP], (i * wide + stands + 10) * 4);
      mesh._multiDrawStarts[n] = (first[i] + g.drawRange.start) * 4;
      mesh._multiDrawCounts[n] = Math.min(g.drawRange.count, g.index.count);
    });
    mesh._multiDrawCount = seen.length;
    mesh.userData.drawn = seen.map(([, i]) => all[i].id);
    if (seen.length) book.needsUpdate = true;
  };
  return mesh;
}

// A figure's node with corners brought together, a quarter of them left: what somebody is made of in a fifth of the time, for whoever is seen from across the square
// until their own body is there (makeFigure(), rough). Those who lend are asked for theirs in the same way (kin).
const ROUGH = { step: 0.035, still: 0.06 };
const COARSE = new WeakMap();
function coarse(ctx, source) {
  if (COARSE.has(source)) return COARSE.get(source);
  const { THREE } = ctx;
  unpack(source);
  source.updateMatrixWorld(true);
  const all = new THREE.Group();
  Object.assign(all, { name: source.name, userData: source.userData, kin: (name) => { const s = source.parent.getObjectByName(name); return s && coarse(ctx, s); } });
  const v = new THREE.Vector3();
  source.traverse((o) => {
    if (!o.isMesh) return;
    const { index, userData, attributes } = o.geometry;
    const { position, normal, color } = attributes;
    const step = WEAR[userData.finish]?.[2] > 60 ? 0.02 : ROUGH.step;     // a light keeps its shape
    const first = new Map();
    const to = Array.from({ length: position.count }, (_, i) => {
      v.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld);
      const key = [...v.toArray().map((a) => Math.floor(a / step)), color.getW(i), Math.round(color.getZ(i) * 5), normal.getZ(i) > 0].join();
      if (!first.has(key)) first.set(key, i);
      return first.get(key);
    });
    const kept = new Map();
    const own = (i) => (kept.has(i) ? kept : kept.set(i, kept.size)).get(i);
    const at = [];
    for (let t = 0; t < index.count; t += 3) {
      const [a, b, c] = [0, 1, 2].map((k) => to[index.getX(t + k)]);
      if (a !== b && b !== c && c !== a) at.push(own(a), own(b), own(c));
    }
    const g = new THREE.BufferGeometry();
    for (const [name, { itemSize }] of Object.entries({ position, normal, color })) {
      const from = attributes[name];
      const get = [(i) => from.getX(i), (i) => from.getY(i), (i) => from.getZ(i), (i) => from.getW(i)];
      const to_ = new Float32Array(kept.size * itemSize);
      for (const [i, k] of kept) for (let q = 0; q < itemSize; q += 1) to_[k * itemSize + q] = get[q](i);
      g.setAttribute(name, new THREE.BufferAttribute(to_, itemSize));
    }
    g.setIndex(at);
    g.userData = userData;
    const mesh = new THREE.Mesh(g, o.material);
    Object.assign(mesh, { userData: o.userData, matrixAutoUpdate: false });
    mesh.matrix.copy(o.matrixWorld);
    all.add(mesh);
  });
  COARSE.set(source, all);
  return all;
}

// source: the figure's node in its file (index.js), or a stand-in's. rough: made of the coarse copy; fill() then makes their own body, and take() puts it on them.
export async function makeFigure(ctx, actor, uniforms, source, breathe = async () => {}, rough = false) {
  const { THREE, mode, rig } = ctx;
  const who = actor[mode];
  if (who.kind === 'nobody') return nobody(THREE, actor);
  if (who.kind === 'birds') return flock(ctx, actor, uniforms, source);
  const { pose: held, lift = 0, act = {}, poses = null, calm = 1, sewn: half = 0 } = source.userData;      // calm: how much of its head it gives a visitor; sewn: how far on the way to the act its shoulders are sewn, for who lifts an arm high: sewn at the one end the cloth lay in a heap at the other
  const sewn = half ? { ...held, ...Object.fromEntries(Object.entries(act).filter(([name]) => /^(upper|fore)arm/.test(name)).map(([name, to]) => [name, to.map((a, i) => (held[name]?.[i] ?? 0) + (a - (held[name]?.[i] ?? 0)) * half)])) } : held;
  const bones = [...source.userData.bones];
  if (bones.length > PARTS) throw new Error('village: ' + who.figure + ' has ' + bones.length + ' bones, the material turns ' + PARTS);

  const ran = actor.pace > 1.6;
  const robed = actor.robe === true || actor.robe === mode;            // a long dress is rigid to the hips, and a full stride came through it
  // Under one the legs above its hem are seen by nobody, and came out through it: they end there.
  function tuck({ attributes: { position, vlPart } }) {
    const part = (name) => bones.findIndex(([b]) => b === name);
    const hips = part('pelvis');
    let hem = Infinity;
    for (let i = 0; i < position.count; i += 1) if (vlPart.getX(i) === hips) hem = Math.min(hem, position.getY(i));
    for (const side of ['L', 'R']) {
      const i = part('shin.' + side);
      const [knee, ankle] = [bones[i][2], bones[part('foot.' + side)][2]];
      for (let k = 0; k < position.count; k += 1) {
        if (vlPart.getX(k) !== i) continue;
        const y = position.getY(k);
        const f = 1 - smooth(clamp((y - hem) / 0.06, 0, 1));
        const to = Math.min(y, hem + 0.05);
        const [x, z] = [0, 2].map((a) => ankle[a] + ((knee[a] - ankle[a]) * (to - ankle[1])) / (knee[1] - ankle[1]));
        position.setXYZ(k, x + (position.getX(k) - x) * f, to, z + (position.getZ(k) - z) * f);
      }
    }
  }
  // The skirt of a child's tunic, which has few corners, in smaller pieces, for it to lie round over a knee (GIVE): each side of a triangle that is over 40 mm long on somebody grown is halved, twice.
  function finer(part) {
    if (!/^(pleat|weave|hide)$/.test(part.finish)) return part;
    const { position: p, normal: n, color: c, index, bone } = part;
    const hips = bones.findIndex(([name]) => name === 'pelvis');
    const least = (0.04 * bones[hips][2][1]) / 0.98;
    const [P, N, C, B] = [[], [], [], []];
    for (let i = 0; i < p.count; i += 1) { P.push([p.getX(i), p.getY(i), p.getZ(i)]); N.push([n.getX(i), n.getY(i), n.getZ(i)]); C.push([c.getX(i), c.getY(i), c.getZ(i)]); B.push(bone(i)); }
    let at = Array.from({ length: index.count }, (_, k) => index.getX(k));
    const many = P.length;
    for (let pass = 0; pass < 2; pass += 1) {
      const made = new Map();
      const half = (a, b) => {
        if (B[a] !== hips || B[b] !== hips || Math.hypot(...P[a].map((x, k) => x - P[b][k])) < least) return -1;
        const key = Math.min(a, b) * 1e6 + Math.max(a, b);
        if (!made.has(key)) { made.set(key, P.length); for (const list of [P, N, C]) list.push(list[a].map((x, k) => (x + list[b][k]) / 2)); B.push(hips); }
        return made.get(key);
      };
      const next = [];
      for (let t = 0; t < at.length; t += 3) {
        const three = at.slice(t, t + 3);
        const mid = three.map((a, k) => half(a, three[(k + 1) % 3]));
        const cut = mid.filter((x) => x >= 0).length;
        if (!cut) { next.push(...three); continue; }
        const k = cut === 1 ? mid.findIndex((x) => x >= 0) : cut === 2 ? (mid.findIndex((x) => x < 0) + 1) % 3 : 0;      // turned so that the first side is cut, and of two the second as well
        const [a, b, d] = [three[k], three[(k + 1) % 3], three[(k + 2) % 3]];
        const [ab, bd, da] = [mid[k], mid[(k + 1) % 3], mid[(k + 2) % 3]];
        if (cut === 1) next.push(a, ab, d, ab, b, d);
        else if (cut === 2) next.push(ab, b, bd, a, ab, bd, a, bd, d);
        else next.push(a, ab, da, ab, b, bd, da, bd, d, ab, bd, da);
      }
      at = next;
    }
    if (P.length === many) return part;
    const list = (of) => new THREE.BufferAttribute(new Float32Array(of.flat()), 3);
    return { ...part, position: list(P), normal: list(N), color: { itemSize: 4, getX: (i) => C[i][0], getY: (i) => C[i][1], getZ: (i) => C[i][2] }, index: new THREE.BufferAttribute(new Uint32Array(at), 1), bone: (i) => B[i] };
  }
  // The thigh of who walks in a short tunic, which the figures come without: at a step the shin came out from under it with nothing above. As thick as the shin at the
  // knee, round there, and of its skin. parts: those lent() has.
  function thigh(parts, side) {
    const [i, up] = ['shin.', 'thigh.'].map((name) => bones.findIndex(([b]) => b === name + side));
    const of = parts.find((p) => { for (let k = 0; k < p.position.count; k += 1) if (p.bone(k) === i) return true; return false; });
    if (!of || parts.some((p) => { for (let k = 0; k < p.position.count; k += 1) if (p.bone(k) === up) return true; return false; })) return null;
    const [knee, hip] = [bones[i][2], bones[up][2]];
    let wide = [Infinity, -Infinity];
    let its = [Infinity, 0];                                           // the corner nearest the middle of the shin, for its colour
    for (let k = 0; k < of.position.count; k += 1) {
      if (of.bone(k) !== i) continue;
      const y = of.position.getY(k);
      if (y > knee[1] - 0.04 * hip[1]) wide = [Math.min(wide[0], of.position.getX(k)), Math.max(wide[1], of.position.getX(k))];
      const off = Math.abs(y - knee[1] * 0.75);
      if (off < its[0]) its = [off, k];
    }
    const r = ((wide[1] - wide[0]) / 2) * 1.04;
    if (!(r > 0)) return null;
    const N = 12;
    const l = hip[1] - knee[1];
    const rings = [...[-1.5, -1, -0.5].map((a) => [r * Math.sin(a), r * Math.cos(a), Math.sin(a)]), [0, r, 0], [l * 0.3, r * 1.12, 0], [l * 0.6, r * 1.28, 0], [l * 0.9, r * 1.36, 0]];
    const [P, Q, at] = [[], [], []];
    rings.forEach(([h, wide_, down], n) => {
      for (let k = 0; k < N; k += 1) {
        const [s, c] = [Math.sin((k * 2 * Math.PI) / N), Math.cos((k * 2 * Math.PI) / N)];
        const flat = Math.sqrt(1 - down * down);
        P.push(knee[0] + ((hip[0] - knee[0]) * h) / l + s * wide_, knee[1] + h, knee[2] + ((hip[2] - knee[2]) * h) / l + c * wide_);
        Q.push(s * flat, down, c * flat);
        const [a, b] = [n * N + k, n * N + ((k + 1) % N)];
        if (n < rings.length - 1) at.push(a, b, b + N, a, b + N, a + N);
      }
    });
    const { color, finish, ramp } = of;
    return { finish, ramp, position: new THREE.BufferAttribute(new Float32Array(P), 3), normal: new THREE.BufferAttribute(new Float32Array(Q), 3), index: new THREE.BufferAttribute(new Uint32Array(at), 1), color: { itemSize: 4, getX: () => color.getX(its[1]), getY: () => color.getY(its[1]), getZ: () => color.getZ(its[1]) }, bone: () => up };
  }

  const paint = painter(ctx);
  const { steps: lean, from } = who.kind === 'dog' ? DOG : { steps: LEAN, from: LEAN.map((s) => s / FINE) };
  const level = (off) => from.filter((d) => off > d).length;
  // Their body, all levels of it in one geometry, [first corner, how many] each; and the face it came with.
  async function embody(source, rough) {
    const rough_ = rough;
    const mass = gather(ctx);
    unpack(source);
    await breathe();
    source.updateMatrixWorld(true);
    const own = [];                                                    // the tunic of who has one of their own, for tailored()
    const moved = (a, by) => { const p = new THREE.Vector3(); const to = new THREE.BufferAttribute(new Float32Array(a.count * 3), 3); for (let i = 0; i < a.count; i += 1) to.setXYZ(i, ...p.fromBufferAttribute(a, i).applyMatrix4(by).toArray()); return to; };
    const ramps = [];                                                  // a primitive's colours, and each of its vertices' place on them
    // like.whole: another of its file whose every part this one wears, in a pose and at a size of its own; dye: its colours, as lent() has them; shut: its eyes are; less: the bones it goes without, by the first of their names.
    const { like } = source.userData;
    const twin = like?.whole && (source.kin ? source.kin('fig-' + like.whole) : source.parent.getObjectByName('fig-' + like.whole));
    if (like?.whole && !twin) throw new Error('village: ' + source.name + ' is made as ' + like.whole + ', who is not in its file');
    if (twin) { unpack(twin); twin.updateMatrixWorld(true); }
    const grown = new THREE.Matrix4().makeScale(...Array(3).fill(twin ? bones[0][2][1] / twin.userData.bones[0][2][1] : 1));
    const dyes = new Map(twin ? like.dye : []);
    const tunic = twin || rough ? null : tunicOf(source);
    const bare = twin && like.less ? bones.map(([name]) => like.less.includes(name.split('.')[0])) : null;
    const kept = ({ index, attributes: { color } }) => {                 // the faces of the bones that are left
      const all = Array.from({ length: index.count }, (_, i) => index.getX(i));
      return new THREE.BufferAttribute(new Uint32Array(all.filter((_, i) => !bare[Math.round(color.getW(all[i - (i % 3)]) * 255)])), 1);
    };
    for (const from of twin ? [source, twin] : [source]) from.traverse((o) => {
      if (!o.isMesh) return;
      let { ramp, finish } = o.geometry.userData;
      if (!ramp) return void mass.add(o, o.matrixWorld, paint(o.userData.paint));      // a stand-in's
      if (from === twin) {
        if (like.shut && (finish === 'eye' || finish === 'glow')) [ramp, finish] = [like.shut, 'hide'];
        ramp = dyes.get(ramp[Math.min(1, ramp.length - 1)][0]) ?? ramp;
      }
      const [kind, rough, light = 0] = WEAR[finish];
      const { color, position, normal } = o.geometry.attributes;
      const plain = { itemSize: 4, getX: (i) => color.getX(i), getY: (i) => color.getY(i), getZ: () => 128 / 255, getW: (i) => color.getW(i) };
      if (finish === 'weave' && from === source && !twin && ramp[Math.min(1, ramp.length - 1)][0] === tunic) {      // the tunic hangs in folds: a piece for the body, one for the sleeves
        own.push({ position: moved(position, o.matrixWorld), normal, color, index: o.geometry.index, ramp, finish: 'pleat', bone: (i) => Math.round(color.getW(i) * 255) });
        return;
      }
      const round_ = finish === 'lit' && !rough_ && ballOf(THREE, Array.from({ length: position.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(position, i)));
      if (round_) {
        const ball = new THREE.SphereGeometry(round_[1], 28, 18).translate(...round_[0].toArray()); const spot = ball.attributes.position; const p = new THREE.Vector3(); const q = new THREE.Vector3();
        const near = Array.from({ length: spot.count }, (_, i) => { p.fromBufferAttribute(spot, i); let [least, its] = [9, 0]; for (let k = 0; k < position.count; k += 1) { const d = q.fromBufferAttribute(position, k).distanceToSquared(p); if (d < least) [least, its] = [d, k]; } return its; });
        const of = (a) => ({ itemSize: 4, count: spot.count, getX: (i) => a.getX(near[i]), getY: (i) => a.getY(near[i]), getZ: (i) => a.getZ(near[i]), getW: (i) => a.getW(near[i]) });
        mass.add({ geometry: { attributes: { position: spot, normal: ball.attributes.normal, color: of(plain) }, index: ball.index } }, o.matrixWorld, { color: { r: 1, g: 1, b: 1 }, rough: Math.round(rough * 255), light, finish: kind });
        ramps.push({ at: of(color), stops: ramp.map((c) => rig.color(c[mode === 'day' ? 0 : 1])) });
        return;
      }
      mass.add({ geometry: { attributes: { position, normal, color: plain }, index: from === twin && bare ? kept(o.geometry) : o.geometry.index } }, from === twin ? new THREE.Matrix4().multiplyMatrices(grown, o.matrixWorld) : o.matrixWorld, { color: { r: 1, g: 1, b: 1 }, rough: Math.round(rough * 255), light, finish: kind });
      ramps.push({ at: color, stops: ramp.map((c) => rig.color(c[mode === 'day' ? 0 : 1])) });
    });
    const joined = new Set();
    const loan = like && !twin ? lent(ctx, source, bones, joined) : null;
    for (const { finish, ramp, color, position, normal, index, bone } of [...tailored(ctx, own, bones, sewn, false, joined), ...(loan?.parts ?? []), ...(actor.path && !robed && loan ? ['L', 'R'].flatMap((side) => thigh(loan.parts, side) ?? []) : [])].map((p) => (ran && !robed && !rough ? finer(p) : p))) {
      const [kind, rough, light = 0] = WEAR[finish];
      mass.add({ geometry: { attributes: { position, normal, color: { ...color, getZ: () => 128 / 255, getW: (i) => bone(i) / 255 } }, index } }, source.matrixWorld.clone().identity(), { color: { r: 1, g: 1, b: 1 }, rough: Math.round(rough * 255), light, finish: kind });
      ramps.push({ at: { count: position.count, getZ: color.getZ }, stops: ramp.map((c) => rig.color(c[mode === 'day' ? 0 : 1])) });
    }
    const geometry = mass.build();
    if (robed) tuck(geometry);
    await breathe();
    dyed(geometry, ramps);
    await breathe();
    let levels;
    if (rough) {
      const [whole, still] = thinned(ctx, geometry, [ROUGH.still], [], null, true);
      levels = [whole, ...lean.map((s) => (s < ROUGH.still ? whole : still))];
    } else levels = who.kind === 'dog' ? levelsOf(ctx, geometry, lean) : thinned(ctx, geometry, lean, bones.map(([name]) => name), bones.find(([name]) => name === 'neck')?.[2]);
    return { geometry, levels, rough, joined, face: loan?.face ?? source.userData.face };
  }
  const plain = !source.userData.like && !source.children.some((o) => o.geometry?.userData.ramp);      // a stand-in is coarse as it is
  const first_ = await embody(rough && !plain ? coarse(ctx, source) : source, rough && !plain);
  let { geometry, levels, joined } = first_;
  const turns = new Float32Array(PARTS * 16);
  const mesh = new THREE.Mesh(geometry, dress(villageMaterial(ctx, mode, uniforms, { parts: turns }), ctx, first_.face, bones.findIndex(([name]) => name === 'head')));
  mesh.name = 'actor-' + actor.id;
  mesh.userData.legs = mesh.material.userData.fg.fgLegs.value;
  mesh.userData.turns = turns;                                        // for whoever takes pictures: the material is the throng's (scripts/shoot-figures.mjs)
  mesh.material.userData.fg.fgSize.value = (bones.find(([name]) => name === 'pelvis')?.[2][1] ?? 0.98) / 0.98;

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
  const orbs = ['orb0', 'orb1', 'orb2'].flatMap((name) => (rest.has(name) ? [{ o: rest.get(name).o, at: rest.get(name).o.position.clone() }] : []));      // lights that float over a hand
  const trunk = bones.find(([, parent]) => parent < 0)[0];
  const halves = bones.flatMap(([name]) => { const [of, share] = name.split('~'); return share ? [{ o: rest.get(name).o, of: rest.get(of).o, share: share / 100 }] : []; });      // a bone between two turns a share of what the second does (dachshunds.py)
  const skin = new THREE.Matrix4();
  // The bones between two, each with its share of what the second has turned from where it is held (tailored()): the last turns as that does, the others lie on the line from the one's to its.
  const slings = rest.has('chest') && rest.has('forearm.R') && bones.length + EXTRA <= PARTS ? JOINTS.map(({ name, of, first, share }) => {
    const i = bones.findIndex(([b]) => b === name); const at = new THREE.Vector3(...bones[i][2]); const to = (joints.length + first) * 16;
    share.forEach((w, k) => { turns[to + k * 16 + 15] = 1; });
    return { name, i: i * 16, of: bones.findIndex(([b]) => b === of) * 16, to, share, held: new THREE.Matrix4().makeRotationFromQuaternion(bentBy(THREE, sewn[name]).invert()).setPosition(at).multiply(new THREE.Matrix4().makeTranslation(at.negate())).elements };
  }) : [];
  // A dachshund lies in a body of its own (dachshunds.py): of the two what is not wanted goes to a point, and takes no more drawing than its corners.
  const laid = bones.findIndex(([name]) => name === 'laid');
  const upright = laid < 0 || !poses ? [] : bones.flatMap(([name], i) => (/^(neck|head|head~50|ear\.[LR]|lids|laid)$/.test(name) ? [] : [i]));
  // sit, lie: how far into each, for a skin with a shape of its own there; pitch, yaw, roll: how its head is turned from there; ears, wag, lids: what those do (fur.js)
  // flat: it is in the body it lies in; fade: how much of that is seen, for the quarter of a second in which the one gives way to the other
  const nap = { flat: false, fade: null, breath: 0, sit: 0, lie: 0, pitch: 0, yaw: 0, roll: 0, ears: 0, wag: 0, lids: 0 };
  function settle() {
    for (const { o, of, share } of halves) o.quaternion.identity().slerp(of.quaternion, share);
    root.updateMatrixWorld(true);
    joints.forEach(({ o, back }, i) => skin.multiplyMatrices(o.matrixWorld, back).toArray(turns, i * 16));
    if (laid >= 0) {
      turns[laid * 16 + 5] = 1 + 0.014 * nap.breath;
      turns[laid * 16 + 13] = poses ? poses.down.lie : lift;
      for (const i of nap.flat && nap.fade === 1 ? upright : poses ? [laid] : []) turns.fill(0, i * 16, i * 16 + 15);
    }
    for (const { name, i, of, to, share, held: h } of slings) if (joined.has(name)) for (let c = 0; c < 16; c += 4) for (let r = 0; r < 3; r += 1) {      // written out: it is done for forty people a frame
      const a = turns[of + c + r]; const b = turns[i + r] * h[c] + turns[i + 4 + r] * h[c + 1] + turns[i + 8 + r] * h[c + 2] + (c === 12 ? turns[i + 12 + r] : 0);
      for (let k = 0; k < share.length; k += 1) turns[to + k * 16 + c + r] = a + (b - a) * share[k];
    }
  }

  const [x, z] = actor.at;
  let yaw = Math.atan2(actor.faces[0] - x, actor.faces[1] - z);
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
  const long = rest.has('chest') && !rest.has('neck');                 // a hatchling: its long neck is called spine and chest
  const nods = calm === 0 && !rest.has('neck') ? rest.get('head') : null;
  const look = { yaw: 0, pitch: 0, on: 0 };
  // What a beast gives for a hand on it (touch()), 0 to 1 and back: k, and s, the seconds since. One that sleeps (calm 0) stirs besides when somebody comes up to it, and so does one marked stirs.
  const given = { k: 0, s: 99, at: -99, asked: false, by: false, times: 0 };
  function giving(t, dt, eye) {
    if ((calm === 0 || actor.stirs) && eye) {
      const d = Math.hypot(eye.x - mesh.position.x, eye.z - mesh.position.z);
      if (d < 2.4 && !given.by) given.by = given.asked = true;
      else if (d > 3.6) given.by = false;
    }
    if (given.asked) Object.assign(given, { asked: false, at: given.k > 0.5 ? t - 0.5 : t, times: given.times + 1 });
    given.s = t - given.at;
    given.k += ((given.s < 3.6 ? 1 : 0) - given.k) * (1 - Math.exp(-dt / 0.24));
    return given.k;
  }

  // How tall it stands in its pose, and how high its head is.
  for (const name of rest.keys()) turn(name);
  raise(lift);
  settle();
  const v = new THREE.Vector3();
  let top = 0;
  let foot = Infinity;                                                 // one on a bale or a rail has its own some way up
  const skull = bones.findIndex(([name]) => name === 'head');
  const crown = new THREE.Box3();                                      // the head as it is held, which the sign of a post keeps off (index.js, postSign())
  { const { position, vlPart } = geometry.attributes; for (let i = 0; i < position.count; i += 1) { const { y } = v.fromBufferAttribute(position, i).applyMatrix4(skin.fromArray(turns, vlPart.getX(i) * 16)); top = Math.max(top, y); foot = Math.min(foot, y); if (vlPart.getX(i) === skull) crown.expandByPoint(v); } }
  let headY = v.setFromMatrixPosition(rest.get('head')?.o.matrixWorld ?? root.matrixWorld).y;
  const beastly = who.kind in BEAST;
  // Its middle, and half its breadth and its height; no more than a head's own, for who has a basket or antlers on it.
  const head = crown.isEmpty() ? null : { at: crown.getCenter(new THREE.Vector3()), rx: Math.min(0.2, Math.max(crown.max.x - crown.min.x, crown.max.z - crown.min.z) / 2), ry: Math.min(0.2, (crown.max.y - crown.min.y) / 2) };
  if (head) head.at.y = Math.max(crown.min.y + head.ry, Math.min(head.at.y, headY + 0.13));
  const box = { h: top, r: beastly ? 0.24 : actor.pose === 'sit' ? 0.31 : 0.27 };
  geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, top * 0.5, 0), top * 0.5 + 0.9);
  await breathe();
  const around_ = new THREE.Box3();
  const span = new THREE.Vector3(1.2, top, 1.2);
  const mid = new THREE.Vector3();

  // The head toward the visitor (eye { x, y, z }), or back to what the figure does.
  function regard(eye, facing, up, dt, reach, share = 1, slow = 0.22) {
    let ty = 0;
    let tp = 0;
    let on = 0;
    if (eye) {
      const dx = eye.x - mesh.position.x;
      const dz = eye.z - mesh.position.z;
      const d = Math.hypot(dx, dz);
      const to = wrap(Math.atan2(dx, dz) - facing);
      if (d < reach && Math.abs(to) < 2.3) {
        ty = share * clamp(to, ...(actor.turn ?? [-TURN, TURN]));
        tp = share * clamp(-Math.atan2(eye.y - (mesh.position.y + up), d), -0.6, 0.5);
        on = 1;
      }
    }
    const k = 1 - Math.exp(-dt / slow);
    look.yaw += (ty - look.yaw) * k;
    look.pitch += (tp - look.pitch) * k;
    look.on += (on - look.on) * k;
  }

  // Who walks turns the shoulders against the hips by twist (walk()), and the neck gives the rest back: the head goes level. With something held up, on a shoulder or a
  // head, half as much: it would swing.
  const twist = { hips: 0, chest: 0 };
  const counter = ['L', 'R'].some((side) => (held['upperarm.' + side]?.[0] ?? 0) < -45) ? 0.095 : 0.19;
  // Whether somebody looks at the visitor now. Each notices from a distance of their own and after a moment of their own, no two of them at once. The two nearest go on
  // looking, and so does who can be asked or stroked; the others look for a second or three and go back to what they do, until the visitor comes again.
  const own = (n) => { const x = Math.sin(phase * n + n) * 43758.5; return x - Math.floor(x); };      // 0 to 1, theirs alone
  const asked = !!(actor.verb || actor.touch || actor.stirs || calm === 0);
  const ways = { near: asked ? 6 : NOTICE[0] + (NOTICE[1] - NOTICE[0]) * own(3), late: 0.45 * own(5), share: asked ? 1 : 0.6 + 0.4 * own(7), long: 1.5 + 1.5 * own(11) };
  const lookers = LOOKERS.get(ctx) ?? LOOKERS.set(ctx, { all: [], last: -1 }).get(ctx);
  const mine = { d: 99, since: 0, from: -1 };                          // since: seconds since the visitor came near; from: how far into that they began to look
  lookers.all.push(mine);
  const glance = READS.has(actor.id) ? glances(own(13)) : null;
  function heeds(t, dt, eye) {
    const [dx, dz] = eye ? [eye.x - mesh.position.x, eye.z - mesh.position.z] : [99, 99];
    const d = Math.hypot(dx, dz);
    if (glance) return glance(t, d) && Math.abs(wrap(Math.atan2(dx, dz) - yaw)) < 2.3;
    if (d > ways.near + (mine.since ? 0.4 : 0) || Math.abs(wrap(Math.atan2(dx, dz) - yaw)) > 2.3) { Object.assign(mine, { d: 99, since: 0, from: -1 }); return false; }
    mine.d = d;
    mine.since += dt;
    if (mine.from < 0) {
      if (mine.since < ways.late || Math.abs(t - lookers.last) < 0.07) return false;
      mine.from = mine.since;
      lookers.last = t;
    }
    let nearer = 0;
    for (const o of lookers.all) if (o !== mine && o.d < d - (mine.held ? 0.3 : 0)) nearer += 1;
    mine.held = asked || nearer < 2;
    return mine.held || mine.since - mine.from < ways.long;
  }
  function people(t, dt, eye) {
    const s = t + phase;
    const breath = Math.sin(s * 1.5);
    const sway = Math.sin(s * 0.43);
    regard(heeds(t, dt, eye) ? eye : null, yaw, headY, dt, 99, glance ? 1 : ways.share, glance ? 0.33 : 0.22);
    const give = actor.touch || actor.stirs || calm === 0 ? giving(t, dt, eye) : 0;
    const swell = give * Math.sin(Math.PI * clamp((given.s - 0.5) / 1.9, 0, 1));             // a deep breath,
    const snort = give * Math.sin(Math.PI * clamp((given.s - 2.1) / 0.55, 0, 1));            // and out with it
    const side = clamp(look.yaw * 3, -1, 1) * give;
    const heed = calm && calm + (1 - calm) * 0.8 * give;                                    // how much of its head it gives
    const on = look.on * heed;
    const p = (name) => rest.get(name)?.base ?? [0, 0, 0];
    // How far it is toward the other end of its work.
    let k = 0;
    if (actor.pose === 'strike') {
      const beat = (s / 1.9) % 1;                                    // up slowly, a held breath, down fast, a rest on the iron
      k = 1 - (beat < 0.5 ? smooth(beat / 0.5) : beat < 0.62 ? 1 : beat < 0.7 ? 1 - ((beat - 0.62) / 0.08) ** 2 : 0);
    } else if (actor.pose === 'hold') k = 0.5 - 0.5 * Math.cos(s * 2.1);                    // the bellows
    else if (actor.claps) k = smooth(clamp(Math.sin(s * 0.5) * 3 - 0.6, 0, 1)) * (0.5 - 0.5 * Math.cos(s * 15));      // a burst of it, and hands together between
    else k = smooth(clamp(Math.sin(s * (actor.pose === 'point' ? 0.9 : 0.6)) * 3 - 1.6, 0, 1));   // a counter put down, a finger on the sum, a hand opened
    if (give) k *= 1 - give;                                            // no beast goes on grazing under a hand
    const now = (name) => (act[name] ? between(p(name), act[name], k) : p(name));
    const spine = now('spine');
    const chest = now('chest');
    raise(lift);
    turn('spine', spine, give && (calm ? (calm < 1 ? -0.10 : -0.03) * give - Math.max(0, spine[0] - 20) * 0.6 * RAD * give : -0.16 * give), 0.02 * sway + (long && calm ? 0.42 * give * look.yaw : (calm < 1 ? 0.16 : 0.03) * side), 0.008 * sway);      // up from what it was at; one in harness keeps its shoulders in it
    turn('chest', chest, 0.010 * breath + 0.05 * swell - (long ? 0.16 * give : 0), long ? (0.20 + 0.40 * give) * heed * look.yaw : twist.chest, 0);                      // its hands are on what it works at: only the neck and the head turn to a visitor
    turn('neck', null, -0.10 * swell - 0.06 * give, 0.32 * heed * look.yaw - twist.hips - twist.chest, -0.10 * side);      // it leans into the hand
    // Looking up from the work: the pose's own tilt of the head and the back is given back.
    const h = now('head');
    if (nods) nods.o.position.y = nods.y + 0.018 * give;               // a sleeper's comes off its paws
    turn('head', [h[0] * (1 - on), h[1] * (1 - on), h[2]], (look.pitch - (spine[0] + chest[0]) * RAD) * on + 0.015 * breath + 0.26 * snort - (calm ? 0 : 0.30 * give + 0.05 * swell), heed * look.yaw * 0.62 - (spine[1] + chest[1]) * RAD * on + 0.05 * calm * sway, 0.03 * Math.sin(s * 0.31) - 0.06 * side);
    for (const side of ['L', 'R']) {
      turn('upperarm.' + side, now('upperarm.' + side), (side === 'L' ? 0.008 : -0.008) * breath, 0, (side === 'L' ? 1 : -1) * give * (0.16 + 0.05 * Math.sin(given.s * 9)));      // a hatchling's are its wings
      turn('forearm.' + side, now('forearm.' + side));
      turn('hand.' + side, now('hand.' + side));
    }
    orbs.forEach(({ o, at }, i) => { const a = s * (0.9 + 0.16 * i) + i * 2.1; o.position.set(at.x + 0.022 * Math.sin(a * 1.7), at.y + 0.045 * Math.cos(a), at.z + 0.045 * Math.sin(a)); });
    const wag = give * (calm ? 0.34 : 0.12) * Math.sin(given.s * (top - foot < 0.6 && calm ? 13 : 5));
    turn('tail', null, 0, 0.2 * Math.sin(s * 1.1) + wag, 0);
    turn('tail2', null, 0, 0.28 * Math.sin(s * 1.1 - 0.7) + 1.3 * wag, 0);
    for (const [name, way, late] of [['ear.L', 1, 0], ['ear.R', -1, 1.3]]) turn(name, p(name), 0.12 * snort, way * 0.10 * Math.sin(s * 1.9 + late) + 0.90 * side + 0.30 * give * Math.sin(given.s * 5.2 + late * 1.6), way * 0.38 * smooth(clamp(Math.sin(s * 1.3 + late) * Math.sin(s * 0.37) * 4 - 2.6, 0, 1)));      // a fly on one of them; a feeler
  }

  // The companion, as companion.js has it: { x, z, yaw, speed, gait, mode, look }, its friends each with a rest of their own.
  const kin = { ...BEAST[who.kind], ...poses };
  const bent = () => [...new Set(['stand', 'run', 'sit', 'lie'].flatMap((name) => Object.keys(kin[name] ?? {})))];
  let bends = bent();
  let down = null;                                                   // how far into each rest it is
  let fast = 0;
  let step = 0;
  const ears = { swing: 0, speed: 0 };
  function beast(t, dt, eye, whole) {
    const at = actor.friend === undefined ? whole : whole.friends[actor.friend];
    const s = t + phase;
    const ease = 1 - Math.exp(-dt / 0.14);
    const pace = at.speed || at.turn || 0;                             // turning where it stands it steps too
    const moving = pace > 0.05;
    const rest = moving ? null : at.rest ?? (at.mode === 'sit' || (at.mode === 'home' && kin.waits === 'sit') ? 'sit' : null);
    const to = { sit: rest === 'sit' ? 1 : 0, lie: rest === 'lie' && kin.lie ? 1 : 0 };
    down ??= { ...to };
    for (const name of ['sit', 'lie']) down[name] += (to[name] - down[name]) * (moving ? ease : 1 - Math.exp(-dt / 0.22));
    if (nap.fade && kin.whole && !to.lie) down.lie = Math.max(down.lie, kin.swap - 0.01);      // on its way up it keeps low till the body it lay in is gone, or it had two heads
    fast += ((moving ? clamp(0.25 + pace / 8, 0, 1) : 0) - fast) * ease;
    const small = who.kind === 'dog';
    const swing = moving ? (small ? 0.42 : 0.3) + 0.4 * clamp(pace / 6, 0, 1) : 0;
    // One whose legs are measured (dog_move.py, pace) steps as quickly as its paws need to stay where they are, up to what such legs can do: four rounds a second. The rest: no faster than an eye can follow.
    step += (kin.gait ? Math.min(pace * kin.stride * 0.794 * (0.468 / Math.sin(swing || 1)), 26) : Math.min(pace * kin.stride * (1 - 0.55 * fast), 21)) * dt;
    const bound = small ? smooth(clamp((fast - 0.55) / 0.35, 0, 1)) : 0;                   // from a trot into a gallop: both fore, then both hind
    mesh.position.set(at.x, height(at.x, at.z) + (moving ? Math.abs(Math.sin(step)) * (small ? 0.012 + 0.05 * bound : 0.03) * (1 + fast) : 0), at.z);
    mesh.rotation.y = at.yaw;
    regard(at.look ? eye : null, at.yaw, headY, dt, 9);
    nap.flat = (!kin.whole || !!kin.lies) && down.lie > (kin.swap ?? 0.9);
    const full = nap.flat ? 1 : 0;
    nap.fade = kin.whole && nap.fade !== null ? nap.fade + clamp(full - nap.fade, -dt / 0.25, dt / 0.25) : full;
    const low = nap.flat ? 1 : down.lie;                               // in the body that lies nothing has moved yet, or its neck stood open under a head on its way up
    [nap.sit, nap.lie] = [down.sit * (1 - low), low];
    raise((kin.down?.sit ?? 0) * (kin.whole ? nap.sit : down.sit * (nap.flat ? 0 : 1)) + (kin.down?.lie ?? 0) * low + (kin.gait?.rise ?? 0) * Math.min(1, fast / 0.3));
    const now = {};
    for (const name of bends) now[name] = between(between(between(kin.stand[name], kin.run[name], fast), kin.sit[name], down.sit), kin.lie?.[name], low);
    const p = (name) => now[name] ?? [0, 0, 0];
    const breath = Math.sin(s * (small ? 2.6 : 1.4));
    nap.breath = breath;
    const lids = kin.lie?.lids?.[0] ?? 0;
    const awake = 1 - (lids / 96) * low;                          // who sleeps does not look up
    const wink = Math.max(0, Math.sin(Math.min(1, (s % 4.7) / 0.17) * Math.PI));
    turn('lids', [p('lids')[0] + (96 - p('lids')[0]) * wink, 0, 0]);
    turn('body', p('body'), 0.04 * fast * Math.sin(step * 2) + 0.16 * bound * Math.sin(step));
    turn('chest', p('chest'), 0.008 * breath - 0.22 * bound * Math.sin(step + 0.5), small ? 0.05 * fast * Math.sin(step) * (1 - bound) : 0);
    for (const [end, side, way] of [['fore', 'L', 1], ['hind', 'R', 1], ['fore', 'R', -1], ['hind', 'L', -1]]) {
      const beat = step * 1 + (way < 0 ? Math.PI * (1 - bound) : 0) + (end === 'hind' ? bound * 2.4 : 0) + (side === 'R' ? 0.35 * bound : 0);
      const lifted = Math.max(0, Math.cos(beat));                      // this leg is coming forward
      if (kin.gait) {                                                 // by how its own joints fold for that (world-models/town/dog_move.py)
        ['.', '-low.', '-paw.'].forEach((joint, k) => turn(end + joint + side, p(end + joint + side), (k ? 0 : swing * Math.sin(beat)) + Math.min(swing, kin.gait.most) * kin.gait[end][k] * lifted));
        continue;
      }
      turn(end + '.' + side, p(end + '.' + side), swing * Math.sin(beat));
      turn(end + '-low.' + side, p(end + '-low.' + side), swing * 0.9 * lifted * (end === 'fore' ? 1 : -0.6));
      turn(end + '-paw.' + side, p(end + '-paw.' + side), swing * 0.5 * lifted);
    }
    const wag = at.look ? 1 : at.rest === 'lie' ? 0.12 : 0.35;
    kin.tail.forEach((name, i) => turn(name, p(name), 0, wag * ((small ? 0.62 : 0.36) / kin.tail.length ** 0.4) * Math.sin(s * (at.look && small ? 11 : 2.2) - i * 0.6), 0));
    const share = 0.55 / kin.neck.length;
    for (const name of ['neck0', 'neck1', 'neck2', 'neck3', 'neck']) turn(name, p(name), kin.neck.includes(name) ? awake * look.pitch * share * 0.8 + 0.02 * Math.sin(s * 1.3) + (at.sniff ?? 0) * 0.9 : 0, kin.neck.includes(name) ? awake * look.yaw * share : 0);
    const tilt = small && at.look ? 0.20 * smooth(clamp(Math.sin(s * 0.7) * 3 - 1.7, 0, 1)) * (phase > 3 ? 1 : -1) : 0;    // the head to one side, at being spoken to
    turn('head', p('head'), awake * look.pitch * 0.5 + (at.sniff ?? 0) * 0.35, awake * look.yaw * 0.45, awake * (0.05 * Math.sin(s * 0.5) + tilt));
    turn('jaw', [at.look && !small ? 5 : 0, 0, 0], small ? (0.03 + 0.20 * fast) * (0.6 + 0.4 * Math.sin(s * 9)) : at.look ? 0.05 * (1 + Math.sin(s * 3)) : 0);
    // Ears hang by their roots: they lag what the head does.
    const pull = 0.35 * fast + 0.40 * bound * Math.sin(step + 1.9) + tilt * 0.8 + (at.sniff ?? 0) * -0.7;
    ears.speed += ((pull - ears.swing) * 90 - ears.speed * 9) * Math.min(dt, 0.04);
    ears.swing += ears.speed * Math.min(dt, 0.04);
    turn('ear.L', p('ear.L'), -look.pitch * 0.4, 0, clamp(ears.swing, -0.3, 1.1) * 0.8);
    turn('ear.R', p('ear.R'), -look.pitch * 0.4, 0, -clamp(ears.swing, -0.3, 1.1) * 0.8);
    if (kin.lies) Object.assign(nap, { pitch: awake * look.pitch * 0.9, yaw: awake * look.yaw * 0.9, roll: awake * (0.05 * Math.sin(s * 0.5) + tilt), ears: clamp(ears.swing, -0.1, 0.3) * 0.8 + 0.12 * smooth(clamp(Math.sin(s * 0.9) * Math.sin(s * 0.23) * 6 - 4.6, 0, 1)), wag: wag * Math.sin(s * (at.look ? 11 : 2.2)), lids: ((p('lids')[0] + (96 - p('lids')[0]) * wink) * Math.PI) / 180 });
    const beat = fast * 0.42 * Math.sin(step * 1.2) + 0.035 * Math.sin(s * 1.4);
    turn('wing.L', p('wing.L'), 0, 0, beat);
    turn('wing.R', p('wing.R'), 0, 0, -beat);
    for (const name of ['wing-fore.L', 'wing-fore.R', 'wing-hand.L', 'wing-hand.R']) turn(name, p(name));
  }

  // One who goes somewhere: round actor.path, [x, z] each and back to the first, at actor.pace metres a second, over 1.6 at a run. They wait for a
  // visitor who is before them, and go round one who stays there (round()), but for the children, who run close behind each other; nobody is stopped by them (ground.js has them where at is, which is in something solid already).
  const way = actor.path && wayOf(actor.path);
  let floor = null;                                                    // the ground under them, which they step up on to and do not jump
  // Whom material.js has no room to give a shadow to (index.js, nearest()): a soft spot under the feet, and in the open by day a long one from the sun.
  // Those of a district who stay where they are share one mesh of spots, and one draw call; it hangs on the first of them who walks.
  const all = SPOTS.get(uniforms) ?? SPOTS.set(uniforms, { used: 0, spots: null, hung: false }).get(uniforms);
  const steps = way && underfoot(ctx, 2, 0.978);
  if (way) {
    mesh.add(steps.mesh);
    if (all.spots && !all.hung) {
      all.hung = true;
      all.spots.mesh.updateMatrixWorld = () => {};                     // laid in the town's own axes, wherever this one goes
      mesh.add(all.spots.mesh);
    }
  }
  // By day a dog has a shade of its own shape under it, drawn a little to where the sun throws it, and a darker spot under each foot that is down, or it hangs in
  // the air. Lying it has two: one close about it where it touches the stone, and a softer one beside it from the sun. material.js's upright pillar is not for it
  // (body, below): its shadow is a round spot at one side, and what lay on the ground beside that seemed to float.
  let pads = null;
  if (who.kind === 'dog' && mode === 'day' && poses) {
    pads = PADS.get(ctx) ?? PADS.set(ctx, { used: 0, spots: underfoot(ctx, 15, 0.985) }).get(ctx);
    if (!pads.used) {
      pads.spots.mesh.updateMatrixWorld = () => {};                    // in the town's own axes
      mesh.add(pads.spots.mesh);
    }
    pads = { spots: pads.spots, from: 5 * pads.used++, paws: ['fore-paw.L', 'fore-paw.R', 'hind-paw.L', 'hind-paw.R'].map((name) => bones.findIndex(([b]) => b === name)) };
  }
  // How far a foot's sole is under its ankle, and how far behind and before that it reaches (strider()).
  function sole() {
    const { position, vlPart } = geometry.attributes;
    const i = bones.findIndex(([name]) => name === 'foot.L');
    const [, y, z] = bones[i][2];
    let [low, near, far] = [Infinity, Infinity, -Infinity];
    for (let k = 0; k < position.count; k += 1) if (vlPart.getX(k) === i) [low, near, far] = [Math.min(low, position.getY(k)), Math.min(near, position.getZ(k)), Math.max(far, position.getZ(k))];
    return far > near ? { low: y - low, heel: z - near, toe: (far - z) * 0.9 } : { low: y, heel: 0.05, toe: 0.13 };      // a stand-in may have none
  }
  // How far a bent knee reaches from its joint, the shin's own end with it, for the tunic over it to give way; 0 for who has no thigh there.
  function thick() {
    const { position, vlPart } = geometry.attributes;
    const [up, low] = ['thigh.L', 'shin.L'].map((b) => bones.findIndex(([name]) => name === b));
    const [x, y, z] = bones[low][2];
    let [r, has] = [0, false];
    for (let k = 0; k < position.count; k += 1) {
      const i = vlPart.getX(k);
      if (i === up) has = true;
      else if (i === low && position.getY(k) > y) r = Math.max(r, Math.hypot(position.getX(k) - x, position.getY(k) - y, position.getZ(k) - z));
    }
    return has ? r : 0;
  }
  let calf = way && !robed ? thick() : 0;
  const limb = way && ['L', 'R'].map((side) => { const [hip, knee, ankle] = ['thigh.', 'shin.', 'foot.'].map((name) => new THREE.Vector3(...bones.find(([b]) => b === name + side)[2])); return { hip, thigh: knee.clone().sub(hip), shin: ankle.sub(knee), a: rest.get('thigh.' + side).o, b: rest.get('shin.' + side).o }; });
  function give() {
    const to = mesh.userData.legs;
    limb.forEach(({ hip, thigh, shin, a, b }, i) => {
      v.copy(thigh).applyQuaternion(a.quaternion).add(hip).toArray(to, i * 4);
      v.copy(shin).applyQuaternion(b.quaternion).applyQuaternion(a.quaternion);
      to[8 + i] = clamp(-v.z / Math.min(v.y, -0.02), -1.4, 1.4);
    });
    to[3] = calf;
    to[10] = calf * (ran ? 0.8 : 0.3);                               // a child's few corners need more room
    to[7] = limb[0].hip.y;
  }
  function tread() {
    if (!pads) return;
    const { x: px, y: py, z: pz } = mesh.position;
    const [sin, cos] = [Math.sin(mesh.rotation.y), Math.cos(mesh.rotation.y)];
    const ground = height(px, pz);
    const put = (i, a, b, wide, long, dark) => pads.spots.put(pads.from + i, px + a * cos + b * sin, ground, pz - a * sin + b * cos, mesh.rotation.y, wide, long, dark);
    const { sit = 0 } = down ?? {};
    const { x: sx, y: sy, z: sz } = uniforms.vlSunDir.value;           // how far from under it the sun lays the shade of what is so high, in its own axes
    const thrown = (high) => [(-(sx * cos - sz * sin) / sy) * high, (-(sx * sin + sz * cos) / sy) * high];
    if (nap.flat || (kin.whole && nap.lie > 0.8)) {
      const [a, b, wide, long] = kin.bed;
      const [ta, tb] = thrown(0.10);
      put(0, a, b, wide * 0.92, long, 0.95);
      put(1, a + ta, b + tb, wide * 1.1, long * 0.96, 0.66);
      for (const i of [2, 3, 4]) put(i, a, b, 0.01, 0.01, 0);
      return;
    }
    const [ta, tb] = thrown(0.13);
    put(0, ta, tb - 0.03 - 0.05 * sit, 0.115, 0.27 - 0.06 * sit, 0.72 - Math.min(0.3, (py - ground) * 4));
    pads.paws.forEach((k, i) => {
      const [, , [hx, , hz]] = bones[k];
      const m = k * 16;
      const at = (r) => turns[m + r] * hx + turns[m + 8 + r] * (hz + 0.022) + turns[m + 12 + r];
      put(1 + i, at(0), at(2), 0.027, 0.038, 0.80 * clamp(1 - (at(1) + py - ground) / 0.05, 0, 1));
    });
  }
  let first = 0;
  if (!way && actor.shade !== undefined) {
    all.spots ??= underfoot(ctx, 2 * STAND, 0.978);
    first = 2 * all.used;
    all.used += 1;
    if (all.used > STAND) throw new Error('village: more than ' + STAND + ' who stand in one district have a shade');
  }
  // One spot: from their feet that way (radians, in the town), so far off, half its width, its length, how dark.
  function lay(i, to, off, wide, long, dark) {
    if (way) steps.put(i, Math.sin(to - yaw) * off, 0, Math.cos(to - yaw) * off, to - yaw, wide, long, dark);
    else all.spots.put(first + i, x + Math.sin(to) * off, mesh.position.y, z + Math.cos(to) * off, to, wide, long, dark);
  }
  let ceded = 0;                                                       // how much of their shadow is material.js's: that much less of this one
  function shaded(dark) {
    const tall = headY / 1.55;
    lay(0, yaw, 0.02, 0.26 * tall, 0.30 * tall, 0.55 * (1 - ceded));
    if (mode !== 'day' || !dark) return;
    const sun = uniforms.vlSunDir.value;
    const long = (1.62 * tall * Math.hypot(sun.x, sun.z)) / sun.y;
    lay(1, Math.atan2(-sun.x, -sun.z), long / 2, 0.21 * tall, long * 0.44, dark * (1 - ceded));
  }
  if (actor.shade !== undefined) shaded(actor.shade);
  const cedes = !!way || actor.shade !== undefined;
  function cede(k) {
    if (!cedes || Math.abs(k - ceded) < 0.004) return;
    ceded = k;
    if (!way) shaded(actor.shade);
  }
  const shine = actor.verb && !source.userData.glows ? null : shining(ctx, geometry, mesh, source.userData.glows);            // a lantern, a light over a hand, a hoop of it
  const others = way && (WALKERS.get(ctx) ?? WALKERS.set(ctx, []).get(ctx));      // everybody who walks
  const gait = way && strider(THREE, bones, rest, sole(), { ran, robed, lift });
  // Short steps are quick ones: under a long skirt they go no faster than 124 steps a minute, or 230 at a run.
  const top_ = way && Math.min(actor.pace, robed ? (ran ? 1.65 : 1.035 * gait.round) : 9);
  const go = way && rover(actor, way, top_, groundOf(mode), mesh.position, yaw);
  others?.push({ actor, at: mesh.position, go });
  function walk(t, dt, eye) {
    const near = eye ? Math.hypot(eye.x - mesh.position.x, eye.z - mesh.position.z) : 99;
    go.step(dt, eye, others);
    yaw = go.yaw;
    const under = height(go.x, go.z);
    floor = floor === null || !dt ? under : floor + (under - floor) * (1 - Math.exp(-dt / 0.11));
    mesh.position.set(go.x, floor, go.z);
    mesh.rotation.y = yaw;
    mesh.updateMatrixWorld(true);
    gait.step(dt, go.speed, go.after, height);
    Object.assign(twist, { hips: gait.hips(), chest: counter * gait.fore('L') });
    people(t, dt, eye);
    gait.stand(go.x, floor, go.z, yaw);
    if (calf) give();
    const much = Math.min(1, go.pace / top_);
    for (const side of actor.free ?? []) {
      const a = gait.fore(side);
      turn('upperarm.' + side, null, (ran ? 0.55 : 0.38) * a);
      turn('forearm.' + side, null, -(ran ? 0.7 : 0.12) * much + 0.12 * a);
    }
    turn('hoop', null, go.gone / 0.385);
    turn('kite', null, 0.07 * Math.sin(t * 2.7), 0.20 * Math.sin(t * 1.3), 0.05 * Math.sin(t * 1.9));
    shaded(0.62);
    if (eye) {
      mesh.visible = near < CROWD.gone;
      steps.mesh.visible = near < CROWD.small;
      geometry.setDrawRange(...levels[level(near)]);
    }
  }

  let hidden_ = false;
  let off_ = 0;                                                        // metres from the eye
  let turn_ = Math.floor(phase * 7) % 3;
  let owed = 0;
  function update(t, dt, eye, at = null) {
    if (hidden_ && dt && !at && !way) { mine.d = 99; return; }         // nobody sees them breathe
    if (!actor.verb && !at && !way && dt && off_ > 8) {               // and from over there it is enough on every second frame or third, some of them on each
      owed += dt;
      turn_ = (turn_ + 1) % (off_ > 12 ? 3 : 2);
      if (turn_) return;
      dt = owed;
    }
    owed = 0;
    if (at) beast(t, dt, eye, at);
    else if (way) walk(t, dt, eye);
    else people(t, dt, eye);
    settle();
    if (at) tread();
    shine?.at(turns);
  }
  // What an eye sees of it: nothing behind a house, and from further off fewer corners.
  const around = () => around_.setFromCenterAndSize(mid.copy(mesh.position).setY(mesh.position.y + top / 2), span);
  function show(eye, hidden) {
    mesh.visible = !hidden && !this.away;
    hidden_ = !mesh.visible;
    const near = off_ = mesh.position.distanceTo(eye);
    geometry.setDrawRange(...levels[level(near)]);
  }
  // It as it stands now, in the town's axes, for a bundle to draw from far off (bundle.js KIND.away): [{ geometry, paint, dyed }], one for each strength
  // its parts shine at.
  function likeness() {
    mesh.updateMatrixWorld(true);
    const { position, normal, color, vlAux, vlPart } = geometry.attributes;
    const [from, count] = levels[Math.min(level(this.far ?? 60) + 1, levels.length - 1)];      // a step coarser than they are from where it takes their place (sight.js): it serves from there on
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
        const pale = mode !== 'day' && vlAux.getZ(i) === 56 || vlAux.getZ(i) >= 63;             // as dress() has their cloth after hours, and near enough its rim
        const dark = mode !== 'day' && (vlAux.getZ(i) === 52 || vlAux.getZ(i) === 54);
        if (dark) {
          const c = [color.getX(i), color.getY(i), color.getZ(i)];
          const coat = (c[0] + c[1] + c[2]) * 0.33;
          const by = 1 + 1.1 * smooth(clamp(1 - coat / 0.10, 0, 1)) + 1.8 * smooth(clamp((coat - 0.07) / 0.15, 0, 1));
          dyed.set(c.map((x, n) => x * by + [0.032, 0.029, 0.038][n] * smooth(clamp(1 - coat / 0.20, 0, 1))), k * 3);
        } else dyed.set(pale ? [color.getX(i) * 1.32 + 0.03, color.getY(i) * 1.21 + 0.024, color.getZ(i) * 1.1 + 0.02] : [color.getX(i), color.getY(i), color.getZ(i)], k * 3);
      });
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(P, 3));
      g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
      g.setIndex(list.map((i) => at.get(i)));
      return { geometry: g, dyed, paint: { color: { r: 1, g: 1, b: 1 }, rough: 205, light, finish: 0 } };
    });
  }
  // The joints and the poses of a body that is drawn by somebody else (fur.js): own { joints, poses }, in the order of these bones; lying { bed, lids }: it lies in another, which
  // takes over when the first is all but down.
  function adopt(own, lying) {
    own.joints.forEach(([parent, ...head], i) => {
      const from = parent < 0 ? [0, 0, 0] : own.joints[parent].slice(1);
      const { o, back } = joints[i];
      o.position.set(...head.map((n, k) => n - from[k]));
      back.makeTranslation(...head.map((n) => -n));
      rest.get(bones[i][0]).y = o.position.y;
      bones[i] = [bones[i][0], parent, head];
    });
    Object.assign(kin, own.poses, { whole: true }, lying && { lies: true, swap: 0.93, bed: lying.bed, lie: { ...own.poses.lie, lids: [lying.lids, 0, 0] } });
    bends = bent();
    headY = bones.find(([name]) => name === 'head')[2][1];
    box.h = top = kin.top;
    span.y = top;
  }
  // Their own body, for one who was made rough: { geometry, levels }; and it put on, in the pose they are in. Null for who has it already.
  const fill = first_.rough ? () => embody(source, false) : null;
  function take(own) {
    own.geometry.boundingSphere = geometry.boundingSphere;
    own.geometry.setDrawRange(...own.levels[level(off_)]);
    geometry.dispose();
    ({ geometry, levels, joined } = own);
    mesh.geometry = this.geometry = geometry;
    if (calf) calf = thick();
    settle();                                                          // it has joints the coarse one had not
    this.fill = null;
  }
  return { id: actor.id, actor, mesh, head, turns, nap, geometry, fill, take, adopt, fg: mesh.material.userData.fg, lamp: mode === 'night' ? shine?.lamp : null, box: way ? { h: 0, r: -0.12 } : box, body: pads ? { h: 0, r: 0 } : box, cedes, cede, far: actor.verb || way || shine || !source.userData.like ? undefined : CROWD.still, away: false, around, show, likeness, update, touch: actor.touch ? () => { given.asked = true; } : null, gave: () => given.times, attends: () => look.on, dispose: () => { root.clear(); steps?.dispose(); shine?.dispose(); if (way) all.spots?.dispose(); } };      // one who walks is nobody to aim at, and has no likeness: it would stand where they are not
}

// A path of [x, z] each and back to the first, its corners rounded: every spot of it is the middle of what lies ROUND metres either side.
// long: once round; along(s): the spot so many metres on, which way it goes there, and how much of a metre it covers for each of those.
const ROUND = 0.4;
export function wayOf(path) {
  const legs = path.map((p, i) => { const q = path[(i + 1) % path.length]; return { p, q, l: Math.hypot(q[0] - p[0], q[1] - p[1]) }; });
  const long = legs.reduce((n, w) => n + w.l, 0);
  const at = (s) => {
    let left = ((s % long) + long) % long;
    let i = 0;
    while (left > legs[i].l && i < legs.length - 1) { left -= legs[i].l; i += 1; }
    const { p, q, l } = legs[i];
    return [p[0] + ((q[0] - p[0]) * left) / l, p[1] + ((q[1] - p[1]) * left) / l];
  };
  return {
    long,
    along(s) {
      let [x, z] = [0, 0];
      for (let k = -4; k <= 4; k += 1) { const p = at(s + (ROUND * k) / 4); const w = Math.abs(k) === 4 ? 1 / 16 : 1 / 8; x += p[0] * w; z += p[1] * w; }
      const [a, b] = [at(s - ROUND), at(s + ROUND)];
      const [dx, dz] = [b[0] - a[0], b[1] - a[1]];
      return [x, z, Math.atan2(dx, dz), Math.max(0.2, Math.hypot(dx, dz) / (2 * ROUND))];
    },
  };
}
const GROUNDS = new Map();                                            // a register's ground (ground.js), for the room there is beside a path
const groundOf = (mode) => { if (!GROUNDS.has(mode)) { const g = makeGround(); g.dress(mode); GROUNDS.set(mode, g); } return GROUNDS.get(mode); };

// Where one who walks is: along way (wayOf()) at top metres a second, waiting for a visitor who is before them, giving way to others they meet. After PATIENCE seconds
// they go round a visitor who stands still, at PAST metres, on the side that has room (ground; who runs only waits) and is the shorter way of the two, more slowly, and
// back in behind them. at: where they are drawn, as others see them. others: everybody who walks, { actor, at, go: their rover }.
// Who runs behind another (actor.behind metres, on the same path) keeps CLOSE metres of path from them and APART as one sees it, for the path comes back beside itself;
// and who is in front goes easier the further back the other is, and waits at eight metres: they came round the whole path and ran through who was held up.
const PATIENCE = 1.2;
const PAST = 0.9;
const GIVEN = 0.55;                                                    // how far aside they give way
const CLOSE = 1.2;
const APART = 1;
export function rover(actor, way, top, ground, at, yaw) {
  const ran = actor.pace > 1.6;
  const me = { x: at.x, z: at.z, yaw, pace: 0, speed: 0, gone: (actor.from ?? 0) % way.long, aside: 0, after };      // pace: along the path; speed: over the ground; aside: metres to the right of it
  const wait = { x: 0, z: 0, still: 0, held: 0, past: null };
  let aim = 0;
  let share = 1;
  let lean = 0;                                                        // their way against the path's, radians
  let steep = 0.66;                                                    // and as much of it at most: metres aside for one on
  let first = true;
  function round(eye, near, ahead, dt) {
    if (Math.hypot(eye.x - wait.x, eye.z - wait.z) > 0.3) Object.assign(wait, { x: eye.x, z: eye.z, still: 0, past: null });
    wait.still += dt;
    wait.held = ahead && me.pace < 0.1 ? wait.held + dt : 0;
    if (wait.past !== null || Math.min(wait.still, wait.held) < PATIENCE || near < 0.3) return;
    wait.held = 0;                                                     // no room on either side: asked again after as long
    const spots = Array.from({ length: 23 }, (_, i) => way.along(me.gone + i * 0.2));
    const [x, z, to] = spots.slice(0, 13).reduce((a, b) => (Math.hypot(b[0] - eye.x, b[1] - eye.z) < Math.hypot(a[0] - eye.x, a[1] - eye.z) ? b : a));
    const theirs = (eye.z - z) * Math.sin(to) - (eye.x - x) * Math.cos(to);      // how far to the right of the path they stand
    const room = (by) => {                                             // and not on the inside of a corner so sharp that it would lead them backwards
      const beside = spots.map(([px, pz, a]) => [px - by * Math.cos(a), pz + by * Math.sin(a), a]);
      return beside.every(([px, pz, a], i) => ground.clear(px, pz) > 0.34 && (!i || (px - beside[i - 1][0]) * Math.sin(a) + (pz - beside[i - 1][1]) * Math.cos(a) > 0.05));
    };
    wait.past = [theirs + PAST, theirs - PAST].sort((a, b) => Math.abs(a) - Math.abs(b)).find(room) ?? null;
    if (wait.past !== null) steep = near < 1.4 ? 2 : 0.66;              // from close by first aside, then on
  }
  // Whether by metres to the right of the path, from here on, is ground as high as the path's, with room, and leads on.
  function level(by) {
    let last = null;
    for (let s = -0.3; s < 1.9; s += 0.3) {
      const [x, z, a] = way.along(me.gone + s);
      const [px, pz] = [x - by * Math.cos(a), z + by * Math.sin(a)];
      if (ground && (ground.clear(px, pz) < 0.34 || Math.abs(ground.height(px, pz) - ground.height(x, z)) > 0.04)) return false;
      if (last && (px - last[0]) * Math.sin(a) + (pz - last[1]) * Math.cos(a) < 0.05) return false;
      last = [px, pz];
    }
    return true;
  }
  // How much of their pace the other of the two leaves them.
  function paired(others) {
    const other = others.find((o) => o.actor !== actor && o.actor.path === actor.path && !o.actor.behind !== !actor.behind)?.go;
    if (!other) return 1;
    const gap = (((actor.behind ? other.gone - me.gone : me.gone - other.gone) % way.long) + way.long) % way.long;
    if (!actor.behind) return 1 - smooth(clamp((gap - 3.5) / 4.5, 0, 1));
    const [x, z] = after(0.35);
    const next = Math.hypot(x - other.x, z - other.z);
    if (next < APART && next < Math.hypot(me.x - other.x, me.z - other.z)) return 0;
    return clamp((gap - CLOSE) / (actor.behind - CLOSE), 0, 1);
  }
  // How far aside they are s metres of path on.
  const give = (s) => { const d = aim - me.aside; return me.aside + Math.sign(d) * Math.min(Math.abs(d) * (1 - Math.exp(-s / 0.45)), steep * s); };
  function step(dt, eye, others) {
    const [sin, cos] = [Math.sin(me.yaw), Math.cos(me.yaw)];
    const [ex, ez] = eye ? [eye.x - me.x, eye.z - me.z] : [99, 99];
    const near = Math.hypot(ex, ez);
    const before = ex * sin + ez * cos;
    const ahead = near < 0.9 || (near < (ran ? 2.6 : 1.9) + (actor.behind ?? 0) && before > 0.45 * near);      // behind: how far they run behind another, who stops first
    if (eye && ground && !ran) round(eye, near, ahead, dt);
    if (near < 0.25 || near > 4 || before < -0.7) wait.past = null;
    if (wait.past === null) steep = 0.66;
    const much = paired(others);                                       // and slower into a bend, the sharper the more
    const stop = (ahead && wait.past === null) || much < 0.05;
    me.pace += ((stop ? 0 : wait.past === null ? top * much * (1 - 0.45 * Math.min(1, Math.abs(wrap(way.along(me.gone + 0.8)[2] - way.along(me.gone)[2])) / 2.6)) : top * 0.6 * Math.cos(lean)) - me.pace) * (1 - Math.exp(-dt / (stop ? 0.16 : 0.4)));
    // Who comes by at arm's length and more is no reason to; and nobody goes up on a crossing stone for it, off a kerb, or round a corner on so short a way that it leads back.
    const met = others.some((o) => { const [dx, dz] = [o.at.x - me.x, o.at.z - me.z]; return o.at !== at && Math.hypot(dx, dz) < 2.4 && dx * sin + dz * cos > -0.3 && Math.abs(dz * sin - dx * cos + me.aside) < 1.2 + me.aside; });
    aim = wait.past ?? (met && !actor.behind && level(GIVEN) ? GIVEN : 0);
    const was = me.aside;
    const pace = me.pace / Math.max(1, share);
    const on = pace * dt * share;
    me.aside = give(on);
    me.gone = (me.gone + pace * dt) % way.long;
    const [x, z, to, covers] = way.along(me.gone);
    // less where the path turns back on itself; and who is aside on the outside of a bend has more ground to cover: at the path's own pace their feet were left behind, and jumped
    const bend = Math.abs(me.aside) < 0.01 ? 0 : wrap(way.along(me.gone + 0.05)[2] - way.along(me.gone - 0.05)[2]) / 0.1;
    share = Math.max(0.35 * covers, covers + me.aside * bend);
    lean = on ? Math.atan2(me.aside - was, on) : 0;
    me.speed = (pace * share) / Math.cos(lean);
    me.yaw = first ? to : me.yaw + wrap(to - lean - me.yaw) * (1 - Math.exp(-dt / 0.065));
    first = false;
    me.x = x - me.aside * Math.cos(to);
    me.z = z + me.aside * Math.sin(to);
  }
  // [x, z, yaw] of them s metres from here, for a foot to be put there now.
  function after(s) {
    if (!s) return [me.x, me.z, me.yaw];
    const [x, z, to] = way.along(me.gone + s / share);
    const off = give(s);
    return [x - off * Math.cos(to), z + off * Math.sin(to), to - Math.atan2(give(s + 0.05) - off, 0.05)];
  }
  return Object.assign(me, { step });
}
// How one who goes somewhere goes: a foot that is put down stays where it was put, in the town, till it is lifted, and the body is carried over it.
// A leg is down for DOWN of a round of two steps (60 parts of a hundred at a walk, 36 at a run), and the round is as long as the leg's own reach asks for;
// so the steps come as quickly as the ground does. Where a foot goes next is asked of the path. The hips ride as high as the leg that stands lets them,
// and each knee bends by what is left between hip and foot.
// rest: the joints by name (makeFigure()); foot: how far the sole is under the ankle, and how far behind and before it the foot reaches.
const DOWN = { walk: 0.60, run: 0.36 };
export function strider(THREE, bones, rest, foot, { ran = false, robed = false, lift = 0 } = {}) {
  const at = (name) => bones.find(([b]) => b === name)[2];
  const flex = robed ? (ran ? 0.75 : 0.4) : 1;                                       // under a long skirt a foot is hardly raised: it came out through the cloth
  const legs = ['L', 'R'].map((side, i) => {
    const [hip, knee, ankle] = ['thigh.', 'shin.', 'foot.'].map((name) => at(name + side));
    const [a, b] = [[knee, hip], [ankle, knee]].map(([p, q]) => [p[1] - q[1], p[2] - q[2]]);
    return {
      late: i / 2, wide: hip[0] * (ran ? 0.6 : 0.8), hip: hip.map((v, k) => v - at('pelvis')[k]), side: ankle[0] - hip[0],
      long: [Math.hypot(...a), Math.hypot(...b)], lean: [a, b].map(([y, z]) => Math.atan2(z, -y)), out: (rest.get('foot.' + side).base[1]) * RAD,
      thigh: rest.get('thigh.' + side).o, shin: rest.get('shin.' + side).o, foot: rest.get('foot.' + side).o,
      x: 0, y: 0, z: 0, yaw: 0, tip: 0, air: 0, free: 0, up: false, from: { x: 0, y: 0, z: 0, yaw: 0, tip: 0, p: 0 },      // where its sole is, in the town; tip: the toe lower than the heel, radians
    };
  });
  const fore = ran ? 0.40 : robed ? 0.42 : 0.46;                       // how much of a step's reach is before the hip; the rest is behind it
  const long = legs[0].long[0] + legs[0].long[1];
  const reach = 2 * long * Math.sin(ran ? (robed ? 0.36 : 0.45) : robed ? 0.30 : 0.42);      // what a foot covers under the hip while it is down
  const round = reach / (ran ? DOWN.run : DOWN.walk);
  const pelvis = rest.get('pelvis');
  const [turned, back, q, euler, hip] = [new THREE.Quaternion(), new THREE.Quaternion(), new THREE.Quaternion(), new THREE.Euler(), new THREE.Vector3()];
  let p = 0;
  let much = 0;                                                       // the length of a step now, as a share of a whole one
  let down = DOWN.walk;
  let set = false;
  const phase = (leg) => (p + leg.late) % 1;
  const put = (leg, [x, z, yaw], on, ground) => { leg.x = x + Math.sin(yaw) * on + Math.cos(yaw) * leg.wide; leg.z = z + Math.cos(yaw) * on - Math.sin(yaw) * leg.wide; leg.yaw = yaw; leg.y = under(leg, ground); };
  // A foot half over an edge is on the higher of the two.
  const under = ({ x, z, yaw }, ground) => { const [s, c] = [Math.sin(yaw), Math.cos(yaw)]; return Math.max(ground(x - s * foot.heel * 0.8, z - c * foot.heel * 0.8), ground(x + s * foot.toe * 0.8, z + c * foot.toe * 0.8)); };
  // dt on, at so many metres a second; path(s): [x, z, yaw] of the body s metres from where it is now; ground: its height at x, z.
  function step(dt, speed, path, ground) {
    const least = (0.75 * (ran ? 2.1 : 0.9)) / round;                 // who goes slowly takes short steps, not slow ones
    const rate = Math.max(speed / round, least);
    down = ran ? DOWN.walk + (DOWN.run - DOWN.walk) * smooth(clamp((speed - 0.5) / 0.8, 0, 1)) : DOWN.walk;
    const step_ = (speed * down) / rate;
    much = Math.min(1, step_ / reach);
    const here = path(0);
    if (!set || !dt || legs.some((leg) => Math.hypot(leg.x - here[0], leg.z - here[1]) > 1.6 * long)) {      // set down anywhere: in the middle of a step
      for (const leg of legs) { const f = phase(leg); Object.assign(leg, { up: false, tip: 0, air: 0, free: 0 }); put(leg, here, step_ * (f < down ? fore - f / down : fore - 1 + (f - down) / (1 - down)), ground); }
      set = true;
      if (!dt) return;
    }
    const still = speed < 0.03 && legs.every((leg) => !leg.up && Math.abs((leg.x - here[0]) * Math.sin(here[2]) + (leg.z - here[1]) * Math.cos(here[2])) < 0.05);
    if (!still) p = (p + rate * dt) % 1;
    for (const leg of legs) {
      const f = phase(leg);
      const was = leg.f ?? f;
      leg.f = f;
      if (leg.up && f < was) { leg.up = false; put(leg, path(0), step_ * fore - speed * (f / rate), ground); }      // down, where it would have been had the frame ended then
      if (!leg.up && f >= down) { leg.up = true; const { x, y, z, yaw, tip } = leg; Object.assign(leg.from, { x, y, z, yaw, tip, p: Math.min(f, Math.max(down, was)) }); }
      if (!leg.up) {
        const u = f / down;
        leg.tip = much * flex * (u < 0.16 ? -0.26 * (1 - u / 0.16) : (ran ? 0.80 : 0.46) * Math.max(0, (u - 0.55) / 0.45) ** 2);      // on its heel, flat, and off over its toes
        leg.air = leg.free = 0;
        continue;
      }
      const { from } = leg;
      const k = clamp((f - from.p) / (1 - from.p), 0, 1);
      put(leg, path((speed * (1 - f)) / rate), step_ * fore, ground);
      const e = smooth(k) + (ran ? 0.8 * k * (1 - k) ** 2 : 0);         // at a run it is on its way as it leaves
      leg.free = ran ? long * 0.25 * k * (1 - k) : 0;
      const rise = leg.y > from.y ? smooth(Math.min(1, k * 3)) : smooth(Math.max(0, (k - 0.4) / 0.6));      // up on to a step early, down from one late
      leg.x = from.x + (leg.x - from.x) * e;
      leg.z = from.z + (leg.z - from.z) * e;
      leg.yaw = from.yaw + wrap(leg.yaw - from.yaw) * e;
      leg.y = Math.max(from.y + (leg.y - from.y) * rise, under(leg, ground));      // and never through the edge
      leg.tip = from.tip + (-0.26 * much * flex - from.tip) * smooth(Math.min(1, k / 0.8));
      leg.air = long * (ran ? (robed ? 0.08 : 0.18) : robed ? 0.035 : 0.055) * Math.max(0.5, much) * (1 - ((k - 0.35) / (k < 0.35 ? 0.35 : 0.65)) ** 2);
    }
  }
  const fore_ = (side) => much * Math.cos(phase(legs[side === 'L' ? 0 : 1]) * 2 * Math.PI - 0.2);
  const hips = () => -0.09 * fore_('L');                              // the hip goes with its leg
  // The bones for it, of a body that stands at x, y, z and is turned by yaw.
  function stand(x, y, z, yaw) {
    const f = phase(legs[0]) * 2 * Math.PI;
    const tall = long / 0.85;
    turned.setFromEuler(euler.set(0, hips(), 0.025 * much * Math.sin(f), 'ZYX'));      // higher where a leg stands
    pelvis.o.quaternion.copy(turned);
    back.copy(turned).invert();
    const over = (ran ? 0.006 : 0.016) * tall * much * Math.sin(f);    // over the foot that is down
    let high = Infinity;
    for (const leg of legs) {
      const [s, c] = [Math.sin(yaw), Math.cos(yaw)];
      const [dx, dz] = [leg.x - x, leg.z - z];
      const [st, ct] = [Math.sin(leg.tip), Math.cos(leg.tip)];
      // the ankle over a sole that is tipped on its toe or its heel
      const [to, edge] = leg.tip > 0 ? [foot.toe, 1] : [foot.heel, -1];
      const on = foot.low * st + edge * to * (1 - ct);
      const a = leg.yaw - yaw;
      hip.set(...leg.hip).applyQuaternion(turned);
      leg.to = [dx * c - dz * s + on * Math.sin(a) - hip.x - over, leg.y - y + foot.low * ct + edge * to * st + leg.air, dx * s + dz * c + on * Math.cos(a) - hip.z, a];
      const most = long * (0.999 - 0.007 * much);
      let its = leg.to[1] + Math.sqrt(Math.max(0, most * most - (leg.to[0] - leg.side) ** 2 - leg.to[2] ** 2)) - hip.y + leg.free;      // free: a runner's foot in the air holds nobody down
      its = Math.max(its, leg.y - y + pelvis.y - 0.15 * tall);          // and who turns on the spot lets the foot behind go: held by it, a child at the end of the street sat down
      const k = 0.03 * tall;
      const h = Math.max(0, k - Math.abs(high - its)) / k;
      high = Math.min(high, its) - (high < Infinity ? (h * h * k) / 4 : 0);
      leg.under = hip.y;
    }
    if (ran) high = Math.min(high, pelvis.y + lift - long * much * (0.04 + 0.03 * Math.cos(2 * (f - Math.PI * down))));      // a run is low over the foot that is down, and high between two
    pelvis.o.position.set(over, high, 0);
    for (const leg of legs) {
      const [dx, y_, dz, a] = leg.to;
      const dy = Math.min(-0.05, y_ - high - leg.under);
      const e = Math.hypot(dx, dy);
      const roll = Math.atan2(dx, -dy) - Math.asin(clamp(leg.side / e, -1, 1));
      const [la, lb] = leg.long;
      const d = Math.min(Math.hypot(e, dz), 0.9998 * (la + lb));
      const way = Math.atan2(dz, e);
      const bend = Math.acos(clamp((la * la + d * d - lb * lb) / (2 * la * d), -1, 1));
      const low = Math.acos(clamp((lb * lb + d * d - la * la) / (2 * lb * d), -1, 1));
      const thigh = leg.lean[0] - way - bend;
      const knee = leg.lean[1] - way + low - thigh;
      leg.thigh.quaternion.copy(back).multiply(q.setFromEuler(euler.set(thigh, 0, roll, 'ZYX')));
      leg.shin.quaternion.setFromEuler(euler.set(knee, 0, 0, 'ZYX'));
      q.setFromEuler(euler.set(thigh + knee, 0, roll, 'ZYX')).invert();
      leg.foot.quaternion.setFromEuler(euler.set(leg.tip, a + leg.out, 0, 'YXZ')).premultiply(q);
      leg.knee = knee;
    }
  }
  return { step, stand, legs, round, hips, fore: fore_ };      // hips: how they are turned, radians; fore: how far that leg is before the other, 1 to -1
}

// Pigeons: actor.flock[1] of them, one bird of the file written out as often, each on its own bones in one mesh. They stand, walk, peck and look about;
// when a visitor comes within SCARE metres of one, it and those by it go up and settle at another of the actor's roosts, [x, z] each.
// actor.coats: which coat each has, or the town's mix; about: how far from a roost they go, where there is less room than on the piazza; perch: [x, y, z, yaw] each, for birds that
// stay where they are (in a cage): they stand and look about.
// They are nobody to aim at (box), and sight.js never makes a likeness of them.
// COATS: the seven places of PLUME (world-models/town/forecourt.py): near black, slate, blue-grey, a closed wing's grey, the neck's green and violet, white.
const COATS = [
  null,                                                               // the file's own: a blue-grey bird with two bars
  ['#15161a', '#3b3f49', '#5f6570', '#757b86', '#2f5c4c', '#54395f', '#d8d5cd'],      // a dark one
  ['#2a2b31', '#6d727c', '#a9aeb6', '#d3d4d4', '#5d8573', '#7d6486', '#f0eee8'],      // a pale one
  ['#2b1a14', '#6b4334', '#9c7360', '#c9b09e', '#6d5a48', '#74485a', '#efe6da'],      // a red one
  ['#8f8c88', '#bdb8b0', '#dcd8cf', '#e9e5dc', '#d3cfc4', '#cfc4c2', '#f6f3ec'],      // a white one, grey in its bars
  ['#4a3222', '#8d6a4b', '#b8946c', '#d4b893', '#a3835f', '#a07a68', '#f0e6d6'],      // a fawn one
];
const FLOCK_STEPS = [0.006, 0.012, 0.022];
const SCARE = 2;
const FLOCK_AT = 1.9;                                                 // how far from a roost's middle they walk
const alarm = { at: null, t: -1e3, to: 0 };                           // the last to go up, for the rest of them, whichever mesh they are in
function flock(ctx, actor, uniforms, source) {
  const { THREE, mode, rig } = ctx;
  const { bones } = source.userData;
  const [first, each] = actor.flock;
  const N = bones.length;
  if (each * N > PARTS) throw new Error('village: ' + each + ' birds of ' + N + ' bones, the material turns ' + PARTS);
  unpack(source);
  source.updateMatrixWorld(true);
  const mass = gather(ctx);
  const stops = [];
  for (let k = 0; k < each; k += 1) {
    const own = COATS[actor.coats?.[k] ?? [0, 1, 0, 2, 0, 3, 1, 0, 2, 0, 1, 0][(first + k) % 12]];
    source.traverse((o) => {
      if (!o.isMesh) return;
      const { ramp, finish } = o.geometry.userData;
      const [kind, rough, light = 0] = WEAR[finish];
      const { color, position, normal } = o.geometry.attributes;
      mass.add({ geometry: { attributes: { position, normal, color: { itemSize: 4, getX: (i) => color.getX(i), getY: (i) => color.getY(i), getZ: () => 128 / 255, getW: (i) => color.getW(i) + (k * N) / 255 } }, index: o.geometry.index } }, o.matrixWorld, { color: { r: 1, g: 1, b: 1 }, rough: Math.round(rough * 255), light, finish: kind });
      const dye = (own && ramp.length === own.length ? own : ramp.map((c) => c[mode === 'day' ? 0 : 1])).map((c) => rig.color(c));
      stops.push({ at: color, stops: dye });
      // The file has the left leg and wing alone, open and closed: turned over they are the right ones.
      const right = (i) => bones.findIndex(([name]) => name === bones[Math.round(color.getW(i) * 255)][0].replace(/\.L$/, '.R'));
      const left = [];
      for (let i = 0; i < o.geometry.index.count; i += 3) { const t = [0, 1, 2].map((q) => o.geometry.index.getX(i + q)); if (/\.L$|^fold$/.test(bones[Math.round(color.getW(t[0]) * 255)][0])) left.push(t[0], t[2], t[1]); }
      if (!left.length) return;
      const kept = [...new Set(left)];
      const to = new Map(kept.map((i, q) => [i, q]));
      const [P, D] = [position, normal].map((a, n) => { const out = new Float32Array(kept.length * 3); kept.forEach((i, q) => { const p = new THREE.Vector3(a.getX(i), a.getY(i), a.getZ(i)); if (!n) p.applyMatrix4(o.matrixWorld); out.set([-p.x, p.y, p.z], q * 3); }); return new THREE.BufferAttribute(out, 3); });
      mass.add({ geometry: { attributes: { position: P, normal: D, color: { itemSize: 4, getX: (i) => color.getX(kept[i]), getY: (i) => color.getY(kept[i]), getZ: () => 128 / 255, getW: (i) => (right(kept[i]) + k * N) / 255 } }, index: new THREE.BufferAttribute(new Uint32Array(left.map((i) => to.get(i))), 1) } }, new THREE.Matrix4(), { color: { r: 1, g: 1, b: 1 }, rough: Math.round(rough * 255), light, finish: kind });
      stops.push({ at: { count: kept.length, getZ: (i) => color.getZ(kept[i]) }, stops: dye });
    });
  }
  const geometry = mass.build();
  dyed(geometry, stops);
  const turns = new Float32Array(PARTS * 16);
  const mesh = new THREE.Mesh(geometry, dress(villageMaterial(ctx, mode, uniforms, { parts: turns }), ctx, null, -1));
  mesh.name = 'actor-' + actor.id;
  mesh.position.set(actor.at[0], height(...actor.at), actor.at[1]);
  const levels = thinned(ctx, geometry, FLOCK_STEPS);
  geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 3);
  const at = Object.fromEntries(bones.map(([name, , head], i) => [name, { i, head }]));
  const shades = underfoot(ctx, each);
  mesh.add(shades.mesh);

  const dice = (() => { let s = 7919 * (first + 1); return () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; })();
  const about = actor.about ?? FLOCK_AT;
  const place = (roost, n) => {                                       // the n-th bird's place about a roost: no two on one spot
    const a = n * 2.39996 + roost * 1.7;
    const r = (0.45 + 0.42 * Math.sqrt(n)) * Math.min(1, about / 1.4);
    return [actor.roosts[roost][0] + Math.sin(a) * r, actor.roosts[roost][1] + Math.cos(a) * r];
  };
  const birds = Array.from({ length: each }, (_, k) => {
    const [x, fixed, z, yaw] = actor.perch?.[k] ?? [place(0, first + k)[0], null, place(0, first + k)[1], dice() * 6.283];
    return { n: first + k, roost: 0, x, z, y: 0, fixed, yaw, to: null, does: 'stand', until: dice() * 2, step: dice() * 6, dip: 0, bow: 0, head: 0, turn: 0, open: 0, air: null, size: fixed === null ? 0.92 + 0.16 * dice() : 0.88 };      // a cage is 0.4 m across, and its bird is not to stand in the bars
  });
  const [root, local, m4, q, euler, one, spot] = [new THREE.Matrix4(), new THREE.Matrix4(), new THREE.Matrix4(), new THREE.Quaternion(), new THREE.Euler(), new THREE.Vector3(), new THREE.Vector3()];
  // A bone turned about its joint, laid at where, and this size.
  const joint = (out, base, where, rx, ry, rz, size, head) => out.multiplyMatrices(base, m4.compose(spot.set(...where), q.setFromEuler(euler.set(rx, ry, rz, 'YXZ')), one.setScalar(size))).multiply(m4.makeTranslation(-head[0], -head[1], -head[2]));

  function next(b, t) {                                               // what it does now: mostly it pecks its way along
    const r = dice();
    const [cx, cz] = actor.roosts?.[b.roost] ?? [b.x, b.z];
    b.does = b.fixed !== null ? 'stand' : r < 0.42 ? 'peck' : r < 0.78 ? 'walk' : 'stand';
    b.until = t + (b.does === 'peck' ? 1.2 + 2.2 * dice() : b.does === 'walk' ? 1.5 + 2.5 * dice() : 0.8 + 2.4 * dice());
    if (b.does === 'walk') {
      const a = dice() * 6.283;
      const d = about * Math.sqrt(dice());
      b.to = [cx + Math.sin(a) * d, cz + Math.cos(a) * d];
    }
  }
  function flush(b, t, eye) {
    if (t - alarm.t > 1.6) {                                          // the first of them picks where to: well away from who comes
      const far = actor.roosts.map(([x, z], i) => [i, Math.hypot(x - eye.x, z - eye.z)]).filter(([i, d]) => i !== b.roost && d > 9);
      alarm.to = (far[Math.floor(dice() * far.length)] ?? [(b.roost + 1) % actor.roosts.length])[0];
    }
    Object.assign(alarm, { at: [b.x, b.z], t });
    b.roost = alarm.to % actor.roosts.length;                       // the alarm is one for every flock there is
    const [x, z] = place(b.roost, b.n);
    const long = Math.hypot(x - b.x, z - b.z);
    b.air = { from: [b.x, b.z], to: [x, z], t, takes: 0.9 + long / 7.5, high: Math.min(5.6, 1.4 + long * 0.17), beat: 5.2 + 0.8 * dice(), out: (dice() - 0.5) * 3.2 };
    b.does = 'fly';
  }
  function one_(b, k, t, dt, eye) {
    const near = eye ? Math.hypot(eye.x - b.x, eye.z - b.z) : 99;
    if (b.fixed === null && !b.air && eye && (near < SCARE || (alarm.at && t - alarm.t < 0.9 && t - alarm.t > 0.06 * (b.n % 7) && Math.hypot(alarm.at[0] - b.x, alarm.at[1] - b.z) < 2.6 && near < 7))) flush(b, t, eye);
    const soft = (now, to, s) => now + (to - now) * (1 - Math.exp(-dt / s));
    let tilt = 0;
    let bob = 0;
    let bank = 0;
    if (b.air) {
      const u = clamp((t - b.air.t) / b.air.takes, 0, 1);
      const go = smooth(u);
      const [ax, az] = b.air.from;
      const [bx, bz] = b.air.to;
      const l = Math.hypot(bx - ax, bz - az) || 1;
      const side = Math.sin(Math.PI * go) * b.air.out;
      const [x, z] = [ax + (bx - ax) * go + ((bz - az) / l) * side, az + (bz - az) * go - ((bx - ax) / l) * side];
      const to = Math.atan2(x - b.x, z - b.z);
      if (Math.hypot(x - b.x, z - b.z) > 1e-4) { const d = wrap(to - b.yaw); b.yaw += d * (1 - Math.exp(-dt / 0.12)); bank = clamp(-d * 0.9, -0.7, 0.7); }
      [b.x, b.z] = [x, z];
      b.y = b.air.high * Math.min(1, 3.2 * u) * smooth(clamp((1 - u) / 0.45, 0, 1));
      tilt = -0.75 * smooth(clamp(1 - u / 0.25, 0, 1)) - 0.95 * smooth(clamp((u - 0.80) / 0.14, 0, 1)) * smooth(clamp((1.0 - u) / 0.05, 0, 1));
      b.open = u > 0.985 ? 0 : 1;
      if (u >= 1) { b.air = null; b.y = 0; b.open = 0; b.does = 'stand'; b.until = t + 0.6 + dice(); }
    } else {
      if (t > b.until) next(b, t);
      if (b.does === 'walk') {
        const [dx, dz] = [b.to[0] - b.x, b.to[1] - b.z];
        const d = wrap(Math.atan2(dx, dz) - b.yaw);
        b.yaw += clamp(d, -4 * dt, 4 * dt);
        const go = Math.min(0.34 * dt * clamp(1.2 - Math.abs(d), 0, 1), Math.hypot(dx, dz));
        b.x += Math.sin(b.yaw) * go;
        b.z += Math.cos(b.yaw) * go;
        b.step += go * 52;
        bob = 0.011 * Math.sin(b.step * 2);                           // the head stays where it is while the body walks on under it, then catches up
        if (Math.hypot(dx, dz) < 0.05) b.until = 0;
      } else if (b.does === 'stand' && dice() < dt * 1.3) b.turn = (dice() - 0.5) * 2.2;       // a head turns in jerks
    }
    const pecks = b.does === 'peck' ? 0.62 + 0.38 * Math.max(0, Math.sin(t * 11 + b.n)) * (Math.sin(t * 1.9 + b.n * 2) > -0.3 ? 1 : 0) : 0;
    b.dip = soft(b.dip, pecks, 0.045);
    b.bow = soft(b.bow, b.does === 'peck' ? 1 : 0, 0.14);
    b.head = soft(b.head, b.does === 'stand' ? b.turn : 0, 0.05);
    const o = k * N;
    const [px, pz] = [b.x - mesh.position.x, b.z - mesh.position.z];
    const ground = (b.fixed ?? height(b.x, b.z)) - mesh.position.y;
    root.compose(spot.set(px, ground + b.y, pz), q.setFromEuler(euler.set(0, b.yaw, 0)), one.setScalar(b.size));
    const put = (name, m) => m.toArray(turns, (o + at[name].i) * 16);
    const body = joint(new THREE.Matrix4(), root, at.body.head, 0.50 * b.bow + tilt, 0, bank, 1, at.body.head);
    put('body', body);
    const h = at.head.head;
    put('head', joint(local, body, [h[0], h[1], h[2] + bob], 1.42 * b.dip - tilt * 0.7, b.head, 0, 1, h));
    put('fold', joint(local, body, at.fold.head, 0, 0, 0, b.open ? 0.001 : 1, at.fold.head));
    const s = b.air ? t - b.air.t : 0;
    const glide = b.air ? smooth(clamp((s / b.air.takes - 0.35) / 0.2, 0, 1)) * smooth(clamp((0.82 - s / b.air.takes) / 0.1, 0, 1)) * (0.5 + 0.5 * Math.sin(s * 2.3 + b.n)) : 0;
    const beat = (1 - 0.85 * glide) * Math.sin(s * b.air?.beat * 6.283);
    const late = (1 - 0.85 * glide) * Math.sin(s * b.air?.beat * 6.283 - 1.1);
    for (const [side, g] of [['L', 1], ['R', -1]]) {
      const w = at['wing.' + side].head;
      const tip = at['tip.' + side].head;
      const size = b.open ? 1 : 0.001;
      const arm = joint(new THREE.Matrix4(), body, [w[0] - g * 3, w[1], w[2]], 0, 0, g * (0.18 + 0.95 * (b.open ? beat : 0)), size, w);
      put('wing.' + side, arm);
      put('tip.' + side, joint(local, arm, tip, 0, 0, g * (-0.10 + 0.75 * (b.open ? late : 0)), 1, tip));
      const leg = at['leg.' + side].head;
      put('leg.' + side, joint(local, root, [leg[0], leg[1] - (b.open ? 0.0 : 0), leg[2]], b.open ? 1.35 * (Math.abs(tilt) > 0.3 ? 0.3 : 1) : b.does === 'walk' ? 0.55 * Math.sin(b.step + (g > 0 ? 0 : Math.PI)) : 0, 0, 0, 1, leg));
    }
    shades.put(k, px, ground, pz, b.yaw, 0.10 * b.size, 0.165 * b.size, (b.fixed === null ? 0.62 : 0) * Math.max(0, 1 - b.y / 0.9));
  }
  function update(t, dt, eye) {
    birds.forEach((b, k) => one_(b, k, t, dt, eye));
    const c = geometry.boundingSphere.center.set(0, 0, 0);
    for (const b of birds) c.add(spot.set(b.x - mesh.position.x, b.y + 0.1, b.z - mesh.position.z).multiplyScalar(1 / each));
    geometry.boundingSphere.radius = 0.4 + Math.max(...birds.map((b) => Math.hypot(b.x - mesh.position.x - c.x, b.y + 0.1 - c.y, b.z - mesh.position.z - c.z)));
    if (eye) {
      const far = Math.min(...birds.map((b) => Math.hypot(b.x - eye.x, b.z - eye.z)));
      geometry.setDrawRange(...levels[FLOCK_STEPS.filter((s) => far > s / FINE).length]);
      shades.mesh.visible = far < FEET;
      mesh.visible = far < (birds.some((b) => b.y > 0.9) ? 32 : CROWD.small);      // and so is a pigeon with its wings out, or a third of that on the ground
    }
  }
  return { id: actor.id, actor, mesh, turns, geometry, fg: mesh.material.userData.fg, box: { h: 0, r: -0.12 }, away: false, update, dispose: () => shades.dispose() };
}

// The shade under small feet: a soft dark spot each, laid on the ground. material.js has room for a few (BODIES).
// over: how much nearer the eye it is taken, which lifts it off the ground and moves nothing in the view: 0.978 is 35 mm from a visitor's height, over the highest slab.
function underfoot({ THREE }, many, over = 0.9985) {
  const geometry = new THREE.BufferGeometry();
  const P = new THREE.BufferAttribute(new Float32Array(many * 12), 3);
  const A = new THREE.BufferAttribute(new Float32Array(many * 12), 3);
  geometry.setAttribute('position', P);
  geometry.setAttribute('corner', A);
  geometry.setIndex(Array.from({ length: many }, (_, i) => [0, 1, 2, 0, 2, 3].map((k) => i * 4 + k)).flat());
  const mesh = new THREE.Mesh(geometry, new THREE.ShaderMaterial({
    vertexShader: 'attribute vec3 corner; varying vec3 vAt; void main() { vAt = corner; vec4 p = modelViewMatrix * vec4(position, 1.0); p.xyz *= ' + over.toFixed(4) + '; gl_Position = projectionMatrix * p; }',
    fragmentShader: 'varying vec3 vAt; void main() { float r = length(vAt.xy); float a = vAt.z * pow(max(1.0 - r * r, 0.0), 1.6); gl_FragColor = vec4(vec3(1.0 - a), 1.0); }',
    blending: 4, premultipliedAlpha: true, depthWrite: false, toneMapped: false, fog: false,      // 4: three's MultiplyBlending, a name rig.js does not hand on
  }));
  mesh.name = 'village-underfoot';
  mesh.renderOrder = -10.58;
  mesh.frustumCulled = false;
  const CORNERS = [[-1, -1], [-1, 1], [1, 1], [1, -1]];
  return {
    mesh,
    // one spot: its middle, which way it lies, half its width and its length, how dark
    put(i, x, y, z, yaw, wide, long, dark) {
      const [s, c] = [Math.sin(yaw), Math.cos(yaw)];
      CORNERS.forEach(([a, b], k) => {
        P.setXYZ(i * 4 + k, x + a * wide * 1.6 * c + b * long * 1.35 * s, y + 0.006, z - a * wide * 1.6 * s + b * long * 1.35 * c);
        A.setXYZ(i * 4 + k, a, b, dark);
      });
      P.needsUpdate = true;
      A.needsUpdate = true;
    },
    dispose() { geometry.dispose(); mesh.material.dispose(); },
  };
}

// The glow in the air about what somebody carries that is lit, and on level ground the light of it round their feet; null for who carries nothing lit. It lights
// nothing else: a lamp of material.js's is worked out for every spot outdoors.
// lamp: where its light is and of what colour, for whoever carries it to be lit by (throng()); of several, the first.
function shining(ctx, geometry, mesh, strong = 1) {
  const { color, vlAux, vlPart } = geometry.attributes;
  const by = new Map();                                                // the bone a light goes with: of its corners the one of most colour, for a light may be white in its middle
  const much = (i) => Math.max(color.getX(i), color.getY(i), color.getZ(i)) - Math.min(color.getX(i), color.getY(i), color.getZ(i));
  for (let i = 0; i < color.count; i += 1) if (vlAux.getY(i) === WEAR.lit[2] && !(much(i) <= much(by.get(vlPart.getX(i)) ?? -1))) by.set(vlPart.getX(i), i);
  return by.size ? glowing(ctx, geometry, mesh, [...by.values()], strong) : null;
}
// ones: a corner of each light, all of them in one draw; strong: how much of a glow they have. One of several has its glow by its own size and lays none on the ground.
// It is a fifth as strong for whoever stands before it (vFar), or it whitens the one who carries it.
function glowing({ THREE }, { attributes: { position, color, vlAux, vlPart } }, mesh, ones, strong) {
  const small = ones.length > 1;
  const v = new THREE.Vector3();
  const { x, y, z } = mesh.position;
  const CORNERS = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  const [corners, tints, index] = [[], [], []];
  const lights = ones.map((one, i) => {
    const box = new THREE.Box3();
    for (let k = 0; k < position.count; k += 1) if (vlAux.getY(k) === WEAR.lit[2] && vlPart.getX(k) === vlPart.getX(one)) box.expandByPoint(v.fromBufferAttribute(position, k));
    const size = box.getSize(v).length();
    const wide = small ? size * 1.7 : 0.42 + size * 0.5;
    const tint = new THREE.Vector3(color.getX(one), color.getY(one), color.getZ(one)).multiplyScalar(small ? 0.7 * strong : strong);
    const level = !small && wide < 0.7 && [[1, 0], [-1, 0], [0, 1], [0, -1]].every(([a, b]) => Math.abs(height(x + a, z + b) - y) < 0.01);
    for (const flat of level ? [0, 1] : [0]) {
      const n = corners.length / 4;
      index.push(...(flat ? [0, 2, 1, 0, 3, 2] : [0, 1, 2, 0, 2, 3]).map((k) => n + k));
      for (const c of CORNERS) {
        corners.push(...c, flat, i);
        tints.push(...tint, wide);
      }
    }
    return { middle: box.getCenter(new THREE.Vector3()), part: vlPart.getX(one) * 16, position: new THREE.Vector3(), tint };
  });
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(corners.length / 4 * 3), 3));
  geometry.setAttribute('corner', new THREE.BufferAttribute(new Float32Array(corners), 4));
  geometry.setAttribute('tint', new THREE.BufferAttribute(new Float32Array(tints), 4));
  geometry.setIndex(index);
  const glow = new THREE.Mesh(geometry, new THREE.ShaderMaterial({
    uniforms: { at: { value: lights.map((l) => l.position) }, ground: { value: y + 0.012 } },
    // up: it is gone before it reaches the ground, or the paving cut it off in a line
    vertexShader: 'attribute vec4 corner; attribute vec4 tint; uniform vec3 at[' + ones.length + ']; uniform float ground; varying vec3 vAt; varying float vUp; varying vec3 vTint; varying float vFar; void main() { vAt = corner.xyz; vFar = 1.0; vTint = tint.rgb; vec3 own = at[int(corner.w + 0.5)]; vUp = own.y + corner.y * tint.w; vec4 p; if (corner.z > 0.5) { vec4 o = modelMatrix * vec4(own, 1.0); p = viewMatrix * vec4(o.x + corner.x * 1.5, ground, o.z + corner.y * 1.5, 1.0); p.xyz *= 0.978; } else { p = modelViewMatrix * vec4(own, 1.0); vFar = 0.2 + 0.8 * smoothstep(0.8, 3.4, length(p.xyz)); p.xyz += vec3(corner.xy * tint.w, 0.0) - normalize(p.xyz) * 0.12; } gl_Position = projectionMatrix * p; }',
    fragmentShader: 'varying vec3 vTint; varying vec3 vAt; varying float vUp; varying float vFar; void main() { float r = length(vAt.xy); float a = vFar * pow(max(1.0 - r, 0.0), vAt.z > 0.5 ? 1.7 : 2.4) * (vAt.z > 0.5 ? 0.16 : 0.42 * smoothstep(0.03, 0.50, vUp)); gl_FragColor = vec4(vTint * a, 1.0);\n#include <colorspace_fragment>\n}',
    blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false,
  }));
  glow.name = 'village-shining';
  glow.renderOrder = -10.5;
  glow.frustumCulled = false;
  mesh.add(glow);
  const turn = new THREE.Matrix4();
  return {
    lamp: lights[0],
    at: (turns) => lights.forEach((l) => l.position.copy(l.middle).applyMatrix4(turn.fromArray(turns, l.part))),
    dispose() { geometry.dispose(); glow.material.dispose(); },
  };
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