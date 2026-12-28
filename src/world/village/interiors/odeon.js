// The players' house behind the odeon: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/odeon.py what they look
// like). All of it is from the post "Built for the Remote" and the project it is about, and what is written here is theirs; the plays are this room's own.
//
//   button   one button plays the play the ring is on, and stops it. Where it stopped is kept, for each who watches, so it says how much is left and goes on from
//            there, also after a visitor has been out
//   masks    the next of four is watching: the ring goes to that mask, and the plays it may not see turn their backs
//   cards    the ring goes to the next play it can reach; to a card that has turned its back there is no way
//   pair     the glass is held to the code, asks once, and is put down; the picture says who came in. A code that has grown old is laid anew by itself
//   five     the five old ways are tried one after the other, and nothing comes of any
//   bill     a leaf of the tour turns. From then on it opens the post
import { shaft, sparks } from './air.js';
import { many, paper, wicks } from './many.js';
import { KIND } from './paints.js';
import { photographed } from './sets.js';

const LONG = 204;                                                     // seconds a play lasts
const PLAYS = ['The Ship', 'The Dragon', 'The Fox', 'The Comet', 'The Whale', 'The Lighthouse'];
const TINTS = ['#8fb4e8', '#ffab6a', '#ffbd7a', '#9aa2f0', '#6fe0d2', '#e79ad0'];      // what each lays on the room
const WHO = ['Comedy', 'Tragedy', 'The King', 'The Satyr'];
const MAY = [[0, 1, 2, 3, 4, 5], [0, 1, 3, 4], [2, 4, 5], [0, 2, 3, 5]];               // which plays each may see

// The six plays, painted by the card that draws them: k which, p from -1.6 to 1.6 and -0.9 to 0.9, t its seconds.
const STAGED = `
float h1(vec2 p) { vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float n1(vec2 p) { vec2 i = floor(p); vec2 g = fract(p); g = g * g * (3.0 - 2.0 * g); return mix(mix(h1(i), h1(i + vec2(1, 0)), g.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), g.x), g.y); }
float f1(vec2 p) { return 0.55 * n1(p) + 0.28 * n1(p * 2.1 + 7.0) + 0.17 * n1(p * 4.3 + 3.0); }
float in_(float d) { float w = fwidth(d) + 1e-4; return smoothstep(w, -w, d); }
float ell(vec2 p, vec2 r) { float k = length(p / r); return (k - 1.0) * min(r.x, r.y); }
float bar(vec2 p, vec2 a, vec2 b, float r0, float r1) { vec2 d = b - a; float t = clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0); return length(p - a - d * t) - mix(r0, r1, t); }
float tri(vec2 p, vec2 a, vec2 b, vec2 c) { vec2 e0 = b - a, e1 = c - b, e2 = a - c; vec2 v0 = p - a, v1 = p - b, v2 = p - c; vec2 q0 = v0 - e0 * clamp(dot(v0, e0) / dot(e0, e0), 0.0, 1.0), q1 = v1 - e1 * clamp(dot(v1, e1) / dot(e1, e1), 0.0, 1.0), q2 = v2 - e2 * clamp(dot(v2, e2) / dot(e2, e2), 0.0, 1.0); float s = sign(e0.x * e2.y - e0.y * e2.x); vec2 d = min(min(vec2(dot(q0, q0), s * (v0.x * e0.y - v0.y * e0.x)), vec2(dot(q1, q1), s * (v1.x * e1.y - v1.y * e1.x))), vec2(dot(q2, q2), s * (v2.x * e2.y - v2.y * e2.x))); return -sqrt(d.x) * sign(d.y); }
mat2 turn_(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
float stars(vec2 p, float t) { vec2 g = p * 17.0; vec2 id = floor(g); vec2 c = fract(g) - 0.5; float r = h1(id); vec2 o = vec2(h1(id + 3.0), h1(id + 5.0)) - 0.5; return step(0.86, r) * smoothstep(0.11, 0.0, length(c - o * 0.7)) * (0.55 + 0.45 * sin(t * (1.0 + 3.0 * r) + r * 60.0)); }
vec3 play(int k, vec2 p, float t) {
  vec3 c = vec3(0.0);
  if (k == 0) {                                                       // a ship by moonlight
    c = mix(vec3(0.16, 0.27, 0.46), vec3(0.015, 0.03, 0.11), smoothstep(-0.2, 0.9, p.y)); c += stars(p, t) * vec3(0.8, 0.9, 1.0) * smoothstep(0.1, 0.5, p.y);
    vec2 m = p - vec2(0.86, 0.44); float md = length(m); c += vec3(0.65, 0.72, 0.85) * exp(-md * 3.4) * 0.55; c = mix(c, vec3(1.0, 0.95, 0.80) * (0.86 + 0.18 * f1(m * 9.0)), in_(md - 0.165));
    float cl = smoothstep(0.50, 0.78, f1(vec2(p.x * 1.1 + t * 0.025, p.y * 3.4 + 4.0))) * smoothstep(-0.1, 0.25, p.y); c = mix(c, vec3(0.30, 0.38, 0.54) + 0.30 * exp(-md * 2.2), 0.62 * cl);
    float sx = -0.25 + 0.34 * sin(t * 0.085); vec2 q = (p - vec2(sx, -0.20 + 0.022 * sin(t * 0.9))) * turn_(0.055 * sin(t * 0.75 + 0.6));
    for (int i = 0; i < 5; i++) { float f = float(i);
      if (i == 2) {
        float hull = max(max(abs(q.x + 0.02) - 0.47 - 0.62 * q.y - 0.22 * step(0.0, -q.x) * q.y, -q.y - 0.15), q.y - 0.035 - 0.36 * q.x * q.x); vec3 wood = vec3(0.17, 0.075, 0.045) * (0.8 + 0.5 * step(0.5, fract(q.y * 26.0)));
        c = mix(c, vec3(0.05, 0.03, 0.03), in_(bar(q, vec2(0.02, 0.0), vec2(0.02, 0.76), 0.014, 0.009))); float sail = max(max(abs(q.x - 0.045 - 0.07 * cos(q.y * 3.2 - 1.2)) - 0.275 + 0.10 * (q.y - 0.2), q.y - 0.68), 0.17 - q.y + 0.05 * cos(q.x * 6.0));
        c = mix(c, mix(vec3(0.74, 0.68, 0.55), vec3(0.62, 0.10, 0.08), in_(0.25 - abs(fract((q.x - 0.05 * cos(q.y * 3.2 - 1.2)) * 6.4 + 0.42) - 0.5))) * (0.62 + 0.75 * smoothstep(-0.25, 0.30, q.x)), in_(sail)); c = mix(c, wood, in_(hull)); c = mix(c, vec3(0.80, 0.56, 0.20), in_(abs(q.y - 0.018 - 0.36 * q.x * q.x) - 0.010) * in_(abs(q.x) - 0.46));
        c = mix(c, wood * 1.3, in_(bar(q, vec2(-0.42, 0.07), vec2(-0.57, 0.33), 0.034, 0.012))); for (int j = 0; j < 6; j++) { float x = -0.30 + 0.115 * float(j); c = mix(c, vec3(0.55, 0.38, 0.20), in_(bar(q, vec2(x, -0.035), vec2(x - 0.10 + 0.055 * sin(t * 1.5), -0.24), 0.0055, 0.013))); }
        c = mix(c, vec3(0.72, 0.62, 0.42), in_(bar(q, vec2(0.02, 0.73), vec2(-0.45, 0.10), 0.0022, 0.0022))); c = mix(c, vec3(0.72, 0.62, 0.42), in_(bar(q, vec2(0.02, 0.73), vec2(0.46, 0.09), 0.0022, 0.0022)));
      }
      float y = -0.16 - 0.135 * f + 0.030 * sin(p.x * (7.0 - f) + t * (0.55 + 0.2 * f) + f * 2.0) + 0.016 * sin(p.x * (13.0 - f) - t * 0.8 + f); float w = in_(p.y - y);
      vec3 sea = mix(vec3(0.075, 0.17, 0.29), vec3(0.012, 0.05, 0.11), f / 4.0); float crest = smoothstep(0.045, 0.0, y - p.y); float gl = exp(-pow((p.x - 0.86) / (0.10 + 0.13 * f), 2.0)) * smoothstep(0.42, 0.75, n1(vec2(p.x * 21.0, p.y * 60.0 - t * 1.2)));
      c = mix(c, sea + vec3(0.18, 0.27, 0.34) * crest * 0.7 + vec3(0.75, 0.72, 0.55) * gl, w); }
  } else if (k == 1) {                                                // a dragon before the evening sun
    c = mix(vec3(1.0, 0.50, 0.15), vec3(0.30, 0.07, 0.20), smoothstep(-0.35, 0.95, p.y + 0.12 * p.x)); vec2 m = p - vec2(-0.35, 0.16); float md = length(m); c = mix(c, vec3(1.0, 0.80, 0.42), in_(md - 0.47)); c += vec3(0.7, 0.30, 0.08) * exp(-max(0.0, md - 0.47) * 3.5) * 0.55;
    c = mix(c, vec3(0.62, 0.17, 0.16), 0.55 * smoothstep(0.52, 0.62, f1(vec2(p.x * 0.9 - t * 0.02, p.y * 6.0))));
    for (int i = 0; i < 3; i++) { float f = float(i); float x = p.x * (1.2 + 0.7 * f) + t * (0.010 + 0.022 * f) + f * 9.0; float r = -0.12 - 0.25 * f + 0.34 * f1(vec2(x, f)) + 0.05 * abs(fract(x * 2.3) - 0.5); c = mix(c, mix(vec3(0.52, 0.15, 0.17), vec3(0.075, 0.022, 0.055), f / 2.0) * (0.9 + 0.25 * n1(p * 24.0)), in_(p.y - r)); }
    vec2 o = vec2(0.30 + 0.34 * sin(t * 0.21), 0.20 + 0.10 * sin(t * 0.37)); float beat = sin(t * 2.7); vec2 q = (p - o - vec2(0.0, -0.040 * beat)) / 1.18; float d = 9.0; vec2 last = vec2(0.0);
    for (int i = 1; i < 15; i++) { float f = float(i); vec2 at = vec2(-0.054 * f, 0.060 * sin(t * 1.9 - f * 0.44) * min(1.0, f * 0.15)); float r = f < 4.0 ? mix(0.038, 0.062, f / 4.0) : 0.062 * (1.0 - (f - 4.0) / 11.0); d = min(d, bar(q, last, at, r, r * 0.95)); d = min(d, tri(q, last + vec2(0.012, r * 0.8), at + vec2(-0.006, r * 0.8), at + vec2(-0.020, r + 0.026))); last = at; }
    d = min(d, tri(q, last + vec2(0.02, 0.0), last + vec2(-0.045, 0.050), last + vec2(-0.105, 0.0))); d = min(d, tri(q, last + vec2(0.02, 0.0), last + vec2(-0.045, -0.050), last + vec2(-0.105, 0.0)));
    d = min(d, bar(q, vec2(0.0), vec2(0.085, 0.045), 0.040, 0.030)); d = min(d, bar(q, vec2(0.085, 0.045), vec2(0.165, 0.115), 0.030, 0.026)); d = min(d, bar(q, vec2(0.170, 0.118), vec2(0.275, 0.092), 0.032, 0.016)); d = min(d, bar(q, vec2(0.185, 0.095), vec2(0.265, 0.050), 0.014, 0.008)); d = min(d, bar(q, vec2(0.155, 0.138), vec2(0.070, 0.190), 0.014, 0.001)); d = min(d, bar(q, vec2(0.175, 0.142), vec2(0.105, 0.215), 0.011, 0.001)); d = min(d, bar(q, vec2(-0.10, -0.03), vec2(-0.16, -0.115), 0.022, 0.008)); d = min(d, bar(q, vec2(-0.34, -0.01), vec2(-0.42, -0.095), 0.022, 0.008));
    for (int s = 0; s < 2; s++) { float a = float(s); float b = beat * (1.0 - 0.15 * a); vec2 S = vec2(-0.02 - 0.05 * a, 0.03); vec2 W = vec2(0.06 - 0.07 * a, 0.27 + 0.10 * a + 0.17 * b); vec2 P0 = vec2(-0.30, 0.01); vec2 P1 = vec2(-0.36 - 0.02 * a, 0.12 + 0.07 * a + 0.12 * b); vec2 P2 = vec2(-0.50 - 0.02 * a, 0.26 + 0.09 * a + 0.20 * b); vec2 T = vec2(-0.42, 0.44 + 0.09 * a + 0.26 * b);
      float wing = min(min(tri(q, S, W, P0), tri(q, W, P0, P1)), min(tri(q, W, P1, P2), tri(q, W, P2, T))); wing = max(wing, -min(min(length(q - 0.5 * (P0 + P1) - vec2(-0.052, -0.022)) - 0.060, length(q - 0.5 * (P1 + P2) - vec2(-0.050, -0.030)) - 0.075), length(q - 0.5 * (P2 + T) - vec2(-0.078, 0.004)) - 0.092)); c = mix(c, mix(vec3(0.20, 0.035, 0.05), vec3(0.46, 0.085, 0.060), a) * (0.85 + 0.5 * smoothstep(-0.4, 0.1, q.x)), in_(wing)); float ribs = min(min(bar(q, S, W, 0.017, 0.010), bar(q, W, T, 0.009, 0.002)), min(bar(q, W, P1, 0.006, 0.002), bar(q, W, P2, 0.007, 0.002))); c = mix(c, vec3(0.085, 0.012, 0.028), in_(ribs)); }
    c = mix(c, vec3(0.085, 0.012, 0.028), in_(d)); c = mix(c, vec3(1.0, 0.85, 0.3), in_(length(q - vec2(0.196, 0.124)) - 0.0070)); float puff = smoothstep(4.6, 5.2, mod(t, 7.0)); vec2 g = q - vec2(0.275, 0.070); g.y += 0.16 * g.x; float fl = puff * smoothstep(0.62, 0.0, g.x) * smoothstep(-0.01, 0.03, g.x) * smoothstep(0.020 + 0.23 * g.x, 0.0, abs(g.y + 0.03 * (n1(vec2(g.x * 9.0 - t * 11.0, 1.0)) - 0.5))); c += vec3(1.5, 0.80, 0.20) * fl;
  } else if (k == 2) {                                                // a fox through the birches
    c = mix(vec3(0.95, 0.73, 0.42), vec3(0.34, 0.45, 0.47), smoothstep(-0.3, 0.9, p.y)); c += vec3(0.30, 0.18, 0.05) * exp(-length(p - vec2(0.7, 0.35)) * 1.8); float run = t * 0.55;
    for (int i = 0; i < 4; i++) { float f = float(i); float x = p.x + run * (0.16 + 0.24 * f); float w = 0.62 - 0.05 * f; float id = floor(x / w); float cx = (fract(x / w) - 0.5) * w + (h1(vec2(id, f)) - 0.5) * 0.26; float lean = 0.05 * (h1(vec2(id, f + 4.0)) - 0.5) * p.y; float r = 0.018 + 0.016 * f; vec3 haze = mix(vec3(0.72, 0.64, 0.50), vec3(0.16, 0.12, 0.11), f / 3.0);
      float leaf = smoothstep(0.50, 0.56, f1(vec2(x * 3.1, p.y * 3.1 + f * 5.0)) + 0.32 * (p.y - 0.32)); c = mix(c, mix(vec3(0.86, 0.50, 0.20), vec3(0.42, 0.13, 0.05), f / 3.0) * (0.75 + 0.5 * n1(vec2(x, p.y) * 26.0)), leaf * 0.88);
      float bark = in_(abs(cx - lean) - r); vec3 bk = mix(vec3(0.94, 0.89, 0.80), vec3(0.16, 0.13, 0.12), step(0.72, n1(vec2(cx * 14.0, p.y * 24.0 + id * 7.0)))); c = mix(c, mix(haze, bk * mix(1.0, 0.55, smoothstep(0.0, r, cx)), 0.35 + 0.18 * f), bark);
      if (i < 3) { float g = -0.44 - 0.10 * f + 0.035 * sin(x * 3.0 + f) + 0.03 * f1(vec2(x * 4.0, f)); c = mix(c, mix(vec3(0.76, 0.47, 0.22), vec3(0.30, 0.13, 0.06), f / 2.0) * (0.72 + 0.55 * n1(vec2(x * 40.0, p.y * 60.0))), in_(p.y - g)); } }
    vec2 q = (p - vec2(-0.02 + 0.16 * sin(t * 0.3), -0.27 + 0.045 * abs(sin(t * 4.6)))) * turn_(-0.10 * sin(t * 4.6 + 0.8)) / 1.75; float gait = t * 4.6; vec3 red = vec3(0.86, 0.32, 0.07);
    for (int j = 0; j < 4; j++) { float f = float(j); float hx = f < 2.0 ? 0.145 : -0.155; float a = sin(gait + (f < 2.0 ? 0.0 : 2.4) + mod(f, 2.0) * 0.6); vec2 kn = vec2(hx + 0.085 * a, -0.10); vec2 ft = kn + vec2(0.085 * a - 0.015, -0.085 + 0.045 * max(0.0, cos(gait + f))); c = mix(c, vec3(0.13, 0.055, 0.035), in_(min(bar(q, vec2(hx, -0.02), kn, 0.030, 0.018), bar(q, kn, ft, 0.017, 0.012)))); }
    float tail = min(bar(q, vec2(-0.20, 0.035), vec2(-0.40, 0.055 + 0.045 * sin(gait - 1.0)), 0.028, 0.062), bar(q, vec2(-0.40, 0.055 + 0.045 * sin(gait - 1.0)), vec2(-0.55, 0.045 + 0.07 * sin(gait - 1.6)), 0.060, 0.010)); c = mix(c, mix(red, vec3(0.98, 0.93, 0.84), smoothstep(-0.44, -0.50, q.x)), in_(tail)); float body = min(ell(q - vec2(-0.02, 0.02), vec2(0.235, 0.082)), ell(q - vec2(0.13, 0.030), vec2(0.105, 0.092))); c = mix(c, mix(vec3(0.97, 0.88, 0.75), red * (0.80 + 1.6 * max(0.0, q.y)), smoothstep(-0.055, -0.020, q.y)), in_(body));
    vec2 e = q - vec2(0.255, 0.105); float head_ = min(ell(e, vec2(0.075, 0.060)), tri(e, vec2(0.02, 0.045), vec2(0.155, -0.030), vec2(0.02, -0.050))); head_ = min(head_, min(tri(e, vec2(-0.052, 0.030), vec2(-0.045, 0.130), vec2(0.004, 0.045)), tri(e, vec2(-0.004, 0.040), vec2(0.022, 0.125), vec2(0.042, 0.030)))); c = mix(c, mix(vec3(0.98, 0.93, 0.84), red, smoothstep(-0.030, -0.010, e.y - 0.12 * e.x)), in_(head_)); c = mix(c, vec3(0.05), in_(min(length(e - vec2(0.152, -0.028)) - 0.012, length(e - vec2(0.034, 0.012)) - 0.0085)));
    vec2 lf = vec2(p.x * 5.0 + t * 1.1 + 0.6 * sin(p.y * 3.0 + t), p.y * 5.0 + t * 0.8); vec2 li = floor(lf); vec2 lc = (fract(lf) - 0.5) * turn_(t * (h1(li) - 0.5) * 5.0 + 6.0 * h1(li + 2.0)); c = mix(c, vec3(0.92, 0.42, 0.10), step(0.80, h1(li + 8.0)) * in_(ell(lc, vec2(0.13, 0.055)) / 5.0));
  } else if (k == 3) {                                                // a comet over the town
    c = mix(vec3(0.27, 0.13, 0.40), vec3(0.015, 0.018, 0.085), smoothstep(-0.4, 0.8, p.y)); c += stars(p, t) * vec3(0.95, 0.92, 1.0); c += vec3(0.16, 0.10, 0.30) * smoothstep(0.45, 0.8, f1(vec2(p.x - p.y, p.x + p.y) * 1.3));
    vec2 o = vec2(1.15 - mod(t * 0.021 + 0.30, 2.5), 0.30 + 0.24 * sin(mod(t * 0.021 + 0.30, 2.5) * 1.25)); vec2 dir = normalize(vec2(1.0, 0.34)); vec2 q = p - o; float al = dot(q, dir); float ac = dot(q, vec2(-dir.y, dir.x)); float w = 0.022 + 0.13 * max(0.0, al); float tl = smoothstep(-0.02, 0.02, al) * exp(-max(0.0, al) * 1.5) * exp(-ac * ac / (w * w)); tl *= 0.72 + 0.5 * n1(vec2(al * 6.0 - t * 1.6, ac / w * 3.0)); c += vec3(0.55, 0.78, 1.0) * tl * 1.0 + vec3(1.0, 0.92, 0.72) * exp(-dot(q, q) * 520.0) * 1.8 + vec3(0.7, 0.8, 1.0) * exp(-dot(q, q) * 42.0) * 0.7;
    for (int i = 0; i < 3; i++) { float f = float(i); float x = p.x * (1.0 - 0.16 * f) * 5.2 + f * 13.7; float id = floor(x); float u = fract(x) - 0.5; float hh = h1(vec2(id, f)); float top = -0.30 - 0.19 * f + 0.23 * hh; float roof = hh > 0.72 ? 0.10 * sqrt(max(0.0, 1.0 - 4.0 * u * u)) : hh > 0.30 ? 0.085 * (1.0 - 2.0 * abs(u)) : 0.0; float b = in_(p.y - top - roof); vec3 wall = mix(vec3(0.125, 0.085, 0.22), vec3(0.022, 0.016, 0.055), f / 2.0); wall += vec3(0.10, 0.11, 0.18) * smoothstep(0.03, 0.0, top + roof - p.y);
      vec2 g = vec2(u * 4.0, (p.y - top) * 15.0); vec2 gi = floor(g); vec2 gc = fract(g) - 0.5; float on = step(0.56, h1(gi + id * 3.0 + f * 11.0)) * step(p.y, top - 0.035); wall += on * vec3(1.0, 0.62, 0.22) * (0.75 + 0.35 * sin(t * 1.4 + 40.0 * h1(gi + id))) * smoothstep(0.30, 0.22, abs(gc.x)) * smoothstep(0.36, 0.28, abs(gc.y)); c = mix(c, wall, b); }
  } else if (k == 4) {                                                // a whale
    c = mix(vec3(0.005, 0.045, 0.10), vec3(0.06, 0.44, 0.50), smoothstep(-0.95, 1.0, p.y)); float ry = 0.0; for (int i = 0; i < 3; i++) { float f = float(i); ry += pow(max(0.0, sin((p.x + 0.42 * p.y) * (3.1 + 1.7 * f) + f * 2.1 + 0.20 * t * (f - 0.8))), 5.0); } c += vec3(0.18, 0.40, 0.36) * ry * 0.34 * smoothstep(-0.55, 1.0, p.y);
    c += vec3(0.35, 0.65, 0.60) * smoothstep(0.80, 0.92, p.y + 0.05 * sin(p.x * 9.0 + t)) * 0.6; for (int j = 0; j < 7; j++) { float f = float(j); vec2 a = vec2(1.9 - mod(t * 0.17 + f * 0.13, 3.8), 0.36 + 0.10 * sin(f * 2.4) + 0.03 * sin(t * 2.0 + f)); vec2 g = p - a; c = mix(c, vec3(0.62, 0.86, 0.80), 0.8 * in_(min(ell(g, vec2(0.040, 0.014)), tri(g, vec2(0.030, 0.0), vec2(0.062, 0.020), vec2(0.062, -0.020))))); }
    vec2 o = vec2(-0.10 + 0.30 * sin(t * 0.12), -0.08 + 0.09 * sin(t * 0.33)); vec2 q = (p - o) * turn_(0.07 * cos(t * 0.33)); float sw = sin(t * 0.95); q.y -= 0.10 * sw * smoothstep(0.1, 0.85, q.x) * q.x; float back = ell(q - vec2(-0.12, 0.0), vec2(0.60, 0.235)); float stem = bar(q, vec2(0.22, 0.02), vec2(0.80, 0.075), 0.165, 0.030); float d = min(back, stem); d = min(d, min(tri(q, vec2(0.76, 0.09), vec2(1.03, 0.27 + 0.05 * sw), vec2(0.90, 0.07)), tri(q, vec2(0.76, 0.06), vec2(1.05, -0.06 + 0.05 * sw), vec2(0.90, 0.09)))); vec3 hide = mix(vec3(0.050, 0.115, 0.185), vec3(0.16, 0.36, 0.43), smoothstep(-0.12, 0.26, q.y + 0.03 * f1(q * 9.0)));
    float groove = smoothstep(0.35, 0.65, abs(fract((q.y + 0.10 * q.x * q.x) * 24.0) - 0.5) * 2.0); float belly = smoothstep(-0.045, -0.085, q.y - 0.10 * (q.x + 0.12)) * smoothstep(0.34, 0.10, q.x); hide = mix(hide, vec3(0.70, 0.80, 0.77) * (0.55 + 0.35 * groove), belly * 0.85); hide += 0.12 * ry * smoothstep(0.0, 0.2, q.y); c = mix(c, hide, in_(d)); c = mix(c, vec3(0.035, 0.09, 0.14), in_(tri(q, vec2(-0.24, -0.10), vec2(0.02, -0.12), vec2(0.13 + 0.05 * sw, -0.40 + 0.08 * sw)))); c = mix(c, vec3(0.02), in_(length(q - vec2(-0.47, -0.030)) - 0.020)); c = mix(c, vec3(0.9), in_(length(q - vec2(-0.475, -0.024)) - 0.006)); c = mix(c, vec3(0.03, 0.07, 0.11), in_(abs(q.y + 0.075 + 0.16 * (q.x + 0.62) * (q.x + 0.62)) - 0.0035) * step(-0.70, q.x) * step(q.x, -0.42));
    for (int j = 0; j < 9; j++) { float f = float(j); float a = fract(t * 0.13 + f * 0.137); vec2 g = p - vec2(o.x - 0.62 + 0.10 * sin(f * 5.0 + t) + 0.05 * f - 0.18, -0.12 + 1.15 * a); float r = 0.008 + 0.014 * h1(vec2(f, 2.0)); c += vec3(0.5, 0.75, 0.72) * (in_(abs(length(g) - r) - 0.002) + 0.12 * in_(length(g) - r)) * (1.0 - a); }
  } else {                                                            // a lighthouse
    c = mix(vec3(0.92, 0.44, 0.34), vec3(0.10, 0.09, 0.27), smoothstep(-0.35, 0.75, p.y)); c = mix(c, vec3(0.42, 0.18, 0.34), 0.6 * smoothstep(0.50, 0.66, f1(vec2(p.x * 1.2 + t * 0.02, p.y * 5.0)))); c += stars(p, t) * smoothstep(0.25, 0.7, p.y); vec2 lamp_ = vec2(-0.62, 0.435); vec2 q = p - lamp_; float a = t * 0.75; float look = cos(a); float side = sin(a); float ax = q.x * side; float beam_ = step(0.0, ax) * exp(-pow(q.y / (0.018 + 0.19 * abs(q.x)), 2.0)) * exp(-abs(q.x) * 0.55) * abs(side);
    c += vec3(1.0, 0.82, 0.48) * beam_ * 0.62; float isle = in_(p.y + 0.30 - 0.23 * exp(-pow((p.x + 0.64) / 0.46, 2.0)) - 0.05 * f1(p * 7.0)); c = mix(c, vec3(0.10, 0.055, 0.11) * (0.7 + 0.9 * f1(p * 13.0)), isle); float half_ = 0.082 - 0.040 * (p.y + 0.12); float tower = max(abs(q.x) - half_, max(p.y - 0.365, -0.14 - p.y)); float ring_ = step(0.5, fract((p.y + 0.12) * 4.15)); c = mix(c, mix(vec3(0.93, 0.86, 0.76), vec3(0.68, 0.13, 0.12), ring_) * mix(1.05, 0.42, smoothstep(-half_, half_, q.x)), in_(tower));
    c = mix(c, vec3(0.09, 0.06, 0.09), in_(min(max(abs(q.x) - 0.105, abs(p.y - 0.372) - 0.013), min(tri(q, vec2(-0.082, 0.062), vec2(0.0, 0.140), vec2(0.082, 0.062)), max(abs(abs(q.x) - 0.057) - 0.004, abs(q.y) - 0.065))))); c = mix(c, vec3(1.0, 0.88, 0.55), in_(max(abs(q.x) - 0.053, abs(q.y) - 0.058)) * (0.62 + 0.38 * max(0.0, look))); c += vec3(1.0, 0.80, 0.42) * (exp(-dot(q, q) * 24.0) * (0.30 + 1.1 * pow(max(0.0, look), 6.0)));
    for (int i = 0; i < 4; i++) { float f = float(i); float y = -0.27 - 0.15 * f + 0.026 * sin(p.x * (8.0 - f) + t * (0.6 + 0.2 * f) + f) + 0.013 * sin(p.x * 17.0 - t); vec3 sea = mix(vec3(0.44, 0.21, 0.31), vec3(0.055, 0.045, 0.14), f / 3.0); c = mix(c, sea + vec3(0.9, 0.55, 0.36) * smoothstep(0.03, 0.0, y - p.y) * 0.40 + vec3(1.0, 0.8, 0.5) * exp(-pow((p.x + 0.62) / 0.11, 2.0)) * smoothstep(0.5, 0.8, n1(vec2(p.x * 24.0, p.y * 70.0 - t))) * 0.55, in_(p.y - y)); }
    for (int j = 0; j < 3; j++) { float f = float(j); vec2 g = p - vec2(0.55 + 0.32 * f + 0.12 * sin(t * 0.2 + f), 0.30 + 0.12 * sin(f * 3.0 + t * 0.3)); float fl = 0.035 * sin(t * 3.2 + f * 2.0); c = mix(c, vec3(0.94, 0.90, 0.86), in_(min(bar(g, vec2(0.0), vec2(-0.062, 0.022 + fl), 0.007, 0.002), bar(g, vec2(0.0), vec2(0.062, 0.022 + fl), 0.007, 0.002)))); }
  }
  return max(c, vec3(0.0));
}`;
const OUT = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';

const KINDS = `
  } else if (kind == ${KIND.odeonwall}) {                            // painted: a foot like cut stone, a wave of gilt over it, then thin panels and garlands, or after hours a net of gold on green
    float y = p.y; float u = an.x > an.z ? p.z : p.x + 3.17; float worn_ = fbm(s * 1.3 + 3.0); float fine_ = fbm(s * 7.0 + 9.0); vec3 t; float gilt_ = 0.0; float kept_ = 0.0; bool hung_ = uPhotos > 0.5 && an.x > an.z && p.x < 34.0 && p.z > 13.71 && p.z < 16.89 && y > 1.115;      // hung_: where the old painting and the two poets have the west wall to themselves
    if (ODAY > 0.5) {
      t = col * (0.90 + 0.22 * worn_); vec2 q = vec2((fract(u / 1.06) - 0.5) * 1.06, y - 1.86); vec2 b = abs(q) - vec2(0.42, 0.62); float bd = max(b.x, b.y);
      t = mix(t, vec3(0.46, 0.045, 0.030), 0.88 * (1.0 - smoothstep(0.006, 0.008 + px, abs(bd)))); t = mix(t, vec3(0.045, 0.16, 0.085), 0.8 * (1.0 - smoothstep(0.0022, 0.0036 + px, abs(bd + 0.036))));
      float e = 0.53 - abs(q.x); float sx = q.x > 0.0 ? -e : e; float stem = 1.0 - smoothstep(0.0028, 0.0042 + px, abs(sx + 0.010 * sin(y * 21.0))); float ly = fract(y / 0.105) - 0.5; float sd = mod(floor(y / 0.105), 2.0) * 2.0 - 1.0; vec2 lf = vec2(sx * sd - 0.034 - 0.02 * ly, ly * 0.105 - 0.4 * (sx * sd - 0.02)); float leaf_ = smoothstep(0.002 + px, -px, length(lf * vec2(1.0, 2.6)) - 0.024); t = mix(t, vec3(0.055, 0.17, 0.075) * (0.8 + 0.5 * fine_), max(stem, leaf_) * step(1.113, y) * 0.9);
      float which_ = hash(vec2(floor(u / 1.06) * 3.1 + 2.0, an.x > an.z ? step(35.0, p.x) + 1.0 : 5.0)); float lean_ = 0.055 * (which_ - 0.5) * (1.0 - pow(q.x / 0.42, 2.0)) * q.x / 0.42; float sag = 0.56 - (0.105 + 0.085 * which_) * (1.0 - pow(q.x / 0.42, 2.0)) + lean_; float fat = 0.55 + 0.75 * (1.0 - pow(min(1.0, abs(q.x) / 0.42), 2.0)); float dy = q.y - sag;      // a garland: leaves in pairs along it, a red berry between some, a ribbon at each end
      for (int i = 0; i < 3; i++) { float gx = (q.x + 0.011 * float(i)) / 0.033; float gi = floor(gx); float sd2 = mod(gi + float(i), 2.0) * 2.0 - 1.0; vec2 lq = vec2((fract(gx) - 0.5) * 0.033, dy - sd2 * 0.0095 * fat); float la = sd2 * 0.62 + 0.35 * (hash(vec2(gi, float(i))) - 0.5); lq = mat2(cos(la), -sin(la), sin(la), cos(la)) * lq; float lm = smoothstep(px, -px, length(lq * vec2(1.0, 2.5)) - 0.0185 * fat) * step(abs(q.x), 0.42); t = mix(t, vec3(0.050, 0.165, 0.070) * (0.60 + 0.85 * hash(vec2(gi, float(i) + 3.0))) * (0.8 + 0.4 * step(0.0, lq.y)), lm * 0.94); }
      vec2 bq = vec2((fract(q.x / 0.099) - 0.5) * 0.099, dy + 0.004); t = mix(t, which_ > 0.62 ? vec3(0.66, 0.43, 0.10) : vec3(0.56, 0.060, 0.035), smoothstep(px, -px, length(bq) - 0.0085 * fat * (0.75 + 0.5 * hash(vec2(floor(q.x / 0.099), which_)))) * step(abs(q.x), 0.40) * 0.95); vec2 rq = vec2(abs(abs(q.x) - 0.42) - 0.006 - 0.05 * max(0.0, 0.56 - q.y) , q.y - 0.50); t = mix(t, vec3(0.46, 0.045, 0.030), smoothstep(px, -px, max(rq.x - 0.006, abs(rq.y) - 0.075)) * 0.9);
      if (hung_) t = col * (0.90 + 0.22 * worn_);
    } else {
      t = col * (0.72 + 0.50 * worn_); vec2 g = vec2(u / 0.235, y / 0.36); float net = cos(g.x * 3.14159) + cos(g.y * 3.14159); float ln = 1.0 - smoothstep(0.030, 0.050 + px * 9.0, abs(net)); vec2 id = floor((g + 1.0) * 0.5); vec2 c = vec2(mod(g.x + 1.0, 2.0) - 1.0, mod(g.y + 1.0, 2.0) - 1.0); vec2 c2 = vec2(mod(g.x, 2.0) - 1.0, mod(g.y, 2.0) - 1.0); vec2 cc = net > 0.0 ? c : c2; cc *= vec2(0.235, 0.36); float ang = atan(cc.y, cc.x); float rr = length(cc); float bud = smoothstep(0.002 + px, -px, rr - 0.052 * (0.45 + 0.55 * abs(cos(ang * 2.0)))) - 0.8 * smoothstep(0.002 + px, -px, rr - 0.012);
      gilt_ = clamp(max(ln, bud), 0.0, 1.0) * (0.55 + 0.45 * smoothstep(0.35, 0.6, worn_)) * step(1.13, y); t = mix(t, vec3(0.62, 0.38, 0.12), 0.85 * gilt_);
    }
    vec3 stone_ = ODAY > 0.5 ? vec3(0.235, 0.036, 0.026) : vec3(0.024, 0.040, 0.050); float vat = abs(fbm(s * 2.2 + 2.0 * worn_) - 0.48); float vfine = abs(fbm(s * 4.6 + 2.6 * worn_ + 11.0) - 0.5); float vein = 0.90 * (1.0 - smoothstep(0.002, 0.0085 + px, vat)) + 0.22 * (1.0 - smoothstep(0.0, 0.045, vat)) + 0.30 * (1.0 - smoothstep(0.001, 0.007 + px, vfine)) * smoothstep(0.45, 0.60, worn_); stone_ = stone_ * (0.72 + 0.60 * worn_) + vein * (ODAY > 0.5 ? vec3(0.12, 0.045, 0.035) : vec3(0.03, 0.065, 0.065));
    vec2 dq = vec2((fract(u / 1.06) - 0.5) * 1.06, y - 0.56); vec2 db = abs(dq) - vec2(0.45, 0.30); float dd = max(db.x, db.y); float dl = 1.0 - smoothstep(0.0040, 0.0060 + px, abs(dd)); float foot_ = smoothstep(1.002, 0.998, y); t = mix(t, mix(stone_, vec3(0.60, 0.37, 0.12), dl * 0.85), foot_); gilt_ = mix(gilt_, dl * 0.85, foot_);
    float by = (y - 1.0) / 0.115; if (by > 0.0 && by < 1.0) { vec3 gr = ODAY > 0.5 ? vec3(0.030, 0.026, 0.026) : vec3(0.075, 0.014, 0.022); float cu = fract(u / 0.15); vec2 w = vec2((cu - 0.5) * 0.15, (by - 0.42) * 0.115); float r = length(w); float an2 = atan(w.y, w.x); float sp = max(abs(r - 0.010 - 0.0062 * (an2 + 3.1416)) - 0.0042, r - 0.0535);
      sp = min(sp, length(w - vec2(-0.0070, 0.0015)) - 0.0088);      // and a bud where it ends
      #define LIMB(a, b) (length(w - (a) - ((b) - (a)) * clamp(dot(w - (a), (b) - (a)) / dot((b) - (a), (b) - (a)), 0.0, 1.0)) - 0.0046)
      sp = min(sp, min(min(LIMB(vec2(-0.0490, 0.0010), vec2(-0.0560, -0.0200)), LIMB(vec2(-0.0560, -0.0200), vec2(-0.0790, -0.0385))), min(LIMB(vec2(0.1010, 0.0010), vec2(0.0940, -0.0200)), LIMB(vec2(0.0940, -0.0200), vec2(0.0710, -0.0385))))); float wave = smoothstep(px, -px, min(sp, abs(w.y + 0.0405) - 0.0045)); float rim = step(by, 0.055) + step(0.945, by); gilt_ = clamp(wave + rim, 0.0, 1.0) * 0.9; t = mix(gr, vec3(0.64, 0.40, 0.13), gilt_); }
    float lost_ = fbm(s * 1.25 + 27.0) + 0.045 * (fine_ - 0.5) + 0.022 * (noise(s * 41.0) - 0.5); if (hung_) lost_ -= 0.12 * smoothstep(15.30, 15.45, p.z) * smoothstep(16.89, 16.55, p.z); float off = smoothstep(0.758, 0.758 + max(fwidth(lost_), 0.002), lost_) * step(1.2, y); vec3 bare_ = mix(vec3(0.33, 0.25, 0.17), vec3(0.24, 0.115, 0.070), smoothstep(0.786, 0.800, lost_)) * (0.62 + 0.62 * fine_); bare_ *= 1.0 - 0.55 * smoothstep(0.774, 0.758, lost_); t = mix(t * (1.0 + 0.25 * smoothstep(0.746, 0.758, lost_)), bare_ * (ODAY > 0.5 ? 1.0 : 0.62), off); gilt_ *= 1.0 - off;
    if (hung_) {                                                        // a piece of an older wall let into this one: a woman with a kithara and a girl behind her chair (SOURCES.md); and behind the poets a plain ground, round-headed as the masks' places are
      vec2 w = vec2(15.36 - p.z, y - 1.21); vec2 big = vec2(1.49, 1.54); vec2 in2 = min(w, big - w); float to_ = min(in2.x, in2.y); float e = to_ - 0.007 + 0.030 * (fbm(s * 4.3 + 6.0) - 0.45) + 0.012 * (noise(s * 21.0) - 0.5) + 0.004 * (noise(s * 67.0) - 0.5); float jw = 0.001 + 0.019 * smoothstep(0.42, 0.95, noise(s * 6.0 + 2.0)); vec3 dark_ = ODAY > 0.5 ? vec3(0.030, 0.026, 0.026) : vec3(0.075, 0.014, 0.022); vec3 gold_ = vec3(0.64, 0.40, 0.13);
      vec2 c = vec2(p.z - 15.79, y - 1.56); float d = (c.y < 0.0 ? abs(c.x) : length(c)) - 0.235; float both_ = min(-0.056 - to_, d); float near_ = smoothstep(0.070 + px, 0.070 - px, both_);      // one ruled line round the two of them: the wall's own pattern ends at it
      if (ODAY < 0.5) { t = mix(t, col * (0.72 + 0.50 * worn_), near_); gilt_ *= 1.0 - near_; float round_ = smoothstep(0.0042 + px, 0.0028, abs(both_ - 0.066)) * step(1.118, y); t = mix(t, gold_, round_ * 0.8); gilt_ = max(gilt_, round_ * 0.6); }
      else { t = mix(t, vec3(0.46, 0.045, 0.030), 0.88 * smoothstep(0.0080 + px, 0.0060, abs(both_ - 0.062)) * step(1.118, y)); }
      float band_ = smoothstep(-0.056 - px, -0.056 + px, to_); t = mix(t, dark_ * (0.8 + 0.4 * worn_), band_); float li = band_ * smoothstep(0.0035 + px, 0.0025, abs(to_ + 0.040)); t = mix(t, gold_, li * 0.9); gilt_ = mix(gilt_, li * 0.9, band_);
      t = mix(t, mix(vec3(0.30, 0.235, 0.16), vec3(0.46, 0.39, 0.29), noise(s * 13.0)) * (ODAY > 0.5 ? 1.0 : 0.5) * (0.50 + 0.6 * noise(s * 90.0)), smoothstep(-jw - px, -jw + 0.001, e)); t *= 1.0 - 0.45 * smoothstep(0.0030 + px, 0.0006, abs(e + jw));
      vec3 old_ = texture2D(uPainting, w / big).rgb; kept_ = smoothstep(-0.001 - px * 0.5, 0.001 + px * 0.5, e); if (ODAY < 0.5) L3.y = mix(L3.y, L3.y / (1.0 + 0.55 * L3.y), band_);      // the lantern stands close by it with its own flame: what would burn the colour out of it is held back
      t = mix(t, pow(old_, vec3(1.32)) * (ODAY > 0.5 ? 1.02 : 0.86), kept_); t *= 1.0 - 0.30 * smoothstep(0.0030 + px, 0.0004, abs(e)); off *= 1.0 - band_;
      float in_ = smoothstep(px, -px, d); t = mix(t, (ODAY > 0.5 ? vec3(0.016, 0.098, 0.058) : vec3(0.150, 0.016, 0.026)) * (0.74 + 0.50 * fbm(s * 4.0 + 9.0)), in_); float rim_ = smoothstep(0.0045 + px, 0.0030, abs(d + 0.020)) + smoothstep(0.0080 + px, 0.0065, abs(d)); gilt_ = mix(gilt_, 0.0, in_); t = mix(t, gold_, min(rim_, 1.0) * 0.9); gilt_ = max(gilt_, min(rim_, 1.0) * (ODAY > 0.5 ? 0.9 : 0.55)); off *= 1.0 - in_;
    }
    t *= 1.0 + 0.35 * ga.g; t = mix(t, t * vec3(0.55, 0.50, 0.46), smoothstep(0.40, 0.0, y + 0.2 * worn_)); col = t; metal = 0.75 * gilt_; rough = mix(mix(rough, 0.34, foot_), 0.34, gilt_); coat = 0.55 * foot_; h = 0.0012 * gilt_ + 0.0016 * ga.g - 0.003 * off; if (kept_ > 0.0) { rough = mix(rough, 0.92, kept_); h = mix(h, 0.0016 * ga.g + 0.0010 * dot(t, vec3(0.33)), kept_); }
  } else if (kind == ${KIND.odeonfloor}) {                           // boards laid in squares, each turned to its neighbour, a dark strip between; waxed, and dull where they are walked on
    float cell = 0.52; vec2 g = (s + vec2(0.07, 0.05)) / cell; vec2 id = floor(g); vec2 c = fract(g) - 0.5; float odd = mod(id.x + id.y, 2.0); vec2 q = odd > 0.5 ? c.yx : c; float rim_ = (0.5 - max(abs(c.x), abs(c.y))) * cell; float n5 = 5.0; float kf = (q.y / 0.92 + 0.5) * n5; float kk = floor(kf); float f_ = fract(kf); float tone = hash(id * 3.7 + kk * 1.9 + odd); float gap = min(f_, 1.0 - f_) * 0.92 * cell / n5; float inner = smoothstep(0.022 - 0.7 * px, 0.022 + 0.7 * px, rim_); gap = min(mix(rim_, gap, inner), max(abs(rim_ - 0.022), 0.0012 * (1.0 - smoothstep(0.0, 0.004, px)) + 0.6 * px));
    float gr = noise(vec2(q.x * 3.0 + tone * 50.0, q.y * cell * 74.0 + 1.3 * noise(vec2(q.x * 5.0, tone * 30.0 + q.y * 9.0)))); float gf = (noise(vec2(q.x * 11.0, q.y * cell * 260.0) + tone * 9.0) - 0.5) * (1.0 - smoothstep(0.001, 0.005, px)); vec3 w = col * (0.66 + 0.52 * tone) * (0.80 + 0.34 * gr + 0.22 * gf) * mix(vec3(1.0), vec3(1.10, 0.86, 0.68), hash(id + kk * 5.1)); w = mix(col * vec3(0.26, 0.20, 0.17), w, inner);
    float j = smoothstep(0.0004, 0.0018 + px, gap); float tread = smoothstep(1.1, 0.2, abs(s.x - 35.2)) * smoothstep(11.8, 14.5, s.y); tread = max(tread, smoothstep(0.9, 0.2, abs(s.x - 36.55)) * 0.7); tread *= 0.5 + 0.7 * grime;
    #define OVAL(a, b, r) (1.0 - 0.62 * smoothstep(r + 0.16, r - 0.05, length(s - vec2(a, b))))
    vec2 cb = abs(s - vec2(34.66, 11.75)) - vec2(0.96, 0.44); float under = 1.0 - 0.72 * smoothstep(0.16, -0.12, max(cb.x, cb.y)); under *= OVAL(36.03, 11.50, 0.17) * OVAL(33.42, 14.10, 0.20) * OVAL(33.22, 14.63, 0.15) * OVAL(33.30, 9.75, 0.18) * OVAL(36.80, 16.70, 0.19); vec2 tb = abs(s - vec2(33.13, 17.11)) - vec2(0.17, 0.40); vec2 hb = abs(s - vec2(33.105, 15.79)) - vec2(0.165); under *= 1.0 - 0.55 * smoothstep(0.13, -0.04, max(hb.x, hb.y)); under *= 1.0 - 0.3 * smoothstep(0.12, -0.05, max(tb.x, tb.y));
    col = mix(vec3(0.018, 0.012, 0.010), w * mix(1.0, 1.10, tread), j) * under; rough = mix(0.90, mix(0.20, 0.42, tread) + 0.10 * gr, j); coat = 0.75 * j * under * under; h = (0.0005 * j + 0.0002 * gr) * (1.0 - smoothstep(0.0006, 0.0022, px)); deep = mix(0.8, 1.0, j);
  } else if (kind == ${KIND.odeonrug}) {                             // a runner to the couch: a gilt key round it, and lozenges down its length
    vec2 q = vec2(p.x - 35.17, p.z - 14.90); vec2 a_ = vec2(0.95, 2.15) - abs(q); float d = min(a_.x, a_.y); float run = a_.x < a_.y ? q.y : q.x; vec3 red = ODAY > 0.5 ? vec3(0.300, 0.028, 0.024) : vec3(0.225, 0.020, 0.050); vec3 green = vec3(0.022, 0.120, 0.072); vec3 gold = vec3(0.560, 0.345, 0.120); vec3 ivory_ = vec3(0.62, 0.52, 0.37); vec3 t = red; float aw = px / 0.62 + 0.0015;
    #define SOFT(x, e) smoothstep(aw, -aw, (x) - (e))
    vec2 g = vec2(q.x / 0.62, q.y / 0.62); vec2 c = fract(g + 0.5) - 0.5; vec2 id = floor(g + 0.5); float man = abs(c.x) + abs(c.y); float oddy = mod(id.x + id.y, 2.0); t = mix(t, oddy > 0.5 ? green : red, SOFT(man, 0.46)); t = mix(t, gold, SOFT(abs(man - 0.46), 0.022)); float rr = length(c); float an3 = atan(c.y, c.x); float ros = 0.235 * (0.62 + 0.38 * abs(cos(an3 * 4.0))); t = mix(t, ivory_, SOFT(rr, ros)); t = mix(t, oddy > 0.5 ? red : green, SOFT(rr, ros - 0.045)); t = mix(t, gold, SOFT(rr, 0.060));
    if (d < 0.235) { t = green; float k_ = d / 0.235; t = mix(t, gold, step(abs(k_ - 0.94), 0.035) + step(abs(k_ - 0.13), 0.030)); float kx = fract(run / 0.155); float ky = (k_ - 0.24) / 0.58; if (ky > 0.0 && ky < 1.0) { vec2 v = vec2(floor(kx * 7.0), floor(ky * 5.0)); float on = 0.0; if (v.y == 0.0 && v.x < 6.0) on = 1.0; if (v.x == 0.0) on = 1.0; if (v.y == 4.0) on = v.x < 5.0 ? 1.0 : 0.0; if (v.x == 4.0 && v.y > 1.0) on = 1.0; if (v.y == 2.0 && v.x > 1.0 && v.x < 5.0) on = 1.0; t = mix(t, gold, on); } }
    float knot = sin(q.x * 900.0) * sin(q.y * 900.0) * (1.0 - smoothstep(0.0006, 0.003, px)); float row_ = sin(q.y * 460.0) * (1.0 - smoothstep(0.0012, 0.005, px)); t *= (0.72 + 0.50 * fbm(q * 3.1 + 5.0)) * (1.0 + 0.10 * knot + 0.07 * row_) * (0.90 + 0.22 * noise(vec2(q.x * 3.0, q.y * 90.0))); float tr = smoothstep(0.55, 0.05, abs(q.x)) * smoothstep(0.35, 0.65, fbm(q * 1.6 + 1.0)); t = mix(t, vec3(dot(t, vec3(0.33))) * vec3(1.5, 1.25, 1.0), 0.30 * tr);
    t *= 1.0 - 0.45 * smoothstep(0.012, 0.0, d); if (a_.y < 0.035) { float fr = step(0.35, fract(q.x * 75.0)); if (fr < 0.5) discard; t = ivory_ * (0.6 + 0.5 * hash(vec2(floor(q.x * 75.0), 1.0))); } vec2 cb = abs(p.xz - vec2(34.66, 11.75)) - vec2(0.96, 0.44); t *= 1.0 - 0.5 * smoothstep(0.70, 0.40, max(cb.x, cb.y)); col = t; h = 0.0010 * knot + 0.0012 * row_; rough = 0.97;
  } else if (kind == ${KIND.odeonceiling}) {                         // boards along the house between the rafters, painted, a gilt flower stencilled on every other one
    float b = floor(s.x / 0.19); float c = fract(s.x / 0.19); float tone = hash(vec2(b, floor(s.y / 3.1 + hash(vec2(b, 1.0))))); float j = smoothstep(0.012, 0.030 + px * 4.0, min(c, 1.0 - c)); vec3 t = col * (0.70 + 0.45 * tone) * (0.82 + 0.34 * fbm(vec2(s.x * 9.0, s.y * 1.2) + b)); vec2 q = vec2((c - 0.5) * 0.19, (fract(s.y / 0.38 + 0.5 * mod(b, 2.0)) - 0.5) * 0.38); float r = length(q); float a = atan(q.y, q.x); float fl = smoothstep(px, -px, r - 0.056 * (0.50 + 0.50 * abs(cos(a * 3.0)))) - smoothstep(px, -px, r - 0.013) + smoothstep(px, -px, r - 0.007); float dots = smoothstep(px, -px, length(vec2(q.x, abs(q.y) - 0.115)) - 0.008);
    float wear_ = 0.35 + 0.65 * smoothstep(0.28, 0.58, fbm(s * 2.7 + 13.0)); float g_ = clamp(fl + dots, 0.0, 1.0) * wear_; t = mix(t, vec3(0.64, 0.40, 0.13), g_ * 0.92); metal = 0.7 * g_; float chip = smoothstep(0.66, 0.70, fbm(vec2(s.x * 7.0, s.y * 1.7) + 40.0)); t = mix(t, vec3(0.20, 0.13, 0.08), chip * 0.75); col = mix(vec3(0.012), t, j); rough = mix(0.62, 0.36, g_); h = 0.006 * j + 0.0008 * g_; deep = mix(0.6, 1.0, j);
  } else if (kind == ${KIND.odeonvelvet}) {                          // the nap turns pale where it bends away, and is crushed here and there
    float nv_ = abs(dot(n0, way)); float nap = fbm(s * 6.0 + seed * 13.0); float hair_ = (noise(s * 190.0) - 0.5) * (1.0 - smoothstep(0.001, 0.005, px)); float rim_ = pow(1.0 - nv_, 2.2); col *= 0.62 + 0.36 * nap + 0.30 * hair_; col = col * (1.0 + 2.1 * rim_) + dot(col, vec3(0.33)) * rim_ * 0.55; col *= mix(1.0, 1.28, smoothstep(0.52, 0.72, fbm(s * 2.2 + 4.0))); h = 0.0006 * hair_ + 0.0010 * nap; rough = 0.95;
  } else if (kind == ${KIND.card}) {                            // small tiles in the way of a code: three eyes, and a mottle that is laid anew
    vec2 g = (vUv2 - 1.0) * 25.0; vec2 id = floor(g) - 2.0; vec2 c = fract(g); float dark = step(0.5, hash(id * 1.31 + floor(uCards.x) * 7.7 + 2.0)); float old_ = step(0.5, hash(id * 1.31 + (floor(uCards.x) - 1.0) * 7.7 + 2.0)); dark = mix(old_, dark, step(hash(id + 5.0) * 0.8, fract(uCards.x) * 2.0));
    for (int i = 0; i < 3; i++) { vec2 e = i == 0 ? vec2(3.0, 17.0) : i == 1 ? vec2(17.0, 17.0) : vec2(3.0, 3.0); float m_ = max(abs(id.x - e.x), abs(id.y - e.y)); if (m_ < 4.5) dark = m_ < 1.5 || (m_ > 2.5 && m_ < 3.5) ? 1.0 : 0.0; } if (id.x < 0.0 || id.y < 0.0 || id.x > 20.0 || id.y > 20.0) dark = 0.0;
    float j = smoothstep(0.03, 0.10 + 25.0 * px * 0.4, min(min(c.x, 1.0 - c.x), min(c.y, 1.0 - c.y))); float tone = hash(id + 9.0); vec3 t = mix(col * (0.82 + 0.26 * tone), vec3(0.010, 0.100, 0.058) * (0.6 + 0.9 * tone), dark); col = mix(vec3(0.20, 0.17, 0.13), t, j); rough = mix(0.9, 0.12 + 0.10 * tone, j); coat = 0.9 * j; h = 0.0010 * j + 0.0004 * tone; float sweep = exp(-pow((vUv2.y - 1.0 - uCards.y) * 11.0, 2.0)) * step(0.001, uCards.y); give = vec3(0.30, 1.0, 0.62) * sweep * 0.55 * j;
  } else if (kind == ${KIND.odeongloss}) {                          // lacquer and enamel, rubbed for years: smooth, a little cloudy, fine scratches where hands go, the ground showing at an edge
    float cloud = fbm(s * 2.3 + seed * 17.0); float scr = smoothstep(0.965, 0.995, noise(vec2(s.x * 210.0 + s.y * 60.0, s.y * 9.0))) * (1.0 - smoothstep(0.0008, 0.003, px)); col *= 0.80 + 0.34 * cloud; col += 0.05 * scr; float dust_ = smoothstep(0.55, 0.85, fbm(s * 5.0 + 2.0)); float board_ = 1.0 - smoothstep(0.016, 0.050, max(col.r, max(col.g, col.b))); rough = rough + 0.14 * dust_ + 0.10 * scr + 0.22 * board_;      // a black board is written on, and has to be read from the side
    col = mix(col, col * 1.5 + vec3(0.10, 0.065, 0.03), edge * 0.55); coat = mix(0.90, 0.30, board_); h = 0.0;
  } else if (kind == ${KIND.odeonfur}) {                             // short hair, lying down her back
    vec3 pale = vec3(0.70, 0.60, 0.50); vec3 dark = col * 0.30; vec3 t = mix(dark, col, smoothstep(0.10, 0.42, tone_)); t = mix(t, pale, smoothstep(0.50, 0.92, tone_)); vec2 hs = vec2(vO.x + vO.z, vO.y); float st = noise(vec2(hs.x * 520.0, hs.y * 95.0 + 5.0 * noise(hs * 30.0))) - 0.5; float fin = 1.0 - smoothstep(0.0012, 0.005, length(fwidth(vP))); t *= 0.86 + 0.55 * st * fin + 0.25 * noise(hs * 24.0); float nv_ = abs(dot(n0, way)); col = t * (1.0 + 0.9 * pow(1.0 - nv_, 2.5)); h = 0.0007 * st * fin; rough = 0.82;
  } else if (kind == ${KIND.odeonmask}) {                            // painted wood: which mask it is goes by where it hangs
    float k_ = floor((p.z - 14.275) / 0.43); vec3 skin_ = k_ < 1.0 ? vec3(0.62, 0.27, 0.16) : k_ < 2.0 ? vec3(0.70, 0.62, 0.52) : k_ < 3.0 ? vec3(0.62, 0.38, 0.11) : vec3(0.10, 0.30, 0.17); vec3 locks = k_ < 1.0 ? vec3(0.34, 0.050, 0.025) : k_ < 2.0 ? vec3(0.030, 0.026, 0.032) : k_ < 3.0 ? vec3(0.66, 0.60, 0.52) : vec3(0.17, 0.075, 0.030); if (ODAY < 0.5) { skin_ = k_ < 1.0 ? vec3(0.70, 0.25, 0.07) : k_ < 2.0 ? vec3(0.50, 0.46, 0.66) : k_ < 3.0 ? vec3(0.64, 0.40, 0.12) : vec3(0.05, 0.33, 0.24); locks = k_ < 1.0 ? vec3(0.76, 0.66, 0.52) : k_ < 2.0 ? vec3(0.055, 0.035, 0.12) : k_ < 3.0 ? vec3(0.30, 0.045, 0.030) : vec3(0.44, 0.30, 0.09); }
    float gold_ = 0.0; if (p.z < 10.0) { skin_ = vec3(0.70, 0.43, 0.13); locks = skin_ * 0.82; } float solid_ = smoothstep(0.24, 0.30, tone_); float hair_ = smoothstep(0.72, 0.78, tone_); float strand = 0.0;
    if (p.z > 10.0) { vec2 m = vec2(vO.z, vO.y) / (k_ > 1.5 && k_ < 2.5 ? 0.74 : 0.80); float line_ = max(m.y - 0.112 + 1.44 * max(abs(m.x) - 0.05, 0.0), -0.150 - m.y) + 0.006 * sin(m.x * 150.0); hair_ = smoothstep(-0.0015 - px, 0.0015 + px, line_); float fade_ = 1.0 - smoothstep(0.0012, 0.004, px); float way_ = m.x * 260.0 / (1.0 + 2.0 * abs(m.x)) + 2.2 * sin(m.y * 62.0 + floor(m.x * 41.0)); strand = (0.6 * sin(way_) + 0.4 * sin(way_ * 3.1 + 1.0)) * hair_ * fade_; }
    gold_ = step(p.z, 10.0) + step(1.5, k_) * step(k_, 2.5) * (1.0 - hair_) * solid_; float lip = 0.0;
    if (p.z > 10.0) { float glad = step(mod(k_, 2.0), 0.5); vec2 m = vec2(abs(vO.z), vO.y) / (k_ > 1.5 && k_ < 2.5 ? 0.74 : 0.80); m.x /= k_ < 1.5 ? 1.0 : k_ < 2.5 ? 1.05 : 0.93;
      vec2 e = m - vec2(0.046, 0.040); float ea = glad > 0.5 ? 0.21 : -0.28; e = mat2(cos(ea), -sin(ea), sin(ea), cos(ea)) * e; float hole = (length(e / vec2(0.0275, 0.0180)) - 1.0) * 0.0180;
      #define LIPS(a, b, ra, rb) (length(m - (a) - ((b) - (a)) * clamp(dot(m - (a), (b) - (a)) / dot((b) - (a), (b) - (a)), 0.0, 1.0)) - mix(ra, rb, clamp(dot(m - (a), (b) - (a)) / dot((b) - (a), (b) - (a)), 0.0, 1.0)))
      float mouth_ = glad > 0.5 ? min(min(LIPS(vec2(0.0, -0.092), vec2(0.044, -0.080), 0.0315, 0.0265), LIPS(vec2(0.044, -0.080), vec2(0.070, -0.044), 0.0265, 0.0120)), (length((m - vec2(0.0, -0.092)) / vec2(0.042, 0.029)) - 1.0) * 0.029) : min((length((m - vec2(0.0, -0.098)) / vec2(0.034, 0.032)) - 1.0) * 0.032, LIPS(vec2(0.022, -0.096), vec2(0.044, -0.128), 0.0235, 0.0130));
      float cut = min(hole, mouth_); lip = smoothstep(0.0075, 0.0055, cut) * (1.0 - hair_); solid_ = smoothstep(-0.0006 - px, 0.0006 + px, cut); }
    vec3 t = mix(vec3(0.014, 0.008, 0.008), mix(mix(skin_, skin_ * vec3(0.42, 0.26, 0.22), lip * 0.85), locks * (1.0 + 0.42 * strand), hair_), solid_); float crack = smoothstep(0.030 + px * 2.0, 0.0, abs(fbm(vO.xy * 15.0 + seed * 3.0) - 0.5)) * 0.5; float form = 0.5 + 0.5 * n0.y; t *= (0.82 + 0.26 * grime) * mix(0.62, 1.12, form); t = mix(t, t * 0.55, crack * (1.0 - gold_)); vec2 cheek = abs(vec2(abs(vO.z), vO.y + 0.035)) - vec2(0.062, 0.0); float ck = exp(-dot(cheek, cheek) * 1400.0) * step(0.27, tone_) * step(tone_, 0.72) * (1.0 - gold_); t = mix(t, vec3(0.55, 0.09, 0.06), ck * 0.40); t = mix(t, vec3(0.42, 0.28, 0.17), edge * 0.35 * (1.0 - gold_) * (1.0 - hair_) * solid_); col = t; if (p.z < 10.0) t *= 1.5; metal = (p.z < 10.0 ? 0.30 : ODAY > 0.5 ? 0.80 : 0.42) * clamp(gold_, 0.0, 1.0) * step(0.25, tone_) * solid_; rough = mix(mix(0.40, 0.62, hair_), 0.30, metal); rough = mix(1.0, rough, solid_); coat = 0.65 * solid_ * (1.0 - 0.7 * hair_); h = (-0.0005 * crack + 0.0016 * strand) * solid_; if (p.z > 10.0) deep = mix(0.35, 1.0, solid_);
`;
// The two poets by the painting: a scan of the real pair (odeon.py portrait()). Its triangles are few; how the marble leans at each spot is the scan's own, seen from all round their pillar
// (world-models/town/interiors/scan.py). Where a corner of it is hidden from all round (behind a beard) the triangles' own way holds.
const POETS = { high: 0.46, faces: Math.PI / 2 };                      // scan.py SCANS, odeon.py portrait()
const OLD = photographed({
  lay: [],
  pictures: { uPainting: { file: 'kithara/color.webp', srgb: true }, uBust: { file: 'aristophanes-menander/relief.webp', round: true } },
  laid: `  bool marble_ = kind == ${KIND.carved} && vPaint.a > 0.45; bool bust_ = marble_ && toned; vec3 cast_ = n0; float true_ = 0.0;
  if (marble_) {                                                        // their pillar's cap and foot are cut from the same block
    float cloud_ = fbm(vO.zy * 7.0 + 3.0); float vein_ = 1.0 - smoothstep(0.0, 0.05, abs(fbm(vO.zy * 5.0 + 1.5 * cloud_ + vO.x * 4.0) - 0.5)); col *= 1.0 + uPhotos * (0.14 * (cloud_ - 0.45) - 0.10 * vein_);
    rough = mix(rough, ODAY > 0.5 ? 0.36 : 0.56, 0.9 * uPhotos); if (ODAY > 0.5) col *= mix(vec3(1.0), vec3(0.86, 0.83, 0.77), uPhotos); else { col *= mix(vec3(1.0), vec3(1.42, 1.48, 1.02), uPhotos); coat = mix(coat, 0.08, uPhotos); }
  }
  if (bust_) {
    float r2_ = max(dot(vO.xz, vO.xz), 1e-5); float turn_ = atan(vO.x, vO.z); vec2 at_ = vec2(fract(0.5 + (turn_ - ${POETS.faces.toFixed(4)}) / 6.2831853), vO.y / ${POETS.high.toFixed(4)});
    vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); vec2 gx = vec2((vO.z * ox.x - vO.x * ox.z) / r2_ / 6.2831853, ox.y / ${POETS.high.toFixed(4)}); vec2 gy = vec2((vO.z * oy.x - vO.x * oy.z) / r2_ / 6.2831853, oy.y / ${POETS.high.toFixed(4)});
    vec3 m_ = textureGrad(uBust, at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));
    cast_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); true_ = smoothstep(0.42, 0.78, dot(cast_, n0)) * uPhotos;
    true_ *= 1.0 - smoothstep(0.005, 0.011, abs(m_.z * 0.16 - min(sqrt(r2_), 0.16)));      // what stands behind a beard does not wear the beard
    col *= mix(vec3(1.0), mix(vec3(0.40, 0.35, 0.31), vec3(1.02), smoothstep(0.10, 0.70, tone_)), 0.90 * uPhotos);
    vec2 st_ = vec2(1.5 / 1536.0, 2.0 / 1024.0); float bend_ = textureGrad(uBust, at_ + vec2(st_.x, 0.0), gx, gy).x - textureGrad(uBust, at_ - vec2(st_.x, 0.0), gx, gy).x + textureGrad(uBust, at_ + vec2(0.0, st_.y), gx, gy).y - textureGrad(uBust, at_ - vec2(0.0, st_.y), gx, gy).y;      // where the scan's own surface folds inward, dust has lain: under a lid, between two locks
    col *= mix(vec3(1.0), mix(vec3(1.0), vec3(0.46, 0.38, 0.32), smoothstep(-0.03, -0.30, bend_)) * (1.0 + 0.10 * smoothstep(0.04, 0.25, bend_)), true_); col *= mix(0.50, 1.0, smoothstep(0.0, 0.012, vO.y));
  }
`,
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
});
const painted = (day) => ({ kinds: KINDS, words: { ODAY: day ? '1.0' : '0.0' } });
const B = [36.03, 11.5];

export const LOOK = {
  day: {
    tint: [['#ffe0b4', 1], ['#ffeccb', 1], ['#d3e2f4', 1]], gain: [1.9, 2.5, 2.1], leaf: 0.35, deeper: 0.42, pictures: painted(true), photos: OLD,
    sources: [{ at: [35.0, 1.8, 8.5], size: 1.1, tint: ['#ffe0b4', 1] }, { at: [33.85, 3.3, 14.9], size: 0.5, tint: ['#ffeccb', 1] }, { at: [35.2, 1.4, 18.0], size: 0.9, tint: ['#d3e2f4', 1] }, { at: [36.92, 2.0, 11.42], size: 0.05, tint: ['#ffc070', 1], strength: 0.07 }, { at: [33.1, 2.0, 10.75], size: 0.05, tint: ['#ffc070', 1], strength: 0.07 }],
    ambient: ['#b9a98c', 0.13], fire: [35.0, 1.8, 8.5, 0], outside: ['#cfdfee', 1.0], louvre: [33.78, 3.35, 14.77, 2.4], lid: 3.4, trodden: B, dado: ['#7a261b', 1], band: ['#33201b', 1], tub: B, extra: ['#8dffc4'], shown: 1,
  },
  night: {
    tint: [['#b8c8ff', 1], ['#ffb866', 1], ['#7f8cf0', 1]], gain: [2.3, 2.6, 1.8], leaf: 0.35, deeper: 0.36, pictures: painted(false), photos: OLD,
    sources: [{ at: [35.0, 1.8, 8.5], size: 1.1, tint: ['#b8c8ff', 1] }, { at: [36.92, 2.0, 14.0], size: 0.4, tint: ['#ffb866', 1] }, { at: [35.2, 1.4, 18.0], size: 0.9, tint: ['#7f8cf0', 1] }, { at: [36.92, 2.0, 11.42], size: 0.05, tint: ['#ffb060', 1], strength: 0.11 }, { at: [33.1, 2.0, 10.75], size: 0.05, tint: ['#ffb060', 1], strength: 0.11 }],
    ambient: ['#6b62a0', 0.10], fire: [35.0, 1.8, 8.5, 0], outside: ['#1d2358', 0.8], louvre: [33.78, 3.35, 14.77, 0.5], lid: 3.4, trodden: B, dado: ['#1c3a3c', 1], band: ['#b98a4a', 1], tub: B, extra: ['#8dffc4'], shown: 1,
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b
const SLANT = { italic: true };
const STRONG = { weight: 600 };

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE, rig } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const uCards = uniforms.uCards.value;
  const V = (a) => new THREE.Vector3(...a);
  const on = (name) => { const [x, y, z, ...a] = spots[name]; return [[x, y + G, z], a.slice(0, 3), a.slice(3, 6)]; };      // odeon.py ways()
  const home = new Map(Object.values(parts).map((m) => [m, m.position.clone()]));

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
  // A sheet laid on a spot. onto: the part it moves with.
  const slate = (name, w, h, px, draw = () => {}, onto = null) => {
    const mesh = paper(ctx, ...on(name), w, h, draw, px);
    if (onto) { mesh.position.sub(home.get(onto)); onto.add(mesh); } else group.add(mesh);
    return { mesh, write(fn) { rig.redraw(mesh.material.map, (g, W, H) => { g.clearRect(0, 0, W, H); fn(g, W, H); }); } };
  };
  const GOLD = day ? '#e0b45e' : '#dba656';
  const line = (text, o = STRONG, k = 0.62, css = GOLD) => (g, W, H) => { g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, text, H * k, W * 0.95, o); g.fillStyle = 'rgba(0,0,0,0.6)'; g.fillText(text, W / 2, H * 0.53 - 2); g.fillStyle = css; g.fillText(text, W / 2, H * 0.53); };
  const said_ = [];
  const once = (name, w, h, px, draw) => said_.push({ name, w, h, W: Math.ceil(w * px), H: Math.ceil(h * px), draw });      // what is said once: all of it on one sheet, one draw
  once('motto', 3.10, 0.12, 560, line('Your media. Your server. Your screen.', STRONG, 0.90, day ? '#ffe2a0' : GOLD));
  once('overdoor', 1.90, 0.28, 620, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = GOLD; fit(g, 'Remote reachability is correctness,', H * 0.40, W * 0.94, STRONG); g.fillText('Remote reachability is correctness,', W / 2, H * 0.43); face(g, H * 0.36, SLANT); g.fillText('not polish.', W / 2, H * 0.84); });
  once('rule', 1.88, 0.13, 640, line('If it can’t reach a button, the button doesn’t exist.', SLANT, 0.76));
  once('watching', 1.6, 0.20, 700, line('Who’s watching?', STRONG, 0.80));
  [...WHO, 'Add someone'].forEach((name, k) => once('name' + k, 0.28, 0.054, 1500, line(name, k === 4 ? SLANT : STRONG, 0.66)));
  for (let k = 0; k < 5; k += 1) once('old' + k, 0.10, 0.044, 1600, line(String(k + 1), STRONG, 0.86, '#3a2a20'));
  once('press', 0.110, 0.034, 1900, line('One button', STRONG, 0.62));
  once('poets', 0.216, 0.080, 1700, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = GOLD; face(g, H * 0.37, STRONG); ['ARISTOPHANES', 'MENANDER'].forEach((name, i) => g.fillText(name, W / 2, H * (0.40 + 0.48 * i))); });
  once('scan', 0.42, 0.062, 1200, line('Scan with your phone', STRONG, 0.70));
  {
    const WIDE_ = 1800;
    let [x, y, row] = [0, 0, 0];
    for (const q of said_.sort((a, b) => b.H - a.H)) { if (x + q.W > WIDE_) { x = 0; y += row + 4; row = 0; } Object.assign(q, { x, y }); x += q.W + 4; row = Math.max(row, q.H); }
    const HIGH_ = y + row;
    const sheet = rig.canvasTex(WIDE_, HIGH_, (g) => { for (const q of said_) { g.save(); g.translate(q.x, q.y); g.beginPath(); g.rect(0, 0, q.W, q.H); g.clip(); q.draw(g, q.W, q.H); g.restore(); } });
    const [P, U, I] = [[], [], []];
    said_.forEach((q, i) => {
      const [p, u, v] = on(q.name).map(V);
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(...p.clone().addScaledVector(u, (a * q.w) / 2).addScaledVector(v, (b * q.h) / 2).toArray()); U.push((q.x + (a > 0 ? q.W : 0)) / WIDE_, 1 - (q.y + (b < 0 ? q.H : 0)) / HIGH_); }
      I.push(...[0, 1, 2, 0, 2, 3].map((k) => i * 4 + k));
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
    g.setIndex(I);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: sheet, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
    m.renderOrder = 2;
    group.add(m);
  }
  const old = slate('five', 1.36, 0.155, 700);
  const sayOld = (said) => old.write(said ? line('Now there is one button.', SLANT, 0.66) : line('Five interfaces between them and a movie', STRONG, 0.62));

  // ---- the picture ----

  const [at, right, up] = on('screen').map(V);
  const toward = right.clone().cross(up);
  const lay = (mesh, [p, u, v], off = 0) => { const [x, y] = [V(u), V(v)]; const n = x.clone().cross(y); mesh.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, n)); mesh.position.set(...p).addScaledVector(n, off); return mesh; };
  const shown = { uPlay: { value: 0 }, uT: { value: 0 }, uHome: { value: 1 }, uUp: { value: 1 }, uTime: { value: 0 }, uWarm: { value: V(day ? [1.0, 0.95, 0.84] : [1, 1, 1]) } };
  const VERTEX = 'varying vec2 vS; void main() { vS = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }';
  const screen = lay(new THREE.Mesh(new THREE.PlaneGeometry(2.84, 1.60), new THREE.ShaderMaterial({
    uniforms: shown, vertexShader: VERTEX,
    fragmentShader: 'uniform int uPlay; uniform float uT; uniform float uHome; uniform float uUp; uniform float uTime; uniform vec3 uWarm; varying vec2 vS;' + STAGED + `
void main() {
  vec2 p = vS * vec2(1.597, 0.9); vec3 c = play(uPlay, p, uT);
  float glass = 0.93 + 0.10 * f1(p * 5.0) + 0.035 * (h1(floor(vS * vec2(420.0, 240.0)) + floor(uTime * 12.0)) - 0.5);      // the paint on its glass, and the cloth it falls on
  float weave = 1.0 + 0.045 * sin(vS.x * 1900.0) * sin(vS.y * 1070.0) * (1.0 - smoothstep(0.0004, 0.0016, fwidth(vS.x)));
  float dim = mix(1.0, 0.92 * mix(0.22, 1.0, smoothstep(-0.55, 0.75, vS.x)) * mix(0.55, 1.0, smoothstep(-1.0, -0.1, vS.y)), uHome); float round_ = 1.0 - 0.42 * pow(max(abs(vS.x), abs(vS.y)), 5.0) - 0.18 * dot(vS, vS) * 0.5;
  gl_FragColor = vec4(c * glass * weave * dim * round_ * uUp * uWarm, 1.0);${OUT}}`,
  })), on('screen'), 0.004);
  screen.renderOrder = -10.8;
  group.add(screen);

  // Each card, and the three in frames on the wall: the same plays, held still but for the one the ring is on.
  // What a card has on its back: a net of gold on green, and in a ring the sign that is on the button.
  const BACK = `if (uBack > 0.5) {
    vec2 q = vS * vec2(1.14, 1.0); vec2 g = vec2(q.x + q.y, q.x - q.y) * 5.0; vec2 f = abs(fract(g) - 0.5); float w_ = fwidth(g.x) + 0.004; float net = smoothstep(w_ + 0.030, 0.030, 0.5 - max(f.x, f.y)); vec2 id = floor(g); float dot_ = smoothstep(w_, -w_, length(fract(g) - 0.5) - 0.085);
    vec3 ground = mix(vec3(0.012, 0.115, 0.066), vec3(0.018, 0.160, 0.092), mod(id.x + id.y, 2.0)) * (0.75 + 0.5 * f1(q * 5.0 + uT)); vec3 gold = vec3(0.86, 0.58, 0.22) * (0.65 + 0.6 * f1(q * 3.0 + 2.0)); c = mix(ground, gold, max(net * 0.75, dot_));
    float r = length(q); c = mix(c, vec3(0.010, 0.085, 0.050), in_(r - 0.50)); c = mix(c, gold, in_(abs(r - 0.50) - 0.022)); c = mix(c, gold * 1.1, in_(tri(q, vec2(-0.13, 0.21), vec2(-0.13, -0.21), vec2(0.24, 0.0)))); float e = 1.0 - max(abs(vS.x) + 0.0, abs(vS.y)); c = mix(c, gold, in_(abs(e - 0.075) - 0.014)); c *= 0.80; } `;
  // words: a sheet with the writing of several, each in a column of it: [the sheet, which, how many].
  function still(name, w, h, play, { onto = null, title = false, up: bright = 0.62, words } = {}) {
    const u = { uPlay: { value: play }, uT: { value: 6 + play * 3.1 }, uUp: { value: bright }, uWords: { value: words[0] }, uCell: { value: new THREE.Vector2(words[1], words[2]) }, uBack: { value: 0 } };
    const span_ = title ? [0.60, 0.9] : [1.02, 0.9];
    const m = lay(new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ uniforms: u, vertexShader: VERTEX, fragmentShader: 'uniform int uPlay; uniform float uT; uniform float uUp; uniform sampler2D uWords; uniform vec2 uCell; uniform float uBack; varying vec2 vS;' + STAGED + 'void main() { vec2 p = vS * vec2(' + span_.map((v) => v.toFixed(2)).join(', ') + ') + vec2(' + [-0.12, 0.10, 0.02, 0.10, -0.12, -0.50][play].toFixed(2) + ', 0.0); vec3 c = play(uPlay, p, uT); c *= (0.86 + 0.24 * f1(vS * 4.0 + 3.0)) * (1.0 - 0.25 * dot(vS, vS) * 0.5); vec4 w = texture2D(uWords, vec2((uCell.x + clamp(vS.x * 0.5 + 0.5, 0.004, 0.996)) / uCell.y, vS.y * 0.5 + 0.5)); c = mix(c, w.rgb, w.a);' + BACK + 'gl_FragColor = vec4(c * uUp, 1.0);' + OUT + '}' })), on(name), 0.0006);
    if (onto) { m.position.sub(home.get(onto)); onto.add(m); } else group.add(m);
    m.renderOrder = -10.8;
    return { mesh: m, u };
  }
  const sheetOf = (list, w, h, draw) => rig.canvasTex(w * list.length, h, (g) => list.forEach((what, i) => { g.save(); g.translate(i * w, 0); g.beginPath(); g.rect(0, 0, w, h); g.clip(); draw(g, w, h, what); g.restore(); }));
  const named = sheetOf(PLAYS, 330, 290, (g, W, H, title) => { const shade = g.createLinearGradient(0, H * 0.70, 0, H); shade.addColorStop(0, 'rgba(8,8,12,0)'); shade.addColorStop(0.38, 'rgba(8,8,12,0.80)'); shade.addColorStop(1, 'rgba(8,8,12,0.92)'); g.fillStyle = shade; g.fillRect(0, H * 0.70, W, H * 0.30); g.textAlign = 'center'; g.fillStyle = '#f4ead2'; face(g, H * 0.115, STRONG); g.fillText(title, W / 2, H * 0.94); });
  const cards = PLAYS.map((title, k) => { const c = parts['card' + k]; return { part: c, ...still('card' + k, 0.484, 0.424, k, { onto: c, words: [named, k, 6] }), back: 0, home: home.get(c) }; });
  const HUNG = [5, 1, 4];
  const billed = sheetOf(HUNG, 420, 591, (g, W, H, play) => { g.fillStyle = '#e8dabb'; g.fillRect(0, H * 0.835, W, H * 0.165); g.textAlign = 'center'; g.fillStyle = '#3a1f18'; fit(g, PLAYS[play], H * 0.090, W * 0.88, STRONG); g.fillText(PLAYS[play], W / 2, H * 0.945); g.strokeStyle = 'rgba(236,222,190,0.75)'; g.lineWidth = W * 0.012; g.strokeRect(W * 0.035, H * 0.025, W * 0.93, H * 0.80); });
  HUNG.forEach((play, k) => still('bill' + k, 0.54, 0.76, play, { title: true, up: day ? 0.42 : 0.36, words: [billed, k, 3] }));
  // The glasses of the wheel, and the spare ones in their box: a play on each, all of a kind in one draw, seen from both sides. of: the part they turn with.
  function glasses(names, r, of, bright) {
    const [P, S, K, I] = [[], [], [], []];
    names.forEach((name, i) => {
      const [p, u, v] = on(name).map(V);
      if (of) p.sub(home.get(of));
      const n = 26;
      P.push(...p.toArray()); S.push(0, 0); K.push(i % 6);
      for (let a = 0; a < n; a += 1) { const [c, s] = [Math.cos((a / n) * 6.28319), Math.sin((a / n) * 6.28319)]; P.push(...p.clone().addScaledVector(u, r * c).addScaledVector(v, r * s).toArray()); S.push(c, s); K.push(i % 6); I.push(i * (n + 1), i * (n + 1) + 1 + a, i * (n + 1) + 1 + ((a + 1) % n)); }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(S, 2));
    g.setAttribute('aPlay', new THREE.Float32BufferAttribute(K, 1));
    g.setIndex(I);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
      uniforms: { uUp: { value: bright } }, side: THREE.DoubleSide,
      vertexShader: 'attribute float aPlay; varying vec2 vS; varying float vPlay; varying vec3 vW; void main() { vS = uv; vPlay = aPlay; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: 'uniform float uUp; varying vec2 vS; varying float vPlay; varying vec3 vW;' + STAGED + 'void main() { vec3 c = play(int(vPlay + 0.5), vS * 0.86, 6.0 + vPlay * 3.1); float r = length(vS); vec3 n = normalize(cross(dFdx(vW), dFdy(vW))); vec3 e = normalize(cameraPosition - vW); float glint = pow(1.0 - abs(dot(n, e)), 3.0) * 0.35 + 0.25 * smoothstep(0.93, 0.99, r); gl_FragColor = vec4(c * uUp * (1.15 - 0.35 * r) + vec3(0.85, 0.80, 0.70) * glint, 1.0);' + OUT + '}',
    }));
    m.renderOrder = -10.8;
    (of ?? group).add(m);
  }
  glasses([0, 1, 2, 3, 4, 5].map((k) => 'glass' + k), 0.0492, parts.wheel, day ? 1.05 : 0.95);
  glasses([0, 1, 2, 3, 4, 5].map((k) => 'spare' + k), 0.0522, null, day ? 0.42 : 0.24);

  const done = (state.done ??= {});
  state.mask ??= 0;                                                   // who watches
  state.at ??= [0, 0, 2, 0];                                          // which play the ring is on, for each of them
  state.seen ??= {};                                                  // how far each has come in each, in seconds
  state.playing ??= false;
  state.paired ??= false;
  const key = () => state.mask + ':' + state.at[state.mask];
  const now_ = () => state.at[state.mask];
  const came = () => state.seen[key()] ?? 0;
  const left = () => Math.max(1, Math.ceil((LONG - came()) / 60));

  const hud = slate('screen', 2.84, 1.60, 440);
  hud.mesh.position.addScaledVector(toward, 0.012);
  hud.mesh.material.polygonOffsetFactor = -4;
  const pill = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  function sayScreen() {
    const title = PLAYS[now_()];
    hud.write((g, W, H) => {
      g.textBaseline = 'alphabetic';
      if (!state.playing) {                                           // the page of a play: its name, how long, one button in a white ring
        const x = W * 0.07;
        g.textAlign = 'left'; g.fillStyle = 'rgba(255,255,255,0.82)'; face(g, H * 0.055); g.fillText(WHO[state.mask], x, H * 0.155);
        g.fillStyle = '#ffffff'; face(g, H * 0.155, STRONG); g.fillText(title, x, H * 0.47);
        g.fillStyle = 'rgba(255,255,255,0.86)'; face(g, H * 0.058); g.fillText(Math.ceil(LONG / 60) + ' min', x, H * 0.565);
        const words = came() > 1 ? 'Resume · ' + left() + ' min left' : 'Play';
        face(g, H * 0.070, STRONG); const w = g.measureText(words).width + H * 0.19; const [y, h] = [H * 0.655, H * 0.135];
        pill(g, x, y, w, h, h * 0.28); g.fillStyle = '#0d8a55'; g.fill();
        pill(g, x - H * 0.014, y - H * 0.014, w + H * 0.028, h + H * 0.028, h * 0.34); g.strokeStyle = '#ffffff'; g.lineWidth = H * 0.010; g.stroke();
        g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(x + H * 0.045, y + h * 0.27); g.lineTo(x + H * 0.045, y + h * 0.73); g.lineTo(x + H * 0.098, y + h * 0.5); g.fill(); g.fillText(words, x + H * 0.125, y + h * 0.67);
        if (state.paired) { g.textAlign = 'right'; face(g, H * 0.055); g.fillStyle = 'rgba(255,255,255,0.90)'; g.fillText('Signed in', W * 0.945, H * 0.155); }
      } else {                                                        // while it plays: its name, when it ends, how far it is
        const ends = new Date(Date.now() + (LONG - came()) * 1000).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
        const top = g.createLinearGradient(0, 0, 0, H * 0.26); top.addColorStop(0, 'rgba(0,0,0,0.60)'); top.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = top; g.fillRect(0, 0, W, H * 0.26);
        const low = g.createLinearGradient(0, H * 0.78, 0, H); low.addColorStop(0, 'rgba(0,0,0,0)'); low.addColorStop(1, 'rgba(0,0,0,0.66)'); g.fillStyle = low; g.fillRect(0, H * 0.78, W, H * 0.22);
        g.fillStyle = '#ffffff'; g.textAlign = 'left'; face(g, H * 0.080, STRONG); g.fillText(title, W * 0.055, H * 0.135); g.textAlign = 'right'; face(g, H * 0.055); g.fillText('Ends at ' + ends, W * 0.945, H * 0.130);
        const [x, y, w, k] = [W * 0.055, H * 0.905, W * 0.89, came() / LONG];
        g.lineCap = 'round'; g.lineWidth = H * 0.014; g.strokeStyle = 'rgba(255,255,255,0.34)'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.stroke(); g.strokeStyle = '#ffffff'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w * k, y); g.stroke(); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(x + w * k, y, H * 0.018, 0, 6.2832); g.fill();
      }
    });
  }

  // ---- the glass that is held to the code, and the tour ----

  const pane = slate('glass', 0.118, 0.118, 2600, () => {}, parts.glass);
  pane.mesh.position.addScaledVector(V(spots.glass.slice(3, 6)).cross(V(spots.glass.slice(6, 9))), 0.0008);
  const sayGlass = (what) => pane.write((g, W, H) => {
    g.textAlign = 'center'; g.textBaseline = 'middle';
    if (!what) {                                                      // nothing in it but the room: a pale sheen across it, brighter at one edge
      const sheen = g.createLinearGradient(W * 0.12, H * 0.05, W * 0.80, H * 0.95);
      for (const [at_, a] of [[0, 0.62], [0.30, 0.30], [0.36, 0.52], [0.46, 0.50], [0.52, 0.20], [1, 0.10]]) sheen.addColorStop(at_, (day ? 'rgba(206,214,200,' : 'rgba(150,160,205,') + a + ')');
      g.fillStyle = sheen; g.beginPath(); g.arc(W / 2, H / 2, W * 0.485, 0, 6.2832); g.fill();
      return;
    }
    g.fillStyle = what === 'in' ? '#0d8a55' : '#f2ead8'; g.beginPath(); g.arc(W / 2, H / 2, W * 0.47, 0, 6.2832); g.fill();
    g.fillStyle = what === 'in' ? '#ffffff' : '#25201c';
    if (what === 'ask') { face(g, H * 0.150, STRONG); g.fillText('Sign in', W / 2, H * 0.32); g.fillText('your TV?', W / 2, H * 0.48); pill(g, W * 0.30, H * 0.62, W * 0.40, H * 0.17, H * 0.05); g.fillStyle = '#0d8a55'; g.fill(); g.fillStyle = '#ffffff'; face(g, H * 0.105, STRONG); g.fillText('Sign in', W / 2, H * 0.71); } else { face(g, H * 0.112, STRONG); ['You can', 'put your', 'phone down.'].forEach((t, i) => g.fillText(t, W / 2, H * (0.36 + 0.15 * i))); }
  });
  const INKED = '#33211a';
  const RED = '#8c2417';
  const page = (name, draw) => slate(name, 0.215, 0.305, 2400, draw);
  const title = page('bookright', (g, W, H) => { g.textAlign = 'center'; g.fillStyle = RED; face(g, H * 0.118, STRONG); g.fillText('Built for', W * 0.55, H * 0.27); g.fillText('the Remote', W * 0.55, H * 0.40); g.fillRect(W * 0.37, H * 0.46, W * 0.36, H * 0.004); g.fillStyle = INKED; face(g, H * 0.070, SLANT); wrapped(g, 'A tour from the couch, remote in hand', W * 0.57, H * 0.59, W * 0.62, H * 0.088); });
  page('bookleft', (g, W, H) => { g.textAlign = 'center'; g.fillStyle = INKED; face(g, H * 0.066, SLANT); const y = wrapped(g, '“Household viewers using a self-hosted Emerald Exchange library from a sofa, primarily through the Apple TV remote at ten-foot distance.”', W * 0.46, H * 0.17, W * 0.78, H * 0.082); g.fillStyle = RED; g.fillRect(W * 0.38, y - H * 0.015, W * 0.24, H * 0.003); });
  const after = page('bookright', (g, W, H) => { g.textAlign = 'left'; g.fillStyle = RED; face(g, H * 0.074, STRONG); g.fillText('The tour', W * 0.19, H * 0.13); g.fillStyle = INKED; face(g, H * 0.061); ['Setup and pairing', 'Profiles', 'Home', 'The sidebar', 'Shows and movies', 'Resume', 'Playback', 'Settings', 'What’s not done'].forEach((t, i) => g.fillText(t, W * 0.19, H * (0.235 + 0.082 * i))); });
  const spine = V(spots.spine.slice(3, 6));
  const rise = V(spots.spine.slice(6, 9));

  // ---- what is in the air ----

  const lens = V(spots.lens).add(V([0, G, 0]));
  function beamOf() {                                                 // from the lens to the four corners of the picture
    const w = 1.40; const h = 0.78; const far = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => at.clone().addScaledVector(right, a * w).addScaledVector(up, b * h).addScaledVector(toward, 0.10));
    const near = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => lens.clone().addScaledVector(right, a * 0.040).addScaledVector(up, b * 0.040));
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([...near, ...far].flatMap((v) => v.toArray()), 3));
    g.setIndex([0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7, 0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7]);
    const u = { uTime: { value: 0 }, uUp: { value: 0.3 }, uTint: { value: V([1, 1, 1]) }, uLens: { value: lens }, uFar: { value: at.clone().addScaledVector(toward, 0.10) } };
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
      uniforms: u, transparent: true, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: 'varying vec3 vW; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: `uniform float uTime; uniform float uUp; uniform vec3 uTint; uniform vec3 uLens; uniform vec3 uFar; varying vec3 vW;
float h(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n(vec3 x) { vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h(i), h(i + vec3(1, 0, 0)), f.x), mix(h(i + vec3(0, 1, 0)), h(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h(i + vec3(0, 0, 1)), h(i + vec3(1, 0, 1)), f.x), mix(h(i + vec3(0, 1, 1)), h(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void main() {
  vec3 way = vW - cameraPosition; float far = length(way); way /= far; float sum = 0.0; float jit = h(vec3(gl_FragCoord.xy, 1.0));
  for (int i = 0; i < 14; i++) { float s = far * (float(i) + jit) / 14.0; vec3 q = cameraPosition + way * s; float k = (q.z - uLens.z) / (uFar.z - uLens.z); if (k <= 0.0 || k >= 1.0) continue; vec3 c = mix(uLens, uFar, k); vec2 half_ = mix(vec2(0.040), vec2(1.40, 0.78), k); vec2 e = abs(q.xy - c.xy) / half_; if (max(e.x, e.y) >= 1.0) continue;
    vec2 cell = (q.xy - c.xy) / half_; float rays = 0.55 + 0.9 * n(vec3(cell * 3.2, uTime * 0.25)); float smoke = 0.45 + 1.1 * n(q * vec3(2.2, 2.6, 2.2) + vec3(uTime * 0.07, -uTime * 0.05, uTime * 0.03)); sum += smoothstep(1.0, 0.72, e.x) * smoothstep(1.0, 0.72, e.y) * rays * smoke * (0.10 + 0.42 / (0.30 + 5.0 * k)); }
  float a = sum / 14.0 * min(far, 12.0) * uUp; gl_FragColor = vec4(uTint * a, 1.0);${OUT}}`,
    }));
    m.frustumCulled = false;
    m.renderOrder = 5;
    return { mesh: m, uniforms: u };
  }
  // After hours: moths about the lens, two wings each, all in one draw.
  function moths(n) {
    const g = many(THREE, { position: [[0, -0.6, 0, 1, -0.9, 0, 0.9, 0.7, 0, 0, 0.5, 0, 0, -0.6, 0, -1, -0.9, 0, -0.9, 0.7, 0, 0, 0.5, 0], 3], index: [0, 1, 2, 0, 2, 3, 4, 6, 5, 4, 7, 6] }, n, [['aSeed', Float32Array.from({ length: n }, (_, i) => i + ((i * 0.618) % 1)), 1]]);
    const u = { uTime: { value: 0 }, uAt: { value: lens.clone().lerp(at, 0.10) }, uUp: { value: 1 } };
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
      uniforms: u, transparent: true, depthWrite: false, side: THREE.DoubleSide,
      vertexShader: 'attribute float aSeed; uniform float uTime; uniform vec3 uAt; varying vec2 vS; void main() { float s = fract(aSeed); float t = uTime * (0.7 + 0.6 * s) + aSeed * 9.0; vec3 o = uAt + vec3(0.30 * sin(t * 1.3) + 0.12 * sin(t * 3.7), 0.20 * sin(t * 1.9 + 1.0) + 0.07 * sin(t * 5.3), 0.34 * cos(t * 1.1) - 0.15); float beat = 1.05 * sin(uTime * 34.0 + aSeed * 7.0); vec3 l = vec3(position.x * cos(beat), abs(position.x) * sin(beat), position.y) * 0.0125; float a = t * 1.3; l.xz = mat2(cos(a), -sin(a), sin(a), cos(a)) * l.xz; vS = position.xy; gl_Position = projectionMatrix * viewMatrix * vec4(o + l, 1.0); }',
      fragmentShader: 'uniform float uUp; varying vec2 vS; void main() { float ring = smoothstep(0.10, 0.04, abs(length(vS - vec2(0.62 * sign(vS.x), 0.0)) - 0.16)); vec3 c = mix(vec3(0.62, 0.50, 0.36), vec3(0.24, 0.15, 0.11), max(ring, smoothstep(0.72, 0.95, abs(vS.x)))); gl_FragColor = vec4(c * uUp * 0.42, 0.94);' + OUT + '}',
    }));
    m.frustumCulled = false;
    m.renderOrder = 6;
    return { mesh: m, uniforms: u };
  }
  const beam = beamOf();
  const lit = wicks(ctx, spots.flames, G, 0.060);
  const dust = sparks(ctx, 34, { size: day ? 0.007 : 0.008, life: 9, drift: true, fall: 0, tint: day ? [1.0, 0.92, 0.70] : [0.85, 0.88, 1.0] });
  dust.uniforms.uAt.value.set(34.0, 1.75 + G, 12.6); dust.uniforms.uWay.value.set(0, 0.05, 0); dust.uniforms.uSpread.value = 1.5; dust.uniforms.uUp.value = 0.5;
  const sun = day ? shaft(ctx, { corner: [33.48, 3.30 + G, 14.30], u: [0.60, 0, 0], v: [0, 0, 0.94], way: [-0.167, -0.872, -0.460], long: 3.3, tint: [1.0, 0.92, 0.74], strength: 0.50 }) : null;
  const flock = day ? null : moths(6);
  const air = [beam, lit, dust, ...(sun ? [sun] : []), ...(flock ? [flock] : [])];
  group.add(...air.map((a) => a.mesh));

  // ---- what moves ----

  const now = { button: -99, mask: -99, card: -99, pair: -99, five: -99, book: -99, play: state.playing ? 1 : 0, from: null, said: '', told: 0, glass: null, code: 1, laid: 0, ring: null, who: null, wheel: null };
  let clock = 0;
  const COLOURS = TINTS.map((css) => { const c = rig.color(css, 1); return new THREE.Vector3(c.r, c.g, c.b); });
  const HOUSE = (() => { const c = rig.color(...set.tint[0]); return new THREE.Vector3(c.r, c.g, c.b); })();
  const extra = uniforms.uExtra.value;
  const flat = (k) => home.get(parts['card' + k]);
  const LIGHT0 = home.get(parts.light);
  const ringAt = (k) => flat(k).clone().sub(flat(0)).add(LIGHT0);
  const whoAt = (k) => home.get(parts['mask' + k]).z;
  sayScreen(); sayOld(false); sayGlass(null);
  cards.forEach((c, k) => { c.back = MAY[state.mask].includes(k) ? 0 : 1; });
  now.ring = ringAt(now_()); now.who = whoAt(state.mask); now.wheel = now_();
  const OVER = new THREE.Quaternion().setFromAxisAngle(V([0, 1, 0]), Math.PI);
  const N = V([-1, 0, 0]);                                            // out of the east wall

  function stop() { if (state.playing) { state.playing = false; now.said = ''; } }

  const it = (id) => plan.things.find((q) => q.id === id);
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      if (id === 'odeon-button') return state.playing ? 'Stop. It keeps your place' : came() > 1 ? 'Resume · ' + left() + ' min left' : done[id] ? 'Play ' + PLAYS[now_()] : it(id).work[mode];
      if (id === 'odeon-masks' && done[id]) return WHO[state.mask] + ' is watching. Who’s next?';
      if (id === 'odeon-cards' && done[id]) return PLAYS[now_()] + '. Move the highlight';
      if (id === 'odeon-pair' && done[id]) return clock - now.pair < 5 ? 'Sign in your TV?' : 'Signed in. Again?';
      if (id === 'odeon-five' && done[id]) return 'Five ways, and still no movie';
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      if (id === 'odeon-button' && t - now.button > 0.6) {
        now.button = t; state.playing = !state.playing; now.told = 0;
        if (state.playing && came() >= LONG - 1) state.seen[key()] = 0;
      }
      if (id === 'odeon-masks' && t - now.mask > 0.8) { stop(); state.mask = (state.mask + 1) % 4; now.mask = t; now.card = t; }
      if (id === 'odeon-cards' && t - now.card > 0.35) {
        stop();
        const some = MAY[state.mask];
        state.at[state.mask] = some[(some.indexOf(now_()) + 1) % some.length]; now.card = t; now.pad = t;
      }
      if (id === 'odeon-pair' && t - now.pair > 5.6) now.pair = t;
      if (id === 'odeon-five' && t - now.five > 5.2) now.five = t;
      if (id === 'odeon-bill') now.book = t;
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      const near = 1 - Math.exp(-dt * 7);

      // The play: its place is kept as it runs, and told to the bar no more than once in five seconds.
      if (state.playing) {
        state.seen[key()] = Math.min(LONG, came() + dt);
        if (came() >= LONG) { state.playing = false; state.seen[key()] = 0; }
      }
      const saying = [state.mask, now_(), state.playing, state.playing ? Math.floor(came() / 5) : Math.ceil(came() / 60), state.paired].join();
      if (saying !== now.said) { now.said = saying; sayScreen(); }
      now.play += ((state.playing ? 1 : 0) - now.play) * (1 - Math.exp(-dt * 2.4));
      const k = now.play;
      now.told += dt;
      hud.mesh.material.opacity = state.playing ? Math.max(0, 1 - span(now.told, 4.0, 5.2)) : 1;
      shown.uPlay.value = now_(); shown.uT.value = 6 + now_() * 3.1 + came(); shown.uHome.value = 1 - k; shown.uTime.value = time;
      const flick = 1 + 0.030 * Math.sin(time * 9.1) * Math.sin(time * 3.7) + 0.020 * Math.sin(time * 23.0);
      const blink = span(clock - now.card, 0, 0.16) * 0.9 + 0.1;      // a glass goes by before the lens
      shown.uUp.value = (day ? 0.86 : 0.88) * (0.72 + (day ? 0.30 : 0.12) * k) * (0.985 + 0.015 * flick) * blink;
      glow.x = (0.46 + (day ? 0.34 : 0.26) * k) * flick * blink * (0.94 + 0.10 * Math.sin(time * 0.9) * k);
      glow.z = 1 - (day ? 0.55 : 0.35) * k;
      glow.y = (1 - (day ? 0.66 : 0.66) * k) * (day ? 1 : 1 + 0.020 * Math.sin(time * 7.3) * Math.sin(time * 2.1));
      uniforms.uTint.value[0].copy(HOUSE).lerp(COLOURS[now_()], 0.35 + 0.55 * k);
      uniforms.uSourceOf.value[0].set(uniforms.uTint.value[0].x, uniforms.uTint.value[0].y, uniforms.uTint.value[0].z, 1);
      beam.uniforms.uTint.value.copy(uniforms.uTint.value[0]).multiplyScalar(day ? 0.30 : 0.30); beam.uniforms.uUp.value = (0.42 + 0.26 * k) * flick * blink;
      dust.uniforms.uUp.value = 0.35 + 0.5 * k;

      // The button goes in and comes up.
      const b = clock - now.button;
      const down = now.button > 0 ? span(b, 0, 0.09) - span(b, 0.16, 0.42) : 0;
      const [bn] = [V(spots.button.slice(3, 6)).cross(V(spots.button.slice(6, 9)))];
      parts.button.position.copy(home.get(parts.button)).addScaledVector(bn, -0.026 * down - 0.007 * k);
      const [bx, by, bz] = spots.button;
      extra.set(bx, by + G + 0.24, bz + 0.12, (0.020 + 0.055 * down + 0.012 * Math.sin(time * 1.7)) * (state.playing ? 0.5 : 1));

      // Who is watching: the ring slides along, the mask leans out of its place.
      const w = clock - now.mask;
      const to = whoAt(state.mask);
      now.who += (to - now.who) * near;
      parts.who.position.copy(home.get(parts.who)); parts.who.position.z = now.who; parts.who.position.x -= 0.012 * Math.min(1, Math.abs(to - now.who) * 4);
      for (let i = 0; i < 4; i += 1) {
        const m = parts['mask' + i];
        const mine = i === state.mask ? 1 : 0;
        m.userData.out = (m.userData.out ?? mine) + (mine - (m.userData.out ?? mine)) * near;
        m.position.copy(home.get(m)); m.position.x -= 0.024 * m.userData.out; m.position.y += 0.004 * Math.sin(time * 1.3) * m.userData.out;
        m.rotation.z = -0.10 * m.userData.out; m.rotation.x = mine && w < 1.6 && now.mask > 0 ? 0.10 * Math.sin(w * 7) * Math.exp(-w * 2.2) : 0;
      }

      // The plays: a card that may not be seen turns its back, the ring goes to the one that is chosen, and that one stands a little forward and moves.
      cards.forEach((c, i) => {
        const back = MAY[state.mask].includes(i) ? 0 : 1;
        c.back += (back - c.back) * (1 - Math.exp(-dt * 5.5));
        const chosen = i === now_() ? 1 : 0;
        c.out = (c.out ?? chosen) + (chosen - (c.out ?? chosen)) * near;
        c.part.rotation.y = Math.PI * c.back;
        c.part.position.copy(c.home).addScaledVector(N, 0.020 * c.out + 0.24 * Math.sin(Math.PI * Math.min(1, Math.max(0, c.back))));
        const turned = c.back > 0.5;                                  // edge on, its picture gives way to its back
        if (c.turned !== turned) { c.turned = turned; c.u.uBack.value = turned ? 1 : 0; c.face ??= [c.mesh.position.clone(), c.mesh.quaternion.clone()]; c.mesh.position.copy(c.face[0]); c.mesh.quaternion.copy(c.face[1]); if (turned) { c.mesh.position.x *= -1; c.mesh.quaternion.premultiply(OVER); } }
        c.u.uUp.value = (day ? 0.50 : 0.44) + 0.38 * c.out;
        if (chosen) c.u.uT.value = 6 + i * 3.1 + came() + (time % 40) * 0.6 * (state.playing ? 0 : 1);
      });
      const goal = ringAt(now_()).addScaledVector(N, 0.020);
      now.ring.lerp(goal, near);
      parts.light.position.copy(now.ring);
      const p = clock - (now.pad ?? -99);
      parts.pad.rotation.x = p < 0.4 ? 0.10 * Math.sin(Math.PI * Math.min(1, p / 0.3)) : 0;
      now.wheel += (now_() - now.wheel) * (1 - Math.exp(-dt * 6));
      const axis = V(spots.lens).sub(V(spots.gate.slice(0, 3))).normalize();
      parts.wheel.quaternion.setFromAxisAngle(axis, -now.wheel * Math.PI / 3);

      // The glass is held to the code: it looks, asks, is answered, and is put down.
      const g = clock - now.pair;
      const live = now.pair > 0 && g < 5.6;
      const held = live ? span(g, 0, 0.75) - span(g, 4.3, 5.2) : 0;
      const [cp, cu, cv] = [spots.code.slice(0, 3), spots.code.slice(3, 6), spots.code.slice(6, 9)].map(V);
      const cn = cu.clone().cross(cv);
      const aim = cp.clone().add(V([0, G, 0])).addScaledVector(cn, 0.20).addScaledVector(cu, 0.10).addScaledVector(cv, -0.03);
      parts.glass.position.copy(home.get(parts.glass)).lerp(aim, held).addScaledVector(cn, 0.10 * Math.sin(Math.PI * held)); parts.glass.rotation.set(0, 0, 0); parts.glass.rotateOnWorldAxis(cn, 0.34 * held + (live ? 0 : 0.012 * Math.sin(time * 1.1)));
      const stage = !live || g < 1.7 ? null : g < 3.0 ? 'ask' : g < 5.0 ? 'in' : null;
      if (stage !== now.glass) { now.glass = stage; sayGlass(stage); }
      if (live && g > 3.0 && !state.paired) state.paired = true;
      uCards.y = live && g > 0.75 && g < 1.7 ? 0.02 + 0.96 * (0.5 - 0.5 * Math.cos((g - 0.75) * 6.6)) : 0;
      if ((live && g > 4.0 && now.laid < now.pair) || time - (now.since ?? time) > 45) { now.laid = clock; now.code += 1; now.since = time; }
      now.since ??= time;
      uCards.x = now.code + Math.min(0.999, now.laid ? Math.max(0, (clock - now.laid) * 0.7) : 0.999);

      // The five old ways, one after the other: each does all it can.
      const f = clock - now.five;
      const tried = now.five > 0 && f < 5.2;
      for (let i = 0; i < 5; i += 1) {
        const m = parts['old' + i];
        const q = tried ? f - 0.70 * i : -1;
        const s = q > 0 ? span(q, 0, 0.28) - span(q, 0.75, 1.15) : 0;
        const shake = q > 0.28 && q < 0.75 ? Math.sin(q * 60) * 0.03 : 0;
        m.position.copy(home.get(m)); m.rotation.set(0, 0, 0);
        if (i === 0) m.rotation.z = 1.15 * s + shake;
        if (i === 1) m.rotation.x = q > 0 ? 6.2832 * span(q, 0, 0.9) : 0;
        if (i === 2) m.rotation.x = -1.3 * s + shake;
        if (i === 3) m.position.y -= 0.055 * s + shake * 0.2;
        if (i === 4) m.rotation.z = 0.62 * s + shake;
      }
      const said = tried ? f > 3.9 : !!done['odeon-five'];
      if (said !== now.oldSaid) { now.oldSaid = said; sayOld(said); }

      // The leaf of the tour.
      const o = done['odeon-bill'] ? (now.book > 0 ? span(clock - now.book, 0.1, 1.5) : 1) : 0;
      parts.leaf.quaternion.setFromAxisAngle(spine, Math.PI * 1.022 * o);      // a little past flat: it comes to lie under the page it was turned on to, not half through it
      parts.leaf.position.copy(home.get(parts.leaf)).addScaledVector(rise, 0.006 * Math.sin(Math.PI * o));
      title.mesh.visible = o < 0.04; after.mesh.visible = o > 0.12;
    },
  };
}
