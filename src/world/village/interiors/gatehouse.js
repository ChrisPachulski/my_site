// The gate house: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/gatehouse.py what they look like). All of it is from
// the post "The Gate Wins", and what is written here is that post's words.
//
//   tests     half of a past commit, its source, is lifted out: the first time the lamps stay green, and the gate is hollow; the second they go red, one after another
//   loop      the engine winds, the small gate comes off its sill, the catch drops, and it is down again. It also tries by itself
//   bolt      answers to a hand, and not before the tests have been seen to go red. Then the gate goes up on the road it keeps
//   knobs     the next of six is turned and pushed: its rod goes as far as the one bar and no further
//   asks      the old summary rolls up, and behind it is what waits for an answer now; the next press answers it, and the engine wakes
//   contract  a leaf turns to what the loop may never do. From then on it opens the post
import { flames, shaft, sparks } from './air.js';
import { paper, wicks } from './many.js';
import { KIND, PAINTS } from './paints.js';
import { pictures } from './pictures.js';
import { photographed } from './sets.js';

const MID = 141.85;
const DESK = [7.5, 142.95];
const FIRE = [9.86, 140.04];                                          // x, z
const BUST = { high: 0.60, gaze: (-54 * Math.PI) / 180 };             // gatehouse.py watchman()
const TOWN = { z: 140.54, y: 1.095, w: 1.0, h: 1.5114 };              // the painted gate: its middle, its foot, its size on the wall
const KINDS = `
  } else if (kind == ${KIND.gatehouseWall}) {                       // squared stone with drafted edges over a painted foot
    float y = p.y; float u = s.x + (an.x > an.z ? 0.0 : 31.0); vec3 t; float foot_ = 0.98 + 0.004 * (noise(s * 11.0) - 0.5);
    float gone = fbm(s * 0.95 + 19.0) + 0.013 * (noise(s * 24.0) - 0.5) + 0.0045 * (noise(s * 80.0) - 0.5) + 0.10 * smoothstep(0.30, 0.0, y); float in_edge = clamp((gone - 0.643) / max(fwidth(gone), 1e-5), -400.0, 400.0); float off = max(clamp(in_edge + 0.5, 0.0, 1.0), clamp((y - foot_) / max(px, 1e-4) + 0.5, 0.0, 1.0)); in_edge *= px;
    float row = floor((y - 0.02) / 0.345); float long_ = 0.62 + 0.40 * hash(vec2(row, 6.0)); float at_ = u / long_ + 5.0 * hash(vec2(row, 2.0)); vec2 id = vec2(floor(at_), row); vec2 c = vec2(fract(at_) * long_, fract((y - 0.02) / 0.345) * 0.345);
    float wob = 0.004 * (noise(s * 13.0) - 0.5); float d = min(min(c.x, long_ - c.x), min(c.y, 0.345 - c.y)) + wob; float j = smoothstep(0.0022, 0.0062 + px, d); float draft = smoothstep(0.030, 0.036 + px, d);
    float pick = noise(s * vec2(95.0, 88.0)) * (1.0 - smoothstep(0.003, 0.012, px)); float stroke = noise(vec2(u * 8.0 + y * 46.0, y * 8.0 - u * 46.0)) * (1.0 - smoothstep(0.004, 0.016, px)); float one = hash(id * 1.7 + 0.5);
    t = col * (0.60 + 0.66 * one) * mix(vec3(0.94, 0.98, 1.06), vec3(1.08, 0.95, 0.82), hash(id + 9.0)) * (0.84 + 0.34 * grime + 0.5 * ga.r); t *= mix(1.10, 0.90 + 0.22 * pick, draft); t *= 1.0 - 0.22 * smoothstep(0.52, 0.78, fbm(vec2(u * 4.5, y * 0.7) + 7.0)) * smoothstep(0.9, 2.4, y);
    float pit = smoothstep(0.775, 0.805 + 14.0 * px, noise(vec2(u * 74.0, y * 150.0) + one * 9.0)) * smoothstep(0.55, 0.72, noise(vec2(u * 5.0, y * 17.0) + one * 5.0)) * (1.0 - smoothstep(0.004, 0.014, px)); t *= 1.0 - 0.17 * pit; t *= 1.0 + 0.55 * ga.r + 0.40 * gb.b; h += 0.0035 * ga.r + 0.0020 * gb.b; t *= 0.93 + 0.14 * noise(vec2(u * 3.0, y * 34.0) + one * 7.0);
    { vec2 q = c - vec2(long_ * 0.5, 0.172); float sg = 1.0; for (int k = 0; k < 4; k++) { float a = 0.7854 * float(k) + 0.2; sg = min(sg, abs(dot(q, vec2(sin(a), -cos(a))))); } float which = hash(id + 33.0); if (which > 0.36 && which < 0.68) sg = min(min(abs(q.x + 0.4 * q.y), abs(q.x - 0.4 * q.y)), abs(q.y + 0.020)); else if (which >= 0.68) sg = min(abs(q.x), min(abs(q.y - 0.030), abs(length(q + vec2(0.0, 0.030)) - 0.022)));
      float cut_ = smoothstep(0.0032 + px, 0.0012, sg) * step(length(q), 0.056) * step(0.86, hash(id + 21.0)); t *= 1.0 - 0.45 * cut_; h -= 0.003 * cut_; }      // here and there a mason's mark, a star of eight arms
    t = mix(t * 0.30 + vec3(0.035, 0.028, 0.020), t, j); t *= 1.0 + 0.28 * smoothstep(0.020, 0.007, c.y) * j - 0.22 * smoothstep(0.327, 0.341, c.y) * j; { float near_ = 1.0 - 0.85 * smoothstep(0.0005, 0.0024, px); h += (0.010 * j + 0.004 * draft) * (0.4 + 0.6 * near_) + (0.0014 * pick * draft + 0.0008 * stroke - 0.0030 * pit) * near_; } deep = mix(0.70, 1.0, j);
    {                                                    // its foot is plaster, painted: panels between lines, trodden off low down
      float pitch = 0.94; float to_ = abs(fract(u / pitch) - 0.5) * pitch; float hand_ = 0.003 * (noise(s * 17.0) - 0.5); vec3 f_ = FOOT0 * (0.72 + 0.50 * fbm(s * vec2(2.0, 5.0) + 3.0));
      float li = min(abs(to_ - 0.40 + hand_), min(abs(y - 0.24 + hand_), abs(y - 0.80 + hand_))); if (to_ < 0.402 && y > 0.238 && y < 0.802) { f_ *= 1.16; f_ = mix(f_, FOOT2, 0.85 * smoothstep(0.0055 + px, 0.0035, li)); vec2 cr = vec2(0.40 - to_, min(y - 0.24, 0.80 - y)); f_ = mix(f_, FOOT2 * 0.9, 0.7 * smoothstep(0.004 + px, 0.002, abs(length(cr) - 0.075)) * step(0.0, min(cr.x, cr.y))); }
      f_ = mix(f_, FOOT1, smoothstep(0.915, 0.918 + px, y)); f_ = mix(f_, FOOT2, smoothstep(0.0055 + px, 0.0035, abs(y - 0.905 + hand_))); f_ *= 1.0 + 0.5 * ga.g; f_ *= mix(0.60, 1.0, smoothstep(0.0, 0.32, y + 0.15 * grime));
      float lip = smoothstep(-0.0065, -0.0020, in_edge) * (1.0 - off); f_ = mix(f_, vec3(0.50, 0.45, 0.36), lip * 0.32); t = mix(f_, t * mix(0.86, 1.0, smoothstep(foot_ - 0.10, foot_ + 0.06, y)), off); h = mix(0.012 + 0.001 * ga.g, h, off); rough = mix(0.60, rough, off); coat = 0.22 * (1.0 - off); t *= 1.0 - 0.60 * smoothstep(0.016, 0.0, in_edge) * step(-0.004, in_edge) * off * (1.0 - smoothstep(foot_ - 0.030, foot_ - 0.004, y)); deep = mix(1.0, deep, off); }
    if (y > 1.985 && y < 2.275) {                                       // under the cornice a painted band: a key that runs round the room, worn off in places
      float key = 0.0; for (int i = 0; i < 4; i++) { vec2 k2 = vec2(u, y) + px * 0.5 * (vec2(float(i & 1), float(i >> 1)) - 0.5); vec2 g2 = vec2(mod(k2.x / 0.030, 6.0), (k2.y - 2.055) / 0.030); float gx = floor(g2.x); float gy = floor(g2.y); bool on = gy >= 0.0 && gy < 5.0 && (gy < 0.5 || gx < 0.5 || (gy > 3.5 && gx < 4.5) || (gx > 3.5 && gx < 4.5 && gy > 1.5) || (gy > 1.5 && gy < 2.5 && gx > 1.5 && gx < 4.5)); key += on ? 0.25 : 0.0; }
      float hand2 = 0.0022 * (noise(s * 21.0) - 0.5); vec3 f2 = FOOT0 * (0.80 + 0.40 * fbm(s * vec2(2.0, 6.0) + 11.0)); f2 = mix(f2, FOOT2 * 1.12, 0.92 * key); float rim_ = min(y - 1.995, 2.265 - y) + hand2; f2 = mix(FOOT1, f2, smoothstep(0.022, 0.022 + px, rim_)); f2 = mix(f2, FOOT2, smoothstep(0.0045 + px, 0.0025, abs(rim_ - 0.030)));
      float worn = fbm(s * 1.25 + 63.0) + 0.013 * (noise(s * 24.0) - 0.5) + 0.0045 * (noise(s * 80.0) - 0.5); float in2 = clamp((worn - 0.650) / max(fwidth(worn), 1e-5), -400.0, 400.0); float gone2 = clamp(in2 + 0.5, 0.0, 1.0); f2 *= (0.88 + 0.24 * grime) * (1.0 + 0.4 * ga.g); float in_band = smoothstep(0.0, px, rim_); t = mix(t, f2, in_band * (1.0 - gone2) * 0.96); rough = mix(rough, 0.62, in_band * (1.0 - gone2)); h = mix(h, 0.011, in_band * (1.0 - gone2)); }
    float plume = smoothstep(0.95, 0.10, length(vec2(p.x - 9.95, p.z - 139.95)) - 0.25 * smoothstep(1.0, 2.4, y)) * smoothstep(0.85, 1.9, y); t = mix(t, vec3(0.028, 0.024, 0.022), 0.80 * plume * smoothstep(0.15, 0.7, grime + 0.45 * plume));
    {                                                    // the painted gate, beside the real one: old plaster let into the stone, in a border of the room's own reds (uPainting: SOURCES.md)
      vec2 big = vec2(${TOWN.w.toFixed(4)}, ${TOWN.h.toFixed(4)}); vec2 w = vec2(p.z - ${(TOWN.z - TOWN.w / 2).toFixed(4)}, y - ${TOWN.y.toFixed(4)}); vec2 in2 = min(w, big - w); float out_ = min(in2.x, in2.y);
      if (uPhotos > 0.5 && an.x > 0.6 && p.x > HI.x - 0.06 && out_ > -0.20) {
        float hand3 = 0.0035 * (noise(s * 17.0) - 0.5); float brk = out_ + 0.090 + 0.003 * (noise(s * 27.0) - 0.5) + 0.002 * (noise(s * 90.0) - 0.5) - 0.42 * smoothstep(0.62, 0.78, fbm(s * 3.4 + 57.0) + 0.05 * (noise(s * 40.0) - 0.5)) * smoothstep(0.030, -0.030, out_ + 0.020) * step(-0.020, w.y); float on_ = clamp(brk / px + 0.5, 0.0, 1.0);
        float e = out_ + 0.010 * (fbm(s * 7.0) - 0.45) + 0.004 * (noise(s * 53.0) - 0.5); float jw = 0.001 + 0.011 * smoothstep(0.35, 0.85, noise(s * 9.0 + 2.0)); float rub = smoothstep(0.50, 0.74, fbm(s * 2.7 + 13.0));
        vec3 f3 = FOOT0 * (0.74 + 0.46 * fbm(s * vec2(2.0, 5.0) + 3.0)) * (1.0 + 0.5 * ga.g); f3 = mix(f3, FOOT1, smoothstep(px, -px, abs(out_ + 0.014 + hand3) - 0.014)); f3 = mix(f3, FOOT2, 0.62 * (1.0 - 0.85 * rub) * smoothstep(0.0036 + px, 0.0020, abs(out_ + 0.036 + hand3)));
        f3 *= (1.0 - 0.22 * rub) * (0.84 + 0.16 * j); f3 = mix(f3, t, 0.05 + 0.10 * rub); f3 = mix(f3, vec3(0.42, 0.34, 0.25) * (0.42 + 0.40 * noise(s * 90.0)), smoothstep(-jw - px, -jw + 0.001, e));
        vec3 old_ = texture2D(uPainting, w / big).rgb; old_ = mix(vec3(dot(old_, vec3(0.30, 0.55, 0.15))), old_, 1.16); old_ = pow(max(old_, 0.0), vec3(1.10)) * 1.16; float kept_ = smoothstep(-0.001 - px * 0.5, 0.001 + px * 0.5, e);
        float fire_ = length(vec2(p.z - ${FIRE[1].toFixed(2)}, y - 1.0)); float hot_ = L3.x * mix(0.30, 0.95, smoothstep(0.25, 1.30, fire_)); vec3 calm_ = NIGHTLY ? vec3(0.07 * hot_, 0.80 * L3.y + 0.17 * hot_, 0.50 * L3.z + 0.10 * hot_) : vec3(0.24 * hot_, L3.y + 0.42 * hot_, 1.10 * L3.z + 0.12 * hot_); L3 = mix(L3, calm_, on_);      // the fire beside it neither bleaches it nor makes it all one orange: most of its light falls here as white
        if (NIGHTLY) { old_ = pow(max(old_, 0.0), vec3(1.16)) * vec3(0.90, 1.20, 1.26); f3 *= vec3(0.88, 1.08, 1.04); } f3 = mix(f3, old_ * (1.0 - 0.38 * smoothstep(0.010, 0.0, min(w.x, big.y - w.y) + e - out_)), kept_);
        t *= 1.0 - 0.45 * smoothstep(-0.022, 0.0, brk) * (1.0 - on_); t = mix(t, f3 * (1.0 - 0.30 * smoothstep(0.55, 0.05, fire_) * smoothstep(0.2, 0.7, grime)), on_);
        h = mix(h, mix(0.012 + 0.0030 * ga.g, 0.010 + 0.0012 * dot(old_, vec3(0.33)), kept_), on_); rough = mix(rough, mix(0.72, 0.94, kept_), on_); coat = mix(coat, 0.16 * (1.0 - kept_), on_); deep = mix(deep, 1.0, on_);
      }
    }
    if (an.z > 0.6 && p.z < LO.z + 0.06 && p.x > 8.40) {              // and behind the watchman a dark panel for the marble to stand out from: a little to his left, where the door sees him against it
      vec2 m = vec2(p.x - 9.085, y - 1.483); vec2 in3 = vec2(0.535, 0.478) - abs(m); float hand4 = 0.004 * (noise(s * 15.0) - 0.5); float e3 = min(in3.x, in3.y) + hand4; float lost = fbm(s * 2.3 + 31.0) + 0.26 * smoothstep(0.14, 0.0, e3) * smoothstep(8.90, 9.50, p.x) - 0.10 + 0.013 * (noise(s * 24.0) - 0.5) + 0.0045 * (noise(s * 80.0) - 0.5); float in4 = clamp((lost - 0.725) / max(fwidth(lost), 1e-5), -400.0, 400.0); float there = clamp(e3 / px + 0.5, 0.0, 1.0) * (1.0 - clamp(in4 + 0.5, 0.0, 1.0));
      vec3 g4 = FOOT1 * (0.62 + 0.60 * fbm(s * vec2(2.4, 4.0) + 9.0)) * (1.0 + 0.5 * ga.g); g4 = mix(FOOT0 * (0.74 + 0.46 * fbm(s * vec2(2.0, 5.0) + 3.0)), g4, smoothstep(-px, px, e3 - 0.055)); g4 = mix(g4, FOOT2, 0.85 * smoothstep(0.0040 + px, 0.0026, abs(e3 - 0.055))); g4 = mix(g4, FOOT2, 0.45 * smoothstep(0.0024 + px, 0.0014, abs(e3 - 0.088)));
      t = mix(t, g4 * (1.0 - 0.45 * plume), there); h = mix(h, 0.012, there); rough = mix(rough, 0.92, there); coat = mix(coat, 0.0, there); deep = mix(deep, 1.0, there); L3.x *= 1.0 - 0.55 * there;
    }
    col = t;
  } else if (kind == ${KIND.gatehouseFloor}) {                      // bricks set on edge, ear by ear, in a border of stone; trodden from the door to the gate
    vec2 wall_ = min(s - LO.xz, HI.xz - s); float dw = min(wall_.x, wall_.y); float run_ = wall_.x < wall_.y ? s.y : s.x; float line_ = mix(MID_, 142.5, smoothstep(6.0, 8.8, s.x)); float path = smoothstep(0.95, 0.15, abs(s.y - line_) - 0.25 * noise(s * 1.1)); path = max(path, 0.8 * smoothstep(0.5, 0.0, abs(max(abs(s.x - TUB.x) - 0.4, abs(s.y - TUB.y) - 0.72) - 0.42) - 0.1));
    if (dw < 0.36) {
      float n_ = floor(run_ / 0.86); float c = (fract(run_ / 0.86) - 0.5) * 0.86; float jd = min(min(0.43 - abs(c), dw + 0.02), 0.355 - dw) + 0.004 * (noise(s * 9.0) - 0.5); float j = smoothstep(0.002, 0.008 + px, jd);
      col = STONE_ * (0.66 + 0.46 * hash(vec2(n_, wall_.x < wall_.y ? 3.0 : 8.0))) * (0.84 + 0.36 * grime + 0.6 * ga.r); float in_ = smoothstep(0.006 + px, 0.003, abs(dw - 0.285)) ; col = mix(col, col * 0.45, in_); col = mix(vec3(0.075, 0.062, 0.050), col, j); h = 0.008 * j + 0.003 * ga.r; rough = mix(1.0, 0.50, j); coat = 0.30 * j; deep = mix(0.72, 1.0, j);
    } else {
      float b = 0.052; vec2 q = (s - vec2(7.5, 142.5)) / b; q = vec2(q.x + q.y, q.y - q.x) * 0.70711; vec2 g = floor(q); vec2 f_ = fract(q); float m = mod(g.x - g.y, 6.0); bool lie = m < 3.0; float along_ = lie ? m + f_.x : 5.0 - m + f_.y; float across_ = lie ? f_.y : f_.x; vec2 id = lie ? vec2(g.x - m, g.y) : vec2(g.x + 57.0, g.y - 5.0 + m);
      float d = min(min(across_, 1.0 - across_), min(along_, 3.0 - along_)) * b; float j = smoothstep(0.0012, 0.0050 + 1.4 * px, d + 0.0015 * (noise(s * 45.0) - 0.5)); float fine = 1.0 - smoothstep(0.010, 0.040, px); j = mix(0.80, j, fine); float one = hash(id * 1.31 + 0.7);
      vec3 br = col * (0.56 + 0.72 * one) * mix(vec3(1.0), vec3(1.12, 0.80, 0.62), hash(id + 5.0)); br = mix(br, vec3(0.40, 0.32, 0.22) * (0.6 + 0.5 * one), step(0.90, hash(id + 13.0)) * 0.8); br *= 0.80 + 0.34 * grime + 0.8 * ga.r;
      float dip = 0.004 * one * fine; br *= mix(0.74, 1.14, clamp(path + 0.5 * (grime - 0.45), 0.0, 1.0)); float ash_ = smoothstep(1.0, 0.25, distance(s, vec2(9.88, 140.04))) * smoothstep(0.30, 0.65, fbm(s * 4.0 + 2.0)); br = mix(br, vec3(0.05, 0.045, 0.043), 0.75 * ash_);
      col = mix(vec3(0.19, 0.155, 0.12) * (0.6 + 0.6 * grime), br, j); h = (0.0045 * j * fine + dip) * (1.0 - 0.85 * smoothstep(0.0005, 0.0024, px)) + 0.0025 * ga.r; rough = mix(1.0, mix(0.62, 0.30, path) + 0.10 * one, j); coat = (0.20 + 0.50 * path) * j; deep = mix(0.78, 1.0, j);
    }
    { vec2 m0 = s - vec2(7.25, 142.50); vec2 hf = vec2(1.65, 1.19); vec2 e0 = hf - abs(m0); if (min(e0.x, e0.y) > 0.0) {      // let into it, before the gate, a floor of small stones: stars of eight points in a border of teeth
      float ts = 0.0135; vec2 tid = floor(m0 / ts); vec2 tc = fract(m0 / ts); float near_ = 1.0 - smoothstep(0.0018, 0.0085, px); vec2 mm = mix(m0, (tid + 0.5) * ts, near_); vec2 e2 = hf - abs(mm); float e = min(e2.x, e2.y); float run2 = e2.x < e2.y ? mm.y : mm.x; float w = max(px, 0.0008) * 0.8;
      vec3 pale = STONE_ * 1.12; vec3 ink = FOOT1 * 0.75; vec3 t = pale; float tooth = abs(fract(run2 / 0.1533 + 0.5) - 0.5) * 2.0; t = mix(t, FOOT0 * 1.15, smoothstep(-w, w, tooth * 0.125 - (e - 0.085)) * step(0.085, e)); t = mix(t, ink, smoothstep(w, -w, abs(e - 0.030) - 0.030)); t = mix(t, ink, smoothstep(w, -w, abs(e - 0.247) - 0.014));
      if (e > 0.27) { vec2 c = (fract(mm / 0.46) - 0.5) * 0.46; vec2 a = abs(c); float star = min(max(a.x, a.y), (a.x + a.y) * 0.7071); float ang = fract(atan(c.y, c.x) * 1.27324 + 0.5) - 0.5; vec3 red2 = mix(FOOT0 * 1.2, FOOT0 * 0.72, step(0.0, ang)); t = mix(t, ink, smoothstep(w, -w, star - 0.150)); t = mix(t, pale, smoothstep(w, -w, star - 0.138)); t = mix(t, red2, smoothstep(w, -w, star - 0.116)); t = mix(t, pale, smoothstep(w, -w, length(c) - 0.052)); t = mix(t, FOOT2 * 1.1, smoothstep(w, -w, length(c) - 0.036));
        vec2 b2 = abs((fract(mm / 0.46 + 0.5) - 0.5) * 0.46); float loz = (b2.x + b2.y) * 0.7071; t = mix(t, ink, smoothstep(w, -w, loz - 0.074)); t = mix(t, FOOT2, smoothstep(w, -w, loz - 0.050)); float bar_ = max(min(b2.x, b2.y), 0.115 - max(b2.x, b2.y)); t = mix(t, ink, smoothstep(w, -w, abs(min(b2.x, b2.y)) - 0.006) * step(0.105, max(b2.x, b2.y)) * step(0.150, star)); }
      float gapd = min(min(tc.x, 1.0 - tc.x), min(tc.y, 1.0 - tc.y)); float j = mix(0.86, smoothstep(0.03, 0.16, gapd), near_); float one = hash(tid * 0.731 + 0.3); t *= mix(1.0, 0.78 + 0.44 * one, 0.35 + 0.65 * near_) * (0.80 + 0.36 * grime + 0.4 * ga.r); float lv = fbm(mix(m0, (tid + 0.5) * ts, near_) * 1.9 + 17.0) + 0.03 * (noise(m0 * 22.0) - 0.5); float lost = smoothstep(0.735, 0.735 + 0.002 + 1.5 * px, lv); vec3 bed = vec3(0.075, 0.056, 0.040) * (0.55 + 0.9 * grime) * (0.75 + 0.5 * noise(m0 * 160.0)); t = mix(mix(bed * 0.55, t, j), bed, lost); t *= mix(0.86, 1.08, path);
      col = t; h = (0.0016 * j * near_ + 0.0010 * one * near_) * (1.0 - lost); rough = mix(mix(0.55, 0.30 + 0.12 * one, j), 0.95, lost); coat = 0.45 * j * (1.0 - lost); deep = 1.0; } }
    { vec2 dk = s - vec2(7.5, 142.95); vec2 lg = abs(dk) - vec2(0.31, 0.63); float under = smoothstep(0.62, 0.05, abs(dk.x) - 0.02) * smoothstep(0.95, 0.42, abs(dk.y)); vec2 bn = vec2(s.x - 5.07, abs(s.y - 144.12) - 0.50); float shade_ = 0.40 * under + 0.60 * exp(-dot(lg, lg) * 160.0) + 0.55 * exp(-(bn.x * bn.x * 14.0 + bn.y * bn.y * 260.0)) + 0.35 * smoothstep(0.34, 0.10, abs(s.x - 5.07)) * smoothstep(0.72, 0.50, abs(s.y - 144.12)); col *= 1.0 - min(0.72, shade_); coat *= 1.0 - 0.6 * min(1.0, shade_); }      // what stands on it shades it: finer than the light map can keep
    col *= mix(0.62, 1.0, smoothstep(0.0, 0.22, dw)); float stain = smoothstep(0.54, 0.80, fbm(s * 1.2 + 5.0)); col *= 1.0 - 0.30 * stain;
  } else if (kind == ${KIND.gatehouseVault}) {                      // plaster on the brick of a vault: a panel ruled between each two ribs, and where it has come down the bricks
    float w_ = atan(p.z - 142.51, (p.y - 2.35) * 1.45 + 0.35) * 2.25; vec2 q = vec2(p.x, w_); vec2 b = vec2(q.x / 0.285, q.y / 0.074); float row = floor(b.y); b.x += 0.5 * mod(row, 2.0) + 0.12 * hash(vec2(row, 3.0)); vec2 id = vec2(floor(b.x), row); vec2 c = fract(b);
    float j = smoothstep(0.003, 0.010 + px, min(min(c.x, 1.0 - c.x) * 0.285, min(c.y, 1.0 - c.y) * 0.074)); vec3 br = col * (0.55 + 0.70 * hash(id + 1.0)) * mix(vec3(1.0), vec3(1.10, 0.80, 0.66), hash(id + 5.0)) * (1.0 + 0.9 * ga.r); br = mix(vec3(0.34, 0.29, 0.23) * (0.7 + 0.5 * grime), br, j);
    float bay0 = q.x < 6.70 ? 5.05 : q.x < 8.35 ? 6.70 : 8.59; float bay1 = q.x < 6.70 ? 6.42 : q.x < 8.35 ? 8.30 : 10.28; vec2 half_ = vec2((bay1 - bay0) * 0.5, 2.85); vec2 r_ = abs(vec2(q.x - (bay0 + bay1) * 0.5, w_)); vec2 in2 = half_ - r_; float e = min(in2.x, in2.y); vec3 pl = LIME * (0.80 + 0.34 * grime) * (1.0 + 0.6 * ga.g + 0.3 * gb.b); float hand_ = 0.004 * (noise(q * 14.0) - 0.5);
    pl = mix(pl, FOOT0, 0.88 * smoothstep(0.052 + px, 0.048, abs(e - 0.13 + hand_))); pl = mix(pl, FOOT2, 0.8 * smoothstep(0.0060 + px, 0.0040, abs(e - 0.215 + hand_)));
    { float cw = abs(w_) - 1.72; vec2 m = vec2(q.x - (bay0 + bay1) * 0.5, cw); float rr = length(m); float a = atan(m.y, m.x); float st = rr - 0.215 * (0.34 + 0.66 * pow(abs(cos(a * 4.0)), 3.0)); pl = mix(pl, FOOT0, 0.88 * smoothstep(0.004 + px, -0.002, st)); pl = mix(pl, FOOT2, 0.85 * smoothstep(0.0065 + px, 0.004, abs(rr - 0.275 + hand_))); pl = mix(pl, FOOT2, 0.8 * smoothstep(0.030 + px, 0.026, rr)); }      // in each a star of eight arms
    float gone = fbm(q * 0.80 + 27.0) + 0.013 * (noise(q * 22.0) - 0.5) + 0.0045 * (noise(q * 75.0) - 0.5); float in_edge = clamp((gone - 0.587) / max(fwidth(gone), 1e-5), -400.0, 400.0); float off = clamp(in_edge + 0.5, 0.0, 1.0); in_edge *= px; float lip = smoothstep(-0.010, -0.003, in_edge) * (1.0 - off); pl = mix(pl, vec3(0.62, 0.57, 0.48), 0.30 * lip); br *= 1.0 - 0.60 * smoothstep(0.026, 0.0, in_edge);
    float crack = smoothstep(0.0017 + 0.6 * px, 0.0005, abs(fbm(q * vec2(1.7, 0.75) + 4.0) - 0.50)) * smoothstep(0.60, 0.74, noise(q * 0.8 + 2.0)); pl *= 1.0 - 0.38 * crack; vec3 t = mix(pl, br, off);
    float smoke = smoothstep(1.9, 0.2, distance(p, vec3(9.9, 3.1, 140.4))) + 0.55 * smoothstep(0.95, 0.15, distance(p.xz, vec2(5.72, 142.51))); t = mix(t, vec3(0.030, 0.026, 0.024), clamp(0.82 * smoke * smoothstep(0.10, 0.75, grime + 0.5 * smoke), 0.0, 0.90));
    col = t; h = 0.010 * (1.0 - off) + 0.004 * off * j + 0.0015 * ga.g; rough = mix(0.86, 0.95, off);
  } else if (kind == ${KIND.gatehouseVista}) {                      // what the small gate keeps: a road that goes straight to where the light is
    vec2 q = vec2(p.z - 142.5, p.y - 0.30); float hor = 0.62; float up_ = (q.y - hor); vec3 t = mix(SKY1, SKY0, smoothstep(0.0, 0.85, up_)); float sun_ = length(vec2(q.x, (q.y - hor - 0.10) * 1.1)); t += SUN_ * (0.95 * exp(-sun_ * sun_ * 34.0) + 0.40 * exp(-sun_ * 3.4)); t += SUN_ * 0.10 * smoothstep(0.45, 0.95, abs(cos(atan(q.x, q.y - hor - 0.10) * 8.0))) * exp(-sun_ * 2.2) * step(0.0, up_);
    float cl = smoothstep(0.52, 0.74, fbm(vec2(q.x * 3.2 + 3.0, q.y * 11.0))); t = mix(t, t * 1.25 + 0.05, cl * step(0.05, up_));
    float hill = hor + 0.050 * sin(q.x * 7.0 + 1.0) + 0.022 * sin(q.x * 19.0); t = mix(t, HILL_ * 1.5, smoothstep(0.004, -0.004, q.y - hill)); if (q.y < hor) { float z_ = 0.16 / (hor - q.y + 0.012); vec3 gr = HILL_ * (0.75 + 0.7 * noise(vec2(q.x * z_ * 9.0, z_ * 6.0))); float rd = abs(q.x) * z_; float road = smoothstep(0.200, 0.190, rd); float slab = min(abs(fract(z_ * 1.6) - 0.5), 0.5); vec3 rc = ROAD_ * (0.80 + 0.30 * step(0.47, slab)) * (0.80 + 0.35 * noise(vec2(q.x * z_ * 22.0, z_ * 14.0))); rc = mix(rc, SUN_ * 1.1, 0.55 * smoothstep(0.05, 0.0, abs(rd - 0.0)) * smoothstep(0.35, 2.2, z_)); t = mix(gr, rc, road); t = mix(t, STONE_ * 0.9, smoothstep(0.022, 0.012, abs(rd - 0.215))); t += SUN_ * 0.55 * smoothstep(0.30, 0.0, hor - q.y) * exp(-rd * 2.6); }
    { float wl = step(abs(q.x - 0.02), 0.155) * step(hor + 0.004, q.y) * step(q.y, hor + 0.040 + 0.010 * step(0.5, fract(q.x * 60.0)) + 0.030 * step(0.80, fract(q.x * 13.0 + 0.25))); t = mix(t, mix(STONE_, SUN_, 0.45) * 0.95, wl); t = mix(t, SUN_ * 1.5, step(length((q - vec2(0.02, hor + 0.012)) * vec2(1.0, 0.7)), 0.011)); }      // the walls of a town at the end of it, its gate standing open
    for (int k = 6; k > 0; k--) { float zc = 0.72 + 0.50 * float(k) * float(k) * 0.42; float foot_ = hor - 0.16 / zc; float v_ = (q.y - foot_) / (0.60 / zc); float cx = abs(q.x) - 0.30 / zc; float cw = (0.062 / zc) * sqrt(max(0.0, sin(3.1416 * clamp(pow(clamp(v_, 0.0, 1.0), 0.55), 0.0, 1.0)))) * (0.88 + 0.24 * noise(q * 60.0)); float cy = smoothstep(0.004, -0.004, abs(cx) - cw) * step(0.0, v_) * step(v_, 1.0); vec3 tc = HILL_ * (0.34 + 0.55 * smoothstep(cw, -cw, cx) + 0.30 * noise(q * vec2(90.0, 40.0))); t = mix(t, mix(tc, SKY1, 0.55 * smoothstep(1.0, 9.0, zc)), cy); }      // cypresses down both sides
    col = vec3(0.0); give = t * mix(0.30, 1.25, uCards.z); rough = 1.0;
  } else if (kind == ${KIND.gatehouseLamp}) {                       // a lamp of the tests: green glass while they pass. The half taken out, a front goes over them, and behind it they are red
    float nv_ = max(dot(n0, -way), 0.0); float red = smoothstep(tone_ - 0.015, tone_ + 0.015, uCards.x); float dip = exp(-pow((tone_ - uCards.y) * 11.0, 2.0)); float fresh = exp(-max(0.0, uCards.x - tone_) * 9.0) * red * step(uCards.x, 1.14); vec3 g = mix(PASS_, FAIL_, red) * (0.72 + 0.56 * fract(tone_ * 311.0)); float live = 0.86 + 0.14 * sin(uTime * (1.1 + 1.3 * fract(tone_ * 71.0)) + tone_ * 90.0);
    float core = pow(nv_, 5.0); give = g * (0.07 + 0.30 * nv_ * nv_ + 0.80 * core) * live * (1.0 - 0.85 * dip) + vec3(1.0, 0.60, 0.4) * fresh * 0.7 * core; give *= LAMPS_; col = g * 0.10; coat = 1.0; rough = 0.08;
  } else if (kind == ${KIND.gatehouseCloth}) {                      // a coat's cloth: fulled wool, a nap that catches at its edges, darker where it folds under
    float nv_ = max(dot(n0, -way), 0.0); float nap = fbm(s * 60.0) * (1.0 - smoothstep(0.002, 0.008, px)); col *= (0.80 + 0.30 * grime) * (0.92 + 0.16 * nap); col *= 0.92 + 0.30 * pow(1.0 - nv_, 2.5); h = 0.0004 * nap; rough = 0.97; coat = 0.0; if (vPaint.a < 0.8) { float hair = noise(vec2(s.x * 34.0, s.y * 210.0) + 3.0) * (1.0 - smoothstep(0.0012, 0.0050, px)); col = mix(vec3(0.030, 0.023, 0.020), col, smoothstep(0.10, 0.62, tone_ + 0.10 * (fbm(s * 9.0) - 0.5))); col *= 0.82 + 0.42 * hair; h = 0.0009 * hair; rough = 0.62; }
  } else if (kind == ${KIND.gatehouseShade}) {                      // a dome of green glass with a flame under it: palest at its foot, its edge dark, a window's shine on its shoulder
    float nv_ = max(dot(n0, -way), 0.0); float low = smoothstep(1.095, 1.010, p.y); give = vPaint.rgb * (0.10 + 0.95 * low * low) * (0.35 + 0.75 * nv_) * (0.97 + 0.03 * sin(uTime * 5.0)); give += vec3(1.0, 0.86, 0.55) * 0.30 * pow(low, 6.0) * nv_; col = vPaint.rgb * 0.35; coat = 1.0; rough = 0.08;
  } else if (kind == ${KIND.gatehousePane}) {                       // a sheet of horn with a lamp behind it
    vec2 q = vec2(vO.x, vO.y); float cl = fbm(vec2(p.x * 5.0, p.y * 7.0)); vec3 t = PANE_ * (0.80 + 0.35 * cl); vec2 m = vec2((p.x - 6.3) / 0.46, (p.y - 1.60) / 0.50); t *= 1.05 - 0.42 * dot(m, m) * 0.5; float warm = exp(-dot(m - vec2(0.0, -0.75), m - vec2(0.0, -0.75)) * 1.4); t *= 0.86 + 0.40 * warm * (0.94 + 0.06 * sin(uTime * 7.0)); give = t * (0.42 + 0.48 * uCards.w); col = vec3(0.02); coat = 0.5;
`;
const INK = {
  day: { FOOT: ['#7a261b', '#33201b', '#cfa25a'], STONE_: '#b5a68a', LIME: '#cfc0a0', SKY: ['#7fb2d6', '#f4dca6'], SUN_: '#ffd27a', HILL_: '#4c6a38', ROAD_: '#c8b58c', PASS_: '#12a050', FAIL_: '#e02414', PANE_: '#e9bd78' },
  night: { FOOT: ['#27555a', '#1d1f2b', '#b98a4a'], STONE_: '#857c90', LIME: '#6f6478', SKY: ['#1b2360', '#a2508c'], SUN_: '#ffb765', HILL_: '#17302f', ROAD_: '#8a7fa6', PASS_: '#10b058', FAIL_: '#f02a18', PANE_: '#eeb060' },
};
function painted(day) {
  const inks = Object.fromEntries(Object.entries(INK[day ? 'day' : 'night']).flatMap(([name, v]) => (Array.isArray(v) ? v.map((css, i) => [name + i, css]) : [[name, v]])));
  const own = pictures(day);
  return { head: own.head, kinds: own.kinds + KINDS, inks: { ...own.inks, ...inks }, words: { ...own.words, MID_: MID.toFixed(3), LAMPS_: day ? '1.00' : '0.95', NIGHTLY: String(!day) } };
}
// The watchman's skin: his few triangles take the way his surface looks, and how deep it lies, from the scan (sets.js has the like for any head). His own here, since his shoulders and his cloak are
// farther out than the picture's blue counts, and what is cut into him, curls, beard and folds, needs a light across it to be seen.
const WATCHMAN = `
  bool bust_ = kind == ${KIND.carved}; vec3 cast_ = n0; float true_ = 0.0;
  if (bust_) {
    float r2_ = max(dot(vO.xz, vO.xz), 1e-5); float turn_ = atan(vO.x, vO.z); float up_ = vO.y / ${BUST.high.toFixed(4)}; vec2 at_ = vec2(fract(0.5 + (turn_ - (${BUST.gaze.toFixed(6)})) / 6.2831853), up_); float off_ = abs(turn_ - (${(BUST.gaze + 0.17).toFixed(6)}));
    vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); vec2 gx = vec2((vO.z * ox.x - vO.x * ox.z) / r2_ / 6.2831853, ox.y / ${BUST.high.toFixed(4)}); vec2 gy = vec2((vO.z * oy.x - vO.x * oy.z) / r2_ / 6.2831853, oy.y / ${BUST.high.toFixed(4)});
    float soft_ = clamp(log2(max(length(gx), length(gy)) * 1536.0) - 0.4, 1.2, 4.0); vec3 m_ = textureLod(uBust, at_, soft_).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_)); cast_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y));
    float near_ = abs(m_.z * 0.16 - min(sqrt(r2_), 0.16)); float jump_ = abs(textureLod(uBust, at_ + vec2(0.0030, 0.0), soft_).b - textureLod(uBust, at_ - vec2(0.0030, 0.0), soft_).b) + abs(textureLod(uBust, at_ + vec2(0.0, 0.0036), soft_).b - textureLod(uBust, at_ - vec2(0.0, 0.0036), soft_).b);
    float low_ = 1.0 - smoothstep(0.52, 0.58, up_); float sure_ = max(smoothstep(0.045, 0.030, abs(up_ - 0.813)) * smoothstep(0.62, 0.50, off_), smoothstep(0.030, 0.018, abs(up_ - 0.710)) * smoothstep(0.42, 0.30, off_)); float wide_ = (1.0 - smoothstep(0.012, 0.024, near_)) * uPhotos;      // sure_: eyes and mouth, which the picture saw from straight before them
    true_ = mix(smoothstep(-0.15, 0.55, dot(cast_, n0)) * (1.0 - smoothstep(0.006, 0.014, near_)) * (1.0 - smoothstep(0.050, 0.120, jump_)), 1.0 - smoothstep(0.012, 0.024, near_), sure_) * (1.0 - 0.85 * low_) * uPhotos;      // jump_: under his nose and at a lock's edge the picture goes from one thing to what is behind it, and says nothing of either. Under his neck the corners' own way holds: his chest is smooth, and the cloak lies in folds behind folds
    vec3 fine_ = normalize(mix(n0, cast_, true_)); vec2 form_ = smoothstep(vec2(0.24), vec2(0.88), 0.5 + 0.5 * vec2(dot(vec3(abs(n0.x), n0.y, abs(n0.z)), vec3(0.355, 0.865, 0.355)), dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)))); col *= mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.y) / mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.x);
    float cloak_ = low_ * smoothstep(0.23, 0.26, up_) * smoothstep(-0.03, 0.05, turn_ - (${BUST.gaze.toFixed(6)}) - 1.05 - 2.1 * (up_ - 0.24)); float crown_ = max(smoothstep(0.855, 0.885, up_), smoothstep(0.90, 1.10, off_) * smoothstep(0.66, 0.70, up_)); float beard_ = smoothstep(0.725, 0.690, up_) * smoothstep(0.605, 0.620, up_) * smoothstep(1.25, 1.0, off_); vec3 rake_ = vec3(0.60, 0.66, 0.45);
    float deep_ = clamp(0.5 + (textureLod(uBust, at_, 2.2).b - textureLod(uBust, at_, 5.6).b) * 0.16 / 0.0150, 0.0, 1.0); deep_ = mix(mix(max(tone_, 0.55), mix(0.45, tone_, 0.6), cloak_), deep_, 0.85 * wide_ * smoothstep(0.585, 0.625, up_)); col *= mix(vec3(1.0), mix(vec3(0.44, 0.40, 0.36), vec3(1.08), smoothstep(0.02, 0.50, deep_)), 0.85 * uPhotos);
    vec2 st_ = vec2(0.0026, 0.0030); float bend_ = textureLod(uBust, at_ + vec2(st_.x, 0.0), soft_).r - textureLod(uBust, at_ - vec2(st_.x, 0.0), soft_).r + textureLod(uBust, at_ + vec2(0.0, st_.y), soft_).g - textureLod(uBust, at_ - vec2(0.0, st_.y), soft_).g;
    col *= 1.0 + clamp(bend_ * (0.90 - 0.30 * low_ + 0.90 * crown_ + 0.60 * beard_), -0.50, 0.12) * wide_; col *= 1.0 + clamp((0.70 + 0.60 * low_ + 0.70 * crown_ + 0.40 * beard_) * (dot(cast_, rake_) - dot(n0, rake_)), -0.50, 0.14 + 0.22 * max(cloak_, 0.6 * crown_)) * true_; col *= 1.0 + 0.26 * dot(n0, rake_) * uPhotos;      // from the fire's side and above: so his curls and folds stand out from him and are not drawn on him
    vec3 q = vO * 9.0; col *= mix(1.0, (0.94 + 0.10 * fbm(q.xy * 3.1 + q.zx * 1.7)) * (1.0 + 0.10 * (1.0 - smoothstep(0.0008, 0.003, px)) * (noise(vO.xy * 420.0 + vO.zz * 310.0) - 0.5) + 0.08 * (fbm(vO.xy * 34.0 + vO.zz * 21.0) - 0.5)) * mix(0.45, 1.0, smoothstep(0.0, 0.040, vO.y)), uPhotos); rough = mix(0.80, NIGHTLY ? 0.56 : 0.50, smoothstep(0.55, 0.92, dot(cast_, n0))); coat *= 0.5;
    if (NIGHTLY) { col *= vec3(1.12, 1.12, 0.92); L3.x *= 1.35; L3.z *= 0.60; } else { col *= vec3(0.96, 0.88, 0.76); L3.x *= 1.8; L3.z *= 0.85; }
  }
`;
const photos = photographed({
  lay: [], pictures: { uPainting: { file: 'town-gate/color.webp', srgb: true }, uBust: { file: 'bearded-man/relief.webp', round: true } }, laid: WATCHMAN, turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
});

// As smithy.js has them. The three: the brazier; the sun down the shaft, or after hours the lamps; the door and the sky.
export const LOOK = {
  day: {
    tint: [['#ff8b40', 1], ['#fff0d4', 1], ['#d0dff2', 1]], gain: [2.0, 2.3, 2.1], leaf: 0.35, deeper: 0.66, pictures: painted(true), photos,
    sources: [{ at: [FIRE[0], 1.05, FIRE[1]], size: 0.28, tint: ['#ff8b40', 1] }, { at: [7.5, 4.4, 142.87], size: 0.7, tint: ['#fff0d4', 1] }, { at: [4.9, 1.3, MID], size: 0.8, tint: ['#d0dff2', 1] }, { at: [9.58, 1.55, 141.62], size: 0.05, tint: ['#ffc070', 1], strength: 0.05 }, { at: [9.58, 1.55, 143.38], size: 0.05, tint: ['#ffc070', 1], strength: 0.05 }],
    ambient: ['#b3a184', 0.11], fire: [FIRE[0], 1.0, FIRE[1], 0], outside: ['#c9dcea', 1.0], louvre: [7.5, 4.4, 142.87, 2.2], lid: 3.4, trodden: DESK, dado: ['#7a261b', 1], band: ['#33201b', 1], tub: DESK, extra: ['#ffd9a0'], shown: 1,
  },
  night: {
    tint: [['#ff7a32', 1], ['#ffb968', 1], ['#7f8cf0', 1]], gain: [2.6, 2.7, 1.8], leaf: 0.30, deeper: 0.42, pictures: painted(false), photos,
    sources: [{ at: [FIRE[0], 1.05, FIRE[1]], size: 0.28, tint: ['#ff7a32', 1] }, { at: [5.72, 3.12, 142.51], size: 0.30, tint: ['#ffb968', 1] }, { at: [4.9, 1.3, MID], size: 0.8, tint: ['#7f8cf0', 1] }, { at: [9.58, 1.55, 141.62], size: 0.05, tint: ['#ffb060', 1], strength: 0.10 }, { at: [9.58, 1.55, 143.38], size: 0.05, tint: ['#ffb060', 1], strength: 0.10 }],
    ambient: ['#6a5a90', 0.09], fire: [FIRE[0], 1.0, FIRE[1], 0], outside: ['#1d2358', 0.8], louvre: [7.5, 4.4, 142.87, 0.5], lid: 3.4, trodden: DESK, dado: ['#1c3a3c', 1], band: ['#b98a4a', 1], tub: DESK, extra: ['#ffc070'], shown: 1,
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b
const even = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const ago = (t, k) => (t > 0 ? Math.exp(-t * k) : 0);

const TRIED = ['Not “shouldn’t.”', 'Not “by default.”', 'Can’t.'];
const KNOBS = [
  ['RIP', 'Takes out the pauses, and nothing else.'],
  ['BURN', 'Burns through Claude’s ceilings on Codex’s quota.'],
  ['ROTATE', 'At a usage ceiling, a fresh account, and on it goes.'],
  ['merge-risk', 'It stops at the rule.'],
  ['scope', 'It stops at the rule.'],
  ['discovery cadence', 'An invalid value fails closed.'],
];
const SLANT = { italic: true };
const STRONG = { weight: 600 };
const INKED = '#33211a';
const RED = '#8c2417';
const SLIDE = 0.176;                                                  // from where a knob's rod rests to the bar
const LIFT = 0.93;                                                    // how far up the grille goes

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE, rig } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const cards = uniforms.uCards.value;
  const V = (a) => new THREE.Vector3(...a);
  const up3 = ([x, y, z]) => [x, y + G, z];

  // ---- what is written ----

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
  const on = (name) => { const [x, y, z, ...a] = spots[name]; return [[x, y + G, z], a.slice(0, 3), a.slice(3, 6)]; };      // gatehouse.py ways()
  const slate = (name, w, h, px, draw = () => {}) => {
    const mesh = paper(ctx, ...on(name), w, h, draw, px);
    group.add(mesh);
    return { mesh, write(fn) { rig.redraw(mesh.material.map, (g, W, H) => { g.clearRect(0, 0, W, H); fn(g, W, H); }); } };
  };
  const GOLD = day ? '#d8ab58' : '#d09a4e';
  // Cut and gilt: a dark edge above each stroke, a light one under it.
  function cut(g, text, x, y) { const c = g.fillStyle; g.fillStyle = 'rgba(0,0,0,0.65)'; g.fillText(text, x, y - 3); g.fillStyle = c; g.fillText(text, x, y); }
  slate('over-gate', 1.68, 0.44, 720, (g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = GOLD;
    ['THE LOOP WANTS TO MERGE.', 'THE GATE WANTS PROOF.', 'THE GATE WINS.'].forEach((line, i) => { fit(g, line, H * (i === 2 ? 0.30 : 0.235), W * 0.94, STRONG); cut(g, line, W / 2, H * [0.27, 0.56, 0.90][i]); });
  });
  slate('over-door', 1.84, 0.38, 640, (g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = GOLD;
    ['MAKE THE GATE REAL. PROVE IT CAN GO RED.', 'ONLY THEN LET IT WIN.'].forEach((line, i) => { fit(g, line, H * 0.30, W * 0.95, STRONG); cut(g, line, W / 2, H * [0.42, 0.82][i]); });
  });
  slate('main', 0.50, 0.18, 1400, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = GOLD; face(g, H * 0.92, STRONG); cut(g, 'main', W / 2, H * 0.72); });
  const board = slate('loop', 1.20, 0.24, 900);
  const sayLoop = (line, less) => board.write((g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = GOLD;
    if (less) { fit(g, line, H * 0.42, W * 0.94, STRONG); g.fillText(line, W / 2, H * 0.47); g.fillStyle = day ? '#b98f58' : '#a98052'; fit(g, less, H * 0.27, W * 0.92, SLANT); g.fillText(less, W / 2, H * 0.84); } else { fit(g, line, H * 0.62, W * 0.92, STRONG); g.fillText(line, W / 2, H * 0.70); }
  });
  const atRest = () => (state.risen ? sayLoop('It may only observe', 'a human-performed merge') : sayLoop('THE LOOP', 'does not get to merge'));
  // The tablet: which half is which. The source's goes with its half.
  const half = (name) => (g, W, H) => {
    g.textAlign = 'center'; g.fillStyle = 'rgba(38,14,8,0.88)'; fit(g, name, H * 0.30, W * 0.86, STRONG); g.fillText(name, W / 2, H * 0.36);
    for (let i = 0; i < 4; i += 1) { g.globalAlpha = 0.55; g.fillRect(W * (0.14 + 0.05 * (i % 2)), H * (0.52 + 0.115 * i), W * (0.62 - 0.13 * ((i * 7) % 3)), H * 0.022); }
    g.globalAlpha = 1;
  };
  const [hc, hu, hv] = on('halves');
  const side = (s) => V(hc).addScaledVector(V(hu), 0.160 * s).toArray();
  group.add(paper(ctx, side(-1), hu, hv, 0.26, 0.23, half('tests'), 1500));
  const source = paper(ctx, side(1), hu, hv, 0.26, 0.23, half('source'), 1500);
  source.position.sub(parts.source.position);
  parts.source.add(source);
  const found = slate('found', 0.41, 0.26, 1900);
  function sayFound(k) {
    found.write((g, W, H) => {
      const title = (text, ink) => { g.textAlign = 'left'; g.fillStyle = ink; fit(g, text, H * 0.135, W * 0.90, STRONG); g.fillText(text, W * 0.05, H * 0.17); g.fillRect(W * 0.05, H * 0.215, W * 0.90, H * 0.007); };
      if (k === 0) {
        title('The gate probe', INKED); face(g, H * 0.116); let y = wrapped(g, 'Revert the source half of a past commit. Do the tests go red?', W * 0.05, H * 0.35, W * 0.90, H * 0.125);
        g.fillStyle = RED; face(g, H * 0.092, SLANT); wrapped(g, 'If they stay green, the gate is hollow.', W * 0.05, y + H * 0.05, W * 0.90, H * 0.115);
      } else if (k % 2) {
        title('rust-yt-extractor', INKED); face(g, H * 0.100); const y = wrapped(g, 'cargo test stayed green when the source half of a commit was reverted.', W * 0.05, H * 0.35, W * 0.90, H * 0.125);
        g.fillStyle = RED; face(g, H * 0.150, STRONG); g.fillText('A hollow gate.', W * 0.05, Math.max(y + H * 0.08, H * 0.88));
      } else {
        title('claude-genealogy', INKED); face(g, H * 0.100); const y = wrapped(g, '194 tests ran; seeded source revert turned the gate red.', W * 0.05, H * 0.35, W * 0.90, H * 0.125);
        g.fillStyle = '#24603a'; fit(g, 'That’s a gate that works.', H * 0.130, W * 0.90, STRONG); g.fillText('That’s a gate that works.', W * 0.05, Math.max(y + H * 0.08, H * 0.86));
      }
    });
  }
  // The six, and why none of them goes further.
  const knobBoard = slate('knobs', 1.18, 1.02, 900);
  function sayKnobs(k) {
    knobBoard.write((g, W, H) => {
      const X = (x) => (x + 0.59) * (W / 1.18);
      const Y = (y) => (0.51 - y) * (H / 1.02);                         // from the board's middle, up
      g.fillStyle = GOLD; g.textAlign = 'center';
      const line = k < 0 ? 'Every one of them stops at that rule.' : KNOBS[k][1];
      fit(g, line, H * 0.066, W * 0.92, SLANT); g.fillText(line, W / 2, Y(0.428));
      KNOBS.forEach(([name], i) => { const y = 0.52 - 0.265 - 0.132 * i; g.textAlign = 'right'; g.fillStyle = i === k ? (day ? '#ffe2a4' : '#ffd690') : '#a67d49'; const two = name.length > 12 ? name.split(' ') : [name]; two.forEach((w, j) => { fit(g, w, H * (two.length > 1 ? 0.052 : 0.060), W * 0.210, STRONG); g.fillText(w, X(-0.310), Y(y - 0.016 + (two.length > 1 ? 0.026 - 0.052 * j : 0))); }); });
      g.textAlign = 'left'; g.fillStyle = GOLD;
      ['No control', 'knob widens', 'that', 'boundary.'].forEach((w, i) => { fit(g, w, H * 0.066, W * 0.265, STRONG); g.fillText(w, X(0.285), Y(0.045 - 0.082 * i)); });
    });
  }
  // The old summary, on the blind; and what is held now, behind it.
  const stale = paper(ctx, ...on('stale'), 0.86, 0.92, (g, W, H) => {
    g.textAlign = 'left'; g.fillStyle = day ? '#6b513a' : '#2c170c'; fit(g, 'PENDING-HUMAN.md', H * 0.085, W * 0.88, STRONG); g.fillText('PENDING-HUMAN.md', W * 0.06, H * 0.14); g.fillRect(W * 0.06, H * 0.17, W * 0.88, H * 0.005);
    g.globalAlpha = 0.85; face(g, H * 0.056, SLANT); g.fillText('state files dated to July 12', W * 0.06, H * 0.245);
    const some = (i) => Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1;
    for (let i = 0; i < 13; i += 1) { g.globalAlpha = 0.72 - 0.034 * i; let x = W * 0.06; if (i % 4 === 0) g.fillRect(x, H * (0.305 + 0.047 * i), W * 0.016, H * 0.014); x += W * 0.05; for (let j = 0; j < 7 && x < W * 0.84; j += 1) { const long = W * (0.05 + 0.09 * some(i * 9 + j)); g.fillRect(x, H * (0.305 + 0.047 * i), long, H * 0.012); x += long + W * 0.022; } }
    g.globalAlpha = 0.40; g.strokeStyle = '#6b3f20'; g.lineWidth = H * 0.012; g.beginPath(); g.arc(W * 0.72, H * 0.76, H * 0.085, 0.3, 6.0); g.stroke();      // somebody put a cup down on it
  }, 800);
  stale.position.sub(parts.blind.position);
  parts.blind.add(stale);
  const live = slate('live', 0.88, 0.96, 900);
  const sayAsk = (answered) => live.write((g, W, H) => {
    g.textAlign = 'left'; g.fillStyle = '#2a140a';
    face(g, H * 0.070, STRONG); g.fillText(answered ? 'starforge answer' : 'starforge pending', W * 0.06, H * 0.13); g.fillRect(W * 0.06, H * 0.16, W * 0.88, H * 0.006);
    face(g, H * 0.056, SLANT); g.fillText('rust-yt-extractor', W * 0.06, H * 0.26);
    face(g, H * 0.060); const y = wrapped(g, 'cargo test stayed green when the source half of a commit was reverted.', W * 0.06, H * 0.35, W * 0.88, H * 0.078);
    g.fillStyle = answered ? '#1d5a31' : '#8a1c10'; face(g, H * 0.074, STRONG); g.fillText(answered ? 'Answered.' : 'Held, waiting for me.', W * 0.06, y + H * 0.05);
    g.fillStyle = '#4a2c18'; face(g, H * 0.048, SLANT); wrapped(g, answered ? 'starforge answer records the answer and wakes the loop.' : 'Read from the asks themselves, every time. A cache of human decisions goes stale the moment you look away.', W * 0.06, H * 0.80, W * 0.88, H * 0.060);
  });
  slate('dead', 0.20, 0.110, 2600, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = INKED; fit(g, 'Dead for three days.', H * 0.30, W * 0.94, STRONG); g.fillText('Dead for three days.', W / 2, H * 0.42); g.fillStyle = RED; fit(g, 'The list said healthy.', H * 0.26, W * 0.90, SLANT); g.fillText('The list said healthy.', W / 2, H * 0.80); });
  // The contract's pages, and the leaf that lies on the right one till it is turned.
  const [bx, by, bz, ...own] = spots.book;
  const [U, N, T] = [own.slice(0, 3), own.slice(3, 6), own.slice(6, 9)].map(V);      // along the page, off it, and toward the reader
  const page = (along, off, draw) => paper(ctx, V([bx, by + G, bz]).addScaledVector(U, along).addScaledVector(N, off).toArray(), U.toArray(), T.clone().negate().toArray(), 0.215, 0.325, draw, 2200);
  const title = (g, W, H, head) => { g.textAlign = 'left'; g.fillStyle = RED; fit(g, head, H * 0.066, W * 0.88, STRONG); g.fillText(head, W * 0.06, H * 0.105); g.fillRect(W * 0.06, H * 0.130, W * 0.88, H * 0.004); g.fillStyle = INKED; };
  const left = page(-0.145, 0.0065, (g, W, H) => { title(g, W, H, 'The contract'); face(g, H * 0.068); const y = wrapped(g, 'Starforge may mutate only run-owned local and remote branches and their pull request metadata.', W * 0.06, H * 0.22, W * 0.88, H * 0.088); g.fillStyle = RED; face(g, H * 0.060, SLANT); wrapped(g, 'The loop does not get to merge.', W * 0.06, y + H * 0.05, W * 0.88, H * 0.076); });
  const right = page(0.145, 0.0072, (g, W, H) => { title(g, W, H, 'It may only observe'); face(g, H * 0.066); const y = wrapped(g, 'a human-performed merge and record that observation.', W * 0.06, H * 0.22, W * 0.88, H * 0.086); g.fillStyle = RED; face(g, H * 0.080, STRONG); wrapped(g, 'No control knob widens that boundary.', W * 0.06, y + H * 0.10, W * 0.88, H * 0.104); });
  const over = page(-0.145, 0.0105, (g, W, H) => {
    title(g, W, H, 'Starforge must never'); face(g, H * 0.052); let y = H * 0.20;
    for (const line of ['update the configured default branch,', 'merge or land a pull request,', 'enable auto-merge,', 'enqueue a pull request into a merge queue,', 'bypass branch protection,', 'or represent a merge as human-approved.']) { g.fillStyle = RED; g.fillRect(W * 0.06, y - H * 0.020, W * 0.018, W * 0.018); g.fillStyle = INKED; y = wrapped(g, line, W * 0.11, y, W * 0.83, H * 0.064) + H * 0.022; }
  });
  group.add(left, right, over);
  const leaf = paper(ctx, [0, 0, 0], U.toArray(), T.clone().negate().toArray(), 0.215, 0.325, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = RED; face(g, H * 0.105, STRONG); g.fillText('The Gate', W / 2, H * 0.30); g.fillText('Wins', W / 2, H * 0.42); g.fillRect(W * 0.32, H * 0.475, W * 0.36, H * 0.005); g.fillStyle = INKED; face(g, H * 0.050, SLANT); wrapped(g, 'This one is about authority.', W * 0.47, H * 0.58, W * 0.80, H * 0.066); }, 2200);
  leaf.position.copy(U.clone().multiplyScalar(0.145).addScaledVector(N, 0.0125));
  parts.page.add(leaf);

  // ---- the lamps of the tests: a hundred and ninety-four, each a drop of glass in a ring ----

  const COUNT = spots.lamps.length / 3;
  const wave = [];                                                    // when each is reached: from the source's side across, not quite in step
  {
    const ids = Object.keys(PAINTS);
    const [glass, metal] = ['gatehouse-lamp', 'bronze'].map((n) => ids.indexOf(n));
    const [P, NN, UV, O, L, I] = [[], [], [], [], [], []];
    const xs = Array.from({ length: COUNT }, (_, i) => spots.lamps[i * 3]);
    const [lo, hi] = [Math.min(...xs), Math.max(...xs)];
    const turnedOn = (cx, cy, cz, profile, seg, id, tone, lit) => profile.forEach(([r, d, nr, nd], j) => {
      const first = P.length / 3;
      for (let k = 0; k < seg; k += 1) {
        const a = (k / seg) * Math.PI * 2;
        P.push(cx + r * Math.cos(a), cy + r * Math.sin(a), cz + d);
        const l = Math.hypot(nr, nd);
        NN.push((nr / l) * Math.cos(a), (nr / l) * Math.sin(a), nd / l);
        UV.push(0, 0); O.push(id, tone, 0, 0); L.push(...lit);
        if (j < profile.length - 1) { const [p, q] = [first + k, first + ((k + 1) % seg)]; I.push(p, q, q + seg, p, q + seg, p + seg); }
      }
    });
    for (let i = 0; i < COUNT; i += 1) {
      const [x, y, z] = spots.lamps.slice(i * 3, i * 3 + 3);
      const tone = 0.02 + 0.96 * Math.min(1, Math.max(0, ((hi - x) / (hi - lo)) * 0.86 + 0.14 * (Math.abs(Math.sin(i * 78.233) * 43758.5) % 1)));
      wave.push(tone);
      turnedOn(x, y + G, z, [[0.0345, 0.002, 1, 0.25], [0.0318, 0.0125, 1, 0.65], [0.0250, 0.0215, 0.85, 1], [0.0135, 0.0275, 0.42, 1], [0.0001, 0.0295, 0, 1]], 16, glass, tone, [0.4, 0.4, 0.3]);
      turnedOn(x, y + G, z, [[0.0338, 0.003, -1, 0.5], [0.0352, 0.0100, -0.3, 1], [0.0395, 0.0100, 0.4, 1], [0.0435, 0.0, 1, 0.4]], 16, metal, 0.5, [0.42, 0.40, 0.36]);
    }
    const g = new THREE.BufferGeometry();
    for (const [name, list, size] of [['position', P, 3], ['normal', NN, 3], ['uv', UV, 2], ['aOwn', O, 4], ['aLight', L, 3]]) g.setAttribute(name, new THREE.Float32BufferAttribute(list, size));
    g.setIndex(I);
    const m = new THREE.Mesh(g, parts.grille.material);
    m.name = 'inside-lamps';
    m.renderOrder = -10.9;
    group.add(m);
  }

  // ---- what is in the air ----

  const [fx, fy, fz] = up3(spots.fire);
  const fire = flames(ctx, [[fx, fy, fz, 0.21, 0.50, 0.1], [fx - 0.10, fy, fz + 0.06, 0.15, 0.36, 0.37], [fx + 0.10, fy, fz - 0.05, 0.15, 0.40, 0.61], [fx + 0.02, fy, fz + 0.11, 0.14, 0.30, 0.83]]);
  const up = sparks(ctx, 26, { size: 0.011, life: 1.7, drift: true, fall: 0 });
  up.uniforms.uAt.value.set(fx, fy + 0.15, fz); up.uniforms.uWay.value.set(0, 0.95, 0); up.uniforms.uSpread.value = 0.20;
  const struck = sparks(ctx, 46, { size: 0.0085, life: 0.5 });
  const dust = sparks(ctx, 60, { size: 0.030, life: 1.1, fall: 0.5, tint: [0.30, 0.25, 0.19] });
  const gold = sparks(ctx, 60, { size: 0.012, life: 5.0, drift: true, fall: 0, tint: [1.0, 0.76, 0.34] });      // what drifts in from the road once it is open
  const [rx, ry, rz] = up3(spots.road);
  gold.uniforms.uAt.value.set(rx - 0.5, ry - 0.3, rz); gold.uniforms.uWay.value.set(-0.22, 0.10, 0); gold.uniforms.uSpread.value = 0.42;
  const beam = shaft(ctx, { corner: [6.86, 3.80 + G, 142.10], u: [1.28, 0, 0], v: [0, 0, 1.55], ...(day ? { way: [-0.167, -0.872, -0.46], long: 4.2, tint: [1.0, 0.92, 0.74], strength: 0.24 } : { way: [0.10, -0.98, -0.12], long: 3.6, tint: [0.36, 0.40, 0.95], strength: 0.05 }) });
  const lit = wicks(ctx, spots.flames, G, 0.060);
  // The dial the needle kicks before: a half round with its marks, over the plain paper of the model.
  const [jx, jy, jz] = up3(spots.jar);
  const [q, face_] = [Math.SQRT1_2, 0.0832];
  group.add(paper(ctx, [jx + q * face_, jy + 0.092, jz - q * face_], [-q, 0, -q], [0, 1, 0], 0.17, 0.085, (g, W, H) => {
    const R = W * 0.47;
    const spoke = (a, from, to) => { g.beginPath(); g.moveTo(W / 2 + Math.cos(a) * R * from, H - Math.sin(a) * R * from); g.lineTo(W / 2 + Math.cos(a) * R * to, H - Math.sin(a) * R * to); g.stroke(); };
    g.fillStyle = day ? '#cfc09a' : '#a5875c'; g.beginPath(); g.arc(W / 2, H, R, Math.PI + 0.06, -0.06); g.closePath(); g.fill();
    g.strokeStyle = INKED; g.lineWidth = W * 0.006; g.beginPath(); g.arc(W / 2, H, R * 0.90, Math.PI + 0.16, -0.16); g.stroke();
    for (let i = 0; i <= 20; i += 1) { g.lineWidth = W * (i % 5 ? 0.004 : 0.008); spoke(0.2 + (i / 20) * (Math.PI - 0.4), i % 5 ? 0.80 : 0.70, 0.90); }
    g.strokeStyle = RED; g.lineWidth = W * 0.026; g.beginPath(); g.arc(W / 2, H, R * 0.62, Math.PI + 0.2, Math.PI + 0.75); g.stroke();
  }, 3200));
  // Who the watchman is, on his pillar, and what is painted beside the gate, on its border: as their museums call them, and no more.
  const label = (at, u, w, h, ink, lines, px) => group.add(paper(ctx, up3(at), u, [0, 1, 0], w, h, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = ink; for (const [text, size, base, o] of lines) { fit(g, text, H * size, W * 0.97, o); g.fillText(text, W / 2, H * base); } }, px));
  label(spots.name, [1, 0, 0], 0.34, 0.126, day ? '#7a2418' : '#4c1512', [['BEARDED MAN', 0.40, 0.42, STRONG], ['a general’s cloak over his left shoulder', 0.30, 0.84, SLANT]], 1600);
  label(spots.town, [0, 0, 1], 0.92, 0.046, day ? '#d8b06a' : '#c79a5c', [['A GATE AND ITS TOWN, FROM BOSCOREALE', 0.80, 0.78, STRONG]], 1500);
  // The bell of glass over the stopped loop: light at its edges, and two windows' worth of shine on its side.
  const jar = new THREE.Mesh(new THREE.LatheGeometry([[0.140, 0.026], [0.142, 0.12], ...Array.from({ length: 15 }, (_, i) => { const a = (i / 14) * (Math.PI / 2 - 0.02); return [0.142 * Math.cos(a), 0.205 + 0.142 * Math.sin(a)]; })].map((p) => new THREE.Vector2(...p)), 72), new THREE.ShaderMaterial({
    uniforms: { uSheen: { value: V(day ? [0.62, 0.70, 0.76] : [0.85, 0.52, 0.34]) } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 vN; varying vec3 vW; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vN = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: 'uniform vec3 uSheen; varying vec3 vN; varying vec3 vW; void main() { vec3 n = normalize(vN); vec3 e = normalize(cameraPosition - vW); float nv = abs(dot(n, e)); vec2 side = normalize(vec2(-e.z, e.x)); float a = dot(normalize(n.xz + 1e-4), side); float streak = smoothstep(0.10, 0.03, abs(a + 0.55)) + 0.5 * smoothstep(0.05, 0.01, abs(a - 0.66)); float k = 0.05 + 0.75 * pow(1.0 - nv, 3.0) + 0.34 * streak * step(abs(n.y), 0.7); gl_FragColor = vec4(uSheen * k * 0.55, k); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }',
  }));
  jar.position.set(...up3(spots.jar));
  jar.renderOrder = 5;
  group.add(jar);
  const air = [fire, up, struck, dust, gold, beam, lit];
  group.add(...air.map((a) => a.mesh));

  // ---- what moves ----

  const home = new Map(Object.values(parts).map((m) => [m, m.position.clone()]));
  const done = (state.done ??= {});
  state.tests ??= 0;                                                  // how often the source has been lifted: odd, a hollow gate; even, one that works
  state.tries ??= 0;
  state.knob ??= -1;
  state.asks ??= 0;                                                   // 0 the blind down, 1 up, 2 answered
  state.risen ??= false;                                              // the small gate; state.open is the room's own door (index.js)
  sayFound(state.tests); sayKnobs(state.knob); sayAsk(state.asks === 2); atRest();
  const now = { tests: -99, loop: -99, bolt: -99, refused: -99, knob: -99, asks: -99, book: -99, said: state.tests, told: true, own: 0, wind: 0, fell: true, hit: true };
  const extra = uniforms.uExtra.value;
  const tint = uniforms.uExtraTint.value;
  const [PASS, FAIL, ROAD, WARN] = ['#2fd080', '#ff3018', '#ffc468', '#ff5030'].map((css) => { const c = rig.color(css, 1); return new THREE.Vector3(c.r, c.g, c.b); });
  const mixed = new THREE.Vector3();
  const boardAt = up3(spots.board);
  const rope = 1.08;                                                  // as long as it was made, from the wheel to the grille
  const axis = V([Math.SQRT1_2, 0, Math.SQRT1_2]);                    // the stopped loop looks across the room from its corner: its needle turns about that
  let clock = 0;

  function tests(t) {
    const k = state.tests;
    const lively = now.tests > 0 && t < 5;
    const before = k > 1 && lively ? 1 - span(t, 0, 0.45) : 0;
    const s = k === 0 ? 0 : lively ? Math.max(before, span(t, 0.6, 1.35)) : 1;
    const m = parts.source;
    m.position.copy(home.get(m)); m.position.y += 0.20 * s; m.position.z += 0.10 * s; m.position.x += 0.05 * s;
    m.rotation.z = -0.24 * s + (s > 0.98 ? 0.012 * Math.sin(clock * 1.1) : 0); m.rotation.x = 0.16 * s;
    const real = k > 0 && k % 2 === 0;
    cards.x = real ? (lively ? 1.15 * even(t, 1.5, 3.3) : 1.15) : before * 1.15 * (k > 0 ? 1 : 0);
    cards.y = !real && k > 0 && lively ? 1.25 * even(t, 1.5, 2.7) - 0.12 : -1;
    if (now.said !== k && t > (real ? 3.2 : 2.6)) { now.said = k; sayFound(k); if (real) state.proved = true; }
    return Math.min(1, cards.x);
  }
  // One try: the catch goes up, the star winds, the grille comes off its sill, the catch drops. how: 1 for one that was asked for, less for its own.
  function attempt(t, how) {
    if (t < 0 || t > 3.0) return { wind: 0, lift: 0, catch_: 0 };
    const strain = span(t, 0.25, 1.75);
    const back = t < 1.80 ? 1 : Math.max(0, 1 - ((t - 1.80) / 0.17) ** 2);
    const rock = t > 1.97 ? 0.05 * Math.exp((1.97 - t) * 5) * Math.sin((t - 1.97) * 26) : 0;
    const shake = t < 1.8 ? 0.012 * Math.sin(t * 47) * strain : 0;
    return { wind: how * (1.15 * strain * back + rock + shake), lift: how * (0.24 * strain * back + Math.max(0, rock) * 0.35), catch_: how * (0.62 * span(t, 0, 0.25) * (t < 1.70 ? 1 : Math.max(0, 1 - (t - 1.70) / 0.09)) - 0.16 * (t > 1.79 ? Math.exp((1.79 - t) * 9) * Math.cos((t - 1.79) * 40) : 0)) };
  }
  function engine(t, dt, time) {
    const asked = clock - now.loop;
    const live_ = now.loop > 0 && asked >= 0 && asked < 3.2;
    let a = { wind: 0, lift: 0, catch_: 0 };
    const tb = clock - now.bolt;
    const up_ = state.risen ? (now.bolt > 0 ? span(tb, 0.9, 3.2) : 1) : now.bolt > 0 && tb < 3 ? 1 - ease(even(tb, 0.0, 0.85) ** 1.8) : 0;
    if (up_ < 0.01) {
      if (live_) a = attempt(asked, 1);
      else { now.own += dt; if (now.own > 8.5) now.own = 0; a = attempt(now.own - 5.4, 0.36); }
    }
    const lift = LIFT * up_ + a.lift;
    parts.grille.position.y = home.get(parts.grille).y + lift;
    parts.hoist.scale.y = Math.max(0.05, (rope - lift) / rope);
    parts.star.rotation.x = home.get(parts.star) ? -(a.wind + 2.6 * up_) : 0;
    parts.catch.rotation.x = a.catch_ + 0.55 * Math.min(1, up_ * 6);
    parts.works.rotation.x = 1.5 * (a.wind + 2.6 * up_);
    if (parts.weight) { parts.weight.position.y = home.get(parts.weight).y - 0.10 * a.wind; parts.weight.rotation.x = 0.03 * Math.sin(time * 1.9); }
    if (parts.beetle) {
      const push = Math.min(1, a.wind);
      parts.beetle.position.copy(home.get(parts.beetle)); parts.beetle.position.y += 0.006 * Math.sin(time * 2.1) + 0.03 * push; parts.beetle.rotation.x = 0.16 * push + 0.04 * Math.sin(time * 31) * (push > 0.05 ? 1 : 0);
      parts.key.position.copy(home.get(parts.key)).add(parts.beetle.position).sub(home.get(parts.beetle)); now.wind += dt * (0.5 + 7 * push); parts.key.rotation.y = -now.wind;
    }
    if (live_ && asked > 1.80 && !now.fell) { now.fell = true; dust.burst([rx - 0.18, G + 0.32, rz], [0, 0.45, 0], 0.7); struck.burst(up3(spots.drops), [0, 1.0, 0], 1.4); sayLoop(TRIED[(state.tries - 1) % 3]); now.told = false; }
    if (!now.told && !live_ && clock - now.loop > 6.5) { now.told = true; atRest(); }
    return up_;
  }
  function bolt() {
    const t = clock - now.bolt;
    const s = state.risen ? (now.bolt > 0 ? span(t, 0, 0.8) : 1) : now.bolt > 0 && t < 3 ? 1 - span(t, 0.8, 1.5) : 0;
    const no = clock - now.refused;
    parts.bolt.position.copy(home.get(parts.bolt));
    parts.bolt.position.z -= 0.85 * s - (now.refused > 0 ? 0.030 * Math.sin(no * 38) * ago(no, 5) : 0);
    parts.bolt.rotation.x = 0; parts.bolt.rotation.z = 0;
    return now.refused > 0 && no < 2.5 ? ago(no, 1.6) : 0;
  }
  function knobs(t) {
    for (let k = 0; k < 6; k += 1) {
      const m = parts['knob' + k];
      const last = k === state.knob;
      const s = state.knob < 0 ? (now.knob > 0 ? 1 - span(t, 0.05 * k, 0.45 + 0.05 * k) : 0) : k < state.knob ? 1 : last ? (now.knob > 0 ? even(t, 0.45, 0.72) ** 2 : 1) : 0;
      const kick = last && now.knob > 0 && t > 0.72 ? 0.022 * Math.exp((0.72 - t) * 7) * Math.abs(Math.sin((t - 0.72) * 19)) : 0;
      m.position.copy(home.get(m)); m.position.x -= SLIDE * s - kick;      // the wall looks north: its right is west
      m.rotation.x = [0.5, -0.4, 1.1, 0.2, -0.9, 0.8][k] + 2.6 * (last && now.knob > 0 ? span(t, 0, 0.45) : s);
    }
    if (state.knob >= 0 && now.knob > 0 && t > 0.72 && !now.hit) { now.hit = true; const p = home.get(parts['knob' + state.knob]); struck.burst([p.x - 0.32, p.y, p.z], [0.3, 0.7, -0.5], 1.2); }
  }
  function asks(t, time) {
    const live_ = now.asks > 0;
    const s = state.asks ? (live_ && state.asks === 1 ? span(t, 0, 1.0) : 1) : live_ ? 1 - span(t, 0, 0.8) : 0;
    const swing = state.asks === 1 && live_ && t > 0.95 ? 0.02 * Math.exp((0.95 - t) * 3) * Math.sin((t - 0.95) * 14) : 0;
    parts.blind.scale.y = Math.max(0.03, 1 - 0.955 * s + swing);
    stale.visible = parts.blind.scale.y > 0.12;
    parts.batten.position.copy(home.get(parts.batten)); parts.batten.position.y += (1.055 * 0.955) * (s - swing);
    cards.w = s * (0.92 + 0.05 * Math.sin(time * 6.3) * Math.sin(time * 2.1));
    parts.bell.rotation.x = state.asks === 2 && live_ && t < 4 ? 0.55 * Math.exp(-t * 1.3) * Math.sin(t * 15) : 0;
  }
  function read(t) {
    const s = done['gatehouse-contract'] ? (now.book > 0 ? span(t, 0.1, 1.5) : 1) : 0;
    const m = parts.page;
    m.quaternion.setFromAxisAngle(T, Math.PI * 0.985 * s); m.position.copy(home.get(m)).addScaledVector(N, 0.004 * Math.sin(Math.PI * s));
    leaf.visible = s < 0.5; over.visible = s > 0.93; left.visible = s < 0.86; right.visible = s > 0.12;
  }

  const it = (id) => plan.things.find((q) => q.id === id);
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      if (id === 'gatehouse-tests' && state.tests) return clock - now.tests < 2.6 ? 'Do the tests go red?' : state.tests % 2 ? 'That gate is hollow. Try another' : 'That one works. Again?';
      if (id === 'gatehouse-loop' && state.risen) return 'It may only observe';
      if (id === 'gatehouse-loop' && state.tries) return ['The gate wins. Let it try again', 'And again', 'The loop wants to merge'][(state.tries - 1) % 3];
      if (id === 'gatehouse-bolt') return state.risen ? 'Let the gate down' : now.refused > 0 && !state.proved ? 'First see the tests go red' : state.proved ? 'Draw the bolt: it answers to a hand' : it(id).work[mode];
      if (id === 'gatehouse-knobs' && state.knob >= 0) return state.knob === 5 ? 'Set them all back' : 'And the next: ' + KNOBS[state.knob + 1][0];
      if (id === 'gatehouse-asks' && state.asks) return state.asks === 1 ? 'Answer it' : 'Let the blind down';
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      if (id === 'gatehouse-tests' && t - now.tests > 2.8) { state.tests += 1; now.tests = t; if (state.tests % 2 === 0) state.proved = true; }
      if (id === 'gatehouse-loop' && !state.risen && t - now.loop > 2.6) { state.tries += 1; now.loop = t; now.fell = false; now.own = 0; }
      if (id === 'gatehouse-bolt' && t - now.bolt > 3.2) {
        if (!state.proved) now.refused = t;
        else { state.risen = !state.risen; now.bolt = t; atRest(); if (!state.risen) dust.burst([rx - 0.18, G + 0.32, rz], [0, 0.4, 0], 0.7); }
      }
      if (id === 'gatehouse-knobs' && t - now.knob > 0.9) { state.knob = state.knob >= 5 ? -1 : state.knob + 1; now.knob = t; now.hit = false; sayKnobs(state.knob); }
      if (id === 'gatehouse-asks' && t - now.asks > 1.1) {
        state.asks = (state.asks + 1) % 3; now.asks = t;
        if (state.asks) sayAsk(state.asks === 2);
        if (state.asks === 2 && !state.risen) { now.loop = t + 1.1; now.fell = false; now.own = 0; state.tries += 1; }
      }
      if (id === 'gatehouse-contract') now.book = t;
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      const flick = 1 + 0.06 * Math.sin(time * 8.7) * Math.sin(time * 3.3 + 1) + 0.04 * Math.sin(time * 16.1 + Math.sin(time * 5));
      glow.x = flick;
      if (!day) glow.y = 1 + 0.025 * Math.sin(time * 6.7 + 2) * Math.sin(time * 2.3);
      fire.uniforms.uUp.value = 0.95 + 0.10 * Math.sin(time * 6);
      const red = tests(t - now.tests);
      const open = engine(t, dt, time);
      const no = bolt();
      knobs(t - now.knob);
      asks(t - now.asks, time);
      read(t - now.book);
      cards.z = open;
      gold.uniforms.uUp.value = 0.9 * open;
      // One light goes to whatever most wants it: a bolt that will not come, the road, or the lamps, which are always there.
      if (no > 0.05) { extra.set(rx - 0.55, ry - 0.02, rz, 0.55 * no); tint.copy(WARN); } else if (open > 0.05) { extra.set(rx - 0.62, ry + 0.05, rz, (day ? 0.30 : 0.42) * open); tint.copy(ROAD); } else { extra.set(...boardAt, day ? 0.085 : 0.15); tint.copy(mixed.copy(PASS).lerp(FAIL, red)); }
      const beat = time % 2.6;
      parts.beat.rotation.set(0, 0, 0);
      parts.beat.rotateOnAxis(axis, -0.75 + 1.25 * (beat < 0.08 ? beat / 0.08 : Math.exp((0.08 - beat) * 5) * Math.cos((beat - 0.08) * 17)));
    },
  };
}
