// The domus: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/domus.py what they look like).
//
//   wheel   the day in eight parts, by the visitor's own clock: what happens now is at the top, and each turn brings what comes next. The board beside it says it
//   jars    the next of seven lids is lifted, what the word means comes up out of the jar, and its card says so. The seventh is only ever spelled
//   box     its lid goes up on the one word that comes first; the light in it breathes once, in and out, and only then the three steps stand up
//   pot     the lid is lifted, and the slate on the hood has chosen dinner
//   book    a leaf turns, and there are the four questions it answers. From then on it opens the post
//
// Words, hours and dishes are the public demo's (raineshandbook.com/demo), which runs on sample data; nothing here is of the family's own copy.
import { flames, shaft, sparks, steam } from './air.js';
import { paper, wicks } from './many.js';
import { KIND } from './paints.js';
import { pictures } from './pictures.js';
import { SETS, photographed } from './sets.js';

const MID = 110.5;
const TABLE = [-8.5, MID];
const CURL = 28;                                                      // braids of the rug, from its middle to its edge

// How far a spot is from the nearest crack of a net of them, in the net's own cells: plaster shrinks as mud does, into pieces with nearly straight sides.
const CRAZE = `
float craze(vec2 p) {
  vec2 i = floor(p); vec2 g = fract(p); vec2 near = vec2(0.0); float d = 8.0;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = vec2(x, y); vec2 r = c + vec2(hash(i + c + 3.1), hash(i + c + 8.7)) - g; float e = dot(r, r); if (e < d) { d = e; near = r; } }
  d = 8.0;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = vec2(x, y); vec2 r = c + vec2(hash(i + c + 3.1), hash(i + c + 8.7)) - g; vec2 to = r - near; if (dot(to, to) > 0.0001) d = min(d, dot(0.5 * (near + r), normalize(to))); }
  return d;
}
`;
// Its own surfaces, set among look.js's (as pictures.js has them): a painted garden, a floor, a braided rug, the skies of the wheel.
const KINDS = `
  } else if (kind == ${KIND.domusGarden}) {                          // a garden painted all round the room, as if its walls were not there: behind a low fence, trees in fruit and birds
    float y = p.y; bool side_ = an.x > an.z; float u = side_ ? s.x : s.x + 37.0; vec3 t;
    float hand_ = 0.004 * (noise(s * 9.0) - 0.5);
    if (y < 0.94) {
      if (NIGHTLY) {                                                    // after hours a boarded foot
        float b = floor(u / 0.165); float c = abs(fract(u / 0.165) - 0.5) * 0.165; float gr = noise(vec2(u * 60.0, y * 1.6) + hash(vec2(b, 2.0)) * 19.0);
        t = FOOT0 * (0.62 + 0.55 * hash(vec2(b, 5.0))) * (0.72 + 0.50 * gr); if (uPhotos > 0.5) t = FOOT0 * (0.70 + 0.55 * hash(vec2(b, 5.0))) * pow(max(texture2D(uColour_wood, vec2(y, u) / 0.62 + vec2(hash(vec2(b, 21.0)), hash(vec2(b, 27.0)))).rgb, 0.001) / WOODEN, vec3(0.75)); float j = smoothstep(0.0825, 0.0785 - px, c); t *= mix(0.16, 1.0, j); h = 0.006 * j; coat = 0.35; rough = 0.45;
      } else {
        float keen2_ = px; vec2 hand3_ = (vec2(noise(s * 31.0), noise(s * 31.0 + 9.0)) - 0.5) * 0.0044; u += hand3_.x; y += hand3_.y; px = max(px, 0.0008 + 0.0022 * noise(s * 11.0 + 6.0)); float nook_ = side_ ? min(p.z - LO.z, HI.z - p.z) : min(p.x - LO.x, HI.x - p.x); vec3 plain_ = FOOT0;
        float pitch = 1.18; float c = (fract(u / pitch) - 0.5) * pitch; float to_ = pitch * 0.5 - abs(c); float li = min(abs(to_ - 0.085 + hand_), min(abs(y - 0.24), abs(y - 0.83)));
        t = FOOT0 * (0.74 + 0.46 * fbm(s * vec2(2.4, 5.0))); if (to_ < 0.075) t = FOOT1 * (0.8 + 0.4 * grime); plain_ = t;
        if (to_ > 0.08 && y > 0.235 && y < 0.835) t = mix(t, FOOT2, 0.8 * smoothstep(0.0045 + px, 0.0030, li));
        float pn = floor(u / pitch) + (side_ ? 0.0 : 1.0); float lot = floor(fract(pn * 0.381966 + 0.15) * 4.0); vec2 q = vec2(c * (hash(vec2(pn, 8.0)) > 0.5 ? 1.0 : -1.0), y - 0.53); float wob = 0.006 * (noise(s * 22.0) - 0.5); q *= 1.22 - 0.42 * hash(vec2(pn, 6.0)); q.y += 0.03 * (hash(vec2(pn, 7.0)) - 0.5); if (lot > 1.5 && lot < 2.5 && hash(vec2(pn, 5.0)) > 0.5) { float turn_ = -0.95 * smoothstep(-0.02, 0.10, q.x) * smoothstep(0.0, 0.10, q.y); q = vec2(q.x * cos(turn_) - (q.y - 0.04) * sin(turn_), q.x * sin(turn_) + (q.y - 0.04) * cos(turn_) + 0.04); } float brush = 0.70 + 0.55 * noise(s * vec2(60.0, 22.0));      // in every panel something small, no two beside each other alike
        if (lot < 0.5) { float tuft = 0.0; for (int k = 0; k < 9; k++) { float a = (float(k) - 4.0) * 0.25 + 0.10 * (hash(vec2(pn, float(k))) - 0.5); float long_ = 0.34 - 0.025 * abs(float(k) - 4.0) + 0.06 * (hash(vec2(float(k), pn)) - 0.5); vec2 d = vec2(sin(a), cos(a)); float along_ = dot(q + vec2(0.0, 0.19), d); float off_ = abs(dot(q + vec2(0.0, 0.19), vec2(d.y, -d.x)) - 0.55 * along_ * along_ * sign(a) * min(1.0, abs(a))); tuft = max(tuft, smoothstep(0.003 + px, -0.001, off_ + wob - 0.012 * (1.0 - along_ / long_)) * step(0.0, along_) * step(along_, long_)); } t = mix(t, LEAF1 * 1.25 * brush, tuft * 0.92); }
        else if (lot < 1.5) { float sx = q.x - 0.045 * sin(q.y * 8.0) ; float stem = smoothstep(0.004 + px, 0.002, abs(sx) + wob) * step(abs(q.y), 0.20); float vy = (q.y + 0.20) / 0.062; float at_ = floor(vy); vec2 c2 = vec2(abs(sx) - 0.040, (fract(vy) - 0.5) * 0.062 - 0.35 * (abs(sx) - 0.02)); float leaf_ = smoothstep(px, -0.002, length(c2 * vec2(1.0, 2.6)) - 0.034 + 0.02 * max(0.0, at_ - 3.0) * 0.25 + wob) * step(0.0, vy) * step(vy, 6.5); t = mix(t, LEAF1 * 1.2 * brush, max(stem, leaf_) * 0.92); vec2 c3 = vec2(sx - 0.018 * (mod(at_, 2.0) * 2.0 - 1.0), (fract(vy) - 0.1) * 0.062); t = mix(t, FRUIT0 * 1.1, smoothstep(0.011 + px, 0.008, length(c3)) * step(1.0, vy) * step(vy, 6.5)); }
        else if (lot < 2.5) { float b = length((q - vec2(-0.02, 0.02)) * vec2(1.0, 1.9) + vec2(0.0, 0.35 * q.x)) - 0.082; float nk = max(abs(q.x - 0.055 - 0.035 * sin((q.y - 0.05) * 17.0)) - 0.011, abs(q.y - 0.115) - 0.075); b = min(b, nk); b = min(b, length((q - vec2(0.060, 0.195)) * vec2(1.0, 1.3)) - 0.021); float bk = max(abs(q.y - 0.192 + 0.12 * (q.x - 0.07)) - 0.30 * max(0.0, 0.150 - q.x) * 0.35, max(0.072 - q.x, q.x - 0.150)); float lg = min(max(abs(q.x + 0.025) - 0.0035, abs(q.y + 0.125) - 0.095), max(abs(q.x - 0.012 - 0.10 * max(0.0, -0.11 - q.y)) - 0.0035, abs(q.y + 0.125) - 0.095)); vec3 hc = vec3(0.70, 0.66, 0.56) * brush; hc = mix(hc, BIRD1 * 0.9, smoothstep(0.02, -0.02, length((q - vec2(-0.045, 0.012)) * vec2(1.0, 2.1) + vec2(0.0, 0.4 * q.x)) - 0.052)); t = mix(t, hc, smoothstep(px, -0.002, b + wob * 0.6)); t = mix(t, FRUIT0, smoothstep(px, -0.001, min(bk, lg)) * 0.95); t = mix(t, vec3(0.03), smoothstep(0.0045 + px, 0.003, length(q - vec2(0.064, 0.199)))); }      // a heron, on one leg and the other
        else { float r = length(q); float a = atan(q.x, q.y); float w_ = abs(r - 0.135); float lv = abs(fract(a / 0.2244 + (r > 0.135 ? 0.3 : 0.0)) - 0.5); float wreath = smoothstep(px, -0.002, w_ - 0.030 * (1.0 - 2.0 * lv) + wob); t = mix(t, LEAF1 * 1.2 * brush, wreath * 0.92); t = mix(t, FRUIT0, smoothstep(0.010 + px, 0.007, abs(r - 0.135)) * smoothstep(0.44, 0.47, abs(fract(a / 0.8976) - 0.5))); float mask_ = length(q * vec2(1.12, 0.92)) - 0.066; vec3 mc = vec3(0.72, 0.56, 0.38) * brush * (0.75 + 3.0 * max(0.0, -mask_)); t = mix(t, mc, smoothstep(px, -0.002, mask_)); vec2 e = vec2(abs(q.x) - 0.024, q.y - 0.012); float hole = min(length(e * vec2(1.0, 1.7)) - 0.011, length((q + vec2(0.0, 0.030)) * vec2(0.8, 1.2)) - 0.014); t = mix(t, vec3(0.06, 0.02, 0.015), smoothstep(px, -0.001, hole)); t = mix(t, vec3(0.30, 0.14, 0.06), smoothstep(0.004 + px, 0.002, abs(abs(q.x) - 0.024 + 0.0) * 0.12 + abs(q.y - 0.031 - 1.2 * (0.024 - abs(q.x)) * 0.2)) * step(abs(e.x), 0.014)); }      // a mask in a wreath
        { vec2 e = vec2(to_ - 0.125, min(y - 0.285, 0.785 - y)); float in2 = min(e.x, e.y); float along_ = e.x < e.y ? y : u; float bead = length(vec2(in2, (fract(along_ / 0.030) - 0.5) * 0.030)); t = mix(t, FOOT2 * 0.85, 0.65 * smoothstep(0.0052 + px, 0.0036, bead) * step(-0.006, in2)); vec2 cr = vec2(to_ - 0.185, min(y - 0.345, 0.725 - y)); t = mix(t, FOOT2, 0.8 * smoothstep(0.004 + px, 0.0024, abs(length(cr) - 0.021)) + 0.8 * smoothstep(0.007 + px, 0.005, length(cr))); }
        t = mix(t, plain_, 0.20 + 0.45 * smoothstep(0.50, 0.85, noise(vec2(u * 23.0, y * 61.0)))); if (nook_ < 0.062) t = FOOT1 * (0.8 + 0.4 * grime); px = keen2_; t *= 0.90 + 0.24 * noise(vec2(u * 7.0, y * 90.0)); t *= 1.0 - 0.30 * smoothstep(0.55, 0.80, fbm(s * 3.1 + 31.0)); { float lost_ = smoothstep(0.800, 0.804, fbm(s * 1.9 + 51.0) + 0.03 * (noise(s * 34.0) - 0.5)); t = mix(t, vec3(0.34, 0.23, 0.16) * (0.6 + 0.6 * noise(s * 26.0)), lost_ * 0.9); t *= 1.0 - 0.55 * smoothstep(0.790, 0.800, fbm(s * 1.9 + 51.0) + 0.03 * (noise(s * 34.0) - 0.5)) * (1.0 - lost_); }      // where boots and chairs have been at it
      }
    } else if (uPhotos > 0.5 && p.z > HI.z - 0.05 && p.x > -7.655) {       // beside the hearth an older wall was kept, and let into the new one: garlands, a mask, a snake in a basket (SOURCES.md)
      vec2 w = vec2(-4.91 - p.x, y - 1.165); vec2 big = vec2(2.62, 1.922); vec2 in2 = min(w, big - w); float e = min(in2.x, in2.y) + 0.009 * (fbm(s * 7.0) - 0.45) + 0.003 * (noise(s * 53.0) - 0.5); float jw = 0.002 + 0.010 * smoothstep(0.25, 0.85, noise(s * 5.0 + 2.0));
      t = FIELD * (0.78 + 0.40 * fbm(s * vec2(2.2, 3.4) + 3.0)); t = mix(t, FOOT2, 0.75 * smoothstep(0.0040 + px, 0.0026, abs(min(in2.x, in2.y) + 0.046 + hand_))); if (p.x < -7.615) t = FOOT1 * (0.8 + 0.4 * grime);
      t = mix(t, MORTAR * (0.50 + 0.34 * noise(s * 90.0)), smoothstep(-jw - px, -jw + 0.001, e)); t *= 1.0 - 0.45 * smoothstep(0.0030 + px, 0.0006, abs(e + jw));
      vec3 old_ = texture2D(uPainting, w / big).rgb; float kept_ = smoothstep(-0.001 - px * 0.5, 0.001 + px * 0.5, e); t = mix(t, pow(old_, vec3(1.14)) * 1.16, kept_); t *= 1.0 - 0.30 * smoothstep(0.0030 + px, 0.0004, abs(e));
      h = 0.0020 * ga.g + 0.0010 * kept_ * dot(old_, vec3(0.33)); rough = 0.94; coat = 0.0;
    } else {
      // The sky, going pale toward the fence, and four depths of leaves before it, each nearer one darker and larger. All of it by a brush: no edge is ruled, some are soft, and the paint runs out along a stroke.
      float keen_ = px; vec2 hand2_ = (vec2(noise(s * 31.0), noise(s * 31.0 + 9.0)) - 0.5) * (NIGHTLY ? 0.0016 : 0.0036) + (vec2(noise(s * 118.0), noise(s * 118.0 + 5.0)) - 0.5) * (NIGHTLY ? 0.0010 : 0.0020); u += hand2_.x; y += hand2_.y; px = max(px, 0.0009 + 0.0042 * smoothstep(0.25, 0.85, noise(s * 11.0 + 6.0)));
      t = mix(SKY1, SKY0, smoothstep(1.0, 3.2, y + 0.25 * (fbm(vec2(u * 0.7, y)) - 0.5))) * (0.90 + 0.20 * grime);
      if (NIGHTLY) { vec2 sg = floor(s / 0.11); vec2 sc = fract(s / 0.11) - 0.5; float st = step(0.80, hash(sg + 3.0)); float tw = smoothstep(0.10, 0.0, length(sc + 0.5 * (vec2(hash(sg), hash(sg + 9.0)) - 0.5)) - 0.02); t += st * tw * STARS * smoothstep(1.7, 2.6, y); }
      { float deep_ = smoothstep(2.05, 1.15, y + 0.75 * (fbm(vec2(u * 1.15, y * 1.4) + 14.0) - 0.45)); float clump_ = fbm(vec2(u, y) * 4.6 + 27.0); t = mix(t, mix(LEAF0, LEAF1, 0.45) * mix(0.46, 1.08, smoothstep(0.32, 0.60, clump_)), deep_ * SHADE_); }      // what stands behind the fence is a mass before it is leaves
      for (int L = 0; L < 4; L++) {                                     // a far grove, and before it three depths of trees, bushes at their feet
        float f = float(L); float size = 0.046 + 0.016 * f; float tp = 1.50 + 0.31 * f; float at_ = 0.31 * f; float tn = floor(u / tp + at_); vec2 tree = vec2((tn - at_ + 0.5 + 0.22 * (hash(vec2(tn, f + 3.0)) - 0.5)) * tp, 2.30 - 0.12 * f + 0.42 * hash(vec2(tn, f + 6.0))); float sort = hash(vec2(tn, 4.0 + f));
        float tx = u - tree.x - 0.045 * sin(y * 3.2 + tn * 2.0) * smoothstep(2.1, 1.3, y); float thick = (0.017 + 0.008 * f) * (1.0 + 0.7 * smoothstep(1.7, 0.9, y)) * smoothstep(tree.y + 0.10, tree.y - 0.50, y);
        if (L > 0 && y < tree.y + 0.1) { float tk = smoothstep(thick + px, thick - 0.004, abs(tx)); t = mix(t, BARK_ * (0.55 + 0.75 * smoothstep(-thick, thick, tx)) * (0.8 + 0.4 * noise(vec2(u * 90.0, y * 8.0))), tk); }
        vec2 wide_ = vec2(0.50 + 0.10 * hash(vec2(tn, f + 1.0)), 0.44 + 0.12 * hash(vec2(tn, f + 2.0)));
        if (L > 0 && length((vec2(u, y) - tree) / wide_) < 1.45) { vec2 at2_ = (vec2(u, y) - tree) / wide_; float mass_ = smoothstep(-0.05, 0.55, 1.0 - length(at2_) - 0.55 * (fbm(vec2(u, y) * 6.5 + f * 3.0) - 0.40)); t = mix(t, mix(LEAF0, LEAF1, 0.25 + 0.25 * f) * (0.52 + 0.55 * noise(vec2(u * 34.0, y * 21.0) + f * 9.0)), mass_ * (0.34 + 0.10 * f)); t *= 1.0 - 0.30 * smoothstep(0.35, 0.95, mass_) * smoothstep(1.0, 0.2, length(at2_ + vec2(0.0, 0.25)));
          vec2 at3_ = vec2(u - tree.x, y - tree.y + 0.34); float far_ = length(at3_); float way_ = atan(at3_.x, at3_.y) + 0.30 * sin(far_ * 11.0 + tn * 3.0) + 0.7 * (noise(vec2(far_ * 5.0, tn)) - 0.5); float limb_ = abs(fract(way_ * 1.15 + hash(vec2(tn, 9.0 + f))) - 0.5) / 1.15 * far_; t = mix(t, BARK_ * (0.70 + 0.4 * noise(vec2(u, y) * 40.0)), 0.80 * smoothstep(0.0025 + px, 0.0010, limb_ - 0.0075 * (1.0 - far_ / 0.75)) * step(far_, 0.75) * step(abs(way_), 1.9) * smoothstep(-0.05, 0.10, mass_)); }      // the shade a crown stands in, washed on before its leaves
        for (int k = 0; k < 2; k++) {                                   // two coats of leaves a depth, so none stands in rows
          vec2 g = vec2(u, y) / size + vec2(0.5, 0.37) * float(k) + f * 7.3; float sway = 0.45 * sin(floor(g.y) * 2.1); g.x += sway; vec2 id = floor(g); vec2 c = fract(g) - 0.5; float r1 = hash(id + f * 31.0 + float(k) * 11.0); float r2 = hash(id + 4.7 + f);
          vec2 mid_ = (id + 0.5 - vec2(sway, 0.0) - f * 7.3 - vec2(0.5, 0.37) * float(k)) * size; vec2 from_ = (mid_ - tree) / wide_; float crown = L > 0 ? 1.0 - length(from_) - 0.34 * (fbm(mid_ * 4.5 + f * 3.0) - 0.40) : -1.0; float hedge = (L > 0 ? 1.30 - 0.05 * f + 0.34 * noise(vec2(mid_.x * 1.9 + f * 5.0, 3.0)) : 1.62 + 0.62 * noise(vec2(mid_.x * 0.8, 1.0)) + 0.16 * noise(vec2(mid_.x * 5.0, 2.0))) - mid_.y;
          float in_ = step(0.0, max(crown, hedge)) * step(0.06 + 0.10 * f, hash(id + 0.5 + f)); if (in_ < 0.5) continue; c += 0.12 * (vec2(r1, r2) - 0.5); float a = (r1 - 0.5) * 4.4 + 0.6; vec2 q = vec2(c.x * cos(a) + c.y * sin(a), c.y * cos(a) - c.x * sin(a)); float dry_ = noise(vec2(q.x * 3.2, q.y * 19.0) + id * 3.7); float lf = abs(q.y + 0.10 * q.x * q.x * (r2 - 0.5) * 6.0) - (0.15 + 0.11 * r2) * (1.0 - pow(abs(q.x) / 0.43, 1.4 + 0.8 * r1)) + 0.05 * (dry_ - 0.5); float pl = px / size;
          float leaf_ = smoothstep(pl, -pl * 0.6, lf) * step(abs(q.x), 0.43) * in_; vec3 lc = mix(LEAF0, mix(LEAF1, LEAF2, r2), f / 3.0) * (0.62 + 0.72 * r1); lc *= 0.80 + 0.34 * smoothstep(-0.14, 0.16, q.y + 0.10 * (dry_ - 0.5)) + 0.22 * (dry_ - 0.5); leaf_ *= L > 0 ? 1.0 : 0.16 + 0.84 * smoothstep(0.40, 0.66, fbm(mid_ * vec2(3.1, 4.3) + 41.0)); leaf_ *= (0.80 + 0.05 * f) * (1.0 - 0.60 * smoothstep(0.55, 0.90, dry_ + 0.35 * q.x)); lc *= crown > hedge ? 0.72 + 0.45 * smoothstep(-0.7, 0.8, from_.y - 0.5 * from_.x) : 0.92; lc = mix(lc, lc * vec3(1.55, 1.42, 0.85), step(0.80, hash(id + 13.0)) * step(0.5, f)); lc = mix(lc, SKY1, 0.30 * (1.0 - f / 3.0));
          t = mix(t, lc, leaf_);
        }
        if (L > 0) {                                                    // what hangs in it: gold in one tree, red in the next; and white flowers low down
          vec2 g = vec2(u, y) / 0.135 + f * 3.1; vec2 id = floor(g); vec2 c = (fract(g) - 0.5 + 0.5 * (vec2(hash(id + 1.0), hash(id + 2.0)) - 0.5)) * 0.135; vec2 mid_ = vec2(u, y) - c; float has = step(0.60, hash(id + 8.0 + f)) * step(length((mid_ - tree) / wide_), 0.92); float r = 0.021 + 0.008 * hash(id); float d = length(c); vec3 fc = sort > 0.45 ? FRUIT0 : FRUIT1;
          t *= 1.0 - 0.30 * has * smoothstep(r + 0.014, r - 0.004, length(c + vec2(-0.006, 0.010))); fc *= 0.58 + 0.75 * smoothstep(r, -r, c.x * 0.7 - c.y); fc *= 0.86 + 0.28 * noise(c * 170.0 + id); t = mix(t, fc, 0.94 * has * smoothstep(r + px, r - 0.003, d)); t = mix(t, mix(fc, vec3(1.0, 0.92, 0.76), 0.55), has * smoothstep(0.0085 + px, 0.002, length((c - vec2(-0.26, 0.34) * r) * vec2(1.0, 1.7))) * 0.55); give += FRUIT0 * GLOWING * has * (smoothstep(r + px, r - 0.004, d) * 0.9 + 0.22 * exp(-d * d * 1500.0));
          vec2 g2 = vec2(u, y) / 0.092 + f * 1.7; vec2 i2 = floor(g2); vec2 c2 = fract(g2) - 0.5 + 0.34 * (vec2(hash(i2 + 5.0), hash(i2 + 6.0)) - 0.5); float a2 = atan(c2.y, c2.x); float d2 = length(c2); float fl = step(0.84, hash(i2 + 7.0 + f)) * step((i2.y + 0.5 - f * 1.7) * 0.092, 1.44 - 0.05 * f); t = mix(t, FLOWER * (0.8 + 0.4 * hash(i2)), fl * smoothstep(0.03, -0.01, d2 - 0.19 - 0.07 * cos(a2 * 5.0))); t = mix(t, FRUIT1, fl * smoothstep(0.075, 0.055, d2)); }
      }
      { vec2 g = vec2(u / 1.37, (y - 1.35) / 0.62); vec2 id = floor(g); vec2 c = (fract(g) - 0.5) * vec2(1.37, 0.62) - 0.30 * (vec2(hash(id + 1.5), 0.4 * hash(id + 2.5)) - vec2(0.5, 0.2)); float has = step(0.46, hash(id + 6.5)) * step(1.35, y) * step(y, 3.2) * (uPhotos > 0.5 && p.z > HI.z - 0.05 && p.x > -8.10 ? 0.0 : 1.0); float sg = hash(id + 3.5) > 0.5 ? 1.0 : -1.0; c.x *= sg;      // birds
        float b = length(c * vec2(1.0, 1.75) + vec2(0.0, 0.25 * c.x)) - 0.052; b = min(b, length(c - vec2(0.045, 0.030)) - 0.022); float tail = max(abs(c.y + 0.012 + 0.34 * (c.x + 0.05)) - 0.0105 - 0.05 * (c.x + 0.05), max(c.x + 0.03, -c.x - 0.118)); b = min(b, tail); float beak = max(abs(c.y - 0.029) - 0.35 * (0.086 - c.x), 0.062 - c.x); vec3 bc = hash(id + 9.5) > 0.5 ? BIRD0 : BIRD1;
        vec3 own_ = bc * (0.70 + 0.35 * noise(c * 90.0)); own_ = mix(own_, mix(bc, vec3(0.86, 0.80, 0.66), 0.62), 0.80 * smoothstep(0.004, -0.030, c.y - 0.30 * (c.x - 0.02) + 0.008 * noise(c * 120.0)) * step(-0.045, c.x)); vec2 w3_ = (c + vec2(0.020, -0.002)) * vec2(1.0, 2.0) + vec2(0.0, 0.45 * c.x); float wing_ = smoothstep(0.040, 0.030, length(w3_)); own_ = mix(own_, bc * (0.42 + 0.34 * smoothstep(0.25, 0.60, abs(fract((c.y * 1.0 + c.x * 0.42) / 0.0095) - 0.5) * 2.0)), 0.85 * wing_);
        t = mix(t, own_, 0.92 * has * smoothstep(px, -0.0025, b)); t = mix(t, FRUIT0, has * smoothstep(px, -0.001, beak)); t = mix(t, vec3(0.02), has * smoothstep(0.0040 + px, 0.0025, length(c - vec2(0.050, 0.034)))); }
      if (y < 1.30) {                                                   // the fence, of split canes, and its shadow on the leaves
        vec2 q = vec2(u, y - 0.98); float net = min(abs(fract((q.x + q.y) / 0.16) - 0.5), abs(fract((q.x - q.y) / 0.16) - 0.5)) * 0.16; vec2 qs = q + vec2(0.012, -0.012); float shade_ = min(abs(fract((qs.x + qs.y) / 0.16) - 0.5), abs(fract((qs.x - qs.y) / 0.16) - 0.5)) * 0.16;
        t *= 1.0 - 0.45 * smoothstep(0.012, 0.004, shade_); t = mix(t, CANE * (0.70 + 0.5 * noise(s * 70.0)), (0.62 + 0.34 * noise(s * 19.0 + 3.0)) * smoothstep(0.0066 + px, 0.0045 - 0.5 * px, net)); float rail_ = abs(q.y - 0.295); t = mix(t, CANE * (1.10 - 20.0 * abs(rail_)) * (0.82 + 0.3 * noise(vec2(u * 9.0, y * 120.0))), 0.92 * smoothstep(0.0135 + px, 0.0115, rail_)); }
      if (uPhotos > 0.5 && p.x < LO.x + 0.05 && abs(s.x - 107.96) < 0.30) {      // behind the portrait a plain ground, arched, for her to stand out from
        vec2 c = vec2(s.x - 107.96, y - 1.62); float d = (c.y < 0.0 ? abs(c.x) : length(c)) - 0.236 + hand_ * 0.6; t = mix(t, GROUND_ * (0.86 + 0.20 * fbm(s * 2.4 + 9.0)), smoothstep(px, -px, d)); t = mix(t, FOOT2, 0.85 * smoothstep(0.0042 + px, 0.0028, abs(d + 0.022))); t = mix(t, FOOT1, smoothstep(0.009 + px, 0.007, abs(d)));
      }
      if (y > 3.22) t = FOOT0 * 0.95;
      if (p.z > HI.z - 0.05) { float up_ = clamp((y - 0.95) / 0.95, 0.0, 1.0); float plume = abs(s.x + 9.2 + 0.10 * (fbm(vec2(y * 3.0, 2.0)) - 0.45)) - (0.08 + 0.34 * up_) + 0.30 * (fbm(s * vec2(4.0, 1.8) + 6.0) - 0.45); t = mix(t, t * vec3(0.20, 0.18, 0.17), smoothstep(0.42, -0.30, plume) * smoothstep(0.0, 0.70, up_) * 0.88); }      // smoke, over the hearth
      t *= 1.0 + 0.22 * ga.g + 0.14 * gb.b; t *= 1.0 - 0.12 * smoothstep(0.48, 0.80, fbm(vec2(s.x * 3.1 + 0.6 * fbm(s * 2.0), s.y * 0.9) + 21.0)) * smoothstep(1.0, 2.6, y);
      float gone = fbm(s * 0.72 + 23.0); float ragged = 0.790 + 0.030 * noise(s * 8.0); float off = smoothstep(ragged, ragged + 0.006 + px, gone); t = mix(t, vec3(0.42, 0.36, 0.28) * (0.75 + 0.45 * grime + ga.r) * (1.0 - 0.45 * smoothstep(ragged + 0.03, ragged, gone)), off);
      px = keen_; h = 0.0007 * ga.g + 0.0060 * noise(s * 5.0 + 5.0) + 0.0016 * noise(s * vec2(13.0, 17.0) + 2.0) - 0.004 * off; rough = mix(0.58, 0.95, off); coat = 0.16 * (1.0 - off);
    }
    col = t * mix(vec3(0.62, 0.56, 0.52), vec3(1.0), smoothstep(0.0, 0.30, y + 0.12 * grime));
  } else if (kind == ${KIND.domusFloor}) {
    float path = smoothstep(1.15, 0.2, abs(s.y - uDoor.y) - 0.35 * noise(s * 0.8)) * smoothstep(5.4, 3.0, uDoor.x - s.x); vec2 w2 = s - TUB; path = max(path, 0.8 * smoothstep(0.7, 0.1, abs(max(abs(w2.x) - 0.1, abs(w2.y) - 0.7) - 1.25)));
    if (NIGHTLY) {                                                      // after hours wide old boards, rubbed bright where feet go
      float bw = 0.235; float b = floor(s.y / bw); float cc = fract(s.y / bw); float run = s.x / 2.4 + 7.0 * hash(vec2(b, 3.0)); float bi = floor(run); float e_ = min(fract(run), 1.0 - fract(run)) * 2.4; float j = smoothstep(0.0, 0.006 + px, min(min(cc, 1.0 - cc) * bw, e_)); float id = hash(vec2(b, bi));
      float gr = noise(vec2(s.x * 1.5, s.y * 58.0 + 2.2 * noise(vec2(s.x * 1.1, s.y * 6.0))) + id * 31.0); float fine = noise(vec2(s.x * 7.0, s.y * 210.0) + id * 9.0) - 0.5; fine *= 1.0 - smoothstep(0.002, 0.010, px); vec2 kn = vec2(fract(s.x * 0.8 + id * 5.0) - 0.5, (cc - 0.3 - 0.4 * id) * 0.30); float knot = smoothstep(0.050, 0.012, length(kn * vec2(1.1, 1.0)));
      col *= (0.66 + 0.52 * id) * (0.70 + 0.52 * gr + 0.22 * fine); col *= 1.0 - 0.55 * knot; col = mix(col * vec3(0.66, 0.60, 0.58), col * 1.22, clamp(path + 0.4 * (grime - 0.4), 0.0, 1.0)); float nail_ = smoothstep(0.0062 + px, 0.0048, length(vec2(e_ - 0.045, (abs(cc - 0.5) - 0.32) * bw))); col = mix(col, vec3(0.020, 0.018, 0.020), nail_); col *= mix(0.14, 1.0, j);
      rough = mix(0.56, 0.27, path) + 0.14 * gr; rough = mix(1.0, rough, j); coat = (0.35 + 0.45 * path) * j; h = 0.0045 * j + 0.0014 * gr + 0.0012 * id; deep = mix(0.75, 1.0, j);
    } else {                                                            // by day pounded tile in lime, rows of white cubes let into it: a border of keys, a net of diamonds
      float grit = noise(s * 95.0); col *= 0.80 + 0.36 * grime + 0.20 * (grit - 0.5); float near_ = 1.0 - smoothstep(0.003, 0.014, px); float chip = 0.0;      // crushed tile and stone in it, of every size, ground flat
      for (int k = 0; k < 3; k++) { float cell = 0.044 - 0.013 * float(k); vec2 v_ = s / cell + 7.7 * float(k); vec2 id = floor(v_); vec2 c = fract(v_) - 0.5 - 0.34 * (vec2(hash(id + 1.0), hash(id + 2.0)) - 0.5); float a = 6.28 * hash(id + 3.0); c = vec2(c.x * cos(a) + c.y * sin(a), c.y * cos(a) - c.x * sin(a)); vec2 q = abs(c) * vec2(1.0, 1.25 + 0.9 * hash(id + 4.0)); float d = max(max(q.x, q.y), 0.72 * (q.x + q.y) + 0.12 * c.x) - (0.13 + 0.20 * hash(id + 5.0)); float on_ = smoothstep(0.035, -0.035, d + 0.05 * (noise(s * 160.0) - 0.5)) * step(0.34, hash(id + 6.0)) * near_; float lot = hash(id + 7.0); vec3 cc_ = lot < 0.45 ? vec3(0.44, 0.20, 0.12) : lot < 0.72 ? vec3(0.27, 0.105, 0.065) : lot < 0.90 ? vec3(0.47, 0.35, 0.24) : vec3(0.40, 0.36, 0.31); col = mix(col, cc_ * (0.80 + 0.40 * hash(id + 8.0)), on_ * 0.78); chip = max(chip, on_); }
      vec2 wall_ = min(s - LO.xz, HI.xz - s); float dw = min(wall_.x, wall_.y); float run_ = wall_.x < wall_.y ? s.y - TUB.y : s.x - TUB.x; float cube = 0.0135; float white = 0.0;
      if (dw > 0.52) { vec2 q = s - TUB; float pitch = 0.36; vec2 d = vec2(q.x + q.y, q.x - q.y) / (pitch * 1.41421); vec2 g = fract(d) - 0.5; float lx = abs(g.x) * pitch; float ly = abs(g.y) * pitch; float on = min(lx, ly); vec2 al = d * pitch / (cube * 2.6); float di = abs(fract(lx < ly ? al.y : al.x) - 0.5); white = smoothstep(cube * 0.52 + px, cube * 0.40, on) * smoothstep(0.24, 0.19, di); }
      else if (dw > 0.13) { float w = (dw - 0.13) / 0.052; float c_ = run_ / 0.052; vec2 k = vec2(mod(floor(c_), 8.0), floor(w)); float m = 0.0; if (k.y < 0.5 || k.y > 5.5) m = 1.0; else if (k.x < 0.5) m = step(k.y, 4.5); else if (k.x < 5.5 && k.y > 3.5 && k.y < 4.5) m = 1.0; else if (k.x > 4.5 && k.x < 5.5 && k.y > 1.5) m = 1.0; else if (k.x > 1.5 && k.x < 5.5 && k.y > 1.5 && k.y < 2.5) m = 1.0;
        vec2 fc_ = abs(fract(vec2(c_, w)) - 0.5) * 0.052; vec2 half_ = abs(fract(vec2(c_, w) * 2.0) - 0.5) * 0.026; white = m * smoothstep(0.0122 + px * 0.5, 0.0108, max(half_.x, half_.y)); if (w > 7.0) white = 0.0; }
      float lost = step(dw > 0.52 ? 0.90 : 0.985, hash(floor(s / 0.05) + 2.0)); white *= 1.0 - lost; vec3 st = vec3(0.70, 0.66, 0.57) * (0.78 + 0.35 * hash(floor(s / 0.036))); col = mix(col, st, white); float stain = smoothstep(0.50, 0.78, fbm(s * 1.3 + 3.0)); col *= 1.0 - 0.34 * stain; col *= mix(0.80, 1.16, path); col *= mix(0.55, 1.0, smoothstep(0.0, 0.25, dw));
      float crack = smoothstep(0.0020 + px * 0.5, 0.0005, abs(fbm(s * 0.95 + 13.0) - 0.5)) * smoothstep(0.58, 0.74, noise(s * 0.5 + 4.0)); col *= 1.0 - 0.45 * crack; rough = mix(0.52, 0.24, path) + 0.12 * grit; coat = 0.35 + 0.45 * path; h = 0.0006 * grit + 0.0006 * chip + 0.0009 * white - 0.002 * crack; }
  } else if (kind == ${KIND.domusRug}) {                             // a rug of rags, braided and wound round from its middle
    vec2 q = s - TUB; float r = length(q); float pitch = 1.96 / BRAIDS; float row = floor(r / pitch); float w = fract(r / pitch) - 0.5; float n_ = 3.0 * max(1.0, floor(6.28319 * (row + 0.5) * pitch / 0.29)); float run = (atan(q.y, q.x) / 6.28319 + 0.5) * n_ + 1.5 * mod(row, 2.0);      // three strands to a braid, each over the last
    float side1 = w > 0.0 ? 1.0 : 0.0; float t1 = run - 1.15 * abs(w) + 0.5 * side1; float strand = mod(floor(t1) + side1, 3.0); float f1 = fract(t1); float lot = floor(row / 3.0); float one = floor(hash(vec2(lot, 3.0)) * 5.0); float two = mod(one + 1.0 + floor(hash(vec2(lot, 9.0)) * 4.0), 5.0); float which = strand < 0.5 ? two : one; if (r > 1.96 - 2.0 * pitch) which = 0.0;
    vec3 dyeing = which < 0.5 ? RAG0 : which < 1.5 ? RAG1 : which < 2.5 ? RAG2 : which < 3.5 ? RAG3 : RAG4;
    float thread = noise(vec2(t1 * 16.0, w * 9.0 + row)); float round_ = sqrt(max(0.0, 1.0 - pow(abs(w) * 1.98, 2.0))); float cross_ = pow(sin(3.14159 * f1), 0.45) * smoothstep(0.0, 0.10, abs(w) + 0.05); float soft_ = 1.0 - smoothstep(0.006, 0.030, px);
    col = dyeing * (0.68 + 0.42 * thread + 0.24 * hash(vec2(floor(t1), row + 40.0 * side1))) * mix(0.72, mix(0.30, 1.0, round_) * mix(0.42, 1.0, cross_), soft_); col *= 0.84 + 0.30 * grime; float trod = smoothstep(0.35, 0.0, abs(r - 1.45)); col = mix(col, vec3(dot(col, vec3(0.33))) * 1.25, 0.20 * trod); h = (0.009 * round_ + 0.006 * cross_) * soft_; coat = 0.0; rough = 1.0;
  } else if (kind == ${KIND.domusDay}) {                             // the wheel of the day: eight skies, each at its own hour, with land under it
    vec2 q = vec2(-vO.z, vO.y); float r = length(q); float a = atan(q.x, q.y); float n_ = floor(a / 0.785398 + 0.5); float k_ = mod(n_ + 8.0, 8.0); float b = a - n_ * 0.785398; vec2 c = r * vec2(sin(b), cos(b)); float up_ = c.y;      // its own up is away from the middle
    vec3 hi_ = k_ < 0.5 ? vec3(0.30, 0.42, 0.66) : k_ < 1.5 ? vec3(0.22, 0.47, 0.72) : k_ < 2.5 ? vec3(0.14, 0.44, 0.74) : k_ < 3.5 ? vec3(0.10, 0.42, 0.72) : k_ < 4.5 ? vec3(0.16, 0.20, 0.42) : k_ < 5.5 ? vec3(0.15, 0.44, 0.66) : k_ < 6.5 ? vec3(0.32, 0.20, 0.40) : vec3(0.030, 0.045, 0.16);
    vec3 lo_ = k_ < 0.5 ? vec3(0.96, 0.52, 0.24) : k_ < 1.5 ? vec3(0.86, 0.72, 0.44) : k_ < 2.5 ? vec3(0.60, 0.76, 0.72) : k_ < 3.5 ? vec3(0.66, 0.78, 0.70) : k_ < 4.5 ? vec3(0.42, 0.40, 0.58) : k_ < 5.5 ? vec3(0.82, 0.74, 0.46) : k_ < 6.5 ? vec3(0.94, 0.38, 0.16) : vec3(0.12, 0.13, 0.34);
    bool dim_ = k_ > 6.5 || abs(k_ - 4.0) < 0.5; float land = 0.44 + 0.030 * sin(b * 16.0 + k_ * 2.0) + 0.016 * sin(b * 37.0 + k_); vec3 t = mix(lo_, hi_, smoothstep(0.46, 0.92, up_)); t *= 0.90 + 0.22 * noise(vec2(c.x * 9.0, c.y * 30.0) + k_); float cloud = smoothstep(0.56, 0.72, fbm(vec2(c.x * 5.0 + k_ * 7.0, up_ * 17.0))); if (!dim_) t = mix(t, vec3(0.92, 0.88, 0.80), 0.55 * cloud);
    if (dim_) { vec2 sg = floor(c / 0.045); vec2 sc = fract(c / 0.045) - 0.5; t += step(0.74, hash(sg + k_)) * smoothstep(0.15, 0.03, length(sc)) * vec3(0.9, 0.8, 0.5); }
    vec3 ground_ = mix(vec3(0.10, 0.19, 0.07), vec3(0.24, 0.30, 0.11), smoothstep(0.20, 0.46, up_)); if (dim_ || k_ > 5.5) ground_ *= vec3(0.45, 0.45, 0.72); float furrow = 0.5 + 0.5 * sin((b * 60.0) / (0.4 + up_)); ground_ *= 0.85 + 0.20 * furrow; t = mix(t, ground_, smoothstep(land + px, land - px, up_)); t = mix(t, ground_ * 1.5, smoothstep(0.006 + px, 0.002, abs(up_ - land)));
    float cr = smoothstep(0.0022 + px, 0.0006, abs(fbm(c * 7.0 + k_ * 3.0) - 0.5)) * 0.35; col = t * (1.0 - cr) * (0.92 + 0.25 * ga.r) * SKIES; rough = 0.42; coat = 0.35; h = 0.0006 * ga.g;
    float now_ = smoothstep(0.42, 0.36, abs(atan(sin(a + uCards.x), cos(a + uCards.x)))); give += col * now_ * uCards.y; col *= mix(0.80, 1.0, now_);
  } else if (kind == ${KIND.domusSky}) {                             // what shows by the round windows, and up the well: sky, and in a window the town's own hills
    vec2 q = an.y > 0.5 ? p.xz : vec2(p.z, p.y); float cloud = smoothstep(0.48, 0.72, fbm(q * (an.y > 0.5 ? vec2(1.4, 1.9) : vec2(2.6, 6.5)) + 4.0)); vec3 t = vPaint.rgb;
    if (an.y < 0.5) t = mix(NIGHTLY ? vec3(0.13, 0.08, 0.20) : vec3(0.80, 0.80, 0.72), t, smoothstep(1.98, 2.50, p.y));
    t = mix(t, NIGHTLY ? t * 1.7 : vec3(0.95, 0.94, 0.90), cloud * (NIGHTLY ? 0.5 : 0.8));
    if (an.y < 0.5) {
      if (NIGHTLY) { vec2 sg = floor(q / 0.05); vec2 sc = fract(q / 0.05) - 0.5; t += step(0.84, hash(sg)) * smoothstep(0.10, 0.03, length(sc)) * vec3(0.9, 0.8, 0.55); }
      float far_ = 2.07 + 0.050 * sin(q.x * 5.0) + 0.018 * sin(q.x * 17.0); float near_ = 1.98 + 0.045 * sin(q.x * 7.0 + 2.0); vec3 hill = NIGHTLY ? vec3(0.025, 0.040, 0.085) : vec3(0.30, 0.42, 0.40);
      t = mix(t, hill, smoothstep(0.004, -0.004, q.y - far_)); t = mix(t, hill * vec3(0.55, 0.70, 0.42), smoothstep(0.004, -0.004, q.y - near_));
      float cn = floor(q.x / 0.13); float cx_ = (fract(q.x / 0.13) - 0.5) * 0.13 + 0.05 * (hash(vec2(cn, 1.0)) - 0.5); float tall_ = 0.11 + 0.14 * hash(vec2(cn, 2.0)); float up_ = (q.y - near_ + 0.02) / tall_; float cy_ = 0.017 * sqrt(max(0.0, sin(3.14159 * clamp(pow(clamp(up_, 0.0, 1.0), 0.6), 0.0, 1.0)))); t = mix(t, hill * vec3(0.30, 0.42, 0.24), step(0.40, hash(vec2(cn, 4.0))) * step(0.0, up_) * step(up_, 1.0) * smoothstep(0.003, -0.002, abs(cx_) - cy_));      // cypresses
    }
    col = vec3(0.0); give = t * (NIGHTLY ? 1.0 : 1.15); rough = 1.0;
  } else if (kind == ${KIND.domusJar}) {                             // a jar of coloured glass, and what is in it: puffs, crackers, sweets, or juice
    float own_ = tone_ * 5.0 + 0.002; float lot = floor(fract(own_) * 6.0); vec3 g = dye((floor(own_) + 0.5) / 5.0 * 0.8333 + 0.02); float nv_ = max(dot(n0, -way), 0.0); vec2 across_ = normalize(vec2(-way.z, way.x)); float t_ = dot(normalize(n0.xz + 1e-4), across_); float side1 = step(abs(n0.y), 0.6);
    float streak = smoothstep(0.075, 0.015, abs(t_ + 0.52)) + 0.5 * smoothstep(0.04, 0.01, abs(t_ - 0.72)); vec3 in_ = g * (0.05 + 0.10 * (1.0 - nv_)); float bright = NIGHTLY ? 0.92 : 1.55;
    if (vPaint.a > 0.20) { in_ = mix(g * 0.55, vec3(1.0, 0.80, 0.34), 0.85 * pow(nv_, 3.0) * smoothstep(0.17, 0.02, abs(vO.y - 2.40))); in_ *= 0.75 + 0.35 * fbm(vO.xy * 30.0); bright = 1.6; }      // the lantern: what burns in it shows through
    else if (vPaint.a > 0.09) {
      vec2 u_ = vec2(atan(n0.x, n0.z) * 0.085, vO.y); in_ = g * 0.10; vec3 pale = vec3(dot(g, vec3(0.4))) + 0.25 * g + 0.15;
      if (lot > 4.5) { in_ = g * (0.40 + 0.42 * nv_ + 0.16 * fbm(u_ * vec2(18.0, 9.0) + vec2(uTime * 0.03, -uTime * 0.02))); vec2 c = fract(u_ / 0.021) - 0.5; vec2 id = floor(u_ / 0.021); c += 0.5 * (vec2(hash(id), hash(id + 3.0)) - 0.5); float rr = 0.05 + 0.11 * hash(id + 4.0); float in2 = length(c); in_ += (0.25 + g) * step(0.66, hash(id + 7.0)) * (0.30 * smoothstep(0.05, 0.0, abs(in2 - rr)) + 0.55 * smoothstep(0.035, 0.0, length(c - rr * vec2(-0.4, 0.4)))); }
      else { float big = lot < 0.5 ? 0.027 : lot < 1.5 ? 0.017 : lot < 2.5 ? 0.027 : lot < 3.5 ? 0.024 : 0.020;
        for (int k = 0; k < 3; k++) { vec2 v_ = u_ / big + vec2(0.5, 0.37) * float(k) + 5.0 * float(k); v_.x += 0.5 * mod(floor(v_.y), 2.0); vec2 id = floor(v_); vec2 c = fract(v_) - 0.5; c += 0.34 * (vec2(hash(id + 1.0), hash(id + 2.0)) - 0.5); float a = 6.28 * hash(id + 5.0); if (lot > 1.5 && lot < 2.5) a *= 0.12; c = vec2(c.x * cos(a) + c.y * sin(a), c.y * cos(a) - c.x * sin(a));
          float d; float lump; if (lot < 0.5) { c *= vec2(0.78, 1.30); c.y += 0.25 * c.x * c.x * 4.0 - 0.06; d = length(c) / 0.47; lump = sqrt(max(0.0, 1.0 - d * d)); } else if (lot < 1.5) { d = length(c) / 0.46; lump = sqrt(max(0.0, 1.0 - d * d)); } else if (lot < 2.5) { vec2 q = abs(c); d = max(max(q.x, q.y) / 0.37, (q.x + q.y) / 0.62); lump = 0.72 - 0.35 * smoothstep(0.80, 0.98, d) - 0.45 * smoothstep(0.05, 0.02, min(length(q - vec2(0.13)), length(c))); }
          else if (lot < 3.5) { float r = length(c); d = abs(r - 0.29) / 0.145; lump = sqrt(max(0.0, 1.0 - d * d)); } else { d = max(abs(c.x) / 0.50, abs(c.y) / 0.115); lump = sqrt(max(0.0, 1.0 - pow(abs(c.y) / 0.115, 2.0))); }
          vec3 one = mix(g, pale, 0.40 * hash(id + 9.0)) * (0.28 + 0.87 * lump) * (0.55 + 0.225 * float(k)); in_ = mix(in_, one, smoothstep(1.0, 0.90, d) * step(0.10, hash(id + 11.0))); } }
      in_ *= 0.55 + 0.55 * smoothstep(0.0, 0.7, nv_);
    }
    give = (in_ * bright + g * 0.55 * pow(1.0 - nv_, 2.6)) * GEM * vKind.z + (0.35 + 0.65 * g) * 0.42 * streak * GEM * side1; col = in_ * 0.42; coat = 1.0;
`;
// The portrait, a scan of a Roman girl's (SOURCES.md, sets.js scans): domus.py GAZE, scan.py SCANS.
const BUST = { picture: 'uBust', paint: 'statuary', high: 0.455, gaze: (74 * Math.PI) / 180, stone: 'marble' };
// Where colour is done, after the photographs: what age did to the garden, and to the red foot under it. It is one wall: what has happened to the plaster has happened to the paint on it.
const AGED = `
  bool old_ = p.z > HI.z - 0.05 && p.x > -7.655 && p.y > 0.94 && uPhotos > 0.5;       // the wall beside the hearth, which has its own age
  if (kind == ${KIND.domusGarden} && !(NIGHTLY && p.y < 0.94)) {
    float near2_ = 1.0 - smoothstep(0.0012, 0.0060, px); float slow_ = fbm(s * 1.05 + 61.0); float mid_ = fbm(s * 4.3 + 17.0); float grit_ = noise(s * 210.0);
    float foot_ = p.y < 0.94 ? 0.34 : 1.0; if (uPhotos > 0.5 && p.x < LO.x + 0.05) { vec2 c = vec2(s.x - 107.96, p.y - 1.62); foot_ *= mix(0.03, 1.0, smoothstep(0.255, 0.285, c.y < 0.0 ? abs(c.x) : length(c))); }      // a dark ground lets less of the wall through, and was painted twice
    float thin_ = smoothstep(0.40, 0.70, slow_ + 0.25 * (mid_ - 0.5)); float up_ = ga.g + 0.6 * gb.b + 0.10 * (grit_ - 0.5) + 0.16 * (noise(s * 9.0 + 4.0) - 0.5);      // the high spots, where hands and brooms got at it
    float rub_ = mix(0.35, smoothstep(-0.030, 0.150 + 9.0 * px, up_ + 0.09 * (thin_ - 0.55)), 0.35 + 0.65 * near2_); float gone_ = 0.06 + 0.40 * thin_ * rub_;
    gone_ += 0.15 * smoothstep(0.55, 0.95, noise(vec2(s.x * 6.0 + 3.0 * mid_, s.y * 46.0))) * (0.4 + thin_) * smoothstep(0.3, 0.9, foot_);
    float chip_ = 0.62 * noise(s * vec2(8.0, 10.0) + 3.0) + 0.24 * noise(s * 37.0 + 1.0) + 0.14 * noise(s * 97.0 + 5.0) + 0.60 * (slow_ - 0.53) - (NIGHTLY ? 0.03 : 0.0) - 0.30 * (1.0 - foot_); float off_ = smoothstep(0.735, 0.755 + 2.0 * px, chip_); float lip_ = smoothstep(0.690, 0.737, chip_) * (1.0 - off_);
    vec3 wall_ = RUBBED * (0.66 + 0.40 * grime + 0.7 * ga.g + 0.4 * gb.b);
    if (old_) { L3.z *= 0.58; }                                         // what comes in by the window beside it lies on it slantwise, and bleached a third of it
    else {
      col = mix(vec3(dot(col, vec3(0.30, 0.59, 0.11))), col, AGE) * mix(vec3(1.0), vec3(1.03, 1.0, 0.93), 0.8);
      col = mix(col, wall_, clamp(gone_ * foot_, 0.0, 0.80)); col = mix(col, wall_ * (0.92 - 0.20 * lip_), off_ * 0.80); col *= 1.0 - 0.12 * lip_ * near2_; h -= 0.0004 * off_;
      float few_ = smoothstep(0.50, 0.62, noise(s * 0.85 + 13.0)) * smoothstep(0.42, 0.62, noise(s * 3.1 + 7.0)); float many_ = smoothstep(0.50, 0.68, noise(s * 1.4 + 33.0)) * smoothstep(0.30, 0.55, noise(s * 13.0 + 2.0)) * near2_; float crack_ = 0.0;
      if (few_ + many_ > 0.001) {                                       // no crack is looked for where none may be
        vec2 cw_ = s + 0.11 * vec2(fbm(s * 3.4) - 0.45, fbm(s * 3.4 + 9.0) - 0.45) + 0.020 * vec2(noise(s * 17.0) - 0.5, noise(s * 17.0 + 4.0) - 0.5);
        if (few_ > 0.001) crack_ = smoothstep(0.0011 + 0.7 * px, 0.0002, craze(cw_ * vec2(1.7, 1.35)) / 1.5) * few_ * (0.55 + 0.45 * mid_);
        if (many_ > 0.001) crack_ = max(crack_, 0.55 * smoothstep(0.0007 + 0.6 * px, 0.0001, craze(cw_ * 9.5 + 4.0) / 9.5) * many_);
      }
      col *= 1.0 - 0.52 * crack_; h -= 0.0012 * crack_;
      rough = mix(rough, 0.95, 0.85 * foot_); coat *= 1.0 - 0.9 * foot_;
    }
  }
  if (bust_) { rough = mix(rough, NIGHTLY ? 0.56 : 0.40, 0.9 * uPhotos); if (NIGHTLY) { col *= mix(vec3(1.0), vec3(1.42, 1.48, 1.02), uPhotos); coat = mix(coat, 0.08, uPhotos); } }
`;
// Which photographs lie on what (sets.js): the paints they were judged on, each beside itself without one, at arm's length.
const WOODS = ['oak', 'oakdark', 'walnut', 'walnutdark', 'deal', 'lacquer'];
const laid = (day) => photographed({
  lay: [
    ...(day ? [] : [{ set: 'wood', paints: ['domus-floor'], metres: 0.80, colour: 0.75, relief: 0.8, rough: 0.5, rows: 0.235 }]),
    { set: 'marble', paints: ['stone'], metres: 1.70, colour: 0.85, relief: 0.35, rough: 0.5, tint: [1.27, 1.26, 1.28], sheen: 0.30 },
    { set: 'wood', paints: WOODS, metres: 0.60, colour: 0.8, relief: 0.6, rough: 0.35 },
    { set: 'wood', paints: ['boards'], metres: 0.75, colour: 0.8, relief: 0.5, rough: 0.35, rows: 0.21 },
  ],
  pictures: { uPainting: { file: 'garland/color.webp', srgb: true }, uBust: { file: 'minatia-polla/relief.webp', round: true } },
  scans: [BUST],
  laid: AGED,
});
const INK = {
  day: { SKYINK: ['#86b3b2', '#d6dfca'], LEAF: ['#7c9f80', '#4d7d4a', '#2f5a30'], FRUIT: ['#d98a25', '#a82a1c'], BIRD: ['#c98d3a', '#3f6f95'], FOOT: ['#74271a', '#2b1b17', '#c79f58'], RAG: ['#7a2c22', '#d8c69c', '#39608a', '#b57f33', '#55703f'] },
  night: { SKYINK: ['#14204e', '#27506a'], LEAF: ['#2b5c66', '#1f5a4c', '#123a36'], FRUIT: ['#ffb24a', '#e2487e'], BIRD: ['#6f86d8', '#b86aa8'], FOOT: ['#4a3024', '#1a1210', '#b98a4a'], RAG: ['#6a2440', '#bfa98c', '#33508f', '#a86c34', '#2f6654'] },
};
function painted(day) {
  const own = pictures(day);
  const named = Object.fromEntries(Object.entries(INK[day ? 'day' : 'night']).flatMap(([name, list]) => list.map((css, i) => [name.replace('SKYINK', 'SKY') + i, css])));
  return {
    head: own.head + CRAZE, kinds: own.kinds + KINDS,
    inks: { ...own.inks, ...named, BARK_: day ? '#6f5236' : '#2c2436', FIELD: day ? '#5b2a28' : '#40242e', MORTAR: day ? '#cdbd9c' : '#8f8290', RUBBED: day ? '#cfc6b0' : '#4e586a', GROUND_: day ? '#1f3338' : '#1a2140', FLOWER: day ? '#efe6d0' : '#b9b4ea', CANE: day ? '#cfae68' : '#7d6a5e', STARS: '#f0e4c0' },
    words: { ...own.words, WOODEN: 'vec3(' + SETS.wood.mean.join(', ') + ')', NIGHTLY: String(!day), GLOWING: day ? '0.0' : '0.40', BRAIDS: CURL.toFixed(1), SKIES: day ? '1.0' : '0.92', GEM: day ? '0.42' : '0.95', AGE: day ? '0.90' : '0.94', SHADE_: day ? '0.62' : '0.22' },
  };
}

// As smithy.js has them. The three: the hearth; what comes down the well, or after hours the lamps; the door and the windows.
export const LOOK = {
  day: {
    tint: [['#ff8f45', 1], ['#fff1d8', 1], ['#d2e0f2', 1]], gain: [1.7, 2.5, 1.9], leaf: 0.40, deeper: 0.42, pictures: painted(true), photos: laid(true),
    sources: [{ at: [-9.2, 1.05, 113.7], size: 0.3, tint: ['#ff8f45', 1] }, { at: [-8.5, 5.6, MID], size: 0.9, tint: ['#fff1d8', 1] }, { at: [-4.9, 1.3, MID], size: 0.9, tint: ['#d2e0f2', 1] }, { at: [-12.3, 2.18, 107.2], size: 0.35, tint: ['#dfeaf6', 1], strength: 0.35 }, { at: [-12.3, 2.18, 113.8], size: 0.35, tint: ['#dfeaf6', 1], strength: 0.35 }],
    ambient: ['#b7a88c', 0.12], fire: [-9.2, 1.0, 113.75, 0], outside: ['#c9dcea', 1.05], louvre: [-8.5, 5.4, MID, 2.4], lid: 3.6, trodden: TABLE, dado: ['#74271a', 1], band: ['#2b1b17', 1], tub: TABLE, extra: ['#ffd9a0'], shown: 1,
  },
  night: {
    tint: [['#ff7f35', 1], ['#ffbd70', 1], ['#7f8cf0', 1]], gain: [2.6, 2.9, 1.7], leaf: 0.30, deeper: 0.40, pictures: painted(false), photos: laid(false),
    sources: [{ at: [-9.2, 1.05, 113.7], size: 0.3, tint: ['#ff7f35', 1] }, { at: [-8.45, 2.41, MID], size: 0.16, tint: ['#ffbd70', 1] }, { at: [-4.9, 1.3, MID], size: 0.9, tint: ['#7f8cf0', 1] }, { at: [-12.05, 2.7, 109.08], size: 0.06, tint: ['#ffb060', 1], strength: 0.10 }, { at: [-12.05, 2.7, 111.92], size: 0.06, tint: ['#ffb060', 1], strength: 0.10 }],
    ambient: ['#6a5a90', 0.095], fire: [-9.2, 1.0, 113.75, 0], outside: ['#1d2358', 0.8], louvre: [-8.45, 2.41, MID, 1.6], lid: 3.6, trodden: TABLE, dado: ['#3c2440', 1], band: ['#c08a3e', 1], tub: TABLE, extra: ['#ffc070'], shown: 1,
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b

// The day, as the demo has it: from what hour, what, when it says that is, what to know. On a Saturday and a Sunday nobody is dropped off.
const WEEK = [
  [7, 'Wake up', '~7:00 AM', 'Brush teeth, brush hair. Clothes on.'],
  [7.25, 'Breakfast', 'After wake', 'Water in bird cups all day, milk in a regular cup at meals.'],
  [8, 'Drop off at pre-K', '~8:00 AM', 'Weekdays only.'],
  [12.5, 'Pre-K pickup', '12:30 PM', 'When you get home: usually a small snack.'],
  [13, 'Nap or quiet time', '1:00 PM', 'Doesn’t nap? Bedtime at 7 instead of 8.'],
  [14.5, 'Up from nap, then play', '2:30–3:00 PM', 'Usually wants a snack.'],
  [17.5, 'Dinner', '5:30–6:30 PM', 'A fruit or veggie, a carb, a protein. Done.'],
  [20, 'Bedtime', '8:00–8:30 PM', 'After the story, let her take the book. She’ll run and tuck herself in.'],
];
const REST = WEEK.map((step, i) => (i === 2 ? [8, 'Free play', 'After breakfast', 'No pre-K today. Park, playroom, errands: your call.'] : i === 3 ? [12, 'Lunch', '~12:00 PM', 'She’s home today. See Meals.'] : step));
const RING = ['WAKE UP', 'BREAKFAST', 'OUT', 'HOME', 'NAP', 'PLAY', 'DINNER', 'BEDTIME'];
const TURN = Math.PI / 4;
// The seven of her words whose jars are on the counter; then the rest of the thirty-three, on the shelves.
const WORDS = [
  ['Popcorn', 'Cheese puffs', ''],
  ['Butter popcorn', 'Actual popcorn', ''],
  ['Blue Juice', 'Capri Sun', 'Two max. She will need to pee.'],
  ['Daddy cut', 'Cut into 4ths', 'Fruit or bagels.'],
  ['Ice cream', 'Little cones from the freezer', 'NOT actual scoops.'],
  ['Too-too', 'Dress or skirt', ''],
  ['W-I-M-M-I-N-G', 'Always spell it.', 'Do not say it out loud.'],
];
const MORE = ['Nee hook', 'Bagel', 'Sprinkle cheese', 'Jazz hands', 'Two duck hands', 'Disco fingers', 'Open, close', 'Wheels on the bus', 'Mommy Room', 'Daddy Room', 'Grandpa Room', 'Daddy Book', 'Elsa / Anna', 'Juice', 'Crackers', 'Daddy crackers', 'Mickey', 'Monkey', 'Moh-key juice', 'Bob', 'Five fingertips', 'NOOOOO', 'Pizza coming', '“Not her” tooted', 'Purple toy', 'Sprinkle shoes'];
const DINNERS = [['Hawaiian roll sandwich', 'fruit + snap pea chips'], ['Grilled cheese', '+ fruit'], ['Charcuterie', 'prosciutto / cheese / fruit'], ['Pizza', '+ fruit'], ['Pasta', '+ fruit'], ['Rice w/ shoyu', 'fruit + protein'], ['Quesadilla', '+ fruit'], ['Avocado toast', 'or cup']];
const QUESTIONS = ['What’s happening right now?', 'Where is the thing I need?', 'What does she mean by that word?', 'What do I do if something goes wrong?'];
const STEPS = [['1', 'Get it', 'the rescue med'], ['2', 'Prep it', 'don’t skip this'], ['3', 'Give it', 'easier than you’d think']];
const SLANT = { italic: true };
const STRONG = { weight: 600 };
const INKED = '#3a2317';
const RED = '#8c2417';

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE, rig } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const cards = uniforms.uCards.value;
  const V = (a) => new THREE.Vector3(...a);
  const up3 = ([x, y, z]) => [x, y + G, z];

  // ---- what is written ----

  // A card that is written on again: its canvas and its texture stay, and what was there goes.
  function slate(at, u, v, w, h, px) {
    const mesh = paper(ctx, at, u, v, w, h, () => {}, px);
    group.add(mesh);
    return { mesh, write(fn) { rig.redraw(mesh.material.map, (g, W, H) => { g.clearRect(0, 0, W, H); fn(g, W, H); }); } };
  }
  const face = (g, px, o) => { g.font = rig.font('serif', px, o); };
  const fit = (g, text, px, wide, o) => face(g, rig.fitPx(g, text, wide, px, 'serif', o), o);
  function wrapped(g, text, x, y, wide, lead) {
    let line = '';
    for (const word of text.split(' ')) {
      if (line && g.measureText(line + ' ' + word).width > wide) { g.fillText(line, x, y); y += lead; line = word; } else line = line ? line + ' ' + word : word;
    }
    g.fillText(line, x, y);
    return y + lead;
  }
  const BACK = [[0, 0, -1], [0, 1, 0]];                               // right and up of what hangs on the back wall
  const said = slate(up3(spots['board-south']), ...BACK, 0.66, 0.98, 760);
  const known = slate(up3(spots['board-north']), ...BACK, 0.66, 0.98, 760);
  const today = new Date();
  const steps = [0, 6].includes(today.getDay()) ? REST : WEEK;
  const hour = today.getHours() + today.getMinutes() / 60;
  const now0 = (steps.findLastIndex((s) => s[0] <= hour) + steps.length) % steps.length;
  state.turned ??= 0;                                                 // how many steps past now it has been turned to
  function sayDay() {
    const k = (now0 + state.turned) % steps.length;
    const [, name, when, note] = steps[k];
    const [, after, then] = steps[(k + 1) % steps.length];
    const past = state.turned % steps.length;
    said.write((g, W, H) => {
      g.textAlign = 'center';
      g.fillStyle = RED; face(g, H * 0.082, SLANT); g.fillText(past === 0 ? 'Right now' : past === 1 ? 'What’s next' : 'After that', W / 2, H * 0.17); g.fillRect(W * 0.30, H * 0.215, W * 0.40, H * 0.006);
      g.fillStyle = INKED; face(g, H * 0.118, STRONG);
      const y = wrapped(g, name, W / 2, H * 0.36, W * 0.88, H * 0.125);
      face(g, H * 0.070); g.fillText(when, W / 2, Math.max(y + H * 0.01, H * 0.60));
      g.fillStyle = RED; face(g, H * 0.052, SLANT); g.fillText('then', W / 2, H * 0.755);
      g.fillStyle = INKED; fit(g, after, H * 0.070, W * 0.88); g.fillText(after, W / 2, H * 0.84);
      face(g, H * 0.050); g.fillText(then, W / 2, H * 0.915);
    });
    known.write((g, W, H) => {
      g.textAlign = 'center';
      g.fillStyle = RED; face(g, H * 0.082, SLANT); g.fillText('Good to know', W / 2, H * 0.17); g.fillRect(W * 0.30, H * 0.215, W * 0.40, H * 0.006);
      g.fillStyle = INKED; face(g, H * 0.082); wrapped(g, note, W / 2, H * 0.36, W * 0.86, H * 0.108);
    });
  }
  sayDay();
  // The names round the wheel, on its ring.
  const ring = paper(ctx, [0, 0, 0], ...BACK, 2.16, 2.16, (g, W) => {
    g.translate(W / 2, W / 2);
    g.fillStyle = day ? '#f6dda4' : '#ffd9a0'; g.textAlign = 'center'; g.textBaseline = 'middle'; face(g, W * 0.031, STRONG);
    RING.forEach((word, k) => [...word].forEach((c, i) => {
      g.save();
      g.rotate(k * TURN + ((i - (word.length - 1) / 2) * 0.0235) / 0.4722);
      g.translate(0, -W * 0.4722);
      g.fillText(c, 0, 0);
      g.restore();
    }));
  }, 640);
  ring.position.set(0.0155, 0, 0);
  parts.wheel.add(ring);
  // A word on every jar: all of them one sheet, a cell a jar, each bent round its glass.
  {
    const [across, down, cw, ch] = [6, 6, 340, 200];
    const all = [...MORE, ...WORDS.map((w, i) => (i === 6 ? 'W-I-M-M…' : w[0]))];
    const map = rig.canvasTex(across * cw, down * ch, (g) => all.forEach((word, i) => {
      g.save();
      g.translate((i % across) * cw, Math.floor(i / across) * ch);
      g.fillStyle = day ? '#f0d8a8' : '#e0be88'; g.fillRect(0, 0, cw, ch);
      g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = i === 32 ? RED : INKED;
      g.strokeStyle = i === 32 ? RED : '#7a4a2a'; g.lineWidth = 4; g.strokeRect(14, 14, cw - 28, ch - 28);
      const cut = word.lastIndexOf(' ', Math.ceil(word.length * 0.7));
      const lines = word.length > 10 && cut > 0 ? [word.slice(0, cut), word.slice(cut + 1)] : [word];
      lines.forEach((line, k) => { fit(g, line, lines.length > 1 ? 74 : 92, cw - 40, STRONG); g.fillText(line, cw / 2, ch / 2 + (k - (lines.length - 1) / 2) * 74 + 3); });
      g.restore();
    }));
    const [P, U, I] = [[], [], []];
    for (let i = 0; i * 6 < spots.labels.length; i += 1) {
      const [x, y, z, r, big, turned] = spots.labels.slice(i * 6, i * 6 + 6);      // the middle of its jar, how thick that is, and which way it looks
      const [w, h] = big ? [0.122, 0.072] : [0.098, 0.057];
      for (let k = 0; k <= 6; k += 1) {
        const a = turned + ((k / 6 - 0.5) * w) / r;
        for (const e of [0, 1]) {
          P.push(x + Math.sin(a) * r, y + G + (e - 0.5) * h, z + Math.cos(a) * r);
          U.push(((i % across) + k / 6) / across, 1 - (Math.floor(i / across) + 1 - e) / down);
        }
        if (k < 6) { const o = P.length / 3 - 2; I.push(o, o + 2, o + 3, o, o + 3, o + 1); }
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
    g.setIndex(I);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map, color: rig.color('#ffffff', day ? 0.60 : 0.62), polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
    m.renderOrder = 2;
    group.add(m);
  }
  // What the word means, on a tag that hangs by a string from the lid that was lifted, in the gap beside its jar.
  const [TW, TH] = [0.215, 0.150];
  const means = slate([0, 0, 0], [1, 0, 0], [0, 1, 0], TW, TH, 2400);
  const card = new THREE.Group();
  const string = new THREE.Mesh(new THREE.BoxGeometry(0.0022, 1, 0.0022), new THREE.MeshBasicMaterial({ color: rig.color('#c9b184', 0.5) }));
  means.mesh.position.set(0, -0.10 - TH / 2, 0);
  string.position.y = -0.05;
  string.scale.y = 0.13;
  card.add(string, means.mesh);
  card.visible = false;
  group.add(card);
  const sayWord = (k) => means.write((g, W, H) => {
    const [, is, note] = WORDS[k];
    const cut = H * 0.17;                                             // its two upper corners cut off, a hole for the string between them
    g.beginPath(); g.moveTo(cut, 0); g.lineTo(W - cut, 0); g.lineTo(W, cut); g.lineTo(W, H); g.lineTo(0, H); g.lineTo(0, cut); g.closePath();
    g.fillStyle = day ? '#ebcf9c' : '#e0bb82'; g.fill(); g.strokeStyle = '#8a5a24'; g.lineWidth = H * 0.018; g.stroke();
    g.beginPath(); g.arc(W / 2, H * 0.09, H * 0.035, 0, 7); g.fillStyle = '#3a2317'; g.fill();
    g.textAlign = 'center'; g.fillStyle = k === 6 ? RED : INKED;
    face(g, H * 0.21, STRONG);
    const lines = rig.wrap(g, is, W * 0.90);
    const top = H * (note ? 0.36 : 0.60) - (note ? 0 : (lines.length - 1) * H * 0.11);
    const y = wrapped(g, is, W / 2, top, W * 0.90, H * 0.215);
    if (note) { g.fillStyle = RED; face(g, H * 0.135, SLANT); wrapped(g, note, W / 2, y + H * 0.01, W * 0.92, H * 0.145); }
  });
  // The hood's slate, chalked.
  const [hx, hy, hz, ...axes] = spots.slate;
  const chalk = slate([hx, hy + G, hz], axes.slice(0, 3), axes.slice(3, 6), 0.72, 0.31, 1000);
  const sayDinner = (k) => chalk.write((g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = day ? '#d9d2c2' : '#cfc3b4';
    if (k < 0) { face(g, H * 0.20, SLANT); g.fillText('What to feed her:', W / 2, H * 0.40); face(g, H * 0.15); g.fillText('fruit or veggie + carb + protein', W / 2, H * 0.70); return; }
    face(g, H * 0.14, SLANT); g.fillText('Can’t decide? Then it’s', W / 2, H * 0.24);
    fit(g, DINNERS[k][0], H * 0.30, W * 0.92, STRONG); g.fillText(DINNERS[k][0], W / 2, H * 0.60);
    face(g, H * 0.15); g.fillText(DINNERS[k][1], W / 2, H * 0.84);
  });
  state.dinner ??= -1;
  sayDinner(state.dinner);
  // The three beds.
  ['Ruby', 'Moose', 'Poppy'].forEach((name, k) => group.add(paper(ctx, up3(spots['dog' + k]), [-1, 0, 0], [0, 1, 0], 0.27, 0.072, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = '#e9d6a4'; face(g, H * 0.80, STRONG); g.fillText(name, W / 2, H * 0.78); }, 1400)));
  group.add(paper(ctx, up3(spots.name), ...BACK, 0.20, 0.13, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = day ? '#7a2418' : '#d0604a'; face(g, H * 0.30, STRONG); g.fillText('MINATIA', W / 2, H * 0.40); g.fillText('POLLA', W / 2, H * 0.80); }, 1800));
  // The handbook's two pages, and the leaf that lies on the right one till it is turned.
  const [bx, by, bz, ...own] = spots.book;
  const [U, N, T] = [own.slice(0, 3), own.slice(3, 6), own.slice(6, 9)].map(V);      // along the page, off it, and toward the reader
  const page = (along, off, draw) => paper(ctx, V([bx, by + G, bz]).addScaledVector(U, along).addScaledVector(N, off).toArray(), U.toArray(), T.clone().negate().toArray(), 0.215, 0.315, draw, 2200);
  const title = (g, W, H, head) => { g.textAlign = 'left'; g.fillStyle = RED; fit(g, head, H * 0.062, W * 0.86, SLANT); g.fillText(head, W * 0.07, H * 0.12); g.fillRect(W * 0.07, H * 0.15, W * 0.84, H * 0.004); };
  const left = page(-0.135, 0.0035, (g, W, H) => {
    title(g, W, H, 'the handbook');
    g.fillStyle = INKED; face(g, H * 0.050);
    wrapped(g, 'For caring for the little one and the dogs. One link. Open it on a phone, and you can run my house.', W * 0.07, H * 0.24, W * 0.84, H * 0.072);
    g.fillStyle = RED; face(g, H * 0.044, SLANT); g.fillText('It should never make her feel dumb.', W * 0.07, H * 0.90);
  });
  const right = page(0.135, 0.0025, (g, W, H) => {
    title(g, W, H, 'Four questions, and nothing else');
    let y = H * 0.24;
    QUESTIONS.forEach((q, i) => { g.fillStyle = RED; face(g, H * 0.070, STRONG); g.fillText(String(i + 1), W * 0.07, y); g.fillStyle = INKED; face(g, H * 0.050); y = wrapped(g, q, W * 0.18, y, W * 0.74, H * 0.066) + H * 0.045; });
  });
  group.add(left, right);
  const leaf = paper(ctx, [0, 0, 0], U.toArray(), T.clone().negate().toArray(), 0.215, 0.315, (g, W, H) => {
    title(g, W, H, 'Contents');
    ['Right Now', 'The Day', 'Meals', 'Translator', 'Dogs', 'Medicine', 'House map', 'Addresses'].forEach((s, i) => { g.fillStyle = INKED; face(g, H * 0.056); g.fillText(s, W * 0.07, H * (0.24 + 0.088 * i)); g.fillStyle = '#a08a68'; g.fillRect(W * 0.52, H * (0.236 + 0.088 * i), W * 0.38, H * 0.003); });
  }, 2200);
  leaf.position.copy(U.clone().multiplyScalar(0.135).addScaledVector(N, 0.0345));
  const over = page(-0.135, 0.0035, (g, W, H) => {                    // its other side, once it lies on the left
    title(g, W, H, 'It opens on right now');
    g.fillStyle = INKED; face(g, H * 0.050);
    const y = wrapped(g, 'The first screen is the thing that should be happening this minute. No dashboard, no login ceremony, no twelve tiles.', W * 0.07, H * 0.24, W * 0.84, H * 0.070);
    g.fillStyle = RED; face(g, H * 0.046, SLANT); wrapped(g, 'If a screen doesn’t serve one of the four questions, it got cut.', W * 0.07, y + H * 0.09, W * 0.84, H * 0.062);
  });
  group.add(over);
  parts.page.add(leaf);
  // In the red box: the word on its lid, and the steps.
  const lid = parts.boxlid;
  const word = paper(ctx, [0, 0, 0], [0, 0, 1], [-1, 0, 0], 0.42, 0.29, (g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = '#8c1d12'; face(g, H * 0.34, STRONG); g.fillText('Breathe.', W / 2, H * 0.44);
    g.fillStyle = INKED; face(g, H * 0.115); g.fillText('It looks worse than it is:', W / 2, H * 0.68); g.fillText('you can do this.', W / 2, H * 0.83);
  }, 1500);
  word.position.copy(V(up3(spots.word)).sub(lid.position));
  lid.add(word);
  STEPS.forEach(([n, head, more], k) => {
    const p = paper(ctx, [0, 0, 0], [0, 0, 1], [0, 1, 0], 0.126, 0.146, (g, W, H) => { g.fillStyle = day ? '#dcc391' : '#d2b27c'; g.fillRect(0, 0, W, H); g.textAlign = 'center'; g.fillStyle = RED; face(g, H * 0.36, STRONG); g.fillText(n, W / 2, H * 0.35); g.fillStyle = INKED; fit(g, head, H * 0.21, W * 0.9, STRONG); g.fillText(head, W / 2, H * 0.57); face(g, H * 0.150, STRONG); wrapped(g, more, W / 2, H * 0.70, W * 0.96, H * 0.140); }, 2600);
    p.position.set(-0.0072, 0.073, 0);
    parts['step' + k].add(p);
  });

  // ---- what is in the air ----

  const [fx, fy, fz] = up3(spots.fire);
  const fire = flames(ctx, [[fx + 0.02, fy + 0.03, fz, 0.20, 0.42, 0.1], [fx - 0.13, fy + 0.03, fz + 0.03, 0.15, 0.32, 0.37], [fx + 0.15, fy + 0.03, fz - 0.02, 0.15, 0.34, 0.61], [fx + 0.05, fy + 0.03, fz - 0.10, 0.17, 0.28, 0.83]]);
  const up = sparks(ctx, 22, { size: 0.010, life: 1.6, drift: true, fall: 0 });
  up.uniforms.uAt.value.set(fx, fy + 0.15, fz);
  up.uniforms.uWay.value.set(0, 0.85, 0);
  up.uniforms.uSpread.value = 0.20;
  const vapour = steam(ctx, 26, { size: 0.26, life: 3.0, tint: day ? [0.86, 0.84, 0.80] : [0.80, 0.68, 0.74], strength: 0.075 });
  const down = day ? { way: [-0.167, -0.872, -0.46], long: 3.9, tint: [1.0, 0.92, 0.76], strength: 0.11 } : { way: [0.10, -0.98, -0.12], long: 3.4, tint: [0.36, 0.40, 0.95], strength: 0.045 };
  const beam = shaft(ctx, { corner: [-9.45, 3.75 + G, 109.45], u: [1.9, 0, 0], v: [0, 0, 2.1], ...down });
  const lit = wicks(ctx, spots.flames, G, 0.060);
  const flies = day ? null : sparks(ctx, 34, { size: 0.016, life: 7.5, drift: true, fall: 0, tint: [0.75, 1.0, 0.45] });      // what lives in a burrow's garden
  if (flies) { flies.uniforms.uAt.value.set(-8.6, 1.1 + G, 110.4); flies.uniforms.uWay.value.set(0, 0.16, 0); flies.uniforms.uSpread.value = 2.7; flies.uniforms.uUp.value = 0.55; }
  if (!day) {                                                         // stars, where the sky shows down the well
    group.add(paper(ctx, [-8.5, 5.885 + G, MID], [1, 0, 0], [0, 0, 1], 2.1, 2.3, (g, W, H) => {
      const some = (i) => Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1;
      g.fillStyle = '#fff0c8';
      for (let i = 0; i < 90; i += 1) { g.globalAlpha = 0.35 + 0.65 * some(i + 0.3); g.beginPath(); g.arc(W * some(i), H * some(i + 0.5), 1.2 + 3.4 * some(i + 0.7) ** 5, 0, 7); g.fill(); }
    }, 260));
  }
  const air = [fire, up, vapour, beam, lit, ...(flies ? [flies] : [])];
  group.add(...air.map((a) => a.mesh));

  // ---- what moves ----

  const home = new Map(Object.values(parts).map((m) => [m, m.position.clone()]));
  const done = (state.done ??= {});
  state.jar ??= -1;                                                   // which lid is up
  state.box ??= false;
  if (state.jar >= 0) sayWord(state.jar);
  const now = { turn: -99, jar: -99, box: -99, lid: -99, book: -99, was: -1, puff: -99, warm: 0 };
  const seven = [0, 1, 2, 3, 4, 5, 6];
  const [toys, lids] = [seven.map((k) => parts['toy' + k]), seven.map((k) => parts['lid' + k])];
  const extra = uniforms.uExtra.value;
  const jarsAt = new THREE.Vector3();
  const boxAt = V(up3(spots.glow));
  let clock = 0;

  function wheel(t) {
    const to = (now0 + state.turned) * TURN;
    const live = now.turn > 0 && t < 4;                               // it goes a little past, and settles
    const at = live ? to - TURN * (1 - ease(t / 1.5)) + (t > 1.3 ? 0.055 * Math.sin((t - 1.3) * 8) * Math.exp((1.3 - t) * 2.6) : 0) : to;
    parts.wheel.rotation.x = at;
    cards.x = -at;                                                    // the part of it at the top is lit (KINDS)
    cards.y = (day ? 0.30 : 0.44) + (live ? 0.35 * Math.exp(-Math.max(0, t - 1.4) * 1.2) * span(t, 1.2, 1.5) : 0);
  }
  function jars(t) {
    const live = now.jar > 0;
    let shine = 0;
    card.visible = false;
    toys.forEach((toy, k) => {
      const on = k === state.jar;
      const off = k === now.was && live && t < 1.1;
      const s = on ? (live ? span(t, 0.35, 1.15) : 1) : off ? 1 - span(t, 0.0, 0.55) : 0;
      const lift = on ? (live ? span(t, 0.0, 0.55) : 1) : off ? 1 - span(t, 0.4, 0.95) : 0;
      const [l, way] = [lids[k], k === 6 ? -1 : 1];
      l.position.copy(home.get(l));
      l.position.y += 0.175 * lift;
      l.position.x += 0.23 * way * span(lift, 0.35, 1);
      l.position.z += 0.11 * lift;
      l.rotation.z = -0.30 * way * span(lift, 0.35, 1) + (k === 6 && on && live && t < 0.5 ? 0.10 * Math.sin(t * 60) : 0) + (on ? 0.03 * Math.sin(clock * 1.3) : 0);      // that one does not want to
      toy.visible = s > 0.01;
      const past = on && live ? Math.max(0, t - 1.0) : 9;
      toy.position.copy(home.get(toy));
      toy.position.y += 0.165 * s + 0.030 * Math.sin(past * 9) * Math.exp(-past * 2.6) + (on ? 0.006 * Math.sin(clock * 1.6) : 0);
      toy.position.z += 0.13 * s;
      toy.scale.setScalar(0.35 + 0.95 * s);
      toy.rotation.y = 0.5 * Math.sin(clock * 0.8) * s;
      if (!on) return;
      shine = s;
      const h = home.get(toy);
      jarsAt.set(h.x, h.y + 0.30, h.z + 0.42);
      card.visible = s > 0.02;
      card.position.copy(l.position);
      card.scale.setScalar(Math.max(0.01, s));
      card.rotation.z = 0.05 * Math.sin(clock * 1.7) + 0.35 * Math.sin(past * 6) * Math.exp(-past * 2.2);
    });
    return shine;
  }
  function box(t) {
    const live = now.box > 0;
    const open = state.box ? (live ? span(t, 0, 0.9) : 1) : live ? 1 - span(t, 0.5, 1.2) : 0;
    lid.rotation.z = -1.85 * open;                                    // its back is to the wall, which is east of it
    word.visible = open > 0.12;
    [0, 1, 2].forEach((k) => {
      const m = parts['step' + k];
      const s = state.box ? (live ? span(t, 3.9 + k * 0.9, 4.6 + k * 0.9) : 1) : live ? 1 - span(t, 0, 0.45) : 0;
      m.position.copy(home.get(m));
      m.position.y += 0.098 * s;
      m.rotation.z = -1.35 * (1 - s) - 0.10 * s;
      m.visible = open > 0.05;
    });
    const breath = live && t < 4.2 ? Math.sin(Math.PI * Math.min(1, Math.max(0, (t - 0.7) / 3.2))) : 0;      // in, and out
    return open * (0.62 + 0.45 * breath);
  }
  function cook(t, time) {
    const live = now.lid > 0 && t < 3.4;
    const s = live ? span(t, 0, 0.7) - span(t, 2.3, 3.1) : 0;
    const m = parts.potlid;
    m.position.copy(home.get(m));
    m.position.y += 0.22 * s + (live ? 0 : 0.0022 * Math.max(0, Math.sin(time * 23)) * Math.max(0, Math.sin(time * 1.3)));      // it simmers
    m.position.x += 0.16 * s;
    m.rotation.z = -0.95 * s;
    if (live && t > 0.4 && !now.steamed) { now.steamed = true; vapour.burst(up3(spots.steam), [0, 0.62, 0], 0.14); }
    if (live && t > 0.9 && !now.chosen) { now.chosen = true; sayDinner(state.dinner); }
    if (!live && (clock - now.puff > 4 || clock < now.puff)) { now.puff = clock; vapour.burst(up3(spots.steam), [0, 0.26, 0], 0.05); }
    return s;
  }
  function read(t) {
    const s = done['domus-book'] ? (now.book > 0 ? span(t, 0.1, 1.5) : 1) : 0;
    const m = parts.page;
    m.quaternion.setFromAxisAngle(T, Math.PI * 0.985 * s);
    m.position.copy(home.get(m)).addScaledVector(N, 0.004 * Math.sin(Math.PI * s));
    leaf.visible = s < 0.5;
    over.visible = s > 0.9;
    left.visible = s < 0.86;
    right.visible = s > 0.12;
  }

  const it = (id) => plan.things.find((q) => q.id === id);
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      if (id === 'domus-jars' && state.jar >= 0) return state.jar === 6 ? 'Close it, quick' : state.jar === 5 ? 'The last one is taboo: we spell it' : 'And the next: “' + WORDS[state.jar + 1][0] + '”';
      if (id === 'domus-box' && state.box) return 'Close the red box';
      if (id === 'domus-pot' && state.dinner >= 0) return 'Not that? Lift it again';
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      if (id === 'domus-wheel' && t - now.turn > 1.5) { state.turned += 1; now.turn = t; sayDay(); }
      if (id === 'domus-jars' && t - now.jar > 1.15) {
        now.was = state.jar;
        state.jar = state.jar >= 6 ? -1 : state.jar + 1;
        now.jar = t;
        if (state.jar >= 0) sayWord(state.jar);
      }
      if (id === 'domus-box' && t - now.box > 1.3) { state.box = !state.box; now.box = t; }
      if (id === 'domus-pot' && t - now.lid > 3.4) { state.dinner = (state.dinner + 1) % DINNERS.length; Object.assign(now, { lid: t, steamed: false, chosen: false }); }
      if (id === 'domus-book') now.book = t;
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      const flick = 1 + 0.06 * Math.sin(time * 8.7) * Math.sin(time * 3.3 + 1) + 0.04 * Math.sin(time * 16.1 + Math.sin(time * 5));
      wheel(t - now.turn);
      const shine = jars(t - now.jar);
      const breath = box(t - now.box);
      const open = cook(t - now.lid, time);
      read(t - now.book);
      now.warm += (open - now.warm) * Math.min(1, dt * 3);
      glow.x = flick * (1 + 0.35 * now.warm);
      if (!day) glow.y = 1 + 0.030 * Math.sin(time * 6.7 + 2) * Math.sin(time * 2.3);
      fire.uniforms.uUp.value = 0.92 + 0.10 * Math.sin(time * 6) + 0.25 * now.warm;
      // One light goes to whichever wants it more: the open box, or what has come up out of a jar.
      const [a, b] = [breath * (day ? 0.16 : 0.20), shine * (day ? 0.10 : 0.16)];
      if (a > b * 0.8 && t - now.jar > 1) extra.set(boxAt.x, boxAt.y + 0.10, boxAt.z, a);
      else extra.set(jarsAt.x, jarsAt.y, jarsAt.z, b);
      if (parts.mobile) parts.mobile.rotation.y = 0.35 * Math.sin(time * 0.11) + 0.12 * Math.sin(time * 0.31);
      parts.stars.rotation.y = 0.6 * Math.sin(time * 0.17);
    },
  };
}
