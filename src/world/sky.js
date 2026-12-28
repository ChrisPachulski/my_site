// The sky beyond the oculus and the slit windows, per mode.
//   night: a dark sky full of steady stars with the aurora hung across the north of it and in the south-east, folded curtains
//          in the page's cryo, violet and magenta that drift slowly; a faint aurora-coloured column falls through the oculus.
//   day:   a pale sky over warm paper light; the sun shaft through the oculus onto the card.
// buildSky(ctx) returns { group, sun } where sun is the shaft's direction (toward the sun).
import { THREE, color, seeded } from './rig.js';
import { ROOM } from './shell.js';

const NOISE = [
  'float sbHash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }',
  'float sbNoise(vec3 x) {',
  '  vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);',
  '  return mix(mix(mix(sbHash(i), sbHash(i + vec3(1, 0, 0)), f.x), mix(sbHash(i + vec3(0, 1, 0)), sbHash(i + vec3(1, 1, 0)), f.x), f.y),',
  '             mix(mix(sbHash(i + vec3(0, 0, 1)), sbHash(i + vec3(1, 0, 1)), f.x), mix(sbHash(i + vec3(0, 1, 1)), sbHash(i + vec3(1, 1, 1)), f.x), f.y), f.z);',
  '}',
  'float sbFbm(vec3 p) { float a = 0.5; float s = 0.0; for (int i = 0; i < 6; i++) { s += a * sbNoise(p); p = p * 2.03 + 3.1; a *= 0.5; } return s; }',
].join('\n');

// Toward the sun by day, by the hour of the working day: azimuth (compass) and elevation in
// degrees. Morning sun from the south-east, low; noon high in the south; afternoon south-west.
const SUN_PATH = [[9, 125, 16], [10.5, 150, 52], [12, 180, 78], [13.5, 208, 60], [15, 235, 38]];
export const DEFAULT_HOUR = 11;
export function sunDir(hour) {
  const h = Math.min(15, Math.max(9, hour));
  let i = 0;
  while (i < SUN_PATH.length - 2 && h > SUN_PATH[i + 1][0]) i += 1;
  const [h0, a0, e0] = SUN_PATH[i];
  const [h1, a1, e1] = SUN_PATH[i + 1];
  const t = (h - h0) / (h1 - h0);
  const az = (a0 + (a1 - a0) * t) * Math.PI / 180;
  const el = (e0 + (e1 - e0) * t) * Math.PI / 180;
  return new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
}
// The current sun, shared by the sky and the lights; setHour() moves it before either is built.
export const SUN = sunDir(DEFAULT_HOUR);
export function setHour(hour) { SUN.copy(sunDir(hour)); return SUN; }

// Where the oculus's central ray of sun lands: the floor, the wall or the dome's inner face.
export function sunHit(dir = SUN) {
  const OC = ROOM.oculus;
  const p = new THREE.Vector3(0, OC.y, 0);
  const step = dir.clone().multiplyScalar(-0.02);
  const b = (OC.y - ROOM.wallTop) / Math.sqrt(1 - (OC.radius / ROOM.radius) ** 2);
  for (let i = 0; i < 4000; i += 1) {
    p.add(step);
    const r = Math.hypot(p.x, p.z);
    if (p.y <= 0) { p.y = 0; return { point: p, on: 'floor' }; }
    if (p.y <= ROOM.wallTop && r >= ROOM.radius) return { point: p, on: 'wall' };
    if (p.y > ROOM.wallTop && (r / ROOM.radius) ** 2 + ((p.y - ROOM.wallTop) / b) ** 2 >= 1) return { point: p, on: 'dome' };
  }
  return { point: p, on: 'none' };
}

// The aurora, once for the sky and for what mirrors it or is lit by it (village/finish.js, village/material.js): sheets of light hung over the
// country, one along the north from side to side and a shorter one in the south-east. Seen from the town a sheet is a folded line on the plan, HEM high at
// its foot and some two to four of that at its top. A ray is followed over the plan in steps and asked how much of the sheet it goes through at each, so
// a fold that is turned edge on is bright, one that comes back lies over the one behind, and the rays in it all rise to the zenith, as they do.
// Each: which way it hangs (its middle, degrees east of north), how far off, how far along it goes to either hand, its strength and a number of its own.
// Lengths are in heights of the hem.
const HUES = 'const vec3 auTeal = vec3(0.05, 0.86, 0.80); const vec3 auPale = vec3(0.62, 0.72, 0.98); const vec3 auViolet = vec3(0.46, 0.20, 0.98); const vec3 auRose = vec3(0.86, 0.14, 0.62);';
const SHEETS = [
  { to: 4, off: 2.75, ends: [-7.5, 6.0], strength: 1, own: 0 },
  { to: 141, off: 3.0, ends: [-2.6, 3.2], strength: 0.8, own: 7.3 },
];
export const skyClock = { value: 0 };                                 // seconds, for all that moves with the sky; the dome keeps it (buildSky)
// steps: along a ray. fine: with the single rays and a sharp foot; without, blurred, as wet stone shows it.
export const aurora = ({ steps = 20, fine = true } = {}) => `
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
    float r = r0 + step_ * clamp(-f0 / df, -0.3, 1.3);
    f0 = f1;
    if (thick < 0.003) continue;
    vec2 at = g * r; float x = at.x + own; float h = rise * r;
    if (h < ${fine ? '0.90' : '0.15'} || h > 5.0 || at.x < ends.x || at.x > ends.y) continue;
    float along = x + 0.35 * at.y; float haze = exp(-0.10 * max(r - off, 0.0));
    float broad = auNoise(along * 1.9 + 0.020 * t + own); float ray = ${fine ? 'mix(0.5, auNoise(along * 13.0 - 0.11 * t), haze) * 0.62 + mix(0.5, auNoise(along * 37.0 + 0.16 * t), haze * haze) * 0.38' : 'auNoise(along * 7.0 - 0.06 * t)'};
    float tall = mix(0.55, 1.9, broad) * mix(0.62, 1.38, ray);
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
vec3 auroraAt(vec3 d, float t) {
  vec3 c = ${SHEETS.map(({ to, off, ends, strength, own }) => `${strength.toFixed(2)} * auSheet(d, vec2(${Math.sin(to * Math.PI / 180).toFixed(4)}, ${(-Math.cos(to * Math.PI / 180)).toFixed(4)}), ${off.toFixed(2)}, vec2(${ends.map((v) => v.toFixed(2))}), ${own.toFixed(1)}, t)`).join(' + ')};
  c *= 0.35; float top = max(c.r, max(c.g, c.b));
  return top > 0.0 ? c * (0.50 * (1.0 - exp(-top / 0.50)) / top) : c;      ${'' /* bent under a ceiling, its colour kept: under what the bloom takes */}
}`;

function skyMaterial(p, night) {
  return new THREE.ShaderMaterial({
    uniforms: {
      zenith: { value: color(p.sky.zenith) },
      horizon: { value: color(p.sky.horizon) },
      c0: { value: color(p.aurora[0].color, 0.75) },
      c1: { value: color(p.aurora[1].color, 0.75) },
      c2: { value: color(p.aurora[2].color, 0.9) },
      time: skyClock,
      sun: { value: SUN.clone() },
      sunTint: { value: color('#f4efe4') },
      // Outdoors (village/index.js moves open from 0, the room's sky as its windows show it, to 1).
      open: { value: 0 },
      openZenith: { value: color(night ? '#0d0c26' : '#5f9bd6') },
      openHorizon: { value: color(night ? '#2a2658' : '#f3ead9') },
    },
    vertexShader: (night ? 'uniform float open; ' : '') + 'varying vec3 vDir; void main() { vDir = position' + (night ? ' - cameraPosition * open' : '') + '; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: [
      'uniform vec3 zenith; uniform vec3 horizon; uniform vec3 c0; uniform vec3 c1; uniform vec3 c2; uniform float time; uniform vec3 sun; uniform vec3 sunTint; uniform float open; uniform vec3 openZenith; uniform vec3 openHorizon;',
      'varying vec3 vDir;',
      NOISE,
      ...(night ? [aurora()] : []),
      'void main() {',
      '  vec3 d = normalize(vDir);',
      '  float up = clamp(d.y, -0.2, 1.0);',
      '  vec3 col = mix(horizon, zenith, smoothstep(-0.05, 0.75, up));',
      '  if (open > 0.0) col = mix(col, mix(openHorizon, openZenith, pow(clamp((up + 0.03) / 0.85, 0.0, 1.0), 0.6)), open);',
      ...(night ? [
      '    float within = (1.0 - open) * smoothstep(0.66, 0.80, d.y); vec3 ribbons = col;',
      '    if (within < 1.0) col += auroraAt(d, time);',
      '    col += vec3(0.004, 0.014, 0.030) * exp(-max(d.y, 0.0) / 0.12);',
      // From the room the oculus frames a sky of its own, ribbons laid across it in a plane, a few of them wherever one stands: over
      // one's head a curtain is no more than its hem.
      '    if (within > 0.0) {',
      '      vec2 q = d.xz / (d.y + 0.35);',
      '      float warp = sbFbm(vec3(q * 1.6, 2.3)) - 0.5;',
      '      float v = (q.y * 0.8 + q.x * 0.35 + 0.55 * warp) / 0.16;',
      '      float k = floor(v);',
      '      float f = fract(v);',
      '      float edge = exp(-pow((f - 0.35) / 0.1, 2.0)) + 0.4 * exp(-pow((f - 0.55) / 0.25, 2.0));',
      '      float rays = 0.55 + 0.45 * sbNoise(vec3(q.x * 26.0 + q.y * 9.0, k * 3.1, 0.5));',
      '      float live = 0.25 + 0.75 * smoothstep(0.2, 0.6, sbNoise(vec3(q * 2.2 + k * 1.7, 4.0)));',
      '      float pick = mod(k, 3.0);',
      '      vec3 ribbon = pick < 0.5 ? c2 : (pick < 1.5 ? c1 : c0);',
      '      ribbons = min(ribbons + ribbon * edge * rays * live, vec3(0.28));',
      '      col = mix(col, ribbons, within);',
      '    }',
      '    col += (sbHash(d * 1500.0) - 0.5) / 255.0;',
      ] : [
      '    float s = max(dot(d, normalize(sun)), 0.0);',
      '    col = mix(col, col * vec3(1.0, 0.97, 0.9), 0.4) * 0.9;',
      // Low sky is what the slits see: kept below the paper stone so they read as windows.
      '    col *= mix(mix(0.7, 1.0, open), 1.0, smoothstep(0.05, 0.7, d.y));',
      // Overhead, where the oculus frames it: a deeper blue away from the sun, a white haze on its side, and fair-weather cloud.
      '    float over = smoothstep(0.55, 0.85, d.y) * (1.0 - open);',
      '    if (over > 0.0) {',
      '      vec2 q = d.xz / d.y * 3.4;',
      '      float side = dot(d.xz, normalize(sun.xz)) / 0.24;',
      '      vec3 blue = mix(vec3(0.27, 0.49, 0.86), vec3(0.66, 0.81, 0.97), smoothstep(-1.1, 1.2, side));',
      '      float puff = sbFbm(vec3(q * 1.15 + vec2(1.7, 0.4), 1.3) + 0.35 * sbFbm(vec3(q * 2.6, 7.0)));',
      '      float cloud = smoothstep(0.52, 0.74, puff);',
      '      float shade = smoothstep(0.55, 0.95, sbFbm(vec3(q * 1.15 + vec2(1.7, 0.4) + normalize(sun.xz) * 0.22, 1.3) + 0.3));',
      '      col = mix(col, mix(blue, mix(vec3(1.0, 0.985, 0.95), vec3(0.76, 0.81, 0.88), shade), cloud), over);',
      '    }',
      '    col += sunTint * (pow(s, 256.0) * 0.15 + pow(s, 6.0) * 0.05);',
      ]),
      '  gl_FragColor = vec4(max(col, 0.0), 1.0);',
      '  #include <colorspace_fragment>',
      '}',
    ].join('\n'),
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    toneMapped: false,                                 // drawn as it is meant to read; kept under the bloom threshold
  });
}

// Steady stars on a sphere (nothing up there twinkles): a great many at the edge of sight, fewer the brighter, a handful that one would name; thicker along
// a band across the sky, and in loose groups. Those behind the aurora are lost in it.
function stars(count, radius, seed) {
  const rand = seeded(seed);
  const pos = new Float32Array(count * 3);
  const col = new Float32Array(count * 3);
  const size = new Float32Array(count);
  const tints = ['#b9c8ff', '#dfe6ff', '#eef0ff', '#fff1dc'].map((h) => color(h));
  const band = new THREE.Vector3(0.62, 0.42, 0.66).normalize();
  const near = [];
  for (let i = 0; i < count; i += 1) {
    let v;
    const kin = near.length > 12 && rand() < 0.16 ? near[Math.floor(rand() * near.length)] : null;
    do {
      v = new THREE.Vector3(rand() * 2 - 1, rand() * 2 - 1, rand() * 2 - 1);
      if (kin) v.multiplyScalar(0.075).add(kin);
    } while (v.length() < 0.05 || (!kin && v.length() > 1) || v.y / v.length() < -0.05 || (!kin && rand() > 0.42 + 0.58 * Math.exp(-((v.dot(band) / v.length()) ** 2) / 0.045)));
    v.normalize();
    if (!kin && rand() < 0.012) near.push(v);
    pos.set([v.x * radius, v.y * radius, v.z * radius], i * 3);
    const bright = Math.min(1, 0.055 / (rand() + 0.012) ** 0.72 / 1.32);      // as they are counted: some two and a half times as many for each step fainter
    const t = tints[Math.floor(rand() * tints.length)];
    const k = 0.20 + 2.4 * bright;
    col.set([t.r * k, t.g * k, t.b * k], i * 3);
    size[i] = 1.7 + 6.0 * bright;
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geometry.setAttribute('color', new THREE.BufferAttribute(col, 3));
  geometry.setAttribute('size', new THREE.BufferAttribute(size, 1));
  const points = new THREE.Points(geometry, new THREE.ShaderMaterial({
    uniforms: { time: skyClock },
    vertexShader: 'attribute vec3 color; attribute float size; uniform float time; varying vec3 vColor;\n' + aurora({ steps: 10 }) + '\nvoid main() { vec3 lit = auroraAt(normalize(position), time); vColor = color * (1.0 - 0.94 * smoothstep(0.03, 0.26, max(lit.g, lit.b))) * smoothstep(-0.02, 0.22, normalize(position).y); gl_PointSize = size; gl_Position = projectionMatrix * viewMatrix * vec4(position + cameraPosition, 1.0); }',
    fragmentShader: 'varying vec3 vColor; void main() { vec2 p = gl_PointCoord - 0.5; float r = length(p) * 2.0; float a = exp(-r * r * 4.5) + 0.35 * exp(-r * r * 40.0); if (a < 0.01) discard; gl_FragColor = vec4(vColor * a, a); \n#include <colorspace_fragment>\n}',
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    fog: false,
  }));
  points.frustumCulled = false;
  points.renderOrder = -10;
  return points;
}

// A column of light through the oculus along dir, from above the oculus to where it lands:
// brightest along its axis, fading at its edges and toward its foot, with dust in it: soft wisps
// and finer motes, fixed in the room, so they drift only as the visitor's camera moves past them.
function shaft(dir, css, strength, dust) {
  const OC = ROOM.oculus;
  const foot = sunHit(dir).point;
  const top = new THREE.Vector3(0, OC.y, 0).addScaledVector(dir, 1 / dir.y);
  const length = top.distanceTo(foot);
  const geo = new THREE.CylinderGeometry(OC.radius * 0.97, OC.radius * 1.12, length, 96, 24, true);
  const material = new THREE.ShaderMaterial({
    uniforms: { tint: { value: color(css, strength) }, dust: { value: dust } },
    vertexShader: 'varying vec3 vN; varying vec3 vV; varying vec3 vW; varying float vH; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); vV = normalize(cameraPosition - w.xyz); vH = uv.y; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: [
      'uniform vec3 tint; uniform float dust; varying vec3 vN; varying vec3 vV; varying vec3 vW; varying float vH;',
      NOISE,
      'void main() {',
      '  float f = pow(abs(dot(normalize(vN), normalize(vV))), 2.2);',
      '  float h = smoothstep(0.0, 0.35, vH) * (1.0 - smoothstep(0.92, 1.0, vH));',
      '  float wisp = sbNoise(vW * vec3(0.55, 0.18, 0.55)) * 0.65 + sbNoise(vW * vec3(2.1, 0.9, 2.1)) * 0.35;',
      '  float mote = smoothstep(0.78, 0.95, sbNoise(vW * 9.0)) * (1.0 - smoothstep(0.004, 0.015, fwidth(vW.y)));',
      '  float d = mix(1.0, 0.45 + 1.1 * wisp + 0.9 * mote, dust);',
      '  gl_FragColor = vec4(tint * f * h * d, 1.0);',
      '  #include <colorspace_fragment>',
      '}',
    ].join('\n'),
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
    toneMapped: false,
    fog: false,
  });
  const mesh = new THREE.Mesh(geo, material);
  mesh.position.copy(top).add(foot).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
  mesh.renderOrder = 5;
  mesh.name = 'shaft';
  return mesh;
}

export function buildSky(ctx) {
  const p = ctx.palette;
  const night = ctx.mode === 'night';
  const group = new THREE.Group();
  group.name = 'sky';
  const dome = new THREE.Mesh(new THREE.SphereGeometry(400, 96, 48), skyMaterial(p, night));
  dome.renderOrder = -20;
  dome.name = 'sky-dome';
  group.add(dome);
  if (night) {
    group.add(stars(5200, 380, 7));
    // The sky's clock goes by the frames that are drawn: it stands while none is (engine.js SLEEP_S), and for whoever has asked for less motion.
    const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
    let last = 0;
    dome.onBeforeRender = () => {
      const now = performance.now();
      if (!calm.matches) skyClock.value = (skyClock.value + Math.min(0.1, (now - last) / 1000)) % 7200;
      last = now;
    };
  }
  const dir = night ? new THREE.Vector3(0, 1, 0.08).normalize() : SUN.clone();
  if (p.light.shaft > 0) group.add(shaft(dir, night ? p.role.violet : '#fff4de', p.light.shaft, night ? 0.35 : 1));
  return { group, sun: dir };
}
