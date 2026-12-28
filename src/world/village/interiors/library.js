// The library: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/library.py what they look like).
//
//   scrolls   every post of the catalogue is a scroll in one of eight cupboards, by what it is about (plan.js SHELVED), its title on the plate under it. Looked at
//             it slides out; F opens it
//   drum      turned, it brings another subject round: that cupboard's scrolls come forward and its lamp burns up
//   years     a tablet with a hole by each year: where the peg goes, that year's scrolls come forward all over the room
//   rod       slid along the paper on the table: what the reader got through lights up, the rest stays as it was. From then on it opens the paper
//   bell      an owl (after hours a young dragon) goes to the next bay of the gallery, one for each age of the canon, and it says how many works that has
//   peg       the tag on the one empty place of the case: the work that no search has found. From then on it opens the post
//   lot       a slip out of the urn: one scroll of them all lights, and then F opens that one
//
// The rolls and books on the shelves come as one lit triangle each and are made here (built()); what is written is drawn here.
import { shaft, sparks } from './air.js';
import { many, wicks } from './many.js';
import { KIND, PAINTS } from './paints.js';
import { BAYS, COLUMNS, ROWS, SHELVED, SUBJECTS, placeOf } from './plan.js';
import { photographed } from './sets.js';

// How the post tells it (the-canon-was-the-scaffolding): the canon's eight files, one an age, and how many works are in each.
const AGES = [['Ancient', 56], ['Medieval', 27], ['Renaissance', 13], ['Early Modern', 53], ['Nineteenth Century', 45], ['20th-Century Analytic', 45], ['20th-Century Continental', 43], ['American Pragmatism', 16]];

const HEAD = `
// The dyes a book's back may have; a roll's paper, new to brown; a tendril that winds in on itself.
vec3 bookdye(float t) { t = fract(t) * 6.0; return t < 1.0 ? vec3(0.150, 0.030, 0.022) : t < 2.0 ? vec3(0.030, 0.085, 0.050) : t < 3.0 ? vec3(0.030, 0.048, 0.130) : t < 4.0 ? vec3(0.175, 0.085, 0.035) : t < 5.0 ? vec3(0.085, 0.030, 0.090) : vec3(0.210, 0.140, 0.060); }
vec3 parchment(float t) { return mix(vec3(0.62, 0.47, 0.27), vec3(0.78, 0.68, 0.49), fract(t * 5.7)) * (0.72 + 0.42 * fract(t * 11.3)); }
float strand(vec2 p, vec2 c, float r, float turn_) { vec2 q = p - c; float a = atan(q.y, q.x); return abs(length(q) - r * (1.0 - 0.085 * mod(a * turn_ + 6.2832, 6.2832))); }
`;
const KINDS = `
  } else if (kind == ${KIND.libraryfloor}) {                                // eight-sided slabs with a dark square where four meet; round the table a carpet of cut stone
    vec2 m = s - TUB; vec2 am = abs(m); vec3 white = col * 1.12; vec3 red = vec3(0.140, 0.028, 0.026); vec3 gold = vec3(0.46, 0.235, 0.060); vec3 green = vec3(0.028, 0.088, 0.060); vec3 st; float seam; float pick;
    float in_ = max(am.x - 3.42, am.y - 2.06);
    if (in_ > 0.0) {
      float w = 0.66; vec2 g = m / w; vec2 id = floor(g); vec2 c = (fract(g) - 0.5) * w; vec2 ac = abs(c); float cut_ = 0.555 * w - (ac.x + ac.y) * 0.7071; pick = hash(id + 0.5); st = mix(white, white * vec3(1.02, 0.90, 0.76), step(0.55, pick)); st *= 0.80 + 0.36 * hash(id + 4.0); seam = min(0.5 * w - max(ac.x, ac.y), abs(cut_));
      if (cut_ < 0.0) { vec2 k = floor(g + 0.5); st = mod(k.x + k.y, 2.0) > 0.5 ? red : green; pick = hash(k); seam = abs(cut_); }
      vec2 wall_ = min(s - LO.xz, HI.xz - s); float dw = min(wall_.x, wall_.y); if (dw < 0.72) { st = dw < 0.60 ? green * 1.1 : gold; seam = min(abs(dw - 0.60), abs(dw - 0.72)); pick = 0.3; }
      if (in_ < 0.10) { st = gold; seam = min(in_, 0.10 - in_); pick = 0.7; }
    } else {                                                          // its borders, then lozenges with rounds
      float d = -in_; float run = am.x - 3.42 > am.y - 2.06 ? m.y : m.x; pick = 0.4;
      if (d < 0.16) { st = red; seam = min(d, 0.16 - d); }
      else if (d < 0.20) { st = white; seam = min(d - 0.16, 0.20 - d); }
      else if (d < 0.52 && min(am.x - 3.42, am.y - 2.06) > -0.52) { vec2 e = abs(am - vec2(3.06, 1.70)); float b = max(e.x, e.y); st = b < 0.055 ? gold : b < 0.105 ? green : b < 0.150 ? red : white; seam = min(min(abs(b - 0.055), abs(b - 0.105)), abs(b - 0.150)); pick = 0.6; }
      else if (d < 0.52) { run = am.x - 3.42 > am.y - 2.06 ? (m.y + 1.54) / 0.308 * 0.32 : (m.x + 2.90) / 0.3222 * 0.32; float u = fract(run / 0.32) - 0.5; float v = (d - 0.36) / 0.32; float q = abs(u) + abs(v); st = q < 0.46 ? (q < 0.20 ? gold : green) : white; seam = min(min(abs(q - 0.46), abs(q - 0.20)) * 0.226, min(d - 0.20, 0.52 - d)); pick = hash(vec2(floor(run / 0.32), 3.0)); }
      else if (d < 0.58) { st = gold; seam = min(d - 0.52, 0.58 - d); }
      else { vec2 g = vec2(m.x / 0.44 + m.y / 0.46, m.x / 0.44 - m.y / 0.46); vec2 id = floor(g); vec2 c = fract(g) - 0.5; float b = max(abs(c.x), abs(c.y)); vec2 mid = vec2((id.x + id.y + 1.0) * 0.22, (id.x - id.y) * 0.23); float r = length(m - mid); pick = hash(id); float odd = mod(id.x, 2.0);
        st = b > 0.44 ? white : odd > 0.5 ? red : green; seam = abs(0.44 - b) * 0.32; float leaf4 = 0.074 + 0.030 * cos(4.0 * atan(m.y - mid.y, m.x - mid.x)); if (r < leaf4) st = r < 0.024 ? red : odd > 0.5 ? gold : white; seam = min(seam, min(abs(r - leaf4), abs(r - 0.024))); }
    }
    float cloud = fbm(s * 4.6 + pick * 23.0); float vein = 1.0 - smoothstep(0.0, 0.045 + px, abs(fbm(s * 3.1 + 1.6 * vec2(cloud, 0.3 + cloud * 0.5) + pick * 7.0) - 0.48)); float hair_ = 1.0 - smoothstep(0.0, 0.02 + px, abs(fbm(s * 8.0 + pick * 3.0) - 0.5));
    st *= (0.62 + 0.74 * cloud) * (1.0 + 0.5 * ga.r); st = mix(st, st * 0.50 + 0.02, 0.60 * vein); st = mix(st, st * 1.5 + 0.02, 0.22 * hair_);
    float j = smoothstep(0.0010, 0.0038 + px, seam); float worn = smoothstep(1.3, 0.2, abs(m.x) - 0.3 * noise(s * 0.9)) * smoothstep(-1.2, -2.2, m.y); worn = max(worn, smoothstep(0.75, 0.2, abs(in_ - 0.55)));
    float crack = 1.0 - smoothstep(0.0, 0.008 + px, abs(noise(s * 1.15 + 5.0) - 0.5)); crack *= smoothstep(0.60, 0.78, noise(s * 0.55 + 2.0)); st *= 1.0 - 0.6 * crack;
    st *= mix(0.74, 1.06, worn) * (1.0 - 0.30 * smoothstep(0.55, 0.85, grime) * (1.0 - worn)); col = mix(vec3(0.075, 0.062, 0.050), st, j);
    rough = mix(mix(0.36, 0.15, worn) + 0.10 * grime, 1.0, 1.0 - j); coat = 0.95 * j; h = 0.0018 * j - 0.0012 * crack; deep = mix(0.75, 1.0, j);
  } else if (kind == ${KIND.librarywall}) {                          // purple-veined marble in slabs, the veins of each falling the same way; a dark skirting under them
    vec2 m = an.x > an.z ? vec2(p.z, p.y) : vec2(p.x - TUB.x, p.y); bool foot_ = m.y < 0.34; float row = foot_ ? 0.0 : 1.0 + floor((m.y - 0.34) / 1.06); float tall = foot_ ? 0.34 : 1.06; float v = foot_ ? m.y : m.y - 0.34 - (row - 1.0) * 1.06; float wide = foot_ ? 1.90 : 0.94;
    float u = m.x / wide + 0.5 * mod(row, 2.0); float id = floor(u); float f = fract(u) * wide; float seam = min(min(f, wide - f), min(v, tall - v)); float pair = hash(vec2(id + 0.5, row + 3.0)); float own_ = hash(vec2(id, row + 9.0)); vec2 q = vec2(f, v) + vec2(pair * 37.7, own_ * 61.3); q = vec2(q.x * 0.80 + q.y * 0.60, (q.y * 0.80 - q.x * 0.60) * 0.46) * (mod(id + row, 2.0) < 0.5 ? vec2(1.0) : vec2(1.0, 1.25));
    vec2 bend_ = vec2(fbm(q * 1.6), fbm(q * 1.6 + 5.2)) - 0.5; float cloud = fbm(q * 2.2 + bend_ * 2.4); float vein = 1.0 - smoothstep(0.0, 0.019 + px, abs(fbm(q * 3.4 + bend_ * 2.4) - 0.5)); float fine_ = 1.0 - smoothstep(0.0, 0.022 + px, abs(fbm(q * 7.0 + bend_ * 4.0) - 0.5)); float wide_ = smoothstep(0.14, 0.02, abs(fbm(q * 1.3 + bend_ * 2.0 + 7.0) - 0.5));
    vec3 st = col * mix(vec3(0.80, 0.78, 0.78), vec3(1.16, 1.14, 1.10), cloud) * (0.92 + 0.14 * own_); st = mix(st, vec3(0.200, 0.100, 0.130), 0.34 * wide_ * cloud); st = mix(st, vec3(0.105, 0.045, 0.060), 0.72 * vein * (0.45 + 0.55 * wide_)); st = mix(st, vec3(0.240, 0.150, 0.150), 0.32 * fine_); if (foot_) st *= vec3(0.34, 0.24, 0.24);
    float low_ = smoothstep(1.2, 0.35, p.y + 0.5 * (grime - 0.5)); st *= (1.0 - 0.16 * low_) * (0.93 + 0.10 * grime); float j = smoothstep(0.0008, 0.0032 + px, seam); col = mix(st * 0.22, st, j); rough = mix(0.8, mix(0.22, 0.42, low_), j); coat = 0.55 * j; h = 0.0012 * smoothstep(0.0, 0.006, seam); deep = mix(0.8, 1.0, j);
  } else if (kind == ${KIND.librarygiallo}) {                         // yellow marble that is turned or bent: its veins go through the stone, not round it, so they meet
    vec2 q = vec2(p.x + 0.45 * p.y, p.z + 0.80 * p.y) * 1.55 + 3.0; float cloud = fbm(q * 1.5); vec2 bend_ = vec2(cloud, fbm(q * 1.9 + 4.0)) * 1.8; float vein = 1.0 - smoothstep(0.0, 0.040 + px, abs(fbm(q + bend_) - 0.47)); float hair_ = 1.0 - smoothstep(0.0, 0.026 + px, abs(fbm(q * 2.8 - bend_ + 9.0) - 0.5));
    col *= mix(vec3(0.70, 0.56, 0.44), vec3(1.30, 1.24, 1.10), cloud); bool yellow = min(col.r, col.g) > 0.16; col = mix(col, yellow ? vec3(0.20, 0.045, 0.030) : col * 0.25, 0.62 * vein); col = mix(col, yellow ? vec3(0.62, 0.50, 0.34) : col * 2.2 + 0.02, 0.45 * hair_); col *= 0.94 + 0.12 * noise(q * 40.0);
    float low_ = smoothstep(1.3, 0.1, p.y + 0.4 * (grime - 0.5)); rough = mix(0.17, 0.42, low_ * 0.7 + 0.3 * grime); col *= 1.0 - 0.24 * low_; coat = 0.95; h = 0.0003 * gb.b;
  } else if (kind == ${KIND.librarystack}) {                                // what stands on the gallery's shelves, before the panel it is drawn on: rolls in heaps, or books
    bool side_ = an.x > an.z; vec2 t = side_ ? vec2(way.z, way.y) / max(abs(way.x), 0.08) : vec2(way.x, way.y) / max(abs(way.z), 0.08); vec2 c0 = side_ ? vec2(p.z, p.y) : vec2(p.x, p.y); float wall_ = side_ ? sign(p.x - TUB.x) : 2.0; col = vec3(0.080, 0.042, 0.025) * (0.75 + 0.5 * noise(vec2(c0.x * 26.0, c0.y * 2.0))); rough = 0.9; deep = 0.55; bool hit = false; vec2 bend = vec2(0.0);
    for (int i = 0; i < 5; i++) {
      float hh = 0.22 - 0.044 * float(i); vec2 q = c0 - t * hh; float row = floor((q.y - SHELF) / 0.40); float v = q.y - SHELF - row * 0.40 - 0.012; if (hit || v < 0.0 || row < 0.0 || row > 4.0) continue;
      if (BOOKS) {
        float bay = floor(q.x / 0.31); float u = fract(q.x / 0.31); float n_ = 6.0 + floor(3.0 * hash(vec2(bay, row + wall_))); float w_ = u * n_ + 0.32 * sin(u * 12.566 + bay) - 0.32 * sin(bay); float k = floor(w_); float f0 = fract(w_); vec2 id = vec2(bay * 11.0 + k, row * 7.0 + wall_ * 3.0); float hs = hash(id); if (hs < 0.05) continue;
        float tall = 0.20 + 0.12 * hash(id + 2.0); if (v > tall || float(i) < floor(hash(id + 5.0) * 3.0)) continue;
        hit = true; float x_ = f0 * 2.0 - 1.0; float y_ = v / tall; bend.x = x_ * 0.75; col = bookdye(hs * 3.1) * (0.55 + 0.75 * hash(id + 9.0)) * (0.75 + 0.5 * noise(vec2(q.x * 60.0, v * 40.0))); deep = (1.0 - 0.72 * pow(abs(x_), 5.0)) * (1.0 - 0.09 * float(i));
        float band = min(min(abs(y_ - 0.14), abs(y_ - 0.36)), min(abs(y_ - 0.62), abs(y_ - 0.86))); float gl = smoothstep(0.018, 0.010, band) * step(0.25, hash(id + 6.0)); gl = max(gl, step(abs(y_ - 0.49), 0.075) * step(abs(x_), 0.72) * step(0.45, noise(vec2(x_ * 9.0, y_ * 90.0))) * step(0.4, hash(id + 7.0))); col = mix(col, vec3(0.66, 0.40, 0.12), gl * 0.85); metal = 0.55 * gl; rough = mix(0.50, 0.30, gl); coat = 0.5;
      } else {
        float bay = floor(q.x / 0.43); float x_ = q.x - (bay + 0.5) * 0.43; float r = 0.040 + 0.007 * hash(vec2(bay, row * 3.0 + wall_)); float up = floor(v / (1.76 * r)); if (hash(vec2(bay * 3.0 + 1.0, row * 5.0 + wall_)) > 0.60) {            // three round cases of leather with their lids on
          float k = clamp(floor(x_ / 0.132 + 0.5), -1.0, 1.0); vec2 id = vec2(bay * 5.0 + k, row + wall_ * 3.0); float xx = (x_ - k * 0.132) / 0.060; float tall = 0.24 + 0.05 * hash(id); if (i < 1 || abs(xx) > 1.0 || v > tall) continue;
          hit = true; bend.x = xx * 0.8; float dye = hash(id + 4.0); col = (dye < 0.4 ? vec3(0.200, 0.075, 0.030) : dye < 0.7 ? vec3(0.170, 0.030, 0.022) : vec3(0.045, 0.080, 0.045)) * (0.8 + 0.5 * noise(vec2(xx * 6.0, v * 50.0) + id)); float lid_ = tall - v; float g_ = max(smoothstep(0.005, 0.003, abs(lid_ - 0.062)), smoothstep(0.004, 0.002, abs(v - 0.030))); col *= lid_ < 0.058 ? 1.25 : 1.0; col = mix(col, vec3(0.60, 0.36, 0.12), g_); metal = 0.6 * g_; rough = 0.45; coat = 0.4; deep = (1.0 - 0.6 * pow(abs(xx), 4.0)) * (0.7 + 0.3 * smoothstep(0.0, 0.05, v)); continue;
        }
        float full = 2.0 + floor(2.6 * hash(vec2(bay + 9.0, row + wall_ * 5.0)));
        for (int j = 0; j < 2; j++) { float lv = up - float(j); if (hit || lv < 0.0 || lv >= full) continue; float off = 0.5 * mod(lv, 2.0); float k = floor(x_ / (2.05 * r) + off + 0.5); vec2 ctr = vec2((k - off) * 2.05 * r, r + lv * 1.76 * r); vec2 id = vec2(bay * 13.0 + k, row * 17.0 + lv + wall_ * 5.0); float hs = hash(id); if (abs(ctr.x) > 0.205 - r * (0.6 + 0.8 * lv) || hs < 0.06) continue; if (float(i) < floor(hash(id + 3.0) * 3.0)) continue;
          vec2 e = (vec2(x_, v) - ctr) / r; float rr = length(e); if (rr > 0.985) continue; hit = true; bend = e * smoothstep(0.80, 1.0, rr) * 0.8; float wind = 0.5 + 0.5 * sin(rr * 34.0 + atan(e.y, e.x) + hs * 40.0); col = parchment(hs) * mix(0.62, 1.0, mix(0.6, wind, 1.0 - smoothstep(0.0015, 0.006, px))) * (1.0 - 0.75 * smoothstep(0.26, 0.17, rr) * (1.0 - 0.7 * smoothstep(0.003, 0.010, px))) * (0.50 + 0.38 * hash(id + 8.0)); if (hs > 0.72 && rr < 0.24) { col = vec3(0.60, 0.36, 0.12); metal = 0.6; rough = 0.35; } if (abs(hs - 0.40) < 0.05 && e.x > -0.30 && e.x < 0.20 && e.y < 0.1) col = vec3(0.30, 0.035, 0.025); deep = (1.0 - 0.45 * pow(rr, 6.0)) * (1.0 - 0.10 * float(i)) * (0.80 + 0.20 * e.y); coat = 0.12; }
      }
    }
    float age = !side_ ? (p.x < TUB.x ? 3.0 : 4.0) : p.x < TUB.x ? (p.z < 84.0 ? 0.0 : p.z < 86.75 ? 1.0 : 2.0) : (p.z < 84.0 ? 7.0 : p.z < 86.75 ? 6.0 : 5.0); float on_ = (abs(age - uCards.x) < 0.5 ? uCards.y : 0.0) + (abs(age - uCards.z) < 0.5 ? uCards.w : 0.0);
    give = col * on_ * (hit ? 1.0 : 0.3) * deep * vec3(2.6, 1.75, 0.95); h = 0.0;
    n0 = normalize(n0 + (side_ ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0)) * bend.x + vec3(0.0, 1.0, 0.0) * bend.y);
  } else if (kind == ${KIND.librarylid}) {                                  // a painted ground, gilt tendrils on it, four ways alike
    vec2 size = vec2(1.5, 1.58); vec2 c = (fract((s - LO.xz) / size) - 0.5) * size; vec2 q = abs(c); if (q.y > q.x) q = q.yx; col *= (0.62 + 0.7 * grime) * (1.0 + 0.7 * ga.g);
    float d = min(strand(q, vec2(0.360, 0.135), 0.105, 1.0), strand(q, vec2(0.415, 0.400), 0.120, -1.0)); d = min(d, abs(length(q - vec2(0.22, 0.0)) - 0.185) + step(q.x, 0.24) * 0.1); float leaf_ = 9.0;
    for (int k = 0; k < 5; k++) { float a = float(k) * 1.257 + 0.6; vec2 e = q - vec2(0.360, 0.135) - 0.128 * vec2(cos(a), sin(a)); e = mat2(cos(a), -sin(a), sin(a), cos(a)) * e; leaf_ = min(leaf_, length(e * vec2(0.75, 1.9)) - 0.026); vec2 f_ = q - vec2(0.415, 0.400) - 0.145 * vec2(cos(a), sin(a)); f_ = mat2(cos(a), -sin(a), sin(a), cos(a)) * f_; leaf_ = min(leaf_, length(f_ * vec2(0.75, 1.9)) - 0.024); }
    leaf_ = min(leaf_, min(length(q - vec2(0.360, 0.135)), length(q - vec2(0.415, 0.400))) - 0.022); float rim_ = abs(max(abs(c.x), abs(c.y) - 0.04) - 0.505) - 0.006;
    float rc = length(c); float ac_ = atan(c.y, c.x); float petal_ = rc - 0.205 * (0.80 + 0.20 * cos(8.0 * ac_)); float in2 = rc - 0.120 * (0.80 + 0.20 * cos(8.0 * ac_ + 3.1416)); d = max(d, 0.012 - petal_); leaf_ = max(leaf_, 0.012 - petal_);
    leaf_ = min(leaf_, max(petal_, 0.010 - abs(in2))); leaf_ = max(leaf_, 0.0035 - abs(sin(4.0 * ac_)) * rc * 0.25 - step(petal_, -0.2) - step(0.0, petal_));
    float g_ = 1.0 - smoothstep(-px, px + 0.0015, min(min(d - 0.0065, leaf_), rim_)); g_ *= smoothstep(0.24, 0.36, fbm(s * 3.0 + 9.0)); col = mix(col, vec3(0.78, 0.47, 0.13), g_); metal = 0.85 * g_; rough = mix(rough, 0.30, g_); h = 0.0012 * g_;
  } else if (kind == ${KIND.libraryroll}) {                                 // a roll: x of its place is 1 to 2 from its axis to its edge on the end, over 3 along its side
    float r = vUv2.x - 1.0; float a = vUv2.y * 6.2832; float t = tone_; col = parchment(t);
    if (r < 1.5) { float fine_ = 1.0 - smoothstep(0.02, 0.09, fwidth(r)); float turns = 26.0 + 34.0 * fract(t * 17.0); float wind = 0.5 + 0.5 * sin(r * turns + a + t * 40.0 + (0.8 + 2.2 * fract(t * 31.0)) * noise(vec2(a * 1.5, t * 9.0))); col *= mix(0.80, 0.44 + 0.62 * wind, fine_); float edge_ = fract(t * 43.0); if (edge_ > 0.72) col = mix(col, edge_ > 0.86 ? vec3(0.250, 0.030, 0.018) : vec3(0.42, 0.215, 0.040), 0.74); float hole = 0.13 + 0.16 * fract(t * 7.7); col *= 1.0 - 0.85 * smoothstep(hole + 0.07, hole, r); col *= 0.82 + 0.4 * noise(vec2(cos(a), sin(a)) * r * 5.0 + t * 30.0); deep = 1.0 - 0.35 * smoothstep(0.86, 1.0, r); if (t > 0.70 && r < 0.21) { col = vec3(0.70, 0.43, 0.14); metal = 0.85; rough = 0.30; } coat = 0.15; }
    else { float x_ = r - 2.0; col *= 0.62 + 0.5 * noise(vec2(x_ * 30.0, a * 2.0) + t * 20.0); deep = 1.0 - 0.75 * smoothstep(0.02, 0.24, x_); }
  } else if (kind == ${KIND.librarybook}) {                                 // a bound book's back: x of its place is 1 to 3 across it, y 1 to 2 from its foot to its head
    float x_ = vUv2.x - 2.0; float y_ = vUv2.y - 1.0; float t = tone_; float w_ = max(fwidth(y_), 1e-4); col = bookdye(t * 3.1) * (0.60 + 0.9 * fract(t * 23.0)) * (0.70 + 0.6 * noise(vec2(x_ * 5.0, y_ * 30.0) + t * 50.0)); col = mix(col, col * 2.0 + 0.03, 0.5 * smoothstep(0.90, 1.0, max(y_, 1.0 - y_)) * noise(vec2(x_ * 6.0, t * 80.0)));
    float b_ = min(min(abs(y_ - 0.15), abs(y_ - 0.36)), min(abs(y_ - 0.62), abs(y_ - 0.85))); h = 0.0016 * smoothstep(0.022 + w_, 0.010, b_); float gl = (smoothstep(0.034 + w_, 0.030, b_) - smoothstep(0.026 + w_, 0.022, b_)) * step(0.22, fract(t * 7.0)); float pl_ = step(abs(y_ - 0.49), 0.085) * step(abs(x_), 0.74) * step(0.30, fract(t * 13.0)); col = mix(col, bookdye(t * 3.1 + 0.35) * 0.8, pl_); gl = max(gl, pl_ * step(0.46, noise(vec2(x_ * 13.0 + t * 90.0, floor(y_ * 44.0) * 3.1))) * step(0.50, fract(y_ * 44.0)) * step(abs(x_), 0.40 + 0.26 * fract(floor(y_ * 44.0) * 0.618)) * (1.0 - smoothstep(0.006, 0.02, w_)));
    gl *= 0.55 + 0.45 * noise(vec2(x_, y_) * 14.0 + t * 9.0); col = mix(col, vec3(0.74, 0.46, 0.14), gl); metal = 0.75 * gl; rough = mix(0.46, 0.28, gl); coat = 0.45; deep = (1.0 - 0.60 * pow(abs(x_), 4.0)) * (0.62 + 0.38 * smoothstep(0.0, 0.10, y_));
`;
// What museums lent (world-models/town/SOURCES.md): two authors on the columns past the table, each a scan, whose few triangles take the way their surface looks from the scan itself, laid out
// round its axis (world-models/town/interiors/scan.py); and a Roman muse on the column across from the bell. at: the middle of its foot, over the floor; tall: how high; gaze: the way it looks.
const AUTHORS = { uHomer: { at: [-20.5854, 1.382, 86.5847], tall: 0.52, gaze: 132 }, uPlato: { at: [-11.4146, 1.452, 86.5847], tall: 0.40, gaze: -132 } };      // library.py AUTHORS, OUT_, TURN, GAZE
const MUSE = { at: [-17.75, 1.735], w: 0.640, h: 1.004 };             // library.py MUSE
const v3 = (list) => 'vec3(' + list.map((v) => v.toFixed(4)).join(', ') + ')';
const carved = (name, { at, tall, gaze }) => `{ vec3 q_ = p - ${v3(at)}; if (dot(q_.xz, q_.xz) < 0.055 && q_.y > 0.0086 && q_.y < ${(tall + 0.004).toFixed(4)}) {
    float r2_ = max(dot(q_.xz, q_.xz), 1e-5); float turn_ = atan(q_.x, q_.z); vec2 at_ = vec2(fract(0.5 + (turn_ - ${((gaze * Math.PI) / 180).toFixed(4)}) / 6.2831853), q_.y / ${tall.toFixed(4)});
    vec2 gx = vec2((q_.z * ex_.x - q_.x * ex_.z) / r2_ / 6.2831853, ex_.y / ${tall.toFixed(4)}); vec2 gy = vec2((q_.z * ey_.x - q_.x * ey_.z) / r2_ / 6.2831853, ey_.y / ${tall.toFixed(4)});
    vec3 m_ = textureGrad(${name}, at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));
    cast_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); float low_ = 1.0 - smoothstep(0.50, 0.60, at_.y); true_ = smoothstep(mix(0.42, 0.05, low_), mix(0.78, 0.45, low_), dot(cast_, n0)) * uPhotos;
    true_ *= 1.0 - smoothstep(mix(0.006, 0.013, low_), mix(0.014, 0.024, low_), abs(m_.z * 0.16 - min(sqrt(r2_), 0.16)));      // what stands behind a lock of hair does not wear the lock; the folds of a cloak lie deeper than its few triangles do
    col *= mix(vec3(1.0), mix(vec3(0.60, 0.54, 0.48), vec3(1.10), smoothstep(0.0, 0.56, tone_)) * (0.86 + 0.28 * fbm(q_.zy * 9.0 + q_.x * 5.0)), (0.30 + 0.55 * smoothstep(0.40, 0.55, q_.y / ${tall.toFixed(4)})) * uPhotos); rough = mix(rough, BOOKS ? 0.52 : 0.38, 0.9 * uPhotos);
  } }`;
const LENT = photographed({
  lay: [],
  pictures: { uHomer: { file: 'homer/relief.webp', round: true }, uPlato: { file: 'plato/relief.webp', round: true }, uMuse: { file: 'muse/color.webp', srgb: true } },
  laid: `  vec3 ex_ = dFdx(vP); vec3 ey_ = dFdy(vP); vec3 cast_ = n0; float true_ = 0.0; if (BOOKS && kind == ${KIND.carved} && p.y > 0.9 && p.y < 2.0 && abs(abs(p.x + 16.0) - 4.6) < 0.4 && abs(p.z - 86.6) < 0.4) col *= vec3(1.30, 1.46, 1.24);      // after hours the marble keeps some of its own colour under the moon
  if (kind == ${KIND.carved} && p.z < 86.9 && p.z > 86.3 && p.y > 1.37) { ${Object.entries(AUTHORS).map(([name, how]) => carved(name, how)).join('\n  ')} }
  if (kind == ${KIND.librarywall} && p.z > 89.0 && p.z < 89.4 && abs(p.x - ${MUSE.at[0].toFixed(3)}) < 0.4) {
    vec2 big = vec2(${MUSE.w.toFixed(4)}, ${MUSE.h.toFixed(4)}); vec2 at_ = vec2(${MUSE.at[0].toFixed(3)} - p.x, p.y - ${MUSE.at[1].toFixed(4)}) / big + 0.5; vec3 old_ = textureGrad(uMuse, at_, vec2(-ex_.x, ex_.y) / big, vec2(-ey_.x, ey_.y) / big).rgb;
    col = mix(vec3(0.52, 0.31, 0.07) * (0.8 + 0.4 * grime), pow(old_, vec3(1.25)) * (BOOKS ? vec3(0.94, 1.42, 2.90) : vec3(1.26)), uPhotos); rough = 0.92; coat = 0.0; deep = 1.0; h = 0.0010 * dot(old_, vec3(0.33)) + 0.0006 * ga.g;
  }
`,
  turned: '  n = normalize(mix(n, cast_, true_));\n',
});
const lampAt = (k, off = 1.0) => [BAYS[k].at[0] + BAYS[k].out[0] * off, 2.72, BAYS[k].at[1] + BAYS[k].out[1] * off];
const some = (tint, strength) => [2, 3, 4, 5].map((k) => ({ at: lampAt(k), size: 0.12, tint: [tint, 1], strength }));
const both = { fire: [-16, 4.0, 85.5, 0], hearth: false, lid: 6.4, dado: ['#7c2f20', 1], band: ['#3a1d18', 1], tub: [-16, 85.6], shown: 1, deeper: 0.30, leaf: 0.32, extra: ['#ffb060'] };
const drawn = (books) => ({ head: HEAD, kinds: KINDS, inks: {}, words: { BOOKS: String(books), SHELF: '3.7500' } });
export const LOOK = {
  day: {
    ...both, tint: [['#ffbd80', 1], ['#fff0d2', 1], ['#cfdcf0', 1]], gain: [1.75, 3.6, 2.8],
    sources: [{ at: [-16, 3.9, 85.5], size: 0.9, tint: ['#ffb878', 1] }, { at: [-16, 5.4, 91.2], size: 0.9, tint: ['#fff0d2', 1] }, { at: [-16, 1.7, 80.2], size: 1.2, tint: ['#cfdcf0', 1] }, ...some('#ffb060', 0.30)],
    ambient: ['#b3aca4', 0.17], outside: ['#dfe6ee', 0.25], louvre: [-16, 5.35, 91.0, 2.6], pictures: drawn(false), photos: LENT,
  },
  night: {
    ...both, tint: [['#ffbd84', 1], ['#93a2f4', 1], ['#7a78e0', 1]], gain: [2.2, 2.5, 1.9],
    sources: [{ at: [-16, 4.1, 85.5], size: 0.9, tint: ['#ffa04e', 1] }, { at: [-16, 5.4, 91.2], size: 0.9, tint: ['#93a2f4', 1] }, { at: [-16, 1.7, 80.2], size: 1.2, tint: ['#7a78e0', 1] }, ...some('#ffb060', 0.42)],
    ambient: ['#7276a4', 0.13], outside: ['#5a56a8', 0.45], louvre: [-16, 5.35, 91.0, 1.4], pictures: drawn(true), photos: LENT,
  },
};

const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));
const TONED = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';
const IDS = Object.keys(PAINTS);
const works = (n) => n + (n === 1 ? ' work' : ' works');
// Every post that is shelved, in the order of the cupboards; and the years, the newest first.
const POSTS = SHELVED.flatMap((list, bay) => list.slice(0, COLUMNS * ROWS.length).map((post, n) => ({ post, bay, n, id: 'library-scroll-' + post.slug, year: Number(post.date.slice(-4)) })));
const YEARS = [...new Set(POSTS.map((p) => p.year))].sort((a, b) => b - a);
const ofYear = (year) => POSTS.filter((p) => p.year === year).length;
const YEARS_X = -20.4 - 0.56;                                         // the holes of the tablet, and how far each is from its middle
const rowOf = (k) => 0.335 - 0.118 * k;
const drumAt = (k) => (-Math.PI / 4) * k + Math.PI;                    // how the drum stands when a subject looks to the door
// Where the gallery's bays are, by age: [x, z, the way it looks]; and where who flies sits on the rail before each.
const SHELF_AT = [[-21.565, 82.7, 1, 0], [-21.565, 85.4, 1, 0], [-21.565, 88.1, 1, 0], [-19.3, 90.165, 0, -1], [-12.7, 90.165, 0, -1], [-10.435, 88.1, -1, 0], [-10.435, 85.4, -1, 0], [-10.435, 82.7, -1, 0]];
const PERCH = [[-20.74, 82.75, 1, 0], [-20.74, 85.4, 1, 0], [-20.74, 88.0, 1, 0], [-19.0, 89.34, 0, -1], [-13.0, 89.34, 0, -1], [-11.26, 88.0, -1, 0], [-11.26, 85.4, -1, 0], [-11.26, 82.75, -1, 0]];

export function make(ctx, { plan, mode, parts, uniforms, group, spots, state, set }) {
  const { THREE, rig } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const css = (c, k = 1) => { const v = rig.color(c, k); return new THREE.Vector3(v.r, v.g, v.b); };
  const done = (state.done ??= {});
  const kept = (state.kept ??= { bay: 0, year: 0, age: -1, lot: -1, drawn: false, by: null });
  const now = { drum: -99, years: -99, rod: -99, bell: -99, peg: -99, lot: -99 };
  const was = { bay: kept.bay, year: kept.year, age: kept.age < 0 ? AGES.length - 1 : kept.age };
  let clock = 0;
  let looked = { id: null, at: -99 };
  const material = parts.still.material;
  const add = (m, name) => { m.name = name; group.add(m); return m; };

  // ---- what is on the shelves: a roll or a book for each of the file's small triangles, in the light that was baked there ----

  const bits = (mesh) => {
    const { position: P, normal: N, aLight: L, aOwn: O } = mesh.geometry.attributes;
    const I = mesh.geometry.index.array;
    const [a, b, c] = [0, 1, 2].map(() => new THREE.Vector3());
    const out = [];
    for (let i = 0; i < I.length; i += 3) {
      [a, b, c].forEach((v, k) => v.fromBufferAttribute(P, I[i + k]).add(mesh.position));
      const r = Math.sqrt(b.clone().sub(a).cross(c.clone().sub(a)).length() / 2 / 1.29904);
      out.push({ at: a.clone().add(b).add(c).multiplyScalar(1 / 3), way: new THREE.Vector3().fromBufferAttribute(N, I[i]).normalize(), r, tone: O.getY(I[i]), light: [0, 1, 2].map((k) => (L.getComponent(I[i], k) + L.getComponent(I[i + 1], k) + L.getComponent(I[i + 2], k)) / 3) });
    }
    mesh.visible = false;
    return out;
  };
  const stock = bits(parts.rolls).map((b) => [day || b.at.z < 81.42 ? { ...b, r: b.r / 0.8 } : b, day || b.at.z < 81.42 ? b.at.z < 81.42 ? SPARE : b.at.y < 2.25 + G ? ROLL_LOW : ROLL_HIGH : BOOK]);      // the case by the door holds rolls at any hour
  for (const side of [0, 1, 2]) add(built(THREE, stock.filter(([{ way }]) => (way.x > 0.5 ? 0 : way.x < -0.5 ? 2 : 1) === side), material), 'stock-' + side);

  // ---- the posts' own scrolls ----

  const slots = bits(parts.slots);
  const nearest = (at) => slots.reduce((a, b) => (b.at.distanceToSquared(at) < a.at.distanceToSquared(at) ? b : a));
  const lies = POSTS.map(({ bay, n }) => { const [x, y, z] = placeOf(bay, n); return { ...nearest(new THREE.Vector3(x, y - 0.02 + G, z)), r: 0.060, tone: 0.30 + 0.35 * ((n * 0.37 + bay * 0.21) % 1), dye: bay }; });
  const own = add(built(THREE, lies.map((b) => [b, POST]), material), 'posts');
  const lean = Math.PI / 20;                                          // how far a plate leans back
  add(built(THREE, lies.flatMap((b) => { const flat = { ...b, r: 1 }; return [[flat, REST], [{ ...flat, at: b.at.clone().addScaledVector(b.way, 0.026).add(new THREE.Vector3(0, -0.117, 0)), lean, tone: 0.45 + 0.4 * b.tone }, PLATE]]; }), material), 'rests');
  // In the places that no post has yet, old rolls lie. What a place holds darkens the shelf under it.
  const footOf = (s) => (s.at.y - G < 1.2 ? -0.162 : -0.149);           // from the triangle down to the board
  const under = many(THREE, { position: [[-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1], 3], index: [0, 2, 1, 0, 3, 2] }, slots.length, [['aAt', slots.flatMap((s) => [s.at.x - s.way.x * 0.140, s.at.y + footOf(s) + 0.002, s.at.z - s.way.z * 0.140]), 3], ['aWay', slots.flatMap((s) => s.way.toArray()), 3]]);
  const shadow = add(new THREE.Mesh(under, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1, vertexShader: 'attribute vec3 aAt; attribute vec3 aWay; varying vec2 vS; void main() { vS = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(aAt + vec3(aWay.z, 0.0, -aWay.x) * position.x * 0.17 + aWay * position.z * 0.135, 1.0); }', fragmentShader: 'varying vec2 vS; void main() { vec2 e = smoothstep(vec2(1.0), vec2(0.45), abs(vS)); gl_FragColor = vec4(0.0, 0.0, 0.0, 0.82 * e.x * e.y); }' })), 'shelf-shadow');
  shadow.frustumCulled = false;
  shadow.renderOrder = 1;
  const taken = new Set(lies.map((b) => b.at));
  const spare = slots.filter((s) => !taken.has(s.at)).flatMap((s, i) => {
    const right = new THREE.Vector3(s.way.z, 0, -s.way.x);
    const down = footOf(s) + 0.036;
    return [[-0.088, 0], [-0.011, 0], [0.066, 0], [-0.050, 1], [0.028, 1], [-0.012, 2]].slice(0, [3, 5, 3, 6, 4, 5, 2][i % 7]).map(([u, up], k) => [{ ...s, at: s.at.clone().addScaledVector(right, u + (i % 3) * 0.018).addScaledVector(s.way, -0.03 - 0.03 * ((i + k) % 3)).add(new THREE.Vector3(0, down + up * 0.0635, 0)), r: 0.036, tone: (i * 0.29 + k * 0.17) % 1, light: s.light.map((v) => v * 0.9) }, SPARE]);
  });
  if (spare.length) add(built(THREE, spare, material), 'spare');
  const rest = own.geometry.attributes.position.array.slice();
  const each = rest.length / 3 / POSTS.length;                        // how many corners one has
  const [out, put, glowing] = [new Float32Array(POSTS.length), new Float32Array(POSTS.length).fill(-1), new Float32Array(POSTS.length)];
  // Light on those that are called forward: their end burns, and it spills on the shelf round them.
  const none = new Float32Array(POSTS.length);
  const halo = add(new THREE.Mesh(many(THREE, { position: [[-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3], index: [0, 1, 2, 0, 2, 3] }, POSTS.length, [['aAt', lies.flatMap((b) => b.at.toArray()), 3], ['aWay', lies.flatMap((b) => b.way.toArray()), 3], ['aOn', none, 1], ['aOut', none, 1], ['aSeed', lies.map((_, i) => (i * 0.618) % 1), 1]]), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTime: { value: 0 }, uTint: { value: css(day ? '#ffb45a' : '#ffa648', 1) } },
    vertexShader: 'attribute vec3 aAt; attribute vec3 aWay; attribute float aOn; attribute float aOut; attribute float aSeed; varying vec2 vS; varying float vOn; varying float vSeed; void main() { vec3 r = vec3(aWay.z, 0.0, -aWay.x); vS = position.xy; vOn = aOn; vSeed = aSeed; vec4 w = modelMatrix * vec4(aAt + aWay * (0.012 + 0.085 * aOut) + r * position.x * 0.19 + vec3(0.0, position.y * 0.165, 0.0), 1.0); gl_Position = aOn > 0.003 ? projectionMatrix * viewMatrix * w : vec4(0.0, 0.0, 9.0, 1.0); }',
    fragmentShader: 'uniform float uTime; uniform vec3 uTint; varying vec2 vS; varying float vOn; varying float vSeed; void main() { vec2 q = vS * vec2(0.19, 0.165); float r = length(q) / 0.060; float a = atan(q.y, q.x); float end_ = smoothstep(1.0, 0.94, r); float wind = 0.5 + 0.5 * sin(r * 46.0 + a - uTime * 1.5); float g = end_ * (0.20 + 0.55 * wind * smoothstep(0.20, 0.45, r)) + 0.65 * exp(-pow(max(r - 0.95, 0.0) * 1.5, 1.3)) * (1.0 - end_) * smoothstep(1.0, 0.7, max(abs(vS.x), abs(vS.y))); g *= vOn * (0.92 + 0.08 * sin(uTime * 2.3 + vSeed * 40.0)); gl_FragColor = vec4(uTint * g * 0.85, g); ' + TONED + ' }',
  })), 'scroll-glow');
  halo.frustumCulled = false;
  halo.renderOrder = 4;

  // ---- what is written ----

  const ink = day ? '#2a190e' : '#241208';
  const plates = POSTS.map(({ post, bay, n }) => {
    const [x, y, z] = placeOf(bay, n);
    const [ox, oz] = BAYS[bay].out;
    const off = 0.026 + 0.0012;                                       // library.py's triangle stands in placeOf's own plane
    return { at: [x + ox * off, y - 0.137, z + oz * off], u: [oz, 0, -ox], v: [-ox * Math.sin(lean), Math.cos(lean), -oz * Math.sin(lean)], w: 0.352, h: 0.062, draw: label(rig, post, ink) };
  });
  add(sheets(ctx, plates, 1450, G), 'plates');
  // The subject over each cupboard, on the gallery's red band; and the ages over the shelves of the gallery.
  const over = BAYS.map(({ out: [ox, oz] }, k) => { const p = spots['name-' + k]; return { at: [p[0] + ox * 0.002, p[1], p[2] + oz * 0.002], u: [oz, 0, -ox], v: [0, 1, 0], w: 2.4, h: 0.15, draw: gilded(rig, SUBJECTS[k].name) }; });
  const high = AGES.map(([name], k) => { const [x, z, ox, oz] = SHELF_AT[k]; return { at: [x, 5.818, z], u: [oz, 0, -ox], v: [0, 1, 0], w: 2.2, h: 0.12, draw: gilded(rig, name) }; });
  add(sheets(ctx, [...over, ...high, { at: [spots.motto[0], spots.motto[1], spots.motto[2] + 0.004], u: [1, 0, 0], v: [0, 1, 0], w: 4.6, h: 0.40, draw: motto(rig, day) }, { at: [spots.plinth[0], spots.plinth[1], spots.plinth[2] - 0.003], u: [-1, 0, 0], v: [0, 1, 0], w: 0.70, h: 0.40, draw: plinth(rig, day) }], 420, G), 'names');
  add(sheets(ctx, [[-7, 2.11, lyre], [0, 3.76, wreath(day)], [7, 2.11, inkwell]].map(([k, w, what]) => ({ at: spots['panel-' + k], u: [1, 0, 0], v: [0, 1, 0], w, h: 1.61, draw: inlaid(what) })), 420, G), 'panels');
  add(sheets(ctx, [{ at: spots.years, u: [1, 0, 0], v: [0, 1, 0], w: 1.36, h: 1.00, draw: yearsOf(rig, day) }, { at: spots.gone, u: [1, 0, 0], v: [0, 1, 0], w: 0.20, h: 0.20, draw: goneOf() }], 1000, G), 'tablet');
  const turned = (deg) => [Math.cos((deg * Math.PI) / 180), 0, -Math.sin((deg * Math.PI) / 180)];
  add(sheets(ctx, [['homer', 'HOMER', turned(122)], ['plato', 'PLATO', turned(-122)], ['muse', 'A MUSE', turned(180)]].map(([id, name, u]) => ({ at: spots['name-' + id], u, v: [0, 1, 0], w: 0.23, h: id === 'muse' ? 0.066 : 0.074, draw: cut(rig, name, day) })), 2000, G), 'lent');
  add(sheets(ctx, [
    { at: [spots.scroll[0], spots.scroll[1] + 0.004, spots.scroll[2]], u: [-1, 0, 0], v: [0, 0, 1], w: 3.50, h: 0.38, draw: paperOf(rig, ink) },
    ...(spots.book ? [-1, 1].map((s) => ({ at: [spots.book[0] + 0.098 * s, spots.book[1], spots.book[2]], u: [1, 0, 0], v: [0, 0, -1], w: 0.15, h: 0.24, draw: pageOf(rig, ink, s) })) : []),
  ], 1100, G), 'writing');
  const onPart = (part, list, px) => { const m = sheets(ctx, list, px, 0); m.position.copy(part.position).negate(); m.position.y += G; part.add(m); };
  onPart(parts.drum, SUBJECTS.map(({ name }, k) => { const [s, c] = [Math.sin((k * Math.PI) / 4), Math.cos((k * Math.PI) / 4)]; const r = spots['drum-r'][0]; return { at: [spots.drum[0] + s * r, spots.drum[1], spots.drum[2] + c * r], u: [c, 0, -s], v: [0, 1, 0], w: 0.19, h: 0.54, draw: face(rig, name, SHELVED[k].length, ink) }; }), 1100);
  onPart(parts.tag, [{ at: spots.tag, u: [1, 0, 0], v: [0, 1, 0], w: 0.098, h: 0.090, draw: tagOf(rig, ink) }], 2600);

  // What the reader got through: light on the paper, from its beginning to the rod.
  const read = add(new THREE.Mesh(new THREE.PlaneGeometry(3.5, 0.40, 40, 1).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uTo: { value: 0 }, uTime: { value: 0 }, uTint: { value: css('#ffa844', 1) } }, vertexShader: 'varying vec2 vS; void main() { vS = vec2(1.75 - position.x, position.z / 0.20); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'uniform float uTo; uniform float uTime; uniform vec3 uTint; varying vec2 vS; void main() { float d = uTo - vS.x; float a = smoothstep(0.0, 0.02, d) * (0.34 + 0.45 * exp(-d * 5.0)) * smoothstep(1.0, 0.86, abs(vS.y)) * smoothstep(0.0, 0.05, vS.x); a *= 0.94 + 0.06 * sin(uTime * 3.0 + vS.x * 9.0); gl_FragColor = vec4(uTint * a * 0.42, a); ' + TONED + ' }' })), 'read');
  read.position.set(spots.scroll[0], spots.scroll[1] + 0.008 + G, spots.scroll[2]);
  read.renderOrder = 3;

  // ---- the air ----

  const motes = sparks(ctx, 70, { size: 0.0045, life: 14, drift: true, fall: 0, tint: day ? [1, 0.88, 0.66] : [0.95, 0.72, 0.42] });
  motes.uniforms.uAt.value.set(-16, 1.0 + G, 86.4);
  motes.uniforms.uWay.value.set(0, 0.16, 0);
  motes.uniforms.uSpread.value = 1.9;
  motes.uniforms.uUp.value = day ? 0.20 : 0.16;
  const beam = shaft(ctx, { corner: [-16.92, 4.35 + G, 90.75], u: [1.84, 0, 0], v: [0, 1.75, 0], way: day ? [-0.10, -0.70, -0.70] : [0.34, -0.72, -0.60], long: day ? 6.6 : 6.0, tint: day ? [1.0, 0.88, 0.66] : [0.42, 0.48, 1.0], strength: day ? 0.115 : 0.055 });
  const air = [wicks(ctx, spots.flames, G, 0.085), motes, beam];
  group.add(...air.map((a) => a.mesh));

  // ---- who flies ----

  const bird = add(new THREE.Group(), 'inside-bird');
  const wings = [parts['wing-a'], parts['wing-b']];
  for (const w of wings) w.position.y -= G;
  parts.flyer.position.set(0, 0, 0);
  bird.add(parts.flyer, ...wings);
  const turnTo = (from, to, m) => from + Math.atan2(Math.sin(to - from), Math.cos(to - from)) * m;
  function fly(k, t) {                                                // k: how far from the last perch to the next
    const [a, b] = [PERCH[was.age], PERCH[kept.age < 0 ? AGES.length - 1 : kept.age]];      // until it is first called it sits at the end of the round
    const far = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const going = k > 0 && k < 1 && far > 0.1;
    const up = Math.sin(Math.PI * k);
    const at = (u) => { const w = Math.sin(Math.PI * u) * Math.min(0.55, 0.12 * far); return [a[0] + (b[0] - a[0]) * ease(u) + (-16 - (a[0] + b[0]) / 2) * w, a[1] + (b[1] - a[1]) * ease(u) + (85.6 - (a[1] + b[1]) / 2) * w]; };
    const [x, z] = at(k);
    bird.position.set(x, 4.527 + G + (going ? up * 0.42 : 0), z);
    let yaw = Math.atan2(b[2], b[3]);
    if (going) {
      const [x1, z1] = at(Math.min(1, k + 0.02));
      yaw = turnTo(turnTo(Math.atan2(a[2], a[3]), Math.atan2(x1 - x, z1 - z), span(k, 0, 0.15)), yaw, span(k, 0.85, 1));
    } else yaw += 0.22 * Math.sin(t * 0.4) * Math.sin(t * 0.13);
    bird.rotation.set(going ? 0.5 * up : 0, yaw, 0, 'YXZ');
    const spread = going ? span(k, 0, 0.10) * (1 - span(k, 0.92, 1)) : 0;
    wings.forEach((w, i) => {
      const s = i ? 1 : -1;
      w.rotation.set(0, s * (1 - spread) * 1.28, s * (spread * (0.75 * Math.sin(t * 15.0) + 0.15) - (1 - spread) * 1.18), 'ZYX');
      w.scale.setScalar(0.62 + 0.38 * spread);
    });
  }

  const thing = (id) => plan.things.find((q) => q.id === id);
  const scroll = new Map(POSTS.map((p, i) => [p.id, i]));
  const wanted = (i) => {
    if (kept.by === 'lot') return kept.lot === i ? 1 : 0;
    if (kept.by === 'drum') return POSTS[i].bay === kept.bay ? 0.8 : 0;
    if (kept.by === 'years') return POSTS[i].year === YEARS[kept.year] ? 0.8 : 0;
    return 0;
  };
  let stands = drumAt(kept.bay);

  return {
    verb: (id) => (scroll.has(id) || (id === 'library-lot' && kept.drawn) || (done[id] && thing(id).post) ? 'read' : 'work'),
    says(id) {                                                        // asked every frame of the thing that is looked at
      looked = { id, at: clock };
      if (scroll.has(id) || (done[id] && thing(id).post)) return null;
      if (id === 'library-drum' && done[id]) return SUBJECTS[kept.bay].name + ': ' + works(SHELVED[kept.bay].length);
      if (id === 'library-years' && done[id]) return YEARS[kept.year] + ': ' + works(ofYear(YEARS[kept.year]));
      if (id === 'library-bell' && kept.age >= 0) return AGES[kept.age][0] + ': ' + AGES[kept.age][1] + ' works of the canon';
      if (id === 'library-lot' && kept.drawn) return POSTS[kept.lot].post.title;
      return thing(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (scroll.has(id) || (done[id] && thing(id).post)) return thing(id).post;
      if (id === 'library-lot' && kept.drawn) { kept.drawn = false; return POSTS[kept.lot].post.slug; }
      if (id === 'library-drum') { was.bay = kept.bay; if (done[id]) kept.bay = (kept.bay + 1) % BAYS.length; kept.by = 'drum'; now.drum = t; }
      if (id === 'library-years') { was.year = kept.year; if (done[id]) kept.year = (kept.year + 1) % YEARS.length; kept.by = 'years'; now.years = t; }
      if (id === 'library-rod') now.rod = t;
      if (id === 'library-bell') { was.age = kept.age < 0 ? AGES.length - 1 : kept.age; kept.age = (kept.age + 1) % AGES.length; now.bell = t; }
      if (id === 'library-peg') now.peg = t;
      if (id === 'library-lot') { kept.lot = (Math.max(0, kept.lot) + 1 + Math.floor(Math.random() * (POSTS.length - 1))) % POSTS.length; kept.drawn = true; kept.by = 'lot'; now.lot = t; }
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const a of air) a.uniforms.uTime.value = time;
      halo.material.uniforms.uTime.value = time;
      read.material.uniforms.uTime.value = time;
      uniforms.uGlow.value.x = 1 + 0.022 * Math.sin(time * 7.3) * Math.sin(time * 2.9 + 1) + 0.014 * Math.sin(time * 13.1);
      // The scrolls: out as far as each is wanted, or looked at.
      const seen = clock - looked.at < 0.25 ? scroll.get(looked.id) ?? -1 : -1;
      const P = own.geometry.attributes.position;
      const { aOn, aOut } = halo.geometry.attributes;
      const by = Math.min(1, dt * (kept.by === 'years' ? 5 : 7));
      for (let i = 0; i < POSTS.length; i += 1) {
        out[i] += (Math.max(wanted(i), i === seen ? 1 : 0) - out[i]) * by;
        glowing[i] += (Math.max(wanted(i), i === seen ? 0.55 : 0, day ? 0 : 0.06) - glowing[i]) * by;      // after hours their ends glow a little by themselves
        if (Math.abs(out[i] - put[i]) < 0.002 && Math.abs(glowing[i] - aOn.array[i * 4]) < 0.002) continue;
        put[i] = out[i];
        const { way } = lies[i];
        for (let k = i * each * 3; k < (i + 1) * each * 3; k += 3) { P.array[k] = rest[k] + way.x * 0.085 * out[i]; P.array[k + 2] = rest[k + 2] + way.z * 0.085 * out[i]; }
        for (let k = 0; k < 4; k += 1) { aOn.array[i * 4 + k] = glowing[i]; aOut.array[i * 4 + k] = out[i]; }
        P.needsUpdate = aOn.needsUpdate = aOut.needsUpdate = true;
      }
      // The lamp of the cupboard that was asked for burns up, or a light before the one scroll that was drawn.
      const from = kept.by === 'drum' ? lampAt(kept.bay, 1.05) : kept.by === 'lot' ? lies[kept.lot].at.clone().addScaledVector(lies[kept.lot].way, 0.35).toArray().map((v, i) => (i === 1 ? v - G : v)) : [-20.4, 1.7, 81.9];
      const since = kept.by ? now[kept.by] : 0;
      uniforms.uExtra.value.set(from[0], from[1] + G, from[2], ({ drum: 0.62, lot: 0.05, years: 0.10 }[kept.by] ?? 0) * (since < 0 ? 1 : span(t - since, 0.3, 1.1)));
      // The drum: round by one face, the first time all the way, with a little run on.
      const d = t - now.drum;
      if (now.drum > 0 && d < 1.8) {
        const k = Math.min(1, d / 1.7);
        const to = drumAt(kept.bay) - (kept.bay <= was.bay ? Math.PI * 2 : 0);
        parts.drum.rotation.y = stands + (to - stands) * (1 - Math.pow(1 - k, 3) * Math.cos(k * 7.0));
      } else { stands = drumAt(kept.bay); parts.drum.rotation.y = stands; }
      // The peg: out of its hole, to the next, and in.
      const y = now.years > 0 ? t - now.years : 9;
      const pull = span(y, 0, 0.25) * (1 - span(y, 0.85, 1.05));
      parts.peg.position.set(YEARS_X, spots.years[1] + rowOf(was.year) + (rowOf(kept.year) - rowOf(was.year)) * span(y, 0.25, 0.85) + 0.05 * pull + G, spots.years[2] + 0.095 * pull - 0.018);
      if (y > 1.1) was.year = kept.year;
      // The rod, along the paper: whoever comes in finds it at the paper's beginning, which is at the east end.
      const r = done['library-rod'] ? (now.rod > 0 ? span(t - now.rod, 0, 2.6) : 1) : 0;
      const to = 0.16 + (3.5 * 0.62 - 0.16) * r;
      parts.rod.position.x = spots.scroll[0] + 1.75 - to;
      read.material.uniforms.uTo.value = to * span(r, 0, 0.06);
      // The bell, and who comes when it is rung.
      const b = now.bell > 0 ? t - now.bell : 99;
      parts.bell.rotation.x = 0.42 * Math.sin(b * 8.2) * Math.exp(-b * 1.1);
      parts.bell.rotation.z = 0.10 * Math.sin(b * 6.1) * Math.exp(-b * 1.3);
      fly(Math.min(1, Math.max(0, (b - 0.35) / 2.1)), t);
      if (b > 2.5 && kept.age >= 0) was.age = kept.age;
      const there = kept.age < 0 ? 0 : span(b, 2.0, 3.0);
      uniforms.uCards.value.set(kept.age, 0.55 * there * (0.95 + 0.05 * Math.sin(time * 1.7)), b < 2.5 && kept.age > 0 ? was.age : -9, 0.55 * (1 - span(b, 0.4, 1.4)));
      // The tag on the empty place turns on its thread, and swings a little.
      const g = done['library-peg'] ? (now.peg > 0 ? t - now.peg : 9) : 0;
      parts.tag.rotation.y = g ? Math.PI * 2 * span(g, 0.1, 1.4) : 0.12 * Math.sin(time * 0.7);
      parts.tag.rotation.z = 0.35 * Math.sin(g * 6.5) * Math.exp(-g * 1.4);
      // The lot: one slip up out of the urn.
      const l = kept.drawn ? (now.lot > 0 ? span(t - now.lot, 0, 0.9) : 1) : Math.max(0, (parts.lot.position.y - G - 0.93) / 0.26 - dt * 2.5);
      parts.lot.position.y = 0.93 + 0.26 * l + G;
      parts.lot.rotation.y = 2.6 * l;
    },
  };
}

// ---- shapes ----

// Shapes for built(): corners as [right, up, out of the shelf, its normal the same way, x and y of its place, how much of the light it has, its paint].
function turned(seg, paint, rings) {                                  // rings: [radius, out, its normal's part away from the axis and out, x of its place, light], from its front back
  const [V, I] = [[], []];
  for (const [r, z, nr, nz, u, l] of rings) for (let k = 0; k <= seg; k += 1) { const a = (Math.PI * 2 * k) / seg; V.push([r * Math.cos(a), r * Math.sin(a), z, nr * Math.cos(a), nr * Math.sin(a), nz, u, 1 + k / seg, l, paint]); }
  const w = seg + 1;
  for (let i = 0; i < rings.length - 1; i += 1) for (let k = 0; k < seg; k += 1) { const a = i * w + k; if (rings[i][0] > 1e-6) I.push(a, a + w, a + 1); I.push(a + 1, a + w, a + w + 1); }
  return { V, I };
}
const joined = (...parts) => { const [V, I] = [[], []]; for (const p of parts) { I.push(...p.I.map((i) => i + V.length)); V.push(...p.V); } return { V, I }; };
// A roll, its radius 1 (all but how long it is, which is metres): its end, and of its side what is not underneath.
function rolled(seg, long, high = 0) {                                // high: over the eye, so its upper side is what nobody sees
  const [V, I] = [[], []];
  const at = Array.from({ length: seg + 1 }, (_, k) => (Math.PI * 2 * k) / seg - Math.PI / 2);
  V.push([0, 0, 0, 0, 0, 1, 1, 1, 1, 'libraryroll']);
  at.forEach((a, k) => V.push([Math.cos(a), Math.sin(a), 0, 0.18 * Math.cos(a), 0.18 * Math.sin(a), 0.98, 2, 1 + k / seg, 1, 'libraryroll']));
  for (let k = 1; k <= seg; k += 1) I.push(0, k, k + 1);
  const from = V.length;
  at.forEach((a, k) => V.push([Math.cos(a), Math.sin(a), 0, Math.cos(a), Math.sin(a), 0, 3, 1 + k / seg, 0.9, 'libraryroll'], [Math.cos(a), Math.sin(a), -long, Math.cos(a), Math.sin(a), 0, 3 + long, 1 + k / seg, 0.25, 'libraryroll']));
  for (let k = 0; k < seg; k += 1) if (Math.sin((at[k] + at[k + 1]) / 2) * (high ? -1 : 1) > -0.25) { const a = from + k * 2; I.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); }
  return { V, I };
}
// A box, its front, top and sides: x, y and z from and to.
function box(paint, x0, x1, y0, y1, z0, z1, light = 1) {
  const [V, I] = [[], []];
  for (const [n, c] of [[[0, 0, 1], [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]]], [[0, 1, 0], [[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]]], [[1, 0, 0], [[x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]]], [[-1, 0, 0], [[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]]]]) {
    const f = V.length;
    for (const [x, y, z] of c) V.push([x, y, z, ...n, 1 + x + z, 1 + y, light, paint]);
    I.push(f, f + 1, f + 2, f, f + 2, f + 3);
  }
  return { V, I };
}
const SPARE = rolled(18, 0.24);                                       // within reach
const ROLL_LOW = rolled(14, 0.22, 1);                                 // on the shelves just over the eye
const ROLL_HIGH = rolled(12, 0.22, 1);                                // over the head
const BOOK = (() => {                                                  // its width 1, its height 1
  const [V, I] = [[], []];
  for (const y of [0, 1]) for (const [x, z, nx, nz, u] of [[-0.5, -0.013, -0.95, 0.3, -1], [-0.36, -0.003, -0.6, 0.8, -0.72], [0, 0.002, 0, 1, 0], [0.36, -0.003, 0.6, 0.8, 0.72], [0.5, -0.013, 0.95, 0.3, 1]]) V.push([x, y - 0.5, z, nx, 0, nz, 2 + u, 1 + y, y ? 1 : 0.8, 'librarybook']);
  for (let k = 0; k < 4; k += 1) I.push(k, k + 1, k + 5, k + 1, k + 6, k + 5);
  for (const [x, z] of [[-0.42, -0.012], [0.42, -0.012], [0.42, -0.18], [-0.42, -0.18]]) V.push([x, 0.485, z, 0, 1, 0, 1 + x, 1 + z, 0.7, 'parch']);
  I.push(10, 11, 12, 10, 12, 13);
  for (const s of [-1, 1]) { const f = V.length; for (const [y, z] of [[-0.5, -0.013], [0.5, -0.013], [0.5, -0.19], [-0.5, -0.19]]) V.push([0.5 * s, y, z, s, 0, 0, 2 + 0.9 * s, 1.5 + 0.02 * y, 0.5, 'librarybook']); I.push(...(s > 0 ? [f, f + 2, f + 1, f, f + 3, f + 2] : [f, f + 1, f + 2, f, f + 2, f + 3])); }
  return { V, I, book: true };
})();
// A post's own: fatter, a ribbon round it, its rod through it with a gilt knob, and the rest of dark wood it lies on.
const POST = joined(
  rolled(24, 0.26),
  turned(10, 'gilt', [[0, 0.052, 0, 1, 1.8, 1], [0.24, 0.047, 0.55, 0.83, 1.7, 1], [0.40, 0.031, 1, 0, 1.5, 1], [0.20, 0.0, 0.9, -0.3, 1.2, 0.8]]),
  turned(24, 'dye', [[1.045, -0.048, 0.8, 0.6, 1.0, 0.95], [1.045, -0.070, 1, 0, 1.3, 0.8]]),
);
// What each has under it whether it slides out or not: two blocks it lies on, and the plate with its title between two clips.
const REST = joined(...[-0.066, -0.050, 0.044].map((x, i) => box('oak', x, x + (i === 1 ? 0.100 : 0.022), -0.162, i === 1 ? -0.054 : -0.022, -0.200, -0.022, 0.75)));
const PLATE = joined(box('parch', -0.182, 0.182, -0.034, 0.034, -0.006, 0, 1), ...[-0.186, 0.186].map((x) => box('bronze', x - 0.008, x + 0.008, -0.041, 0.041, -0.008, 0.005, 1)));
const DYES = ['rubro', 'verde', 'porphyry', 'azure', 'gold', 'felt', 'leather', 'cloth'];
// All of them in one mesh, in the room's own material: each at its place, the way it looks, as large as it is, with the light that was baked there.
function built(THREE, list, material) {
  const n = list.reduce((k, [, s]) => k + s.V.length, 0);
  const [P, N, U, O, L] = [3, 3, 2, 4, 3].map((k) => new Float32Array(n * k));
  const I = new Uint32Array(list.reduce((k, [, s]) => k + s.I.length, 0));
  let [v, i] = [0, 0];
  for (const [{ at, way, r, tone, light, dye, lean = 0 }, shape] of list) {
    const [rx, rz] = [way.z, -way.x];
    const [ls, lc] = [Math.sin(lean), Math.cos(lean)];
    const h = shape.book ? 0.185 + 0.075 * Math.abs(((tone * 7) % 2) - 1) : r;       // library.py books() has the same rule
    for (const k of shape.I) { I[i] = v + k; i += 1; }
    for (const [x, y0, z0, nx, ny0, nz0, a, b, l, paint] of shape.V) {
      const [y, z, ny, nz] = lean ? [y0 * lc + z0 * ls, z0 * lc - y0 * ls, ny0 * lc + nz0 * ls, nz0 * lc - ny0 * ls] : [y0, z0, ny0, nz0];
      P.set([at.x + rx * x * r + way.x * z, at.y + y * h, at.z + rz * x * r + way.z * z], v * 3);
      N.set([rx * nx + way.x * nz, ny, rz * nx + way.z * nz], v * 3);
      U.set([a, b], v * 2);
      O.set([IDS.indexOf(paint === 'dye' ? DYES[dye] : paint), tone, /^library/.test(paint) ? 2 : 0, 0], v * 4);
      L.set(light.map((q) => q * Math.sqrt(l)), v * 3);
      v += 1;
    }
  }
  const g = new THREE.BufferGeometry();
  for (const [name, array, size] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2], ['aOwn', O, 4], ['aLight', L, 3]]) g.setAttribute(name, new THREE.BufferAttribute(array, size));
  g.setIndex(new THREE.BufferAttribute(I, 1));
  g.computeBoundingSphere();
  const mesh = new THREE.Mesh(g, material);
  mesh.renderOrder = -10.88;
  return mesh;
}

// ---- drawn on what is written on ----

// Many small pictures on one canvas, laid over flat pieces of the room, in one draw. list: { at, u, v, w, h, draw(g, w, h) }, px: how many to a metre.
function sheets({ THREE, rig }, list, px, up) {
  const wide = Math.min(4096, Math.max(...list.map(({ w }) => Math.round(w * px)), 2048));
  let [x, y, row] = [0, 0, 0];
  const at = list.map(({ w, h }) => {
    const [pw, ph] = [Math.min(wide, Math.round(w * px)), Math.round(h * px)];
    if (x + pw > wide) { x = 0; y += row + 4; row = 0; }
    const spot = [x, y, pw, ph];
    x += pw + 4;
    row = Math.max(row, ph);
    return spot;
  });
  const high = y + row;
  const map = rig.canvasTex(wide, high, (g) => list.forEach(({ draw }, i) => { const [a, b, w, h] = at[i]; g.save(); g.beginPath(); g.rect(a, b, w, h); g.clip(); g.translate(a, b); draw(g, w, h); g.restore(); }));
  const [P, U, I] = [[], [], []];
  list.forEach(({ at: [cx, cy, cz], u, v, w, h }, i) => {
    const [a, b, pw, ph] = at[i];
    for (const [s, t] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      P.push(cx + (u[0] * s * w + v[0] * t * h) / 2, cy + up + (u[1] * s * w + v[1] * t * h) / 2, cz + (u[2] * s * w + v[2] * t * h) / 2);
      U.push((a + (s > 0 ? pw : 0)) / wide, 1 - (b + (t > 0 ? 0 : ph)) / high);
    }
    I.push(...[0, 1, 2, 0, 2, 3].map((k) => i * 4 + k));
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
  g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
  m.renderOrder = 2;
  return m;
}
// Words in as few lines as they need, as large as fits.
function fill(g, font, words, x, y, w, h, most) {
  for (let size = most; ; size *= 0.94) {
    g.font = font(size);
    const lines = [];
    for (const word of words.split(' ')) { const line = lines.length ? lines.at(-1) + ' ' + word : word; if (lines.length && g.measureText(line).width <= w) lines[lines.length - 1] = line; else lines.push(word); }
    if ((lines.length * size * 1.04 > h || lines.some((l) => g.measureText(l).width > w)) && size > most * 0.4) continue;
    lines.forEach((l, i) => g.fillText(l, x, y + (i - (lines.length - 1) / 2) * size * 1.04 + size * 0.33));
    return;
  }
}
const short = (title) => { const i = title.search(/(?<!Magic): /); return i > 0 ? title.slice(0, i) : title; };
const label = (rig, post, ink) => (g, w, h) => {
  g.fillStyle = ink;
  g.textAlign = 'center';
  fill(g, (s) => rig.font('serif', s), short(post.title), w / 2, h * 0.5, w * 0.95, h * 0.98, h * 0.56);
};
const spaced = (g, text, x, y, by) => { let at = x - [...text].reduce((n, c) => n + g.measureText(c).width + by, -by) / 2; g.textAlign = 'left'; for (const c of text) { g.fillText(c, at, y); at += g.measureText(c).width + by; } };
const gilded = (rig, name) => (g, w, h) => {
  g.font = rig.font('serif', h * 0.86);
  const by = h * 0.16;
  g.fillStyle = 'rgba(20, 6, 2, 0.75)';
  spaced(g, name.toUpperCase(), w / 2 + h * 0.025, h * 0.835, by);
  const s = g.createLinearGradient(0, h * 0.1, 0, h * 0.85);
  s.addColorStop(0, '#ffe6a8');
  s.addColorStop(0.5, '#d9a043');
  s.addColorStop(1, '#a86a22');
  g.fillStyle = s;
  spaced(g, name.toUpperCase(), w / 2, h * 0.80, by);
};
// Cut in marble and painted red, as names on brackets were.
const cut = (rig, name, day) => (g, w, h) => {
  const by = h * 0.10;
  g.font = rig.font('serif', h * 0.86);
  for (const [dx, dy, ink] of [[0.012, 0.022, `rgba(255, 250, 238, ${day ? 0.45 : 0.10})`], [0, 0, day ? '#74200f' : '#4e1712'], [0.010, 0, day ? '#74200f' : '#4e1712']]) { g.fillStyle = ink; spaced(g, name, w / 2 + h * dx, h * (0.80 + dy), by); }
};
const motto = (rig, day) => (g, w, h) => {
  g.fillStyle = day ? '#4a0f08' : '#e6b660';
  g.font = rig.font('serif', h * 0.50);
  spaced(g, 'TAKE WHAT YOU LIKE. PUT IT BACK.', w / 2, h * 0.64, h * 0.05);
};
// Gold laid into the three panels of coloured stone over the door: a running key round each, and in the middle what the room is for.
const inlaid = (what) => (g, w, h) => {
  const u = h * 0.030;
  g.strokeStyle = '#a97a34';
  g.fillStyle = '#a97a34';
  g.globalAlpha = 0.80;
  g.lineJoin = 'miter';
  g.lineWidth = u * 0.42;
  const [x0, y0] = [h * 0.085, h * 0.085];
  g.strokeRect(x0 - u * 1.2, y0 - u * 1.2, w - 2 * x0 + u * 2.4, h - 2 * y0 + u * 2.4);
  const run = (long, place) => {                                      // the key, along one side
    const n = Math.round(long / (u * 5));
    const s = long / n;
    g.save();
    place();
    g.beginPath();
    for (let k = 0; k < n; k += 1) { const a = k * s; [[0, 4], [0, 0], [0.8, 0], [0.8, 3], [0.4, 3], [0.4, 1.5]].forEach(([p, r], i) => g[i ? 'lineTo' : 'moveTo'](a + p * s, r * u)); g.moveTo(a, 4 * u); g.lineTo(a + s, 4 * u); }
    g.stroke();
    g.restore();
  };
  const [lw, lh] = [w - 2 * x0 - 8 * u, h - 2 * y0 - 8 * u];
  run(lw, () => g.translate(x0 + 4 * u, y0));
  run(lw, () => { g.translate(w - x0 - 4 * u, h - y0); g.rotate(Math.PI); });
  run(lh, () => { g.translate(w - x0, y0 + 4 * u); g.rotate(Math.PI / 2); });
  run(lh, () => { g.translate(x0, h - y0 - 4 * u); g.rotate(-Math.PI / 2); });
  for (const [x, y] of [[x0, y0], [w - x0 - 4 * u, y0], [x0, h - y0 - 4 * u], [w - x0 - 4 * u, h - y0 - 4 * u]]) { g.strokeRect(x + u * 0.5, y + u * 0.5, u * 3, u * 3); g.fillRect(x + u * 1.5, y + u * 1.5, u, u); }
  g.translate(w / 2, h / 2);
  g.scale(h * 0.27, h * 0.27);
  g.lineWidth = 0.035;
  g.lineCap = 'round';
  what(g);
  // Worn: here and there the gold has gone.
  g.globalCompositeOperation = 'destination-out';
  for (let k = 0; k < 260; k += 1) { const [a, b, c] = [1, 2, 3].map((n) => { const v = Math.sin(k * 12.9898 * n + n * 78.233) * 43758.5453; return v - Math.floor(v); }); g.globalAlpha = 0.25 + 0.6 * c; g.beginPath(); g.ellipse((a - 0.5) * 7.4, (b - 0.5) * 3.7, 0.012 + 0.05 * c * c, 0.008 + 0.022 * c, a * 6, 0, 6.29); g.fill(); }
};
const line = (g, pts) => { g.beginPath(); g.moveTo(...pts[0]); for (const p of pts.slice(1)) { if (p.length === 2) g.lineTo(...p); else g.bezierCurveTo(...p); } g.stroke(); };
const lyre = (g) => {
  for (const s of [-1, 1]) {
    g.lineWidth = 0.075;
    line(g, [[0.16 * s, 0.62], [0.72 * s, 0.50, 0.62 * s, 0.02, 0.44 * s, -0.28], [0.34 * s, -0.46, 0.40 * s, -0.72, 0.62 * s, -0.74]]);
    g.beginPath(); g.arc(0.60 * s, -0.66, 0.08, 0, 6.29); g.fill();
    g.lineWidth = 0.035;
    line(g, [[0.62 * s, 0.86], [0.95 * s, 0.70, 1.05 * s, 0.30, 0.98 * s, -0.10]]);
    for (let k = 0; k < 6; k += 1) { const a = 0.86 - 0.17 * k; const x = (0.66 + 0.34 * Math.sin(k * 0.32)) * s; g.beginPath(); g.ellipse(x + 0.09 * s, a - 0.06, 0.12, 0.040, (0.5 - 0.1 * k) * -s, 0, 6.29); g.fill(); g.beginPath(); g.ellipse(x - 0.07 * s, a - 0.11, 0.11, 0.036, (1.9 - 0.1 * k) * -s, 0, 6.29); g.fill(); }
  }
  g.lineWidth = 0.06; line(g, [[-0.48, -0.44], [0.48, -0.44]]);
  g.lineWidth = 0.018; for (const x of [-0.15, -0.075, 0, 0.075, 0.15]) line(g, [[x * 1.2, -0.44], [x, 0.56]]);
  g.beginPath(); g.ellipse(0, 0.64, 0.30, 0.13, 0, 0, 6.29); g.fill();
};
const inkwell = (g) => {                                              // a book roll half open, a pen across it
  g.lineWidth = 0.045;
  for (const s of [-1, 1]) {
    g.strokeRect(0.62 * s - 0.09, -0.58, 0.18, 1.16);
    for (const y of [-0.66, 0.66]) { g.beginPath(); g.arc(0.62 * s, y, 0.055, 0, 6.29); g.fill(); }
    g.lineWidth = 0.02; line(g, [[0.62 * s - 0.03, -0.54], [0.62 * s - 0.03, 0.54]]); g.lineWidth = 0.045;
  }
  line(g, [[-0.53, -0.52], [-0.2, -0.46, 0.2, -0.58, 0.53, -0.52]]);
  line(g, [[-0.53, 0.52], [-0.2, 0.58, 0.2, 0.46, 0.53, 0.52]]);
  g.lineWidth = 0.026;
  for (let k = 0; k < 6; k += 1) { const y = -0.33 + k * 0.135; line(g, [[-0.42, y], [-0.04 - 0.05 * (k % 2), y]]); line(g, [[0.06, y], [0.42 - 0.08 * ((k + 1) % 3), y]]); }
  g.lineWidth = 0.05; line(g, [[-0.86, 0.92], [0.80, -0.86]]);
  g.beginPath(); g.moveTo(-0.96, 1.03); g.lineTo(-0.89, 0.86); g.lineTo(-0.79, 0.95); g.fill();
  for (const s of [-1, 1]) for (let k = 0; k < 5; k += 1) { g.beginPath(); g.ellipse(s * (1.02 - 0.012 * k * k), -0.40 + 0.2 * k, 0.11, 0.036, s * (k % 2 ? 0.7 : -0.7), 0, 6.29); g.fill(); }
};
const wreath = (day) => (g) => {
  for (const s of [-1, 1]) for (let k = 0; k < 13; k += 1) {
    const a = Math.PI / 2 + s * (0.16 + k * 0.218);
    for (const [r, t, l] of [[1.02, 0.55, 0.17], [0.86, -0.55, 0.15]]) { g.save(); g.translate(Math.cos(a) * r, Math.sin(a) * r); g.rotate(a + s * (Math.PI / 2 - t)); g.beginPath(); g.ellipse(0, 0, l, 0.050, 0, 0, 6.29); g.fill(); g.restore(); }
    if (k % 3 === 1) { g.beginPath(); g.arc(Math.cos(a + 0.1 * s) * 0.74, Math.sin(a + 0.1 * s) * 0.74, 0.032, 0, 6.29); g.fill(); }
  }
  g.beginPath(); g.arc(0, 0, 0.94, Math.PI / 2 + 0.1, Math.PI / 2 - 0.1 + Math.PI * 2 - 0.62, false); g.stroke();
  g.lineWidth = 0.05; line(g, [[-0.24, 1.22], [-0.08, 0.98, 0.08, 0.98, 0.24, 1.22]]);
  if (day) {
    g.beginPath(); g.arc(0, 0, 0.21, 0, 6.29); g.fill();
    for (let k = 0; k < 16; k += 1) { const a = (Math.PI * k) / 8; const far = k % 2 ? 0.44 : 0.58; g.beginPath(); g.moveTo(Math.cos(a - 0.13) * 0.27, Math.sin(a - 0.13) * 0.27); g.lineTo(Math.cos(a) * far, Math.sin(a) * far); g.lineTo(Math.cos(a + 0.13) * 0.27, Math.sin(a + 0.13) * 0.27); g.fill(); }
  } else {
    g.beginPath(); g.arc(-0.04, 0, 0.46, 0.75, Math.PI * 2 - 0.75); g.bezierCurveTo(0.02, -0.22, 0.02, 0.22, 0.297, 0.313); g.fill();
    for (const [x, y, r] of [[0.36, 0, 0.13], [0.20, -0.52, 0.06], [0.50, 0.34, 0.06]]) { g.beginPath(); for (let k = 0; k < 10; k += 1) { const a = (Math.PI * k) / 5 - Math.PI / 2; const q = k % 2 ? r * 0.42 : r; g[k ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q); } g.fill(); }
  }
  // A spray of olive out to each side.
  for (const s of [-1, 1]) {
    const stem = (k) => [1.34 + 0.215 * k, 0.16 * Math.sin(k * 0.72 + 0.4)];
    g.lineWidth = 0.035;
    line(g, Array.from({ length: 25 }, (_, i) => stem(i / 4)).map(([x, y]) => [x * s, y]));
    for (let k = 0; k <= 6; k += 1) {
      const [x, y] = stem(k);
      const long = 0.20 - 0.014 * k;
      for (const up of k === 6 ? [0] : [-1, 1]) { g.beginPath(); g.ellipse((x + long * (up ? 0.72 : 1)) * s, y + up * long * 0.66, long, 0.052, s * up * 0.74, 0, 6.29); g.fill(); }
      if (k % 2 === 1) { g.beginPath(); g.arc(x * s, y - 0.085, 0.036, 0, 6.29); g.fill(); }
    }
  }
};
const plinth = (rig, day) => (g, w, h) => {
  g.fillStyle = '#e3b45c';
  g.globalAlpha = 0.92;
  g.font = rig.font('serif', h * 0.24);
  spaced(g, 'ASK', w / 2, h * 0.36, h * 0.05);
  spaced(g, day ? 'MINERVA' : 'THE OWL', w / 2, h * 0.68, h * 0.05);
};
// The tablet of the years: a hole by each, and a stud for every post of it.
const yearsOf = (rig, day) => (g, w, h) => {
  const u = h;
  const round = (x, y, r, stops) => { const s = g.createRadialGradient(x - r * 0.25, y - r * 0.3, r * 0.05, x, y, r); stops.forEach(([a, c]) => s.addColorStop(a, c)); g.fillStyle = s; g.beginPath(); g.arc(x, y, r, 0, 6.29); g.fill(); };
  YEARS.forEach((year, k) => {
    const y = h / 2 - rowOf(k) * u;
    const x = w / 2 - 0.56 * u;
    const n = ofYear(year);
    round(x, y, 0.021 * u, [[0, 'rgba(10, 6, 4, 0.95)'], [0.7, 'rgba(20, 12, 8, 0.9)'], [1, 'rgba(20, 12, 8, 0)']]);
    g.fillStyle = day ? 'rgba(122, 24, 14, 0.92)' : '#e0ab58';
    g.font = rig.font('serif', 0.088 * u);
    g.textAlign = 'left';
    g.fillText(String(year), x + 0.060 * u, y + 0.030 * u);
    for (let i = 0; i < n; i += 1) {
      const [cx, cy] = [x + (0.310 + 0.0405 * (i % 20)) * u, y + (i > 19 ? 0.028 : n > 20 ? -0.016 : 0) * u];
      g.fillStyle = 'rgba(30, 16, 8, 0.45)';
      g.beginPath(); g.arc(cx + 0.003 * u, cy + 0.004 * u, 0.0145 * u, 0, 6.29); g.fill();
      round(cx, cy, 0.0135 * u, [[0, '#ffe2a0'], [0.55, '#c98a34'], [1, '#5e3812']]);
    }
    g.strokeStyle = 'rgba(70, 44, 26, 0.35)';
    g.lineWidth = 0.0022 * u;
    if (k < YEARS.length - 1) { g.beginPath(); g.moveTo(x - 0.03 * u, y + 0.059 * u); g.lineTo(w / 2 + 0.60 * u, y + 0.059 * u); g.stroke(); }
  });
};
const face = (rig, name, n, ink) => (g, w, h) => {
  g.fillStyle = ink;
  g.textAlign = 'center';
  const lines = name.replace(' and ', ' & ').split(' ').reduce((a, word) => { if (a.length && (a.at(-1) + ' ' + word).length <= 8) a[a.length - 1] += ' ' + word; else a.push(word); return a; }, []);
  const size = lines.reduce((s, l) => { g.font = rig.font('serif', 100); return Math.min(s, (w * 0.90 * 100) / g.measureText(l).width); }, h * 0.155);
  g.font = rig.font('serif', size);
  lines.forEach((l, i) => g.fillText(l, w / 2, h * 0.36 + (i - (lines.length - 1) / 2) * size * 1.12 + size * 0.3));
  g.fillStyle = '#8e2f20';
  g.fillRect(w * 0.22, h * 0.655, w * 0.56, h * 0.006);
  g.font = rig.font('serif', h * 0.135);
  g.fillText(String(n), w / 2, h * 0.80);
  g.font = rig.font('serif', h * 0.056, { italic: true });
  g.fillText(n === 1 ? 'work' : 'works', w / 2, h * 0.875);
};
// A hand's writing, a line at a time: loops, no letters.
function scrawl(g, r, x0, x1, y, high, thick) {
  let x = x0;
  while (x < x1 - high) {
    const long = Math.min(x1 - x, high * (1.6 + 4.2 * r()));
    g.lineWidth = thick * (0.8 + 0.5 * r());
    g.beginPath();
    g.moveTo(x, y);
    for (let q = 0; q < long; q += high * 0.52) g.quadraticCurveTo(x + q + high * 0.14, y - high * (r() < 0.2 ? 1.5 : 0.75) * (0.6 + 0.4 * r()), x + q + high * 0.52, y + (r() < 0.12 ? high * 0.6 : 0));
    g.stroke();
    x += long + high;
  }
}
const paperOf = (rig, ink) => (g, w, h) => {
  const r = rig.seeded(55);
  g.strokeStyle = ink;
  g.fillStyle = ink;
  const cols = 15;
  for (let c = 0; c < cols; c += 1) {
    const [x0, x1] = [w * (0.012 + (c * 0.976) / cols), w * (0.012 + ((c + 0.86) * 0.976) / cols)];
    if (c === 0) { g.textAlign = 'center'; g.font = rig.font('serif', h * 0.115); g.fillText('Unprovable', (x0 + x1) / 2, h * 0.40); g.fillText('Competence', (x0 + x1) / 2, h * 0.54); g.strokeStyle = '#8e2f20'; g.lineWidth = h * 0.008; g.strokeRect(x0 + h * 0.01, h * 0.20, x1 - x0 - h * 0.02, h * 0.44); g.strokeStyle = ink; continue; }
    g.globalAlpha = 0.72 + 0.2 * r();
    for (let k = 0; k < 13; k += 1) scrawl(g, r, x0 + (k ? 0 : h * 0.12), k === 12 ? x0 + (x1 - x0) * 0.55 : x1, h * (0.115 + 0.064 * k), h * 0.030, h * 0.0062);
    if (c % 4 === 1) { g.fillStyle = '#8e2f20'; g.font = rig.font('serif', h * 0.14); g.textAlign = 'left'; g.globalAlpha = 0.9; g.fillText('ABCD'[Math.floor(c / 4)], x0 - h * 0.004, h * 0.135); g.fillStyle = ink; }
  }
};
const pageOf = (rig, ink, s) => (g, w, h) => {
  const r = rig.seeded(77 + s);
  g.globalAlpha = 0.8;
  if (s < 0) {
    g.strokeStyle = '#7a2a1c';
    g.lineWidth = h * 0.006;
    g.beginPath();
    for (const k of [0.13, 0.10, 0.06]) { g.moveTo(w / 2 + h * k, h * 0.27); g.arc(w / 2, h * 0.27, h * k, 0, 6.29); }
    for (let k = 0; k < 8; k += 1) { const a = (k * Math.PI) / 4; g.moveTo(w / 2 + Math.cos(a) * h * 0.06, h * 0.27 + Math.sin(a) * h * 0.06); g.lineTo(w / 2 + Math.cos(a) * h * 0.13, h * 0.27 + Math.sin(a) * h * 0.13); }
    g.stroke();
  }
  g.strokeStyle = ink;
  for (let k = s < 0 ? 9 : 0; k < 18; k += 1) scrawl(g, r, w * 0.06, w * 0.94, h * (0.07 + 0.052 * k), h * 0.020, h * 0.0045);
};
const tagOf = (rig, ink) => (g, w, h) => {
  g.fillStyle = ink;
  g.textAlign = 'center';
  g.font = rig.font('serif', h * 0.185);
  g.fillText('Williams', w / 2, h * 0.23);
  g.font = rig.font('serif', h * 0.135, { italic: true });
  g.fillText('A Critique of', w / 2, h * 0.41);
  g.fillText('Utilitarianism', w / 2, h * 0.56);
  g.fillStyle = '#a02818';
  g.font = rig.font('serif', h * 0.185);
  g.fillText('not found', w / 2, h * 0.83);
};
const goneOf = () => (g, w, h) => {                                    // where it would lie: a ring in the dust
  g.strokeStyle = 'rgba(214, 178, 120, 0.42)';
  g.lineWidth = h * 0.012;
  g.setLineDash([h * 0.05, h * 0.04]);
  g.beginPath();
  g.arc(w / 2, h * 0.56, h * 0.27, 0, 6.29);
  g.stroke();
};
