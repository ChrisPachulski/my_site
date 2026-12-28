// The stair hall in the west tenement: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/bellhall.py what they look like).
// All of it is from the post "Four Terminals, Four Sounds", and what is written here is that post's words. Nothing on this site plays a sound, so a ring is told by eye:
// each name has its own colour, its own strokes, its own swing, how long it rings on and the outline of the rings that go out from it, and the slate on the door keeps
// the shape of the last one after it has gone (VOICES).
//
//   one, two, three, four   a rope each: its bell swings and lights, its door's hatch opens, whoever is in looks out
//   names    the four names come down, and every door says what it would be called without one; then four are dealt again out of eight, never two alike
//   hooks    the ring goes to the next of five hooks, and at one of the doors that happens: a name is claimed, a ring, leave is asked, an error, the name goes back
//   cutter   two blades fall in the middle of a phrase, and it clicks; then they go to the quiet beside it, three candidates one after another
//   book     a leaf turns. From then on it opens the post
//
// What there is four or eight of came in its file once (flock()).
//
// Between the porter's desk and the rack of names stands a man no name is given for, a museum's scan (bellhall.py nobody()), and let into the wall over the desk is a piece of a Roman
// one, three red panels as like each other as the four doors are, from a villa dug up at Boscoreale (OLD). Where both are from is in world-models/town/SOURCES.md.
import { shaft, steam, sparks } from './air.js';
import { paper, wicks } from './many.js';
import { KIND, PAINTS } from './paints.js';
import { photographed } from './sets.js';

const MID = 126.625;
const END = -12.4;
const U = [-1.545, -0.515, 0.515, 1.545];
const DOORS = U.map((u) => MID - u);                                   // z of each, the first to the left as one faces them

// The eight names, and three rings that are nobody's own: 8 is what a door without a name has, 9 asks for leave, 10 is the error's.
//   beat  when it is struck, seconds from the first    ring  how long till it has fallen to a third    swing  how often it goes over and back in a second
//   pitch  how close its waves stand                   lobes  the outline of its rings, 0 is round     arc  how far it swings, radians
//   size  how wide and how high its bell is: a bell without a name is like the three beside it, and grows or shrinks into the one it is given
const VOICES = [
  { name: 'Danger Zone', css: '#ff3527', beat: [0, 0.36, 0.72], ring: 0.42, swing: 2.7, pitch: 9, lobes: 8, arc: 0.62, size: [0.88, 0.92] },
  { name: 'Cool Cat', css: '#16d2c2', beat: [0], ring: 2.6, swing: 0.55, pitch: 2.2, lobes: 0, arc: 0.78, size: [1.16, 1.02] },
  { name: 'Golden Hour', css: '#ffcc1c', beat: [0, 1.1, 2.2], ring: 1.1, swing: 0.9, pitch: 3.4, lobes: 6, arc: 0.55, size: [1.0, 1.0] },
  { name: 'Long Goodbye', css: '#9a58ff', beat: [0], ring: 3.6, swing: 0.8, pitch: 4.6, lobes: 3, arc: 0.70, size: [1.06, 1.22] },
  { name: 'Short Fuse', css: '#ff7a14', beat: [0, 0.11, 0.22, 0.33, 0.44, 0.55], ring: 0.16, swing: 4.6, pitch: 13, lobes: 12, arc: 0.26, size: [0.66, 0.72] },
  { name: 'Second Wind', css: '#58dd45', beat: [0, 2.0], ring: 0.62, swing: 1.6, pitch: 5.5, lobes: 4, arc: 0.58, size: [0.90, 1.08] },
  { name: 'Night Shift', css: '#3d78ff', beat: [0, 0.75], ring: 1.6, swing: 1.1, pitch: 1.6, lobes: 5, arc: 0.60, size: [1.22, 1.16] },
  { name: 'Three Cheers', css: '#ff58ad', beat: [0, 0.2, 0.9, 1.1, 1.8, 2.0], ring: 0.30, swing: 2.0, pitch: 7, lobes: 7, arc: 0.48, size: [0.76, 0.80] },
  { name: 'bash', css: '#a49d90', beat: [0], ring: 0.7, swing: 1.4, pitch: 5, lobes: 0, arc: 0.40, size: [0.90, 0.90] },
  { name: 'approval', css: '#ffc24a', beat: [0, 0.28], ring: 0.9, swing: 2.0, pitch: 10, lobes: 2, arc: 0.34 },
  { name: 'error', css: '#d0201c', beat: [0, 0.16], ring: 0.24, swing: 3.4, pitch: 17, lobes: 16, arc: 0.20 },
];
const [BASH, ASK, FAIL] = [8, 9, 10];
const SPAN = 5;                                                       // seconds a slate is wide
const env = (v, t) => VOICES[v].beat.reduce((e, b) => (t > b ? Math.max(e, Math.exp(-(t - b) / VOICES[v].ring)) : e), 0);
const sway = (v, t) => { const { beat, ring, swing, arc } = VOICES[v]; return arc * beat.reduce((a, b, i) => (t > b ? a + (i ? 0.45 : 1) * Math.exp(-(t - b) / (ring * 1.5 + 0.35)) * Math.sin(6.2832 * swing * (t - b)) : a), 0); };
const lasts = (v) => VOICES[v].beat.at(-1) + VOICES[v].ring * 5 + 1.2;
const fl = (x) => Number(x).toFixed(4);
const linear = (css) => [1, 3, 5].map((i) => { const c = parseInt(css.slice(i, i + 2), 16) / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
const N = VOICES.length;
const TABLE = 'const vec3 VC[' + N + '] = vec3[' + N + '](' + VOICES.map((v) => 'vec3(' + linear(v.css).map(fl).join(', ') + ')').join(', ') + ');\n';
const SCORE = TABLE + 'const float BEAT[' + N * 6 + '] = float[' + N * 6 + '](' + VOICES.flatMap((v) => Array.from({ length: 6 }, (_, i) => fl(v.beat[i] ?? 99))).join(', ') + ');\n'
  + 'const vec3 HOW[' + N + '] = vec3[' + N + '](' + VOICES.map((v) => 'vec3(' + [v.ring, v.pitch, v.lobes].map(fl).join(', ') + ')').join(', ') + ');\n'
  + 'float env(int v, float t) { float e = 0.0; for (int i = 0; i < 6; i++) { float d = t - BEAT[v * 6 + i]; if (d > 0.0) e = max(e, exp(-d / HOW[v].x)); } return e; }\n';

// As bellhall.py has him: how tall with his foot, which way he looks, where he stands and how high. And the old piece: the wall's bay it is in, its foot, and how large it hangs against EDGE,
// which is the line it broke along, traced from the museum's photograph, in metres from its lower left with 1.474 for its height.
const BUST = { high: 0.58, gaze: (126 * Math.PI) / 180, foot: 1.12 };
const ARCH = -7.765;                                                  // the middle of the arch behind him, as wide as the rack of names leaves it
const PIECE = { bay: -6.82, y: 1.46, size: 0.95, wide: 0.858, high: 1.474 };
const EDGE = [
  [0.005, 1.361], [0.004, 1.32], [0.005, 1.271], [0.002, 1.234], [0.006, 1.201], [0.012, 1.149], [0.015, 1.077], [0.015, 0.871], [0.019, 0.664], [0.021, 0.499], [0.024, 0.334], [0.024, 0.194],
  [0.015, 0.157], [0.009, 0.128], [0.015, 0.104], [0.024, 0.083], [0.031, 0.058], [0.024, 0.038], [0.016, 0.023], [0.027, 0.008], [0.051, 0.009], [0.097, 0.012], [0.15, 0.023], [0.171, 0.009],
  [0.195, 0.004], [0.216, 0.005], [0.237, 0.019], [0.249, 0.005], [0.286, 0.01], [0.315, 0.019], [0.369, 0.021], [0.429, 0.025], [0.486, 0.025], [0.503, 0.013], [0.54, 0.009], [0.573, 0.016],
  [0.591, 0.027], [0.606, 0.038], [0.635, 0.044], [0.659, 0.052], [0.684, 0.053], [0.692, 0.04], [0.734, 0.038], [0.742, 0.021], [0.767, 0.017], [0.775, 0.005], [0.791, 0], [0.806, 0.01],
  [0.835, 0.027], [0.838, 0.066], [0.855, 0.087], [0.858, 0.211], [0.858, 1.141], [0.854, 1.168], [0.84, 1.18], [0.83, 1.213], [0.825, 1.244], [0.808, 1.253], [0.794, 1.245], [0.771, 1.245],
  [0.761, 1.262], [0.757, 1.3], [0.75, 1.337], [0.752, 1.374], [0.744, 1.407], [0.748, 1.44], [0.754, 1.474], [0.691, 1.472], [0.689, 1.443], [0.666, 1.44], [0.653, 1.465], [0.618, 1.466],
  [0.589, 1.469], [0.551, 1.468], [0.546, 1.464], [0.484, 1.462], [0.476, 1.467], [0.377, 1.467], [0.371, 1.46], [0.367, 1.453], [0.34, 1.452], [0.338, 1.46], [0.327, 1.469], [0.294, 1.469],
  [0.276, 1.462], [0.261, 1.468], [0.224, 1.469], [0.216, 1.466], [0.162, 1.466], [0.142, 1.462], [0.068, 1.462], [0.06, 1.455], [0.027, 1.448], [0.02, 1.422], [0.016, 1.394],
];
const HEAD = TABLE + `
vec3 rung(vec3 q, vec3 n_) {                                           // what the four bells throw on a spot, each in the colour it rings in: uCards how strongly, uHot which, eleven to the place; yellow says as much as violet with less
  vec3 sum_ = vec3(0.0); float left_ = uHot + 0.5;
  for (int k = 0; k < 4; k++) { int v = int(mod(left_, ${N}.0)); float say_ = 0.42 / max(0.30, dot(VC[v], vec3(0.30, 0.59, 0.11)) + 0.12); left_ = floor(left_ / ${N}.0) + 0.5; vec3 to_ = vec3(${fl(END + 0.44)}, 2.66, ${fl(DOORS[0])} - 1.03 * float(k)) - q; float d_ = dot(to_, to_); sum_ += VC[v] * say_ * uCards[k] * (0.16 + 0.84 * max(0.0, dot(n_, to_) / sqrt(d_))) / (0.10 + d_); }
  return sum_;
}
float line_(float d, float w, float px_) { return smoothstep(w + px_, w - 0.3 * px_, abs(d)); }
const vec2 EDGE_[${EDGE.length}] = vec2[${EDGE.length}](${EDGE.map((q) => 'vec2(' + q.map(fl).join(', ') + ')').join(', ')});
float broken(vec2 q) {                                                 // how far inside the old piece's edge a spot is, metres of EDGE; well inside it nobody asks how far
  if (q.x > 0.12 && q.x < 0.66 && q.y > 0.15 && q.y < 1.34) return 0.08;
  float d_ = 9.0; float in_ = -1.0; vec2 b = EDGE_[${EDGE.length - 1}];
  for (int i = 0; i < ${EDGE.length}; i++) { vec2 a = EDGE_[i]; vec2 e = b - a; vec2 w = q - a; vec2 r = w - e * clamp(dot(w, e) / dot(e, e), 0.0, 1.0); d_ = min(d_, dot(r, r)); if ((a.y > q.y) != (b.y > q.y) && q.x < e.x * w.y / e.y + a.x) in_ = -in_; b = a; }
  return in_ * sqrt(d_);
}
`;
const KINDS = `
  } else if (kind == ${KIND.bellhallwall}) {                        // a painted wall, black below, panels over it with a reed between, and under the ceiling a line that rings and dies away, again and again
    bool side_ = an.x > an.z; bool back_ = side_ && p.x < ${fl(END + 0.3)}; float y = p.y; float u = side_ ? p.z - ${fl(MID)} : p.x - ${fl(END)}; float wob = 0.0035 * (noise(s * 7.0) - 0.5); float brush = 0.74 + 0.52 * noise(s * vec2(44.0, 19.0)); float old = smoothstep(0.36, 0.66, fbm(s * 1.8 + 21.0)); float ink_ = 1.0 - 0.30 * old;
    vec3 t; rough = 0.60; coat = 0.18;
    if (y > 3.75) { t = GALLERY * 0.62 * (0.80 + 0.34 * grime); vec2 b = vec2(abs(fract(u / 0.86) - 0.5) * 0.86 - 0.34, abs(y - 5.42) - 0.62); float d = max(b.x, b.y); t = mix(t, INK0, 0.8 * line_(d, 0.008, px)); t = mix(t, INK1, 0.6 * line_(y - 4.66, 0.014, px)); if (y < 4.64) t = BLACK * 1.6; }
    else if (y > 3.04) { t = BLACK * (0.80 + 0.5 * grime); float w_ = 1.36; float a = fract(u / w_) * w_; float e_ = exp(-a * 2.7) * smoothstep(0.0, 0.03, a); float v_ = y - 3.20; float amp = 0.105 * e_ + 0.004; float wave = sin(a * 62.0) * amp; t = mix(t, INK0 * brush * 1.1, (back_ ? 0.0 : 1.0) * ink_ * line_(v_ - wave, 0.0060, px * (1.0 + 5.0 * e_))); t = mix(t, INK1, ink_ * (line_(y - 3.056, 0.005, px) + line_(y - 3.352, 0.004, px))); }
    else if (back_) {                                                  // the wall of the four doors is dark all the way up, and its bays are ruled in gold: what the bells throw shows on it
      t = BACKWALL * (0.72 + 0.50 * fbm(s * vec2(1.4, 3.0) + 3.0)); float c = u - (floor(u / 1.03) + 0.5) * 1.03; vec2 b = vec2(abs(c) - 0.468, abs(y - 2.80) - 0.165); float d = max(b.x, b.y) + wob; t = mix(t, INK1, 0.75 * ink_ * line_(d, 0.0032, px)); t = mix(t, INK0, 0.55 * ink_ * line_(d + 0.026, 0.0018, px));
      if (NIGHTLY) { vec2 g = s / 0.105; vec2 id = floor(g); vec2 q_ = fract(g) - 0.5 + 0.6 * (vec2(hash(id), hash(id + 5.0)) - 0.5); t += INK1 * 0.9 * step(0.70, hash(id + 9.0)) * smoothstep(0.060, 0.030, length(q_)) * step(2.66, y); } }
    else if (y > 0.93) {
      t = vPaint.rgb * (0.80 + 0.26 * grime + 0.12 * fbm(s * vec2(1.0, 6.0) + 3.0)); float pitch = 1.24; float c = u - (floor(u / pitch) + 0.5) * pitch; vec2 b = vec2(abs(c) - 0.490, abs(y - 1.985) - 0.925); float d = max(b.x, b.y) + wob;
      t = mix(t, t * FIELD, 0.55 * step(d, -0.004)); t = mix(t, INK0, ink_ * line_(d, 0.0052, px)); t = mix(t, INK2, ink_ * 0.8 * line_(d + 0.032, 0.0020, px));
      float panel_ = floor(u / pitch); float at_ = ${fl(END)} + (panel_ + 0.5) * pitch; bool hid_ = side_ || (p.z > ${fl(MID)} ? abs(at_ + 8.92) < 1.15 : abs(at_ + 7.75) < 2.2); int sort_ = int(mod(panel_ + (side_ ? 1.0 : p.z > ${fl(MID)} ? 0.0 : 2.0) + 30.0, 3.0));      // nothing where a board would cut it in half; and not the same in two panels running
      if (!hid_ && sort_ == 1) { vec2 q_ = vec2(c, y - 2.40); vec2 b_ = q_ - vec2(0.0, 0.004 * sin(q_.x * 60.0)); float sw_ = min(length((q_ - vec2(0.0, -0.01)) / vec2(0.060, 0.034)) - 1.0, length((q_ - vec2(0.056, 0.020)) / vec2(0.026, 0.022)) - 1.0) * 0.03; sw_ = min(sw_, max(abs(q_.y + 0.035 + 0.55 * (q_.x + 0.07)) - 0.010, abs(q_.x + 0.085) - 0.050)); sw_ = min(sw_, max(abs(q_.y - 0.018) - 0.0045 * (1.0 - (q_.x - 0.078) / 0.028), abs(q_.x - 0.090) - 0.014)); t = mix(t, INK2, ink_ * smoothstep(px, -px, sw_)); vec2 m_ = q_ - vec2(0.10, 0.02); float r_ = length(m_); t = mix(t, INK0 * brush, ink_ * step(abs(m_.y), m_.x * 0.80) * step(r_, 0.25) * step(0.045, r_) * line_(fract(r_ / 0.05) * 0.05 - 0.025, 0.0038, px)); t = mix(t, INK2 * brush, ink_ * step(abs(q_.x), 0.20) * line_(q_.y + 0.056 + 0.02 * sin(q_.x * 9.0), 0.0034, px)); }      // a bird on a twig, singing one way
      if (!hid_ && sort_ == 2) { vec2 q_ = vec2(c, y - 2.36); float fork_ = max(abs(abs(q_.x) - 0.026) - 0.0058, abs(q_.y - 0.050) - 0.085); vec2 f_ = q_ - vec2(0.0, -0.035); fork_ = min(fork_, max(abs(length(f_) - 0.026) - 0.0058, f_.y)); fork_ = min(fork_, max(abs(q_.x) - 0.0062, abs(q_.y + 0.095) - 0.036)); fork_ = min(fork_, length(q_ - vec2(0.0, -0.137)) - 0.0105); t = mix(t, INK2, ink_ * smoothstep(px, -px, fork_)); float x_ = abs(q_.x) - 0.060; t = mix(t, INK0 * brush, ink_ * step(0.0, x_) * step(x_, 0.15) * step(abs(q_.y - 0.075), 0.105 - 0.35 * x_) * line_(fract(x_ / 0.040) * 0.040 - 0.020 + 0.10 * (q_.y - 0.075) * (q_.y - 0.075) / 0.08, 0.0036, px)); }      // a fork that has been struck
      if (!hid_ && sort_ == 0) { vec2 q_ = vec2(c, y - 2.36); float r_ = length(q_); float up_ = step(0.0, q_.y + 0.06); t = mix(t, INK0 * brush, ink_ * up_ * step(r_, 0.29) * step(0.055, r_) * line_(fract(r_ / 0.058) * 0.058 - 0.029, 0.0045 * (1.0 - 2.2 * r_), px)); float hh = clamp((-q_.y + 0.030) / 0.100, 0.0, 1.0); float bell_ = max(abs(q_.x) - (0.024 * smoothstep(0.0, 0.25, hh) + 0.010 * hh + 0.026 * pow(hh, 5.0)), abs(q_.y + 0.020) - 0.050); bell_ = min(bell_, length(q_ - vec2(0.0, -0.078)) - 0.0085); bell_ = min(bell_, abs(length(q_ - vec2(0.0, 0.037)) - 0.0085) - 0.0025); t = mix(t, INK2, ink_ * smoothstep(px, -px, bell_)); }      // in each a small bell, and its rings
      if (side_ || p.z < ${fl(MID)} || abs(p.x + 8.68) > 0.30) { float raise_ = !side_ && p.z > ${fl(MID)} && abs(p.x + 6.82) < 0.90 ? 0.155 : 0.0; float y_ = y; float y = y_ - raise_; float g_ = abs(c) - 0.62; float up_ = step(1.055, y) * step(y_, 2.96); float st = 0.0045 + 0.004 * smoothstep(0.02, 0.0, abs(fract(y / 0.31) - 0.5) * 0.31); t = mix(t, INK2 * brush, ink_ * up_ * line_(g_ + 0.0, st, px)); float v_ = y / 0.155; vec2 q_ = vec2(abs(g_) - 0.034, (fract(v_) - 0.5) * 0.155 - 0.55 * abs(g_)); float lf = length(q_ * vec2(1.0, 2.6)) - 0.032; float whole_ = (floor(v_) + 0.5) * 0.155; t = mix(t, LEAFY * brush, ink_ * step(1.16, whole_) * step(whole_ + raise_, 2.90) * smoothstep(px, -0.0015, lf)); { float n_ = (y - 0.965) / 0.095; float urn_ = max(abs(g_) - mix(0.020, 0.040, smoothstep(0.0, 0.75, n_)) - 0.007 * step(0.84, n_), abs(n_ - 0.5) * 0.095 - 0.0475); t = mix(t, INK0 * brush, ink_ * smoothstep(px, -px, urn_)); t = mix(t, INK1, ink_ * smoothstep(px, -px, urn_) * step(abs(n_ - 0.52), 0.05)); } t = mix(t, INK0, ink_ * up_ * smoothstep(0.009 + px, 0.007, length(vec2(g_, (fract(y / 0.31) - 0.5) * 0.31)))); }
      float gone = fbm(s * 0.86 + 63.0); float ragged = 0.800 + 0.030 * noise(s * 8.0); float off = smoothstep(ragged, ragged + 0.006 + px, gone); off *= side_ ? 0.0 : 1.0; t = mix(t, vec3(0.40, 0.34, 0.27) * (0.75 + 0.45 * grime + ga.r) * (1.0 - 0.45 * smoothstep(ragged + 0.03, ragged, gone)), off); h -= 0.004 * off; rough = mix(rough, 0.95, off); coat *= 1.0 - off;
    } else {
      t = BLACK * (0.95 + 0.75 * fbm(s * vec2(2.4, 5.0))) * (1.0 + 0.5 * smoothstep(0.55, 0.75, fbm(s * vec2(0.9, 2.2) + 11.0))); float pitch = 1.24; float c = u - (floor(u / pitch) + 0.5) * pitch; vec2 b = vec2(abs(c) - 0.490, abs(y - 0.53) - 0.245); float d = max(b.x, b.y) + wob; t = mix(t, INK0 * 0.9, 0.85 * ink_ * line_(d, 0.0040, px)); t = mix(t, INK1, 0.6 * ink_ * line_(d + 0.026, 0.0018, px)); { float a_ = abs(c); float s_ = clamp((a_ - 0.085) / 0.335, 0.0, 1.0); float in_ = step(0.085, a_) * step(a_, 0.42); float sag_ = 0.640 - 0.105 * sin(3.14159 * s_) ; float bead_ = 0.0042 + 0.0050 * smoothstep(0.35, 0.05, abs(fract(s_ * 11.0) - 0.5)) * sin(3.14159 * s_); t = mix(t, LEAFY * 1.25 * brush, 0.9 * ink_ * in_ * smoothstep(bead_ + px, bead_ - 0.3 * px, abs(y - sag_))); t = mix(t, INK0 * 1.1, 0.9 * ink_ * smoothstep(0.013 + px, 0.012, min(length(vec2(a_ - 0.42, y - 0.640)), length(vec2(a_ - 0.085, y - 0.640))))); vec2 m_ = vec2(c, y - 0.560); float r_ = length(m_); float badge_ = NIGHTLY ? max(r_ - 0.052, 0.046 - length(m_ - vec2(0.022, 0.012))) : min(abs(r_ - 0.052) - 0.0030, max(r_ - 0.036 * (0.72 + 0.28 * cos(8.0 * atan(m_.y, m_.x))), -1.0)); t = mix(t, INK1 * brush, 0.9 * ink_ * smoothstep(px, -px, badge_)); if (NIGHTLY) { vec2 g_ = vec2(c, y) / 0.075; vec2 id_ = floor(g_); vec2 q_ = fract(g_) - 0.5 + 0.5 * (vec2(hash(id_), hash(id_ + 5.0)) - 0.5); t += INK1 * 0.55 * step(0.62, hash(id_ + 9.0)) * smoothstep(0.075, 0.030, length(q_)) * step(d, -0.045); } }
      if (y > 0.865) { float up_ = (y - 0.865) / 0.095; t = mix(INK0, INK1, step(0.912, y)) * (NIGHTLY ? 0.46 : 0.80) * (0.82 + 0.3 * grime) * (0.62 + 0.75 * smoothstep(0.0, 0.30, fract(up_ * 2.0)) - 0.42 * smoothstep(0.72, 1.0, fract(up_ * 2.0))); } else t *= mix(0.45, 1.0, smoothstep(0.865, 0.825, y));
      t = mix(t, vec3(0.20, 0.165, 0.125) * (0.6 + 0.6 * noise(s * 26.0)), 0.8 * smoothstep(0.800, 0.810, fbm(s * 1.9 + 51.0) + 0.03 * (noise(s * 34.0) - 0.5))); rough = 0.40; coat = 0.45;
    }
    t *= 1.0 - 0.18 * smoothstep(0.50, 0.82, fbm(vec2(s.x * 5.0, s.y * 0.6) + 21.0)) * smoothstep(1.0, 2.6, y); h += (NIGHTLY ? 0.0009 : 0.0017) * ga.g; col = t * mix(vec3(0.64, 0.58, 0.54), vec3(1.0), smoothstep(0.0, 0.28, y + 0.12 * grime)); if (back_) col *= mix(0.55, 1.0, smoothstep(0.0, 0.06, abs(abs(u - (floor(u / 1.03) + 0.5) * 1.03) - 0.485) + step(2.60, y))); give = (col + 0.022) * rung(p, n0) * 1.7;
  } else if (kind == ${KIND.bellhallfloor}) {                       // small cubes, and let into them the rings that go out from four doors and cross each other
    vec2 q = s + 0.007 * (vec2(noise(s * 5.0), noise(s * 5.0 + 7.0)) - 0.5); float cube = 0.0205; vec2 id = floor(q / cube); vec2 c = fract(q / cube); vec2 at = (id + 0.5) * cube; float tone = hash(id);
    float fine = 1.0 - smoothstep(0.30, 0.95, px / cube); tone = mix(0.5, tone, fine); at = mix(q, at, step(0.5, fine)); float far_ = px * 0.7;
    float d = min(min(at.x - LO.x, HI.x - at.x), min(at.y - LO.z, HI.z - at.y)); vec3 pale = col * (NIGHTLY ? 0.40 + 0.66 * tone : 0.56 + 0.50 * tone) * mix(vec3(1.0), vec3(1.06, 0.88, 0.72), step(0.82, hash(id + 3.0)) * fine); vec3 st = pale; float out_ = at.x - ${fl(END + 0.66)};
    if (d > 0.30) { float best = 0.0; for (int k = 0; k < 4; k++) { vec2 m = at - vec2(${fl(END + 0.66)}, ${fl(DOORS[0])} - 1.03 * float(k)); float r_ = length(m); float gap = k == 0 ? 0.46 : k == 1 ? 0.74 : k == 2 ? 0.37 : 0.96; float w_ = k == 2 ? 0.064 : k == 0 ? 0.060 : 0.078; float reach_ = k == 0 ? 3.4 : k == 1 ? 6.4 : k == 2 ? 4.2 : 7.2; float gone_ = clamp(3.0 - 2.4 * r_ / reach_, 0.0, 1.0); float w2_ = w_ * 0.5 * (1.15 - 0.5 * r_ / reach_); float on_ = smoothstep(w2_ + far_, w2_ - min(far_, w2_ * 0.5), abs(fract(r_ / gap) - 0.5) * gap) * step(r_, reach_) * mix(gone_, step(hash(id + 7.0 * float(k)), gone_), fine) * pow(w2_ / (w2_ + far_ * (1.0 - fine)), 0.12); vec3 dye_ = k == 0 ? RING0 : k == 1 ? RING1 : k == 2 ? RING2 : RING3; if (on_ > 0.01) { st = mix(st, dye_ * (0.80 + 0.75 * tone), on_ * (best > 0.0 ? mix(0.5, step(0.5, mod(id.x + id.y, 2.0)), fine) : 1.0)); best = 1.0; } } }
    { vec2 m = at - vec2(-6.30, ${fl(MID)}); float r_ = length(m); if (r_ < 0.778) { vec2 q_ = vec2(-m.y, -m.x) / 1.55 + vec2(0.0, 0.0); st = pale; float hh = clamp((-q_.y + 0.085) / 0.170, 0.0, 1.0); float bell_ = max(abs(q_.x) - (0.044 * smoothstep(0.0, 0.25, hh) + 0.020 * hh + 0.046 * pow(hh, 5.0)), abs(q_.y) - 0.085); bell_ = min(bell_, length(q_ - vec2(0.0, -0.103)) - 0.017); bell_ = min(bell_, abs(length(q_ - vec2(0.0, 0.100)) - 0.017) - 0.007); float soft_ = far_ + 0.002; st = mix(st, INKF * (0.8 + 1.0 * tone), smoothstep(soft_, -soft_, bell_ * 1.55)); for (int k = 0; k < 4; k++) { float ring_ = 0.300 + 0.092 * float(k) + (k == 0 ? 0.014 * cos(8.0 * atan(m.y, m.x)) : k == 2 ? 0.010 * cos(3.0 * atan(m.y, m.x)) : k == 3 ? 0.012 * cos(6.0 * atan(m.y, m.x)) : 0.0); vec3 dye_ = k == 0 ? RING0 : k == 1 ? RING1 : k == 2 ? RING2 : RING3; st = mix(st, dye_ * (0.85 + 0.75 * tone), smoothstep(0.022 + soft_, 0.022 - soft_, abs(r_ - ring_))); } st = mix(st, INKF * (0.8 + 1.0 * tone), smoothstep(0.021 + soft_, 0.021 - soft_, abs(r_ - 0.690)) + smoothstep(0.011 + soft_, 0.011 - soft_, abs(r_ - 0.765))); } }
    if (d <= 0.30) { float run = min(at.x - LO.x, HI.x - at.x) < min(at.y - LO.z, HI.z - at.y) ? at.y : at.x; float a = fract(run / 0.46) * 0.46; float w_ = 0.205 + 0.060 * exp(-a * 6.0) * sin(a * 82.0); float dark_ = step(d, 0.09) + step(abs(d - 0.302), 0.021); st = mix(st, INKF * (0.7 + 1.2 * tone), min(1.0, dark_)); st = mix(st, RING0 * (0.7 + 0.7 * tone), step(abs(d - w_), 0.027) * step(0.10, d)); }
    float j = smoothstep(0.02, 0.11 + px / cube, min(min(c.x, 1.0 - c.x), min(c.y, 1.0 - c.y))); j = mix(0.90, j, fine); float gone = step(0.990, hash(id + 11.0)) * fine; float stain = smoothstep(0.52, 0.80, fbm(s * 1.4 + 3.0)); float path = smoothstep(1.25, 0.2, abs(s.y - uDoor.y) - 0.35 * noise(s * 0.9)); path = max(path, smoothstep(1.5, 0.5, abs(out_ - 0.45)));
    st *= (1.0 - 0.30 * stain * (1.0 - 0.6 * path)) * mix(0.80, 0.97, path); col = mix(vec3(0.16, 0.14, 0.12), st, j * (1.0 - gone)); rough = mix(0.95, mix(0.46, 0.24, path) + 0.10 * tone, j); coat = 0.50 * j; h = (0.0011 * j + 0.0009 * tone - 0.002 * gone) * fine; deep = mix(0.84, 1.0, j);
    { vec2 e_ = abs(p.xz - vec2(-6.70, 128.45)) - vec2(0.70, 0.27); vec2 f_ = abs(p.xz - vec2(-6.90, 124.75)) - vec2(0.93, 0.22); float sh = min(length(max(e_, 0.0)), length(max(f_, 0.0))); col *= mix(0.50, 1.0, smoothstep(0.0, 0.16, sh)); }
    give = (col + 0.010) * rung(p, n0) * 1.5;
  } else if (kind == ${KIND.bellhallpaint}) {                       // boards painted many times over: the brush shows, corners are down to an older coat and to the wood, hands have darkened it round what they take hold of
    vec2 g = seed > 0.5 ? s.yx : s; float br_ = noise(vec2(g.x * 6.0 + seed * 9.0, g.y * 170.0)) * (1.0 - smoothstep(0.002, 0.009, px)); float cloud = fbm(s * 2.1 + seed * 13.0); vec3 pt = col * (0.84 + 0.22 * cloud + 0.10 * br_);
    float board_ = step(vPaint.a, 0.37); float knock = clamp(edge * smoothstep(0.36, 0.54, noise(s * 17.0 + seed * 30.0)) + smoothstep(0.862, 0.868, fbm(s * 7.0 + 17.0) + 0.06 * noise(s * 60.0)) * (1.0 - board_) * 0.0, 0.0, 1.0); float deep_ = smoothstep(0.50, 0.62, noise(s * 23.0 + 5.0)); pt = mix(pt, pt * 1.5 + 0.012, edge * 0.7); col = mix(pt, mix(vec3(0.30, 0.25, 0.19), vec3(0.20, 0.12, 0.07), deep_) * (0.7 + 0.5 * br_), knock * 0.88);
    col *= mix(0.66, 1.0, smoothstep(0.0, 0.42, p.y - 0.10 + 0.10 * grime)); float craze = (1.0 - board_) * smoothstep(0.030, 0.0, abs(noise(s * vec2(48.0, 30.0) + seed * 8.0) - 0.5)) * (1.0 - smoothstep(0.0012, 0.004, px)); col *= 1.0 - 0.05 * craze; if (board_ > 0.5) col = mix(col, vec3(0.17, 0.165, 0.155), (NIGHTLY ? 0.07 : 0.16) * smoothstep(0.42, 0.80, fbm(vec2(s.x * 2.3, s.y * 4.0) + seed * 9.0)));      // a slate that has been wiped with a sleeve
    rough = mix(0.42, 0.58, board_) + 0.14 * cloud + 0.4 * knock; coat = mix(0.17, 0.22, board_) * (1.0 - knock); h = 0.00005 * br_ - 0.0010 * knock; give = (col + 0.008) * rung(p, n0) * 1.7;
  } else if (kind == ${KIND.bellhallwood}) {                        // ash and chestnut, planed: long open grain in arches, oiled
    vec2 g = seed > 0.5 ? s.yx : s; float bend_ = 0.030 * noise(vec2(g.x * 0.9, g.y * 2.0) + seed * 11.0); float arch_ = (g.y + bend_) * 34.0 + 3.4 * noise(vec2(g.x * 1.1 + seed * 40.0, g.y * 7.0)) + 0.7 * noise(vec2(g.x * 5.0, g.y * 40.0)); float year = abs(fract(arch_) - 0.5) * 2.0; year = mix(0.5, smoothstep(0.10, 0.95, year), 1.0 - smoothstep(0.004, 0.018, px)); float broad = fbm(vec2(g.x * 0.8, (g.y + bend_) * 7.0) + seed * 23.0); float near_ = 1.0 - smoothstep(0.0012, 0.0060, px);
    float pore = smoothstep(0.60, 0.80, noise(vec2(g.x * 22.0, g.y * 560.0) + seed * 5.0)) * near_ * (0.4 + 0.6 * year); col *= (0.72 + 0.17 * year + 0.52 * broad) * (1.0 - 0.34 * pore); col = mix(col, col * vec3(0.52, 0.44, 0.40), 0.65 * smoothstep(0.52, 0.80, grime) + 0.35 * smoothstep(0.30, 0.0, p.y)); col = mix(col, col * 1.75 + 0.018, edge * (0.45 + 0.55 * noise(s * 24.0))); rough += 0.16 * (1.0 - broad) * smoothstep(0.4, 0.7, grime); coat = 0.60; h = 0.0004 * year - 0.00022 * pore; coat *= 1.0 - 0.5 * pore; give = col * rung(p, n0) * 1.4;
  } else if (kind == ${KIND.bellhallbell}) {                        // bell metal: turned lines round it, verdigris in what looks down and under the rims, bright where the clapper and hands come
    float up_ = vO.y; float turn_ = noise(vec2(up_ * 900.0, 3.0)) * (1.0 - smoothstep(0.0008, 0.003, px)); float pat = smoothstep(0.42, 0.74, fbm(s * 5.0 + 3.0)) * (1.0 - edge); col = mix(col * (0.80 + 0.36 * grime) * (0.94 + 0.12 * turn_), PATINA, pat * 0.50); metal *= 1.0 - 0.6 * pat; rough = mix(rough + 0.07 * turn_, 0.70, pat * 0.8); col = mix(col, col * 1.4, edge); give = (col * 0.6 + 0.02) * rung(p, n0) * 0.55;
  } else if (kind == ${KIND.bellhallvoice}) {                       // what has its door's colour: enamel, and where it is rough, wool in two colours twisted
    float code_ = floor(tone_ * 56.0); int v_ = int(code_ / 5.0 + 0.01); float slot_ = mod(code_ + 0.01, 5.0); vec3 dye_ = VC[v_]; float on_ = slot_ > 3.5 ? (v_ == ${ASK} ? 1.0 : 0.0) : (v_ == ${ASK} ? 0.0 : uCards[int(slot_)]); bool wool_ = vPaint.a > 0.8; dye_ = mix(dye_, vec3(dot(dye_, vec3(0.33))), DULL);
    if (wool_) { float tw = fract(s.y * 17.0 + atan(vNo.z, vNo.x) * 0.15915); float fibre = noise(s * vec2(420.0, 120.0)) * (1.0 - smoothstep(0.001, 0.005, px)); col = mix(dye_ * 0.72, dot(VC[v_], vec3(0.30, 0.59, 0.11)) > 0.45 ? vec3(0.055, 0.040, 0.036) : vec3(0.62, 0.55, 0.43), smoothstep(0.46, 0.50, tw) * smoothstep(1.0, 0.96, tw)) * (0.72 + 0.50 * fibre) * (0.82 + 0.3 * grime); h = 0.0009 * fibre; coat = 0.0; give = dye_ * on_ * 0.16; }
    else { float cr = fbm(s * 9.0 + 4.0); bool tag_ = slot_ > 3.5 && v_ != ${ASK} && (p.x < -7.9 || p.z > 126.0); if (tag_ && NIGHTLY) dye_ = max(vec3(0.0), mix(vec3(dot(dye_, vec3(0.30, 0.59, 0.11))), dye_, 1.12)); col = dye_ * (v_ == ${ASK} && on_ < 0.5 ? 0.10 : tag_ && NIGHTLY ? 0.022 : 0.50) * (0.80 + 0.34 * cr); float chip = edge * smoothstep(0.62, 0.72, noise(s * 60.0)); col = mix(col, vec3(0.42, 0.30, 0.14), chip); coat = tag_ ? (NIGHTLY ? 0.02 : 0.12) : 0.60; rough = (tag_ ? (NIGHTLY ? 0.86 : 0.46) : 0.20) + 0.10 * cr; float nv_ = max(dot(n0, -way), 0.0); give = dye_ * ((tag_ ? (NIGHTLY ? 0.30 : 0.055) : GLOWS) + on_ * (tag_ ? 0.05 : 0.34 + 0.40 * pow(1.0 - nv_, 2.0))); if (slot_ < 3.5 && v_ != ${ASK} && p.y > 2.40) { vec2 mid_ = p.xz - vec2(${fl(END + 0.38)}, ${fl(DOORS[0])} - 1.03 * floor(slot_ + 0.01)); float in_ = step(dot(n0.xz, mid_), 0.0) * step(0.055, length(mid_)); float round_ = mix(0.62 + 0.55 * max(0.0, dot(n0, normalize(vec3(0.75, 0.45, 0.40)))), mix(0.16, 1.0, smoothstep(2.84, 2.60, p.y)), in_); col *= round_; give *= mix(1.0, round_, 0.8); coat = mix(0.9, 0.15, in_); rough = mix(0.16, 0.5, in_); } if (v_ == ${ASK} && on_ > 0.5) { col = vec3(0.05); give = mix(vec3(0.95, 0.34, 0.07), vec3(1.0, 0.80, 0.46), pow(nv_, 2.4)) * (0.34 + 0.60 * pow(nv_, 3.0)) * (0.92 + 0.12 * cr) + vec3(1.0, 0.86, 0.60) * 1.5 * smoothstep(0.90, 0.985, nv_); coat = 0.25; if (p.y > 2.7) { vec3 at_ = vec3(-8.15, 3.165, ${fl(MID)}) - p; float off_ = length(cross(way, at_)); give = vec3(1.0, 0.62, 0.26) * (0.13 + 0.80 * exp(-off_ * off_ * 130.0)) + vec3(1.0, 0.88, 0.62) * 1.5 * smoothstep(0.030, 0.016, off_); coat = 0.7; } } }
  } else if (kind == ${KIND.bellhallsky}) {                         // over the glass
    vec2 q = p.xz; vec3 t = NIGHTLY ? vPaint.rgb * (0.7 + 0.5 * fbm(q * 0.8)) : mix(vPaint.rgb, vec3(0.95, 0.95, 0.93), 0.85 * smoothstep(0.44, 0.70, fbm(q * vec2(1.5, 2.2) + 4.0))); if (NIGHTLY) { vec2 g = q / 0.12; vec2 id = floor(g); t += step(0.72, hash(id)) * smoothstep(0.075, 0.02, length(fract(g) - 0.5 + 0.6 * (vec2(hash(id + 1.0), hash(id + 2.0)) - 0.5))) * vec3(0.9, 0.86, 0.75); float mo = length(q - vec2(-8.75, 126.95)); t = mix(t, vec3(1.0, 0.94, 0.80), smoothstep(0.185, 0.178, mo)); t += vec3(0.28, 0.28, 0.44) * exp(-mo * 3.4); }
    col = vec3(0.0); give = t * (NIGHTLY ? 0.85 : 1.55); rough = 1.0;
  } else if (kind == ${KIND.bellhallfur}) {                         // a cat's coat in rings, an owl's in barred feathers
    float shut_ = 0.0; float scale_ = 0.0; vec2 q = vec2(vO.x * 60.0 + vO.z * 60.0, vO.y * 60.0); float hair_ = noise((NIGHTLY ? q * vec2(5.0, 1.4) : q * vec2(9.0, 4.0)) + 3.0 * noise(q * 0.4)) * (1.0 - smoothstep(0.0015, 0.006, px)); float bar_ = NIGHTLY ? smoothstep(0.30, 0.55, noise(vec2(q.x * 0.9, floor(vO.y * 95.0) * 3.0))) * smoothstep(0.2, 0.5, abs(fract(vO.y * 95.0) - 0.5) * 2.0) : 0.5; if (NIGHTLY) {                                                    // feathers laid like tiles, each over the row below it: a long tongue with a pale rim, a shaft, and now and then a dark bar
      vec2 b = vec2(atan(vNo.x, vNo.z) * 3.4, vO.y * 62.0) + 0.5 * (vec2(noise(vO.xy * 40.0), noise(vO.zy * 40.0 + 7.0)) - 0.5); float best_ = 0.0; bar_ = 0.25;
      for (int r = 1; r >= 0; r--) { float row = floor(b.y) + float(r); vec2 f_ = vec2(fract(b.x + 0.5 * mod(row, 2.0)) - 0.5, b.y - row); float id_ = hash(vec2(floor(b.x + 0.5 * mod(row, 2.0)), row)); float tip_ = length(vec2(f_.x * 1.05, max(0.0, 0.02 - f_.y) * 0.62)); float in_ = smoothstep(0.52, 0.47, tip_); float rim_ = smoothstep(0.34, 0.48, tip_); float shaft_ = smoothstep(0.045, 0.0, abs(f_.x)) * step(-0.62, f_.y); float v_ = (0.42 + 0.34 * id_ + 0.42 * rim_ - 0.30 * shaft_ - 0.34 * step(0.62, id_) * smoothstep(0.16, 0.06, abs(f_.y + 0.22))) * mix(0.55, 1.0, smoothstep(0.75, -0.15, f_.y)); bar_ = mix(bar_, v_, in_); } }
    if (NIGHTLY) {                                                    // and what an owl has that a tiled jar has not: two discs round the eyes, a bib of dark drops, wings folded over its sides
      vec3 w_ = vO - vec3(-7.06, 1.046, 128.66); vec3 o_ = vec3(dot(w_, vec3(-0.9613, 0.0, -0.2756)), w_.y, dot(w_, vec3(0.2756, 0.0, -0.9613))); float front_ = smoothstep(0.004, 0.022, o_.z); vec2 e_ = vec2(abs(o_.x) - 0.032, o_.y - 0.249); float r_ = length(e_ * vec2(1.0, 0.86)); float disc_ = front_ * smoothstep(0.046, 0.043, r_); float ray_ = noise(vec2(atan(e_.y, e_.x) * 11.0, 2.0));
      vec3 dark_ = vec3(0.075, 0.058, 0.062); vec3 pale_ = vec3(0.66, 0.56, 0.47); vec3 brown_ = vec3(0.25, 0.165, 0.125); vec3 f_ = mix(dark_, brown_, bar_ * 1.25); f_ = mix(f_, pale_, 0.55 * smoothstep(0.80, 0.95, bar_));
      float bib_ = front_ * smoothstep(0.070, 0.056, abs(o_.x) * (1.0 + 0.6 * abs(o_.y - 0.12))) * smoothstep(0.205, 0.190, o_.y); vec2 d_ = vec2(o_.x * 74.0 + 0.5 * mod(floor(o_.y * 46.0), 2.0), o_.y * 46.0); vec2 q_ = fract(d_) - 0.5; float drop_ = smoothstep(0.30, 0.16, length(q_ * vec2(1.5, 0.75)) + 0.12 * q_.y); f_ = mix(f_, mix(pale_ * (0.78 + 0.3 * hair_), dark_ * 1.6, 0.85 * drop_), bib_);
      f_ = mix(f_, mix(pale_ * (0.60 + 0.55 * ray_), brown_, smoothstep(0.018, 0.030, r_) * 0.45), disc_); f_ = mix(f_, dark_, front_ * smoothstep(0.0042, 0.0018, abs(r_ - 0.0445)) * step(0.196, o_.y)); f_ = mix(f_, pale_ * 1.15, front_ * smoothstep(0.0075, 0.004, abs(abs(o_.x) - 0.004 - 0.42 * (o_.y - 0.262))) * step(0.262, o_.y) * step(o_.y, 0.305)); f_ = mix(f_, dark_ * 1.4, step(0.300, o_.y) * 0.8);
      vec2 k_ = vec2(abs(o_.x) - 0.031, o_.y - 0.252); float eye_ = length(k_); if (o_.z > 0.056 && eye_ < 0.0182) { float spoke_ = noise(vec2(atan(k_.y, k_.x) * 9.0, eye_ * 300.0)); f_ = mix(vec3(0.95, 0.50, 0.07), vec3(1.0, 0.76, 0.22), smoothstep(0.008, 0.016, eye_)) * (0.62 + 0.45 * spoke_); f_ = mix(vec3(0.004), f_, smoothstep(0.0094 - px, 0.0100 + px, eye_)); f_ *= smoothstep(0.0180, 0.0158, eye_); vec2 g_ = vec2(o_.x, o_.y) - vec2(o_.x > 0.0 ? 0.0350 : -0.0270, 0.2572); f_ += vec3(1.6, 1.4, 1.1) * smoothstep(0.0030, 0.0022, length(g_)); shut_ = 1.0; }
      if (vO.x < -10.0) {                                             // the dragon: scales like tiles down its sides, a paler belly, and a wing whose skin is thin
        vec2 b = s * vec2(74.0, 88.0); float row = floor(b.y); b.x += 0.5 * mod(row, 2.0); vec2 c_ = fract(b) - vec2(0.5, 0.12); float id_ = hash(vec2(floor(b.x), row)); float r_ = length(c_ * vec2(1.05, 0.92)); float far_ = smoothstep(0.004, 0.014, px); float sc_ = mix(smoothstep(0.66, 0.44, r_), 0.75, far_);
        vec3 back_ = vec3(0.030, 0.120, 0.115); vec3 lit_ = vec3(0.070, 0.260, 0.250); vec3 belly_ = vec3(0.52, 0.34, 0.16); f_ = mix(belly_, mix(lit_, back_, smoothstep(0.30, 0.62, tone_)), smoothstep(0.06, 0.26, tone_)); f_ *= (0.70 + 0.38 * sc_) * (0.78 + 0.50 * mix(id_, 0.5, far_)); f_ = mix(f_, vec3(0.62, 0.44, 0.18), 0.30 * (1.0 - far_) * smoothstep(0.30, 0.52, r_) * smoothstep(0.66, 0.54, r_));
        float skin_ = smoothstep(0.74, 0.86, tone_); vec3 w2_ = vO - vec3(-11.09, 0.472, 128.545); vec2 l_ = vec2(dot(w2_, vec3(0.9397, 0.0, -0.3420)) + 0.046, dot(w2_, vec3(0.3420, 0.0, 0.9397)) - 0.006); float an_ = atan(l_.y, l_.x); float from_ = length(l_); float rib_ = min(abs(an_ + 0.326), min(abs(an_ + 0.02), abs(an_ - 0.326))) * from_; vec3 web_ = mix(vec3(0.34, 0.085, 0.100), vec3(0.17, 0.040, 0.062), smoothstep(0.0, 0.020, rib_)) * (0.75 + 2.4 * from_); web_ = mix(web_, vec3(0.46, 0.26, 0.15), smoothstep(0.0048, 0.0022, rib_)); web_ *= 0.86 + 0.24 * noise(s * vec2(120.0, 120.0)); f_ = mix(f_, web_, skin_); scale_ = sc_ * (1.0 - skin_) * (1.0 - far_); shut_ = 0.45; }
      col = f_; } else col = mix(col * 0.30, vec3(0.80, 0.42, 0.15), tone_ * (0.55 + 0.6 * bar_)); if (shut_ < 0.1) { col *= NIGHTLY ? 0.68 + 0.55 * hair_ : 0.82 + 0.34 * hair_; h = 0.0007 * hair_; coat = 0.0; rough = 0.95; } else { coat = shut_; rough = shut_ > 0.9 ? 0.10 : 0.42; h = 0.0011 * scale_; }
`;
const INK = {
  day: { INK0: '#a8301f', INK1: '#c9a254', INK2: '#2a2320', LEAFY: '#4a5a34', BLACK: '#342b27', FIELD: '#fff0cf', GALLERY: '#d8c49a', BACKWALL: '#2b2524', RING0: '#b02a1c', RING1: '#0f756e', RING2: '#5f3a9c', RING3: '#cc8412', INKF: '#2b2826' },
  night: { INK0: '#c08a48', INK1: '#c99a50', INK2: '#7a5fa8', LEAFY: '#4f8a84', BLACK: '#221b2c', FIELD: '#c8bfe0', GALLERY: '#5c4658', BACKWALL: '#1b1a33', RING0: '#b02c3c', RING1: '#158a86', RING2: '#6a3fc8', RING3: '#cc8a2c', INKF: '#231f34' },
};
const H = fl(BUST.high);
const [SIN, COS] = [Math.sin(BUST.gaze).toFixed(6), Math.cos(BUST.gaze).toFixed(6)];
const OLD = {
  laid: `  if (uPhotos > 0.5 && kind == ${KIND.bellhallwall} && p.z > HI.z - 0.05 && an.z > 0.6 && p.y > 0.975 && p.y < 2.95) {
    float bay_ = p.x - ${fl(PIECE.bay)}; float hand_ = 0.0035 * (noise(s * 11.0) - 0.5); float thin_ = smoothstep(0.50, 0.85, fbm(s * 5.0 + 3.0) + 0.5 * (ga.r + gb.g));
    vec3 plain_ = vPaint.rgb * (0.80 + 0.26 * grime + 0.12 * fbm(s * vec2(1.0, 6.0) + 3.0)); plain_ *= 1.0 - 0.18 * smoothstep(0.50, 0.82, fbm(vec2(s.x * 5.0, s.y * 0.6) + 21.0)) * smoothstep(1.0, 2.6, p.y);
    if (abs(bay_) < 0.60) {                                           // the bay over the desk: its lines and its bird make way for the old piece, and it hangs between the two vines
      vec3 t = mix(col, mix(plain_, plain_ * FIELD, 0.55 * smoothstep(0.50, 0.44, max(abs(bay_), abs(p.y - 1.985) - 0.435))), step(abs(bay_), 0.530) * step(1.03, p.y));
      vec2 w = vec2(${fl(PIECE.wide * PIECE.size / 2)} - bay_, p.y - ${fl(PIECE.y)}) / ${fl(PIECE.size)};
      if (min(w.x, w.y) > -0.09 && w.x < ${fl(PIECE.wide + 0.09)} && w.y < ${fl(PIECE.high + 0.09)}) {
        float e = broken(w) - 0.0045 + 0.0060 * (noise(s * 46.0) - 0.5) + 0.0030 * (noise(s * 120.0) - 0.5) - 0.017 * smoothstep(0.52, 0.80, noise(s * 8.5 + 31.0));      // here and there the lime laps over its edge
        float jw = 0.013 + 0.044 * smoothstep(0.34, 0.70, fbm(s * 3.3 + 7.0)) + 0.012 * fbm(s * 19.0); float sand_ = fbm(s * 90.0); float lime_ = smoothstep(-jw - 0.004, -jw + 0.003, e + 0.010 * (sand_ - 0.5)); float near_ = smoothstep(-jw - 0.055, -jw, e);
        t *= 1.0 - 0.10 * near_ * (1.0 - lime_);                      // damp has drawn out of the new plaster into the wall round it
        float trowel_ = noise(vec2(s.x * 5.0 + s.y * 9.0, s.y * 46.0 - s.x * 24.0)); vec3 set_ = mix(LIME_, plain_, 0.14) * (0.74 + 0.20 * fbm(s * 9.0) + 0.22 * (trowel_ - 0.5) + 0.30 * (sand_ - 0.5) + 0.40 * (noise(s * 310.0) - 0.5) * (1.0 - smoothstep(0.0010, 0.0035, px))) * (0.86 + 0.28 * grime); t = mix(t, set_, 0.94 * lime_);
        if (e < 0.0 && e > -0.040) t *= 1.0 - 0.26 * smoothstep(-0.003, 0.007, broken(w + vec2(-0.003, 0.010)));      // it stands a finger's breadth proud, and throws a shade under itself
        vec3 old_ = texture2D(uPainting, w / vec2(${fl(PIECE.wide)}, ${fl(PIECE.high)})).rgb; float kept_ = smoothstep(-px * 0.5, px * 0.5, e);
        old_ = OLDTONE_ * (0.93 + 0.14 * grime) * (1.0 + 0.18 * ga.g + 0.12 * gb.b); old_ = mix(old_, LIME_ * (0.75 + 0.70 * noise(s * 90.0)), 0.62 * smoothstep(0.0070, 0.0020, e - 0.006 * noise(s * 60.0)));      // where it broke, its plaster's own section
        col = mix(t, old_, kept_); col *= 1.0 - 0.24 * smoothstep(0.0035, 0.0, abs(e + 0.002));
        h = mix(h, 0.0030 * lime_ * sand_, lime_); h = mix(h, 0.0012 * dot(old_, vec3(0.33)) + 0.0014 * ga.g + 0.006, kept_); rough = mix(rough, 0.94, max(lime_, kept_)); coat *= 1.0 - max(lime_, kept_);
      } else col = t;
      give = (col + 0.022) * rung(p, n0) * 1.7;
    } else if (abs(p.x - ${fl(ARCH)}) < 0.32 && p.y < 2.12) {        // behind him a dark arch in the blue of the four doors, for the marble to stand out from: a fifth, and nobody's
      vec2 c = vec2(p.x - ${fl(ARCH)}, p.y - 1.76); float d = max((c.y < 0.0 ? abs(c.x) : length(c)) - 0.272, 0.985 - p.y) + hand_;
      vec3 t = DOOR_ * (0.62 + 0.80 * fbm(s * 4.0 + 9.0)) * (1.0 + 0.5 * ga.g + 0.3 * gb.b); t = mix(t, plain_ * (NIGHTLY ? 1.6 : 0.55), 0.34 * smoothstep(0.72, 0.92, fbm(s * 6.5 + 41.0) + 0.45 * (ga.r + gb.g)));
      t = mix(t, INK0 * (0.8 + 0.4 * grime), smoothstep(-px, px, d + 0.016)); t = mix(t, INK1, 0.85 * line_(d + 0.034, 0.0026, px)); t = mix(t, plain_, 0.16 * thin_);
      float on_ = smoothstep(px, -px, d); col = mix(col, t, on_); rough = mix(rough, 0.76, on_); h *= 1.0 - 0.6 * on_; give = mix(give, (t + 0.022) * rung(p, n0) * 1.7, on_);
    }
  }
  bool bust_ = kind == ${KIND.carved}; vec3 cast_ = n0; float true_ = 0.0;
  if (bust_) {                                                        // as assay.js has it, but for where his hair, his chin and his foot are
    vec2 g_ = vec2(${SIN}, ${COS}); vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); float up_ = vO.y / ${H}; vec3 o3 = vec3(vO.x * g_.y - vO.z * g_.x, vO.y, vO.x * g_.x + vO.z * g_.y);
    float r2_ = max(dot(o3.xz, o3.xz), 1e-5); float turn_ = atan(o3.x, o3.z); vec2 at_ = vec2(fract(0.5 + turn_ / 6.2831853), up_); ox = vec3(ox.x * g_.y - ox.z * g_.x, ox.y, ox.x * g_.x + ox.z * g_.y); oy = vec3(oy.x * g_.y - oy.z * g_.x, oy.y, oy.x * g_.x + oy.z * g_.y);
    vec2 gx = vec2((o3.z * ox.x - o3.x * ox.z) / r2_ / 6.2831853, ox.y / ${H}); vec2 gy = vec2((o3.z * oy.x - o3.x * oy.z) / r2_ / 6.2831853, oy.y / ${H});
    vec3 m_ = textureGrad(uBust, at_, gx * 1.5, gy * 1.5).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));
    vec3 k_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); cast_ = vec3(k_.x * g_.y + k_.z * g_.x, k_.y, k_.z * g_.y - k_.x * g_.x);
    float loose_ = max(max(smoothstep(0.058, 0.070, abs(o3.x)), smoothstep(0.02, 0.0, o3.z)), smoothstep(0.785, 0.810, up_)) * smoothstep(0.550, 0.590, up_);      // his hair, where the few triangles are farther from the scan than on his face
    float near_ = abs(m_.z * 0.16 - min(sqrt(r2_), 0.16)); float bare_ = smoothstep(0.478, 0.505, up_);      // near_: what stands behind a lock does not wear the lock. bare_: under his neck the corners' own way holds, for breast and shoulders are smooth
    true_ = smoothstep(mix(-0.40, 0.10, loose_), mix(0.05, 0.50, loose_), dot(cast_, n0)) * (1.0 - smoothstep(0.0060 + 0.0020 * loose_, 0.0120 + 0.0050 * loose_, near_)) * bare_ * uPhotos;      // of his face the picture sees all there is: his lids wear it whichever way their few triangles look
    vec3 fine_ = normalize(mix(n0, cast_, true_)); vec2 form_ = smoothstep(vec2(0.24), vec2(0.88), 0.5 + 0.5 * vec2(dot(vec3(abs(n0.x), n0.y, abs(n0.z)), vec3(0.355, 0.865, 0.355)), dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)))); col *= mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.y) / mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.x);
    // Hollow or ridge, from how the way it leans changes: what the chisel left between the locks, finer than the triangles are.
    gx *= 2.0; gy *= 2.0; float st_ = 0.0032; float bend_ = textureGrad(uBust, at_ + vec2(st_, 0.0), gx, gy).r - textureGrad(uBust, at_ - vec2(st_, 0.0), gx, gy).r + textureGrad(uBust, at_ + vec2(0.0, st_), gx, gy).g - textureGrad(uBust, at_ - vec2(0.0, st_), gx, gy).g;      // read a little soft, or his lids crackle
    float cut_ = clamp(bend_ * 1.5, -0.62, 0.30) * bare_ * (1.0 - smoothstep(0.010, 0.022, near_)) * mix(0.42, 1.0, loose_); vec3 q = vO * 9.0; float vein_ = smoothstep(0.050, 0.0, abs(fbm(q.xy * 0.55 + q.z * 0.5 + 11.0) - 0.47));
    float tone2_ = mix(tone_, max(tone_, 0.52), 0.8 * smoothstep(0.560, 0.530, up_));      // his bare neck and breast are no hollow
    vec3 own_ = mix(vec3(0.40, 0.35, 0.31), vec3(1.02), smoothstep(0.10, 0.62, mix(0.60, tone2_, (0.22 + 0.78 * loose_) * smoothstep(0.445, 0.500, up_)))) * (1.0 + cut_) * (0.80 + 0.26 * fbm(q.xy * 3.1 + q.zx * 1.7)) * mix(vec3(1.0), vec3(0.78, 0.76, 0.77), 0.34 * vein_ * smoothstep(0.30, 0.40, up_));
    own_ *= 1.0 + 0.10 * (fbm(vO.xy * 34.0 + vO.zz * 21.0) - 0.5) + 0.10 * (1.0 - smoothstep(0.0008, 0.003, px)) * (noise(vO.xy * 420.0 + vO.zz * 310.0) - 0.5); own_ *= mix(vec3(0.86, 0.72, 0.58), vec3(1.0), smoothstep(-0.30, 0.02, cut_) * smoothstep(0.15, 0.50, mix(0.60, tone2_, loose_)));
    own_ *= STONED_; col *= mix(vec3(1.0), own_, 0.95 * uPhotos); rough = mix(rough, NIGHTLY ? 0.56 : 0.42, 0.9 * uPhotos); if (NIGHTLY) coat = mix(coat, 0.08, uPhotos);
  }
`,
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
};
const photos = photographed({ lay: [], pictures: { uPainting: { file: 'red-panels/color.webp', srgb: true }, uBust: { file: 'unnamed-man/relief.webp', round: true } }, ...OLD });
const painted = (day) => ({ head: HEAD, kinds: KINDS, inks: INK[day ? 'day' : 'night'], words: {
  NIGHTLY: String(!day), DULL: day ? '0.10' : '0.04', GLOWS: day ? '0.05' : '0.12',
  // The old piece's plaster and what it is set in, the arch behind the bust, and the bust's marble, each as the hall's lamps want it.
  OLDTONE_: day ? '(mix(vec3(dot(old_, vec3(0.30, 0.59, 0.11))), old_, 0.80) * vec3(1.08, 1.07, 1.08))' : '(mix(vec3(dot(old_, vec3(0.30, 0.59, 0.11))), old_, 0.78) * vec3(0.58, 0.72, 1.06))', LIME_: day ? 'vec3(0.60, 0.57, 0.50)' : 'vec3(0.235, 0.255, 0.335)', DOOR_: day ? 'vec3(0.040, 0.082, 0.112)' : 'vec3(0.012, 0.036, 0.135)', STONED_: day ? 'vec3(0.90, 0.90, 0.88)' : 'vec3(1.24, 1.36, 1.20)',
} });

// As smithy.js has them. The three: the skylight; the lamps; the door.
const SOURCES = (sky, lamp, street, wick) => [{ at: [-8.15, 6.2, MID], size: 0.8, tint: [sky, 1] }, { at: [-8.15, 3.2, MID], size: 0.22, tint: [lamp, 1] }, { at: [-4.9, 1.4, MID], size: 0.8, tint: [street, 1] }, { at: [-8.92, 2.76, 128.39], size: 0.12, tint: [wick, 1], strength: 0.12 }, { at: [-6.9, 2.70, 124.86], size: 0.12, tint: [wick, 1], strength: 0.12 }];
const BOTH = { deeper: 0.60, hearth: false, fire: [-8.15, 3.9, MID, 0], lid: 3.6, trodden: [-8.2, MID], tub: [-8.2, MID], shown: 1 };
export const LOOK = {
  day: {
    ...BOTH, tint: [['#fff1d6', 1], ['#ffc27c', 1], ['#d6e2f0', 1]], gain: [2.30, 2.35, 1.8], leaf: 1.6, pictures: painted(true), photos, sources: SOURCES('#fff1d6', '#ffc27c', '#d6e2f0', '#ffc070'),
    ambient: ['#b7a68c', 0.09], outside: ['#c9dcea', 1.0], louvre: [-8.15, 3.2, MID, 1.5], dado: ['#241f1e', 1], band: ['#c9a254', 1], extra: ['#ffd9a0'],
  },
  night: {
    ...BOTH, tint: [['#93a2ec', 1], ['#ffb464', 1], ['#7f8cf0', 1]], gain: [1.8, 3.0, 1.7], leaf: 1.5, pictures: painted(false), photos, sources: SOURCES('#8698ff', '#ffb464', '#7f8cf0', '#ffb060'),
    ambient: ['#6a5a90', 0.10], outside: ['#1d2358', 0.8], louvre: [-8.15, 3.2, MID, 1.9], dado: ['#17131f', 1], band: ['#c99a50', 1], extra: ['#ffc070'],
  },
};

const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b
const SLANT = { italic: true };
const STRONG = { weight: 600 };
const INKED = '#33211a';
const RED = '#98241a';
const TONED = '#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';

// The five hooks, in the post's order.
const HOOKS = [
  ['SessionStart', 'Claims its sound', 'SessionStart: claims a sound nobody has'],
  ['Stop', 'Plays it, refreshes the name', 'Stop: a response is finished'],
  ['Notification', 'Plays the approval chime', 'Notification: it needs your approval'],
  ['StopFailure', 'Plays the error tone', 'StopFailure: an error'],
  ['SessionEnd', 'Gives the name back', 'SessionEnd: back to the pool'],
];
// What the bench cuts: thirty seconds of phrases, with a quiet between each two; where a cut was asked for, and the quiets near by.
const QUIET = [0, 3.1, 6.0, 8.7, 11.4, 14.2, 16.9, 18.7, 21.3, 24.5, 27.1, 30];
const loud = (s) => { const i = Math.max(0, QUIET.findIndex((q, k) => s >= q && s <= QUIET[k + 1])); const syl = 0.62 + 0.38 * Math.abs(Math.sin(s * 3.7 + i * 1.3)) * Math.abs(Math.cos(s * 1.9 + i)); const off = Math.min(...QUIET.map((q) => Math.abs(s - q))); return Math.min(1, 0.03 + (0.78 + 0.22 * Math.sin(i * 2.4 + 1)) * ease((off - 0.30) / 0.80) * (0.35 + 0.65 * syl)); };      // hardly anything for a third of a second either side of a quiet
const CUTS = [[10, 20], [8.7, 21.3], [11.4, 18.7], [8.7, 18.7]];

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE, rig } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const cards = uniforms.uCards.value;
  const extra = uniforms.uExtra.value;
  const tintX = uniforms.uExtraTint.value;
  const V = (a) => new THREE.Vector3(...a);
  const up3 = ([x, y, z]) => [x, y + G, z];
  const it = (id) => plan.things.find((q) => q.id === id);
  const done = (state.done ??= {});
  const IDS = Object.keys(PAINTS);
  const OWN = ['bellhallvoice', 'bellhallwool'].map((n) => IDS.indexOf(n));
  // A place on the palette: which voice, and whose door it hangs at (4: nobody's).
  const code = (v, slot = 4) => (v * 5 + slot + 0.5) / 56;

  // ---- one of each, laid many times over ----

  // A part of the room's file, or any shape, n times in one draw; each copy is put where it is by a matrix, which is worked out here, and only when it moves.
  function flock(shape, material, n) {
    const { position: P0, normal: N0, uv, aOwn, aLight } = shape.attributes;
    const c = P0.count;
    const g = new THREE.BufferGeometry();
    const [P, N1] = [new Float32Array(n * c * 3), new Float32Array(n * c * 3)];
    const again = (a) => { const o = new Float32Array(n * a.array.length); for (let i = 0; i < n; i += 1) o.set(a.array, i * a.array.length); return new THREE.BufferAttribute(o, a.itemSize); };
    g.setAttribute('position', new THREE.BufferAttribute(P, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(N1, 3));
    g.setAttribute('uv', again(uv));
    if (aOwn) { g.setAttribute('aOwn', again(aOwn)); g.setAttribute('aLight', again(aLight)); }
    const from = shape.index.array;
    const I = new Uint32Array(n * from.length);
    for (let i = 0; i < n; i += 1) for (let k = 0; k < from.length; k += 1) I[i * from.length + k] = from[k] + i * c;
    g.setIndex(new THREE.BufferAttribute(I, 1));
    const mesh = new THREE.Mesh(g, material);
    mesh.frustumCulled = false;
    mesh.renderOrder = -10.9;
    group.add(mesh);
    const paint = aOwn ? g.attributes.aOwn : null;
    return {
      mesh,
      put(i, { elements: m }) {
        const at = i * c * 3;
        const wide = [0, 4, 8].map((r) => m[r] ** 2 + m[r + 1] ** 2 + m[r + 2] ** 2);      // a copy may be drawn out; how short a normal is says where an edge is (look.js), so it keeps its length
        const mean = Math.cbrt(Math.sqrt(wide[0] * wide[1] * wide[2]));
        const [nx, ny, nz] = wide.map((w) => mean / w);
        for (let k = 0; k < c; k += 1) {
          const [x, y, z] = [P0.array[k * 3], P0.array[k * 3 + 1], P0.array[k * 3 + 2]];
          const [a, b, d] = [N0.array[k * 3], N0.array[k * 3 + 1], N0.array[k * 3 + 2]];
          for (let r = 0; r < 3; r += 1) { P[at + k * 3 + r] = m[r] * x + m[4 + r] * y + m[8 + r] * z + m[12 + r]; N1[at + k * 3 + r] = m[r] * a * nx + m[4 + r] * b * ny + m[8 + r] * d * nz; }
        }
        g.attributes.position.needsUpdate = true;
        g.attributes.normal.needsUpdate = true;
      },
      dye(i, v) { for (let k = i * c; k < (i + 1) * c; k += 1) if (OWN.includes(paint.array[k * 4])) paint.array[k * 4 + 1] = v; paint.needsUpdate = true; },
      paint(i, name, v) { const id = IDS.indexOf(name); for (let k = i * c; k < (i + 1) * c; k += 1) { paint.array[k * 4] = id; paint.array[k * 4 + 1] = v; } paint.needsUpdate = true; },
      swap(i, name, other) { const [a, b] = [name, other].map((n) => IDS.indexOf(n)); for (let k = i * c; k < (i + 1) * c; k += 1) if (paint.array[k * 4] === a) paint.array[k * 4] = b; paint.needsUpdate = true; },
      light(i, by) { const a = g.attributes.aLight; for (let k = i * c * 3; k < (i + 1) * c * 3; k += 1) a.array[k] = Math.min(1, a.array[k] * by); a.needsUpdate = true; },
    };
  }
  // Light that is nought at all of a face's corners comes a hair under nought between them, and that has no power in look.js: black specks over a board.
  for (const m of new Set([...Object.values(parts), ...group.children])) { const a = m.geometry?.attributes.aLight; if (a) for (let i = 0; i < a.array.length; i += 1) a.array[i] = Math.max(0.002, a.array[i]); }
  { // the wool's stripes go up and down with it: it is told where on itself it is
    const { position: p, uv } = parts.rope.geometry.attributes;
    for (let i = 0; i < p.count; i += 1) if (!uv.getX(i)) uv.setXY(i, 1 + 0.02 * Math.atan2(p.getZ(i), p.getX(i)), 2 + p.getY(i));
  }
  const home = {};
  const laid = (name, n) => { const p = parts[name]; home[name] = p.position.clone(); p.removeFromParent(); return flock(p.geometry, p.material, n); };
  const M = new THREE.Matrix4();
  const Q = new THREE.Quaternion();
  const one = V([1, 1, 1]);
  const [ax, ay] = [V([1, 0, 0]), V([0, 1, 0])];
  const beside = (k) => DOORS[k] - DOORS[1];                           // how far a door's things are from where they were made
  const still = (at, dz = 0, dx = 0) => M.makeTranslation(at.x + dx, at.y, at.z + dz);

  const [doors, bells, clappers, ropes, highs, lows, hatches, lenses, boots] = ['door', 'bell', 'clapper', 'rope', 'cordhigh', 'cordlow', 'hatch', 'lens', 'boots'].map((name) => laid(name, 4));
  const tags = laid('name', 8);
  const PINS = 104;
  const pins = laid('pin', PINS);
  for (let i = 0; i < PINS; i += 1) pins.light(i, day ? 1.25 : 2.4);
  for (const n of ['edge0', 'edge1']) { const a = parts[n].geometry.attributes.aLight; for (let i = 0; i < a.array.length; i += 1) a.array[i] = Math.min(1, a.array[i] * (day ? 1.2 : 2.2)); }
  for (let k = 0; k < 4; k += 1) {
    doors.put(k, still(home.door, beside(k)));
    lenses.put(k, still(home.lens, beside(k)));
    boots.put(k, M.compose(V([home.boots.x - 0.30 * (k - 1), home.boots.y, home.boots.z]), Q.identity(), V([[1, 1, 1], [0.94, 0.66, 0.96], [1.05, 1.19, 1.02], [0.88, 0.80, 0.90]][k])));      // four who live here, four sorts of boot
    boots.swap(k, 'domus-coat', ['domus-coat', 'domus-moss', 'leather', 'domus-blue'][k]);
    for (const f of [doors, bells, ropes, highs, lows]) f.light(k, [0.90, 1, 1, 0.92][k]);
  }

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
  const PALE = day ? '#ead9ae' : '#e6c894';
  const CHALK = day ? '#d9d2c2' : '#d6cab8';
  const FAINT = day ? '#8f8a80' : '#8a8496';
  function written(at, w, h, draw, px) {
    const mesh = paper(ctx, up3(at.slice(0, 3)), at.slice(3, 6), at.slice(6, 9), w, h, draw, px);
    group.add(mesh);
    mesh.userData.write = (fn) => rig.redraw(mesh.material.map, (g, W, H) => { g.clearRect(0, 0, W, H); fn(g, W, H); });
    return mesh;
  }
  // What is said once and stays where it is goes on one sheet, and is drawn in one go (posted(), as tenement.js has it).
  const bills = [];
  const post = (at, w, h, draw, px) => bills.push({ at, w, h, draw, W: Math.round(w * px), H: Math.round(h * px) });
  function sheetOf(list, wide) {
    let [x, y, tall] = [0, 0, 0];
    for (const b of [...list].sort((p, q) => q.H - p.H)) {
      if (x + b.W + 4 > wide) { x = 0; y += tall + 4; tall = 0; }
      Object.assign(b, { x, y });
      x += b.W + 4;
      tall = Math.max(tall, b.H);
    }
    const high = y + tall;
    const map = rig.canvasTex(wide, high, (g) => list.forEach((b) => { g.save(); g.translate(b.x, b.y); g.beginPath(); g.rect(0, 0, b.W, b.H); g.clip(); b.draw(g, b.W, b.H); g.restore(); }));
    return { map, uv: (b) => [[0, 0], [1, 0], [1, 1], [0, 1]].map(([a, c]) => [(b.x + a * b.W) / wide, 1 - (b.y + (1 - c) * b.H) / high]) };
  }
  const inked = (map) => new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  function posted() {
    const { map, uv } = sheetOf(bills, 2048);
    const [P, T, I] = [[], [], []];
    bills.forEach((b, i) => {
      const [o, u, v] = [V(up3(b.at.slice(0, 3))), V(b.at.slice(3, 6)), V(b.at.slice(6, 9))];
      const at = uv(b);
      [[0, 0], [1, 0], [1, 1], [0, 1]].forEach(([a, c], k) => { const q = o.clone().addScaledVector(u, (a - 0.5) * b.w).addScaledVector(v, (c - 0.5) * b.h); P.push(q.x, q.y, q.z); T.push(...at[k]); });
      I.push(...[0, 1, 2, 0, 2, 3].map((k) => i * 4 + k));
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2));
    g.setIndex(I);
    const m = new THREE.Mesh(g, inked(map));
    m.renderOrder = 2;
    group.add(m);
  }
  // The outline a voice's rings have, drawn as its mark.
  function outline(g, x, y, r, lobes) { const spiky = lobes === 8; g.beginPath(); for (let i = 0; i <= 192; i += 1) { const a = (i / 192) * Math.PI * 2; const w = Math.cos(lobes * a); const q = !lobes ? r * 0.92 : spiky ? r * (0.62 + 0.38 * (1 - (2 / Math.PI) * Math.acos(w))) : (r * (1 + 0.24 * w)) / 1.24; g[i ? 'lineTo' : 'moveTo'](x + q * Math.sin(a), y - q * Math.cos(a)); } g.closePath(); }
  const shiftZ = (at, dz) => { const a = [...at]; a[2] += dz; return a; };
  const middle = (text, px, ink, o) => (g, W, H) => { g.textAlign = 'center'; g.fillStyle = ink; fit(g, text, H * px, W * 0.98, o); g.fillText(text, W / 2, H * (0.5 + px * 0.30)); };
  U.forEach((_, k) => post(shiftZ(spots.plate, beside(k)), 0.60, 0.13, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = FAINT; mono(g, H * 0.62); g.fillText('bash', W / 2, H * 0.68); }, 1500));
  for (let k = 0; k < 8; k += 1) post(spots['used' + k], 0.58, 0.13, middle('in use', 0.52, FAINT, SLANT), 900);
  post(spots.rackhead, 1.40, 0.150, middle('Names nobody has', 0.72, '#ffe9ba', STRONG), 1000);
  post(spots.rackfoot, 1.46, 0.120, middle('Concurrent sessions never share the same sound or label.', 0.52, PALE, SLANT), 1000);
  post(spots.hookhead, 1.08, 0.130, middle('Five hooks, done', 0.80, '#ffe9ba', STRONG), 1100);
  HOOKS.forEach(([name, what], k) => post(spots['hook' + k], 0.86, 0.200, (g, W, H) => { g.textAlign = 'left'; g.fillStyle = PALE; mono(g, H * 0.36); g.fillText(name, 0, H * 0.42); g.fillStyle = day ? '#b8ad98' : '#b0a2b8'; face(g, H * 0.33, SLANT); g.fillText(what, 0, H * 0.84); }, 1100));
  ['I', 'II', 'III', 'IV'].forEach((n, k) => post(spots['key' + k], 0.10, 0.034, middle(n, 0.95, '#f0d9a4', STRONG), 2200));
  // As a museum's label has it: cut into the pillar and painted, and written on the wall under the old piece.
  post(spots.nameless, 0.24, 0.150, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = day ? '#7c1c14' : '#5a1626'; [['PORTRAIT', 0.27, 0.27, STRONG], ['OF A MAN', 0.27, 0.58, STRONG], ['no name is given', 0.20, 0.90, SLANT]].forEach(([text, px, y, o]) => { fit(g, text, H * px, W * 0.98, o); g.fillText(text, W / 2, H * y); }); }, 1700);
  post(spots.piece, 0.46, 0.074, (g, W, H) => { g.textAlign = 'left'; g.fillStyle = day ? '#5b1a12' : '#e6bd80'; [['A PAINTED WALL', 0.42, 0.48, STRONG], ['from a villa at Boscoreale, 50 to 40 BC', 0.40, 0.96, SLANT]].forEach(([text, px, y, o]) => { fit(g, text, H * px, W * 0.94, o); g.fillText(text, W * 0.055, H * y); }); }, 1700);
  post(spots.cuthead, 1.48, 0.150, middle('Cut where it is quiet', 0.74, '#ffe9ba', STRONG), 900);
  post(spots.rule, 1.70, 0.060, (g, W, H) => {
    g.fillStyle = INKED;
    for (let s = 0; s <= 30; s += 1) { const x = W * (0.05 / 1.70 + (s / 30) * (1.60 / 1.70)); g.fillRect(x - 1.5, 0, 3, H * (s % 5 ? 0.24 : 0.42)); if (s % 5 === 0) { face(g, H * 0.50, STRONG); g.textAlign = 'center'; g.fillText(String(s), x, H * 0.90); } }
  }, 1200);
  posted();
  const cutsay = written(spots.cutsay, 1.46, 0.54, () => {}, 800);
  const saySlip = () => cutsay.userData.write((g, W, H) => {
    const n = state.cut;
    const said = [
      ['Thirty seconds, and a clip is wanted', 'from about 10 to about 20.', ''],
      ['Cut at 10 and at 20, exactly.', 'It clicks at the start and at the end.', 'The waveform is rarely near zero where you pick.'],
      ['my_sound_a.wav', 'Each cut has gone to a quiet point near by,', 'between two phrases.'],
      ['my_sound_b.wav', 'The same search, another candidate.', ''],
      ['my_sound_c.wav', 'Three to audition.', 'Pick whichever one sounds cleanest.'],
    ][n];
    g.textAlign = 'center';
    said.forEach((line, i) => { g.fillStyle = i ? CHALK : ['#e4ddcc', '#f08a74', '#f2c76a'][Math.min(n, 2)]; if (n > 1 && !i) mono(g, H * 0.17); else fit(g, line, H * (i ? 0.155 : 0.19), W * 0.96, i ? SLANT : STRONG); g.fillText(line, W / 2, H * [0.27, 0.56, 0.80][i]); });
  });

  // ---- the names ----

  const EIGHT = VOICES.slice(0, 8).map((_, v) => v);
  const free = () => EIGHT.filter((v) => !state.names.includes(v));
  const any = (list) => list[Math.floor(Math.random() * list.length)];
  state.names ??= [0, 1, 3, 2];                                       // which of the eight each door has, or -1
  state.hook ??= 0;
  state.door ??= 0;
  state.cut ??= 0;
  state.asks ??= -1;                                                 // the door that waits for leave
  const nameOf = (k) => (state.names[k] < 0 ? BASH : state.names[k]);
  const nobody = () => state.names.every((v) => v < 0);
  const rackAt = (v) => { const [x, y, z] = spots['home' + v]; return [V([x, y + G, z]), 0]; };
  const doorAt = (k) => { const [x, y, z] = spots.name; return [V([x, y + G, z + beside(k)]), -Math.PI / 2]; };
  const seat = (v) => { const k = state.names.indexOf(v); return k < 0 ? rackAt(v) : doorAt(k); };
  const moves = EIGHT.map((v) => ({ from: seat(v), to: seat(v), at: -99, settled: false }));
  EIGHT.forEach((v) => tags.dye(v, code(v)));
  // What each says, cut in its enamel: one sheet, whose pieces go where the plates go.
  const words = EIGHT.map((v) => ({
    v, W: 620, H: 134, draw: (g, W, H) => {
      g.fillStyle = g.strokeStyle = [1, 2, 4, 5, 7].includes(v) ? '#1c120c' : '#fff6e2'; g.lineWidth = H * 0.055; const [cx_, cy_] = [H * 0.62, H * 0.5];
      if (VOICES[v].lobes === 12) { for (let i = 0; i < 12; i += 1) { const a = (i / 12) * 2 * Math.PI; g.beginPath(); g.moveTo(cx_ + H * 0.17 * Math.sin(a), cy_ - H * 0.17 * Math.cos(a)); g.lineTo(cx_ + H * 0.34 * Math.sin(a), cy_ - H * 0.34 * Math.cos(a)); g.stroke(); } } else { outline(g, cx_, cy_, H * 0.34, VOICES[v].lobes); if (VOICES[v].lobes === 8) g.fill(); else g.stroke(); }
      const dots = v === 7 ? [[0, -0.1], [-0.09, 0.06], [0.09, 0.06]] : v === 0 ? [] : [[0, 0]];      // a burst, a star filled in, three in a ring: told apart before anybody counts points
      for (const [a, b] of dots) { g.beginPath(); g.arc(cx_ + a * H, cy_ + b * H, H * (v === 7 ? 0.05 : 0.085), 0, 7); g.fill(); }
      g.textAlign = 'left'; fit(g, VOICES[v].name, H * 0.70, W - H * 1.45, STRONG); g.fillText(VOICES[v].name, H * 1.12, H * 0.73);
    },
  }));
  const print = sheetOf(words, 1300);
  const [wu, wv] = [V(spots.home0.slice(3, 6)), V(spots.home0.slice(6, 9))];
  const quad = new THREE.BufferGeometry();
  quad.setAttribute('position', new THREE.Float32BufferAttribute([[-1, -1], [1, -1], [1, 1], [-1, 1]].flatMap(([a, b]) => wu.clone().multiplyScalar(a * 0.270).addScaledVector(wv, b * 0.0584).add(V([0, 0, -0.0054])).toArray()), 3));
  quad.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1], 3));
  quad.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 0, 0, 0, 0, 0, 0], 2));
  quad.setIndex([0, 1, 2, 0, 2, 3]);
  const labels = flock(quad, inked(print.map), 8);
  labels.mesh.renderOrder = 3;
  words.forEach((b, v) => print.uv(b).forEach(([x, y], k) => labels.mesh.geometry.attributes.uv.setXY(v * 4 + k, x, y)));

  // ---- the ring, and what it is seen by ----

  const rings = (state.rings ??= [0, 1, 2, 3].map((k) => ({ v: nameOf(k), at: null })));      // the last of each door: which, and when; null, none yet
  const began = [-99, -99, -99, -99];
  let clock = 0;
  const airy = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending };
  function four(w, h, place, uniforms_, fragment, more) {               // a flat piece at each door, one draw
    const g = new THREE.BufferGeometry();
    const [P, T, K, I] = [[], [], [], []];
    for (let k = 0; k < 4; k += 1) {
      const [x, y, z] = place(k);
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(x, y + (b * h) / 2, z - (a * w) / 2); T.push((a * w) / 2, (b * h) / 2); K.push(k); }
      I.push(...[0, 1, 2, 0, 2, 3].map((i) => k * 4 + i));
    }
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2));
    g.setAttribute('door', new THREE.Float32BufferAttribute(K, 1));
    g.setIndex(I);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: uniforms_, vertexShader: 'attribute float door; varying vec2 vS; varying float vK; varying vec3 vW; void main() { vS = uv; vK = door; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }', fragmentShader: fragment, ...more }));
    m.frustumCulled = false;
    group.add(m);
    return m;
  }
  const uVoice = { value: new THREE.Vector4() };
  const uAge = { value: new THREE.Vector4(-1, -1, -1, -1) };
  const uName = { value: new THREE.Vector4() };                        // whose the door is: faintly, what it would draw
  const uOld = { value: new THREE.Vector4() };                         // which of them have died away
  const [sx, sy, sz] = spots.slate;
  const slates = four(0.496, 0.410, (k) => [sx, sy + G, sz + beside(k)], { uVoice, uAge, uOld, uName }, SCORE + `
uniform vec4 uVoice; uniform vec4 uAge; uniform vec4 uOld; uniform vec4 uName; varying vec2 vS; varying float vK;
void main() {
  int k = int(vK + 0.5); int v = int(uVoice[k] + 0.5); float now = uAge[k]; float x = vS.x / 0.452 + 0.5; float y = vS.y + 0.010; float px = fwidth(vS.y);
  float t = x * ${fl(SPAN)}; float in_ = step(0.0, x) * step(x, 1.0);
  float a = 0.20 * in_ * smoothstep(0.0009 + px, 0.0004, abs(y)); for (int i = 0; i <= 5; i++) a = max(a, 0.30 * smoothstep(0.0009 + px, 0.0004, abs(x - float(i) / 5.0) * 0.452) * step(abs(y + 0.166), 0.008)); vec3 c = vec3(0.62, 0.60, 0.55) * a;
  if (in_ > 0.0) { int n = int(uName[k] + 0.5); float bar = 0.452 / 68.0; float id = floor(x * 68.0); float tb = (id + 0.5) / 68.0 * ${fl(SPAN)}; float high = 0.146 * env(n, tb) * (0.40 + 0.60 * abs(sin(3.14159 * HOW[n].y * tb * 0.5 + 0.6))) + 0.0022; c += mix(VC[n], vec3(0.5), 0.25) * 0.115 * smoothstep(bar * 0.36 + px, bar * 0.30, abs(fract(x * 68.0) - 0.5) * bar) * smoothstep(high + px, high - px * 0.3, abs(y)) * (now >= 0.0 ? step(now, tb) : 1.0); }
  if (now >= 0.0 && in_ > 0.0) {
    float bar = 0.452 / 68.0; float id = floor(x * 68.0); float tb = (id + 0.5) / 68.0 * ${fl(SPAN)}; float f_ = abs(fract(x * 68.0) - 0.5) * bar;
    float e = env(v, tb); float wave = 0.40 + 0.60 * abs(sin(3.14159 * HOW[v].y * tb * 0.5 + 0.6)); float high = 0.146 * e * wave + 0.0022;
    float on_ = step(tb, now) * smoothstep(bar * 0.36 + px, bar * 0.30, f_) * smoothstep(high + px, high - px * 0.3, abs(y));
    float hot = exp(-max(0.0, now - tb) * 2.6); vec3 dye = VC[v]; float kept = mix(0.75, 0.46, uOld[k]);
    c += (dye * (kept + 1.6 * hot) + vec3(1.0, 0.92, 0.8) * 0.45 * hot * e) * on_;
    float head = smoothstep(0.004, 0.0, abs(t - now) * 0.0904) * step(now, ${fl(SPAN)}); c += dye * head * (0.6 + 0.8 * step(abs(y), 0.15)) * step(abs(y), 0.16);
    c += dye * 0.10 * hot * e * exp(-abs(y) * 9.0);
  }
  gl_FragColor = vec4(c, 1.0);
  ${TONED}
}`, { ...airy, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  slates.renderOrder = 3;
  // The rings go out behind the bell, one for each wave of it, and fade as they widen: how close they stand, how many come and what outline they have is the name's own.
  const waves = four(1.9, 1.9, (k) => [home.bell.x - 0.25, home.bell.y - 0.22, home.bell.z + beside(k)], { uVoice, uAge, uFar: { value: day ? 1.0 : 0.70 } }, SCORE + `
uniform vec4 uVoice; uniform vec4 uAge; uniform float uFar; varying vec2 vS; varying float vK;
void main() {
  int k = int(vK + 0.5); int v = int(uVoice[k] + 0.5); float now = uAge[k]; if (now < 0.0 || now > 24.0) discard;
  float a = atan(vS.x, vS.y); float r = length(vS) / (1.0 + (HOW[v].z > 0.5 ? 0.075 : 0.0) * cos(HOW[v].z * a)); if (r > 0.94) discard;
  float t = now - (r - 0.10) / 0.62; float e = t > 0.0 ? env(v, t) : 0.0; float rate = 0.9 + 0.42 * HOW[v].y; float p = abs(fract(t * rate) - 0.5) * 2.0;
  float low = (0.04 + 0.96 * smoothstep(-0.32, -0.16, vS.y)) * smoothstep(0.40, 0.24, vS.y);              // before the names it is faint: they are read through it
  float all = low * (0.03 + pow(p, max(2.5, 14.0 / rate))) * smoothstep(0.0, 0.07, t) * e * smoothstep(0.94, 0.30, r) * smoothstep(0.08, 0.20, r) * (0.30 + 0.70 * exp(-r * 1.6));
  gl_FragColor = vec4(VC[v] * (all * 0.92 + 0.06 * env(v, now) * exp(-r * r * 9.0)) * mix(0.10, 1.0, smoothstep(0.60, 0.44, abs(vS.x))) * uFar, 1.0);
  ${TONED}
}`, airy);
  waves.renderOrder = 5;

  // Who is behind each hatch: by day the shadow of somebody on a lit blind, after hours an eye, of a different beast at each.
  const uOpen = { value: new THREE.Vector4() };
  const uEye = { value: new THREE.Vector3() };
  const uTime = { value: 0 };
  const [tx, ty, tz] = [spots.tenant[0] + 0.068, ...spots.tenant.slice(1)];      // near the opening, so that it is whole from the middle of the hall as well
  const PRE = `
uniform vec4 uOpen; uniform vec3 uEye; uniform float uTime; varying vec2 vS; varying float vK; varying vec3 vW;
float hash(vec2 p) { vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float noise(vec2 p) { vec2 i = floor(p); vec2 g = fract(p); g = g * g * (3.0 - 2.0 * g); return mix(mix(hash(i), hash(i + vec2(1, 0)), g.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), g.x), g.y); }
`;
  four(0.298, 0.298, (k) => [tx, ty + G, tz + beside(k)], { uOpen, uEye, uTime }, PRE + (day ? `
float cir(vec2 p, float r) { return length(p) - r; }
float ell(vec2 p, vec2 r) { float k = length(p / r); return (k - 1.0) * min(r.x, r.y); }
float near_(float a, float b, float k) { float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0); return mix(b, a, h) - k * h * (1.0 - h); }
void main() {
  int k = int(vK + 0.5); float up = uOpen[k]; float nod = 0.010 * sin(uTime * 2.2 + vK * 2.0) * up; vec2 p = vS; p.x *= k == 1 || k == 2 ? -1.0 : 1.0; p.y += 0.060 * (1.0 - up); p -= vec2(-0.012, nod + 0.004); p.x += 0.10 * nod; if (k == 2) p = p * 1.17 + vec2(0.0, 0.012);
  float d = ell(p - vec2(0.0, 0.010), vec2(0.056, 0.066)); d = near_(d, ell(p - vec2(0.054, 0.004), vec2(0.020, 0.011)), 0.016); d = near_(d, cir(p - vec2(0.040, -0.044), 0.017), 0.020); d = near_(d, ell(p - vec2(-0.012, -0.090), vec2(0.028, 0.050)), 0.02); d = near_(d, ell(p - vec2(-0.014, -0.165), vec2(0.115, 0.060)), 0.030); d = min(d, cir(p - vec2(0.053, -0.022), 0.0085)); d = min(d, cir(p - vec2(0.054, -0.031), 0.0080));
  if (k == 0) { d = min(d, cir(p - vec2(-0.050, 0.066), 0.030)); d = min(d, cir(p - vec2(-0.034, 0.040), 0.040)); d = min(d, max(abs(dot(p - vec2(-0.050, 0.066), vec2(0.5, 0.866))) - 0.003, length(p - vec2(-0.050, 0.066)) - 0.055)); }
  if (k == 1) { float brim_ = p.y - 0.056 + 1.5 * p.x * p.x; d = near_(d, max(abs(brim_) - 0.0125 * (1.0 - 7.0 * abs(p.x)) - 0.0022, abs(p.x) - 0.106), 0.005); d = near_(d, max(ell(p - vec2(-0.004, 0.074), vec2(0.060, 0.056)), p.y - 0.118), 0.006); }
  if (k == 2) { float yy = (p.y - 0.046) / 0.108; d = min(d, max(abs(p.x + 0.006 + 0.030 * yy * yy) - 0.064 * (1.0 - yy) - 0.004, abs(p.y - 0.100) - 0.054)); d = min(d, ell(p - vec2(-0.004, 0.047), vec2(0.071, 0.0125))); d = near_(d, ell(p - vec2(0.032, -0.062), vec2(0.024, 0.034)), 0.012); }
  if (k == 3) { for (int i = 0; i < 9; i++) { float a = 0.35 + 0.30 * float(i); d = min(d, cir(p - vec2(-0.008, 0.018) - 0.062 * vec2(cos(a), sin(a)), 0.0185)); } d = min(d, abs(length(p - vec2(-0.075, -0.030)) - 0.018) - 0.004); }
  vec2 l_ = vS - vec2(0.05, 0.03); float fold = 0.90 + 0.10 * sin(vS.x * 150.0 + 2.0 * sin(vS.y * 9.0)); vec3 c = mix(vec3(0.62, 0.33, 0.11), vec3(1.0, 0.76, 0.42), exp(-dot(l_, l_) * 26.0)) * fold * (0.86 + 0.14 * noise(vS * vec2(900.0, 260.0)));
  float soft = 0.0045 + 0.010 * (1.0 - up); c = mix(c * vec3(0.20, 0.13, 0.10), c, smoothstep(-soft, soft, d)); c *= smoothstep(0.150, 0.118, max(abs(vS.x), abs(vS.y))) * 0.5 + 0.5; c *= 0.20 + 1.05 * up;
  gl_FragColor = vec4(c, 1.0);
` : `
void main() {
  int k = int(vK + 0.5); float up = uOpen[k]; vec3 to = normalize(uEye - vW); vec2 look = clamp(vec2(-to.z, to.y) * 0.060, vec2(-0.038), vec2(0.038)); vec2 p = vS;
  vec3 iris = k == 0 ? vec3(0.62, 0.78, 0.10) : k == 1 ? vec3(1.0, 0.42, 0.05) : k == 2 ? vec3(0.85, 0.52, 0.16) : vec3(0.42, 0.24, 1.0); vec3 hide = k == 0 ? vec3(0.055, 0.045, 0.060) : k == 1 ? vec3(0.20, 0.125, 0.075) : k == 2 ? vec3(0.30, 0.27, 0.24) : vec3(0.050, 0.140, 0.120);
  float R = k == 1 ? 0.112 : 0.104; float blink = 1.0 - up; float beat = fract(uTime * 0.23 + vK * 0.37); blink = max(blink, smoothstep(0.035, 0.0, abs(beat - 0.5) - 0.004)); float tilt = k == 3 ? 0.30 : k == 0 ? 0.22 : 0.0; vec2 e = vec2(p.x, p.y - tilt * p.x);
  float arch = R * sqrt(max(0.0, 1.0 - e.x * e.x / (R * R * 1.30))); float lidU = arch * (k == 1 ? 0.96 : 0.74) * (1.0 - 1.02 * blink); float lidL = -arch * (k == 1 ? 0.94 : 0.60) * (1.0 - 0.75 * blink); float in_ = min(lidU - e.y, e.y - lidL); float px = fwidth(p.x);
  float tex = noise(vec2(p.x * 260.0 + 60.0 * p.y * sign(p.x), p.y * 70.0)); if (k == 3) { vec2 b = p * vec2(52.0, 44.0); b.x += 0.5 * mod(floor(b.y), 2.0); vec2 f = fract(b) - 0.5; tex = smoothstep(0.52, 0.18, length(f)) * (0.6 + 0.5 * hash(floor(b))); }
  vec3 c = hide * (0.45 + 1.1 * tex) * (0.55 + 0.75 * smoothstep(0.16, 0.0, length(p - vec2(0.02, 0.09)))); c *= 0.30 + 0.70 * smoothstep(0.0, -0.018, in_);
  if (in_ > 0.0) {
    vec2 q = p - look; vec2 nn = p / (R * 1.25); float nz = sqrt(max(0.05, 1.0 - dot(nn, nn))); float ir = length(q); float big = R * (k == 1 ? 0.92 : k == 2 ? 0.74 : 0.86); float a = atan(q.y, q.x); float fib = noise(vec2(a * 14.0, ir * 26.0)) * 0.6 + noise(vec2(a * 38.0, ir * 9.0)) * 0.4;
    vec3 i_ = iris * iris * (0.42 + 0.95 * fib) * (0.55 + 0.75 * smoothstep(0.2, 0.75, ir / big)); i_ = mix(i_, i_ * vec3(1.5, 1.2, 0.6) + 0.04, smoothstep(0.55, 0.30, ir / big)); i_ *= smoothstep(1.02, 0.86, ir / big); vec3 c_ = mix(vec3(0.34, 0.26, 0.19) * (0.3 + 0.7 * nz), i_, smoothstep(big + px, big - px, ir));
    float pu; if (k == 0) pu = abs(q.x) - 0.020 * sqrt(max(0.0, 1.0 - q.y * q.y / (big * big * 0.80))); else if (k == 1) pu = ir - 0.048 - 0.004 * sin(uTime * 0.7); else if (k == 2) pu = length(max(abs(q - vec2(0.0, 0.10 * q.x * q.x)) - vec2(0.036, 0.004), 0.0)) - 0.0155; else pu = abs(q.x) - 0.0095 * sqrt(max(0.0, 1.0 - q.y * q.y / (big * big * 0.92)));
    c_ = mix(vec3(0.006), c_, smoothstep(-px, px * 1.5 + 0.0012, pu)); c_ *= 0.40 + 0.70 * nz; c_ *= smoothstep(0.0, 0.030, lidU - e.y) * 0.75 + 0.25; vec2 g = p - look * 0.5 - vec2(0.030, 0.036); c_ += vec3(1.0, 0.86, 0.62) * smoothstep(0.0125, 0.0085, length(g * vec2(1.0, 0.8))) * 1.3 + vec3(0.6, 0.5, 0.9) * 0.45 * smoothstep(0.007, 0.004, length(p - look * 0.5 + vec2(0.028, 0.030))); c = mix(c, c_ * 0.62, smoothstep(0.0, 2.0 * px, in_)); }
  c *= 0.12 + 1.0 * smoothstep(0.0, 0.35, up);
  gl_FragColor = vec4(c, 1.0);
`) + TONED + '}', {}).renderOrder = -10.8;

  // ---- the book ----

  const [bn, bu, bv] = [spots.leafway.slice(0, 3), spots.leafway.slice(3, 6), spots.leafway.slice(6, 9)].map(V);      // toward the reader along the page's length, to the right, and up out of it
  const page = (head, list) => (g, W, H) => {
    g.textAlign = 'left'; g.fillStyle = RED; fit(g, head, H * 0.085, W * 0.84, SLANT); g.fillText(head, W * 0.08, H * 0.13); g.fillRect(W * 0.08, H * 0.160, W * 0.84, H * 0.004);
    g.fillStyle = INKED; let y = H * 0.27; for (const [text, o] of list) { face(g, H * 0.062, o ?? {}); y = wrapped(g, text, W * 0.08, y, W * 0.84, H * 0.0757) + H * 0.030; }
  };
  // A page lies in a curve from the spine out (bellhall.py porter()), and a leaf goes from one side's to the other's: every corner of it, and of what is written on it, by this.
  const lies = (x) => { const a = [[0, 0.010], [0.012, 0.024], [0.040, 0.031], [0.110, 0.029], [0.200, 0.022], [0.246, 0.017]]; const i = Math.min(4, Math.max(0, a.findIndex(([q]) => q >= x) - 1)); const [[p, u], [q, w]] = [a[i], a[i + 1]]; return u + ((w - u) * (x - p)) / (q - p); };
  const spine = V(up3(spots.spine));
  const bent = [];
  function curl(s) {
    const [c, n] = [Math.cos(Math.PI * s), Math.sin(Math.PI * s)];
    for (const { mesh, rows } of bent) {
      const p = mesh.geometry.attributes.position;
      rows.forEach(([x, up, z], i) => { const y = lies(x) + up * c + 0.0036; const lift = x * n * (1 + 0.20 * Math.sin(Math.PI * Math.min(1, x / 0.243)) * n); const q = spine.clone().addScaledVector(bu, x * c - 0.02 * n * Math.sin((Math.PI * x) / 0.243)).addScaledVector(bv, y + lift).addScaledVector(bn, z); p.setXYZ(i, q.x, q.y, q.z); });
      p.needsUpdate = true;
    }
  }
  const sheeted = (side, back, draw, moves) => {
    const m = paper(ctx, [0, 0, 0], [1, 0, 0], [0, 1, 0], 0.222, 0.300, draw, 2000);
    m.geometry.dispose();
    m.geometry = new THREE.PlaneGeometry(0.222, 0.300, 14, 1);
    m.quaternion.identity();
    m.renderOrder = moves ? 4 : 2;
    m.frustumCulled = false;
    const p = m.geometry.attributes.position;
    const rows = Array.from({ length: p.count }, (_, i) => [0.017 + (back ? 0.111 - p.getX(i) : p.getX(i) + 0.111), back ? -0.0016 : 0.0008, -p.getY(i)]);
    if (moves) bent.push({ mesh: m, rows });
    else rows.forEach(([x, , z], i) => { const q = spine.clone().addScaledVector(bu, side * (side > 0 ? x : 0.256 - x)).addScaledVector(bv, lies(side > 0 ? x : 0.256 - x) + 0.0009).addScaledVector(bn, z); p.setXYZ(i, q.x, q.y, q.z); });
    group.add(m);
    return m;
  };
  sheeted(1, false, page('Three ideas, that’s it', [['1  Unique tab names.'], ['2  Unique notification sound per session.'], ['3  Sound deduplication.'], ['The combination is the thing.', SLANT]]), true);
  sheeted(1, true, page('From the sound alone', [['If I’m in a different window entirely, I know which of my four sessions just finished.']]), true);
  const under = [sheeted(-1, false, page('Four terminals, four sounds', [['“bash”, “bash”, “bash”, there was no way to tell them apart.'], ['I needed to tell my sessions apart. Not entertain me. Identify them.', STRONG]]), false), sheeted(1, false, page('Every day', [['It saves you from a class of dumb errors: typing into the wrong session, finishing a response you didn’t notice, waiting on a session that’s been idle for five minutes.']]), false)];      // what the leaf lies on is not drawn under it: ink is laid a little toward the eye, and came through
  {                                                                   // the leaf itself: its corners as they came, by how far from the spine, how high and where along the page
    const { leaf } = parts;
    const p = leaf.geometry.attributes.position;
    const at = V([0, 0, 0]);
    bent.push({ mesh: leaf, rows: Array.from({ length: p.count }, (_, i) => { at.fromBufferAttribute(p, i); const x = Math.max(0, at.dot(bu)); return [x, at.dot(bv) + 0.012 - lies(x) - 0.0036 > -0.0009 ? 0 : -0.0010, at.dot(bn)]; }) });
    {                                                                 // its under side was baked lying down, in the dark: it has the light of its upper one
      const [light, down] = [leaf.geometry.attributes.aLight, bent.at(-1).rows];
      const tops = down.map((r, i) => i).filter((i) => down[i][1] === 0);
      const mean = [0, 1, 2].map((c) => tops.reduce((sum, i) => sum + light.getComponent(i, c), 0) / tops.length);
      down.forEach(([, up], i) => { if (up !== 0) light.setXYZ(i, ...mean); });
    }
    leaf.position.set(0, 0, 0);
    leaf.frustumCulled = false;
  }

  // ---- what is in the air ----

  const lit = wicks(ctx, spots.flames, G, 0.056);
  const dust = steam(ctx, 30, { size: 0.45, life: 3.0, tint: day ? [0.80, 0.74, 0.64] : [0.55, 0.52, 0.70], strength: 0.07 });
  dust.uniforms.uAt.value.set(-8.2, 0.4 + G, MID); dust.uniforms.uSpread.value = 1.4;
  const motes = sparks(ctx, 34, { size: day ? 0.007 : 0.012, life: 9, drift: true, fall: 0, tint: day ? [1.0, 0.92, 0.70] : [0.70, 0.80, 1.0] });
  motes.uniforms.uAt.value.set(-8.4, 1.0 + G, MID); motes.uniforms.uWay.value.set(0, 0.12, 0); motes.uniforms.uSpread.value = 1.7; motes.uniforms.uUp.value = 0.5;
  const beam = shaft(ctx, { corner: [-9.35, 6.3 + G, MID - 0.86], u: [2.4, 0, 0], v: [0, 0, 1.72], ...(day ? { way: [-0.36, -0.92, 0.06], long: 6.6, tint: [1.0, 0.92, 0.74], strength: 0.075 } : { way: [-0.10, -0.99, 0.04], long: 6.2, tint: [0.40, 0.46, 1.0], strength: 0.045 }) });
  const click = sparks(ctx, 26, { size: 0.009, life: 0.5, tint: [1.0, 0.45, 0.14] });
  const air = [lit, motes, beam, click, dust];
  group.add(...air.map((a) => a.mesh));

  // ---- what moves ----

  const now = { names: -99, hook: -99, cut: -99, book: -99, last: 0 };
  let much = 0;
  const shine = (x, y, z, k, css) => { if (k > much) { much = k; extra.set(x, y, z, 0); tintX.set(...linear(typeof css === 'number' ? VOICES[css].css : css)); } };
  const angle = [0, 0, 0, 0];
  let hung = false;
  const sizes = [0, 1, 2, 3].map((k) => [...VOICES[nameOf(k)].size]);
  let before = 0;
  const armed = V(up3(spots.tied)).sub(home.bell);                    // from a bell's axis to where its rope is tied, at the end of the arm
  const eye = home.cordlow;                                           // what its rope comes down through, on the wall beside its door
  const [HIGH, LOW] = spots.cords;                                    // how long its two pieces were made
  const taut = V([0, 0, 0]);
  const S3 = V([1, 1, 1]);
  const tied = V([0, 0, 0]);
  const PULL = 0.24;                                                  // how long a rope is on its way down before the bell speaks
  function strike(k, v, after = 0) { rings[k].v = v; rings[k].at = clock + after + PULL; began[k] = clock + after; }
  function bellsNow(t) {
    uniforms.uHot.value = rings.reduceRight((n, r) => n * N + r.v, 0);
    const step = Math.min(1, Math.max(0, t - before) * 4.5);
    before = t;
    for (let k = 0; k < 4; k += 1) {
      const r = rings[k];
      const age = r.at === null ? -1 : t - r.at;
      const live = age >= 0 && age < lasts(r.v);
      const e = live ? env(r.v, age) : 0;
      cards.setComponent(k, e * (day ? 0.50 : 0.27));
      uVoice.value.setComponent(k, r.v);
      uName.value.setComponent(k, nameOf(k));
      uAge.value.setComponent(k, Math.min(age, 60));
      uOld.value.setComponent(k, live ? 0 : 1);
      const since = t - began[k];
      const pull = since > 0 && since < PULL + 0.12 ? Math.sin((Math.PI * since) / (PULL + 0.12)) : 0;
      const a = (age >= 0 && age < lasts(r.v) + 3 ? sway(r.v, age) * Math.min(1, Math.max(0, 1 - (age - lasts(r.v)) / 3)) : 0) - 0.30 * pull;
      const to = VOICES[nameOf(k)].size;
      const grows = Math.abs(to[0] - sizes[k][0]) + Math.abs(to[1] - sizes[k][1]) > 0.002;
      if (grows) sizes[k] = sizes[k].map((x, i) => x + (to[i] - x) * step);
      if (a !== angle[k] || grows || !hung) {
        angle[k] = a;
        const [w, h] = sizes[k];
        S3.set(w, h, w);
        const at = home.bell.clone();
        at.z += beside(k);
        Q.setFromAxisAngle(ax, a);
        const c = home.clapper.clone().sub(home.bell).multiply(S3).applyQuaternion(Q).add(at);
        tied.copy(armed).multiply(S3).applyQuaternion(Q).add(at);
        bells.put(k, M.compose(at, Q, S3));
        const lag = live ? 0.42 * Math.sin(6.2832 * VOICES[r.v].swing * age - 1.2) * Math.min(1, Math.abs(a) * 3 + e * 0.5) : 0;
        clappers.put(k, M.compose(c, Q.setFromAxisAngle(ax, a + Math.min(0.40, Math.max(-0.40, -0.45 * a - lag))), S3));      // as far as the bell's own wall
        // The rope: from the arm to the eye, through it, and straight down; what the arm gives or takes above is gone or come below.
        taut.set(eye.x - at.x, eye.y - at.y, eye.z + beside(k) - at.z);
        const rest = Math.hypot(taut.x - armed.x * w, taut.y - armed.y * h, taut.z - armed.z * w);
        taut.set(tied.x - eye.x, tied.y - eye.y, tied.z - eye.z - beside(k));
        const long_ = taut.length();
        const falls = rest - long_;
        highs.put(k, M.compose(tied, Q.setFromUnitVectors(ay, taut.divideScalar(long_)), S3.set(1, long_ / HIGH, 1)));
        at.set(eye.x, eye.y, eye.z + beside(k));
        lows.put(k, M.compose(at, Q.identity(), S3.set(1, (LOW + falls) / LOW, 1)));
        ropes.put(k, still(home.rope, beside(k), 0).setPosition(home.rope.x, home.rope.y - falls, home.rope.z + beside(k)));
      }
      const long = Math.max(4.2, lasts(r.v) * 0.7);
      const open = state.asks === k ? span(since, 0.35, 0.95) : Math.max(0, span(since, 0.35, 0.95) - span(since, long, long + 0.8));
      if (open !== uOpen.value.getComponent(k) || !hung) {
        uOpen.value.setComponent(k, open);
        const at = home.hatch.clone();
        at.z += beside(k);
        hatches.put(k, M.compose(at, Q.setFromAxisAngle(ay, -1.98 * open), one));
      }
      if (e > 0) shine(home.bell.x + 0.30, home.bell.y - 0.42, home.bell.z + beside(k), e * (day ? 0.46 : 0.22), r.v);
    }
    hung = true;
  }
  // What hangs at a door goes by its name: the bell's band, the wool of its rope; and the lamp by the name burns while leave is waited for.
  function dyed() {
    for (let k = 0; k < 4; k += 1) { for (const f of [bells, clappers, ropes]) f.dye(k, code(nameOf(k), k)); lenses.dye(k, code(ASK, state.asks === k ? 4 : 0)); }
  }
  dyed();
  function send(v, after = 0) { const m = moves[v]; m.from = m.last ?? m.from; m.to = seat(v); m.at = clock + after; m.settled = false; }
  function tagsNow(t) {
    moves.forEach((m, v) => {
      if (m.settled) return;
      const s = span(t - m.at, 0, 1.15);
      const far = m.from[0].distanceTo(m.to[0]) > 0.01 ? Math.sin(Math.PI * s) : 0;
      const at = m.from[0].clone().lerp(m.to[0], s);
      const turn = m.from[1] + (m.to[1] - m.from[1]) * s;
      at.add(V([-0.10 * Math.sin(turn), 0.34, -0.10 * Math.cos(turn) - 0.35]).multiplyScalar(far));
      m.last = [at, turn];
      M.compose(at, Q.setFromAxisAngle(ay, turn), one);
      tags.put(v, M);
      labels.put(v, M);
      if (s >= 1) Object.assign(m, { settled: true, from: m.to, last: m.to });
    });
  }
  function claim(k) { const v = any(free().filter((x) => x !== state.gone)); state.names[k] = v; send(v); }
  function release(k) { const v = state.names[k]; if (v < 0) return; state.names[k] = -1; state.gone = v; send(v); }

  // The hooks. The ring hangs on the last; the next press takes it to the next.
  const hangs = [0, 1, 2, 3, 4].map((k) => V(up3(spots['hang' + k])));
  const ringOff = parts.ring.position.clone().sub(hangs[0]);
  function hookNow(t) {
    const s = span(t - now.hook, 0, 0.55);
    const at = hangs[now.hook < 0 ? state.hook : now.from].clone().lerp(hangs[state.hook], s).add(ringOff);
    at.z += 0.13 * Math.sin(Math.PI * s);
    parts.ring.position.copy(at);
    parts.ring.rotation.z = now.hook > 0 ? 0.5 * Math.sin((t - now.hook) * 9) * Math.exp(-Math.max(0, t - now.hook - 0.4) * 3) : 0;
  }
  parts.ring.geometry.attributes.aOwn.array.forEach((id, i, own) => { if (i % 4 === 0 && OWN.includes(id)) own[i + 1] = code(0); });
  function happens() {
    const k = state.door;
    state.asks = state.hook === 2 ? k : -1;
    if (state.hook === 0) { claim(k); strike(k, state.names[k], 1.0); }
    if (state.hook === 1) strike(k, nameOf(k), 0.35);
    if (state.hook === 2) strike(k, ASK, 0.35);
    if (state.hook === 3) strike(k, FAIL, 0.35);
    if (state.hook === 4) { release(k); Object.assign(rings[k], { at: null, v: BASH }); }
    dyed();
  }

  // The bench: how high each pin stands, and which are lit.
  const [cx, cy, cz, hw] = spots.comb;
  const place = (s) => cx - hw + (2 * hw * s) / 30;
  const comb = Array.from({ length: PINS }, (_, i) => { const s = (30 * i) / (PINS - 1); return { s, h: 0.012 + 0.172 * loud(s), was: -1, lit: null }; });
  const blade = [...CUTS[Math.max(0, state.cut - 1)]];
  let from = [...blade];
  const edgeAt = parts.edge0.position.y;
  function cutNow(t) {
    const n = state.cut;
    const live = now.cut > 0 ? t - now.cut : 99;
    const want = CUTS[Math.max(0, n - 1)];
    const down = n === 0 ? 0 : n === 1 ? span(live, 0.10, 0.26) : span(live, 1.25, 1.42);
    const was = now.wasDown ? 1 - span(live, 0, 0.22) : 0;
    [0, 1].forEach((k) => {
      blade[k] = from[k] + (want[k] - from[k]) * span(live, 0.25, 1.15);
      for (const name of ['blade' + k, 'edge' + k]) parts[name].position.x = place(blade[k]);
      parts['edge' + k].position.y = edgeAt + 0.055 - 0.205 * Math.max(down, was);
    });
    if (n === 1 && down > 0.98 && live < 1 && !now.struck) { now.struck = true; click.burst([place(10), cy + G + 0.06, cz], [0, 0.9, 0.5], 1.1); }
    const rise = n > 1 ? 0.034 * span(live, 1.5, 2.1) : 0;
    comb.forEach((p, i) => {
      const gap = Math.min(Math.abs(p.s - blade[0]), Math.abs(p.s - blade[1]));
      const inside = p.s > blade[0] + 0.16 && p.s < blade[1] - 0.16;
      const h = gap < 0.16 ? p.h * (1 - Math.max(down, was)) : p.h + (inside ? rise : 0);
      const lit_ = down < 0.9 ? -1 : n === 1 ? (gap >= 0.16 && gap < 0.80 ? FAIL : -1) : inside ? 2 : -1;
      if (Math.abs(h - p.was) > 1e-4) { p.was = h; pins.put(i, M.makeTranslation(place(p.s), cy + G + h, cz)); }
      if (lit_ !== p.lit) { p.lit = lit_; if (lit_ < 0) pins.paint(i, 'bellhallbrass', 0.4); else pins.paint(i, 'bellhallvoice', code(lit_)); }
    });
    if (n && live < 2.6) shine(cx, cy + G + 0.42, cz + 0.30, (n === 1 ? 0.05 : 0.07) * span(live, n === 1 ? 0.1 : 1.3, n === 1 ? 0.3 : 1.6) * (1 - span(live, 1.9, 2.6)), n === 1 ? FAIL : 2);
  }
  saySlip();

  let turned = -1;
  function bookNow(t) {
    const s = !done['bellhall-book'] ? 0 : now.book > 0 ? span(t - now.book, 0.05, 1.25) : 1;
    if (s !== turned) { turned = s; curl(s); uniforms.uWet.value = s; under[0].visible = s < 0.99; under[1].visible = s > 0.01; }      // nothing is wet here: uWet says how far the leaf is, which is how the check sees it turn
    if (s > 0 && s < 1) shine(-6.7, 1.7 + G, 128.0, 0.06 * Math.sin(Math.PI * s), '#ffd9a0');
  }

  const ROPES = ['bellhall-one', 'bellhall-two', 'bellhall-three', 'bellhall-four'];
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      const k = ROPES.indexOf(id);
      if (k >= 0) return state.names[k] >= 0 ? 'Ring for ' + VOICES[state.names[k]].name : 'Ring for bash. Which one is that?';
      if (id === 'bellhall-names' && nobody()) return 'Deal four names, never two alike';
      if (id === 'bellhall-hooks') return HOOKS[(state.hook + 1) % 5][2];
      if (id === 'bellhall-cutter' && state.cut) return state.cut === 1 ? 'Find the quiet beside each cut' : state.cut < 4 ? 'Another candidate: ' + 'abc'[state.cut - 1] : 'Lift the blades';
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      now.last = t;
      if (done[id] && it(id).post) return it(id).post;
      const k = ROPES.indexOf(id);
      if (k >= 0 && t - began[k] > 0.5) { if (state.asks === k) state.asks = -1; dyed(); strike(k, nameOf(k)); }
      if (id === 'bellhall-names' && t - now.names > 1.6) {
        now.names = t;
        state.asks = -1;
        if (nobody()) {
          const left = [...EIGHT];
          for (let i = 0; i < 4; i += 1) { const v = any(left); left.splice(left.indexOf(v), 1); state.names[i] = v; send(v, 0.16 * i); strike(i, v, 1.15 + 0.34 * i); }
        } else {
          const gone = [...state.names];
          state.names.fill(-1);
          gone.forEach((v, i) => { if (v >= 0) send(v, 0.14 * i); strike(i, BASH, 1.1); });
        }
        dyed();
      }
      if (id === 'bellhall-hooks' && t - now.hook > 0.9) {
        now.from = state.hook;
        if (state.hook === 0) state.door = state.names.findIndex((v, i) => v >= 0 && i > state.door);
        if (state.door < 0) state.door = Math.max(0, state.names.findIndex((v) => v >= 0));
        state.hook = state.names[state.door] < 0 ? 0 : (state.hook + 1) % 5;      // where nobody has a name yet, the first thing is to claim one
        now.hook = t;
        happens();
      }
      if (id === 'bellhall-cutter' && t - now.cut > (state.cut === 1 ? 0.7 : 1.5)) { now.wasDown = state.cut > 0; from = [...blade]; state.cut = (state.cut + 1) % 5; now.cut = t; now.struck = false; saySlip(); }
      if (it(id).post) { now.book = t; done[id] = true; }
      return null;
    },
    update(t, dt, v) {
      if (!clock) { now.last = t; for (const r of rings) if (r.at !== null) r.at = t - 30; }      // rung in the other register: only its slate is left of it
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      uTime.value = time;
      uEye.value.set(v.x, 1.6 + G, v.z);
      glow.y = 1 + 0.022 * Math.sin(time * 6.7 + 2) * Math.sin(time * 2.3);
      much = 0;
      // Left alone for a while, one of the four finishes by itself.
      if (t - now.last > 45) { now.last = t; const k = Math.floor(Math.random() * 4); strike(k, nameOf(k)); }
      bellsNow(t);
      tagsNow(t);
      hookNow(t);
      cutNow(t);
      bookNow(t);
      extra.w = much;
    },
  };
}
