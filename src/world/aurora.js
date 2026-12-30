// The aurora, once for the sky and for what mirrors it or is lit by it (village/finish.js, village/material.js): sheets of light hung over the
// country, one along the north from side to side and a shorter one in the south-east. Seen from the town a sheet is a folded line on the plan, HEM high at
// its foot and some two to four of that at its top. A ray is followed over the plan in steps and asked how much of the sheet it goes through at each, so
// a fold that is turned edge on is bright, one that comes back lies over the one behind, and the rays in it all rise to the zenith, as they do.
// Each: which way it hangs (its middle, degrees east of north), how far off, how far along it goes to either hand, its strength and a number of its own.
// Lengths are in heights of the hem. Nothing is imported here: the tests read the finishes without a browser.
//
// That is far too much to work out for every spot of sky and wet stone in every frame. It is drawn into two pictures of the whole sky (paintSky(), sky.js),
// round the compass one way and up the other: a sharp one, a strip of it a frame, and a small soft one, as wet stone shows it. Whoever wants the aurora reads those.
const HUES = 'const vec3 auTeal = vec3(0.05, 0.86, 0.80); const vec3 auPale = vec3(0.62, 0.72, 0.98); const vec3 auViolet = vec3(0.46, 0.20, 0.98); const vec3 auRose = vec3(0.86, 0.14, 0.62);';
const SHEETS = [
  { to: 4, off: 2.75, ends: [-7.5, 6.0], strength: 1, own: 0 },
  { to: 141, off: 3.0, ends: [-2.8, 4.9], strength: 0.85, own: 7.3 },
];
export const skyMap = { sharp: { value: null }, soft: { value: null } };      // uniforms: the two pictures
// What reads one: auroraAt(d), d a unit vector, from the picture that the shader has as its uniform auMap.
export const AURORA_READ = `
uniform sampler2D auMap;
vec3 auroraAt(vec3 d) { return d.y <= 0.0 ? vec3(0.0) : textureLod(auMap, vec2(0.5 + 0.15915494 * atan(d.x, -d.z), d.y), 0.0).rgb; }`;
// What draws one: a fragment shader over the whole picture.
export const auroraPicture = (o) => `varying vec2 vUv; uniform float time;
${aurora(o)}
void main() { float a = (vUv.x - 0.5) * 6.2831853; float r = sqrt(max(1.0 - vUv.y * vUv.y, 0.0)); gl_FragColor = vec4(auroraOf(vec3(sin(a) * r, vUv.y, -cos(a) * r), time), 1.0); }`;
export const skyClock = { value: 0 };                                 // seconds, for all that moves with the sky; the dome keeps it (buildSky)
// steps: along a ray. fine: with the single rays and a sharp foot; without, blurred, as wet stone shows it.
const aurora = ({ steps = 20, fine = true } = {}) => `
${HUES}
float auHash(float n) { return fract(sin(n * 12.9898) * 4375.8545); }
float auNoise(float x) { float i = floor(x); float f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(auHash(i), auHash(i + 1.0), f); }
float auFold(vec2 p, float t) {
  p.x += 0.52 * sin(p.y * 2.3 + 0.6 * sin(p.x * 0.7) + 0.050 * t);
  return p.y + 0.46 * sin(p.x * 0.83 + 0.031 * t) + 0.27 * sin(p.x * 2.17 - 0.043 * t + 1.7) + 0.09 * sin(p.x * 5.3 + 0.090 * t);
}
vec3 auSheet(vec3 d, vec2 to, float off, vec2 ends, float own, float t) {
  float flat_ = max(length(d.xz), 1e-4);
  vec2 g = vec2(dot(d.xz, vec2(-to.y, to.x)), dot(d.xz, to)) / flat_; float rise = d.y / flat_;
  if (g.y < 0.05 || rise <= 0.03) return vec3(0.0);
  float a = (off - 1.25) / g.y; float b = min((off + 1.25) / g.y, 15.0);      ${'' /* by the plan alone: bounded by the ray's own rise too, the steps showed as level lines across the rays */}
  if (rise * b < ${fine ? '0.90' : '0.15'} || rise * a > 5.0 || a > b || g.x * b < ends.x && g.x * a < ends.x || g.x * a > ends.y && g.x * b > ends.y) return vec3(0.0);      ${'' /* under it, over it, or past either end */}
  float step_ = (b - a) / ${steps}.0; vec3 sum = vec3(0.0);
  float f0 = auFold(vec2(g.x * a + own, g.y * a - off), t);
  const float W = ${fine ? '0.075' : '0.16'};
  for (int i = 0; i < ${steps}; i++) {
    float r0 = a + step_ * float(i); float r1 = r0 + step_;
    float f1 = auFold(vec2(g.x * r1 + own, g.y * r1 - off), t);
    float df = f1 - f0; df = abs(df) < 1e-3 ? 1e-3 : df;
    float s0 = f0 / W; float s1 = (f0 + df) / W;
    float thick = 0.5 * step_ * (s1 / sqrt(1.0 + s1 * s1) - s0 / sqrt(1.0 + s0 * s0)) / df;
    float r = r0 + step_ * (abs(f0) + 0.002) / (abs(f0) + abs(f1) + 0.004);      ${'' /* where it goes through, and where it only comes near, a place that never leaps: it did where a fold turned, and the foot stood in stairs */}
    f0 = f1;
    thick -= 0.003;                                                     ${'' /* the faintest left out by fading, not cut off */}
    if (thick <= 0.0) continue;
    vec2 at = g * r; float x = at.x + own; float h = rise * r;
    if (h < ${fine ? '0.90' : '0.15'} || h > 5.0 || at.x < ends.x || at.x > ends.y) continue;
    float along = x + 0.35 * at.y; float haze = exp(-0.10 * max(r - off, 0.0));
    float broad = auNoise(along * 1.9 + 0.020 * t + own);
    ${'' /* The rays lean, not all alike, stand close in one place and wide in another, and are lost here and there in an even glow: straight and even they were a pleated cloth. */}
    along += (h - 1.0) * (0.13 + 0.11 * sin(along * 1.3 + own + 0.02 * t)) + 0.42 * auNoise(along * 1.7 + 20.0) + 0.13 * auNoise(along * 5.1 + 4.0);
    float ray = ${fine ? 'mix(0.5, auNoise(along * 13.0 - 0.11 * t), haze) * 0.62 + mix(0.5, auNoise(along * 37.0 + 0.16 * t), haze * haze) * 0.38' : 'auNoise(along * 7.0 - 0.06 * t)'};
    ray = mix(0.42 + 0.16 * broad, ray, 0.22 + 0.78 * smoothstep(0.20, 0.75, auNoise(along * 1.25 + 0.012 * t + 11.0)));
    float tall = mix(0.45, 2.1, broad) * mix(0.62, 1.38, ray);
    float u = (h - 0.94 - 0.10 * auNoise(along * 2.7 - 0.02 * t)) / tall;
    if (u < ${fine ? '-0.1' : '-2.0'}) continue;
    float foot = ${fine ? 'smoothstep(-0.015, 0.060, u * tall)' : 'smoothstep(-0.60, 0.85, u * tall)'};
    float live = (0.30 + 0.90 * smoothstep(0.25, 0.80, auNoise(along * 0.62 - 0.015 * t + 3.0))) * smoothstep(ends.x, ends.x + 1.6, at.x) * smoothstep(ends.y, ends.y - 1.6, at.x);
    float body = exp(-1.35 * u * u - 0.55 * max(u, 0.0)) * mix(0.16, 1.55, ray * ray * 1.7);
    float hem = exp(-(7.0 + 9.0 * auNoise(along * 5.0 + 60.0)) * max(u, 0.0)) * (0.06 + 1.80 * ray * ray);
    vec3 hue = mix(auTeal, auPale, smoothstep(0.02, 0.34, u)); hue = mix(hue, auViolet, smoothstep(0.22, 0.75, u)); hue = mix(hue, auRose, smoothstep(0.60, 1.35, u + 0.5 * (broad - 0.5)));
    sum += (hue * body + (auTeal * 0.80 + 0.45 * ray * ray) * hem) * (foot * live * haze * min(thick / W, 2.6));
  }
  return sum;
}
vec3 auroraOf(vec3 d, float t) {
  vec3 c = ${SHEETS.map(({ to, off, ends, strength, own }) => `${strength.toFixed(2)} * auSheet(d, vec2(${Math.sin(to * Math.PI / 180).toFixed(4)}, ${(-Math.cos(to * Math.PI / 180)).toFixed(4)}), ${off.toFixed(2)}, vec2(${ends.map((v) => v.toFixed(2))}), ${own.toFixed(1)}, t)`).join(' + ')};
  c *= 0.35; float top = max(c.r, max(c.g, c.b));
  return top > 0.0 ? c * (0.50 * (1.0 - exp(-top / 0.50)) / top) : c;      ${'' /* bent under a ceiling, its colour kept: under what the bloom takes */}
}`;
