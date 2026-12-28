// The tavern: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/tavern.py what they look like).
//
//   hand      the next card of the near hand is lifted, and those that may be played with it come up a little and shine; from the far seat only their
//             backs are to be seen
//   cabinet   the crank turns the eight posts one after another, and every card, till then with its back to the room, shows its face and is lit.
//             From then on it opens the post
//   deck      a card goes from the heap to the next of the fifty places; the lamp over the board lights at fifty, and is out again at fifty-one
//   jar       the ladle goes down into the hot wine, over to the cup, and back
import { shaft, sparks, steam } from './air.js';
import { paper } from './many.js';
import { KIND } from './paints.js';
import { pictures } from './pictures.js';
import { photographed } from './sets.js';

const MID = 46.95;
const TABLE = [-31.05, MID];
const medal = TABLE;
// On the back wall, either side of the cabinet: a museum's scan of the god of wine on a bracket (tavern.py portrait(), scan.py SCANS), his surface laid out
// round his axis as the domus's portrait has hers; and a real tavern's painting of a game, let into the plaster over the bench (world-models/town/SOURCES.md).
const BUST = { high: 0.66, gaze: (118 * Math.PI) / 180, bow: (35 * Math.PI) / 180, down: 0.0131, ahead: -0.2386, z: 49.484, foot: 1.46 };
const DICE = { z: 44.06, y: 1.285, w: 1.46, h: 1.1535 };              // its middle, its foot, its size on the wall
const LAMP_Z = 45.06;                                                 // the lamp beside it
const H = BUST.high.toFixed(4);
const OLD = {
  laid: `  if (uPhotos > 0.5 && kind == ${KIND.fresco} && p.x < LO.x + 0.05 && an.x > 0.6 && p.y > 0.98 && p.y < 2.86) {
    float hand_ = 0.0035 * (noise(s * 11.0) - 0.5); float worn_ = smoothstep(0.50, 0.85, fbm(s * 5.0 + 3.0) + 0.5 * (ga.r + gb.g)); float w3 = 0.0035 + px * 0.6;
    if (p.z < 45.00) {                                                  // one wide panel from the stem to the corner, and the old wall let into the middle of it; the plaster has come off where it had, up to the old piece
      vec3 was_ = col; float bare_ = 1.0 - clamp(coat / 0.18, 0.0, 1.0); float in_ = smoothstep(44.965 + px, 44.965 - px, p.z); float hw_ = h;
      vec2 big = vec2(${DICE.w.toFixed(4)}, ${DICE.h.toFixed(4)}); vec2 w = vec2(${(DICE.z + DICE.w / 2).toFixed(4)} - p.z, p.y - ${DICE.y.toFixed(4)}); vec2 in2 = min(w, big - w); float out_ = min(in2.x, in2.y);
      float e = out_ + 0.010 * (fbm(s * 7.0) - 0.45) + 0.004 * (noise(s * 53.0) - 0.5); float jw = 0.001 + 0.013 * smoothstep(0.35, 0.85, noise(s * 9.0 + 2.0));
      vec3 t = FRESCO0 * (0.80 + 0.38 * grime) * (1.0 + 0.50 * ga.g + 0.30 * gb.b); float pale_ = min(p.y > 1.045 && p.y < 2.795 ? min(abs(p.z - 44.905), abs(p.z - 43.205)) : 1.0, p.z > 43.20 && p.z < 44.91 ? min(abs(p.y - 1.05), abs(p.y - 2.79)) : 1.0);
      t = mix(t, vPaint.rgb, 0.80 * smoothstep(w3 + px, w3, pale_ + hand_ * 0.5));
      t = mix(t, FRESCO2 * (0.8 + 0.4 * grime), smoothstep(px, -px, abs(out_ + 0.030 + hand_) - 0.034)); t = mix(t, FRESCO3, 0.85 * (1.0 - 0.7 * worn_) * smoothstep(0.0040 + px, 0.0026, abs(out_ + 0.068 + hand_)));
      t = mix(t, vPaint.rgb * 0.75, 0.34 * worn_); t *= 1.0 - 0.30 * smoothstep(0.45, 0.75, fbm(vec2(s.x * 6.0, s.y * 0.55) + 21.0));
      float stays_ = max(1.0 - in_, bare_ * smoothstep(-0.006, -0.012, e)); t = mix(t, was_, stays_);
      t = mix(t, vec3(0.42, 0.34, 0.25) * (0.42 + 0.40 * noise(s * 90.0)), smoothstep(-jw - px, -jw + 0.001, e) * in_);
      vec3 old_ = texture2D(uPainting, w / big).rgb; float kept_ = smoothstep(-0.001 - px * 0.5, 0.001 + px * 0.5, e); float lamp_ = length(vec2(p.z - ${LAMP_Z.toFixed(2)}, p.y - 2.02));
      if (NIGHTLY) old_ *= vec3(0.88, 0.98, 1.16); L3.y *= mix(1.0, mix(NIGHTLY ? 0.42 : 0.62, 1.0, smoothstep(0.25, 1.05, lamp_)), kept_);      // the lamp beside it does not bleach it
      col = mix(t, old_, kept_); col *= 1.0 - 0.42 * smoothstep(0.010, 0.0, min(w.x, big.y - w.y) + e - out_) * kept_;      // it lies a little deeper than the wall: the lip's shade, on the lamp's side and under the top
      h = mix(0.0030 * ga.g + 0.0040 * smoothstep(-0.010, -0.002, e) * noise(s * 60.0), 0.0012 * dot(old_, vec3(0.33)) - 0.004, kept_); h = mix(h, hw_, stays_); rough = mix(0.70, 0.94, max(kept_, bare_ * stays_)); coat = 0.18 * (1.0 - max(kept_, bare_ * stays_)); give = vec3(0.0);
    } else {                                                            // behind him a dark ground, arched, on a painted sill, for the marble to stand out from
      vec2 c = vec2(p.z - ${BUST.z.toFixed(4)}, p.y - 2.09); float d = (c.y < 0.0 ? abs(c.x) : length(c)) - 0.335 + hand_ * 0.6; float on_ = step(${(BUST.foot - 0.02).toFixed(4)}, p.y) * step(abs(c.x), 0.45);
      vec3 t = mix(col, FRESCO2 * (0.74 + 0.50 * fbm(s * 4.0 + 9.0)), smoothstep(px, -px, d)); t = mix(t, FRESCO3, 0.85 * smoothstep(0.0042 + px, 0.0028, abs(d + 0.022))); t = mix(t, FRESCO3 * 0.8, smoothstep(0.008 + px, 0.006, abs(d))); col = mix(col, t, on_); rough = mix(rough, 0.72, on_ * step(d, 0.0));
      vec2 sill_ = vec2(abs(c.x) - 0.375, abs(p.y - ${(BUST.foot - 0.018).toFixed(4)}) - 0.020); float sl_ = max(sill_.x, sill_.y) + hand_; col = mix(col, FRESCO3 * (0.72 + 0.35 * grime) * (1.0 - 0.4 * worn_), smoothstep(px, -px, sl_)); col = mix(col, FRESCO2, 0.8 * smoothstep(0.003 + px, 0.0015, abs(sl_ + 0.006)));
    }
  }
  if (kind == ${KIND.fresco} && an.z > 0.6 && p.x < LO.x + 0.03 && abs(p.y - 1.95) < 0.32 && coat > 0.09) col = FRESCO1 * (0.80 + 0.38 * grime);      // a hair of the medallion that would be round the corner
  // Fine marble for him and for what he stands on.
  bool bust_ = kind == ${KIND.carved} && vPaint.a > 0.45; vec3 cast_ = n0; float true_ = 0.0;
  if (kind == ${KIND.stone} && p.x < LO.x + 0.45 && abs(p.z - ${BUST.z.toFixed(4)}) < 0.22 && p.y > 0.95 && p.y < ${(BUST.foot + 0.01).toFixed(4)}) {
    vec3 q = vP * 9.0; float vein_ = smoothstep(0.055, 0.0, abs(fbm(q.zy * 0.45 + q.x * 0.4 + 3.0) - 0.47)); float fine_ = fbm(q.zy * 3.1 + q.xz * 1.7);
    vec3 own_ = vPaint.rgb * (0.80 + 0.26 * fine_) * mix(vec3(1.0), vec3(0.72, 0.70, 0.72), 0.55 * vein_); own_ = mix(own_, own_ * 1.2, edge * 0.7); col = mix(col, own_, uPhotos); h *= 1.0 - 0.92 * uPhotos; rough = mix(rough, 0.42, uPhotos);
  }
  if (bust_) {
    // His head is bowed, and its picture was taken with it held upright (scan.py lifted()): a spot goes that way before it is looked up, and the way found there comes back bowed.
    vec2 g_ = vec2(${Math.sin(BUST.gaze).toFixed(6)}, ${Math.cos(BUST.gaze).toFixed(6)}); vec2 b_ = vec2(${Math.sin(BUST.bow).toFixed(6)}, ${Math.cos(BUST.bow).toFixed(6)}); vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); float up_ = vO.y / ${H};
    vec3 o3 = vec3(vO.x * g_.y - vO.z * g_.x, vO.y, vO.x * g_.x + vO.z * g_.y); o3 = vec3(o3.x, o3.y * b_.y + o3.z * b_.x - ${BUST.down.toFixed(4)}, o3.z * b_.y - o3.y * b_.x - (${BUST.ahead.toFixed(4)}));
    ox = vec3(ox.x * g_.y - ox.z * g_.x, ox.y, ox.x * g_.x + ox.z * g_.y); ox = vec3(ox.x, ox.y * b_.y + ox.z * b_.x, ox.z * b_.y - ox.y * b_.x); oy = vec3(oy.x * g_.y - oy.z * g_.x, oy.y, oy.x * g_.x + oy.z * g_.y); oy = vec3(oy.x, oy.y * b_.y + oy.z * b_.x, oy.z * b_.y - oy.y * b_.x);
    float r2_ = max(dot(o3.xz, o3.xz), 1e-5); float turn_ = atan(o3.x, o3.z); vec2 at_ = vec2(fract(0.5 + turn_ / 6.2831853), o3.y / ${H});
    vec2 gx = vec2((o3.z * ox.x - o3.x * ox.z) / r2_ / 6.2831853, ox.y / ${H}); vec2 gy = vec2((o3.z * oy.x - o3.x * oy.z) / r2_ / 6.2831853, oy.y / ${H});
    vec3 m_ = textureGrad(uBust, at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));
    vec3 k_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); k_ = vec3(k_.x, k_.y * b_.y - k_.z * b_.x, k_.y * b_.x + k_.z * b_.y); cast_ = vec3(k_.x * g_.y + k_.z * g_.x, k_.y, k_.z * g_.y - k_.x * g_.x);
    float loose_ = smoothstep(0.650, 0.710, up_); float near_ = abs(m_.z * 0.16 - min(sqrt(r2_), 0.16));      // near_: what stands behind a leaf does not wear the leaf
    float bare_ = smoothstep(0.445, 0.475, up_);                          // under the neck the corners' own way holds: chest and shoulders are smooth, and the picture sees them aslant
    true_ = smoothstep(0.10, 0.50, dot(cast_, n0)) * (1.0 - smoothstep(0.0040 + 0.0040 * loose_, 0.0090 + 0.0080 * loose_, near_)) * bare_ * uPhotos;      // in the wreath the few triangles are farther from the scan than on his face
    vec3 fine_ = normalize(mix(n0, cast_, true_)); vec2 form_ = smoothstep(vec2(0.24), vec2(0.88), 0.5 + 0.5 * vec2(dot(vec3(abs(n0.x), n0.y, abs(n0.z)), vec3(0.355, 0.865, 0.355)), dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)))); col *= mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.y) / mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.x);      // as sets.js has it
    // Hollow or ridge, from how the way it leans changes: what the chisel left between leaves, grapes and locks, finer than the triangles are.
    vec2 st_ = vec2(0.0030, 0.0030); float bend_ = textureGrad(uBust, at_ + vec2(st_.x, 0.0), gx, gy).r - textureGrad(uBust, at_ - vec2(st_.x, 0.0), gx, gy).r + textureGrad(uBust, at_ + vec2(0.0, st_.y), gx, gy).g - textureGrad(uBust, at_ - vec2(0.0, st_.y), gx, gy).g;
    float cut_ = clamp(bend_ * 1.5, -0.62, 0.30) * bare_ * (1.0 - smoothstep(0.010, 0.022, near_)) * mix(0.45, 1.0, loose_); vec3 q = vO * 9.0; float vein_ = smoothstep(0.050, 0.0, abs(fbm(q.xy * 0.55 + q.z * 0.5 + 11.0) - 0.47));
    vec3 own_ = mix(vec3(0.40, 0.35, 0.31), vec3(1.02), smoothstep(0.10, 0.62, mix(0.60, tone_, (0.45 + 0.55 * loose_) * smoothstep(0.437, 0.500, up_)))) * (1.0 + cut_) * (0.80 + 0.26 * fbm(q.xy * 3.1 + q.zx * 1.7)) * mix(vec3(1.0), vec3(0.78, 0.76, 0.77), 0.40 * vein_);
    col *= mix(vec3(1.0), own_, 0.95 * uPhotos); rough = mix(rough, NIGHTLY ? 0.56 : 0.42, 0.9 * uPhotos); if (NIGHTLY) { col *= mix(vec3(1.0), vec3(1.42, 1.48, 1.02), uPhotos); coat = mix(coat, 0.08, uPhotos); L3.y *= 1.35; L3.z *= 0.50; }
  }
`,
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
};
const photos = photographed({ lay: [], pictures: { uPainting: { file: 'dice-players/color.webp', srgb: true }, uBust: { file: 'antinous-dionysus/relief.webp', round: true } }, ...OLD });
const painted = (day, o) => { const own = pictures(day, o); return { ...own, words: { ...own.words, NIGHTLY: String(!day) } }; };
// As smithy.js has them. The three: the lamp over the table, the lamps on the walls, and what comes in by the door.
export const LOOK = {
  day: {
    tint: [['#ffc27a', 1], ['#ffb060', 1], ['#d3e2f8', 1]], gain: [3.4, 2.4, 2.0], leaf: 0.34, deeper: 0.55, pictures: painted(true, { medal }), photos,
    sources: [{ at: [-31.05, 1.98, MID], size: 0.3, tint: ['#ffc27a', 1] }, { at: [-34.45, 2.02, 45.06], size: 0.06, tint: ['#ffb060', 1] }, { at: [-27.2, 2.0, MID], size: 1.5, tint: ['#d3e2f8', 1] }, { at: [-34.45, 2.02, 48.84], size: 0.06, tint: ['#ffb060', 1], strength: 0.10 }, { at: [-29.55, 1.90, 50.6], size: 0.06, tint: ['#ffb060', 1], strength: 0.10 }],
    ambient: ['#a89a86', 0.12], fire: [-31.05, 1.95, MID, 0], outside: ['#e6ebf0', 1.4], louvre: [-34.45, 2.02, 45.06, 3], lid: 3.7, trodden: TABLE, dado: ['#7c2f20', 1], band: ['#3a1d18', 1], tub: [-99, -99], extra: ['#ffc070'], shown: 1,
  },
  night: {
    tint: [['#ffc070', 1], ['#ff9a4a', 1], ['#8a86e8', 1]], gain: [2.3, 2.8, 1.7], leaf: 0.26, pictures: painted(false, { medal, shelves: [-33.5, -30.1, 1.46, 1.86] }), photos,
    sources: [{ at: [-31.05, 1.88, MID], size: 0.16, tint: ['#ffc070', 1] }, { at: [-34.45, 2.02, 45.06], size: 0.06, tint: ['#ff9a4a', 1] }, { at: [-27.2, 2.0, MID], size: 1.5, tint: ['#8a86e8', 1] }, { at: [-34.45, 2.02, 48.84], size: 0.06, tint: ['#ff9a4a', 1], strength: 0.14 }, { at: [-29.55, 1.90, 50.6], size: 0.06, tint: ['#ff9a4a', 1], strength: 0.14 }],
    ambient: ['#6a5a90', 0.085], fire: [-31.05, 1.9, MID, 0], outside: ['#5a56a8', 0.9], louvre: [-34.45, 2.02, 45.06, 3], lid: 3.7, trodden: TABLE, dado: ['#3c2440', 1], band: ['#c08a3e', 1], tub: [-99, -99], extra: ['#ffb860'], shown: 1,
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b
const WITH = [[2], [3, 4], [0, 4], [1], [1, 2]];                      // of the five in the hand, which may be played after each
const [HELD, WANTED] = [47, 50];                                       // what the deck has to begin with, and what it needs: neither fewer nor more
const POST = 0.30;                                                    // seconds between one post of the cabinet and the next

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const cards = uniforms.uCards.value;
  cards.set(0, 0, ...TABLE);
  const up3 = ([x, y, z]) => new THREE.Vector3(x, y + G, z);
  const vapour = steam(ctx, 22, { size: 0.20, life: 3.0, tint: day ? [0.86, 0.84, 0.80] : [0.74, 0.62, 0.86], strength: 0.05 });
  const glint = sparks(ctx, 46, { size: 0.012, life: 1.1, fall: 1.2, tint: [1, 0.74, 0.30] });
  const beam = day ? shaft(ctx, { corner: [-27.1, 0.4 + G, 45.55], u: [0, 2.7, 0], v: [0, 0, 2.8], way: [-0.80, -0.58, 0.12], long: 3.6, tint: [0.92, 0.95, 1.0], strength: 0.05 })
    : shaft(ctx, { corner: [-27.1, 0.02 + G, 45.45], u: [0, 3.1, 0], v: [0, 0, 3.0], way: [-0.62, -0.64, 0.45], long: 4, tint: [0.42, 0.40, 0.95], strength: 0.05 });
  // What a museum's label says, cut into the bracket and written on the wall under the painting.
  const some = (i) => Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1;
  const label = (at, w, h, ink, lines, worn = 0) => group.add(paper(ctx, up3(at).toArray(), [0, 0, -1], [0, 1, 0], w, h, (g, W, H2) => { g.textAlign = 'center'; g.fillStyle = ink; lines.forEach(([text, px, y, o]) => { g.font = ctx.rig.font('serif', H2 * px, o); g.fillText(text, W / 2, H2 * y); }); g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < worn; i += 1) { g.globalAlpha = 0.25 + 0.6 * some(i + 0.3); g.beginPath(); g.ellipse(W * some(i), H2 * some(i + 0.5), H2 * (0.01 + 0.07 * some(i + 0.7) ** 3), H2 * (0.01 + 0.04 * some(i + 0.9) ** 3), 3 * some(i), 0, 7); g.fill(); } }, 1800));
  label(spots.name, 0.29, 0.115, day ? '#7a2418' : '#7c3022', [['ANTINOUS', 0.40, 0.46, { weight: 600 }], ['as Dionysus', 0.30, 0.84, { italic: true }]]);
  label(spots.dice, 1.24, 0.075, day ? '#b08a4c' : '#8a6636', [['DICE PLAYERS, FROM A TAVERN IN POMPEII', 0.66, 0.74, { weight: 600 }]], 900);
  const air = [vapour, glint, beam];
  group.add(...air.map((a) => a.mesh));

  const hand = [0, 1, 2, 3, 4].map((k) => parts['hand' + k]);
  const posts = [0, 1, 2, 3, 4, 5, 6, 7].map((k) => parts['post' + k]);
  const added = [parts.add0, parts.add1, parts.add2, parts.over];
  const { crank, ladle, wick } = parts;
  const home = new Map(Object.values(parts).map((m) => [m, m.position.clone()]));
  const done = (state.done ??= {});
  state.deck ??= 0;                                                   // how many have been added
  state.card ??= -1;                                                   // which of the hand is up
  const lift = hand.map((_, k) => (k === state.card ? 1 : state.card >= 0 && WITH[state.card].includes(k) ? 0.4 : 0));
  const now = { turn: -99, add: -99, dip: -99, puff: -99, back: false, lamp: state.deck === 3 ? 1 : 0, shine: 0 };
  const pile = up3(spots.pile);
  const front = up3([spots.cabinet[0] + 0.42, 1.75, spots.cabinet[2]]);
  const [jar, cup, fifty] = [up3(spots.jar), up3(spots.cup), up3(spots.fifty)];
  const flat = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -Math.PI / 2);
  const upright = new THREE.Quaternion();
  let clock = 0;

  function play(dt) {
    let most = 0;
    hand.forEach((m, k) => {
      const want = k === state.card ? 1 : state.card >= 0 && WITH[state.card].includes(k) ? 0.4 : 0;
      lift[k] += (want - lift[k]) * Math.min(1, dt * 5.5);
      const s = lift[k];
      m.position.copy(home.get(m));
      m.position.y += 0.25 * s + (s > 0.02 ? 0.004 * Math.sin(clock * 1.7 + k) * s : 0);
      m.position.z += 0.02 * s;
      m.scale.setScalar(1 + 0.22 * Math.max(0, s - 0.4));
      most = Math.max(most, s);
    });
    cards.y = most * (day ? 0.22 : 0.75);
  }
  function turn(t) {
    const live = now.turn > 0 && t < 9;
    const all = done['tavern-cabinet'];
    posts.forEach((m, k) => {
      const s = all ? (live ? (t - 0.25 - k * POST) / 1.0 : 9) : 0;
      const past = Math.max(0, s - 0.8);                               // it goes a little too far, and swings back
      m.rotation.y = Math.PI * (1 - ease(s)) - (past < 2.2 ? 0.16 * Math.sin(past * 9) * Math.exp(-past * 3.2) : 0);
    });
    crank.rotation.z = live ? Math.PI * 4 * span(t, 0, 2.8) : 0;
    cards.x = all ? (live ? 0.4 + 3.0 * span(t, 1.6, 4.6) : 3.4) : 0;
    return all ? (live ? span(t, 1.6, 4.6) : 1) : 0;
  }
  function deck(t, dt) {
    const last = state.deck - (now.back ? 0 : 1);                      // the one that is on its way, or being taken off
    added.forEach((m, k) => {
      let at = k < state.deck ? 1 : 0;
      if (k === last && now.add > 0) at = now.back ? 1 - span(t, 0, 1.0) : span(t, 0, 1.0);
      m.visible = at > 0.001;
      m.position.lerpVectors(pile, home.get(m), at);
      m.position.y += 0.34 * Math.sin(Math.PI * at);
      m.position.z += 0.16 * Math.sin(Math.PI * at);
      m.quaternion.copy(flat).slerp(upright, ease(at * 1.25));
    });
    const lit = state.deck === WANTED - HELD && (now.add < 0 || t > 1.05) ? 1 : 0;
    if (lit && now.lamp < 0.02 && now.add > 0) glint.burst([fifty.x, fifty.y, fifty.z], [0, 0.35, 0.25], 0.8);
    now.lamp += (lit - now.lamp) * Math.min(1, dt * (lit ? 9 : 5));
    const flick = 1 + 0.10 * Math.sin(clock * 11) * Math.sin(clock * 4.3);
    wick.visible = now.lamp > 0.03;
    wick.scale.setScalar(Math.max(0.01, now.lamp * flick));
    // One light goes to whichever wants it more: the lantern at fifty, or the cards of the cabinet once they shine.
    const [lantern, shining] = [now.lamp * flick * (day ? 0.55 : 0.75), now.shine * (day ? 0.45 : 0.85)];
    if (lantern >= shining || clock - now.add < 6) uniforms.uExtra.value.set(fifty.x, fifty.y, fifty.z, lantern);
    else uniforms.uExtra.value.set(front.x, front.y, front.z, shining);
  }
  const over = new THREE.Vector3();
  function dip(t) {
    const live = now.dip > 0 && t < 4.4;
    const from = home.get(ladle);
    ladle.position.copy(from);
    ladle.rotation.set(0, 0, 0);
    if (live) {
      const down = span(t, 0, 0.5) - span(t, 0.6, 1.1);
      const up = span(t, 0.6, 1.3) - span(t, 3.2, 4.2);
      const go = span(t, 1.2, 2.0) - span(t, 2.8, 3.7);
      over.set(cup.x + 0.03, from.y, cup.z);
      ladle.position.lerp(over, go);
      ladle.position.y += 0.30 * up - 0.05 * down;
      ladle.rotation.z = 0.95 * (span(t, 2.0, 2.4) - span(t, 2.7, 3.0));
      if (t > 2.2 && !now.poured) { now.poured = true; vapour.burst([cup.x, cup.y, cup.z], [0, 0.34, 0], 0.07); now.puff = clock; }
    } else if (clock - now.puff > 3.6 || clock < now.puff) { now.puff = clock; vapour.burst([jar.x, jar.y + 0.02, jar.z], [0, 0.20, 0], 0.06); }
  }

  const it = (id) => plan.things.find((q) => q.id === id);
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      if (id !== 'tavern-deck') return it(id).work[mode];
      const has = HELD + state.deck;
      return has === WANTED ? 'Fifty: the lamp is lit. Add one more?' : has > WANTED ? has + ' is one too many: take it off' : it(id).work[mode] + ': it has ' + has + ' of ' + WANTED;
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      if (id === 'tavern-hand') state.card = (state.card + 1) % hand.length;
      if (id === 'tavern-cabinet') now.turn = t;
      if (id === 'tavern-deck' && t - now.add > 1.0) {
        now.back = state.deck > WANTED - HELD;
        state.deck += now.back ? -1 : 1;
        now.add = t;
      }
      if (id === 'tavern-jar' && t - now.dip > 4.4) Object.assign(now, { dip: t, poured: false });
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      const flick = 1 + 0.035 * Math.sin(time * 8.3) * Math.sin(time * 3.1 + 1) + 0.020 * Math.sin(time * 15.7);
      glow.x = flick;
      play(dt);
      const lit = turn(t - now.turn);
      now.shine = lit;
      glow.y = (1 + 0.05 * Math.sin(time * 6.7 + 2) * Math.sin(time * 2.3)) * (1 + 0.12 * lit);
      deck(t - now.add, dt);
      dip(t - now.dip);
    },
  };
}
