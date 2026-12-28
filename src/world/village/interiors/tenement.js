// The copy house in the east tenement: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/tenement.py what they look like).
//
//   machine  one of its three parts changes, and the line of its page that is no longer true comes off the page, with a thread to the part that proves it. The
//            fourth line stays true and is never touched. When three are off, the visitor mends the page: nothing here rewrites it by itself
//   trial    a charge runs along the rail and is asked for a line of the code. With one it goes on to the tray; without, it falls through the trap
//   ladder   a claim is drawn up four rungs, the cheapest first, and stops at the first that catches. One gets by all four, and nothing is said of it
//   tags     the judge's six tags turn over, each ends in the answer, and the two scores over them go out. From then on it opens the second post
//   scanner  its lever sends the engine down into the cabinet; what does its work is one page. From then on it opens the first post
//
// Every number, flag and verdict is the two posts' and the project's own (src/content/blog, projects.js): docs-said-yes-code-said-no, the-answer-key-was-in-the-id.
import { shaft, sparks, steam } from './air.js';
import { many, paper, wicks } from './many.js';
import { KIND } from './paints.js';
import { pictures } from './pictures.js';
import { photographed } from './sets.js';

const MID = 110.275;
// Two things here are real and old (world-models/town/SOURCES.md). Between the trial and the ladder, before a painted arch, a museum's scan of Chrysippos, his surface laid out round
// the axis of his head as the domus's portrait has hers (tenement.py logician(), scan.py SCANS). Across from him a papyrus from a tomb at Thebes, on its two rods: a heart in one pan
// of the scales, in the other what it is held against. BUST: his pillar's middle and the arch's, how tall, his seat's share of that, the way he looks.
// SCROLL: the board's middle, how far it is turned to the door, the sheet's foot and size (tenement.py ROLL).
const BUST = { x: 8.62, arch: 8.685, high: 0.560, seat: 0.165, gaze: (-27 * Math.PI) / 180 };
const SCROLL = { x: 8.615, z: 112.256, turned: (13 * Math.PI) / 180, y: 1.344, w: 0.77, h: 0.551 };
const f4 = (v) => v.toFixed(4);
const REAL = {
  laid: `  const vec2 along_ = vec2(${f4(-Math.cos(SCROLL.turned))}, ${f4(Math.sin(SCROLL.turned))}); vec3 wx_ = dFdx(vP); vec3 wy_ = dFdy(vP); wx_.x = dot(wx_.xz, along_); wy_.x = dot(wy_.xz, along_);
  vec2 off_ = p.xz - vec2(${f4(SCROLL.x)}, ${f4(SCROLL.z)}); float right_ = dot(off_, along_); float out_ = dot(off_, vec2(-along_.y, along_.x));      // on the papyrus's board: to the visitor's right of its middle, and off it
  if (kind == ${KIND.tenementwall} && an.z > 0.6 && abs(p.x - ${f4(BUST.x)}) < 0.62 && p.y > 0.95) {
    float hand_ = 0.0035 * (noise(s * 9.0) - 0.5); float worn_ = smoothstep(0.50, 0.85, fbm(s * 5.0 + 3.0) + 0.5 * (ga.r + gb.g)); float ground_ = 1.0;
    if (p.z < LO.z + 0.05) {                                              // behind him an arch of old red, for the marble to stand out from
      vec2 c = vec2(p.x - ${f4(BUST.arch)}, p.y - 1.72); float d = (c.y < 0.0 ? abs(c.x) : length(c)) - 0.398 + hand_; ground_ = d - px;
      vec3 red_ = (NIGHTLY ? vec3(0.052, 0.012, 0.016) : vec3(0.120, 0.020, 0.014)) * (0.62 + 0.76 * fbm(s * 4.0 + 9.0)) * (1.0 + 0.8 * ga.g + 0.5 * gb.b); red_ = mix(red_, vPaint.rgb * 0.45, 0.16 * smoothstep(0.60, 0.95, fbm(s * 6.5 + 41.0) + 0.4 * (ga.r + gb.g)));
      float gold_ = max(smoothstep(0.0052 + px, 0.0036, abs(d + 0.004)), 0.8 * smoothstep(0.0030 + px, 0.0018, abs(d + 0.030)));
      col = mix(col, red_, smoothstep(px, -px, d)); col = mix(col, INK2 * (NIGHTLY ? 0.50 : 0.80) * (0.85 + 0.3 * grime), 0.85 * gold_ * (1.0 - 0.55 * worn_)); rough = mix(rough, 0.74, step(d, 0.0));
    }
    if (p.y < 3.06 && abs(p.x - 8.66) < (p.z < LO.z + 0.05 ? 0.435 : 0.545) && length(p.xy - vec2(8.66, 2.60)) > 0.285 && ground_ > 0.0) {      // the panel's ruled lines are left out round the arch, and where the board hangs across them
      col = vPaint.rgb * (0.80 + 0.28 * grime + 0.10 * fbm(s * vec2(1.0, 6.0) + 3.0)); col = mix(col, col * FIELD, 0.55); col *= 1.0 - 0.20 * smoothstep(0.48, 0.80, fbm(vec2(s.x * 5.0, s.y * 0.6) + 21.0)) * smoothstep(1.0, 2.6, p.y);
    }
  }
  if (kind == ${KIND.plain} && out_ > 0.005 && out_ < 0.12 && abs(right_) < ${f4(SCROLL.w / 2 + 0.05)} && p.y > ${f4(SCROLL.y - 0.006)} && p.y < ${f4(SCROLL.y + SCROLL.h + 0.006)} && vPaint.a > 0.88) {
    vec2 big = vec2(${f4(SCROLL.w)}, ${f4(SCROLL.h)}); vec2 w = vec2(right_ + 0.5 * big.x, p.y - ${f4(SCROLL.y)}); bool open_ = tone_ > 0.35;      // or else the outside of what is rolled up
    float edge_ = min(w.y, big.y - w.y) - 0.0045 * noise(vec2(right_ * 26.0, step(w.y, 0.3) * 7.0)) - 0.0022 * noise(vec2(right_ * 120.0, step(w.y, 0.3) * 3.0)); if (edge_ < 0.0) discard;      // its two long edges have frayed
    float reed_ = noise(vec2(right_ * 9.0, p.y * 420.0)) * 0.5 + 0.5 * noise(vec2(right_ * 380.0, p.y * 6.0)); vec3 leaf_ = (NIGHTLY ? vec3(0.42, 0.27, 0.125) : vec3(0.44, 0.275, 0.128)) * (0.78 + 0.34 * reed_) * (0.86 + 0.28 * fbm(p.xy * 9.0));
    vec3 old_ = open_ ? mix(leaf_, textureGrad(uPainting, w / big, wx_.xy / big, wy_.xy / big).rgb, uPhotos) : mix(leaf_, textureGrad(uPainting, vec2(0.12 + 1.15 * w.y, 0.945 + 0.55 * (right_ - (right_ > 0.0 ? 0.5 : -0.5) * big.x)), vec2(1.15 * wx_.y, 0.55 * wx_.x), vec2(1.15 * wy_.y, 0.55 * wy_.x)).rgb, uPhotos); old_ = NIGHTLY ? pow(old_, vec3(1.45)) * vec3(0.82, 0.92, 1.16) : pow(old_, vec3(1.10)) * vec3(1.30, 1.30, 1.27);
    col = old_ * mix(0.80, 1.0, smoothstep(0.0, 0.012, edge_)); give = vec3(0.0); rough = 0.94; coat = 0.0; h = 0.0;
  }
  if (kind == ${KIND.stone} && p.z < LO.z + 0.36 && abs(p.x - ${f4(BUST.x)}) < 0.20) {      // his pillar: a finer marble than the sill's, rubbed smooth
    vec3 q = vP * 9.0; float vein_ = smoothstep(0.055, 0.0, abs(fbm(q.xy * 0.45 + q.z * 0.4 + 3.0) - 0.47)); vec3 own_ = vPaint.rgb * (0.74 + 0.26 * fbm(q.xy * 3.1 + q.zx * 1.7)) * mix(vec3(1.0), vec3(0.66, 0.65, 0.68), 0.60 * vein_);
    col = mix(own_, own_ * 1.2, edge * 0.6); h *= 0.06; rough = 0.46; coat = 0.25;
  }
  bool bust_ = kind == ${KIND.carved} && vPaint.a > 0.45; vec3 cast_ = n0; float true_ = 0.0;
  if (bust_) {                                                          // as assay.js has it
    vec2 g_ = vec2(${Math.sin(BUST.gaze).toFixed(6)}, ${Math.cos(BUST.gaze).toFixed(6)}); vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); float up_ = vO.y / ${f4(BUST.high)}; vec3 o3 = vec3(vO.x * g_.y - vO.z * g_.x, vO.y, vO.x * g_.x + vO.z * g_.y);
    float r2_ = max(dot(o3.xz, o3.xz), 1e-5); float turn_ = atan(o3.x, o3.z); vec2 at_ = vec2(fract(0.5 + turn_ / 6.2831853), up_); ox = vec3(ox.x * g_.y - ox.z * g_.x, ox.y, ox.x * g_.x + ox.z * g_.y); oy = vec3(oy.x * g_.y - oy.z * g_.x, oy.y, oy.x * g_.x + oy.z * g_.y);
    vec2 gx = vec2((o3.z * ox.x - o3.x * ox.z) / r2_ / 6.2831853, ox.y / ${f4(BUST.high)}); vec2 gy = vec2((o3.z * oy.x - o3.x * oy.z) / r2_ / 6.2831853, oy.y / ${f4(BUST.high)});
    vec3 m_ = textureGrad(uBust, at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));
    vec3 k_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); cast_ = vec3(k_.x * g_.y + k_.z * g_.x, k_.y, k_.z * g_.y - k_.x * g_.x);
    float side_ = smoothstep(0.050, 0.068, abs(o3.x)); float cloak_ = smoothstep(0.50, 0.44, up_) + smoothstep(0.02, -0.02, o3.z) * smoothstep(0.70, 0.66, up_); float loose_ = clamp(max(side_, max(smoothstep(0.02, 0.0, o3.z), smoothstep(0.640, 0.615, up_))), 0.0, 1.0);      // his hair, beard and cloak, where the few triangles are farther from the scan than on his face
    float near_ = abs(m_.z * 0.16 - min(sqrt(r2_), 0.16)); float bare_ = smoothstep(${f4(BUST.seat + 0.002)}, ${f4(BUST.seat + 0.012)}, up_);
    true_ = smoothstep(0.10, 0.50, dot(cast_, n0)) * (1.0 - smoothstep(0.0040 + 0.0050 * loose_, 0.0090 + 0.0100 * loose_, near_)) * bare_ * uPhotos;
    vec3 fine_ = normalize(mix(n0, cast_, true_)); vec2 form_ = smoothstep(vec2(0.24), vec2(0.88), 0.5 + 0.5 * vec2(dot(vec3(abs(n0.x), n0.y, abs(n0.z)), vec3(0.355, 0.865, 0.355)), dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)))); col *= mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.y) / mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.x);      // as sets.js has it
    // Hollow or ridge, from how the way it leans changes: what the chisel left between the locks, finer than the triangles are.
    float st_ = 0.0030; float bend_ = textureGrad(uBust, at_ + vec2(st_, 0.0), gx, gy).r - textureGrad(uBust, at_ - vec2(st_, 0.0), gx, gy).r + textureGrad(uBust, at_ + vec2(0.0, st_), gx, gy).g - textureGrad(uBust, at_ - vec2(0.0, st_), gx, gy).g;
    float cut_ = clamp(bend_ * 1.5, -0.62, 0.30) * bare_ * (1.0 - smoothstep(0.010, 0.022, near_)) * mix(0.75, 1.0, loose_) * smoothstep(0.93, 0.86, up_) * mix(1.0, 0.25, clamp(cloak_, 0.0, 1.0)); vec3 q = vO * 9.0; float vein_ = smoothstep(0.050, 0.0, abs(fbm(q.xy * 0.55 + q.z * 0.5 + 11.0) - 0.47));
    float tone2_ = mix(tone_, max(tone_, 0.50), clamp(cloak_, 0.0, 1.0));
    vec3 own_ = mix(vec3(0.40, 0.35, 0.31), vec3(1.02), smoothstep(0.10, 0.62, mix(0.60, tone2_, 0.45 + 0.55 * loose_))) * (1.0 + cut_) * (0.80 + 0.26 * fbm(q.xy * 3.1 + q.zx * 1.7)) * mix(vec3(1.0), vec3(0.78, 0.76, 0.77), 0.40 * vein_);
    own_ *= 1.0 + 0.10 * (fbm(vO.xy * 34.0 + vO.zz * 21.0) - 0.5) + 0.10 * (1.0 - smoothstep(0.0008, 0.003, px)) * (noise(vO.xy * 420.0 + vO.zz * 310.0) - 0.5); own_ *= mix(vec3(0.86, 0.72, 0.58), vec3(1.0), max(clamp(cloak_, 0.0, 1.0), smoothstep(-0.30, 0.02, cut_) * smoothstep(0.15, 0.50, mix(0.60, tone2_, loose_))));      // its grain, and what has stayed brown in the hollows
    if (!NIGHTLY) { own_ *= vec3(0.735, 0.730, 0.710); L3.z *= 0.55; }
    col *= mix(vec3(1.0), own_, 0.95 * uPhotos); rough = mix(rough, NIGHTLY ? 0.56 : 0.46, 0.9 * uPhotos); if (NIGHTLY) { col *= mix(vec3(1.0), vec3(1.02, 1.10, 0.92), uPhotos); coat = mix(coat, 0.08, uPhotos); }
  }
`,
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
};
const photos = photographed({ lay: [], pictures: { uPainting: { file: 'nauny-weighing/color.webp', srgb: true }, uBust: { file: 'chrysippos/relief.webp', round: true } }, ...REAL });

// Its own surfaces, set among look.js's (as pictures.js has them), and before those of pictures.js: no card is played here, so a card's face is a written sheet and
// its back a spray of fir. Those two paints keep a place of their own on the piece (pack.py FINE), which a sheet's lines and a spray's needles need.
const KINDS = `
  } else if (kind == ${KIND.tenementwall}) {                       // a painted wall: panels ruled in red and green, a garland climbing between them, a scroll of leaves under the ceiling
    float y = p.y; bool side_ = an.x > an.z; float u = side_ ? s.x - 110.275 : s.x - 8.66; float wob = 0.0035 * (noise(s * 7.0) - 0.5); float brush = 0.72 + 0.55 * noise(s * vec2(46.0, 20.0));
    vec3 t = vPaint.rgb * (0.80 + 0.28 * grime + 0.10 * fbm(s * vec2(1.0, 6.0) + 3.0)); float old = smoothstep(0.34, 0.62, fbm(s * 1.9 + 21.0)); float ink_ = 1.0 - 0.24 * old; float bay_ = side_ || p.z > 109.0 ? 9.0 : abs(s.x - 9.695); bool plain_ = bay_ < 0.60;      // where the four boards hang the wall has one plain panel
    float pitch = 1.30; float c = u - floor(u / pitch + 0.5) * pitch; float pn = floor(u / pitch + 0.5);
    if (y > 0.95 && y < 3.10 && plain_) {
      vec2 b = vec2(bay_ - 0.585, abs(y - 2.03) - 1.03); float d = max(b.x, b.y) + wob; t = mix(t, t * FIELD, 0.55 * step(d, -0.012)); t = mix(t, INK0, ink_ * smoothstep(0.0055 + px, 0.0035, abs(d + 0.012))); t = mix(t, INK1, ink_ * 0.8 * smoothstep(0.0032 + px, 0.0016, abs(d + 0.045)));
      t *= 1.0 - 0.20 * smoothstep(0.48, 0.80, fbm(vec2(s.x * 5.0, s.y * 0.6) + 21.0)) * smoothstep(1.0, 2.6, y); rough = 0.62; coat = 0.14; h = 0.0028 * ga.g;
    } else if (y > 0.95) {
      vec2 b = vec2(abs(c) - 0.50, abs(y - 2.03) - 0.97); float d = max(b.x, b.y) + wob; float inside_ = smoothstep(px, -px, d + 0.012); t = mix(t, t * FIELD, 0.55 * inside_ * step(d, 0.0));
      t = mix(t, INK0, ink_ * smoothstep(0.0055 + px, 0.0035, abs(d))); t = mix(t, INK1, ink_ * 0.8 * smoothstep(0.0032 + px, 0.0016, abs(d + 0.040)));
      { vec2 k = vec2(abs(abs(c) - 0.46), abs(abs(y - 2.03) - 0.93)); float r_ = length(k); t = mix(t, INK2, ink_ * smoothstep(0.018 + px, 0.014, r_)); t = mix(t, INK0, ink_ * smoothstep(0.004 + px, 0.002, abs(r_ - 0.026))); }
      { float g_ = c - (c > 0.0 ? 0.5 : -0.5) * pitch; float bend_ = 0.020 * sin(y * 7.0 + pn * 0.0); float x_ = g_ - bend_; float up_ = step(1.02, y) * step(y, 3.02); t = mix(t, LEAFY * 0.7, up_ * smoothstep(0.0038 + px, 0.002, abs(x_)));      // the garland
        for (int k = 0; k < 2; k++) { float v_ = y / 0.074 + 0.5 * float(k); float id = floor(v_); float f_ = (fract(v_) - 0.5) * 0.074; float sg = k == 0 ? 1.0 : -1.0; vec2 q = vec2(x_ * sg - 0.034, f_ - 0.030 + 0.012); q = vec2(q.x * 0.80 + q.y * 0.60, q.y * 0.80 - q.x * 0.60); float long_ = 0.030 + 0.007 * hash(vec2(id, 3.0 + float(k))); float lf = abs(q.y) - 0.0125 * (1.0 - pow(min(1.0, abs(q.x) / long_), 1.8)); float on_ = up_ * step(abs(q.x), long_) * smoothstep(px, -0.0012, lf); t = mix(t, mix(LEAFY, LEAFY * 1.55, hash(vec2(id, 7.0 + float(k)))) * brush, on_ * ink_); t = mix(t, LEAFY * 0.55, on_ * smoothstep(0.0022 + px, 0.0006, abs(q.y)) * 0.6);
          vec2 bq = vec2(x_ * sg - 0.012, f_ + 0.022); float has_ = step(0.62, hash(vec2(id, 11.0 + float(k)))); t = mix(t, INK0 * 1.25, up_ * has_ * smoothstep(0.0085 + px, 0.0065, length(bq))); } }
      { vec2 q = vec2(c, y - 2.60); float r_ = length(q); float a = atan(q.x, q.y); float in_ = step(r_, 0.24); float w_ = abs(r_ - 0.150); float lv = abs(fract(a / 0.2618 + (r_ > 0.150 ? 0.25 : 0.0)) - 0.5); t = mix(t, LEAFY * 1.2 * brush, in_ * ink_ * smoothstep(px, -0.002, w_ - 0.030 * (1.0 - 2.0 * lv) + wob)); t = mix(t, INK2, in_ * ink_ * smoothstep(0.0036 + px, 0.0018, abs(r_ - 0.112)));      // a wreath, with a fir in it
        float tr = 0.0; for (int k = 0; k < 3; k++) { float base = -0.060 + 0.042 * float(k); float hh = 0.066; float ty = (q.y - base) / hh; tr = max(tr, step(0.0, ty) * step(ty, 1.0) * smoothstep(px, -px, abs(q.x) - (0.050 - 0.011 * float(k)) * (1.0 - ty))); } tr = max(tr, step(abs(q.x), 0.006) * step(-0.080, q.y) * step(q.y, -0.055)); t = mix(t, LEAFY * 0.85, tr * ink_); }
      if (y > 3.10) { t = FRIEZE * (0.78 + 0.40 * grime); float a = u * 9.0; float v_ = y - 3.255 - 0.040 * sin(a); t = mix(t, INK2 * brush, smoothstep(0.0055 + px, 0.003, abs(v_))); float id = floor(u / 0.1745); float f_ = (fract(u / 0.1745) - 0.5) * 0.1745; float sg = mod(id, 2.0) * 2.0 - 1.0; vec2 q = vec2(f_, (y - 3.255) * sg + 0.012); q = vec2(q.x * 0.86 + q.y * 0.5, q.y * 0.86 - q.x * 0.5); float lf = length(q * vec2(1.0, 2.1)) - 0.046; t = mix(t, INK2 * 0.9 * brush, smoothstep(px, -0.002, lf)); t = mix(t, FRIEZE * 0.7, smoothstep(0.003 + px, 0.001, abs(q.y)) * step(lf, 0.0)); t = mix(t, INK2, smoothstep(0.005 + px, 0.003, abs(y - 3.118)) + smoothstep(0.004 + px, 0.002, abs(y - 3.392))); }
      t *= 1.0 - 0.20 * smoothstep(0.48, 0.80, fbm(vec2(s.x * 5.0, s.y * 0.6) + 21.0)) * smoothstep(1.0, 2.6, y); rough = 0.62; coat = 0.14;
      float gone = fbm(s * 0.80 + 63.0); float ragged = 0.955 + 0.030 * noise(s * 8.0); float off = smoothstep(ragged, ragged + 0.006 + px, gone); t = mix(t, vec3(0.42, 0.36, 0.28) * (0.75 + 0.45 * grime + ga.r) * (1.0 - 0.45 * smoothstep(ragged + 0.03, ragged, gone)), off);
      float crack = 0.0; t *= 1.0 - 0.26 * crack; h = 0.0028 * ga.g - 0.002 * crack - 0.004 * off; rough = mix(rough, 0.95, off);
    } else {
      t = FOOTING * (0.74 + 0.44 * fbm(s * vec2(2.4, 5.0))); vec2 b = vec2(abs(c) - 0.50, abs(y - 0.55) - 0.27); float d = max(b.x, b.y) + wob; t = mix(t, FOOTING * 1.9 + 0.012, 0.5 * step(d, -0.02) * (0.6 + 0.6 * grime)); t = mix(t, INK2, 0.75 * ink_ * smoothstep(0.0045 + px, 0.0028, abs(d))); t = mix(t, INK2 * 0.7, 0.6 * ink_ * smoothstep(0.003 + px, 0.0015, abs(d + 0.030)));
      if (y > 0.88) t = INK0 * (0.8 + 0.3 * grime); t = mix(t, vec3(0.34, 0.27, 0.20) * (0.6 + 0.6 * noise(s * 26.0)), 0.8 * smoothstep(0.790, 0.797, fbm(s * 1.9 + 51.0) + 0.03 * (noise(s * 34.0) - 0.5))); rough = 0.42; coat = 0.4;
    }
    col = t * mix(vec3(0.62, 0.56, 0.52), vec3(1.0), smoothstep(0.0, 0.30, y + 0.12 * grime));
  } else if (kind == ${KIND.tenementfloor}) {                      // small bricks on edge, laid like the ears of corn, or after hours blocks of oak: a dark border round them, worn pale where feet go
    float wide = 0.066; vec2 q = vec2(s.x + s.y, s.y - s.x) * 0.70711 / wide; vec2 ij = floor(q); vec2 fr = fract(q); float n_ = 3.0; float t_ = mod(ij.x - ij.y, 2.0 * n_); bool flat_ = t_ < n_ - 0.5; vec2 l_; vec2 id;      // which brick, and where on it: along, across
    if (flat_) { l_ = vec2(t_ + fr.x, fr.y); id = vec2(ij.x - t_, ij.y); } else { float o_ = 2.0 * n_ - 1.0 - t_; l_ = vec2(o_ + fr.y, fr.x); id = vec2(ij.x + 131.0, ij.y - o_); }
    vec2 e_ = vec2(min(l_.x, n_ - l_.x), min(l_.y, 1.0 - l_.y)) * wide; float seam = min(e_.x, e_.y);
    vec2 w0 = vec2(s.x - LO.x, HI.x - s.x); vec2 w1 = vec2(s.y - LO.z, HI.z - s.y); float dw = min(min(w0.x, w0.y), min(w1.x, w1.y)); float one = hash(id); float two = hash(id + 7.0);
    if (dw < 0.235) { float run = min(w0.x, w0.y) < min(w1.x, w1.y) ? s.y : s.x; float k = floor(run / 0.21); one = hash(vec2(k, 3.0)); two = hash(vec2(k, 5.0)); seam = min(min(fract(run / 0.21), 1.0 - fract(run / 0.21)) * 0.21, min(abs(dw - 0.235), abs(dw - 0.165))); if (dw < 0.165) { seam = min(seam, 0.165 - dw); } l_ = vec2(run / wide, dw / wide); }
    float path = smoothstep(1.10, 0.15, abs(s.y - 110.275) - 0.30 * noise(s * 0.8)); float near_ = 1.0 - smoothstep(0.004, 0.022, px); vec3 st;
    if (NIGHTLY) { float gr = noise(vec2(l_.x * 1.2, l_.y * 13.0) + id * 3.7 + one * 40.0); st = col * (0.55 + 0.80 * one) * (0.66 + 0.60 * gr) * mix(vec3(1.0), vec3(1.18, 0.86, 0.70), two); rough = mix(0.46, 0.22, path) + 0.16 * gr; h = 0.0010 * gr; }
    else { st = col * (0.60 + 0.62 * one) * mix(vec3(1.0), vec3(1.10, 0.76, 0.58), step(0.70, two)) * mix(vec3(1.0), vec3(0.95, 1.02, 0.92), step(two, 0.16)) * (0.80 + 0.40 * noise(s * 60.0) * near_ + 0.12 * (1.0 - near_)); st *= 1.0 - 0.34 * step(0.62, hash(id + 13.0)) * smoothstep(1.3, 2.9, l_.x) - 0.16 * near_ * smoothstep(0.60, 0.80, noise(s * 130.0)); rough = mix(0.62, 0.30, path) + 0.10 * one; h = 0.0008 * noise(s * 90.0); }
    if (dw < 0.235) st = dw > 0.165 ? BORDER1 * (0.7 + 0.6 * one) : BORDER0 * (0.7 + 0.7 * one);
    float j = smoothstep(0.0012, 0.0042 + px, seam); j = mix(0.90, j, 1.0 - smoothstep(0.010, 0.035, px)); st *= mix(0.80, 1.12, path) * (1.0 - 0.30 * smoothstep(0.52, 0.82, fbm(s * 1.4 + 3.0)) * (1.0 - path)); { vec2 dc = s / 0.15; vec2 di = floor(dc); float dr = 0.018 + 0.075 * pow(hash(di + 3.0), 3.0); float dd = length(fract(dc) - 0.25 - 0.5 * vec2(hash(di + 1.0), hash(di + 2.0))) + 0.012 * noise(s * 220.0); float blot = step(0.80, hash(di + 9.0)) * smoothstep(dr + 0.012, dr, dd) * smoothstep(1.7, 0.8, length(s - vec2(8.9, 110.4))); st = mix(st, vec3(0.012, 0.014, 0.030), 0.72 * blot); }      // and drops of ink, round the desk
    col = mix(NIGHTLY ? vec3(0.020, 0.012, 0.010) : vec3(0.36, 0.31, 0.25) * (0.6 + 0.5 * grime), st, j); rough = mix(0.95, rough, j); coat = (0.35 + 0.55 * path) * j; h += 0.0024 * j + 0.0012 * one; deep = mix(0.78, 1.0, j);
  } else if (kind == ${KIND.tenementsky}) {                        // the light court behind the window: its far wall with a vine and a shutter, sky over its tiles; after hours one lit window, and the moon
    vec2 q = vec2(p.z - 110.275, p.y); float top_ = 2.22 + 0.016 * abs(sin(q.x * 21.0)); vec3 t = mix(NIGHTLY ? vec3(0.10, 0.10, 0.34) : vec3(0.78, 0.86, 0.90), vPaint.rgb, smoothstep(2.1, 3.0, q.y)); float cloud = smoothstep(0.50, 0.74, fbm(q * vec2(2.4, 5.0) + 4.0)); t = mix(t, NIGHTLY ? t * 1.6 : vec3(0.96, 0.95, 0.92), 0.7 * cloud);
    if (NIGHTLY) { vec2 sg = floor(q / 0.06); vec2 sc = fract(q / 0.06) - 0.5; t += step(0.80, hash(sg)) * smoothstep(0.11, 0.03, length(sc)) * vec3(0.9, 0.85, 0.7); float mo = length(q - vec2(0.36, 2.66)); t = mix(t, vec3(1.0, 0.93, 0.76) * (0.80 + 0.35 * noise(q * 26.0)), smoothstep(0.105, 0.100, mo) * (1.0 - smoothstep(0.108, 0.103, length(q - vec2(0.31, 2.70))))); t += vec3(0.30, 0.28, 0.42) * exp(-mo * 5.5); }
    if (q.y < top_) { vec2 b = q / vec2(0.084, 0.027); b.x += 0.5 * mod(floor(b.y), 2.0); vec2 c = fract(b); float j = smoothstep(0.0, 0.10, min(c.x, 1.0 - c.x)) * smoothstep(0.0, 0.22, min(c.y, 1.0 - c.y)); vec3 w_ = COURTWALL * (0.84 + 0.26 * hash(floor(b))) * mix(0.80, 1.0, j) * (0.80 + 0.35 * fbm(q * 3.0)); w_ = mix(w_, COURTWALL * 1.35 * (0.85 + 0.25 * fbm(q * 4.0)), smoothstep(0.38, 0.41, fbm(q * 1.7 + 8.0) + 0.04 * noise(q * 30.0))); if (q.y > 2.12) w_ = TILES * (0.65 + 0.55 * abs(sin(q.x * 21.0)));
      vec2 wn = abs(q - vec2(-0.30, 1.72)) - vec2(0.150, 0.215); float wd_ = max(wn.x, wn.y); if (wd_ < 0.035) w_ = COURTWALL * 1.5; if (wd_ < 0.0) { float bar_ = min(abs(q.x + 0.30), abs(q.y - 1.72)); w_ = NIGHTLY ? vec3(1.0, 0.62, 0.22) * (1.05 - 0.5 * smoothstep(0.0, 0.3, abs(q.y - 1.66))) : vec3(0.10, 0.13, 0.13); w_ = mix(w_, NIGHTLY ? vec3(0.03) : vec3(0.50, 0.42, 0.30), smoothstep(0.011, 0.008, bar_)); if (!NIGHTLY) w_ = mix(w_, vec3(0.80, 0.74, 0.62) * (0.7 + 0.4 * sin(q.x * 90.0)), 0.75 * smoothstep(0.03, 0.05, abs(q.x + 0.30) - 0.025) * step(1.56, q.y)); }
      { vec2 sq = vec2(abs(q.x + 0.30) - 0.246, abs(q.y - 1.72)) - vec2(0.060, 0.222); vec2 so = vec2(abs(q.x + 0.300 - 0.012) - 0.246, abs(q.y - 1.72 + 0.016)); so = vec2(abs(so.x), so.y) - vec2(0.060, 0.222); float shade_ = max(so.x, so.y); w_ *= mix(0.62, 1.0, smoothstep(-0.004, 0.012, shade_)); sq.x = abs(abs(q.x + 0.30) - 0.246) - 0.060; float sd_ = max(sq.x, sq.y);
        if (sd_ < 0.0) { float sl = fract(q.y * 40.0); float rim = smoothstep(-0.013, -0.010, sd_); vec3 leaf_ = mix(VINE, vec3(dot(VINE, vec3(0.34))), 0.45) * 1.15; w_ = leaf_ * mix(0.52 + 0.62 * smoothstep(0.05, 0.75, sl) * (1.0 - smoothstep(0.86, 1.0, sl)), 1.0, max(rim, smoothstep(0.006, 0.004, abs(q.y - 1.72)))) * (0.80 + 0.34 * noise(q * vec2(90.0, 14.0))); }
        vec2 pt_ = q - vec2(-0.30, 1.470); if (abs(pt_.x) < 0.165 && abs(pt_.y) < 0.024) w_ = TILES * (0.62 + 0.34 * smoothstep(-0.024, 0.020, pt_.y)) * (0.85 + 0.25 * noise(q * 60.0)); if (abs(pt_.x) < 0.17 && pt_.y < -0.024 && pt_.y > -0.050) w_ *= 0.70;
        for (int k = 0; k < 3; k++) { vec2 g = pt_ / 0.021 + vec2(0.31, 0.47) * float(k); vec2 i_ = floor(g); vec2 f_ = fract(g) - 0.5 + 0.5 * (vec2(hash(i_ + 2.0), hash(i_ + 6.0)) - 0.5); float hi = 0.055 + 0.040 * noise(vec2(i_.x * 0.7, 3.0)); if (abs(pt_.x) < 0.160 && pt_.y > 0.016 && pt_.y < hi) { float red_ = step(0.70, hash(i_ + 17.0 * float(k))); vec3 bl = mix(VINE * (0.40 + 0.70 * hash(i_ + 5.0)), mix(vec3(0.62, 0.10, 0.07), vec3(0.80, 0.36, 0.30), hash(i_ + 8.0)), red_); w_ = mix(w_, bl, smoothstep(0.52, 0.34, length(f_))); } } }
      for (int k = 0; k < 4; k++) { vec2 g = q / 0.030 + vec2(0.37, 0.21) * float(k); vec2 i_ = floor(g); float tw = 6.2832 * hash(i_ + 31.0); vec2 f_ = fract(g) - 0.5 + 0.5 * (vec2(hash(i_), hash(i_ + 3.0)) - 0.5); f_ = vec2(f_.x * cos(tw) + f_.y * sin(tw), f_.y * cos(tw) - f_.x * sin(tw)); vec2 m_ = (i_ + 0.5) * 0.030; float reach_ = 0.30 + 0.24 * sin(m_.y * 3.4 + 0.6) + 0.26 * noise(m_ * 7.0); float edge_ = 0.60 - reach_ * 0.62; float on_ = step(edge_, m_.x) * step(0.12 + 0.55 * smoothstep(0.10, 0.0, m_.x - edge_), hash(i_ + 9.0 + float(k)));
        float clump = noise(m_ * 16.0 + 5.0); float lf = length(f_ * vec2(1.0, 1.5)) + 0.10 * abs(f_.x); w_ = mix(w_, w_ * 0.72, on_ * step(float(k), 0.5)); w_ = mix(w_, VINE * mix(vec3(0.55, 0.62, 0.75), vec3(1.28, 1.20, 0.80), clump) * (0.38 + 0.24 * float(k) + 0.30 * hash(i_ + 5.0)) * (0.82 + 0.36 * smoothstep(-0.3, 0.3, f_.y)), on_ * smoothstep(0.50, 0.40, lf)); }
      w_ *= 0.90 + 0.20 * noise(q * 150.0); w_ *= mix(0.55, 1.0, smoothstep(0.0, 0.10, abs(top_ - 0.115 - q.y) + step(q.y, top_ - 0.115) * 0.03 + step(top_ - 0.10, q.y)));      // under the eaves
      if (!NIGHTLY) w_ *= mix(vec3(0.50, 0.56, 0.72), vec3(1.12, 1.05, 0.94), smoothstep(-0.012, 0.012, q.y - 1.30 - 0.42 * q.x));      // the sun stands over its other roofs, and leaves the foot of the wall in shade
      w_ *= mix(0.62, 1.0, smoothstep(0.7, 2.2, q.y)); t = mix(w_, NIGHTLY ? vec3(0.10, 0.10, 0.30) : vec3(0.80, 0.82, 0.80), NIGHTLY ? 0.10 : 0.13); }      // and the air between
    col = vec3(0.0); give = t * (NIGHTLY ? 0.75 : 1.25); rough = 1.0;
  } else if (kind == ${KIND.tenementfir}) { col = SPRAY * (0.05 + 0.10 * noise(vec2(s.x * 30.0, s.y * 160.0))); rough = 0.95;      // what is dark between a fir's boughs
  } else if (kind == ${KIND.back}) {                               // a spray of it, cut out of its card: needles off a stem, the young ones at its end pale
    { col = SPRAY;
      vec2 q = vUv2 - 1.0; float x_ = q.x - 0.5; float ax = abs(x_); float sd = x_ > 0.0 ? 1.0 : 0.0; float n_ = (q.y - ax * 0.95) * 8.5 + 0.5 * sd; float id = floor(n_); float jit = hash(vec2(id + 40.0 * sd, floor(tone_ * 255.0))); float wide = 0.49 * pow(max(0.0, sin(3.14159 * clamp(q.y * 0.84 + 0.15, 0.0, 1.0))), 0.55) * (0.78 + 0.22 * jit); float fine = smoothstep(0.004, 0.020, px);
      float off_ = abs(fract(n_) - 0.5); float along = ax / max(wide, 0.01); float comb = abs(fract(ax * 46.0 + off_ * 3.2 + jit) - 0.5) * 2.0; float needle = off_ - 0.50 * (1.0 - 0.80 * along * along) * mix(0.46 + 0.62 * comb, 0.86, fine); float stem_ = abs(fract((q.y) * 46.0 + ax * 30.0) - 0.5) * 2.0; bool lead = ax < 0.05 * mix(0.3 + 0.9 * stem_, 1.0, fine) && q.y < 0.985; if (!lead && (ax > wide || needle > 0.0)) discard;
      col *= (0.56 + 0.92 * tone_) * (0.78 + 0.40 * jit) * (0.62 + 0.55 * mix(comb, 0.6, fine)) * mix(1.20, 0.74, smoothstep(0.0, 0.42, off_)); col = mix(col, col * vec3(1.40, 1.45, 0.85), 0.75 * smoothstep(0.55, 1.0, max(along, q.y))); if (ax < 0.012 && q.y < 0.72) col = vec3(0.13, 0.085, 0.045); coat = 0.12; rough = 0.55; }
  } else if (kind == ${KIND.card} && tone_ > 0.5) {                               // the end of a roll, cut round out of its square: how it is wound, the dark at its heart, some dipped in red or saffron
    vec2 q = (vUv2 - 1.5) * 2.0; float r = length(q); if (r > 1.0) discard; float a = atan(q.y, q.x); float t = fract(tone_ * 7.3); float near_ = 1.0 - smoothstep(0.02, 0.09, fwidth(r)); col = SHEET * (0.62 + 0.55 * fract(t * 7.0));
    float wind = 0.5 + 0.5 * sin(r * (24.0 + 22.0 * fract(t * 17.0)) + a + t * 40.0 + (0.8 + 1.8 * fract(t * 31.0)) * noise(vec2(a * 1.5, t * 9.0))); col *= mix(0.82, 0.46 + 0.62 * wind, near_); float dip = fract(t * 43.0); if (dip > 0.74) col = mix(col, dip > 0.87 ? vec3(0.250, 0.030, 0.018) : vec3(0.42, 0.215, 0.040), 0.70);
    float hole = 0.13 + 0.15 * fract(t * 7.7); col *= 1.0 - 0.88 * smoothstep(hole + 0.07, hole, r); col *= 0.84 + 0.36 * noise(q * 5.0 + t * 30.0); col *= 1.0 - 0.35 * smoothstep(0.86, 1.0, r); rough = 0.9;
  } else if (kind == ${KIND.card}) {                      // a sheet just written: a heading in red, lines of a hand nobody can read from here
    vec2 q = vec2(fract(vUv2.x - 1.0001), 2.0 - vUv2.y); float row = q.y * 13.0 - 1.2; float id = floor(row); float f_ = fract(row); float x_ = (q.x - 0.11) / 0.78; float long_ = id > 9.5 ? 0.55 : 0.90 + 0.10 * hash(vec2(id, tone_ * 91.0)); float word = noise(vec2(x_ * 11.0 + id * 7.0, tone_ * 60.0)); float hand = noise(vec2(x_ * 95.0, id * 9.0 + tone_ * 40.0)); float on_ = step(0.0, x_) * step(x_, long_) * step(0.0, id) * step(id, 10.5) * smoothstep(0.30, 0.36, word); float body = smoothstep(0.26 + px * 9.0, 0.20, abs(f_ - 0.48 - 0.14 * (hand - 0.5))) * mix(0.55, smoothstep(0.30, 0.55, hand), 1.0 - smoothstep(0.004, 0.016, px));
    col = SHEET * (0.86 + 0.22 * grime) * (1.0 - 0.18 * smoothstep(0.42, 0.50, max(abs(q.x - 0.5), abs(q.y - 0.5)))); col = mix(col, id < 0.5 ? vec3(0.36, 0.050, 0.030) : vec3(0.055, 0.036, 0.024), 0.82 * on_ * body); rough = 0.95; give = col * SHEER * (uGlow.x * 0.6 + 0.4);
  } else if (kind == ${KIND.tenementwood}) {                       // planed wood: straight fine grain and its pores, which way it runs by the piece's own number; oiled, rubbed bright at its edges, dark where hands and brooms have been
    vec2 g = seed > 0.5 ? s.yx : s; float bend_ = 0.020 * noise(vec2(g.x * 1.1, g.y * 2.0) + seed * 11.0); float year = noise(vec2(g.x * 0.55 + seed * 40.0, (g.y + bend_) * 64.0)); float broad = fbm(vec2(g.x * 0.9, (g.y + bend_) * 9.0) + seed * 23.0); float near_ = 1.0 - smoothstep(0.0012, 0.0060, px);
    float pore = smoothstep(0.66, 0.84, noise(vec2(g.x * 24.0, g.y * 620.0) + seed * 5.0)) * near_; float ray = smoothstep(0.74, 0.90, noise(vec2(g.x * 26.0, g.y * 60.0) + 9.0)) * near_;
    col *= (0.70 + 0.34 * mix(0.5, year, 1.0 - smoothstep(0.004, 0.020, px)) + 0.44 * broad) * (1.0 - 0.24 * pore) * (1.0 + 0.05 * ray); col = mix(col, col * vec3(0.52, 0.44, 0.40), 0.7 * smoothstep(0.52, 0.80, grime) + 0.35 * smoothstep(0.30, 0.0, p.y));
    col = mix(col, col * 1.75 + 0.018, edge * (0.45 + 0.55 * noise(s * 24.0))); rough += 0.16 * (1.0 - broad) * smoothstep(0.4, 0.7, grime); coat = 0.62; h = 0.0005 * year - 0.0008 * pore;
  } else if (kind == ${KIND.tenementpaint}) {                      // boards painted green and varnished: the brush shows, corners are knocked down to the wood, and it has crazed in places
    float br_ = noise(vec2(s.x * 5.0 + seed * 9.0, s.y * 150.0)) * (1.0 - smoothstep(0.003, 0.012, px)); float cloud = fbm(s * 2.1 + seed * 13.0); vec3 pt = col * (0.90 + 0.14 * cloud + 0.07 * br_);
     float knock = edge * smoothstep(0.38, 0.52, noise(s * 15.0)) + smoothstep(0.800, 0.806, fbm(s * 9.0 + 17.0) + 0.06 * noise(s * 60.0)) * smoothstep(0.35, 0.0, p.y);
    pt = mix(pt, pt * 1.55 + 0.01, edge * 0.7); col = mix(pt, vec3(0.30, 0.17, 0.08) * (0.7 + 0.5 * br_), clamp(knock, 0.0, 1.0) * 0.85); col *= mix(0.72, 1.0, smoothstep(0.0, 0.25, p.y)); rough = 0.56 + 0.10 * smoothstep(0.45, 0.75, cloud) + 0.4 * clamp(knock, 0.0, 1.0); coat = 0.20 * (1.0 - clamp(knock, 0.0, 1.0)); h = 0.00003 * br_ - 0.0009 * clamp(knock, 0.0, 1.0);
  } else if (kind == ${KIND.tenementcrumple}) {                    // paper crushed in a hand: sharp folds that run into each other, a line of writing broken over them
    vec2 q = s * 27.0 + seed * 40.0; float f1 = abs(noise(q) - 0.5) * 2.0; float f2 = abs(noise(q * 2.3 + 5.0) - 0.5) * 2.0; float fold = 0.65 * f1 + 0.35 * f2; float near_ = 1.0 - smoothstep(0.003, 0.012, px); col *= mix(0.92, 0.74 + 0.36 * smoothstep(0.02, 0.55, fold), near_);
    float ln_ = abs(fract(s.y * 70.0 + 0.8 * f1) - 0.5); col = mix(col, vec3(0.07, 0.05, 0.04), 0.30 * near_ * smoothstep(0.16, 0.08, ln_) * step(0.40, noise(vec2(s.x * 90.0, floor(s.y * 70.0)))) * step(0.42, noise(s * 9.0 + 3.0))); h = 0.0052 * fold * near_; rough = 0.95;
  } else if (kind == ${KIND.tenementplume}) {                      // a heron's feathers: slate on her wings, pale at her throat
    float barb = 0.35 + 0.4 * noise(vec2(vO.x * 90.0 + vO.z * 70.0, vO.y * 16.0)); float al_ = -vO.z * 0.92 - (vO.y - 0.43) * 0.39; float ac_ = vO.y * 0.92 - vO.z * 0.39 + 0.012 * sin(al_ * 14.0); float ro_ = ac_ / 0.017; float sc = 0.62 + 0.30 * noise(vec2(al_ * 9.0, floor(ro_) * 3.0)) + 0.16 * noise(vec2(al_ * 30.0, ac_ * 260.0)); sc *= 1.0 - 0.42 * smoothstep(0.34, 0.48, abs(fract(ro_) - 0.5)) * smoothstep(-0.02, 0.05, al_); float wing = smoothstep(0.42, 0.20, tone_);
    col = mix(vec3(0.075, 0.095, 0.150), vPaint.rgb * 1.75, smoothstep(0.05, 0.90, tone_)); col *= (0.72 + 0.45 * barb) * mix(1.0, 0.45 + 0.85 * sc, wing); col = mix(col, vec3(0.03, 0.035, 0.06), 0.8 * smoothstep(0.012, 0.004, abs(vO.x)) * step(vO.y, 0.86) * step(0.60, tone_) * smoothstep(0.45, 0.62, noise(vec2(vO.y * 70.0, 1.0)))); coat = 0.22; h = 0.0003 * sc * wing;
`;
const INK = {
  day: { SPRAY: '#67a552', SHEET: '#e4d3a8', INK0: '#a03a26', INK1: '#4d7350', INK2: '#c4963f', LEAFY: '#41693c', FRIEZE: '#23402f', FIELD: '#fbf6e8', FOOTING: '#1f3d2d', BORDER0: '#23402f', BORDER1: '#d9c79c', COURTWALL: '#cf9f64', TILES: '#a8522f', VINE: '#4c7a34' },
  night: { SPRAY: '#3a8a66', SHEET: '#d2b888', INK0: '#c4863c', INK1: '#4f8a78', INK2: '#c9964a', LEAFY: '#3f8068', FRIEZE: '#101c26', FIELD: '#c4d6cc', FOOTING: '#2a1a16', BORDER0: '#1c1418', BORDER1: '#8a5a30', COURTWALL: '#2c2c56', TILES: '#23204a', VINE: '#1a3f42' },
};
function painted(day) {
  const own = pictures(day);
  return { head: own.head, kinds: KINDS + own.kinds, inks: { ...own.inks, ...INK[day ? 'day' : 'night'] }, words: { ...own.words, NIGHTLY: String(!day), SHEER: day ? '0.10' : '0.03', GEM: day ? '0.62' : '1.05' } };
}

// As smithy.js has them. The three: the window on the light court; the lamps; the door.
export const LOOK = {
  day: {
    tint: [['#fff0d2', 1], ['#ffc684', 1], ['#d6e2f0', 1]], gain: [2.5, 2.3, 1.9], leaf: 1.1, deeper: 0.40, pictures: painted(true), photos, hearth: false,
    sources: [{ at: [12.2, 2.0, MID], size: 0.9, tint: ['#fff0d2', 1] }, { at: [7.75, 2.46, MID], size: 0.3, tint: ['#ffc684', 1] }, { at: [4.9, 1.6, MID], size: 1.1, tint: ['#d6e2f0', 1] }, { at: [7.3, 2.40, 108.5], size: 0.12, tint: ['#ffc070', 1], strength: 0.12 }, { at: [7.25, 2.40, 112.05], size: 0.12, tint: ['#ffc070', 1], strength: 0.12 }],
    ambient: ['#b7ab92', 0.13], fire: [12.3, 1.9, MID, 0], outside: ['#c9dcea', 1.0], louvre: [7.75, 2.4, MID, 1.5], lid: 3.6, trodden: [7.4, MID], dado: ['#1f3d2d', 1], band: ['#c4963f', 1], tub: [8.75, MID], extra: ['#ffd9a0'], shown: 1,
  },
  night: {
    tint: [['#7f92f4', 1], ['#ffb667', 1], ['#7f8cf0', 1]], gain: [1.9, 2.9, 1.6], leaf: 0.8, deeper: 0.40, pictures: painted(false), photos, hearth: false,
    sources: [{ at: [12.2, 2.2, MID], size: 0.8, tint: ['#7f92f4', 1] }, { at: [7.75, 2.40, MID], size: 0.28, tint: ['#ffb667', 1] }, { at: [4.9, 1.6, MID], size: 1.0, tint: ['#7f8cf0', 1] }, { at: [7.3, 2.40, 108.5], size: 0.12, tint: ['#ffb060', 1], strength: 0.12 }, { at: [7.25, 2.40, 112.05], size: 0.12, tint: ['#ffb060', 1], strength: 0.12 }],
    ambient: ['#566a86', 0.095], fire: [12.3, 1.9, MID, 0], outside: ['#1d2358', 0.8], louvre: [7.75, 2.4, MID, 1.8], lid: 3.6, trodden: [7.4, MID], dado: ['#2a1a16', 1], band: ['#c08a3e', 1], tub: [8.75, MID], extra: ['#ffc070'], shown: 1,
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b

// The machine's three parts: what its page may say of each, and what is so. The flag's two names are the project's own demo (projects.js, evergreen's first picture).
const PARTS = [
  { says: ['The flag is --retry.', 'The flag is --attempts.'], so: ['the flag says --retry', 'the flag says --attempts'], next: 'Rename its flag' },
  { says: ['The file is in the top hole.', 'The file is in the bottom hole.'], so: ['the file is in the top hole', 'the file is in the bottom hole'], next: 'Move its file' },
  { says: ['It returns a blue cube.', 'It returns an amber ball.'], so: ['it returns a blue cube', 'it returns an amber ball'], next: 'Change what it returns' },
];
const FLAGS = ['--retry', '--attempts'];
// Charges against a page. line: what in the code proves it; none, and it is dropped, for the reason given.
const CHARGES = [
  { claim: 'The wording is clumsy.', why: 'Style. It doesn’t nag.' },
  { claim: 'It still says --retry.', line: 'cli.py:12 defines --attempts' },
  { claim: 'This page is old.', why: 'Age is a weak proxy.' },
  { claim: 'It says “4 signals”.', line: 'The code has 6.' },
  { claim: 'The code does more than it says.', why: 'Undocumented, not a lie.' },
  { claim: 'It says “two gates”.', line: 'There were three.' },
];
const RUNGS = [['A file that’s gone', 'grep for it'], ['A flag that no longer exists', 'grep the code'], ['A snippet that’s drifted', 'read both, compare'], ['Does the prose still tell the truth?', 'only when the cheap checks pass']];
const CLAIMS = [
  { claim: 'It names a file.', stop: 0, found: 'The file is gone.' },
  { claim: 'It shows a flag.', stop: 1, found: 'No code has it.' },
  { claim: 'It shows a snippet.', stop: 2, found: 'The source has drifted.' },
  { claim: '“Retries three times.”', stop: 3, found: 'It fails its own test.' },
  { claim: 'It is still true.', stop: 4, found: 'All four pass. Silence.' },
];
const STEPS = [0.74, 1.23, 1.72, 2.21];                               // tenement.py STEPS
const SLANT = { italic: true };
const STRONG = { weight: 600 };
const INKED = '#33201a';
const RED = '#98241a';

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE, rig } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const extra = uniforms.uExtra.value;
  const V = (a) => new THREE.Vector3(...a);
  const up3 = ([x, y, z]) => [x, y + G, z];
  const it = (id) => plan.things.find((q) => q.id === id);
  const done = (state.done ??= {});

  // ---- what is written ----

  const face = (g, px, o) => { g.font = rig.font('serif', px, o); };
  const mono = (g, px) => { g.font = '600 ' + px + 'px ui-monospace, "SF Mono", Menlo, Consolas, monospace'; };
  const fit = (g, text, px, wide, o) => face(g, rig.fitPx(g, text, wide, px, 'serif', o), o);
  function wrapped(g, text, x, y, wide, lead) {
    let line = '';
    for (const word of text.split(' ')) {
      if (line && g.measureText(line + ' ' + word).width > wide) { g.fillText(line, x, y); y += lead; line = word; } else line = line ? line + ' ' + word : word;
    }
    g.fillText(line, x, y);
    return y + lead;
  }
  // The same, with what is typed (a flag, a file and its line) in a fixed hand among it. px: how high; left: from x, else about it.
  function typed(g, text, x, y, wide, lead, px, o, left = false) {
    const set_ = (w) => (/^(--|cli)/.test(w) ? mono(g, px * 0.80) : face(g, px, o));
    const words = text.split(' ').map((w) => { set_(w); return [w, g.measureText(w).width]; });
    face(g, px, o);
    const gap = g.measureText(' ').width;
    const lines = [[]];
    let long = 0;
    for (const w of words) { if (long && long + gap + w[1] > wide) { lines.push([]); long = 0; } lines.at(-1).push(w); long += w[1] + (long ? gap : 0); }
    g.textAlign = 'left';
    let most = 0;
    for (const row of lines) {
      const all = row.reduce((n, w) => n + w[1], gap * (row.length - 1));
      most = Math.max(most, all);
      let at = left ? x : x - all / 2;
      for (const [w, n] of row) { set_(w); g.fillText(w, at, y); at += n + gap; }
      y += lead;
    }
    return { y, wide: most };
  }
  const PALE = day ? '#ead9ae' : '#e6c894';                           // on what is dark
  // Something written at a spot [x, y, z, right, up] of the room; on a part that moves it goes with that part.
  function written(at, w, h, draw, px, on = null, bright = 1) {
    const mesh = paper(ctx, up3(at.slice(0, 3)), at.slice(3, 6), at.slice(6, 9), w, h, draw, px);
    if (bright !== 1) mesh.material.color.copy(rig.color('#ffffff', bright));
    if (on) { mesh.position.sub(on.position); on.add(mesh); } else group.add(mesh);
    mesh.userData.write = (fn) => rig.redraw(mesh.material.map, (g, W, H) => { g.clearRect(0, 0, W, H); fn(g, W, H); });
    return mesh;
  }
  // What is said once and stays where it is goes on one sheet, and is drawn in one go (posted(), below).
  const bills = [];
  const post = (at, w, h, draw, px) => bills.push({ at, w, h, draw, W: Math.round(w * px), H: Math.round(h * px) });
  function posted() {
    const wide = 2048;
    let [x, y, tall] = [0, 0, 0];
    for (const b of [...bills].sort((p, q) => q.H - p.H)) {
      if (x + b.W + 4 > wide) { x = 0; y += tall + 4; tall = 0; }
      Object.assign(b, { x, y });
      x += b.W + 4;
      tall = Math.max(tall, b.H);
    }
    const high = y + tall;
    const map = rig.canvasTex(wide, high, (g) => bills.forEach((b) => { g.save(); g.translate(b.x, b.y); g.beginPath(); g.rect(0, 0, b.W, b.H); g.clip(); b.draw(g, b.W, b.H); g.restore(); }));
    const [P, U, I] = [[], [], []];
    bills.forEach((b, i) => {
      const [o, u, v] = [V(up3(b.at.slice(0, 3))), V(b.at.slice(3, 6)), V(b.at.slice(6, 9))];
      for (const [a, c] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
        const q = o.clone().addScaledVector(u, (a - 0.5) * b.w).addScaledVector(v, (c - 0.5) * b.h);
        P.push(q.x, q.y, q.z);
        U.push((b.x + a * b.W) / wide, 1 - (b.y + (1 - c) * b.H) / high);
      }
      I.push(...[0, 1, 2, 0, 2, 3].map((k) => i * 4 + k));
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
    g.setIndex(I);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
    m.renderOrder = 2;
    group.add(m);
  }
  const home = new Map(Object.values(parts).map((m) => [m, m.position.clone()]));
  const plate = (text, px = 0.66) => (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#2a1608'; fit(g, text, H * px, W * 0.94, STRONG); g.fillText(text, W / 2, H * 0.54); };
  post(spots.code, 0.20, 0.034, plate('THE CODE'), 3600);
  post(spots.doc, 0.145, 0.026, plate('THE PAGE'), 3600);
  ['top', 'middle', 'bottom'].forEach((_, k) => post(spots['hole' + k], 0.036, 0.0095, plate(['I', 'II', 'III'][k], 0.95), 5200));
  written(spots.label, 0.086, 0.044, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = INKED; mono(g, H * 0.52); g.fillText('file', W / 2, H * 0.66); }, 3600, parts.file);

  // ---- the machine, and its page ----

  const m_ = (state.machine ??= { so: [0, 0, 0], page: [0, 0, 0], step: 0 });
  // The flag has a name on either side.
  const flagAt = home.get(parts.flag);
  const [pu, pv, pn] = [spots.page.slice(3, 6), spots.page.slice(6, 9), spots.page.slice(9, 12)].map(V);
  const [mu, mv] = [spots.code.slice(3, 6), spots.code.slice(6, 9)].map(V);
  const mn = mu.clone().cross(mv);
  const onFlag = (name, back) => {
    const mesh = paper(ctx, [0, 0, 0], mu.toArray(), mv.clone().multiplyScalar(back ? -1 : 1).toArray(), 0.186, 0.080, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = back ? RED : '#1f3f74'; mono(g, H * (name.length > 8 ? 0.36 : 0.44)); g.fillText(name, W / 2, H * 0.62); }, 3200);
    mesh.position.copy(mn).multiplyScalar(back ? -0.0040 : 0.0040);
    parts.flag.add(mesh);
    return mesh;
  };
  const names = [onFlag(FLAGS[0], false), onFlag(FLAGS[1], true)];
  const on = (x, y, off) => V(up3(spots.page.slice(0, 3))).addScaledVector(pu, x).addScaledVector(pv, y).addScaledVector(pn, off);
  post([...on(0, 0, 0.0006).sub(V([0, G, 0])).toArray(), ...pu.toArray(), ...pv.toArray()], 0.530, 0.668, (g, W, H) => {
    g.textAlign = 'left'; g.fillStyle = RED; face(g, H * 0.072, SLANT); g.fillText('How it works', W * 0.055, H * 0.105); g.fillRect(W * 0.055, H * 0.135, W * 0.89, H * 0.0036);
    g.setLineDash([W * 0.016, W * 0.012]); g.strokeStyle = 'rgba(120,60,40,0.55)'; g.lineWidth = W * 0.0035;
    for (let k = 0; k < 3; k += 1) g.strokeRect(W * 0.050, H * (0.185 + 0.172 * k), W * 0.90, H * 0.140);      // where a line was
    g.setLineDash([]); g.fillStyle = INKED; face(g, H * 0.056); g.fillText('It stands on four feet.', W * 0.075, H * 0.790);
    g.fillStyle = RED; face(g, H * 0.037, SLANT); g.fillText('Code is truth. The page is the claim under test.', W * 0.055, H * 0.945);
  }, 1500);
  const [SW, SH] = [0.482, 0.098];
  const strips = PARTS.map((_, k) => {
    const mesh = paper(ctx, [0, 0, 0], pu.toArray(), pv.toArray(), SW, SH, () => {}, 2100);
    mesh.material.side = 2;                                           // three's DoubleSide
    mesh.material.color.copy(day ? rig.color('#ffffff', 1.30) : rig.color('#ffd4b0', 1.22));
    mesh.renderOrder = 3 + k;
    mesh.userData.flat = mesh.quaternion.clone();
    group.add(mesh);
    return mesh;
  });
  const red = new THREE.MeshBasicMaterial({ color: rig.color('#c22a1c', day ? 0.75 : 0.85) });
  const line = () => { const l = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), red); l.visible = false; group.add(l); return l; };
  const X = V([1, 0, 0]);
  const between = (l, a, b, thick = 0.0022) => { const way = b.clone().sub(a); const long = way.length(); l.position.copy(a).addScaledVector(way, 0.5); l.scale.set(Math.max(long, 1e-4), thick, thick); l.quaternion.setFromUnitVectors(X, way.multiplyScalar(1 / Math.max(long, 1e-6))); };
  const threads = strips.map(line);
  const inkStrip = (g, W, H, k) => {
    const false_ = m_.page[k] !== m_.so[k];
    g.beginPath(); g.moveTo(0, H * 0.04); for (let i = 0; i <= 24; i += 1) g.lineTo((W * i) / 24, H * (0.03 + 0.030 * Math.abs(Math.sin(i * 2.3 + k)))); for (let i = 24; i >= 0; i -= 1) g.lineTo((W * i) / 24, H * (0.97 - 0.035 * Math.abs(Math.sin(i * 1.7 + 2 * k)))); g.closePath();
    g.fillStyle = false_ ? '#fff0cc' : '#f4e4c0'; g.fill();
    if (false_) { g.strokeStyle = RED; g.lineWidth = H * 0.045; g.stroke(); }
    g.fillStyle = INKED; const { wide } = typed(g, PARTS[k].says[m_.page[k]], W * 0.035, H * (false_ ? 0.42 : 0.65), W * 2, 0, H * (false_ ? 0.37 : 0.48), {}, true);
    if (false_) { g.fillStyle = RED; g.fillRect(W * 0.03, H * 0.29, wide + W * 0.01, H * 0.030); typed(g, 'No: ' + PARTS[k].so[m_.so[k]], W * 0.035, H * 0.84, W * 2, 0, H * 0.34, STRONG, true); }
  };
  const sayStrip = (k) => rig.redraw(strips[k].material.map, (g, W, H) => { g.clearRect(0, 0, W, H); inkStrip(g, W, H, k); });
  strips.forEach((_, k) => sayStrip(k));
  // The lines that are true lie still, and are one sheet: one draw, not three.
  const STEP = 0.668 * 0.172;
  const whole = paper(ctx, on(0, 0.334 - 0.668 * 0.427, 0.0014).toArray(), pu.toArray(), pv.toArray(), SW, SH + 2 * STEP, () => {}, 2100);
  whole.material.color.copy(strips[0].material.color);
  whole.renderOrder = 3;
  group.add(whole);
  const sayWhole = () => rig.redraw(whole.material.map, (g, W, H) => { g.clearRect(0, 0, W, H); const h = (H * SH) / (SH + 2 * STEP); for (let k = 0; k < 3; k += 1) if (calm.split(',')[k].startsWith('true')) { g.save(); g.translate(0, ((H - h) * k) / 2); inkStrip(g, W, h, k); g.restore(); } });
  let calm = null;
  const stripAt = (k) => [0, 0.334 - 0.668 * (0.255 + 0.172 * k)];
  const holes = [home.get(parts.file).y, home.get(parts.file).y - 0.284];

  // ---- the charges ----

  const c_ = (state.trial ??= { next: 0, flagged: 0, dropped: 0 });
  post(spots.trialhead, 1.62, 0.150, (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#ffeec2'; face(g, H * 0.74, STRONG); g.fillText('Prove it or drop it', W / 2, H * 0.54); }, 900);
  const tally = written(spots.tally, 0.66, 0.110, () => {}, 1100);
  const sayTally = () => tally.userData.write((g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = PALE; face(g, H * 0.58); g.fillText('proved ' + c_.flagged + '   ·   dropped ' + c_.dropped, W / 2, H * 0.55); });
  sayTally();
  const cite = written(spots.cite, 0.48, 0.28, () => {}, 1300);
  const sayCite = (q) => cite.userData.write((g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = day ? '#d9d2c2' : '#d6cab8';
    if (!q) { face(g, H * 0.17, SLANT); g.fillText('Which line', W / 2, H * 0.42); g.fillText('makes it false?', W / 2, H * 0.64); return; }
    g.fillStyle = q.line ? '#9fd08a' : '#e2836c'; face(g, H * 0.20, STRONG); g.fillText(q.line ? 'Proved' : 'No line', W / 2, H * 0.32);
    g.fillStyle = day ? '#e4ddcc' : '#e0d4c0'; typed(g, q.line ?? q.why, W / 2, H * 0.57, W * 0.92, H * 0.175, H * 0.15);
  });
  sayCite(null);
  post(spots.waiting, 0.26, 0.30, (g, W, H) => { g.textAlign = 'left'; g.fillStyle = INKED; for (let i = 0; i < 7; i += 1) { g.globalAlpha = 0.55; g.fillRect(W * 0.08, H * (0.16 + 0.10 * i), W * (0.62 + 0.22 * Math.abs(Math.sin(i * 2.1))), H * 0.014); } }, 700);
  const charge = parts.charge;
  const bill = paper(ctx, [0, -0.20, 0.0165], [1, 0, 0], [0, 1, 0], 0.300, 0.360, () => {}, 1900);
  charge.add(bill);
  const sayCharge = (q) => rig.redraw(bill.material.map, (g, W, H) => {
    g.clearRect(0, 0, W, H); g.textAlign = 'center'; g.fillStyle = RED; face(g, H * 0.095, SLANT); g.fillText('Against the page', W / 2, H * 0.16); g.fillRect(W * 0.16, H * 0.205, W * 0.68, H * 0.006);
    g.fillStyle = INKED; typed(g, q.claim, W / 2, H * 0.40, W * 0.88, H * 0.155, H * 0.135, STRONG);
  });
  sayCharge(CHARGES[c_.next % CHARGES.length]);
  const thread = line();
  post([7.3 - 0.36, 1.20, spots.tally[2], 1, 0, 0, 0, 1, 0], 0.98, 0.26, (g, W, H) => { g.textAlign = 'left'; g.fillStyle = day ? '#a9c79c' : '#8fbca4'; face(g, H * 0.27, SLANT); g.fillText('A finding points at the line', 0, H * 0.27); g.fillText('that makes the page false.', 0, H * 0.57); g.fillText('No line, no finding.', 0, H * 0.87); }, 900);
  post(spots.draft, 0.185, 0.112, (g, W, H) => { g.textAlign = 'left'; g.fillStyle = INKED; face(g, H * 0.17, SLANT); g.fillText('That’s how a page lies:', W * 0.05, H * 0.25); g.fillText('not by being wrong', W * 0.05, H * 0.46); g.fillText('when written, but', W * 0.05, H * 0.67); g.fillText('by being left behind.', W * 0.05, H * 0.88); }, 2600);
  // A lit glass has a little of its light round it.
  const round = rig.canvasTex(96, 96, (g, W) => { const r = W / 2; const f = g.createRadialGradient(r, r, 0, r, r, r); f.addColorStop(0, 'rgba(255,255,255,1)'); f.addColorStop(0.25, 'rgba(255,255,255,0.42)'); f.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = f; g.fillRect(0, 0, W, W); });
  function halo(at, size, css, k, off = 0.035) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: round, color: rig.color(css, k), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    m.position.set(at.x, at.y, at.z + off);
    m.renderOrder = 5;
    group.add(m);
    return m;
  }

  // ---- the ladder ----

  const l_ = (state.ladder ??= { at: -1 });
  const [LX, LZ] = [spots.pulley[0], spots.pulley[2]];
  post(spots.ladderhead, 0.86, 0.13, (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#2c1408'; face(g, H * 0.62, STRONG); g.fillText('Cheapest rung first', W / 2, H * 0.52); }, 1000);
  RUNGS.forEach(([name, how], k) => post(spots['rung' + k], 0.72, 0.29, (g, W, H) => {
    g.textAlign = 'left'; g.fillStyle = day ? '#e9c878' : '#e2b45c'; face(g, H * 0.50, STRONG); g.fillText(String(k + 1), W * 0.02, H * 0.66);
    g.fillStyle = PALE; face(g, H * 0.215); const y = wrapped(g, name, W * 0.17, H * (name.length > 24 ? 0.29 : 0.40), W * 0.82, H * 0.245);
    g.fillStyle = day ? '#a8bd98' : '#8fb8a4'; face(g, H * 0.175, SLANT); g.fillText(how, W * 0.17, Math.max(y + H * 0.02, H * 0.72));
  }, 1000));
  const card = paper(ctx, [0, -0.152, 0.0065], [1, 0, 0], [0, 1, 0], 0.340, 0.205, () => {}, 1900);
  parts.lantern.add(card);
  const cord = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: rig.color(day ? '#8a7048' : '#6a5030', 0.5) }));
  group.add(cord);
  const sayClaim = (q, found) => rig.redraw(card.material.map, (g, W, H) => {
    g.clearRect(0, 0, W, H); g.textAlign = 'center';
    g.fillStyle = INKED; fit(g, q ? q.claim : 'A claim', H * 0.23, W * 0.92, STRONG); g.fillText(q ? q.claim : 'A claim', W / 2, H * (found ? 0.36 : 0.58));
    if (found) { g.fillStyle = q.stop > 3 ? '#2f6a34' : RED; fit(g, q.found, H * 0.20, W * 0.92, SLANT); g.fillText(q.found, W / 2, H * 0.74); }
  });
  sayClaim(CLAIMS[l_.at], l_.at >= 0);

  const halos = [0, 1, 2, 3].map((k) => [halo(home.get(parts['glass' + k]), 0.30, '#46e07c', day ? 0.75 : 0.9), halo(home.get(parts['stop' + k]), 0.36, '#ff4a34', day ? 0.95 : 1.1)]);
  const wick = halo(home.get(parts.lantern), 0.46, '#ffb450', day ? 0.55 : 0.8);

  // ---- the judge ----

  post(spots.scorehead, 1.30, 0.110, (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#ffeec2'; face(g, H * 0.76, STRONG); g.fillText('The honest numbers', W / 2, H * 0.55); }, 900);
  const orb = (at, number, name) => written(at, 0.434, 0.434, (g, W) => {
    const r = W / 2; const f = g.createRadialGradient(r, r * 1.1, 0, r, r, r * 0.99);
    f.addColorStop(0, '#fff0b4'); f.addColorStop(0.55, '#f5bd52'); f.addColorStop(0.92, '#a85a18'); f.addColorStop(1, '#5a2c0c');
    g.fillStyle = f; g.beginPath(); g.arc(r, r, r * 0.985, 0, 7); g.fill();
    g.textAlign = 'center'; g.fillStyle = '#2c1206'; face(g, W * 0.36, STRONG); g.fillText(number, r, r * 1.16); face(g, W * 0.115); g.fillText(name, r, r * 1.50);
  }, 1100);
  const orbs = [orb(spots.recall, '0.89', 'recall'), orb(spots.specific, '0.95', 'specificity')];
  const notice = written(spots.notice, 1.16, 0.265, () => {}, 1000);
  const sayNotice = (after) => notice.userData.write((g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = after ? RED : INKED; face(g, H * 0.25, STRONG); g.fillText(after ? 'Invalid. The answer key was in the ID.' : '332 pairs, a page and its code each.', W / 2, H * 0.40);
    g.fillStyle = INKED; face(g, H * 0.20); g.fillText(after ? 'Clean numbers, clean ID: honestly mid.' : 'The judge is shown both, and the pair’s ID.', W / 2, H * 0.76);
  });
  sayNotice(!!done['tenement-tags']);
  const tags = [0, 1, 2, 3, 4, 5].map((k) => {
    const at = spots['tag' + k];
    const part = parts['tag' + k];
    const [u, v] = [V(at.slice(3, 6)), V(at.slice(6, 9))];
    const n = u.clone().cross(v);
    const put = (draw) => { const p = paper(ctx, [0, 0, 0], u.toArray(), v.toArray(), 0.330, 0.146, draw, 2000); p.position.copy(n).multiplyScalar(0.0046).addScaledVector(u, 0.012); part.add(p); return p; };
    const ask = put((g, W, H) => {                                     // a page and its code, no two alike, and what is asked of every pair
      const r = (n) => { const x = Math.sin((k + 1) * 12.99 + n * 78.23) * 43758.55; return x - Math.floor(x); };
      g.fillStyle = INKED; g.globalAlpha = 0.72;
      for (const [x0, code] of [[0.13, false], [0.57, true]]) {
        g.strokeStyle = INKED; g.lineWidth = H * 0.012; g.strokeRect(W * x0, H * 0.09, W * 0.37, H * 0.56);
        g.fillStyle = code ? '#1f5a34' : RED; g.fillRect(W * (x0 + 0.025), H * 0.145, W * (0.10 + 0.13 * r(code ? 1 : 2)), H * 0.042);
        for (let i = 0; i < 6; i += 1) {
          const [dent, long] = code ? [0.03 * Math.floor(3 * r(10 + i)), 0.07 + 0.17 * r(20 + i)] : [0, i === 2 + (k % 3) ? 0.11 : 0.27 + 0.05 * r(30 + i)];
          g.fillStyle = INKED; g.globalAlpha = 0.5; g.fillRect(W * (x0 + 0.025 + dent), H * (0.235 + 0.064 * i), W * long, H * 0.022);
        }
        g.globalAlpha = 0.72;
      }
      g.globalAlpha = 1; g.textAlign = 'center'; g.fillStyle = INKED; face(g, H * 0.195); g.fillText('Does it still tell the truth?', W * 0.535, H * 0.87);
    });
    const key = put((g, W, H) => { g.textAlign = 'center'; const old = k % 2 === 0; g.fillStyle = INKED; if (k === 0) { mono(g, H * 0.105); g.fillText('Textualize/rich/Console.pager#240', W * 0.53, H * 0.28); } else { face(g, H * 0.19, SLANT); g.fillText('the pair’s ID ends in', W * 0.53, H * 0.30); } g.fillStyle = old ? RED : '#1f5a34'; mono(g, H * 0.46); g.fillText(old ? '-old' : '-new', W * 0.53, H * 0.80); });
    return { part, u, n, ask, key };
  });

  // ---- the scanner ----

  const scanhead = written(spots.scanhead, 0.53, 0.105, () => {}, 1500);
  const sayScan = (gone) => scanhead.userData.write((g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = PALE; if (gone) { face(g, H * 0.46, SLANT); g.fillText('deleted the same day', W / 2, H * 0.54); } else { mono(g, H * 0.36); g.fillText('evergreen-scan', W / 2, H * 0.33); face(g, H * 0.34); g.fillText('679 lines', W / 2, H * 0.76); } });
  sayScan(!!done['tenement-scanner']);
  {                                                                   // what the six dials read
    const [a, b] = [V(spots.dial0.slice(0, 3)), V(spots.dial5.slice(0, 3))];
    const [w, h] = [0.1635 * 3, 0.232 + 0.040];
    written([...a.clone().add(b).multiplyScalar(0.5).toArray(), ...spots.dial0.slice(3)], w, h, (g, W, H) => ['parsers', 'coverage', 'freshness', 'manifests', 'audit log', 'badges'].forEach((word, k) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#f0d9a4'; face(g, W * 0.052, STRONG); g.fillText(word, W * ((k % 3) + 0.5) / 3, k < 3 ? H * 0.074 : H * 0.926); }), 2000, parts.engine);
  }
  // Where it stood for a day the board has kept its colour, and the screws have left their holes.
  const ghost = written(spots.ghost, 1.64, 0.94, (g, W, H) => {
    const [X_, Y_] = [(x) => W * (0.5 + x / 1.64), (y) => H * (0.5 - (y - 1.42) / 0.94)];
    const m = W / 1.64;
    g.fillStyle = day ? 'rgba(206,232,190,0.17)' : 'rgba(170,214,190,0.13)'; g.strokeStyle = day ? 'rgba(20,34,20,0.30)' : 'rgba(6,12,14,0.42)'; g.lineWidth = m * 0.004;
    const shape = (draw) => { g.beginPath(); draw(); g.fill(); g.stroke(); };
    const path = (...at) => at.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](X_(x), Y_(y)));
    shape(() => path([-0.655, 0.97], [-0.655, 1.36], [-0.625, 1.44], [-0.565, 1.50], [-0.565, 1.585], [-0.545, 1.635], [-0.46, 1.70], [-0.302, 1.69], [-0.302, 1.655], [-0.45, 1.655], [-0.50, 1.60], [-0.475, 1.50], [-0.415, 1.44], [-0.385, 1.36], [-0.385, 0.97]));
    shape(() => path([-0.300, 0.97], [-0.300, 1.872], [0.215, 1.872], [0.215, 0.97]));
    shape(() => g.arc(X_(0.480), Y_(1.165), m * 0.150, 0, 6.2832));
    shape(() => path([0.222, 1.385], [0.222, 1.418], [0.275, 1.418], [0.275, 1.55], [0.212, 1.69], [0.752, 1.69], [0.700, 1.55], [0.700, 1.418], [0.725, 1.418], [0.725, 1.385]));
    g.fillStyle = 'rgba(8,10,8,0.75)';
    for (const [x, y] of [[-0.60, 1.02], [-0.44, 1.02], [-0.60, 1.33], [-0.44, 1.33], [0.33, 1.05], [0.68, 1.05], [0.33, 1.40], [0.68, 1.40], [0.48, 1.165]]) { g.beginPath(); g.arc(X_(x), Y_(y), m * 0.0062, 0, 6.2832); g.fill(); }
  }, 620);
  post(spots.slip, 0.48, 0.67, (g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = RED; face(g, H * 0.092, SLANT); g.fillText('evergreen', W / 2, H * 0.19); g.fillRect(W * 0.2, H * 0.225, W * 0.6, H * 0.004);
    g.fillStyle = INKED; face(g, H * 0.170, STRONG); g.fillText('213', W / 2, H * 0.42); face(g, H * 0.066); g.fillText('lines of bash,', W / 2, H * 0.52); g.fillText('and a prompt', W / 2, H * 0.60);
    g.fillStyle = RED; face(g, H * 0.055, SLANT); g.fillText('The model is the engine.', W / 2, H * 0.76); g.fillStyle = '#6a5038'; face(g, H * 0.048); g.fillText('238 in, 2,189 out', W / 2, H * 0.88);
  }, 1100);
  ['Copied', 'Checked'].forEach((word, k) => post(spots['case' + k], 0.62, 0.068, (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = PALE; face(g, H * 0.80, STRONG); g.fillText(word, W / 2, H * 0.55); }, 900));

  // ---- what is real and old: as a museum's label has them ----

  post(spots.name, 0.236, 0.130, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = day ? '#8a2418' : '#5e1a1c'; fit(g, 'CHRYSIPPOS', H * 0.40, W * 0.98, STRONG); g.fillText('CHRYSIPPOS', W / 2, H * 0.34); g.fillStyle = day ? '#4a3a2c' : '#2e2230'; face(g, H * 0.185, SLANT); g.fillText('Greek philosopher', W / 2, H * 0.64); g.fillText('about 280–207 BC', W / 2, H * 0.88); }, 1800);
  post(spots.weighhead, 0.86, 0.070, (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#ffeec2'; face(g, H * 0.78, STRONG); g.fillText('The weighing of the heart', W / 2, H * 0.54); }, 1100);
  post(spots.weighfoot, 0.80, 0.042, (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = PALE; face(g, H * 0.76, SLANT); g.fillText('Papyrus of Nauny, chantress of Amun, about 1050 BC', W / 2, H * 0.52); }, 1500);

  posted();

  // ---- what is in the air ----

  // After hours, round each small glass in the fir, some of its light: one draw for them all, each breathing by itself. The last is the star's.
  function lamps(at) {
    const n = at.length / 3;
    const g = many(THREE, { position: [[-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3], index: [0, 1, 2, 0, 2, 3] }, n, [['aFoot', Float32Array.from(at, (v, i) => (i % 3 === 1 ? v + G : v)), 3], ['aSeed', Float32Array.from({ length: n }, (_, i) => (i === n - 1 ? 8 : i % 4) + ((i * 0.618) % 1)), 1]]);
    const uniforms_ = { uTime: { value: 0 } };
    const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
      uniforms: uniforms_, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: 'attribute vec3 aFoot; attribute float aSeed; varying vec2 vS; varying float vSeed; void main() { vec4 w = viewMatrix * modelMatrix * vec4(aFoot, 1.0); w.xy += position.xy * (aSeed > 7.0 ? 0.24 : 0.085); w.z += 0.03; vS = position.xy; vSeed = aSeed; gl_Position = projectionMatrix * w; }',
      fragmentShader: 'uniform float uTime; varying vec2 vS; varying float vSeed; void main() { float r = length(vS); float k = floor(vSeed); vec3 c = k == 1.0 ? vec3(1.0, 0.16, 0.10) : k == 3.0 ? vec3(0.16, 0.42, 1.0) : vec3(1.0, 0.62, 0.20); float up = 0.75 + 0.25 * sin(uTime * (0.8 + fract(vSeed)) + fract(vSeed) * 40.0); gl_FragColor = vec4(c * up * (0.55 * exp(-r * r * 9.0) + 0.9 * exp(-r * r * 90.0)) * smoothstep(1.0, 0.7, r), 1.0);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }',
    }));
    mesh.frustumCulled = false;
    mesh.renderOrder = 6;
    return { mesh, uniforms: uniforms_ };
  }

  const beam = shaft(ctx, { corner: [12.15, 1.0 + G, MID - 0.66], u: [0, 0, 1.32], v: [0, 1.95, 0], ...(day ? { way: [-0.88, -0.462, 0.11], long: 3.4, tint: [1.0, 0.92, 0.74], strength: 0.10 } : { way: [-0.86, -0.50, 0.10], long: 2.6, tint: [0.40, 0.46, 1.0], strength: 0.045 }) });
  const lit = wicks(ctx, spots.flames, G, 0.060);
  const dust = steam(ctx, 34, { size: 0.42, life: 2.6, tint: day ? [0.80, 0.74, 0.64] : [0.62, 0.54, 0.56], strength: 0.10 });
  const motes = sparks(ctx, 30, { size: day ? 0.007 : 0.013, life: 9, drift: true, fall: 0, tint: day ? [1.0, 0.92, 0.70] : [0.75, 1.0, 0.45] });
  motes.uniforms.uAt.value.set(10.3, 1.2 + G, MID); motes.uniforms.uWay.value.set(0, 0.10, 0); motes.uniforms.uSpread.value = 1.9; motes.uniforms.uUp.value = day ? 0.45 : 0.5;
  const fir = spots.firlights ? lamps([...spots.firlights, ...spots.star]) : null;
  const air = [beam, lit, dust, motes, ...(fir ? [fir] : [])];
  group.add(...air.map((a) => a.mesh));

  // ---- what moves ----

  const now = { machine: -99, trial: -99, claim: -99, tags: -99, pull: -99, part: -1, from: l_.y ?? null };
  let clock = 0;
  const near = { at: V([8.6, 1.3 + G, MID]), much: 0 };
  const shine = (x, y, z, much) => { if (much > near.much) { near.much = much; near.at.set(x, y, z); } };

  function machine(t, time) {
    const live = now.machine > 0 && t < 3;
    const k = now.part;                                               // which part went last; 3: the page was mended
    const go = live ? span(t, 0.10, 0.90) : 1;
    const turn = (i) => (k === i ? (m_.so[i] ? go : 1 - go) : m_.so[i]);      // 0 as it first was, 1 as it is after it has changed
    parts.flag.quaternion.setFromAxisAngle(mu, -Math.PI * turn(0));
    names.forEach((mesh, i) => { mesh.visible = i === (turn(0) < 0.5 ? 0 : 1); });
    const f = turn(1);
    const out = k === 1 && live ? Math.sin(Math.PI * Math.min(1, t / 0.95)) ** 0.7 : 0;
    parts.file.position.copy(home.get(parts.file)).addScaledVector(mn, 0.205 * out);
    parts.file.position.y = holes[0] + (holes[1] - holes[0]) * (k === 1 && live ? (m_.so[1] ? span(t, 0.30, 0.70) : 1 - span(t, 0.30, 0.70)) : f);
    [[parts.cube, 0], [parts.orb, 1]].forEach(([it_, i]) => {
      const here = m_.so[2] === i;
      const s = k === 2 && live ? (here ? span(t, 0.42, 0.60) : 1 - span(t, 0.05, 0.35)) : here ? 1 : 0;
      it_.visible = s > 0.01;
      it_.scale.setScalar(Math.max(0.01, s));
      const fall = k === 2 && live && here ? Math.max(0, 1 - ((t - 0.42) / 0.36) ** 2) * step(t < 0.78) : 0;
      it_.position.copy(home.get(it_));
      it_.position.y += 0.215 * fall + (k === 2 && live && here && t > 0.78 ? 0.030 * Math.abs(Math.sin((t - 0.78) * 9)) * Math.exp(-(t - 0.78) * 3.5) : 0);
    });
    const run = time * 0.35 + (live && k < 3 ? 5.5 * span(t, 0, 1.1) : 0);
    parts.gearone.quaternion.setFromAxisAngle(mn, run);
    parts.geartwo.quaternion.setFromAxisAngle(mn, -run * 2 + 0.2);
    parts.crank.quaternion.setFromAxisAngle(mu, live && k < 3 ? 6.2832 * span(t, 0, 0.9) : 0);
    const ends = [flagAt.clone().addScaledVector(mn, 0.012).addScaledVector(mu, 0.09), parts.file.position.clone().addScaledVector(mn, 0.082).addScaledVector(mv, 0.06), home.get(parts.orb).clone().addScaledVector(mn, 0.030)];
    const still = m_.page.map((v, i) => v === m_.so[i] && !(live && k === 3)).join() + m_.page.join();
    if (still !== calm) { calm = still; sayWhole(); }
    whole.visible = still.includes('true');
    strips.forEach((mesh, i) => {
      mesh.visible = !(m_.page[i] === m_.so[i] && !(live && k === 3));
      const off = m_.page[i] !== m_.so[i];
      const s = off ? (k === i && live ? span(t, 0.95, 1.70) : 1) : k === 3 && live ? 1 - span(t, 0.25 + 0.22 * i, 0.85 + 0.22 * i) : 0;
      const [x, y] = stripAt(i);
      mesh.position.copy(on(x + 0.014 * s * (i - 1), y + 0.012 * s, 0.0014 + (0.050 + 0.014 * i) * s + 0.002 * s * Math.sin(time * 1.4 + i * 2)));
      mesh.quaternion.copy(mesh.userData.flat).premultiply(new THREE.Quaternion().setFromAxisAngle(pn, 0.045 * s * (i % 2 ? 1 : -1))).premultiply(new THREE.Quaternion().setFromAxisAngle(pu, -0.14 * s));
      const l = threads[i];
      l.visible = off && s > 0.02;
      if (l.visible) { const a = mesh.position.clone().addScaledVector(pu, -SW / 2 + 0.006); between(l, a, a.clone().lerp(ends[i], s)); }
    });
    if (live && k < 3) shine(8.0, 1.55 + G, MID + 0.35, (day ? 0.05 : 0.09) * span(t, 0.9, 1.5) * (1 - span(t, 2.0, 3.0)));
  }
  const step = (b) => (b ? 1 : 0);

  function trial(t) {
    const live = now.trial > 0 && t < 4.0;
    const q = now.bill;
    const c = parts.carriage;
    const [x0, x1, x2] = [-0.60, 0.05, 0.72];
    let x = x0;
    let [dy, dz, fold, swing, seen, trap, gone] = [0, 0, 0, 0, 1, 0, 0];
    if (live) {
      x = x0 + (x1 - x0) * span(t, 0.05, 0.85);
      swing = 0.22 * Math.sin((t - 0.85) * 9) * Math.exp(-Math.max(0, t - 0.85) * 3) * step(t > 0.80);
      if (t > 0.95 && !now.cited) { now.cited = true; sayCite(q); }
      if (q.line) {
        x += (x2 - x1) * span(t, 1.90, 2.55);
        const s = span(t, 2.55, 3.05);
        dy = -0.93 * s; fold = -1.45 * s; dz = 0.18 * s; seen = t < 3.15 ? 1 : 0;
        x += (x0 - x2) * span(t, 3.10, 3.75);
      } else {
        const f = Math.max(0, t - 1.75);
        swing += t > 1.35 && t < 1.75 ? 0.07 * Math.sin(t * 60) : 0;
        dy = -4.6 * f * f; fold = -0.9 * span(f, 0.44, 0.60); gone = 0.5 * Math.max(0, f - 0.40);      // straight down through the trap, and over once it is under the counter
        seen = dy > -1.42 ? 1 : 0;
        trap = span(t, 1.62, 1.78) - span(t, 2.55, 2.85);
        x += (x0 - x1) * span(t, 2.60, 3.30);
      }
      if (seen === 0 && !now.counted) { now.counted = true; c_[q.line ? 'flagged' : 'dropped'] += 1; sayTally(); }
      if (t > (q.line ? 3.75 : 3.30)) { seen = 1; dy = dz = fold = swing = gone = 0; if (!now.hung) { now.hung = true; sayCharge(CHARGES[c_.next % CHARGES.length]); } }
    }
    c.position.copy(home.get(c)); c.position.x += x;
    const fallen = !live || !q || q.line ? x : t > 1.75 && t < 3.30 ? x1 : x;
    charge.visible = seen > 0;
    charge.position.copy(home.get(charge)); charge.position.x += fallen; charge.position.y += dy + (t > 3.3 || !live ? 0 : 0); charge.position.z += dz;
    charge.rotation.set(fold, gone * 0.35, swing);
    parts.trapone.rotation.z = -1.45 * trap;
    parts.traptwo.rotation.z = 1.45 * trap;
    const s = live && q.line ? span(t, 1.05, 1.45) * step(t < 1.95) : 0;
    thread.visible = s > 0.02;
    if (thread.visible) { const a = V([7.3 + x1 + 0.14, 1.70 + G, 108.18 + 0.185]); between(thread, a, a.clone().lerp(V([7.3 + 0.36, 1.60 + G, 108.18 + 0.040]), s)); }
    if (live && t < 2.2) shine(7.3 + 0.5, 1.6 + G, 108.75, (day ? 0.05 : 0.08) * span(t, 0.9, 1.2));
  }

  function ladder(t, time) {
    const live = now.claim > 0;
    const q = CLAIMS[l_.at];
    const base = home.get(parts.lantern).y;
    const top = q ? Math.min(q.stop, 3) : -1;
    const height = (n) => (n < 0 ? 0 : STEPS[Math.min(n, 3)] - 0.36 - 0.02 + (n > 3 ? 0.10 : 0));
    let y = q ? height(q.stop) : 0;
    let [reached, caught] = [q ? q.stop : -1, q ? q.stop : 9];
    if (live && q) {
      const down = span(t, 0, 0.45);
      if (t < 0.5) { y = (now.from ?? 0) * (1 - down); reached = -1; caught = 9; } else {
        const beat = 0.62;
        const n = Math.min((t - 0.5) / beat, q.stop + 1);             // how many rungs it has come to
        const k = Math.floor(n);
        const s = span(n - k, 0, 0.62);
        const last = n >= q.stop + 1;
        y = last ? height(q.stop) : height(k - 1) + (height(k) - height(k - 1)) * s;
        reached = last ? q.stop : k + (s > 0.9 ? 0 : -1) + 0;
        caught = last || (k === q.stop && s > 0.95) ? q.stop : 9;
        if (caught === q.stop && !now.found) { now.found = true; sayClaim(q, true); }
      }
      l_.y = y;
    }
    parts.lantern.position.copy(home.get(parts.lantern));
    parts.lantern.position.y = base + y;
    parts.lantern.rotation.z = 0.02 * Math.sin(time * 1.1) + (live && t < 4 ? 0.03 * Math.sin(time * 7) : 0);
    for (let k = 0; k < 4; k += 1) {
      parts['glass' + k].visible = reached > k || (caught === 4);
      parts['stop' + k].visible = caught === k;
      halos[k][0].visible = parts['glass' + k].visible;
      halos[k][1].visible = caught === k;
    }
    wick.position.set(LX, parts.lantern.position.y + 0.075, LZ + 0.06);
    const a = parts.lantern.position.y + 0.21;
    const b = spots.pulley[1] + G;
    cord.position.set(LX, (a + b) / 2, LZ);
    cord.scale.set(0.0045, Math.max(0.01, b - a), 0.0045);
    shine(LX, parts.lantern.position.y + 0.08, LZ + 0.30, (day ? 0.022 : 0.045) + (live && t < 4 ? 0.02 : 0));
    return top;
  }

  function judge(t, time) {
    const is = !!done['tenement-tags'];
    const live = now.tags > 0 && t < 4;
    tags.forEach(({ part, u, n, ask, key }, k) => {
      const s = is ? (live ? span(t, 0.05 + 0.20 * k, 0.55 + 0.20 * k) : 1) : 0;
      part.quaternion.setFromAxisAngle(u, Math.PI * (s < 0.5 ? s : s - 1));      // it is lit on the one side: on edge, half way over, the other's words take its place
      ask.visible = s < 0.5;
      key.visible = s >= 0.5;
      part.position.copy(home.get(part)).addScaledVector(n, 0.115 * Math.sin(Math.PI * s));
    });
    orbs.forEach((o, k) => {
      const at = 1.75 + 0.55 * k;
      const lit_ = !is ? 1 : live && t < at + 0.5 ? (t < at ? 1 : Math.max(0, 1 - (t - at) * 2.4) * (Math.sin(t * 70) > -0.2 ? 1 : 0.25)) : 0;
      const much = 0.045 + (day ? 1.05 : 0.82) * lit_ * (1 + 0.02 * Math.sin(time * 7 + k * 2));
      o.material.color.setRGB(much, much, much * (0.6 + 0.4 * lit_));
    });
    if (is && live && t > 2.35 && !now.told) { now.told = true; sayNotice(true); }
    const all = is ? (live ? 1 - span(t, 1.75, 2.8) : 0) : 1;
    shine(7.25, 1.72 + G, 111.72, (day ? 0.030 : 0.052) * all);
  }

  function scanner(t, time) {
    const is = !!done['tenement-scanner'];
    const live = now.pull > 0 && t < 5;
    const pulled = is ? (live ? span(t, 0, 0.35) : 1) : 0;
    ghost.visible = is && (!live || t > 0.9);
    parts.lever.rotation.x = -0.95 * pulled;
    const s = is ? (live ? span(t, 0.85, 2.35) : 1) : 0;
    const shake = live && t > 0.25 && t < 2.3 ? 0.006 * Math.sin(t * 71) * (1 - s) : 0;
    const run = time * 0.5 + (live ? 9 * span(t, 0.2, 1.6) : 0);
    for (const name of ['engine', 'cogone']) {
      const p = parts[name];
      p.position.copy(home.get(p));
      p.visible = s < 0.995;
      p.position.y -= 1.10 * s;
      p.position.x += shake;
    }
    parts.engine.rotation.z = shake * 1.4;
    parts.cogone.rotation.z = run;
    dust.mesh.visible = live;
    if (live && t > 0.9 && !now.puffed) { now.puffed = true; dust.burst([10.05, 0.95 + G, 112.05], [0, 0.42, -0.10], 0.55); }
    if (live && t > 2.2 && !now.named) { now.named = true; sayScan(true); }
    if (live) shine(10.05, 1.55 + G, 111.75, (day ? 0.06 : 0.09) * span(t, 1.4, 2.4) * (1 - span(t, 3.8, 5.0)));
  }

  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      if (id === 'tenement-machine' && (m_.step || done[id])) return m_.step < 3 ? PARTS[m_.step].next : 'Mend the page: it rewrites nothing itself';
      if (id === 'tenement-trial' && done[id]) return 'The next charge: “' + CHARGES[c_.next % CHARGES.length].claim + '”';
      if (id === 'tenement-ladder' && l_.at >= 0) return 'The next claim: ' + CLAIMS[(l_.at + 1) % CLAIMS.length].claim;
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      if (id === 'tenement-machine') {
        if (t - now.machine < 1.75) return null;
        now.machine = t;
        now.part = m_.step;
        if (m_.step < 3) m_.so[m_.step] ^= 1; else m_.page = [...m_.so];
        if (m_.step < 3) sayStrip(m_.step); else strips.forEach((_, k) => sayStrip(k));
        m_.step = (m_.step + 1) % 4;
      }
      if (id === 'tenement-trial') {
        if (t - now.trial < 4.0) return null;
        Object.assign(now, { trial: t, bill: CHARGES[c_.next % CHARGES.length], cited: false, counted: false, hung: false });
        c_.next += 1;
        sayCite(null);
      }
      if (id === 'tenement-ladder') {
        if (t - now.claim < 1.2) return null;
        now.from = l_.y ?? 0;
        l_.at = (l_.at + 1) % CLAIMS.length;
        now.claim = t;
        now.found = false;
        sayClaim(CLAIMS[l_.at], false);
      }
      if (id === 'tenement-tags') now.tags = t;
      if (id === 'tenement-scanner') now.pull = t;
      done[id] = true;
      return null;
    },
    update(t) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      near.much = 0;
      machine(t - now.machine, time);
      trial(t - now.trial);
      ladder(t - now.claim, time);
      judge(t - now.tags, time);
      scanner(t - now.pull, time);
      glow.y = 1 + 0.025 * Math.sin(time * 6.7 + 2) * Math.sin(time * 2.3);
      extra.set(near.at.x, near.at.y, near.at.z, near.much);
    },
  };
}
