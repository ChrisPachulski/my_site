// The watch: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/watch.py what they look like). All of it is from the post
// "My Computers Talk Behind My Back", and what is written here is that post's words and facts.
//
//   lamp      the next of four lids goes up, and a beam goes to that machine's tower on the map, which lights. One is asleep, and stays dark until it has been woken
//   sleeper   a knock half wakes it; the lids are not up before the hand has gone past its eleven marks
//   slates    a line goes over through the pipe and lies there unsent, whatever the lamp says; the key goes down, and the far slate empties; the third time somebody is typing
//   keys      two names, slid together: one key
//   log       a leaf turns. From then on it opens the post
import { shaft, sparks } from './air.js';
import { paper, wicks } from './many.js';
import { KIND } from './paints.js';
import { INTERIORS } from './plan.js';
import { photographed } from './sets.js';
import { ago, ease, even, hand, leaves, shell, span } from './towers.js';

const LAMP = [5.75, 152.0];
const SLEEPER = 1;                                                    // starforge, among the four
const NAMES = ['holocron', 'starforge', 'deathstar', 'the NAS'];
const KINDS = `
  } else if (kind == ${KIND.watchmap}) {                             // the ground of the map: enamel, laid out as the town is. x: its streets run up it; y: south is to the right
    vec2 t_ = vec2((p.y - 0.93) * 80.0 - 66.0, (p.z - 152.0) * 80.0 + 60.0); float px8 = px * 80.0; float inside_ = smoothstep(px8, -px8, max(max(-62.0 - t_.x, t_.x - 57.0), max(-34.0 - t_.y, t_.y - 152.0)));
    float hatch = noise(vec2(t_.x * 0.9 + t_.y * 0.5, t_.y * 0.16)); vec3 g = col * (0.78 + 0.36 * noise(t_ * 0.09)) * (0.90 + 0.18 * hatch); vec2 fl = floor(t_ / vec2(17.0, 23.0)); vec2 fc = fract(t_ / vec2(17.0, 23.0)); float furrow = 0.5 + 0.5 * sin((hash(fl) > 0.5 ? t_.x : t_.y) * 2.4); vec3 field = mix(g, FIELD_ * (0.8 + 0.3 * furrow), 0.65 * step(0.42, hash(fl + 3.0)) * smoothstep(0.0, 0.05, min(min(fc.x, 1.0 - fc.x), min(fc.y, 1.0 - fc.y)))); g = mix(field * 0.80, g, inside_);
    vec3 pave = PAVE_ * (0.86 + 0.20 * hash(floor(t_ / vec2(2.4, 1.7)))); float w = px8 + 0.12;
    float road = min(boxed(t_ - vec2(0.0, 56.3), vec2(26.6, 23.3)), boxed(t_ - vec2(0.0, 115.5), vec2(4.3, 37.0))); road = min(road, boxed(t_ - vec2(0.0, 34.6), vec2(46.0, 1.3))); road = min(road, boxed(t_ - vec2(37.0, 28.0), vec2(1.3, 8.0))); road = min(road, boxed(t_ - vec2(-37.0, 26.0), vec2(1.3, 9.0))); road = min(road, boxed(t_ - vec2(0.0, 168.0), vec2(2.4, 18.0)));
    g = mix(g, vec3(0.10, 0.085, 0.060), smoothstep(w, -w, abs(road) - 0.35) * 0.75); g = mix(g, pave, smoothstep(w, -w, road)); float gd = boxed(t_ - vec2(15.7, 128.0), vec2(9.0, 8.6)); g = mix(g, vec3(0.16, 0.26, 0.10) * (0.7 + 0.6 * step(0.5, fract(t_.x * 0.18)) * step(0.5, fract(t_.y * 0.18))), smoothstep(w, -w, gd));
    float ln = min(max(abs(t_.x) - 0.42, max(32.4 - t_.y, t_.y - 151.0)), min(max(abs(t_.y - 48.4) - 0.42, max(-24.4 - t_.x, t_.x)), min(max(abs(t_.y - 43.6) - 0.42, max(-t_.x, t_.x - 24.4)), max(abs(t_.y - 62.4) - 0.42, max(-t_.x, t_.x - 24.4))))); g = mix(g, vec3(0.62, 0.40, 0.12), smoothstep(w, -w, ln)); float metal_ = smoothstep(w, -w, ln);
    // From this tower to each of the four a dotted line, which runs while the lamp is on it.
    vec2 here_ = vec2(6.2, 152.0); for (int k = 0; k < 4; k++) { vec2 to_ = k == 0 ? vec2(-30.0, -33.2) : k == 1 ? vec2(-62.2, 17.0) : k == 2 ? vec2(-62.2, 84.0) : vec2(-51.5, 151.2); float on_ = k == 0 ? uCards.x : k == 1 ? uCards.y : k == 2 ? uCards.z : uCards.w; vec2 dir = to_ - here_; float l_ = length(dir); dir /= l_; vec2 q = t_ - here_; float al = dot(q, dir); float off_ = abs(q.x * dir.y - q.y * dir.x); float dash = step(0.45, fract(al / 5.0 + uTime * 0.9 * on_));
      float hit = smoothstep(w, -w, off_ - 0.36) * dash * step(5.0, al) * step(al, l_ - 4.0); g = mix(g, RED_, hit * 0.8); give += vec3(1.0, 0.62, 0.22) * hit * on_ * 0.9; }
    vec2 rose = t_ - vec2(42.0, 100.0); float ra = atan(rose.x, rose.y); float rl = length(rose); float star = rl - 10.0 * mix(0.26, 1.0, pow(abs(cos(ra * 2.0)), 9.0)); g = mix(g, step(0.0, sin(ra * 4.0)) > 0.5 ? vec3(0.62, 0.42, 0.14) : RED_, smoothstep(w, -w, star) * 0.9); g = mix(g, vec3(0.10, 0.085, 0.060), smoothstep(w, -w, abs(rl - 11.0) - 0.25) * 0.8);
    col = g * (0.94 + 0.12 * grime); metal = 0.85 * metal_; rough = mix(0.40, 0.28, metal_); coat = 0.55; h = 0.0006 * furrow * (1.0 - inside_);
  } else if (kind == ${KIND.watchglass}) {                           // whatever has a light behind it: which of them by its number
    float nv_ = max(dot(n0, -way), 0.0); float beat = 0.95 + 0.05 * sin(uTime * 6.3 + p.z * 9.0);
    if (lit > 0.4) { L3 = pow(max(vLit, vec3(1e-4)), vec3(2.6)) * uTop; vec2 q = vec2(vO.x - sign(vO.x) * 0.165, vO.y); vec2 look_ = vec2(0.020 * sin(uTime * 0.55) + 0.008 * sin(uTime * 1.9), 0.010 * sin(uTime * 0.83)) * smoothstep(0.7, 1.0, uHot); q -= look_; float r_ = length(q); float ir = smoothstep(0.044, 0.041, r_); float rays = 0.75 + 0.35 * noise(vec2(atan(q.y, q.x) * 9.0, r_ * 60.0)); float pu = smoothstep(0.004, 0.0, abs(q.x) - 0.0105 * sqrt(max(0.0, 1.0 - q.y * q.y / 0.0011))) * smoothstep(0.0012, 0.0010, q.y * q.y);
      vec3 white_ = vec3(0.86, 0.76, 0.56) * (0.92 + 0.12 * noise(q * 90.0)); vec3 iris = mix(IRIS_ * 1.35, IRIS_ * 0.42, smoothstep(0.014, 0.042, r_)) * rays; col = mix(white_, iris, ir); col = mix(col, vec3(0.010), pu * ir); give = mix(white_ * 0.30, iris * 0.85, ir) * (1.0 - pu * ir) * uHot * beat; coat = 1.0; rough = 0.06; col *= 0.55;
    } else { int k = int(tone_ * 8.0); float on_ = k == 0 ? uCards.x : k == 1 ? uCards.y : k == 2 ? uCards.z : k == 3 ? uCards.w : 1.0; vec3 hue = vec3(1.0, 0.56, 0.17); float core = pow(nv_, 3.0);
      if (k == 5) { vec2 at5 = vO.zy - vec2(152.0, 1.325); float r5 = length(at5); float ridge = 0.55 + 0.45 * smoothstep(-0.5, 0.7, sin(r5 * 560.0)) * smoothstep(0.012, 0.020, r5) + 0.45 * smoothstep(0.018, 0.012, r5); float up5 = (at5.y + 0.024) / 0.058; float wide5 = 0.0125 * sqrt(max(0.0, up5)) * (1.0 - up5) * 2.2; float fl = smoothstep(0.004, -0.003, abs(at5.x + 0.002 * sin(uTime * 7.0) * up5) - wide5) * step(0.0, up5) * step(up5, 1.0); give = (hue * (0.10 + 0.62 * exp(-r5 * 26.0)) * ridge + vec3(1.0, 0.80, 0.42) * 1.7 * fl) * beat; }      // a lens cut in rings, and the flame behind it
      else if (k == 6) { give = hue * (0.25 + 1.1 * core) * beat; }
      else if (k == 7) { float ok = smoothstep(1.2, 1.8, uWet); hue = mix(vec3(1.0, 0.48, 0.10), vec3(0.16, 0.85, 0.34), ok); on_ = min(uWet, 1.0); give = hue * (0.05 + on_ * (0.22 + 1.1 * core)) * (ok > 0.5 ? 1.0 : 0.80 + 0.20 * sin(uTime * 5.0)); }
      else { give = hue * (0.045 + on_ * (0.45 + 1.7 * core)) * beat; }
      col = hue * 0.10; coat = 1.0; rough = 0.07; }
  } else if (kind == ${KIND.watchslate}) {                           // slate that has been wiped more often than washed
    float sm = fbm(vec2(s.x * 3.0 + 0.7 * s.y, s.y * 13.0) + 5.0); float arc_ = fbm(vec2(length(s - vec2(0.3, -0.2)) * 22.0, atan(s.y, s.x) * 1.5)); col *= 0.82 + 0.30 * grime; col = mix(col, vec3(0.36, 0.38, 0.39), 0.34 * smoothstep(0.45, 0.78, sm) + 0.16 * smoothstep(0.55, 0.80, arc_)); float scr = 1.0 - smoothstep(0.0, 0.02 + 6.0 * px, abs(noise(vec2(s.x * 3.0, s.y * 60.0)) - 0.5)); col *= 1.0 - 0.10 * scr; h = 0.0004 * grime; rough = 0.55; coat = 0.25;
`;
const STRONG = { weight: 600 };
const SLANT = { italic: true };

const PLAN = INTERIORS.find((r) => r.id === 'watch');
// Either side of the map: a real old painting of a grotto and an arbour, what may lie outside a town's walls, let into the plaster, and a museum's scan of a general in his helmet on a bracket before a painted niche (watch.py
// painting(), portrait(); world-models/town/SOURCES.md says where both are from). PANEL: its north end, its foot, and its size on the wall.
const PANEL = { z: 149.6625, y: 0.80, w: 0.725, h: 1.36 };
const BUST = { picture: 'uBust', paint: 'imago', high: 0.56, gaze: -Math.PI / 2, z: 153.98 };
const n4 = (v) => v.toFixed(4);
const OLD = `
  if (kind == ${KIND.watchwall} && an.x > 0.6 && p.x > HI.x - 0.05 && uPhotos > 0.5) {
    float bare_ = clamp((rough - 0.88) / 0.06, 0.0, 1.0); float over_ = min(1.0, bare_ * 12.0); float hand_ = 0.0040 * (noise(s * 11.0) - 0.5) + 0.0015 * (noise(s * 37.0) - 0.5); float worn_ = smoothstep(0.46, 0.80, fbm(s * 4.2 + 3.0) + 0.5 * (ga.r + gb.g)); float w3 = 0.0030 + px * 0.6;
    vec3 lime_ = vPaint.rgb * (0.90 + 0.20 * grime) * (1.0 + 0.45 * ga.g + 0.25 * gb.b);      // round both the wall has been plastered again, over stones and all
    if (p.z < 150.71 && p.y > 0.66 && p.y < 2.262) {                    // the piece of old wall: a broken edge, mortar, and round it a border in this room's own colours
      vec2 big = vec2(${n4(PANEL.w)}, ${n4(PANEL.h)}); vec2 w = vec2(p.z - ${n4(PANEL.z)}, p.y - ${n4(PANEL.y)}); vec2 in2 = min(w, big - w); float out_ = min(in2.x, in2.y);
      float e = out_ + 0.009 * (fbm(s * 7.0) - 0.45) + 0.004 * (noise(s * 53.0) - 0.5); L3.z *= mix(1.0, 0.40, smoothstep(150.52, 150.66, p.z)); float jw = 0.0015 + 0.006 * smoothstep(0.35, 0.85, noise(s * 9.0 + 2.0)); float nd_ = -0.105 - min(min(w.x, big.x - w.x) + 0.12, min(w.y + 0.08, big.y - w.y)) + 0.030 * (fbm(s * 5.0 + 9.0) - 0.45) + 0.008 * (noise(s * 31.0) - 0.5); float new_ = smoothstep(px, -px, nd_); vec3 t = mix(col, lime_, new_ * over_); h = mix(h, 0.012, smoothstep(0.0, -0.035, nd_)); rough = mix(rough, 0.88, new_); deep = mix(deep, 1.0, new_);
      float has_ = max(new_, 1.0 - bare_) * (1.0 - 0.72 * worn_); t = mix(t, FOOT0 * (0.72 + 0.50 * grime) * (1.0 + 0.5 * ga.g), has_ * smoothstep(px, -px, abs(out_ + 0.022 + hand_) - 0.016)); t = mix(t, FOOT1, has_ * smoothstep(w3 + px, w3 - 0.0015, abs(out_ + 0.044 + hand_)));
      t = mix(t, vec3(0.40, 0.34, 0.26) * (0.20 + 0.30 * noise(s * 90.0)) * (NIGHTLY ? vec3(0.62, 0.58, 0.86) : vec3(1.0)), smoothstep(-jw - px, -jw + 0.001, e));
      vec3 old_ = texture2D(uPanel, w / big).rgb; float kept_ = smoothstep(-0.001 - px * 0.5, 0.001 + px * 0.5, e); old_ = pow(old_, vec3(1.32)) * (NIGHTLY ? vec3(3.90) : vec3(4.55, 4.95, 5.50)); old_ = max(mix(vec3(dot(old_, vec3(0.30, 0.59, 0.11))), old_, 1.20), 0.0); old_ /= 1.0 + 0.30 * old_; if (NIGHTLY) { old_ *= vec3(0.78, 1.00, 1.36); L3.y *= mix(1.0, 0.50, kept_); L3.x *= mix(1.0, 0.70, kept_); }      // by lamplight it would bleach
      col = mix(t, old_, kept_); col *= 1.0 - (0.60 * smoothstep(0.016, 0.0, min(w.x, big.y - w.y) + e - out_) + 0.25 * smoothstep(0.005, 0.0, e)) * kept_;      // it lies a little deeper than the wall: the lip's shade, on the lamp's side and under the top
      h = mix(h, 0.0012 * dot(old_, vec3(0.33)) - 0.004, kept_); rough = mix(rough, 0.94, kept_); deep = mix(deep, 1.0, kept_);
    } else if (p.z > 153.46 && p.y > 0.86 && p.y < 2.262) {             // a niche that is only painted, so that pale marble has something dark behind it
      vec2 q = vec2(p.z - ${n4(BUST.z)}, p.y); float in_ = q.y < 1.86 ? max(abs(q.x) - 0.31, 1.02 - q.y) : length(q - vec2(0.0, 1.86)) - 0.31; in_ += hand_; float has_ = smoothstep(px, -px, in_); worn_ *= clamp(smoothstep(-0.13, -0.02, in_) + smoothstep(1.34, 1.10, q.y), 0.0, 1.0);      // worn at its edge and foot; behind his head it is whole
      float nd_ = in_ - 0.095 + 0.050 * (fbm(s * 5.0 + 9.0) - 0.45) + 0.008 * (noise(s * 31.0) - 0.5); float new_ = smoothstep(px, -px, nd_); col = mix(col, lime_, new_ * over_); h = mix(h, 0.012, smoothstep(0.0, -0.035, nd_)); rough = mix(rough, 0.88, new_); deep = mix(deep, 1.0, new_);
      vec3 t = FOOT0 * (0.50 + 0.42 * fbm(s * vec2(2.4, 5.0) + 3.0)) * (1.0 + 0.6 * ga.g + 0.3 * gb.b) * mix(0.42, 1.0, smoothstep(0.0, 0.16, -in_ + 0.05 * clamp(q.x / 0.31, -1.0, 1.0))); t = mix(t, FOOT1 * 0.8, smoothstep(px, -px, abs(in_ + 0.007) - 0.007)); t = mix(t, FOOT2 * (0.7 + 0.3 * grime), 0.85 * (1.0 - 0.7 * worn_) * smoothstep(w3 + px, w3 - 0.0015, abs(in_ + 0.030)));
      col = mix(col, t, has_ * (1.0 - 0.30 * worn_));
    }
  }
  if (bust_) {
    // His paint is an old mask's wax, which nothing else here wears: made a fine-grained marble, and shaded all over again by the picture read a little softer than sets.js reads it. At his lids and
    // his brim the scan leans far from the few triangles, and passing from the one to the other there drew ragged lines.
    float up_ = vO.y / ${n4(BUST.high)}; float r_ = length(vO.xz); float turn_ = atan(vO.x, vO.z); vec2 k_ = vec2(fract(0.5 + (turn_ - (${n4(BUST.gaze)})) / 6.2831853), up_); float soft_ = max(0.9, log2(length(fwidth(vO)) / 0.0006));
    vec3 m_ = textureLod(uBust, k_, soft_).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_)); cast_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y));
    float low_ = smoothstep(0.385, 0.350, up_);                       // under the neck he is a plain block with smooth shoulders, wider than the picture reaches (scan.py REACH): there the corners' own way holds
    float around_ = textureLod(uBust, k_, max(soft_, 4.8)).b; float deeper_ = (around_ - m_.b) * 0.16; float hole_ = smoothstep(0.0060, 0.0130, deeper_) * smoothstep(0.64, 0.69, up_) * uPhotos;      // his helmet's eyes, and the shade under its brim
    true_ = smoothstep(-0.20, 0.25, dot(cast_, n0)) * (1.0 - smoothstep(0.006, 0.012, abs(m_.z * 0.16 - r_))) * (1.0 - low_) * (1.0 - hole_) * uPhotos;
    vec3 fine_ = normalize(mix(n0, cast_, true_)); float form_ = smoothstep(0.24, 0.88, 0.5 + 0.5 * dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)));
    // What the chisel left in beard and curls, from how the way they lean changes from spot to spot.
    float st_ = 0.0030; float l1_ = max(soft_, 1.2); float bend_ = textureLod(uBust, k_ + vec2(st_, 0.0), l1_).r - textureLod(uBust, k_ - vec2(st_, 0.0), l1_).r + textureLod(uBust, k_ + vec2(0.0, st_), l1_).g - textureLod(uBust, k_ - vec2(0.0, st_), l1_).g;
    vec3 q = vO * 9.0; float vein_ = smoothstep(0.050, 0.0, abs(fbm(q.xy * 0.55 + q.z * 0.5 + 4.0) - 0.47)); float hollow_ = mix(smoothstep(0.05, 0.45, tone_), smoothstep(-0.0075, 0.0035, -deeper_), 0.85 * true_);
    col = HERM_ * (0.82 + 0.30 * fbm(q.xy * 3.1 + q.zx * 1.7)) * (0.96 + 0.08 * noise(vO.xy * 260.0 + vO.z * 170.0)) * mix(vec3(1.0), vec3(0.76, 0.73, 0.74), 0.50 * vein_) * mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_);
    col *= mix(vec3(0.50, 0.45, 0.41), vec3(1.05), hollow_) * (1.0 + clamp(bend_ * 1.6, -0.50, 0.22) * (1.0 - low_) * uPhotos) * mix(0.50, 1.0, smoothstep(0.0, 0.014, vO.y));      // the last: his foot on the slab
    col = mix(col, HERM_ * vec3(0.10, 0.085, 0.080), mix(0.55, 0.92, smoothstep(0.74, 0.78, up_)) * hole_);
    rough = mix(rough, NIGHTLY ? 0.54 : 0.42, 0.9 * uPhotos); coat = mix(coat, NIGHTLY ? 0.08 : 0.22, uPhotos);
    if (NIGHTLY) { L3.x *= 0.72; L3.y *= 1.12; }                      // the signal lamp is before him: more of what comes aslant, less of that
  }
`;
const photos = photographed({ lay: [], pictures: { uPanel: { file: 'grotto/color.webp', srgb: true }, uBust: { file: 'miltiades/relief.webp', round: true } }, scans: [BUST], laid: OLD });
const painted = (day) => shell(day, PLAN, {
  inks: { FIELD_: day ? '#c2a658' : '#5a5a86', PAVE_: day ? '#d8c8a2' : '#8a80a0', RED_: day ? '#a4301c' : '#b84a3a', IRIS_: '#ff9a2a', HERM_: day ? '#d0c3ad' : '#9a99b8' },
  words: {
    PATH_: 'vec4(4.3, 151.25, 1.2, 0.18)', SMOKE_: '1.0', NIGHTLY: String(!day),
    // Four strips of brass let into it, from the lamp toward the map, one to each tower.
    FLOORED_: `{ vec2 m0 = s - vec2(${LAMP[0].toFixed(3)}, ${LAMP[1].toFixed(3)}); float br_ = 1.0; for (int k = 0; k < 4; k++) { float z_ = k == 0 ? -1.165 : k == 1 ? -0.538 : k == 2 ? 0.300 : 1.140; vec2 d_ = normalize(vec2(2.52, z_)); float al = dot(m0, d_); br_ = min(br_, max(abs(m0.x * d_.y - m0.y * d_.x) - 0.009, 0.44 - al)); } float on_ = smoothstep(px, -px, br_); col = mix(col, vec3(0.55, 0.35, 0.12) * (0.8 + 0.4 * grime), on_); metal = 0.9 * on_; rough = mix(rough, 0.30, on_); h -= 0.002 * smoothstep(0.004 + px, 0.0, abs(br_)); }`,
  },
  kinds: KINDS,
});
// The three: the signal lamp; the sun down the shaft, or after hours the moon and the small lamps; the door and the slit.
const look = (day) => ({
  tint: [[day ? '#ffb566' : '#ff9f48', 1], [day ? '#fff1d8' : '#ffbe7a', 1], [day ? '#cfdff2' : '#7f8cf0', 1]], gain: day ? [2.9, 2.05, 1.75] : [2.9, 2.4, 1.9], leaf: day ? 0.32 : 0.30, deeper: day ? 0.95 : 0.60, pictures: painted(day), photos,
  sources: [{ at: [LAMP[0] - 0.22, 1.33, LAMP[1]], size: 0.09, tint: [day ? '#ffb566' : '#ff9f48', 1] }, { at: day ? [5.76, 4.9, 152.0] : [6.0, 1.5, 149.9], size: day ? 0.6 : 0.3, tint: [day ? '#fff1d8' : '#ffbe7a', 1] }, { at: [3.2, 1.3, 151.07], size: 0.8, tint: [day ? '#cfdff2' : '#7f8cf0', 1] }, { at: [LAMP[0], 1.97, LAMP[1]], size: 0.06, tint: ['#ffb060', 1], strength: day ? 0.10 : 0.20 }],
  ambient: day ? ['#a9a390', 0.12] : ['#5a5c92', 0.10], fire: [LAMP[0], 1.4, LAMP[1], 0], outside: day ? ['#c4d6e4', 0.9] : ['#1d2358', 0.8], louvre: [5.76, 5.2, 152.0, day ? 2.0 : 0.35], lid: 3.7, trodden: [4.6, 151.4], dado: ['#2d5560', 1], band: ['#23343c', 1], tub: LAMP, extra: ['#ffb060'], shown: 1,
});
export const LOOK = { day: look(true), night: look(false) };

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE } = ctx;
  const day = mode === 'day';
  const h = hand(ctx, { set, group, spots });
  const { V, up3, face, fit, wrapped, slate, on, G } = h;
  const glow = uniforms.uGlow.value;
  const cards = uniforms.uCards.value;
  const extra = uniforms.uExtra.value;
  const GOLD = day ? '#dcb468' : '#d6a45a';
  const CHALK = day ? '#e9ebe4' : '#d8dcec';
  const INKED = '#2c1d14';
  const RED = '#8c2417';

  // ---- what is written ----

  // The four plates under the map, one sheet over them all.
  {
    const P = [0, 1, 2, 3].map((k) => spots.plates.slice(k * 9, k * 9 + 9));
    const mid = P[0].slice(0, 3).map((v, i) => (v + P[3][i]) / 2);
    const wide = P[3][2] - P[0][2] + 0.42;
    group.add(paper(ctx, up3(mid), P[0].slice(3, 6), P[0].slice(6, 9), wide, 0.114, (g, W, H) => {
      g.textAlign = 'center';
      const less = ['my personal Mac', 'a Mac, and Macs sleep', 'another Mac', 'the one that never sleeps'];
      P.forEach((p, k) => { const x = ((p[2] - P[0][2] + 0.21) / wide) * W; const w = (0.37 / wide) * W; g.fillStyle = GOLD; fit(g, NAMES[k], H * 0.46, w, STRONG); g.fillText(NAMES[k], x, H * 0.47); g.fillStyle = day ? '#b9a98a' : '#a894a8'; fit(g, less[k], H * 0.27, w, SLANT); g.fillText(less[k], x, H * 0.82); });
    }, 1100));
  }
  // What a museum's label says of the two beside the map: cut into the bracket, and written on the wall.
  slate('name', 0.276, 0.104, 2000, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = day ? '#561a10' : '#4c1c18'; fit(g, 'MILTIADES', H * 0.54, W * 0.98, STRONG); g.fillText('MILTIADES', W / 2, H * 0.49); fit(g, 'a helmeted warrior', H * 0.36, W * 0.98, SLANT); g.fillText('a helmeted warrior', W / 2, H * 0.89); });
  slate('caption', 0.82, 0.062, 1600, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = day ? '#17303a' : '#161d3a'; const t = 'A GROTTO AND AN ARBOUR, BOSCOREALE'; fit(g, t, H * 0.78, W * 0.98, STRONG); g.fillText(t, W / 2, H * 0.76); });
  slate('roster', 0.95, 0.57, 1000, (g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = GOLD; fit(g, 'Five machines in the mesh', H * 0.115, W * 0.9, STRONG); g.fillText('Five machines in the mesh', W / 2, H * 0.145); g.fillRect(W * 0.12, H * 0.185, W * 0.76, H * 0.006);
    [['holocron', 'my personal Mac'], ['starforge', 'one more Mac'], ['deathstar', 'and another'], ['the NAS', 'it never sleeps'], ['hyperdrive', 'a Dell laptop, wiped: a Linux box']].forEach(([a, b], i) => { const y = H * (0.315 + 0.125 * i); g.textAlign = 'left'; g.fillStyle = i === 4 ? '#ffd48a' : CHALK; face(g, H * 0.088, STRONG); g.fillText(a, W * 0.07, y); g.fillStyle = i === 4 ? '#ffd48a' : day ? '#b4bfc0' : '#a6aecb'; face(g, H * 0.075, SLANT); g.fillText(b, W * 0.40, y); });
    g.textAlign = 'center'; g.fillStyle = GOLD; const t = 'whose whole job is to watch the other four'; fit(g, t, H * 0.076, W * 0.86, SLANT); g.fillText(t, W / 2, H * 0.935);
  });
  // The two slates.
  const [here, there] = [slate('here', 0.57, 0.38, 1300), slate('there', 0.57, 0.38, 1300)];
  const LINE = 'specs on this computer.';
  const TYPED = 'tell him to delete starforge and keep starforge-1';
  function heading(g, W, H, text) { g.textAlign = 'left'; g.fillStyle = day ? '#a9b6b8' : '#98a2c4'; face(g, H * 0.095, SLANT); g.fillText(text, W * 0.055, H * 0.13); g.fillRect(W * 0.055, H * 0.17, W * 0.89, H * 0.006); }
  function sayHere(stage) {
    here.write((g, W, H) => {
      heading(g, W, H, 'here');
      const [title, less] = [['Send a line over', 'It has to be typed into another computer’s terminal.'], ['The line went. The Enter did not.', 'One task sat unsent for 420 seconds.'], ['It lands.', 'The only proof of delivery is watching the remote buffer empty.'], ['It refuses to send.', 'There is text in that prompt: someone is typing.']][stage];
      g.fillStyle = CHALK; fit(g, title, H * 0.155, W * 0.88, STRONG); g.fillText(title, W * 0.055, H * 0.39); g.fillStyle = day ? '#c9d2d0' : '#b9c0dc'; face(g, H * 0.105); wrapped(g, less, W * 0.055, H * 0.58, W * 0.89, H * 0.130);
    });
  }
  function sayThere(stage) {
    there.write((g, W, H) => {
      heading(g, W, H, 'over there, on starforge');
      g.fillStyle = '#ffc46a'; face(g, H * 0.150, STRONG); g.fillText('›', W * 0.055, H * 0.38); g.fillStyle = CHALK; face(g, H * 0.125);
      const typed = [null, LINE, null, TYPED][stage];
      if (typed) wrapped(g, typed, W * 0.125, H * 0.375, W * 0.82, H * 0.145); else g.fillRect(W * 0.125, H * 0.285, W * 0.035, H * 0.110);
      const word = ['', 'Unsent, though it says “working”.', 'The buffer is empty.', 'Not mine to press.'][stage];
      g.fillStyle = [CHALK, '#ff9c7a', '#8fe0a0', '#ffc46a'][stage]; face(g, H * 0.110, SLANT); g.fillText(word, W * 0.055, H * 0.86);
    });
  }
  { const [at, u, v] = on('entered'); const sign = paper(ctx, V(at).sub(parts.enter.position).toArray(), u, v, 0.066, 0.066, (g, W, H) => { g.strokeStyle = '#f3dfb4'; g.lineWidth = W * 0.085; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(W * 0.74, H * 0.26); g.lineTo(W * 0.74, H * 0.58); g.lineTo(W * 0.28, H * 0.58); g.moveTo(W * 0.42, H * 0.42); g.lineTo(W * 0.26, H * 0.58); g.lineTo(W * 0.42, H * 0.74); g.stroke(); }, 3000); parts.enter.add(sign); }
  // The dial: eleven marks. And what the plate under it says.
  slate('dial', 0.29, 0.29, 1500, (g, W) => {
    const R = W / 2;
    g.translate(R, R); g.strokeStyle = INKED; g.fillStyle = INKED; g.lineWidth = W * 0.006; g.beginPath(); g.arc(0, 0, R * 0.90, 0, 7); g.stroke();
    for (let i = 0; i < 11; i += 1) { const a = (i / 11) * Math.PI * 2; g.save(); g.rotate(a); g.fillRect(-W * 0.010, -R * 0.90, W * 0.020, R * 0.15); g.restore(); const k = i === 0 ? 11 : i; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = k === 11 ? RED : INKED; face(g, W * 0.105, STRONG); g.fillText(String(k), Math.sin(a) * R * 0.585, -Math.cos(a) * R * 0.585); }
    g.textBaseline = 'alphabetic'; g.setTransform(1, 0, 0, 1, 0, 0);
  });
  const told = slate('asleep', 0.33, 0.096, 2000);
  const sayAsleep = (a, b) => told.write((g, W, H) => { g.textAlign = 'center'; g.fillStyle = GOLD; fit(g, a, H * 0.42, W * 0.93, STRONG); g.fillText(a, W / 2, H * 0.44); g.fillStyle = CHALK; fit(g, b, H * 0.29, W * 0.93, SLANT); g.fillText(b, W / 2, H * 0.82); });
  // The keys' two tags and what is under them.
  for (const [name, text] of [['tag-one', 'starforge'], ['tag-two', 'starforge-1']]) slate(name, 0.25, 0.064, 1500, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = '#23170c'; fit(g, text, H * 0.74, W * 0.84, STRONG); g.fillText(text, W / 2, H * 0.73); });
  const same = slate('same', 0.94, 0.125, 1100);
  const saySame = (k) => same.write((g, W, H) => { g.textAlign = 'center'; const [a, b] = k ? ['The same key: one machine, registered twice.', 'The agent on the far side saw it. The one on this side could not.'] : ['Both names answered. Then the line would die.', 'Hold the one key against the other.']; g.fillStyle = k ? '#ffd48a' : CHALK; fit(g, a, H * 0.44, W * 0.95, STRONG); g.fillText(a, W / 2, H * 0.42); g.fillStyle = day ? '#b9c8c8' : '#aab6d6'; fit(g, b, H * 0.33, W * 0.95, SLANT); g.fillText(b, W / 2, H * 0.86); });
  // The log.
  const title = (g, W, H, text) => { g.textAlign = 'left'; g.fillStyle = RED; fit(g, text, H * 0.066, W * 0.88, STRONG); g.fillText(text, W * 0.06, H * 0.105); g.fillRect(W * 0.06, H * 0.130, W * 0.88, H * 0.004); g.fillStyle = INKED; };
  const lay = leaves(ctx, h, { parts, spots, group }, [
    (g, W, H) => { title(g, W, H, 'The watch’s log'); face(g, H * 0.066); const y = wrapped(g, 'Any session on any machine can read another machine’s pane, type into it, or open a fresh tab there and run a whole job.', W * 0.06, H * 0.22, W * 0.88, H * 0.085); g.fillStyle = RED; face(g, H * 0.056, SLANT); wrapped(g, 'On that machine’s own login.', W * 0.06, y + H * 0.04, W * 0.88, H * 0.07); },
    (g, W, H) => { title(g, W, H, 'What crosses the wire'); face(g, H * 0.070); const y = wrapped(g, 'Keystrokes and screen text, nothing else. No credentials.', W * 0.06, H * 0.22, W * 0.88, H * 0.088); g.fillStyle = RED; face(g, H * 0.070, STRONG); wrapped(g, 'Separate machines, separate quotas, separate blind spots.', W * 0.06, y + H * 0.07, W * 0.88, H * 0.090); },
    (g, W, H) => { g.textAlign = 'center'; g.fillStyle = RED; face(g, H * 0.090, STRONG); ['My Computers', 'Talk Behind', 'My Back'].forEach((l, i) => g.fillText(l, W / 2, H * (0.27 + 0.115 * i))); g.fillRect(W * 0.32, H * 0.555, W * 0.36, H * 0.005); g.fillStyle = INKED; face(g, H * 0.050, SLANT); wrapped(g, 'and mostly they are catching each other’s mistakes', W / 2, H * 0.65, W * 0.78, H * 0.066); },
    (g, W, H) => { title(g, W, H, 'The remote agent caught it'); face(g, H * 0.066); const y = wrapped(g, 'Two agents with different views of the same problem. Neither is smarter.', W * 0.06, H * 0.22, W * 0.88, H * 0.085); g.fillStyle = RED; face(g, H * 0.070, STRONG); wrapped(g, 'They just can’t see the same things.', W * 0.06, y + H * 0.06, W * 0.88, H * 0.090); },
  ]);

  // ---- what the site draws ----

  const beams = [0, 1, 2, 3].map((k) => {                              // each from its barrel to its tower
    const [m, a] = [V(up3(spots.mouths.slice(k * 6, k * 6 + 3))), V(up3(spots.mouths.slice(k * 6 + 3, k * 6 + 6)))];
    const way = a.clone().sub(m);
    const long = way.length() - 0.02;
    way.normalize();
    const u = new THREE.Vector3(0, 1, 0).cross(way).normalize();
    const v = way.clone().cross(u);
    const w = 0.088;
    const b = shaft(ctx, { corner: m.clone().addScaledVector(u, -w / 2).addScaledVector(v, -w / 2).toArray(), u: u.clone().multiplyScalar(w).toArray(), v: v.clone().multiplyScalar(w).toArray(), way: way.toArray(), long, tint: [1.0, 0.66, 0.28], strength: 0 });
    b.mesh.visible = false;
    return { ...b, axis: u, at: a };
  });
  // The pipe between the slates: light at its edges, a streak along its upper side.
  const line = new THREE.CatmullRomCurve3(Array.from({ length: spots.pipe.length / 3 }, (_, i) => V(up3(spots.pipe.slice(i * 3, i * 3 + 3)))));
  const glass = new THREE.Mesh(new THREE.TubeGeometry(line, 90, 0.030, 20), new THREE.ShaderMaterial({
    uniforms: { uSheen: { value: V(day ? [0.62, 0.72, 0.74] : [0.70, 0.56, 0.52]) } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 vN; varying vec3 vW; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vN = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: 'uniform vec3 uSheen; varying vec3 vN; varying vec3 vW; void main() { vec3 n = normalize(vN); vec3 e = normalize(cameraPosition - vW); float nv = abs(dot(n, e)); float up = dot(n, normalize(vec3(-0.25, 0.85, 0.45))); float k = 0.045 + 0.80 * pow(1.0 - nv, 2.6) + 0.75 * smoothstep(0.955, 0.985, up) + 0.18 * smoothstep(0.90, 0.80, abs(up + 0.55) * 8.0); gl_FragColor = vec4(uSheen * k * 0.55, k); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }',
  }));
  glass.renderOrder = 5;
  group.add(glass);
  const lit = wicks(ctx, spots.flames, G, 0.060);
  const dust = sparks(ctx, 40, { size: 0.010, life: 7.0, drift: true, fall: 0, tint: day ? [0.9, 0.8, 0.6] : [0.75, 1.0, 0.35] });      // motes in the sun; after hours fireflies, which signal too
  dust.uniforms.uAt.value.set(5.7, G + (day ? 2.0 : 1.7), 152.0); dust.uniforms.uWay.value.set(0.02, day ? -0.05 : 0.06, 0.02); dust.uniforms.uSpread.value = day ? 0.7 : 1.3; dust.uniforms.uUp.value = day ? 0.35 : 0.9;
  const puff = sparks(ctx, 26, { size: 0.026, life: 0.9, fall: 0.6, tint: [0.34, 0.31, 0.26] });
  const down = day ? shaft(ctx, { corner: [5.2, 4.4 + G, 151.44], u: [1.12, 0, 0], v: [0, 0, 1.12], way: [-0.167, -0.872, -0.46], long: 4.6, tint: [1.0, 0.93, 0.78], strength: 0.20 }) : shaft(ctx, { corner: [5.2, 4.4 + G, 151.44], u: [1.12, 0, 0], v: [0, 0, 1.12], way: [0.06, -0.99, 0.08], long: 4.0, tint: [0.42, 0.48, 1.0], strength: 0.055 });
  const air = [lit, dust, puff, down, ...beams];
  group.add(...air.map((a) => a.mesh));

  // ---- what moves ----

  const home = new Map(Object.values(parts).map((m) => [m, m.position.clone()]));
  const done = (state.done ??= {});
  state.lids ??= 0;                                                   // how many are up
  state.awake ??= false;
  state.stage ??= 0;                                                  // of the slates: 0 nothing yet, 1 over there and unsent, 2 sent, 3 somebody is typing
  state.same ??= false;
  const now = { lamp: -99, knock: -99, slates: -99, keys: -99, log: -99, said: null, stage: state.stage, up: [0, 1, 2, 3].map((k) => (k < state.lids ? 1 : 0)), lights: [0, 0, 0, 0] };
  sayHere(state.stage); sayThere(state.stage); saySame(state.same);
  let clock = 0;
  const ELEVEN = 11;

  function lamp(dt) {
    let last = -1;
    for (let k = 0; k < 4; k += 1) {
      const want = k < state.lids ? 1 : 0;
      now.up[k] += Math.sign(want - now.up[k]) * Math.min(Math.abs(want - now.up[k]), dt * 1.9);
      const s = ease(now.up[k]);
      parts['lid' + k].quaternion.setFromAxisAngle(beams[k].axis, -2.35 * s - 0.05 * Math.sin(Math.PI * s));
      const b = beams[k];
      b.uniforms.uUp.value = (day ? 8.0 : 5.0) * s * (0.94 + 0.06 * Math.sin(clock * 7.1 + k));
      b.mesh.visible = s > 0.01;
      const answers = want && s > 0.75 && (k !== SLEEPER || awake(clock - now.knock) > 0.97) ? 1 : 0;
      now.lights[k] += (answers - now.lights[k]) * Math.min(1, dt * 4.5);
      if (want) last = k;
    }
    cards.set(...now.lights);
    if (last >= 0) { const [x, y, z] = beams[last].at.toArray(); extra.set(x - 0.16, y + 0.02, z, (day ? 0.028 : 0.040) * ease(now.up[last])); } else extra.w = 0;
    return now.up.reduce((a, b) => a + b, 0) / 4;
  }
  // How far its lids are up: a flutter, then half of the way (DarkWake), and only at the last mark the rest.
  function awake(t) {
    if (!state.awake) return now.knock > 0 && t < 2 ? 1 - span(t, 0, 1.6) : 0;
    if (now.knock < 0) return 1;
    return 0.42 * span(t, 0.8, 2.0) - 0.10 * Math.max(0, Math.sin(t * 2.3)) * span(t, 2.0, 2.6) * (1 - span(t, ELEVEN - 1.4, ELEVEN - 1)) + 0.58 * span(t, ELEVEN - 0.7, ELEVEN);
  }
  function sleeper(t) {
    const s = awake(t);
    const lively = now.knock > 0;
    const breath = (1 - s) * 0.045 * Math.sin(clock * 1.25);
    const blink = s > 0.98 ? Math.max(0, 1 - Math.abs(((clock * 0.23) % 1) - 0.5) * 60) : 0;
    parts.lids.rotation.x = 1.62 * Math.max(0, s - 0.95 * blink) + breath;
    uniforms.uHot.value = 0.12 + 1.0 * s;
    parts.knocker.rotation.x = state.awake && lively && t < 1.5 ? 0.85 * Math.abs(Math.sin(t * 6.6)) * (1 - span(t, 0.9, 1.45)) : 0;
    parts.hand.rotation.z = state.awake ? (lively ? even(t, 0.2, ELEVEN) : 1) * Math.PI * 2 : lively && t < 2 ? (1 - span(t, 0, 1.4)) * Math.PI * 2 : 0;
    const word = !state.awake ? 0 : lively && t < ELEVEN ? 1 : 2;
    if (word !== now.said) { now.said = word; sayAsleep(...[['starforge is asleep', 'It does not answer on the tailnet.'], ['DarkWake: half awake', 'A knock only gets you this far.'], ['Awake', 'Knock to awake: about 11 seconds.']][word]); }
  }
  function slates(t) {
    const lively = now.slates > 0;
    const { stage } = state;
    let where = stage === 1 || stage === 2 ? 1 : 0;
    if (lively && stage === 1) where = span(t, 0.1, 1.5);
    if (lively && stage === 3) where = 0.30 * Math.sin(Math.PI * even(t, 0.1, 1.3));            // it starts out, and is turned back
    if (lively && stage === 0) where = 0;
    const m = parts.capsule;
    const p = line.getPointAt(Math.min(1, Math.max(0, where)));
    const d = line.getTangentAt(Math.min(1, Math.max(0, where)));
    m.position.copy(p);
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d);
    parts.enter.rotation.x = stage === 2 && lively ? 0.17 * (span(t, 0.05, 0.22) - span(t, 0.55, 0.9) + 0.9 * (span(t, 1.0, 1.15) - span(t, 1.4, 1.75))) : 0;      // twice: it is pressed until the buffer empties
    const at = stage === 1 ? 1.45 : stage === 2 ? 1.2 : stage === 3 ? 0.7 : 0;
    if (now.stage !== stage && (!lively || t > at)) { now.stage = stage; sayHere(stage); sayThere(stage); }
    uniforms.uWet.value = now.stage === 1 ? 1 : now.stage === 2 ? 2 : now.stage === 3 ? 1 : 0;
  }
  function keys(t) {
    const s = state.same ? (now.keys > 0 ? span(t, 0.05, 1.25) : 1) : now.keys > 0 ? 1 - span(t, 0, 1.0) : 0;
    const shake = now.keys > 0 ? 0.10 * Math.sin(t * 9) * ago(Math.max(0, t - 0.2), 1.8) : 0;
    parts.one.position.copy(home.get(parts.one)); parts.one.position.x -= 0.255 * s;
    parts.two.position.copy(home.get(parts.two)); parts.two.position.x += 0.255 * s;
    parts.one.rotation.z = shake; parts.two.rotation.z = -shake * 0.8;
  }

  const it = (id) => plan.things.find((q) => q.id === id);
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      if (id === 'watch-lamp') return state.lids === 4 ? 'Let all four lids down' : state.lids === 2 && !state.awake ? 'No answer: starforge is asleep. The next is deathstar' : state.lids ? 'The next: ' + NAMES[state.lids] : it(id).work[mode];
      if (id === 'watch-sleeper') return !state.awake ? it(id).work[mode] : now.knock > 0 && clock - now.knock < ELEVEN ? 'Half awake. Give it a moment' : 'Let it go back to sleep';
      if (id === 'watch-slates') return ['Send a line to the other machine', 'It lies there unsent: press Enter', 'Send another', 'Someone is typing: leave it be'][state.stage];
      if (id === 'watch-keys' && state.same) return 'Hang them up again';
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      if (id === 'watch-lamp') { state.lids = (state.lids + 1) % 5; now.lamp = t; }
      if (id === 'watch-sleeper' && (!state.awake || !(now.knock > 0) || t - now.knock > ELEVEN)) { state.awake = !state.awake; now.knock = t; if (state.awake) { const [x, y, z] = parts.knocker.position.toArray(); puff.burst([x, y - 0.12, z - 0.02], [0, 0.1, -0.35], 0.35); } }
      if (id === 'watch-slates' && t - now.slates > 1.7) { state.stage = (state.stage + 1) % 4; now.slates = t; }
      if (id === 'watch-keys' && t - now.keys > 1.1) { state.same = !state.same; now.keys = t; saySame(state.same); }
      if (id === 'watch-log') now.log = t;
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      const flick = 1 + 0.045 * Math.sin(time * 7.7) * Math.sin(time * 3.1 + 1) + 0.03 * Math.sin(time * 14.1);
      const open = lamp(dt);
      glow.x = flick * (0.92 + 0.30 * open);
      if (!day) glow.y = 1 + 0.025 * Math.sin(time * 6.7 + 2) * Math.sin(time * 2.3);
      sleeper(t - now.knock);
      slates(t - now.slates);
      keys(t - now.keys);
      lay(done['watch-log'] ? (now.log > 0 ? span(t - now.log, 0.1, 1.5) : 1) : 0);
      if (parts.bat) { parts.bat.rotation.z = 0.07 * Math.sin(time * 1.1) + 0.02 * Math.sin(time * 2.7); parts.bat.rotation.x = 0.04 * Math.sin(time * 0.8 + 1); parts.bat.scale.x = 1 + 0.02 * Math.sin(time * 2.2); }
    },
  };
}
