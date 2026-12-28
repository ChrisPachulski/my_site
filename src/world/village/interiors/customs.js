// The customs desk: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/customs.py what they look like). All of it is from the
// post "Half a Rejection Is a Month", and what is written here is that post's words and facts, and Apple's as it quotes them.
//
//   letter    one half of it lies open. The emerald is lifted off the other, the leaf over it turns, and there is what mattered. From then on it opens the post
//   stamp     comes down on the docket: returned, for as long as only one half has been read; then it is through
//   pegs      a ring goes from day to day, thirty-two of them, and the day it stops at is green
//   crates    the next of five things goes out of the store's build into the household's
//   builds    the next of four parcels goes to the hatch and in, and the slate says what came back
//
// In the corner beyond the slit stands a man in a toga, a museum's scan (customs.py magistrate()), and right of the pegs an old painting of a harbour is let into the
// wall; where both are from is in world-models/town/SOURCES.md.
import { shaft, sparks } from './air.js';
import { paper, wicks } from './many.js';
import { KIND } from './paints.js';
import { INTERIORS } from './plan.js';
import { photographed } from './sets.js';
import { ago, ease, even, hand, shell, span } from './towers.js';

const PLAN = INTERIORS.find((r) => r.id === 'customs');
const DAYS = 33;
const KINDS = `
  } else if (kind == ${KIND.customsgem}) {                           // an emerald, and glass that is cut like one with a flame behind it
    float nv_ = max(dot(n0, -way), 0.0); vec3 in_ = refract(way, n0, 0.64); float f_ = 1.0; float g_ = 0.0; for (int k = 0; k < 4; k++) { float a_ = 0.7854 * float(k) + 0.35; float d_ = dot(in_, vec3(cos(a_), 0.55, sin(a_))) * 1.7 + dot(vO, vec3(cos(a_), 0.0, sin(a_))) * 11.0; float w_ = abs(fract(d_) - 0.5) * 2.0; f_ *= 0.45 + 0.75 * step(0.5, fract(d_)) * w_ + 0.25 * w_; g_ = max(g_, w_ * step(0.5, fract(d_ * 0.5))); }
    if (lit > 0.4) { float small = step(tone_, 0.4); float beat = 0.95 + 0.05 * sin(uTime * 6.1 + p.x * 9.0); float core = pow(nv_, 2.4); vec3 hue = mix(EMERALD_, vec3(1.0, 0.16, 0.06), small * clamp(uWet, 0.0, 1.0)); float on_ = mix(uHot, 0.35 + 1.1 * uWet, small); give = (hue * (0.20 + 0.75 * core) + vec3(1.0, 0.72, 0.34) * 0.42 * pow(nv_, 9.0)) * (0.86 + 0.30 * f_) * on_ * beat; col = hue * 0.10; coat = 1.0; rough = 0.07; }
    else { vec3 r_ = reflect(way, n0); float face_ = 0.0; for (int k = 0; k < 3; k++) { float a_ = 2.0944 * float(k) + 0.6; face_ += pow(max(dot(r_, normalize(vec3(cos(a_), 0.9, sin(a_)))), 0.0), 5.0); } give = EMERALD_ * (0.04 + 0.30 * hash(floor(n0.xz * 3.0 + 0.5) + 4.0) + 0.75 * f_ + 0.70 * face_) + vec3(0.62, 1.0, 0.74) * (0.55 * smoothstep(0.75, 1.0, face_) + 0.10 * smoothstep(0.94, 1.0, g_)); give *= GEMLIT_; col = EMERALD_ * 0.16; coat = 1.0; rough = 0.05; }
  } else if (kind == ${KIND.customspeg}) {                           // a day: bare wood until it is counted, then red; the last of them green
    float day_ = floor(tone_ * ${DAYS}.0); float on_ = smoothstep(day_ + 0.2, day_ + 0.8, uCards.x); vec3 hue = day_ > ${DAYS - 1}.0 - 0.5 ? EMERALD_ * 0.75 : COUNTED_; col *= 0.85 + 0.30 * noise(vec2(s.x * 40.0, s.y * 300.0)); col = mix(col, hue * (0.9 + 0.2 * grime), on_); give = hue * 0.9 * exp(-pow((uCards.x - day_ - 0.5) * 0.9, 2.0)) * uCards.y; rough = mix(rough, 0.24, on_); coat = 0.6;
  } else if (kind == ${KIND.customsfur}) {                           // black and white, in hairs
    float hair = noise(vec2(s.x * 210.0 + 8.0 * noise(s * 30.0), s.y * 46.0)); col = mix(vec3(0.022, 0.020, 0.022), col, smoothstep(0.10, 0.90, tone_ + 0.16 * (hair - 0.5))) * (0.72 + 0.50 * hair); h = 0.0012 * hair; rough = 0.9;
`;
// As customs.py has them: how tall he is with his foot, which way he looks, where he stands and how high; the painting's middle, its foot, its size on the wall.
const BUST = { high: 0.76, gaze: (137 * Math.PI) / 180, x: -7.56, foot: 0.98 };
const PORT = { z: 150.22, y: 1.045, w: 1.14, h: 1.061 };
const n4 = (v) => v.toFixed(4);
const OLD = {
  laid: `  if (uPhotos > 0.5 && kind == ${KIND.watchwall} && p.y > 0.70 && p.y < 2.272) {
    vec3 was_ = col; float off_ = smoothstep(0.885, 0.935, rough); float hand_ = 0.0035 * (noise(s * 13.0) - 0.5);      // off_: where the wall has lost its plaster, it has lost what is painted here too
    float flake_ = fbm(s * 3.4 + 77.0) + 0.060 * (noise(s * 17.0) - 0.5) + 0.030 * (noise(s * 47.0) - 0.5); float lost_ = clamp(past(flake_, 0.640) + 0.5, 0.0, 1.0); float thin_ = smoothstep(0.42, 0.80, fbm(s * 6.0 + 3.0) + 0.4 * (ga.r + gb.g));      // paint that has come off in flakes, and paint worn thin
    if (an.x > 0.6 && p.x < LO.x + 0.05 && p.z < 151.02) {              // the harbour: cut from another wall long ago and let into this one, with a painted border round it
      vec2 big = vec2(${n4(PORT.w)}, ${n4(PORT.h)}); vec2 w = vec2(${n4(PORT.z + PORT.w / 2)} - p.z, p.y - ${n4(PORT.y)}); vec2 in2 = min(w, big - w); float out_ = min(in2.x, in2.y);
      float chip_ = 0.030 * smoothstep(0.60, 0.74, fbm(s * 9.0 + 51.0)); float e = out_ + 0.008 * (fbm(s * 7.0) - 0.45) + 0.004 * (noise(s * 53.0) - 0.5) - chip_; float jw = 0.003 + 0.009 * noise(s * 9.0 + 2.0) + 1.5 * chip_;
      if (p.y < ${n4(PORT.y)} && abs(p.z - ${n4(PORT.z)}) + 0.060 * (noise(s * 13.0) - 0.5) + 0.030 * (noise(s * 41.0) - 0.5) < 0.42) lost_ = off_ = 0.0;      // not through what is written there
      vec3 t = FOOT0 * (0.80 + 0.42 * fbm(s * 5.0 + 11.0)); t = mix(t, FOOT2, 0.9 * smoothstep(0.0032 + px, 0.0016, abs(out_ + 0.069 + hand_))); t = mix(t, was_, 0.22 * thin_);
      float on_ = smoothstep(px, -px, abs(out_ + 0.036 + hand_) - 0.044) * (1.0 - max(lost_, off_)); t = mix(was_, t, on_);
      float lime_ = smoothstep(-jw - px, -jw, e); t = mix(t, vPaint.rgb * vec3(0.50, 0.47, 0.43) * (0.70 + 0.60 * noise(s * 70.0)) * (0.8 + 0.4 * grime), lime_);
      vec3 old_ = texture2D(uPainting, w / big).rgb; old_ = OLDTONE_ * (0.86 + 0.28 * grime) * (1.0 + 0.55 * ga.g + 0.38 * gb.b); float kept_ = smoothstep(-px * 0.5, px * 0.5, e);
      col = mix(t, old_, kept_); col *= 1.0 - 0.16 * smoothstep(0.007, 0.0, abs(e));
      h = mix(h, 0.0105 + 0.0022 * noise(s * 60.0), lime_); h = mix(h, 0.0014 * dot(old_, vec3(0.33)) + 0.0022 * ga.g + 0.0016 * gb.b + 0.010, kept_); rough = mix(rough, 0.94, max(lime_, kept_)); deep = mix(deep, 1.0, max(lime_, kept_));
    } else if (an.z > 0.6 && p.z > HI.z - 0.05 && abs(p.x - ${n4(BUST.x)}) < 0.55) {      // behind him a dark ground, arched, for the marble to stand out from; fewer flakes gone toward his head
      vec2 c = vec2(p.x - ${n4(BUST.x)}, p.y - 1.74); float d = max((c.y < 0.0 ? abs(c.x) : length(c)) - 0.410, ${n4(BUST.foot - 0.06)} - p.y) + hand_;
      vec3 t = EMERALD_ * ARCH_ * (0.62 + 0.85 * fbm(s * 4.0 + 9.0)) * (1.0 + 0.5 * ga.g + 0.3 * gb.b); t = mix(t, FOOT2, 0.85 * smoothstep(0.0036 + px, 0.0022, abs(d + 0.026)));
      t = mix(t, FOOT0 * (0.80 + 0.40 * fbm(s * 6.0)), smoothstep(-px, px, d)); t = mix(t, FOOT2, 0.85 * smoothstep(0.0030 + px, 0.0018, abs(d - 0.004))); t = mix(t, was_, 0.09 * thin_);
      float on_ = smoothstep(px, -px, d - 0.036) * (1.0 - max(clamp(past(flake_ - 0.13 * smoothstep(-0.02, -0.11, d), 0.640) + 0.5, 0.0, 1.0), off_)); col = mix(col, t, on_); rough = mix(rough, 0.84, on_);
    }
  }
  // Fine marble for him and for what he stands on.
  bool bust_ = kind == ${KIND.carved}; vec3 cast_ = n0; float true_ = 0.0;
  if (kind == ${KIND.stone} && p.z > 154.16 && abs(p.x - ${n4(BUST.x)}) < 0.22 && p.y < ${n4(BUST.foot + 0.01)}) {
    vec3 q = vP * 9.0; float vein_ = smoothstep(0.055, 0.0, abs(fbm(q.xy * 0.45 + q.z * 0.4 + 3.0) - 0.47)); float fine_ = fbm(q.xy * 3.1 + q.zx * 1.7);
    vec3 own_ = vPaint.rgb * (0.80 + 0.26 * fine_) * mix(vec3(1.0), vec3(0.72, 0.70, 0.72), 0.55 * vein_); own_ = mix(own_, own_ * 1.2, edge * 0.7); col = mix(col, own_, uPhotos); h *= 1.0 - 0.92 * uPhotos; rough = mix(rough, 0.42, uPhotos);
  }
  if (bust_) {                                                        // as sets.js scanned() has it, but that his shoulders are farther from the axis than the picture's blue goes, and wear it all the same
    float up_ = vO.y / ${n4(BUST.high)}; float r_ = sqrt(max(dot(vO.xz, vO.xz), 1e-5)); float turn_ = atan(vO.x, vO.z); vec2 at_ = vec2(fract(0.5 + (turn_ - ${n4(BUST.gaze)}) / 6.2831853), up_);
    vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); vec2 gx = vec2((vO.z * ox.x - vO.x * ox.z) / (r_ * r_) / 6.2831853, ox.y / ${n4(BUST.high)}); vec2 gy = vec2((vO.z * oy.x - vO.x * oy.z) / (r_ * r_) / 6.2831853, oy.y / ${n4(BUST.high)});
    vec3 m_ = textureGrad(uBust, at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));
    cast_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); float near_ = abs(m_.z * 0.16 - min(r_, 0.16)); float cloth_ = smoothstep(0.62, 0.56, up_);
    true_ = smoothstep(0.10, 0.50, dot(cast_, n0)) * (1.0 - smoothstep(0.0045 + 0.0060 * cloth_, 0.0100 + 0.0140 * cloth_, near_)) * smoothstep(0.010, 0.030, r_) * uPhotos;
    vec3 fine_ = normalize(mix(n0, cast_, true_)); vec2 form_ = smoothstep(vec2(0.24), vec2(0.88), 0.5 + 0.5 * vec2(dot(vec3(abs(n0.x), n0.y, abs(n0.z)), vec3(0.355, 0.865, 0.355)), dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)))); col *= mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.y) / mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.x);
    // Hollow or ridge, from how the way it leans changes: folds, lids, and the stubble the chisel pricked.
    float st_ = 0.0026; float bend_ = textureGrad(uBust, at_ + vec2(st_, 0.0), gx, gy).r - textureGrad(uBust, at_ - vec2(st_, 0.0), gx, gy).r + textureGrad(uBust, at_ + vec2(0.0, st_), gx, gy).g - textureGrad(uBust, at_ - vec2(0.0, st_), gx, gy).g;
    float cut_ = clamp(bend_ * 1.4, -0.60, 0.26) * (1.0 - smoothstep(0.010, 0.022, near_)); vec3 q = vO * 9.0; float vein_ = smoothstep(0.050, 0.0, abs(fbm(q.xy * 0.55 + q.z * 0.5 + 11.0) - 0.47));
    vec3 own_ = mix(vec3(0.46, 0.41, 0.36), vec3(1.02), smoothstep(0.05, 0.55, mix(0.62, tone_, 0.25 + 0.75 * smoothstep(0.60, 0.68, up_)))) * (1.0 + cut_) * (0.89 + 0.12 * fbm(q.xy * 3.1 + q.zx * 1.7)) * mix(vec3(1.0), vec3(0.78, 0.76, 0.77), 0.28 * vein_);
    col *= mix(vec3(1.0), own_, 0.95 * uPhotos); rough = mix(rough, NIGHTLY ? 0.56 : 0.42, 0.9 * uPhotos); if (!NIGHTLY) { col *= mix(vec3(1.0), vec3(1.00, 0.98, 0.95), uPhotos); L3.x *= mix(1.0, 0.72, uPhotos); L3.y *= mix(1.0, 0.86, uPhotos); } if (NIGHTLY) { col *= mix(vec3(1.0), vec3(1.36, 1.42, 1.06), uPhotos); coat = mix(coat, 0.08, uPhotos); }
  }
`,
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
};
const photos = photographed({ lay: [], pictures: { uPainting: { file: 'harbour/color.webp', srgb: true }, uBust: { file: 'togate-man/relief.webp', round: true } }, ...OLD });
const STRONG = { weight: 600 };
const SLANT = { italic: true };

const painted = (day) => shell(day, PLAN, {
  inks: { EMERALD_: day ? '#1fae68' : '#22b06c', COUNTED_: day ? '#a02a1c' : '#a03034', FOOT: day ? ['#74302a', '#2a1a16', '#dcc084'] : ['#5a2438', '#1f1422', '#b0905c'], STAR_: day ? '#2c6a4a' : '#1f5a4c', BRICK_: day ? '#a8664a' : '#6c4854' },
  words: {
    PATH_: 'vec4(-4.35, 151.4, 1.2, 0.30)', SMOKE_: '0.55', LOST_: '0.655', GEMLIT_: day ? '0.85' : '0.42', NIGHTLY: String(!day), OLDTONE_: day ? '(old_ * vec3(0.80, 0.84, 0.85) + vec3(0.024, 0.019, 0.016))' : '(old_ * vec3(0.57, 0.59, 0.77) + vec3(0.016, 0.012, 0.014))', ARCH_: day ? 'vec3(0.17, 0.19, 0.24)' : 'vec3(0.10, 0.115, 0.17)',
    // The line a visitor crosses with what they have to declare: dark stone from wall to wall, brass on either side of it.
    FLOORED_: `{ float br_ = abs(s.x + 4.40) + 0.0015 * (noise(s * 9.0) - 0.5); vec3 dk_ = FOOT1 * (0.75 + 0.7 * grime) * (0.85 + 0.3 * hash(vec2(floor(s.y / 0.62), 4.0))); float in_ = smoothstep(px, -px, br_ - 0.060); col = mix(col, dk_, in_); rough = mix(rough, 0.34, in_); float cut_ = min(abs(fract(s.y / 0.62) - 0.5) * 0.62, 1.0); col *= 1.0 - 0.6 * in_ * smoothstep(0.003 + px, 0.001, cut_); float on_ = smoothstep(px, -px, abs(br_ - 0.066) - 0.006); col = mix(col, vec3(0.55, 0.35, 0.12) * (0.8 + 0.4 * grime), on_); metal = 0.9 * on_; rough = mix(rough, 0.28, on_); }`,
    // Under the cornice not the watch's wave but a chain of cut stones, set in gold.
    BANDED_: `{ vec2 c_ = vec2(abs(fract(u / 0.30) - 0.5) * 0.30, abs(y - 2.410 + hand_)); float z_ = c_.x * 0.80 + c_.y; float side_ = fract(u / 0.30) - 0.5; float set_ = max(smoothstep(px, -px, abs(z_ - 0.080) - 0.0060), smoothstep(px, -px, abs(z_ - 0.104) - 0.0022)); set_ = max(set_, smoothstep(px, -px, length(vec2(0.150 - c_.x, c_.y)) - 0.0145)) * step(c_.y, 0.104); float cut_ = smoothstep(px, -px, z_ - 0.066); vec3 em_ = EMERALD_ * (side_ > 0.0 ? 0.62 : 0.40) * (y > 2.410 ? 1.35 : 0.85); em_ = mix(em_, EMERALD_ * 0.95, smoothstep(px, -px, z_ - 0.034)); bd = FOOT0 * (0.80 + 0.36 * fbm(s * vec2(2.0, 6.0) + 11.0)); bd = mix(bd, em_ * (0.85 + 0.3 * grime), cut_); bd = mix(bd, FOOT2, 0.92 * set_); }`,
  },
  kinds: KINDS,
});
// The three: the lantern over the desk; the sun down the shaft, or after hours the small lamps; the door and the slit.
const LANTERN = [-5.76, 2.31, 152.0];
const look = (day) => ({
  tint: [[day ? '#ffcb90' : '#ffd08c', 1], [day ? '#ffdba6' : '#ffb872', 1], [day ? '#e2e4e4' : '#7f8cf0', 1]], gain: day ? [2.55, 2.10, 1.75] : [2.9, 2.5, 1.8], leaf: day ? 0.32 : 0.30, deeper: day ? 0.42 : 0.45, pictures: painted(day), photos,
  sources: [{ at: LANTERN, size: 0.14, tint: [day ? '#e4f0a8' : '#d8e890', 1] }, { at: day ? [-5.76, 4.9, 152.0] : [-8.2, 1.0, 152.8], size: day ? 0.6 : 0.2, tint: [day ? '#fff1d8' : '#ffb872', 1] }, { at: [-3.2, 1.3, 151.07], size: 0.8, tint: [day ? '#cfdff2' : '#7f8cf0', 1] }],
  ambient: day ? ['#b8a585', 0.13] : ['#5c5a88', 0.10], fire: [...LANTERN, 0], outside: day ? ['#c4d6e4', 0.9] : ['#1d2358', 0.8], louvre: [-5.76, 5.2, 152.0, day ? 2.0 : 0.35], lid: 3.7, trodden: [-4.6, 151.6], dado: ['#74302a', 1], band: ['#2a1a16', 1], tub: [-5.9, 152.0], extra: ['#7dffb4'], shown: 1,
});
export const LOOK = { day: look(true), night: look(false) };

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE } = ctx;
  const day = mode === 'day';
  const h = hand(ctx, { set, group, spots });
  const { V, face, fit, wrapped, slate, on, G } = h;
  const glow = uniforms.uGlow.value;
  const cards = uniforms.uCards.value;
  const extra = uniforms.uExtra.value;
  const GOLD = day ? '#e0ba6e' : '#d8ac60';
  const CHALK = day ? '#e9ebe4' : '#d8dcec';
  const INKED = '#2c1d14';
  const RED = '#94230f';
  const GREEN = '#146a42';

  // ---- what is written ----

  // The letter: its left half, its right one under the leaf, and the leaf.
  const [PW, PD] = [0.36, 0.54];
  let under;                                                          // seen only once the leaf over it has begun to turn
  {
    const [at, u, v] = on('letter');
    const half = (side, draw) => { const m = paper(ctx, V(at).addScaledVector(V(u), (side * PW) / 2).toArray(), u, v, PW - 0.03, PD - 0.03, draw, 2400); group.add(m); return m; };
    const rule = (g, W, H, y, css) => { g.fillStyle = css; g.fillRect(W * 0.07, H * y, W * 0.86, H * 0.0035); };
    half(-1, (g, W, H) => {
      g.textAlign = 'left'; g.fillStyle = RED; fit(g, 'Rejected', H * 0.085, W * 0.86, STRONG); g.fillText('Rejected', W * 0.07, H * 0.110);
      g.fillStyle = INKED; face(g, H * 0.043, SLANT); g.fillText('September 11, 10:06 PM', W * 0.07, H * 0.165); g.fillText('tvOS 1.0, build 80', W * 0.07, H * 0.214); rule(g, W, H, 0.240, RED);
      g.fillStyle = RED; face(g, H * 0.052, STRONG); g.fillText('2.3.6', W * 0.07, H * 0.315); g.fillStyle = INKED; face(g, H * 0.045, SLANT); g.fillText('Accurate Metadata', W * 0.29, H * 0.315);
      face(g, H * 0.052); wrapped(g, '“…we were unable to find either Parental Controls or Age Assurance mechanisms in the app.”', W * 0.07, H * 0.395, W * 0.86, H * 0.068);
      rule(g, W, H, 0.800, INKED); g.fillStyle = '#4a4a78'; face(g, H * 0.044, SLANT); wrapped(g, 'So that’s what got fixed, carefully and well.', W * 0.07, H * 0.862, W * 0.86, H * 0.052);
    });
    under = half(1, (g, W, H) => {
      g.textAlign = 'left'; g.fillStyle = RED; face(g, H * 0.075, STRONG); g.fillText('5.2.3', W * 0.08, H * 0.115); g.fillStyle = INKED; face(g, H * 0.055, SLANT); g.fillText('Legal', W * 0.42, H * 0.115); rule(g, W, H, 0.150, RED);
      g.fillStyle = INKED; face(g, H * 0.052); const y = wrapped(g, '“The app contains content or features that may violate the rights of one or more third parties.”', W * 0.08, H * 0.230, W * 0.84, H * 0.068);
      g.fillStyle = RED; face(g, H * 0.056, STRONG); wrapped(g, 'It was the one that mattered.', W * 0.08, y + H * 0.040, W * 0.84, H * 0.064);
      rule(g, W, H, 0.800, INKED); g.fillStyle = '#4a4a78'; face(g, H * 0.044, SLANT); wrapped(g, 'Unread, the whole time.', W * 0.08, H * 0.862, W * 0.84, H * 0.052);
    });
    const [fa, fu, fv] = on('flap');
    const over = paper(ctx, V(fa).sub(parts.flap.position).toArray(), fu, fv, PW - 0.03, PD - 0.03, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = INKED; face(g, H * 0.058, STRONG); g.fillText('The other half', W / 2, H * 0.26); g.fillStyle = '#6a5438'; face(g, H * 0.044, SLANT); g.fillText('folded over', W / 2, H * 0.335); }, 2000);
    parts.flap.add(over);
  }
  const docket = slate('docket', 0.180, 0.220, 3000);
  const sayDocket = (k) => docket.write((g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = INKED; face(g, H * 0.105, STRONG); g.fillText('Version 1.0', W / 2, H * 0.150); g.fillStyle = '#6a5438'; face(g, H * 0.088, SLANT); g.fillText('for Apple TV', W / 2, H * 0.245);
    if (!k) return;
    const css = k === 1 ? RED : GREEN;
    g.save(); g.translate(W / 2, H * 0.62); g.rotate(k === 1 ? -0.16 : -0.09); g.strokeStyle = css; g.fillStyle = css; g.lineWidth = W * 0.022; g.beginPath(); g.arc(0, 0, W * 0.36, 0, 7); g.stroke(); g.lineWidth = W * 0.008; g.beginPath(); g.arc(0, 0, W * 0.325, 0, 7); g.stroke();
    const [a, b, c] = k === 1 ? ['build 80', 'Returned', 'two guidelines'] : ['live since', 'Approved', 'December 11'];
    fit(g, b, H * 0.140, W * 0.60, STRONG); g.fillText(b, 0, H * 0.045); face(g, H * 0.074, SLANT); g.fillText(a, 0, -H * 0.090); g.fillText(c, 0, H * 0.140); g.restore();
  });
  // The month: its days, and what they were.
  const month = slate('month', 1.68, 1.11, 820);
  const sayMonth = (whole) => month.write((g, W, H) => {
    const X = (x) => W * (0.5 + x / 1.68);
    const Y = (y) => H * (0.5 - (y - 1.555) / 1.11);
    g.textAlign = 'left'; g.fillStyle = '#f0d9a4'; face(g, H * 0.072, STRONG); g.fillText('A month on half the letter', X(-0.76), Y(1.985));
    g.textAlign = 'center'; g.fillStyle = '#d8b884'; face(g, H * 0.036, SLANT); ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].forEach((d, i) => g.fillText(d, X(-0.66 + 0.22 * i), Y(1.917)));
    for (let k = 0; k < DAYS; k += 1) { const n = k + 4; const [x, y] = [-0.66 + 0.22 * (n % 7), 1.835 - 0.150 * Math.floor(n / 7)]; const strong = k === 0 || k === 22 || k === DAYS - 1; g.textAlign = 'left'; g.fillStyle = strong ? '#ffe2a0' : '#cfae7e'; face(g, H * 0.036, strong ? STRONG : {}); g.fillText(String(k < 20 ? 11 + k : k - 19), X(x + 0.050), Y(y + 0.030)); }
    g.textAlign = 'left'; g.fillStyle = '#ffe2a0'; face(g, H * 0.038, SLANT); g.textAlign = 'right'; g.fillText('rejected, September 11:', X(0.165), Y(1.859)); g.textAlign = 'left'; g.fillText('uneasy', X(0.482), Y(1.322));
    g.fillStyle = whole ? '#9ff0bd' : '#d8b884'; const t = whole ? '32 days from rejection to understanding it' : 'October 13: the whole message, read'; fit(g, t, H * 0.050, W * 0.60, STRONG); g.fillText(t, X(-0.28), Y(1.112));
  });
  slate('hatch', 0.44, 0.070, 1500, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = day ? '#3a2a1c' : '#f2dcaa'; fit(g, 'To App Review', H * 0.74, W * 0.92, STRONG); g.fillText('To App Review', W / 2, H * 0.74); });
  const NUMBERS = ['76', '77', '78', '80'];
  NUMBERS.forEach((n, k) => {
    const [at, u, v] = on(spots.parcels.slice(k * 9, k * 9 + 9));
    const m = parts['parcel' + k];
    m.add(paper(ctx, V(at).sub(m.position).toArray(), u, v, 0.092, 0.064, (g, W, H) => { g.fillStyle = '#efe2c2'; g.fillRect(0, 0, W, H); g.strokeStyle = RED; g.lineWidth = H * 0.05; g.strokeRect(H * 0.07, H * 0.07, W - H * 0.14, H * 0.86); g.fillStyle = INKED; g.textAlign = 'center'; face(g, H * 0.66, STRONG); g.fillText(n, W / 2, H * 0.735); }, 2200));
  });
  slate('rights', 0.50, 0.66, 1300, (g, W, H) => {
    g.textAlign = 'center'; g.strokeStyle = GREEN; g.lineWidth = W * 0.006; g.strokeRect(W * 0.03, W * 0.03, W * 0.94, H - W * 0.06); g.fillStyle = GREEN; fit(g, 'Evidence of rights', H * 0.075, W * 0.84, STRONG); g.fillText('Evidence of rights', W / 2, H * 0.135); g.fillRect(W * 0.28, H * 0.165, W * 0.44, H * 0.004);
    g.fillStyle = INKED; face(g, H * 0.054, STRONG); g.fillText('Thirteen films', W / 2, H * 0.255); face(g, H * 0.040, SLANT); g.fillText('Blender’s open movies: CC BY', W / 2, H * 0.315); g.fillText('Prelinger: public domain, CC0', W / 2, H * 0.367);
    face(g, H * 0.054, STRONG); g.fillText('Seven episodes', W / 2, H * 0.470); face(g, H * 0.040, SLANT); g.fillText('a NASA series: public domain', W / 2, H * 0.530); g.fillStyle = RED; g.fillText('Each license is documented.', W / 2, H * 0.625);
  });
  const came = slate('came-back', 1.04, 0.48, 1100);
  const BACK = [['Four builds in sixteen hours', 'All of it before anyone at Apple had looked.'], ['76, on the evening of September 2', 'Sent without a device smoke test first.'], ['77: Sign in with Apple did nothing', 'Not “failed.” Nothing.'], ['78: the library came up empty', 'Cancelled, and sent again.'], ['80: walked through as a reviewer would', 'Ten minutes with a real device would have caught them all.']];
  const sayBack = (k) => came.write((g, W, H) => { const [a, b] = BACK[k]; g.textAlign = 'left'; g.fillStyle = CHALK; fit(g, a, H * 0.200, W * 0.90, STRONG); g.fillText(a, W * 0.05, H * 0.30); g.fillStyle = '#ffc98a'; face(g, H * 0.135, SLANT); wrapped(g, b, W * 0.05, H * 0.55, W * 0.90, H * 0.180); });
  const [store, house] = [slate('store', 0.41, 0.096, 1800), slate('house', 0.41, 0.096, 1800)];
  const onPlate = (p, a, b, css = '#f0dfb4') => p.write((g, W, H) => { g.textAlign = 'center'; g.fillStyle = css; fit(g, a, H * 0.44, W * 0.93, STRONG); g.fillText(a, W / 2, H * 0.45); g.fillStyle = '#c9b98c'; fit(g, b, H * 0.32, W * 0.95, SLANT); g.fillText(b, W / 2, H * 0.83); });
  const WHAT = ['Live TV', 'Recording', 'The downloads queue', 'The YouTube row', 'The library tools'];
  const sayCrates = (n) => { onPlate(store, 'For the App Store', n === 5 ? 'a member’s own library, nothing else' : n ? WHAT[n - 1] + ': off' : 'what 5.2.3 asks about is still in it', n === 5 ? '#a8f0c0' : '#f0dfb4'); onPlate(house, 'For the household', n === 5 ? 'these builds keep everything' : 'a separate product now'); };
  slate('rule', 1.12, 0.39, 1000, (g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = GOLD;
    if (day) { fit(g, 'Read the whole letter.', H * 0.34, W * 0.90, STRONG); g.fillText('Read the whole letter.', W / 2, H * 0.50); face(g, H * 0.135, SLANT); g.fillText('It’s a dumb lesson, and it cost a month.', W / 2, H * 0.78); } else { fit(g, 'Go read what they actually said,', H * 0.24, W * 0.92, STRONG); g.fillText('Go read what they actually said,', W / 2, H * 0.36); g.fillText('all of it,', W / 2, H * 0.62); face(g, H * 0.140, SLANT); g.fillText('before you fix anything.', W / 2, H * 0.85); }
  });

  // What a museum's label says: in gilt on his pillar, and on the wall under the harbour.
  const label = (at, right, w, tall, ink, lines) => group.add(paper(ctx, V(h.up3(at)).toArray(), right, [0, 1, 0], w, tall, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = ink; lines.forEach(([text, px, y, o]) => { fit(g, text, H * px, W * 0.98, o); g.fillText(text, W / 2, H * y); }); }, 1800));
  label(spots.name, [-1, 0, 0], 0.25, 0.115, GOLD, [['A MAN', 0.44, 0.44, STRONG], ['in a toga', 0.36, 0.86, SLANT]]);
  label(spots.harbour, [0, 0, -1], 0.80, 0.034, day ? '#e6cc92' : '#c9a468', [['A HARBOUR, FROM STABIAE', 0.92, 0.80, STRONG]]);

  // ---- what the site draws ----

  const lit = wicks(ctx, spots.flames, G, 0.060);
  const dust = sparks(ctx, 34, { size: 0.010, life: 7.0, drift: true, fall: 0, tint: day ? [0.9, 0.8, 0.6] : [0.55, 0.9, 0.6] });
  dust.uniforms.uAt.value.set(-5.76, G + 2.1, 152.0); dust.uniforms.uWay.value.set(-0.02, -0.05, 0.02); dust.uniforms.uSpread.value = 0.8; dust.uniforms.uUp.value = 0.35;
  const puff = sparks(ctx, 24, { size: 0.020, life: 0.8, fall: 0.6, tint: day ? [0.34, 0.30, 0.24] : [0.30, 0.26, 0.24] });
  const down = shaft(ctx, { corner: [-6.32, 4.4 + G, 151.44], u: [1.12, 0, 0], v: [0, 0, 1.12], way: day ? [0.167, -0.872, -0.46] : [-0.06, -0.99, 0.08], long: day ? 4.6 : 4.0, tint: day ? [1.0, 0.93, 0.78] : [0.42, 0.48, 1.0], strength: day ? 0.20 : 0.055 });
  const air = [lit, dust, puff, down];
  group.add(...air.map((a) => a.mesh));

  // ---- what moves ----

  const home = new Map(Object.values(parts).map((m) => [m, m.position.clone()]));
  const done = (state.done ??= {});
  state.read ??= false;                                               // both halves of the letter
  state.stamped ??= 0;                                                // 0 not yet, 1 returned, 2 through
  state.counted ??= false;
  state.out ??= 0;                                                    // how many of the five have been taken out
  state.sent ??= 0;                                                   // how many of the four builds
  const now = { letter: -99, stamp: -99, pegs: -99, crates: -99, builds: -99, docket: state.stamped, month: state.counted, crate: state.out, back: state.sent, hit: false };
  sayDocket(state.stamped); sayMonth(state.counted); sayCrates(state.out); sayBack(state.sent);
  const [, U] = on('letter');                                          // along the desk, to the right
  const along = V(U);
  const gem = V(h.up3(spots.gem));
  let clock = 0;
  const COUNT = 6.4;

  function letter(t) {
    const lively = now.letter > 0;
    const way = lively ? t : 99;
    const s = state.read ? 1 : 0;
    const p = lively ? (state.read ? even(way, 0, 2.3) : 1 - even(way, 0, 2.3)) : s;
    const up = ease(p / 0.25) - ease((p - 0.72) / 0.28);
    const over = ease((p - 0.18) / 0.58);
    parts.weight.position.copy(home.get(parts.weight)).addScaledVector(along, 0.51 * over); parts.weight.position.y += 0.235 * up + 0.003 * over; parts.weight.rotation.y = 0.5 * Math.sin(Math.PI * over);
    const turned = (Math.PI - 0.012) * ease((p - 0.24) / 0.46);
    under.visible = turned > 0.02;
    parts.flap.rotation.x = -turned;
    parts.back.rotation.x = Math.PI - 0.012 - turned;
    return over;
  }
  function stamp(t) {
    const live = now.stamp > 0 && t < 2.4;
    const down_ = live ? span(t, 0, 0.42) * (1 - span(t, 0.75, 1.9)) : 0;
    parts.stamp.position.y = home.get(parts.stamp).y - 0.1765 * down_;
    parts.lever.position.y = home.get(parts.lever).y - 0.1765 * down_;
    parts.lever.rotation.y = -4.4 * down_;
    if (live && t > 0.42 && !now.hit) { now.hit = true; const [x, y, z] = spots.strike; puff.burst([x, y + G, z], [0.1, 0.12, 0], 0.4); }
    if (now.docket !== state.stamped && (!live || t > 0.6)) { now.docket = state.stamped; sayDocket(state.stamped); }
    return live && state.stamped === 2 ? span(t, 0.42, 0.6) * (1 - span(t, 1.5, 2.4)) : 0;
  }
  function pegs(t) {
    const lively = now.pegs > 0;
    const run = lively ? even(t, 0.1, COUNT) : 1;
    const n = state.counted ? DAYS * run : lively ? DAYS * (1 - even(t, 0, 1.0)) : 0;
    const k = Math.max(0, Math.min(DAYS - 1, n - 0.5));
    const [i, f] = [Math.floor(k), ease(((k % 1) - 0.35) / 0.65)];
    const spotOf = (q) => { const o = Math.min(DAYS - 1, q) * 3; return V(h.up3(spots.days.slice(o, o + 3))); };
    const at = spotOf(i).lerp(spotOf(i + 1), i + 1 < DAYS ? f : 0);
    parts.marker.position.copy(at); parts.marker.position.x += lively && run < 1 && f > 0 ? 0.045 * Math.sin(Math.PI * f) : 0;
    parts.marker.rotation.x = lively ? 0.35 * Math.sin(t * 11) * ago(Math.max(0, t - (state.counted ? COUNT : 1)), 2.2) * (run >= 1 ? 1 : 0.4) : 0;
    cards.x = n; cards.y = lively ? (run < 1 ? 0.55 : 0.55 * ago(t - COUNT, 0.8)) : 0;
    const whole = state.counted && (!lively || t > COUNT);
    if (now.month !== whole) { now.month = whole; sayMonth(whole); }
  }
  function crates(t) {
    const lively = now.crates > 0;
    for (let k = 0; k < 5; k += 1) {
      const m = parts['good' + k];
      const there = V(h.up3(spots.there.slice(k * 3, k * 3 + 3)));
      let s = k < state.out ? 1 : 0;
      if (lively && state.out && k === state.out - 1) s = span(t, 0.05, 1.25);
      if (lively && !state.out) s = 1 - span(t, 0.09 * k, 0.9 + 0.09 * k);
      m.position.copy(home.get(m)).lerp(there, s); m.position.y += 0.42 * Math.sin(Math.PI * s); m.rotation.y = 0.9 * Math.sin(Math.PI * s);
    }
    if (now.crate !== state.out && t > 0.9) { now.crate = state.out; sayCrates(state.out); }
  }
  function builds(t) {
    const lively = now.builds > 0;
    const { sent } = state;
    for (let k = 0; k < 4; k += 1) {
      const m = parts['parcel' + k];
      const at = home.get(m);
      const line = (n) => (k < n ? 0.605 : -0.285 * (k - n));          // where on the rollers it stands, with n gone: from the first one's place
      const was = lively ? (sent ? sent - 1 : 4) : sent;
      const from = line(was);
      const to = line(sent);
      const s = lively ? span(t, 0.1, 1.15) : 1;
      const in0 = k < was ? 1 : 0;
      const in1 = k < sent ? 1 : 0;
      const deep = lively ? (in1 >= in0 ? in0 + (in1 - in0) * span(t, 1.2, 1.8) : 1 - span(t, 0.0, 0.10)) : in1;
      const x0 = -0.285 * k;
      m.position.set(at.x + (from + (to - from) * s) - x0, at.y, at.z - 0.262 * deep);
      m.visible = deep < 0.995;
    }
    const open = lively && sent ? span(t, 0.55, 1.0) * (1 - span(t, 1.85, 2.2)) : 0;
    parts.hatch.position.y = home.get(parts.hatch).y + 0.285 * open;
    if (now.back !== sent && (!sent || t > 2.2)) { now.back = sent; sayBack(sent); }
    uniforms.uWet.value = lively && sent ? span(t, 2.2, 2.3) * (0.55 + 0.45 * Math.sin(t * 9)) * (1 - span(t, 4.4, 5.2)) : 0;
  }

  const it = (id) => plan.things.find((q) => q.id === id);
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      if (id === 'customs-stamp') return state.stamped === 2 ? 'Stamp it once more: it is through' : state.stamped === 1 ? (state.read ? 'Both halves read: stamp it again' : 'Returned. Is that the whole letter?') : it(id).work[mode];
      if (id === 'customs-pegs' && state.counted) return 'Start the month again';
      if (id === 'customs-crates') return state.out === 5 ? 'Put it all back' : 'Take out: ' + WHAT[state.out].toLowerCase().replace('tv', 'TV').replace('youtube', 'YouTube');
      if (id === 'customs-builds') return state.sent === 4 ? 'Take all four back' : 'Hand in build ' + NUMBERS[state.sent];
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      if (id === 'customs-letter') { state.read = true; now.letter = t; }
      if (id === 'customs-stamp' && t - now.stamp > 2.0) { state.stamped = state.read ? 2 : 1; now.stamp = t; now.hit = false; now.docket = -1; }
      if (id === 'customs-pegs' && t - now.pegs > 1.1) { state.counted = !state.counted; now.pegs = t; }
      if (id === 'customs-crates' && t - now.crates > 1.3) { state.out = (state.out + 1) % 6; now.crates = t; }
      if (id === 'customs-builds' && t - now.builds > 2.3) { state.sent = (state.sent + 1) % 5; now.builds = t; }
      done[id] = true;
      return null;
    },
    update(t) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      const open = letter(t - now.letter);
      const through = stamp(t - now.stamp);
      pegs(t - now.pegs);
      crates(t - now.crates);
      builds(t - now.builds);
      const flick = 1 + 0.035 * Math.sin(time * 7.3) * Math.sin(time * 2.9 + 1) + 0.02 * Math.sin(time * 13.7);
      glow.x = flick * (1 + 0.45 * through);
      if (!day) glow.y = 1 + 0.025 * Math.sin(time * 6.7 + 2) * Math.sin(time * 2.3);
      uniforms.uHot.value = (day ? 0.95 : 1.15) * flick * (1 + 0.5 * through);
      const since = now.letter > 0 ? t - now.letter : 99;
      extra.set(gem.x, gem.y + 0.20, gem.z - 0.25 * open, 0.030 * Math.sin(Math.PI * even(since, 0, 2.6)) + 0.05 * through);
    },
  };
}
