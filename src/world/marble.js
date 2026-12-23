// The order's second stone: the veined marble in its panels and discs, as the Pantheon's walls are faced in
// coloured slabs between white mouldings. rig.js's stone with veins drawn through it in world space and a
// polish: no texture, one program.
import { stone, color } from './rig.js';
import { fine, patched } from './mould.js';

// Veins run one way through the block and break: a drawn-out noise bent by a slower one, its middle values
// drawn as lines whose width and strength come and go.
const HEAD = `
uniform vec3 mbVein; uniform float mbDepth; uniform float mbCrack;
float mbHash(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
float mbRow(vec3 i, float t) { return mix(mbHash(i), mbHash(i + vec3(1, 0, 0)), t); }
float mbSlab(vec3 i, vec3 f) { return mix(mbRow(i, f.x), mbRow(i + vec3(0, 1, 0), f.x), f.y); }
float mbNoise(vec3 x) { vec3 i = floor(x); vec3 f = smoothstep(0.0, 1.0, fract(x)); return mix(mbSlab(i, f), mbSlab(i + vec3(0, 0, 1), f), f.z); }
float mbBent(vec3 x) { vec3 i = floor(x); vec3 f = x - i; return mix(mbSlab(i, f), mbSlab(i + vec3(0, 0, 1), f), f.z) - 0.5; }
// A line where v passes nought, w metres to a side however slowly v runs through it.
float mbCut(float v, float w, float px) { return 1.0 - smoothstep(w * 0.6, w + 0.6 * px, abs(v) * px / max(length(vec2(dFdx(v), dFdy(v))), 0.7 * px)); }
float mbLine(vec3 x, float w) { return 1.0 - smoothstep(0.0, w, abs(mbNoise(x) - 0.5)); }
`;
const VEINS = `
{
  vec3 w = vSbWorld;
  float h = w.x + w.z;
  float px = length(fwidth(w));
  w = vec3(h * 0.75 + w.y * 1.05, w.y * 0.42 - h * 0.34, w.x * 0.5 - w.z * 0.5);
  float slow = mbNoise(w * 1.1);
  float some = smoothstep(0.42, 0.68, mbNoise(w * 2.7 + 31.0));
  w += vec3(0.55 * slow, 0.55 * mbNoise(w * 2.3 + 5.0), 0.0) + 0.1 * mbNoise(w * 9.0);
  float cloud = 0.6 * mbNoise(w * 1.6 + 3.0) + 0.4 * mbNoise(w * 4.3);
  float v = 0.8 * smoothstep(0.25, 0.75, cloud) * mbLine(w * vec3(2.6, 1.0, 1.4), 0.03 + 0.16 * slow) + 0.55 * some * (1.0 - smoothstep(0.012, 0.05, px)) * mbLine(w * vec3(6.5, 2.2, 3.0), 0.035 + px * 2.0);
  if (mbCrack > 0.0) {
    // A dark stone's: hard cracks that turn at corners (a noise left unsmoothed bends them), a few with a thread or two beside them.
    vec3 c = w * vec3(0.8, 1.0, 0.8) + 0.55 * vec3(mbBent(w * 4.1), mbBent(w * 4.1 + 9.0), 0.0) + 0.16 * vec3(mbBent(w * 13.0), mbBent(w * 13.0 + 5.0), 0.0);
    float wide = 0.0025 + 0.014 * pow(mbNoise(w * 2.3 + 13.0), 2.0);
    v = max(smoothstep(0.32, 0.5, mbNoise(w * 1.3 + 21.0)) * mbCut(mbNoise(c * vec3(1.9, 0.9, 1.2)) - 0.5, wide, px), 0.5 * smoothstep(0.38, 0.55, slow) * mbCut(mbNoise(c * vec3(4.2, 1.9, 2.3) + 7.0) - 0.5, 0.002, px));
  }
  diffuseColor.rgb = mix(diffuseColor.rgb * (0.84 + 0.32 * cloud), mbVein * vColor.rgb, min(v, 1.0) * mbDepth);
}
`;

// ground, vein: CSS colours; depth: how far a vein goes to its colour; crack: a dark stone's hard veins; the rest as rig.js's stone.
export function marble(ground, vein, depth, crack, o) {
  const u = { mbVein: { value: color(vein) }, mbDepth: { value: depth }, mbCrack: { value: crack } };
  return patched(fine(stone(ground, { finish: 'marble', ...o, ao: true })), 'marble', (shader) => {
    Object.assign(shader.uniforms, u);
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', HEAD + 'void main() {')
      .replace('#include <roughnessmap_fragment>', VEINS + '#include <roughnessmap_fragment>');
  });
}
