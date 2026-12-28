// The assay room: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/assay.py what they look like).
//
//   wheel     the touchstone goes round and the ten lamps about it are lit one after another; if one does not hold, all of them go out together. The first
//             time the seventh fails, the next all ten hold
//   cup       behind the far screen the cup is poured again by somebody who has not seen the first; then the screen's blind goes up on the two of them
//   ledger    its pages go over to the last, where a seal is still to be set. From then on it opens the post
//   furnace   its door goes up on the muffle, and the heat comes out into the room; again, and it comes down
import { halos, shaft, sparks, steam } from './air.js';
import { paper } from './many.js';
import { KIND } from './paints.js';
import { pictures } from './pictures.js';
import { photographed } from './sets.js';

const DRUM = [-30.95, 70.85];
const MID = 71.62;
// On the south wall two things that are real and old (world-models/town/SOURCES.md). Over the ledger a wall painting from Pompeii: in the smith god's workshop a shield is held up before
// the one it was made for, who looks and has not yet said a word. At the ledger's right, before a round ground with a beaded rim as a coin has it, a museum's scan of Marcus Aurelius
// (assay.py emperor(), scan.py SCANS), his surface laid out round his axis as the domus's portrait has hers.
const BUST = { x: -32.225, high: 0.66, foot: 1.12, gaze: (146 * Math.PI) / 180 };
const FORGE = { x: -30.95, y: 1.385, w: 1.04, h: 1.331 };              // its middle, its foot, its size on the wall
const PITCH = 1.267;                                                  // how far apart the wall's panels are (pictures.js)
const WICK = [-30.31, 1.28];                                          // the ledger's candle, before the wall
const f4 = (v) => v.toFixed(4);
const H = f4(BUST.high);
const REAL = {
  laid: `  if (uPhotos > 0.5 && kind == ${KIND.fresco} && p.z > HI.z - 0.05 && an.z > 0.6 && p.y > 0.98 && p.y < 2.86) {
    float hand_ = 0.0035 * (noise(s * 11.0) - 0.5); float worn_ = smoothstep(0.50, 0.85, fbm(s * 5.0 + 3.0) + 0.5 * (ga.r + gb.g)); float w3 = 0.0035 + px * 0.6;
    if (abs(p.x - ${f4(DRUM[0])}) < ${f4(PITCH / 2 - 0.085)}) {               // the panel over the ledger, and the old wall let into it
      vec2 big = vec2(${f4(FORGE.w)}, ${f4(FORGE.h)}); vec2 w = vec2(${f4(FORGE.x + FORGE.w / 2)} - p.x, p.y - ${f4(FORGE.y)}); vec2 in2 = min(w, big - w); float out_ = min(in2.x, in2.y);
      float e = out_ + 0.016 * (fbm(s * 7.0) - 0.42) + 0.005 * (noise(s * 53.0) - 0.5); float jw = 0.012 * smoothstep(0.50, 0.90, noise(s * 9.0 + 2.0));
      vec3 t = FRESCO0 * (0.80 + 0.38 * grime) * (1.0 + 0.50 * ga.g + 0.30 * gb.b); t = mix(t, vPaint.rgb * 0.8, 0.26 * worn_); t *= 1.0 - 0.30 * smoothstep(0.45, 0.75, fbm(vec2(s.x * 6.0, s.y * 0.55) + 21.0));
      float line_ = max(abs(w.x - 0.5 * big.x) - ${f4(PITCH / 2 - 0.093)}, max(-0.068 - w.y, w.y - big.y - 0.068)) + hand_ * 0.7;      // a ground of its own for it, and a gilded line round that
      t = mix(t, FRESCO2 * (0.8 + 0.4 * grime), max(smoothstep(px, -px, line_), step(big.y, w.y))); t = mix(t, FRESCO3, 0.85 * (1.0 - 0.7 * worn_) * smoothstep(0.0040 + px, 0.0026, abs(line_)));
      t = mix(t, vec3(0.42, 0.34, 0.25) * (0.22 + 0.34 * noise(s * 90.0)), smoothstep(-jw - px, -jw + 0.001, e) * step(0.0005, jw));
      vec3 old_ = texture2D(uPainting, w / big).rgb; float kept_ = smoothstep(-0.001 - px * 0.5, 0.001 + px * 0.5, e);
      float lamp_ = length(p.xy - vec2(${WICK.map(f4).join(', ')}));
      old_ = NIGHTLY ? pow(old_, vec3(1.10)) * vec3(0.88, 0.96, 1.08) * mix(0.96, 0.50, smoothstep(0.35, 1.55, lamp_)) : pow(old_, vec3(1.12)) * vec3(1.10, 1.03, 0.90); L3.y *= mix(1.0, mix(NIGHTLY ? 0.55 : 0.62, 1.0, smoothstep(0.20, 0.95, lamp_)), kept_);      // the candle under it does not bleach it, and after hours it is what there is to see it by
      col = mix(t, old_, kept_); col *= 1.0 - 0.42 * smoothstep(0.010, 0.0, min(in2.x, big.y - w.y) + e - out_) * kept_;      // it lies a little deeper than the wall
      float crack_ = smoothstep(0.0040 + px, 0.0010, abs(fbm(s * 1.5 + 57.0) - 0.47)) * smoothstep(0.42, 0.62, noise(s * 1.1 + 3.0)); col *= 1.0 - 0.55 * crack_;      // what has cracked the wall since goes through the piece and the wall alike
      h = mix(0.0030 * ga.g + 0.0040 * smoothstep(-0.010, -0.002, e) * noise(s * 60.0), 0.0012 * dot(old_, vec3(0.33)) - 0.004, kept_); rough = mix(0.70, 0.94, kept_); coat = 0.18 * (1.0 - kept_); give = vec3(0.0);
    } else if (abs(p.x - ${f4(DRUM[0] - PITCH)}) < ${f4(PITCH / 2 - 0.085)}) {      // behind him a round red ground with a coin's beaded rim, for the marble to stand out from
      vec2 c = vec2(p.x - ${f4(DRUM[0] - PITCH)}, p.y - ${f4(BUST.foot + 0.50)}); float r_ = length(c) + hand_ * 0.7; float a_ = atan(c.y, c.x);
      vec3 plain_ = FRESCO1 * (0.80 + 0.38 * grime) * (1.0 + 0.50 * ga.g + 0.30 * gb.b); plain_ = mix(plain_, vPaint.rgb * 0.8, 0.26 * worn_); plain_ *= 1.0 - 0.30 * smoothstep(0.45, 0.75, fbm(vec2(s.x * 6.0, s.y * 0.55) + 21.0)) * smoothstep(0.4, 2.6, p.y);      // the panel's sign is gone from over him
      vec3 t = mix(col, plain_, step(length(vec2(c.x, p.y - 1.95)), 0.285)); vec3 red_ = (NIGHTLY ? vec3(0.070, 0.020, 0.030) : vec3(0.115, 0.024, 0.017)) * (0.62 + 0.76 * fbm(s * 4.0 + 9.0)) * (1.0 + 0.8 * ga.g + 0.5 * gb.b); red_ = mix(red_, plain_ * 0.62, 0.55 * smoothstep(0.53, 0.80, fbm(s * 6.5 + 41.0) + 0.45 * (ga.r + gb.g)));      // an old red, rubbed through here and there
      t = mix(t, red_, smoothstep(px, -px, r_ - 0.470)); float gold_ = smoothstep(0.0065 + px, 0.0045, abs(r_ - 0.470)); gold_ = max(gold_, smoothstep(0.0035 + px, 0.0022, abs(r_ - 0.398)));
      vec2 bead_ = vec2((fract(a_ / 6.2831853 * 72.0) - 0.5) * 6.2831853 * 0.434 / 72.0, r_ - 0.434); gold_ = max(gold_, smoothstep(0.0125 + px, 0.0105, length(bead_)));
      col = mix(t, FRESCO3 * (0.85 + 0.3 * grime), 0.88 * gold_ * (1.0 - 0.55 * worn_)); rough = mix(rough, 0.72, step(r_, 0.470)); h *= 1.0 - 0.80 * smoothstep(0.470, 0.380, r_);
    }
  }
  if (kind == ${KIND.veined}) {                                         // his pillar: a marble of honey and cream, broken by veins of a purple brown
    vec3 q = vP * 3.1; vec2 q2 = vec2(q.x + 0.7 * q.z, q.y - 0.4 * q.z + 0.3 * q.x); float cloud_ = fbm(q2 * 1.3 + 5.0); vec2 bend_ = 1.5 * vec2(fbm(q2 * 1.1 + 2.0), fbm(q2 * 1.1 + 8.0));
    float break_ = abs(fbm(q2 * 1.15 + bend_) - 0.48); float vein_ = smoothstep(0.030 + px, 0.006, break_) * smoothstep(0.30, 0.55, noise(q2 * 1.9 + 3.0)); float pale_ = smoothstep(0.075, 0.020, abs(fbm(q2 * 2.3 - bend_ + 11.0) - 0.50));
    vec3 own_ = mix(vec3(0.44, 0.285, 0.125), vec3(0.60, 0.455, 0.265), smoothstep(0.25, 0.75, cloud_)); own_ = mix(own_, vec3(0.68, 0.58, 0.42), 0.45 * pale_); own_ = mix(own_, vec3(0.20, 0.085, 0.070), 0.80 * vein_); if (NIGHTLY) own_ *= vec3(0.62, 0.74, 0.86);
    col = mix(own_, own_ * 1.25, edge * 0.6) * (0.92 + 0.16 * grime); rough = 0.40; coat = 0.30; h = 0.0;
  }
  bool bust_ = kind == ${KIND.carved} && vPaint.a > 0.45; vec3 cast_ = n0; float true_ = 0.0;
  if (bust_) {                                                          // as tavern.js has it, for a head that is held upright
    vec2 g_ = vec2(${Math.sin(BUST.gaze).toFixed(6)}, ${Math.cos(BUST.gaze).toFixed(6)}); vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); float up_ = vO.y / ${H}; vec3 o3 = vec3(vO.x * g_.y - vO.z * g_.x, vO.y, vO.x * g_.x + vO.z * g_.y);
    float r2_ = max(dot(o3.xz, o3.xz), 1e-5); float turn_ = atan(o3.x, o3.z); vec2 at_ = vec2(fract(0.5 + turn_ / 6.2831853), up_); ox = vec3(ox.x * g_.y - ox.z * g_.x, ox.y, ox.x * g_.x + ox.z * g_.y); oy = vec3(oy.x * g_.y - oy.z * g_.x, oy.y, oy.x * g_.x + oy.z * g_.y);
    vec2 gx = vec2((o3.z * ox.x - o3.x * ox.z) / r2_ / 6.2831853, ox.y / ${H}); vec2 gy = vec2((o3.z * oy.x - o3.x * oy.z) / r2_ / 6.2831853, oy.y / ${H});
    vec3 m_ = textureGrad(uBust, at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));
    vec3 k_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); cast_ = vec3(k_.x * g_.y + k_.z * g_.x, k_.y, k_.z * g_.y - k_.x * g_.x);
    float loose_ = max(max(smoothstep(0.048, 0.064, abs(o3.x)), smoothstep(0.02, 0.0, o3.z)), max(smoothstep(0.765, 0.790, up_), smoothstep(0.640, 0.615, up_)));      // his hair and his beard, where the few triangles are farther from the scan than on his face
    float near_ = abs(m_.z * 0.16 - min(sqrt(r2_), 0.16)); float bare_ = smoothstep(0.450, 0.478, up_);      // near_: what stands behind a lock does not wear the lock. Under the beard the corners' own way holds: chest and shoulders are smooth
    true_ = smoothstep(0.10, 0.50, dot(cast_, n0)) * (1.0 - smoothstep(0.0040 + 0.0040 * loose_, 0.0090 + 0.0080 * loose_, near_)) * bare_ * uPhotos;
    vec3 fine_ = normalize(mix(n0, cast_, true_)); vec2 form_ = smoothstep(vec2(0.24), vec2(0.88), 0.5 + 0.5 * vec2(dot(vec3(abs(n0.x), n0.y, abs(n0.z)), vec3(0.355, 0.865, 0.355)), dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)))); col *= mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.y) / mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.x);      // as sets.js has it
    // Hollow or ridge, from how the way it leans changes: what the chisel and the drill left between the locks, finer than the triangles are.
    float st_ = 0.0030; float bend_ = textureGrad(uBust, at_ + vec2(st_, 0.0), gx, gy).r - textureGrad(uBust, at_ - vec2(st_, 0.0), gx, gy).r + textureGrad(uBust, at_ + vec2(0.0, st_), gx, gy).g - textureGrad(uBust, at_ - vec2(0.0, st_), gx, gy).g;
    float cut_ = clamp(bend_ * 1.5, -0.62, 0.30) * bare_ * (1.0 - smoothstep(0.010, 0.022, near_)) * mix(0.75, 1.0, loose_); vec3 q = vO * 9.0; float vein_ = smoothstep(0.050, 0.0, abs(fbm(q.xy * 0.55 + q.z * 0.5 + 11.0) - 0.47));
    float neck_ = smoothstep(0.012, -0.012, o3.z) * smoothstep(0.645, 0.615, up_); float tone2_ = mix(tone_, max(tone_, 0.52), neck_);      // beside his beard and under his hair the bare neck is no hollow
    vec3 own_ = mix(vec3(0.40, 0.35, 0.31), vec3(1.02), smoothstep(0.10, 0.62, mix(0.60, tone2_, (0.45 + 0.55 * loose_) * smoothstep(0.445, 0.500, up_)))) * (1.0 + cut_) * (0.80 + 0.26 * fbm(q.xy * 3.1 + q.zx * 1.7)) * mix(vec3(1.0), vec3(0.78, 0.76, 0.77), 0.40 * vein_);
    own_ *= 1.0 + 0.10 * (fbm(vO.xy * 34.0 + vO.zz * 21.0) - 0.5) + 0.10 * (1.0 - smoothstep(0.0008, 0.003, px)) * (noise(vO.xy * 420.0 + vO.zz * 310.0) - 0.5); own_ *= mix(vec3(0.86, 0.70, 0.54), vec3(1.0), smoothstep(-0.30, 0.02, cut_) * smoothstep(0.15, 0.50, mix(0.60, tone2_, loose_ * bare_)));      // its grain, and what has stayed brown in the hollows
    if (!NIGHTLY) own_ *= vec3(0.88, 0.80, 0.68);
    col *= mix(vec3(1.0), own_, 0.95 * uPhotos); rough = mix(rough, NIGHTLY ? 0.56 : 0.42, 0.9 * uPhotos); if (NIGHTLY) { col *= mix(vec3(1.0), vec3(1.42, 1.48, 1.02), uPhotos); coat = mix(coat, 0.08, uPhotos); L3.z *= 0.55; }
  }
`,
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
};
const photos = photographed({ lay: [], pictures: { uPainting: { file: 'thetis-forge/color.webp', srgb: true }, uBust: { file: 'marcus-aurelius/relief.webp', round: true } }, ...REAL });
const painted = (day) => { const own = pictures(day, { house: 'assay', medal: DRUM }); return { ...own, words: { ...own.words, NIGHTLY: String(!day) } }; };
// As smithy.js has them. The three: what falls on the cup (the high window; after hours the lamp over it), the lamps and the furnace, and the door.
export const LOOK = {
  day: {
    tint: [['#fff0d2', 1], ['#ff9a4c', 1], ['#d3e2f8', 1]], gain: [3.3, 3.0, 2.0], leaf: 0.34, deeper: 0.5, pictures: painted(true), photos,
    sources: [{ at: [-34.0, 3.07, 70.85], size: 0.5, tint: ['#fff0d2', 1] }, { at: [-33.42, 1.06, 68.85], size: 0.18, tint: ['#ff9a4c', 1] }, { at: [-27.2, 2.0, MID], size: 1.5, tint: ['#d3e2f8', 1] }, { at: [-28.75, 1.90, 74.0], size: 0.06, tint: ['#ffb060', 1], strength: 0.10 }, { at: [-29.55, 2.0, 67.6], size: 0.06, tint: ['#ffb060', 1], strength: 0.10 }],
    ambient: ['#a89e8a', 0.13], fire: [-33.42, 1.05, 68.4, 0], outside: ['#e6ebf0', 1.4], louvre: [-34.0, 3.07, 70.85, 5], lid: 3.7, trodden: DRUM, dado: ['#2a3a44', 1], band: ['#3a1d18', 1], tub: [-99, -99], extra: ['#ffa850'], shown: 1,
  },
  night: {
    tint: [['#ffc684', 1], ['#ff8a40', 1], ['#8a86e8', 1]], gain: [2.8, 2.8, 1.5], leaf: 0.26, pictures: painted(false), photos,
    sources: [{ at: [-30.95, 2.30, 70.85], size: 0.16, tint: ['#ffc684', 1] }, { at: [-33.42, 1.06, 68.85], size: 0.18, tint: ['#ff8a40', 1] }, { at: [-27.2, 2.0, MID], size: 1.5, tint: ['#8a86e8', 1] }, { at: [-28.75, 1.90, 74.0], size: 0.06, tint: ['#ff9a4a', 1], strength: 0.14 }, { at: [-29.55, 2.0, 67.6], size: 0.06, tint: ['#ff9a4a', 1], strength: 0.14 }],
    ambient: ['#6a5a90', 0.085], fire: [-33.42, 1.05, 68.4, 0], outside: ['#5a56a8', 0.9], louvre: [-30.95, 2.30, 70.85, 2.5], lid: 3.7, trodden: DRUM, dado: ['#2a2440', 1], band: ['#c08a3e', 1], tub: [-99, -99], extra: ['#ffa040'], shown: 1,
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b
const TEN = 10;
const EACH = 0.42;                                                    // seconds from one lamp to the next
const FAILS = 7;                                                      // which does not hold, every other time

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const up3 = ([x, y, z]) => new THREE.Vector3(x, y + G, z);
  const smoke = steam(ctx, 24, { size: 0.16, life: 2.2, tint: day ? [0.80, 0.80, 0.82] : [0.62, 0.56, 0.86], strength: 0.09 });
  const glint = sparks(ctx, 60, { size: 0.011, life: 1.0, fall: 1.0, tint: [1, 0.66, 0.24] });
  const beam = day ? shaft(ctx, { corner: [-34.08, 2.74 + G, 70.37], u: [0, 0.68, 0], v: [0, 0, 0.96], way: [0.848, -0.530, 0], long: 4.7, tint: [1.0, 0.93, 0.78], strength: 0.55 })
    : shaft(ctx, { corner: [-27.1, 0.02 + G, 70.12], u: [0, 3.1, 0], v: [0, 0, 3.0], way: [-0.62, -0.64, 0.45], long: 4, tint: [0.42, 0.40, 0.95], strength: 0.05 });
  const pour = new THREE.Mesh(new THREE.CylinderGeometry(0.0085, 0.0032, 1, 9, 6, true).translate(0, 0.5, 0), new THREE.MeshBasicMaterial({ color: ctx.rig.color('#ffb04a', 1.5) }));
  pour.visible = false;
  pour.renderOrder = -10.8;
  const flames = Array.from({ length: TEN }, (_, k) => parts['flame' + k]);
  const round = halos(ctx, flames.map((m) => m.position.clone().add(new THREE.Vector3(0, 0.02, -0.045))), { size: 0.23, strength: day ? 1.7 : 2.0 });
  // What a museum's label says, cut into the pillar and painted, and written on the wall under the painting.
  const some = (i) => Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1;
  const label = (where, w, h, ink, lines, worn = 0) => group.add(paper(ctx, up3(where).toArray(), [-1, 0, 0], [0, 1, 0], w, h, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = ink; lines.forEach(([text, px, y, o]) => { g.font = ctx.rig.font('serif', H * px, o); g.fillText(text, W / 2, H * y); }); g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < worn; i += 1) { g.globalAlpha = 0.25 + 0.6 * some(i + 0.3); g.beginPath(); g.ellipse(W * some(i), H * some(i + 0.5), H * (0.01 + 0.07 * some(i + 0.7) ** 3), H * (0.01 + 0.04 * some(i + 0.9) ** 3), 3 * some(i), 0, 7); g.fill(); } }, 1800));
  label(spots.name, 0.27, 0.15, day ? '#5a1a14' : '#4a1420', [['MARCUS', 0.26, 0.30, { weight: 600 }], ['AURELIUS', 0.26, 0.60, { weight: 600 }], ['emperor AD 161–180', 0.165, 0.88, { italic: true }]]);
  label(spots.forge, 0.46, 0.092, day ? '#c79f58' : '#b88a4c', [['THETIS AT THE FORGE', 0.38, 0.38, { weight: 600 }], ['of Hephaestus, from Pompeii', 0.36, 0.86, { italic: true }]], 70);
  const air = [smoke, glint, beam, round];
  group.add(...air.map((a) => a.mesh), pour);

  const { wheel, crucible, poured, blind, page, hatch } = parts;
  const homeHatch = hatch.position.clone();
  const done = (state.done ??= {});
  state.runs ??= 0;                                                    // how often the wheel has been turned
  state.furnace ??= false;
  state.shown ??= false;
  const [at, mouth, heat] = [up3(spots.wheel), up3(spots.mouth), up3(spots.heat)];
  const before = heat.clone().add(new THREE.Vector3(0, 0.30, 0.55));      // its light stands off from the mouth, or the stone at it burns out
  const [foot, rim] = spots.fill;
  const over = new THREE.Vector3(...spots.hinge);                       // what the page turns about
  const tipAxis = new THREE.Vector3(-1, 0, 0);
  const lip = new THREE.Vector3();
  const to = new THREE.Vector3();
  const now = { wheel: -99, cup: -99, page: -99, hatch: -99, lit: state.runs > 0 && state.runs % 2 === 0 ? TEN : 0, spin: 0, last: '', open: state.furnace ? 1 : 0 };
  let clock = 0;

  function turn(t, dt) {
    const live = now.wheel > 0;
    const fails = state.runs % 2 === 1;
    const n = live ? Math.floor(t / EACH) : -1;
    let lit = state.runs === 0 || (fails && (!live || n >= FAILS)) ? 0 : live ? Math.min(TEN, n) : TEN;
    if (live && fails && n === FAILS - 1) lit = FAILS - 1 + (Math.sin(t * 40) > 0 ? 1 : 0);      // it gutters
    if (live && fails && n >= FAILS && !now.out) { now.out = true; smoke.burst([at.x, at.y + 0.2, at.z - 0.2], [0, 0.35, 0.1], 0.5); }
    if (live && !fails && n >= TEN && !now.all) { now.all = true; glint.burst([at.x, at.y, at.z - 0.1], [0, 0.4, 0.5], 1.5); }
    now.spin += ((live && t < EACH * (fails ? FAILS : TEN) ? 1 : 0) - now.spin) * Math.min(1, dt * 2.4);
    wheel.rotation.z -= now.spin * dt * 1.9;
    now.lit = lit;
    round.uniforms.uLit.value = lit;
    flames.forEach((m, k) => {
      m.visible = k < lit;
      m.scale.set(1, 1 + 0.12 * Math.sin(clock * 9 + k * 2.1), 1);
    });
  }
  function again(t) {
    const live = now.cup > 0 && t < 7;
    const filled = state.shown ? (live ? span(t, 0.9, 2.9) : 1) : 0;
    poured.visible = filled > 0.01 && (!parts.mould || !live || t > 3.4);
    if (parts.mould) parts.mould.visible = !poured.visible;
    if (parts.mould && live && t > 3.4 && !now.set) { now.set = true; smoke.burst([mouth.x, mouth.y - 0.15, mouth.z], [0, 0.3, 0], 0.7); }
    uniforms.uCards.value.y = filled < 1 ? foot + (rim - foot) * filled : 0;
    const tip = live ? span(t, 0.1, 0.9) - span(t, 3.0, 3.8) : 0;
    crucible.quaternion.setFromAxisAngle(tipAxis, 1.12 * tip);
    pour.visible = live && t > 0.85 && t < 3.0;
    if (pour.visible) {
      lip.set(0, 0.038, -0.100).applyQuaternion(crucible.quaternion).add(crucible.position);
      to.copy(lip).sub(mouth);
      pour.position.copy(mouth);
      pour.scale.set(1 + 0.2 * Math.sin(t * 31), to.length(), 1);
      pour.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), to.normalize());
      if (t - (now.drop ?? -9) > 0.6 || t < (now.drop ?? -9)) { now.drop = t; glint.burst([mouth.x, mouth.y, mouth.z], [0, 0.8, 0], 0.5); }
    }
    const up = state.shown ? (live ? span(t, 3.9, 5.4) : 1) : live ? 1 - span(t, 0, 1.2) : 0;
    blind.scale.y = 1 - 0.955 * up;
    return live ? span(t, 0.9, 1.4) * (1 - span(t, 2.8, 5.5)) : 0;
  }
  function leaf(t) {
    const live = now.page > 0 && t < 3.0;
    const many = 3;
    const s = live ? Math.min(many - 1e-6, (t / 2.8) * many) : 0;
    const k = done['assay-ledger'] ? (live ? ease(s - Math.floor(s)) : 1) : 0;
    page.quaternion.setFromAxisAngle(over, Math.PI * 0.985 * k);
  }
  function door(dt) {
    now.open += ((state.furnace ? 1 : 0) - now.open) * Math.min(1, dt * 3.4);
    hatch.position.copy(homeHatch);
    hatch.position.y += 0.30 * now.open;
    return now.open;
  }

  const it = (id) => plan.things.find((q) => q.id === id);
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      if (id === 'assay-wheel' && now.wheel > 0 && clock - now.wheel < EACH * (state.runs % 2 ? FAILS : TEN)) return 'It turns: ten lamps, all or none';
      if (id === 'assay-wheel' && state.runs) return state.runs % 2 ? 'The seventh did not hold, so all are out: turn it again' : 'All ten at once: it may go to a reviewer';
      if (id === 'assay-cup' && now.cup > 0 && clock - now.cup < 5.4) return 'It is poured by one who has not seen the first: the blind goes up after';
      if (id === 'assay-cup' && state.shown) return 'The blind is up, compare the two: or pour once more';
      if (id === 'assay-furnace' && state.furnace) return 'Shut the furnace';
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      if (id === 'assay-wheel' && (now.wheel < 0 || t - now.wheel > EACH * TEN + 0.6)) { state.runs += 1; Object.assign(now, { wheel: t, out: false, all: false }); }
      if (id === 'assay-cup' && (now.cup < 0 || t - now.cup > 5.6)) { state.shown = true; now.cup = t; now.set = false; }
      if (id === 'assay-ledger') now.page = t;
      if (id === 'assay-furnace') { state.furnace = !state.furnace; if (state.furnace) glint.burst([heat.x, heat.y, heat.z], [0, 0.7, 0.9], 0.8); }
      now.last = id;
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      glow.x = day ? 1 + 0.02 * Math.sin(time * 0.4) : 1 + 0.035 * Math.sin(time * 8.3) * Math.sin(time * 3.1 + 1) + 0.02 * Math.sin(time * 15.7);
      turn(t - now.wheel, dt);
      const hot = again(t - now.cup);
      leaf(t - now.page);
      const open = door(dt);
      glow.y = 1 + 0.06 * Math.sin(time * 6.7 + 2) * Math.sin(time * 2.3) + 0.25 * open;
      // One light goes to whichever of them wants it most.
      const flick = 1 + 0.08 * Math.sin(time * 13) * Math.sin(time * 5.1);
      const wants = [[at, (now.lit / TEN) * 0.95], [mouth, hot * 0.30], [before, open * 0.42]].sort((p, q) => q[1] - p[1])[0];
      uniforms.uExtra.value.set(wants[0].x, wants[0].y, wants[0].z, wants[1] * flick);
      uniforms.uHot.value = 0.38 + 0.24 * open;
    },
  };
}
