// The dome's age: what a poured vault open to the rain shows after some centuries, laid over rig.js's plaster and over the ring
// at the oculus alike, so the one runs on into the other. The lifts it was poured in, each with its own tone and a line where
// the next began; streaks where water has run down from the oculus; patches made good in another mix; soot low down.
// Everything is worked out from where a spot is, once, in the surface's shader (rig.js DOME_AGE).
import { ROOM, DOME, rig } from './engine.js';

// The rows of coffers (pantheon.js DOME, in metres up the profile) in this shader's own measure of the way up.
const UP = 9.9;
const { radius: R, wallTop, oculus } = ROOM;
const flat = (oculus.y - wallTop) / Math.sqrt(1 - (oculus.radius / R) ** 2) / R;
const rows = (() => {
  const at = [[0, 0]];
  for (let k = 1; k <= 600; k += 1) {
    const [a, b] = [k - 1, k].map((i) => (i / 600) * Math.PI / 2);
    at.push([at[k - 1][0] + R * Math.hypot(Math.cos(b) - Math.cos(a), flat * (Math.sin(b) - Math.sin(a))), b]);
  }
  return DOME.rows.map((row) => row.map((m) => (at.find(([s]) => s >= m)[1] * UP).toFixed(3)));
})();

rig.DOME_AGE.glsl = `
{
  vec3 q = vSbWorld; float r = length(q.xz); float a = atan(q.x, -q.z);
  float px = max(length(dFdx(q)), length(dFdy(q))) + 1e-5;
  float s = atan(q.y - 10.0, r * 0.5555) * 9.9;                                                ${'' /* metres up the dome, about */}
  vec2 way = q.xz / max(r, 0.1);                                                              ${'' /* what turns with the bearing is read off this, so there is no seam where the angle starts again */}
  vec2 u = way * (16.2 - s);
  ${'' /* Inside a coffer the stain is the coffer's own, not one laid over the ribs and it alike. */}
  float sunk = 0.0; float cell = 0.0; float col = a * 5.0930 + 0.5; float side = 0.5 - abs(fract(col) - 0.5);
  ${rows.map(([lo, hi], i) => `if (s > ${lo} && s < ${hi}) { float v = (s - ${lo}) / ${(hi - lo).toFixed(3)}; sunk = step(0.09, side) * step(0.085, v) * step(v, 0.925); cell = mod(floor(col), 32.0) + ${40 * (i + 1)}.0; }`).join('\n  ')}
  float mine = sbH2(vec2(cell, 13.0)); u += sunk * vec2(mine * 40.0, fract(mine * 17.0) * 40.0);
  ${'' /* Lifts 0.62 m high, their line never quite level; each was cast in lengths, and no two batches are one colour. */}
  float wave = 0.12 * (sbN2(way * 5.0) - 0.5) + 0.035 * (sbN2(way * 31.0 + s * 0.7) - 0.5);
  float up = (s + wave) / 0.62; float lift = floor(up);
  float run = a * 2.546 + sbH2(vec2(lift, 4.0)) * 7.0; float batch = sbH2(vec2(mod(floor(run), 16.0), lift) + 9.0);
  float seam = min(fract(up), 1.0 - fract(up)) * 0.62; float end = min(fract(run), 1.0 - fract(run)) * 0.393 * max(r, 3.0);
  float line = sbLineAt(seam, 0.011, px) * (0.35 + 0.65 * sbN2(way * 17.0 + lift * 3.1)) + 0.35 * sbLineAt(end, 0.008, px);
  batch = mix(batch, fract(mine * 3.0), sunk); line *= 1.0 - 0.85 * sunk;                    ${'' /* a coffer was cast in one, in its own mould */}
  vec3 k = vec3(1.0 + 0.20 * (batch - 0.5)) * mix(vec3(1.02, 1.0, 0.965), vec3(0.975, 1.0, 1.035), fract(batch * 7.3));
  k *= 1.0 - 0.34 * line;
  k *= 1.0 - 0.10 * exp(-fract(up) * 0.62 / 0.05);                                            ${'' /* lime and dust along the foot of a lift */}
  ${'' /* Broad stains, then the grain of the pour: gravel showing through. */}
  float broad = sbF2(u * 0.36 + 31.0); float mid_ = sbF2(u * 1.5 + 5.0);
  k *= mix(vec3(0.72, 0.70, 0.67), vec3(1.10), smoothstep(0.26, 0.68, 0.65 * broad + 0.35 * mid_));
  k *= 1.0 + 0.26 * (sbN2(u * 24.0) - 0.5) * (1.0 - smoothstep(0.03, 0.09, px)) + 0.30 * (sbN2(u * 63.0) - 0.5) * (1.0 - smoothstep(0.010, 0.035, px));
  ${'' /* Water from the oculus: each run starts at the ring and gives out where it will. */}
  float down = max(13.0 - s, 0.0);
  vec2 at1 = way * 24.0 + 0.5 * sbN2(u * 0.8); vec2 at2 = way * 66.0 + 0.8 * sbN2(u * 1.4);
  float far = 0.8 + 7.0 * pow(sbN2(way * 9.0 + 70.0), 2.0); float far2 = 0.5 + 6.0 * pow(sbN2(way * 21.0 + 90.0), 3.0);
  float wet = smoothstep(0.46, 0.82, sbN2(at1)) * smoothstep(far, far * 0.2, down) + 0.7 * smoothstep(0.52, 0.86, sbN2(at2 + 33.0)) * smoothstep(far2 * 1.4, far2 * 0.2, down);
  k *= mix(vec3(1.0), vec3(0.50, 0.485, 0.47), min(0.8 * wet, 0.85) * (1.0 - 0.7 * sunk));
  float lime = smoothstep(0.70, 0.90, sbN2(way * 43.0 + 0.5 * sbN2(u) + 11.0)) * smoothstep(0.40, 0.75, sbN2(way * 6.0 + s * 0.45));
  k *= 1.0 + 0.22 * lime;
  ${'' /* Made good: a square metre here and there in a greyer mix, its edge floated out by hand. */}
  vec2 g = u / vec2(1.9, 1.45) + 0.35 * vec2(sbN2(u * 0.9), sbN2(u * 0.9 + 9.0)); vec2 c = floor(g); float pick = sbH2(c + 51.0);
  if (pick > 0.80) {
    vec2 e = abs(fract(g) - 0.5) - vec2(0.24 + 0.16 * fract(pick * 31.0), 0.20 + 0.18 * fract(pick * 77.0)); float d = max(e.x, e.y) + 0.10 * (sbN2(u * 4.0) - 0.5) + 0.03 * (sbN2(u * 17.0) - 0.5);
    float in_ = smoothstep(0.03 + px, -0.03 - px, d) * (1.0 - sunk);
    k = mix(k, k * mix(vec3(0.80, 0.82, 0.85), vec3(1.15, 1.13, 1.09), step(0.91, pick)), in_) * (1.0 - 0.14 * smoothstep(0.03 + px, 0.0, abs(d)) * (1.0 - sunk));
  }
  k *= mix(vec3(0.80, 0.78, 0.75), vec3(1.0), smoothstep(0.4, 2.6, s)) * (1.0 + sunk * 0.26 * (fract(mine * 5.0) - 0.55));
  ${'' /* The joint where the ring sits on the shell, dirty for a hand's breadth either way; the ring itself is cut in 24. */}
  float at = abs(r - 4.4);
  k *= 1.0 - 0.45 * smoothstep(0.03 + px, 0.0, at) - 0.26 * exp(-at / 0.14);
  if (r < 4.4) {
    float v = a * 3.8197; float e = min(fract(v), 1.0 - fract(v)) * 0.2618 * r;
    k *= (1.0 - 0.45 * sbLineAt(e, 0.006, px)) * (1.0 - 0.12 * exp(-e / 0.04)) * (0.86 + 0.22 * sbH2(vec2(floor(v), 6.0)));
  }
  k = max(k, 0.0); diffuseColor.rgb *= k; sbK *= 1.10 * pow(k, vec3(0.7));                                          ${'' /* sbK: what the cove's light and the aurora fall on */}
}`;
