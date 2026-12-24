// The room's soft light, worked out once from its own geometry (scripts/bake-room-light.mjs) and read by every surface of
// rig.js's stone: how much of the room's broad light reaches a spot, how much of the oculus it sees, and what the sun's disc,
// the lit bays, the windows and the picture lamps throw back at it. Two grids wrap the ring the wall, the bays and the gallery
// stand in: round the room, up to 10.4 m, and out from 10.4 m to the bays' backs, closest set at the wall's face.
//
//   loadShade({ THREE, Data3DTexture })   fetched before the first room is built; without the files nothing shades or shines
//   shadeUniforms()                       what a material reads, of the register being built (register(palette) sets it)
//   SHADE_PARS, SHADE_AT, SHADE_LIGHTS, SHADE_BACK   the shader's parts, in the order rig.js lays them
const BIG = [512, 64, 28];
const SMALL = [512, 40, 24];
const RING = { shade: { value: null }, day: { value: null }, night: { value: null } };
let now = null;

// A grey or coloured picture of a grid's slices, one under another, into a texture the card blends between in all three ways.
async function grid({ THREE, Data3DTexture }, url, [w, h, d], channels, into, blank) {
  const make = (data, a, b, c) => {
    const t = new Data3DTexture(data, a, b, c);
    t.format = channels === 2 ? 1030 : 1023;                         // three's RGFormat and RGBAFormat
    t.minFilter = t.magFilter = THREE.LinearFilter;
    t.wrapS = 1000;                                                  // and its RepeatWrapping: round the room
    t.unpackAlignment = 1;
    t.needsUpdate = true;
    return t;
  };
  into.value = make(new Uint8Array(blank), 1, 1, 1);
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(res.status);
    const c = document.createElement('canvas');
    c.width = w;
    c.height = channels === 2 ? h * d * 2 : h * d;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(await createImageBitmap(await res.blob()), 0, 0);
    const from = g.getImageData(0, 0, w, c.height).data;
    const n = w * h * d;
    let to = from;
    if (channels === 2) {
      to = new Uint8Array(n * 2);
      for (let i = 0; i < n; i += 1) { to[i * 2] = from[i * 4]; to[i * 2 + 1] = from[(i + n) * 4]; }
    } else to = new Uint8Array(from.buffer);
    into.value = make(to, w, h, d);
  } catch (e) { console.info('world: the room goes without its soft light', e); }
}
let load = null;
export const loadShade = (three) => load ??= Promise.all([
  grid(three, new URL('./shade.webp', import.meta.url), BIG, 2, RING.shade, [219, 255]),
  grid(three, new URL('./bounce-day.webp', import.meta.url), SMALL, 4, RING.day, [0, 0, 0, 255]),
  grid(three, new URL('./bounce-night.webp', import.meta.url), SMALL, 4, RING.night, [0, 0, 0, 255]),
]);

// p.light.soft: open (how far a recess loses the broad light), lean (how much more of the sky's light falls on the side away from
// the sun, and less on the sun's), toward (the way it leans, [x, z]), back (the bounce's strength), from (where most of it comes from).
export function register(p) {
  const s = p.light.soft;
  now = { sbShadeMap: RING.shade, sbBounceMap: RING[p.mode], sbSoft: { value: [s.open, s.lean * s.toward[0], s.lean * s.toward[1], s.back] }, sbFrom: { value: s.from }, sbUnder: { value: p.mode === 'day' ? 1 : 0 } };
}
export const shadeUniforms = () => now ?? register({ mode: 'day', light: { soft: { open: 0, lean: 0, toward: [0, 0], back: 0, from: [0, 0, 0] } } }) ?? now;

export const SHADE_PARS = `
uniform highp sampler3D sbShadeMap; uniform highp sampler3D sbBounceMap; uniform vec4 sbSoft; uniform vec3 sbFrom; uniform float sbUnder;
float sbOpen = 1.0; float sbSky = 1.0; vec3 sbRingAt = vec3(0.0); float sbIn = 0.0;`;
// Read a hand's breadth off the face, where the grid holds the light in front of it and not the stone.
export const SHADE_AT = `
#ifndef SB_SHADE
{
  vec3 p = vSbWorld + 0.13 * inverseTransformDirection(normal, viewMatrix);
  float r = length(p.xz);
  sbRingAt = vec3(atan(p.x, -p.z) * 0.15915494, p.y / 10.4, clamp(r - 10.4, 0.0, 1.8) * 0.1388889 + clamp(r - 12.2, 0.0, 1.0) * 0.375 + clamp(r - 13.2, 0.0, 3.4) * 0.1102941);
  sbIn = smoothstep(9.4, 10.5, r) * (1.0 - smoothstep(10.15, 10.4, p.y));
  vec2 got = texture(sbShadeMap, sbRingAt).rg;
  sbOpen = mix(1.0, got.r * 1.163, sbIn * sbSoft.x);
  sbSky = mix(1.0, got.g, sbIn) * max(0.0, 1.0 + dot(p.xz, sbSoft.yz) / 13.0);
}
#endif`;

// The door's outer face stands past the sun's shadow map (lights.js) and under the porch's roof: seen from the porch its jambs were
// lit white by a sun that cannot reach them. There the sun is taken off the stone and the sky's light left, as paving.js does for
// the passage's floor. By day only: after hours no sun is in the room.
export const SHADE_UNDER = `
{
  float under = sbUnder * smoothstep(14.6, 15.4, vSbWorld.z) * step(abs(vSbWorld.x), 4.2) * (1.0 - abs(inverseTransformDirection(normal, viewMatrix).y));      // its upright faces: the soffit has the paving's light from below
  reflectedLight.directDiffuse *= 1.0 - 0.88 * under; reflectedLight.directSpecular *= 1.0 - 0.88 * under;
  reflectedLight.indirectDiffuse *= 1.0 - 0.62 * under; reflectedLight.indirectSpecular *= 1.0 - 0.7 * under;
}`;

// The same shade for a surface that is not rig.js's stone (the bronze).
export function soften(material, chunk) {
  const build = material.onBeforeCompile;
  const key = material.customProgramCacheKey() + 'soft';
  const soft = shadeUniforms();
  material.onBeforeCompile = (shader, renderer) => {
    build.call(material, shader, renderer);
    Object.assign(shader.uniforms, soft);
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vSbWorld;').replace('#include <project_vertex>', '#include <project_vertex>\nvSbWorld = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vSbWorld;' + SHADE_PARS)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + SHADE_AT)
      .replace('#include <lights_fragment_begin>', lightsWithSky(chunk))
      .replace('#include <aomap_fragment>', SHADE_BACK);
  };
  material.customProgramCacheKey = () => key;
}
// The oculus's light is the first of the spots (lights.js): what the grid says of it is laid over its own shadow map.
const SPOT = 'getSpotLightInfo( spotLight, geometryPosition, directLight );';
export const lightsWithSky = (chunk) => chunk.replace(SPOT, SPOT + '\n#if UNROLLED_LOOP_INDEX == 0\ndirectLight.color *= sbSky;\n#endif');
export const SHADE_BACK = `
reflectedLight.indirectDiffuse *= sbOpen; reflectedLight.indirectSpecular *= sbOpen;
#ifndef SB_SHADE
{
  vec3 back = texture(sbBounceMap, sbRingAt).rgb;
  vec3 n = inverseTransformDirection(normal, viewMatrix);
  float facing = 0.3 + 0.95 * max(dot(n, normalize(sbFrom - vSbWorld)), 0.0);
  reflectedLight.indirectDiffuse += back * back * (sbSoft.w * sbIn * facing * (1.0 - metalnessFactor)) * material.diffuseColor;
}
#endif`;
