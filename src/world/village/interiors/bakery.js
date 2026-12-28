// The bakery: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/bakery.py what they look like).
//
//   note    the note comes off its nail and burns in the oven's mouth, while the next is written on the shelf and goes up in its place
//   bench   the knocker taps the loaf on the marble and four lamps answer in turn, a proof each: all four and it goes to the basket, one out and it goes to the pigs
//   wood    an armful burns and the hand of the hours goes round. At eighty-five the oven's doors shut and it idles; the next press is the window's reset
//   mill    the stone goes round once, and the slate says what the scanners said and what was found there: most of it is chaff
//   hatch   the bar goes up, the shutter after it, and the batch goes out to the street. From then on it opens the post
//
// Two things in it are real and old (world-models/town/SOURCES.md): on the back wall over the sleeper a Roman painting of wheat and fruit hung on a column, and between the bench and
// the oven a museum's scan of a Roman lady (bakery.py lady(), scan.py SCANS), who has an eye on the door.
//
// What it says is the post's own (improve-while-i-sleep). How far the dial's hands stand before they reach their marks is a picture, not a record.
// A loaf comes in the room's file as one lit triangle and is baked here (loaves()).
import { flames, shaft, sparks, steam } from './air.js';
import { paper, wicks } from './many.js';
import { KIND, PAINTS } from './paints.js';
import { photographed } from './sets.js';

const MID = 76.7333;
const MILL = [30.4, 74.1];
const OVEN = 76.35;

// As bakery.py has them: how tall she is with her foot, which way she is turned, where she stands; the painting's middle along the wall, its foot, its size there.
const LADY = { high: 0.56, gaze: (238 * Math.PI) / 180, x: 32.28 };
const WHEAT = { z: 72.53, y: 1.2484, w: 0.6393, h: 0.87 };
// The line it broke along, traced from the museum's photograph, in metres from that picture's lower left: what is outside it there is the museum's own filling, and is not shown.
const EDGE = [
  [0.046, 0.83], [0.054, 0.8332], [0.0718, 0.832], [0.0898, 0.84], [0.1259, 0.8452], [0.1319, 0.85], [0.1631, 0.8467], [0.1646, 0.836], [0.1759, 0.826], [0.1879, 0.834], [0.1957, 0.8467], [0.3038, 0.8495], [0.3916, 0.8437], [0.4096, 0.8325],
  [0.4196, 0.8325], [0.4216, 0.846], [0.4416, 0.8452], [0.4654, 0.8332], [0.4714, 0.818], [0.4814, 0.8042], [0.4829, 0.7974], [0.5117, 0.7974], [0.5317, 0.7942], [0.5567, 0.8119], [0.5667, 0.8112], [0.5818, 0.7949], [0.6043, 0.7824], [0.6155, 0.7724],
  [0.6185, 0.7599], [0.6163, 0.7049], [0.6213, 0.6873], [0.618, 0.6623], [0.6213, 0.6298], [0.617, 0.5898], [0.6213, 0.5447], [0.6218, 0.3971], [0.6198, 0.3553], [0.615, 0.3378], [0.6198, 0.3303], [0.6173, 0.2953], [0.6198, 0.2802], [0.6055, 0.2665],
  [0.6068, 0.2552], [0.6023, 0.2427], [0.6048, 0.2177], [0.6005, 0.1594], [0.6073, 0.1326], [0.5918, 0.1026], [0.6018, 0.0826], [0.5843, 0.0726], [0.5642, 0.0601], [0.5417, 0.0438], [0.4942, 0.0313], [0.4116, 0.0343], [0.3355, 0.0323], [0.3038, 0.0243],
  [0.2717, 0.0303], [0.1599, 0.027], [0.1199, 0.023], [0.0918, 0.0243], [0.0758, 0.0343], [0.052, 0.0323], [0.036, 0.035], [0.0388, 0.0503], [0.0288, 0.1261], [0.03, 0.2495], [0.025, 0.3195], [0.0265, 0.5047], [0.0285, 0.6248], [0.034, 0.6448],
  [0.034, 0.6598], [0.0265, 0.6848], [0.031, 0.7124], [0.0425, 0.7349], [0.0475, 0.7699],
];
const n4 = (v) => v.toFixed(4);
const HEAD = `
// Where a painted panel is closed anew: how red, and how gold inside that. Its red upright is where q.x is 0, the panel itself where q.x is less; q.y is over the floor.
vec4 ended(vec2 q, float px) {
  float in_ = min(-q.x, min(q.y - 1.22, 2.15 - q.y)); float red_ = smoothstep(0.0075 + px, 0.0055, abs(in_)); float gold_ = smoothstep(0.0036 + px, 0.0018, abs(in_ - 0.040)); return vec4(red_, gold_, 0.0, 0.0);
}
// How far inside the old piece's edge a spot is, in metres; well inside it nobody asks how far.
const vec2 EDGE_[${EDGE.length}] = vec2[${EDGE.length}](${EDGE.map((q) => 'vec2(' + q.map(n4).join(', ') + ')').join(', ')});
float broken(vec2 q) {
  if (q.x > 0.065 && q.x < 0.575 && q.y > 0.090 && q.y < 0.780) return 0.020;
  float d_ = 9.0; float in_ = -1.0; vec2 b = EDGE_[${EDGE.length - 1}];
  for (int i = 0; i < ${EDGE.length}; i++) { vec2 a = EDGE_[i]; vec2 e = b - a; vec2 w = q - a; vec2 r = w - e * clamp(dot(w, e) / dot(e, e), 0.0, 1.0); d_ = min(d_, dot(r, r)); if ((a.y > q.y) != (b.y > q.y) && q.x < e.x * w.y / e.y + a.x) in_ = -in_; b = a; }
  return in_ * sqrt(d_);
}
// Painted on the walls and burnt in the slate: a round loaf in eight, and an ear of wheat, each about the middle of its place, in metres.
float roundloaf(vec2 q, float r) { float a = atan(q.y, q.x); return length(q) - r * (1.0 - 0.07 * smoothstep(0.80, 1.0, abs(cos(a * 4.0)))); }
float wheatear(vec2 q, float px) {
  float bend_ = 0.10 * q.y * q.y * 4.0; q.x -= bend_; float stem = smoothstep(0.0032 + px, 0.0016, abs(q.x)) * step(-0.17, q.y) * step(q.y, 0.05);
  float v = (q.y - 0.0) / 0.026; float k = floor(v); vec2 c = vec2(abs(q.x) - 0.013, (fract(v) - 0.5) * 0.026); c = vec2(c.x * 0.80 - c.y * 0.60, c.x * 0.60 + c.y * 0.80); float corn_ = smoothstep(px, -px, length(c * vec2(1.9, 1.0)) - 0.0155) * step(0.0, k) * step(k, 5.5);
  float beard = smoothstep(0.0018 + px, 0.0006, abs(abs(q.x) - 0.018 - 0.35 * (q.y - 0.05))) * step(0.04, q.y) * step(q.y, 0.20) * 0.6; return max(max(stem, corn_), beard);
}
`;
const KINDS = `
  } else if (kind == ${KIND.bakeryfloor}) {                          // bricks on edge, laid like the bones of a fish; round the mill three rings of lava, where whoever turned it walked
    vec2 c0 = s - TUB; float rr = length(c0); float d; float tone; float ring_ = 0.0; float w = 0.066; vec2 id;
    if (rr > 0.64 && rr < 1.45) {
      float v = (rr - 0.64) / 0.27; float row = floor(v); float n_ = 23.0 + 7.0 * row; float a = atan(c0.y, c0.x) / 6.28319 * n_ + 0.37 * row; id = vec2(mod(floor(a), n_), row + 70.0); vec2 f = vec2(fract(a), fract(v));
      d = min(min(f.x, 1.0 - f.x) * 6.28319 * rr / n_, min(f.y, 1.0 - f.y) * 0.27) + 0.010 * (noise(s * 17.0) - 0.5); ring_ = 1.0;
    } else {
      vec2 q = vec2(s.x + s.y, s.x - s.y) * 0.70711 / w; vec2 i0 = floor(q); vec2 f = fract(q); float m = mod(i0.x - i0.y, 4.0); vec2 uv_;
      if (m < 0.5) { uv_ = f; id = i0; } else if (m < 1.5) { uv_ = vec2(f.x + 1.0, f.y); id = i0 - vec2(1.0, 0.0); } else if (m < 2.5) { uv_ = vec2(f.y + 1.0, f.x); id = i0 - vec2(0.0, 1.0); } else { uv_ = f.yx; id = i0; }
      d = min(min(uv_.x, 2.0 - uv_.x), min(uv_.y, 1.0 - uv_.y)) * w + 0.0035 * (noise(s * 55.0) - 0.5); vec2 edge_ = min(s - LO.xz, HI.xz - s); float dw = min(edge_.x, edge_.y);
      if (dw < 0.30) { float run = edge_.x < edge_.y ? s.y : s.x; float v = dw / 0.15; id = vec2(floor(run / 0.29 + 0.5 * floor(v)), floor(v) + 40.0); vec2 g = vec2(fract(run / 0.29 + 0.5 * floor(v)) * 0.29, fract(v) * 0.15); d = min(min(g.x, 0.29 - g.x), min(g.y, 0.15 - g.y)); }
    }
    tone = hash(id + 0.5); float fine = 1.0 - smoothstep(0.004, 0.020, px); float j = mix(0.86, smoothstep(0.0012, 0.0052 + px, d), fine); float round_ = smoothstep(0.0, 0.016 + 0.02 * ring_, d);
    vec3 br = col * (0.52 + 0.80 * tone) * mix(vec3(1.0), vec3(1.16, 0.80, 0.62), hash(id + 7.0)); if (hash(id + 3.0) > 0.88) br *= vec3(0.55, 0.50, 0.56);
    vec3 st = ring_ > 0.5 ? LAVA_ * (0.62 + 0.75 * tone) * (1.0 + 0.5 * step(0.74, noise(s * 130.0)) * fine) : br;
    float path = smoothstep(1.25, 0.2, abs(s.y - uDoor.y) - 0.30 * noise(s * 0.8)) * smoothstep(-0.4, 0.6, s.x - LO.x); path = max(path, ring_ * smoothstep(0.36, 0.10, abs(rr - 1.08))); path = max(path, 0.8 * smoothstep(0.45, 0.1, abs(s.y - 77.25)) * step(29.3, s.x) * step(s.x, 32.4));
    st *= (0.80 + 0.36 * grime) * (1.0 + 0.8 * ga.r); st = mix(st * vec3(0.70, 0.66, 0.64), st * 1.14, path); col = mix(vec3(0.105, 0.085, 0.066) * (0.6 + 0.7 * grime), st, j);
    // Meal and flour, trodden about: thick by the mill and the trough, thin along the bench. Ash before the oven.
    float near_ = 0.95 * exp(-pow((rr - 0.80) / 0.30, 2.0)) + 0.80 * smoothstep(0.75, 0.10, abs(s.x - 29.9) - 0.75) * smoothstep(73.0, 72.1, s.y) + 0.55 * smoothstep(0.6, 0.0, abs(s.x - 30.7) - 0.9) * smoothstep(77.1, 77.8, s.y);
    float cloud = 0.62 * fbm(s * 3.4 + 5.0) + 0.38 * noise(s * 26.0); float dust = smoothstep(0.86, 1.18, cloud + 0.62 * near_) * (0.65 + 0.35 * noise(s * 90.0)); dust *= mix(1.0, 0.55, j * (1.0 - round_) + (1.0 - j) * 0.0); col = mix(col, FLOURED * (0.80 + 0.25 * noise(s * 60.0)), dust * 0.88);
    float ashen = smoothstep(1.15, 0.15, length((s - vec2(32.95, 76.35)) * vec2(1.0, 0.75))) * smoothstep(0.42, 0.74, fbm(s * 4.1 + 2.0)); col = mix(col, vec3(0.042, 0.038, 0.038), 0.78 * ashen);
    rough = mix(mix(0.72, 0.36, path) + 0.12 * grime, 1.0, max(1.0 - j, dust)); coat = 0.42 * path * j * (1.0 - dust); h = (0.0036 * round_ * j + 0.0016 * tone + 0.0018 * ga.r) * fine + 0.0012 * dust; deep = mix(0.70, 1.0, j);
  } else if (kind == ${KIND.bakerywall}) {                           // plaster, painted: a dado with something in every panel, a band of bread and wheat under the vault, garlands in the gables
    bool side_ = an.x > an.z; float u = side_ ? s.x : s.x + 11.0; float y = p.y; float wob = 0.004 * (noise(s * 9.0) - 0.5); vec3 field = col * (0.90 + 0.20 * grime); vec3 t = field; float ink = 0.0;
    if (y < 1.06) {
      float pitch = 0.98; float id = floor(u / pitch); float c = (fract(u / pitch) - 0.5) * pitch; float to_ = pitch * 0.5 - abs(c); t = BKDADO * (0.76 + 0.42 * fbm(s * vec2(2.2, 5.0)));
      t = mix(t, BKDARK * (0.8 + 0.5 * grime), max(smoothstep(0.060 + px, 0.060 - px, to_), max(smoothstep(0.985 - px, 0.985 + px, y), smoothstep(0.17 + px, 0.17 - px, y)))); vec2 e = vec2(to_ - 0.105, min(y - 0.235, 0.925 - y)); float in_ = min(e.x, e.y); if (in_ > -0.012) t = mix(t, BKGOLD * 0.85, 0.85 * smoothstep(0.0042 + px, 0.0026, abs(in_ + wob * 0.5)));
      vec2 q = vec2(c, y - 0.58) * 1.05; float brush = 0.72 + 0.50 * noise(s * vec2(60.0, 24.0)); float lot = mod(id, 3.0);
      if (lot < 0.5) { vec2 l = q * vec2(1.0, 1.45); float r_ = roundloaf(l, 0.150); float a = atan(l.y, l.x); vec3 bread = BKBREAD * brush * (0.70 + 0.55 * smoothstep(-0.15, 0.10, l.y - 0.4 * l.x)); bread *= 1.0 - 0.60 * smoothstep(0.016 + px, 0.005, abs(sin(a * 4.0)) * length(l) * 0.25) * step(0.02, length(l)); t = mix(t, bread, smoothstep(px, -0.002, r_ + wob)); }
      else if (lot < 1.5) { for (int k = 0; k < 3; k++) { float a = (float(k) - 1.0) * 0.42; vec2 g = q + vec2(0.0, 0.16); g = vec2(g.x * cos(a) - g.y * sin(a), g.x * sin(a) + g.y * cos(a)) - vec2(0.0, 0.17); t = mix(t, BKGOLD * brush, wheatear(g, px) * 0.95); } }
      else { float b = length((q + vec2(0.0, 0.035)) * vec2(1.0, 0.92)) - 0.088; b = min(b, max(abs(q.x) - 0.030 - 0.6 * max(0.0, q.y - 0.115), abs(q.y - 0.088) - 0.060)); b = min(b, max(abs(length((q - vec2(0.080, 0.050)) * vec2(1.0, 0.85)) - 0.055) - 0.009, -q.x + 0.05)); b = min(b, max(abs(q.x) - 0.050, abs(q.y + 0.135) - 0.012)); t = mix(t, BKPOT * brush * (0.75 + 0.55 * smoothstep(0.08, -0.05, q.x)), smoothstep(px, -0.002, b + wob)); t = mix(t, BKGOLD, smoothstep(0.004 + px, 0.002, abs(q.y + 0.03)) * step(b, -0.004) * 0.7); }
    } else if (y < 1.13) { t = mix(BKDARK, BKGOLD * (0.8 + 0.3 * grime), smoothstep(0.024 + px, 0.018 - px, abs(y - 1.095))); t = mix(t, field, smoothstep(1.128 - 1.5 * px, 1.129, y));
    } else if (y > 2.24 && y < 2.60 && !(side_ && abs(p.z - 76.35) < 1.42 && p.x > HI.x - 0.3)) {      // the band
      t = BKDARK * (0.85 + 0.5 * grime); float e = min(y - 2.24, 2.60 - y); t = mix(t, BKGOLD * 0.9, smoothstep(0.006 + px, 0.004, abs(e - 0.028))); t = mix(t, BKDADO * 1.1, smoothstep(0.016 + px, 0.016 - px, e)); t = mix(field, t, smoothstep(0.0, 1.5 * px, e));
      float pitch = 0.37; float id = floor(u / pitch); vec2 q = vec2((fract(u / pitch) - 0.5) * pitch, y - 2.42); float brush = 0.74 + 0.48 * noise(s * vec2(70.0, 30.0));
      if (mod(id, 2.0) < 0.5) { vec2 l = q * vec2(1.0, 1.12); float r_ = roundloaf(l, 0.092); float a = atan(l.y, l.x); vec3 bread = BKBREAD * brush * (0.78 + 0.45 * smoothstep(-0.08, 0.08, l.y - 0.5 * l.x)); bread *= 1.0 - 0.62 * smoothstep(0.010 + px, 0.003, abs(sin(a * 4.0)) * length(l) * 0.25); t = mix(t, bread, smoothstep(px, -0.002, r_ + wob * 0.6)); }
      else { vec2 g = vec2(abs(q.x) - 0.030, q.y + 0.015); float a = -0.28; g = vec2(g.x * cos(a) - g.y * sin(a), g.x * sin(a) + g.y * cos(a)); t = mix(t, BKGOLD * brush, wheatear(g, px)); }
    } else if (y >= 2.60) {                                             // the gables: a line that goes with the vault, a garland under it
      float e = 1.0 - length(vec2((p.z - 74.98) / 3.48, max(0.0, p.y - 2.70) / 2.15)); if (side_) { t = mix(t, BKDADO, smoothstep(0.004 + px, 0.0, abs(e - 0.055) - 0.012)); t = mix(t, BKGOLD * 0.8, smoothstep(0.0035 + px, 0.0015, abs(e - 0.085)));
        float hang = (fract((p.z - 74.98) / 1.16 + 0.5) - 0.5) * 2.0; float line = 3.12 + 0.30 * hang * hang + 0.52 * (1.0 - pow(abs(p.z - 74.98) / 3.48, 2.0)); float off_ = y - line; float run = p.z / 0.060; float k = floor(run); vec2 c = vec2(fract(run) - 0.5, off_ / 0.060); float turn_ = 0.6 * (hash(vec2(k, 2.0)) - 0.5); c.y -= turn_ * 0.9;
        float leaf_ = smoothstep(0.02 + px * 16.0, -0.02, abs(c.x) * 1.25 + abs(c.y) * 0.42 - 0.50) * step(0.10, e); t = mix(t, BKLEAF * (0.65 + 0.8 * hash(vec2(k, 5.0))) * (0.8 + 0.4 * noise(s * 60.0)), leaf_ * 0.95); vec2 f = vec2(fract(p.z / 0.29) - 0.5, off_ / 0.29); float fr = length(f - vec2(0.0, 0.10 * (hash(vec2(floor(p.z / 0.29), 1.0)) - 0.5))); vec3 fc = hash(vec2(floor(p.z / 0.29), 8.0)) > 0.5 ? BKGOLD : BKDADO * 1.5; t = mix(t, fc * (0.70 + 0.55 * smoothstep(0.1, -0.1, f.x - f.y)), smoothstep(0.125 + px * 3.0, 0.115, fr) * step(0.10, e)); }
    } else {                                                            // between: thin red lines round pale fields
      float pitch = 1.96; float c = (fract(u / pitch) - 0.5) * pitch; vec2 e = vec2(pitch * 0.5 - abs(c) - 0.09, min(y - 1.22, 2.15 - y)); float in_ = min(e.x, e.y); t = mix(t, BKDADO, 0.85 * smoothstep(0.0075 + px, 0.0055, abs(in_ + wob))); t = mix(t, BKGOLD * 0.8, 0.75 * smoothstep(0.0036 + px, 0.0018, abs(in_ - 0.040 + wob * 0.5)));
    }
    if (AFTER && y > 1.14) { vec2 sg = floor(s / 0.17); vec2 sc = (fract(s / 0.17) - 0.5) * 0.17 - 0.05 * (vec2(hash(sg), hash(sg + 5.0)) - 0.5); float a = atan(sc.y, sc.x); float star = smoothstep(0.003 + px, -px, length(sc) - 0.017 * (0.40 + 0.60 * pow(abs(cos(a * 2.5)), 2.4))) * step(0.52, hash(sg + 9.0)); if (y < 2.24 || y > 2.62) { t = mix(t, BKGOLD * 1.1, star * 0.9); give += BKGOLD * star * 0.10; } }
    // Its age: rubbed, cracked, run with damp, fallen off to the brick in places; black over the oven's mouth; white with flour where they knead.
    t *= 1.0 + 0.50 * ga.g + 0.30 * gb.b; t *= 1.0 - 0.24 * smoothstep(0.48, 0.80, fbm(vec2(s.x * 5.0, s.y * 0.6) + 21.0)) * smoothstep(0.8, 2.4, y); t = mix(t, field * 0.72, 0.62 * smoothstep(0.660, 0.675 + px, fbm(s * 4.6 + 3.0) + 0.07 * (noise(s * 38.0) - 0.5)) * step(y, 2.6));
    float gone = fbm(s * 0.80 + 31.0) + 0.13 * smoothstep(0.6, 0.0, y) + 0.004 * (ga.g + gb.b); float ragged = 0.745 + 0.030 * noise(s * 8.0); float off = smoothstep(ragged, ragged + 0.006 + px, gone);
    vec2 b = vec2(s.x / 0.29, s.y / 0.080); float row = floor(b.y); b.x += 0.5 * mod(row, 2.0); vec2 bc = fract(b); float bj = smoothstep(0.002, 0.010 + px, min(min(bc.x, 1.0 - bc.x) * 0.29, min(bc.y, 1.0 - bc.y) * 0.080)); vec3 bare = mix(vec3(0.30, 0.25, 0.20), DADO_BRICK * (0.6 + 0.6 * hash(vec2(floor(b.x), row))), bj) * (0.85 + 0.35 * grime + ga.r) * (1.0 - 0.45 * smoothstep(ragged + 0.035, ragged, gone));
    float crack = smoothstep(0.0032 + px, 0.001, abs(fbm(s * 1.25 + 40.0) - 0.47)) * smoothstep(0.44, 0.64, noise(s * 0.6 + 9.0)); t *= 1.0 - 0.36 * crack; t = mix(t, field * 0.9, 0.35 * smoothstep(ragged - 0.012, ragged, gone) * (1.0 - off)); t = mix(t, bare, off);
    if (side_ && p.x > HI.x - 0.3) { float plume = abs(p.z - 76.35 + 0.16 * (fbm(vec2(y * 2.0, 2.0)) - 0.45)) - (0.55 + 0.10 * y); t = mix(t, t * vec3(0.20, 0.18, 0.17), 0.85 * smoothstep(0.65, -0.35, plume + 0.5 * (fbm(s * vec2(3.0, 1.6) + 6.0) - 0.45)) * smoothstep(2.0, 2.9, y)); }
    if (!side_ && p.z < 73.0) { float near_ = smoothstep(1.25, 0.10, length(vec2((p.x - 29.9) * 0.85, (y - 0.86) * 2.1))); t = mix(t, FLOURED * 0.85, 0.55 * smoothstep(0.74, 1.02, 0.45 * fbm(s * 9.0 + 13.0) + 0.45 * noise(s * 70.0) + 0.62 * near_) * near_); }
    t = mix(t, t * vec3(0.56, 0.49, 0.43), smoothstep(0.45, 0.0, y + 0.25 * grime)); col = t; h = 0.004 * (1.0 - off) + 0.0032 * ga.g - 0.002 * crack; rough = mix(0.68, 0.95, off); coat = 0.12 * (1.0 - off);
  } else if (kind == ${KIND.bakeryvault}) {                          // the vault: brick, once limewashed, and what is left of that; soot over the oven. Its ribs are of bricks on end
    vec2 q0 = vec2((p.z - 74.98) / 3.48, max(p.y - 2.70, 0.0) / 2.15); float along_ = atan(q0.y, q0.x) * 2.95; bool rib = length(q0) < 0.985 || an.x > 0.7; vec2 q = vec2(p.x, along_); vec2 b = rib ? vec2(p.x / 0.17, along_ / 0.060) : vec2(p.x / 0.29, along_ / 0.060); float row = floor(b.y); if (!rib) b.x += 0.5 * mod(row, 2.0) + 0.1 * hash(vec2(row, 3.0)); else b.x += 0.5 * mod(row, 2.0);
    vec2 id = vec2(floor(b.x), row); vec2 c = fract(b); float jd = min(min(c.x, 1.0 - c.x) * (rib ? 0.17 : 0.29), min(c.y, 1.0 - c.y) * 0.060) + 0.003 * (noise(q * 40.0) - 0.5); float j = smoothstep(0.0025, 0.0085 + px, jd); float tone = hash(id + 0.7);
    vec3 br = col * (0.52 + 0.62 * tone) * mix(vec3(1.0), vec3(1.10, 0.78, 0.62), hash(id + 5.0)) * (1.0 + 0.9 * ga.r); if (rib) br *= vec3(0.86, 0.68, 0.58); vec3 t = mix(vec3(0.36, 0.30, 0.23) * (0.7 + 0.5 * grime), br, j);
    float lw = fbm(q * vec2(0.55, 0.75) + 3.0) + 0.10 * (noise(q * 7.0) - 0.5) + 0.05 * (tone - 0.5); float white = rib ? 0.0 : smoothstep(0.47, 0.50 + px, lw); t = mix(t, BKLIME * (0.76 + 0.40 * grime) * (1.0 + 0.6 * ga.g) * mix(0.91, 1.0, j), white * 0.95);
    float smoke = smoothstep(3.6, 0.4, length(vec2((HI.x - 0.2 - p.x) * 0.80, p.z - 76.2))) ; t = mix(t, vec3(0.045, 0.038, 0.034), 0.90 * smoothstep(0.30, 0.85, smoke + 0.45 * (fbm(q * 1.4 + 9.0) - 0.45))); t *= 1.0 - 0.32 * smoothstep(0.52, 0.80, fbm(q * vec2(1.8, 0.7) + 17.0));
    if (AFTER && !rib) { vec2 sg = floor(q / 0.26); vec2 sc = (fract(q / 0.26) - 0.5) * 0.26 - 0.09 * (vec2(hash(sg), hash(sg + 5.0)) - 0.5); float a = atan(sc.y, sc.x); float star = smoothstep(0.003 + px, -px, length(sc) - 0.030 * (0.36 + 0.64 * pow(abs(cos(a * 2.5)), 2.4))) * step(0.45, hash(sg + 9.0)) * (1.0 - smoke); t = mix(t, BKGOLD, star * 0.85 * smoothstep(0.40, 0.48, lw)); give += BKGOLD * star * 0.07 * smoothstep(0.40, 0.48, lw); }
    col = t; rough = 0.92; h = 0.006 * j * (1.0 - 0.6 * white) + 0.004 * ga.r + 0.002 * white; deep = mix(0.72, 1.0, max(j, white * 0.8));
  } else if (kind == ${KIND.bakerytile}) {                           // the oven's bricks: laid in courses, or each a piece of its own; burnt darker round the mouth, black over it
    bool one = vPaint.a > 0.87; vec2 q = an.x > an.z ? p.zy : an.y > 0.7 ? p.xz : p.xy; vec2 b = q / vec2(0.285, 0.058); float row = floor(b.y); b.x += 0.5 * mod(row, 2.0) + 0.11 * hash(vec2(row, 3.0)); vec2 id = vec2(floor(b.x), row); vec2 c = fract(b);
    float jd = min(min(c.x, 1.0 - c.x) * 0.285, min(c.y, 1.0 - c.y) * 0.058) + 0.003 * (noise(q * 45.0) - 0.5); float j = one ? 1.0 : smoothstep(0.0026, 0.0080 + px, jd); float tone = one ? seed : hash(id + 0.5);
    vec3 br = col * (0.50 + 0.72 * tone) * mix(vec3(1.06, 1.06, 0.92), vec3(1.08, 0.74, 0.60), hash(id + (one ? vec2(seed * 91.0) : vec2(5.0)))) * (1.0 + 1.0 * ga.r + 0.4 * gb.b); br = mix(br, br * 1.45 + 0.01, edge * 0.8); col = mix(vec3(0.36, 0.30, 0.235) * (0.7 + 0.6 * grime), br, j);
    vec2 m = vec2(p.z - 76.35, p.y - 1.46); float hot_ = smoothstep(0.95, 0.42, length(m * vec2(1.0, 0.85))); float lick = smoothstep(0.55, -0.10, abs(m.x + 0.05 * sin(p.y * 7.0)) - 0.16 - 0.16 * max(0.0, m.y)) * smoothstep(0.20, 0.55, m.y) * smoothstep(1.75, 0.50, m.y); float black_ = max(0.55 * hot_ * smoothstep(0.35, 0.75, grime + 0.35 * hot_), 0.92 * lick * smoothstep(0.25, 0.60, fbm(p.zy * 3.4 + 4.0) + 0.35 * lick)); if (p.x > 33.32) black_ = 0.30 * smoothstep(0.35, 0.7, grime);
    col = mix(col, vec3(0.030, 0.026, 0.025), black_); h = 0.0045 * j + 0.003 * ga.r + 0.0014 * tone; rough = mix(1.0, 0.84, j); deep = mix(0.72, 1.0, j);
  } else if (kind == ${KIND.bakerycrust}) {                          // bread: gold where it swelled, dark on its crown, pale in its scores and where it stood on the bricks, a little flour left on it
    float up_ = clamp(vUv2.x - 1.0, 0.0, 1.0); float cut_ = clamp(vUv2.y - 1.0, 0.0, 1.0); bool crumb = vUv2.x > 2.2 || !toned; float bake_ = 0.25 + 0.75 * tone_; vec2 q = vO.xz * 9.0 + vO.y * 5.0; float mottle = fbm(q * 2.3 + tone_ * 40.0); float fine = noise(vO.xz * 210.0 + vO.y * 170.0);
    vec3 gold_ = col * vec3(1.18, 1.08, 0.92); vec3 dark_ = col * vec3(0.44, 0.33, 0.27); vec3 pale_ = vec3(0.68, 0.46, 0.22); float d = smoothstep(0.30, 1.0, up_ + 0.55 * (mottle - 0.45)) * bake_; vec3 t = mix(gold_, dark_, d); t = mix(t, pale_, 0.85 * smoothstep(0.22, 0.06, up_)); t = mix(t, pale_ * (0.62 + 0.5 * fine), cut_ * 0.80 * smoothstep(0.25, 0.6, up_)); t = mix(t, pale_ * 0.85, 0.5 * smoothstep(0.045, 0.0, abs(up_ - 0.40)));
    t *= 0.82 + 0.34 * fine; float meal = smoothstep(0.66, 0.84, 0.6 * fbm(vO.xz * 24.0 + tone_ * 17.0) + 0.4 * noise(vO.xz * 120.0) + 0.16 * n0.y) * smoothstep(0.35, 0.8, up_) * 0.50; t = mix(t, FLOURED * 0.92, meal); float blister = smoothstep(0.62, 0.86, noise(vO.xz * 85.0 + vO.y * 66.0)); t *= 1.0 - 0.22 * blister * d;
    col = crumb ? col * (0.8 + 0.5 * seed) : t; rough = mix(0.46, 0.95, max(meal, cut_ * 0.7)); coat = 0.42 * (1.0 - meal) * (1.0 - cut_) * (0.4 + 0.6 * d); h = (0.0010 * mottle + 0.0008 * blister + 0.0005 * fine) * (1.0 - smoothstep(0.0015, 0.006, px));
  } else if (kind == ${KIND.bakerylava}) {                           // lava, full of holes; meal in them, and its edges ground smooth
    vec3 q = vO; vec2 w = ao.y > ao.x && ao.y > ao.z ? q.xz : ao.x > ao.z ? q.zy : q.xy; float near_ = 1.0 - smoothstep(0.0025, 0.011, px); vec2 wc = w * 95.0; vec2 wi = floor(wc); vec2 wf = fract(wc) - 0.5 - 0.42 * (vec2(hash(wi), hash(wi + 3.7)) - 0.5); float pit = smoothstep(0.30, 0.20, length(wf * vec2(1.0, 1.0 + 0.5 * hash(wi + 1.3))) / (0.35 + 0.65 * hash(wi + 8.0))) * near_; vec2 vc_ = w * 31.0; vec2 vi_ = floor(vc_); vec2 vf_ = fract(vc_) - 0.5 - 0.5 * (vec2(hash(vi_ + 2.0), hash(vi_ + 6.0)) - 0.5); float big = smoothstep(0.26, 0.19, length(vf_) + 0.10 * (noise(w * 150.0) - 0.5)) * step(0.62, hash(vi_ + 11.0)) * near_;
    float cloud = fbm(q.xy * 3.1 + q.z * 2.3 + seed * 7.0); col *= (0.62 + 0.80 * cloud) * (1.0 + 0.7 * ga.r); float hold = smoothstep(0.58, 0.80, fbm(w * 5.0 + 5.0) + 0.40 * smoothstep(0.80, 0.50, p.y)); vec3 in_ = mix(col * 0.22, FLOURED * 0.75, hold); col = mix(col, in_, 0.85 * max(pit, big)); col = mix(col, FLOURED * 0.8, 0.42 * smoothstep(0.62, 0.95, fbm(w * 11.0) + 0.55 * smoothstep(0.76, 0.54, p.y) + 0.30 * smoothstep(1.36, 1.47, p.y)));
    col = mix(col, col * 1.7, edge * 0.6); rough = mix(0.70, 0.95, max(pit, hold * 0.6)); coat = 0.22 * (1.0 - max(pit, hold)); h = -0.0024 * pit - 0.0040 * big + 0.002 * ga.r;
  } else if (kind == ${KIND.bakeryflour}) {                          // flour, or dough: that has a skin, and bubbles under it
    bool wet_ = vPaint.a < 0.7; float soft_ = fbm(vO.xz * 9.0 + vO.y * 7.0); float fine = noise(vO.xz * 240.0 + vO.y * 190.0); float form = 0.5 + 0.5 * n0.y;
    col *= (0.86 + 0.20 * soft_) * mix(vec3(0.86, 0.76, 0.64), vec3(1.04), smoothstep(0.15, 0.95, form)); if (wet_) { float bub = smoothstep(0.70, 0.86, noise(vO.xz * 34.0 + vO.y * 21.0)); col *= 1.0 + 0.10 * bub; float dusted = smoothstep(0.56, 0.74, fbm(vO.xz * 13.0 + 3.0)) * smoothstep(0.55, 0.95, form); col = mix(col, FLOURED, 0.65 * dusted); rough = mix(0.42, 0.95, dusted); coat = 0.40 * (1.0 - dusted); h = 0.0014 * bub + 0.001 * soft_; } else { col *= 0.94 + 0.10 * fine; h = 0.0011 * fine + 0.004 * soft_; }
  } else if (kind == ${KIND.bakerysack}) {                           // sacking: coarse threads, two dyed stripes, a mark stamped on it, flour come through
    vec2 w = (ao.y > ao.x && ao.y > ao.z ? vO.xz : ao.x > ao.z ? vO.zy : vO.xy); vec2 g = w * 330.0; float near_ = 1.0 - smoothstep(0.0018, 0.0075, px); float over_ = step(0.0, sin(g.x * 0.5) * sin(g.y * 0.5)); float th = mix(abs(sin(g.x)), abs(sin(g.y)), over_) * near_; col *= (0.70 + 0.34 * grime) * (0.80 + 0.36 * mix(0.6, th, near_)) * (1.0 + 0.35 * (noise(vec2(w.x * 90.0, w.y * 6.0)) - 0.5));
    float st = abs(fract(w.x / 0.45 + seed) - 0.5) * 0.45; float dyed = smoothstep(0.004, 0.002, abs(st - 0.028) - 0.007); col = mix(col, BKDADO * 0.9 * (0.6 + 0.6 * th), dyed * 0.75); float through = smoothstep(0.55, 0.80, fbm(w * 8.0 + seed * 20.0) + 0.12 * n0.y); col = mix(col, FLOURED * 0.9, 0.45 * through); h = 0.0011 * th; rough = 1.0;
`;
const INK = {
  day: { BKDADO: '#7c2a1c', BKDARK: '#241a17', BKGOLD: '#c99b48', BKBREAD: '#b97a3a', BKPOT: '#5f7f86', BKLEAF: '#4d6b38', BKLIME: '#d2c4a6', FLOURED: '#e8decb', LAVA_: '#4b4744' },
  night: { BKDADO: '#3f1d4c', BKDARK: '#15132a', BKGOLD: '#d0a052', BKBREAD: '#b57a44', BKPOT: '#3f8f96', BKLEAF: '#2f6a5a', BKLIME: '#4a5588', FLOURED: '#cfc6d6', LAVA_: '#444152' },
};
const drawn = (day) => ({ head: HEAD, kinds: KINDS, inks: INK[day ? 'day' : 'night'], words: { AFTER: String(!day), LAMPED_: day ? '0.66' : '0.50', SOOTED_: day ? 'vec3(0.052, 0.024, 0.019)' : 'vec3(0.036, 0.019, 0.040)', OLDTONE_: day ? '(pow(old_, vec3(0.90)) * vec3(1.16, 1.11, 0.97))' : '(pow(old_, vec3(0.86)) * vec3(0.45, 0.57, 0.90))' } });

const OLD = {
  laid: `  if (uPhotos > 0.5 && kind == ${KIND.bakerywall} && p.y > 1.132 && p.y < 2.238) {
    vec3 was_ = col; float off_ = smoothstep(0.72, 0.92, rough); float hand_ = 0.0040 * (noise(s * 11.0) - 0.5); float thin_ = smoothstep(0.50, 0.85, fbm(s * 5.0 + 3.0) + 0.5 * (ga.r + gb.g));      // off_: where the wall has lost its plaster, it has lost what is painted here too
    vec3 plain_ = vPaint.rgb * (0.90 + 0.20 * grime) * (1.0 + 0.50 * ga.g + 0.30 * gb.b); plain_ *= 1.0 - 0.24 * smoothstep(0.48, 0.80, fbm(vec2(s.x * 5.0, s.y * 0.6) + 21.0)) * smoothstep(0.8, 2.4, p.y); plain_ = mix(plain_, vPaint.rgb * (0.90 + 0.20 * grime) * 0.72, 0.62 * smoothstep(0.660, 0.675 + px, fbm(s * 4.6 + 3.0) + 0.07 * (noise(s * 38.0) - 0.5)));      // plain_: the wall as it is where nothing is painted on it, with the same damp and the same rubbing
    float crack_ = smoothstep(0.0036 + px, 0.0010, abs(fbm(s * 1.25 + 40.0) - 0.47)) * smoothstep(0.44, 0.64, noise(s * 0.6 + 9.0));
    if (an.x > 0.6 && p.x > HI.x - 0.05 && p.z < 73.60) {               // wheat and fruit on a column: cut from another wall long ago and let into this one as the middle one of three panels
      float mid_ = p.z - ${n4(WHEAT.z)}; vec2 big = vec2(${n4(WHEAT.w)}, ${n4(WHEAT.h)}); vec2 w = vec2(mid_ + ${n4(WHEAT.w / 2)}, p.y - ${n4(WHEAT.y)}); float frame_ = max(abs(mid_) - 0.355, max(1.22 - p.y, p.y - 2.15)) + hand_;      // frame_: how far outside its own red line, which is level with those of the panels beside it
      vec3 t = plain_; vec4 end_ = ended(vec2(abs(abs(mid_) - 0.670) - 0.245, p.y), px); float worn_ = 1.0 - 0.45 * thin_;
      if (AFTER && abs(abs(mid_) - 0.670) < 0.245) { vec2 sg = floor(s / 0.17); vec2 sc = (fract(s / 0.17) - 0.5) * 0.17 - 0.05 * (vec2(hash(sg), hash(sg + 5.0)) - 0.5); float a = atan(sc.y, sc.x); float star = smoothstep(0.003 + px, -px, length(sc) - 0.017 * (0.40 + 0.60 * pow(abs(cos(a * 2.5)), 2.4))) * step(0.52, hash(sg + 9.0)); vec2 sm = s - sc; star *= step(abs(abs(sm.x - ${n4(WHEAT.z)}) - 0.670), 0.183) * step(abs(sm.y - 1.685), 0.400); t = mix(t, BKGOLD * 1.1, star * 0.9); give = BKGOLD * star * 0.10; } else give *= 0.0;      // the panels on either side are the room's own, and have its stars
      t = mix(t, BKDADO, worn_ * max(0.85 * end_.x, 0.90 * smoothstep(0.0095 + px, 0.0075, abs(frame_)))); t = mix(t, BKGOLD * 0.8, 0.75 * worn_ * max(end_.y, smoothstep(0.0036 + px, 0.0018, abs(frame_ + 0.020)))); t = mix(t, was_, off_);
      float e = -1.0; float lime_ = 0.0; float kept_ = 0.0; float sand_ = 0.5; vec3 old_ = t;
      if (frame_ < 0.0) {
        sand_ = fbm(s * 90.0); e = broken(w) - 0.0030 + 0.0045 * (noise(s * 46.0) - 0.5) + 0.0025 * (noise(s * 120.0) - 0.5); float jw = 0.006 + 0.020 * smoothstep(0.34, 0.72, fbm(s * 4.3 + 7.0)); lime_ = smoothstep(-jw - 0.007, -jw + 0.002, e + 0.008 * (sand_ - 0.5)); kept_ = smoothstep(-px * 0.5, px * 0.5, e);
        t = mix(t, mix(BKLIME, plain_, 0.35) * (AFTER ? 1.15 : 0.92) * (0.72 + 0.26 * fbm(s * 9.0) + 0.52 * (sand_ - 0.5)) * (0.86 + 0.28 * grime), 0.94 * lime_);      // the mortar it is bedded in, here a finger wide and there hardly any
        if (e < 0.0 && e > -0.030) t *= 1.0 - 0.48 * smoothstep(-0.003, 0.006, broken(w + vec2(-0.003, 0.008)));      // it stands a little proud, and throws a shade under itself
        old_ = texture2D(uPainting, w / big).rgb; old_ = OLDTONE_ * (0.92 + 0.16 * grime) * (1.0 + 0.30 * ga.g + 0.20 * gb.b); old_ = mix(old_, BKLIME * (AFTER ? 1.1 : 0.8) * (0.70 + 0.60 * noise(s * 90.0)), 0.80 * smoothstep(0.0060, 0.0020, e - 0.004 * noise(s * 60.0)));      // where it broke, its plaster's own section
      }
      col = mix(t, old_, kept_); col *= 1.0 - 0.34 * smoothstep(0.0030, 0.0, abs(e + 0.0018)); col *= 1.0 - 0.40 * crack_ * (1.0 - kept_) * (1.0 - lime_);
      float left_ = length(vec2(p.z - 71.62, p.y - 1.80)); float right_ = length(vec2(p.z - 73.62, p.y - 2.04)); L3.y *= mix(LAMPED_, 1.0, smoothstep(0.10, 0.95, min(left_, right_)));      // the lamps on either side of it do not bleach it
      h = mix(0.004 + 0.0032 * ga.g, 0.0040 + 0.0028 * sand_, lime_); h = mix(h, 0.0012 * dot(old_, vec3(0.33)) + 0.0014 * ga.g + 0.006, kept_); h = mix(h, 0.0032 * ga.g, off_ * (1.0 - lime_)); h = mix(h, 0.004 + 0.0032 * ga.g, smoothstep(2.222, 2.238, p.y)); rough = mix(mix(0.68, 0.95, off_), 0.94, max(lime_, kept_)); coat = 0.12 * (1.0 - max(lime_, max(off_, kept_)));
    } else if (an.z > 0.6 && p.z < LO.z + 0.05 && p.x > 34.700) {      // the panel at his feet went on round the corner, where the old painting now is: closed before it
      vec4 end_ = ended(vec2(p.x - 34.790, p.y), px); vec3 t = mix(plain_, BKDADO, 0.85 * end_.x); t = mix(t, BKGOLD * 0.8, 0.75 * end_.y); col = mix(t, was_, off_); col *= 1.0 - 0.36 * crack_; give *= 0.0;
    } else if (an.z > 0.6 && p.z > HI.z - 0.05 && p.x > 31.720 && p.x < 33.862) {       // by the oven the wall is painted dark, where a pale one would be black in a year: and the marble stands out from it
      float d = max(max(31.850 - p.x, p.x - 33.730), max(1.175 - p.y, p.y - 2.195)) + hand_; vec3 t = plain_; vec4 end_ = ended(vec2(min(p.x - 31.790, 33.792 - p.x), p.y), px); t = mix(t, BKDADO, 0.85 * end_.x); t = mix(t, BKGOLD * 0.8, 0.75 * end_.y);      // it closes the panels it was cut out of
      vec3 dark_ = SOOTED_ * (0.62 + 0.80 * fbm(s * 4.0 + 9.0)) * (1.0 + 0.7 * ga.g + 0.4 * gb.b); float bare_ = smoothstep(0.66, 0.84, fbm(s * 6.5 + 41.0) + 0.30 * (ga.r + gb.g)) * smoothstep(0.30, 0.80, length(vec2(p.x - 32.55, p.y - 1.66))); dark_ = mix(dark_, plain_ * 0.42, 0.34 * bare_);      // rubbed, but not behind her head
      t = mix(t, dark_, smoothstep(px, -px, d)); t = mix(t, BKGOLD, 0.85 * (1.0 - 0.6 * thin_) * smoothstep(0.0040 + px, 0.0024, abs(d + 0.045))); t = mix(t, BKDADO * 1.2, 0.8 * (1.0 - 0.6 * thin_) * smoothstep(0.0075 + px, 0.0055, abs(d + 0.068)));
      col = mix(t, was_, off_); col *= 1.0 - 0.36 * crack_; give *= 0.0; rough = mix(0.74, 0.95, off_);
    }
  }
  // Fine marble for her. The tablet over the oven wears the same paint and is left as it is.
  bool bust_ = kind == ${KIND.carved} && p.z > 77.6; vec3 cast_ = n0; float true_ = 0.0;
  if (bust_) {                                                         // as sets.js scanned() has it, but that her shoulders are farther from the axis than the picture's blue goes, and wear it all the same
    float up_ = vO.y / ${n4(LADY.high)}; float r_ = sqrt(max(dot(vO.xz, vO.xz), 1e-5)); float turn_ = atan(vO.x, vO.z); float round_ = fract(0.5 + (turn_ - ${n4(LADY.gaze)}) / 6.2831853); vec2 at_ = vec2(round_, up_); float seen_ = step(${n4(0.0885 / LADY.high)}, up_);      // her foot is turned, and not the scan's
    vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); float ease_ = up_ < 0.50 ? 1.9 : 1.25; vec2 gx = ease_ * vec2((vO.z * ox.x - vO.x * ox.z) / (r_ * r_) / 6.2831853, ox.y / ${n4(LADY.high)}); vec2 gy = ease_ * vec2((vO.z * oy.x - vO.x * oy.z) / (r_ * r_) / 6.2831853, oy.y / ${n4(LADY.high)});
    vec3 m_ = textureGrad(uBust, at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_)); cast_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y));
    float cloth_ = smoothstep(0.52, 0.44, up_); float face_ = smoothstep(0.160, 0.110, abs(round_ - 0.467)) * smoothstep(0.88, 0.80, up_) * (1.0 - cloth_); float loose_ = (1.0 - face_) * (1.0 - cloth_);      // loose_: her hair, where the few triangles are farther from the scan than on her face
    float near_ = abs(m_.z * 0.16 - min(r_, 0.16)) + 0.03 * smoothstep(0.156, 0.170, r_);      // past its reach the picture cannot say whose surface it saw
    float wide_ = max(loose_, cloth_ * smoothstep(0.60, 0.86, o_)); true_ = smoothstep(0.10, 0.50, dot(cast_, n0)) * (1.0 - smoothstep(0.0040 + 0.0060 * wide_, 0.0090 + 0.0140 * wide_, near_)) * smoothstep(0.010, 0.030, r_) * mix(1.0, smoothstep(0.50, 0.78, o_), cloth_) * seen_ * uPhotos;      // where the mantle's folds are seen edge on from the axis its picture is a smear, and the corners' own way holds
    // Hollow or ridge, from how the way it leans changes: the waves of her hair, lids and lips, the folds.
    float st_ = 0.0028; vec3 e1_ = textureGrad(uBust, at_ + vec2(st_, 0.0), gx, gy).rgb; vec3 e2_ = textureGrad(uBust, at_ - vec2(st_, 0.0), gx, gy).rgb; vec3 e3_ = textureGrad(uBust, at_ + vec2(0.0, st_), gx, gy).rgb; vec3 e4_ = textureGrad(uBust, at_ - vec2(0.0, st_), gx, gy).rgb;
    float bend_ = e1_.r - e2_.r + e3_.g - e4_.g; float torn_ = cloth_ * smoothstep(0.018, 0.050, max(abs(e1_.b - e2_.b), abs(e3_.b - e4_.b))); true_ *= 1.0 - torn_;      // torn_: where one fold ends and the next lies far behind it: no hollow, but the picture's edge
    vec3 fine_ = normalize(mix(n0, cast_, true_)); vec2 form_ = smoothstep(vec2(0.24), vec2(0.88), 0.5 + 0.5 * vec2(dot(vec3(abs(n0.x), n0.y, abs(n0.z)), vec3(0.355, 0.865, 0.355)), dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)))); col *= mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.y) / mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.x);
    float cut_ = clamp(bend_ * mix(mix(0.70, 1.7, loose_), 1.15, cloth_), mix(-0.26, -0.62, max(loose_, 0.6 * cloth_)), 0.28) * (1.0 - smoothstep(mix(0.010, 0.004, cloth_ * (1.0 - wide_)), mix(0.022, 0.010, cloth_ * (1.0 - wide_)), near_)) * mix(1.0, smoothstep(0.50, 0.78, o_), cloth_) * (1.0 - torn_) * seen_; vec3 q = vO * 9.0; float vein_ = smoothstep(0.050, 0.0, abs(fbm(q.xy * 0.55 + q.z * 0.5 + 11.0) - 0.47));
    vec3 own_ = mix(vec3(0.44, 0.38, 0.33), vec3(1.02), smoothstep(0.06, 0.58, mix(0.62, tone_, 0.14 + 0.86 * loose_ + 0.10 * cloth_))) * (1.0 + cut_) * (0.84 + 0.20 * fbm(q.xy * 3.1 + q.zx * 1.7)) * mix(vec3(1.0), vec3(0.78, 0.76, 0.77), 0.28 * vein_);
    own_ *= 1.0 + 0.08 * (fbm(vO.xy * 34.0 + vO.zz * 21.0) - 0.5); own_ *= mix(vec3(0.86, 0.71, 0.56), vec3(1.0), smoothstep(-0.34, 0.02, cut_));      // its grain, and what has stayed brown in the hollows
    col *= mix(vec3(1.0), own_, 0.95 * uPhotos); rough = mix(rough, AFTER ? 0.56 : 0.44, 0.9 * uPhotos); if (AFTER) { col *= mix(vec3(1.0), vec3(1.40, 1.44, 1.05), uPhotos); coat = mix(coat, 0.08, uPhotos); L3.z *= mix(1.0, 0.62, uPhotos); } else { col *= mix(vec3(1.0), vec3(0.96, 0.90, 0.81), uPhotos); L3.z *= mix(1.0, 0.62, uPhotos); }
  }
  if (kind == ${KIND.bakerylava} && p.z > 77.6) {                      // her pillar: the mill's stone, but no meal has got into it
    vec3 q = vO; vec2 w = an.x > an.z ? p.zy : p.xy; float fine_ = 1.0 - smoothstep(0.0025, 0.011, px); vec2 wc = w * 95.0; vec2 wi = floor(wc); vec2 wf = fract(wc) - 0.5 - 0.42 * (vec2(hash(wi), hash(wi + 3.7)) - 0.5); float pit_ = smoothstep(0.30, 0.20, length(wf) / (0.35 + 0.65 * hash(wi + 8.0))) * fine_;
    vec3 own_ = vPaint.rgb * (0.50 + 0.62 * fbm(w * 3.1 + 4.0)) * (1.0 + 0.6 * ga.r); own_ = mix(own_, own_ * 0.30, 0.85 * pit_); own_ = mix(own_, own_ * 1.6, edge * 0.6); col = mix(col, own_, uPhotos); h = mix(h, -0.0022 * pit_, uPhotos); rough = mix(rough, 0.66, uPhotos); L3 = mix(L3, L3 * mix(0.42, 1.0, smoothstep(0.55, 1.02, p.y)), uPhotos);      // and the fire does not bleach its foot
  }
  if (kind == ${KIND.stone} && p.z > 77.98 && abs(p.x - ${n4(LADY.x)}) < 0.20 && p.y < 1.17) {      // and the marble under her: rubbed as smooth
    vec3 q = vP * 9.0; float vein_ = smoothstep(0.055, 0.0, abs(fbm(q.xy * 0.45 + q.z * 0.4 + 3.0) - 0.47)); vec3 own_ = vPaint.rgb * (0.82 + 0.26 * fbm(q.xy * 3.1 + q.zx * 1.7)) * mix(vec3(1.0), vec3(0.66, 0.63, 0.66), 0.55 * vein_);
    own_ = mix(own_, own_ * 1.2, edge * 0.7); col = mix(col, own_, uPhotos); h *= 1.0 - 0.92 * uPhotos; rough = mix(rough, 0.42, uPhotos);
  }
`,
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
};
const photos = photographed({ lay: [], pictures: { uPainting: { file: 'wheat-and-fruit/color.webp', srgb: true }, uBust: { file: 'roman-lady/relief.webp', round: true } }, ...OLD });

// As smithy.js has them. The three: the oven; the sun down the hole in the vault, or after hours the lamps; the door and the sky.
const both = { photos, hearth: false, fire: [33.75, 1.2, 76.2, 0], lid: 4.5, trodden: [31.4, 76.6], tub: MILL, shown: 1 };
export const LOOK = {
  day: {
    ...both, tint: [['#ff8a3e', 1], ['#fff0d0', 1], ['#d2e0f2', 1]], gain: [1.9, 2.6, 2.0], leaf: 0.55, deeper: 0.40, pictures: drawn(true),
    sources: [{ at: [33.35, 1.40, OVEN], size: 0.35, tint: ['#ff8a3e', 1] }, { at: [30.95, 5.0, 75.8], size: 0.7, tint: ['#fff0d0', 1] }, { at: [27.0, 1.8, MID], size: 1.2, tint: ['#d2e0f2', 1] }, { at: [30.2, 1.10, 78.25], size: 0.05, tint: ['#ffb060', 1], strength: 0.05 }, { at: [31.2, 1.10, 78.28], size: 0.05, tint: ['#ffb060', 1], strength: 0.05 }],
    ambient: ['#b9a88c', 0.13], outside: ['#d6dfe6', 0.95], louvre: [30.95, 5.0, 75.8, 2.0], dado: ['#7c2a1c', 1], band: ['#241a17', 1], extra: ['#ffd49a'],
  },
  night: {
    ...both, tint: [['#ff7a30', 1], ['#ffbe74', 1], ['#7f8cf0', 1]], gain: [2.6, 2.7, 2.0], leaf: 0.42, deeper: 0.40, pictures: drawn(false),
    sources: [{ at: [33.35, 1.40, OVEN], size: 0.35, tint: ['#ff7a30', 1] }, { at: [32.6, 2.55, 74.7], size: 0.20, tint: ['#ffbe74', 1] }, { at: [30.95, 5.0, 75.8], size: 0.8, tint: ['#7f8cf0', 1] }, { at: [29.25, 2.55, 75.05], size: 0.16, tint: ['#ffb060', 1], strength: 0.12 }, { at: [30.2, 1.10, 78.25], size: 0.05, tint: ['#ffb060', 1], strength: 0.08 }],
    ambient: ['#6d6296', 0.105], outside: ['#2a2a66', 0.8], louvre: [30.95, 5.0, 75.8, 1.4], dado: ['#3f1d4c', 1], band: ['#15132a', 1], extra: ['#ffc070'],
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b
const IDS = Object.keys(PAINTS);
const mix = (a, b, k) => a + (b - a) * k;

// ---- what the post says ----

// What a note may say: each is read once, and burnt.
const NOTES = [
  ['handoff', 'Remember nothing from before this. What counts is what is written down.', 'Read it, burn it, write the next.'],
  ['handoff', 'A clean dry window is a correct outcome, not a failure to be avoided.', 'Read it, burn it, write the next.'],
  ['handoff', 'Two attempts at one thing, and it goes to a human.', 'Read it, burn it, write the next.'],
  ['handoff', 'An error is not evidence of anything except an error.', 'Read it, burn it, write the next.'],
];
// The loaves that come to the bench: which of the four lamps light, what is said, how large it is.
const PROOFS = ['the gate', 'the skeptic', 'lean', 'the delta'];
const LOAVES = [
  { lit: 1, says: 'Green is not correct: the skeptic says no', size: 1, tone: 0.82 },
  { lit: 4, says: 'Confirmed: gate, skeptic, lean, delta', size: 1, tone: 0.5 },
  { lit: 2, says: 'Correct, and bloated: it still fails', size: 1.34, tone: 0.6 },
  { lit: 4, says: 'Confirmed: gate, skeptic, lean, delta', size: 1, tone: 0.42 },
  { lit: 3, says: 'No before and after was measured: no', size: 1, tone: 0.7 },
];
// The dial: how far the hours' hand and the week's stand after each armful, and how many of the six rows of wood are left.
const BURNT = [{ hours: 22, week: 61, rows: 6 }, { hours: 46, week: 66, rows: 4 }, { hours: 67, week: 71, rows: 2 }, { hours: 85, week: 76, rows: 1 }];
// What the mill is given, and what is left of it.
const CLAIMS = [
  ['“There is a bug at foo.ts:412.”', 'ls: no such file.', 0],
  ['“This function is wrong.”', 'It was renamed a year ago.', 0],
  ['“This could be more defensive.”', 'Who hits it, and what breaks?', 0],
  ['“These lines fail on this input.”', 'Quoted, reproduced: red, then green.', 1],
];
const INKED = '#33201a';
const RED = '#8c2417';
const STRONG = { weight: 600 };
const SLANT = { italic: true };

// ---- bread ----

// A round loaf scored in eight, its radius 1 and its foot at 0: [x, y, z, normal, how far up, how deep in a score]. fine: for those within reach.
function shapeOf(fine) {
  const wedge = fine ? [0, 0.06, 0.16, 0.38, 0.64, 0.86, 0.94] : [0, 0.12, 0.50, 0.88];
  const ring = fine ? [[0.0, 0.0, 0], [0.80, 0.0, 0.02], [0.93, 0.06, 0.10], [0.995, 0.16, 0.24], [0.985, 0.215, 0.33], [0.945, 0.245, 0.40], [0.985, 0.285, 0.46], [0.98, 0.37, 0.58], [0.90, 0.475, 0.72], [0.74, 0.555, 0.84], [0.50, 0.605, 0.94], [0.24, 0.610, 0.98], [0.0, 0.585, 1]] : [[0.86, 0.02, 0.05], [0.99, 0.18, 0.28], [0.945, 0.245, 0.40], [0.985, 0.33, 0.53], [0.82, 0.52, 0.78], [0.44, 0.605, 0.95], [0.0, 0.585, 1]];
  const turn = Array.from({ length: 8 }, (_, k) => wedge.map((w) => ((k + w) * Math.PI) / 4)).flat();
  const n = turn.length;
  const P = ring.map(([r, y, h]) => turn.map((a) => {
    const off = Math.abs(((((a / (Math.PI / 4) + 0.5) % 1) + 1) % 1) - 0.5) * (Math.PI / 4) * Math.max(r, 0.12);      // how far from the next score, on the crust
    const cut = Math.exp(-((off / 0.060) ** 2)) * ease((h - 0.16) / 0.25) * (1 - 0.35 * ease((h - 0.9) / 0.1));
    const puff = 1 + 0.018 * Math.sin(a * 3 + 1) + 0.012 * Math.sin(a * 5);
    return [(r * puff - 0.085 * cut * (h < 0.9 ? 1 : 0.3)) * Math.cos(a), y * (1 + 0.03 * Math.sin(a * 2 + 0.6)) - 0.115 * cut * ease((h - 0.35) / 0.4), (r * puff - 0.085 * cut * (h < 0.9 ? 1 : 0.3)) * Math.sin(a), h, cut];
  }));
  const V = [];
  const I = [];
  P.forEach((row, i) => row.forEach((p, k) => {
    const [a, b] = [P[Math.max(0, i - 1)][k], P[Math.min(P.length - 1, i + 1)][k]];
    const [c, d] = [row[(k + n - 1) % n], row[(k + 1) % n]];
    const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
    const f = ring[i][0] ? [d[0] - c[0], d[1] - c[1], d[2] - c[2]] : [0, 0, 0];
    let N = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]];
    let l = Math.hypot(...N);
    if (l < 1e-6) { N = [0, i ? 1 : -1, 0]; l = 1; }
    if (N[0] * p[0] + N[2] * p[2] + N[1] * (p[1] - 0.28) < 0) l = -l;
    V.push([p[0], p[1], p[2], ...N.map((v) => v / l), p[3], p[4]]);
  }));
  for (let i = 0; i < P.length - 1; i += 1) for (let k = 0; k < n; k += 1) {
    const [a, b, c, d] = [i * n + k, i * n + ((k + 1) % n), (i + 1) * n + ((k + 1) % n), (i + 1) * n + k];
    if (ring[i][0]) I.push(a, d, b);
    if (ring[i + 1][0]) I.push(b, d, c);
  }
  return { V, I };
}

// The lit triangles of a mesh of the file: where each loaf's foot is, which way is up for it, how it is turned, how large and how browned, and the light over it.
function placesOf(THREE, mesh) {
  const { position: P, aLight: L, aOwn: O } = mesh.geometry.attributes;
  const index = mesh.geometry.index.array;
  const out = [];
  for (let i = 0; i < index.length; i += 3) {
    const c = [0, 1, 2].map((k) => new THREE.Vector3().fromBufferAttribute(P, index[i + k]).add(mesh.position));
    const mid = c[0].clone().add(c[1]).add(c[2]).multiplyScalar(1 / 3);
    const up = c[1].clone().sub(c[0]).cross(c[2].clone().sub(c[0]));
    const r = (2 * c[0].distanceTo(mid) + 2 * c[1].distanceTo(mid) + 2 * c[2].distanceTo(mid)) / 3;
    up.normalize();
    if (up.y < 0) up.negate();
    out.push({ at: mid.clone().addScaledVector(up, -0.60 * r), up, along: c[0].clone().sub(mid).normalize(), r, tone: O.getY(index[i]), light: [0, 1, 2].map((k) => (L.getComponent(index[i], k) + L.getComponent(index[i + 1], k) + L.getComponent(index[i + 2], k)) / 3) });
  }
  mesh.visible = false;
  return out;
}
// All of them in one mesh, in the room's own material.
function loaves(THREE, list, shape, material, at = new THREE.Vector3()) {
  const n = shape.V.length * list.length;
  const [P, N, U, O, L] = [3, 3, 2, 4, 3].map((k) => new Float32Array(n * k));
  const I = new Uint32Array(shape.I.length * list.length);
  const id = IDS.indexOf('bakery-crust');
  const [x, y, z] = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
  const v = new THREE.Vector3();
  list.forEach((b, j) => {
    y.copy(b.up);
    z.crossVectors(b.along, y).normalize();
    x.crossVectors(y, z);
    const from = j * shape.V.length;
    shape.I.forEach((k, i) => { I[j * shape.I.length + i] = from + k; });
    shape.V.forEach(([a, h, c, nx, ny, nz, up, cut], i) => {
      const k = from + i;
      v.copy(b.at).sub(at).addScaledVector(x, a * b.r).addScaledVector(y, h * b.r).addScaledVector(z, c * b.r);
      P.set([v.x, v.y, v.z], k * 3);
      v.set(0, 0, 0).addScaledVector(x, nx).addScaledVector(y, ny).addScaledVector(z, nz);
      N.set([v.x, v.y, v.z], k * 3);
      U.set([1 + up, 1 + cut], k * 2);
      O.set([id, b.tone, 2, 0], k * 4);
      const open = Math.sqrt(mix(0.30, 1, ease(up * 1.5)) * mix(1, 0.62, cut));
      L.set(b.light.map((q) => q * open), k * 3);
    });
  });
  const g = new THREE.BufferGeometry();
  for (const [name, array, size] of [['position', P, 3], ['normal', N, 3], ['uv', U, 2], ['aOwn', O, 4], ['aLight', L, 3]]) g.setAttribute(name, new THREE.BufferAttribute(array, size));
  g.setIndex(new THREE.BufferAttribute(I, 1));
  g.computeBoundingSphere();
  const m = new THREE.Mesh(g, material);
  m.position.copy(at);
  m.renderOrder = -10.88;
  return m;
}

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE, rig } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const extra = uniforms.uExtra.value;
  const material = parts.still.material;
  const V = (a) => new THREE.Vector3(...a);
  const up3 = ([x, y, z]) => [x, y + G, z];
  const done = (state.done ??= {});
  const kept = (state.kept ??= { note: 0, loaf: 0, said: null, wood: 0, idle: false, claim: -1, meal: 0, chaff: 0 });
  const home = new Map(Object.values(parts).map((m) => [m, m.position.clone()]));
  const now = { note: -99, bench: -99, wood: -99, mill: -99, hatch: -99, wrote: -1, told: true, spun: 0 };
  let clock = 0;

  // ---- the bread ----

  const [FINE, PLAIN] = [shapeOf(true), shapeOf(false)];
  const stock = placesOf(THREE, parts.loaves);
  const near = (b) => b.at.z > 75;                                       // on the bench and in the oven
  group.add(loaves(THREE, stock.filter(near), FINE, material), loaves(THREE, stock.filter((b) => !near(b)), PLAIN, material));
  const [first] = placesOf(THREE, parts.tested);
  const tested = loaves(THREE, [first], FINE, material, first.at);
  const onBench = tested.position.clone();
  group.add(tested);
  const tray = parts.tray;
  const batch = loaves(THREE, placesOf(THREE, parts.batch), FINE, material, tray.position.clone());
  batch.position.set(0, 0, 0);
  tray.add(batch);

  // ---- what is written ----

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
  const [EAST, WEST, SOUTH, NORTH] = [[[0, 0, 1], [0, 1, 0]], [[0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 1, 0]], [[1, 0, 0], [0, 1, 0]]];      // right and up, on each wall as one faces it
  const spaced = (g, text, x, y, by) => { const wide = [...text].reduce((n, c) => n + g.measureText(c).width + by, -by); let at = x - wide / 2; g.textAlign = 'left'; for (const c of text) { g.fillText(c, at, y); at += g.measureText(c).width + by; } };
  // Cut in the stone over the oven's mouth, and rubbed with red.
  group.add(paper(ctx, up3(spots.tablet), ...EAST, 1.52, 0.19, (g, W, H) => {
    g.textBaseline = 'middle'; face(g, H * 0.60, STRONG);
    g.fillStyle = 'rgba(255,244,222,0.55)'; spaced(g, 'GREEN IS NOT CORRECT', W / 2 + H * 0.012, H * 0.555, H * 0.075);
    g.fillStyle = day ? '#6d1c12' : '#7a2418'; spaced(g, 'GREEN IS NOT CORRECT', W / 2, H * 0.54, H * 0.075);
  }, 1100));
  // Over the hatch what it opens on; and on the wall above, whose part is whose.
  group.add(paper(ctx, up3(spots.main), ...WEST, 1.12, 0.20, (g, W, H) => {
    g.textBaseline = 'middle'; g.fillStyle = day ? '#e2bd72' : '#e6bd78'; face(g, H * 0.56, STRONG); spaced(g, 'MAIN', W * 0.25, H * 0.53, H * 0.12);
    g.textAlign = 'left'; face(g, H * 0.27, SLANT); g.fillText('opened by hand,', W * 0.53, H * 0.33); g.fillText('and by nobody else', W * 0.53, H * 0.70); g.fillRect(W * 0.485, H * 0.18, H * 0.012, H * 0.64);
  }, 1300));
  group.add(paper(ctx, [plan.room.x[0] + 0.004, 2.985 + G, 73.52], ...WEST, 2.9, 0.42, (g, W, H) => {
    g.textBaseline = 'middle'; g.fillStyle = day ? 'rgba(92,26,18,0.86)' : 'rgba(214,170,96,0.90)';
    face(g, H * 0.33, STRONG); spaced(g, 'THE MACHINE PROPOSES', W / 2, H * 0.27, H * 0.045); spaced(g, 'THE HUMAN DISPOSES', W / 2, H * 0.74, H * 0.045);
  }, 420));
  // Who she is, on her pillar, and what the old painting shows, under it.
  group.add(paper(ctx, up3(spots.name), ...SOUTH, 0.25, 0.135, (g, W, H) => { g.textBaseline = 'middle'; g.fillStyle = day ? '#e0d2b4' : '#c9bcc4'; face(g, H * 0.40, STRONG); spaced(g, 'A ROMAN', W / 2, H * 0.27, H * 0.035); spaced(g, 'LADY', W / 2, H * 0.75, H * 0.035); }, 1800));
  group.add(paper(ctx, up3(spots.wheat), ...EAST, 0.72, 0.054, (g, W, H) => { g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = day ? '#5c1a12' : '#d0a052'; face(g, H * 0.74, STRONG); const a = 'WHEAT AND FRUIT'; const wide = g.measureText(a).width; face(g, H * 0.72, SLANT); const b = 'Boscoreale, about 50–40 BC'; const all = wide + H * 0.55 + g.measureText(b).width; g.fillText(b, (W + all) / 2 - g.measureText(b).width, H * 0.52); face(g, H * 0.74, STRONG); g.fillText(a, (W - all) / 2, H * 0.52); }, 1800));
  // The four proofs, and a lamp's glass for each.
  const lamps = PROOFS.map((name, k) => {
    group.add(paper(ctx, up3(spots['name' + k]), ...SOUTH, 0.42, 0.115, (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e6c27c'; face(g, H * 0.74, STRONG); g.fillText(name, W / 2, H * 0.50); }, 1200));
    const m = new THREE.Mesh(new THREE.CircleGeometry(0.064, 32), new THREE.ShaderMaterial({
      uniforms: { uLit: { value: 0 }, uTint: { value: V([0.18, 0.95, 0.34]) } },
      vertexShader: 'varying vec2 vC; varying vec3 vWay; void main() { vC = position.xy / 0.064; vec4 w = modelMatrix * vec4(position, 1.0); vWay = w.xyz - cameraPosition; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: 'uniform float uLit; uniform vec3 uTint; varying vec2 vC; varying vec3 vWay; void main() { float r = length(vC); vec2 lean = normalize(vWay).xy * 0.35; float heart = exp(-dot(vC - lean, vC - lean) * 3.2); float rib = 0.82 + 0.18 * cos(atan(vC.y, vC.x) * 12.0) * smoothstep(0.2, 0.7, r); vec3 c = uTint * (0.030 + uLit * (0.34 + 1.35 * heart) * rib) + vec3(1.0, 0.92, 0.75) * uLit * pow(heart, 5.0) * 0.75; c += vec3(0.55) * smoothstep(0.16, 0.04, length(vC - vec2(-0.38, 0.42) - lean * 0.6)) * (0.10 + 0.25 * uLit); c *= 1.0 - 0.55 * smoothstep(0.82, 1.0, r); gl_FragColor = vec4(c, 1.0); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }',
    }));
    m.position.set(...up3(spots['proof' + k]));
    m.rotation.y = Math.PI;
    group.add(m);
    return m.material.uniforms;
  });
  group.add(paper(ctx, up3(spots.pigs), ...SOUTH, 0.38, 0.17, (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e6c27c'; face(g, H * 0.42, STRONG); g.fillText('for the pigs', W / 2, H * 0.34); face(g, H * 0.24, SLANT); g.fillText('plausible, but wrong', W / 2, H * 0.74); }, 1300));
  // The dial's face, and the three words under it.
  const turnOf = (v) => (v / 100) * 1.5 * Math.PI - 0.75 * Math.PI;     // the way a hand points: from low on the left round by the top to low on the right
  group.add(paper(ctx, up3(spots.dial), ...EAST, 0.79, 0.79, (g, W) => {
    const c = W / 2;
    g.translate(c, c); g.textAlign = 'center'; g.textBaseline = 'middle';
    const arc = (r, a, b, wide, style) => { g.beginPath(); g.arc(0, 0, r * c, turnOf(a) - Math.PI / 2, turnOf(b) - Math.PI / 2); g.lineWidth = wide * c; g.strokeStyle = style; g.stroke(); };
    arc(0.885, 0, 85, 0.050, day ? '#6f8f5a' : '#4f8a6c'); arc(0.885, 85, 100, 0.050, '#a02a1c'); arc(0.585, 0, 90, 0.032, day ? '#6f8f5a' : '#4f8a6c'); arc(0.585, 90, 100, 0.032, '#a02a1c');
    g.fillStyle = INKED;
    for (let v = 0; v <= 100; v += 5) { g.save(); g.rotate(turnOf(v)); g.fillRect(-0.004 * c, -0.855 * c, 0.008 * c, (v % 10 ? 0.040 : 0.075) * c); g.restore(); }
    for (const v of [0, 20, 40, 60, 100]) { const a = turnOf(v); face(g, 0.105 * c, STRONG); g.fillText(String(v), Math.sin(a) * 0.715 * c, -Math.cos(a) * 0.715 * c); }
    g.fillStyle = RED;
    { const a = turnOf(85); face(g, 0.135 * c, STRONG); g.fillText('85', Math.sin(a) * 0.700 * c, -Math.cos(a) * 0.700 * c); }
    { const a = turnOf(90); face(g, 0.085 * c, STRONG); g.fillText('90', Math.sin(a) * 0.475 * c, -Math.cos(a) * 0.475 * c); }
    g.fillStyle = INKED; face(g, 0.085 * c, SLANT); g.fillText('five hours', 0, 0.50 * c); g.fillText('seven days', 0, 0.62 * c); g.fillStyle = RED; g.fillRect(-0.30 * c, 0.495 * c, 0.075 * c, 0.016 * c); g.fillStyle = '#1c1714'; g.fillRect(-0.32 * c, 0.615 * c, 0.075 * c, 0.012 * c);
    g.fillStyle = RED; face(g, 0.075 * c, SLANT); g.fillText('not a hundred', 0, 0.80 * c);
  }, 1300));
  group.add(paper(ctx, up3(spots.words), ...EAST, 0.79, 0.068, (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; ['go', 'idle', 'stop'].forEach((s, i) => { g.fillStyle = i === 2 ? RED : INKED; face(g, H * 0.86, STRONG); g.fillText(s, W * (0.2 + 0.3 * i), H * 0.48); }); }, 1600));
  const WORDS = [-0.237, 0, 0.237];                                    // where the pointer stands under each
  // The slate over the trough.
  const chalk = slate(up3(spots.slate), ...NORTH, 1.56, 0.63, 820);
  const sayClaim = (k) => chalk.write((g, W, H) => {
    const white = day ? '#d9d2c2' : '#cfc3b4';
    g.textAlign = 'left'; g.fillStyle = white;
    if (k < 0) { face(g, H * 0.17, STRONG); g.fillText('Ground everything they say.', W * 0.05, H * 0.36); face(g, H * 0.12, SLANT); g.fillText('A claim that names a file: is the file there?', W * 0.05, H * 0.62); g.fillText('A claim that names a line: read the line.', W * 0.05, H * 0.80); return; }
    const [claim, found, good] = CLAIMS[k];
    face(g, H * 0.095, SLANT); g.fillText('The scanner says', W * 0.05, H * 0.16);
    fit(g, claim, H * 0.175, W * 0.90, STRONG); g.fillText(claim, W * 0.05, H * 0.37);
    face(g, H * 0.135); g.fillText(found, W * 0.05, H * 0.61);
    g.fillStyle = good ? (day ? '#a9cf8e' : '#8fd6a0') : '#e08a72'; face(g, H * 0.165, STRONG); g.fillText(good ? 'Meal. Keep it.' : 'Chaff.', W * 0.05, H * 0.86);
    g.strokeStyle = white; g.fillStyle = white; g.lineWidth = H * 0.010;                                     // and the tally
    const tally = (x, n, name) => { face(g, H * 0.075, SLANT); g.fillText(name, x, H * 0.72); for (let i = 0; i < Math.min(n, 15); i += 1) { const o = x + i * H * 0.034 + Math.floor(i / 5) * H * 0.028; g.beginPath(); if (i % 5 === 4) { g.moveTo(o - H * 0.150, H * 0.885); g.lineTo(o - H * 0.010, H * 0.775); } else { g.moveTo(o, H * 0.775); g.lineTo(o + H * 0.006, H * 0.885); } g.stroke(); } };
    tally(W * 0.52, kept.chaff, 'chaff'); tally(W * 0.80, kept.meal, 'meal');
  });
  sayClaim(kept.claim);
  // The note, on its nail; and the slip that the next one is written on.
  const [nx, ny, nz] = spots.note;
  const bill = paper(ctx, [0, 0, 0], ...EAST, 0.205, 0.290, () => {}, 2300);
  bill.position.set(nx, ny + G, nz).sub(parts.note.position);
  parts.note.add(bill);
  const slip = slate(up3(spots.slip), [0, 0, 1], [1, 0, 0], 0.180, 0.135, 2300);
  const lines = (g, W, H, k, share) => {
    const [head, body, foot] = NOTES[k % NOTES.length];
    g.textAlign = 'left'; g.fillStyle = RED; face(g, W * 0.135, STRONG); g.fillText(head, W * 0.07, W * 0.17); g.fillRect(W * 0.07, W * 0.205, W * 0.84, W * 0.008);
    g.fillStyle = INKED; face(g, W * 0.092); const some = body.split(' '); wrapped(g, some.slice(0, Math.ceil(some.length * share)).join(' '), W * 0.07, W * 0.335, W * 0.87, W * 0.120);
    if (share >= 1 && H > W) { g.fillStyle = RED; face(g, W * 0.082, SLANT); wrapped(g, foot, W * 0.07, H - W * 0.20, W * 0.86, W * 0.100); }
  };
  const sayNote = (k) => rig.redraw(bill.material.map, (g, W, H) => { g.clearRect(0, 0, W, H); lines(g, W, H, k, 1); });
  sayNote(kept.note);
  const write = (k, share) => slip.write((g, W, H) => { if (share > 0) lines(g, W, H, k, share); });
  // What is seen by the hatch once it is up: the square, blurred by the brightness of it.
  const street = paper(ctx, up3(spots.street), ...WEST, 1.12, 0.82, (g, W, H) => {
    const sky = g.createLinearGradient(0, 0, 0, H * 0.62);
    (day ? [[0, '#8fb8dc'], [1, '#e9e2cc']] : [[0, '#1a1b52'], [0.6, '#5b2f86'], [1, '#c0568c']]).forEach(([k, c]) => sky.addColorStop(k, c));
    g.fillStyle = sky; g.fillRect(0, 0, W, H);
    g.fillStyle = day ? '#d8c39a' : '#3a3268'; g.fillRect(0, H * 0.62, W, H * 0.38);
    g.fillStyle = day ? '#e6dcc4' : '#6a63a6'; g.beginPath(); g.moveTo(W * 0.16, H * 0.24); g.lineTo(W * 0.50, H * 0.09); g.lineTo(W * 0.84, H * 0.24); g.closePath(); g.fill(); g.fillRect(W * 0.17, H * 0.24, W * 0.66, H * 0.05);
    for (let i = 0; i < 6; i += 1) { const x = W * (0.20 + 0.116 * i); g.fillStyle = day ? '#efe6d2' : '#7a72b8'; g.fillRect(x, H * 0.29, W * 0.030, H * 0.33); g.fillStyle = day ? '#b9a988' : '#443c7c'; g.fillRect(x + W * 0.022, H * 0.29, W * 0.010, H * 0.33); }
    g.fillStyle = day ? '#cdb78c' : '#2d2758'; g.fillRect(W * 0.12, H * 0.62, W * 0.76, H * 0.030);
    [[0.06, 0.66, '#a5382a'], [0.86, 0.63, '#7d4a8a']].forEach(([x, y, c]) => { g.fillStyle = c; g.beginPath(); g.moveTo(W * (x - 0.09), H * y); g.lineTo(W * (x + 0.09), H * y); g.lineTo(W * (x + 0.06), H * (y - 0.10)); g.lineTo(W * (x - 0.06), H * (y - 0.10)); g.fill(); g.fillStyle = day ? '#6b4a30' : '#241c3c'; g.fillRect(W * (x - 0.07), H * y, W * 0.14, H * 0.13); });
    if (!day) for (let i = 0; i < 26; i += 1) { const q = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1; g.fillStyle = i < 9 ? '#ffc870' : '#e8e0ff'; g.globalAlpha = i < 9 ? 0.95 : 0.6; g.beginPath(); g.arc(W * ((i * 0.618) % 1), H * (i < 9 ? 0.50 + 0.12 * q : 0.30 * q), i < 9 ? W * 0.008 : W * 0.0025, 0, 7); g.fill(); }
    g.globalAlpha = 1;
  }, 500);
  group.add(street);

  // ---- what is in the air ----

  const [fx, fy, fz] = up3(spots.fire);
  const fire = flames(ctx, [[fx - 0.05, fy, fz - 0.05, 0.17, 0.42, 0.1], [fx + 0.10, fy, fz - 0.14, 0.14, 0.34, 0.37], [fx - 0.02, fy, fz + 0.14, 0.15, 0.36, 0.61], [fx - 0.22, fy, fz + 0.04, 0.13, 0.26, 0.83], [fx + 0.20, fy, fz + 0.06, 0.13, 0.30, 0.52]]);
  const mouth = up3(spots.mouth);
  const flying = sparks(ctx, 20, { size: 0.010, life: 1.5, drift: true, fall: 0 });
  flying.uniforms.uAt.value.set(fx - 0.10, fy + 0.10, fz);
  flying.uniforms.uWay.value.set(-0.12, 0.62, 0);
  flying.uniforms.uSpread.value = 0.16;
  const burst = sparks(ctx, 40, { size: 0.011, life: 0.9, fall: 0.6 });
  const smoke = steam(ctx, 22, { size: 0.30, life: 3.2, tint: day ? [0.80, 0.74, 0.66] : [0.60, 0.42, 0.40], strength: 0.045 });
  const meal = steam(ctx, 46, { size: 0.10, life: 1.4, tint: day ? [0.95, 0.90, 0.80] : [0.78, 0.74, 0.90], strength: 0.12 });
  const puff = steam(ctx, 26, { size: 0.16, life: 1.3, tint: day ? [0.95, 0.90, 0.80] : [0.78, 0.72, 0.84], strength: 0.10 });
  const hole = { corner: [30.36, 5.30 + G, 75.21], u: [1.18, 0, 0], v: [0, 0, 1.18] };
  const beam = shaft(ctx, day ? { ...hole, way: [-0.167, -0.872, -0.46], long: 5.7, tint: [1.0, 0.92, 0.76], strength: 0.115 } : { ...hole, way: [-0.10, -0.96, -0.26], long: 5.2, tint: [0.36, 0.42, 0.98], strength: 0.060 });
  const lit = wicks(ctx, spots.flames, G, 0.060);
  const motes = sparks(ctx, 60, { size: 0.0055, life: 9, drift: true, fall: 0, tint: day ? [1.0, 0.92, 0.75] : [0.55, 0.60, 1.0] });
  motes.uniforms.uAt.value.set(30.45, 1.0 + G, 74.4);
  motes.uniforms.uWay.value.set(0.01, 0.10, 0.0);
  motes.uniforms.uSpread.value = 1.1;
  motes.uniforms.uUp.value = 0.28;
  const air = [fire, flying, burst, smoke, meal, puff, beam, lit, motes];
  group.add(...air.map((a) => a.mesh));

  // ---- what moves ----

  const rows = [0, 1, 2, 3, 4, 5].map((k) => parts['row' + k]);
  const nail = parts.note.position.clone();
  const desk = V(up3(spots.slip)).add(V([-0.02, 0.02, 0]));
  const oven = V(mouth);
  const basketAt = V([30.72 - 0.95, 1.05 + G, 78.46 - 0.40]);
  const binAt = V(up3(spots.bin));
  const boxAt = V([27.6, 1.75 + G, 72.4]);
  const boardAt = V([30.72, 1.62 + G, 77.95]);
  const turned = { shutter: parts.shutter, bar: parts.bar };
  const eased = { idle: kept.idle ? 1 : 0, hours: BURNT[kept.wood].hours, week: BURNT[kept.wood].week, rows: BURNT[kept.wood].rows, word: kept.idle ? 1 : 0 };
  const shared = { at: V([0, -50, 0]), by: 0 };                        // the one light that goes to whichever wants it most
  const want = (at, by) => { if (by > shared.by) { shared.by = by; shared.at.copy(at); } };

  function dressed(k) {                                                // the next loaf on the marble
    const next = LOAVES[k % LOAVES.length];
    tested.scale.set(next.size, 1 + (next.size - 1) * 0.6, next.size);
    const own = tested.geometry.attributes.aOwn;
    for (let i = 0; i < own.count; i += 1) own.setY(i, next.tone);
    own.needsUpdate = true;
  }
  dressed(kept.loaf);

  function note(t) {
    const m = parts.note;
    const live = now.note > 0 && t < 4.4;
    m.scale.setScalar(1);
    m.rotation.set(0, 0, 0);
    m.position.copy(nail);
    m.visible = true;
    const q = parts.quill;
    q.position.copy(home.get(q));
    q.rotation.set(0, 0, 0);
    slip.mesh.visible = true;
    if (!live) { m.rotation.z = 0.02 * Math.sin(clock * 1.1); return; }
    if (t < 1.75) {                                                     // off the nail, before the mouth, in, and it is gone
      const [a, b] = [span(t, 0, 0.45), span(t, 0.40, 1.15)];
      m.position.x -= 0.16 * a;
      m.position.y += 0.05 * a;
      m.position.lerp(oven, b);
      if (b >= 1) m.position.x += 0.42 * span(t, 1.05, 1.6);
      m.rotation.y = -0.5 * a + 0.9 * b;
      m.rotation.z = 0.55 * b + 0.06 * Math.sin(t * 17);
      const left = 1 - span(t, 1.20, 1.72);
      m.scale.set(0.35 + 0.65 * left, Math.max(0.02, left), 1);
      if (t > 1.2 && !now.burnt) { now.burnt = true; burst.burst([oven.x + 0.15, oven.y, oven.z], [-0.25, 0.75, 0], 0.55); }
      want(oven, 0.30 * span(t, 1.1, 1.35) * (1 - span(t, 1.5, 1.75)));
    } else m.visible = false;
    if (t > 0.6 && t < 3.1) {                                           // the next, a word at a time
      const share = span(t, 0.7, 2.9);
      q.position.z += -0.055 + 0.11 * ((t * 1.7) % 1);
      q.position.x -= 0.050 * share - 0.030;
      q.rotation.x = 0.10 * Math.sin(t * 26);
      q.rotation.z = 0.07 * Math.sin(t * 19 + 1);
      const step = Math.floor(share * 9);
      if (step !== now.wrote) { now.wrote = step; write(kept.note, share); }
    }
    if (t > 3.1) {                                                      // and up on the nail
      if (now.wrote !== -2) { now.wrote = -2; write(kept.note, 0); sayNote(kept.note); }
      m.visible = true;
      const b = span(t, 3.1, 3.95);
      m.position.copy(desk).lerp(nail, b);
      m.position.x -= 0.16 * Math.sin(Math.PI * b);
      m.rotation.z = -1.45 * (1 - b);
      m.scale.setScalar(mix(0.62, 1, b));
      if (t > 3.95) m.rotation.x = 0.10 * Math.sin((t - 3.95) * 16) * Math.exp((3.95 - t) * 6);
    }
  }
  function bench(t) {
    const live = now.bench > 0 && t < 4.6;
    const k = live ? kept.loaf - 1 : kept.loaf;
    const it = LOAVES[((k % LOAVES.length) + LOAVES.length) % LOAVES.length];
    const m = parts.mallet;
    m.rotation.z = 0.30;                                               // it rests a little up
    if (live && t < 1.0) { const blow = (a) => (t > a && t < a + 0.34 ? Math.sin(Math.min(1, (t - a) / 0.20) * Math.PI * 0.5) * (t < a + 0.20 ? 1 : 1 - (t - a - 0.20) / 0.14) : 0); m.rotation.z = 0.30 + 0.35 * span(t, 0, 0.14) * (1 - span(t, 0.8, 1.0)) - 0.62 * Math.max(blow(0.16), blow(0.52)); }
    tested.position.copy(onBench);
    tested.rotation.set(0, 0, 0);
    tested.visible = true;
    lamps.forEach((l, i) => {
      const on = live ? span(t, 0.95 + 0.38 * i, 1.10 + 0.38 * i) * (1 - span(t, 4.0, 4.5)) : 0;
      const good = i < it.lit;
      const asked = i <= it.lit;                                       // what comes after a no is not asked
      l.uTint.value.set(...(good ? [0.16, 0.90, 0.30] : [1.0, 0.10, 0.05]));
      l.uLit.value = asked ? on * (good ? 0.85 : 0.75 + 0.25 * Math.sin(t * 12)) : 0;
    });
    if (!live) return;
    const jump = Math.max(0, Math.sin(Math.min(1, Math.max(0, (t - 0.36) / 0.12)) * Math.PI)) + Math.max(0, Math.sin(Math.min(1, Math.max(0, (t - 0.72) / 0.12)) * Math.PI));
    tested.position.y += 0.008 * jump;
    if (t > 0.34 && !now.knocked) { now.knocked = true; puff.burst([onBench.x, onBench.y + 0.05, onBench.z], [0, 0.16, 0], 0.22); }
    const b = span(t, 2.75, 3.45);
    if (t < 3.55) {
      const to = it.lit === 4 ? basketAt : binAt;
      tested.position.lerp(to, b);
      tested.position.y += (it.lit === 4 ? 0.30 : 0.62) * Math.sin(Math.PI * b);
      tested.rotation.set(it.lit === 4 ? 0 : 2.2 * b, 2.0 * b, 0);
      want(boardAt, 0.16 * span(t, 0.95, 1.3) * (1 - b));
    } else {
      if (!now.next) { now.next = true; dressed(kept.loaf); }
      const c = span(t, 3.6, 4.3);                                     // the next is put there
      tested.position.x += 0.62 * (1 - c);
      tested.position.y += 0.16 * Math.sin(Math.PI * Math.min(1, c)) * (c < 1 ? 1 : 0);
      tested.visible = c > 0.01;
    }
  }
  function wood(t, dt) {
    const at = BURNT[kept.wood];
    const k = Math.min(1, dt * 2.6);
    const wait = now.wood > 0 && t < 0.5 ? 0 : 1;
    eased.hours += (at.hours - eased.hours) * k * wait;
    eased.week += (at.week - eased.week) * k * wait;
    eased.rows += (at.rows - eased.rows) * Math.min(1, dt * 3.4);
    eased.idle += ((kept.idle ? 1 : 0) - eased.idle) * Math.min(1, dt * (now.wood > 0 && t < 1.3 && kept.idle ? 0 : 2.4));
    eased.word += ((kept.idle ? 1 : 0) - eased.word) * Math.min(1, dt * (now.wood > 0 && t < 1.3 && kept.idle ? 0 : 4));
    parts.hours.rotation.x = turnOf(eased.hours + (kept.idle ? 0.25 * Math.sin(clock * 9) * Math.exp(-Math.max(0, t - 1) * 1.5) : 0));      // clockwise as one faces the back wall
    parts.week.rotation.x = turnOf(eased.week);
    parts.pointer.position.copy(home.get(parts.pointer));
    parts.pointer.position.z += mix(WORDS[0], WORDS[1], eased.word);
    rows.forEach((m, i) => {
      const s = Math.min(1, Math.max(0, eased.rows - i));
      m.visible = s > 0.02;
      m.position.copy(home.get(m));
      m.position.x -= 0.30 * (1 - s);
      m.position.z += 0.9 * (1 - s) * (1 - s);
      m.position.y += 0.20 * Math.sin(Math.PI * s) * (s < 1 ? 1 : 0);
    });
    const shut = 2.86 * (1 - eased.idle);
    parts['iron-north'].rotation.y = -shut;
    parts['iron-south'].rotation.y = shut;
    if (now.wood > 0 && t > 0.55 && !now.flared) { now.flared = true; if (!kept.idle || kept.wood) burst.burst([oven.x + 0.1, oven.y, oven.z], [-0.35, 0.7, 0], 0.6); }
    return now.wood > 0 && t < 2.6 ? span(t, 0.4, 0.8) * (1 - span(t, 1.4, 2.6)) : 0;
  }
  function mill(t) {
    const live = now.mill > 0 && t < 3.6;
    const s = live ? span(t, 0, 3.3) : 1;
    parts.mill.rotation.y = (now.spun - 1 + s) * Math.PI * 1.25;
    if (live && t > 0.35 && t < 2.8 && clock - (now.fell ?? -9) > 0.42) { now.fell = clock; const a = clock * 2.1; meal.burst([MILL[0] + 0.50 * Math.cos(a), 0.60 + G, MILL[1] + 0.50 * Math.sin(a)], [0.10 * Math.cos(a), 0.02, 0.10 * Math.sin(a)], 0.12); }
    if (live && t > 1.7 && !now.told) { now.told = true; sayClaim(kept.claim); }
  }
  function hatch(t) {
    const live = now.hatch > 0;
    const on = (a, b) => (done['bakery-hatch'] ? (live ? span(t, a, b) : 1) : 0);
    const { shutter, bar } = turned;
    bar.rotation.x = -1.50 * on(0.0, 0.7) + (live && t < 1.3 ? 0.07 * Math.sin(Math.max(0, t - 0.7) * 24) * Math.exp(-Math.max(0, t - 0.7) * 6) * on(0.6, 0.7) : 0);
    shutter.position.copy(home.get(shutter));
    shutter.position.y += 0.775 * on(0.65, 1.55);
    tray.position.copy(home.get(tray));
    tray.position.x -= 0.34 * on(1.45, 2.4);
    street.visible = on(0.6, 0.7) > 0;
    want(boxAt, (day ? 0.55 : 0.20) * on(0.8, 1.6));
  }

  const it = (id) => plan.things.find((q) => q.id === id);
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      if (id === 'bakery-note' && done[id]) return 'And the next one: take it';
      if (id === 'bakery-bench' && kept.said) return kept.said;
      if (id === 'bakery-wood' && kept.idle) return 'Eighty-five: it idles. Wait for the window to reset';
      if (id === 'bakery-mill' && kept.claim >= 0) return CLAIMS[kept.claim][2] ? 'One real one. Give it another' : 'Chaff. Give it another';
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      if (id === 'bakery-note' && t - now.note > 4.4) { kept.note += 1; Object.assign(now, { note: t, burnt: false, wrote: -1 }); }
      if (id === 'bakery-bench' && t - now.bench > 4.6) { kept.said = LOAVES[kept.loaf % LOAVES.length].says; kept.loaf += 1; Object.assign(now, { bench: t, knocked: false, next: false }); }
      if (id === 'bakery-wood' && t - now.wood > 2.2) {
        if (kept.idle) { kept.idle = false; kept.wood = 0; } else { kept.wood += 1; kept.idle = kept.wood === BURNT.length - 1; }
        Object.assign(now, { wood: t, flared: false });
      }
      if (id === 'bakery-mill' && t - now.mill > 3.6) { kept.claim = (kept.claim + 1) % CLAIMS.length; if (CLAIMS[kept.claim][2]) kept.meal += 1; else kept.chaff += 1; Object.assign(now, { mill: t, told: false, spun: now.spun + 1 }); }
      if (id === 'bakery-hatch') now.hatch = t;
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      shared.by = 0;
      note(t - now.note);
      bench(t - now.bench);
      const flare = wood(t - now.wood, Math.min(dt, 0.1));
      mill(t - now.mill);
      hatch(t - now.hatch);
      const flick = 1 + 0.06 * Math.sin(time * 8.7) * Math.sin(time * 3.3 + 1) + 0.04 * Math.sin(time * 16.1 + Math.sin(time * 5));
      const low = 1 - 0.78 * eased.idle;                                // banked, its doors shut
      glow.x = flick * low * (1 + 0.40 * flare);
      if (!day) glow.y = 1 + 0.030 * Math.sin(time * 6.7 + 2) * Math.sin(time * 2.3);
      fire.uniforms.uUp.value = (0.95 + 0.10 * Math.sin(time * 6) + 0.35 * flare) * (1 - 0.65 * eased.idle);
      flying.uniforms.uUp.value = 1 - eased.idle;
      if (clock - (now.puff ?? -99) > 3.4 || clock < now.puff) { now.puff = clock; smoke.burst([oven.x + 0.06, oven.y + 0.32, oven.z], [-0.03, 0.42, 0], 0.09); }
      if (shared.by > 0) extra.set(shared.at.x, shared.at.y, shared.at.z, shared.by); else extra.w = 0;
      if (parts.salamander) { parts.salamander.rotation.y = 0.16 * Math.sin(time * 0.7) + 0.05 * Math.sin(time * 1.9); parts.salamander.position.y = home.get(parts.salamander).y + 0.004 * Math.sin(time * 2.3); }
      [parts.mouse0, parts.mouse1].forEach((m, k) => {                  // they lean in, one after the other, and look up now and then
        if (!m) return;
        const p = Math.sin(time * 3.1 + k * 2.2);
        const rest = ease(Math.sin(time * 0.37 + k * 2.6) * 4 - 2.6);
        m.rotation.x = (0.12 + 0.13 * p) * (1 - rest) - 0.05 * rest;
        m.rotation.y = 0.45 * rest * Math.sin(time * 1.1 + k);
        m.position.y = home.get(m).y - 0.010 * Math.max(0, p) * (1 - rest);
      });
    },
  };
}
