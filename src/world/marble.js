// The order's second stone: the coloured marbles in its panels, discs and shafts, as the Pantheon's walls are faced in slabs of
// giallo antico, pavonazzetto, porphyry and serpentine between white mouldings. rig.js's stone, with what is in the slab cut out of
// the floor's own four maps (rig.js FLOOR_MAPS: veins in a net, veins in a run, crystals, wear) and a polish.
//
// Which marble a face is of goes by its paint: a tint's hue says so (order.js and openings.mjs have the tints), and in the plain
// panels, where they are. A slab reads its own place in the maps, turned its own way; the two tall panels of a pier are the
// leaves of one block, opened like a book.
import { stone, color, FLOOR_MAPS } from './rig.js';
import { fine, patched } from './mould.js';

// After hours a dark stone's veins: seams that run one way right through the block.
const HEAD = `
uniform vec3 mbVein; uniform float mbDepth; uniform float mbCrack; uniform vec3 mbTone[5]; uniform float mbKind;
float mbHash(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
float mbRow(vec3 i, float t) { return mix(mbHash(i), mbHash(i + vec3(1, 0, 0)), t); }
float mbSlab(vec3 i, vec3 f) { return mix(mbRow(i, f.x), mbRow(i + vec3(0, 1, 0), f.x), f.y); }
float mbNoise(vec3 x) { vec3 i = floor(x); vec3 f = smoothstep(0.0, 1.0, fract(x)); return mix(mbSlab(i, f), mbSlab(i + vec3(0, 0, 1), f), f.z); }
${'' /* The pieces of a broken stone: how far a spot is from where its piece ends (in pieces), and the piece's number. */}
vec4 mbCells(vec2 x) {
  vec2 i = floor(x); vec2 f = x - i; vec3 a = vec3(9.0); vec2 at = vec2(0.0); float second = 9.0; vec2 other = vec2(0.0);
  for (int k = 0; k < 9; k++) {
    vec2 c = vec2(float(k % 3), float(k / 3)) - 1.0; float h = sbH2(i + c); vec2 to = c + 0.1 + 0.8 * vec2(h, fract(h * 57.3)) - f; float d = dot(to, to);
    if (d < a.x) { second = a.x; other = at; a = vec3(d, h, 0.0); at = to; } else if (d < second) { second = d; other = to; }
  }
  return vec4(dot(0.5 * (at + other), normalize(other - at + 1e-5)), a.x, fract(a.y * 91.7), 0.0);
}
float mbBent(vec3 x) { vec3 i = floor(x); vec3 f = x - i; return mix(mbSlab(i, f), mbSlab(i + vec3(0, 0, 1), f), f.z) - 0.5; }
`;
const VEINS = `
{
  vec3 w = vSbWorld; vec3 wx = dFdx(w); vec3 wy = dFdy(w);
  float px = length(fwidth(w)); float near = 1.0 - smoothstep(0.004, 0.016, px);
  float r = length(w.xz); float a = atan(w.x, -w.z) * 57.29578; float bay = floor(a / 45.0 + 0.5); float c = a - 45.0 * bay;
  ${'' /* The face's own axes, metres along it and up it, and its number. */}
  vec2 way = r < 13.05 ? vec2(-w.z, w.x) / r : normalize(vec2(-sbGn.z, sbGn.x) + 1e-5);
  bool level = abs(sbGn.y) > 0.7;
  vec2 p = level ? w.xz : vec2(r < 13.05 ? a * 0.22689 : dot(w.xz, way), w.y);
  vec2 dx = level ? wx.xz : vec2(dot(wx.xz, way), wx.y); vec2 dy = level ? wy.xz : vec2(dot(wy.xz, way), wy.y);
  float zone = w.y < 2.86 ? 0.0 : w.y < 4.3 ? 1.0 : w.y < 5.0 + mod(a - 214.0, 360.0) / 75.0 ? 2.0 : 3.0;
  float id = mod(bay, 8.0) * 11.0 + zone * 131.0 + step(-12.9, c) + step(-3.6, c) + step(3.6, c) + step(12.9, c);
  float pier = floor(a / 45.0); float joint = 0.0;
  if (mbKind > 4.5) id = 1000.0 + floor(p.x / 2.0) * 3.0;
  float under = 0.0;                                                                                  ${'' /* the panels under the gallery: three to a landing, five to a ramp */}
  if (mbKind < 0.0 && level) {
    float o = mod(a + 3.2, 45.0); under = 1.0 + step(6.4, o) + step(13.8, o) + step(18.6, o) + step(22.2, o) + step(29.2, o) + step(33.0, o) + step(37.6, o);
    id = r < 13.05 ? mod(floor((a + 3.2) / 45.0), 8.0) * 9.0 + under + 500.0 : floor((w.x + 2.27) / 1.48) + 5.0 * step(17.35, w.z) + 600.0;
  }
  if (mbKind < 0.0 && !level && (r > 13.05 || zone < 0.5)) {
    vec2 s = vec2(cos(bay * 0.7853982), sin(bay * 0.7853982));
    bool side = r > 13.05 && abs(dot(way, s)) < 0.5; bool door = abs(bay) > 3.5;
    if (side) { p.x = dot(w.xz, vec2(s.y, -s.x)) - (door ? 14.247 : 14.617); way = vec2(s.y, -s.x); dx.x = dot(wx.xz, way); dy.x = dot(wy.xz, way); if (!door) joint = sbLineAt(abs(p.x), 0.0012, px); }
    else p.x = r > 13.05 ? dot(w.xz, s) + 3.0 : (a - pier * 45.0 - 22.5) * 0.22689;
    id = side ? mod(bay, 8.0) * 11.0 + 700.0 + step(0.0, c) : r > 13.05 ? bay + 800.0 : mod(pier, 8.0) + 300.0;
    if (p.x < 0.0) { p.x = -p.x; dx.x = -dx.x; dy.x = -dy.x; }
  }
  ${'' /* 0 pavonazzetto, 1 giallo antico, 2 porphyry, 3 serpentine, 4 a shaft's; shade is the tint's, taken out. */}
  vec3 tint = fnShade; float hue = tint.r / max(tint.b, 1e-3);
  float kind = mbKind; float shade = tint.g;
  if (kind < 0.0) {
    kind = r > 13.05 && abs(bay) < 3.5 ? 0.0 : 1.0;
    if (hue > 1.35) { kind = 2.0; shade /= 0.45; }
    else if (hue > 1.2) { kind = 3.0; shade /= 0.62; }
    else if (hue > 1.08) { kind = level ? step(13.05, r) : mod(floor(abs(c) / 12.9) + bay, 2.0) < 0.5 ? 1.0 : 0.0; shade /= 0.85; }
    else if (hue < 0.985) { kind = level ? (under < 1.5 ? 2.0 : 3.0) : mod(r > 13.05 ? bay : pier, 2.0) < 0.5 ? 2.0 : 3.0; shade /= 0.74; }
  }
  if (kind > 3.5 && kind < 4.5) { id = mod(bay, 8.0) * 13.0 + 900.0 + 5.0 * step(0.0, c); joint = 0.7 * sbLineAt(abs(w.y - 1.6 - fract(id * 0.37) * 1.2), 0.0012, px); shade = pow(vColor.g, 1.5); }
  float n1 = sbH2(vec2(id, 3.0)); float n2 = fract(n1 * 57.31); float n3 = fract(n1 * 191.7); float n4 = fract(n1 * 733.1);
  float g = sbMap(vec4(0.0, 1.0, 0.0, 0.0), vec4(0.0, 0.0, 0.3, 0.7), p / 1.1 + n3 * 5.0, dx / 1.1, dy / 1.1, 0.0);
  vec3 tone = mbTone[int(min(kind, 4.0) + 0.5)];
  if (vColor.g < 0.19 && hue > 1.0) tone = diffuseColor.rgb;                                        ${'' /* the dark behind a window's lattice */}
  else if (kind > 1.5 && kind < 3.5) {
    float t = n1 * 6.2832; mat2 T = mat2(cos(t), sin(t), -sin(t), cos(t)); vec2 l = T * p; vec2 lx = T * dx; vec2 ly = T * dy; vec2 o = vec2(n2, n3) * 11.0;
    float size = kind > 2.5 ? 0.62 : 0.34;
    float c1 = textureGrad(sbVeins, l / size + o, lx / size, ly / size).b; float c2 = textureGrad(sbVeins, l / 1.6 + o.yx, lx / 1.6, ly / 1.6).b;
    float bed = min(c1, 0.47) - 0.30; float lump = min(c2, 0.47) - 0.30; float lath = smoothstep(0.47, 0.74, c1);
    tone *= (1.0 + 0.45 * g + 1.6 * bed + 2.2 * lump + 0.5 * (sbF2(p * 1.5 + id) - 0.5)) * mix(0.86, 1.16, n2);
    tone = mix(tone, mbTone[0] * (kind > 2.5 ? vec3(0.50, 0.62, 0.42) : vec3(0.80, 0.58, 0.52)), (kind > 2.5 ? 0.85 : 0.72) * lath);
  } else {
    float turn = kind > 3.5 ? 1.05 + 0.5 * (n2 - 0.5) : (n3 < 0.5 ? -1.0 : 1.0) * (0.45 + 0.6 * n2);
    float size = kind > 0.5 && kind < 1.5 ? 1.5 : 1.9 + 0.6 * n4;
    mat2 T = mat2(cos(turn), sin(turn) * 1.35, -sin(turn), cos(turn) * 1.35) / (size * 1.15);
    vec2 at = T * p + vec2(n1 * 7.3, n2 * 5.1); vec2 ax = T * dx; vec2 ay = T * dy;
    vec4 m = textureGrad(sbVeins, at, ax, ay); vec4 b = textureLod(sbVeins, at, 5.0); vec4 h = textureLod(sbVeins, at, 3.4);
    float wd = 0.055 + 0.085 * clamp(max(length(ax), length(ay)) * 1024.0 - 0.7, 0.0, 3.5);
    float grain = (0.07 * (sbN2(p * 140.0) - 0.5) + 0.05 * (sbN2(p * 410.0) - 0.5)) * near;
    float haze = sbF2(T * p * vec2(2.2, 5.0) + id);
    if (mbCrack > 0.0) {
      tone *= (1.0 + 0.5 * g) * mix(0.78, 1.30, smoothstep(0.25, 0.68, haze)) * (0.86 + 0.30 * n4);
      float cut = 0.42 + 0.30 * (0.5 - sbF2(T * p * vec2(1.6, 4.0) + id + 30.0));
      tone *= 1.0 - 0.42 * smoothstep(cut - wd, cut + wd, m.g + grain);
    } else if (kind > 0.5 && kind < 1.5) {
      ${'' /* Giallo antico: ochre, cream where it is bleached, broken by rust and a little purple. */}
      vec2 l = T * p * size * 1.15; vec2 q = l + 0.09 * vec2(sbN2(l * 5.0 + id), sbN2(l * 5.0 + id + 40.0)) + 0.022 * vec2(sbN2(l * 23.0), sbN2(l * 23.0 + 9.0));
      vec4 big = mbCells(q / vec2(0.30, 0.19) + id * 3.0); vec4 small = mbCells(q / vec2(0.105, 0.075) + id * 5.0);
      bool crushed = fract(big.z * 7.0) > 0.45; float one = crushed ? fract(big.z * 0.6 + small.z) : big.z;                  ${'' /* some of the pieces are broken again */}
      float wide = mix(0.0010, 0.0075, pow(sbN2(l * 3.3 + id + 60.0), 2.0)); float soft = 0.6 * px + 0.0006;
      float seam = 1.0 - smoothstep(wide - soft, wide + soft, big.x * 0.19); float hair = crushed ? 1.0 - smoothstep(0.0009 - soft, 0.0011 + soft, small.x * 0.075) : 0.0;
      tone *= (1.0 + 0.55 * g) * (0.93 + 0.14 * fract(one * 13.0));
      float pale = smoothstep(0.34, 0.72, sbF2(l * vec2(1.1, 2.4) + id) + 0.26 * (fract(one * 5.0) - 0.5) + 0.3 * (n1 - 0.5));      ${'' /* bleached in clouds, piece by piece */}
      tone = mix(tone, mbTone[0] * vec3(1.02, 0.94, 0.79), 0.74 * pale); tone *= mix(vec3(1.0), vec3(0.97, 0.87, 0.74), step(0.80, fract(one * 31.0)));
      tone *= 1.0 + 0.16 * (sbN2(q * vec2(16.0, 60.0) + one * 50.0) - 0.5);
      float net = smoothstep(0.40 - wd, 0.46 + wd, m.r + grain);
      tone = mix(tone, tone * vec3(0.55, 0.38, 0.30), (0.45 + 0.55 * near) * min(1.0, 0.85 * seam * (0.35 + 0.65 * sbN2(l * 6.0 + 7.0)) + 0.40 * hair / (1.0 + 250.0 * px) + 0.45 * net));
    } else {
      ${'' /* Pavonazzetto: a pale body broken up and drawn out, violet and grey in the breaks, ochre soaked in beside them. */}
      bool run = n4 > 0.62 || kind > 3.5; float v = (run ? m.g : m.r) + grain; float soak = run ? b.g : b.r; float halo = run ? h.g : h.r;
      float drift = sbF2(T * p * vec2(1.6, 4.0) + id + 30.0); float cut = 0.30 * (0.5 - drift) + (kind > 3.5 ? 0.50 : mix(0.42, 0.56, n3 * n3));
      float wide = smoothstep(cut - wd, cut + wd, v); float core = smoothstep(cut + 0.10, cut + 0.36, v); float by = smoothstep(0.21, 0.44, halo);
      tone *= (1.0 + 0.34 * g) * mix(vec3(0.82, 0.81, 0.81), vec3(1.0, 0.985, 0.955), smoothstep(0.22, 0.60, haze));
      float ochre = smoothstep(0.19, 0.36, soak) * smoothstep(0.34, 0.58, sbF2(p * 2.3 + id)) * (0.4 + 0.6 * n2);
      tone = mix(tone, tone * vec3(0.93, 0.74, 0.48), 0.8 * ochre * (0.45 + 0.55 * by));
      tone = mix(tone, mix(tone, mbVein, 0.6), 0.20 * smoothstep(0.22, 0.48, soak) + 0.42 * by * smoothstep(0.62, 0.36, drift));
      float fill_ = 0.62 + 0.50 * sbN2(p * 34.0 + id) + 0.34 * (sbN2(p * 150.0) - 0.5) * near + 0.8 * g;
      tone = mix(tone, mbVein * mix(vec3(1.25, 1.22, 1.36), vec3(0.50, 0.48, 0.58), core) * fill_, wide * mbDepth * (0.5 + 0.5 * smoothstep(0.62, 0.42, drift)));
    }
    if (mbCrack > 0.0) {
      ${'' /* A dark stone's pale seams run one way right through the block and wander as they go: laid over the stone before its */}
      ${'' /* clouding bends it, and bent by less than would turn one back on itself, so none closes into a ring. Each swells, thins */}
      ${'' /* and goes faint along its length, in its own places. */}
      float lean = (n3 < 0.5 ? -1.0 : 1.0) * (0.25 + 0.85 * n1); vec3 f = vec3(cos(lean) * p.x + sin(lean) * p.y, cos(lean) * p.y - sin(lean) * p.x, 0.0) + vec3(n1 * 7.0, n3 * 5.0, n2 * 9.0);
      vec3 q = f + vec3(0.0, 0.20 * mbNoise(f * 1.3 + 9.0) + 0.075 * mbNoise(f * 3.7 + 9.0) + 0.022 * mbBent(f * 9.0 + 5.0) + 0.006 * mbBent(f * 27.0), 0.0);
      float s = q.y * (1.5 + 1.1 * n2);
      float along = smoothstep(0.34, 0.66, mbNoise(vec3(q.x * 1.7, floor(s) * 7.3, 2.0)));
      float da = abs(fract(s) - 0.5) / (1.5 + 1.1 * n2);
      float girth = mbNoise(f * 4.1 + 13.0);
      float v = (0.05 + 0.75 * along) * (0.25 + 0.75 * girth) * (1.0 - smoothstep(0.0005, 0.0012 + 0.0085 * girth * along + px * 0.6, da));
      v = max(v, 0.22 * along * exp(-da / 0.03) * haze);
      tone = mix(tone, mbVein, min(v, 1.0) * mbDepth);
    }
  }
  tone *= mix(vec3(1.025, 1.0, 0.96), vec3(0.98, 1.0, 1.03), n3) * (0.93 + 0.14 * n1) * (1.0 - 0.6 * joint);
  if (mbKind > 4.5) tone *= tint / max(tint.g, 1e-3);
  diffuseColor.rgb = tone * shade * sbK;
  sbK *= clamp(tone / mbTone[0], 0.0, 1.5);                                                          ${'' /* what glows at its foot shows its veins, and glows less in a darker stone */}
  sbGloss += 0.34 * smoothstep(4.6, 5.4, w.y);                                                       ${'' /* up there no hand has polished it for a while: the sky's lamp in it was a white sheet */}
}
`;

// ground, vein: CSS colours; depth: how far a vein goes to its colour; crack: a dark stone's hard veins; o.kind: one marble for all
// of it, and o.tones the five (pavonazzetto, giallo, porphyry, serpentine, a shaft's); the rest as rig.js's stone.
export function marble(ground, vein, depth, crack, o) {
  const tones = (o.tones ?? Array(5).fill(ground)).map((c) => color(c));
  const u = { mbVein: { value: color(vein) }, mbDepth: { value: depth }, mbCrack: { value: crack }, mbKind: { value: o.kind ?? -1 }, mbTone: { value: tones }, sbVeins: FLOOR_MAPS };
  return patched(fine(stone(ground, { finish: 'marble', ...o, ao: true })), 'marble', (shader) => {
    Object.assign(shader.uniforms, u);
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', HEAD + 'void main() {')
      .replace('#include <roughnessmap_fragment>', VEINS + '#include <roughnessmap_fragment>');
  });
}
