// The village's material (SPEC.md, "Engine", 5): every wall, roof, stone, tree and figure outdoors is
// drawn by it, its paint carried on the vertices, so a district is a few draw calls. It is compiled in a few sorts, each with the finishes it
// is for and no others (finish.js, SORTS), and once for figures, whose parts turn.
//
// Per vertex: color (the paint, times the model's baked shade) and vlAux (roughness 0..255, light
// 0..255 at 60 a unit, finish, how much of the open sky the spot sees). A piece that is one of many also
// knows its place on itself and a number of its own (vlOwn, vlSeed; bundle.js). A fragment's light is what palette.js calls lit: at 1 and over it is
// the paint's own colour, past the tone mapping, as rig.lit draws it, so the trace, the windows and
// the lanterns reach the bloom; under 1 it is mixed in.
//
// The light outdoors. The room's own lights reach these surfaces as they reach the room's; to them
// this adds, each a uniform of the register:
//   vlSun, vlShadow   by day the room's directional light times vlSun (at the room's strength, meant
//                     for what comes in by the oculus, open paving burnt out); by night, when the
//                     room has none, a moon, vlSun itself. Either is shut out by a depth map of the
//                     still geometry, drawn once when the register is built. The room's own shadow
//                     map neither sees the village nor is drawn for it
//   vlSky, vlEarth    the open sky's fill, from above and off the ground
//   vlShut            what is left of that fill where no sky is seen
//   vlRoom            how much of the room's own fill reaches out here: its hemisphere light, its
//                     environment (a picture of the inside of the rotunda)
//   vlLamp            every lantern, ember and node light. The nearest few are in the engine's light pool;
//                     each is drawn here by the same law for the part of it the pool is not carrying
//                     (vlLamp.w of the second row), so a lantern across the piazza still lights its wall
//                     and none goes out, or comes on, as the pool's slots change hands
//   vlBody            the figures, as upright capsules: they darken the ground they stand on and throw a
//                     shadow along the sun, or the moon
// The lamps are many and each reaches a few metres, so the ground is a grid whose cells each list the
// lamps that reach them (lampGrid()): a spot is lit by its cell's, not by all of them.
import { TRACE } from './plan.js';
import { FOOT, FOOT_MAP, STREET, footing } from './batch.js';
import { CUTOUT, FINISH, MIRROR, RELIEF, SOWN, SURFACE_HEAD, roomLevel, surfaceOf } from './finish.js';
import { skyClock, skyMap } from '../aurora.js';
import { WIND } from './wind.js';

export { FINISH };
export const BODIES = 6;
export const WELL_LIGHT = 1.85;                                      // how high over the room's floor the fountain's light is (index.js lampsOf)
const GLOW_AT = WELL_LIGHT.toFixed(2);
// The lamps of one stretch of ground, a district's: a grid of cells over it (grid: { x, z, step, deep }, its corner and a cell's sides). Every
// district has as many of them as every other, so one program draws them all. room: how many lamps a cell may have.
const GRID = { across: 12, down: 48, room: 28 };
export const LAMP_ROOM = { day: { most: 16 }, night: { most: 56 } };          // how many a district may have
export function gridOver({ x, z }) {
  return { x: x[0], z: z[0], step: (x[1] - x[0]) / GRID.across, deep: (z[1] - z[0]) / GRID.down };
}
// The cells are a picture, one after another along its rows: a texel is a lamp, where it is and, in one number, which it is (64 times) and how far it reaches. Nought ends a cell's.
export function lampCells({ THREE }) {
  const map = new THREE.DataTexture(new Float32Array(GRID.across * GRID.room * GRID.down * 4), GRID.across * GRID.room, GRID.down, 1023, 1015);      // three's RGBAFormat and FloatType, names rig.js does not hand on
  map.needsUpdate = true;
  return map;
}
export function lampGrid(lights, grid, map) {
  const { data } = map.image;
  data.fill(0);
  for (let j = 0; j < GRID.down; j += 1) {
    for (let i = 0; i < GRID.across; i += 1) {
      const [x0, z0] = [grid.x + i * grid.step, grid.z + j * grid.deep];
      // The outermost cells run on for ever: a spot past the grid reads its nearest.
      const [ax, bx] = [i ? x0 : -Infinity, i < GRID.across - 1 ? x0 + grid.step : Infinity];
      const [az, bz] = [j ? z0 : -Infinity, j < GRID.down - 1 ? z0 + grid.deep : Infinity];
      const near = lights.map((l, n) => [l, n]).filter(([l]) => Math.hypot(l.pos.x - Math.min(bx, Math.max(ax, l.pos.x)), l.pos.z - Math.min(bz, Math.max(az, l.pos.z))) < l.distance);
      near.slice(0, GRID.room).forEach(([l, n], k) => data.set([l.pos.x, l.pos.y, l.pos.z, n * 64 + l.distance], ((j * GRID.across + i) * GRID.room + k) * 4));
    }
  }
  map.needsUpdate = true;
}
export const PARTS = 32;
// Light on a surface by night: where it starts to bend, and the most it gains over that, for grey and
// for full colour. Colour is held lower: it is what the bloom takes (glow.js).
const BEND = { knee: [0.42, 0.20], over: [0.5, 0.30] };

const RULE = `
float vlRule(float v, float w) { float e = fwidth(v) * 1.2; return (1.0 - smoothstep(w, w + e, abs(fract(v + 0.5) - 0.5))) * (1.0 - smoothstep(0.15, 0.5, e)); }`;
const NOISE = `
float vlHash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vlNoise(vec3 x) {
  vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(vlHash(i), vlHash(i + vec3(1, 0, 0)), f.x), mix(vlHash(i + vec3(0, 1, 0)), vlHash(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(vlHash(i + vec3(0, 0, 1)), vlHash(i + vec3(1, 0, 1)), f.x), mix(vlHash(i + vec3(0, 1, 1)), vlHash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}`;

// A figure's own finish: plain, as the character sheets that will replace it want. Everything that stands still
// has finish.js.
const FINISHES = `
{
  float kind = floor(vVl.z + 0.5);
  vec3 q = vVlPos;
  float px = length(fwidth(q));
  vec3 wn = normalize(vVlNormal);
  float k = 1.0;
  if (kind == 1.0) k += 0.10 * (vlNoise(q * vec3(0.9, 6.5, 0.9)) - 0.5) * (1.0 - smoothstep(0.1, 0.6, px));
  else if (kind == 2.0) k += 0.10 * (vlNoise(q * 0.8) - 0.5) + 0.05 * (vlNoise(q * 5.0) - 0.5) * (1.0 - smoothstep(0.06, 0.3, px));
  else if (kind == 3.0) {
    float along = dot(q.xz, normalize(vec2(-wn.z, wn.x) + vec2(1e-5, 0.0)));
    k -= 0.20 * vlRule(q.y / 0.26, 0.07) + 0.12 * vlRule(along / 0.34, 0.10);
    k += 0.14 * (vlHash(vec3(floor(along / 0.34 + 0.5), floor(q.y / 0.26 + 0.5), 3.0)) - 0.5) * (1.0 - smoothstep(0.08, 0.35, px));
  } else if (kind == 4.0 && wn.y > 0.7) {
    vec2 slab = q.xz / vec2(2.0, 1.5);
    slab.x += 0.5 * mod(floor(slab.y), 2.0);
    k += 0.07 * (vlHash(vec3(floor(slab), 7.0)) - 0.5) * (1.0 - smoothstep(0.3, 1.2, px));
    k -= 0.13 * max(vlRule(slab.x, 0.006), vlRule(slab.y, 0.008));
    k += 0.06 * (vlNoise(q * vec3(3.0)) - 0.5) * (1.0 - smoothstep(0.1, 0.4, px));
  } else if (kind == 5.0) k += 0.16 * (vlNoise(q * 0.35) - 0.5) + 0.10 * (vlNoise(q * 1.7) - 0.5) * (1.0 - smoothstep(0.2, 0.9, px));
  else if (kind == 6.0) k += 0.22 * (vlNoise(q * vec3(4.0, 4.0, 4.0) + vec3(0.0, 0.0, q.y * 9.0)) - 0.5) * (1.0 - smoothstep(0.05, 0.25, px));
  else if (kind == 7.0) k += 0.5 * (vlNoise(q * 1.3) - 0.5) + 0.35 * (vlNoise(q * 5.0) - 0.5) * (1.0 - smoothstep(0.08, 0.4, px));
  else if (kind == 8.0) k += 0.18 * (vlNoise(q * vec3(3.0, 1.0, 3.0)) - 0.4) * (1.0 - smoothstep(0.1, 0.6, px));
  diffuseColor.rgb *= k;
}`;

const BODY_AO = `
#ifndef VL_PARTS
if (vVlPos.y < 1.6) for (int i = 0; i < VL_BODIES; i++) {
  vec4 b = vlBody[i];
  if (b.w <= 0.0) continue;
  float r = vlBodyR[i];
  float d = length(vVlPos.xz - b.xz) / r;
  float up = (vVlPos.y - b.y) / (r * 2.0);
  if (up > -0.3 && up < 1.0 && d < 3.0) diffuseColor.rgb *= 1.0 - 0.62 * exp(-d * d * 0.9) * (1.0 - max(up, 0.0));
}
#endif`;

// Where a cloud's shade lies by day, by its middle and half its size, [x, z, across, deep]: over the piazza's north-west and its south-east, so that the fountain
// and the way to the street stand in the sun between them; over the library's roof; and one or two in the other districts. The street has shade enough of its own.
const CLOUDS = [[-13, 41.5, 20, 7.5], [16, 71.5, 15, 5.5], [-20, 93, 13, 8], [50, 27, 12, 9], [-49, 9, 13, 10], [-20, -24, 14, 9]];
// They stand still, so how deep a spot of ground is in one is a picture, made once: worked out in the shader it cost every spot of the day, under a cloud or not. SKY: the
// corner of the ground it covers, metres a dot, and how many dots. The edges waver, and are soft by three metres and more.
const SKY = { x: -72, z: -46, step: 0.3, wide: 480, deep: 528 };
let sky_ = null;
function cloudMap({ THREE }) {
  if (sky_) return sky_;
  const { x: left, z: near, step, wide, deep } = SKY;
  const dots = new Uint8Array(wide * deep);
  const clamp = (v, most) => Math.min(most, Math.max(0, v));
  for (const [cx, cz, rx, rz] of CLOUDS) {
    const [a, b] = [1.16 * rx + 2.3, 1.16 * (rz + 0.16 * rx) + 2.1];      // all of it, and what its edge wavers by
    for (let j = clamp(Math.floor((cz - b - near) / step), deep); j < clamp(Math.ceil((cz + b - near) / step), deep); j += 1) {
      const z = near + (j + 0.5) * step;
      for (let i = clamp(Math.floor((cx - a - left) / step), wide); i < clamp(Math.ceil((cx + a - left) / step), wide); i += 1) {
        const x = left + (i + 0.5) * step;
        const gx = x + 1.5 * (Math.sin(z * 0.31 + 1.3) + 0.5 * Math.sin(z * 0.83 + x * 0.3)) - cx;
        const gz = z + 1.5 * (0.7 * Math.sin(x * 0.27 + 0.4) + 0.4 * Math.sin(x * 0.71 + 2.0)) - cz - 0.16 * gx;
        const t = clamp((Math.hypot(gx / rx, gz / rz) - 0.62) / 0.54, 1);
        dots[j * wide + i] = Math.max(dots[j * wide + i], Math.round(255 * (1 - t * t * (3 - 2 * t))));
      }
    }
  }
  sky_ = new THREE.DataTexture(dots, wide, deep, 1028);                   // three's RedFormat
  return Object.assign(sky_, { magFilter: 1006, minFilter: 1006, needsUpdate: true });      // and its LinearFilter
}
const SUN = `
uniform highp sampler2DShadow vlShadow;
uniform mat4 vlShadowM;
uniform float vlTexel;
uniform vec3 vlSun;
uniform vec3 vlSunDir;
#ifdef VL_DAY
${'' /* The shade of a few clouds by day, where it falls on the ground: a spot over the ground is in it by the sun's own slant, so a wall and its foot agree. Soft by three */}
${'' /* metres and more, and never the whole of the sun: what lies in it still has its shadow. How much of the sun is left. */}
uniform sampler2D vlClouds;                                            ${'' /* cloudMap() */}
vec2 vlSkyward(vec2 g) { return (g - vec2(${SKY.x.toFixed(1)}, ${SKY.z.toFixed(1)})) / vec2(${(SKY.wide * SKY.step).toFixed(1)}, ${(SKY.deep * SKY.step).toFixed(1)}); }
float vlCloud(vec3 p) {
  return 1.0 - 0.80 * textureLod(vlClouds, vlSkyward(p.xz - vlSunDir.xz * ((p.y + 0.45) / vlSunDir.y)), 0.0).r;
}
#endif
${'' /* The still geometry's shadow: sixteen texels weighted as a tent three wide, so an edge is soft by its own */}
${'' /* width and never stepped. The card compares and blends four texels a read, so it is four reads. */}
float vlShade(vec3 n) {
  #ifdef VL_CUT
  vec3 s = (vlShadowM * vec4(vVlPos + n * (vVl.z > ${SOWN}.0 - 0.5 ? 0.40 : 0.07), 1.0)).xyz;            ${'' /* a tree's: over the leaves about it, which cast as whole cards */}
  #else
  vec3 s = (vlShadowM * vec4(vVlPos + n * 0.07, 1.0)).xyz;
  #endif
  float lit = 1.0;
  if (all(greaterThan(s.xy, vec2(0.004))) && all(lessThan(s.xy, vec2(0.996))) && s.z < 1.0) {
    vec2 g = s.xy / vlTexel - 0.5;
    vec2 f = fract(g);
    vec2 base = (floor(g) + 0.5) * vlTexel;
    vec2 w0 = 3.0 - 2.0 * f; vec2 w1 = 1.0 + 2.0 * f;
    vec4 at = vec4(base + ((2.0 - f) / w0 - 1.0) * vlTexel, base + (f / w1 + 1.0) * vlTexel);
    float z = s.z - 0.0006;
    lit = (w0.x * w0.y * texture(vlShadow, vec3(at.xy, z)) + w1.x * w0.y * texture(vlShadow, vec3(at.zy, z))
      + w0.x * w1.y * texture(vlShadow, vec3(at.xw, z)) + w1.x * w1.y * texture(vlShadow, vec3(at.zw, z))) / 16.0;
  }
  #ifndef VL_PARTS
  #ifdef VL_DAY
  lit *= vlCloud(vVlPos);
  #endif
  if (vVlPos.y > 3.4) return lit;                                    ${'' /* over every head */}
  vec2 h = vlSunDir.xz;
  float hh = dot(h, h);
  for (int i = 0; i < VL_BODIES; i++) {
    vec4 b = vlBody[i];
    if (b.w <= 0.0) continue;
    float t = max(0.0, dot(b.xz - vVlPos.xz, h) / hh);
    vec3 at = vVlPos + vlSunDir * t;
    float r = vlBodyR[i];
    float over = max(0.0, max(b.y + r * 0.5 - at.y, at.y - (b.y + b.w - r))) * 0.75;
    lit *= smoothstep(r * 0.62, r * (1.05 + 0.12 * t), length(vec2(length(at.xz - b.xz), over)));
  }
  #endif
  return lit;
}`;

// A fire's light: hearth orange close to it and gone in a few paces, where under the lamps' own law it lay red and even over a whole front.
// What light comes back in the shade by day: off the sunlit paving, warm, most at the foot of things and on what looks down or toward it; and the open
// sky's, cool, on what looks up. A shop is lit through its arch. And after hours how much is left of the fill, so that what is lit is lit by a lamp.
const SHADE = `
${'' /* reach: a lantern's is 8 (paint.js LIGHT). Its pool has an edge one can see: past three metres it is soon spent. */}
bool vlFire(vec3 c) { return c.r > 3.2 * c.g && c.b < 0.2 * c.r; }
${'' /* And it breathes with the fire: each in its own time, by where it stands. */}
#ifdef VL_PARTS
uniform float vlTime;
#endif
float vlBreath(vec3 at) { float p = 1.7 * at.x + 2.9 * at.z; return 0.96 + 0.075 * sin(vlTime * 2.3 + p) + 0.055 * sin(vlTime * 5.7 + 2.0 * p) + 0.045 * sin(vlTime * 11.9 + 3.0 * p); }
vec3 vlHearth(vec3 c, float d2, float reach) {
  if (vlFire(c)) return c * mix(vec3(0.46, 0.36, 0.28), vec3(1.15, 1.30, 1.10), exp(-d2 / 6.0)) * (d2 / (d2 + 0.90));      ${'' /* a bed of coals is no point: hard by it there is no more light than a pace off */}
  #ifndef VL_DAY
  if (c.b < 0.3 * c.r && abs(reach - 8.0) < 0.3) { float far_ = d2 / 9.6; return c * mix(0.10, 1.70, 1.0 / (1.0 + far_ * far_ * far_)) * (d2 / (d2 + 0.55)); }
  #endif
  return c;
}
vec3 vlDusk = vec3(1.0);                                               ${'' /* what is left of the room's own environment out here after hours */}
#ifdef VL_DAY
float vlSunny = 0.0;                                                   ${'' /* how much of the sun a spot has: what is in it wants no more */}
${'' /* Whether the sun lies on the ground before a spot: twelve looks at the shadow map, over a round of ground as far out and as wide as the spot is high. So a wall */}
${'' /* behind an awning is lit from under its edge, a soffit over a sunny street is bright and one over a yard in shade is not. The round is turned slowly from place to place, */}
${'' /* or the edge of a shadow came back on the wall in twelve lines. */}
const vec2 VL_LOOKS[12] = vec2[12](${Array.from({ length: 12 }, (_, i) => 'vec2(' + [Math.cos(2.39996 * i), Math.sin(2.39996 * i)].map((v) => (v * Math.sqrt((i + 0.5) / 12)).toFixed(5)).join(', ') + ')').join(', ')});
float vlOffGround(vec3 n) {
  #ifdef VL_CUT
  return 0.7;
  #else
  float far_ = 0.9 + 0.62 * max(vVlPos.y + 0.45, 0.0); vec2 mid_ = vVlPos.xz + n.xz * far_ * 1.15;
  float turn_ = 0.8 * sin(vVlPos.x * 0.6 + vVlPos.y * 0.5) + 0.8 * sin(vVlPos.z * 0.7 - vVlPos.y * 0.4); float sum = 0.0;
  vec2 way_ = vec2(cos(turn_), sin(turn_)) * (far_ * 1.05);            ${'' /* the looks lie as they always do: the round is turned and sized once, and laid on the map by its two sides */}
  vec3 at_ = (vlShadowM * vec4(mid_.x, -0.20, mid_.y, 1.0)).xyz - vec3(0.0, 0.0, 0.0010);
  vec3 along = vlShadowM[0].xyz * way_.x + vlShadowM[2].xyz * way_.y; vec3 aside = vlShadowM[2].xyz * way_.x - vlShadowM[0].xyz * way_.y;
  vec2 over_ = vlSkyward(mid_); vec2 on_ = way_ / vec2(${(SKY.wide * SKY.step).toFixed(1)}, ${(SKY.deep * SKY.step).toFixed(1)}); vec2 by_ = vec2(-way_.y, way_.x) / vec2(${(SKY.wide * SKY.step).toFixed(1)}, ${(SKY.deep * SKY.step).toFixed(1)});
  for (int i = 0; i < 12; i++) {
    vec3 s = at_ + along * VL_LOOKS[i].x + aside * VL_LOOKS[i].y;
    sum += any(lessThan(s.xy, vec2(0.004))) || any(greaterThan(s.xy, vec2(0.996))) ? 0.85 : texture(vlShadow, s) * (1.0 - 0.80 * textureLod(vlClouds, over_ + on_ * VL_LOOKS[i].x + by_ * VL_LOOKS[i].y, 0.0).r);
  }
  return sum / 12.0;
  #endif
}
vec3 vlShaded(vec3 n, float open_, vec3 sun_) {
  float up_ = max(vVlPos.y + 0.45, 0.0); float shade_ = 1.0 - 0.85 * vlSunny;
  bool square_ = abs(vVlPos.x) < 36.0 && vVlPos.z > 31.4 && vVlPos.z < 82.0; float into = abs(vVlPos.x) - 27.0;
  float seen = smoothstep(0.05, 0.75, open_);
  vec3 warm = sun_ * vec3(0.40, 0.335, 0.255);                         ${'' /* what sunlit paving gives back, straight down on it */}
  float lit = into > 0.4 && square_ ? 0.0 : vlSunny > 0.97 || n.y > 0.97 ? 0.85 : vlOffGround(n);      ${'' /* twelve reads only where they tell: none in full sun, none on what looks straight up */}
  vec3 sum = warm * ((0.5 - 0.5 * n.y) * (0.26 + 0.90 * lit) / (1.0 + 0.012 * up_ * up_) * mix(0.42, 1.0, seen));
  sum += mix(vlSky, vec3(dot(vlSky, vec3(0.3, 0.6, 0.1))), 0.42) * ((0.62 * max(n.y, 0.0) + 0.20 * (1.0 - abs(n.y)) * mix(0.55, 1.0, smoothstep(0.5, 6.0, up_))) * mix(0.16, 1.0, seen));
  if (square_ && into > -0.38 && vVlPos.y < 4.4) {                     ${'' /* a shop has its light through its arch: from the paving and the sky before it, less the deeper in, and little under its ceiling */}
    vec2 to = vec2(-sign(vVlPos.x), 0.0);
    sum += mix(warm, vec3(dot(warm, vec3(0.3, 0.6, 0.1))), 0.35) * (1.55 * smoothstep(-0.38, 0.25, into) * (0.26 + 0.74 * max(dot(n.xz, to), 0.0) + 0.62 * max(n.y, 0.0) + 0.10 * max(-n.y, 0.0)) / (1.0 + 0.16 * max(into, 0.0) * into) * smoothstep(4.4, 1.0, vVlPos.y));
  }
  return sum * shade_;
}
#endif`;

// After hours the whole country lies under the aurora (sky.js), which hangs in the north: what looks up or north has its teal, what looks another way the violet
// of its tops, and both come and go slowly over the ground as the curtains move. With it is a little of the open sky's own blue, or what is turned from it is a hole.
// Where there are lamps enough already it is held back: on the square, in the street and under a roof.
const NORTHERN = `
varying float vVlWave;                                                 ${'' /* fifty paces and more from crest to crest: worked out at the corners */}
vec3 vlNorthern(vec3 n, float open_) {
  vec2 g = vVlPos.xz;
  if (g.y < 32.5 && abs(g.x) < 13.5 && g.y > 11.0 && vVlPos.y > -0.1) return vec3(0.0);      ${'' /* the porch */}
  float wave = vVlWave;
  vec3 hue = mix(vec3(0.26, 0.38, 0.78), vec3(0.12, 0.62, 0.62), wave);
  float up = max(n.y, 0.0); float side = 1.0 - abs(n.y); float north = max(-n.z, 0.0);
  float square_ = smoothstep(29.5, 27.0, abs(g.x)) * smoothstep(31.0, 33.0, g.y) * smoothstep(82.5, 80.5, g.y);
  float over_ = smoothstep(4.5, 8.0, vVlPos.y);                         ${'' /* over the lamps' reach a wall is in the open, whatever its corners were given: the gate's towers were two black holes */}
  float street_ = smoothstep(9.5, 7.5, abs(g.x)) * smoothstep(80.5, 82.5, g.y) * smoothstep(152.0, 149.0, g.y) * (1.0 - over_);
  vec3 sum = hue * (up * (0.75 + 0.50 * wave) + side * (0.24 + 0.60 * north)) + vec3(0.22, 0.21, 0.42) * (0.45 * up + 0.62 * side + 0.25);
  return sum * mix(mix(0.16, 0.16 + 1.10 * side * step(130.0, g.y), over_), 1.0, smoothstep(0.04, 0.60, open_)) * (1.0 - 0.72 * square_ - 0.45 * street_) * (floor(vVl.z + 0.5) == ${FINISH.slate}.0 ? 0.35 : 1.0);      ${'' /* slate has a sheen of its own */}
}`;

const LAMPS = `
${'' /* The fountain's light is over its pool, and the basin's wall keeps it in: down the outside of the wall none of it, and out over the paving less the */}
${'' /* lower the spot; what the lit water of the spouts gives there is what is left. */}
const vec3 VL_WELL = vec3(0.0, ${GLOW_AT}, 55.0);
float vlOver(vec3 p) {
  vec2 w = p.xz - VL_WELL.xz; float r = length(w);
  if (r < 3.42 || r > 13.0 || p.y > 0.9) return 1.0;
  float rim = VL_WELL.y + (p.y - VL_WELL.y) * (3.50 / r);
  return mix(smoothstep(4.0, 4.9, r) * 0.34, 1.0, smoothstep(0.62, 0.86, rim));
}
vec3 vlPale(vec3 c) { return mix(c, vec3(dot(c, vec3(0.2126, 0.7152, 0.0722))), 0.75); }
#if VL_LAMPS > 0
vec3 vlLamps(vec3 n) {
  vec3 sum = vec3(0.0);
  vec2 cell = clamp(floor((vVlPos.xz - vlGrid.xy) / vlGrid.zw), vec2(0.0), vec2(${GRID.across - 1}.0, ${GRID.down - 1}.0));
  ivec2 from = ivec2(int(cell.x + 0.5) * ${GRID.room}, int(cell.y + 0.5));
  for (int k = 0; k < ${GRID.room}; k++) {
    vec4 p = texelFetch(vlCell, from + ivec2(k, 0), 0);
    if (p.w <= 0.0) break;
    vec3 to = p.xyz - vVlPos;
    float d2 = dot(to, to); float id = floor(p.w / 64.0); p.w -= id * 64.0;
    if (d2 > p.w * p.w) continue;
    vec4 c = vlLampOf[int(id + 0.5)];
    if (c.w <= 0.0) continue;
    float cut = d2 / (p.w * p.w);
    cut = clamp(1.0 - cut * cut, 0.0, 1.0);
    if (vlFire(c.rgb)) c.rgb *= vlBreath(p.xyz);
    c.rgb = vlHearth(c.rgb, d2, p.w); float much = c.w * cut * cut / max(d2, 0.01);
    #if defined(VL_OF_STONE)
    if (vlShine > 0.0) vlSpark += c.rgb * much * (vlShine * pow(max(dot(n, normalize(to / sqrt(d2) + normalize(cameraPosition - vVlPos))), 0.0), 260.0));
    #endif
    #if defined(VL_OF_WALL) || defined(VL_CUT)
    float falls = max(dot(n, to) / sqrt(d2), -0.40 * vlThin * dot(n, to) / sqrt(d2));      ${'' /* cloth and leaves are lit through from behind */}
    #else
    float falls = max(dot(n, to) / sqrt(d2), 0.0);
    #endif
    sum += c.rgb * (much * falls) * (distance(p.xyz, VL_WELL) < 0.2 ? vlOver(vVlPos) : 1.0);
  }
  return sum;
}
#endif`;

// How far a spot is from the way line's edge, or a node's (plan.js TRACE).
const RUNS = [...TRACE.branches, ...TRACE.more, ...TRACE.street].map((b) => b.run);
const spot = (at) => 'vec2(' + at.map((v) => v.toFixed(1)) + ')';
const WAY = `
float vlWay(vec2 p) {
  float d = abs(length(p - ${spot(TRACE.ring.at)}) - ${TRACE.ring.r});
${[[[0, 12], TRACE.main[0][1]], TRACE.main[1], ...RUNS].flatMap((run) => run.slice(1).map((b, i) => `d = min(d, distance(p, clamp(p, min(${spot(run[i])}, ${spot(b)}), max(${spot(run[i])}, ${spot(b)}))));`)).join('\n')}
  d -= ${TRACE.width / 2};
${RUNS.map((run) => `d = min(d, distance(p, ${spot(run.at(-1))}) - ${TRACE.node});`).join('\n')}
  return max(d, 0.0);
}`;

const PORCH = 34;                                                    // metres from the room's middle that its spot lights are asked for
const need = (source, find, put) => {
  if (!source.includes(find)) throw new Error('village/material.js: three no longer has ' + JSON.stringify(find));
  return source.replace(find, () => put);
};

// uniforms: the register's (index.js makes them); o.parts: a figure's own turned parts (figures.js);
// o.sort: which finishes it has (finish.js, SORTS): 'wall', 'floor' or 'stone'; 'cards', which leaves are cut out of; or 'soft', fire and falling water, laid over
// what is behind them (finish.js, CUTOUT).
// o.smooth: the canvas has samples to smooth a cut edge with.
export function villageMaterial({ THREE }, mode, uniforms, { sort = 'wall', ...o } = {}) {
  const [cut, soft, wet] = [sort === 'cards', sort === 'soft', sort === 'floor' || sort === 'stone'];      // wet: some of it mirrors
  const day = mode === 'day';
  uniforms = day ? { ...uniforms, vlClouds: { value: cloudMap({ THREE }) } } : { ...uniforms, vlSkyClock: skyClock, auMap: skyMap.soft };
  const own = o.parts ? { ...uniforms, vlParts: { value: o.parts } } : sort === 'floor' ? { ...uniforms, vlFoot: { value: footing({ THREE }, mode).texture }, vlFootS: { value: footing({ THREE }, mode, STREET).texture } } : uniforms;
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0, vertexColors: true, side: o.parts || cut || soft ? THREE.DoubleSide : THREE.FrontSide });
  m.name = o.parts ? 'village-figure' : cut ? 'village-cut' : soft ? 'village-soft' : 'village';
  // three's CustomBlending (100 is Add): the canvas keeps its own alpha, which the page would show through.
  if (cut && o.smooth) Object.assign(m, { alphaToCoverage: true, blending: 5, blendEquation: 100, blendSrc: 201, blendDst: 200, blendSrcAlpha: 200, blendDstAlpha: 201 });
  if (soft) Object.assign(m, { depthWrite: false, blending: 5, blendEquation: 100, blendSrc: 204, blendDst: 205, blendSrcAlpha: 200, blendDstAlpha: 201 });
  m.userData.uniforms = own;
  m.userData.long = !cut && !soft;                                    // the card is a quarter to half a second at its first draw (engine.js primed())
  m.defines = { ...(day ? { VL_DAY: '' } : {}), VL_LAMPS: uniforms.vlLampAt.value.length / 4, VL_BODIES: BODIES, ...(o.parts ? { VL_PARTS: PARTS } : {}), ...(o.parts ? {} : { ['VL_' + (cut ? 'CUT' : soft ? 'SOFT' : 'OF_' + sort.toUpperCase())]: '' }), ...(cut && o.smooth ? { VL_A2C: '' } : {}) };
  m.customProgramCacheKey = () => 'village-35';                       // the defines are in three's own key
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, own);
    // To three a bundle is a batch of meshes, each with a matrix to be looked up: its own all stand where they are.
    let v = (o.parts ? '' : '#undef USE_BATCHING\n') + shader.vertexShader;
    v = need(v, '#include <common>', `#include <common>
attribute vec4 vlAux;
#ifndef VL_PARTS
#ifdef VL_SOFT
uniform float vlTime;
#endif
attribute vec4 vlOwn; attribute vec4 vlSeed;                           ${'' /* a corner's place on its piece or its card (bundle.js) */}
#if defined(VL_OF_WALL) || defined(VL_OF_STONE)
${WIND}
#endif
varying vec4 vVlOwn; varying vec2 vVlSeed;
#endif
varying vec4 vVl; varying vec3 vVlPos; varying vec3 vVlNormal;
#ifndef VL_DAY
uniform float vlSkyClock; varying float vVlWave;
#endif
#ifdef VL_PARTS
attribute float vlPart;
uniform mat4 vlParts[VL_PARTS];
#endif`);
    v = need(v, '#include <beginnormal_vertex>', `#include <beginnormal_vertex>
#ifdef VL_PARTS
mat4 vlTurn = vlParts[int(vlPart + 0.5)];
objectNormal = mat3(vlTurn) * objectNormal;
#endif
#if defined(VL_OF_WALL) || defined(VL_OF_STONE)
vec3 vlBlown = vlBlow(position, objectNormal);
#endif
vVlNormal = mat3(modelMatrix) * objectNormal;`);
    v = need(v, '#include <begin_vertex>', `#include <begin_vertex>
#ifdef VL_PARTS
transformed = (vlTurn * vec4(transformed, 1.0)).xyz;
#endif
vVl = vlAux;
#ifndef VL_PARTS
vVlOwn = vlOwn * 0.001;
${'' /* A piece's own number comes of where it is laid. It is worked out here, since a card's sine of a number so large is its own and no other's. */}
vVlSeed = vlSeed.w < -0.5 ? vec2(vlSeed.x / 32767.0, (-vlSeed.w - 1.0) / 32766.0) : vec2(fract(sin(dot(vlSeed.xyz, vec3(12.9898, 37.719, 78.233))) * 4375.85), vlSeed.w / 32767.0);
#endif
#ifdef VL_SOFT
if (abs(vlAux.z - ${FINISH.mote}.0) < 0.5) {                            ${'' /* a light adrift (batch.js) faces the eye from every side, and wanders a hand's breadth */}
  float vlTurn_ = 6.2832 * vVlSeed.x; vec2 vlOn = vec2(vVlOwn.x, (vVlSeed.y * 2.0 - 1.0) * vVlOwn.z);
  transformed += vec3(-vlOn.x, -vlOn.y, 0.0) + 0.11 * vec3(sin(vlTime * 0.31 + vlTurn_), 0.7 * sin(vlTime * 0.43 + 2.0 * vlTurn_), cos(vlTime * 0.27 + 3.0 * vlTurn_));
  transformed += vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]) * vlOn.x + vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]) * vlOn.y;
}
if (abs(vlAux.z - ${FINISH.blaze}.0) < 0.5) {                           ${'' /* fire and smoke stand upright on their spot, turned to the eye; smoke goes with the one wind (props.py smoke() says how far) */}
  vec2 vlSpot = vlSeed.xz / 16.0; vec2 vlTo = normalize(cameraPosition.xz - vlSpot + 1e-4);
  transformed.xz = vlSpot + vec2(vlTo.y, -vlTo.x) * vVlOwn.x;
  if (vVlOwn.w > 4.0) transformed.xz += vec2(-0.6, -0.8) * mod(vVlOwn.w * 2.0 + 0.1, 10.0) * vVlSeed.y;
  else if (vVlSeed.y > 0.5) transformed.y += (transformed.y - vlSeed.y / 16.0) * (vVlOwn.w > vVlOwn.z * 1.1 ? 0.0 : ${day ? '0.30' : '0.50'});      ${'' /* the same wood burns higher after hours, when nobody wants to cook on it; charcoal does not */}
}
#endif
vVlPos = (modelMatrix * vec4(transformed, 1.0)).xyz;
#ifndef VL_DAY
vVlWave = 0.5 + 0.30 * sin(vVlPos.x * 0.071 + 1.4 * sin(vVlPos.z * 0.043 - 0.045 * vlSkyClock) + 0.060 * vlSkyClock) + 0.20 * sin(vVlPos.z * 0.117 - vVlPos.x * 0.052 - 0.083 * vlSkyClock);
#endif
#if defined(VL_OF_WALL) || defined(VL_OF_STONE)
transformed += vlBlown;                                               ${'' /* moved last: its light, its shadow and its weave are asked for where it rests */}
#endif`);
    // A pane that lies in the plane of the wall behind it is a hair nearer the eye than that wall.
    if (!o.parts) v = need(v, '#include <project_vertex>', `#include <project_vertex>
if (abs(vlAux.z - ${FINISH.window}.0) < 0.5) gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1.0 - 0.006 / max(length(mvPosition.xyz), 0.1)), 1.0);`);
    shader.vertexShader = v;
    let f = shader.fragmentShader;
    f = need(f, '#include <common>', `#include <common>
varying vec4 vVl; varying vec3 vVlPos; varying vec3 vVlNormal;
uniform vec3 vlSky; uniform vec3 vlEarth; uniform vec2 vlRoom; uniform vec3 vlShut;
uniform vec4 vlBody[VL_BODIES]; uniform float vlBodyR[VL_BODIES];
#ifdef VL_OF_FLOOR
uniform sampler2D vlFoot;                                              ${'' /* the feet of what stands on the piazza (batch.js, footing()) */}
uniform sampler2D vlFootS;                                             ${'' /* and in the street */}
float vlTrodden(vec2 p) { if (p.y > ${STREET.z.toFixed(1)} + 0.2) return ${FOOT_MAP ? `textureLod(vlFootS, (p - vec2(${STREET.x.toFixed(1)}, ${STREET.z.toFixed(1)})) / ${STREET.across.toFixed(1)}, 0.0).r` : '0.0'}; return ${FOOT_MAP ? `textureLod(vlFoot, (p - vec2(${FOOT.x.toFixed(1)}, ${FOOT.z.toFixed(1)})) / ${FOOT.across.toFixed(1)}, 0.0).r` : '0.0'}; }
#endif
#if VL_LAMPS > 0
uniform vec4 vlLampAt[VL_LAMPS]; uniform vec4 vlLampOf[VL_LAMPS]; uniform highp sampler2D vlCell; uniform vec4 vlGrid;
#endif
` + RULE + (o.parts ? NOISE : '') + SUN + (o.parts ? '' : SURFACE_HEAD) + SHADE + LAMPS + (day ? '' : NORTHERN + WAY) + (wet ? MIRROR : ''));
    f = need(f, '#include <color_fragment>', '#include <color_fragment>\nvec3 vlPaint = diffuseColor.rgb;\nfloat vlLit = vVl.y / 60.0;\n' + (o.parts ? FINISHES : CUTOUT + surfaceOf(sort)) + BODY_AO);
    f = need(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = ' + (o.parts ? 'vVl.x / 255.0;' : 'clamp(vVl.x / 255.0 + vlGloss, 0.07, 1.0);'));
    if (wet) f = need(f, '#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nif (vlMetal.r > 0.0) metalnessFactor = 0.55;');      // what the sun and the lamps find on bronze is in its own colour
    if (!o.parts) f = need(f, '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + (cut || soft ? 'normal = normalize((viewMatrix * vec4(normalize(vVlNormal) * vlTurn, 0.0)).xyz);' : RELIEF));
    // The room's own lamps, the pool's, the sun: three's loops over them, each kind once over with nothing done for a lamp that is out or out of reach, which out
    // here most are. Unrolled, as three has them, every lamp's highlight was worked out in line, a dozen over, and the shader was the dearer for it by all it held.
    // Round the back of the rotunda the engine's pool still holds the room's own lamps, a wall away: none of them comes through it. The
    // lamp the visitor carries is out here with them. The room's spot lights reach no further than its porch.
    // On figures a lamp is nearer white than on stone, as the eye takes it: under the lantern's own amber violet cloth was pink.
    const chunk = THREE.ShaderChunk.lights_fragment_begin;
    const [head, tail] = [chunk.slice(0, chunk.indexOf('#if ( NUM_POINT_LIGHTS > 0 )')), chunk.slice(chunk.indexOf('#if defined( RE_IndirectDiffuse )'))];
    if (!head.includes('IncidentLight directLight;') || !tail.includes('vec3 irradiance')) throw new Error('village/material.js: three lights a surface another way now');
    // A leaf's highlight is as wide as the leaf is rough: the same all over, near enough, and over so dark a green a third of what the eye gets.
    const hit = cut ? 'reflectedLight.directDiffuse += directLight.color * max(dot(normal, directLight.direction), 0.0) * (BRDF_Lambert(material.diffuseContribution) + 0.006 + ' + (day ? '0.030' : '0.007') + ' * vlDeep * pow(max(dot(normal, normalize(directLight.direction + normalize(vViewPosition))), 0.0), 9.0));' : 'RE_Direct(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);';
    const lights = (cut ? 'vec3 geometryPosition = -vViewPosition; vec3 geometryNormal = normal; IncidentLight directLight;' : head) + `
bool vlBehind = vVlPos.z < 15.3 && dot(vVlPos.xz, vVlPos.xz) > 225.0;
#ifndef VL_DAY
bool vlByWell = distance(vVlPos.xz, VL_WELL.xz) < 13.0; vec3 vlWellAt = (viewMatrix * vec4(VL_WELL, 1.0)).xyz;
#endif
#if NUM_POINT_LIGHTS > 0
for (int i = 0; i < NUM_POINT_LIGHTS; i++) {
  PointLight pointLight = pointLights[i];
  if (pointLight.color == vec3(0.0)) continue;
  vec3 vlOff = pointLight.position - geometryPosition;
  if (pointLight.distance > 0.0 && dot(vlOff, vlOff) > pointLight.distance * pointLight.distance) continue;
  if (vlBehind) { vec3 vlFrom = cameraPosition + inverseTransformDirection(pointLight.position, viewMatrix) * length(pointLight.position); if (dot(vlFrom.xz, vlFrom.xz) < 225.0) continue; }
  getPointLightInfo(pointLight, geometryPosition, directLight);
  if (vlFire(directLight.color)) directLight.color *= vlBreath(cameraPosition + inverseTransformDirection(pointLight.position, viewMatrix) * length(pointLight.position));
  directLight.color = vlHearth(directLight.color, dot(vlOff, vlOff), pointLight.distance);
  #ifndef VL_DAY
  if (vlByWell && distance(pointLight.position, vlWellAt) < 0.2) directLight.color *= vlOver(vVlPos);
  ${o.parts ? 'directLight.color = vlPale(directLight.color);' : ''}
  #endif
  #if !defined(VL_DAY) && (defined(VL_OF_FLOOR) || defined(VL_OF_STONE))
  vec3 vlWas = reflectedLight.directSpecular;
  ${hit}
  #if defined(VL_OF_FLOOR)
  const float vlRest = 0.15;                                          ${'' /* on the paving vlGlints() draws a lamp's light as wet stone does: this one's is a round spot */}
  #else
  const float vlRest = 1.0;
  #endif
  reflectedLight.directSpecular = mix(vlWas, reflectedLight.directSpecular, vlFire(pointLight.color) ? 0.0 : vlRest);      ${'' /* a fire sits deep in its forge: its glint lay on the wet paving as a red disc */}
  #else
  ${hit}
  #endif
}
#endif
#if NUM_SPOT_LIGHTS > 0
if (!vlBehind && dot(vVlPos.xz, vVlPos.xz) < ${PORCH * PORCH}.0) for (int i = 0; i < NUM_SPOT_LIGHTS; i++) {
  SpotLight spotLight = spotLights[i];
  if (spotLight.color == vec3(0.0)) continue;
  getSpotLightInfo(spotLight, geometryPosition, directLight);
  if (!directLight.visible) continue;
  ${hit}
}
#endif
#if NUM_DIR_LIGHTS > 0
for (int i = 0; i < NUM_DIR_LIGHTS; i++) {
  DirectionalLight directionalLight = directionalLights[i];
  if (directionalLight.color == vec3(0.0)) continue;
  getDirectionalLightInfo(directionalLight, directLight);
  #ifdef VL_DAY
  vlSunny = (dot(vVlNormal, vlSunDir) > -0.25 ? vlShade(normalize(vVlNormal)) : 0.0)${o.parts ? '' : ' * smoothstep(-0.02, 0.10, dot(normalize(vVlNormal), vlSunDir) + (vlThin > 0.0 ? 1.0 : 0.0))'};
  directLight.color *= vlSun * (1.16 * vlSunny);
  vlSunny *= smoothstep(0.05, 0.50, dot(normalize(vVlNormal), vlSunDir));      ${'' /* what is turned from it wants its fill, or the fill ends at a line down a sleeve */}
  #endif
  if (directLight.color != vec3(0.0)) { ${hit} }
}
#endif
` + tail;
    f = need(f, '#include <lights_fragment_begin>', lights + `
{
  vec3 vlN = inverseTransformDirection(normal, viewMatrix);
  float vlOpen = vVl.w / 255.0;                                      ${'' /* under a porch or an eave only what the stone round it gives back */}
  irradiance = (irradiance * vlRoom.x + mix(vlEarth, vlSky, 0.5 + 0.5 * vlN.y)) * mix(vlShut, vec3(1.0), smoothstep(0.0, 0.95, vlOpen));
  #ifdef VL_DAY
  #if NUM_DIR_LIGHTS > 0
  vec3 vlSunOf = directionalLights[0].color * vlSun;
  #else
  vec3 vlSunOf = vec3(5.0);
  #endif
  if (dot(vVlPos.xz, vVlPos.xz) > 225.0 && !(vVlPos.z > 12.0 && vVlPos.z < 31.4 && abs(vVlPos.x) < (vVlPos.z < 18.9 ? 11.0 : 12.8) && vVlPos.y < 10.7)) {${'' /* not in the way through the block nor under the porch, which has light of its own below; the block's flanks stand in the open */} irradiance *= mix(0.92, 1.04, max(max(smoothstep(80.0, 92.0, vVlPos.z), smoothstep(35.0, 42.0, abs(vVlPos.x))), smoothstep(32.0, 24.0, vVlPos.z))); irradiance += vlShaded(vlN, vlOpen, vlSunOf); }
  #else
  #ifdef VL_PARTS
  const float vlWall = 0.0;                                          ${'' /* people are seen */}
  irradiance += vec3(0.62, 0.50, 1.25) * (vVlPos.z > 32.5 ? 1.35 * pow(1.0 - abs(dot(vlN, normalize(cameraPosition - vVlPos))), 2.6) * smoothstep(-0.6, 0.7, vlN.y) : 0.0);      ${'' /* and have the aurora's light along their upper edges, or in a wide view they are holes in the dark */}
  #else
  float vlWall = vVlPos.z < 32.5 || distance(vVlPos.xz, VL_WELL.xz) < 6.5 ? 0.0 : 1.0 - smoothstep(0.35, 0.80, abs(vlN.y));      ${'' /* an upright face: a front, dark and blue between its lanterns, more so under what juts over it and at its foot */}
  #endif
  irradiance *= vec3(0.40, 0.405, 0.46) * (0.80 + 0.35 * smoothstep(1.0, 8.0, vVlPos.y)) * (vVlPos.z < 32.5 ? 1.45 : 1.0);      ${'' /* the porch keeps more of it: its lamps are two */}
  #ifdef VL_PARTS
  const float vlDrift = 0.5;
  #else
  float vlDrift = vlWall > 0.0 ? vlN2(vec2(vVlPos.x + vVlPos.z, vVlPos.y * 1.3) * 0.62) : 0.5;
  #endif
  irradiance *= 1.0 + 0.75 * (1.0 - vlWall) * smoothstep(5.5, 8.5, vVlPos.y);      ${'' /* the roofs lie open to the whole sky */}
  float vlHighUp = smoothstep(3.6, 5.2, vVlPos.y);                      ${'' /* the upper storeys stand out of the lanterns' reach, in the open: the moon has one side of them and the sky the other */}
  irradiance *= mix(vec3(1.0), mix(vec3(0.44, 0.52, 0.72) * (0.70 + 0.30 * smoothstep(-0.3, 2.4, vVlPos.y)) * mix(0.55, 1.0, smoothstep(0.25, 0.80, vlOpen)), vec3(0.86, 0.97, 1.20) * mix(0.42, 1.0, smoothstep(0.12, 0.50, vlOpen)) * (abs(vVlPos.x) < 34.0 ? mix(0.50, 1.0, smoothstep(0.0, 2.0, 7.7 - vVlPos.y + 0.7 * (vlDrift - 0.5))) : 1.0) * (0.72 + 0.56 * vlDrift), vlHighUp), vlWall);      ${'' /* and dims slowly up to the eaves, into the corners and in clouds of its own */}
  #ifdef VL_CUT
  const float vlFrom = 14.0;                                         ${'' /* the beds by the porch with them */}
  #else
  const float vlFrom = 31.4;
  #endif
  if (vVlPos.z > vlFrom && vVlPos.z < 100.0 && abs(vVlPos.x) < 46.0) {
    #ifdef VL_CUT
    irradiance += vec3(0.12, 0.23, 0.30) * (0.30 + 0.70 * smoothstep(-0.4, 1.0, vlN.y)) * mix(0.30, 1.0, smoothstep(0.05, 0.6, vlOpen));      ${'' /* the square's trees have some of the aurora on them: one behind another was a black hole between two lanterns */}
    #else
    irradiance *= 1.0 + vlWall * mix(mix(0.40, 1.60, smoothstep(80.0, 86.0, vVlPos.z)), 0.75, vlHighUp);                      ${'' /* and so have the upper storeys, or from across the square there is a sky and no town */}
    #endif
  }
  vlDusk = mix(vec3(0.5), mix(vec3(0.24, 0.27, 0.36), vec3(0.46, 0.50, 0.60), vlHighUp), vlWall);
  irradiance += 2.9 * vlNorthern(vlN, vlOpen);
  #ifdef VL_OF_WALL
  ${'' /* The two rows' lit windows on the wall, the frame and the sill about them, by the numbers the panes have (finish.js, 'window'). */}
  if (abs(vVlPos.x) > 24.0 && abs(vVlPos.x) < 27.7 && vVlPos.y > 3.4 && vVlPos.y < 7.4 && vVlPos.z > 36.0 && vVlPos.z < 79.2) {
    vec4 vlW = vlRowWindow(vVlPos); float vlWho = 0.14 + 0.86 * fract(vlH2(vec2(vlW.y, 2.0 + (vVlPos.x > 0.0 ? 9.0 : 3.0))) * 7.13);
    float vlOut = length(vec2(max(abs(vlW.x) - vlW.w, 0.0), max(abs(vVlPos.y - 5.35) - 0.45, 0.0)));
    irradiance += vlW.z * vec3(1.0, 0.56, 0.24) * vlTallow(vlW.y) * (2.9 * ${roomLevel('vlWho')} * exp(-vlOut * vlOut / 0.34) * (0.55 + 0.45 * abs(vlN.y)));
  }
  #endif
  #if defined(VL_OF_STONE)
  vec2 vlRing = vVlPos.xz - VL_WELL.xz; float vlFar = length(vlRing);
  if (vlFar < 6.4 && vVlPos.y < 5.0) {                                ${'' /* the fountain's lit water on its own stone: under the bowls, along the rim, and where the spouts fall on the steps */}
    float vlIn = -dot(vlN.xz, vlRing) / max(vlFar, 0.1); float vlLow = max(-vlN.y, 0.0);
    irradiance *= 1.5;
    irradiance += vec3(0.09, 0.56, 0.62) * (vlFar < 3.4 ? 1.6 * vlLow + 0.9 * (1.0 - abs(vlN.y)) * smoothstep(2.6, 0.4, vlFar) : (vVlPos.y > 0.1 ? 1.9 * max(vlN.y, 0.0) + 1.6 * max(vlIn, 0.0) + 0.35 * smoothstep(0.0, 0.7, vVlPos.y) : 1.5 * max(vlN.y, 0.0) * exp(-(vlFar - 3.6) / 0.75) + 0.55 * (1.0 - abs(vlN.y)) * smoothstep(0.35, -0.35, vVlPos.y)));
  }
  #endif
  #endif
  #if defined(VL_DAY) && !defined(VL_PARTS)
  ${'' /* Under the shrine's porch by day, which turns its back on the sun: what the square before its steps throws up under its beams, most at the front and on what looks down or north. */}
  if (vVlPos.z > 84.2 && vVlPos.z < 90.0 && abs(vVlPos.x - 16.0) < 4.9 && vVlPos.y > 1.2 && vVlPos.y < 8.2) {
    float vlIn = smoothstep(84.6, 89.6, vVlPos.z);
    irradiance += (abs(vVlPos.x - 16.0) < 4.41 ? 1.0 : 1.0 - vlIn) * (vlSunOf * vec3(0.30, 0.268, 0.222) * ((0.78 * max(-vlN.y, 0.0) + 0.24 * max(-vlN.z, 0.0) + 0.13) * mix(1.0, 0.52, vlIn)) + vlSky * (0.26 * max(vlN.y, 0.0) * (1.0 - vlIn)));
  }
  ${'' /* Under the Workshop's porch by day: the open side's sky, which leaves a shaft's flanks paler than its middle, and what the sunlit paving */}
  ${'' /* along the porch's front throws back under the beam, strongest at the foot of things and on the side that looks to it. */}
  if (vVlPos.z > 18.9 && vVlPos.z < 31.4 && abs(vVlPos.x) < 12.8 && vVlPos.y > -0.02 && vVlPos.y < 10.7) {
    vec3 vlTo = vec3(0.0, -0.2 - vVlPos.y, 28.8 - vVlPos.z); float vlD2 = dot(vlTo, vlTo) + 1.2;
    float vlSide = clamp(vlN.x * sign(vVlPos.x), 0.0, 1.0) * smoothstep(0.0, 12.0, abs(vVlPos.x)) + 0.45 * abs(vlN.x);
    irradiance += mix(vlSky, vec3(dot(vlSky, vec3(0.3, 0.6, 0.1))), 0.55) * (0.20 * smoothstep(-0.5, 1.0, vlN.z) * mix(0.5, 1.0, smoothstep(19.0, 30.0, vVlPos.z)) + 0.55 * vlSide)
      + vlEarth * (0.30 * smoothstep(0.7, 1.0, vlN.y) + smoothstep(0.75, 0.1, vVlPos.y) * (0.34 * (1.0 - abs(vlN.y)) + (0.16 + 0.80 * smoothstep(28.6, 30.4, vVlPos.z)) * max(-vlN.y, 0.0)))
      + vlEarth * 1.15 * max(0.18 + 0.82 * dot(vlN, vlTo) / sqrt(vlD2), 0.0) / (1.0 + 0.085 * vlD2);
  }
  #endif
  #ifndef VL_DAY
  ${'' /* The way line lights the stone it is let into, from the porch to the last of its nodes. */}
  #ifdef VL_PARTS
  ${'' /* and whoever stands on it: soft up a leg, most on what looks down at it, a tint over their own colour and not a paint in place of it */}
  float vlOff = max(vVlPos.y - (vVlPos.z < 32.5 ? 0.0 : -0.45), 0.0);
  if (vVlPos.z > 15.8 && vlOff < 1.1) irradiance += vec3(0.10, 0.62, 0.70) * (3.0 * exp(-vlWay(vVlPos.xz) / 0.34) * exp(-vlOff / 0.16) * smoothstep(1.1, 0.8, vlOff) * (0.62 - 0.38 * vlN.y));
  #else
  if (vVlPos.z > 15.8 && vVlPos.y > -0.5 && vVlPos.y < (vVlPos.z < 32.5 ? 0.05 : -0.24)) { float vlD = vlWay(vVlPos.xz); irradiance += vec3(0.10, 0.62, 0.70) * (9.0 * exp(-vlD / 0.11) + 2.4 * exp(-vlD / 0.42)); }
  #endif
  if (vVlPos.x < -21.0 && vVlPos.x > -27.4 && vVlPos.y < 3.2 && vVlPos.z > 44.0 && vVlPos.z < 64.0) {      ${'' /* the candle on each of the tavern's tables: it lights the board, the cards and who holds them, and the board keeps it off the ground under it */}
    vec3 vlTo = (vVlPos.z < 54.0 ? vec3(-23.32, 0.56, 47.1) : vec3(-23.57, 0.47, 60.25)) - vVlPos; float vlD2 = dot(vlTo, vlTo);
    irradiance += vec3(1.0, 0.56, 0.24) * (1.5 * max(dot(vlN, vlTo) / sqrt(vlD2 + 1e-4), 0.0) / (0.05 + vlD2) * exp(-vlD2 / 3.0) * (vVlPos.y < 0.27 ? smoothstep(0.7, 1.5, length(vlTo.xz)) : 1.0));
  }
  float vlMoon = dot(vlN, vlSunDir);
  if (vlMoon > 0.0) reflectedLight.directDiffuse += mix(vec3(0.55), mix(vec3(0.20, 0.23, 0.30), vec3(0.62, 0.66, 0.78), vlHighUp), vlWall) * vlSun * vlMoon * vlShade(vlN) * smoothstep(0.0, 0.10, dot(normalize(vVlNormal), vlSunDir)) * diffuseColor.rgb * RECIPROCAL_PI;
  #endif
  #ifndef VL_PARTS
  #if defined(VL_DAY) && NUM_DIR_LIGHTS > 0
  ${'' /* The sun comes through an awning, and through leaves. */}
  if (vlThin > 0.0) reflectedLight.directDiffuse += directionalLights[0].color * vlSun * (vlThin * 0.55 * max(-dot(vlN, vlSunDir), 0.0) * vlShade(vlSunDir * 2.0)) * diffuseColor.rgb * RECIPROCAL_PI;
  #endif
  #if defined(VL_OF_FLOOR) || defined(VL_OF_STONE)
  if (vlMirror > 0.02) {
    vec3 vlTo = normalize(vVlPos - cameraPosition);
    vec3 vlRn = normalize(normalize(vVlNormal) + vlRipple + vlTilt * 0.6);
    vec3 vlR = reflect(vlTo, vlRn);
    bool vlFloor = vVlNormal.y > 0.7 && vVlPos.y < 1.2;
    if (vlFloor) vlR.y = abs(vlR.y);
    float vlGraze = pow(1.0 - clamp(dot(-vlTo, vlRn), 0.0, 1.0), 5.0) * (vlFloor ? 1.0 : 0.5);      ${'' /* round a pot's rim all of it was a line of white dots */}
    vec3 vlF = vlMetal.r > 0.0 ? vlMetal * (1.0 + 0.4 * vlGraze) : vec3(mix(0.035, 0.11, smoothstep(0.35, 1.0, vlMirror)) + 0.965 * vlGraze);
    float vlMuch = smoothstep(0.011, 0.024, vlMirror * max(vlF.r, vlF.g));      ${'' /* it comes in from nothing: begun at a step, a steep look at wet paving had a patch of sky with an outline */}
    if (vlMuch > 0.0) {
      vec3 vlSee = vlShown(vVlPos, vlR, vlFloor);
      if (vlMetal.r > 0.0 && !vlCast) vlSee = mix(mix(vec3(0.17, 0.15, 0.13), vlSee, smoothstep(-0.15, 0.10, vlR.y)) * (1.0 - 0.55 * smoothstep(26.0, 30.0, abs(vVlPos.x))) * (1.0 - 0.70 * smoothstep(141.0, 149.0, vVlPos.z)),  vec3(0.24, 0.225, 0.20), 0.36);       ${'' /* rubbed, not a looking glass: a third of what it gives back is all that is round it at once */}
      #if VL_LAMPS > 0
      if (vlFloor && !vlCast) vlSee += vlGlints(vVlPos, vlR) * (dot(vlTilt, vlTilt) > 0.0 ? min(0.30 + 24.0 * abs(vlTilt.z), 1.15) : 1.0) * (0.030 + 0.050 * vlN2(vVlPos.xz * vec2(6.0, 9.0) + vlR.xz * 5.0));      ${'' /* never a whole disc */}
      #endif
      reflectedLight.indirectSpecular += vlSee * (vlMuch * vlMirror * vlF * vlAir[2].w);
    }
  }
  #endif
  #endif
  #if VL_LAMPS > 0
  #ifdef VL_PARTS
  reflectedLight.directDiffuse += vlPale(vlLamps(vlN)) * diffuseColor.rgb * RECIPROCAL_PI;
  #else
  reflectedLight.directDiffuse += vlLamps(vlN) * diffuseColor.rgb * RECIPROCAL_PI;
  #ifdef VL_OF_STONE
  reflectedLight.directSpecular += min(vlSpark * (vlMetal.r > 0.0 ? vlMetal : vec3(0.30)), vec3(3.0));
  #endif
  #endif
  #endif
}`);
    f = need(f, '#include <lights_fragment_maps>', cut ? 'iblIrradiance = getIBLIrradiance(normal) * vlRoom.y;' : '#include <lights_fragment_maps>\niblIrradiance *= vlRoom.y' + (day ? '' : ' * vlDusk') + '; radiance *= mix(vlRoom.y, 1.0, 0.4)' + (wet ? (sort === 'floor' ? ' * (vVlPos.z > 31.4 ? 0.10 : 1.0)' : ' * (vVlPos.z > 31.4 ? 0.5 : 1.0)') : '') + ';');      // the room's own lamps lay on the square's paving as an orange disc and a green one
    // A leaf has no highlight to speak of: what little it gives back of what is round it is taken from the light that falls on it.
    if (cut) f = need(f, '#include <lights_fragment_end>', 'reflectedLight.indirectDiffuse += (irradiance + iblIrradiance) * BRDF_Lambert(material.diffuseContribution) + iblIrradiance * RECIPROCAL_PI * 0.04 * mix(vlRoom.y, 1.0, 0.4) / vlRoom.y;');
    // By night what stands close to a lantern or a fire took more light than the screen has: gold went
    // to cream and violet cloth to pink. Over a knee the light is bent under a ceiling, the whole
    // colour together, so it keeps its hue; under the knee nothing changes.
    if (!day) f = need(f, '#include <opaque_fragment>', `{
  float vlTop = max(outgoingLight.r, max(outgoingLight.g, outgoingLight.b));
  float vlSat = vlTop > 0.0 ? 1.0 - min(outgoingLight.r, min(outgoingLight.g, outgoingLight.b)) / vlTop : 0.0;
  float vlKnee = mix(${BEND.knee[0].toFixed(2)}, ${BEND.knee[1].toFixed(2)}, vlSat);
  float vlOver = mix(${BEND.over[0].toFixed(2)}, ${BEND.over[1].toFixed(2)}, vlSat);
  if (vlTop > vlKnee) outgoingLight *= (vlKnee + vlOver * (1.0 - exp((vlKnee - vlTop) / vlOver))) / vlTop;
}
#include <opaque_fragment>`);
    f = need(f, '#include <tonemapping_fragment>', '#include <tonemapping_fragment>\ngl_FragColor.rgb = mix(gl_FragColor.rgb, vlPaint * max(vlLit, 1.0), min(vlLit, 1.0));');
    // The room's air is thick for a room: over a town it was whole at the hills, which stood there in its
    // colour and none of their own. Thinner, and never more than a third. A light carries further yet.
    f = need(f, '#include <fog_fragment>', need(THREE.ShaderChunk.fog_fragment, 'fogColor, fogFactor', 'fogColor, min(1.0 - pow(1.0 - fogFactor, 0.35), floor(vVl.z + 0.5) == ' + FINISH.hill + '.0 ? 0.20 : 0.34) * (1.0 - 0.6 * min(vlLit, 1.0))'));
    shader.fragmentShader = f;
  };
  return m;
}