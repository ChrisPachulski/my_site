// What the village's surfaces are made of, worked out in the shader (material.js): six small tiling maps (detail.webp), no UVs. Each
// paint (paint.js) names a finish; a finish lays its courses, wear, stains and relief on the spot's place in
// the world, so two walls of one paint are never alike and a detail costs no bytes. The reference board
// behind them, and why each is there, is in the README ("Surfaces").
//
// A finish gives four things: the paint's multiplier k, a height in metres (hgt) the normal is bent by,
// a change of roughness (gloss, down is shinier) and how much of a mirror the spot is (mirror: wet paving,
// water, window glass, slate). Every pattern fades out where a pixel covers more than it.
//
// Instanced pieces also know themselves: vVlOwn is the spot's place on the piece and the piece's half
// size, in metres along its own x and z; vVlSeed a number of its own from where it is laid.
import { AURORA_READ } from '../aurora.js';
// How bright a lit window's room is after hours, by its own number: one in seven has a banked fire and no more, then a candle, a room with company in it, a feast.
// The wall about it is lit by the same (material.js).
// The upper windows of the piazza's two rows and of the street, a house at a time: which end it starts from, a bay's width, and from low z to high which of its windows
// are lit after hours; then the narrow ones on the posts between two bays (world-models/town/polish/walls.py NIGHT and BETWEEN, where the west's are told from the other end).
const ROWS = [
  { west: true, from: 37.7, bay: 6.1667, lit: '101101', post: '-01-11-', to: 90 },
  { from: 37.0, bay: 4.6667, lit: '110', post: '-0--', to: 51.6 },
  { from: 51.8, bay: 4.4, lit: '101', post: '-1--', to: 65.2 },
  { from: 65.4, bay: 4.5333, lit: '101', post: '--1-', to: 90 },
  { west: true, from: 102.0, bay: 3.4, lit: '01111', post: '-', to: 120 },
  { west: true, from: 121.0, bay: 3.75, lit: '1101', post: '-' },
  { from: 100.9, bay: 3.75, lit: '1101', post: '-', to: 130 },
  { from: 139.1, bay: 5.5, lit: '10', post: '-' },
];
const bits = (s) => [...s].reduce((sum, c, i) => sum + (c === '1' ? 2 ** i : 0), 0) + '.0';
const hung = (s) => [...s].reduce((sum, c, i) => sum + (c === '-' ? 0 : 2 ** i), 0) + '.0';
// (how far along from its middle, its number, whether it is lit, its half width) of the window nearest to a point of a row's front.
export const ROW_WINDOW = `
vec4 vlRowWindow(vec3 p) {
  float from, bay_, lit_, post_, hung_, n;
  ${ROWS.map((r, i) => `${i ? 'else ' : ''}${i === ROWS.length - 1 ? '' : `if (p.x ${r.west ? '<' : '>'} 0.0${r.to ? ` && p.z < ${r.to.toFixed(2)}` : ''}) `}{ from = ${r.from.toFixed(4)}; bay_ = ${r.bay.toFixed(4)}; lit_ = ${bits(r.lit)}; post_ = ${bits(r.post)}; hung_ = ${hung(r.post)}; n = ${i * 20}.0; }`).join('\n  ')}
  float b = (p.z - from) / bay_; float e = floor(b + 0.5);
  if (abs(b - e) * bay_ < 0.5 * bay_ - 0.98 && mod(floor(hung_ / exp2(e)), 2.0) > 0.5) return vec4((b - e) * bay_, n + 10.0 + e, mod(floor(post_ / exp2(e)), 2.0), 0.30);
  return vec4((fract(b) - 0.5) * bay_, n + floor(b), mod(floor(lit_ / exp2(floor(b))), 2.0), 0.45);
}
${'' /* What burns in a room, by its number: tallow, a lamp of oil, wax. */}
vec3 vlTallow(float n) { float t = fract(n * 0.4142 + 0.13); return t < 0.33 ? vec3(1.0, 0.60, 0.27) : t < 0.68 ? vec3(1.0, 0.71, 0.45) : vec3(1.0, 0.92, 0.84); }`;
export const roomLevel = (who) => `(${who} < 0.14 ? 0.12 : ${who} < 0.27 ? 0.75 : ${who} < 0.80 ? 2.00 : 2.60)`;
export const FINISH = {
  none: 0, stone: 1, plaster: 2, tile: 3, paving: 4, earth: 5, wood: 6, leaf: 7, water: 8,
  brick: 9, marble: 10, granite: 11, slab: 12, basalt: 13, bronze: 14, slate: 15, cloth: 16, dado: 17, infill: 18,
  window: 19, ashlar: 20, drum: 21, brass: 22, hill: 23, inlay: 24, clay: 25, room: 26, flame: 27, counter: 28, seal: 29,
  glaze: 30, glass: 31, phial: 32, wicker: 33, leather: 34, painted: 35, metal: 36, bread: 37, straw: 38, ware: 39,
  frond: 40, sprig: 41, blaze: 42, fall: 43, needle: 44, broad: 45, blade: 46, crown: 47, spray: 48, splash: 49,   // cut out of cards (CUTOUT)
  bark: 50, lamp: 51, glow: 52, hay: 53, grit: 54, fruit: 55, cheese: 56, paper: 57, sacking: 58, hung: 59, cap: 60, mote: 61, char: 62, box: 63, gnarl: 64, fresco: 66,      // 65 is free
};
// A corner has its finish in one byte (vlAux's third, bundle.js; vVl.z here), so a finish's number is at most GRAINED. A board whose grain is known to run along x, y or
// z has GRAINED and 1, 2 or 3 there for wood's own number, and a leaf of a tree's own crown its finish and SOWN.
export const GRAINED = 124;
export const SOWN = 128;
const is = (...names) => '(' + names.map((n) => 'kind == ' + FINISH[n] + '.0').join(' || ') + ')';

// Value noise out of tables of random numbers (index.js randoms(), drawn once by the card itself): one read a sample, where working the numbers out took four hashes in the
// plane and eight in space. A card blends what it reads in 256 steps and no finer: seen from a metre a pixel is less than one, and a height made of them was a stair, whose slopes lay
// on the stone in contour lines. So vlN2(), of which heights are made, has a finer table with the blend already in it; blended in the shader it cost 2.8 ms on the piazza.
// Between the finer table's spots it still runs straight, which a mirror shows as squares and a tall thin run as a crease: the water and the fountain's drips blend their own, vlExact().
// vlNoise() is colour, or finer than any pixel, and leaves it to the card.
export const TABLED = `
uniform sampler2D vlTable; uniform sampler2D vlFine;
float vlN2(vec2 p) { return textureLod(vlFine, p / 256.0, 0.0).r; }
float vlExact(vec2 p) {
  vec2 i = floor(p); vec2 f = p - i; f *= f * (3.0 - 2.0 * f); ivec2 a = ivec2(i) & 255; ivec2 b = (a + 1) & 255;
  return mix(mix(texelFetch(vlTable, a, 0).r, texelFetch(vlTable, ivec2(b.x, a.y), 0).r, f.x), mix(texelFetch(vlTable, ivec2(a.x, b.y), 0).r, texelFetch(vlTable, b, 0).r, f.x), f.y);
}
float vlNoise(vec3 x) {
  vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
  vec2 two = textureLod(vlTable, (i.xy + vec2(37.0, 17.0) * i.z + f.xy + 0.5) / 256.0, 0.0).rg;
  return mix(two.x, two.y, f.z);
}`;

export const SURFACE_HEAD = `
varying vec4 vVlOwn; varying vec2 vVlSeed;                             ${'' /* vVlSeed.y: how far up the piece, 0 to 1 */}
uniform float vlTime; uniform vec3 vlBrick; uniform vec3 vlStucco; uniform vec3 vlMoss; uniform vec4 vlAir[3];
float vlHigh = 0.0; float vlGloss = 0.0; float vlMirror = 0.0; float vlThin = 0.0; vec3 vlRipple = vec3(0.0); vec3 vlTilt = vec3(0.0); float vlTurn = 1.0;      ${'' /* vlTurn: under nought where a large leaf is seen from its back */}
float vlShine = 0.0; vec3 vlSpark = vec3(0.0); bool vlCast = false;    ${'' /* how tight a lamp's glint on it is, what they come to, and whether it is cast metal, which shows what is round it */}
uniform vec3 vlBronze; uniform vec3 vlClean;                                                  ${'' /* marble's own paint: how far under it a spot is, is how deep in a hollow */}
#ifdef VL_CUT
#endif
uniform sampler2D vlVeins; vec3 vlMetal = vec3(0.0);                   ${'' /* the room's floor maps (rig.js FLOOR_MAPS); and what a metal gives back straight on, in its own colour */}
uniform sampler2D vlMapA; uniform sampler2D vlMapB;                    ${'' /* six detail maps, one a channel (detail_maps.py): A stone, plaster, wood; B bark, ground, rock */}
#define VL_STONE vec3(1.0, 0.0, 0.0)
#define VL_PLASTER vec3(0.0, 1.0, 0.0)
#define VL_WOOD vec3(0.0, 0.0, 1.0)
#define VL_BARK vec3(1.0, 0.0, 0.0)
#define VL_GROUND vec3(0.0, 1.0, 0.0)
#define VL_ROCK vec3(0.0, 0.0, 1.0)
${'' /* A map at p, in tiles, laid twice at sizes that do not share a repeat: brighter and higher above nought, darker and deeper below. */}
${'' /* vlLast: how much it rises to the next pixel along and up the screen, worked out here and not by dFdx, which knows only */}
${'' /* one slope for every four pixels and laid the relief in blocks. Far off, where nothing of it would show, it is not asked for. */}
vec2 vlLast = vec2(0.0); vec2 vlRise = vec2(0.0); float vlNear = 1.0;
float vlMap(sampler2D map, vec3 which, vec2 p, vec2 dx, vec2 dy) {
  float a = dot(textureGrad(map, p, dx, dy).rgb, which);
  if (vlNear > 0.0) {
    vec2 far_ = max(vec2(1.0), 1.0 / (512.0 * vec2(length(dx), length(dy))));                      ${'' /* over a texel at least: between two of them its slope is one, and lay on the stone in squares */}
    vlLast = (vec2(dot(textureGrad(map, p + dx * far_.x, dx, dy).rgb, which), dot(textureGrad(map, p + dy * far_.y, dx, dy).rgb, which)) - a) / far_ * 0.9;
  }
  return 0.72 * (a - 0.5) + 0.62 * (dot(textureGrad(map, p * 3.17 + 0.37, dx * 3.17, dy * 3.17).rgb, which) - 0.5);
}
float vlH2(vec2 p) { vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
#ifndef VL_DAY
${ROW_WINDOW}
#endif
${TABLED}
float vlSq(float x) { return x * x; }                                  ${'' /* pow() of what may be under nought is no number at all on some cards */}
${'' /* How far out of an old olive's bark a rope stands, 0 in the cleft beside it. */}
float vlRope(vec2 w) { return abs(2.0 * (0.74 * vlN2(w * vec2(9.0, 1.1)) + 0.26 * vlN2(w * vec2(19.0, 2.7) + 7.0)) - 1.0); }
#ifdef VL_OF_WALL
${'' /* A round wall that is no drum: laid round it, or its courses jump sideways where it turns through 45 degrees. T is which way along is; centre is x, z and how far out */}
${'' /* its face is. Asked by the two finishes that such a wall has, and of all the town only near it: asked of every spot, it was 0.4 ms of a frame in the street. */}
void vlRound(vec3 q, vec3 wn, vec3 qx, vec3 qy, inout float along, inout vec2 u, inout vec2 ux, inout vec2 uy, inout vec3 T) {
  vec3 centre = vec3(46.5, 14.0, 9.0);                                 ${'' /* the odeon's back */}
  #ifdef VL_DAY
  if (q.x < 36.8) return;
  #else
  if (q.x < 0.0) { if (abs(q.x + 5.1) > 3.2 || abs(q.z - 82.8) > 3.2) return; centre = vec3(-5.1, 82.8, 2.5); }      ${'' /* the library's stair tower */}
  else if (q.x < 36.8) return;
  #endif
  vec2 o_ = q.xz - centre.xy; float out_ = length(o_); if (abs(out_ - centre.z) > 0.7) return;
  o_ /= out_; if (abs(dot(o_, normalize(wn.xz))) <= 0.9) return;
  along = atan(o_.y, o_.x) * centre.z; T = vec3(-o_.y, 0.0, o_.x); u = vec2(along, q.y); ux = vec2(dot(qx, T), qx.y); uy = vec2(dot(qy, T), qy.y);
}
#endif
float vlF2(vec2 p) { return 0.56 * vlN2(p) + 0.29 * vlN2(p * 2.13 + 7.1) + 0.15 * vlN2(p * 4.37 + 3.7); }
#ifdef VL_CUT
${'' /* A twig of paired leaves: p from its foot, dir the way it grows. Each side is one row of leaves, found from where a spot would meet the stem. x how much is covered, y how far along its leaf, z the leaf's own number. */}
vec3 vlTwig(vec2 p, vec2 dir, float long_, float rows_, float len, float half_, float turn_, float who, float px) {
  float al = dot(p, dir); float ac = p.x * dir.y - p.y * dir.x; float hand = step(0.0, ac); float out_ = abs(ac);
  if (al < -0.01 || al > long_ + len || out_ > len) return vec3(0.0);
  float stem = clamp((0.0045 * (1.0 - al / (long_ + len)) + 0.0012 - out_) / px + 0.5, 0.0, 1.0) * step(al, long_);
  float sn = sin(turn_); float root = al - out_ * cos(turn_) / sn; float id = floor(root * rows_ + 0.5 * hand); float h = vlH2(vec2(id + 7.0, hand + who * 50.0));
  if (id < 0.0 || root > long_) return vec3(stem, 0.0, 0.3);
  float l = len * (0.66 + 0.34 * h) * (1.0 - 0.45 * clamp(root / long_, 0.0, 1.0)); float u = out_ / sn / l;
  float off = abs(fract(root * rows_ + 0.5 * hand) - 0.5 - 0.30 * (h - 0.5)) / rows_ * sn;
  float c = u < 1.0 ? clamp((half_ * sin(3.1416 * pow(clamp(u, 0.001, 0.999), 0.8)) - off) / px + 0.5, 0.0, 1.0) : 0.0;
  return c > stem ? vec3(c, u, h) : vec3(stem, 0.0, 0.3);
}
#endif
${'' /* How sharply a surface turns there, in one over metres: over nought along an edge or a rim, under it in a hollow. */}
float vlBend(vec3 n, vec3 qx, vec3 qy) { return dot(dFdx(n), qx) / max(dot(qx, qx), 1e-9) + dot(dFdy(n), qy) / max(dot(qy, qy), 1e-9); }
${'' /* How tall a piece is that knows how far up itself a spot is, and how far the spot is from the nearest edge of the piece's box. */}
float vlTall(float y) { return clamp(length(vec2(dFdx(y), dFdy(y))) / max(length(vec2(dFdx(vVlSeed.y), dFdy(vVlSeed.y))), 1e-5), 0.02, 3.0); }
float vlArris(float y) {
  if (vVlOwn.z <= 0.0) return 1.0;
  vec3 e = vec3(vVlOwn.zw - abs(vVlOwn.xy), min(vVlSeed.y, 1.0 - vVlSeed.y) * vlTall(y));
  return max(e.x + e.y + e.z - max(e.x, max(e.y, e.z)) - min(e.x, min(e.y, e.z)), 0.0);
}
${'' /* Which way a turned piece looks there were it round and not of a dozen sides: out from its own axis, which way that lies in the world told by how */}
${'' /* the spot's place on the piece moves with its place in the world. One that lies, or has a handle, or is not round there, keeps the way it has. */}
vec3 vlTurned(vec3 n, vec3 qx, vec3 qy) {
  vec2 ox = dFdx(vVlOwn.xy); vec2 oy = dFdy(vVlOwn.xy); vec2 a = qx.xz; vec2 b = ox;
  if (dot(qy.xz, qy.xz) > dot(a, a)) { a = qy.xz; b = oy; }
  vec2 t = vec2(dot(a, b), a.x * b.y - a.y * b.x) / max(dot(a, a), 1e-12); float long_ = length(t); float flat_ = length(n.xz);
  if (vVlOwn.z <= 0.0 || abs(vVlOwn.z - vVlOwn.w) > 0.05 * vVlOwn.z || abs(long_ - 1.0) > 0.40 || flat_ < 0.12) return n;
  vec2 o = normalize(vVlOwn.xy + 1e-6); vec2 out_ = vec2(t.x * o.x + t.y * o.y, t.x * o.y - t.y * o.x) / long_; float with_ = dot(out_, n.xz) / flat_;
  float sure = smoothstep(0.40, 0.15, abs(long_ - 1.0)) * smoothstep(0.74, 0.92, abs(with_));      ${'' /* eased in: a jar that leans a little had one flat triangle on its shoulder among round ones */}
  return normalize(mix(n, vec3(out_.x * sign(with_) * flat_, n.y, out_.y * sign(with_) * flat_), sure));
}
${'' /* The porch's column nearest to a spot (plan.js COLUMNS): eight across the front, and four in each of the two rows behind. */}
vec2 vlShaft(vec2 p) {
  float i = clamp(floor((p.x + 10.8) / 3.0857 + 0.5), 0.0, 7.0); float z = p.y > 28.2 ? 30.0 : p.y > 24.6 ? 26.4 : 22.8;
  if (z < 29.0) i = i < 1.0 ? 0.0 : i < 3.5 ? 2.0 : i < 6.0 ? 5.0 : 7.0;
  return vec2(-10.8 + 3.0857 * i, z);
}
${'' /* How far gone the drum's stucco is, u along its wall and up it: brick shows past 0.69. */}
${'' /* Its relieving arches, of brick set on edge: over the tall windows, over the wreaths, and over each niche behind its gable (civic.py rotunda(), rotunda.py BAYS). How */}
${'' /* far a spot is from the middle of the nearest one's ring, and where it lies on it: turned with it, and its own number. */}
vec3 vlArch(vec2 u) {
  vec3 a = u.y > 9.3 ? vec3(0.0, 10.6, 1.67) : u.y > 5.1 ? vec3(3.063, 6.9, 1.97) : vec3(0.0, 2.36, 1.88); float each_ = u.y > 5.1 ? 6.1261 : 12.2522;
  float n = floor((u.x - a.x) / each_ + 0.5); vec2 d = vec2(u.x - a.x - n * each_, u.y - a.y); float l = length(d);
  return vec3(d.y < 0.0 ? 9.0 : l - a.z, atan(d.x, d.y) * a.z, n + a.y);
}
float vlGone(vec2 u, float up) {
  vec3 a = vlArch(u); float arch_ = smoothstep(0.62, 0.10, abs(a.x)) * (0.05 + 0.13 * vlH2(vec2(mod(a.z, 16.0), 7.0)));      ${'' /* the coat lets go first where a wall moves: over its openings */}
  return vlF2(u * vec2(0.16, 0.30) + 5.0) + 0.14 * (vlN2(u * 1.9) - 0.5) + 0.05 * (vlN2(u * 7.0) - 0.5) + 0.05 * smoothstep(3.0, 0.6, up) + arch_;
}
${'' /* Masonry: how far inside its stone a spot is, in metres, and the stone's own number. */}
vec2 vlCourse(vec2 u, float high, float wide, float skew) {
  float row = floor(u.y / high);
  float x = u.x / wide + 0.5 * mod(row, 2.0) + skew * vlH2(vec2(row, 3.0));
  vec2 f = vec2(fract(x) * wide, fract(u.y / high) * high);
  return vec2(min(min(f.x, wide - f.x), min(f.y, high - f.y)), vlH2(vec2(floor(x), row)));
}
${'' /* Masonry laid by hand: no course as high as the next nor any stone as long, now and then two thin ones where one would go, and their corners round. The stone's */}
${'' /* box, the half of it and its middle; its number comes back. loose: how far a bed or a joint strays, in courses; at nought it is vlCourse()'s even wall. */}
float vlLaid(vec2 u, float high, float wide, float loose, out vec2 mid_, out vec2 half_) {
  float r = floor(u.y / high); float a = loose * (vlH2(vec2(r, 5.0)) - 0.5); float b = loose * (vlH2(vec2(r + 1.0, 5.0)) - 0.5);
  float y = u.y / high - r;
  if (y < a) { r -= 1.0; b = a; a = loose * (vlH2(vec2(r, 5.0)) - 0.5); } else if (y > 1.0 + b) { r += 1.0; a = b; b = loose * (vlH2(vec2(r + 1.0, 5.0)) - 0.5); }
  vec2 bed = vec2(r + a, r + 1.0 + b) * high;
  float w = wide * (1.0 + 0.9 * loose * (vlH2(vec2(r, 9.0)) - 0.5)); float x = u.x / w + 7.0 * vlH2(vec2(r, 3.0)); float c = floor(x); x -= c;
  a = 1.2 * loose * (vlH2(vec2(c, r)) - 0.5); b = 1.2 * loose * (vlH2(vec2(c + 1.0, r)) - 0.5);
  if (x < a) { c -= 1.0; x += 1.0; b = a; a = 1.2 * loose * (vlH2(vec2(c, r)) - 0.5); } else if (x > 1.0 + b) { c += 1.0; x -= 1.0; a = b; b = 1.2 * loose * (vlH2(vec2(c + 1.0, r)) - 0.5); }
  float who = vlH2(vec2(c, r) + 31.0);
  if (loose > 0.0 && who > 0.80) { float cut = mix(bed.x, bed.y, 0.36 + 1.4 * (who - 0.80)); if (u.y < cut) bed.y = cut; else bed.x = cut; who = fract(who * 17.0 + step(cut, u.y) * 0.37); }
  half_ = 0.5 * vec2((1.0 + b - a) * w, bed.y - bed.x); mid_ = vec2(u.x + (0.5 * (1.0 + b + a) - x) * w, 0.5 * (bed.x + bed.y));
  return who;
}`;

// Where feet have worn the open earth by the wall and behind the rotunda: the west's ways (world-models/town/districts/west.py PATHS), as the nearest of their lengths.
const TRAILS = [
  [[-35.6, 11.5], [-31.5, 5.0], [-26.5, -3.5], [-21.5, -13.0], [-12.5, -18.9], [-2.0, -20.6], [7.0, -19.6], [15.0, -17.5], [21.5, -9.0], [26.0, 1.0]],
  [[0.6, -21.6], [4.0, -29.4], [6.4, -32.0]],
  [[-36.5, 35.8], [-41.2, 40.0], [-42.4, 66.0], [-41.4, 75.0], [-44.4, 95.0], [-42.0, 108.0], [-37.0, 124.0], [-30.0, 138.0], [-25.0, 148.4]],
].flatMap((way) => way.slice(1).map((b, i) => {
  const [a, d] = [way[i], [b[0] - way[i][0], b[1] - way[i][1]]];
  const n = (v) => v.toFixed(3);
  return `{ vec2 e_ = p_ - vec2(${n(a[0])}, ${n(a[1])}); const vec2 d_ = vec2(${n(d[0])}, ${n(d[1])}); path = min(path, length(e_ - d_ * clamp(dot(e_, d_) / ${n(d[0] ** 2 + d[1] ** 2)}, 0.0, 1.0)) - 0.35); }`;
})).join(' ');

export const SURFACE = `
{
  float kind = floor(vVl.z + 0.5); if (kind > ${SOWN}.0 - 0.5) kind -= ${SOWN}.0;
  float lies = max(kind - ${GRAINED}.0, 0.0); if (lies > 0.5) kind = ${FINISH.wood}.0;      ${'' /* which way a board's grain runs (batch.js): 0 not known, else x, y, z */}
  vec3 q = vVlPos;
  vec3 wn = normalize(vVlNormal);
  float px = length(fwidth(q));
  if (kind > 0.5) {
  bool side = abs(wn.y) < 0.7;
  float along = abs(wn.x) > abs(wn.z) ? q.z : q.x;
  vec2 u = side ? vec2(along, q.y) : q.xz;
  vec3 qx = dFdx(q); vec3 qy = dFdy(q);
  vec2 ux = side ? vec2(abs(wn.x) > abs(wn.z) ? qx.z : qx.x, qx.y) : qx.xz; vec2 uy = side ? vec2(abs(wn.x) > abs(wn.z) ? qy.z : qy.x, qy.y) : qy.xz;   ${'' /* never across a corner, where a map would blur */}
  float fine = 1.0 - smoothstep(0.002, 0.012, px);
  vlNear = 1.0 - smoothstep(0.010, 0.030, px);
  float mid = 1.0 - smoothstep(0.008, 0.05, px);
  float wide = 1.0 - smoothstep(0.05, 0.32, px);
  float up = q.y - (q.z < 31.3 ? 0.0 : -0.45);
  vec3 k = vec3(1.0);
  float hgt = 0.0; vec2 slope = vec2(0.0);                             ${'' /* a finish gives its height, or the height's slope from this pixel to the next */}
  float dirt = 0.0;                                                  ${'' /* how much of the street's dirt it takes at its foot */}
  float run = 0.0;                                                   ${'' /* and of the rain's, down its face */}

  if (${is('slab')}) {
    ${'' /* A slab is cut again into one to four stones, each its own tone, its edges worn round and its joint */}
    ${'' /* full of dirt; travertine's pits and bands; and over them all the piazza's stains. */}
    vec2 size = vVlOwn.zw * 2.0; vec2 at = vVlOwn.xy + vVlOwn.zw; float seed = vVlSeed.x;
    if (vVlOwn.z <= 0.0) { size = vec2(1.7, 1.15); vec2 c = u / size; c.x += 0.5 * mod(floor(c.y), 2.0); at = fract(c) * size; seed = vlH2(floor(c)); }
    float s1 = fract(seed * 17.31); float s2 = fract(seed * 91.7); float s3 = fract(seed * 47.9);
    bool rows_ = abs(q.x) < 26.8 && q.z > 32.9 && q.z < 151.6;                 ${'' /* the square and the street's footways: laid stone by stone (civic.py rows()) */}
    vec2 cut = vec2(size.x > 1.1 && s1 > 0.25 && !rows_ ? 0.34 + 0.32 * s2 : 2.0, size.y > 0.9 && s2 > 0.62 && !rows_ ? 0.38 + 0.24 * s1 : 2.0) * size;
    vec2 lo = step(cut, at) * cut; vec2 hi = mix(min(cut, size), size, step(cut, at));
    vec2 e = min(at - lo, hi - at);
    float n = vlH2(vec2(seed * 91.0 + step(cut.x, at.x), seed * 13.0 + step(cut.y, at.y) * 2.0));
    float worn = vlN2(q.xz * 7.0); float pitted = smoothstep(0.35, 0.95, fract(seed * 63.1));                 ${'' /* some stones are of the open bed and some of the close one */}
    float gape = 0.0035 * vlSq(vlH2(vec2(seed * 57.0 + step(cut.x, at.x), 4.0 + step(cut.y, at.y)))) - 0.003;                          ${'' /* some stones lie close and some have drawn apart */}
    float d = min(e.x, e.y) - gape * wide + (worn - 0.55) * 0.006 * mid + 0.006 * (vlN2(q.xz * 23.0) - 0.6) * mid;
    float corner = max(0.075 * n - e.x - e.y, 0.0) * step(0.72, fract(n * 7.7));
    d -= corner * 0.7 * mid;
    float joint = 1.0 - smoothstep(0.001, 0.0045 + 0.8 * px, d);
    joint = max(joint, 0.90 * (1.0 - smoothstep(0.002, 0.0045 + 0.8 * px, min(e.x, e.y)))) * min(1.0, 0.017 / px) * (1.0 - 0.9 * smoothstep(0.035, 0.11, px));      ${'' /* and never closes; from far off a pixel is mostly stone, and drawn whole the joints were a net over the square */}
    float bed = vlN2(q.xz * mix(vec2(1.3, 11.0), vec2(10.0, 1.5), step(0.5, n)) + n * 40.0);
    float stain = vlF2(q.xz * 0.42);
    ${'' /* most stones are of one bed and lie near each other in tone; one in twelve is another's */}
    float odd = step(0.90, fract(n * 23.7)); k *= 0.86 + 0.25 * n + odd * (0.34 * step(0.6, fract(n * 71.0)) - 0.22);
    vlTilt = (vec3(n, 0.5, fract(n * 13.7)) - 0.5) * 0.050;
    #ifdef VL_DAY
    k *= mix(vec3(1.10, 1.00, 0.85), vec3(0.99, 0.985, 0.94), fract(n * 5.3)) * 1.02;
    #else
    k *= mix(vec3(1.05, 0.99, 0.89), vec3(0.88, 0.96, 1.05), fract(n * 5.3));
    #endif
    vec2 lay = n > 0.5 ? u.yx : u; vec2 lx = n > 0.5 ? ux.yx : ux; vec2 ly = n > 0.5 ? uy.yx : uy;                  ${'' /* each stone from its own part of the bed */}
    ${'' /* Travertine: laid down in water, so it runs in long bands, and along the soft ones in rows of small open holes. */}
    vec2 t_ = lay + vec2(0.0, 0.10 * (vlN2(lay * vec2(1.1, 2.3) + n * 19.0) - 0.5));
    float grain = vlMap(vlMapA, VL_STONE, t_ / 0.85 + n * vec2(17.3, 9.1), lx / 0.85, ly / 0.85); vlRise += 0.005 * vlLast;
    float band_ = vlN2(t_ * vec2(0.8, 5.0) + n * 31.0); float line_ = vlN2(t_ * vec2(5.0, 29.0) + n * 53.0); float soft_ = smoothstep(0.52, 0.80, 0.7 * vlN2(t_ * vec2(1.3, 9.0) + n * 17.0) + 0.3 * vlN2(t_ * vec2(5.0, 13.0) + n * 3.0));
    k *= 1.0 + 0.80 * grain + 0.11 * (band_ - 0.5) * wide + 0.07 * (line_ - 0.5) * mid + 0.34 * (vlF2(q.xz * 1.7 + n * 23.0) - 0.5) * wide; k *= mix(vec3(1.0), vec3(1.02, 0.97, 0.89), smoothstep(0.46, 0.80, band_));
    float crack = abs(dot(at - size * 0.5, vec2(cos(n * 40.0), sin(n * 40.0))) + 0.10 * (vlN2(q.xz * 3.7) - 0.5) + 0.02 * vlN2(q.xz * 19.0));
    crack = (1.0 - smoothstep(0.0015, 0.004 + 0.7 * px, crack)) * step(0.90, fract(n * 11.3)) * mid;
    k *= 1.0 - 0.60 * crack;
    k *= mix(vec3(0.85, 0.83, 0.79), vec3(1.04), smoothstep(0.22, 0.66, stain));
    #ifdef VL_DAY
    k *= 1.0 - (0.10 + 0.14 * stain) * exp(-max(d, 0.0) * 60.0) * mid;
    #else
    k *= 1.0 - (0.12 + 0.16 * stain) * exp(-max(d, 0.0) * 50.0) * mid;
    #endif
    float foot = min(min(abs(q.x) > 27.4 ? 40.0 : 26.9 - abs(q.x), 40.0), q.z > 31.0 ? q.z - 32.3 : 40.0);          ${'' /* dirt gathers against the fronts and the steps */}
    k *= mix(vec3(1.0), vec3(0.62, 0.57, 0.50), 0.75 * (1.0 - smoothstep(0.0, 1.6, foot + 1.1 * (vlN2(q.xz * 1.4) - 0.5))));
    float polish = 0.0; float wet_ = 0.0;
    if (abs(q.x) < 27.2 && q.z > 32.0 && q.z < 80.0) {
      ${'' /* The piazza: polished where the ways cross it and round the fountain, dust blown against the fronts, and by each trade what it lets fall: */}
      ${'' /* soot and scale at the forge, ash and flour at the oven, wine by the tables, juice and trodden leaves under the stalls. */}
      vec2 c_ = q.xz - vec2(0.0, 55.0); float ways = max(exp(-vlSq(c_.x / 3.2)), max(exp(-vlSq((length(c_) - 7.4) / 2.6)), 0.6 * exp(-vlSq((abs(c_.x) - 20.6) / 1.7))));
      polish = smoothstep(0.22, 0.85, ways * (0.70 + 0.6 * stain)) * smoothstep(0.0, 0.02, d) * (1.0 - 0.5 * soft_) * (0.6 + 0.4 * n);
      k *= 1.0 + 0.10 * polish; k = mix(k, vec3(1.02, 0.94, 0.80) * (0.66 + 0.5 * worn), 0.55 * smoothstep(1.5, 0.1, foot + 0.9 * (bed - 0.4)) * mix(0.6, 1.0, joint));
      ${'' /* A cart's two tracks, from the street to the bakery and the forge: ground pale by the tyres, black where they grind the dirt in, and gone where the stone was new. */}
      float gone_ = smoothstep(0.30, 0.55, vlF2(q.xz * 0.6 + 31.0)); vec2 a_ = q.xz - vec2(19.0, 85.0); vec2 b_ = q.xz - vec2(-15.0, 83.0);
      float track = min(q.x > -1.0 && q.x < 19.0 ? abs(length(a_) - 19.0) : 9.0, q.x > 19.0 ? 9.0 : q.x < 1.0 && q.x > -15.0 ? abs(length(b_) - 15.0) : 9.0);
      if (track < 1.6) {
        float rut = abs(track - 0.71) + 0.05 * (vlN2(q.xz * 1.1) - 0.5);
        k *= 1.0 + 0.10 * exp(-vlSq(rut / 0.070)) * gone_; k *= 1.0 - (0.16 * exp(-vlSq((rut - 0.13) / 0.065)) + 0.09 * exp(-vlSq(rut / 0.34))) * gone_ * (0.55 + 0.45 * worn);
        hgt -= 0.002 * exp(-vlSq(rut / 0.06)) * gone_;
      }
      ${'' /* Water about the fountain: slopped over its steps, and carried off in pails toward the ovens and the forge. */}
      float r0_ = length(c_); if (r0_ < 12.0) {
        float slop = vlF2(q.xz * 0.95 + 3.0) - 0.5; float drip = smoothstep(0.66, 0.74, vlN2(q.xz * 2.3 + 8.0)) * exp(-vlSq((dot(c_, vec2(-0.45, 0.89)) + 0.8 * sin(r0_ * 0.7)) / 0.55)) * step(0.0, c_.x);
        wet_ = clamp(smoothstep(6.9, 5.9, r0_ + 5.6 * slop) + 0.9 * drip * smoothstep(12.0, 9.0, r0_), 0.0, 1.0) * (1.0 - 0.6 * joint);
      }
      if (px < 0.10 && abs(q.x) > 11.0) {
        float r_ = 0.9 * (vlN2(q.xz * 1.7 + 50.0) - 0.5) + 0.35 * (worn - 0.5);
        float soot = 1.0 - smoothstep(0.9, 3.0, distance(q.xz, vec2(24.3, 49.4)) + r_); float ash_ = 1.0 - smoothstep(0.7, 2.5, distance(q.xz, vec2(23.4, 67.2)) + r_); float flour = 1.0 - smoothstep(0.4, 1.6, distance(q.xz, vec2(22.4, 69.4)) + r_);
        float wine = 1.0 - smoothstep(0.6, 1.5, min(distance(q.xz, vec2(-23.4, 47.5)), distance(q.xz, vec2(-23.7, 60.6))) + 1.4 * r_); float juice = 1.0 - smoothstep(0.7, 2.1, min(min(distance(q.xz, vec2(-14.8, 45.0)), distance(q.xz, vec2(-14.1, 64.9))), distance(q.xz, vec2(14.1, 65.9))) + 1.2 * r_);
        if (soot + ash_ + flour + wine + juice > 0.0) {
          float blot = vlF2(q.xz * 3.1 + 14.0);
          k *= mix(vec3(1.0), vec3(0.30, 0.28, 0.27), 0.80 * soot * (0.55 + 0.45 * worn)) * mix(vec3(1.0), vec3(0.52, 0.48, 0.45), 0.7 * ash_);
          k *= mix(vec3(1.0), vec3(0.62, 0.40, 0.38), 0.60 * wine * smoothstep(0.42, 0.56, blot)) * mix(vec3(1.0), vec3(0.60, 0.52, 0.38), 0.65 * juice * smoothstep(0.38, 0.58, blot));
          k = mix(k, vec3(1.55, 1.50, 1.42), 0.50 * flour * smoothstep(0.38, 0.72, vlF2(q.xz * 5.0 + 70.0)));
          polish *= 1.0 - 0.8 * max(soot, max(ash_, flour));
        }
      }
    }
    if (q.z > 91.0 && q.z < 151.0 && abs(q.x) < 4.4) {
      ${'' /* The street's footways: dust and damp along the housefronts, a track worn pale down the middle, and by each trade what it lets fall: */}
      ${'' /* flour at the baker's, wine by the eating house, juice under the fruiterer's awning, dye by the draper's. */}
      float wall_ = 4.3 - abs(q.x) + 0.35 * (vlN2(q.xz * 1.9) - 0.5) + 0.10 * (worn - 0.5);
      k *= mix(vec3(0.50, 0.46, 0.41), vec3(1.0), smoothstep(0.02, 0.50, wall_));
      float walked = exp(-vlSq((abs(q.x) - 3.05) / 0.42)) * smoothstep(0.25, 0.75, 0.55 * stain + 0.45 * vlN2(vec2(q.z * 0.8, sign(q.x) * 4.0)));
      polish = 0.85 * walked * smoothstep(0.0, 0.05, d) * (0.6 + 0.4 * n);
      k *= 1.0 + 0.16 * walked;
      if (px < 0.10) {
        float r_ = 0.9 * (vlN2(q.xz * 1.7 + 50.0) - 0.5) + 0.35 * (worn - 0.5); float blot = vlF2(q.xz * 3.1 + 14.0); float w_ = q.x < 0.0 ? 1.0 : 0.0;
        float flour = w_ * (1.0 - smoothstep(0.4, 1.7, distance(q.xz, vec2(-3.8, 118.0)) + r_)); float wine = w_ * (1.0 - smoothstep(0.6, 1.9, distance(q.xz, vec2(-3.5, 130.6)) + 1.3 * r_));
        float juice = (1.0 - w_) * (1.0 - smoothstep(0.7, 2.3, distance(q.xz * vec2(1.0, 0.55), vec2(3.4, 59.7)) + 1.2 * r_)); float dye = w_ * (1.0 - smoothstep(0.3, 1.3, distance(q.xz, vec2(-3.1, 134.4)) + 1.2 * r_));
        k = mix(k, vec3(1.55, 1.50, 1.42), 0.48 * flour * smoothstep(0.38, 0.72, vlF2(q.xz * 5.0 + 70.0)));
        k *= mix(vec3(1.0), vec3(0.62, 0.40, 0.38), 0.65 * wine * smoothstep(0.42, 0.56, blot)) * mix(vec3(1.0), vec3(0.60, 0.50, 0.36), 0.70 * juice * smoothstep(0.36, 0.56, blot)) * mix(vec3(1.0), vec3(0.50, 0.55, 0.80), 0.55 * dye * smoothstep(0.44, 0.58, blot));
      }
    }
    float chip = smoothstep(0.80, 0.90, vlN2(q.xz * 5.1 + 31.0)) * mid;
    k *= 1.0 - 0.14 * chip;
    float pocks = max(smoothstep(0.66, 0.94, vlN2(t_ * vec2(74.0, 139.0) + n * 9.0)) * (0.20 + 0.50 * soft_ + 0.45 * pitted), smoothstep(0.80 - 0.08 * pitted, 1.02 - 0.08 * pitted, 0.8 * vlN2(t_ * vec2(25.0, 43.0) + n * 5.0) + 0.2 * vlN2(t_ * vec2(97.0, 121.0))) * min(1.0, 0.25 + soft_ + 0.6 * pitted)) * mix(0.4, 1.0, fine);
    k *= 1.0 - 0.56 * pocks * mid - 0.05 * soft_ * wide; pocks *= mid;
    k *= 1.0 - 0.13 * smoothstep(0.55, 0.80, vlF2(q.xz * 1.9 + 21.0)) * wide;                                      ${'' /* tread and spill */}
    #ifdef VL_DAY
    const vec3 deep0_ = vec3(0.17, 0.15, 0.13); const vec3 deep1_ = vec3(0.34, 0.30, 0.25);
    #else
    const vec3 deep0_ = vec3(0.17, 0.16, 0.14); const vec3 deep1_ = vec3(0.42, 0.39, 0.33);
    #endif
    k = mix(k, mix(deep0_, deep1_, smoothstep(0.35, 0.75, vlN2(q.xz * 2.7))) * (1.0 + 1.6 * vlMap(vlMapB, VL_GROUND, u / 0.6, ux / 0.6, uy / 0.6)), joint * 0.92);
    float weed = smoothstep(0.56, 0.70, vlF2(q.xz * 0.33 + 60.0)) * smoothstep(0.30, 0.75, 0.55 * vlN2(q.xz * 7.0) + 0.45 * vlN2(q.xz * 31.0 + 5.0)) * (1.0 - smoothstep(0.0, 0.020 + px, d + 0.016 * vlN2(q.xz * 47.0))) * min(1.0, 0.018 / px);                      ${'' /* moss along the joints, where fewer walk */}
    diffuseColor.rgb = mix(diffuseColor.rgb, vlMoss * vec3(0.44, 0.50, 0.34), 0.70 * weed); k = mix(k, vec3(0.75 + 0.5 * vlN2(q.xz * 60.0)), 0.75 * weed);
    hgt += 0.007 * smoothstep(-0.002 - px, 0.014 + 2.0 * px, d) + 0.006 * smoothstep(0.0, 0.07, d) - 0.003 * chip - 0.004 * crack - 0.0025 * pocks;
    float trod = smoothstep(0.01, 0.42, vlTrodden(q.xz)); k *= 1.0 - 0.66 * trod;      ${'' /* the dark under whatever stands here, and the line round it */}
    vlGloss = -0.14 * smoothstep(0.4, 0.8, stain) * (1.0 - joint) - 0.34 * polish;
    #ifdef VL_DAY
    k *= 1.0 - 0.58 * wet_; vlGloss -= 0.52 * wet_;
    vlMirror = max(0.42 * polish * (1.0 - joint), 0.80 * wet_); vlRipple = vec3(worn - 0.5, 0.0, bed - 0.5) * 0.06 * (1.0 - 0.8 * wet_);      ${'' /* looked along, what feet have polished shows the sky */}
    #else
    float pool = smoothstep(0.50, 0.63, vlF2(q.xz * 0.27 + 11.0) - 0.045 * n - 0.03 * worn);
    float film = 0.44 + 0.50 * pool;
    vlMirror = film * (1.0 - 0.85 * trod) * (1.0 - 0.95 * joint * (1.0 - 0.25 * pool)) * (wn.y > 0.7 ? 1.0 : 0.0) * smoothstep(0.35, 0.7, vVl.w / 255.0);
    vlGloss = mix(vlGloss, -0.62, vlMirror);
    hgt *= 0.0; vlRise *= 1.0 - smoothstep(0.0, 0.5, vlMirror);          ${'' /* under water: a joint is its colour, or a lamp's glint weaves on it */}
    k *= mix(1.0, 0.52, vlMirror);
    vlTilt *= 1.25 - 0.45 * pool;                                          ${'' /* each stone lies a little its own way, and breaks off what the next one shows */}
    vlRipple = vec3(vlN2(q.xz * 3.1) - 0.5, 0.0, vlN2(q.xz * 3.1 + 19.0) - 0.5) * mix(0.060, 0.022, pool);
    #endif
  } else if (${is('plaster', 'dado', 'infill', 'fresco')}) {
    if (${is('infill')} && side) { vec3 T_ = vec3(0.0); vlRound(q, wn, qx, qy, along, u, ux, uy, T_); }
    ${'' /* Limewash over a trowelled wall: clouds, the trowel's undulation, rain below sills and courses, damp at */}
    ${'' /* the foot, and here and there the coat gone from the brick under it (Pompeii, Ostia). */}
    ${'' /* Which house it is (world-models/town/layout.py HOUSES): 1 to 4 the street's, 5 the library, 6 the taverns' row, 7 forge, 8 counting house, 9 bakery. */}
    float house_ = q.z > 94.0 ? (q.x < -3.0 ? (q.z < 120.0 ? 1.0 : 2.0) : q.x > 3.0 && q.z < 117.0 ? 3.0 : q.x > 3.0 && q.z > 138.0 ? 4.0 : 0.0) : q.z > 79.4 ? 5.0 : q.z < 36.0 ? 0.0 : q.x < 0.0 ? 6.0 : q.z < 51.4 ? 7.0 : q.z < 65.2 ? 8.0 : 9.0;
    vec2 own_ = vec2(house_ * 17.3 + (abs(q.x) > 38.0 ? 61.0 : 0.0), house_ * 5.7);          ${'' /* no two houses are worn in the same places */}
    float cloud = vlF2(u * 0.55 + own_ + 3.0);
    float trowel = vlN2(u * vec2(2.6, 4.1));
    k *= mix(vec3(0.86, 0.84, 0.81), vec3(1.07, 1.06, 1.04), smoothstep(0.25, 0.72, cloud));
    float coat = vlMap(vlMapA, VL_PLASTER, u / 1.9, ux / 1.9, uy / 1.9); vlRise += 0.0065 * vlLast;
    k *= 1.0 + 0.40 * coat;
    hgt = 0.005 * trowel;
    if (${is('plaster')} && side) {
      ${'' /* Limewash lies in coats, and the sun and the rain take the last one first: bleached and chalky under the eaves, an older and paler coat come through in patches. */}
      float lum_ = dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1)); vec3 chalk_ = lum_ * vec3(1.20, 1.13, 1.02);
      float old_ = vlF2(u * vec2(0.42, 0.60) + own_ + 77.0) + 0.10 * (vlN2(u * 4.3 + own_) - 0.5) + 0.05 * (vlN2(u * 17.0) - 0.5) * mid;
      float shows_ = smoothstep(0.592, 0.622 + 0.4 * px, old_); float high_ = smoothstep(4.3, 7.6, up + 1.3 * (cloud - 0.5));
      diffuseColor.rgb = mix(diffuseColor.rgb, chalk_, 0.04 + 0.34 * shows_ + 0.26 * high_); k *= 1.0 + 0.10 * shows_ + 0.14 * high_; k *= 1.0 - 0.13 * exp(-abs(old_ - 0.604) / (0.006 + 0.3 * px)) * mid;
      k *= 1.0 - 0.10 * smoothstep(0.55, 0.85, vlN2(vec2(along * 7.0, up * 0.35) + own_)) * wide;           ${'' /* and it runs */}
    }
    if (${is('fresco')} && side) {
      ${'' /* Paint brushed on the wall (world-models/town/polish/fresco.py): the lime comes through between the hairs of the brush, more where the rain and the sun reach it, and it has rubbed off in specks. */}
      float hair_ = vlN2(u * vec2(97.0, 11.0) + 3.0); float thin_ = cloud + 0.16 * (trowel - 0.5);
      float lime_ = max(clamp(0.10 + 0.34 * smoothstep(0.46, 0.72, thin_) + 0.42 * (hair_ - 0.5) * fine, 0.0, 0.72), 0.50 * smoothstep(0.90, 1.00, vlN2(u * 71.0) + 0.80 * (thin_ - 0.5)) * mid);
      ${'' /* And it is lost from stone and plaster in few patches, large and small, joined, with a broken edge: along the foot, where the wet gets behind it, and where a */}
      ${'' /* crack has let it in; whole between them. The stage's columns stand on its floor (odeon.py, SH), the garden's painted foot on a kerb. */}
      lime_ *= mix(0.22, 1.0, smoothstep(0.03, 0.12, dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1))));      ${'' /* on black a veil of lime is grey dirt: it was brushed on thicker */}
      float base_ = up - (q.x > 29.5 && q.z < 31.3 ? (up > 0.60 ? 0.88 : -0.28) : q.x > 5.0 && q.z > 118.0 && q.z < 138.0 ? 0.30 : 0.10);
      float torn_ = 0.58 * vlN2(u * vec2(2.3, 3.1) + 31.0) + 0.27 * vlN2(u * vec2(7.9, 9.1) + 13.0) + 0.10 * vlN2(u * 23.0) + 0.05 * vlN2(u * 67.0);
      torn_ += 0.15 * exp(-max(base_, 0.0) / 0.13) - 0.05 * smoothstep(0.2, 0.9, base_); float crack_ = abs(vlF2(u * vec2(1.1, 0.8) + 0.10 * vlN2(u * 7.0) + 61.0) - 0.5); torn_ += 0.07 * (1.0 - smoothstep(0.0, 0.05, crack_));
      if (q.x > 29.5 && q.z < 31.3 && up < 0.60) torn_ -= 0.30 * smoothstep(0.03, 0.15, base_);      ${'' /* round the faces in the stage's niches it is whole */}
      float off_ = smoothstep(0.700, 0.706 + 1.5 * px, torn_) * wide; lime_ = max(lime_, 0.92 * off_); hgt -= 0.0010 * off_; k *= 1.0 - 0.25 * smoothstep(0.685, 0.700, torn_) * (1.0 - off_) * mid;
      diffuseColor.rgb = mix(diffuseColor.rgb, vlStucco * vec3(0.86, 0.80, 0.70), lime_); k *= 1.0 + 0.16 * (hair_ - 0.5) * fine;
    }
    if (${is('infill')} && side) {
      ${'' /* The panels between the timbers: pale, but damp has drawn its edges on them, rust and soot have run down, and each has cracked from its corners. */}
      float damp_ = vlF2(u * vec2(1.1, 1.5) + 31.0); float edge_ = exp(-abs(damp_ - 0.56) / 0.012);
      k *= mix(vec3(1.0), vec3(0.80, 0.76, 0.70), 0.62 * smoothstep(0.52, 0.62, damp_)) * (1.0 - 0.13 * edge_ * mid);
      k *= mix(vec3(1.0), vec3(0.70, 0.64, 0.58), 0.55 * smoothstep(0.60, 0.84, vlN2(vec2(along * 8.0, up * 0.45 + 3.0))) * wide);
      float net_ = abs(vlF2(u * vec2(1.3, 1.0) + 0.18 * vlN2(u * 9.0) + 55.0) - 0.5); k *= 1.0 - 0.50 * (1.0 - smoothstep(0.0012, 0.0038 + 0.7 * px, net_)) * smoothstep(0.42, 0.62, vlN2(u * 0.8 + 13.0)) * mid;
    }
    dirt = 0.85; run = 1.0;
    if (${is('dado')}) {
      ${'' /* The painted dado: panels between cream lines, rubbed by a street of shoulders. */}
      float bay = abs(fract(along / 1.55) - 0.5) * 1.55;
      float top = 0.85 - up;
      float line = max(1.0 - smoothstep(0.012, 0.014 + px, abs(bay - 0.70)), (1.0 - smoothstep(0.012, 0.014 + px, abs(top - 0.08))) * step(bay, 0.70));
      ${'' /* Red is the town's, but the forge and the gate's house have soot black, the second house on the street ochre, and the crier's has lost nearly all of its own. */}
      #ifdef VL_DAY
      const vec3 ochre_ = vec3(1.64, 3.12, 1.57); const vec3 soot_ = vec3(0.21, 0.58, 0.80); const vec3 bare_ = vec3(2.09, 6.49, 7.67);
      #else
      const vec3 ochre_ = vec3(1.41, 2.98, 1.56); const vec3 soot_ = vec3(0.34, 0.80, 0.86); const vec3 bare_ = vec3(1.41, 3.71, 3.66);
      #endif
      bool band_ = up < 1.4 && house_ > 0.5; vec3 paint_ = band_ && house_ == 2.0 ? ochre_ : band_ && (house_ == 4.0 || house_ == 7.0) ? soot_ : vec3(1.0);
      float worn_ = vlF2(u * vec2(1.6, 2.6) + own_ + 9.0); float rain_ = vlN2(vec2(along * 11.0, up * 0.9) + own_) * 0.6 + vlN2(vec2(along * 31.0, up * 1.7)) * 0.4;
      float hip_ = exp(-vlSq((up - 0.86) / 0.17)) * smoothstep(0.30, 0.62, vlN2(vec2(along * 0.9, 5.0) + own_));
      float rub = clamp(0.16 + 0.55 * smoothstep(0.38, 0.74, worn_) + 0.30 * (rain_ - 0.42) * wide + 0.34 * hip_ * (0.5 + rain_), 0.0, 0.86);
      ${'' /* close to, it has gone in chips and scratches, most where it is already thin */}
      float chips_ = smoothstep(0.76, 0.84, 0.62 * vlN2(u * vec2(33.0, 27.0) + own_) + 0.38 * vlN2(u * vec2(83.0, 71.0)) + 0.62 * (rub - 0.52) + 0.30 * (vlN2(u * 2.3 + own_) - 0.5)); float nick_ = smoothstep(0.80, 0.86, vlN2(vec2(along * 6.0 + up * 3.0, up * 118.0))) * hip_; rub = min(1.0, max(rub, 1.25 * max(chips_, 0.7 * nick_) * mid));
      float lost_ = vlF2(vec2(along * 0.31, up * 0.75) + own_ + 23.0) + 0.09 * (vlN2(u * 6.0) - 0.5) + 0.05 * (vlN2(u * 21.0) - 0.5) * mid + (house_ == 3.0 ? 0.20 : 0.0) + (abs(q.x) > 38.0 ? 0.10 : 0.0);
      float gone_ = band_ ? smoothstep(0.632, 0.654 + 0.4 * px, lost_) : 0.0;                 ${'' /* and in stretches there is none */}
      if (band_ && paint_ == vec3(1.0)) paint_ = vec3(1.10, 0.86, 0.82);                 ${'' /* red is the town's mark: whole where no shoulder has been */}
      k *= mix(mix(paint_, bare_ * 0.86, 0.62 * rub * mix(0.35, 1.0, smoothstep(0.18, 0.52, rub)) + 0.16 * smoothstep(0.86, 1.0, rub)), bare_ * (0.80 + 0.22 * rain_), 0.93 * gone_) * (1.0 - 0.16 * exp(-abs(lost_ - 0.638) / 0.006) * mid * step(0.5, house_));
      k = mix(k, bare_ * 0.92, line * (1.0 - gone_) * smoothstep(0.62, 0.40, worn_) * wide * 0.72);
      k *= bay > 0.70 ? mix(0.76, 1.0, max(gone_, rub)) : 1.0;
      k *= mix(vec3(0.52, 0.48, 0.44), vec3(1.0), smoothstep(0.30, 0.66, up + 0.30 * (worn_ - 0.5) + 0.10 * (rain_ - 0.5)));      ${'' /* splashed and damp at the foot */}
    }
    float round_ = length(q.xz); float bay_ = atan(q.x, q.z) * 57.2958; bool field_ = side && q.z < 15.0 && round_ > 15.0 && round_ < 17.5 && abs(fract(bay_ / 45.0 + 0.5) - 0.5) > 0.14;
    if (field_) {
      ${'' /* The painted fields on the Workshop's drum, each as old as it is: one bleached, one gone chalky, the lime come through where the rain runs. */}
      float s = vlH2(vec2(floor(bay_ / 22.5) + 40.0, 9.0)); vec2 w = vec2(bay_ * 0.2723, q.y); float lum = dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1));
      float rub = 0.08 + 0.20 * s + 0.34 * smoothstep(0.50, 0.66, vlF2(w * vec2(2.6, 1.7) + s * 40.0)) * smoothstep(0.30, 0.60, vlN2(w * 13.0 + 3.0) + 0.3 * vlN2(w * 41.0)); k = vec3(0.86 + 0.26 * cloud) * (1.0 + 0.50 * coat);
      diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(lum) * vec3(1.30, 1.16, 1.0), vlStucco * vec3(0.80, 0.74, 0.66), 0.55), rub); k *= mix(vec3(0.90, 0.88, 0.92), vec3(1.10, 1.08, 1.00), fract(s * 7.3));
      k *= mix(vec3(1.0), vec3(0.66, 0.62, 0.57), 0.8 * smoothstep(0.52, 0.78, vlN2(vec2(w.x * 7.0, w.y * 0.5 + s * 9.0))));
    }
    if (!${is('infill')} && side) {
      ${'' /* Where the coat has let go. It does so in plates that crack off along straight lines, first the finish and then, further in, the */}
      ${'' /* rough coat under it: so the edge is worked out by the plate (a cell of a broken grid) and not by the spot. */}
      float foot_ = -0.6 * smoothstep(0.06, 0.20, px) + (${is('fresco')} ? 0.0 : 0.35) * (1.0 - smoothstep(0.0, 1.1, up)) + 0.17 * fract(house_ * 0.37 + 0.6) * max(1.0 - abs(up - 3.95 + 1.6 * fract(house_ * 0.71)) / 0.9, 0.0) + 0.27 * fract(house_ * 0.61 + 0.35) * smoothstep(6.0, 7.6, up) - 0.078;
      float rough = vlF2(u * vec2(0.46, 0.66) + own_ + 41.0) + 0.13 * (vlN2(u * 5.0) - 0.5) + foot_;
      if (rough > 0.55) {
        vec2 c = u * vec2(4.1, 5.0) + 1.10 * (vec2(vlN2(u * 2.7), vlN2(u * 2.7 + 19.0)) - 0.5) + 0.34 * (vec2(vlN2(u * 11.0), vlN2(u * 11.0 + 19.0)) - 0.5); vec2 i = floor(c); vec2 f = fract(c);
        float n1 = 9.0; float n2 = 9.0; vec2 who = vec2(0.0);
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
          vec2 g = vec2(float(x), float(y)); vec2 o = g + 0.10 + 0.80 * vec2(vlH2(i + g), vlH2(i + g + 41.0)) - f;
          float d = dot(o, o);
          if (d < n1) { n2 = n1; n1 = d; who = i + g; } else if (d < n2) n2 = d;
        }
        float crackle = sqrt(n2) - sqrt(n1);                             ${'' /* nought along a plate's edge */}
        vec2 mid2 = (who + 0.5) / vec2(4.1, 5.0);
        float plate = vlF2(mid2 * vec2(0.46, 0.66) + own_ + 41.0) + 0.13 * (vlN2(mid2 * 5.0) - 0.5) + foot_ + 0.075 * (vlH2(who + 3.0) - 0.5);
        float bite = (0.026 * (vlN2(u * 23.0) - 0.5) + 0.020 * (vlN2(u * 61.0) - 0.5) * fine) * mix(0.25, 1.0, mid);      ${'' /* crumbled along the break */}
        float gone = mix(plate, rough + 0.034 * (vlN2(u * 17.0) - 0.5) * mix(0.3, 1.0, mid), 0.55) + 1.2 * bite;
        float off = smoothstep(0.722, 0.722 + 0.006 + 0.10 * px, gone);                          ${'' /* the finish coat */}
        float bare = smoothstep(0.772, 0.772 + 0.008 + 0.10 * px, gone + 0.05 * (vlN2(u * 9.0 + 5.0) - 0.5));       ${'' /* and all of it */}
        float hair = (1.0 - smoothstep(0.010, 0.034 + 5.0 * px, crackle)) * smoothstep(0.640, 0.715, gone) * smoothstep(0.52, 0.66, vlN2(u * 1.9 + 77.0)) * (1.0 - off) * mid;      ${'' /* here and there a crack runs on into what still holds */}
        vec2 b = vlCourse(u, 0.085, 0.30, 0.3);
        float mortar = 1.0 - smoothstep(0.004, 0.011 + px, b.x + 0.004 * (vlN2(u * 31.0) - 0.5)); vec2 lit_ = normalize(vec2(abs(wn.x) > abs(wn.z) ? vlSunDir.z : vlSunDir.x, max(vlSunDir.y, 0.35)) + 1e-4);
        float over_ = vlF2((u + 0.10 * lit_) * vec2(0.46, 0.66) + own_ + 41.0) - vlF2(u * vec2(0.46, 0.66) + own_ + 41.0);      ${'' /* whether the coat still stands on the side the light comes from */}
        float rock_ = vlMap(vlMapB, VL_ROCK, u / 0.7, ux / 0.7, uy / 0.7);
        vec3 body = mix(vlBrick, vec3(dot(vlBrick, vec3(0.4, 0.5, 0.1))) * vec3(1.30, 1.05, 0.82), 0.45) * (0.62 + 0.75 * b.y) * (1.0 + 1.2 * rock_);
        float lum = dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1));
        body = mix(body, vlBrick * vec3(0.62, 0.68, 0.74) * 0.55, 0.86 * mortar * wide) * clamp(0.45 + lum, 0.4, 1.0);
        #ifdef VL_DAY
        const vec3 lime_ = vec3(2.15, 1.88, 1.50);
        #else
        const vec3 lime_ = vec3(1.32, 1.20, 1.38);
        #endif
        vec3 under = vec3(dot(vlBrick, vec3(0.45, 0.45, 0.1))) * lime_ * clamp(0.40 + lum, 0.4, 1.0) * (0.84 + 0.30 * vlN2(u * 3.7 + 2.0)) * (1.0 + 0.9 * rock_);      ${'' /* sand and lime, scored to hold the next */}
        diffuseColor.rgb = mix(diffuseColor.rgb, mix(under, body, bare), off);
        float lipped = smoothstep(0.700, 0.722, gone) * (1.0 - off);
        #ifdef VL_DAY
        const float deep_ = 0.36;
        #else
        const float deep_ = 0.58;                                      ${'' /* many lamps and a wide sky: no edge throws one black shade */}
        #endif
        float cast_ = clamp(0.015 - 1.2 * over_, 0.003, 0.044); float below = smoothstep(0.722 + cast_, 0.724 + 0.55 * cast_, gone) * off;              ${'' /* the shade the broken edge throws in */}
        k = mix(k, vec3(mix(1.0, deep_, below * mix(0.45, 1.0, mid) * wide)) * mix(1.0, 0.62, smoothstep(0.772 + 0.8 * cast_, 0.774, gone) * bare), off); k *= mix(vec3(1.0), mix(vec3(0.90), vec3(1.42, 1.42, 1.40), smoothstep(-0.012, 0.016, over_)), lipped * mid) * (1.0 - 0.50 * hair);
        hgt = mix(hgt + 0.032 - 0.006 * hair, mix(0.011 + 0.004 * vlN2(u * 31.0), 0.012 * smoothstep(0.0, 0.014, b.x) - 0.004, bare), off);
      } else hgt += 0.032;
    }
  } else if (${is('ashlar')}) {
    ${'' /* Big stones laid by hand and rained on for eighty years: the town wall, the aqueduct, the odeon, the gate. No two courses are as high; a stone has a round */}
    ${'' /* edge, a face that leans a little its own way and a tone of its own; one here and there was put back in other stone or in brick. Water comes down from the */}
    ${'' /* ledges: black where it runs, white where it seeps, and moss where it stays. The Workshop's own walls, by the door, are kept: even, and swept. */}
    float wild = abs(q.x) < 18.0 && q.z > -20.0 && q.z < 31.6 ? 0.0 : 1.0;
    bool duct = abs(q.x - 57.4) < 1.75; vec2 c = q.xz - vec2(46.5, 14.0); float rr = length(c); bool bowl = rr < 10.0 && q.y < 3.2;
    bool rim = !duct && (q.x < -60.8 || q.z < -32.6 || q.z > 150.6);
    vec3 T = !side || abs(wn.x) <= abs(wn.z) ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 0.0, 1.0); if (side) vlRound(q, wn, qx, qy, along, u, ux, uy, T);
    vec3 up_ = side ? vec3(0.0, 1.0, 0.0) : vec3(0.0, 0.0, 1.0);
    vec2 m = vec2(0.0); vec2 h = vec2(9.0); float who = 0.5; float d = 9.0; vec2 g = vec2(0.0); vec2 p = vec2(0.0);
    bool one = vVlOwn.z > 0.0 && abs(vVlOwn.z - 0.5) > 0.0006 && max(vVlOwn.z, vVlOwn.w) < 1.3 && vlTall(q.y) < 1.4;      ${'' /* a half of 0.5 is what a shape over two metres is given (bundle.js), whatever its size */}
    bool ring = false;
    vec2 at = vec2(q.z + 34.0 - 6.2 * floor((q.z + 34.0) / 6.2) - 3.1, q.y - 6.15); float far_ = length(at);
    float rough_ = 0.014 * (vlN2(u * 9.0) - 0.45) + 0.034 * smoothstep(0.70, 0.95, 0.75 * vlN2(u * 3.7 + 5.0) + 0.25 * vlN2(u * 15.0));      ${'' /* knocked along its edges, and a corner off here and there */}
    float pier = floor((q.z + 34.0) / 6.2 + 0.5); float off_ = q.z + 34.0 - 6.2 * pier;
    if (duct && side && q.y > 0.17 && q.y < 9.20 && abs(off_) < 0.37 && abs(q.x - 57.4) > (abs(wn.z) > 0.5 ? 1.11 : 1.20) && !(q.y > 5.79 && q.y < 6.16)) {      ${'' /* the strip up each pier: stones of its own, each as wide as it is, that go round its corners */}
      one = false; vec2 w = vec2(500.0, q.y + 40.0 + 0.37 * pier); who = vlLaid(w, 0.62, 1000.0, 0.62, m, h); who = fract(who + 0.37 * pier); p = vec2(abs(wn.z) > 0.5 ? 0.0 : off_, w.y - m.y); h.x = abs(wn.z) > 0.5 ? 9.0 : 0.36;
    } else if (duct && at.y > -0.02 && far_ < 2.83) {                       ${'' /* the ring round each of the aqueduct's arches: fifteen stones, no two as wide, and under the arch two to its depth */}
      ring = true; one = false; float turn_ = (atan(at.x, at.y) / 3.14159 + 0.5) * 15.0; float n = floor(turn_); float own_ = floor((q.z + 34.0) / 6.2) * 17.0;
      float a = n > 0.0 ? 0.34 * (vlH2(vec2(n, own_)) - 0.5) : 0.0; float b = n < 14.0 ? 0.34 * (vlH2(vec2(n + 1.0, own_)) - 0.5) : 0.0; float x = turn_ - n;
      if (x < a) { n -= 1.0; x += 1.0; b = a; a = n > 0.0 ? 0.34 * (vlH2(vec2(n, own_)) - 0.5) : 0.0; } else if (x > 1.0 + b) { n += 1.0; x -= 1.0; a = b; b = n < 14.0 ? 0.34 * (vlH2(vec2(n + 1.0, own_)) - 0.5) : 0.0; }
      who = vlH2(vec2(n, own_ + 3.0)); float arc = 0.2094 * far_; vec2 way = at / max(far_, 0.1); p.x = (x - 0.5 * (1.0 + a + b)) * arc; h.x = 0.5 * (1.0 + b - a) * arc;
      if (abs(wn.x) > 0.5) { p.y = far_ - 2.5; h.y = 0.30; T = vec3(0.0, -way.x, way.y); up_ = vec3(0.0, way.y, way.x); }
      else { float split_ = 57.4 + 0.9 * (who - 0.5); bool east_ = q.x > split_; h.y = 0.5 * (east_ ? 58.57 - split_ : split_ - 56.23); p.y = q.x - (east_ ? 0.5 * (58.57 + split_) : 0.5 * (split_ + 56.23)); T = vec3(0.0, -way.x, way.y); up_ = vec3(1.0, 0.0, 0.0); if (east_) who = fract(who * 7.3); }
    } else if (rim && q.y < 0.0 && (abs(q.x + 62.12) < 0.07 || abs(q.z + 33.12) < 0.07 || abs(q.z - 151.12) < 0.07)) { one = true; who = 0.45; }      ${'' /* the wall's lowest course (civic.py footing()) is stones already */}
    else if (rim ? q.y > 5.05 && q.y < 5.28 || q.y > 5.925 && q.y < 6.08 : duct && (q.y > 5.79 && q.y < 6.16 || q.y > 9.18 && q.y < 9.62)) {      ${'' /* a string, an impost, a coping: one stone high */}
      who = vlLaid(vec2(along, 500.0), 1000.0, 1.35, 0.62, m, h); p = vec2(along - m.x, 0.0); h.y = 9.0; one = false;
    } else if (one || bowl && rr < 9.0 && q.y < 1.72 && c.x > -0.6 && !(wn.x < -0.9 && c.x < 0.3)) {      ${'' /* its rows are stones already; its end walls are laid */}
      one = true; d = bowl ? 9.0 : vlArris(q.y); who = vVlOwn.z > 0.0 ? vVlSeed.x : 0.4; }
    else {
      vec2 w = u; w.y += wild * (0.07 * (vlN2(vec2(along * 0.13, 2.0)) - 0.5) + 0.012 * vlN2(vec2(along * 1.9, 7.0)));      ${'' /* no bed runs true for long */}
      float small_ = duct && side && q.y > 9.45 ? 1.0 : 0.0;             ${'' /* the channel's walls on top: rubble, as it came */}
      who = vlLaid(w, small_ > 0.0 ? 0.27 : mix(0.62, 0.60, wild), small_ > 0.0 ? 0.50 : duct ? 1.05 : mix(1.62, 1.45, wild), small_ > 0.0 ? 0.80 : 0.62 * wild, m, h); p = w - m;
    }
    if (!one) {                                                         ${'' /* how far in from the stone's edge, its corners rounded, and which way that edge lies */}
      float r = min((0.030 + 0.055 * fract(who * 5.3)) * mix(0.4, 1.0, wild), 0.45 * min(h.x, h.y)); vec2 e = abs(p) - h + r;
      d = r - length(max(e, 0.0)) - min(max(e.x, e.y), 0.0); g = sign(p) * (e.x > 0.0 && e.y > 0.0 ? normalize(e) : e.x > e.y ? vec2(1.0, 0.0) : vec2(0.0, 1.0));
    }
    float edge = d - 0.008 * wild - rough_ * mix(0.4, 1.0, wild);
    float near_ = 1.0 - smoothstep(0.012, 0.075, px);
    float joint = 1.0 - smoothstep(0.0, mix(0.006, 0.010, wild) + 0.9 * px, edge); if (duct && side && q.y > 9.45) joint *= 0.62 * mix(0.55, 1.0, near_);
    float round_ = exp(-max(edge, 0.0) / 0.034) * (1.0 - joint);
    vec2 lean = one ? vec2(0.0) : mix(0.25, 0.62, wild) * g * round_ + wild * (0.10 * (vec2(fract(who * 13.7), fract(who * 29.3)) - 0.5) + 0.07 * p / max(h, vec2(0.1)));
    vlTilt = (T * lean.x + up_ * lean.y) * near_;
    float bed = vlMap(vlMapA, VL_STONE, u / 1.4 + who * vec2(31.0, 13.0), ux / 1.4, uy / 1.4); vlRise += 0.008 * vlLast;
    float face = vlMap(vlMapB, VL_ROCK, u / 1.1 + who * 7.0, ux / 1.1, uy / 1.1); vlRise += 0.010 * vlLast;
    float grey = dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1));
    k *= mix(0.84, 0.76, wild) + mix(0.30, 0.44, wild) * who;
    k *= mix(vec3(1.05, 1.0, 0.92), vec3(0.95, 0.99, 1.03), fract(who * 7.1));
    k *= 1.0 + 0.85 * bed + 0.55 * face;
    k *= mix(vec3(0.74, 0.70, 0.64), vec3(1.06), smoothstep(0.24, 0.66, vlF2(u * 0.36)));
    float pits = smoothstep(0.62, 0.90, vlN2(u * vec2(17.0, 23.0))) * smoothstep(0.35, 0.65, vlN2(u * 2.9 + who * 9.0)) * fine; k *= 1.0 - 0.42 * pits;
    hgt = 0.012 * smoothstep(0.0, 0.05, edge) - 0.006 * pits;
    float other = fract(who * 41.7);
    #ifdef VL_DAY
    #define VL_LATE 0.0
    #else
    #define VL_LATE 1.0
    #endif
    if (wild > 0.0) {
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(grey), 0.30 * (1.0 - VL_LATE)); k *= 1.0 + 0.22 * VL_LATE;         ${'' /* greyer than it was cut */}
      if (other > 0.945) k *= vec3(1.34, 1.33, 1.30); else if (other < 0.05) k *= vec3(0.90, 0.79, 0.69);
      else if (side && !one && !ring && other < 0.068 && h.x > 0.3) {      ${'' /* the hole of a stone that went, filled with brick */}
        vec2 b = vlCourse(p + 9.0, 0.055, 0.27, 0.3); float mortar = 1.0 - smoothstep(0.005, 0.011 + px, b.x);
        diffuseColor.rgb = mix(vlBrick, vec3(dot(vlBrick, vec3(0.3, 0.6, 0.1))) * mix(vec3(1.16, 1.0, 0.84), vec3(1.12, 0.96, 1.04), VL_LATE), 0.70) * clamp(grey / mix(0.30, 0.075, VL_LATE), 0.3, 1.2); k = mix(vec3((0.50 + 0.50 * b.y) * (1.0 + 0.8 * face)), vec3(0.96, 1.08, 1.12), mortar * mix(0.4, 0.8, wide));
        hgt = 0.004 * smoothstep(0.0, 0.012, b.x); vlTilt *= 0.4;
      }
      if (side && !one && other > 0.80 && other < 0.86) {                 ${'' /* where the scaffold's poles went in */}
        float in_ = 1.0 - smoothstep(0.036, 0.046 + px, max(abs(p.x - 0.2 * h.x), abs(p.y - 0.1))); k *= 1.0 - 0.80 * in_ * wide; hgt -= 0.02 * in_;
      }
    } else if (side && who > 0.86) {                                     ${'' /* the holes its marble or its scaffold was pinned by */}
      vec2 hole = (fract(u / vec2(0.81, 0.62)) - vec2(0.3 + 0.4 * fract(who * 5.0), 0.3 + 0.4 * fract(who * 11.0))) * vec2(0.81, 0.62);
      float in_ = 1.0 - smoothstep(0.022, 0.028 + px, max(abs(hole.x), abs(hole.y))); k *= 1.0 - 0.75 * in_ * wide; hgt -= 0.02 * in_;
    }
    ${'' /* The sun and the sky find the top of each stone and leave its foot and the joint under it dark. */}
    float below = exp(-max(edge, 0.0) / 0.055) * near_ * wild;
    k *= 1.0 + below * (g.y > 0.5 ? 0.20 : g.y < -0.5 ? -0.42 : -0.12);
    k = mix(k, k * mix(mix(vec3(0.42), vec3(0.30, 0.28, 0.26) + 0.10 * VL_LATE, wild), vec3(0.72, 0.69, 0.62), wild * smoothstep(0.52, 0.70, vlN2(u * 1.3 + 40.0))), joint * mix(0.34, 0.95, wide));      ${'' /* some of the mortar is still in it */}
    float moss = 0.0; float wet = 0.0;
    if (wild > 0.0 && side) {
      float drop = rim ? (q.y < 5.08 ? 5.08 : 5.96) - q.y : duct ? (q.y < 5.82 ? 5.82 : q.y < 9.20 ? 9.20 : 10.44) - q.y : bowl ? 2.78 - q.y : 9.0 * vlN2(vec2(along * 0.4, 3.0));
      drop = max(drop, 0.0); float high_ = duct && q.y < 5.82 ? 0.55 : 1.0;
      float line = 0.62 * vlN2(vec2(along * 2.7 + 9.0, q.y * 0.10)) + 0.38 * vlN2(vec2(along * 11.0, q.y * 0.35));
      float reach = (rim ? 0.6 : 0.35) + (rim ? 8.0 : 5.2) * vlSq(vlN2(vec2(along * 0.8 + 30.0, duct ? 4.0 : 9.0)));
      wet = high_ * smoothstep(0.46, 0.68, line) * (1.0 - smoothstep(0.30, 1.0, drop / reach)); wet = max(wet, 0.55 * exp(-drop / 0.16));
      if (rim) {                                                         ${'' /* under each of the wall's spouts (polish/west/wall.py): one at every other arch */}
        float far2 = q.x < -60.8 ? abs(fract((152.0 - q.z) / 12.4 + 0.5) - 0.5) * 12.4 : abs(fract((q.x + 63.0) / (q.z < 0.0 ? 12.8421 : 13.35) + 0.5) - 0.5) * (q.z < 0.0 ? 12.8421 : 13.35);
        float fan = (far2 + 0.10 * (vlN2(vec2(far2 * 9.0, q.y * 0.8)) - 0.5)) / (0.10 + 0.055 * drop); wet = max(wet, (q.y < 5.0 ? 1.0 : 0.0) * (1.0 - smoothstep(0.55, 1.35, fan)) * (0.72 + 0.28 * vlN2(vec2(along * 13.0, q.y * 0.5))));
      }
      wet *= (0.80 + 0.20 * fract(who * 3.0)) * (rim ? step(0.0, q.y) : 1.0); k *= mix(vec3(1.0), vec3(0.33, 0.32, 0.31), (bowl ? 0.52 : 0.86) * wet * mix(0.6, 1.0, wide));
      float seep = smoothstep(0.70, 0.80, vlN2(vec2(along * 3.3 + 71.0, q.y * 0.16)) + 0.10 * (vlN2(u * vec2(22.0, 3.0)) - 0.5)) * (1.0 - smoothstep(0.25, 1.0, drop / (0.4 + 2.6 * vlN2(vec2(along * 1.1 + 5.0, 2.0))))) * (duct ? 1.0 : rim ? 0.55 : 0.3) * high_;
      k = mix(k, vec3(1.26, 1.25, 1.20) * (0.86 + 0.3 * vlN2(u * vec2(30.0, 9.0))), 0.66 * seep); hgt += 0.006 * seep;      ${'' /* the lime it leaves */}
      float north = smoothstep(0.25, 0.85, -wn.z); float foot_ = exp(-max(up, 0.0) / 0.55);
      moss = 0.62 * vlF2(u * 0.85 + 17.0) + 0.17 * vlN2(u * 6.0) + 0.17 * north + 0.24 * foot_ + 0.10 * wet + 0.16 * exp(-max(edge, 0.0) / 0.05) * wide - 0.03 * step(9.45, q.y);
      moss = smoothstep(0.60, 0.74, moss) * smoothstep(0.22, 0.62, 0.55 * vlN2(u * 15.0) + 0.45 * mix(0.5, vlN2(u * 43.0), fine) + 0.25 * foot_);
      ${'' /* small leaves rooted in a joint, hanging out of it over the stone below */}
      float speck = mix(0.45, smoothstep(0.40, 0.56, 0.4 * vlN2(vec2(u.x + 0.4 * u.y, u.y - 0.4 * u.x) * 37.0) + 0.6 * vlN2(vec2(u.x - 0.6 * u.y, u.y + 0.6 * u.x) * 83.0)), 1.0 - smoothstep(0.003, 0.010, px));
      float tuft = smoothstep(0.71, 0.77, vlN2(vec2(along * 1.7, floor(q.y / 0.6) * 5.0) + 90.0) + 0.05 * north) * step(p.y, h.y) * (1.0 - smoothstep(0.02, 0.20, h.y - p.y + 0.12 * (vlN2(u * 13.0) - 0.4))) * step(0.5, one || ring ? 0.0 : 1.0);
      moss = max(moss, tuft * speck); k *= 1.0 - 0.35 * tuft * wide;
      dirt = 0.9; run = rim || duct || bowl ? 0.0 : 1.0;
    } else dirt = 0.7;
    if (wild == 0.0) run = 1.0;
    if (bowl && one && c.x > -0.6) {
      ${'' /* The odeon's rows: rubbed pale and smooth where people sit, along the front; what blows in lies at the back, under the next row, and the moss with it; lichen between. */}
      float t = (rr - 4.2) / 0.95; float up2 = 0.42 * (floor(t) + 1.0) - 0.45; bool step_ = q.y > up2 + 0.10; float f = step_ ? 0.95 * fract(t) - 0.475 : 0.95 * fract(t);
      float sat = side ? exp(-abs(q.y - up2 + 0.04 - (fract(t) > 0.5 ? 0.42 : 0.0)) / 0.05) : exp(-max(f, 0.0) / 0.13) + 0.35 * smoothstep(0.50, 0.30, f); sat *= 0.55 + 0.45 * vlN2(q.xz * 1.7);
      float back = side ? 0.7 * smoothstep(0.16, 0.0, fract((q.y + 0.45) / 0.42) * 0.42) : step_ ? 0.0 : smoothstep(0.66, 0.95, f + 0.10 * (vlN2(q.xz * 5.0) - 0.5));
      float spots_ = smoothstep(0.62, 0.70, vlN2(q.xz * 9.0 + q.y * 13.0)) * smoothstep(0.42, 0.62, vlN2(q.xz * 1.6 + 40.0)) * (1.0 - min(sat, 1.0));
      k *= (1.0 + 0.30 * min(sat, 1.0)) * mix(vec3(1.0), vec3(0.42, 0.38, 0.32), 0.80 * back) * mix(vec3(1.0), vec3(0.70, 0.72, 0.62), (side ? 0.28 : 0.6) * spots_ * mid); vlGloss = -0.20 * min(sat, 1.0); vlRise *= 1.0 - 0.6 * min(sat, 1.0);
      moss = 0.85 * smoothstep(0.55, 0.75, 0.62 * vlF2(q.xz * 1.3 + 23.0) + 0.36 * back) * smoothstep(0.25, 0.6, vlN2(q.xz * 24.0)) * (1.0 - min(sat, 1.0)); dirt = 0.0; run = 0.0;
    } else
    if (wild > 0.0 && !side && wn.y > 0.0) moss = smoothstep(0.62, 0.78, vlF2(u * 1.1 + 17.0) + 0.22 * vlN2(u * 9.0));
    if (moss > 0.0) { diffuseColor.rgb = mix(diffuseColor.rgb, vlMoss * vec3(0.46, 0.50, 0.32), 0.78 * moss); k = mix(k, vec3(0.62 + 0.75 * vlN2(u * 52.0)) * (0.8 + 0.4 * vlN2(u * 5.0)), 0.75 * moss); hgt += 0.010 * moss * vlN2(u * 34.0); }
  } else if (${is('drum')}) {
    along = atan(q.x, q.z) * 15.6;
    u = side ? vec2(along, q.y) : q.xz;
    ${'' /* Cut stone in courses, and over it a skin of stucco, half gone from the brick (the Pantheon's). */}
    vec2 b = vlCourse(u, 0.62, 1.62, 0.35);
    float d = b.x + 0.012 * (vlN2(u * 8.0) - 0.6) * mid;
    float joint = 1.0 - smoothstep(0.003, 0.007 + 0.8 * px, d);
    float bed = vlMap(vlMapA, VL_STONE, u / 1.4 + b.y * vec2(31.0, 13.0), ux / 1.4, uy / 1.4); vlRise += 0.008 * vlLast;
    float face = vlMap(vlMapB, VL_ROCK, u / 1.1 + b.y * 7.0, ux / 1.1, uy / 1.1); vlRise += 0.007 * vlLast;
    k *= 0.84 + 0.30 * b.y;
    k *= mix(vec3(1.05, 1.0, 0.92), vec3(0.95, 0.99, 1.02), fract(b.y * 7.1));
    k *= 1.0 + 0.85 * bed + 0.45 * face;
    k *= mix(vec3(0.74, 0.70, 0.64), vec3(1.06), smoothstep(0.24, 0.66, vlF2(u * 0.36)));
    k = mix(k, k * 0.42, joint * mix(0.3, 0.9, wide));
    hgt = 0.013 * smoothstep(0.0, 0.035, d);
    if (side && b.y > (q.z > 29.0 && q.y > 12.0 ? 0.40 : 0.86)) {                                          ${'' /* the holes its marble or its scaffold was pinned by */}
      vec2 hole = (fract(u / vec2(0.81, 0.62)) - vec2(0.3 + 0.4 * fract(b.y * 5.0), 0.3 + 0.4 * fract(b.y * 11.0))) * vec2(0.81, 0.62);
      float in_ = 1.0 - smoothstep(0.022, 0.028 + px, max(abs(hole.x), abs(hole.y)));
      k *= 1.0 - 0.75 * in_ * wide; hgt -= 0.02 * in_;
    }
    dirt = 0.7; run = 1.0;
    if (${is('drum')} && side) {
      ${'' /* The stucco lets go in plates, as the houses' does: an edge that is worked out by the plate and crumbles along it, the scratch coat showing in a rim, and the brick */}
      ${'' /* sunk behind them with the edge's shadow on it. */}
      float back_ = smoothstep(44.0, 49.0, abs(along)); float gone = (back_ > 0.0 ? mix(vlGone(u, up), vlGone(u - vec2(sign(along) * 98.02, 0.0), up), 0.5 * back_) : vlGone(u, up));
      float off = 0.0; float bare = 0.0; float lit_ = 1.0; float hair = 0.0; vec2 c = vec2(1.0, 0.5);
      if (gone > 0.56) {
        vec2 g_ = u * vec2(3.3, 4.2) + 1.10 * (vec2(vlN2(u * 2.3), vlN2(u * 2.3 + 19.0)) - 0.5) + 0.34 * (vec2(vlN2(u * 9.0), vlN2(u * 9.0 + 19.0)) - 0.5); vec2 i = floor(g_); vec2 f = fract(g_);
        float n1 = 9.0; float n2 = 9.0; vec2 who = vec2(0.0);
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
          vec2 g = vec2(float(x), float(y)); vec2 o = g + 0.10 + 0.80 * vec2(vlH2(i + g), vlH2(i + g + 41.0)) - f; float m = dot(o, o);
          if (m < n1) { n2 = n1; n1 = m; who = i + g; } else if (m < n2) n2 = m;
        }
        vec2 mid2 = (who + 0.5) / vec2(3.3, 4.2); float plate = vlGone(mid2, up) + 0.050 * (vlH2(who + 3.0) - 0.5);
        gone = mix(mix(plate, gone, 0.42), gone, back_) + 0.026 * (vlN2(u * 23.0) - 0.5) * mid + 0.018 * (vlN2(u * 61.0) - 0.5) * fine;
        off = smoothstep(0.668, 0.672 + 0.05 * px, gone); bare = smoothstep(0.690, 0.694 + 0.05 * px, gone + 0.030 * (vlN2(u * 8.0 + 5.0) - 0.5));
        hair = (1.0 - smoothstep(0.012, 0.040 + 5.0 * px, sqrt(n2) - sqrt(n1))) * smoothstep(0.600, 0.660, gone) * smoothstep(0.50, 0.64, vlN2(u * 1.7 + 77.0)) * (1.0 - off) * mid;
        ${'' /* Where the coat stands between a spot and the light, its edge is a finger's breadth proud: the shade of it, under every upper edge and along the side toward the sun. */}
        vec2 to_ = normalize(vec2(dot(vlSunDir.xz, normalize(vec2(q.z, -q.x))), 0.75)); float lean = vlF2((u + 0.30 * to_) * vec2(0.16, 0.30) + 5.0) + 0.14 * vlN2((u + 0.30 * to_) * 1.9) - vlF2(u * vec2(0.16, 0.30) + 5.0) - 0.14 * vlN2(u * 1.9);
        lit_ = 1.0 - 0.56 * smoothstep(0.012, -0.030, lean) * smoothstep(0.716, 0.694, gone) * off * mix(0.6, 1.0, mid);
        vec3 a = vlArch(u); bool ring_ = abs(a.x) < 0.30 && u.y < 5.1; c = ring_ ? vlCourse(vec2(a.x + 0.30, a.y).xy, 0.075, 0.60, 0.0) : vlCourse(u, 0.075, 0.33, 0.3);
      }
      #ifdef VL_DAY
      const vec3 tint_ = vec3(1.42, 1.18, 0.94);
      #else
      const vec3 tint_ = vec3(1.16, 1.06, 1.12);
      #endif
      float mortar = 1.0 - smoothstep(0.004, 0.010 + px, c.x + 0.004 * (vlN2(u * 27.0) - 0.5));
      float lum = clamp(0.45 + dot(diffuseColor.rgb, vec3(0.4)), 0.4, 1.0);
      vec3 body = mix(vlBrick, vec3(dot(vlBrick, vec3(0.4, 0.5, 0.1))) * tint_, 0.45 + 0.40 * vlH2(vec2(c.y * 91.0, 3.0))) * (0.92 + 0.66 * c.y) * mix(vec3(0.74, 0.72, 0.74), vec3(1.10), smoothstep(0.3, 0.7, vlF2(u * 0.7)));
      body *= mix(vec3(0.50, 0.49, 0.50), vec3(1.0), smoothstep(0.20, 0.52, vlF2(u * vec2(0.9, 0.35) + 23.0))) * (1.0 - 0.7 * step(0.965, c.y) * wide);      ${'' /* sooty where it has been bare longest, and a brick gone here and there */}
      body = mix(body, vlBrick * vec3(0.92, 1.06, 1.16), mortar * mix(0.35, 0.80, wide)) * lum;
      vec3 under = vec3(dot(vlBrick, vec3(0.45, 0.45, 0.1))) * vec3(2.05, 1.82, 1.48) * lum * (0.84 + 0.30 * vlN2(u * 3.7 + 2.0)) * (1.0 + 0.9 * face);
      diffuseColor.rgb = mix(diffuseColor.rgb, mix(under, body, bare), off);
      float coat = vlMap(vlMapA, VL_PLASTER, u / 2.1, ux / 2.1, uy / 2.1);
      ${'' /* What the rain has brought down from each cornice, and from the ends of the windows' sills. */}
      float ledge = (q.y < 4.5 ? 4.5 : q.y < 8.7 ? 8.7 : 12.0) - q.y; float drip = smoothstep(0.42, 0.74, 0.65 * vlN2(vec2(along * 2.3, q.y * 0.16)) + 0.35 * vlN2(vec2(along * 9.0, q.y * 0.30)));
      float sill = q.y < 5.72 && q.y > 5.05 ? (1.0 - smoothstep(1.20, 1.62, abs((fract((along - 3.063) / 6.1261 + 0.5) - 0.5) * 6.1261))) * smoothstep(0.25, 0.60, vlN2(vec2(along * 6.0, 2.0))) : 0.0;
      float wept = clamp(0.78 * drip * exp(-max(ledge, 0.0) / 2.1) + 0.42 * exp(-max(ledge, 0.0) / 0.22) + 0.62 * sill + 0.42 * smoothstep(0.50, 0.72, vlF2(u * vec2(0.42, 0.24) + 61.0)), 0.0, 1.0);
      k = mix(mix(k, vec3(0.92 + 0.12 * vlF2(u * 0.5)), 0.66) * (1.0 + 0.5 * coat), vec3(1.0 + 0.8 * face), off) * lit_ * (1.0 - 0.45 * hair);                   ${'' /* the stucco is scored to look like the stone, and hides most of it */}
      k *= mix(vec3(1.0), vec3(1.08, 1.09, 1.10), smoothstep(0.648, 0.666, gone) * (1.0 - off) * mid) * mix(vec3(1.0), vec3(0.56, 0.53, 0.50), wept);
      hgt = mix(hgt * 0.35 + 0.030 - 0.006 * hair, mix(0.016 + 0.004 * vlN2(u * 31.0), 0.009 * smoothstep(0.0, 0.012, c.x), bare), off);
    }
  } else if (${is('brick')}) {
    ${'' /* Roman brick: thin and long, dull, no two of a tone, in beds of pale mortar nearly half as thick as they are. The town wall's arches are one piece with their legs */}
    ${'' /* (civic.py arch_bricks()): over the springing the courses turn with the arch, and here and there the brick has gone from the stone behind it. */}
    vec2 w = u; bool turned = false; vec2 at = vec2(0.0, q.y - 1.90); float bay_ = 0.0;
    if (abs(q.x + 62.2) < 0.06 || abs(q.z + 33.2) < 0.06 || abs(q.z - 151.2) < 0.06) {
      vec2 run_ = abs(q.x + 62.2) < 0.06 ? vec2(152.0 - q.z, 6.2) : q.z < 0.0 ? vec2(q.x + 63.0, 6.42105) : q.x < 0.0 ? vec2(q.x + 63.0, 6.675) : vec2(q.x - 9.6, 7.05714);      ${'' /* the four runs of the wall and how far apart its arches are in each (civic.py town_wall()) */}
      bay_ = floor(run_.x / run_.y); at.x = run_.x - (bay_ + 0.5) * run_.y; turned = abs((at.y > 0.0 ? length(at) : abs(at.x)) - 2.48) < 0.27;
    }
    if (turned && at.y > 0.0) w = vec2(length(at) - 2.25, atan(at.x, at.y) * 2.48);
    w.y += 0.010 * vlN2(vec2(w.x * 3.0, floor(w.y / 0.6))); vec2 b = vlCourse(w, 0.053, turned ? 0.40 : 0.29, 0.6);
    float mortar = 1.0 - smoothstep(0.0062, 0.0105 + px, b.x + 0.006 * (vlN2(u * 30.0) - 0.5));
    float afar = smoothstep(0.010, 0.032, px); mortar = mix(mortar, 0.20, afar);      ${'' /* where a pixel covers a course, no more mortar than there is: it went pink all over */}
    #ifdef VL_DAY
    const vec3 dull_ = vec3(1.20, 0.98, 0.80); const vec3 stone_ = vec3(1.04, 2.08, 2.60);      ${'' /* what makes of the brick's paint the wall's (paint.js, stone-tufa over stone-brick) */}
    #else
    const vec3 dull_ = vec3(1.20, 0.90, 1.12); const vec3 stone_ = vec3(0.80, 1.29, 1.56);
    #endif
    vec3 bare_ = diffuseColor.rgb * stone_; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1))) * dull_, turned ? 0.66 : 0.58);
    k *= mix(0.74, 0.46 + 0.62 * b.y, mix(0.35, 1.0, mid)) * mix(vec3(1.14, 0.90, 0.78), vec3(0.94, 1.04, 1.02), fract(b.y * 9.0));
    k *= 0.62 + 0.62 * vlF2(u * 0.9);
    float face = vlMap(vlMapB, VL_ROCK, u / 0.8 + b.y * 5.0, ux / 0.8, uy / 0.8); vlRise += 0.006 * vlLast;
    k *= 1.0 + 1.0 * face;
    k = mix(k, (dull_.b > 0.9 ? vec3(1.04, 1.18, 1.18) : vec3(1.22, 1.46, 1.62)) * (0.74 + 0.4 * vlN2(u * 4.0)), mortar * mix(0.42, 0.88, wide));
    hgt = 0.004 * smoothstep(0.002, 0.018, b.x);
    if (turned && !side) k *= vec3(0.50, 0.62, 0.72);
    if (turned && side) {
      k *= mix(vec3(1.0), mix(vec3(0.62, 0.55, 0.52), vec3(1.16, 1.02, 0.94), smoothstep(0.30, 0.70, 0.6 * vlN2(vec2(w.x * 1.5, w.y * 3.1) + bay_ * 7.0) + 0.4 * vlN2(vec2(w.x * 2.0, w.y * 8.3) + 11.0))), 0.45 + 0.55 * afar);      ${'' /* a few courses from one kiln, a few from another: what is seen of it from across the yards */}
      float seed_ = bay_; float loss = vlF2(at * vec2(0.8, 0.7) + seed_ * 3.1) + 0.10 * (vlN2(at * 4.0 + seed_) - 0.5) + 0.10 * (b.y - 0.5);
      float rim_ = at.y > 0.0 ? min(length(at) - 2.25, 2.71 - length(at)) : min(abs(at.x) - 2.25, 2.71 - abs(at.x)); loss = max(loss, 0.80 - 1.6 * max(rim_ - 0.085 * vlH2(vec2(floor(w.y / 0.168), step(2.48, at.y > 0.0 ? length(at) : abs(at.x)) + seed_)), 0.0) / 0.1);      ${'' /* toothed into the stone on either side, three courses at a time */}
      float gone = smoothstep(0.700, 0.712, loss); float lip = smoothstep(0.670, 0.700, loss) * (1.0 - gone);
      ${'' /* and there the wall's own courses go on, by the same sum as in 'ashlar' */}
      vec2 m; vec2 h; vec2 s = u; s.y += 0.07 * (vlN2(vec2(along * 0.13, 2.0)) - 0.5) + 0.012 * vlN2(vec2(along * 1.9, 7.0)); float who = vlLaid(s, 0.60, 1.45, 0.62, m, h);
      vec2 in_ = h - abs(s - m); float bed_ = smoothstep(0.004, 0.020 + px, min(in_.x, in_.y) - 0.014 * (vlN2(u * 9.0) - 0.45));
      vec3 core = mix(bare_, vec3(dot(bare_, vec3(0.3, 0.6, 0.1))), 0.35) * (0.74 + 0.44 * who) * (1.0 + 0.9 * face) * mix(vec3(0.74, 0.70, 0.64), vec3(1.06), smoothstep(0.24, 0.66, vlF2(u * 0.36))) * mix(0.42, 1.0, bed_);
      diffuseColor.rgb = mix(diffuseColor.rgb, core, gone); k = mix(k, vec3(1.0), gone) * (1.0 - 0.45 * gone * smoothstep(0.740, 0.708, loss)); k *= (1.0 - 0.15 * lip) * (1.0 - 0.34 * exp(-max(rim_, 0.0) / 0.035) * (1.0 - gone * mid)); hgt = mix(hgt + 0.012, 0.012 * bed_, gone);
      float drop = max(5.08 - q.y, 0.0); float wet = smoothstep(0.46, 0.70, 0.62 * vlN2(vec2(along * 2.7 + 9.0, q.y * 0.10)) + 0.38 * vlN2(vec2(along * 11.0, q.y * 0.35))) * (1.0 - smoothstep(0.30, 1.0, drop / (0.6 + 8.0 * vlSq(vlN2(vec2(along * 0.8 + 30.0, 9.0))))));
      k *= mix(vec3(1.0), vec3(0.42, 0.40, 0.38), 0.75 * wet);
      float moss = smoothstep(0.60, 0.74, 0.62 * vlF2(u * 0.85 + 17.0) + 0.17 * vlN2(u * 6.0) + 0.17 * smoothstep(0.25, 0.85, -wn.z) + 0.24 * exp(-max(up, 0.0) / 0.55) + 0.12 * mortar * wide) * smoothstep(0.22, 0.62, 0.55 * vlN2(u * 15.0) + 0.45 * vlN2(u * 43.0));
      diffuseColor.rgb = mix(diffuseColor.rgb, vlMoss * vec3(0.46, 0.50, 0.32), 0.78 * moss); k = mix(k, vec3(0.62 + 0.75 * vlN2(u * 52.0)), 0.75 * moss);
    }
    dirt = 0.6; run = turned ? 0.0 : 0.5;
    if (length(q.xz) < 17.5) {                                           ${'' /* the drum's relieving arches: under its stucco but where that is gone */}
      vec2 w_ = vec2(atan(q.x, q.z) * 15.6, q.y); vec3 a = vlArch(w_); float on = 1.0 - smoothstep(0.672, 0.680, vlGone(w_, up) + 0.030 * (vlN2(w_ * 9.0) - 0.5) + 0.018 * (vlN2(w_ * 23.0) - 0.5) * mid);
      if (abs(a.x) < 0.40) { vec2 t = vlCourse(vec2(a.x + 0.40, a.y), 0.075, 0.80, 0.0); float m_ = 1.0 - smoothstep(0.004, 0.010 + px, t.x); k = mix(vec3(0.66 + 0.62 * t.y) * (0.9 + 0.8 * face), vec3(0.86, 0.96, 1.05), m_ * mix(0.35, 0.85, wide)); }      ${'' /* its bricks stand on edge round the opening */}
      vec3 shell = vlStucco * (0.94 + 0.12 * vlF2(u * 0.5)) * (1.0 + 0.35 * face) * clamp(dot(diffuseColor.rgb, vec3(0.4)) / dot(vlBrick, vec3(0.4)), 0.0, 1.0) * mix(vec3(0.62, 0.59, 0.55), vec3(0.80, 0.79, 0.77), smoothstep(0.24, 0.66, vlF2(u * 0.36)));
      diffuseColor.rgb = mix(diffuseColor.rgb, shell, on); k = mix(k, vec3(1.0), on);
    }
  } else if (${is('marble', 'stone')}) {
    ${'' /* Weathered marble and travertine: warm where the rain does not reach, grey streaks where it does, lichen */}
    ${'' /* and dust on what lies open. */}
    float body = vlNoise(q * vec3(0.8, 1.1, 0.8));
    float vein = abs(vlNoise(q * vec3(3.1, 5.2, 3.1) + vec3(q.y, q.x, q.y) * 1.3) - 0.5);
    k *= mix(kind == ${FINISH.stone}.0 ? vec3(0.91, 0.89, 0.85) : vec3(0.83, 0.79, 0.72), vec3(1.05, 1.04, 1.02), smoothstep(0.2, 0.75, body));
    if (kind == ${FINISH.marble}.0) k *= 1.0 - 0.09 * (1.0 - smoothstep(0.0, 0.05, vein)) * mid;
    float face = kind == ${FINISH.marble}.0 ? 0.55 * vlMap(vlMapB, VL_ROCK, u / 1.2, ux / 1.2, uy / 1.2) + 0.25 * vlMap(vlMapA, VL_STONE, u / 2.1, ux / 2.1, uy / 2.1) : 0.46 * vlMap(vlMapA, VL_STONE, u / 0.95, ux / 0.95, uy / 0.95);
    k *= 1.0 + 0.85 * face;
    vlRise += (kind == ${FINISH.stone}.0 ? 0.0035 : 0.009) * vlLast;
    if (kind == ${FINISH.stone}.0) {
      ${'' /* Dressed travertine: close and pale, its bed in fine level lines with a hole here and there; dark in the angle under each moulding, and bright along its nose. */}
      float turn_ = vlBend(wn, qx, qy) * mid; k *= (1.0 - 0.46 * smoothstep(-5.0, -34.0, turn_)) * (1.0 + 0.13 * smoothstep(8.0, 40.0, turn_)) * mix(1.0, 0.66, smoothstep(-0.25, -0.75, wn.y));
      if (side) { k *= 1.0 + 0.09 * (vlN2(vec2(along * 2.6, q.y * 43.0)) - 0.5) * mid; k *= 1.0 - 0.42 * smoothstep(0.70, 0.84, vlN2(vec2(along * 37.0, q.y * 91.0))) * smoothstep(0.50, 0.72, vlN2(vec2(along * 1.4, q.y * 11.0))) * fine; }
      float rise_ = q.y + 0.45;
      if (rise_ < 2.4 && (q.z > 31.6 || abs(q.x) > 13.0 || q.z < -16.0)) {
        ${'' /* What stands on the ground has stood in the weather: earth splashed up its foot, grey where the rain lies, its arrises rubbed pale by whoever sits or leans there. The masons' new blocks have had a season of it, no more. */}
        bool laid_ = length(q.xz - vec2(0.0, 55.0)) < 6.6 || (q.x > 40.0 && length(q.xz - vec2(46.5, 14.0)) < 13.0);      ${'' /* the fountain's steps and the odeon's seats: on paving, and swept */}
        float years_ = laid_ ? 0.35 : q.z < -21.0 && q.x > -19.0 ? 0.30 : 1.0; float low_ = 1.0 - smoothstep(1.5, 2.4, rise_);
        float s1_ = vlF2(u * vec2(5.3, side ? 3.1 : 5.3) + 4.0); float s2_ = vlN2(u * 1.7 + 13.0); float s3_ = vlN2(u * 46.0);
        float grime_ = s1_ + 0.55 * (s2_ - 0.5) + 0.9 * face + 0.12 * (s3_ - 0.5) * fine;
        k *= mix(vec3(1.0), vec3(0.60, 0.59, 0.55), years_ * low_ * wide * 0.75 * smoothstep(0.46, 0.74, grime_));      ${'' /* the grey that grows on old stone, in patches with a ragged edge */}
        k *= 1.0 - 0.45 * years_ * low_ * fine * smoothstep(0.80, 0.92, s3_) * smoothstep(0.40, 0.62, grime_);      ${'' /* pits */}
        k *= mix(vec3(1.0), vec3(0.62, 0.53, 0.42), (laid_ ? 0.0 : years_ * 0.85) * (1.0 - smoothstep(0.02, 0.34, rise_ - 0.42 * (s1_ - 0.42) - 0.16 * (s2_ - 0.5) - 0.3 * face)));
        k *= 1.0 + 0.30 * years_ * low_ * smoothstep(10.0, 46.0, turn_) * smoothstep(0.62, 0.40, grime_);
      }
    }
    if (kind == ${FINISH.marble}.0 && side && q.z > 18.9 && q.z < 19.6 && q.y > 0.0 && q.y < 0.62 && min(abs(abs(q.x) - 4.6286), abs(abs(q.x) - 10.8)) < 0.68) {
      ${'' /* The antae stand on the shafts' own base, cut in their face: a plinth, a roll, a hollow, a roll. */}
      float s = q.y < 0.19 ? 0.0 : q.y < 0.358 ? (q.y - 0.275) / 0.083 : q.y < 0.422 ? (0.390 - q.y) / 0.040 : q.y < 0.589 ? (q.y - 0.5055) / 0.0835 : 0.0; s = clamp(s, -0.94, 0.94) * mid; float l = sqrt(1.0 - s * s);
      vlTilt = vec3(wn.x * l, s, wn.z * l) - wn; vec3 cuts = abs(q.y - vec3(0.193, 0.390, 0.596)); k *= 1.0 - 0.58 * max(exp(-cuts.x / 0.010), max(exp(-cuts.y / 0.022), exp(-cuts.z / 0.010))) * mid; k *= 1.10;
    }
    if (kind == ${FINISH.marble}.0 && q.z < 15.0 && q.y > 4.45 && q.y < 12.75 && vVlOwn.z <= 0.0 && dot(q.xz, q.xz) > 240.0 && dot(q.xz, q.xz) < 267.0) {
      ${'' /* The drum's three cornices: cut in lengths, no two from one bed, their joints open; the lower edge of the slab that overhangs is broken away here and there. */}
      float tier = q.y < 6.0 ? 4.70 : q.y < 10.0 ? 8.90 : 12.26; float w = atan(q.x, q.z) * 15.6; float at_ = w / 1.13 + 0.37 * tier; float n = vlH2(vec2(floor(at_), tier)); float e = min(fract(at_), 1.0 - fract(at_)) * 1.13;
      k *= mix(vec3(0.89, 0.87, 0.83), vec3(1.07, 1.07, 1.06), n) * (1.0 - 0.42 * (1.0 - smoothstep(0.002, 0.005 + 0.6 * px, e)) * wide);
      float over_ = q.y - tier; float bite = over_ > -0.03 && over_ < 0.24 ? 0.26 * smoothstep(0.76, 0.86, vlN2(vec2(w * 1.3, tier))) * (0.55 + 0.45 * vlN2(vec2(w * 9.0, tier))) - over_ : -1.0;
      float gone_ = smoothstep(0.0, 0.006 + px, bite); k *= mix(1.0, 0.72 + 0.30 * vlN2(vec2(w * 21.0, q.y * 23.0)) - 0.30 * smoothstep(0.035, 0.0, bite), gone_ * wide); hgt -= 0.012 * gone_ * mid;
      k *= mix(vec3(1.0), vec3(0.60, 0.57, 0.52), 0.75 * smoothstep(0.46, 0.74, vlN2(vec2(w * 3.1, tier + q.y * 0.3))) * smoothstep(0.42, 0.0, over_));
    }
    if (q.z > 82.0 && q.z < 96.0 && q.x > 11.0 && q.x < 21.0 && side && q.y < 6.7) {
      ${'' /* The shrine, washed by two hundred winters: grey tongues down its podium from the cap, and down the wall from the beam. */}
      #ifdef VL_DAY
      k *= vec3(1.10, 1.115, 1.13);
      #endif
      float top_ = q.y < 1.26 ? 1.10 : 6.65; float fall_ = max(top_ - q.y, 0.0); float t = smoothstep(0.46, 0.76, 0.62 * vlN2(vec2(along * 2.7, top_ + q.y * 0.22)) + 0.38 * vlN2(vec2(along * 11.0, q.y * 0.5)));
      k *= mix(vec3(0.60, 0.53, 0.43), vec3(1.0), smoothstep(0.02, 0.50, q.y + 0.45 + 0.34 * (vlN2(vec2(along * 1.9, 3.0)) - 0.5) + 0.10 * (vlN2(vec2(along * 13.0, q.y * 9.0)) - 0.5)));      ${'' /* splashed at the foot with what it stands on */}
      k *= mix(vec3(1.0), vec3(0.54, 0.52, 0.49), clamp((q.y < 1.26 ? 0.95 : 0.55) * t * exp(-fall_ / (q.y < 1.26 ? 1.1 : 1.6)) + 0.30 * exp(-fall_ / 0.10), 0.0, 0.85));
    }
    bool case_ = q.z > 18.9 && q.z < 19.4 && abs(q.x) < 3.3 && q.y < 5.02;
    if (kind == ${FINISH.marble}.0 && case_ && wn.z > 0.6 && q.y < 4.81) {
      ${'' /* The door's case: a jamb and a lintel each of one stone, cut in three faces that step out from the opening, and a roll round them. */}
      float m = max(abs(q.x) - 2.5, q.y - 4.2); vec3 e = vec3(0.110, 0.245, 0.385) - m;
      vec3 under_ = exp(-max(e, 0.0) / 0.020) * step(0.0, e); vec3 nose = exp(-max(-e, 0.0) / 0.006) * step(e, vec3(0.0));
      k *= (1.0 - 0.60 * max(under_.x, max(under_.y, under_.z)) * mid) * (1.0 + 0.22 * max(nose.x, max(nose.y, nose.z)) * mid) * (0.84 + 0.09 * step(e.x, 0.0) + 0.09 * step(e.y, 0.0));
      float roll = clamp((m - 0.385) / 0.055, 0.0, 1.0); k *= m > 0.385 && m < 0.44 ? 0.80 + 0.36 * sin(3.1416 * roll) : 1.0; k *= 1.0 - 0.5 * exp(-abs(m - 0.446) / 0.006) * mid;
      if (q.y > 4.2 && m < 0.44) k *= 1.0 - 0.5 * (1.0 - smoothstep(0.001, 0.002 + px, abs(abs(q.x) - 2.5 - q.y + 4.2))) * wide;
    }
    if (kind == ${FINISH.marble}.0 && side && !case_ && vVlOwn.z <= 0.0 && q.z > 15.5 && q.z < 31.0 && q.y > 0.8 && q.y < 9.0) {      ${'' /* its piers: built in courses like the wall behind them */}
      vec2 pier = vlCourse(u, 0.78, 1.55, 0.3);
      k *= (0.84 + 0.26 * pier.y) * (1.0 - 0.55 * (1.0 - smoothstep(0.003, 0.010 + px, pier.x)) * wide);
      hgt += 0.010 * smoothstep(0.0, 0.03, pier.x);
    }
    hgt += 0.004 * vlN2(u * 6.0) * mid;
    if (vVlOwn.z > 0.0 && kind == ${FINISH.stone}.0) {                    ${'' /* a cut block: its arrises knocked round and pale, a chip out of one here and there, and a tone of its own */}
      bool new_ = q.z < -20.0 && q.x < -9.0 || q.x > 54.0 && q.z > 76.0 && q.z < 86.0;      ${'' /* the masons' own, in the yard and under the arch: not rubbed down yet */}
      float a_ = vlArris(q.y) - 0.010 * (vlN2(u * 13.0) - 0.4) - (new_ ? 0.055 : 0.030) * smoothstep(new_ ? 0.60 : 0.72, new_ ? 0.78 : 0.86, vlN2(u * 5.3 + 11.0));
      if (new_) {                                                          ${'' /* the point's furrows, slantwise, a hand's breadth at a time, and pits where it bit */}
        vec2 hand_ = floor(u * vec2(5.0, 7.0) + 0.6 * vlN2(u * 4.0)); float lean_ = 0.7 + 0.35 * (vlH2(hand_ + 5.0) - 0.5); float cut_ = u.x * lean_ + u.y + 0.010 * (vlN2(u * 19.0) - 0.5) + 0.02 * vlH2(hand_);
        float furrow = abs(fract(cut_ * 38.0) - 0.5) * 2.0; float struck = smoothstep(0.42, 0.62, vlN2(vec2(cut_ * 38.0, (u.x - u.y) * 9.0))) * smoothstep(0.03, 0.06, a_); float pit = smoothstep(0.74, 0.86, vlN2(u * 47.0));
        k *= 1.0 + (0.55 * (furrow - 0.55) * struck - 0.34 * pit) * mid; hgt += (0.0030 * furrow * struck - 0.003 * pit) * mid;
      }
      k *= (0.86 + 0.24 * vVlSeed.x) * (1.0 + (new_ ? 0.48 : 0.30) * (1.0 - smoothstep(0.004, 0.016 + px, a_)) * mid) * (1.0 - 0.16 * exp(-max(a_ - 0.012, 0.0) / 0.05) * mid);
      hgt += 0.010 * smoothstep(-0.004, 0.014, a_) * mid;
    }
    if (kind == ${FINISH.stone}.0 && vVlOwn.z <= 0.0 && abs(abs(q.x) - 26.8) < 0.75 && q.z > 32.0 && q.z < 80.0 && q.y < 0.08) {      ${'' /* the kerb along the fronts: splashed and dirty low down, its top polished where it is stepped on */}
      float splash_ = smoothstep(0.24, 0.0, up + 0.12 * (vlN2(vec2(along * 3.0, 4.0)) - 0.5)); if (side) k *= mix(vec3(1.0), vec3(0.62, 0.56, 0.47), 0.75 * splash_);
      if (!side) { k *= 1.0 + 0.14 * smoothstep(0.35, 0.65, vlF2(q.xz * 1.3)); vlGloss = -0.16; }
    }
    if (!side && wn.y > 0.0) k *= mix(vec3(1.0), vec3(0.70, 0.69, 0.60), 0.8 * smoothstep(0.45, 0.72, vlF2(q.xz * 1.3 + q.y)));
    float hollow = 1.0 - dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1)) / dot(vlClean, vec3(0.3, 0.6, 0.1));
    if (kind == ${FINISH.marble}.0) k *= mix(vec3(1.0), vec3(0.40, 0.34, 0.27), (q.z < 15.0 && q.z > -17.5 && dot(q.xz, q.xz) < 306.0 || q.z > 82.0 && q.z < 96.0 && abs(q.x - 16.0) < 5.0 ? 0.34 : 0.9) * smoothstep(0.10, 0.52, hollow + 0.16 * (body - 0.5)) * mix(0.35, 1.0, smoothstep(0.6, 1.6, q.y)));
    if (kind == ${FINISH.marble}.0 && q.z > 17.0 && q.z < 31.6 && abs(q.x) < 12.9 && q.y > 7.9) {
      if (q.y < 9.58) k *= mix(vec3(1.20, 1.19, 1.16), vec3(0.42, 0.37, 0.30), 0.78 * smoothstep(0.04, 0.42, hollow + 0.10 * (vlN2(u * 9.0) - 0.5)));      ${'' /* the capitals: pale at every tip, dark in every fold */}
      k *= 1.0 - 0.34 * (1.0 - smoothstep(0.003, 0.020, abs(q.y - 9.60)));               ${'' /* and the bed the beam lies on */}
    }
    if (q.y > 0.0 && q.y < 0.62 && q.z > 21.0 && q.z < 31.2 && abs(q.x) < 12.0) {                 ${'' /* a shaft's base: the bake left the hollow between its two rolls black, and the model's rolls have twenty-four sides */}
      diffuseColor.rgb = mix(diffuseColor.rgb, vlClean, 0.62); k = mix(vec3(0.93, 0.91, 0.87), k, 0.40); vlRise *= 0.15;
      if (q.y > 0.195) { vec2 o = normalize(q.xz - vlShaft(q.xz)); float s = q.y < 0.358 ? (q.y - 0.275) / 0.083 : q.y < 0.422 ? (0.390 - q.y) / 0.040 : (q.y - 0.5055) / 0.0835; s = clamp(s, -0.94, 0.94); if (abs(wn.y) > 0.97) s = wn.y; float l = sqrt(max(1.0 - s * s, 0.0)); vlTilt = vec3(o.x * l, s, o.y * l) - wn; }
    }
    dirt = 0.7; run = 1.0;
    #ifndef VL_DAY
    if (wn.y > 0.7 && q.y < 0.4) { vlMirror = 0.40 * smoothstep(0.35, 0.7, vVl.w / 255.0); vlGloss = -0.38; vlRipple = vec3(vlN2(q.xz * 7.0) - 0.5, 0.0, vlN2(q.xz * 7.0 + 9.0) - 0.5) * 0.09; }
    #endif
  } else if (${is('granite')}) {
    ${'' /* The porch's shafts: the storyboard's pale fluted stone, and the years on it: drums that do not quite match, their joints */}
    ${'' /* open, arrises knocked, water run grey down the flutes from the capital, dust and hands at the foot. */}
    float at = q.y / 2.3 + vVlSeed.x * 3.0; float drum_ = floor(at);
    float n = vlH2(vec2(drum_, floor(vVlSeed.x * 97.0)));
    float edge = min(fract(at), 1.0 - fract(at)) * 2.3;
    float bed = vlMap(vlMapA, VL_STONE, u / 1.3 + n * 11.0, ux / 1.3, uy / 1.3); vlRise += 0.006 * vlLast; float face = vlMap(vlMapB, VL_ROCK, u / 0.9 + n * 5.0, ux / 0.9, uy / 0.9); vlRise += 0.005 * vlLast;
    k *= mix(vec3(0.90, 0.88, 0.84), vec3(1.06, 1.05, 1.03), n) * mix(vec3(0.88, 0.84, 0.77), vec3(1.05), smoothstep(0.25, 0.70, vlF2(u * vec2(1.3, 0.35) + n)));
    k *= 1.0 + 0.55 * bed + 0.45 * face;
    k *= 1.0 - (q.z > 21.0 && q.z < 31.0 ? 0.0 : 0.55) * (1.0 - smoothstep(0.002, 0.005 + px, edge + 0.004 * (vlN2(u * 27.0) - 0.5))) * wide;
    k *= mix(vec3(1.0), vec3(0.60, 0.58, 0.55), 0.7 * smoothstep(0.50, 0.82, vlN2(vec2(along * 7.0, q.y * 0.22 + vVlSeed.x * 9.0))) * smoothstep(3.5, 9.4, q.y));
    hgt = -0.006 * (1.0 - smoothstep(0.0, 0.012, edge));
    dirt = 0.8;
    if (q.z > 21.0 && q.z < 31.0 && abs(q.x) < 12.0) {
      ${'' /* Grey granite, crystal by crystal, and the shade in each of its twenty-four flutes, whose arrises hands and carts have rubbed pale. */}
      vec2 o = q.xz - vlShaft(q.xz); float round_ = atan(o.x, o.y); float turn_ = round_ * 3.8197; float c = (fract(turn_) - 0.5) / 0.41;
      ${'' /* Twenty-four flutes, each a true hollow between two narrow flats, its ends round: how far over it a spot is, -1 to 1, and how deep. */}
      float end_ = clamp(1.0 - min(q.y - 0.74, 8.02 - q.y) / 0.069, 0.0, 1.0); float room_ = sqrt(max(1.0 - end_ * end_, 0.0)); float soft_ = 1.0 / 0.41 * px * 6.2 + 0.03;
      float in_ = smoothstep(room_ + soft_, room_ - soft_, abs(c)) * step(0.74, q.y) * step(q.y, 8.02); float deep = in_ * (0.35 + 0.65 * (1.0 - c * c));
      ${'' /* Nine tiles of the crystals go round it, and two of the large lumps: no seam down its back. */}
      vec2 l = vec2(round_ * 0.6016, q.y) + n * 7.0; vec2 lx = vec2(length(qx.xz), qx.y); vec2 ly = vec2(length(qy.xz), qy.y);
      float grain = textureGrad(vlVeins, l / 0.42, lx / 0.42, ly / 0.42).b; float lump = textureGrad(vlVeins, l / 1.89 + 0.4, lx / 1.89, ly / 1.89).b;
      k = mix(vec3(0.96), mix(vec3(dot(k, vec3(0.333))), k, 0.5), 0.50); k *= 1.0 - 0.34 * (1.0 - smoothstep(0.0015, 0.003 + px, edge)) * wide;
      k *= vec3(0.94, 0.925, 0.90) * (1.0 + 1.1 * (min(grain, 0.47) - 0.30) + 0.4 * (min(lump, 0.47) - 0.30)) * (1.0 + 0.45 * smoothstep(0.47, 0.72, grain));
      k *= mix(1.10, 0.60, deep); hgt = 0.0;
      ${'' /* No two shafts from one bed, nor two drums of a shaft; the foot is dark with hands and splashes, rain has run from under the capitals, and one or two were set again with paler stone. */}
      vec2 which_ = vlShaft(q.xz); float shaft_ = vlH2(which_ * 1.7); float drum_ = fract(n * 5.77 + shaft_ * 3.1);
      k *= mix(vec3(0.84, 0.80, 0.74), vec3(1.13, 1.13, 1.12), shaft_) * mix(0.86, 1.12, drum_) * mix(vec3(1.0), vec3(1.10, 1.0, 0.86), smoothstep(0.55, 0.95, fract(shaft_ * 7.3)));
      k *= mix(vec3(0.62, 0.58, 0.52), vec3(1.0), smoothstep(0.55, 2.3, q.y + 0.7 * (vlN2(vec2(round_ * 2.2, shaft_ * 40.0)) - 0.5)));
      k *= 1.0 - 0.40 * smoothstep(0.52, 0.78, vlN2(vec2(round_ * 4.6 + shaft_ * 30.0, q.y * 0.16))) * smoothstep(3.6, 8.2, q.y);
      float rain_ = smoothstep(0.50, 0.72, vlN2(vec2(round_ * 9.5 + shaft_ * 50.0, q.y * 0.11 + shaft_ * 9.0))) * smoothstep(0.4, 6.5, q.y + 2.0 * shaft_); k *= mix(vec3(1.0), vec3(0.66, 0.665, 0.67), 0.55 * rain_ * (0.6 + 0.8 * vlN2(vec2(round_ * 31.0, q.y * 1.3))));      ${'' /* and thin grey runs a long way down */}
      ${'' /* The model has a flute in four flat strips: its hollow is turned here, so the light goes round in it. */}
      vec2 r_ = normalize(o); vec2 n_ = normalize(r_ - 1.05 * in_ * c * vec2(r_.y, -r_.x));
      vlTilt = vec3(n_.x, wn.y, n_.y) - wn;
    }
  } else if (${is('tile')}) {
    float seed = vVlOwn.z > 0.0 ? vVlSeed.x : vlH2(floor(u / vec2(0.52, 0.62)));
    if (vVlOwn.z <= 0.0 && px > 0.0) {
      float a = dot(q.xz, normalize(vec2(-wn.z, wn.x) + vec2(1e-5, 0.0)));
      k -= 0.16 * vlRule(q.y / 0.26, 0.07) + 0.10 * vlRule(a / 0.34, 0.10);
    }
    k *= mix(vec3(0.46, 0.41, 0.42), vec3(1.16, 1.26, 1.24), seed);
    if (vVlOwn.z > 0.0) { float odd = fract(seed * 37.0); k *= odd > 0.955 ? vec3(1.55, 1.75, 1.80) : odd < 0.05 ? vec3(0.55, 0.52, 0.56) : vec3(1.0); }      ${'' /* one put in later, pale still, and one that was burnt */}
    float age = vlF2(q.xz * 0.9 + q.y * 0.6);
    k *= 0.80 + 0.36 * vlNoise(q * 3.1);
    float face = vlMap(vlMapB, VL_ROCK, u / 0.75, ux / 0.75, uy / 0.75); vlRise += 0.005 * vlLast;
    k *= 1.0 + 0.55 * face;
    vec3 grey = vlMoss * (0.75 + 0.5 * vlNoise(q * 17.0));
    diffuseColor.rgb = mix(diffuseColor.rgb, grey, 0.80 * smoothstep(0.38, 0.64, age) * smoothstep(0.32, 0.62, vlNoise(q * 8.0)));
    float crust = smoothstep(0.60, 0.70, vlNoise(q * 5.2 + 11.0) * 0.6 + vlNoise(q * 21.0) * 0.4);      ${'' /* lichen, pale and dry, in rounds */}
    #ifdef VL_DAY
    vec3 lichen = vec3(0.36, 0.35, 0.29);
    #else
    vec3 lichen = vec3(1.02, 1.24, 0.96) * dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1));      ${'' /* and after hours hardly paler than its tile, which is dark then: that same grey was white on it */}
    #endif
    diffuseColor.rgb = mix(diffuseColor.rgb, lichen * (0.8 + 0.4 * vlNoise(q * 60.0)), 0.55 * crust);
  } else if (${is('clay')}) {
    ${'' /* Thrown ware, unglazed. The potter's fingers went up it in close rings, deepest from the shoulder down, now deeper and now shallower, and a wet cloth */}
    ${'' /* wiped some of them out. The clay is close: grit no larger than sand. Lime has come out on it dry and pale, the foot stands in the damp and is */}
    ${'' /* dark, and what hands take it by is rubbed. No two came out of the kiln of one colour. */}
    bool own_ = vVlOwn.z > 0.0; float s = own_ ? vVlSeed.x : vlH2(floor(q.xz * 0.7)); float h = own_ ? vVlSeed.y : 0.5;
    vec3 n_ = vlTurned(wn, qx, qy); vlTilt = n_ - wn; float bend_ = vlBend(wn, qx, qy) * fine; bool stands = dot(vlTilt, vlTilt) > 0.0 || !own_;
    float tall = own_ ? vlTall(q.y) : 1.0; float y_ = own_ && !stands ? h * 5.4 * vVlOwn.z : q.y;      ${'' /* one on its side has its rings about itself still */}
    float turn_ = own_ ? atan(vVlOwn.x, vVlOwn.y) : along * 6.0; float walls_ = own_ ? smoothstep(0.96, 0.80, abs(wn.y)) : side ? 1.0 : 0.0;
    k *= mix(vec3(0.88, 0.85, 0.82), vec3(1.10, 1.17, 1.22), s) * (0.78 + 0.40 * vlNoise(q * 4.1)) * (0.93 + 0.14 * vlNoise(q * 15.0 + 3.0)) * mix(vec3(1.05, 0.98, 0.93), vec3(0.95, 1.02, 1.06), fract(s * 7.7));
    k *= mix(vec3(1.0), vec3(0.80, 0.70, 0.66), smoothstep(0.52, 0.74, vlNoise(q * vec3(5.0, 2.6, 5.0) + s * 30.0)));      ${'' /* where the fire caught it */}
    float ring = y_ / 0.0125 + 1.7 * vlN2(vec2(s * 30.0, y_ * 17.0)) + 0.5 * vlN2(vec2(turn_ * 0.9, y_ * 9.0 + s * 20.0)); float deep_ = smoothstep(0.24, 0.62, vlN2(vec2(y_ * 13.0, 3.0 + s * 9.0))) * (0.35 + 0.90 * vlNoise(q * vec3(8.0, 17.0, 8.0) + 11.0)) * (own_ ? smoothstep(0.97, 0.72, h) * 0.75 + 0.25 : 0.8) * walls_ * mix(1.0, 0.45, smoothstep(0.17, 0.23, vVlOwn.z));      ${'' /* a store jar was built up by hand and smoothed */}
    float groove = 0.5 - 0.5 * cos(6.2832 * ring); float near_ = 1.0 - smoothstep(0.0022, 0.0050, px);
    #ifndef VL_DAY
    deep_ *= 0.76;                                                  ${'' /* a lamp from one side makes twice as much of them as the sky does */}
    #endif
    hgt = 0.0010 * groove * deep_ * near_; k *= 1.0 - 0.15 * (1.0 - groove) * deep_ * near_; k *= 1.0 + 0.10 * (vlN2(vec2(y_ * 31.0, s * 9.0)) - 0.5) * walls_ * mid;
    float sand = vlNoise(q * 310.0); float grit_ = smoothstep(0.80, 0.90, vlNoise(q * 520.0 + 9.0)); k *= 1.0 + (0.24 * (sand - 0.5) - 0.28 * grit_) * fine; hgt += 0.00012 * sand * fine;
    float drip = own_ ? smoothstep(0.70, 0.80, vlN2(vec2(turn_ * 3.0 + s * 50.0, 5.0 + y_ * 0.6))) * smoothstep(0.30, 0.85, h) * walls_ : 0.0; k *= 1.0 - 0.10 * drip;
    float dust = 0.55 * vlNoise(q * 9.0 + 3.0) + 0.30 * vlNoise(q * 31.0) + 0.15 * sand; float bloom = smoothstep(0.46, 0.72, dust + 0.05 * groove * deep_ + 0.05 * smoothstep(0.62, 0.20, h) + 0.14 * smoothstep(0.1, 0.8, wn.y));
    float pale = dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(pale * 1.55) * vec3(1.10, 1.0, 0.86), 0.34 * bloom * (1.0 - drip));
    if (own_) k *= mix(vec3(0.52, 0.50, 0.50), vec3(1.0), smoothstep(0.0, 0.13, h + 0.10 * (vlNoise(q * 13.0 + 7.0) - 0.5)));
    k *= (1.0 + 0.24 * smoothstep(40.0, 160.0, bend_)) * (1.0 - 0.35 * smoothstep(-8.0, -50.0, bend_)); vlGloss = -0.20 * drip; dirt = own_ ? 0.15 : 0.4;
  } else if (${is('slate')}) {
    float seed = vVlOwn.z > 0.0 ? vVlSeed.x : vlH2(floor(vec2(u.x / 0.42 + 0.5 * mod(floor(u.y / 0.30), 2.0), u.y / 0.30)));
    k *= mix(vec3(0.66, 0.66, 0.70), vec3(1.08, 1.06, 1.06), seed);
    float face = vlMap(vlMapB, VL_ROCK, u / 1.3 + seed * 3.0, ux / 1.3, uy / 1.3); vlRise += 0.006 * vlLast;
    k *= 1.0 + 0.75 * face;
    bool board_ = up < 1.4 && abs(q.x) < 4.3 && q.z > 101.0 && q.z < 105.0;
    if (board_) {      ${'' /* the card seller's slate, written on and wiped: chalk rubbed into it in sweeps of a hand */}
      float wiped_ = vlF2(vec2(along * 2.1 + up * 1.3, up * 5.0 - along * 1.7) + 7.0) + 0.16 * (vlN2(vec2(along * 9.0 + up * 6.0, up * 46.0 - along * 30.0)) - 0.5); k *= 0.62;
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.42, 0.41, 0.39), 0.05 + 0.24 * smoothstep(0.40, 0.72, wiped_));
    } else diffuseColor.rgb = mix(diffuseColor.rgb, vlMoss, 0.42 * smoothstep(0.52, 0.72, vlF2(q.xz * 0.8 + q.y * 0.5)));
    vlGloss = -0.30 * seed;
    #ifndef VL_DAY
    k *= board_ ? 1.3 : mix(4.4, 1.25, smoothstep(-0.1, 0.45, dot(wn, vlSunDir)));      ${'' /* the aurora's sheen, on the slopes the moon does not reach */}
    #endif
  } else if (${is('wood')}) {
    ${'' /* The grain runs along the board: which way that is, the bake says; across it, whichever of the other two the face shows. */}
    bool upright = lies < 0.5 ? side : lies > 1.5 && lies < 2.5;
    vec2 g2 = upright ? u.yx : lies > 2.5 ? vec2(q.z, side ? q.y : q.x) : vec2(q.x, side ? q.y : q.z);
    vec2 gx = upright ? ux.yx : lies > 2.5 ? vec2(qx.z, side ? qx.y : qx.x) : vec2(qx.x, side ? qx.y : qx.z); vec2 gy = upright ? uy.yx : lies > 2.5 ? vec2(qy.z, side ? qy.y : qy.x) : vec2(qy.x, side ? qy.y : qy.z);
    if (vVlOwn.z > 0.0 && vlTall(q.y) < 2.0 * max(vVlOwn.z, vVlOwn.w)) {   ${'' /* a board that knows itself: along the longer of its sides, whichever way it is laid, and no two from one part of the plank */}
      bool long_ = vVlOwn.z >= vVlOwn.w; vec2 o = long_ ? vVlOwn.xy : vVlOwn.yx; vec2 ox = dFdx(o); vec2 oy = dFdy(o);
      g2 = vec2(o.x, side ? q.y : o.y) + vVlSeed.x * vec2(7.0, 3.0); gx = vec2(ox.x, side ? qx.y : ox.y); gy = vec2(oy.x, side ? qy.y : oy.y);
    }
    vec2 size = vec2(1.25, 0.5);
    float g = vlMap(vlMapA, VL_WOOD, g2 / size, gx / size, gy / size); vlRise += 0.006 * vlLast;
    float weather = vlF2(u * 0.9 + q.z * 0.3);
    k *= mix(vec3(0.70, 0.68, 0.68), vec3(1.30, 1.27, 1.24), weather);
    k *= 1.0 + 1.35 * g;
    float a_ = vlArris(q.y) + 0.010 * (vlN2(g2 * vec2(7.0, 45.0)) - 0.5); float bend_ = vlBend(wn, qx, qy) * mid;
    float rubbed = max((1.0 - smoothstep(0.002, 0.013, a_)) * mid, smoothstep(18.0, 90.0, bend_)); float palm = smoothstep(0.50, 0.75, vlN2(u * 3.1 + 40.0)) * exp(-vlSq((up - 0.95) / 0.45));
    k = mix(k, k * vec3(1.42, 1.38, 1.30) + 0.10, 0.85 * rubbed) * (1.0 - 0.40 * smoothstep(-6.0, -40.0, bend_)) * (1.0 - 0.18 * palm);
    vlGloss = -0.20 * max(rubbed, palm) - 0.10 * smoothstep(0.35, 0.7, weather);      ${'' /* its edges rubbed pale, polished where hands go */}
    if (upright && side) {                                                 ${'' /* boards stood on end: knots, with the grain bent round them; grey where the sun has had them, black and soft at the foot where rain splashes */}
      vec2 c_ = g2 * vec2(1.9, 7.5); vec2 id_ = floor(c_); float h_ = vlH2(id_ + 3.0); vec2 at_ = (fract(c_) - 0.5 - 0.5 * (vec2(fract(h_ * 13.7), fract(h_ * 31.1)) - 0.5)) / vec2(1.9, 7.5);
      float r_ = length(at_ * vec2(0.62, 1.0)) / (0.010 + 0.012 * fract(h_ * 57.0)); float knot = step(h_, 0.30) * mid;
      k *= 1.0 - knot * (0.62 * smoothstep(1.15, 0.75, r_) + 0.22 * smoothstep(3.2, 1.0, r_) * (0.5 + 0.5 * sin(r_ * 7.0)));
      hgt -= 0.0015 * knot * smoothstep(1.2, 0.8, r_) * fine;
    }
    if (side) {
      float high_ = up + 0.22 * (vlN2(vec2(along * 21.0, 3.0)) - 0.5) + 0.10 * (vlN2(vec2(along * 67.0, 9.0)) - 0.5); float foot_ = smoothstep(0.55, 0.02, high_); float silver = 0.22 + 0.40 * smoothstep(1.7, 0.45, high_) + 0.22 * smoothstep(0.5, 0.75, weather);
      vec3 old_ = vec3(dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15))) * vec3(1.16, 1.02, 0.90); diffuseColor.rgb = mix(diffuseColor.rgb, old_, upright ? silver : silver * smoothstep(0.9, 0.3, up));
      k *= mix(vec3(1.0), vec3(0.42, 0.42, 0.40), 0.75 * foot_);
    }
    dirt = 0.5;
  } else if (${is('bark')}) {
    ${'' /* A stone pine's: grey plates blushed with rose, flaked at their edges, in a net of dark cracks longer up than across. */}
    float ridge = vlMap(vlMapA, VL_STONE, u / 0.7, ux / 0.7, uy / 0.7); vlRise += 0.010 * vlLast;
    vec2 w = u + 0.050 * (vec2(vlN2(u * 13.0), vlN2(u * 13.0 + 31.0)) - 0.5) + 0.016 * (vec2(vlN2(u * 41.0), vlN2(u * 41.0 + 31.0)) - 0.5);
    float net = min(abs(vlN2(w * vec2(10.5, 2.6)) - 0.5), abs(vlN2(w * vec2(8.3, 4.9) + 17.0) - 0.5) + 0.05);
    float rift = (1.0 - smoothstep(0.0, 0.15 + 2.0 * px, net)) * wide * (0.45 + 0.75 * vlN2(u * 4.1 + 3.0)); float flake = vlN2(floor(w * vec2(7.5, 3.0)) + 5.0);
    k *= (0.92 + 1.0 * ridge) * mix(vec3(0.88, 0.95, 1.00), vec3(1.18, 1.06, 1.00), 0.6 * vlF2(u * 1.7) + 0.4 * flake) * (1.0 - 0.62 * rift) * (0.86 + 0.28 * vlN2(u * vec2(29.0, 17.0))) * (1.0 + 0.20 * smoothstep(0.06, 0.16, net) * mid);
    if (up < 2.3 && abs(abs(q.x) - 38.9) < 2.7 && abs(q.z - (q.x > 0.0 ? 40.5 : 65.4)) < 2.7) k = k * vec3(1.90, 1.45, 1.12) * (1.0 + 0.35 * rift);      ${'' /* the smith's logs and the taverns': dry bark is brown, where a tree's in the weather is grey, and under their roofs it was black */}
    hgt = -0.020 * rift + 0.004 * flake;
    dirt = 0.4;
  } else if (${is('gnarl')}) {
    ${'' /* An old olive's: grey ropes that wind round one another, deep dark clefts between them, and fine cracks along each. */}
    float turn_ = vlBend(wn, qx, qy) * mid; vec2 w = vec2(along + 0.42 * q.y + 0.10 * (vlN2(u * 2.1) - 0.5), q.y);
    float ropes = vlRope(w); float cleft = (1.0 - smoothstep(0.0, 0.34, ropes)) * wide;
    float hair = (1.0 - smoothstep(0.04, 0.30, abs(2.0 * vlN2(w * vec2(61.0, 6.0)) - 1.0))) * mid;
    float ridge = vlMap(vlMapB, VL_ROCK, u / 0.6, ux / 0.6, uy / 0.6); vlRise += 0.010 * vlLast;
    k *= (0.90 + 0.9 * ridge) * mix(vec3(0.82, 0.84, 0.84), vec3(1.16, 1.10, 1.00), vlF2(u * 1.3)) * (1.0 - 0.46 * cleft * (0.45 + 0.55 * vlN2(u * 3.3 + 9.0))) * (1.0 - 0.30 * hair) * (1.0 - 0.60 * smoothstep(-2.0, -22.0, turn_)) * (1.0 + 0.22 * smoothstep(4.0, 26.0, turn_));
    ${'' /* its slope by the pattern itself: taken from pixel to pixel, two by two, a lantern beside it drew every rope as a row of black stitches */}
    if (px < 0.026) { vec2 wx = vec2(ux.x + 0.42 * ux.y, ux.y); vec2 wy = vec2(uy.x + 0.42 * uy.y, uy.y); slope = 0.030 * (vec2(smoothstep(0.0, 0.5, vlRope(w + wx)), smoothstep(0.0, 0.5, vlRope(w + wy))) - smoothstep(0.0, 0.5, ropes)); }
    dirt = 0.5;
  } else if (${is('frond', 'sprig', 'needle', 'broad', 'blade')}) {
    #ifdef VL_CUT
    if (vlWhich > 0.5) {                                               ${'' /* a climber's leaf, large enough to be one: from behind the sun is in it, deeper and greener than on its face */}
    k = vec3(vlDeep) * mix(vec3(0.70, 0.84, 0.82), vec3(1.14, 1.06, 0.90), vlNoise(q * 2.3)) * (0.62 + 0.70 * vVlSeed.x);
    if (!gl_FrontFacing) { vlTurn = -1.0; k *= vec3(0.90, 1.06, 0.72); }
    } else if (vlSown) {
    bool silver = ${is('sprig')};                                    ${'' /* an olive leaf's back is pale, and nothing in its crown is black */}
    if (silver) vlDeep = mix(0.62, vlDeep, 0.55);
    k = vec3(vlDeep) * mix(vec3(0.80, 0.90, 0.94), vec3(1.10, 1.05, 0.92), vlNoise(q * 1.1)) * (0.78 + 0.40 * vVlSeed.x);
    if (kind == ${FINISH.needle}.0) k = vec3(vlDeep) * mix(vec3(0.84, 0.90, 0.70), vec3(0.98, 0.99, 0.74), vlNoise(q * 0.9)) * (0.88 + 0.22 * vVlSeed.x) * mix(0.74, 1.0, smoothstep(-0.35, 0.30, dot(wn, normalize(cameraPosition - q))));      ${'' /* the roof's sunny side, seen from under it, is the back of it */}
    #ifndef VL_DAY
    if (kind == ${FINISH.needle}.0 && (abs(q.x) > 72.0 || abs(q.z - 50.0) > 108.0)) k *= vec3(0.62, 0.60, 0.92);      ${'' /* a pine out in the country, dark as the trees round it: no lamp of the town's reaches it */}
    #endif
    if (silver && !gl_FrontFacing) k *= vec3(1.10, 1.14, 1.24);
    } else {
    k = vec3(vlDeep) * mix(vec3(0.62, 0.76, 0.78), vec3(1.18, 1.08, 0.86), vlNoise(q * 1.1)) * (0.66 + 0.60 * vVlSeed.x);
    if (${is('blade', 'needle')}) k = vec3(vlDeep) * mix(vec3(0.86, 0.90, 0.88), vec3(1.10, 1.06, 0.94), vlNoise(q * 1.1)) * (0.84 + 0.30 * vVlSeed.x);
    }
    if (kind == ${FINISH.frond}.0) k = vec3(mix(0.56, vlDeep, 0.72)) * mix(vec3(0.92, 0.95, 0.90), vec3(1.10, 1.06, 0.92), vlNoise(q * vec3(5.2, 0.8, 5.2))) * (0.92 + 0.14 * vVlSeed.x);      ${'' /* one tight skin, in furrows that run up it */}
    k *= vlLeaf;
    #endif
    vlThin = kind == ${FINISH.needle}.0 ? 0.0 : 0.55;
    #ifdef VL_CUT
    if (vlWhich > 0.5) {
      #ifdef VL_DAY
      vlThin = 1.5;
      #else
      vlThin = 0.6;                                                  ${'' /* a lantern before a leaf does not light its back as its face */}
      #endif
      vlGloss = vlWhich > 2.5 ? -0.16 : -0.08; }      ${'' /* laurel, lemon and acanthus have a polish */}
    #endif
    if (kind == ${FINISH.needle}.0) vlGloss = 0.35;      ${'' /* needles have no broad face to shine */}
  } else if (${is('crown')}) {
    #ifdef VL_DAY
    const vec3 OLIVE_ = vec3(1.55, 1.38, 2.05);
    #else
    const vec3 OLIVE_ = vec3(1.05, 1.25, 1.05);
    #endif
    float olive_ = step(2.3, vVlOwn.z) * step(vVlOwn.z, 3.25);
    k = vec3(vlDeep) * mix(mix(vec3(0.52, 0.70, 0.56), mix(vec3(1.05, 1.12, 0.66), vec3(1.62, 1.22, 0.74), smoothstep(0.55, 0.95, vVlSeed.x)), smoothstep(0.10, 0.60, vVlSeed.x)), OLIVE_, 0.85 * olive_) * 1.15;
    if (vVlOwn.z < 1.55) k = vec3(vlDeep) * vec3(0.62, 0.80, 0.62) * (0.85 + 0.35 * vVlSeed.x);      ${'' /* a cypress is dark whichever it is */}
    #ifdef VL_DAY
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.115, 0.145, 0.185), 0.40 * smoothstep(120.0, 300.0, length(q.xz - vec2(0.0, 50.0))));
    #else
    k *= vec3(1.35, 1.95, 1.90);
    #endif
  } else if (${is('blaze', 'mote')}) {
    vlPaint = vlBurn; vlLit = 1.0;
  } else if (${is('fall', 'spray', 'splash')}) {
    k = mix(vec3(0.95, 1.02, 1.06), vec3(1.80, 1.60, 1.48), vlDeep);
    #ifdef VL_DAY
    vlPaint *= 0.80 + 0.6 * vlDeep;
    #else
    vlPaint = vlPaint * (${is('fall')} ? 0.62 + 0.85 * vlDeep : 0.34 + 0.95 * vlDeep) + vec3(0.30, 0.34, 0.32) * smoothstep(0.75, 1.25, vlDeep);      ${'' /* the light is in the water: dim where it is a clear skin, bright where it breaks */}
    #endif
  } else if (${is('seal')}) {
    ${'' /* The disc in the pediment: a sun with sixteen rays by day, a leaded rose window after hours. */}
    vec2 c = vec2(q.x, q.y - 14.03); float r = length(c); float turn_ = atan(c.x, c.y) / 6.2832;
    float ray = abs(fract(turn_ * 16.0) - 0.5) * 2.0;
    float relief = (1.0 - smoothstep(0.30, 0.34, r)) + smoothstep(0.38, 0.42, r) * step(r, 0.92) * smoothstep(0.0, 0.5, ray - (r - 0.38) * 1.3) + smoothstep(0.98, 1.02, r) * 0.7;
    float lead = min(min(abs(r - 0.36), abs(r - 0.80)), min(abs(fract(turn_ * 12.0 + 0.5) - 0.5) / 12.0 * 6.2832 * r + step(r, 0.36), abs(r - 1.05)));
    float patina = vlF2(q.xy * 3.1);
    k *= mix(vec3(0.42, 0.46, 0.42), vec3(1.10, 1.04, 0.92), 0.35 * patina + 0.65 * clamp(relief, 0.0, 1.0));
    hgt = 0.05 * clamp(relief, 0.0, 1.0);
    vlPaint *= mix(0.05, 1.0, smoothstep(0.018, 0.034, lead)) * mix(vec3(0.62, 0.50, 1.0), vec3(1.0, 0.84, 0.62), step(r, 0.36) + step(0.80, r) * 0.7) * (0.40 + 0.55 * vlN2(vec2(floor(turn_ * 12.0), floor(r * 2.3)) * 7.3) ) * (1.0 - 0.35 * r);
    vlGloss = -0.1;
  } else if (${is('box')}) {
    ${'' /* Clipped box: leaves smaller than a finger nail, all in one face, each at its own slant with the dark between them. */}
    const float wide_ = 0.0085; vec2 g = u / wide_ + 0.9 * vec2(vlN2(u * 71.0), vlN2(u * 71.0 + 19.0));
    vec2 i_ = floor(g - 0.5); float near_ = 9.0; float who = 0.5;
    float far_ = smoothstep(0.42 * wide_, 1.0 * wide_, px);
    if (far_ < 1.0) for (int n = 0; n < 4; n += 1) {
      vec2 c = i_ + vec2(mod(float(n), 2.0), floor(float(n) * 0.5)); float h1 = vlH2(c + 0.5); float h2 = vlH2(c + 37.5); vec2 d = g - c - 0.5 - 0.80 * (vec2(h1, h2) - 0.5);
      float a = 6.2832 * h2; d = vec2(d.x * cos(a) + d.y * sin(a), 1.7 * (d.y * cos(a) - d.x * sin(a))); float far2 = dot(d, d) + 0.22 * h1;
      if (far2 < near_) { near_ = far2; who = h1; }
    }
    float leaf = mix((0.52 + 0.78 * who) * (1.0 - 0.72 * smoothstep(0.22, 0.95, near_)), 0.72, far_);
    ${'' /* and in sprays: some stand out of the cut and have the sun, between them it is deep. Only where it was cut last, along its upper edge, is it pale by day. */}
    float spray_ = vlNoise(q * 52.0) * 0.55 + vlNoise(q * 121.0) * 0.45;
    #ifdef VL_DAY
    k *= vec3(0.90, 0.92, 0.80) * leaf * mix(0.40, 1.46, smoothstep(0.28, 0.74, spray_)) * (0.84 + 0.32 * vlNoise(q * 6.5)) * mix(vec3(0.94, 1.0, 1.02), vec3(1.10, 1.04, 0.90), vlNoise(q * 1.7 + 4.0));
    k *= mix(vec3(0.98), vec3(1.20, 1.14, 1.0), smoothstep(0.30, 0.95, wn.y));
    #else
    k *= vec3(1.04, 1.04, 0.94) * leaf * mix(0.46, 1.60, smoothstep(0.28, 0.74, spray_)) * (0.80 + 0.40 * vlNoise(q * 6.5)) * mix(vec3(0.94, 1.0, 1.04), vec3(1.16, 1.08, 0.86), vlNoise(q * 1.7 + 4.0));
    #endif
    vlThin = 0.3; vlGloss = 0.10;
  } else if (${is('cap')}) {
    vec3 n_ = vlTurned(wn, qx, qy); vlTilt = n_ - wn; float up_ = smoothstep(-0.05, 0.95, n_.y);
    if (vlLit > 0.5) {
      ${'' /* A small mushroom that lights itself: the light is in its gills, comes through the thin of its rim, and leaves the crown dark. */}
      float under = smoothstep(0.05, -0.40, wn.y); float lines_ = 0.5 + 0.5 * cos(atan(n_.x, n_.z) * 26.0); float skin = 0.70 + 0.60 * vlNoise(q * 80.0);
      vec3 crown = vlPaint * vlPaint * (0.17 + 0.14 * skin) + vlPaint * skin * 1.15 * pow(1.0 - up_, 1.5) * (0.74 + 0.26 * lines_ * mid);
      vlPaint = mix(crown, vlPaint * (0.62 + 0.36 * lines_ * mid), under); vlLit = 1.0; vlGloss = -0.1;
    } else {
      ${'' /* A toadstool's skin: smooth and damp, deepest at its crown, thin at the rim, where it is drawn in fine lines and what shines under it comes through. */}
      float h = vVlOwn.z > 0.0 ? vVlSeed.y : 0.6; float a = atan(vVlOwn.x, vVlOwn.y); float rim = clamp(1.0 - h / 0.60, 0.0, 1.0);
      k *= mix(vec3(0.62, 0.58, 0.64), vec3(1.50, 1.42, 1.30), rim) * (0.80 + 0.40 * vlNoise(q * 5.0)) * (1.0 - 0.26 * rim * (0.5 + 0.5 * cos(a * 46.0)) * mid) * (0.95 + 0.10 * vlNoise(q * 90.0));
      vlGloss = 0.42 - 0.30 * rim; vlShine = 0.25;
      #ifndef VL_DAY
      vlPaint = diffuseColor.b > diffuseColor.r ? vec3(0.08, 0.62, 0.86) : vec3(0.92, 0.13, 0.48); vlLit = 0.42 * rim * rim * step(-0.2, wn.y);
      #endif
    }
  } else if (${is('leaf')}) {
    ${'' /* Leaves: a scatter of lit tips over dark, bent every way, so a lump of a tree takes the light as foliage. */}
    if (diffuseColor.r > diffuseColor.g) {                              ${'' /* the only ones redder than they are green: a bougainvillea's bracts, thin as paper */}
      float s = vVlSeed.x; float a = vlNoise(q * 9.0 + s * 17.0); float b = vlNoise(q * 31.0 + 5.0);
      k *= mix(vec3(0.62, 0.72, 0.66), vec3(1.34, 1.26, 1.02), smoothstep(0.22, 0.78, a)) * (0.80 + 0.36 * b) * (0.86 + 0.28 * s);
      k *= 1.0 + 0.22 * smoothstep(0.64, 0.80, vlNoise(q * vec3(58.0, 23.0, 58.0))) * mid;
      vlThin = 0.95; vlGloss = 0.12;
    } else {
    float a = vlNoise(q * 8.5); float b = vlNoise(q * 21.0 + 5.0); float c = vlNoise(q * 1.1);
    float leaf = mix(0.5, a * 0.55 + b * 0.45, 1.0 - smoothstep(0.05, 0.25, px));
    bool blade = vVlOwn.z > 0.0;
    if (blade) k *= mix(vec3(0.34, 0.42, 0.44), vec3(1.62, 1.50, 1.10), smoothstep(0.05, 0.95, vVlSeed.y)) * (0.90 + 0.2 * b);   ${'' /* a leaf: dark where it is held, light at its tip */}
    else k *= mix(vec3(0.15, 0.20, 0.17), vec3(0.42, 0.52, 0.36), leaf);                              ${'' /* the lump inside: mostly gaps */}
    k *= mix(vec3(0.82, 0.90, 0.86), vec3(1.18, 1.10, 0.92), c) * (0.78 + 0.44 * vVlSeed.x);
    vlThin = blade ? 0.8 : 0.1;
    }
  } else if (${is('water')}) {
    float t = vlTime;
    if (side) { float drop_ = vlN2(vec2(along * 40.0 + q.x * 9.0, q.y * 5.0 + t * 9.0)); k *= mix(vec3(0.72, 0.78, 0.80), vec3(1.7, 1.55, 1.45), smoothstep(0.35, 0.8, drop_)); }
    else {
      vec2 w = q.xz * 5.2;
      float far = length(q.xz - vec2(0.0, 55.0));
      float churn = vlN2(q.xz * 9.0 + vec2(t * 1.7, -t * 2.1)) * 0.6 + vlN2(q.xz * 23.0 - t * 3.0) * 0.4;
      float lands = abs(far - (q.y > 1.5 ? 1.32 : 2.22)); vec2 off_ = vec2(0.0); float tide = 0.0;
      if (q.x > 40.0) {                                                    ${'' /* the tank by the aqueduct: its trough has four lions' jets, the tank over it the fall. Its place, 65.2 along and 51.7 to 55.3 across, is east_water.py's TANK, US and lands (world-models/town/districts/): move both, here and in the trough's wet stone further down */}
        bool trough_ = q.y < 1.0; float lion_ = (clamp(floor((q.z - 65.2) / 1.64 + 2.0), 0.0, 3.0) - 1.5) * 1.64;
        off_ = trough_ ? q.xz - vec2(52.33, 65.2 + lion_) : (q.xz - vec2(55.32, 65.2)) * vec2(1.4, 0.7);
        lands = q.x > 51.7 && abs(q.z - 65.2) < 3.5 ? length(off_) : 9.0;
        vec2 warp_ = 0.11 * (vec2(vlN2(q.xz * 5.0 + vec2(t * 0.7, 3.0)), vlN2(q.xz * 5.0 + vec2(9.0, -t * 0.6))) - 0.5);
        float next_ = length(q.xz + warp_ - vec2(52.33, 65.2 + lion_ + (q.z > 65.2 + lion_ ? 1.64 : -1.64))) + (trough_ && abs(q.z - 65.2) < 2.46 ? 0.0 : 9.0); float near_ = length(off_ + warp_);
        float broken = 0.30 + 1.0 * vlN2(q.xz * 6.5 - off_ / max(lands, 0.05) * t * 1.1 + 20.0); float gust_ = 0.65 + 0.35 * sin(t * 2.3 + 3.0 * lion_);      ${'' /* a jet does not fall evenly, and its splash breaks its own rings */}
        tide = (sin(near_ * 68.0 - t * 11.0) * exp(-lands * 2.6) * smoothstep(0.05, 0.20, lands) * gust_ + 0.75 * sin(next_ * 59.0 - t * 10.0 + 1.3) * exp(-next_ * 1.5)) * broken * 0.8 * wide;      ${'' /* the rings that go out from where it falls */}
      }
      float foam = smoothstep(q.x > 40.0 ? 0.17 : 0.30, 0.0, lands + 0.24 * (churn - 0.35)) * smoothstep(0.42, 0.72, churn);
      float r1 = vlExact(w + vec2(t * 0.8, -t * 0.5)); float r2 = vlExact(w * 1.9 - vec2(t * 0.7, t * 0.9));
      float rings = 0.0; vec2 push = vec2(0.0);                            ${'' /* each drop's own ring, going out */}
      for (int i = 0; i < 2; i++) {
        vec2 g = q.xz * (i == 0 ? 2.3 : 3.4) + float(i) * 5.3; vec2 id = floor(g); float h = vlH2(id + 3.0 * float(i)); float beat = t * 0.9 + h * 9.0;
        vec2 to = fract(g) - 0.5 - 0.24 * (vec2(vlH2(id + floor(beat)), vlH2(id + floor(beat) + 9.0)) - 0.5); float r = length(to); float out_ = fract(beat);
        float wave = sin((r - out_ * 0.52) * 62.0) * smoothstep(0.13, 0.0, abs(r - out_ * 0.46)) * (1.0 - out_) * smoothstep(0.5, 0.40, r);
        rings += wave; push += to / max(r, 0.02) * wave;
      }
      rings = (q.x > 40.0 ? 0.0 : rings * exp(-lands * 1.1) * wide * 1.5) + tide; if (q.x > 40.0) push = vec2(0.0);      ${'' /* in the tank nothing falls but the jets */}
      float net = pow(1.0 - abs(2.0 * vlExact(q.xz * 2.6 + 0.45 * vec2(r1, r2) + t * 0.11) - 1.0), 2.6) * pow(1.0 - abs(2.0 * vlExact(q.xz * 3.7 - 0.40 * vec2(r2, r1) - t * 0.13 + 9.0) - 1.0), 1.6) * 1.5;      ${'' /* the light it throws on its floor */}
      vec2 tile_ = q.xz * 1.9 + 0.10 * (vec2(r1, r2) - 0.5); vec2 cell_ = fract(tile_);
      float floor_ = (0.80 + 0.30 * vlH2(floor(tile_))) * mix(0.72, 1.0, smoothstep(0.0, 0.05, min(min(cell_.x, 1.0 - cell_.x), min(cell_.y, 1.0 - cell_.y))));
      #ifdef VL_DAY
      k = vec3(0.46, 0.33, 0.185) * floor_ * (0.62 + 0.70 * net) * mix(0.70, 1.0, smoothstep(3.3, 2.4, far)) + vec3(0.27, 0.24, 0.21) * rings;
      k = mix(k, vec3(2.0, 1.18, 0.95), 0.62 * foam);
      #else
      if (q.x > 40.0 && q.y < 1.0) k *= 0.50;                                ${'' /* the trough lies under its own lamp */}
      k *= max(0.05 + 0.20 * floor_ + 1.05 * net * floor_ + 0.42 * rings + 1.1 * foam, 0.16);
      #endif
      hgt = 0.020 * r1 + 0.012 * r2;
      vlRipple = vec3(r1 - 0.5, 0.0, r2 - 0.5) * 0.17 + (vec3(push.x, 0.0, push.y) * 0.16 * exp(-lands * 1.1) + vec3(off_.x, 0.0, off_.y) / max(lands, 0.05) * 0.13 * tide) * wide;
    }
    vlMirror = 0.85;
    vlPaint *= k;
  } else if (${is('glaze', 'glass')}) {
    ${'' /* Glazed ware and glass. The glaze ran while it was hot: it lies dark and thick low down and in every hollow, thin and pale over a rim, */}
    ${'' /* and stops short of the foot, which is bare clay; it came out of the fire browner on one side, is worn dull where it is taken up, and close to it is crazed. */}
    vec3 v = normalize(cameraPosition - q); vec3 n_ = vlTurned(wn, qx, qy); vlTilt = n_ - wn; float faces = clamp(dot(n_, v), 0.0, 1.0); float bend_ = vlBend(wn, qx, qy) * fine;
    bool own_ = vVlOwn.z > 0.0; float h = own_ ? vVlSeed.y : 0.5; float s = vVlSeed.x; float turn_ = own_ ? atan(vVlOwn.x, vVlOwn.y) : along * 4.0;
    float cloud = vlNoise(q * vec3(23.0, 9.0, 23.0) + s * 40.0);
    if (${is('glass')}) {
      ${'' /* Roman glass, blown thin: what stands behind it is seen through it, bent aside near its edge, and tinted by as much glass as the eye goes */}
      ${'' /* through: little in the middle, a good deal at the edge and in the thick foot. Seeds in it, a dull skin of age here and there, a bright line where the lip was fired. */}
      vec3 off_ = n_ - v * dot(n_, v); vec3 behind = vlBehind(q, normalize(-v - 0.45 * dot(off_, off_) * off_));
      vec3 tint = mix(vec3(0.50, 0.84, 0.78), vec3(0.72, 0.80, 0.42), smoothstep(0.55, 0.70, fract(s * 3.7))); float rim = 1.0 - faces;
      float path_ = 0.60 + 0.35 * cloud + 0.5 * h + 3.2 * rim * rim * rim + 1.1 * (own_ ? smoothstep(0.10, 0.0, h) : 0.0) + 0.5 * smoothstep(-10.0, -60.0, bend_);
      vec3 seen = (behind * 0.86 + 0.012) * pow(tint, vec3(path_)); float seeds = smoothstep(0.86, 0.93, vlNoise(q * vec3(330.0, 190.0, 330.0) + s * 9.0)) * fine;
      seen *= 1.0 + 0.55 * seeds - 0.20 * smoothstep(0.80, 0.90, vlN2(vec2(turn_ * 9.0, q.y * 160.0))) * fine;
      float lip = own_ ? smoothstep(0.955, 0.985, h) : 0.0; seen += tint * 0.16 * lip * (0.35 + 0.65 * vVl.w / 255.0);
      float skin_ = smoothstep(0.42, 0.80, 0.5 * vlNoise(q * 27.0 + s * 70.0) + 0.5 * vlNoise(q * 120.0)) * (own_ ? 0.55 * fract(s * 9.1) + 0.10 : 0.2);
      #ifndef VL_DAY
      seen *= 0.75;
      #endif
      diffuseColor.rgb = mix(tint * 0.10, mix(vec3(0.40, 0.37, 0.28), vec3(0.34, 0.42, 0.42), cloud), 0.55 * skin_) * max(dot(diffuseColor.rgb, vec3(0.4, 1.0, 0.5)), 0.25);
      vlPaint = seen; vlLit = 0.80 * (1.0 - 0.55 * skin_); k = vec3(1.0); vlMirror = (1.0 - 0.5 * skin_) * mix(0.15, 1.0, smoothstep(0.08, 0.42, faces)); vlShine = 1.0 - 0.6 * skin_; vlGloss = -0.10 + 0.4 * skin_;
    } else {
      float tall = clamp(vlTall(q.y), 0.05, 1.2); float wave_ = 0.6 * sin(turn_ * 2.0 + s * 40.0) + 0.4 * sin(turn_ * 5.0 + s * 90.0);
      float ends = own_ && q.y < 1.9 ? min((0.017 + 0.005 * wave_) / tall, 0.16) : -1.0;                                 ${'' /* where the glaze stops: a finger above the foot, in one slow wave round the pot */}
      float soft_ = (0.0015 + px) / tall; float on = smoothstep(ends - soft_, ends + soft_, h);
      float runs = smoothstep(0.55, 0.80, vlN2(vec2(turn_ * 5.0 + s * 70.0, h * 1.3 + s * 5.0)));
      float thick = 0.50 * (1.0 - smoothstep(0.0, 0.75, h)) + 0.30 * cloud + 0.22 * runs + 0.35 * (1.0 - smoothstep(0.0, 0.055, h - ends)) + 0.35 * smoothstep(-14.0, -60.0, bend_);
      float thin = smoothstep(75.0, 210.0, bend_);
      k = mix(vec3(1.30, 1.24, 1.14), vec3(0.40, 0.41, 0.46), clamp(thick, 0.0, 1.0)) * (0.84 + 0.30 * s);
      k *= mix(vec3(1.0), vec3(1.18, 0.88, 0.70), 0.60 * smoothstep(0.36, 0.76, vlNoise(q * 9.0 + s * 60.0)));      ${'' /* the side the flame came round */}
      vec2 g = vec2(turn_ * 5.0, q.y * 62.0) + s * 60.0; float c1 = abs(vlN2(g) - 0.5); float c2 = abs(vlN2(g.yx * 1.7 + 31.0) - 0.5);
      float craze = max(1.0 - smoothstep(0.004, 0.030 + 14.0 * px, c1), 1.0 - smoothstep(0.004, 0.036 + 18.0 * px, c2)) * (1.0 - smoothstep(0.0006, 0.0028, px)) * smoothstep(0.35, 0.65, vlN2(g * 0.13 + 9.0));
      k *= 1.0 - 0.42 * craze;
      float worn = smoothstep(0.52, 0.86, 0.45 * vlNoise(q * 24.0 + s * 33.0) + 0.55 * vlNoise(q * 130.0) + 0.16 * thin) * (0.15 + 0.85 * thin) * mid; float chip = own_ ? smoothstep(0.76, 0.80, vlNoise(q * 60.0 + 5.0)) * smoothstep(0.94, 0.98, h) * mid : 0.0;
      float bare = max(max(0.55 * thin, 1.0 - on), max(0.20 * worn, chip));
      diffuseColor.rgb = mix(diffuseColor.rgb, vlBrick * vec3(1.20, 1.08, 0.90), bare); k = mix(k, vec3(1.0), bare);
      k *= 1.0 - 0.28 * (1.0 - smoothstep(0.0, 2.5 * soft_, abs(h - ends))) * step(0.0, ends);
      float fingers = vlN2(vec2(q.y * 190.0, s * 9.0)); k *= 1.0 + 0.16 * (fingers - 0.5) * mid;                                        ${'' /* the potter's fingers, round and round */}
      hgt = 0.0012 * on * smoothstep(0.0, 0.03, h - ends) + 0.0007 * fingers * (own_ ? 1.0 : 0.0);
      vlMirror = 0.80 * on * (1.0 - 0.75 * max(worn, chip)) * mix(0.20, 1.0, smoothstep(0.08, 0.42, faces)); vlShine = on * (1.0 - 0.7 * worn); vlGloss = mix(0.6, 0.35 * worn, on);
    }
  } else if (${is('phial')}) {
    ${'' /* A stoppered bottle, one piece that knows how far up itself a spot is: coloured liquor below a level of its own, with threads in it that lie */}
    ${'' /* deeper than the glass, a bright skin on the liquor, dark clear glass above it, pale where the glass turns away, and the light of a window down it. */}
    vec3 v = normalize(cameraPosition - q); vec3 r_ = normalize(vec3(v.z, 1e-4, -v.x)); vec3 n_ = vlTurned(wn, qx, qy); vlTilt = n_ - wn; float faces = min(abs(dot(n_, v)), 1.0); float across = dot(n_, r_);
    bool own_ = vVlOwn.z > 0.0; float h = own_ ? vVlSeed.y : 0.3; float s = vVlSeed.x; float tall = own_ ? vlTall(q.y) : 0.2; float aa = px / tall + 0.002;
    float level = 0.32 + 0.30 * fract(s * 17.3);
    float R = length(vVlOwn.xy); vec2 axis_ = normalize(wn.xz + 1e-5) * R;                                  ${'' /* from the bottle's middle to the spot */}
    float wet_ = 1.0 - smoothstep(level - aa, level + aa, h);
    float skin = 0.0; float s_ = (level - h) * tall / min(-v.y, -1e-3);                                     ${'' /* looked down on, the top of the liquor shows through the glass over it */}
    if (h > level && v.y > 0.02) { float in_ = length(axis_ - v.xz * s_); skin = 1.0 - smoothstep(R - 0.002 - px, R + px, in_); }
    vec3 m = q - v * R * (0.5 + 0.7 * faces); float w1 = vlNoise(m * vec3(26.0, 17.0, 26.0) + s * 50.0); float w2 = vlNoise(m * vec3(19.0, 7.0, 19.0) + 3.4 * w1 + s * 90.0);
    float band = fract(m.y * 13.0 + 0.9 * across + 2.1 * w1 + s * 7.0) - 0.5; float thread = (1.0 - smoothstep(0.004, 0.050 + 14.0 * px, abs(band))) * smoothstep(0.44, 0.66, w2) * mid;
    float motes = smoothstep(0.90, 0.97, vlNoise(m * 230.0)) * fine;
    float rim = pow(1.0 - faces, 2.2); float up_ = 1.0 - smoothstep(0.35, 0.75, abs(wn.y));
    float window_ = (exp(-vlSq((across + 0.56) / 0.075)) + 0.55 * exp(-vlSq((across - 0.70) / 0.040))) * up_ * smoothstep(0.02, 0.09, h) * (0.80 + 0.35 * vlN2(vec2(q.y * 40.0, s * 30.0)));
    float meniscus = exp(-vlSq((h - level) / (0.012 + aa))) * step(0.001, R);
    vec3 base = vlPaint;
    #ifdef VL_DAY
    ${'' /* By day it is honey, wine and oil in green glass: the day comes through it, in a stronger colour where the eye goes through more of it, brightest on the side away from the light and at the foot, */}
    ${'' /* and the empty glass over it shows what is behind. */}
    vec3 light_ = mix(base, vec3(0.95, 0.94, 0.84), 0.45); vec3 glass_ = mix(vec3(0.56, 0.80, 0.72), vec3(0.74, 0.78, 0.50), fract(s * 5.3));
    vec3 off_ = n_ - v * dot(n_, v); vec3 behind = vlBehind(q, normalize(-v - 0.45 * dot(off_, off_) * off_));
    float skin_ = smoothstep(0.40, 0.85, 0.45 * vlNoise(q * 31.0 + s * 70.0) + 0.55 * vlNoise(q * 140.0));
    float most_ = max(base.r, max(base.g, base.b)); vec3 hue = base / max(most_, 1e-3); float lit_ = 0.62 + 0.50 * smoothstep(-0.35, 0.85, across) * (1.0 - 0.4 * h / level) + 0.22 * smoothstep(level * 0.5, 0.0, h) + 0.16 * (w1 - 0.5);
    vec3 liquor = most_ * pow(hue, vec3(0.50 + 0.62 * faces)) * lit_ * mix(vec3(1.0), glass_, 0.15) + 0.06 * light_ * motes;
    vec3 clear_ = (behind * 0.86 + 0.018) * pow(glass_, vec3(0.8 + 2.6 * rim)) + glass_ * 0.035;
    #else
    vec3 light_ = mix(base, vec3(1.0), 0.62);
    vec3 deep_ = base * base * (0.55 + 0.45 * base);                    ${'' /* seen through more of itself the liquor is of a stronger colour, not a paler one */}
    vec3 liquor = mix(base, deep_, 0.80 * smoothstep(0.25, 0.95, faces) * smoothstep(level, level * 0.25, h)) * (0.42 + 0.50 * w1 + 0.12 * smoothstep(level * 0.5, level, h)) + 0.26 * light_ * thread + 0.40 * light_ * motes + 0.34 * light_ * rim;
    vec3 clear_ = base * (0.05 + 0.10 * smoothstep(level + 0.30, level, h)) + vec3(0.016, 0.014, 0.026) + light_ * (0.62 * rim + 0.10 * smoothstep(0.35, 0.75, rim));
    #endif
    vec3 c = mix(clear_, mix(liquor, light_, 0.26), skin * (1.0 - wet_)); c = mix(c, liquor, wet_);
    #ifdef VL_DAY
    c = mix(c, light_, 0.30 * meniscus); c *= 1.0 - 0.40 * smoothstep(0.62, 1.0, 1.0 - faces) * wet_; c += vec3(0.95, 0.96, 0.92) * window_ * 0.16 * (1.0 - 0.6 * skin_); c = mix(c, vec3(0.30, 0.31, 0.26) * (0.5 + 0.6 * faces), (0.22 - 0.14 * wet_) * skin_);
    #else
    c = mix(c, light_, 0.75 * meniscus); c += light_ * window_ * mix(0.55, 0.75, wet_);
    #endif
    vlPaint = c; diffuseColor.rgb = c; k = vec3(1.0);
    #ifdef VL_DAY
    diffuseColor.rgb *= 0.45; vlLit = mix(0.66, 0.72, wet_); vlMirror = 0.7 * (1.0 - 0.5 * skin_) * mix(0.10, 1.0, smoothstep(0.08, 0.42, faces)); vlShine = 1.0;
    #else
    vlLit = 0.94;
    #endif
    vlGloss = -0.10;
  } else if (${is('wicker')}) {
    ${'' /* Basketwork: withies in and out of upright stakes, each row over where the last went under. */}
    bool own_ = vVlOwn.z > 0.0; float turn_ = own_ ? atan(vVlOwn.x, vVlOwn.y) : 0.0; float R = own_ ? max(vVlOwn.z, 0.04) : 1.0;
    vec2 w = own_ && side ? vec2(turn_ * floor(R * 6.2832 / 0.036 + 0.5) / 3.14159 , q.y / 0.0105) : own_ ? vec2(turn_ * 9.0, length(vVlOwn.xy) / 0.0105) : vec2(along / 0.018, (side ? q.y : q.x) / 0.0105);
    w.y += 0.35 * (vlN2(vec2(w.x * 0.45, 3.0)) - 0.5); float row = floor(w.y); float f = (fract(w.y) - 0.5) * 2.0;
    float over = sin(3.14159 * (w.x + row)); float round_ = sqrt(max(1.0 - f * f, 0.0)); float n = vlH2(vec2(row, 7.0));
    float near_ = 1.0 - smoothstep(0.0018, 0.0055, px);
    float high = round_ * (0.55 + 0.45 * over);
    k *= mix(vec3(0.80), vec3(0.22, 0.19, 0.17) + vec3(1.02, 1.0, 0.96) * smoothstep(0.0, 0.85, high), near_) * mix(vec3(0.74, 0.60, 0.50), vec3(1.20, 1.16, 1.06), n);      ${'' /* some peeled, some with their red bark on */}
    k *= 1.0 + 0.30 * (vlN2(vec2(w.x * 2.0, w.y * 6.0)) - 0.5) * near_ + 0.35 * (vlN2(u * 9.0) - 0.5);
    hgt = 0.0042 * high * near_; vlGloss = -0.18 * high; dirt = 0.3;
  } else if (${is('straw')}) {
    ${'' /* Straw and rope: stalks laid most of one way, a few across them. */}
    vec2 g = vec2(u.x + 0.4 * u.y + 0.02 * vlN2(u * 11.0), u.y - 0.25 * u.x + 0.02 * vlN2(u.yx * 13.0));
    float a = vlN2(vec2(g.x * 15.0, g.y * 520.0)); float b = vlN2(vec2(g.y * 17.0 + 9.0, g.x * 470.0)); float top = smoothstep(0.45, 0.62, vlN2(u * 23.0 + 3.0));
    float stalk = mix(a, b, top);
    k *= mix(vec3(0.62, 0.58, 0.50), vec3(1.22, 1.18, 1.08), mix(0.55, smoothstep(0.15, 0.85, stalk), mid)) * (0.84 + 0.32 * vlF2(u * 5.0));
    hgt = 0.003 * stalk * mid; vlGloss = -0.10;
  } else if (${is('hay')}) {
    ${'' /* Hay and thatch: stalks at three slants, whichever lies uppermost, most of them running up. (straw is laid in squares: rope, a hat.) */}
    float s1 = vlN2(vec2(dot(u, vec2(0.970, 0.242)) * 430.0, dot(u, vec2(-0.242, 0.970)) * 9.0));
    float s2 = vlN2(vec2(dot(u, vec2(0.915, -0.403)) * 390.0 + 31.0, dot(u, vec2(0.403, 0.915)) * 11.0));
    float s3 = vlN2(vec2(dot(u, vec2(0.342, 0.940)) * 410.0 + 57.0, dot(u, vec2(-0.940, 0.342)) * 13.0));
    float stalk = max(max(s1, 0.96 * s2), 0.88 * s3);
    k *= mix(vec3(0.46, 0.41, 0.32), vec3(1.20, 1.16, 1.04), mix(0.62, smoothstep(0.42, 0.92, stalk), mid)) * (0.70 + 0.56 * vlF2(u * 1.9 + 3.0));
    hgt = 0.003 * stalk * mid; vlGloss = -0.10;
  } else if (${is('grit')}) {
    ${'' /* Loose sand and dug soil: grains, crumbs, damp in patches. */}
    float crumb = vlN2(u * 41.0 + 9.0); float grain = mix(0.5, 0.55 * vlN2(u * 330.0) + 0.45 * vlN2(u * 131.0 + 4.0), fine); float lump = vlF2(u * 2.7);
    float damp = smoothstep(0.46, 0.68, vlF2(u * 1.15 + 8.0) + 0.10 * (crumb - 0.5));
    k *= (0.55 + 0.80 * grain) * (0.70 + 0.52 * lump) * (1.0 - 0.15 * (1.0 - smoothstep(0.0, 0.60, crumb)) * mid) * mix(vec3(1.0), vec3(0.72, 0.68, 0.64), damp);
    hgt = 0.006 * (0.6 * crumb + lump) * mid; vlGloss = -0.12;
  } else if (${is('leather')}) {
    ${'' /* Leather: a pebbled grain, creases where it folds, rubbed pale along every edge and dark with hands. */}
    float bend_ = vlBend(wn, qx, qy) * mid; float grain = vlNoise(q * 460.0) * fine + 0.5 * (1.0 - fine);
    float crease = (1.0 - smoothstep(0.0, 0.045 + 6.0 * px, abs(vlNoise(q * vec3(31.0, 23.0, 31.0)) - 0.5))) * mid * smoothstep(0.40, 0.62, vlNoise(q * 8.0));
    float rubbed = clamp(max(smoothstep(25.0, 130.0, bend_), 1.0 - smoothstep(0.0, 0.007, vlArris(q.y))) + 0.55 * smoothstep(0.55, 0.80, vlNoise(q * 6.5 + 9.0)), 0.0, 1.0);
    k *= (0.66 + 0.55 * vlNoise(q * 4.7)) * (0.84 + 0.30 * grain) * (1.0 - 0.42 * crease);
    k = mix(k, vec3(1.75, 1.62, 1.42) * (0.8 + 0.4 * grain), 0.55 * rubbed);
    hgt = 0.0005 * grain - 0.0010 * crease; vlGloss = -0.14 * vlNoise(q * 9.0) + 0.14 * rubbed;
  } else if (${is('metal')}) {
    ${'' /* Iron: black from the fire, rust in blotches and in every angle, bright along the edges that are handled. */}
    float bend_ = vlBend(wn, qx, qy) * fine; vec3 v = normalize(cameraPosition - q);
    float rust = 0.88 * smoothstep(0.37, 0.78, 0.40 * vlNoise(q * 9.0) + 0.34 * vlNoise(q * 41.0) + 0.26 * vlNoise(q * 117.0) + 0.22 * smoothstep(-10.0, -60.0, bend_)); float hammer = vlNoise(q * 63.0);
    float bright = max(smoothstep(60.0, 260.0, bend_), 1.0 - smoothstep(0.0005, 0.0035, vlArris(q.y))) * mid;
    k *= (0.72 + 0.50 * hammer) * (1.0 + 1.5 * pow(1.0 - clamp(dot(wn, v), 0.0, 1.0), 3.0));
    #ifdef VL_DAY
    const vec3 rust_ = vec3(0.150, 0.066, 0.031);
    #else
    const vec3 rust_ = vec3(0.046, 0.023, 0.019);
    #endif
    diffuseColor.rgb = mix(diffuseColor.rgb, rust_, 0.80 * rust); k += vec3(1.9, 1.9, 2.0) * bright * (1.0 - 0.7 * rust);
    hgt = 0.0009 * hammer * fine + 0.0006 * rust; vlGloss = mix(-0.08 - 0.10 * bright, 0.42, rust);
  } else if (${is('bread')}) {
    ${'' /* A loaf: browned on top and darker still along each ridge, paler down its sides, its flour left in the cuts and on its shoulders. */}
    float bend_ = vlBend(wn, qx, qy) * mid; float crust = vlNoise(q * 26.0); float fine_ = vlNoise(q * 150.0);
    float hot = clamp(0.62 * wn.y + 0.32 + 0.55 * (crust - 0.5) + 0.30 * smoothstep(8.0, 60.0, bend_) + 0.30 * (vVlSeed.x - 0.5), 0.0, 1.0);
    k *= mix(vec3(1.22, 1.20, 1.10), mix(vec3(0.86, 0.66, 0.44), vec3(0.42, 0.24, 0.14), smoothstep(0.62, 1.0, hot)), smoothstep(0.10, 0.62, hot));
    float flour = clamp(smoothstep(-5.0, -34.0, bend_) + 0.75 * smoothstep(0.56, 0.74, vlNoise(q * 15.0 + 7.0)) * smoothstep(0.1, 0.8, wn.y), 0.0, 1.0) * (0.45 + 0.75 * fine_);
    float grey_ = dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(grey_ * 1.75) * vec3(1.02, 0.98, 0.90), 0.72 * flour); k = mix(k, vec3(1.0), 0.72 * flour);
    float split = (1.0 - smoothstep(0.0, 0.05 + 8.0 * px, abs(vlNoise(q * vec3(38.0, 20.0, 38.0) + 5.0) - 0.5))) * fine; k *= 1.0 - 0.30 * split * hot;
    k *= 0.90 + 0.20 * fine_; hgt = 0.0014 * crust + 0.0005 * fine_ - 0.0008 * split; vlGloss = -0.34 * hot * (1.0 - flour);
  } else if (${is('ware')}) {
    ${'' /* Whatever else is bought by weight (fish, wax, petals), soot and ash: no two of one tone, a gloss where it turns to the light. */}
    float cloud = vlNoise(q * 19.0); float speck = vlNoise(q * 170.0); vec3 v = normalize(cameraPosition - q); float turned = 1.0 - clamp(dot(wn, v), 0.0, 1.0);
    k *= (0.70 + 0.46 * cloud) * (1.0 + 0.22 * (speck - 0.5) * fine) * (0.84 + 0.32 * vVlSeed.x) * mix(vec3(1.06, 0.98, 0.90), vec3(0.95, 1.02, 1.05), fract(vVlSeed.x * 7.7));
    k *= 0.86 + 0.24 * smoothstep(-0.9, 0.6, wn.y); k += 0.22 * turned * turned;
    float most_ = max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b));
    #ifndef VL_DAY
    if (most_ < 0.02) k *= 0.6;
    #endif
    vlGloss = most_ < 0.02 ? 0.08 : -0.14 - 0.24 * cloud; vlThin = 0.25;      ${'' /* soot and charcoal are dull: by a fire's light their polish was gold */}
  } else if (${is('fruit')}) {
    ${'' /* Fruit, told apart by its paint: a plum in its bloom, rubbed off where it was picked; an apple red on the side the sun had and yellow-green on the other, */}
    ${'' /* streaked from its stalk; a peach with a blush, a seam and a nap; a lemon's or an orange's pores; and what is green. Smooth, each with its own sunny side. */}
    vec3 v = normalize(cameraPosition - q); bool own_ = vVlOwn.z > 0.0 && max(vVlOwn.z, vVlOwn.w) < 0.17; float near_ = own_ ? 0.0 : vlNoise(q * 7.0); float s = own_ ? vVlSeed.x : 0.5; float s2 = own_ ? fract(s * 7.7) : near_; float s3 = own_ ? fract(s * 31.3) : vlNoise(q * 6.0 + 19.0);
    vec3 n_ = vlTurned(wn, qx, qy); vlTilt = n_ - wn; float faces = clamp(dot(n_, v), 0.0, 1.0); float turned = 1.0 - faces; float lies_ = own_ ? s * 40.0 : 6.0 * vlNoise(q * 3.0 + 5.0);      ${'' /* one that is not told its place on itself has it by the way it faces, being round */}
    float most_ = max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b)); vec3 c_ = diffuseColor.rgb / max(most_, 1e-4);
    vec3 end_ = vec3(0.60 * cos(lies_), 0.80, 0.60 * sin(lies_)); vec2 o_ = own_ ? vVlOwn.xy / vVlOwn.zw : wn.xz; float h = own_ ? vVlSeed.y : 0.5 + 0.5 * dot(wn, end_); float turn_ = atan(o_.x, o_.y + 1e-5); float out_ = length(o_);
    float cloud = vlNoise(q * 24.0 + s * 40.0); float fog_ = vlNoise(q * 61.0 + s * 20.0);
    float sun_ = smoothstep(-0.80, 0.50, dot(o_, vec2(cos(lies_ + 1.0), sin(lies_ + 1.0))) + 0.45 * (h - 0.5) + 0.9 * (cloud - 0.5));
    float seam = own_ ? exp(-vlSq(out_ * vVlOwn.z * sin(0.5 * turn_) * 2.0 / 0.0022)) * smoothstep(0.02, 0.30, h) * fine : 0.0;
    float stem_ = own_ ? smoothstep(0.30, 0.02, out_) * smoothstep(0.70, 0.90, h) : smoothstep(0.970, 0.995, h) * mid; vec3 to = c_; float polish = 0.35;
    if (c_.b > 0.99) {
      float film = smoothstep(0.26, 0.58, 0.6 * cloud + 0.4 * fog_) * (0.55 + 0.45 * h);
      to = mix(mix(vec3(0.70, 0.10, 0.34), vec3(0.26, 0.09, 0.55), sun_), vec3(1.30, 1.45, 2.25), 0.46 * film) * (1.0 - 0.40 * seam); polish = 0.60 * (1.0 - 0.8 * film);
    } else if (c_.g > 0.99) {
      to = mix(c_ * vec3(0.72, 0.92, 0.80), c_ * vec3(1.35, 1.12, 1.05), sun_ * (0.35 + 0.65 * s2)); polish = 0.40;
      if (c_.b < 0.14) {                                                   ${'' /* stone-melon: dark bands from end to end, ragged at their edges. It stands on its end, so the way it faces says where on it a spot is */}
        float band = abs(fract(atan(wn.x, wn.z) * 1.7507 + 0.16 * (vlNoise(q * 34.0 + s * 9.0) - 0.5) + 0.10 * (fog_ - 0.5)) - 0.5) * 2.0; to = mix(vec3(0.20, 0.42, 0.10), vec3(0.80, 1.00, 0.32), max(smoothstep(0.42, 0.62, band), smoothstep(0.90, 0.99, abs(wn.y)))); polish = 0.55;
      }
    } else if (c_.g > 0.42) {
      float ripe = smoothstep(0.42, 0.62, 0.7 * vlN2(q.xz * 1.3 + 7.0) + 0.3 * s2); to = mix(vec3(1.05, 0.76, 0.105), vec3(1.05, 0.62, 0.065), ripe) * (0.84 + 0.20 * sun_);
      hgt = -0.00016 * smoothstep(0.50, 0.75, vlNoise(q * 390.0)) * fine; to = mix(to, vec3(0.42, 0.44, 0.08), 0.55 * stem_); polish = 0.50;
    } else if (c_.g > 0.20) {
      to = mix(vec3(1.06, 0.47, 0.105), vec3(0.74, 0.085, 0.050), smoothstep(0.05, 0.85, sun_)) * (1.0 - 0.38 * seam) * (1.0 + 0.40 * turned * turned); polish = 0.05;      ${'' /* the nap is pale where it is seen along */}
    } else {
      float streak = vlN2(vec2(turn_ * 8.0 + s * 50.0, h * 1.6)); float green_ = (1.0 - smoothstep(0.02, 0.46, sun_ + 0.55 * (streak - 0.5))) * smoothstep(0.66, 0.56, s3);
      to = mix(mix(vec3(0.56, 0.030, 0.016), vec3(0.98, 0.130, 0.040), 0.65 * streak + 0.35 * cloud), vec3(0.92, 0.50, 0.07), 0.85 * green_); to = mix(to, vec3(0.62, 0.42, 0.10), 0.7 * stem_);
      to *= 1.0 + 0.30 * smoothstep(0.86, 0.94, vlNoise(q * 210.0)) * fine; polish = 0.52;
    }
    if (own_) to = mix(to, vec3(0.26, 0.17, 0.08), smoothstep(0.17, 0.10, out_) * smoothstep(0.84, 0.90, h));      ${'' /* the stalk, or where it was */}
    else to = mix(to, vec3(0.22, 0.15, 0.07), 0.8 * smoothstep(0.990, 0.997, h) * mid);
    #ifndef VL_DAY
    to = mix(to, c_, 0.35);
    #endif
    vec2 way_ = abs(q.x) > 20.0 && q.z > 31.0 && q.z < 81.0 ? vec2(-sign(q.x), 0.0) : normalize(vec2(0.0, 55.0) - q.xz + 1e-3); vec3 gleam = normalize(v + normalize(vec3(way_.x, 0.9, way_.y)));      ${'' /* the light of the open side, on a smooth skin */}
    to += vec3(0.75, 0.72, 0.66) * polish * (0.8 * pow(max(dot(n_, gleam), 0.0), 60.0) + 0.05 * pow(max(dot(n_, gleam), 0.0), 9.0));
    diffuseColor.rgb = most_ * to * (0.80 + 0.34 * s2) * (0.88 + 0.20 * cloud);
    k *= 0.72 + 0.34 * smoothstep(-0.9, 0.5, wn.y); 
    vlMirror = polish * mix(0.15, 1.0, smoothstep(0.10, 0.45, faces)); vlShine = polish; vlGloss = -0.10 - 0.55 * polish; vlThin = 0.12;
  } else if (${is('cheese')}) {
    ${'' /* A sheep's cheese: a brown or a straw rind with the ridges of the basket it was pressed in, some mould on it; the cut close and ivory, yellower toward the rind, with a crack or two. */}
    bool own_ = vVlOwn.z > 0.0; float s = vVlSeed.x; float h = own_ ? vVlSeed.y : 0.5; float r = own_ ? length(vVlOwn.xy) / max(vVlOwn.z, 0.001) : 0.0; bool round_ = own_ && abs(vVlOwn.z - vVlOwn.w) < 0.08 * vVlOwn.z;
    bool all_ = diffuseColor.b < 0.32 * diffuseColor.r; bool sold_ = q.z > 36.0 && q.z < 76.0 && (q.x < -12.0 || q.x > 27.0); float bent_ = vlBend(wn, qx, qy);      ${'' /* a loaf's crumb is of this paint too, and has no rind: only on the stalls and in the shops, where it is round */}
    float rind = all_ ? 1.0 : round_ ? (side ? smoothstep(0.80, 0.86, r) : 1.0) : !sold_ ? 0.0 : side ? smoothstep(2.0, 5.0, bent_) : 0.65; float cloud = vlNoise(q * 21.0 + s * 30.0); float speck = vlNoise(q * 230.0);
    float ridge = 0.5 + 0.5 * sin((side ? q.y : r * vVlOwn.z) * 820.0 + 1.6 * vlNoise(q * 40.0)); float shows = rind * (1.0 - smoothstep(0.0030, 0.0062, px));
    float crack = (1.0 - smoothstep(0.0, 0.035 + 14.0 * px, abs(vlNoise(q * vec3(17.0, 34.0, 17.0) + s * 12.0) - 0.5))) * smoothstep(0.64, 0.76, vlNoise(q * 11.0 + 4.0)) * fine;
    float near_ = own_ ? smoothstep(0.20, 0.0, min(h, 1.0 - h)) : 0.0;
    vec3 cut = vec3(1.0, 0.97, 0.92) * (0.92 + 0.12 * cloud) * mix(vec3(1.0), vec3(0.88, 0.72, 0.46), near_) * (1.0 - 0.16 * crack) * (1.0 + 0.06 * (speck - 0.5) * fine);
    if (!own_) s = vlNoise(vec3(q.x * 4.0, q.y * 16.0, q.z * 4.0)); vec3 crust = s < 0.30 ? vec3(0.30, 0.19, 0.11) : s < 0.72 ? vec3(0.62, 0.40, 0.19) : vec3(0.86, 0.70, 0.42); if (all_) crust *= vec3(1.88, 2.58, 4.40);      ${'' /* stone-rind is rind all over, and painted as brown as it is */}
    crust *= (0.72 + 0.46 * cloud) * (1.0 - 0.34 * ridge * shows) * (1.0 - 0.25 * smoothstep(0.70, 0.85, vlNoise(q * 120.0)) * fine); crust = mix(crust, vec3(0.62, 0.62, 0.56), 0.45 * smoothstep(0.60, 0.80, vlNoise(q * 33.0 + 11.0)));
    k *= mix(cut, crust, rind) * (0.80 + 0.26 * smoothstep(-0.9, 0.5, wn.y)); hgt = -0.0007 * ridge * shows - 0.0005 * crack * (1.0 - rind); vlGloss = mix(-0.22, -0.10, rind); vlThin = 0.10;
  } else if (${is('paper')}) {
    ${'' /* Papyrus: strips laid across strips, tan and dull, browner in patches and where a roll's edges are worn. */}
    float a = vlN2(u * vec2(11.0, 560.0)); float b = vlN2(u * vec2(560.0, 11.0) + 9.0); vec3 lay_ = vec3(0.64 * q.x + 0.48 * q.y - 0.60 * q.z, -0.60 * q.x + 0.80 * q.y, 0.48 * q.x + 0.36 * q.y + 0.80 * q.z); lay_ += 0.022 * sin(lay_.yzx * 41.0 + 1.7 * sin(lay_.zxy * 23.0));      ${'' /* turned out of the paper's own lines and bent, or the stains on a flat sheet are squares */}
    float age = 0.56 * vlNoise(lay_ * 7.0) + 0.28 * vlNoise(lay_ * 17.0 + 5.0) + 0.16 * vlNoise(lay_ * 43.0); float bend_ = vlBend(wn, qx, qy) * fine;
    k *= mix(vec3(0.66, 0.55, 0.40), vec3(1.08, 1.05, 0.98), smoothstep(0.22, 0.70, age)) * (1.0 + (0.20 * (a - 0.5) + 0.14 * (b - 0.5)) * fine) * (0.90 + 0.20 * vVlSeed.x);
    k *= mix(vec3(1.0), vec3(0.58, 0.46, 0.34), 0.65 * smoothstep(30.0, 170.0, bend_)) * (1.0 - 0.45 * smoothstep(-10.0, -60.0, bend_)); k *= 0.84 + 0.20 * smoothstep(-0.9, 0.5, wn.y);
    if (q.x > 20.0 && q.z > 63.5 && q.z < 75.0) { diffuseColor.rgb *= vec3(1.20, 1.52, 2.30); k = mix(vec3(dot(k, vec3(0.33))), vec3(1.0), 0.45); }      ${'' /* the baker's is flour */}
    hgt = 0.00010 * (a + b) * fine; vlGloss = 0.06; vlThin = 0.30;
  } else if (${is('painted')}) {
    ${'' /* Painted boards: brush marks along the grain, the paint gone from the edges and at the height of a hand, and lifting in flakes that follow the grain. */}
    bool upright = side && (vVlOwn.z <= 0.0 || vlTall(q.y) > 2.0 * min(max(vVlOwn.z, vVlOwn.w), 0.5)); vec2 g2 = upright ? u.yx : u; vec2 gx = upright ? ux.yx : ux; vec2 gy = upright ? uy.yx : uy; vec2 size = vec2(1.25, 0.5);
    if (!side && vVlOwn.w > vVlOwn.z) { g2 = u.yx; gx = ux.yx; gy = uy.yx; }
    float g = vlMap(vlMapA, VL_WOOD, g2 / size, gx / size, gy / size);
    float edge = 1.0 - smoothstep(0.0, 0.016, vlArris(q.y) + 0.008 * (vlN2(g2 * vec2(9.0, 60.0)) - 0.5)); edge = max(edge, smoothstep(30.0, 160.0, vlBend(wn, qx, qy) * mid));
    float flake = 0.62 * vlN2(g2 * vec2(3.4, 21.0) + 5.0) + 0.38 * vlN2(g2 * vec2(13.0, 74.0)); float hands = exp(-vlSq((up - 1.05) / 0.35));
    float gone = flake + 0.34 * edge + 0.07 * hands + 0.10 * smoothstep(0.35, 0.0, up) - 0.30 * g;
    if (vVlOwn.z > 0.0 && max(vVlOwn.z, vVlOwn.w) < 0.16 && vlTall(q.y) < 0.45) gone = min(gone, 0.62 + 0.10 * edge);      ${'' /* a book or a box is kept indoors: rubbed at its edges, and no more */}
    if ((abs(q.x) > 27.15 && q.z > 36.0 && q.z < 79.0 && up < 4.4) || (up > 6.0 && q.z > 84.0 && q.z < 90.0 && q.x > 11.0)) gone -= 0.17 * (1.0 - edge) * (1.0 - 0.45 * hands);      ${'' /* a shop's panels and a temple's ceiling are out of the weather, and somebody's pride */}
    float bare = smoothstep(0.700, 0.712 + 2.0 * px, gone); float lifted = smoothstep(0.660, 0.700, gone) * (1.0 - bare); float under_ = smoothstep(0.735, 0.712, gone) * bare;
    float brush = vlN2(g2 * vec2(3.0, 420.0)) - 0.5; float weather = vlF2(u * 1.1 + 3.0);
    k *= mix(vec3(0.74, 0.74, 0.76), vec3(1.14, 1.12, 1.08), weather) * (1.0 + 0.14 * brush * fine + 0.35 * g) * (1.0 + 0.22 * lifted * mid);
    #ifdef VL_DAY
    vec3 wood_ = vec3(0.300, 0.190, 0.105);
    #else
    vec3 wood_ = vec3(0.105, 0.066, 0.058);
    #endif
    diffuseColor.rgb = mix(diffuseColor.rgb, wood_, bare); k = mix(k, vec3(0.92 + 1.35 * g) * mix(1.0, 0.55, under_ * mid), bare);
    vlRise += 0.006 * vlLast * mix(0.35, 1.0, bare); hgt = 0.0011 * (1.0 - bare) + 0.0002 * brush * fine; vlGloss = mix(-0.22, 0.05, bare); dirt = 0.5;
  } else if (${is('bronze', 'brass')}) {
    float patina = kind == ${FINISH.brass}.0 ? 0.5 : 0.62 * vlNoise(q * vec3(5.5, 1.4, 5.5)) + 0.38 * vlNoise(q * vec3(13.0, 5.0, 13.0));      ${'' /* in space, so a bowl has no seam down it */}
    if (${is('brass')}) {
      ${'' /* The way line (index.js wayLine()): plates let into the paving, each its own tone, a rubbed field between two cut lines, a bead down either edge */}
      ${'' /* that catches what light there is, two countersunk screws at each end; dark only where a cloth does not reach, at the joints and the edges. After hours */}
      ${'' /* the light is in the field. A plate knows its place on itself; a cast corner is square, and the ring's plates, told by their length, are bent. */}
      vec2 o = vVlOwn.xy; vec2 h = vVlOwn.zw; float turn_ = atan(q.x, q.z - 55.0) * 4.45634; bool bent = abs(h.y - 0.65) < 0.004; float more = h.y - h.x; bool corner = abs(more) < 0.002; bool meets = more > 0.002 && more < 0.010;
      float off_ = bent ? length(q.xz - vec2(0.0, 55.0)) - 5.4 : corner ? max(o.x, o.y) : o.x; vec2 a_ = abs(o); bool opens = bent && off_ > 0.0 && abs(q.x) < h.x;      ${'' /* where branches leave it the field runs on into theirs, and the beads turn the corner */}
      if (opens) off_ = min(off_, abs(q.x)); if (meets && (more > 0.006 || o.x > 0.0)) off_ = min(a_.x, a_.y);
      float x = abs(off_); float rim = h.x - x;
      float at = bent ? (opens ? 5.4 + h.x - length(q.xz - vec2(0.0, 55.0)) : abs(fract(turn_) - 0.5) * 1.2118) : corner ? h.x + min(o.x, o.y) : meets ? min(h.y - a_.y, more > 0.006 ? h.x - a_.x : h.x - o.x) : h.y - a_.y;
      float ln = (bent ? turn_ * 1.2118 : o.y) + vVlSeed.x * 60.0;
      vec3 over_ = cross(qy, wn) * dFdx(off_) + cross(wn, qx) * dFdy(off_); over_ *= sign(dot(qx, cross(qy, wn))) / max(length(over_), 1e-9);
      float bead = (x - 0.092) / 0.010; float round_ = max(1.0 - bead * bead, 0.0); float swell = 2.4 * bead * round_ * (1.0 - smoothstep(0.0016, 0.0055, px));
      float brushed = vlN2(vec2(off_ * 620.0, ln * 2.1)) - 0.5; float broad = vlF2(vec2(off_ * 5.0, ln * 4.0));      ${'' /* its tone lies in blotches, as a patina does: in long streaks it was a board's grain */}
      float pitted = vlMap(vlMapB, VL_ROCK, u / 0.37, ux / 0.37, uy / 0.37); vlRise += 0.0008 * vlLast;
      float seam = 1.0 - smoothstep(0.0012, 0.0026 + px, at); float cutline = max(0.45 * (1.0 - smoothstep(0.0008, 0.0020 + px, abs(x - 0.079))), 1.0 - smoothstep(0.0015, 0.003 + px, rim));
      vec2 s_ = vec2(at - 0.045, x - 0.050); float to_ = length(s_); float screw = corner || meets || opens || h.y < 0.09 ? 0.0 : max(1.0 - smoothstep(0.0012, 0.003 + px, abs(to_ - 0.010)), (1.0 - smoothstep(0.001, 0.0025 + px, abs(s_.x * 0.8 + s_.y * 0.6))) * step(to_, 0.009));
      float grime = clamp(exp(-rim / 0.008) + 0.8 * exp(-at / 0.014) + 0.5 * exp(-abs(x - 0.079) / 0.004) + 0.5 * smoothstep(0.62, 0.80, broad), 0.0, 1.0) * mid;
      float rubbed = smoothstep(0.100, 0.040, x) * smoothstep(-0.40, 0.65, broad); rubbed = max(rubbed, 0.9 * round_);
      k = mix(vec3(0.20, 0.17, 0.12), vec3(0.47, 0.35, 0.16), rubbed) * (0.86 + 0.28 * vVlSeed.x) * (1.0 + 0.55 * pitted + 0.05 * brushed * fine);
      k = mix(k, vec3(0.34, 0.40, 0.52), 0.62 * grime) * (1.0 - 0.72 * max(max(seam, cutline), screw) * min(1.0, 0.004 / px + 0.3));
      #ifdef VL_DAY
      vlMetal = mix(vec3(0.26, 0.18, 0.08), vec3(0.62, 0.40, 0.14), rubbed) * (1.0 - 0.75 * grime) * (1.0 - 0.8 * max(seam, cutline)); vlMirror = 1.0;
      vlRipple = over_ * (brushed * 0.018 * fine + off_ * 0.85 + sign(off_) * swell * 0.75) + cross(wn, over_) * ((broad - 0.5) * 0.07 + (vVlSeed.x - 0.5) * 0.05); vlTilt = vlRipple * 0.7;
      #else
      float shut = smoothstep(0.077, 0.081, x) * wide;                    ${'' /* the light is behind glass in the field, held by the bronze either side of it */}
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.24, 0.135, 0.12), shut); vlLit *= 1.0 - 0.86 * shut; vlPaint *= mix(1.0, 1.0 - 0.30 * smoothstep(0.030, 0.077, x), wide) * (1.0 - 0.75 * screw);
      #endif
      vlGloss = mix(-0.06, -0.20, rubbed) + 0.2 * grime; hgt = -0.0016 * seam;
      vlPaint *= (1.0 - 0.6 * seam * wide) * (0.90 + 0.2 * broad);
    } else {
      k *= mix(vVlOwn.z > 0.0 && vVlOwn.z < 0.045 ? vec3(0.84, 0.76, 0.66) : vec3(0.62, 0.86, 0.80), vec3(1.14, 1.04, 0.92), smoothstep(0.34, 0.62, patina));
      k *= 0.84 + 0.32 * vlNoise(q * vec3(12.0, 2.5, 12.0));
      if (vVlOwn.z > 0.0 && vVlOwn.z < 0.045) {                          ${'' /* a coin: a beaded rim, a head on it, and no two struck true */}
        vec2 at = vVlOwn.xy / vVlOwn.z; float r = length(at); vec2 h_ = at - 0.10 * (vec2(vVlSeed.x, fract(vVlSeed.x * 7.3)) - 0.5);
        float which = fract(vVlSeed.x * 23.1); h_ = vec2(h_.x * cos(which * 40.0) + h_.y * sin(which * 40.0), h_.y * cos(which * 40.0) - h_.x * sin(which * 40.0));
        float head = which < 0.40 ? min(length((h_ - vec2(0.03, -0.12)) * vec2(1.12, 0.92)) - 0.33, max(abs(h_.x + 0.06) - 0.15 - 0.16 * h_.y, abs(h_.y - 0.33) - 0.24)) : which < 0.66 ? abs(length(h_) - 0.45) - 0.07 - 0.05 * sin(atan(h_.x, h_.y) * 14.0) : which < 0.84 ? min(max(abs(h_.y - 0.24) - 0.10, abs(h_.x) - 0.42 + 0.5 * h_.y), max(abs(h_.x) - 0.045, abs(h_.y + 0.12) - 0.36)) : 0.2;
        float die = smoothstep(0.06, -0.06, head + 0.10 * (vlN2(at * 4.0 + vVlSeed.x * 50.0) - 0.4)) + smoothstep(0.80, 0.86, r) * (0.75 + 0.25 * sin(atan(at.x, at.y) * 26.0)) + 0.35 * smoothstep(0.05, 0.0, abs(r - 0.68)) * step(0.4, vlN2(at * 9.0 + 5.0));
        k *= mix(0.62, 1.16, clamp(die, 0.0, 1.0)) * (0.74 + 0.50 * fract(vVlSeed.x * 13.7)); hgt = 0.0016 * die; vlGloss = -0.12;
      }
      hgt = 0.002 * vlN2(u * 24.0) * fine;
      ${'' /* What is round it shows in the metal, in the metal's own colour: clear where it is rubbed, green and dull in the hollows. */}
      float bend_ = vlBend(wn, qx, qy) * fine; float hollow_ = clamp(smoothstep(-6.0, -45.0, bend_) + 0.32 * smoothstep(0.62, 0.30, patina) * (0.45 + 0.9 * vlN2(u * 41.0)), 0.0, 1.0); float rubbed = clamp(smoothstep(20.0, 120.0, bend_) + 0.85 * smoothstep(0.32, 0.66, patina), 0.0, 1.0);
      if (vVlOwn.z > 0.0 && vVlOwn.z < 0.045) { hollow_ *= 0.25; rubbed = max(rubbed, 0.55); }      ${'' /* money is handled: no verdigris on it */}
      vlMetal = diffuseColor.rgb * mix(1.1, 2.5, rubbed) * (1.0 - 0.7 * hollow_) + 0.004; vlMirror = 1.0; vlCast = true; vlShine = 0.75 * rubbed * (1.0 - 0.6 * hollow_);
      vlRipple = (vec3(vlNoise(q * 31.0), vlNoise(q * 31.0 + 7.0), vlNoise(q * 31.0 + 19.0)) - 0.5) * mix(0.05, 0.22, hollow_) * mid;
      k = mix(k * 0.72, k * vec3(0.52, 0.86, 0.74), hollow_); vlGloss = mix(vlGloss - 0.10 * rubbed, 0.24, hollow_);
      if (vVlOwn.z <= 0.0 || vVlOwn.z >= 0.045) {                          ${'' /* tarnish: a brown skin in clouds with an edge to them, thickest on copper, gone where hands and a cloth go; and in the hollows of copper verdigris */}
        float red_ = smoothstep(0.52, 0.42, diffuseColor.g / max(diffuseColor.r, 1e-4)); float skin_ = 0.55 * vlNoise(q * vec3(8.0, 5.0, 8.0) + 3.0) + 0.30 * vlNoise(q * 23.0) + 0.15 * vlNoise(q * 71.0);
        skin_ = smoothstep(0.36, 0.60, skin_ + 0.14 * hollow_ - 0.22 * smoothstep(30.0, 120.0, bend_)) * mix(0.45, 0.86, red_);
        vlMetal *= mix(vec3(1.0), vec3(0.20, 0.17, 0.17), skin_); k *= mix(vec3(1.0), vec3(0.36, 0.30, 0.29), skin_); vlShine *= 1.0 - 0.7 * skin_; vlGloss += 0.16 * skin_;
        float green_ = red_ * smoothstep(0.55, 0.80, hollow_ * (0.6 + 0.6 * vlNoise(q * 47.0))); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.r * vec3(0.35, 0.78, 0.62), 0.6 * green_);
      }
    }
  } else if (${is('flame')}) {
    ${'' /* Fire: white-hot where it is thick, orange at its edges and tips, never still. */}
    float thick = abs(dot(normalize(vVlNormal), normalize(cameraPosition - q)));
    float lick = vlN2(vec2(along * 9.0 + q.x * 5.0, q.y * 5.0 - vlTime * 3.4));
    float hot = clamp(thick * 1.15 - 0.15 + 0.7 * (lick - 0.5), 0.0, 1.0);
    vlPaint = mix(vec3(0.75, 0.10, 0.015), mix(vec3(1.0, 0.36, 0.06), vec3(1.0, 0.80, 0.38), smoothstep(0.45, 0.95, hot)), smoothstep(0.05, 0.5, hot));
    if (vVlOwn.z > 0.0 ? vlTall(q.y) < 3.2 * vVlOwn.z : q.y > 0.4 && q.y < 0.556 && abs(q.x - 25.3) < 1.3) {
      ${'' /* A coal: a black crust split all over, the fire in the splits and underneath, ash on its shoulders, one here and there burnt out. */}
      bool bed_ = vVlOwn.z <= 0.0; float s = bed_ ? 0.02 + 0.045 * vlN2(q.xz * 6.0) : vVlSeed.x; vec3 c = q * 27.0 + (bed_ ? 0.0 : s * 40.0); float n1 = vlNoise(c); float n2 = vlNoise(c * 2.3 + 5.0);
      float split = 1.0 - smoothstep(0.0, 0.085, min(abs(n1 - 0.5), 1.5 * abs(n2 - 0.5))); float beat = 0.80 + 0.20 * vlN2(vec2(s * 90.0, vlTime * 0.5));
      float heat = clamp((0.80 * split + 0.50 * smoothstep(0.15, -0.85, wn.y) + 0.35 * (n1 - 0.5)) * (0.45 + 0.90 * fract(s * 7.3)) * beat, 0.0, 1.0);
      float close_ = 1.0 - smoothstep(0.0011, 0.0042, px); heat = mix((0.03 + 0.46 * fract(s * 7.3) * fract(s * 7.3) + 0.30 * smoothstep(0.30, -0.60, wn.y) + 0.60 * (n1 - 0.5) + 0.55 * (n2 - 0.5) - 0.10 * smoothstep(0.2, 0.9, wn.y)) * beat, heat, close_);      ${'' /* from further off a coal is black or red whole: its splits, thinner than a pixel, were sparks */}
      if (bed_) heat = clamp(0.62 - 1.5 * abs(n1 - 0.5) - 0.45 * n2 + 0.30 * split, 0.0, 0.62) * beat;      ${'' /* under the coals: small stuff, red in its clefts */}
      vec3 crust = vec3(0.026, 0.020, 0.022) * (0.6 + 0.9 * n2) + vec3(0.16, 0.15, 0.15) * smoothstep(0.55, 0.85, n2) * smoothstep(0.3, 0.9, wn.y) * (bed_ ? 0.0 : 0.7);
      vlPaint = crust * (1.0 - smoothstep(0.10, 0.45, heat)) + mix(vec3(0.36, 0.016, 0.002), mix(vec3(0.95, 0.130, 0.008), vec3(1.0, 0.48, 0.08), smoothstep(0.60, 1.0, heat)), smoothstep(0.12, 0.62, heat)) * smoothstep(0.08, 0.42, heat); vlLit = min(vlLit, 1.0);
      diffuseColor.rgb = crust * 0.5;                                   ${'' /* what a lamp finds on it is soot */}
    }
  } else if (${is('char')}) {
    ${'' /* A log burnt black: its crust split in checks across the grain, ash where nothing has shaken it off; after hours, at the end that lies in the fire, red in the splits and along its edges. */}
    float into_ = vVlOwn.w > 1.8 * vVlOwn.z ? 0.5 + 0.5 * vVlOwn.y / vVlOwn.w : vVlSeed.y;      ${'' /* 0 where it lies in the fire: a billet runs along its own z, a pole up its own y */}
    vec3 c = q * 46.0 + vVlSeed.x * 40.0; float n1 = vlNoise(c); float n2 = vlNoise(c * 2.1 + 5.0);
    float split = (1.0 - smoothstep(0.0, 0.09, min(abs(n1 - 0.5), 1.4 * abs(n2 - 0.5)))) * mid; float ash_ = smoothstep(0.52, 0.80, vlNoise(q * 21.0 + 9.0)) * smoothstep(0.1, 0.8, wn.y);
    vec3 crust = mix(vec3(0.016, 0.011, 0.009), vec3(0.042, 0.026, 0.018), n2) * (1.0 - 0.6 * split) ;
    diffuseColor.rgb = crust + vec3(0.085, 0.080, 0.078) * ash_; vlGloss = 0.05;
    #ifndef VL_DAY
    float heat = clamp((0.85 * split + 0.75 * (1.0 - smoothstep(0.002, 0.009 + px, vlArris(q.y))) + 0.30 * smoothstep(0.0, -0.8, wn.y)) * smoothstep(0.80, 0.30, into_ + 0.35 * (n1 - 0.5)) * (0.78 + 0.22 * vlN2(vec2(vVlSeed.x * 90.0, vlTime * 0.5))), 0.0, 1.0);
    vlPaint = crust * vec3(0.30, 0.22, 0.20) + vec3(0.010, 0.007, 0.007) * ash_ + vec3(0.014, 0.0035, 0.001) * (0.35 + max(wn.y, 0.0)) * (1.0 - 0.6 * into_) + mix(vec3(0.40, 0.020, 0.002), vec3(1.0, 0.27, 0.020), smoothstep(0.35, 0.9, heat)) * smoothstep(0.10, 0.55, heat);
    #endif
  } else if (${is('lamp')}) {
    ${'' /* A lamp's glass: the flame behind it low and white, amber out to the corners, a little smoke at the top; a small bulb is all flame. */}
    float h = vVlOwn.z > 0.0 ? vVlSeed.y : 0.5; float core = exp(-vlSq((h - 0.40) / 0.30)) * (0.55 + 0.45 * abs(dot(wn, normalize(cameraPosition - q))));
    core = mix(0.80, core, mid * smoothstep(0.03, 0.06, vVlOwn.z)); float uneven = 0.86 + 0.28 * vlNoise(q * vec3(37.0, 13.0, 37.0));
    vlPaint *= mix(vec3(0.62, 0.36, 0.14), vec3(1.04, 0.98, 0.86), core) * uneven * (1.0 - 0.45 * smoothstep(0.78, 1.0, h) * mid);
    vlGloss = -0.25;
  } else if (${is('glow')}) {
    ${'' /* Whatever shines of itself and is neither lamp nor liquor (caps of fungus, crystals, wisps): brightest where it faces the eye, deeper at its edge and underneath, mottled close to. */}
    float faces = abs(dot(wn, normalize(cameraPosition - q))); float cloud = vlNoise(q * 27.0); float spot = smoothstep(0.66, 0.74, vlNoise(q * 58.0 + 4.0)) * mid;
    vec3 pale = mix(vlPaint, vec3(1.0), 0.45);
    vlPaint = mix(vlPaint * vlPaint * 0.62, vlPaint, smoothstep(0.10, 0.85, faces * (0.62 + 0.55 * cloud) + 0.18 * wn.y)); vlPaint = mix(vlPaint, pale, 0.55 * spot + 0.30 * pow(faces, 6.0));
    vlLit = min(vlLit, 1.05); vlGloss = -0.2;
  } else if (${is('sacking')}) {
    ${'' /* Hemp, spun coarse: a sack's open weave, each thread of its own tone and thickness, dark where they cross; on a rope, which is no thicker than two of them, its strands. */}
    float bend_ = vlBend(wn, qx, qy) * mid; float seen_ = 1.0 - smoothstep(0.0014, 0.0036, px);
    vec2 t_ = u / 0.0056 + 0.35 * vec2(vlN2(u.yx * vec2(31.0, 7.0)), vlN2(u * vec2(31.0, 7.0) + 5.0)); vec2 id_ = floor(t_); vec2 f_ = 2.0 * abs(fract(t_) - 0.5);
    float over_ = mod(id_.x + id_.y, 2.0); float warp_ = (1.0 - f_.x * f_.x) * mix(0.55, 1.0, over_); float weft_ = (1.0 - f_.y * f_.y) * mix(1.0, 0.55, over_); float high_ = max(warp_, weft_);
    float tone_ = warp_ > weft_ ? vlH2(vec2(id_.x, 3.0)) : vlH2(vec2(id_.y, 11.0));
    k *= mix(vec3(0.80), mix(vec3(0.24, 0.20, 0.15), vec3(1.16, 1.12, 1.04), smoothstep(0.10, 0.95, high_)) * (0.80 + 0.34 * tone_), seen_);
    k *= (0.80 + 0.36 * vlF2(u * 5.0 + 3.0)) * (1.0 + 0.24 * (vlN2(vec2(u.x * 150.0, u.y * 6.0)) - 0.5) * mid + 0.24 * (vlN2(vec2(u.x * 6.0, u.y * 150.0) + 9.0) - 0.5) * mid);      ${'' /* slubs, and where it has been wet */}
    k *= mix(1.0, 0.66, smoothstep(-4.0, -40.0, bend_)) * (1.0 + 0.14 * smoothstep(10.0, 90.0, bend_)); if (side) k *= 0.88;
    hgt = 0.0011 * high_ * seen_; vlGloss = 0.10; vlThin = 1.0;
  } else if (${is('cloth', 'hung')}) {
    k *= 0.88 + 0.24 * vlF2(u * 1.4 + q.y);
    k *= 1.0 + (0.14 * (vlN2(vec2(q.z * 150.0, q.x * 9.0)) - 0.5) + 0.14 * (vlN2(vec2(q.z * 9.0, (q.x + q.y) * 150.0)) - 0.5)) * fine + 0.10 * (vlN2(vec2(q.z * 46.0, q.x * 3.0)) - 0.5) * mid;
    k *= 1.0 + 0.30 * (fract(u.x * 330.0) - 0.5) * (fract(u.y * 330.0) - 0.5) * (1.0 - smoothstep(0.0005, 0.0013, px)) * 4.0; k *= mix(1.0, 0.70, smoothstep(-4.0, -40.0, vlBend(wn, qx, qy)) * mid) * (1.0 + 0.16 * smoothstep(10.0, 90.0, vlBend(wn, qx, qy)) * mid);      ${'' /* the weave, and a fold's shade */}
    bool hung = kind == ${FINISH.hung}.0; bool spread = !hung && q.y > 2.2;                                              ${'' /* an awning, and not a cloth on a table or a sack */}
    if (hung) {                                                         ${'' /* washed often and dried in the sun: a number of its own for how often, palest where the light falls on it, creased from the tub, some of it still wet at the hem */}
      float years = fract(vVlSeed.x * 7.3 + 0.21); float below = vVlOwn.z; float cloud = vlF2(u * 2.1 + 9.0 * years);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.60, 0.55, 0.46), (0.01 + 0.07 * years) * mix(0.6, 1.4, cloud));
      float a = abs(vlN2(u * 11.0 + 5.0 * vlN2(u * 4.0)) - 0.5); float b = abs(vlN2(vec2(u.x * 7.0 + u.y * 5.0, u.y * 9.0 - u.x * 4.0) + 31.0 * years) - 0.5);
      hgt += 0.012 * vlF2(u * 5.0 + 3.0 * years) * wide - (0.0004 * (1.0 - smoothstep(0.0, 0.30, a)) + 0.0007 * (1.0 - smoothstep(0.0, 0.26, b))) * smoothstep(0.35, 0.65, cloud) * mid; k *= 1.0 - 0.04 * (1.0 - smoothstep(0.0, 0.14, min(a, b))) * mid;
      k *= 1.0 - 0.20 * step(0.62, vVlSeed.x) * smoothstep(0.45, 1.05, below + 0.12 * cloud); k *= 0.90 + 0.16 * cloud;
      float over = vVlOwn.x; float along_ = dot(q.xz, vec2(-sin(over), cos(over))); float hang_ = smoothstep(0.03, 0.40, below);      ${'' /* the small folds between the large ones: they begin under the line, lean, part and run together */}
      float way = along_ * 58.0 + 5.0 * vlN2(vec2(along_ * 3.1, below * 2.4)) + 1.6 * sin(2.7 * below + 1.7 * along_); float soft_ = 0.35 + 0.65 * vlN2(vec2(along_ * 4.3 + 9.0, below * 1.7));
      hgt += 0.0046 * sin(way) * soft_ * hang_ * (1.0 - smoothstep(0.012, 0.035, px)); k *= 1.0 + 0.07 * sin(way) * soft_ * hang_ * (1.0 - smoothstep(0.012, 0.035, px));
      float in_ = vVlOwn.y; float turned = 1.0 - smoothstep(0.021 - px, 0.021 + px, in_); float seen_ = 1.0 - smoothstep(0.004, 0.014, px);      ${'' /* turned over twice and sewn: a darker double edge, the ridge it ends in, and its thread */}
      k *= mix(1.0, 0.86, turned * seen_) * (1.0 - 0.17 * (1.0 - smoothstep(0.0015, 0.0025 + px, abs(in_ - 0.022))) * seen_); hgt += 0.0010 * turned * seen_;
    } else if (side) k *= 0.74; else k *= (spread ? mix(1.0, 1.22, vlF2(q.xz * 0.7 + 3.0)) * 0.94 : 0.52 + 0.42 * vlF2(q.xz * 3.1 + 3.0));      ${'' /* laid flat under hands and coins a cloth is rubbed in patches */}
    k *= mix(1.0, 0.72, smoothstep(0.5, 0.8, vlN2(vec2((q.x + q.z) * 3.0, q.y * 0.8))) * 0.5);
    float width = spread && abs(wn.y) > 0.35 ? fract(q.z / 0.74) : 0.5;                 ${'' /* an awning is sewn of widths */}
    k *= 1.0 - 0.34 * (1.0 - smoothstep(0.02, 0.03 + px, min(width, 1.0 - width) * 0.74)) * wide;
    if (spread) k *= mix(0.90, 1.07, step(0.5, fract(q.z / 1.48 + 0.01)));
    #ifdef VL_DAY
    if (spread && q.z > 32.0 && q.z < 80.0) {                              ${'' /* years of sun on the shops' awnings, each its own number of them: bleached on top, most along the middle, less down the valance; a tide mark where rain has stood */}
      float years = vlH2(vec2(floor((q.z - 37.7) / 6.17), 3.0 + step(0.0, q.x))); float cloud = vlF2(q.xz * vec2(1.1, 0.7) + 7.0);
      float gone = (abs(wn.y) > 0.35 ? 1.0 : 0.55) * (0.08 + 0.14 * years) * mix(0.75, 1.25, cloud); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.56, 0.49, 0.41), clamp(gone, 0.0, 0.62));
      float stood = abs(cloud - 0.56); k *= 1.0 - 0.16 * (1.0 - smoothstep(0.004, 0.022, stood)) * mid - 0.07 * smoothstep(0.56, 0.62, cloud);
    }
    #endif
    hgt += 0.018 * vlN2(vec2((q.x + q.z) * 2.3, q.y * 1.1)) * wide;
    if (spread && abs(wn.y) > 0.35) { float bow = 0.5 + 0.5 * cos(q.z / 1.48 * 6.2832 + 1.2 * vlN2(q.xz * 0.9)); hgt += 0.045 * bow; k *= 0.86 + 0.20 * bow; }      ${'' /* it bellies between its ropes */}
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15))) * vec3(1.12, 1.0, 0.95), 0.30 + 0.12 * vlF2(u * 0.9));
    vlThin = 1.0;
  } else if (${is('window')}) {
    ${'' /* A lit casement is a room: its lamp low on one side, a curtain, no two of one brightness. By day, dark glass. */}
    bool front = abs(q.x) > 24.0 && abs(wn.x) > 0.7;                     ${'' /* the two rows: a bay to a window, so each has the whole of its own room */}
    float pitch = q.x > 0.0 ? 4.55 : 6.17;
    float bay = front ? (q.z - (q.x > 0.0 ? 37.0 : 37.7)) / pitch : along / 2.05 + 0.31;
    float lx = front ? (fract(bay) - 0.5) * pitch : (fract(bay) - 0.5) * 2.05;
    float storey_ = floor(q.y / 2.6);
    #ifndef VL_DAY
    if (q.y > 4.2 && q.y < 7.4) storey_ = 2.0;                            ${'' /* the upper floor's windows are whole */}
    #endif
    float cell = floor(bay);
    #ifndef VL_DAY
    front = front || (storey_ == 2.0 && abs(wn.x) > 0.7 && abs(q.x) < 4.8 && q.z > 101.0 && q.z < 151.0);      ${'' /* and the street's four fronts */}
    if (front && storey_ == 2.0) { vec4 w_ = vlRowWindow(q); lx = w_.x; cell = w_.y; }
    #endif
    float id = vlH2(vec2(cell, storey_ + (q.x > 0.0 ? 9.0 : 3.0)));
    float who = fract(id * 7.13);
    #ifndef VL_DAY
    if (front && storey_ == 2.0) who = 0.14 + 0.86 * who;                  ${'' /* which of these are dark is the builder's to say */}
    #endif
    vec2 pane = floor(vec2(along + q.y * 0.78, along - q.y * 0.78) / 0.20);
    float jit = vlH2(pane + id * 9.0);
    #ifndef VL_DAY
    float mid_ = storey_ == 2.0 ? 5.35 : storey_ * 2.6 + 1.5;
    ${'' /* The room behind the glass, an arm and a half deep: what stands in it slides against the lattice as one walks by. */}
    vec3 in_ = q - cameraPosition; float to_ = max(abs(dot(in_, wn)), 0.25 * length(in_));
    vec2 past = clamp(vec2(abs(wn.x) > abs(wn.z) ? in_.z : in_.x, in_.y) / to_, -1.6, 1.6);
    vec2 at_ = vec2(lx, q.y - mid_); vec2 back = at_ + past * 0.95;
    float level = ${roomLevel('who')} * (0.80 + 0.40 * fract(id * 91.3));
    vec2 lamp_ = vec2(0.90 * (fract(id * 31.7) - 0.5), 0.22); float near = exp(-dot((back - lamp_) * vec2(0.95, 1.15), (back - lamp_) * vec2(0.95, 1.15)));
    float cool = fract(id * 17.9);                                       ${'' /* tallow in one house, wax in the next */}
    float room = 1.0;
    room *= mix(0.62, 1.0, smoothstep(0.02, 0.07, abs(back.y - 0.62 - 0.12 * cool)));                              ${'' /* a beam under its ceiling */}
    float post = 0.75 * (fract(id * 23.7) - 0.5) + 0.55 * sign(0.5 - fract(id * 31.7)); room *= mix(0.50, 1.0, smoothstep(0.13, 0.17, abs(back.x - post) + 0.4 * step(0.30, back.y)));      ${'' /* a press or a chair's back against the far wall */}
    if (who > 0.40 && who < 0.92) {                                       ${'' /* and now and then somebody goes across */}
      vec2 mid2 = at_ + past * 0.45; float walk = 3.4 * sin(vlTime * 0.085 * (0.7 + 0.6 * cool) + id * 60.0) + 0.5 * sin(vlTime * 0.31 + id * 20.0);
      vec2 s = mid2 - vec2(walk, -0.02 + 0.012 * sin(vlTime * 3.1 + id * 9.0)); float who_ = min(length(s * vec2(1.12, 1.0)) - 0.115, max(abs(s.x) - 0.24 + 0.30 * max(s.y + 0.16, 0.0), s.y + 0.15));
      room *= mix(0.24, 1.0, smoothstep(-0.03, 0.06, who_));
    }
    float lit_ = level * (0.58 + 0.80 * near) * room * (0.91 + 0.17 * jit);
    vlPaint *= lit_ * mix(vec3(1.0, 0.36 + 0.10 * cool, 0.08 + 0.10 * cool), vec3(1.0, 0.90, 0.72 + 0.10 * cool), smoothstep(0.10, 1.50, lit_));      ${'' /* the dimmer the redder, as lamplight is */}
    if (front) vlPaint *= vlTallow(cell);
    float drawn = who > 0.45 && who < 0.62 ? 1.0 : 0.0;                  ${'' /* a curtain over one light, or over both */}
    float hang = step(who < 0.55 ? 0.0 : -9.0, lx) * drawn;
    vec3 cloth_ = fract(id * 53.0) < 0.5 ? vec3(1.0, 0.44, 0.28) : vec3(1.0, 0.82, 0.52);
    vlPaint *= mix(vec3(1.0), cloth_ * (0.62 + 0.20 * sin(lx * 46.0 + 2.5 * vlN2(u * 3.0))), hang);
    if (who > 0.68 && front) {                                             ${'' /* what stands on the sill inside: a jug and a candlestick, or a plant */}
      vec2 s = vec2(lx + 0.26, q.y - 4.92);
      float jug = min(length((s - vec2(0.0, 0.09)) * vec2(1.0, 0.85)) - 0.10, max(abs(s.x) - 0.035, abs(s.y - 0.20) - 0.09));
      if (who > 0.86) jug = min(jug, length((s - vec2(0.0, 0.34)) * vec2(1.0, 1.1)) - 0.17 - 0.05 * vlN2(s * 21.0));
      vlPaint *= mix(0.16, 1.0, smoothstep(-0.008, 0.012, jug));
    }
    #endif
    #ifdef VL_DAY
    if (diffuseColor.g > 0.05) {                                         ${'' /* 'stone-chamber': the shutters stand open on a room, two paces deep, with what light the window lets into it */}
      vec2 at_ = vec2(abs(wn.x) > abs(wn.z) ? vVlOwn.y : vVlOwn.x, (vVlSeed.y - 0.5) * 1.3); float s = vVlSeed.x;
      vec3 in_ = q - cameraPosition; float to_ = max(abs(dot(in_, wn)), 0.2 * length(in_));
      vec2 past = vec2(abs(wn.x) > abs(wn.z) ? in_.z : in_.x, in_.y) / to_;
      float roof = (0.98 - at_.y) / max(past.y, 0.01); float wall = (1.45 - sign(past.x) * at_.x) / max(abs(past.x), 0.01); float deep = min(1.7, min(roof, wall));
      vec2 back = at_ + past * deep;                                     ${'' /* mostly the upper half of the far wall, as it is seen from the street */}
      vec3 coat = s < 0.36 ? vec3(0.46, 0.33, 0.18) : s < 0.70 ? vec3(0.36, 0.14, 0.09) : vec3(0.22, 0.29, 0.25);
      vec3 room = coat * (0.75 + 0.45 * vlN2(back * 2.3 + s * 40.0)); room = mix(room, vec3(0.44, 0.37, 0.27), smoothstep(0.70, 0.72, back.y));
      room *= (1.0 - 0.60 * smoothstep(0.024, 0.012, abs(back.y - 0.70))) * mix(1.0, 0.55, smoothstep(0.3, 1.2, abs(back.x)));      ${'' /* darker into the corners */}
      if (deep == roof) room = mix(vec3(0.10, 0.06, 0.035), vec3(0.30, 0.20, 0.12), smoothstep(0.10, 0.13, abs(fract(back.x / 0.42 + s) - 0.5)));      ${'' /* joists and the boards over them */}
      else if (deep < 1.7) room *= 0.62;
      else {
        vec2 g = back - vec2(0.9 * (fract(s * 13.0) - 0.5), 0.30); float shelf = max(abs(g.x) - 0.46, abs(g.y) - 0.024);      ${'' /* a shelf of jars, and a press against the far wall */}
        float n = floor(g.x / 0.18 + 0.5); float jar = max(length((g - vec2(n * 0.18, 0.115)) * vec2(1.0, 0.70)) - 0.050 - 0.022 * fract(s * 7.0 + n * 0.37), abs(n) - 2.4);
        room = mix(vec3(0.13, 0.075, 0.04), room, smoothstep(0.0, 0.014, shelf)); room = mix(fract(n * 0.41 + s) < 0.5 ? vec3(0.50, 0.22, 0.12) : vec3(0.50, 0.44, 0.33), room, smoothstep(0.0, 0.014, jar));
        room = mix(vec3(0.17, 0.10, 0.055), room, smoothstep(0.0, 0.014, max(abs(back.x + 0.9 * (fract(s * 13.0) - 0.5)) - 0.36, back.y - 0.06)));
      }
      diffuseColor.rgb = room * 1.3 * mix(1.0, 0.50, deep / 1.7); vlMirror = 0.0; vlGloss = -0.3;
    } else
    #endif
    { vlRipple = (vec3(jit, fract(jit * 9.0), fract(jit * 57.0)) - 0.5) * 0.10;
    vlMirror = 0.7;
    #ifndef VL_DAY
    if (diffuseColor.r < 0.05) { vlMirror = 0.22; vlRipple *= 0.4; }      ${'' /* one with no lamp in it: some panes had a lit front in them, whole, and looked broken */}
    #endif
    }
  } else if (${is('hill')}) {
    ${'' /* The country round the town, plain and near slopes: stubble, plough, vines in rows and dry pasture, a plot of each, with a hedge or a bank between; */}
    ${'' /* scrub in the folds, and the roads: from the south gate, beside the aqueduct, and one that goes west. */}
    vec2 g = q.xz;                                                       ${'' /* as it lies on the ground, so nothing runs down the slope in streaks */}
    float big = vlF2(g * 0.021 + 2.0); float mid_ = vlF2(g * 0.085 + 9.0); float fine_ = vlF2(g * 0.42 + 4.0);
    float near_ = 1.0 - smoothstep(0.25, 1.1, px);
    float grit_ = 0.5; float stalk = 0.5; float tuft_ = 0.0;             ${'' /* what is smaller than a pixel is not worked out: most of what is seen of the hills */}
    if (near_ > 0.0) {
      grit_ = mix(0.5, vlN2(g * 2.3), near_); stalk = 0.6 * vlN2(g * 7.7) + 0.4 * vlN2(g * vec2(31.0, 27.0));
      tuft_ = (0.55 * vlN2(g * 1.15 + 21.0) + 0.45 * vlN2(g * 3.4 + 50.0) - 0.5) * near_;      ${'' /* clumps knee high: what a field is made of from a wall's height */}
    }
    float plain_ = 1.0 - smoothstep(1.4, 3.6, q.y);                     ${'' /* the flat country before them is worked the same way */}
    vec2 lay_ = vec2(g.x * 0.86 + g.y * 0.50, g.y * 0.86 - g.x * 0.50);
    vec2 plot = vlCourse(lay_ + vec2(16.0 * vlN2(g * 0.030), 11.0 * vlN2(g * 0.026 + 7.0)), 19.0, 44.0, 0.6);
    vec3 grass_ = mix(vec3(1.34, 1.13, 0.80), vec3(0.76, 0.78, 0.52), smoothstep(0.30, 0.66, big + 0.45 * (mid_ - 0.5)));
    float turn_ = lay_.x * 2.9 + 0.7 * vlN2(g * 0.2); float row_ = 0.5 + 0.5 * sin(turn_); float seen_ = 1.0 - smoothstep(0.35, 1.0, px);
    vec3 crop = plot.y < 0.24 ? vec3(1.78, 1.46, 0.98) * (0.93 + 0.14 * row_ * seen_)
      : plot.y < 0.42 ? vec3(1.04, 0.82, 0.68) * (1.0 - 0.26 * row_ * seen_)
      : plot.y < 0.60 ? mix(vec3(0.84, 0.80, 0.56), mix(vec3(1.16, 0.98, 0.74), vec3(0.50, 0.56, 0.35), smoothstep(0.42, 0.72, row_ + 0.9 * (0.4 * fine_ + 0.6 * vlN2(g * 1.4) - 0.5))) * (1.0 - 0.42 * smoothstep(0.55, 0.95, 0.5 + 0.5 * sin(turn_ + 1.5))), seen_) : grass_;
    k *= mix(grass_ * 0.86, crop, smoothstep(0.62, 0.90, plot.x + 0.35 * (fine_ - 0.5)));
    k *= (0.74 + 0.28 * mid_ + 0.24 * fine_ + 0.34 * (grit_ - 0.2) * near_) * (1.0 + 1.1 * (stalk - 0.5) * wide) * (1.0 + 0.95 * plain_ * tuft_);
    float hedge_ = 1.0 - smoothstep(0.30, 0.80, plot.x + 0.9 * fine_ - 0.42);
    float scrub_ = smoothstep(0.49, 0.62, 0.60 * mid_ + 0.40 * mix(0.5, vlN2(g * 0.24 + 40.0), 0.75) + 0.10 * (fine_ - 0.5) + 0.10 * tuft_ - 0.05 * plain_);
    float dark_ = max(0.80 * hedge_ * smoothstep(0.30, 0.52, big), scrub_);
    k = mix(k, vec3(0.40, 0.43, 0.27) * (0.55 + 0.9 * fine_ + 0.3 * grit_) * (1.0 + 1.2 * plain_ * tuft_), 0.88 * dark_);
    k = mix(k, vec3(1.95, 1.80, 1.62) * (0.70 + 0.5 * fine_), 0.65 * (1.0 - 0.85 * plain_) * smoothstep(0.62, 0.84, vlN2(g * 0.075 + 71.0) + 0.45 * max(0.0, 0.86 - wn.y)) * (1.0 - dark_));      ${'' /* thin soil, and the pale rock under it */}
    float way_ = abs(g.y > 140.0 ? g.x - 17.0 * sin((g.y - 150.0) * 0.024) : 99.0);
    way_ = min(way_, abs(g.x - 67.0 - 4.0 * sin(g.y * 0.031)));
    way_ = min(way_, g.x < -60.0 ? abs(g.y - 74.0 + 0.24 * (g.x + 64.0) - 13.0 * sin((g.x + 64.0) * 0.027)) : 99.0) + 0.9 * (fine_ - 0.5);
    float road_ = (1.0 - smoothstep(1.4, 1.9 + px, way_)) * min(1.0, 2.4 / max(px, 0.1));
    k = mix(k, vec3(2.15, 1.92, 1.62) * (0.80 + 0.35 * fine_) * (1.0 - 0.28 * smoothstep(0.55, 0.15, way_) * near_), 0.88 * road_);
    vec2 e_ = vec2(1.6, 0.0);
    float flat_ = vlN2(g * 0.12 + 9.0);
    vlTilt = vec3(flat_ - vlN2((g + e_) * 0.12 + 9.0), 0.0, flat_ - vlN2((g + e_.yx) * 0.12 + 9.0)) * 1.7;
    #ifdef VL_DAY
    k *= mix(0.72, 1.06, smoothstep(0.34, 0.62, vlF2(g * 0.0105 + 13.0)));                              ${'' /* a cloud's shadow over some of it */}
    if (abs(g.x - 56.0) < 5.0 && g.y < -34.0) {                          ${'' /* and the aqueduct's: its channel's a little way off, its piers' from their feet to that */}
      float pier_ = abs(mod(g.y + 34.0 + 1.4, 6.2) - 3.1) - 1.6;
      k *= mix(1.0, 0.50, max(smoothstep(1.4, 0.8, abs(g.x - 54.4)), smoothstep(0.4, 1.1, pier_) * smoothstep(2.8, 2.2, abs(g.x - 56.0))));
    }
    k = mix(k, vec3(0.150, 0.180, 0.225) / max(vlPaint, vec3(0.02)), 0.24 * smoothstep(110.0, 300.0, length(g - vec2(0.0, 50.0))));      ${'' /* the air between, as the mountains have it (distance.js) */}
    #else
    k *= 1.13;
    #endif
  } else if (${is('earth')}) {
    ${'' /* Packed earth: under the paving it is what fills the joints; beyond it, trodden ground with grass come through. */}
    bool under = abs(q.x) < 27.2 && q.z > 32.4 && q.z < 80.0;
    float a = vlF2(q.xz * 0.23); float b = vlF2(q.xz * 1.6 + 5.0);
    float grit = vlMap(vlMapB, VL_GROUND, u / 2.6, ux / 2.6, uy / 2.6); vlRise += 0.016 * vlLast; float clod = vlMap(vlMapA, VL_PLASTER, u / 6.1, ux / 6.1, uy / 6.1);
    float path = min(min(abs(length(q.xz) - 21.5), abs(q.z - 30.8) + step(abs(q.x), 13.0) * 9.0), abs(abs(q.x) - 40.0));     ${'' /* where feet go: round the drum, along the kerb, up to the side gates */}
    ${'' /* and beside the wall in the west and behind the rotunda, where stones are laid in it (world-models/town/districts/west.py PATHS) */}
    if (!under && (q.x < -19.0 || q.z < 4.0)) { vec2 p_ = q.xz; ${TRAILS} }
    path = 1.0 - smoothstep(0.6, 1.9, path + 1.3 * (b - 0.5)); float beside = path * (1.0 - path) * 4.0;
    k *= mix(vec3(0.66, 0.63, 0.60), vec3(1.04, 1.0, 0.95), 0.45 * a + 0.55 * b) * (1.0 + (2.5 - 0.9 * path) * grit + 1.1 * clod * (1.0 - 0.6 * path));
    float litter = smoothstep(0.60, 0.74, vlN2(q.xz * vec2(13.0, 31.0))) * smoothstep(0.42, 0.60, vlF2(q.xz * 0.6 + 70.0)) * mid;      ${'' /* straw and dry leaves in drifts */}
    k *= mix(vec3(1.0), vec3(0.62, 0.52, 0.40), 0.7 * litter) * mix(vec3(0.66, 0.60, 0.52), vec3(1.0), smoothstep(0.30, 0.52, vlF2(q.xz * 0.42 + 14.0)));
    k *= mix(0.62, 1.0, smoothstep(0.2, 3.2, min(q.x + 62.8, 56.8 - q.x) + 1.5 * (b - 0.5)));                              ${'' /* damp under the walls */}
    float mound_ = vlN2(q.xz * vec2(7.0, 9.0)); float tuss = mound_ * 0.6 + vlN2(q.xz * vec2(29.0, 23.0)) * 0.4;
    float way = 1.0 - smoothstep(0.012, 0.030, abs(vlF2(q.xz * 0.031 + 17.0) - 0.5) + 0.016 * (b - 0.5) + 0.006 * (tuss - 0.5));      ${'' /* ways trodden across it */}
    float seen_ = 1.0 - smoothstep(0.10, 0.55, px); float knot = (0.55 * vlN2(q.xz * 1.35 + 21.0) + 0.45 * vlN2(q.xz * 4.1 + 50.0) - 0.5) * seen_ * (under ? 0.0 : 1.0);      ${'' /* clods and clumps a hand to a pace across: they are what still reads at thirty metres */}
    k *= 1.0 + 0.95 * knot - 0.30 * smoothstep(0.09, 0.20, knot);
    float tended = under ? 0.0 : smoothstep(8.5, 3.0, length((vec2(abs(q.x), q.z) - vec2(20.0, 28.2)) * vec2(0.80, 1.25)) + 2.6 * (b - 0.5) + 1.2 * (a - 0.5));      ${'' /* the beds round the two olives by the porch are watered: dark earth, and grass that is green in summer */}
    k *= mix(vec3(1.0), vec3(0.66, 0.60, 0.52), 0.75 * tended);
    vec2 lean_ = q.xz + 0.16 * vec2(mound_, clod); float hair_ = vlN2(vec2(lean_.x * 0.8 + lean_.y * 0.6, 0.8 * lean_.y - 0.6 * lean_.x) * vec2(88.0, 41.0));
    float sward = 0.21 * tended + a + 0.9 * knot + 0.46 * (b - 0.5) + 0.35 * clod + 0.55 * (tuss - 0.5) * wide - 0.55 * path + (under ? 0.0 : 0.035 - 0.30 * way);
    float grass = smoothstep(0.46, 0.58, sward);
    if (!under) { float thick_ = smoothstep(0.30, 0.78, sward); float tuft2 = 0.62 * tuss + 0.38 * hair_; grass = mix(smoothstep(0.38, 0.70, sward), smoothstep(0.80 - 0.62 * thick_, 0.94 - 0.62 * thick_, tuft2) * smoothstep(0.02, 0.12, thick_), wide); }      ${'' /* tufts, more of them or fewer: it has no edge anywhere */}
    #ifdef VL_DAY
    if (under) grass *= 0.30 + 0.50 * smoothstep(0.55, 0.70, a);          ${'' /* between the slabs mostly sand, as in the joints cut in them: green ones and brown ones were two pavings */}
    #endif
    diffuseColor.rgb = mix(diffuseColor.rgb, vlMoss * mix(vec3(0.70, 0.74, 0.52), vec3(1.06, 0.97, 0.75), vlF2(q.xz * 0.7 + 30.0)) * (0.70 + 0.62 * mix(0.5, 1.45 * hair_ - 0.15, fine)) * (1.0 + 1.2 * vlMap(vlMapB, VL_BARK, u.yx / 1.1, ux.yx / 1.1, uy.yx / 1.1)), 0.80 * grass);
    k *= mix(vec3(1.0), vec3(1.34, 1.30, 1.22), path * (1.0 - grass)) * (1.0 - 0.20 * beside);
    bool bed_ = abs(q.x) < 4.3 && q.z >= 80.0 && q.z < 153.0;           ${'' /* what the street's setts are laid in: dark grit, not the yard's sand */}
    if (bed_) k = vec3(0.42, 0.41, 0.42) * (1.0 + 1.7 * grit) * (0.75 + 0.45 * b);
    if (bed_) diffuseColor.rgb = mix(diffuseColor.rgb, vlMoss * 0.8, 0.45 * smoothstep(0.50, 0.66, vlF2(q.xz * 0.9 + 60.0)));
    if (!under && !bed_) {
      ${'' /* What the eye finds on it: tussocks, cracks where it dried, stones half sunk with their shade beside them. */}
      k = mix(k, k * vec3(1.20, 1.15, 1.06) + 0.04, 0.8 * way * wide);
      diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.10, 1.02, 0.90), way);
      k *= 1.0 + 0.55 * (tuss - 0.5) * (0.35 + 0.65 * grass) * wide * (1.0 - 0.8 * way);
      float dry = (1.0 - smoothstep(0.006, 0.030 + 2.0 * px, abs(vlN2(q.xz * 2.1 + 0.5 * vlN2(q.xz * 5.0)) - 0.5))) * smoothstep(0.52, 0.66, vlF2(q.xz * 0.19 + 50.0)) * (1.0 - grass) * mid;
      k *= 1.0 - 0.38 * dry;
      vec2 sun_ = normalize(vlSunDir.xz);
      for (int i = 0; i < 3; i++) {
        float cell = i == 0 ? 0.31 : i == 1 ? 0.12 : 0.052; float show = 1.0 - (i == 0 ? smoothstep(0.012, 0.055, px) : i == 1 ? smoothstep(0.006, 0.024, px) : smoothstep(0.003, 0.011, px));
        if (show <= 0.0) continue;
        vec2 g = q.xz / cell; vec2 id = floor(g); float h = vlH2(id + 11.0 * float(i)); float some = i == 0 ? 1.07 : i == 1 ? 0.86 : 0.70;
        if (h < some - 0.50 * smoothstep(0.40, 0.70, vlF2(q.xz * 0.43 + 33.0)) - 0.16 * beside + 0.30 * grass + (i < 2 ? 0.14 * path : 0.0)) continue;       ${'' /* in drifts, not strewn */}
        float h2 = fract(h * 57.3); float R = 0.10 + 0.15 * h2; vec2 at = fract(g) - 0.5 - 0.42 * (vec2(fract(h * 91.7), fract(h * 13.1)) - 0.5);
        at = vec2(at.x * cos(h * 40.0) + at.y * sin(h * 40.0), at.y * cos(h * 40.0) - at.x * sin(h * 40.0)); vec2 su = vec2(sun_.x * cos(h * 40.0) + sun_.y * sin(h * 40.0), sun_.y * cos(h * 40.0) - sun_.x * sin(h * 40.0));
        at.y *= 1.0 + 0.7 * h2; R *= 1.25;
        float far_ = max(max(at.x + 0.35 * at.y, 0.9 * at.y - 0.45 * at.x), max(-0.95 * at.x + 0.10 * at.y, -0.85 * at.y - (0.5 - h2) * at.x));      ${'' /* broken, not rolled: four sides, no two alike */}
        float in_ = 1.0 - smoothstep(0.82 * R - 0.015 - px / cell, 0.82 * R + 0.015 + px / cell, far_); float dim_ = 1.0 - smoothstep(R * 0.75, R * 1.15, length(at + su * R * 0.55));
        k *= 1.0 - 0.50 * dim_ * (1.0 - in_) * show;
        k = mix(k, vec3(1.06, 1.0, 0.93) * (0.62 + 0.80 * fract(h * 7.7)) * (0.86 + 0.40 * sign(at.x + at.y * (h2 - 0.5)) * sign(su.x) * (0.4 + 0.6 * h2)) * (0.80 + 0.9 * grit), in_ * show);
        diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(0.34))), 0.35), in_ * show);
      }
    }
    hgt = 0.02 * b + (under ? 0.0 : 0.012 * grass * (0.4 + hair_) * fine + 0.022 * tuss * (1.0 - 0.75 * path));      ${'' /* each tuft and clod has a side to the sun and one in its lee by this, for no look at the noise more */}
    #ifdef VL_DAY
    if (under) k = mix(vec3(0.16, 0.19, 0.27) * (0.8 + 0.5 * b), vec3(1.10, 1.18, 1.22), smoothstep(0.012, 0.040, px));      ${'' /* far off, what shows of it between two slabs is thinner than a pixel: dark, it drew them in dots */}
    #else
    if (under) k = vec3(0.85); else if (!bed_) k *= 1.06;                 ${'' /* the moon finds the open ground too: it was a black hole beside the lit way */}
    #endif
    if (q.z > 90.2 && !side) k *= 1.0 - 0.62 * smoothstep(0.01, 0.42, vlTrodden(q.xz));      ${'' /* beside the street and in its garden: under what stands there */}
  } else if (${is('basalt')}) {
    ${'' /* Basalt setts: each its own block, cushioned and pocked, polished along the middle of the way and by the wheels, grit packed round it. */}
    float seed = vVlOwn.z > 0.0 ? vVlSeed.x : vlH2(floor(q.xz / 0.8)); float s2 = fract(seed * 37.7); float s3 = fract(seed * 91.3);
    vec2 e = vVlOwn.zw - abs(vVlOwn.xy); vec2 w = u + seed * 31.0;
    float ragged = 0.05 * (vlN2(w * 5.0) - 0.5) + 0.022 * (vlN2(w * 17.0) - 0.5);
    float in_ = vVlOwn.z > 0.0 && !side ? min(e.x, e.y) + ragged - 0.05 * smoothstep(0.16, 0.0, max(e.x, e.y) - 0.02) * s2 : 0.2;
    float rock_ = vlMap(vlMapB, VL_ROCK, w / 0.62, ux / 0.62, uy / 0.62); vlRise += 0.012 * vlLast;
    float bed = vlMap(vlMapA, VL_STONE, w / 0.95, ux / 0.95, uy / 0.95); vlRise += 0.007 * vlLast;
    k *= mix(vec3(0.62, 0.66, 0.72), vec3(1.16, 1.08, 0.98), seed) * mix(0.86, 1.10, s3) * (0.80 + 0.36 * vlF2(q.xz * 1.1)) * (1.0 + 1.25 * rock_ + 0.7 * bed);
    float pits = smoothstep(0.60, 0.80, 0.6 * vlN2(w * 27.0) + 0.4 * vlN2(w * 11.0)) * smoothstep(0.35, 0.65, vlN2(w * 2.3)) * mid;
    k *= 1.0 - 0.50 * pits;
    float rut = side ? 0.0 : (1.0 - smoothstep(0.05, 0.17, abs(abs(q.x) - 0.74) + 0.05 * (vlN2(vec2(q.z * 0.9, 3.0)) - 0.5))) * step(abs(q.x), 4.0) * step(80.0, q.z);
    k *= mix(vec3(1.0), vec3(0.70, 0.71, 0.74), 0.75 * rut);
    float crack = abs(dot(vVlOwn.xy, vec2(cos(seed * 40.0), sin(seed * 40.0))) + 0.09 * (vlN2(w * 3.7) - 0.5));
    crack = side ? 0.0 : (1.0 - smoothstep(0.002, 0.005 + 0.7 * px, crack)) * step(0.72, s2) * mid;
    k *= 1.0 - 0.55 * crack;
    float grit = (1.0 - smoothstep(0.012, 0.050 + px, in_)) * (side ? 0.0 : 1.0);
    k = mix(k, vec3(0.74, 0.68, 0.58) * (0.62 + 0.6 * vlN2(u * 19.0)) * (1.0 + 1.6 * vlMap(vlMapB, VL_GROUND, u / 0.6, ux / 0.6, uy / 0.6)), 0.85 * grit * wide);
    k *= 1.0 - 0.34 * exp(-max(in_, 0.0) * 13.0) * wide; if (side) k *= 1.15;
    hgt = 0.040 * smoothstep(0.0, 0.20, in_) - 0.006 * pits - 0.006 * crack - 0.010 * rut;
    if (q.x < 27.0 && (q.x < -20.0 || q.z < 4.0)) {
      ${'' /* The stones of the west's path lie in the earth: it has washed up over their edges, and their low sides are lost in it (polish/west/ground.py). */}
      float rise_ = q.y + 0.48 - 0.008 * vlN2(q.xz * 9.0) - 0.006 * (vlN2(q.xz * 31.0) - 0.5); float soil_ = (side ? 0.72 : smoothstep(0.009, 0.001, rise_)) * wide;
      k = mix(k, vec3(1.40, 1.14, 0.86) * dot(k, vec3(0.37)), 0.85);                 ${'' /* the ground's own stone, warm and brown, and no blacker in the shade than the earth is */}
      k *= 1.0 - 0.45 * smoothstep(0.015, 0.008, rise_) * mid; k = mix(k, vec3(1.18, 0.98, 0.80) * (0.62 + 0.4 * vlN2(u * 19.0)) * (1.0 + 2.2 * vlMap(vlMapB, VL_GROUND, u / 0.9, ux / 0.9, uy / 0.9)), soil_); grit = max(grit, soil_);
    }
    vlTilt = side ? vec3(0.0) : (vec3(seed, 0.5, s2) - 0.5) * 0.10;
    vlGloss = -0.16 * (1.0 - grit) * smoothstep(3.4, 1.0, abs(q.x));
    #ifndef VL_DAY
    float film = side ? 0.0 : (0.30 + 0.55 * smoothstep(0.44, 0.62, vlF2(q.xz * 0.45 + 11.0))) * (1.0 - 0.7 * grit) * smoothstep(0.30, 0.65, vVl.w / 255.0);
    vlMirror = film; vlGloss = mix(vlGloss, -0.55, film); k *= mix(1.0, 0.62, film);
    vlRipple = vec3(vlN2(w * 11.0) - 0.5, 0.0, vlN2(w * 11.0 + 19.0) - 0.5) * 0.07;
    #endif
    if ((abs(q.x) < 4.5 || (abs(q.x) < 9.8 && up < 0.0)) && q.z > 79.3 && q.z < 152.6 && up < 0.5) {
      ${'' /* The street (civic.py road()): blue-grey stones whose shape is the model's own. What lies lower than the road's top there is joint, and full of earth. */}
      float ax = abs(q.x); float wheel = exp(-vlSq((ax - 0.72) / 0.095)); float top_ = 0.050 - 0.050 * vlSq(max(ax - 0.45, 0.0) / 2.2) - 0.036 * wheel;
      bool kerb_ = ax > 2.108 || (ax > 2.088 && up > top_ + 0.012); bool step_ = !kerb_ && (up > top_ + 0.045 || (wn.y < 0.35 && up > 0.0)); bool road_ = !kerb_ && !step_;
      float n1 = vlN2(q.xz * 5.3 + 3.0); float n2 = vlN2(q.xz * 21.0); float broad = vlF2(q.xz * 0.55 + 9.0); float blot = vlF2(q.xz * 2.1 + 40.0);
      float way_ = exp(-vlSq((ax - 0.72) / 0.19)); float grown = smoothstep(0.57, 0.67, vlF2(q.xz * 0.83 + 60.0) + 0.10 * (n1 - 0.5)) * (1.0 - wheel); float grit = smoothstep(0.55, 0.64, vlF2(q.xz * 0.53 + 17.0) + 0.10 * (n1 - 0.5));      ${'' /* where grass has come up in the joints, and where they are full of grit to the brim */}
      float low = top_ - up; float earth_ = road_ ? max(smoothstep(0.021, 0.036, low + 0.009 * max(grit, grown) + 0.012 * (n2 - 0.5) + 0.010 * (n1 - 0.5)), smoothstep(0.0080, 0.0050, up)) : ax > 2.42 && ax < 3.94 && q.z > 80.0 && up < 0.137 ? 1.0 : 0.0;
      ${'' /* the stone: close-grained, clouded, pocked where the lava had bubbles, paler where it is trodden, with here and there a flake gone */}
      vec2 sx = u + 7.0; float close_ = vlMap(vlMapB, VL_ROCK, sx / 0.47, ux / 0.47, uy / 0.47); float coarse = vlMap(vlMapA, VL_STONE, sx / 1.3, ux / 1.3, uy / 1.3);
      vec3 s_ = vec3(0.80, 0.91, 1.10) * mix(0.80, 1.20, blot) * (1.0 + 0.85 * close_ + 0.70 * coarse) * (0.92 + 0.20 * n1);
      s_ = mix(s_, s_ * vec3(1.10, 1.02, 0.90), smoothstep(0.42, 0.66, broad));
      float hole = smoothstep(0.66, 0.84, 0.65 * vlN2(u * 71.0) + 0.35 * vlN2(u * 29.0)) * smoothstep(0.30, 0.62, vlN2(u * 3.1 + 12.0)) * mid;
      float flake = smoothstep(0.60, 0.66, vlF2(u * 4.3 + 80.0)) * mid;
      s_ *= (1.0 - 0.52 * hole) * (1.0 - 0.13 * flake);
      if (road_) {
        s_ *= mix(vec3(1.0), vec3(0.32, 0.30, 0.29), min(wheel * (0.86 + 0.28 * n1), 1.0)) * (1.0 + 0.34 * exp(-vlSq((abs(ax - 0.72) - 0.19) / 0.060)));      ${'' /* the wheels' ways: dark down the middle, rubbed pale at either edge */}
        s_ *= 1.0 - 0.34 * smoothstep(0.004, 0.024, low) * wide;
        s_ *= mix(1.0, 0.66, smoothstep(1.62, 2.10, ax + 0.30 * (blot - 0.5)));                    ${'' /* what is washed to the gutters */}
      } else {
        float face_ = smoothstep(0.86, 0.45, wn.y); s_ *= mix(vec3(1.10, 1.08, 1.04), vec3(0.70, 0.69, 0.67) * (0.80 + 0.45 * vlF2(vec2(along * 5.0, up * 9.0))), face_);
        s_ *= mix(0.58, 1.0, smoothstep(0.02, 0.13, up + 0.05 * (n1 - 0.5)));
        diffuseColor.rgb = mix(diffuseColor.rgb, vlMoss * 0.75, 0.40 * smoothstep(0.52, 0.66, vlF2(vec2(along * 1.1, up * 6.0) + 21.0)) * smoothstep(0.16, 0.05, up) * face_);
      }
      vec3 e_ = vec3(0.52, 0.46, 0.38) * (0.60 + 0.55 * n1) * (1.0 + 1.8 * vlMap(vlMapB, VL_GROUND, u / 0.55, ux / 0.55, uy / 0.55)) * mix(1.0, 0.62, smoothstep(0.020, 0.055, low));
      if (road_) { e_ *= mix(vec3(1.0), vec3(1.45, 1.36, 1.20) * (0.72 + 0.56 * vlN2(q.xz * 83.0)), grit * (1.0 - grown)); e_ *= 1.0 - 0.45 * wheel; }
      k = mix(s_, e_, earth_);
      float blade = vlN2(q.xz * vec2(150.0, 61.0)) * 0.6 + vlN2(q.xz * vec2(57.0, 139.0)) * 0.4; float weed = road_ ? grown * smoothstep(0.019, 0.032, low + 0.018 * (blade - 0.4)) * smoothstep(0.30, 0.55, blade + 0.35 * n1) : 0.0;      ${'' /* its blades hang over the stones' edges */}
      diffuseColor.rgb = mix(diffuseColor.rgb, vlMoss * vec3(0.66, 0.80, 0.52) * (0.55 + 0.90 * mix(0.5, blade, fine)), 0.72 * weed);
      if (road_) k *= 1.0 - 0.50 * way_ * (0.75 + 0.5 * n1);                ${'' /* where every wheel has gone, stones and joints alike are darker: so it can be followed from the piazza */}
      if (up > top_ - 0.006 && !kerb_ && (ax < 0.16 ? min(abs(q.z - 84.0), min(abs(q.z - 118.0), abs(q.z - 140.0))) < 1.3 : ax > 1.2 && (q.x > 0.0 ? abs(q.z - 128.0) : min(abs(q.z - 110.5), abs(q.z - 143.0))) < 0.16)) k *= vec3(0.50, 0.49, 0.48) * (0.75 + 0.5 * n1) * (wn.y > 0.5 ? 0.62 : 1.0);      ${'' /* what the way line climbs on: rough fill in its own shade */}
      ${'' /* Nothing that lies on the ground throws a shadow (index.js, piles()): the crossing stones' and the kerbs' are worked out here. */}
      if (road_) {
        float shut = 0.62 * exp(-max(2.10 - ax, 0.0) / 0.045); float dark_ = 0.0;
        #ifdef VL_DAY
        vec2 sun_ = vlSunDir.xz / max(vlSunDir.y, 0.15); float reach_ = (2.10 - ax) / max(sign(q.x) * sun_.x, 0.001);      ${'' /* how high the sun's ray passes over the kerb's edge */}
        dark_ = sign(q.x) * sun_.x > 0.0 ? 1.0 - smoothstep(0.10, 0.16, reach_) : 0.0;
        #endif
        float row = q.z < 101.0 ? 84.0 : q.z < 129.0 ? 118.0 : 140.0;
        if (abs(q.z - row) < 1.5) for (int i = 0; i < 4; i++) {
          #ifdef VL_DAY
          vec2 at_ = q.xz - vec2(0.0, row) + sun_ * 0.062 * float(i);
          #else
          vec2 at_ = q.xz - vec2(0.0, row);
          #endif
          float bx = abs(at_.x); vec2 d_ = abs(vec2(bx - 1.435, at_.y)) - vec2(0.21, 0.36); vec2 g_ = abs(vec2(bx - 0.26, at_.y)) - vec2(0.05, 0.40);
          float far_ = min(length(max(d_, 0.0)) + min(max(d_.x, d_.y), 0.0) - 0.125, length(max(g_, 0.0)) + min(max(g_.x, g_.y), 0.0) - 0.070);
          if (i == 0) shut = max(shut, 0.72 * exp(-max(far_, 0.0) / 0.055));
          dark_ = max(dark_, 1.0 - smoothstep(-0.012, 0.022 + 0.008 * float(i), far_));
        }
        k *= 1.0 - max(shut, 0.60 * dark_);
      }
      hgt = road_ || step_ ? 0.006 * n1 + 0.003 * n2 * fine - 0.004 * hole - 0.004 * flake : 0.010 * n1 + 0.005 * n2 - 0.005 * hole - 0.006 * flake;
      hgt = mix(hgt, 0.006 * n2, earth_); vlRise *= mix(0.75, 1.0, earth_);
      vlTilt = vec3(0.0); vlGloss = -0.20 * (1.0 - earth_) * (road_ ? 0.55 + 0.45 * wheel : 0.4); vlMirror = 0.0;
      #ifdef VL_DAY
      if (road_) { vlMirror = 0.16 * (1.0 - earth_) * smoothstep(0.35, 0.7, vVl.w / 255.0) * smoothstep(0.35, 0.65, blot + 0.3 * wheel); vlRipple = vec3(n1 - 0.5, 0.0, n2 - 0.5) * 0.10; }      ${'' /* polished: looked along, it has the sky in it */}
      #else
      k *= road_ ? mix(1.22, 1.9, earth_) : 1.75; if (!road_) k *= vec3(1.22, 1.0, 0.82);
      if (wn.y > 0.6) {
        ${'' /* after hours it has rained: a skin of water on every stone, and it stands in the ruts */}
        float pool = max(smoothstep(0.35, 0.80, wheel) * (0.55 + 0.45 * smoothstep(0.35, 0.55, broad)), smoothstep(0.54, 0.66, broad) * 0.7) * (road_ ? 1.0 : 0.0);
        float flat_ = smoothstep(0.80, 0.97, wn.y); float film_ = (0.56 + 0.40 * pool) * (1.0 - 0.75 * earth_) * mix(0.45, 1.0, flat_) * smoothstep(0.30, 0.65, vVl.w / 255.0) * (road_ ? 1.0 : 1.35);
        vlMirror = film_; vlGloss = mix(vlGloss, -0.62, film_); k *= mix(1.0, 0.74, film_); hgt *= 1.0 - 0.8 * pool; vlRise *= 1.0 - 0.7 * film_;
        vec3 lie_ = normalize(vVlNormal); vlRipple = (vec3(0.0, 1.0, 0.0) - lie_) * 0.88 + vec3(vlN2(q.xz * 3.1) - 0.5, 0.0, vlN2(q.xz * 3.1 + 19.0) - 0.5) * mix(0.075, 0.020, pool);      ${'' /* the water lies level over a worn edge, so a lamp's light goes across the stone; what followed the edge was an outline */}
        vlTilt = vec3(0.0, 0.0, 0.036);
      }
      #endif
    }
    if (!side && q.z > 90.2) { float trod = smoothstep(0.01, 0.42, vlTrodden(q.xz)); k *= 1.0 - 0.60 * trod; vlMirror *= 1.0 - 0.8 * trod; }      ${'' /* the street: what stands on it */}
  } else if (${is('counter')}) {
    ${'' /* A food counter is faced with offcuts: pieces of any marble there was, set in mortar like a mosaic of slabs. */}
    vec2 c = u * vec2(4.2, 4.6); vec2 i = floor(c); vec2 f = fract(c);
    float n1 = 9.0; float n2 = 9.0; vec2 who = vec2(0.0);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
      vec2 g = vec2(float(x), float(y)); vec2 o = g + 0.12 + 0.76 * vec2(vlH2(i + g), vlH2(i + g + 41.0)) - f;
      float d = dot(o, o);
      if (d < n1) { n2 = n1; n1 = d; who = i + g; } else if (d < n2) n2 = d;
    }
    float d = sqrt(n2) - sqrt(n1); float n = vlH2(who + 7.0);
    vec3 of_ = n < 0.34 ? vec3(1.0, 0.98, 0.94) : n < 0.52 ? vec3(0.52, 0.62, 0.60) : n < 0.68 ? vec3(0.78, 0.60, 0.44) : n < 0.82 ? vec3(0.50, 0.50, 0.55) : n < 0.92 ? vec3(0.55, 0.32, 0.28) : vec3(0.86, 0.74, 0.50);
    float veins = vlN2(vec2(dot(u, vec2(cos(n * 6.0), sin(n * 6.0))) * 24.0, n * 50.0));
    k = of_ * (0.80 + 0.40 * veins) * (0.86 + 0.22 * vlN2(u * 7.0));
    k = mix(k, vec3(0.60, 0.56, 0.48), (1.0 - smoothstep(0.03, 0.06 + px * 4.0, d)) * wide);
    hgt = 0.0015 * smoothstep(0.0, 0.09, d) * fine; vlGloss = -0.30 * smoothstep(0.02, 0.08, d); dirt = 0.6;
  } else if (${is('room')}) {
    ${'' /* What an arch opens on: a plastered room, its walls dark with lamp smoke toward the ceiling. */}
    k *= mix(vec3(0.72, 0.66, 0.60), vec3(1.05), smoothstep(0.25, 0.7, vlF2(u * 0.9))) * (1.0 + 0.8 * vlMap(vlMapA, VL_PLASTER, u / 1.7, ux / 1.7, uy / 1.7));
    k *= mix(1.0, 0.45, smoothstep(1.2, 3.2, up));
    float band = 1.0 - smoothstep(0.02, 0.03 + px, abs(up - 1.25));
    k = mix(k, k * vec3(0.45, 0.22, 0.18), max(band, side ? step(up, 1.05) * 0.85 : 0.0));
    dirt = 0.8;
  } else if (${is('paving')}) {
    vec2 s = q.xz / vec2(2.0, 1.5); s.x += 0.5 * mod(floor(s.y), 2.0);
    k += 0.10 * (vlH2(floor(s)) - 0.5) * wide;
    k -= 0.20 * max(vlRule(s.x, 0.006), vlRule(s.y, 0.008));
    k *= 0.88 + 0.24 * vlF2(q.xz * 0.8);
  } else if (${is('inlay')}) {
    ${'' /* A branch's end (index.js wayLine()): an enamelled roundel in a bronze rim, a ring and a star cut in it. */}
    vec2 o = vVlOwn.xy; float r = length(o); float a = atan(o.x, o.y);
    float star = 0.20 + 0.13 * abs(fract(a * 1.27324) * 2.0 - 1.0);
    float cutline = min(abs(r - 0.40), abs(r - star));
    k *= (0.70 + 0.5 * vlF2(q.xz * 5.0)) * (r < star ? vec3(1.5, 1.35, 1.0) : vec3(0.72, 0.86, 0.80));
    if (r > 0.42) {                                                   ${'' /* the rim is the line's own bronze, with a bead round it */}
      float bead = (r - 0.485) / 0.012; float round_ = max(1.0 - bead * bead, 0.0); float rubbed = max(0.65 * smoothstep(0.03, 0.0, abs(r - 0.45)), 0.9 * round_);
      diffuseColor.rgb = vlBronze; k = mix(vec3(0.27, 0.25, 0.20), vec3(0.68, 0.54, 0.33), rubbed) * (0.86 + 0.28 * vVlSeed.x);
      #ifdef VL_DAY
      vlMetal = mix(vec3(0.26, 0.18, 0.08), vec3(0.62, 0.40, 0.14), rubbed); vlMirror = 1.0; vlRipple = vec3(o.x, 0.0, o.y) / r * (1.5 * bead * round_ * mid);
      #else
      diffuseColor.rgb = vec3(0.24, 0.135, 0.12); vlLit *= 0.14;
      #endif
    }
    k *= 1.0 - 0.6 * (1.0 - smoothstep(0.004, 0.008 + px, cutline)) * wide;
    vlPaint *= (r < star ? 1.0 : r > 0.42 ? 0.55 : 0.72) * (1.0 - 0.5 * (1.0 - smoothstep(0.006, 0.012 + px, cutline)) * wide);
    vlGloss = -0.3;
  }

  if (side && abs(q.x) > 26.76 && abs(q.x) < 27.7 && q.z > 33.0 && q.z < 79.0 && up > 0.08 && up < 1.1 && ${is('basalt', 'granite', 'ware')} && max(abs(cross(qx, qy).x), abs(cross(qx, qy).z)) > 0.995 * length(cross(qx, qy))) {
    ${'' /* The slabs of coloured stone in the shop counters' faces, whatever paint they are laid in: clouded, with pale veins wandering across them. */}
    vec2 t = mat2(0.80, 0.60, -0.60, 0.80) * u * 3.1 + kind; vec2 bent = vec2(vlF2(t * 1.3 + 4.0), vlF2(t * 1.3 + 31.0)) - 0.5;
    float thick = abs(vlF2(t * vec2(0.9, 1.9) + 2.6 * bent) - 0.5); float hair = abs(vlF2(t * vec2(2.7, 4.3) + 3.4 * bent + 60.0) - 0.5);
    float veins = (1.0 - smoothstep(0.006, 0.040 + 2.0 * px, thick)) * 0.85 + (1.0 - smoothstep(0.004, 0.022 + 3.0 * px, hair)) * 0.40 * mid;
    k = vec3(0.80 + 0.30 * vlF2(t * 0.7 + 1.6 * bent + 11.0)) * (1.0 + 0.15 * vVlSeed.x); k = mix(k, k * 1.5 + 0.35, min(veins, 1.0) * 0.55);
    hgt = 0.0; vlRise = vec2(0.0); dirt = 0.25; vlGloss = -0.34;
  }

  #ifdef VL_OF_STONE
  if (kind == ${FINISH.marble}.0 && wn.y > 0.7 && abs(q.y) < 0.03 && q.z > 19.0 && q.z < 31.2 && abs(q.x) < 12.25) {
    ${'' /* The porch's floor: squares and rounds of coloured stone, a column's pitch across (the Pantheon's), laid in the slabs such a floor is */}
    ${'' /* cut in. What is in each stone comes of the room's own floor maps (paving.js): veins as how deep in one a spot is, crystals, wear. */}
    vec2 p = q.xz; vec2 c = vec2(p.x / 3.0857 + 0.5, (p.y - 19.0) / 3.05);            ${'' /* four rows whole between the wall and the first step */}
    vec2 e = floor(c + 0.5); vec2 o = (fract(c) - 0.5) * 3.0857; vec2 b = abs(c - e) * 3.0857; c = floor(c);
    vec2 at = abs(o); float sq = max(at.x, at.y); bool up = at.x > at.y;
    float st = 0.0; float d; float id = c.x * 7.0 + c.y * 13.0 + 80.0; float field = mod(c.x, 2.0) > 0.5 ? 0.0 : 1.0;      ${'' /* 0 marble, 1 giallo, 2 porphyry, 3 granite */}
    if (sq > 1.24) {
      if (min(at.x, at.y) > 1.24) { d = 0.303 - max(b.x, b.y); id = e.x * 11.0 + e.y * 17.0 + 200.0; }
      else { float run = up ? o.y : o.x; d = min(0.303 - (up ? b.x : b.y), min(1.24 - abs(run), abs(run))); id = (up ? e.x * 19.0 + c.y * 23.0 : c.x * 29.0 + e.y * 31.0 + 0.5) + 400.0 + 7.0 * step(0.0, run); }
    } else if (mod(c.x + c.y, 2.0) > 0.5) {
      float disc = length(o) - 0.98;
      if (disc < 0.0) { st = 3.0; d = -disc; }
      else { st = field; d = min(disc, min(1.24 - sq, min(at.x, at.y))); id += 1.0 + step(0.0, o.x) + 2.0 * step(0.0, o.y); up = o.x * o.y > 0.0; }
    } else if (sq < 0.88) { st = 2.0; float cut = o.x + 0.5 * (vlH2(vec2(id, 9.0)) - 0.5); d = min(0.88 - sq, abs(cut)); id += 300.0 * step(0.0, cut); }
    else { up = at.y < 0.88; vec2 l = up ? o.yx : o; st = field; d = min(min(1.24 - sq, abs(l.y) - 0.88), abs(l.x - 0.17)); if (up) d = min(d, 0.88 - abs(l.x)); id += (up ? 1.0 : 3.0) + 2.0 * step(0.0, l.y) + 7.0 * step(0.17, l.x); }
    float n1 = vlH2(vec2(id, 3.0)); float n2 = fract(n1 * 57.31); float n3 = fract(n1 * 191.7); float n4 = fract(n1 * 733.1);
    float turn_ = (n3 < 0.5 ? -1.0 : 1.0) * (0.15 + 0.62 * n2) + (up ? 1.5708 : 0.0); mat2 T = mat2(cos(turn_), sin(turn_), -sin(turn_), cos(turn_));
    vec2 l = T * p; vec2 lx = T * ux; vec2 ly = T * uy;
    float cloud = vlF2(l * vec2(0.9, 2.1) + id); float worn = textureGrad(vlVeins, p / 2.9, ux / 2.9, uy / 2.9).a; float tread = smoothstep(0.40, 0.70, vlF2(p * 0.5 + 20.0));
    d -= (0.0010 * smoothstep(0.70, 0.85, vlN2(p * 23.0 + id)) + 0.004 * smoothstep(0.88, 0.97, vlN2(p * 6.7 + id))) * fine;                    ${'' /* chips along the arrises */}
    float polish = 1.0;
    if (st < 1.5) {
      vec2 s = vec2(1.0, 1.35) / (st > 0.5 ? 1.6 : 2.0 + 0.8 * n4); vec2 m = l * s + vec2(n1 * 7.3, n2 * 5.1);
      vec4 v4 = textureGrad(vlVeins, m, lx * s, ly * s); vec4 soft_ = textureLod(vlVeins, m, 4.0); bool run_ = st > 0.5 || n4 > 0.6;
      float v = run_ ? v4.g : v4.r; float soak = run_ ? soft_.g : soft_.r; float w = 0.085 + 0.085 * clamp(max(length(lx * s), length(ly * s)) * 1024.0 - 0.7, 0.0, 3.5);
      if (st < 0.5) {
        float cut = 0.46 + 0.13 * n3 + 0.24 * (0.5 - cloud); float vein = 0.45 * smoothstep(cut - w - 0.13, cut + w, v) + 0.55 * smoothstep(cut - w, cut + w + 0.05, v);
        k = vec3(1.02, 0.99, 0.92) * mix(vec3(0.76, 0.77, 0.80), vec3(1.07, 1.05, 1.0), smoothstep(0.26, 0.62, cloud)) * (0.82 + 0.30 * n1);
        k *= mix(vec3(1.0), vec3(0.86, 0.80, 0.70), smoothstep(0.20, 0.42, soak) * n2);
        #ifdef VL_DAY
        k = mix(k, k * mix(vec3(0.34, 0.35, 0.40), vec3(0.52, 0.43, 0.32), step(0.6, n4)), vein * (0.35 + 0.35 * smoothstep(0.60, 0.40, cloud)) * (0.72 + 0.56 * vlN2(l * 31.0)));
        #else
        k = mix(k * 0.72, vec3(1.25, 1.22, 1.20), vein * (0.25 + 0.45 * smoothstep(0.60, 0.40, cloud)) * (0.5 + 0.5 * n4));       ${'' /* after hours a dark body and pale veins, as the room's */}
        #endif
        polish -= 0.3 * vein;
      } else {
        float feather = vlF2(l * vec2(3.0, 11.0) + 2.6 * cloud + id);
        k = vec3(0.90, 0.63, 0.31) * mix(vec3(0.76, 0.68, 0.58), vec3(1.12, 1.08, 1.0), smoothstep(0.28, 0.66, cloud)) * (0.86 + 0.26 * n1);
        k = mix(k, vec3(1.0, 0.86, 0.60), 0.62 * smoothstep(0.50, 0.68, feather));
        k *= mix(vec3(1.0), vec3(0.56, 0.40, 0.32), 0.55 * smoothstep(0.52 - w, 0.62 + w, v));
        #ifndef VL_DAY
        k *= 0.66;
        #endif
      }
    } else {
      float size_ = st > 2.5 ? 0.50 : 0.34; float grain = textureGrad(vlVeins, l / size_ + n2 * 11.0, lx / size_, ly / size_).b; float lump = textureGrad(vlVeins, l / 1.9 + n3 * 7.0, lx / 1.9, ly / 1.9).b;
      float bed = min(grain, 0.47) - 0.30 + 0.10 * (min(lump, 0.47) - 0.30); float lath = smoothstep(0.47, 0.72, grain);
      if (st > 2.5) {                                                      ${'' /* granite: white, grey and black grains, a hand's breadth of them read twice at sizes that do not repeat together */}
        vec2 l2 = l.yx / 0.19 + n1 * 5.0; vec2 l3 = mat2(0.5403, 0.8415, -0.8415, 0.5403) * l / 0.23; float fleck = mix(textureGrad(vlVeins, l2, lx.yx / 0.19, ly.yx / 0.19).b, textureGrad(vlVeins, l3, lx / 0.23, ly / 0.23).b, smoothstep(0.42, 0.58, vlF2(p * 5.3 + id))); fleck = mix(fleck, 0.32, smoothstep(0.0025, 0.0075, px)); float dark_ = smoothstep(0.30, 0.16, fleck);
        k = vec3(0.40, 0.395, 0.385) * (0.82 + 0.36 * n1) * (1.0 + 1.5 * bed + 1.9 * (min(fleck, 0.5) - 0.30)); k = mix(k, k * 1.8 + 0.06, 0.8 * max(lath, smoothstep(0.50, 0.70, fleck))); k *= 1.0 - 0.45 * dark_; polish = 0.62;
      }
      else { k = vec3(0.35, 0.185, 0.175) * (0.86 + 0.30 * n1) * (1.0 + 1.5 * bed + 0.3 * (cloud - 0.5)); k = mix(k, vec3(0.80, 0.56, 0.52), 0.55 * lath); polish = 0.85; }
      #ifndef VL_DAY
      k *= 0.72;
      #endif
    }
    ${'' /* Three things use does: feet dull it, dirt lies in the joints and where no foot comes, round the plinths and along the wall. */}
    float joint = 1.0 - smoothstep(0.0014, 0.0024 + px, max(d, 0.0));
    k *= mix(vec3(1.0), vec3(0.86, 0.83, 0.78), tread) * (1.0 - 0.28 * smoothstep(0.34, 0.10, worn) * mid);
    k *= mix(vec3(1.0), vec3(0.58, 0.51, 0.42), 0.55 * exp(-max(d, 0.0) / (0.003 + 0.010 * smoothstep(0.35, 0.8, vlF2(p * 2.9 + 3.0)))) * mid);
    k *= 1.0 - 0.52 * joint * min(1.0, 0.0056 / px + 0.25);
    vec2 near_ = abs(p - vlShaft(p)) - 0.93; float off_ = min(length(max(near_, 0.0)), min(p.y - 19.0 + 3.0 * step(abs(p.x), 2.3), 9.0));
    k *= 1.0 - 0.50 * exp(-off_ / 0.09) - 0.34 * exp(-off_ / 0.40);
    hgt = 0.0022 * smoothstep(0.0, 0.007, d) * (1.0 - smoothstep(0.0012, 0.0035, px)); vlRise = vec2(0.0);
    polish *= (0.90 + 0.14 * n3) * (1.0 - 0.50 * tread) * (1.0 - 0.9 * joint) * (1.0 - 0.5 * smoothstep(0.34, 0.10, worn));
    vlGloss = -0.16 - 0.30 * polish; vlMirror = max(0.03, 0.62 * polish);
    vlRipple = (vec3(n2 - 0.5, 0.0, n3 - 0.5) * 0.004 + vec3(vlN2(p * 1.7) - 0.5, 0.0, vlN2(p * 1.7 + 9.0) - 0.5) * 0.010) + vec3(vlN2(p * 90.0) - 0.5, 0.0, vlN2(p * 90.0 + 9.0) - 0.5) * 0.03 * tread * fine;
  }
  #endif
  #ifdef VL_OF_STONE
  float well = length(q.xz - vec2(0.0, 55.0));
  ${'' /* Long courses are not one stone: the joints across the porch's steps and round the fountain's. */}
  float across = -1.0;
  if (kind == ${FINISH.marble}.0 && q.z > 31.1 && q.z < 32.5 && abs(q.x) < 12.25 && q.y < 0.02) across = abs(fract(q.x / 1.86 + 0.37 * floor((q.z + (side ? 0.1 : 0.0) - 31.2) / 0.62) + 0.13) - 0.5) * 1.86;
  else if (well > 3.3 && well < 5.6 && q.y < 0.0 && kind == ${FINISH.stone}.0) across = abs(fract(atan(q.x, q.z - 55.0) * 3.8197 + (q.y > -0.25 ? 0.5 : 0.0)) - 0.5) * 0.262 * well;
  if (q.z > 31.2 && q.z < 32.5 && abs(q.x) < 12.25 && q.y < -0.05 && q.y > -0.44 && kind == ${FINISH.marble}.0) {      ${'' /* the steps: shade in the angle, a nosing feet have rounded, a way worn up the middle */}
    float t = fract((q.z - 31.2) / 0.62) * 0.62; float worn = textureGrad(vlVeins, u / 2.3, ux / 2.3, uy / 2.3).a; float foot = exp(-q.x * q.x / 5.0);
    if (!side) { k *= (1.0 - 0.34 * exp(-t / 0.05) - 0.16 * exp(-t / 0.22)) * (1.0 + 0.10 * exp(-(0.62 - t) / 0.012) - 0.12 * exp(-abs(0.62 - t - 0.030) / 0.010) * vlN2(u * 9.0)); k *= mix(vec3(0.90, 0.86, 0.79), vec3(1.02), max(0.7 * foot, smoothstep(0.35, 0.65, vlF2(u * 1.1)))); }
    k *= 1.0 - 0.34 * smoothstep(0.34, 0.12, worn) * mid;
  }
  if (q.x > 51.55 && q.x < 53.3 && abs(q.z - 65.2) < 3.75 && q.y < 0.68 && kind == ${FINISH.stone}.0) {
    ${'' /* The trough of the four lions (its place is east_water.py's TANK, as in the water above): dark where its lip is wet, runs down its front where it slops over, and a white crust where they dry. */}
    float lion_ = (clamp(floor((q.z - 65.2) / 1.64 + 2.0), 0.0, 3.0) - 1.5) * 1.64; float beside = abs(q.z - 65.2 - lion_);
    float ragged = vlN2(vec2(q.z * 7.0, q.x * 9.0 + q.y * 1.2)); float run_ = vlF2(vec2(q.z * 5.5 + 0.25 * vlN2(vec2(q.z * 9.0, q.y * 6.0)), q.y * 0.45 + 3.0)) * 0.7 + vlN2(vec2(q.z * 33.0, q.y * 1.1)) * 0.3;
    float wet_ = q.x < 51.82 ? (side ? 0.85 * smoothstep(0.44, 0.72, run_ + 0.22 * (q.y - 0.35)) : smoothstep(0.25, 0.6, ragged + 0.35 * smoothstep(51.72, 51.84, q.x))) : smoothstep(0.30, 0.02, abs(q.y - 0.50) + 0.16 * (ragged - 0.5)) + smoothstep(0.55, 0.15, beside + 0.3 * (ragged - 0.5)) * step(52.7, q.x);
    wet_ = clamp(wet_, 0.0, 1.0); float crust_ = smoothstep(0.02, 0.35, wet_) * smoothstep(0.95, 0.45, wet_);
    k *= mix(vec3(1.0), vec3(0.46, 0.475, 0.44), wet_); k = mix(k, vec3(1.18, 1.16, 1.08), 0.55 * crust_ * smoothstep(0.30, 0.62, vlN2(u * 23.0))); vlGloss = min(vlGloss, -0.34 * wet_);
  }
  if (across >= 0.0) {
    k *= 1.0 - 0.55 * (1.0 - smoothstep(0.003, 0.006 + 0.8 * px, across)) * wide;
    k *= 1.0 - 0.10 * exp(-across * 16.0);
    hgt -= 0.006 * (1.0 - smoothstep(0.0, 0.02 + px, across));
  }
  if (well < 5.1 && kind != ${FINISH.water}.0 && kind != ${FINISH.bronze}.0) {
    ${'' /* The fountain: scale and algae where the water runs and splashes. */}
    float damp = vlN2(vec2(atan(q.x, q.z - 55.0) * 7.0, q.y * 0.7)) * 0.6 + 0.4 * vlF2(q.xz * 2.0 + q.y);
    float splash = side || wn.y < 0.0 ? smoothstep(0.42, 0.72, damp) : smoothstep(0.52, 0.72, damp) * 0.7;
    float spout = fract(atan(q.x, q.z - 55.0) * 1.27324 + 0.5) - 0.5;     ${'' /* under each of the eight masks */}
    float under_ = (1.0 - smoothstep(0.02, 0.10, abs(spout) * 1.4)) * (1.0 - smoothstep(0.55, 0.75, q.y + 0.45)) * step(3.2, well);
    float wet = step(3.4, well) * (1.0 - smoothstep(0.18, 0.62, length(vec2(spout * 0.7854 * well, max(0.0, abs(well - 3.95) - 0.10) * 0.8)) + 0.25 * (damp - 0.5)));      ${'' /* the step each one falls on */}
    splash = max(splash, max(under_ * (0.55 + 0.6 * damp), wet));
    vec2 hit = vec2(spout * 0.7854 * well, well - 3.90); float hitR = length(hit);                                   ${'' /* where the rope of water breaks on the step: froth, and rings running off through the wet */}
    float froth_ = side || q.y > 0.0 ? 0.0 : smoothstep(0.105, 0.015, hitR + 0.10 * (vlN2(hit * 26.0 + vlTime * 3.0) - 0.5) + 0.05 * (vlN2(hit * 71.0 - vlTime * 5.0) - 0.5)) * (0.55 + 0.45 * vlN2(hit * 60.0 + vlTime * 4.0));
    float runs = side || q.y > 0.0 ? 0.0 : sin(hitR * 95.0 - vlTime * 11.0) * smoothstep(0.42, 0.10, hitR) * wide;
    k *= mix(vec3(1.0), vec3(0.50, 0.535, 0.455), 0.85 * splash) * (1.0 + 0.10 * runs);
    if (well > 3.3 && q.y < 0.05) {                                      ${'' /* its steps: grey with feet and years, tide marks where the spill dries, lime along their edges */}
      float mark_ = vlF2(q.xz * 1.7 + 5.0); float tide_ = 1.0 - smoothstep(0.0, 0.035, abs(mark_ - 0.52)); float crust_ = smoothstep(0.08, 0.30, wet) * smoothstep(0.65, 0.35, wet);
      k *= mix(vec3(0.62, 0.67, 0.76), vec3(0.84, 0.88, 0.95), smoothstep(0.35, 0.65, vlF2(q.xz * 0.9 + 2.0))) * (1.0 - 0.20 * smoothstep(0.50, 0.60, mark_)) * (1.0 - 0.16 * tide_ * mid);
      k = mix(k, vec3(1.06, 1.05, 1.0), 0.32 * crust_ * smoothstep(0.38, 0.62, vlF2(vec2(0.8 * q.x - 0.6 * q.z, 0.6 * q.x + 0.8 * q.z) * 11.0)));
    }
    if (!side && q.y < 0.05) { float way_ = hit.y > 0.0 ? 0.45 : 1.25; float soaked = smoothstep(0.52, 0.32, length(hit * vec2(1.0 + 0.9 * smoothstep(0.1, 0.6, hit.y), way_)) + 0.34 * (vlF2(q.xz * 4.7 + 3.0) - 0.5) + 0.10 * (vlN2(q.xz * 23.0) - 0.5)); k *= mix(vec3(1.0), vec3(0.54, 0.54, 0.57), soaked); vlGloss = min(vlGloss, -0.45 * soaked); vlMirror = max(vlMirror, 0.10 * soaked); }      ${'' /* a dark wet place under each lion */}
    k = mix(k, vec3(1.45, 1.55, 1.62), 0.62 * froth_);
    #ifndef VL_DAY
    vlPaint = mix(vlPaint, vec3(0.13, 0.62, 0.68), step(0.001, froth_)); vlLit = max(vlLit, 0.55 * froth_);
    #endif
    k *= mix(vec3(1.0), vec3(0.50, 0.60, 0.46), 0.8 * (1.0 - smoothstep(0.02, 0.20, abs(q.y - 0.56))) * step(well, 3.4));
    float turn_ = atan(q.x, q.z - 55.0);
    float drip = vlExact(vec2(turn_ * 26.0, q.y * 0.9)) * 0.65 + vlExact(vec2(turn_ * 61.0, q.y * 2.3)) * 0.35;
    float near_ = well < 2.3 ? smoothstep(1.9, 3.0, q.y) : smoothstep(0.75, 0.2, abs(q.y - 0.42)) * 0.8;                                              ${'' /* most at the lips it runs from */}
    float lime = smoothstep(0.50, 0.70, drip) * near_ * (side || wn.y < 0.2 ? 1.0 : 0.35);
    float slime = smoothstep(0.46, 0.66, vlN2(vec2(turn_ * 19.0 + 9.0, q.y * 0.7))) * near_ * (1.0 - lime);
    k = mix(k, k * vec3(0.42, 0.54, 0.30), (wn.y < -0.1 && well < 2.3 ? 0.40 : 0.80) * slime);
    k = mix(k, vec3(1.02, 0.98, 0.88) * (0.80 + 0.4 * vlN2(q.xz * 40.0 + q.y * 31.0)), 0.55 * lime);
    hgt += 0.010 * lime * drip;
    vlGloss = min(vlGloss, -0.22 * max(splash, slime));
    if (wn.y < -0.12 && q.y > 1.6 && well < 2.2) {                     ${'' /* the bowls are gadrooned under their rims */}
      float lobe = 0.5 - 0.5 * cos(atan(q.x, q.z - 55.0) * 28.0);       ${'' /* round at the bottom as well as the top: a crease there drew itself in dots */}
      k *= 0.66 + 0.42 * lobe;
      hgt += 0.012 * lobe;
    }
  }
  #endif
  if (side && dirt > 0.0) {
    float foot = 1.0 - smoothstep(0.0, 0.62, up + 0.42 * (vlN2(vec2(along * 2.3, up * 1.5)) - 0.45));
    k *= mix(vec3(1.0), vec3(0.50, 0.44, 0.36), 0.72 * dirt * foot);
    float wash = vlN2(vec2(along * 5.5, q.y * 0.30)) * 0.62 + vlN2(vec2(along * 15.0 + 7.0, q.y * 0.55)) * 0.38;
    k *= mix(vec3(1.0), vec3(0.60, 0.57, 0.53), 0.62 * run * smoothstep(0.54, 0.84, wash) * smoothstep(0.42, 0.74, vlN2(vec2(along * 0.55 + 3.0, step(4.22, up) * 7.0))) * mix(1.0, 0.0, smoothstep(0.4, 2.9, (up > 4.22 ? 7.7 - up : 4.22 - up) * (0.55 + 0.9 * vlN2(vec2(along * 4.0, 9.0))))) * wide);      ${'' /* each starts under a course or the eave and dries as it goes */}
  }
  #ifdef VL_DAY
  k *= mix(vec3(1.0), vec3(1.75, 1.62, 1.42), clamp(-wn.y, 0.0, 1.0) * smoothstep(9.0, 1.0, up) * step(31.0, q.z));      ${'' /* the sunlit paving lights what looks down on it */}
  #endif
  ${'' /* What the bake found in a crevice is brown with dirt, not grey. */}
  diffuseColor.rgb *= max(k, vec3(0.0));
  vlRise *= vlNear * 0.44 * clamp(px / 0.0030, 0.05, 1.0);                ${'' /* and nearer than the map has texels for, its slope is theirs, in squares */}
  vlRise /= 1.0 + length(vlRise) / max(0.34 * px, 1e-6);                  ${'' /* a steep little edge is worn round; without a limit every pit had a black wall */}
  vlHigh = hgt * (1.0 - smoothstep(0.006, 0.026, px));                ${'' /* past that a slope is thinner than a pixel, and crawls */}
  vlRise += slope / (1.0 + length(slope) / max(0.55 * px, 1e-6)) * (1.0 - smoothstep(0.006, 0.026, px));
  }
}`;

// One program with every finish in it is so long that a card is slow at any of it: each of a surface's programs has only the finishes it is for, and
// a sort of thing is a material (material.js) and a draw call of its own. What stands is most of the town: walls, roofs, timber, cloth.
const SORTS = {
  floor: ['slab', 'paving', 'inlay', 'basalt', 'earth'],
  land: ['hill'],
  stone: ['marble', 'stone', 'water', 'window', 'bronze', 'brass', 'counter', 'seal', 'glaze', 'glass', 'phial', 'fruit', 'cap'],
  cards: ['frond', 'sprig', 'needle', 'broad', 'blade', 'crown'],
  soft: ['blaze', 'mote', 'fall', 'spray', 'splash'],
};
const sorted = new Map(Object.entries(SORTS).flatMap(([sort, names]) => names.map((n) => [FINISH[n], sort])));
export const sortOf = (finish) => sorted.get(finish) ?? 'wall';
// SURFACE less the branches that are not a sort's: they are the one chain of ifs in it that is two spaces in.
const HEAD = /^ {2}(?:\} else )?if \((\(kind == [^()]*\))\) \{/;
export function surfaceOf(sort) {
  const lines = SURFACE.split('\n');
  const first = lines.findIndex((l) => HEAD.test(l));
  const end = lines.findIndex((l, i) => i > first && l === '  }');
  const branches = [];
  for (const l of lines.slice(first, end)) {
    const kinds = HEAD.exec(l)?.[1];
    if (kinds) branches.push({ kinds, body: [] });
    else branches.at(-1).body.push(l);
  }
  const own = branches.filter(({ kinds }) => [...kinds.matchAll(/kind == (\d+)\.0/g)].some(([, k]) => sortOf(Number(k)) === sort));
  if (first < 0 || end < 0 || branches.length < 20 || !own.length) throw new Error('village/finish.js: SURFACE is not the chain of finishes it was');
  return [...lines.slice(0, first), ...own.flatMap(({ kinds, body }, i) => ['  ' + (i ? '} else ' : '') + 'if (' + kinds + ') {', ...body]), '  }', ...lines.slice(end + 1)].join('\n');
}

// The relief: the height's slope across the screen, laid on the normal (three's bump mapping, the height worked out here).
export const RELIEF = `
{
  vec3 vlSx = dFdx(vViewPosition); vec3 vlSy = dFdy(vViewPosition);
  vec3 vlW = abs(normalize(vVlNormal)); float vlPick = vlW.y >= 0.7 ? 0.0 : vlW.x > vlW.z ? 1.0 : 2.0;      ${'' /* which way the pattern is laid here (SURFACE, side and along): where it turns there is no slope between two pixels, but a line of black dots */}
  vec2 vlDh = (abs(dFdx(vlPick)) + abs(dFdy(vlPick)) > 0.0 ? vec2(0.0) : vec2(dFdx(vlHigh), dFdy(vlHigh))) + vlRise;
  float vlSpan = max(length(vlSx), length(vlSy));
  vlDh = clamp(vlDh, vec2(-0.55 * vlSpan), vec2(0.55 * vlSpan));
  vec3 vlR1 = cross(-vlSy, normal); vec3 vlR2 = cross(normal, -vlSx);
  float vlDet = dot(-vlSx, vlR1);
  vec3 vlGrad = sign(vlDet) * (vlDh.x * vlR1 + vlDh.y * vlR2);
  normal = normalize(abs(vlDet) * normal - vlGrad);
  normal = normalize(normal + (viewMatrix * vec4(vlTilt, 0.0)).xyz);
}`;

// What a wet or a polished spot shows: the open sky over the roofs and, after hours, the two rows' lit windows and
// every lantern, each where the ray off the spot passes near it. The rows are planes and the lanterns points: a
// reflection broken by paving wants no more.
// The bright barred window that glaze, glass and cast metal show (vlRound()). false: they show the sky, the fronts and the paving only.
export const SHARP_WINDOW = true;
export const MIRROR = `
#ifndef VL_DAY
${AURORA_READ}
#endif
vec3 vlSkyAt(vec3 d) {
  #ifdef VL_DAY
  return mix(vlAir[0].rgb, vlAir[1].rgb, pow(clamp(d.y * 1.18, 0.0, 1.0), 0.6));
  #else
  return 1.30 * auroraAt(normalize(vec3(d.x, max(d.y, 0.0), d.z))) + vec3(0.014, 0.012, 0.036);
  #endif
}
${'' /* What the porch's floor shows, and the way line's bronze from the room out: the open side under the beam, with the town's fronts along its foot, */}
${'' /* the ceiling, the wall and the lit door in it, and the sixteen shafts, each where the ray passes it. */}
vec3 vlPorch(vec3 p, vec3 r) {
  #ifdef VL_DAY
  const vec3 wall = vec3(0.040, 0.036, 0.031); const vec3 over = vec3(0.060, 0.050, 0.037); const vec3 door = vec3(0.40, 0.36, 0.29); const vec3 town = vec3(0.30, 0.235, 0.17); const vec3 stone = vec3(0.075, 0.074, 0.073);
  #else
  const vec3 wall = vec3(0.026, 0.017, 0.030); const vec3 over = vec3(0.030, 0.020, 0.030); const vec3 door = vec3(0.070, 0.034, 0.150); const vec3 town = vec3(0.020, 0.018, 0.040); const vec3 stone = vec3(0.060, 0.038, 0.040);
  #endif
  float up = max(r.y, 1e-3); float way_ = 1.0; vec3 shut_ = over;
  if (p.z < 19.0) {                                                    ${'' /* in the passage: its jambs, its bronze leaves and its soffit, the room at one end and the porch at the other */}
    float a = (2.33 - (r.x > 0.0 ? p.x : -p.x)) / max(abs(r.x), 1e-3); float b = (4.2 - p.y) / up; float e = r.z < 0.0 ? (12.4 - p.z) / min(r.z, -1e-3) : 1e3; float s = min(a, min(b, e));
    vec3 h = p + r * s; float w = 0.24 + 0.06 * s;
    vec3 leaf = vec3(0.036, 0.022, 0.012); vec3 slab_ = vec3(0.36, 0.33, 0.27);
    vec3 side_ = mix(slab_, leaf, smoothstep(16.18 - w, 16.18 + w, h.z) * smoothstep(18.52 + w, 18.52 - w, h.z)); side_ = mix(side_, vec3(0.26, 0.16, 0.06), smoothstep(-w, w, 0.42 - abs(fract((h.z - 13.68) / 1.14 + 0.5) - 0.5) * 1.14 * step(h.z, 15.0) - step(15.0, h.z)) * smoothstep(0.64 - w, 0.64 + w, h.y) * smoothstep(2.5 + w, 2.5 - w, h.y));
    vec3 top_ = mix(vec3(0.15, 0.11, 0.055), slab_ * 0.7, smoothstep(0.36, 0.44, abs(fract(h.x / 1.48 + 0.5) - 0.5)));
    float far_ = p.y + r.y * (p.z + 11.0) / max(-r.z, 1e-3); vec3 hall = mix(vec3(0.54, 0.50, 0.41), vec3(0.25, 0.23, 0.19), smoothstep(1.5, 6.5, far_));
    vec3 near_ = mix(mix(hall, side_, smoothstep(-w, w, e - a)), top_, smoothstep(-w, w, min(a, e) - b));
    if (r.z < 0.05) return near_;
    vec3 m = p + r * ((19.0 - p.z) / r.z);
    way_ = smoothstep(0.45, -0.45, m.y - 4.2) * smoothstep(0.25, -0.25, abs(m.x) - 2.2); shut_ = mix(side_, top_, smoothstep(-w, w, a - b));
    if (way_ <= 0.0) return shut_;
  }
  vec3 sky_ = vlSkyAt(r);
  #ifndef VL_DAY
  sky_ = mix(sky_, vec3(dot(sky_, vec3(0.33))), 0.35) * 0.62;          ${'' /* under a roof the aurora is a sheen, or it lies on the floor in patches of no shape */}
  #endif
  vec3 c = mix(town, sky_, smoothstep(0.16, 0.26, r.y / length(r.xz)));
  float te = r.z > 0.0 ? (31.0 - p.z) / max(r.z, 1e-3) : (19.0 - p.z) / min(r.z, -1e-3); float ts = (12.2 - (r.x > 0.0 ? p.x : -p.x)) / max(abs(r.x), 1e-3); float t = min(te, ts);
  vec3 h = p + r * t; float soft_ = 0.05 + 0.03 * t;
  if (r.z < 0.0 && te < ts) c = mix(wall, door, smoothstep(soft_, -soft_, max(abs(h.x) - 2.2, h.y - 4.2)));
  c = mix(c, over, smoothstep(9.6 - 4.0 * soft_, 9.6 + 4.0 * soft_, h.y));
  if (abs(r.z) > 0.02) for (int i = 0; i < 3; i++) {
    float z = i == 0 ? 30.0 : i == 1 ? 26.4 : 22.8; float s = (z - p.z) / r.z; if (s < 0.0) continue;
    vec2 g = p.xz + r.xz * s; vec2 a = vlShaft(vec2(clamp(g.x, -12.0, 12.0), z)); vec2 to = a - p.xz; vec2 dir = normalize(r.xz);
    float off_ = abs(to.x * dir.y - to.y * dir.x); float y = p.y + up * dot(to, dir) / length(r.xz); float far_ = 0.015 + 0.012 * length(to);
    float half_ = y < 0.20 ? 0.98 : y < 0.58 ? 0.84 : 0.62 - 0.010 * y;
    c = mix(c, stone * (0.75 + 0.9 * pow(min(off_ / half_, 1.0), 3.0)), smoothstep(half_ + far_, half_ - far_, off_) * step(y, 9.6) * step(0.0, dot(to, dir)));
  }
  return mix(shut_, c, way_);
}
${'' /* What glaze, glass and cast metal show: the paving under them, the fronts across the way with their windows alight, the sky over the roofs; and */}
${'' /* under a roof the dark of the room, but for the side it is open on. */}
vec3 vlRound(vec3 p, vec3 r) {
  float open_ = smoothstep(0.15, 0.70, vVl.w / 255.0); float up_ = r.y / max(length(r.xz), 1e-3);
  vec2 way_ = abs(p.x) > 20.0 && p.z > 31.0 && p.z < 81.0 ? vec2(-sign(p.x), 0.0) : normalize(vec2(0.0, 55.0) - p.xz + 1e-3); float out_ = smoothstep(-0.10, 0.65, dot(r.xz, way_));
  #ifdef VL_DAY
  vec3 floor_ = mix(vec3(0.10, 0.085, 0.068), vec3(0.50, 0.42, 0.32), smoothstep(-1.3, -0.12, up_)); vec3 fronts = vec3(0.36, 0.285, 0.21) * (0.70 + 0.5 * vlN2(r.xz * 5.0 + 9.0)); vec3 dark_ = vec3(0.050, 0.036, 0.026);
  #else
  vec3 floor_ = vec3(0.013, 0.012, 0.026); vec3 fronts = vec3(0.022, 0.018, 0.038) + vec3(0.55, 0.29, 0.10) * smoothstep(0.52, 0.80, vlN2(r.xz * 5.0 + 9.0)) * smoothstep(0.02, 0.10, up_) * smoothstep(0.40, 0.25, up_); vec3 dark_ = vec3(0.022, 0.013, 0.012);
  #endif
  vec3 sky_ = vlSkyAt(vec3(r.x, max(r.y, 0.0), r.z));
  #ifdef VL_DAY
  if (!vlCast) { sky_ *= 2.3; floor_ *= 1.7; fronts *= 1.4; }               ${'' /* a glaze gives back a tenth of what it sees: the day beside it is that much brighter than the shade it stands in */}
  #else
  sky_ = mix(vec3(dot(sky_, vec3(0.30, 0.45, 0.25))), sky_, 0.35 * open_) * 0.7;      ${'' /* on a pot or a plate the aurora is a cold sheen, or it is a rash of pink and green */}
  #endif
  vec3 c = mix(floor_, fronts, smoothstep(-0.10, 0.03, up_)); c = mix(c, sky_, smoothstep(0.24, 0.46, up_) * mix(0.05 + 0.50 * out_ * smoothstep(2.2, 0.5, up_), 1.0, open_));
  c = mix(c, dark_, (1.0 - open_) * (1.0 - 0.75 * out_));
  ${'' /* One sharp light in it, as in a wet eye: the bright gap between the roofs, barred down its middle; after hours a lit window's. */}
  #if ${SHARP_WINDOW ? 1 : 0}
  float az_ = dot(normalize(r.xz + 1e-4), vec2(-way_.y, way_.x)) - 0.22; float pane_ = (1.0 - smoothstep(0.15, 0.20, abs(az_))) * smoothstep(0.010, 0.024, abs(az_)) * smoothstep(0.25, 0.30, r.y) * (1.0 - smoothstep(0.62, 0.66, r.y)) * step(0.0, dot(r.xz, way_));
  #else
  float pane_ = 0.0;
  #endif
  #ifdef VL_DAY
  return c + vec3(1.0, 1.02, 1.06) * (pane_ * (vlCast ? 1.0 : 4.4) * mix(0.35, 1.0, open_));
  #else
  return c + vec3(1.0, 0.62, 0.28) * (pane_ * (vlCast ? 0.30 : 1.3));
  #endif
}
${'' /* What stands behind a glass: the ray through it, on to the paving or to the fronts across the square, their red foot and their plaster, or the sky; in a shop its dark wall. */}
vec3 vlBehind(vec3 p, vec3 d) {
  float open_ = smoothstep(0.10, 0.55, vVl.w / 255.0) * step(abs(p.x), 26.8); float down = d.y < -1e-3 ? (p.y + 0.45) / -d.y : 1e3;
  float wall = min((d.x > 0.0 ? 27.0 - p.x : 27.0 + p.x) / max(abs(d.x), 1e-3), (d.z > 0.0 ? 81.0 - p.z : p.z - 31.0) / max(abs(d.z), 1e-3)); wall = wall < 0.0 ? 6.0 : wall;
  vec3 h = p + d * min(down, wall); float up = h.y + 0.45; float blot = vlF2(h.xz * 0.9 + h.y);
  #ifdef VL_DAY
  vec3 c = down < wall ? vec3(0.27, 0.240, 0.195) * (0.45 + 0.95 * blot) : mix(vec3(0.25, 0.130, 0.090), mix(vec3(0.34, 0.285, 0.210), vlAir[0].rgb, smoothstep(7.0, 8.5, up)), smoothstep(0.2, 1.8, up)) * (0.55 + 0.8 * blot);
  return mix(vec3(0.050, 0.046, 0.030) * (0.6 + 0.8 * blot), c, open_);
  #else
  vec3 c = down < wall ? vec3(0.016, 0.015, 0.030) : vec3(0.030, 0.024, 0.046) + vec3(0.30, 0.16, 0.06) * smoothstep(0.60, 0.80, vlN2(h.xz * 0.5 + 9.0)) * smoothstep(5.0, 2.0, up);
  return mix(vec3(0.030, 0.018, 0.014), c, open_);
  #endif
}
vec3 vlShown(vec3 p, vec3 r, bool ground) {
  if (ground && p.y > -0.05 && p.z < 31.25 && p.z > 12.0 && abs(p.x) < 12.3) return vlPorch(p, r);
  if (!ground) return vlRound(p, r);
  vec3 to_ = r;
  #ifndef VL_DAY
  if (p.y < 0.3) { vec2 a_ = normalize(r.xz + 1e-4) * mix(length(r.xz), 0.80, 0.42); to_ = normalize(vec3(a_.x, max(r.y, 0.12), a_.y)); }      ${'' /* broken water draws the sky out toward the eye */}
  #endif
  vec3 c = vlSkyAt(to_);
  vec2 in_ = p.xz - vec2(0.0, 55.0);
  if (p.y > 0.3 && p.y < 0.8 && dot(in_, in_) < 11.6) {                 ${'' /* the pool shows the stem that stands in it, and the great bowl over it */}
    float s_ = -dot(in_, r.xz) / max(dot(r.xz, r.xz), 1e-4); float by = length(in_ + r.xz * s_); float up_ = p.y + r.y * s_;
    float stem = s_ > 0.0 && up_ < 2.2 ? 1.0 - smoothstep(0.40, 0.56, by) : 0.0;
    vec2 at_ = in_ + r.xz * ((2.15 - p.y) / max(r.y, 0.02)); float bowl = 1.0 - smoothstep(1.75, 2.05, length(at_));
    #ifdef VL_DAY
    return mix(c, vec3(0.115, 0.100, 0.075), max(stem, bowl));
    #else
    return mix(c * 1.3, vec3(0.012, 0.075, 0.090), max(stem, bowl));
    #endif
  }
  if (abs(p.x) > 27.0 || p.z < 30.0) return c;
  #ifndef VL_DAY
  c = mix(vec3(dot(c, vec3(0.30, 0.45, 0.25))), c, 0.62);              ${'' /* and pales it */}
  c = mix(vec3(0.085, 0.045, 0.150), c, smoothstep(0.30, 0.85, vlMirror));      ${'' /* where the film is thin the sky is only a tint */}
  #endif
  if (p.z > 79.6) return mix(c, vec3(0.020, 0.018, 0.040), abs(p.x) < 4.6 ? 0.6 : 0.3);      ${'' /* the street: walls close by on both sides */}
  float t = r.x > 0.0 ? (26.6 - p.x) / max(r.x, 1e-3) : (-26.6 - p.x) / min(r.x, -1e-3);
  float tz = r.z > 0.0 ? (79.0 - p.z) / max(r.z, 1e-3) : (p.z - 30.5) / max(-r.z, 1e-3);
  bool row = t < tz;
  vec3 h = p + r * min(t, tz);
  float seam = smoothstep(0.0, 0.35, abs(t - tz) / (t + tz));          ${'' /* where the two walls meet, neither ends sharply */}
  float roof = row ? mix(4.5, 11.5, smoothstep(33.0, 39.0, h.z)) : r.z > 0.0 ? mix(5.0, 9.5, smoothstep(4.0, 8.0, abs(h.x))) : mix(17.0 - 0.36 * abs(h.x), 6.0, smoothstep(10.0, 16.0, abs(h.x)));
  float hid = 1.0 - smoothstep(roof - 1.6, roof + 1.6, h.y);
  vec3 wall = vec3(0.020, 0.018, 0.040);
  if (row) {
    float s = (h.z - (r.x > 0.0 ? 37.0 : 37.7)) / (r.x > 0.0 ? 4.55 : 6.17);
    float w = (1.0 - smoothstep(0.02, 0.27, abs(fract(s) - 0.5))) * smoothstep(3.6, 5.6, h.y) * (1.0 - smoothstep(5.6, 7.8, h.y));
    w *= smoothstep(5.0, 13.0, t);                                       ${'' /* close under them a window was a soft round spot */}
    wall += vec3(0.80, 0.42, 0.15) * w * (0.20 + 0.55 * vlH2(vec2(floor(s), r.x > 0.0 ? 1.0 : 2.0)));
  }
  return mix(c, wall, mix(0.55, hid, seam));
}
#if VL_LAMPS > 0
${'' /* On the floor, the lamps that one in the view can show and no others (sight.js, mirrored()), in the same order. */}
#ifdef VL_OF_FLOOR
uniform vec4 vlGlintAt[VL_LAMPS]; uniform vec4 vlGlintOf[VL_LAMPS];
#define VL_GLINT_AT vlGlintAt
#define VL_GLINT_OF vlGlintOf
#else
#define VL_GLINT_AT vlLampAt
#define VL_GLINT_OF vlLampOf
#endif
vec3 vlGlints(vec3 p, vec3 r) {
  vec3 sum = vec3(0.0); float low = 1.0 - smoothstep(0.42, 0.74, r.y);      ${'' /* looked steeply down on, a lamp in the paving was a round spot with nothing to have thrown it */}
  if (low <= 0.0) return sum;
  for (int i = 0; i < VL_LAMPS; i++) {
    if (VL_GLINT_AT[i].w <= 0.0) break;                                  ${'' /* the list is longer than its lamps */}
    vec3 to = VL_GLINT_AT[i].xyz - p;
    float s = dot(to, r);
    if (s <= 0.0) continue;
    vec3 off = to - r * s;
    float w = 0.13 + 0.025 * s;
    float d2 = dot(off.xz, off.xz) + off.y * off.y * 0.022;           ${'' /* a lamp in broken water is a column, bright at its core */}
    float e = d2 / (w * w);
    if (e > 40.0) continue;
    vec3 c = VL_GLINT_OF[i].rgb; if (vlFire(c)) c *= vec3(0.26, 0.36, 0.30) * smoothstep(9.0, 18.0, s);      ${'' /* a fire sits deep in its forge or its oven: the paving sees its glow and not itself */}
    sum += c * (0.55 * exp(-e * 2.2) + 0.32 / (1.0 + e * e * 2.0)) / (1.0 + 0.012 * s * s);
  }
  return sum * low;
}
#endif`;

// Shapes on plain cards. VL_CUT, a tree's fronds, needles and leaves, grass, a far tree: cut out, their edges smoothed by the
// card's own samples (material.js o.cut: alpha to coverage). VL_SOFT, fire and falling water: laid over what is behind them,
// thin where they are thin (o.soft). vlCov: how much of the spot is covered. vlDeep: how lit a leaf is, how hot a flame, how
// white the water. A piece knows where it is on its card: s across, from the middle, and t up it.
export const CUTOUT = `
float vlDeep = 1.0; vec3 vlLeaf = vec3(1.0); vec3 vlBurn = vec3(0.0);                          ${'' /* and the colour of fire, or of smoke */}
#ifdef VL_CUT
float vlWhich = 0.0;                                                  ${'' /* which large leaf is cut out of it (paint.js), or none */}
bool vlSown = vVl.z > ${SOWN}.0 - 0.5;                                          ${'' /* a tree's own leaf, not a bush's (bundle.js) */}
#endif
#if defined(VL_CUT) || defined(VL_SOFT)
float vlCov = 0.0;
{
  float kind = floor(vVl.z + 0.5); if (kind > ${SOWN}.0 - 0.5) kind -= ${SOWN}.0;
  vec2 a = vVlOwn.xy / max(vVlOwn.zw * 2.0, vec2(1e-4));
  float s = abs(a.x) > abs(a.y) ? a.x : a.y; float t = vVlSeed.y; float sd = vVlSeed.x; vec3 q_ = vVlPos;
  float side = step(0.0, s); float as = abs(s);
  #ifdef VL_CUT
  float px = max(max(fwidth(t), fwidth(s)), 1e-5); float far = min(fwidth(t), fwidth(s));      ${'' /* a card seen edge-on is no farther off */}
  float off_ = exp2(clamp(ceil(log2(px / (kind == ${FINISH.frond}.0 ? 0.0085 : kind == ${FINISH.needle}.0 ? 0.0115 : 0.0065))), 0.0, 3.0));     ${'' /* leaves thinner than a pixel run together two by two, and again: further off it has fewer, larger ones, never a grey */}
  if (vlSown) vlWhich = floor(vVlOwn.w * 2.0 + 0.5) - 1.0;
  if (vlWhich > 3.5) {                                                    ${'' /* acanthus: a leaf is two cards, its foot and its head, cut into lobes that point to its tip, each toothed */}
    float half_ = mod(floor(sd * 63.75 + 0.5), 2.0); float T = 0.5 * (half_ + t); float env = 0.46 * pow(sin(3.1416 * clamp(0.07 + 0.93 * T, 0.0, 1.0)), 0.75);
    float v = T * 6.5 - as * 2.4 + 0.35 * side; float f = fract(v); float lobe = sqrt(max(0.0, 1.0 - (2.0 * f - 1.0) * (2.0 * f - 1.0))); float tooth = abs(fract(v * 4.0) - 0.5) * 2.0;
    float edge = env * (0.34 + 0.66 * lobe - 0.10 * tooth * (1.0 - T)) * smoothstep(1.0, 0.93, T);
    vlCov = clamp((max(edge, 0.020 * step(T, 0.5)) - as) / px + 0.5, 0.0, 1.0);
    float rib = 1.0 - smoothstep(0.010, 0.026 + px, as); float vein = (1.0 - smoothstep(0.05, 0.12 + 3.0 * px, abs(f - 0.52))) * step(as, edge * 0.86);
    vlDeep = (0.62 + 0.34 * smoothstep(0.0, 0.8, T) + 0.16 * as / max(edge, 0.02)) * (side > 0.5 ? 1.08 : 0.90) * (0.72 + 0.28 * lobe) + 0.30 * rib + 0.16 * vein;
  } else if (vlWhich > 2.5) {                                              ${'' /* laurel, and what is like it: a plain leaf with a point, keeled along its rib */}
    float T = clamp((t - 0.06) / 0.94, 0.0, 1.0); float edge = 0.48 * pow(sin(3.1416 * pow(T, 0.86)), 0.85) * step(0.06, t);
    vlCov = clamp((max(edge, 0.018 * step(t, 0.12)) - as) / px + 0.5, 0.0, 1.0);
    float rib = 1.0 - smoothstep(0.010, 0.030 + px, as); float vein = 1.0 - smoothstep(0.06, 0.16 + 6.0 * px, abs(fract(t * 7.0 - as * 2.2) - 0.5));
    vlDeep = (0.70 + 0.26 * t) * (side > 0.5 ? 1.12 : 0.86) + 0.22 * rib + 0.08 * vein * step(px, 0.03);
  } else if (vlWhich > 0.5) {                                              ${'' /* vine and ivy: lobes about the head of the stalk, the vine's five toothed and close together, the ivy's plain and cut deep */}
    bool vine_ = vlWhich > 1.5; vec2 p = vec2(s + 0.10 * (sd - 0.5) * (t - 0.2), t - 0.21); float r = length(p); float th = abs(atan(p.x, p.y));
    float out_ = 0.0; float vein = 0.0; float thin_ = 0.006 + 0.6 * px;
    for (int i = 0; i < 3; i++) {
      float at_ = float(i) * (vine_ ? 1.02 : 0.92); float d = abs(th - at_);
      float R = (vine_ ? vec3(0.77, 0.60, 0.44) : vec3(0.77, 0.54, 0.40))[i] * (0.94 + 0.12 * fract(sd * (7.0 + float(i))));
      out_ = max(out_, R * (1.0 - (vine_ ? 0.62 * (0.76 + 0.26 * d) : 1.05) * d));
      float off_x = r * sin(min(d, 1.5)); vein = max(vein, (1.0 - smoothstep(thin_, thin_ * 2.2, off_x + 0.010 * r / R)) * step(r, R * 0.92));
      if (vine_) vein = max(vein, 0.55 * (1.0 - smoothstep(0.05, 0.14 + 8.0 * px, abs(fract(r * 8.0 - off_x * 9.0) - 0.5))) * step(off_x, 0.16) * step(d, 0.52) * step(r, out_ * 0.94));
    }
    if (vine_) out_ *= 1.0 - 0.13 * abs(fract(th * 6.2 + 0.5) - 0.5) * 2.0;
    vlCov = max(clamp((out_ - r) / px * 0.8 + 0.5, 0.0, 1.0), clamp((0.012 - as) / px + 0.5, 0.0, 1.0) * step(t, 0.21));
    vlDeep = (0.74 + 0.22 * r / max(out_, 0.05)) * (p.x > 0.0 ? 1.06 : 0.90) * (0.92 + 0.16 * vlN2(p * 9.0 + sd * 40.0)) + (vine_ ? 0.26 : 0.34) * vein * smoothstep(0.045, 0.012, px);
  } else if (kind == ${FINISH.frond}.0) {                                 ${'' /* cypress: a tuft of cords, each toothed with scaled twigs, bent up toward the tip */}
    vec2 p0 = vec2(s * 0.62 - 0.05 * sin(t * 3.1 + sd * 6.28) * t, t);
    float hand = step(0.0, p0.x); float ax = abs(p0.x);
    float grow = pow(off_, 0.6); float rows_ = 12.0 / grow;
    vlCov = clamp((0.010 * (1.0 - 0.7 * t) * grow - ax) / px + 0.5, 0.0, 1.0) * step(t, 0.96); vlDeep = 0.35 + 0.5 * t;
    for (int i = 0; i < 5; i++) {
      float row = floor(t * rows_ + 0.5 * hand) - float(i);
      if (row < -0.5) break;
      float h = vlH2(vec2(row, hand) + sd * 40.0); float g = fract(h * 17.3);
      float by = (row - 0.5 * hand + 0.35 * (g - 0.5)) / rows_;
      float turn_ = 0.42 + 0.50 * g; vec2 dir = vec2(sin(turn_), cos(turn_));
      vec2 p = vec2(ax, t - by);
      float len = (0.15 + 0.24 * h) * (1.0 - 0.45 * by);
      float al = dot(p, dir) / len; float ac = p.x * dir.y - p.y * dir.x;
      if (al <= 0.0 || al >= 1.0) continue;
      ac += 0.05 * al * al;
      float tooth = fract(al * (6.0 + 3.0 * h) / grow + abs(ac) * 26.0 / grow + g * 5.0);
      float half_ = grow * (0.006 + 0.021 * (1.0 - tooth)) * (1.0 - 0.55 * al);
      float c = clamp((half_ - abs(ac)) / px + 0.5, 0.0, 1.0);
      if (c > vlCov) { vlCov = c; vlDeep = mix(0.34, 1.18, 0.60 * al + 0.40 * t) * (0.74 + 0.52 * g) * (0.80 + 0.35 * tooth); }
    }
    float plume = 0.27 * pow(sin(3.1416 * min(0.999, 0.10 + 0.90 * t)), 0.7) * (0.26 + 1.25 * vlN2(vec2(t * 34.0 - ax * 30.0 + sd * 31.0, hand * 5.0 + sd * 17.0)));      ${'' /* too far off for its cords: the tuft whole, its edge ragged */}
    float whole = clamp((plume * smoothstep(0.012, 0.036, far) - 0.02 - ax) / px + 0.5, 0.0, 1.0);
    if (whole > vlCov) { vlCov = whole; vlDeep = (0.34 + 0.56 * t) * (0.45 + 1.1 * vlN2(vec2(ax * 12.0 + sd * 40.0, t * 34.0 - ax * 30.0))); }
  } else if (kind == ${FINISH.needle}.0 && !vlSown) {                     ${'' /* rosemary: upright shoots, thin leaves all the way up them */}
    float g_ = pow(off_, 0.7);
    for (int i = 0; i < 6; i++) {
      float h = vlH2(vec2(float(i) + 3.0, sd * 60.0)); float lean_ = (float(i) - 2.5) * 0.115 + 0.22 * (h - 0.5) + (s - 0.0) * 0.25 * t;
      vec3 c = vlTwig(vec2(s - (float(i) - 2.5) * 0.085, t - 0.10 * fract(h * 9.0)), vec2(sin(lean_), cos(lean_)), 0.56 + 0.32 * fract(h * 31.0), 30.0 / g_, 0.105, 0.0052 * g_, 0.62, h, px);
      if (c.x > vlCov) { vlCov = c.x; vlDeep = mix(0.30, 1.15, 0.45 * c.y + 0.55 * t) * (0.72 + 0.5 * c.z); vlLeaf = mix(vec3(0.86, 0.96, 0.92), vec3(1.16, 1.10, 0.80), t); }
    }
  } else if (kind == ${FINISH.sprig}.0 && vlSown) {                       ${'' /* olive: twigs off one stalk, small narrow leaves in pairs, dark above and silver below */}
    float g_ = pow(off_, 0.62);
    for (int i = 0; i < 6; i++) {
      float h = vlH2(vec2(float(i) + 5.0, sd * 60.0)); float g = fract(h * 23.7); float hand = mod(float(i), 2.0) * 2.0 - 1.0;
      vec2 foot_ = vec2(0.05 * hand * g, i == 0 ? 0.0 : 0.02 + 0.115 * float(i)); float lean_ = i == 0 ? 0.25 * (h - 0.5) : hand * (0.55 + 0.65 * g);
      vec3 c = vlTwig(vec2(s, t) - foot_, vec2(sin(lean_), cos(lean_)), i == 0 ? 0.80 : 0.30 + 0.14 * h, 17.0 / g_, 0.120 * sqrt(g_), 0.0112 * g_, 0.72, h, px);
      if (c.x > vlCov) { vlCov = c.x; vlDeep = mix(0.40, 1.08, 0.35 * c.y + 0.65 * t) * (0.80 + 0.36 * c.z); vlLeaf = fract(c.z * 13.7) < 0.34 ? vec3(1.42, 1.40, 1.62) : vec3(0.82, 0.90, 0.74); }
    }
  } else if (kind == ${FINISH.needle}.0) {                                ${'' /* stone pine: shoots, each a brush of long needles swept up and forward round its twig, not a star */}
    for (int i = 0; i < 9; i++) {
      float h = vlH2(vec2(float(i) + 3.0, sd * 60.0)); float g = fract(h * 23.7);
      vec2 foot_ = vec2((h - 0.5) * 0.68, 0.03 + 0.078 * float(i) + 0.05 * (g - 0.5));
      float lean_ = (h - 0.5) * 1.5 + 0.35 * (fract(h * 91.0) - 0.5); vec2 dir = vec2(sin(lean_), cos(lean_));
      vec2 p = vec2(s, t) - foot_; float along_ = dot(p, dir); float off_x = p.x * dir.y - p.y * dir.x;
      float R = 0.21 + 0.08 * g;
      if (along_ < -0.04 || along_ > R || abs(off_x) > 0.17) continue;
      ${'' /* Needles leave the twig all along its last hand's breadth: each is followed back to where it started. */}
      float ang = atan(off_x, along_ + 0.075); float r = length(vec2(off_x, along_ + 0.075)) - 0.020;
      ang -= 0.55 * ang * smoothstep(0.05, R, r) * (0.4 + 0.6 * abs(ang));      ${'' /* and bows a little toward the tip */}
      float many_ = 34.0 / off_;
      float v = ang * many_ / 2.3 + h * 9.0; float id = floor(v); float w = vlH2(vec2(id, float(i) + sd * 60.0));
      float len = R * (0.66 + 0.34 * w) * (0.62 + 0.38 * cos(ang * 1.25));
      float half_ = 0.0040 * off_ * (1.0 - 0.72 * r / len);
      float c = clamp((half_ - abs(fract(v) - 0.5 + 0.35 * (w - 0.5)) * 2.3 / many_ * r) / px + 0.5, 0.0, 1.0) * clamp((len - r) / px + 0.5, 0.0, 1.0) * step(abs(ang), 0.98);
      float body = clamp((R * (0.26 + 0.70 * vlN2(vec2(ang * 5.0 + sd * 40.0, float(i) * 3.0 + sd * 9.0))) * cos(ang * 0.9) * max(0.62, smoothstep(0.010, 0.040, far)) - r) / px + 0.5, 0.0, 1.0) * step(abs(ang), 1.3);      ${'' /* from far off it is whole */}
      float twig = clamp((0.0085 * (1.0 - along_ / (R * 0.7)) - abs(off_x)) / px + 0.5, 0.0, 1.0) * step(along_, R * 0.6);
      c = max(c, body);
      if (c > vlCov) { vlCov = c; vlDeep = mix(0.34, 1.20, smoothstep(0.02, 0.95, r / R)) * (0.72 + 0.5 * w) * (0.66 + 0.48 * t); }
      if (twig > vlCov) { vlCov = twig; vlDeep = 0.30; }
    }
  } else if (kind == ${FINISH.sprig}.0 || kind == ${FINISH.broad}.0) {   ${'' /* olive: narrow leaves in pairs; box and scrub: round ones */}
    bool round_ = kind == ${FINISH.broad}.0;
    float grow = round_ ? sqrt(off_) : pow(off_, 0.55);
    float rows_ = (vlSown ? 13.0 : round_ ? 12.5 : 8.5) / grow; float long_ = vlSown ? 0.165 * sqrt(grow) : round_ ? 0.165 : 0.23; float half_ = (vlSown ? 0.0135 : round_ ? 0.026 : 0.021) * grow;      ${'' /* a crown's own: many, narrow */}
    vlCov = clamp((0.007 - as) / px + 0.5, 0.0, 1.0) * step(t, 0.9); vlDeep = 0.4;
    for (int i = 0; i < 3; i++) {
      float row = floor(t * rows_ + 0.5 * side) - float(i);
      if (row < -0.5) break;
      float h = vlH2(vec2(row, side) + sd * 40.0); float turn_ = round_ ? 0.95 + 1.1 * (h - 0.5) : 0.72 + 0.5 * (h - 0.5);
      if (round_ && fract(h * 53.0) < 0.14) continue;                      ${'' /* scrub: no two leaves set alike, and some gone */}
      vec2 dir = vec2(sin(turn_), cos(turn_));
      vec2 p = vec2(as, t - (row - 0.5 * side + (round_ ? 0.7 * (fract(h * 7.0) - 0.5) : 0.0)) / rows_);
      float len = long_ * (round_ ? 0.55 + 0.75 * fract(h * 29.0) : 0.75 + 0.5 * h) * (1.0 - 0.35 * t);
      float al = dot(p, dir) / len; float ac = p.x * dir.y - p.y * dir.x;
      if (al <= 0.0 || al >= 1.0) continue;
      float c = clamp((half_ * sin(3.1416 * pow(al, 0.8)) - abs(ac)) / px + 0.5, 0.0, 1.0);
      if (c > vlCov) { vlCov = c; vlDeep = mix(0.30, 1.10, 0.45 * al + 0.55 * t) * (ac > 0.0 ? 1.12 : 0.82) * (0.78 + 0.44 * h) * (round_ ? 0.62 + 0.62 * fract(h * 17.0) : 1.0); }
    }
  } else if (kind == ${FINISH.blade}.0) {                                 ${'' /* grass, and lavender, whose paint is violet: four sheaves out of one root, each bowed its own way. Its card is cut to them by the same numbers (blades.js) */}
    bool heads_ = diffuseColor.r > diffuseColor.g; float dry_ = q_.z > 79.5 && abs(q_.x) < 27.5 ? 0.30 : 1.0;
    float thick_ = pow(off_, 0.75); float many_ = 1.0 / thick_;
    for (int i = 0; i < 4; i++) {
      if (vlCov > 0.98) break; if (!heads_ && (i == 2 || i == 1 && px > 0.016)) continue;      ${'' /* grass has two of the tall ones, and far off one */}
      float l = float(i); float h1 = vlH2(vec2(l + 2.0, sd * 70.0)); float h2 = fract(h1 * 31.7); bool low_ = i == 3;      ${'' /* the last is the short growth at its foot */}
      float half_ = low_ && !heads_ ? mix(0.10, 0.44, smoothstep(-0.02, 0.36, t)) : mix(0.085 + 0.045 * l, 0.27 + 0.045 * l, pow(t, 0.8));      ${'' /* out of one root too, or its foot is a comb */}
      float bow_ = ((h1 - 0.5) * (heads_ ? 0.30 : 0.62) + 0.06 * (l - 1.5)) * t * t;
      float v = (s - bow_ - 0.05 * (h2 - 0.5)) / (2.0 * half_) + 0.5; if (v <= 0.0 || v >= 1.0) continue;
      float n = floor((heads_ ? 9.0 + 2.0 * l : low_ ? 24.0 : 13.0 + 2.0 * l) * many_ + 0.5); float id = floor(v * n);
      float h = vlH2(vec2(id + 1.0, l * 7.0 + sd * 70.0)); float g = fract(h * 17.3); float e = fract(h * 53.1);
      float edge_ = abs(2.0 * (id + 0.5) / n - 1.0);
      float tall = low_ ? (0.16 + 0.26 * h) * (1.0 - 0.4 * edge_) : (heads_ ? 0.46 + 0.52 * h : 0.30 + 0.68 * h * (0.5 + 0.5 * g)) * (1.0 - 0.34 * edge_ * edge_);
      if (t > tall || !heads_ && t < 0.11 * edge_ * edge_) continue;           ${'' /* round at its root, as it stands on the ground, not cut off along a line */}
      float r = t / tall; float at_ = 0.5 + 0.30 * (g - 0.5) + 0.44 * (e - 0.5) * r * r;                 ${'' /* each bends over toward its tip */}
      float w = (0.0046 + 0.0024 * g) * thick_ * (1.0 - 0.80 * r) + 0.0008;
      float ear_ = heads_ ? smoothstep(0.17, 0.14, tall - t) * smoothstep(0.0, 0.04, tall - t) : low_ || e < 0.74 ? 0.0 : smoothstep(0.17, 0.12, tall - t) * smoothstep(0.0, 0.07, tall - t);
      w += ear_ * thick_ * (heads_ ? 0.0036 + 0.0052 * abs(sin(t * 75.0 + 9.0 * h)) : 0.0026 + 0.0022 * abs(sin(t * 110.0)));
      float c = clamp((w - abs(fract(v * n) - at_) / n * 2.0 * half_) / px + 0.5, 0.0, 1.0);
      if (c > vlCov) {
        vlCov = c; vlDeep = mix(0.26, 1.12, smoothstep(0.0, 0.72, low_ ? t * 1.6 : r)) * (0.70 + 0.5 * e);
        #ifdef VL_DAY
        vec3 straw_ = vec3(1.42, 1.00, 0.86) * (0.72 + 0.42 * sd); vec3 fresh_ = vec3(0.74, 0.98, 0.72); const vec3 stem_ = vec3(0.70, 1.30, 0.24); const vec3 bloom_ = vec3(0.62, 0.52, 0.80);
        #else
        vec3 straw_ = vec3(1.75, 1.32, 1.12); vec3 fresh_ = vec3(0.92, 1.0, 0.86); const vec3 stem_ = vec3(0.48, 0.86, 0.42); const vec3 bloom_ = vec3(0.52, 0.50, 0.54);      ${'' /* grey in the dark: what glows there is the mushrooms */}
        #endif
        vlLeaf = heads_ ? mix(stem_ * (0.62 + 0.5 * e), bloom_ * (0.75 + 0.6 * g), step(0.35, ear_)) : mix(fresh_, straw_, max(ear_, clamp(dry_ * (0.85 * smoothstep(0.10, 0.80, r) + 0.9 * (g - 0.40) + 0.55 * (sd - 0.45)), 0.0, 1.0)));
      }
    }
  } else {                                                                   ${'' /* a tree far off: an oak or an olive in lumps, a stone pine or a cypress */}
    float sort = fract(sd * 7.31);
    bool flame_ = vVlOwn.z < 1.55; bool low_ = vVlOwn.z < 3.25; bool flat_ = sort > 0.90 && !low_;      ${'' /* a card's width tells what it is: a cypress, a hedge's scrub, an olive, a tree (detail.py hillside()) */}
    if (!flame_ && t > 0.16 && dot(vec2(s * 1.96, (t - 0.56) * 2.2), vec2(s * 1.96, (t - 0.56) * 2.2)) > 1.0) discard;      ${'' /* the card's corners */}
    float leafy = 0.075 * (vlN2(vec2(s * 23.0 + sd * 30.0, t * 23.0)) - 0.5) + (px < 0.02 ? 0.055 * (vlN2(vec2(s * 57.0 + sd * 30.0, t * 57.0)) - 0.5) : 0.0);
    vlDeep = 0.0;
    if (flame_) {
      float high = clamp((t - 0.05) / 0.93, 0.0, 1.0); float w = 0.46 * smoothstep(-0.10, 0.22, high) * pow(1.0 - high, 0.62);
      vlCov = clamp((w + leafy * 1.6 - as) / px + 0.5, 0.0, 1.0) * step(0.05, t);
      vlDeep = (0.34 + 0.50 * smoothstep(-0.32, 0.32, s) + 0.5 * (vlN2(vec2(s * 40.0 + sd * 9.0, t * 17.0)) - 0.5)) * (0.7 + 0.4 * t);
    } else {
      int lumps = px > 0.025 && !flat_ ? 6 : 8;                              ${'' /* a small one has no use for all of them */}
      for (int i = 0; i < lumps; i++) {
        float h = vlH2(vec2(float(i) + 1.0, sd * 83.0)); float g = fract(h * 31.7); float e = fract(h * 77.1);
        vec2 c = flat_ ? vec2((float(i) - 3.5) * 0.105 + 0.05 * (g - 0.5), 0.76 + 0.07 * (h - 0.5) - 0.010 * (float(i) - 3.5) * (float(i) - 3.5)) : vec2(0.29 * sin(float(i) * 2.4 + sd * 6.0) * (0.45 + 0.55 * g), (low_ ? 0.40 : 0.53) + 0.27 * cos(float(i) * 2.4 + sd * 6.0) * (0.35 + 0.65 * h) + 0.10 * (e - 0.5));
        float R = flat_ ? 0.095 + 0.035 * e : low_ ? 0.085 + 0.095 * e : 0.115 + 0.125 * e;
        vec2 p = (vec2(s, t) - c) / vec2(R, R * (flat_ ? 0.72 : low_ ? 1.55 : 0.98));      ${'' /* a low one's card is far wider than high: round in metres, not on the card */}
        float r = length(p);
        float in_ = clamp((R * (1.0 - r) + leafy) / px + 0.5, 0.0, 1.0);
        if (in_ <= 0.0) continue;
        vlCov = max(vlCov, in_ * smoothstep(-0.052, -0.030, leafy + 0.05 * (1.0 - r)));      ${'' /* sky through it, where the leaves are thin */}
        float lit_ = 0.46 + 0.50 * p.y + 0.24 * p.x + 11.0 * leafy - 0.30 * smoothstep(0.55, 1.0, r) * step(p.y, 0.1);
        vlDeep = mix(vlDeep, max(lit_, 0.08) * (0.26 + 1.02 * t), in_);      ${'' /* one clump before another: its light top against the dark foot of the next */}
      }
      vlCov = max(vlCov, clamp((0.016 + 0.012 * (1.0 - t) - abs(s + 0.03 * sin(t * 5.0 + sd * 6.0))) / px + 0.5, 0.0, 1.0) * step(t, flat_ ? 0.74 : 0.36));
      vlDeep = max(vlDeep, 0.12);
    }
    float shade_ = 1.0 - smoothstep(0.30, 0.42, length(vec2(s * (flat_ ? 2.2 : 1.25), (t - 0.05) * 9.0)) + 2.6 * leafy);                ${'' /* the shadow it stands in */}
    if (t < 0.15 && shade_ > vlCov) { vlCov = shade_; vlDeep = 0.30; }
  }
  #ifdef VL_A2C
  if (vlCov < 0.03) discard;
  #else
  if (vlCov < 0.5) discard;
  #endif
  #else
  float f = vlTime;
  if (kind == ${FINISH.blaze}.0 && vVlOwn.w > 4.0) {                    ${'' /* smoke (props.py smoke()): one thread out of the fire that wavers, frays into strands and is gone. Its card is two fifths as wide as it is high */}
    float high = vVlOwn.z * 5.0; float o = sd * 61.0; float grain = 6.5 / high;      ${'' /* a small thread has strands as many, and finer */}
    float y = t * high * grain; float rise = f * 0.62 * sqrt(grain);
    float mid_ = (vlN2(vec2(y * 0.42 - rise * 0.36, o)) - 0.5) * (high < 4.5 ? 0.62 : 0.42) * t + (vlN2(vec2(y * 1.3 - rise * 1.15, o + 9.0)) - 0.5) * 0.16 * smoothstep(0.0, 0.30, t);
    float w = mix(0.045, 0.25, pow(t, 0.72)); float x = (s - mid_) / w; float across_ = (s - mid_) * high * 0.4 * grain;
    vec2 p = vec2(across_ * 2.1 / (0.35 + 1.5 * t) + o, y * 1.25 - rise * 1.3);
    p = vec2(0.80 * p.x - 0.60 * p.y, 0.60 * p.x + 0.80 * p.y);          ${'' /* across the table's own rows, or a shelf stood in it */}
    vec2 curl = vec2(vlN2(p * 1.35 + 11.0), vlN2(p * 1.35 + 47.0)) - 0.5; float faint_ = floor((vVlOwn.w * 2.0 - 9.9) / 10.0);
    float a1 = vlN2(vec2(p.x + 0.75 * p.y, p.y - 0.75 * p.x) * vec2(1.3, 0.62) + curl * 1.9); float a2 = vlN2(vec2(p.x + 0.75 * p.y, p.y - 0.75 * p.x) * vec2(3.2, 1.3) + curl * 3.4 + 5.0);
    float strand = 1.0 - smoothstep(0.0, 0.42, abs(a1 - 0.5) + 0.30 * abs(a2 - 0.5)); float cloud = 0.62 * a1 + 0.38 * a2;
    float puff = 0.45 + 1.1 * vlN2(vec2(y * 0.55 - rise * 0.62, o + 23.0));
    vlCov = exp(-1.7 * x * x) * mix(0.50 + 0.65 * strand, smoothstep(0.32, 0.72, cloud) * 1.2, smoothstep(0.05, 0.55, t)) * puff;
    vlCov *= smoothstep(0.0, 0.05, t) * mix(0.55, 1.0, smoothstep(3.6, 5.2, high)) * pow(1.0 - t, 1.25) * smoothstep(0.50, 0.40, as) * smoothstep(0.5, 2.0, distance(cameraPosition, vVlPos)) * 0.92 / (1.0 + faint_);
    #ifdef VL_DAY
    vlBurn = mix(vec3(0.25, 0.29, 0.36), vec3(0.56, 0.595, 0.64), smoothstep(0.25, 0.80, 0.75 * cloud + 0.25 * strand)) * (high < 3.0 ? 0.50 : 1.0);      ${'' /* the smallest rise in the shade of what they come out of */}
    #else
    vlBurn = mix(vec3(0.080, 0.074, 0.145), vec3(0.165, 0.150, 0.265), cloud) + (high < 4.5 ? vec3(0.42, 0.15, 0.035) * exp(-t * high / 0.45) : vec3(0.0));      ${'' /* the fire's own light on it, but not over a chimney */}
    #endif
  } else if (kind == ${FINISH.mote}.0) {                                 ${'' /* a light adrift: a bright heart, a soft warm edge, coming and going, and nothing at all against the eye. own.w: ten times the heart's radius */}
    float r_ = length(vec2(s, t - 0.5)) * 2.0; float heart = max(0.90 * vVlOwn.w * 0.1 / max(vVlOwn.z, 0.001), 1.5 * fwidth(r_));
    float awake = smoothstep(-0.95, 0.35, sin(f * (0.34 + 0.36 * sd) + sd * 47.0));
    float core = exp(-vlSq(r_ / (heart * mix(0.55, 1.0, awake)))); float air_ = vlSq(max(1.0 - r_, 0.0)); air_ *= air_ * 0.55 + 0.45;
    vlCov = max(min(1.7 * core, 1.0) * mix(0.15, 1.0, awake), mix(0.10, 0.42, awake) * air_) * smoothstep(0.25, 0.95, distance(cameraPosition, vVlPos));
    vlBurn = mix(vec3(1.0, 0.46, 0.11), vec3(1.0, 0.90, 0.62), smoothstep(0.25, 0.85, core) * mix(0.35, 1.0, awake));
  } else if (kind == ${FINISH.blaze}.0) {                                ${'' /* a sheet of fire, turned to the eye: three tongues out of one foot, each growing and falling in its own time, torn as it climbs */}
    float coal_ = clamp((vVlOwn.w / max(vVlOwn.z, 0.001) - 1.0) * 2.5, 0.0, 1.0);
    float o = sd * 61.0; float v = f * 0.95 / sqrt(max(vVlOwn.z * 2.0, 0.05));
    float x = s + (vlN2(vec2(t * 1.5 - v * 1.1, o)) - 0.5) * 0.50 * t * (0.4 + t) + (vlN2(vec2(s * 5.0 + o, t * 4.0 - v * 2.0)) - 0.5) * 0.20 * smoothstep(0.02, 0.40, t);
    float d = -1.0;
    for (int i = 0; i < 3; i++) {
      float h = vlH2(vec2(float(i) + 1.0, o));
      float high = mix(0.42, 0.94, vlN2(vec2(v * 0.55 + h * 40.0, float(i) * 5.0 + o))) * (i == 1 ? 1.0 : 0.72);
      float at = ((float(i) - 1.0) * 0.25 + 0.10 * (h - 0.5)) * (1.0 - 0.55 * t); float u = t / high;
      float half_ = u < 1.0 ? 0.135 * pow(1.0 - u, 0.6) * (0.55 + 0.45 * smoothstep(0.0, 0.3, u)) : -0.10 * (u - 1.0);
      d = max(d, (half_ - abs(x - at)) / 0.135);
    }
    float tear = 0.56 * vlN2(vec2(x * 9.0 + o, t * 4.2 - v * 1.9)) + 0.44 * vlN2(vec2(x * 21.0 + o, t * 8.5 - v * 3.1));
    d += (tear - 0.5) * (0.5 + 2.3 * smoothstep(0.05, 0.70, t));
    float rim = smoothstep(0.02, 0.20, d) * exp(-max(d - 0.20, 0.0) / 0.26); float thick = smoothstep(0.28, 0.90, d);
    float heat = clamp(0.46 + 0.34 * rim + 0.56 * thick - 0.74 * t + 0.55 * (tear - 0.5), 0.0, 1.0);
    #ifndef VL_DAY
    heat = clamp(heat - 0.10 - 0.16 * t, 0.0, 1.0);                      ${'' /* its own glow lies over it after hours, and made one yellow of it */}
    #endif
    float root = smoothstep(0.0, 0.05, t - 0.09 * vlN2(vec2(s * 13.0 + o, v * 0.8)));
    vlCov = smoothstep(0.0, 0.26, d) * mix(0.42, 0.84, max(rim, thick)) * (1.0 - 0.62 * t) * root * smoothstep(1.0, 0.82, t) * smoothstep(0.50, 0.42, as);
    vlBurn = mix(mix(vec3(0.52, 0.040, 0.002), vec3(1.0, 0.17, 0.010), smoothstep(0.0, 0.32, heat)), mix(vec3(1.0, 0.40, 0.036), vec3(1.0, 0.76, 0.27), smoothstep(0.62, 1.0, heat)), smoothstep(0.30, 0.66, heat));
    #ifndef VL_DAY
    vlCov = min(vlCov * 1.30, 0.94); vlBurn *= 1.0 + 0.30 * heat;
    float white = smoothstep(0.24, 0.03, t + 0.12 * (tear - 0.5)) * smoothstep(0.05, 0.60, d);      ${'' /* where it leaves the coals it is all but white */}
    vlBurn = mix(vlBurn, vec3(1.45, 1.15, 0.68), 0.84 * white); vlCov = max(vlCov, 0.90 * white * root);                                   ${'' /* after hours it stands before brick it has lit itself */}
    #endif
    float foot_ = coal_ * smoothstep(0.30, 0.03, t) * smoothstep(0.55, 0.05, d) * smoothstep(0.02, 0.30, as);      ${'' /* over charcoal its outer hem is blue */}
    vlBurn = mix(vlBurn, vec3(0.15, 0.14, 0.90), 0.88 * foot_);
  } else if (kind == ${FINISH.fall}.0) {                                  ${'' /* over a bowl's lip: a film that parts into threads, the threads into drops */}
    ${'' /* Told by when a drop left the lip, not by where it is: so the pattern keeps with the water, drawn out as it gathers speed. */}
    float x = a.x * vVlOwn.z * 2.0; float wide_ = vVlOwn.z;
    bool high_ = vVlPos.x > 40.0; float lip = high_ ? 10.04 : distance(vVlPos.xz, vec2(0.0, 55.0)) < 1.72 ? 3.95 : 2.665;      ${'' /* the aqueduct's fall, or one of the fountain's bowls */}
    float down = max(lip - vVlPos.y, 0.0); float fallen = sqrt(down * 0.204); float when = fallen - f;
    float near_ = 1.0 - smoothstep(0.009, 0.034, fwidth(x));
    float drawn = x / (1.0 - 0.34 * smoothstep(0.0, 1.5, down));       ${'' /* its own skin draws it together */}
    float part_ = smoothstep(0.10, 0.75, down + 0.35 * (vlN2(vec2(drawn * 6.0 + sd * 50.0, f * 0.7)) - 0.5));
    float side_ = 1.0 - smoothstep(0.35, 1.0, abs(drawn) / wide_ + 0.40 * (vlN2(vec2(when * 3.0, sd * 60.0 + sign(drawn) * 7.0)) - 0.5));
    float bunch = smoothstep(0.30, 0.62, vlN2(vec2(drawn * 5.5 + sd * 91.0, when * 0.9)));
    float n1 = vlN2(vec2(drawn * 15.0 + sd * 90.0, when * 3.1)); float n2 = vlN2(vec2(drawn * 34.0 + sd * 37.0, when * 4.3 + 9.0));
    float thread = max(1.0 - smoothstep(0.02, 0.21, abs(n1 - 0.5)), 0.7 * (1.0 - smoothstep(0.03, 0.24, abs(n2 - 0.5))));
    float bead = 0.5 * vlN2(vec2(drawn * 52.0 + sd * 20.0, when * 74.0)) + 0.5 * vlN2(vec2(drawn * 80.0 + sd * 70.0, when * 165.0));
    float strings = thread * mix(1.0, smoothstep(0.40, 0.60, bead) * 1.15, smoothstep(0.35, 1.15, down));
    float film = (1.0 - part_) * (0.30 + 0.45 * smoothstep(0.45, 0.75, n1));
    float far_ = smoothstep(0.34, 0.72, vlN2(vec2(drawn * 8.0 + sd * 91.0, when * 1.7))) * (0.55 + 0.45 * smoothstep(0.30, 0.70, vlN2(vec2(drawn * 17.0 + sd * 13.0, when * 8.0))));      ${'' /* too far off for threads: streaks, not a band */}
    vlCov = side_ * mix(0.62 * far_ + 0.05, max(film, strings * mix(0.30, 0.82, bunch)) + 0.05 * smoothstep(0.8, 2.0, down), near_);
    vlDeep = mix(0.35 + 0.5 * far_, 0.18 + 0.85 * thread * (0.5 + 0.7 * bead), near_);
    if (high_) vlCov *= smoothstep(0.0, 0.16, t) * max(smoothstep(1.0, 0.84, t), step(down, 0.5)) * smoothstep(0.50, 0.30, abs(a.x));      ${'' /* its lengths run into each other */}
  } else if (kind == ${FINISH.spray}.0) {                                 ${'' /* a lion's spout: a rope of clear water, bright along its edges */}
    float rim = 1.0 - abs(dot(normalize(vVlNormal), normalize(cameraPosition - vVlPos)));
    float strand = vlN2(vec2(vVlNormal.x * 3.4 + sd * 50.0, (1.0 - t) * 2.2 - f * 5.0)); float glint = smoothstep(0.62, 0.80, vlN2(vec2(vVlNormal.x * 6.0 + vVlNormal.y * 4.0, (1.0 - t) * 7.0 - f * 9.0)));
    float apart = smoothstep(0.36, 0.60, vlN2(vec2(vVlNormal.x * 3.0 + sd * 9.0, (1.0 - t) * 26.0 - f * 21.0)));
    vlCov = clamp(0.16 + 0.62 * smoothstep(0.30, 0.95, rim) + 0.30 * strand * rim + 0.60 * glint, 0.0, 0.95) * mix(mix(0.30, 1.0, apart), 1.0, smoothstep(0.02, 0.55, t + 0.25 * (strand - 0.5)));
    vlDeep = 0.15 + 0.55 * smoothstep(0.4, 1.0, rim) + 0.75 * glint;
  } else {                                                                   ${'' /* where it lands: drops thrown up in arcs, and froth */}
    vlCov = 0.0;
    for (int i = 0; i < 9; i++) {
      float h = vlH2(vec2(float(i) + 1.0, sd * 77.0)); float g = fract(h * 19.7);
      float p = fract(f * (1.5 + 0.7 * g) + h * 7.0);
      vec2 at = vec2((g - 0.5) * 0.95 * p, 0.05 + (0.45 + 0.55 * fract(h * 41.0)) * (3.3 * p - 3.3 * p * p));
      float size_ = (0.010 + 0.017 * fract(h * 83.0) * fract(h * 83.0)) * (1.0 - 0.4 * p);
      vec2 to = vec2(s, t) - at; vec2 fly = normalize(vec2((g - 0.5) * 0.95, (0.45 + 0.55 * fract(h * 41.0)) * (3.3 - 6.6 * p) * 0.62)); to.y *= 0.62; to = vec2(dot(to, fly) * 0.55, to.x * fly.y - to.y * fly.x);      ${'' /* drawn out the way it flies */}
      vlCov = max(vlCov, 0.60 * (1.0 - smoothstep(size_ * 0.55, size_ * 1.25 + fwidth(s), length(to))) * smoothstep(1.0, 0.75, p));
    }
    float froth = 0.6 * vlN2(vec2(s * 17.0 + sd * 40.0, t * 23.0 - f * 3.0)) + 0.4 * vlN2(vec2(s * 37.0 + sd * 9.0, t * 41.0 + f * 4.0));
    vlCov = max(vlCov, 0.42 * smoothstep(0.40, 0.66, froth) * smoothstep(1.0, 0.35, length(vec2(s * 2.5, t * 5.2))));
    vlDeep = 0.62;
  }
  if (vlCov < 0.004) discard;
  #endif
  diffuseColor.a = clamp(vlCov, 0.0, 1.0);
}
#endif`;
