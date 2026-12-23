// The floor's stone, after the Pantheon's own (the board: village-refs' surfaces-floor-*): discs of granite and porphyry
// set in squares of giallo antico, turn about with squares of veined marble in a porphyry band, in a ground of the veined
// marble; one round field under the seal; a granite border along the wall. All of it is worked out from where a spot is, so
// it costs no picture of its own, and the bays' floors run on in the same stone. It is polished: what stands round it shows
// in it (mirror.js), sharper on the hard stones than on the worn. The seal and the commit graph lie on it as they
// were drawn (shell.js floorMask): inked by day, alight after hours, when they light the stone beside them.
import { rig } from './engine.js';
import { GROUND } from './mirror.js';

const { THREE, color, LAMP_HIT, STONE_GLSL, STONE_MAPS, STONE_TABLE } = rig;
export * from './mirror.js';                                         // one chunk of its own, fetched with the room's fonts (engine.js loadGround)

export const PAVE = { module: 2.4, field: 3.75, border: 12.28 };     // metres: a square's side, the round field's radius, where the border starts
const f = (x) => { const s = String(x); return /[.e]/.test(s) ? s : s + '.0'; };

const HEAD = (o) => `
varying vec3 vPv;
uniform sampler2D pvMask; uniform sampler2D pvContact; uniform sampler2D pvSeen;
uniform vec4 pvSeenAt; uniform vec4 pvCardAt; uniform vec4 pvCard; uniform float pvCardSize;
uniform vec3 pvTone[5]; uniform vec4 pvPolish; uniform vec4 pvInk; uniform vec3 pvSeal; uniform vec3 pvGlow; uniform vec3 pvSpill; uniform float pvShine; uniform float pvVein;
${STONE_GLSL}
vec3 pvTilt = vec3(0.0); float pvBlur = 0.0; float pvClear = 1.0; vec2 pvSlope = vec2(0.0); float pvGloss = 0.0; float pvM = 0.0; float pvOpen = 1.0; vec3 pvPaint = vec3(1.0);
// Where a ray from the floor meets the room: the dome or the drum, and, through a mouth, the inside of a bay (deep; w is how
// much of the ray goes in there, which runs from none to all over soft metres about the mouth's edge).
vec3 pvHit(vec3 p, vec3 r, float soft, out vec4 deep) {
  float a = max(dot(r.xz, r.xz), 1e-5); float b = dot(p.xz, r.xz); float c = dot(p.xz, p.xz) - ${f(o.R * o.R)};
  float t = (-b + sqrt(max(b * b - a * c, 0.0))) / a;
  vec3 h = p + r * t;
  vec3 at = length(p.xz) > ${f(o.mouth.toFixed(3))} ? p : h;
  float yaw = floor(atan(at.x, -at.z) / 0.7853982 + 0.5) * 0.7853982;
  vec2 n = vec2(sin(yaw), -cos(yaw)); vec2 s = vec2(cos(yaw), sin(yaw));
  bool within = dot(p.xz, n) > ${f(o.mouth.toFixed(3))} && abs(dot(p.xz, s)) < ${f(o.bay.w / 2)};
  deep = vec4(h, within ? 1.0 : smoothstep(soft, -soft, abs(dot(h.xz, s)) - ${f(o.bay.w / 2)}) * smoothstep(soft, -soft, h.y - ${f(o.bay.h)}));
  if (deep.w > 0.0) {
    float dn = dot(r.xz, n); float ds = dot(r.xz, s);
    float t1 = dn > 1e-4 ? ((n.y > 0.9 ? 40.0 : ${f((o.mouth + o.bay.d).toFixed(3))}) - dot(p.xz, n)) / dn : 1e3;
    float t2 = abs(ds) > 1e-4 ? max((sign(ds) * ${f(o.bay.w / 2)} - dot(p.xz, s)) / ds, 0.0) : 1e3;
    float t3 = r.y > 1e-4 ? (${f(o.bay.h)} - p.y) / r.y : 1e3;
    vec3 hb = p + r * min(t1, min(t2, t3));
    if (dot(hb.xz, n) > ${f(o.mouth.toFixed(3))}) deep.xyz = hb;
    else if (within) deep.w = 0.0;                                       // back out of the mouth, into the room
  }
  if (h.y < ${f(o.wallTop)}) return h;
  const vec3 k = vec3(1.0, ${f((o.R / o.domeB).toFixed(4))}, 1.0);
  vec3 q = (p - vec3(0.0, ${f(o.wallTop)}, 0.0)) * k; vec3 d = r * k;
  float A = dot(d, d); float B = dot(q, d); float C = dot(q, q) - ${f(o.R * o.R)};
  return p + r * ((-B + sqrt(max(B * B - A * C, 0.0))) / A);
}
// The room's picture toward d from the middle of its floor (mirror.js FACES), lod levels blurred, never past its own part.
vec3 pvRoom(vec3 d, float lod) {
  vec3 a = abs(d); vec2 c; vec4 box; float n = pvSeenAt.x;
  if (d.y > max(a.x, a.z)) { c = vec2(-d.x, -d.z) / d.y * 0.5 + 0.5; box = vec4(2.0 * n, 0.0, n, n); }
  else if (a.z >= a.x) { c = vec2(-d.x * sign(d.z) / a.z * 0.5 + 0.5, d.y / a.z); box = vec4(0.0, d.z < 0.0 ? 0.0 : 0.5 * n, n, 0.5 * n); }
  else { c = vec2(d.z * sign(d.x) / a.x * 0.5 + 0.5, d.y / a.x); box = vec4(n, d.x > 0.0 ? 0.0 : 0.5 * n, n, 0.5 * n); }
  vec2 pad = 0.5 * exp2(lod) / box.zw;
  vec3 s = textureLod(pvSeen, (box.xy + clamp(c, pad, 1.0 - pad) * box.zw) / pvSeenAt.yz, lod).rgb;
  return s * s;                                                        // off the screen, so about its square in light
}
// Five looks at it, one over another, each blurred enough to run into the next: a polish not quite true draws a light out
// toward the eye.
vec3 pvStreak(vec3 h, vec3 up, float lod) {
  float l = lod + 0.6;
  return 0.30 * pvRoom(h, l) + 0.22 * (pvRoom(h + 0.5 * up, l) + pvRoom(vec3(h.x, max(h.y - 0.5 * up.y, 0.0), h.z), l)) + 0.13 * (pvRoom(h + up, l) + pvRoom(vec3(h.x, max(h.y - up.y, 0.0), h.z), l));
}
// What the ray r from p meets, blurred.
vec3 pvMirror(vec3 p, vec3 r, float blur) {
  vec4 deep; vec3 h = pvHit(p, r, 0.35 + 6.0 * blur, deep);
  float t = distance(h, p);
  float lod = clamp(log2(1.0 + blur * t * pvSeenAt.x / 26.0), 0.0, 4.5);
  vec3 up = vec3(0.0, 1.1 * blur * t, 0.0); h.y -= 0.05;
  vec3 seen = pvStreak(h, up, lod);
  if (deep.w > 0.0) {
    vec3 i = deep.xyz - vec3(0.0, 0.05, 0.0);
    seen = mix(seen, pvStreak(i, up, lod), deep.w);
  }
  // The card, wherever it is turned: a picture of it, lit, on black.
  vec3 n = vec3(sin(pvCard.w), 0.0, cos(pvCard.w));
  float rn = dot(r, n);
  float tc = dot(pvCard.xyz - p, n) / (abs(rn) < 1e-4 ? 1e-4 : rn);
  if (tc > 0.0 && tc < t) {
    vec3 x = (p + r * tc - pvCard.xyz) / pvCardSize;
    vec2 uv = vec2(dot(x, vec3(n.z, 0.0, -n.x)), x.y);
    if (abs(uv.x) < pvCardAt.z && abs(uv.y) < pvCardAt.w) {
      float l = clamp(log2(1.0 + 1.6 * blur * tc * pvCardAt.y / 6.0), 0.0, 4.0);
      vec2 pad = 0.5 * exp2(l) / pvCardAt.xy;
      vec3 s = textureLod(pvSeen, (vec2(0.0, pvSeenAt.x) + clamp(uv / pvCardAt.zw * 0.5 + 0.5, pad, 1.0 - pad) * pvCardAt.xy) / pvSeenAt.yz, l).rgb;
      float e = 0.03 + blur * tc;
      float body = smoothstep(e, -e, max(abs(uv.x) - 1.5, abs(uv.y) - 2.1));
      seen = seen * (1.0 - body) + s * s;
    }
  }
  return seen;
}`;

// One spot of the paving: which stone (0 marble, 1 giallo, 2 porphyry, 3 granite), how far inside its piece, its own number.
const PAVING = (o) => `
{
  vec2 p = vPv.xz; vec2 px2 = vec2(length(dFdx(p)), length(dFdy(p)));
  float px = max(px2.x, px2.y) + 1e-5;
  float near = 1.0 - smoothstep(0.004, 0.016, px); float mid = 1.0 - smoothstep(0.02, 0.12, px);
  float r = length(p);
  float kind = 0.0; float d; float id; vec2 lay = p;
  float yaw = floor(atan(p.x, -p.y) / 0.7853982 + 0.5) * 0.7853982;
  vec2 nn = vec2(sin(yaw), -cos(yaw)); vec2 ss = vec2(cos(yaw), sin(yaw));
  vec2 own = vec2(dot(p, ss), dot(p, nn) - ${f(o.mouth.toFixed(3))});
  if (own.y > 0.0 && r > ${f(o.mouth.toFixed(3))}) {                                                // a bay, or the door's reveal: slabs in a granite border
    float e = min(${f(o.bay.w / 2)} - abs(own.x), min(own.y, nn.y > 0.9 ? 9.0 : ${f(o.bay.d)} - own.y));
    lay = own;
    if (e < 0.30) { kind = 3.0; d = min(abs(e - 0.30), 0.2); id = floor(own.x / 1.25) + yaw; }
    else { vec2 g = (own + vec2(2.2, -0.3)) / vec2(1.1, 0.96667); vec2 c = floor(g); vec2 q = (0.5 - abs(fract(g) - 0.5)) * vec2(1.1, 0.96667); d = min(q.x, q.y); id = c.x * 3.1 + c.y * 7.7 + yaw * 5.0; if (mod(c.x + c.y, 2.0) > 0.5) lay = lay.yx; }
  } else if (r > ${f(PAVE.border)}) {
    float ring = r - ${f(PAVE.border)};
    float a = atan(p.x, -p.y) * 12.6; float w = 1.6493;
    kind = ring < 0.10 ? 2.0 : 3.0;
    d = min(abs(ring), abs(ring - 0.10));
    if (kind > 2.5) d = min(d, (0.5 - abs(fract(a / w) - 0.5)) * w);
    id = floor(a / w) + 40.0; lay = vec2(a, r);
  } else if (r < ${f(PAVE.field)}) {
    // The field: one great disc, its marble cut in wedges round the seal's centre, a porphyry fillet about it.
    float e = ${f(PAVE.field)} - r;
    kind = e < 0.12 ? 2.0 : 0.0; d = min(abs(e - 0.12), e); id = 5.0;
    if (kind < 0.5) {
      float a = (atan(p.x, -p.y) + 0.3926991) / 0.7853982; float i = floor(a); float da = (0.5 - abs(fract(a) - 0.5)) * 0.7853982 * r;
      if (r > 1.2) { d = min(d, min(da, r - 1.2)); id = 6.0 + mod(i, 8.0); float t = (i) * 0.7853982; lay = mat2(cos(t), -sin(t), sin(t), cos(t)) * p; } else d = min(d, 1.2 - r);
    }
  } else {
    vec2 g = p / ${f(PAVE.module)} + 0.5; vec2 c = floor(g); vec2 q = (fract(g) - 0.5) * ${f(PAVE.module)};
    float sq = max(abs(q.x), abs(q.y));
    float cell = c.x * 7.0 + c.y * 13.0 + 60.0;
    if (sq >= 0.96) {                                                        // the ground between: bands one slab wide, a square slab where they cross
      vec2 e = floor(g + 0.5); vec2 a = abs(g - e) * ${f(PAVE.module)}; bool up = abs(q.x) >= 0.96;
      if (min(abs(q.x), abs(q.y)) >= 0.96) { d = 0.24 - max(a.x, a.y); id = e.x * 11.0 + e.y * 17.0 + 200.0; }
      else { float run = up ? q.y : q.x; d = min(0.24 - (up ? a.x : a.y), min(0.96 - abs(run), abs(run))); id = (up ? e.x * 19.0 + c.y * 23.0 : c.x * 29.0 + e.y * 31.0 + 0.5) + 400.0 + step(0.0, run) * 7.0; lay = up ? p.yx : p; }
    } else if (mod(c.x + c.y, 2.0) < 0.5) {
      float disc = length(q) - 0.864;
      if (disc < 0.0) { kind = mod(c.x, 2.0) < 0.5 ? 3.0 : 2.0; d = -disc; id = cell; }
      else { kind = 1.0; d = min(disc, min(0.96 - sq, min(abs(q.x), abs(q.y)))); id = cell + 1.0 + step(0.0, q.x) + 2.0 * step(0.0, q.y); lay = q.x * q.y > 0.0 ? p.yx : p; }
    } else {
      if (sq < 0.72) { d = 0.72 - sq; id = cell; lay = mod(c.x, 2.0) < 0.5 ? p.yx : p; }
      else {                                                                  // the band: long slabs butted square, two to a side
        bool up = abs(q.y) < 0.72; vec2 b = up ? q.yx : q;
        kind = 2.0; d = min(min(0.96 - sq, abs(b.y) - 0.72), abs(b.x - 0.17));
        if (up) d = min(d, 0.72 - abs(b.x));
        id = cell + (up ? 1.0 : 3.0) + 2.0 * step(0.0, b.y) + 7.0 * step(0.17, b.x); lay = b;
      }
    }
  }
  if (r < ${f(PAVE.border)}) d = min(d, abs(r - ${f(PAVE.field)}) + step(r, ${f(PAVE.field)}));        // a slab ends at the field, and at the border
  if (own.y <= 0.0 || r < ${f(o.mouth.toFixed(3))}) d = min(d, abs(r - ${f(PAVE.border)}));
  float n1 = sbH2(vec2(id, 3.0)); float n2 = fract(n1 * 57.31); float n3 = fract(n1 * 191.7);
  d += (sbN2(p * 17.0) - 0.5) * 0.0009 * mid;
  d -= 0.004 * smoothstep(0.80, 0.95, sbN2(p * 5.3 + id)) * near;                                        // chips along the arrises
  float joint = sbLineAt(max(d, 0.0), 0.0028, px);
  vec4 which = kind < 1.5 ? vec4(0.0, 1.0, 0.0, 0.0) : vec4(0.0, 0.0, 1.0, 0.0);
  vec2 tile = kind < 0.5 ? vec2(1.9, 0.95) : kind < 1.5 ? vec2(0.95) : kind < 2.5 ? vec2(0.42) : vec2(0.62);
  vec2 wave = kind < 0.5 ? 0.16 * vec2(sbN2(lay * 1.7 + id), sbN2(lay * 1.7 + id + 40.0)) : vec2(0.0);
  vec2 dx = dFdx(p); vec2 dy = dFdy(p);
  // The marble's map is read a size softer and without its fine layer, which broke the veins into flakes close to.
  float soften = kind < 0.5 ? 2.0 : 1.0;
  float g = sbMap(which, kind < 0.5 ? vec4(0.0) : which, (lay + wave) / tile + vec2(n1, n2) * 13.0, soften * dx / tile + (soften - 1.0) * vec2(0.004, 0.0), soften * dy / tile + (soften - 1.0) * vec2(0.0, 0.004), 0.0) + (kind < 0.5 ? 0.25 : 0.0);
  vec3 tone = pvTone[int(kind + 0.5)];
  if (kind < 0.5) {
    // Pavonazzetto: a pale body clouded and drawn through with veins, some slabs quiet, some busy.
    // Broad veins with a sharp edge that branch into a net of thin ones, in swarms, clear stone between.
    float turn = (n3 - 0.5) * 1.3;
    vec2 v = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * lay + 0.13 * vec2(sbF2(lay * 1.6 + id), sbF2(lay * 1.6 + id + 17.0)) + 0.035 * vec2(sbN2(lay * 9.0), sbN2(lay * 9.0 + 31.0)) + 0.05 * g;
    float broad = abs(sbF2(v * vec2(0.8, 2.3) + n1 * 31.0) - 0.5); float thin = abs(sbN2(v * vec2(2.1, 7.6) + n1 * 57.0) - 0.5); float net = abs(sbN2(v * vec2(9.0, 15.0) + n2 * 77.0) - 0.5);
    float many = smoothstep(0.30, 0.66, sbN2(v * vec2(0.7, 1.3) + n2 * 23.0));
    float soft = 2.2 * px;
    float veins = 0.80 * smoothstep(0.036 + soft, 0.006, broad) * (0.35 + 0.65 * sbN2(lay * 11.0 + id)) + 0.10 * smoothstep(0.11, 0.0, broad)
      + many * (0.70 * smoothstep(0.055 + 2.5 * soft, 0.012, thin) + pvSpill.z * mid * smoothstep(0.07 + 6.0 * soft, 0.015, net)) + 0.55 * smoothstep(0.02, 0.26, -g) * (0.3 + 0.9 * many);
    tone = mix(tone, pvTone[4], clamp(veins * pvVein * (0.65 + 0.6 * n2) * (r < ${f(PAVE.field)} ? 0.9 - 0.4 * pvInk.a : 1.0), 0.0, 0.94));
    tone *= 1.0 + 0.14 * g + 0.12 * (sbF2(lay * 0.9 + id) - 0.5);
  } else if (kind < 1.5) {
    // Giallo antico: ochre, cream where it is bleached, rust along its cracks.
    float pale = smoothstep(0.52, 0.76, sbF2(lay * 3.3 + id) + 0.4 * g); float rust = smoothstep(0.035 + 2.0 * px, 0.008, abs(sbF2(lay * 2.6 + 9.0 + id) - 0.5));
    tone *= mix(vec3(0.84, 0.79, 0.72), vec3(1.06), smoothstep(-0.20, 0.12, g));
    tone = mix(tone, mix(pvTone[1], pvTone[0], 0.62), 0.75 * pale); tone *= mix(vec3(1.0), vec3(0.74, 0.56, 0.45), 0.8 * rust);
  }
  else if (kind < 2.5) tone = mix(tone * (1.0 + 0.8 * g), pvTone[1], 0.38 * smoothstep(0.10, 0.20, g));        // porphyry's pale flecks
  else tone *= 1.0 + 1.1 * g;
  tone *= 0.93 + 0.14 * n1;
  tone *= mix(vec3(1.02, 1.0, 0.97), vec3(0.985, 1.0, 1.02), n3);
  tone = mix(tone, pvTone[0] * 0.62, (0.7 - 0.25 * near) * (1.0 - clamp(d / (0.8 * px), 0.0, 1.0)));               // an edge finer than a pixel is a middle tone, not a stair
  float worn = sbF2(p * 0.55 + 20.0);                                                                    // where feet go it is duller, and a shade darker
  tone *= 1.0 - 0.10 * smoothstep(0.45, 0.75, worn);
  tone *= (1.0 - 0.55 * joint) * (1.0 - 0.16 * exp(-max(d, 0.0) / 0.016) * mid);
  pvOpen = texture2D(pvContact, vec2(p.x, p.y) / ${f(GROUND)} + 0.5).r;
  // The walls themselves: the drum's foot between the mouths, and the three sides of a bay.
  float foot = own.y > 0.0 ? min(${f(o.bay.w / 2)} - abs(own.x), nn.y > 0.9 ? 9.0 : ${f(o.bay.d)} - own.y) : abs(own.x) < ${f(o.bay.w / 2)} ? 9.0 : 12.86 - r;
  foot = max(foot, 0.0);
  pvOpen *= 1.0 - 0.52 * exp(-foot / 0.10) - 0.30 * exp(-foot / 0.55);
  pvPaint = tone;
  diffuseColor.rgb = tone * mix(0.16, 1.0, pvOpen);
  vec2 uv = vec2(p.x / ${f(2 * o.R)} + 0.5, 0.5 - p.y / ${f(2 * o.R)});
  pvM = r < ${f(o.R)} ? texture2D(pvMask, uv).r : 0.0;
  vec3 ink = r < ${f(o.seal)} ? pvSeal : pvInk.rgb;
  diffuseColor.rgb = mix(diffuseColor.rgb, pow(mix(pow(diffuseColor.rgb, vec3(0.4545)), pow(ink, vec3(0.4545)), pvM), vec3(2.2)), pvInk.a);
  float polish = kind < 0.5 ? pvPolish.x : kind < 1.5 ? pvPolish.y : kind < 2.5 ? pvPolish.z : pvPolish.w;
  pvClear = polish * (1.0 - 0.45 * smoothstep(0.42, 0.78, worn)) * (1.0 - 0.9 * joint);
  pvBlur = 0.020 + 0.050 * smoothstep(0.35, 0.8, worn) + (kind > 2.5 ? 0.03 : 0.0) + 0.05 * joint;
  pvGloss = 0.62 - 0.40 * pvClear;
  pvTilt = vec3(n2 - 0.5, 0.0, n3 - 0.5) * 0.007 + vec3(sbN2(p * 3.1) - 0.5, 0.0, sbN2(p * 3.1 + 9.0) - 0.5) * 0.006;      // no slab lies quite true
  float h = 0.0022 * smoothstep(0.0, 0.007, d);
  pvSlope = near * vec2(dFdx(h), dFdy(h));
}`;

// p: the register's palette. o: the room's sizes (shell.js) and mask, the seal and the graph in one channel.
export function pavingMaterial(p, mode, o) {
  const day = mode === 'day';
  const S = p.stone.paving;
  const L = p.light;
  const u = {
    pvMask: { value: o.mask },
    pvContact: { value: new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1) },
    pvSeen: { value: null },
    pvSeenAt: { value: new THREE.Vector4(1, 3, 2, 0) },                // w: 1 once the room's picture is taken
    pvCardAt: { value: new THREE.Vector4(1, 1, 1, 1) },
    pvCard: { value: new THREE.Vector4(0, 2.7, 0, 0) },
    pvCardSize: { value: 1 },
    pvTone: { value: [S.marble, S.giallo, S.porphyry, S.granite, S.vein].map((c) => color(c)) },
    pvPolish: { value: new THREE.Vector4(...S.polish) },
    pvVein: { value: S.veins },
    pvShine: { value: S.shine },
    pvInk: { value: new THREE.Vector4(...color(p.ui.inkDim).toArray(), day ? 1 : 0) },
    pvSeal: { value: color(p.role.violet) },
    pvGlow: { value: day ? new THREE.Color(0, 0, 0) : color(p.role.violet).multiplyScalar(L.lineFloor) },
    // The spill of the lines and of the wall's slot, and how much of the marble's finest net of veins is drawn.
    pvSpill: { value: new THREE.Vector3(...(day ? [0, 0, 0.45] : [L.lineSpill, L.slotSpill, 0.1])) },
  };
  u.pvContact.value.needsUpdate = true;
  const mat = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, envMapIntensity: 1 });
  mat.name = 'paving';
  mat.userData.floor = u;
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u, { sbMaps: STONE_MAPS, sbTable: STONE_TABLE });
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vPv;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvPv = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', () => '#include <common>\n' + HEAD(o))
      .replace('#include <color_fragment>', () => '#include <color_fragment>\n' + PAVING(o))
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = pvGloss;')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = sbBend(-vViewPosition, normal, pvSlope, faceDirection);')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
{
  // The lines burn, and light the stone beside them; so does the slot at the wall's foot.
  float r = length(vPv.xz);
  vec2 uv = vec2(vPv.x, -vPv.z) / ${f(2 * o.R)} + 0.5;
  float spread = 0.0;
  if (pvSpill.x > 0.0 && r < ${f(o.R)}) {
    for (int i = 0; i < 4; i++) { vec2 e = vec2(i < 2 ? -1.0 : 1.0, i == 0 || i == 2 ? -1.0 : 1.0); spread += 0.25 * (0.55 * textureLod(pvMask, uv + e * 0.0022, 4.0).r + 0.6 * textureLod(pvMask, uv + e * 0.0075, 5.6).r); }
  }
  float wall = r < ${f(o.R)} ? exp(-max(12.88 - r, 0.0) / 0.16) + 0.42 * exp(-max(12.88 - r, 0.0) / 0.6) : 0.0;
  totalEmissiveRadiance += pvGlow * (1.1 * pvM + (pvSpill.x * spread + pvSpill.y * wall) * pvPaint * 9.0);
}`)
      // The mirror takes the place of the room's rough reflection: a polished floor shows the room itself.
      .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\nradiance *= 0.15;')
      .replace('#include <lights_fragment_begin>', () => THREE.ShaderChunk.lights_fragment_begin.replaceAll(LAMP_HIT, 'reflectedLight.directDiffuse += max( dot( geometryNormal, directLight.direction ), 0.0 ) * directLight.color * BRDF_Lambert( material.diffuseContribution );'))      // the lamps' own glints: there is no lamp to see there
      .replace('#include <tonemapping_fragment>', `#include <tonemapping_fragment>
if (pvSeenAt.w > 0.5) {
  vec3 to = normalize(vPv - cameraPosition);
  vec3 n = normalize(vec3(0.0, 1.0, 0.0) + pvTilt);
  float c = clamp(-dot(to, n), 0.0, 1.0);
  float fr = (0.045 + 0.955 * pow(1.0 - c, 5.0)) * pvClear * pvShine * mix(0.15, 1.0, pvOpen);
  if (pvSeenAt.w > 1.5) { gl_FragColor.rgb = vec3(pvOpen * pvOpen); fr = 0.0; }
  if (fr > 0.004) {
    vec3 ray = reflect(to, n); ray.y = abs(ray.y);
    gl_FragColor.rgb = gl_FragColor.rgb * (1.0 - fr) + pvMirror(vPv, normalize(ray), pvBlur) * fr;
  }
}`);
  };
  mat.customProgramCacheKey = () => 'paving-1';
  return mat;
}
