// The floor's stone, after the Pantheon's own (the board: village-refs' surfaces-floor-*): discs of granite and porphyry
// set in squares of giallo antico, turn about with squares of veined marble in a porphyry band, in a ground of the veined
// marble; one round field under the seal; a granite border along the wall. Which stone lies where is worked out from where a
// spot is, and the bays' floors run on in the same paving; what is in each stone is cut out of four small maps (rig.js
// FLOOR_MAPS, floor.webp, scripts/room-floor-maps.py), one a channel: veins in a net, veins in a run, crystals, wear. A vein is
// kept as how deep inside it a spot is, a half at its edge, so it is cut sharp at any size, and a slab can be cut busy or quiet
// out of the one block. It is polished: what stands round it shows in it (mirror.js), more in some slabs than in others.
// A comment inside the shaders is written ${'' /* so */}, as in rig.js. The seal and the commit graph lie on it as they
// were drawn (shell.js floorMask): inked by day, alight after hours, when they light the stone beside them.
import { rig } from './engine.js';
import { GROUND } from './mirror.js';

const { THREE, color, LAMP_HIT, STONE_GLSL, STONE_MAPS, STONE_TABLE, FLOOR_MAPS } = rig;
export * from './dome.js';
export * from './mirror.js';                                         // one chunk of its own, fetched with the room's fonts (engine.js loadGround)

export const PAVE = { module: 2.4, field: 3.75, border: 12.28 };     // metres: a square's side, the round field's radius, where the border starts
const f = (x) => { const s = String(x); return /[.e]/.test(s) ? s : s + '.0'; };

const HEAD = (o) => `
varying vec3 vPv;
uniform sampler2D pvMask; uniform sampler2D pvContact; uniform sampler2D pvSeen;
uniform vec4 pvSeenAt; uniform float pvUp; uniform vec4 pvCardAt; uniform vec4 pvCard; uniform float pvCardSize;
uniform vec3 pvTone[5]; uniform vec4 pvPolish; uniform vec4 pvInk; uniform vec3 pvSeal; uniform vec3 pvGlow; uniform vec2 pvSpill; uniform float pvShine; uniform float pvFar; uniform float pvVein; uniform sampler2D pvStone; uniform float pvDeep;
${STONE_GLSL}
vec3 pvTilt = vec3(0.0); float pvBlur = 0.0; float pvClear = 1.0; vec2 pvSlope = vec2(0.0); float pvGloss = 0.0; float pvM = 0.0; float pvOpen = 1.0; float pvWall = 0.0; vec3 pvPaint = vec3(1.0);
${'' /* Where a ray from the floor meets the room: the dome or the drum, and, through a mouth, the inside of a bay (deep; w is how */}
${'' /* much of the ray goes in there, which runs from none to all over soft metres about the mouth's edge). */}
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
    else if (within) deep.w = 0.0;                                       ${'' /* back out of the mouth, into the room */}
  }
  if (h.y < ${f(o.wallTop)}) return h;
  const vec3 k = vec3(1.0, ${f((o.R / o.domeB).toFixed(4))}, 1.0);
  vec3 q = (p - vec3(0.0, ${f(o.wallTop)}, 0.0)) * k; vec3 d = r * k;
  float A = dot(d, d); float B = dot(q, d); float C = dot(q, q) - ${f(o.R * o.R)};
  return p + r * ((-B + sqrt(max(B * B - A * C, 0.0))) / A);
}
${'' /* The room's picture toward d from the middle of its floor (mirror.js FACES), lod levels blurred, never past its own part. */}
vec3 pvRoom(vec3 d, float lod) {
  vec3 a = abs(d); vec2 c; vec4 box; float n = pvSeenAt.x;
  if (d.y > max(a.x, a.z)) { c = vec2(-d.x, -d.z) / d.y * 0.5 + 0.5; box = vec4(0.0, n, pvUp, pvUp); lod = max(lod - log2(n / pvUp), 0.0); }
  else if (a.z >= a.x) { c = vec2(-d.x * sign(d.z) / a.z * 0.5 + 0.5, d.y / a.z); box = vec4(0.0, d.z < 0.0 ? 0.0 : 0.5 * n, n, 0.5 * n); }
  else { c = vec2(d.z * sign(d.x) / a.x * 0.5 + 0.5, d.y / a.x); box = vec4(n, d.x > 0.0 ? 0.0 : 0.5 * n, n, 0.5 * n); }
  vec2 pad = 0.5 * exp2(lod) / box.zw;
  vec3 s = textureLod(pvSeen, (box.xy + clamp(c, pad, 1.0 - pad) * box.zw) / pvSeenAt.yz, lod).rgb;
  s = pow(s, vec3(pvDeep));                                            ${'' /* off the screen, so about its square in light */}
  ${'' /* After hours a page of white words, blurred, is a pale block with nothing over it as pale: what has no colour gives less. */}
  float top = max(s.r, max(s.g, s.b)) + 1e-4;
  return pvInk.a < 0.5 ? s * mix(0.14, 1.0, smoothstep(0.35, 0.85, 1.0 - min(s.r, min(s.g, s.b)) / top)) : s;
}
${'' /* Seven looks at it, one over another, each blurred enough to run into the next: a polish not quite true draws a light out */}
${'' /* toward the eye. (Fewer, each blurred more, showed the picture's own coarse squares.) */}
vec3 pvStreak(vec3 h, vec3 up, float lod) {
  vec3 sum = vec3(0.0); float all = 0.0; float l = max(lod - 0.7, 0.3);
  for (int i = -3; i <= 3; i++) {
    float k = float(i) * 0.38; float w = exp(-1.6 * k * k);
    vec3 s = h + k * up; s.y = abs(s.y); s.xz += (mod(float(i), 2.0) - 0.5) * 0.28 * up.y * normalize(vec2(-h.z, h.x) + 1e-5);
    sum += w * pvRoom(s, l); all += w;
  }
  return sum / all;
}
${'' /* What the ray r from p meets, blurred. */}
vec3 pvMirror(vec3 p, vec3 r, float blur) {
  vec4 deep; vec3 h = pvHit(p, r, 0.35 + 6.0 * blur, deep);
  float t = distance(h, p);
  ${'' /* The sky in the oculus: after hours its edge is not a disc laid on the floor but a light that gives out. */}
  float rim = pvInk.a < 0.5 && h.y > 15.8 ? length(h.xz) : 0.0; blur += rim > 0.0 && rim < 4.6 ? 0.055 : 0.0;
  blur += 0.0065 * smoothstep(0.5, 9.0, t) + 0.014 * smoothstep(9.0, 17.0, t);                                ${'' /* sharp where a thing stands, softer the further off it is */}
  float lod = clamp(log2(1.0 + blur * t * pvSeenAt.x / 26.0), 0.0, 4.5);
  vec3 up = vec3(0.0, 1.1 * blur * t, 0.0); h.y -= 0.05;
  vec3 seen = pvStreak(h, up, lod);
  seen *= rim > 0.0 ? smoothstep(4.2, 0.4, rim) : 1.0;
  if (deep.w > 0.0) {
    vec3 i = deep.xyz - vec3(0.0, 0.05, 0.0);
    seen = mix(seen, pvStreak(i, up, lod), deep.w);
  }
  ${'' /* The card, wherever it is turned: a picture of it, lit, on black. */}
  vec3 n = vec3(sin(pvCard.w), 0.0, cos(pvCard.w));
  float rn = dot(r, n);
  float tc = dot(pvCard.xyz - p, n) / (abs(rn) < 1e-4 ? 1e-4 : rn);
  if (tc > 0.0 && tc < t) {
    vec3 x = (p + r * tc - pvCard.xyz) / pvCardSize;
    vec2 uv = vec2(dot(x, vec3(n.z, 0.0, -n.x)), x.y);
    if (abs(uv.x) < pvCardAt.z && abs(uv.y) < pvCardAt.w) {
      float l = clamp(log2(1.0 + 1.6 * blur * tc * pvCardAt.y / 6.0), 0.0, 4.0);
      vec2 pad = 0.5 * exp2(l) / pvCardAt.xy;
      vec3 s = textureLod(pvSeen, (vec2(pvUp, pvSeenAt.x) + clamp(uv / pvCardAt.zw * 0.5 + 0.5, pad, 1.0 - pad) * pvCardAt.xy) / pvSeenAt.yz, l).rgb;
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
  vec2 p = vPv.xz; bool edge_ = p.y > 12.1 && vPv.y > 0.0004 && vPv.y < 0.0594 && (vPv.y > 0.0024 || p.y < 14.0);
  if (edge_) p.y += (p.y < 14.0 ? -1.0 : 1.0) * (0.06 - vPv.y);                                ${'' /* the threshold's edge: its top, turned down */}
  vec2 px2 = vec2(length(dFdx(p)), length(dFdy(p)));
  float px = max(px2.x, px2.y) + 1e-5;
  float near = 1.0 - smoothstep(0.004, 0.016, px); float mid = 1.0 - smoothstep(0.02, 0.12, px);
  float r = length(p);
  float kind = 0.0; float d; float id; vec2 lay = p; mat2 way = mat2(1.0); const mat2 over = mat2(0.0, 1.0, 1.0, 0.0);      ${'' /* way: how lay turns with p */}
  float yaw = floor(atan(p.x, -p.y) / 0.7853982 + 0.5) * 0.7853982;
  vec2 nn = vec2(sin(yaw), -cos(yaw)); vec2 ss = vec2(cos(yaw), sin(yaw));
  vec2 own = vec2(dot(p, ss), dot(p, nn) - ${f(o.mouth.toFixed(3))});
  bool sill = p.y > 12.1 && abs(p.x) < 2.52 && (edge_ || vPv.y > 0.012 || p.y > 15.7);
  if (sill) {
    ${'' /* The door's floor: the room's own squares, smaller, in two files either side of the way out, between granite curbs. */}
    float t = p.y - 12.207; bool out_ = t > 3.553; float len = out_ ? 1.625 : 1.5865; float lip = 0.38 - t; t -= out_ ? 3.553 : 0.38;
    float row = floor(t / len) + (out_ ? 2.0 : 0.0); vec2 q = vec2(abs(p.x) - 1.23, (fract(t / len) - 0.5) * len); float hand = step(0.0, p.x);
    float sq = max(abs(q.x), abs(q.y)); float cell = 900.0 + row * 17.0 + hand * 53.0; float end = 0.5 * len - abs(q.y);
    if (lip > 0.0) { float e = abs(p.x) - 0.86; d = min(lip, abs(e)); id = 951.0 + 7.0 * step(0.0, e) * sign(p.x); lay = p; }      ${'' /* the threshold: three lengths of the marble, right across */}
    else if (q.x < -0.92) { d = min(-0.92 - q.x, end); id = cell + 1.0 - hand * 53.0; lay = p.yx; way = over; }
    else if (q.x > 0.92) { kind = 3.0; d = min(q.x - 0.92, abs(q.y)); id = cell + 2.0 + step(0.0, q.y); }
    else if (sq > 0.77) { bool up = abs(q.x) > 0.77; d = min(min(sq - 0.77, 0.92 - abs(q.x)), min(end, up ? 9.0 : abs(q.x - 0.21))); id = cell + (up ? 3.0 + step(0.0, q.x) : 5.0 + step(0.0, q.y) + 2.0 * step(0.21, q.x)); if (up) { lay = p.yx; way = over; } }
    else if (mod(row + hand, 2.0) < 0.5) {
      float disc = length(q) - 0.66;
      if (disc < 0.0) { kind = row < 1.5 ? 2.0 : 3.0; d = -disc; id = cell + 9.0; }
      else { kind = 1.0; d = min(disc, min(0.77 - sq, min(abs(q.x), abs(q.y)))); id = cell + 10.0 + step(0.0, q.x) + 2.0 * step(0.0, q.y); if (q.x * q.y > 0.0) { lay = p.yx; way = over; } }
    } else if (sq < 0.60) { d = 0.60 - sq; id = cell + 15.0; if (row < 1.5) { lay = p.yx; way = over; } }
    else { bool up = abs(q.y) < 0.60; vec2 b = up ? q.yx : q; kind = 2.0; d = min(0.77 - sq, abs(b.y) - 0.60); if (up) d = min(d, 0.60 - abs(b.x)); id = cell + (up ? 17.0 : 19.0) + step(0.0, b.y); lay = up ? p.yx : p; if (up) way = over; }
  } else if (own.y > 0.0 && r > ${f(o.mouth.toFixed(3))}) {                                                ${'' /* a bay, or the door's reveal: slabs in a granite border */}
    float e = min(${f(o.bay.w / 2)} - abs(own.x), min(own.y, nn.y > 0.9 ? 9.0 : ${f(o.bay.d)} - own.y));
    lay = own; way = mat2(ss.x, nn.x, ss.y, nn.y);
    if (e < 0.30) { kind = 3.0; d = min(abs(e - 0.30), 0.2); id = floor(own.x / 1.25) + yaw; }
    else { vec2 g = (own + vec2(2.2, -0.3)) / vec2(1.1, 0.96667); vec2 c = floor(g); vec2 q = (0.5 - abs(fract(g) - 0.5)) * vec2(1.1, 0.96667); d = min(q.x, q.y); id = c.x * 3.1 + c.y * 7.7 + yaw * 5.0; if (mod(c.x + c.y, 2.0) > 0.5) { lay = lay.yx; way = over * way; } }
  } else if (r > ${f(PAVE.border)}) {
    float ring = r - ${f(PAVE.border)};
    float a = atan(p.x, -p.y) * 12.6; float w = 1.6493;
    kind = ring < 0.10 ? 2.0 : 3.0;
    d = min(abs(ring), abs(ring - 0.10));
    if (kind > 2.5) d = min(d, (0.5 - abs(fract(a / w) - 0.5)) * w);
    id = floor(a / w) + 40.0; lay = vec2(a, r); way = mat2(-p.y / r, p.x / r, p.x / r, p.y / r);
  } else if (r < ${f(PAVE.field)}) {
    ${'' /* The field: one great disc, its marble cut in wedges round the seal's centre, a porphyry fillet about it. */}
    float e = ${f(PAVE.field)} - r;
    kind = e < 0.12 ? 2.0 : 0.0; d = min(abs(e - 0.12), e); id = 5.0;
    if (kind < 0.5) {
      float a = (atan(p.x, -p.y) + 0.3926991) / 0.7853982; float i = floor(a); float da = (0.5 - abs(fract(a) - 0.5)) * 0.7853982 * r;
      if (r > 1.2) { d = min(d, min(da, r - 1.2)); id = 6.0 + mod(i, 8.0); float t = (i) * 0.7853982; way = mat2(cos(t), -sin(t), sin(t), cos(t)); lay = way * p; } else d = min(d, 1.2 - r);
    }
  } else {
    vec2 g = p / ${f(PAVE.module)} + 0.5; vec2 c = floor(g); vec2 q = (fract(g) - 0.5) * ${f(PAVE.module)};
    float sq = max(abs(q.x), abs(q.y));
    float cell = c.x * 7.0 + c.y * 13.0 + 60.0;
    if (sq >= 0.96) {                                                        ${'' /* the ground between: bands one slab wide, a square slab where they cross */}
      vec2 e = floor(g + 0.5); vec2 a = abs(g - e) * ${f(PAVE.module)}; bool up = abs(q.x) >= 0.96;
      if (min(abs(q.x), abs(q.y)) >= 0.96) { d = 0.24 - max(a.x, a.y); id = e.x * 11.0 + e.y * 17.0 + 200.0; }
      else { float run = up ? q.y : q.x; d = min(0.24 - (up ? a.x : a.y), min(0.96 - abs(run), abs(run))); id = (up ? e.x * 19.0 + c.y * 23.0 : c.x * 29.0 + e.y * 31.0 + 0.5) + 400.0 + step(0.0, run) * 7.0; if (up) { lay = p.yx; way = over; } }
    } else if (mod(c.x + c.y, 2.0) < 0.5) {
      float disc = length(q) - 0.864;
      if (disc < 0.0) { kind = mod(c.x, 2.0) < 0.5 ? 3.0 : 2.0; d = -disc; id = cell; float a = sbH2(vec2(cell, 9.0)); if (a > 0.5) { float e = dot(q, vec2(cos(a * 25.0), sin(a * 25.0))) + 0.7 * (fract(a * 91.0) - 0.5); d = min(d, abs(e)); id += 300.0 * step(0.0, e); } }      ${'' /* half of them sawn from two blocks */}
      else { kind = 1.0; d = min(disc, min(0.96 - sq, min(abs(q.x), abs(q.y)))); id = cell + 1.0 + step(0.0, q.x) + 2.0 * step(0.0, q.y); if (q.x * q.y > 0.0) { lay = p.yx; way = over; } }
    } else {
      if (sq < 0.72) {
        d = 0.72 - sq; id = cell; lay = q;
        if (mod(c.x, 2.0) < 0.5) { lay = q.yx; way = over; }
        float a = sbH2(vec2(cell, 9.0));
        if (a > 0.55) { float e = lay.x + 0.6 * (a - 0.78); d = min(d, abs(e)); id += 300.0 * step(0.0, e); }                   ${'' /* two slabs, each its own cut */}
      }
      else {                                                                  ${'' /* the band: long slabs butted square, two to a side */}
        bool up = abs(q.y) < 0.72; vec2 b = up ? q.yx : q;
        kind = 2.0; d = min(min(0.96 - sq, abs(b.y) - 0.72), abs(b.x - 0.17));
        if (up) d = min(d, 0.72 - abs(b.x));
        id = cell + (up ? 1.0 : 3.0) + 2.0 * step(0.0, b.y) + 7.0 * step(0.17, b.x); lay = b; if (up) way = over;
      }
    }
  }
  if (r < ${f(PAVE.border)}) d = min(d, abs(r - ${f(PAVE.field)}) + step(r, ${f(PAVE.field)}));        ${'' /* a slab ends at the field, and at the border */}
  if (own.y <= 0.0 || r < ${f(o.mouth.toFixed(3))}) d = min(d, abs(r - ${f(PAVE.border)}));
  float n1 = sbH2(vec2(id, 3.0)); float n2 = fract(n1 * 57.31); float n3 = fract(n1 * 191.7); float n4 = fract(n1 * 733.1);
  bool day = pvInk.a > 0.5;
  float rag = sbN2(p * 23.0 + id);
  d += ((sbN2(p * 17.0) - 0.5) * 0.0012 + (sbN2(p * 71.0) - 0.5) * 0.0010) * mid;
  d -= (0.0022 * smoothstep(0.70, 0.85, rag) + 0.006 * smoothstep(0.86, 0.96, sbN2(p * 6.7 + id)) * smoothstep(0.35, 0.6, rag)) * near * (kind > 2.5 ? 2.2 : 1.0);      ${'' /* chips along the arrises */}
  float joint = sbLineAt(max(d, 0.0), 0.0026, px);
  vec2 dx = dFdx(p); vec2 dy = dFdy(p); vec2 wx = way * dx; vec2 wy = way * dy;
  ${'' /* Wear: cracks run in the slab, scuffs and clouds across the floor. */}
  vec2 mend = vec2(1.2 + 1.1 * n1, 1.2 + 1.1 * n3) * (n2 < 0.5 ? vec2(1.0) : vec2(-1.0, 1.0));       ${'' /* no two cracks alike */}
  float crack = smoothstep(0.74, 0.94, textureGrad(pvStone, lay / mend + vec2(n2, n3) * 9.0, wx / mend, wy / mend).a) * step(kind > 1.5 ? 0.90 : 0.84, n4) * mid;
  float scuff = textureGrad(pvStone, p / 2.7, dx / 2.7, dy / 2.7).a;
  float worn = 0.62 * sbF2(p * 0.55 + 20.0) + 0.55 * (0.42 - min(scuff, 0.62)) + 0.22 * exp(-pow((r - 6.4) / 2.2, 2.0));      ${'' /* where feet go: about the seal, and in patches */}
  vec3 tone = pvTone[int(kind + 0.5)];
  float dull = 0.0;                                                                                       ${'' /* what does not take a polish */}
  if (kind < 1.5) {
    float turn = (n3 < 0.5 ? -1.0 : 1.0) * (0.15 + 0.62 * n2) + (kind > 0.5 ? 1.0 : 0.0);
    float size = kind > 0.5 ? 1.35 : 1.75 + 0.7 * n4;
    mat2 T = mat2(cos(turn), sin(turn) * 1.35, -sin(turn), cos(turn) * 1.35) / (size * 1.15);
    vec2 at = T * lay + vec2(n1 * 7.3, n2 * 5.1); vec2 ax = T * wx; vec2 ay = T * wy;
    bool run = kind > 0.5 || n4 > 0.72;
    vec4 m = textureGrad(pvStone, at, ax, ay);
    vec4 b = textureLod(pvStone, at, 5.0);
    float v = run ? m.g : m.r; float soak = run ? b.g : b.r;
    v += (0.07 * (sbN2(lay * 140.0) - 0.5) + 0.05 * (sbN2(lay * 410.0) - 0.5)) * near;
    float tx = max(length(ax), length(ay)) * 1024.0;
    float w = 0.085 + 0.085 * clamp(tx - 0.7, 0.0, 3.5);
    float g = sbMap(vec4(0.0, 1.0, 0.0, 0.0), vec4(0.0, 0.0, 0.3, 0.7), lay / 1.1 + n3 * 5.0, wx / 1.1, wy / 1.1, 0.0);
    if (kind < 0.5) {
      ${'' /* Pavonazzetto: a pale body broken up and drawn out, dark in the breaks, ochre soaked in beside them. */}
      float drift = sbF2(T * lay * vec2(1.6, 4.0) + id + 30.0);                                        ${'' /* along its length a vein swells, thins out, and changes from blue to brown */}
      float cut = 0.30 * (0.5 - drift) + mix(0.34, 0.54, n3 * n3) + (r < ${f(PAVE.field)} ? 0.13 : 0.0);
      float wide = smoothstep(cut - w, cut + w, v); float hair = smoothstep(cut - 0.16 - w, cut - 0.10 + w, v); float core = smoothstep(cut + 0.10, cut + 0.36, v);
      if (v > cut + 0.04 && tx < 4.0) {                                                         ${'' /* in a mass of it small lumps are left */}
        vec4 lumps = textureGrad(pvStone, at * 3.3 + n4 * 7.0, ax * 3.3, ay * 3.3);
        wide *= mix(1.0, 0.16 + 0.84 * smoothstep(0.24, 0.40, max(lumps.r, lumps.g)), smoothstep(cut + 0.04, cut + 0.26, v) * (1.0 - 0.7 * smoothstep(1.5, 4.0, tx)));
      }
      vec2 bedded = T * lay; float haze = sbF2(T * lay * vec2(1.3, 3.0) + id);
      ${'' /* A break is filled with crushed stone: paler and darker by the grain. */}
      float fill = 0.44 + 0.62 * sbN2(lay * 34.0 + id) + 0.30 * sbN2(bedded * vec2(26.0, 90.0)) + (0.34 * (sbN2(lay * 150.0) - 0.5)) * near + 0.8 * g;
      tone *= 1.0 + 0.07 * (sbN2(lay * 260.0 + 7.0) - 0.5) * near;
      if (day) {
        tone *= 0.95 * (1.0 + 0.34 * g) * mix(vec3(0.74, 0.745, 0.765), vec3(1.05, 1.03, 0.995), smoothstep(0.24, 0.60, haze));
        float halo = textureLod(pvStone, at, 3.4)[run ? 1 : 0]; float near_ = smoothstep(0.21, 0.44, halo);              ${'' /* the stone beside a vein is stained by it */}
        float ochre = smoothstep(0.19, 0.36, soak) * smoothstep(0.34, 0.58, sbF2(lay * 2.3 + id)) * (0.35 + 0.65 * n2);
        tone = mix(tone, tone * vec3(0.93, 0.76, 0.50), 0.80 * ochre * (0.45 + 0.55 * near_));
        tone = mix(tone, mix(tone, pvTone[4], 0.62) * vec3(0.98, 0.99, 1.04), (0.20 * smoothstep(0.22, 0.48, soak) + 0.42 * near_ * smoothstep(0.62, 0.36, drift)));
        vec3 blood = mix(pvTone[4] * vec3(0.85, 0.96, 1.11), pvTone[4] * vec3(1.25, 1.0, 0.72), smoothstep(0.50, 0.66, drift) * n4);
        tone = mix(tone, mix(blood, tone, 0.40), 0.40 * hair);
        tone = mix(tone, blood * mix(vec3(1.22, 1.22, 1.30), vec3(0.60, 0.61, 0.68), core) * fill, wide * pvVein * (0.34 + 0.66 * smoothstep(0.64, 0.40, sbF2(bedded * vec2(5.0, 11.0) + id + 50.0))) * (1.0 - 0.45 * smoothstep(0.48, 0.66, drift)));
      } else {
        ${'' /* After hours the body is dark and the same breaks are pale. */}
        tone *= (1.0 + 0.55 * g) * mix(0.84, 1.20, smoothstep(0.25, 0.68, haze)) * (0.82 + 0.36 * n4);
        float full = 0.30 + 0.70 * smoothstep(0.64, 0.40, sbF2(bedded * vec2(5.0, 11.0) + id + 50.0));      ${'' /* the same veins as by day, pale on dark */}
        tone = mix(tone, pvTone[4] * fill, wide * full * pvVein * (0.42 + 0.44 * core) * (0.55 + 0.75 * n4));
      }
      dull = 0.25 * wide;
    } else {
      ${'' /* Giallo antico: ochre, cream where it is bleached, broken by rust and a little purple. */}
      vec2 bed = T * lay; float cloud = sbF2(bed * vec2(0.9, 1.7) + id + 4.0);
      float feather = sbF2(bed * vec2(4.6, 17.0) + 2.6 * vec2(cloud, sbN2(bed * 2.3 + id)) + id) + 0.22 * (sbF2(bed * vec2(21.0, 60.0)) - 0.5) * mid;
      float pale = smoothstep(0.50, 0.68, feather + 0.35 * (sbF2(bed * 1.6 + id + 9.0) - 0.5)) * (0.45 + 0.55 * sbN2(bed * vec2(7.0, 13.0) + 5.0));
      tone *= 1.0 + 0.55 * g; tone *= mix(vec3(0.80, 0.72, 0.60), vec3(1.10, 1.07, 1.0), smoothstep(0.28, 0.66, cloud));
      tone = mix(tone, mix(pvTone[1], pvTone[0], 0.60) * vec3(1.06, 1.0, 0.9), 0.78 * pale);
      tone *= mix(vec3(1.0), vec3(0.74, 0.55, 0.44), 0.50 * smoothstep(0.22, 0.50, soak) * (1.0 - pale));                 ${'' /* rust in the stone, and one break or none to a slab */}
      tone *= mix(vec3(1.0), vec3(0.46, 0.33, 0.30), 0.40 * smoothstep(0.50 - w, 0.60 + w, v) * step(0.55, n2));
    }
  } else {
    bool red = kind < 2.5;
    float a = n1 * 6.2832; mat2 T = mat2(cos(a), sin(a), -sin(a), cos(a));
    vec2 l1 = T * lay; vec2 x1 = T * wx; vec2 y1 = T * wy; vec2 o1 = vec2(n2, n3) * 11.0;
    float size = red ? 0.34 : 0.50;
    ${'' /* read twice, turned and at two sizes, now the one and now the other: a tile of it is a hand wide and would be known again */}
    const mat2 T2 = mat2(0.5403, 0.8415, -0.8415, 0.5403); float size2 = size * 0.83;
    float other = smoothstep(0.46, 0.54, sbF2(l1 * 4.3 + o1)); float c1 = 0.0;
    if (other < 1.0) c1 += (1.0 - other) * textureGrad(pvStone, l1 / size + o1, x1 / size, y1 / size).b;
    if (other > 0.0) c1 += other * textureGrad(pvStone, T2 * l1 / size2 + o1.yx, T2 * x1 / size2, T2 * y1 / size2).b;                                ${'' /* the crystals */}
    float c2 = textureGrad(pvStone, l1 / 1.9 + o1.yx, x1 / 1.9, y1 / 1.9).b;                                ${'' /* and the same three times the size: lumps of an older rock */}
    float bed = min(c1, 0.47) - 0.30; float lump = min(c2, 0.47) - 0.30;
    float lath = smoothstep(0.47, 0.74, c1); float big = smoothstep(0.47, 0.70, c2);
    float g = sbMap(vec4(0.0, 0.0, 1.0, 0.0), vec4(0.0, 0.0, 1.0, 0.0), l1 / 0.62 + o1, x1 / 0.62, y1 / 0.62, 0.0);
    float cloud = sbF2(lay * 1.5 + id) - 0.5;
    if (red) {
      tone *= (1.0 + 0.40 * g + 1.5 * bed + 1.5 * lump + 0.28 * cloud) * mix(vec3(0.88, 0.87, 0.90), vec3(1.12, 1.05, 1.03), n2);
      vec3 rose = day ? mix(tone, pvTone[0] * vec3(0.80, 0.60, 0.57), 0.62) : tone * 2.1 + 0.010;
      tone = mix(tone, rose, (0.95 - 0.25 * smoothstep(0.003, 0.010, px)) * lath); tone = mix(tone, tone * 1.15, 0.5 * big);
    } else {
      float grain = sbMap(vec4(0.0, 0.0, 1.0, 0.0), vec4(0.0, 0.0, 1.0, 0.0), l1.yx / 1.35 + o1.yx, x1.yx / 1.35, y1.yx / 1.35, 0.0);
      tone *= (1.0 + 1.3 * g + 2.0 * grain + 1.2 * bed + 2.0 * lump + 0.9 * cloud) * mix(vec3(0.72, 0.75, 0.80), vec3(1.30, 1.23, 1.12), n2);
      tone *= 1.0 - 0.45 * smoothstep(-0.10, -0.24, grain); tone = mix(tone, tone * 1.5 + 0.02, 0.6 * lath);
    }
  }
  tone *= mix(vec3(1.02, 1.0, 0.97), vec3(0.985, 1.0, 1.02), n3) * (kind < 0.5 ? 0.84 + 0.30 * n1 : 0.90 + 0.20 * n1);
  ${'' /* A crack is a dark line, or a mended one, filled with brown mastic. */}
  tone = mix(tone, n2 > 0.5 ? pvTone[0] * vec3(0.30, 0.21, 0.15) : tone * 0.34, 0.85 * crack);
  tone = mix(tone, pvTone[0] * 0.62, (0.7 - 0.25 * near) * (1.0 - clamp(d / (0.8 * px), 0.0, 1.0)));               ${'' /* an edge finer than a pixel is a middle tone, not a stair */}
  float feet = smoothstep(0.36, 0.72, worn);
  tone *= mix(vec3(1.0), vec3(0.88, 0.86, 0.82), feet) * (1.0 - 0.30 * smoothstep(0.34, 0.10, scuff) * mid);
  ${'' /* Dirt: caked in the joints, wider where they are open or chipped, thinning out over the arris. */}
  float caked = 0.003 + 0.016 * smoothstep(0.35, 0.8, sbF2(p * 2.9 + 3.0)) + 0.008 * smoothstep(0.6, 0.85, rag);
  tone *= mix(vec3(1.0), vec3(0.60, 0.53, 0.44), 0.62 * exp(-max(d, 0.0) / caked) * mid);
  tone *= 1.0 - (day ? 0.60 : 0.42) * joint;
  pvOpen = abs(p.y) > 16.6 ? 1.0 : texture2D(pvContact, vec2(p.x, p.y) / ${f(GROUND)} + 0.5).r;
  ${'' /* The walls themselves: the drum's foot between the mouths, and the three sides of a bay. */}
  float foot = own.y > 0.0 ? min(${f(o.bay.w / 2)} - abs(own.x), nn.y > 0.9 ? 9.0 : ${f(o.bay.d)} - own.y) : abs(own.x) < ${f(o.bay.w / 2)} ? 9.0 : 12.86 - r;
  if (sill) foot = edge_ ? 9.0 : (p.y > 15.76 ? 2.33 : 2.46) - abs(p.x);
  if (edge_) pvOpen = 0.42 + 6.0 * vPv.y;
  else if (!sill && abs(p.x) < 2.6) pvOpen *= 1.0 - 0.62 * exp(-max(12.207 - p.y, 0.0) / 0.07);                  ${'' /* and the shade under it */}
  foot = max(foot, 0.0);
  bool mouth = abs(own.x) < ${f(o.bay.w / 2)};
  float by = own.y > 0.0 ? foot : mouth ? length(vec2(${f(o.bay.w / 2)} - abs(own.x), own.y)) : max(12.88 - r, 0.0);
  pvWall = (exp(-by / 0.16) + 0.42 * exp(-by / 0.6)) * mix(1.0, 0.55, smoothstep(0.0, 0.6, own.y)) * step(r, ${f(o.R + o.bay.d)});       ${'' /* what the slot at the wall's foot, or a bay's at half its strength, gives the floor */}
  if (sill) pvWall = vPv.y > 0.012 ? 0.5 * exp(-(p.y - 12.207) / 0.16) : 0.0;                   ${'' /* the line of light on the threshold's edge */}
  pvOpen *= (1.0 - 0.60 * exp(-foot / 0.09) - 0.30 * exp(-foot / 0.55)) * mix(0.72, 1.0, pvOpen);
  ${'' /* Dust and old wax lie where no foot comes, against the wall. */}
  tone = mix(tone, dot(tone, vec3(0.333)) * vec3(1.0, 0.92, 0.80), 0.45 * exp(-foot / 0.35)) * (1.0 - 0.28 * exp(-foot / 0.22) * sbF2(p * 5.0));
  pvPaint = tone;
  diffuseColor.rgb = tone * mix(0.16, 1.0, pvOpen);
  vec2 uv = vec2(p.x / ${f(2 * o.R)} + 0.5, 0.5 - p.y / ${f(2 * o.R)});
  ${'' /* Close to, a line of the picture is a few of its dots wide and shows them as a stair: four looks half a dot apart smooth it. */}
  vec2 dot_ = vec2(0.5 / 4096.0) * near;
  pvM = r < ${f(o.R)} && !sill ? 0.25 * (texture2D(pvMask, uv + dot_).r + texture2D(pvMask, uv - dot_).r + texture2D(pvMask, uv + vec2(dot_.x, -dot_.y)).r + texture2D(pvMask, uv + vec2(-dot_.x, dot_.y)).r) : 0.0;
  pvM = mix(pvM, smoothstep(0.12, 0.88, pvM), 0.6 * near);
  vec3 ink = r < ${f(o.seal)} ? pvSeal : pvInk.rgb;
  diffuseColor.rgb = mix(diffuseColor.rgb, pow(mix(pow(diffuseColor.rgb, vec3(0.4545)), pow(ink, vec3(0.4545)), pvM), vec3(2.2)), pvInk.a);
  float polish = kind < 0.5 ? pvPolish.x : kind < 1.5 ? pvPolish.y : kind < 2.5 ? pvPolish.z : pvPolish.w;
  ${'' /* No two slabs took the same polish, and feet have dulled some. */}
  float slab = (0.90 + 0.14 * n3) * (kind > 2.5 ? 0.75 : kind > 1.5 ? 0.72 : 1.0);
  pvClear = polish * slab * (1.0 - 0.55 * feet) * (1.0 - 0.9 * joint) * (1.0 - dull) * (1.0 - 0.7 * crack) * (1.0 - 0.55 * smoothstep(0.34, 0.10, scuff));
  if (sill && !day) pvClear *= 0.42;                                    ${'' /* the aurora through the door: a sheen on its floor, no more, or it lies there in patches of no shape */}
  pvBlur = 0.0035 + 0.0025 * (1.0 - n3) + 0.022 * feet + (kind > 2.5 ? 0.014 : 0.0) + 0.05 * joint;
  pvGloss = 0.62 - 0.40 * pvClear;
  pvTilt = vec3(n2 - 0.5, 0.0, n3 - 0.5) * 0.0016 + vec3(sbN2(p * 1.7) - 0.5, 0.0, sbN2(p * 1.7 + 9.0) - 0.5) * 0.0035;      ${'' /* no slab lies quite true */}
  float h = 0.0022 * smoothstep(0.0, 0.007, d);
  pvSlope = near * vec2(dFdx(h), dFdy(h));
}`;

// By day the red porphyry under a warm light, measured in the photographs of the Pantheon's bands: a dull purple brown.
const PORPHYRY = '#644644';
// After hours everything that falls on the floor is blue or violet, and a stone of a sober colour comes out as one of those: the
// four are told apart by more colour than they show. Marble, giallo, porphyry, granite, and a vein.
const NIGHT = ['oklch(0.385 0.012 275)', 'oklch(0.43 0.054 76)', 'oklch(0.285 0.048 22)', 'oklch(0.335 0.014 235)', 'oklch(0.60 0.03 275)'];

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
    pvTone: { value: (day ? [S.marble, S.giallo, PORPHYRY, S.granite, S.vein] : NIGHT).map((c) => color(c)) },
    pvPolish: { value: new THREE.Vector4(...S.polish) },
    pvVein: { value: S.veins },
    pvDeep: { value: day ? 3.3 : 2.7 },                                // by day deeper than the room is: pale on pale hardly shows
    pvShine: { value: S.shine * (day ? 4.0 : 1.5) },                   // straight down, more than stone gives, and so by day too
    pvFar: { value: S.shine * (day ? 0.76 : 0.9) },                    // aslant, less by day: a far floor that is all reflection is a veil over its stones
    pvUp: { value: 1 },
    pvInk: { value: new THREE.Vector4(...color(p.ui.inkDim).toArray(), day ? 1 : 0) },
    pvSeal: { value: color(p.role.violet) },
    pvGlow: { value: day ? new THREE.Color(0, 0, 0) : color(p.role.violet).multiplyScalar(L.lineFloor) },
    pvSpill: { value: new THREE.Vector2(...(day ? [0, 0] : [L.lineSpill, L.slotSpill])) },                 // how far the lines and the wall's slot light the stone
  };
  u.pvContact.value.needsUpdate = true;
  const mat = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, envMapIntensity: 1 });
  mat.name = 'paving';
  mat.userData.floor = u;
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u, { sbMaps: STONE_MAPS, sbTable: STONE_TABLE, pvStone: FLOOR_MAPS });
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
  ${'' /* The lines burn, and light the stone beside them; so does the slot at the wall's foot. */}
  float r = length(vPv.xz);
  vec2 uv = vec2(vPv.x, -vPv.z) / ${f(2 * o.R)} + 0.5;
  float spread = 0.0;
  if (pvSpill.x > 0.0 && r < ${f(o.R)}) {
    for (int i = 0; i < 4; i++) { vec2 e = vec2(i < 2 ? -1.0 : 1.0, i == 0 || i == 2 ? -1.0 : 1.0); spread += 0.25 * (0.55 * textureLod(pvMask, uv + e * 0.0022, 4.0).r + 0.6 * textureLod(pvMask, uv + e * 0.0075, 5.6).r); }
  }
  totalEmissiveRadiance += pvGlow * (1.1 * pvM + (pvSpill.x * spread + pvSpill.y * pvWall) * pvPaint * 9.0);
  if (pvInk.a < 0.5 && vPv.z > 12.21 && r > 12.2) { float e = max(abs(vPv.x) - 0.17, 0.0); totalEmissiveRadiance += vec3(0.05, 0.31, 0.35) * pvPaint * (2.6 * exp(-e / 0.11) + 0.7 * exp(-e / 0.42)); }      ${'' /* and so does the town's line, on the door's floor */}
}`)
      // The mirror takes the place of the room's rough reflection: a polished floor shows the room itself.
      .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\nradiance *= 0.15;')
      .replace('#include <lights_fragment_begin>', () => THREE.ShaderChunk.lights_fragment_begin.replaceAll(LAMP_HIT, 'reflectedLight.directDiffuse += max( dot( geometryNormal, directLight.direction ), 0.0 ) * directLight.color * BRDF_Lambert( material.diffuseContribution );') + `
{
  ${'' /* The door's passage lies past the edge of the sun's shadow map (lights.js), under a roof: the sky's light comes in along it from the porch. */}
  float under = smoothstep(14.4, 15.2, vPv.z) * step(abs(vPv.x), 2.6) * step(vPv.z, 19.05);
  reflectedLight.directDiffuse *= 1.0 - under * (pvInk.a > 0.5 ? 0.93 : 0.0);
  reflectedLight.directDiffuse += (pvInk.a > 0.5 ? 1.0 : 0.0) * under * vec3(0.20, 0.215, 0.24) * mix(0.8, 2.2, smoothstep(14.6, 19.0, vPv.z)) * material.diffuseContribution;
}`)      // the lamps' own glints: there is no lamp to see there
      .replace('#include <tonemapping_fragment>', `#include <tonemapping_fragment>
if (pvSeenAt.w > 0.5) {
  vec3 to = normalize(vPv - cameraPosition);
  vec3 n = normalize(vec3(0.0, 1.0, 0.0) + pvTilt);
  float c = clamp(-dot(to, n), 0.0, 1.0);
  float fr = min(0.045 * pvShine + 0.80 * pow(1.0 - c, 4.0) * pvFar, pvInk.a > 0.5 ? 0.44 : 0.58) * pvClear * mix(0.15, 1.0, pvOpen);
  if (pvSeenAt.w > 1.5) { gl_FragColor.rgb = vec3(pvOpen * pvOpen); fr = 0.0; }
  if (fr > 0.004) {
    vec3 ray = reflect(to, n); ray.y = abs(ray.y);
    gl_FragColor.rgb = gl_FragColor.rgb * (1.0 - min(1.0, (pvInk.a > 0.5 ? 1.45 : 1.0) * fr)) + pvMirror(vPv, normalize(ray), pvBlur) * (pvInk.a > 0.5 ? 1.3 : 1.0) * fr;
  }
}`);
  };
  mat.customProgramCacheKey = () => 'paving-2';
  return mat;
}
