// The sky beyond the oculus and the slit windows, per mode.
//   night: a dark sky full of steady stars with the aurora hung across the north of it and in the south-east, folded curtains
//          in the page's cryo, violet and magenta that drift slowly; a faint aurora-coloured column falls through the oculus.
//   day:   a pale sky over warm paper light; the sun shaft through the oculus onto the card.
// buildSky(ctx) returns { group, sun } where sun is the shaft's direction (toward the sun).
import { FullScreenQuad, THREE, color, seeded } from './rig.js';
import { ROOM } from './shell.js';
import { AURORA_READ, auroraPicture, skyClock, skyMap } from './aurora.js';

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

function skyMaterial(p, night) {
  return new THREE.ShaderMaterial({
    uniforms: {
      zenith: { value: color(p.sky.zenith) },
      horizon: { value: color(p.sky.horizon) },
      c0: { value: color(p.aurora[0].color, 0.75) },
      c1: { value: color(p.aurora[1].color, 0.75) },
      c2: { value: color(p.aurora[2].color, 0.9) },
      ...(night ? { auMap: skyMap.sharp } : {}),
      sun: { value: SUN.clone() },
      sunTint: { value: color('#f4efe4') },
      // Outdoors (village/index.js moves open from 0, the room's sky as its windows show it, to 1).
      open: { value: 0 },
      openZenith: { value: color(night ? '#0d0c26' : '#5f9bd6') },
      openHorizon: { value: color(night ? '#2a2658' : '#f3ead9') },
    },
    vertexShader: (night ? 'uniform float open; ' : '') + 'varying vec3 vDir; void main() { vDir = position' + (night ? ' - cameraPosition * open' : '') + '; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: [
      'uniform vec3 zenith; uniform vec3 horizon; uniform vec3 c0; uniform vec3 c1; uniform vec3 c2; uniform vec3 sun; uniform vec3 sunTint; uniform float open; uniform vec3 openZenith; uniform vec3 openHorizon;',
      'varying vec3 vDir;',
      NOISE,
      ...(night ? [AURORA_READ] : []),
      'void main() {',
      '  vec3 d = normalize(vDir);',
      '  float up = clamp(d.y, -0.2, 1.0);',
      '  vec3 col = mix(horizon, zenith, smoothstep(-0.05, 0.75, up));',
      '  if (open > 0.0) col = mix(col, mix(openHorizon, openZenith, pow(clamp((up + 0.03) / 0.85, 0.0, 1.0), 0.6)), open);',
      ...(night ? [
      '    float within = (1.0 - open) * smoothstep(0.66, 0.80, d.y); vec3 ribbons = col;',
      '    if (within < 1.0) col += auroraAt(d);',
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
    uniforms: { auMap: skyMap.soft },
    vertexShader: 'attribute vec3 color; attribute float size; varying vec3 vColor;' + AURORA_READ + '\nvoid main() { vec3 lit = auroraAt(normalize(position)); vColor = color * (1.0 - 0.94 * smoothstep(0.03, 0.26, max(lit.g, lit.b))) * smoothstep(-0.02, 0.22, normalize(position).y); gl_PointSize = size; gl_Position = projectionMatrix * viewMatrix * vec4(position * 1.5 + cameraPosition, 1.0); }',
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

// The two pictures of the aurora (aurora.js), kept by the renderer that asks for them. The sharp one is as fine as a wide screen shows the sky, and too large
// to draw at once: a strip of it is drawn every other frame, so it is new all over every half second, in which no ray moves by a pixel.
const PICTURE = { sharp: [2048, 512], soft: [256, 64], strips: 16 };
let pictures = null;
function paintSky(renderer) {
  pictures ??= Object.fromEntries([['sharp', {}], ['soft', { steps: 9, fine: false }]].map(([key, o]) => {
    const target = new THREE.WebGLRenderTarget(...PICTURE[key], { type: THREE.HalfFloatType, wrapS: 1000, depthBuffer: false, generateMipmaps: false });      // three's RepeatWrapping: round the compass
    const quad = new FullScreenQuad(new THREE.ShaderMaterial({
      uniforms: { time: skyClock }, vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }', fragmentShader: auroraPicture(o),
      depthTest: false, depthWrite: false, blending: 0, toneMapped: false,                // three's NoBlending
    }));
    skyMap[key].value = target.texture;
    target.texture.addEventListener('dispose', () => target.dispose());      // a register put away takes its textures with it (engine.js disposeMaterial): the whole of it is made again
    return [key, { target, quad }];
  }));
  const { sharp, soft } = pictures;
  const whole = !renderer.properties.get(sharp.target).__webglFramebuffer;      // the first time, and again on a graphics context that was lost and came back
  const was = [renderer.getRenderTarget(), renderer.getActiveCubeFace(), renderer.getActiveMipmapLevel()];
  const [wide, high] = PICTURE.sharp;
  const strip = wide / PICTURE.strips;
  sharp.at = whole ? 0 : (sharp.at + 0.5) % PICTURE.strips;                // every other frame
  if (sharp.at % 1) return;
  sharp.target.scissorTest = !whole;
  sharp.target.scissor.set(sharp.at * strip, 0, strip, high);
  for (const p of sharp.at % 4 ? [sharp] : [sharp, soft]) {
    renderer.setRenderTarget(p.target);
    p.quad.render(renderer);
  }
  renderer.setRenderTarget(...was);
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
    group.add(stars(5200, 380, 7));                                   // drawn half as far again from the eye: past the mountains, whose far side is 420 m off from the town's wall
    // The sky's clock goes by the frames that are drawn: it stands while none is (engine.js SLEEP_S), and for whoever has asked for less motion.
    const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
    let last = 0;
    const paint = (renderer) => {
      const now = performance.now();
      if (now - last < 2 && pictures) return;                          // the same frame, seen again (the floor's mirror, a shadow)
      if (!calm.matches) skyClock.value = (skyClock.value + Math.min(0.1, (now - last) / 1000)) % 7200;
      last = now;
      paintSky(renderer);
    };
    // Before the frame is begun: a picture drawn in the middle of it had the whole screen put away and fetched again.
    dome.onBeforeRender = (renderer, scene) => {
      dome.onBeforeRender = () => {};
      scene.onBeforeRender = paint;
      paint(renderer);
    };
  }
  const dir = night ? new THREE.Vector3(0, 1, 0.08).normalize() : SUN.clone();
  if (p.light.shaft > 0) group.add(shaft(dir, night ? p.role.violet : '#fff4de', p.light.shaft, night ? 0.35 : 1));
  return { group, sun: dir };
}
