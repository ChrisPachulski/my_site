// What the gate's two towers have in common on the site (watch.js, customs.js), as world-models/town/interiors/towerkit.py has it for their models: how their shell is
// drawn, what is written and how it is laid on a flat piece, and the leaf of a book that turns.
//
//   shell(day, plan, { inks, words, kinds, head })   LOOK.pictures of one of them: its wall, floor, vault and the fields through its slit, and the room's own kinds after those
//   hand(ctx, { set, group, spots })     face, fit, wrapped, cut: to write with; on(name), slate(name, w, h, px): a flat piece (towerkit.py ways()), a sheet laid on it
//   leaves(ctx, h, { parts, spots }, pages)      the open book; turn(s) lays its leaf over
//   ease, span, even, ago                0 to 1 over a while, and what dies away
import { paper } from './many.js';
import { KIND } from './paints.js';

export const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
export const span = (t, a, b) => ease((t - a) / (b - a));
export const even = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
export const ago = (t, k) => (t > 0 ? Math.exp(-t * k) : 0);

const HEAD = `
// Where a noise passes a mark, as sharp as the screen can show it: how far past it a spot is, in pixels.
float past(float v, float at) { return clamp((v - at) / max(fwidth(v), 1e-5), -400.0, 400.0); }
float boxed(vec2 q, vec2 b) { vec2 d = abs(q) - b; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0); }
`;
const KINDS = `
  } else if (kind == ${KIND.watchwall}) {                            // rough stone in courses under coats of limewash, a painted foot, and a running wave under the cornice
    float y = p.y; float u = s.x + (an.x > an.z ? 0.0 : 31.0); float high = 0.225; float row = floor((y - 0.02) / high); float long_ = 0.34 + 0.32 * hash(vec2(row, 6.0)); float at_ = u / long_ + 5.0 * hash(vec2(row, 2.0)); vec2 id = vec2(floor(at_), row); vec2 c = vec2(fract(at_) * long_, fract((y - 0.02) / high) * high);
    float wob = 0.016 * (noise(s * 5.0) - 0.5) + 0.006 * (noise(s * 23.0) - 0.5); float d = min(min(c.x, long_ - c.x), min(c.y, high - c.y)) + wob; float round_ = smoothstep(-0.004, 0.046, d); float j = smoothstep(0.001, 0.009 + px, d); float near_ = 1.0 - smoothstep(0.0006, 0.0040, px); float one = hash(id * 1.7 + 0.5);
    float gone = fbm(s * 1.05 + 19.0) + 0.10 * smoothstep(0.45, 0.0, y) + 0.030 * round_ + 0.012 * (noise(s * 26.0) - 0.5) + 0.004 * (noise(s * 90.0) - 0.5); float in_edge = past(gone, LOST_); float off = clamp(in_edge + 0.5, 0.0, 1.0); in_edge *= px;
    float stroke = noise(vec2(u * 7.0 + y * 3.0, y * 62.0)) * near_; vec3 lime = col * (0.86 + 0.22 * grime) * (1.0 + 0.45 * ga.g + 0.25 * gb.b) * mix(0.88, 1.0, round_) * (0.97 + 0.05 * stroke) * (0.94 + 0.12 * one);
    vec3 st = STONE_ * (0.50 + 0.62 * one) * mix(vec3(0.94, 0.98, 1.06), vec3(1.10, 0.94, 0.80), hash(id + 9.0)) * (0.80 + 0.36 * grime + 0.6 * ga.r) * (0.90 + 0.20 * noise(s * vec2(60.0, 74.0)) * near_); st = mix(st * 0.34 + vec3(0.030, 0.024, 0.018), st, j);
    float hand_ = 0.0035 * (noise(s * 17.0) - 0.5); float foot_ = smoothstep(px, -px, y - 0.64 + hand_); vec3 ft = FOOT0 * (0.72 + 0.46 * fbm(s * vec2(2.0, 5.0) + 3.0)) * (0.92 + 0.10 * stroke) * mix(0.88, 1.0, round_); ft = mix(ft, FOOT2, 0.9 * smoothstep(0.0055 + px, 0.0035, abs(y - 0.600 + hand_))); lime = mix(lime, ft, foot_); lime = mix(lime, FOOT1, smoothstep(0.011 + px, 0.009, abs(y - 0.645 + hand_)));
    float band = min(y - 2.275, 2.545 - y) + hand_; if (band > -0.02 && p.z < HI.z + 0.012) { float w = (y - 2.315) / 0.19; float pw = px / 0.19; float f_ = fract(u / 0.23) * 1.21; vec2 q_ = vec2(f_ - 0.62, w - 0.54); float an_ = fract(atan(q_.y, q_.x) / 6.28318 + 0.5); float arm = length(q_) - 0.40 + 0.30 * an_; float wave = max(smoothstep(pw, -pw, abs(arm) - 0.062), smoothstep(pw, -pw, w - 0.10 - 0.52 * pow(max(0.0, 1.0 - abs(f_ - 0.10) / 0.42), 2.0) - 0.30 * smoothstep(0.90, 1.21, f_))); wave *= step(0.0, w) * step(w, 1.0);
      vec3 bd = mix(FOOT0 * (0.80 + 0.36 * fbm(s * vec2(2.0, 6.0) + 11.0)), FOOT2, 0.92 * wave); BANDED_ bd = mix(bd, FOOT2, smoothstep(0.0045 + px, 0.0025, abs(band - 0.020))); bd = mix(FOOT1, bd, smoothstep(0.008, 0.008 + px, band)); float worn = clamp(past(fbm(s * 1.3 + 63.0 + 0.34 * vec2(noise(s * 5.0), noise(s * 5.0 + 7.0))) + 0.030 * (noise(s * 16.0) - 0.5) + 0.012 * (noise(s * 42.0) - 0.5), 0.655) + 0.5, 0.0, 1.0); lime = mix(lime, bd * (0.88 + 0.24 * grime) * (0.94 + 0.08 * stroke), smoothstep(0.0, px, band) * (1.0 - 0.85 * worn)); }
    float drip = smoothstep(0.58, 0.86, noise(vec2(s.x * 6.0, s.y * 0.45))) * smoothstep(0.9, 2.4, y) * 0.26; lime *= 1.0 - drip * vec3(0.55, 0.60, 0.66); lime *= mix(0.62, 1.0, smoothstep(0.0, 0.40, y + 0.22 * grime)); float crack = smoothstep(0.0016 + 0.6 * px, 0.0004, abs(fbm(s * vec2(1.5, 0.8) + 4.0) - 0.50)) * smoothstep(0.60, 0.74, noise(s * 0.8 + 2.0)); lime *= 1.0 - 0.13 * crack;
    lime = mix(lime, lime * 1.22 + 0.03, 0.55 * smoothstep(-0.0070, -0.0015, in_edge) * (1.0 - off)); st *= 1.0 - 0.55 * smoothstep(0.018, 0.0, in_edge); col = mix(lime, st, off); h = mix(0.0085 * round_ + 0.0010 * stroke + 0.0022 * gb.b + 0.007, 0.012 * round_ * j + 0.0035 * ga.r, off) * (0.35 + 0.65 * near_); rough = mix(0.88, 0.94, off); deep = mix(1.0, mix(0.72, 1.0, j), off);
    WALLED_
  } else if (kind == ${KIND.watchfloor}) {                           // paving laid in rings about the middle of the room, and round it a star of eight points in cut stone
    vec2 m = s - vec2((LO.x + HI.x) * 0.5, (LO.z + HI.z) * 0.5) - OFF_; float rr = length(m); float a = atan(m.y, m.x) / 6.28318 + 0.5; float wide = 0.43; float row = floor((rr - 1.06) / wide); float mid_ = 1.06 + (row + 0.5) * wide; float n_ = floor(6.28318 * mid_ / 0.62 + 0.5); float at_ = a * n_ + 0.5 * mod(row, 2.0) + 0.16 * hash(vec2(floor(a * n_ + 0.5 * mod(row, 2.0)), row)); vec2 id = vec2(mod(floor(at_), n_), row);
    float cx = (min(fract(at_), 1.0 - fract(at_))) * 6.28318 * rr / n_; float cy = min(rr - 1.06 - row * wide, 1.06 + (row + 1.0) * wide - rr); float wob = 0.008 * (noise(s * 7.0) - 0.5) + 0.004 * (noise(s * 31.0) - 0.5); float d = min(cx, cy) + wob; float near_ = 1.0 - smoothstep(0.0006, 0.0040, px);
    float j = smoothstep(0.0015, 0.0085 + px, d); float one = hash(id * 1.31 + 0.7); float path = smoothstep(0.95, 0.15, boxed(s - PATH_.xy, PATH_.zw) + 0.30 * (noise(s * 1.3) - 0.5)); path = max(path, 0.85 * smoothstep(0.62, 0.10, abs(rr - 1.25) - 0.15 * noise(s * 2.0)));
    vec3 st = col * (0.60 + 0.60 * one) * mix(vec3(0.95, 0.99, 1.05), vec3(1.12, 0.95, 0.80), hash(id + 5.0)) * (0.82 + 0.34 * grime + 0.8 * ga.r + 0.3 * gb.b); float seam = j; float sl = mix(0.62, 0.26, path) + 0.10 * one; float hh = 0.006 * smoothstep(0.0, 0.035, d) * j + 0.0030 * one + 0.003 * ga.r;
    if (rr < 1.06) { float k = abs(fract(a * 8.0 + 0.5) - 0.5) * 2.0; float half_ = step(0.5, fract(a * 8.0 + 0.5)); float big = step(0.5, abs(fract(a * 4.0 + 0.25) - 0.5) * 2.0); float tip = mix(0.80, 0.96, big); float rim = mix(tip, 0.56, pow(k, 0.72)); float w = max(px, 0.0008) * 0.8;
      float cloud = fbm(s * 5.2 + half_ * 9.0 + floor(a * 8.0) * 3.0); float vein = 1.0 - smoothstep(0.0, 0.05 + px, abs(fbm(s * 4.0 + 1.6 * cloud) - 0.48)); vec3 light_ = PALE_ * (0.70 + 0.50 * cloud); vec3 dark_ = FOOT0 * (0.80 + 0.90 * cloud); vec3 red_ = STAR_ * (0.70 + 0.70 * cloud);
      vec3 t = mix(dark_, half_ > 0.5 ? light_ : red_, smoothstep(w, -w, rr - rim)); seam = min(smoothstep(0.0010, 0.0035 + px, abs(rr - rim)), smoothstep(0.0010, 0.0035 + px, k * rr * 0.39 + step(rim, rr))); seam = min(seam, smoothstep(0.0010, 0.0035 + px, (1.0 - k) * rr * 0.39 + step(rim, rr) * 0.02)); float ring_ = smoothstep(w, -w, abs(rr - 1.030) - 0.030); t = mix(t, light_, ring_); seam = min(seam, smoothstep(0.0010, 0.0040 + px, min(abs(rr - 1.0), abs(rr - 1.058))));
      st = mix(t, t * 0.55 + 0.02, 0.45 * vein) * (1.0 + 0.5 * ga.r) * (0.84 + 0.28 * grime); sl = 0.24; hh = 0.0026 * seam; j = seam; }
    col = mix(vec3(0.075, 0.062, 0.050) * (0.6 + 0.8 * grime), st * mix(0.80, 1.12, clamp(path + 0.4 * (grime - 0.45), 0.0, 1.0)), j); rough = mix(1.0, sl, j); coat = (0.30 + 0.55 * path) * j; h = hh * near_; deep = mix(0.76, 1.0, j);
    float stain = smoothstep(0.55, 0.80, fbm(s * 1.2 + 5.0)); col *= 1.0 - 0.28 * stain; vec2 wall_ = min(s - LO.xz, HI.xz - s); col *= mix(0.60, 1.0, smoothstep(0.0, 0.24, min(wall_.x, wall_.y)));
    FLOORED_
    float shade_ = 0.0; SHADES_ col *= 1.0 - shade_; coat *= 1.0 - 0.7 * shade_;
  } else if (kind == ${KIND.watchvault}) {                           // brick, course over course up each of its four sides, under a wash gone thin; black where the lamp has smoked
    bool across_ = an.x > an.z; float run_ = across_ ? p.z : p.x; float lean = across_ ? min(p.x - LO.x, HI.x - p.x) : min(p.z - LO.z, HI.z - p.z); float v = acos(clamp(1.0 - lean / 2.64, -1.0, 1.0)) * 2.05;
    vec2 b = vec2(run_ / 0.268, v / 0.0745); float row = floor(b.y); b.x += 0.5 * mod(row, 2.0) + 0.12 * hash(vec2(row, 3.0)); vec2 id = vec2(floor(b.x), row + (across_ ? 0.0 : 77.0)); vec2 c = fract(b); float near_ = 1.0 - smoothstep(0.0010, 0.0060, px);
    float dj = min(min(c.x, 1.0 - c.x) * 0.268, min(c.y, 1.0 - c.y) * 0.0745) + 0.003 * (noise(vec2(run_, v) * 40.0) - 0.5); float j = smoothstep(0.0025, 0.0085 + px, dj); vec2 q = vec2(run_ + (across_ ? 0.0 : 41.0), v); vec3 br = BRICK_ * (0.52 + 0.72 * hash(id + 1.0)) * mix(vec3(1.0), vec3(1.10, 0.80, 0.66), hash(id + 5.0)) * (1.0 + 0.9 * ga.r); br = mix(col * 0.62 * (0.7 + 0.5 * grime), br, j);
    float gone = fbm(q * 0.95 + 27.0) + 0.040 * j + 0.013 * (noise(q * 24.0) - 0.5) + 0.0045 * (noise(q * 80.0) - 0.5); float in_edge = past(gone, 0.535); float off = clamp(in_edge + 0.5, 0.0, 1.0); in_edge *= px; vec3 lime = col * (0.82 + 0.30 * grime) * (1.0 + 0.5 * ga.g) * mix(0.945, 1.0, j) * (0.98 + 0.04 * hash(id + 3.0)) * (0.90 + 0.18 * fbm(q * vec2(0.8, 2.2) + 9.0)); lime = mix(lime, lime * 1.2 + 0.03, 0.4 * smoothstep(-0.008, -0.002, in_edge) * (1.0 - off)); br *= 1.0 - 0.45 * smoothstep(0.020, 0.0, in_edge);
    col = mix(lime, br, off * 0.92); vec2 up_ = p.xz - vec2((LO.x + HI.x) * 0.5, (LO.z + HI.z) * 0.5) - OFF_; float smoke = smoothstep(2.0, 0.55, length(up_)) * SMOKE_; col = mix(col, vec3(0.026, 0.023, 0.022), clamp(0.86 * smoke * smoothstep(0.12, 0.80, fbm(q * 2.3 + 3.0) + 0.55 * smoke), 0.0, 0.9));
    float web_ = smoothstep(0.30, 0.0, length(vec2(min(p.x - LO.x, HI.x - p.x), min(p.z - LO.z, HI.z - p.z)))) ; col *= 1.0 - 0.35 * web_; h = ((0.0065 * j + 0.0030 * hash(id + 7.0)) * mix(0.22, 1.0, off) + 0.0080 * (1.0 - off)) * near_ + 0.002 * ga.r + 0.0014 * noise(q * vec2(5.0, 40.0)) * near_ * (1.0 - off); rough = 0.94; deep = mix(0.80, 1.0, max(j, 0.8 * (1.0 - off)));
  } else if (kind == ${KIND.watchview}) {                            // the fields south of the wall, through a slit: three hills behind each other, the road, trees
    vec2 q = vec2(p.x - VIEW_, p.y - 1.60); vec3 t = mix(SKY1, SKY0, smoothstep(-0.05, 0.75, q.y)); float cl = smoothstep(0.50, 0.74, fbm(vec2(q.x * 2.6 + 3.0, q.y * 7.0))); t = mix(t, t * 1.22 + 0.05, cl * step(0.05, q.y)); float disc = length(q - vec2(0.16, 0.52)); t += SUN_ * (0.9 * smoothstep(0.052, 0.046, disc) + 0.35 * exp(-disc * 6.0)) * MOON_;
    for (int k = 0; k < 3; k++) { float fk = float(k); float top_ = 0.10 - 0.085 * fk + 0.045 * sin(q.x * (5.0 - fk) + fk * 2.1) + 0.018 * sin(q.x * 13.0 + fk); vec3 hl = mix(HILL_, SKY1, 0.62 - 0.27 * fk) * (0.86 + 0.28 * noise(vec2(q.x * 30.0, q.y * 60.0) + fk * 9.0));
      vec2 lot = vec2(q.x * (15.0 - 3.0 * fk) + 6.0 * (q.y - top_), (q.y - top_) * (34.0 - 8.0 * fk)); float own_ = hash(floor(lot) + fk * 7.0); hl *= mix(vec3(1.0), own_ > 0.62 ? vec3(1.30, 1.16, 0.74) : vec3(0.84, 0.94, 0.82), 0.7 * step(0.30, own_)) * (1.0 - 0.35 * smoothstep(0.10, 0.02, min(fract(lot.x), fract(lot.y)))); hl *= 0.80 + 0.32 * smoothstep(0.10, 0.0, top_ - q.y); t = mix(t, hl, smoothstep(0.002, -0.002, q.y - top_));
      float n_ = 24.0 - 6.0 * fk; float cc = q.x * n_ + fk * 3.7; float ci = floor(cc); float ht = (0.034 + 0.022 * fk) * (0.7 + 0.6 * hash(vec2(ci, fk + 8.0))); float tx = (fract(cc) - 0.3 - 0.4 * hash(vec2(ci, fk + 5.0))) / n_; float ty = (q.y - top_ + 0.004) / ht; float tw = ht * 0.16 * sqrt(max(0.0, sin(3.1416 * pow(clamp(ty, 0.0, 1.0), 0.72)))); t = mix(t, mix(HILL_, SKY1, 0.50 - 0.24 * fk) * mix(0.34, 0.66, smoothstep(-0.4, 0.8, tx / max(tw, 1e-4))), step(0.40, hash(vec2(ci, fk + 2.0))) * smoothstep(0.0012, -0.0012, abs(tx) - tw) * step(0.0, ty) * step(ty, 1.0)); }
    float dn = -q.y - 0.08; if (dn > 0.0) { float rd = abs(q.x + 0.05 - 0.05 * sin(dn * 9.0)) / (0.015 + dn * 0.55); t = mix(t, ROAD_ * (0.8 + 0.3 * noise(q * 80.0)), smoothstep(0.26, 0.20, rd)); } col = vec3(0.0); give = t * VIEWLIT_; rough = 1.0;
`;

// What stands on the floor darkens it at its foot, finer than the light map keeps: a line of code for each of the plan's solids.
const shades = (plan) => plan.solids.filter((s) => !s.id.startsWith('leaf') && !s.only).map((s) => {
  const n = (v) => v.toFixed(3);
  const d = s.half ? `boxed(s - vec2(${n(s.at[0])}, ${n(s.at[1])}), vec2(${n(s.half[0] - 0.05)}, ${n(s.half[1] - 0.05)}))` : `length(s - vec2(${n(s.at[0])}, ${n(s.at[1])})) - ${n(s.r - 0.05)}`;
  return `shade_ = max(shade_, 0.62 * exp(-max(${d}, 0.0) * 11.0));`;
}).join(' ');

export function shell(day, plan, { inks = {}, words = {}, kinds = '', head = '' }) {
  const flat = { STONE_: day ? '#a4947a' : '#6f6880', PALE_: day ? '#d9cdb6' : '#a097b0', STAR_: day ? '#8e3324' : '#6d2b40', BRICK_: day ? '#a55f43' : '#6e4650', HILL_: day ? '#5f7f45' : '#1a3436', ROAD_: day ? '#cbb890' : '#6f688c', SUN_: day ? '#fff0c4' : '#e6ecff',
    FOOT: day ? ['#2d5560', '#23343c', '#d8bd84'] : ['#24406a', '#171d30', '#a98c5a'], SKY: day ? ['#79aed6', '#e9e4cf'] : ['#141a48', '#6a4a94'], ...inks };
  // A room's own lines go in first, so that the inks are found in them too.
  const own = { WALLED_: '', FLOORED_: '', BANDED_: '', ...words };
  const code = ['WALLED_', 'FLOORED_', 'BANDED_'].reduce((text, name) => text.replaceAll(name, () => own[name]), KINDS + kinds);
  return {
    head: HEAD + head,
    kinds: code,
    inks: Object.fromEntries(Object.entries(flat).flatMap(([name, v]) => (Array.isArray(v) ? v.map((css, i) => [name + i, css]) : [[name, v]]))),
    words: { LOST_: '0.640', OFF_: 'vec2(0.0)', PATH_: 'vec4(0.0)', SMOKE_: '1.0', MOON_: day ? '0.25' : '1.0', VIEWLIT_: day ? '0.55' : '0.40', VIEW_: (plan.door.out[0] < 0 ? 6.28 : -6.28).toFixed(2), SHADES_: shades(plan), ...Object.fromEntries(Object.entries(words).filter(([name]) => !/^(WALLED|FLOORED|BANDED)_$/.test(name))) },
  };
}

export function hand(ctx, { set, group, spots }) {
  const { THREE, rig } = ctx;
  const G = set.ground;
  const V = (a) => new THREE.Vector3(...a);
  const up3 = ([x, y, z]) => [x, y + G, z];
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
  function cut(g, text, x, y) { const c = g.fillStyle; g.fillStyle = 'rgba(0,0,0,0.65)'; g.fillText(text, x, y - 3); g.fillStyle = c; g.fillText(text, x, y); }
  const on = (name) => { const [x, y, z, ...a] = Array.isArray(name) ? name : spots[name]; return [[x, y + G, z], a.slice(0, 3), a.slice(3, 6)]; };
  const slate = (name, w, h, px, draw = () => {}) => {
    const mesh = paper(ctx, ...on(name), w, h, draw, px);
    group.add(mesh);
    return { mesh, write(fn) { rig.redraw(mesh.material.map, (g, W, H) => { g.clearRect(0, 0, W, H); fn(g, W, H); }); } };
  };
  return { V, up3, face, fit, wrapped, cut, on, slate, G };
}

// The book (towerkit.py book()): pages, four of what is on them: the left one and the right one, the leaf's face, and its back once it lies over on the left.
export function leaves(ctx, { V, G }, { parts, spots, group }, [onLeft, onRight, onLeaf, onBack]) {
  const [bx, by, bz, ...own] = spots.book;
  const [U, N, T] = [own.slice(0, 3), own.slice(3, 6), own.slice(6, 9)].map(V);      // along the page, off it, and toward the reader
  const page = (along, off, draw) => paper(ctx, V([bx, by + G, bz]).addScaledVector(U, along).addScaledVector(N, off).toArray(), U.toArray(), T.clone().negate().toArray(), 0.215, 0.325, draw, 2200);
  const left = page(-0.145, 0.0065, onLeft);
  const right = page(0.145, 0.0072, onRight);
  const over = page(-0.145, 0.0105, onBack);
  group.add(left, right, over);
  const leaf = paper(ctx, [0, 0, 0], U.toArray(), T.clone().negate().toArray(), 0.215, 0.325, onLeaf, 2200);
  leaf.position.copy(U.clone().multiplyScalar(0.145).addScaledVector(N, 0.0125));
  parts.page.add(leaf);
  const home = parts.page.position.clone();
  return (s) => {
    parts.page.quaternion.setFromAxisAngle(T, Math.PI * 0.985 * s);
    parts.page.position.copy(home).addScaledVector(N, 0.004 * Math.sin(Math.PI * s));
    leaf.visible = s < 0.5; over.visible = s > 0.93; left.visible = s < 0.86; right.visible = s > 0.12;
  };
}
