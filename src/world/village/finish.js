// What the village's surfaces are made of, worked out in the shader (material.js): no image, no UVs. Each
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
export const FINISH = {
  none: 0, stone: 1, plaster: 2, tile: 3, paving: 4, earth: 5, wood: 6, leaf: 7, water: 8,
  brick: 9, marble: 10, granite: 11, slab: 12, basalt: 13, bronze: 14, slate: 15, cloth: 16, dado: 17, infill: 18,
  window: 19, ashlar: 20, drum: 21, brass: 22, hill: 23, inlay: 24, clay: 25, room: 26,
};
const is = (...names) => '(' + names.map((n) => 'kind == ' + FINISH[n] + '.0').join(' || ') + ')';

// Value noise out of a table of random numbers (index.js randoms(), drawn once by the card itself): one read a sample,
// where working the numbers out took four hashes in the plane and eight in space.
export const TABLED = `
uniform sampler2D vlTable;
float vlN2(vec2 p) { vec2 f = fract(p); return textureLod(vlTable, (floor(p) + f * f * (3.0 - 2.0 * f) + 0.5) / 256.0, 0.0).r; }
float vlNoise(vec3 x) {
  vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
  vec2 two = textureLod(vlTable, (i.xy + vec2(37.0, 17.0) * i.z + f.xy + 0.5) / 256.0, 0.0).rg;
  return mix(two.x, two.y, f.z);
}`;

export const SURFACE_HEAD = `
varying vec4 vVlOwn; varying float vVlSeed;
uniform float vlTime; uniform vec3 vlBrick; uniform vec3 vlMoss; uniform vec4 vlAir[3];
float vlHigh = 0.0; float vlGloss = 0.0; float vlMirror = 0.0; float vlThin = 0.0; vec3 vlRipple = vec3(0.0);
float vlH2(vec2 p) { vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
${TABLED}
float vlF2(vec2 p) { return 0.56 * vlN2(p) + 0.29 * vlN2(p * 2.13 + 7.1) + 0.15 * vlN2(p * 4.37 + 3.7); }
// Masonry: how far inside its stone a spot is, in metres, and the stone's own number.
vec2 vlCourse(vec2 u, float high, float wide, float skew) {
  float row = floor(u.y / high);
  float x = u.x / wide + 0.5 * mod(row, 2.0) + skew * vlH2(vec2(row, 3.0));
  vec2 f = vec2(fract(x) * wide, fract(u.y / high) * high);
  return vec2(min(min(f.x, wide - f.x), min(f.y, high - f.y)), vlH2(vec2(floor(x), row)));
}`;

export const SURFACE = `
{
  float lies = floor((vVl.z + 0.5) / 32.0);                              // which way a board's grain runs (batch.js): 0 not known, else x, y, z
  float kind = floor(vVl.z + 0.5) - 32.0 * lies;
  vec3 q = vVlPos;
  vec3 wn = normalize(vVlNormal);
  float px = length(fwidth(q));
  if (kind > 0.5) {
  bool side = abs(wn.y) < 0.7;
  float along = abs(wn.x) > abs(wn.z) ? q.z : q.x;
  vec2 u = side ? vec2(along, q.y) : q.xz;
  float fine = 1.0 - smoothstep(0.002, 0.012, px);
  float mid = 1.0 - smoothstep(0.008, 0.05, px);
  float wide = 1.0 - smoothstep(0.05, 0.32, px);
  float up = q.y - (q.z < 31.3 ? 0.0 : -0.45);
  vec3 k = vec3(1.0);
  float hgt = 0.0;
  float dirt = 0.0;                                                  // how much of the street's dirt it takes at its foot
  float run = 0.0;                                                   // and of the rain's, down its face

  if (${is('slab')}) {
    // A slab is cut again into one to four stones, each its own tone, its edges worn round and its joint
    // full of dirt; travertine's pits and bands; and over them all the piazza's stains.
    vec2 size = vVlOwn.zw * 2.0; vec2 at = vVlOwn.xy + vVlOwn.zw; float seed = vVlSeed;
    if (vVlOwn.z <= 0.0) { size = vec2(1.7, 1.15); vec2 c = u / size; c.x += 0.5 * mod(floor(c.y), 2.0); at = fract(c) * size; seed = vlH2(floor(c)); }
    float s1 = fract(seed * 17.31); float s2 = fract(seed * 91.7); float s3 = fract(seed * 47.9);
    vec2 cut = vec2(size.x > 1.1 && s1 > 0.25 ? 0.34 + 0.32 * s2 : 2.0, size.y > 0.9 && s2 > 0.62 ? 0.38 + 0.24 * s1 : 2.0) * size;
    vec2 lo = step(cut, at) * cut; vec2 hi = mix(min(cut, size), size, step(cut, at));
    vec2 e = min(at - lo, hi - at);
    float n = vlH2(vec2(seed * 91.0 + step(cut.x, at.x), seed * 13.0 + step(cut.y, at.y) * 2.0));
    float worn = vlN2(q.xz * 7.0);
    float d = min(e.x, e.y) + (worn - 0.62) * 0.022 * mid;
    float corner = length(max(0.09 * n - e, 0.0)) * step(0.6, fract(n * 7.7));
    d -= corner * 0.7 * mid;
    float joint = 1.0 - smoothstep(0.003, 0.007 + 0.8 * px, d);
    float bed = vlN2(q.xz * mix(vec2(1.3, 11.0), vec2(10.0, 1.5), step(0.5, n)) + n * 40.0);
    float stain = vlF2(q.xz * 0.42);
    k *= 0.80 + 0.36 * n;
    k *= mix(vec3(1.05, 1.0, 0.91), vec3(0.92, 0.985, 1.07), fract(n * 5.3));
    k *= 1.0 + 0.12 * (bed - 0.5) * wide;
    float grain = 0.5 * vlN2(q.xz * 9.0 + n * 7.0) + 0.3 * vlN2(q.xz * 26.0) * mid + 0.2 * vlN2(q.xz * 71.0) * fine;
    k *= 1.0 + 0.42 * (grain - 0.25 - 0.15 * mid - 0.1 * fine) * wide;
    float crack = abs(dot(at - size * 0.5, vec2(cos(n * 40.0), sin(n * 40.0))) + 0.10 * (vlN2(q.xz * 3.7) - 0.5) + 0.02 * vlN2(q.xz * 19.0));
    crack = (1.0 - smoothstep(0.0015, 0.004 + 0.7 * px, crack)) * step(0.74, fract(n * 11.3)) * mid;
    k *= 1.0 - 0.55 * crack;
    k *= mix(vec3(0.66, 0.63, 0.58), vec3(1.07), smoothstep(0.22, 0.66, stain));
    k *= 1.0 - 0.30 * exp(-max(d, 0.0) * 22.0) * wide;
    float pit = smoothstep(0.70, 0.86, vlN2(q.xz * vec2(34.0, 47.0))) * smoothstep(0.35, 0.75, bed) * fine;
    float chip = smoothstep(0.80, 0.90, vlN2(q.xz * 5.1 + 31.0)) * mid;
    k *= 1.0 - 0.42 * pit - 0.14 * chip;
    k = mix(k, vec3(0.36, 0.33, 0.27) + 0.12 * vlN2(q.xz * 1.7), joint * mix(0.22, 0.85, wide));
    hgt = 0.012 * smoothstep(-0.004 - px, 0.045 + 2.0 * px, d) - 0.004 * pit - 0.003 * chip - 0.004 * crack + 0.004 * grain * mid;
    vlGloss = -0.14 * smoothstep(0.4, 0.8, stain) * (1.0 - joint);
    #ifndef VL_DAY
    float pool = smoothstep(0.50, 0.63, vlF2(q.xz * 0.27 + 11.0) - 0.045 * n - 0.03 * worn);
    float film = 0.34 + 0.66 * pool;
    vlMirror = film * (1.0 - 0.72 * joint * (1.0 - pool)) * (wn.y > 0.7 ? 1.0 : 0.0) * smoothstep(0.35, 0.7, vVl.w / 255.0);
    vlGloss = mix(vlGloss, -0.62, vlMirror);
    hgt *= 1.0 - max(0.95 * pool, 0.45);
    k *= mix(1.0, 0.52, vlMirror);
    vlRipple = vec3(vlN2(q.xz * 6.0) - 0.5, 0.0, vlN2(q.xz * 6.0 + 19.0) - 0.5) * mix(0.050, 0.010, pool);
    #endif
  } else if (${is('plaster', 'dado', 'infill')}) {
    // Limewash over a trowelled wall: clouds, the trowel's undulation, rain below sills and courses, damp at
    // the foot, and here and there the coat gone from the brick under it (Pompeii, Ostia).
    float cloud = vlF2(u * 0.55 + 3.0);
    float trowel = vlN2(u * vec2(2.6, 4.1));
    k *= mix(vec3(0.80, 0.78, 0.75), vec3(1.08, 1.06, 1.03), smoothstep(0.25, 0.72, cloud));
    k *= 1.0 + 0.07 * (vlN2(u * 9.0) - 0.5) * mid;
    hgt = 0.010 * trowel + 0.0022 * vlN2(u * 31.0) * fine;
    dirt = 0.85; run = 1.0;
    if (${is('dado')}) {
      // The painted dado: panels between cream lines, rubbed by a street of shoulders.
      float bay = abs(fract(along / 1.55) - 0.5) * 1.55;
      float top = 0.85 - up;
      float line = max(1.0 - smoothstep(0.012, 0.014 + px, abs(bay - 0.70)), (1.0 - smoothstep(0.012, 0.014 + px, abs(top - 0.08))) * step(bay, 0.70));
      float rub = smoothstep(0.42, 0.72, vlF2(u * vec2(1.6, 2.6) + 9.0));
      k *= mix(vec3(1.0), vec3(1.55, 1.9, 1.9), rub * 0.45);
      k = mix(k, k * vec3(1.55, 3.4, 4.4), line * (1.0 - 0.8 * rub) * wide * 0.8);
      k *= bay > 0.70 ? 0.72 : 1.0;
    }
    if (!${is('infill')} && side) {
      float gone = vlF2(u * vec2(0.62, 0.85) + 41.0) + 0.13 * (vlN2(u * 5.0) - 0.5) + 0.09 * (vlN2(u * 17.0) - 0.5) + 0.13 * (1.0 - smoothstep(0.0, 1.3, up)) - 0.02;
      float bare = smoothstep(0.755, 0.768, gone);
      float lip = smoothstep(0.70, 0.755, gone) - bare;
      vec2 b = vlCourse(u, 0.085, 0.30, 0.3);
      float mortar = 1.0 - smoothstep(0.004, 0.009 + px, b.x);
      vec3 body = vlBrick * (0.72 + 0.55 * b.y) * mix(1.0, 0.62 + 0.75 * vlN2(u * 14.0), mid);
      float lum = dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1));
      body = mix(body, vlBrick * vec3(1.15, 1.3, 1.45) * 0.9, mortar * wide) * clamp(0.45 + lum, 0.4, 1.0);
      diffuseColor.rgb = mix(diffuseColor.rgb, body, bare);
      k = mix(k, vec3(1.0), bare); k *= mix(vec3(1.0), vec3(1.10, 1.12, 1.14), lip);
      hgt = mix(hgt + 0.022, 0.008 * smoothstep(0.0, 0.012, b.x), bare);
    }
  } else if (${is('ashlar', 'drum')}) {
    if (${is('drum')}) along = atan(q.x, q.z) * 15.6;
    u = side ? vec2(along, q.y) : q.xz;
    // Cut stone in courses; on the drum the stone is a skin of stucco, half gone from the brick (the Pantheon's).
    vec2 b = vlCourse(u, 0.62, 1.62, 0.35);
    float d = b.x + 0.012 * (vlN2(u * 8.0) - 0.6) * mid;
    float joint = 1.0 - smoothstep(0.003, 0.007 + 0.8 * px, d);
    float vein = vlN2(u * vec2(1.1, 13.0) + b.y * 31.0);
    float pit = smoothstep(0.70, 0.88, vlN2(u * vec2(16.0, 52.0))) * mid;
    k *= 0.84 + 0.30 * b.y;
    k *= mix(vec3(1.05, 1.0, 0.92), vec3(0.95, 0.99, 1.02), fract(b.y * 7.1));
    k *= 1.0 + 0.16 * (vein - 0.5) * wide - 0.32 * pit;
    k *= mix(vec3(0.74, 0.70, 0.64), vec3(1.06), smoothstep(0.24, 0.66, vlF2(u * 0.36)));
    k = mix(k, k * 0.42, joint * mix(0.3, 0.9, wide));
    hgt = 0.013 * smoothstep(0.0, 0.035, d) - 0.005 * pit + 0.004 * vlN2(u * 4.0);
    dirt = 0.7; run = 1.0;
    if (${is('drum')} && side) {
      float gone = vlF2(u * vec2(0.16, 0.30) + 5.0) + 0.14 * (vlN2(u * 1.9) - 0.5) + 0.05 * (vlN2(u * 7.0) - 0.5);
      float bare = smoothstep(0.50, 0.53, gone);
      vec2 c = vlCourse(u, 0.11, 0.42, 0.3);
      float mortar = 1.0 - smoothstep(0.005, 0.012 + px, c.x);
      vec3 body = mix(vlBrick, vec3(dot(vlBrick, vec3(0.4, 0.5, 0.1))) * vec3(1.35, 1.1, 0.85), 0.5) * (0.92 + 0.6 * c.y) * mix(vec3(0.78, 0.76, 0.78), vec3(1.12), smoothstep(0.3, 0.7, vlF2(u * 0.7)));
      body = mix(body, vlBrick * vec3(1.1, 1.3, 1.5), mortar * 0.55 * mix(0.5, 1.0, wide)) * clamp(0.45 + dot(diffuseColor.rgb, vec3(0.4)), 0.4, 1.0);
      diffuseColor.rgb = mix(diffuseColor.rgb, body, bare);
      k = mix(k * vec3(0.96, 0.90, 0.82), vec3(1.0), bare);
      hgt = mix(hgt * 0.4 + 0.03, 0.010 * smoothstep(0.0, 0.014, c.x), bare);
    }
  } else if (${is('brick')}) {
    vec2 b = vlCourse(u, 0.075, 0.27, 0.3);
    float mortar = 1.0 - smoothstep(0.004, 0.009 + px, b.x + 0.004 * (vlN2(u * 30.0) - 0.5));
    k *= (0.68 + 0.56 * b.y) * mix(vec3(1.08, 0.96, 0.90), vec3(0.92, 1.0, 1.05), fract(b.y * 9.0));
    k *= 0.86 + 0.28 * vlF2(u * 1.2);
    k = mix(k, vec3(1.02, 1.12, 1.16) * 0.92, mortar * mix(0.4, 0.85, wide));
    hgt = 0.009 * smoothstep(0.0, 0.012, b.x) + 0.003 * vlN2(u * 22.0);
    dirt = 0.6; run = 0.5;
  } else if (${is('marble', 'stone')}) {
    // Weathered marble and travertine: warm where the rain does not reach, grey streaks where it does, lichen
    // and dust on what lies open.
    float body = vlNoise(q * vec3(0.8, 1.1, 0.8));
    float vein = abs(vlNoise(q * vec3(3.1, 5.2, 3.1) + vec3(q.y, q.x, q.y) * 1.3) - 0.5);
    k *= mix(vec3(0.83, 0.79, 0.72), vec3(1.05, 1.04, 1.02), smoothstep(0.2, 0.75, body));
    if (kind == ${FINISH.marble}.0) k *= 1.0 - 0.09 * (1.0 - smoothstep(0.0, 0.05, vein)) * mid;
    else {
      float pit = smoothstep(0.66, 0.84, vlNoise(q * vec3(13.0, 46.0, 13.0))) * mid;
      k *= 1.0 - 0.16 * pit + 0.12 * (vlNoise(q * vec3(1.2, 15.0, 1.2)) - 0.5) * wide;
      hgt -= 0.002 * pit;
    }
    k *= 1.0 + 0.08 * (vlN2(u * 21.0) - 0.5) * fine;
    hgt += 0.004 * vlN2(u * 6.0) * mid;
    if (!side && wn.y > 0.0) k *= mix(vec3(1.0), vec3(0.70, 0.69, 0.60), 0.8 * smoothstep(0.45, 0.72, vlF2(q.xz * 1.3 + q.y)));
    dirt = 0.7; run = 1.0;
    #ifndef VL_DAY
    if (wn.y > 0.7 && q.y < 0.4) { vlMirror = 0.40 * smoothstep(0.35, 0.7, vVl.w / 255.0); vlGloss = -0.38; vlRipple = vec3(vlN2(q.xz * 7.0) - 0.5, 0.0, vlN2(q.xz * 7.0 + 9.0) - 0.5) * 0.09; }
    #endif
  } else if (${is('granite')}) {
    float grain = vlNoise(q * 62.0);
    float cloud = vlNoise(q * vec3(1.2, 0.5, 1.2));
    k *= mix(vec3(0.86, 0.85, 0.84), vec3(1.06, 1.03, 1.0), cloud);
    k *= 1.0 + 0.34 * (grain - 0.5) * mid + 0.55 * (vlNoise(q * 173.0) - 0.5) * fine;
    run = 0.7; dirt = 0.8;
  } else if (${is('tile', 'clay')}) {
    float seed = vVlOwn.z > 0.0 ? vVlSeed : vlH2(floor(u / vec2(0.52, 0.62)));
    if (vVlOwn.z <= 0.0 && kind == ${FINISH.tile}.0 && px > 0.0) {
      float a = dot(q.xz, normalize(vec2(-wn.z, wn.x) + vec2(1e-5, 0.0)));
      k -= 0.16 * vlRule(q.y / 0.26, 0.07) + 0.10 * vlRule(a / 0.34, 0.10);
    }
    float own = kind == ${FINISH.tile}.0 ? 1.0 : 0.35;
    k *= mix(vec3(1.0), mix(vec3(0.66, 0.60, 0.60), vec3(1.22, 1.30, 1.28), seed), own);
    float age = vlF2(q.xz * 0.9 + q.y * 0.6);
    k *= 0.80 + 0.36 * vlNoise(q * 3.1);
    vec3 grey = vlMoss * (0.75 + 0.5 * vlNoise(q * 17.0));
    diffuseColor.rgb = mix(diffuseColor.rgb, grey, 0.55 * own * smoothstep(0.50, 0.70, age) * smoothstep(0.35, 0.65, vlNoise(q * 8.0)));
    k *= 1.0 + 0.18 * (vlNoise(q * 34.0) - 0.5) * fine;
    hgt = 0.004 * vlNoise(q * 12.0) * mid;
  } else if (${is('slate')}) {
    float seed = vVlOwn.z > 0.0 ? vVlSeed : 0.5;
    k *= mix(vec3(0.62, 0.66, 0.74), vec3(1.36, 1.30, 1.34), seed);
    k *= 0.84 + 0.32 * vlNoise(q * vec3(5.0, 9.0, 5.0));
    diffuseColor.rgb = mix(diffuseColor.rgb, vlMoss, 0.42 * smoothstep(0.52, 0.72, vlF2(q.xz * 0.8 + q.y * 0.5)));
    vlGloss = -0.30 * seed;
    #ifndef VL_DAY
    vlMirror = 0.05 + 0.13 * seed; vlRipple = (vec3(seed, fract(seed * 7.0), fract(seed * 31.0)) - 0.5) * 0.10;
    #endif
    hgt = 0.004 * vlNoise(q * 9.0) * mid;
  } else if (${is('wood')}) {
    vec3 way = lies < 0.5 ? (side ? vec3(34.0, 1.6, 34.0) : vec3(2.0, 34.0, 34.0)) : lies < 1.5 ? vec3(1.5, 34.0, 34.0) : lies < 2.5 ? vec3(34.0, 1.5, 34.0) : vec3(34.0, 34.0, 1.5);
    float g = 0.65 * vlNoise(q * way) + 0.35 * vlNoise(q * way * 2.3 + 5.0);
    float knot = smoothstep(0.80, 0.92, vlNoise(q * min(way, vec3(9.0)) + 17.0));
    float weather = vlF2(u * 0.9 + q.z * 0.3);
    k *= mix(vec3(0.70, 0.68, 0.68), vec3(1.30, 1.27, 1.24), weather);
    k *= 1.0 + 0.75 * (g - 0.5) * mid - 0.35 * knot * mid;
    hgt = 0.004 * g * mid;
    dirt = 0.5;
  } else if (${is('leaf')}) {
    // Leaves: a scatter of lit tips over dark, bent every way, so a lump of a tree takes the light as foliage.
    float a = vlNoise(q * 8.5); float b = vlNoise(q * 21.0 + 5.0); float c = vlNoise(q * 1.1);
    float leaf = mix(0.5, a * 0.55 + b * 0.45, 1.0 - smoothstep(0.05, 0.25, px));
    k *= mix(vec3(0.46, 0.52, 0.55), vec3(1.55, 1.46, 1.12), smoothstep(0.25, 0.75, leaf));
    k *= mix(vec3(0.82, 0.90, 0.86), vec3(1.18, 1.10, 0.92), c) * (0.78 + 0.44 * vVlSeed);
    hgt = 0.085 * a * (1.0 - smoothstep(0.03, 0.12, px)) + 0.03 * b * mid;
    vlThin = 0.35;
  } else if (${is('water')}) {
    float t = vlTime;
    if (side) { float drop_ = vlN2(vec2(along * 40.0 + q.x * 9.0, q.y * 5.0 + t * 9.0)); k *= mix(vec3(0.72, 0.78, 0.80), vec3(1.7, 1.55, 1.45), smoothstep(0.35, 0.8, drop_)); }
    else {
      vec2 w = q.xz * 5.2;
      float far = length(q.xz - vec2(0.0, 55.0));
      float ring = sin(far * 15.0 - t * 5.0) * 0.5 + 0.5;
      float r1 = vlN2(w + vec2(t * 0.8, -t * 0.5)); float r2 = vlN2(w * 1.9 - vec2(t * 0.7, t * 0.9));
      k *= 0.70 + 0.46 * r1 * r2 + 0.30 * smoothstep(0.62, 0.9, r1 * 0.6 + r2 * 0.4) + 0.08 * ring;
      hgt = 0.020 * r1 + 0.012 * r2 + 0.003 * ring;
      vlRipple = vec3(r1 - 0.5, 0.0, r2 - 0.5) * 0.24;
    }
    vlMirror = 0.85;
    vlPaint *= k;
  } else if (${is('bronze', 'brass')}) {
    float patina = vlF2(u * 2.3 + q.z);
    vec3 ew = min(abs(q.zzz - vec3(34.6, 43.6, 48.4)), abs(q.zzz - vec3(62.4, 75.6, 77.0))); vec3 ns = min(abs(q.xxx), abs(q.xxx - vec3(-16.0, 7.2, 36.0)));
    float cross_ = min(min(min(ew.x, min(ew.y, ew.z)), min(min(ns.x, abs(q.x + 36.0)), min(ns.y, ns.z))), abs(length(q.xz - vec2(0.0, 55.0)) - 5.4));
    if (${is('brass')}) {
      // The line: a worn strip between two engraved edges, laid in lengths; after hours the light is in its core.
      float ln = abs(length(q.xz - vec2(0.0, 55.0)) - 5.4) < 0.18 ? atan(q.x, q.z - 55.0) * 5.4 : abs(q.x) < 0.18 ? q.z : q.x;
      float seam = 1.0 - smoothstep(0.004, 0.006 + px, abs(fract(ln / 1.2 + 0.5) - 0.5) * 1.2);
      float cutline = 1.0 - smoothstep(0.004, 0.007 + px, abs(cross_ - 0.118));
      float stud = (1.0 - smoothstep(0.014, 0.018 + px, length(vec2((abs(fract(ln / 1.2 + 0.5) - 0.5) * 1.2) - 0.07, cross_ - 0.065)))) * mid;
      k *= mix(vec3(0.52, 0.58, 0.56), vec3(1.12, 1.06, 0.96), smoothstep(0.30, 0.66, patina));
      k *= 1.0 - 0.55 * max(seam, cutline) * wide + 0.35 * stud;
      k *= side ? 0.8 : mix(1.0, 0.70, smoothstep(0.135, 0.17, cross_));
      vlGloss = mix(0.12, -0.12, patina);
      hgt = -0.004 * max(seam, cutline) + 0.004 * stud;
      vlPaint *= (1.0 - 0.72 * smoothstep(0.09, 0.15, cross_) * wide) * (1.0 - 0.5 * seam * wide) * (0.80 + 0.32 * vlN2(vec2(ln * 1.3, 2.0)));
    } else {
      k *= mix(vec3(0.62, 0.86, 0.80), vec3(1.14, 1.04, 0.92), smoothstep(0.34, 0.62, patina));
      k *= 0.84 + 0.32 * vlN2(u * vec2(12.0, 2.0));
      hgt = 0.002 * vlN2(u * 24.0) * fine;
    }
  } else if (${is('cloth')}) {
    k *= 0.88 + 0.24 * vlF2(u * 1.4 + q.y);
    k *= 1.0 + 0.10 * (vlN2(vec2(q.x + q.z, q.y) * vec2(70.0, 70.0)) - 0.5) * fine;
    k *= mix(1.0, 0.72, smoothstep(0.5, 0.8, vlN2(vec2((q.x + q.z) * 3.0, q.y * 0.8))) * 0.5);
    float width = abs(wn.y) > 0.35 ? fract(q.z / 0.74) : 0.5;                 // an awning is sewn of widths
    k *= 1.0 - 0.34 * (1.0 - smoothstep(0.02, 0.03 + px, min(width, 1.0 - width) * 0.74)) * wide;
    k *= mix(0.90, 1.07, step(0.5, fract(q.z / 1.48 + 0.01)));
    hgt = 0.018 * vlN2(vec2((q.x + q.z) * 2.3, q.y * 1.1)) * wide;
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15))) * vec3(1.12, 1.0, 0.95), 0.30 + 0.12 * vlF2(u * 0.9));
    vlThin = 1.0;
  } else if (${is('window')}) {
    // A lit casement is a room: its lamp low on one side, a curtain, no two of one brightness. By day, dark glass.
    float id = vlH2(floor(vec2(along / 2.05 + 0.31, q.y / 2.6)) + 3.0);
    vec2 pane = floor(vec2(along + q.y * 0.78, along - q.y * 0.78) / 0.20);
    float jit = vlH2(pane + id * 9.0);
    float lampx = vlN2(vec2(along * 1.4 + id * 20.0, 1.0));
    float fall = smoothstep(-1.3, 0.7, -fract(q.y / 2.6) * 1.2 + lampx);
    float drape = 0.80 + 0.20 * sin(along * 38.0 + 3.0 * vlN2(u * 3.0));
    vlPaint *= mix(vec3(1.0, 0.72, 0.42), vec3(1.05, 1.0, 0.92), id) * mix(0.50, 1.18, id) * (0.80 + 0.34 * jit) * mix(0.62, 1.16, fall) * mix(1.0, drape, step(0.45, fract(id * 7.0)));
    vlRipple = (vec3(jit, fract(jit * 9.0), fract(jit * 57.0)) - 0.5) * 0.10;
    vlMirror = 0.7;
  } else if (${is('hill')}) {
    // Far country: orchards and scrub in clumps, fields between, bluer the further off.
    float field = vlH2(floor(vec2(atan(q.x, q.z - 50.0) * 26.0, q.y * 0.16)));
    float a = atan(q.x, q.z - 50.0) * length(q.xz) ;
    float clump = vlF2(vec2(a * 0.10, q.y * 0.34));
    float tree = smoothstep(0.50, 0.60, clump + 0.12 * (vlN2(vec2(a * 0.5, q.y * 1.1)) - 0.5));
    k *= (0.82 + 0.34 * field) * vec3(0.60, 0.66, 0.60);
    k *= mix(vec3(1.0), vec3(0.44, 0.52, 0.50), tree);
    float far = smoothstep(180.0, 380.0, length(q.xz));
    k = mix(k, vec3(0.50, 0.66, 1.15) * (0.85 + 0.3 * clump), 0.80 * far);
  } else if (${is('earth')}) {
    // Packed earth: under the paving it is what fills the joints; beyond it, trodden ground with grass come through.
    bool under = abs(q.x) < 27.2 && q.z > 32.4 && q.z < 80.0;
    float a = vlF2(q.xz * 0.23); float b = vlF2(q.xz * 1.6 + 5.0);
    k *= mix(vec3(0.66, 0.62, 0.56), vec3(1.06, 1.02, 0.96), 0.5 * a + 0.5 * b);
    float grass = smoothstep(0.47, 0.60, a + 0.35 * (b - 0.5) + 0.10 * (vlN2(q.xz * 9.0) - 0.5) * wide);
    diffuseColor.rgb = mix(diffuseColor.rgb, vlMoss * (0.62 + 0.9 * vlN2(q.xz * vec2(23.0, 19.0)) * mix(0.6, 1.0, mid)), 0.85 * grass);
    float grit = vlN2(q.xz * 31.0); k *= 1.0 + 0.55 * smoothstep(0.72, 0.9, grit) * fine - 0.2 * (1.0 - grit) * fine;
    hgt = 0.02 * b + 0.012 * grit * fine + 0.04 * grass * vlN2(q.xz * 26.0) * mid;
    if (under) k = vec3(0.24, 0.21, 0.17);
  } else if (${is('basalt')}) {
    float seed = vVlOwn.z > 0.0 ? vVlSeed : vlH2(floor(q.xz / 0.8));
    float pit = smoothstep(0.66, 0.8, vlN2(q.xz * 41.0)) * fine;
    vec2 e = vVlOwn.zw - abs(vVlOwn.xy);
    k *= (0.70 + 0.55 * seed) * (0.86 + 0.28 * vlF2(q.xz * 2.4)) * (1.0 - 0.4 * pit);
    if (vVlOwn.z > 0.0) { k *= 1.0 - 0.5 * exp(-max(min(e.x, e.y), 0.0) * 20.0); hgt = 0.03 * smoothstep(0.0, 0.16, min(e.x, e.y)); }
    hgt += -0.004 * pit;
  } else if (${is('room')}) {
    // What an arch opens on: a plastered room, its walls dark with lamp smoke toward the ceiling.
    k *= mix(vec3(0.72, 0.66, 0.60), vec3(1.05), smoothstep(0.25, 0.7, vlF2(u * 0.9)));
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
    // A branch's end: an enamelled roundel in a bronze rim, a ring and a star cut in it.
    vec2 o = q.xz - (q.x < -20.0 ? vec2(-24.4, 48.4) : q.z < 53.0 ? vec2(24.4, 43.6) : q.z < 70.0 ? vec2(24.4, 62.4) : q.x < 0.0 ? vec2(-16.0, 77.4) : vec2(7.2, 78.6));
    float r = length(o); float a = atan(o.x, o.y);
    float star = 0.20 + 0.13 * abs(fract(a * 1.27324) * 2.0 - 1.0);
    float cutline = min(abs(r - 0.40), abs(r - star));
    k *= (0.70 + 0.5 * vlF2(q.xz * 5.0)) * (r < star ? vec3(1.5, 1.35, 1.0) : vec3(0.72, 0.86, 0.80));
    if (r > 0.42) diffuseColor.rgb = vec3(0.24, 0.16, 0.06);
    k *= 1.0 - 0.6 * (1.0 - smoothstep(0.004, 0.008 + px, cutline)) * wide;
    vlPaint *= (r < star ? 1.0 : r > 0.42 ? 0.55 : 0.72) * (1.0 - 0.5 * (1.0 - smoothstep(0.006, 0.012 + px, cutline)) * wide);
    vlGloss = -0.3;
  }

  if (wn.y > 0.7 && abs(q.y) < 0.03 && q.z > 19.0 && q.z < 31.2 && abs(q.x) < 12.0) {
    // The porch's floor: squares and rounds of coloured stone, a column's pitch across (the Pantheon's).
    vec2 c = q.xz / 3.0857 + vec2(0.5, 0.28); vec2 at = abs(fract(c) - 0.5) * 3.0857;
    float odd = mod(floor(c.x) + floor(c.y), 2.0);
    float shape = odd > 0.5 ? length(at) - 0.98 : max(at.x, at.y) - 0.88;
    float frame = max(at.x, at.y) - 1.24;
    float cloud = vlF2(q.xz * 1.9); float grain = vlN2(q.xz * 46.0) * fine;
    vec3 inside = odd > 0.5 ? vec3(0.42, 0.42, 0.45) : vec3(0.62, 0.36, 0.30);
    vec3 field = fract((floor(c.x) + 2.0 * floor(c.y)) * 0.5) > 0.2 ? vec3(0.98, 0.94, 0.86) : vec3(0.96, 0.80, 0.52);
    k = mix(vec3(0.74, 0.72, 0.70), mix(field, inside, 1.0 - smoothstep(-px, px, shape)), 1.0 - smoothstep(-px, px, frame));
    k *= (0.80 + 0.38 * cloud) * (0.94 + 0.16 * grain);
    float cutline = min(abs(shape), abs(frame));
    k *= 1.0 - 0.5 * (1.0 - smoothstep(0.004, 0.008 + px, cutline)) * wide;
    hgt = 0.0; vlGloss = -0.42; 
    vlMirror = 0.25; vlRipple = vec3(cloud - 0.5, 0.0, vlN2(q.xz * 3.0) - 0.5) * 0.03;
  }
  float well = length(q.xz - vec2(0.0, 55.0));
  // Long courses are not one stone: the joints across the porch's steps and round the fountain's.
  float across = -1.0;
  if (q.z > 31.1 && q.z < 32.5 && abs(q.x) < 12.25 && q.y < 0.02) across = abs(fract(q.x / 1.86 + 0.37 * floor((q.z + (side ? 0.1 : 0.0) - 31.2) / 0.62) + 0.13) - 0.5) * 1.86;
  else if (well > 3.3 && well < 5.6 && q.y < 0.0 && kind == ${FINISH.stone}.0) across = abs(fract(atan(q.x, q.z - 55.0) * 3.8197 + (q.y > -0.25 ? 0.5 : 0.0)) - 0.5) * 0.262 * well;
  if (across >= 0.0) {
    k *= 1.0 - 0.55 * (1.0 - smoothstep(0.003, 0.006 + 0.8 * px, across)) * wide;
    k *= 1.0 - 0.10 * exp(-across * 16.0);
    hgt -= 0.006 * (1.0 - smoothstep(0.0, 0.02 + px, across));
  }
  if (well < 5.1 && kind != ${FINISH.water}.0 && kind != ${FINISH.bronze}.0) {
    // The fountain: scale and algae where the water runs and splashes.
    float damp = vlN2(vec2(atan(q.x, q.z - 55.0) * 7.0, q.y * 0.7)) * 0.6 + 0.4 * vlF2(q.xz * 2.0 + q.y);
    float splash = side || wn.y < 0.0 ? smoothstep(0.42, 0.72, damp) : smoothstep(0.52, 0.72, damp) * 0.7;
    k *= mix(vec3(1.0), vec3(0.58, 0.64, 0.50), 0.75 * splash);
    k *= mix(vec3(1.0), vec3(0.50, 0.60, 0.46), 0.8 * (1.0 - smoothstep(0.02, 0.20, abs(q.y - 0.56))) * step(well, 3.4));
    vlGloss = min(vlGloss, -0.22 * splash);
    if (wn.y < -0.12 && q.y > 1.6 && well < 2.2) {                     // the bowls are gadrooned under their rims
      float lobe = abs(sin(atan(q.x, q.z - 55.0) * 14.0));
      k *= 0.62 + 0.46 * lobe;
      hgt += 0.05 * lobe;
    }
  }
  if (side && dirt > 0.0) {
    float foot = 1.0 - smoothstep(0.0, 0.62, up + 0.42 * (vlN2(vec2(along * 2.3, up * 1.5)) - 0.45));
    k *= mix(vec3(1.0), vec3(0.50, 0.44, 0.36), 0.72 * dirt * foot);
    float wash = vlN2(vec2(along * 5.5, q.y * 0.30)) * 0.62 + vlN2(vec2(along * 15.0 + 7.0, q.y * 0.55)) * 0.38;
    k *= mix(vec3(1.0), vec3(0.60, 0.57, 0.53), 0.40 * run * smoothstep(0.56, 0.86, wash) * wide);
  }
  // What the bake found in a crevice is brown with dirt, not grey.
  diffuseColor.rgb *= max(k, vec3(0.0));
  vlHigh = hgt * (1.0 - smoothstep(0.012, 0.045, px));
  }
}`;

// The relief: the height's slope across the screen, laid on the normal (three's bump mapping, the height worked out here).
export const RELIEF = `
{
  vec3 vlSx = dFdx(vViewPosition); vec3 vlSy = dFdy(vViewPosition);
  vec2 vlDh = vec2(dFdx(vlHigh), dFdy(vlHigh));
  float vlSpan = max(length(vlSx), length(vlSy));
  vlDh = clamp(vlDh, vec2(-0.9 * vlSpan), vec2(0.9 * vlSpan));
  vec3 vlR1 = cross(-vlSy, normal); vec3 vlR2 = cross(normal, -vlSx);
  float vlDet = dot(-vlSx, vlR1);
  vec3 vlGrad = sign(vlDet) * (vlDh.x * vlR1 + vlDh.y * vlR2);
  normal = normalize(abs(vlDet) * normal - vlGrad);
}`;

// What a wet or a polished spot shows: the open sky over the roofs and, after hours, the two rows' lit windows and
// every lantern, each where the ray off the spot passes near it. The rows are planes and the lanterns points: a
// reflection broken by paving wants no more.
export const MIRROR = `
vec3 vlSkyAt(vec3 d) {
  #ifdef VL_DAY
  return mix(vlAir[0].rgb, vlAir[1].rgb, pow(clamp(d.y * 1.18, 0.0, 1.0), 0.6));
  #else
  vec2 p = d.xz / (max(d.y, 0.0) + 0.35);
  float v = (p.y * 0.8 + p.x * 0.35 + 0.55 * (vlF2(p * 1.6) - 0.5)) / 0.16;
  float f = fract(v);
  float edge = exp(-pow((f - 0.38) / 0.21, 2.0)) + 0.25;
  float pick = mod(floor(v), 3.0);
  vec3 band = pick < 0.5 ? vlAir[0].rgb : pick < 1.5 ? vlAir[1].rgb : vlAir[2].rgb;
  return mix(vec3(dot(band, vec3(0.33))), band, 0.8) * edge * 0.30 + vec3(0.014, 0.012, 0.036);
  #endif
}
vec3 vlShown(vec3 p, vec3 r, bool ground) {
  vec3 c = vlSkyAt(r);
  if (!ground) return c;
  float t = r.x > 0.0 ? (26.6 - p.x) / max(r.x, 1e-3) : (-26.6 - p.x) / min(r.x, -1e-3);
  float tz = r.z > 0.0 ? (79.0 - p.z) / max(r.z, 1e-3) : (p.z - 30.5) / max(-r.z, 1e-3);
  bool row = t < tz;
  vec3 h = p + r * min(t, tz);
  float roof = row ? mix(4.5, 11.5, smoothstep(33.0, 39.0, h.z)) : r.z > 0.0 ? mix(5.0, 9.5, smoothstep(4.0, 8.0, abs(h.x))) : mix(17.0 - 0.36 * abs(h.x), 6.0, smoothstep(10.0, 16.0, abs(h.x)));
  float hid = 1.0 - smoothstep(roof - 1.6, roof + 1.6, h.y);
  vec3 wall = vec3(0.020, 0.018, 0.040);
  if (row) {
    float s = (h.z - (r.x > 0.0 ? 37.0 : 37.7)) / (r.x > 0.0 ? 4.55 : 6.17);
    float w = (1.0 - smoothstep(0.12, 0.22, abs(fract(s) - 0.5))) * smoothstep(4.4, 5.2, h.y) * (1.0 - smoothstep(6.1, 6.9, h.y));
    wall += vec3(1.0, 0.56, 0.22) * w * (0.25 + 0.6 * vlH2(vec2(floor(s), r.x > 0.0 ? 1.0 : 2.0)));
  }
  return mix(c, wall, hid);
}
#if VL_LAMPS > 0
vec3 vlGlints(vec3 p, vec3 r) {
  vec3 sum = vec3(0.0);
  for (int i = 0; i < VL_LAMPS; i++) {
    vec3 to = vlLampAt[i].xyz - p;
    float s = dot(to, r);
    if (s <= 0.0) continue;
    vec3 off = to - r * s;
    float w = 0.10 + 0.045 * s;
    float d2 = dot(off.xz, off.xz) + off.y * off.y * 0.12;            // a lamp in broken water is a column
    sum += vlLampOf[i].rgb * exp(-d2 / (w * w)) / (1.0 + 0.012 * s * s);
  }
  return sum;
}
#endif`;
