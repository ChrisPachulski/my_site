// How an inside is drawn. Its light is baked (world-models/town/interiors/room.py): three greys a spot, one for each of its sources, which the site
// tints and turns up and down, so a fire flickers and a bellows floods the room without a lamp being worked out. What moves with the
// eye is worked out here: the highlights of its few sources, and what polished metal, wet stone and glass show of the room.
//
//   lookOf(ctx, o)        the material for everything solid; o: { mode, plan, maps, set }. set: the room's own tuning (smithy.js LOOK). lit(file): what its
//                         file brought (inside.js read()), set once it is there: the shaders are made without it
//   set                   fire: [x, y, z, half its width], the hearth, no width where a room has none (its first source is then a lamp); trodden: [x, z],
//                         where feet have been most, besides the way in from the door; lid: how high the ceiling is, for what metal shows
//                         pictures: what a room paints of pictures.js, or nothing
//   uniforms.uCards       what cards do (KIND.card): x how far the light has gone up the cabinet, y how much raised ones glow, zw where the table is
//   uniforms.glow         the three sources' strengths now; .hot: how hot the worked iron is; .fire: the hearth's place and size
//   flames(ctx, ...), sparks(ctx, ...), shaft(ctx, ...)   what is in the air
import { KIND, PAINTS } from './paints.js';

const LIST = Object.values(PAINTS);
const f = (v) => Number(v).toFixed(4);
const v3 = (a) => 'vec3(' + a.map(f).join(', ') + ')';

const VERTEX = `
attribute vec3 aLight; attribute vec4 aOwn;
uniform vec4 uPaint[${LIST.length}]; uniform vec4 uKind[${LIST.length}];
varying vec3 vP; varying vec3 vN; varying vec2 vUv2; varying vec3 vLit; varying vec4 vPaint; varying vec4 vKind; varying vec2 vOwn; varying vec3 vO; varying vec3 vNo;
void main() {
  vO = position; vNo = normal;
  int id = int(aOwn.x + 0.5);
  vPaint = uPaint[id]; vKind = uKind[id]; vOwn = aOwn.yz; vLit = aLight; vUv2 = uv;
  vec4 w = modelMatrix * vec4(position, 1.0);
  vP = w.xyz; vN = mat3(modelMatrix) * normal;
  gl_Position = projectionMatrix * viewMatrix * w;
}`;

const FRAGMENT = `
uniform sampler2D uMap; uniform sampler2D uGrainA; uniform sampler2D uGrainB;
uniform vec3 uGlow; uniform vec3 uTint[3]; uniform vec3 uTop; uniform float uTime; uniform float uHot; uniform float uGround; uniform float uWet;
uniform vec4 uSource[SOURCES]; uniform vec4 uSourceOf[SOURCES]; uniform vec3 uAmb; uniform vec4 uFire; uniform vec4 uDoor; uniform vec4 uDoorUp; uniform vec4 uLou; uniform vec4 uExtra; uniform vec3 uExtraTint; uniform vec4 uCards;
varying vec3 vP; varying vec3 vN; varying vec2 vUv2; varying vec3 vLit; varying vec4 vPaint; varying vec4 vKind; varying vec2 vOwn; varying vec3 vO; varying vec3 vNo;
const vec3 LO = LOW; const vec3 HI = HIGH;
const vec2 OUT = OUTWARD; const vec2 ALONG = SIDEWAYS;                 // out of the door, and along the front: a spot is so far out, and at so much along it

float hash(vec2 p) { vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float noise(vec2 p) { vec2 i = floor(p); vec2 g = fract(p); g = g * g * (3.0 - 2.0 * g); return mix(mix(hash(i), hash(i + vec2(1, 0)), g.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), g.x), g.y); }
float fbm(vec2 p) { return 0.5 * noise(p) + 0.27 * noise(p * 2.13 + 7.1) + 0.15 * noise(p * 4.31 + 3.7) + 0.08 * noise(p * 8.9 + 1.3); }

// What of the room is seen from a spot along a way: its own light, not a picture of it. soft: how rough the thing is that shows it.
vec3 seen(vec3 p, vec3 r, float soft) {
  vec3 t3 = max((LO - p) / r, (HI - p) / r);
  float t = min(t3.x, min(t3.y, t3.z));
  vec3 q = p + r * t;
  float e = 0.06 + soft * 1.7;
  vec3 c = uAmb * mix(1.0, 0.35, smoothstep(1.0, 5.0, q.y)) * (q.y < 0.02 ? 0.7 : 1.0);
  float near = distance(q, uFire.xyz);
  c += uTint[0] * uGlow.x * 0.16 / (0.6 + near * near * 0.28);
  float way_ = dot(r.xz, OUT);
  if (way_ > 0.0) {                                                   // the door, and what is out there
    float s = (uDoor.x - dot(p.xz, OUT)) / way_; vec3 d = p + r * s;
    float in_ = smoothstep(uDoor.w + e, uDoor.w - e, abs(dot(d.xz, ALONG) - uDoor.y)) * smoothstep(uDoor.z + e, uDoor.z - e, d.y);
    c += mix(uDoorUp.rgb, uDoorUp.rgb * vec3(0.55, 0.5, 0.45), smoothstep(1.4, 0.4, d.y)) * in_ * uGlow.z;
  }
  vec3 to = uLou.xyz - p; float a = dot(normalize(to), r);
  c += uTint[1] * uGlow.y * uLou.w * smoothstep(1.0 - 0.02 - soft * 0.25, 1.0 - 0.004 - soft * 0.03, a);
  if (HEARTH && r.x > 0.0) {                                          // the fire in its hearth, which is an east wall's
    float s = (uFire.x - 0.55 - p.x) / r.x; vec3 d = p + r * s;
    float in_ = smoothstep(uFire.w + e, uFire.w - e, abs(d.z - uFire.z)) * smoothstep(0.62 + e, 0.62 - e, abs(d.y - uFire.y - 0.18));
    c += uTint[0] * uGlow.x * in_ * (s > 0.0 ? 2.1 : 0.0) * (0.65 + 0.5 * noise(d.zy * 5.0 + vec2(0.0, -uTime * 2.0)));
  }
  for (int i = 1; i < SOURCES; i++) {
    vec3 l = uSource[i].xyz - p; float d = length(l);
    float b = dot(l / d, r); float w = 0.0006 + 0.03 * uSource[i].w * uSource[i].w / (d * d) + soft * soft * 0.35;
    c += uSourceOf[i].rgb * uSourceOf[i].w * smoothstep(1.0 - w, 1.0 - w * 0.25, b) / (1.0 + 60.0 * soft * soft);
  }
  return c;
}
/* PICTURES */
float ggx(float nh, float a) { float a2 = a * a; float d = nh * nh * (a2 - 1.0) + 1.0; return a2 / (3.1416 * d * d); }

void main() {
  vec3 n0 = normalize(vN); vec3 way = normalize(vP - cameraPosition);
  if (dot(n0, way) > 0.0 && !gl_FrontFacing) n0 = -n0;
  float edge = smoothstep(0.985, 0.90, length(vN)) * (1.0 - smoothstep(0.0010, 0.0040, length(fwidth(vP))));    // the middle of a bevel: where two faces' corners pull apart
  bool toned = vOwn.y > 1.5; bool mapped = vOwn.y > 0.5 && !toned;       // toned: sculpted, its number is a place on its colours, corner by corner
  vec3 p = vec3(vP.x, vP.y - uGround, vP.z);
  vec3 an = abs(n0);
  vec3 ao = abs(vNo); bool laid = vUv2.x + vUv2.y > 0.0;                // a mottled paint has no place of its own on the piece: it goes by the piece's axes
  vec2 s = mapped ? (an.y > 0.6 ? p.xz : an.x > an.z ? p.zy : p.xy) : laid ? vUv2 : (ao.y > ao.x && ao.y > ao.z ? vO.xz : ao.x > ao.z ? vO.zy : vO.xy) + 3.0;
  float px = length(fwidth(s)) + 1e-5;
  float seed = toned ? 0.37 : vOwn.x; float tone_ = vOwn.x;
  vec3 L3 = mapped ? vec3(texture2D(uMap, vec2(vUv2.x, (vUv2.y + 2.0) / 3.0)).r, texture2D(uMap, vec2(vUv2.x, (vUv2.y + 1.0) / 3.0)).r, texture2D(uMap, vec2(vUv2.x, vUv2.y / 3.0)).r) : vLit;
  L3 = pow(L3, vec3(2.0 + DEEPER)) * uTop;                             // a little steeper than it was baked: what is near a light is plainly lit by it, and a corner is a corner
  vec3 col = vPaint.rgb; float rough = vPaint.a; float metal = vKind.y; float lit = vKind.z; int kind = int(vKind.x + 0.5);
  float h = 0.0; float deep = 1.0; float coat = 0.0; vec3 give = vec3(0.0);
  vec3 ga = texture2D(uGrainA, s * 0.55 + seed * 3.0).rgb - 0.5; vec3 gb = texture2D(uGrainB, s * 0.7 + seed * 5.0).rgb - 0.5;
  float grime = fbm(s * 1.7 + seed * 9.0);
  col *= 0.86 + 0.30 * seed * (mapped ? 0.0 : 1.0) + (mapped ? 0.14 : 0.0);
  float soot = HEARTH ? smoothstep(4.2, 0.6, distance(p, vec3(uFire.x + 0.6, 2.6, uFire.z))) : 0.0;
  if (kind == ${KIND.brick}) {
    vec2 b = s / vec2(0.285, 0.078); float row = floor(b.y); b.x += 0.5 * mod(row, 2.0) + 0.13 * hash(vec2(row, 3.0)); vec2 id = vec2(floor(b.x), row); vec2 c = fract(b);
    float jx = min(c.x, 1.0 - c.x) * 0.285; float jy = min(c.y, 1.0 - c.y) * 0.078; float jw = 0.006 + 0.005 * noise(s * 22.0);
    float j = smoothstep(jw - 0.003 - px, jw + 0.004 + px, min(jx, jy));
    float tone = hash(id + seed * 17.0);
    vec3 br = col * (0.62 + 0.62 * tone) * mix(vec3(1.0), vec3(1.10, 0.82, 0.70), hash(id + 5.0)) * (1.0 + 1.1 * ga.r);
    col = mix(vec3(0.50, 0.44, 0.36) * (0.8 + 0.5 * ga.r), br, j);
    h = 0.006 * j + 0.004 * ga.r + 0.002 * tone; deep = mix(0.72, 1.0, j); rough = mix(1.0, rough, j);
  } else if (kind == ${KIND.plaster}) {
    float low = p.y;
    float gone = fbm(s * 0.62 + 11.0) + 0.24 * smoothstep(1.1, 0.0, low) + 0.012 * (ga.g + gb.b) + 0.05 * smoothstep(0.35, 0.0, low);
    float off = smoothstep(0.655, 0.665 + px, gone); float lip = smoothstep(0.60, 0.655, gone) * (1.0 - off);
    vec2 b = s / vec2(0.30, 0.085); float row = floor(b.y); b.x += 0.5 * mod(row, 2.0) + 0.1 * hash(vec2(row, 1.0)); vec2 c = fract(b);
    float j = smoothstep(0.002, 0.010 + px, min(min(c.x, 1.0 - c.x) * 0.30, min(c.y, 1.0 - c.y) * 0.085));
    vec3 br = mix(vec3(0.40, 0.34, 0.27), DADO_BRICK * (0.6 + 0.6 * hash(vec2(floor(b.x), row))), j) * (1.0 + ga.r);
    float dado = smoothstep(1.262, 1.258, low + 0.004 * noise(s * 9.0)); float band = smoothstep(1.30, 1.296, low) * (1.0 - dado);
    vec3 pl = col * (0.90 + 0.22 * grime);
    pl = mix(pl, DADO * (0.72 + 0.5 * grime), dado * (0.93 - 0.55 * smoothstep(0.45, 0.72, fbm(s * 2.3 + 4.0)))); pl = mix(pl, BAND, band * 0.8);
    pl *= 1.0 + 0.55 * ga.g + 0.35 * gb.b;
    float drip = smoothstep(0.55, 0.85, noise(vec2(s.x * 7.0, s.y * 0.5))) * smoothstep(1.0, 3.8, low) * 0.35;
    pl *= 1.0 - drip * vec3(0.55, 0.62, 0.70);
    pl = mix(pl, pl * vec3(0.62, 0.55, 0.47), smoothstep(0.55, 0.0, low + 0.3 * grime));
    pl = mix(pl, vec3(0.055, 0.045, 0.040), 0.80 * soot * smoothstep(0.25, 0.8, grime + soot * 0.55));
    pl = mix(pl, col * vec3(1.18, 1.14, 1.08), 0.62 * smoothstep(0.643, 0.654, gone) * (1.0 - off));          // the broken edge, pale through its thickness
    br *= 1.0 - 0.62 * smoothstep(0.700, 0.664, gone) * off;             // and its shadow on the brick
    col = mix(pl, br, off); h = 0.010 * (1.0 - off) + 0.004 * lip + 0.004 * off * j + 0.004 * ga.g; deep = 1.0 - 0.45 * smoothstep(0.665, 0.69, gone) * (1.0 - smoothstep(0.69, 0.74, gone));
  } else if (kind == ${KIND.flag}) {
    vec2 fs = s + 0.05 * vec2(noise(s * 0.9 + 3.0), noise(s * 1.1 + 8.0));
    float row = floor(fs.y / 0.56); float high = 0.56; float at = fs.x / (0.72 + 0.34 * hash(vec2(row, 6.0))) + 3.0 * hash(vec2(row, 2.0)); vec2 id = vec2(floor(at), row); vec2 c = vec2(fract(at), fract(fs.y / 0.56)); float long_ = 0.72 + 0.34 * hash(vec2(row, 6.0));
    if (hash(id + 3.3) > 0.72) { float k = step(0.5, c.y); id.y += 0.5 * k; c.y = fract(c.y * 2.0); high = 0.28; }
    float wob = 0.010 * (noise(s * 7.0) - 0.5) + 0.004 * (noise(s * 31.0) - 0.5);
    float jx = min(c.x, 1.0 - c.x) * long_ + wob; float jy = min(c.y, 1.0 - c.y) * high + wob;
    float d = min(jx, jy); float j = smoothstep(0.002, 0.010 + px, d); float round_ = smoothstep(0.0, 0.05, d);
    float tone = hash(id * 1.7 + 0.5);
    float path = smoothstep(1.35, 0.2, abs(dot(s, ALONG) - uDoor.y) - 0.25 * noise(s * 0.8)) * smoothstep(7.08, 4.88, uDoor.x - dot(s, OUT));
    path = max(path, smoothstep(1.6, 0.7, distance(s, TRODDEN)));
    col *= (0.58 + 0.62 * tone) * mix(vec3(0.95, 0.98, 1.05), vec3(1.10, 0.95, 0.80), hash(id + 9.0)) * (1.0 + 0.9 * ga.r + 0.5 * gb.b);
    col = mix(col * vec3(0.60, 0.56, 0.52), col * 1.12, clamp(path + 0.35 * (grime - 0.4), 0.0, 1.0));
    float ashen = !HEARTH ? 0.0 : smoothstep(2.6, 0.2, distance(s, vec2(uFire.x - 0.9, uFire.z))) * smoothstep(0.35, 0.7, fbm(s * 3.1 + 2.0));
    col = mix(col, vec3(0.045, 0.040, 0.040), 0.72 * ashen);
    col = mix(vec3(0.105, 0.088, 0.070) * (0.6 + 0.8 * grime), col, j);
    float wet = smoothstep(1.35, 0.55, distance(s, TUB) + 0.55 * (fbm(s * 2.4) - 0.5)) * uWet;
    col *= 1.0 - 0.45 * wet; rough = mix(mix(0.86, 0.46, path), 0.10, wet * (0.55 + 0.45 * smoothstep(0.5, 0.35, noise(s * 3.0)))); rough = mix(1.0, rough, j); coat = 0.5 * path * j + wet;
    h = 0.012 * round_ * j + 0.003 * tone + (0.006 * ga.r + 0.004 * gb.b) * (1.0 - 0.7 * wet); deep = mix(0.72, 1.0, j);
  } else if (kind == ${KIND.stone}) {
    col *= (0.82 + 0.34 * grime) * (1.0 + 1.0 * ga.r + 0.5 * gb.b); h = 0.006 * ga.r + 0.004 * gb.b;
    col = mix(col, col * vec3(0.55, 0.48, 0.42), smoothstep(0.5, 0.8, grime)); col = mix(col, col * 1.35, edge * 0.8);
  } else if (kind == ${KIND.wood} || kind == ${KIND.boards}) {
    vec2 g = s;
    if (kind == ${KIND.boards}) { float b = floor(s.y / 0.21); float c = fract(s.y / 0.21); col *= 0.55 + 0.75 * hash(vec2(b, floor(s.x / 2.7 + hash(vec2(b, 1.0))))); float j = smoothstep(0.0, 0.05, min(c, 1.0 - c)); col *= mix(0.12, 1.0, j); h += 0.008 * j; g.x += 3.0 * hash(vec2(b, 7.0)); }
    float ring = noise(vec2(g.x * 0.7, g.y * 52.0 + 1.6 * noise(vec2(g.x * 0.9, g.y * 5.0))) + seed * 31.0);
    float fine = noise(vec2(g.x * 5.0, g.y * 140.0) + seed * 7.0) - 0.5; fine *= 1.0 - smoothstep(0.002, 0.012, px);
    float wd = texture2D(uGrainA, vec2(g.y * 1.9, g.x * 0.55) + seed * 2.0).b - 0.5;
    col *= 0.86 + 0.22 * ring + 0.26 * fine + 1.0 * wd;
    if (vPaint.a < 0.4) { fine *= 0.3; wd *= 0.35; }                     // rubbed and oiled till it shines
    float crack = vPaint.a < 0.4 ? 0.0 : smoothstep(0.80, 0.86, noise(vec2(g.x * 0.55, g.y * 26.0) + seed * 13.0)); col *= 1.0 - 0.72 * crack; h += 0.0022 * ring + 0.0010 * fine + 0.004 * wd - 0.003 * crack;
    col = mix(col, col * vec3(0.50, 0.44, 0.40), smoothstep(0.52, 0.80, grime) * 0.7);
    col = mix(col, col * 1.75 + 0.02, edge * (0.45 + 0.55 * noise(s * 9.0 + seed * 5.0))); rough = mix(rough + 0.12 * grime, rough * 0.62, edge); coat = 0.30;
    col = mix(col, vec3(0.03, 0.025, 0.022), 0.6 * soot * smoothstep(1.9, 3.4, p.y));
  } else if (kind == ${KIND.forged}) {
    float dent = noise(s * 34.0 + seed * 9.0) * 0.6 + noise(s * 71.0) * 0.4; h = (0.0007 * dent + 0.001 * gb.b) * (1.0 - smoothstep(0.0012, 0.005, px));
    float rust = smoothstep(0.52, 0.80, fbm(s * 5.0 + seed * 21.0)); col = mix(col, vec3(0.20, 0.085, 0.040), rust * 0.62 * (1.0 - edge)); metal *= 1.0 - 0.75 * rust; rough = mix(rough, 0.85, rust * 0.8) + 0.12 * (dent - 0.5);
    col = mix(col, vec3(0.62, 0.60, 0.58), edge * 0.85); metal = mix(metal, 0.95, edge); rough = mix(rough, 0.26, edge);
  } else if (kind == ${KIND.polished}) {
    float pat = smoothstep(0.50, 0.78, fbm(s * 4.2 + seed * 17.0)) * (1.0 - edge); col = mix(col * (0.85 + 0.3 * grime), PATINA, pat * 0.55); metal *= 1.0 - 0.7 * pat; rough = mix(rough + 0.08 * noise(s * 40.0), 0.72, pat * 0.8); col = mix(col, col * 1.35, edge);
  } else if (kind == ${KIND.clay}) {
    float turn_ = sin(s.y * 260.0 + 3.0 * noise(s * 6.0)) * (1.0 - smoothstep(0.002, 0.010, px)); col *= (0.80 + 0.36 * grime) * (1.0 + 0.9 * ga.r) * (1.0 + 0.03 * turn_); h = 0.0006 * turn_ + 0.004 * ga.r; col = mix(col, col * 1.3, edge * 0.7);
    col = mix(col, vec3(0.05), 0.55 * smoothstep(0.62, 0.85, fbm(s * 3.0 + seed * 40.0)));
  } else if (kind == ${KIND.coal}) {
    float g = noise(s * 38.0 + seed * 9.0); col *= 0.6 + 0.9 * g; h = 0.01 * g; rough = mix(0.35, 0.9, noise(s * 17.0)); coat = 0.4;
    if (rough < vPaint.a && vPaint.a > 0.9) { rough = 1.0; coat = 0.0; col *= mix(0.35, 1.25, smoothstep(0.35, 0.65, fbm(s * 7.0))); }      // ash: dull, and cinders in it
  } else if (kind == ${KIND.weave}) {
    vec2 w = s * 420.0; float th = (sin(w.x) * sin(w.y)) * (1.0 - smoothstep(0.0012, 0.005, px)); col *= (0.78 + 0.40 * grime) * (1.0 + 0.16 * th); h = 0.0006 * th + 0.002 * gb.b;
  } else if (kind == ${KIND.ember}) {
    float g = fbm(s * 11.0 + seed * 7.0 + vec2(0.0, uTime * 0.05)); float heat = clamp(0.35 + 0.65 * uGlow.x, 0.0, 1.8) * smoothstep(0.30, 0.66, g + 0.10 * sin(uTime * 1.7 + seed * 40.0 + s.x * 9.0));
    float crust = smoothstep(0.05, 0.34, abs(noise(s * 34.0 + seed * 11.0) - 0.5)) * (0.55 + 0.45 * noise(s * 90.0)); heat *= 1.0 - 0.82 * crust;     // it burns in its cracks, under a skin of ash
    give = mix(vec3(0.62, 0.045, 0.004), vec3(1.0, 0.36, 0.07), clamp(heat - 0.30, 0.0, 1.0)) * heat * lit; col = vec3(0.035); h = 0.012 * g;
  } else if (kind == ${KIND.hot}) {
    float heat = uHot * (0.75 + 0.35 * noise(s * 16.0)); give = mix(vec3(0.50, 0.02, 0.0), mix(vec3(1.0, 0.30, 0.04), vec3(1.0, 0.62, 0.24), clamp(heat - 0.75, 0.0, 1.0) * 2.0), clamp(heat * 1.2, 0.0, 1.0)) * heat * lit; col = vec3(0.09, 0.085, 0.085); metal = 0.6; h = 0.002 * noise(s * 40.0);
  } else if (kind == ${KIND.glass}) { coat = 1.0; col *= 0.35; give = vPaint.rgb * lit;
  } else if (kind == ${KIND.water}) { coat = 1.0; h = 0.0022 * (noise(s * 9.0 + uTime * 0.5) + noise(s * 14.0 - uTime * 0.4)); give = vPaint.rgb * lit;
  } else if (kind == ${KIND.scale}) {
    vec2 b = s * vec2(34.0, 26.0) + 0.42 * vec2(noise(s * 11.0), noise(s * 11.0 + 9.0)); b.x += 0.5 * mod(floor(b.y), 2.0); vec2 c = fract(b) - vec2(0.5, 0.0); float r = length(c * vec2(1.0, 0.85)); float sc = smoothstep(0.62, 0.35, r) * (1.0 - smoothstep(0.008, 0.03, px));
    vec3 hide = mix(col * 0.42, col, smoothstep(0.0, 0.40, tone_)); hide = mix(hide, vec3(0.78, 0.46, 0.17), smoothstep(0.45, 0.95, tone_)); col = mix(hide * 0.40, hide * (0.75 + 0.65 * hash(floor(b) + 3.0)), sc); h = 0.004 * sc; coat = 0.5;
  } else if (kind == ${KIND.skin}) {                                  // a wing: veined, and the fire comes through it
    float vein = 1.0 - smoothstep(0.0, 0.045 + px, abs(fbm(s * 2.6 + 4.0) - 0.5)); vein = max(vein, 0.7 * (1.0 - smoothstep(0.0, 0.05 + px, abs(noise(s * 13.0) - 0.5))));
    col *= (0.62 + 0.55 * grime) * (1.0 + 0.7 * ga.r); col = mix(col, col * vec3(0.42, 0.30, 0.34), 0.75 * vein); h = 0.003 * vein + 0.004 * grime; coat = 0.35;
    vec3 tf = uFire.xyz - p; float fd = dot(tf, tf); give = col * uTint[0] * uGlow.x * abs(dot(n0, tf)) / sqrt(fd) * 0.38 / (0.5 + fd) * (1.0 - 0.6 * vein);
  /* KINDS */
  } else { if (toned) col = mix(col * 0.55, col * 1.7, tone_); col *= 0.80 + 0.40 * grime; col *= 1.0 + 0.6 * ga.r; h = 0.003 * ga.r + 0.002 * gb.b; col = mix(col, col * 1.45, edge * 0.7); give = vPaint.rgb * lit; coat = rough < 0.6 ? 0.35 : 0.0; }
  col = max(col, vec3(0.0)); rough = clamp(rough, 0.05, 1.0);

  // The relief bends the light by its slope on the screen.
  vec3 dx = dFdx(vP); vec3 dy = dFdy(vP); vec3 r1 = cross(dy, n0); vec3 r2 = cross(n0, dx); float det = dot(dx, r1);
  vec3 grad = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2); float fade = 1.0 - smoothstep(0.002, 0.012, px);
  vec3 n = normalize(abs(det) * n0 - grad * fade * RELIEF);

  float open_ = clamp((L3.x * uGlow.x + L3.y * uGlow.y + L3.z * uGlow.z) * 1.6 + 0.18, 0.0, 1.0);
  vec3 sum = uAmb * 0.35 * (0.6 + 0.4 * n.y) * open_; vec3 spec = vec3(0.0);
  vec3 f0 = mix(vec3(0.04), col, metal); float a = max(rough * rough, 0.012); float nv = max(dot(n, -way), 0.02);
  for (int i = 0; i < SOURCES; i++) {
    vec3 l = uSource[i].xyz - vP; float d2 = max(dot(l, l), 0.05); float d = sqrt(d2); l /= d;
    float ch = uSourceOf[i].w; vec3 hv = normalize(l - way); float wide = clamp(a + uSource[i].w / (3.0 * d), 0.0, 1.0);
    float gone = i == 0 ? L3.x * uGlow.x : i == 1 ? L3.y * uGlow.y : i == 2 ? L3.z * uGlow.z : 1.0 / d2;
    float nl = max(dot(n, l), 0.0);
    spec += uSourceOf[i].rgb * (i < 3 ? 1.0 : ch) * gone * nl * min(ggx(max(dot(n, hv), 0.0), wide) * (a * a) / (wide * wide), 14.0) * (f0 + (1.0 - f0) * pow(1.0 - max(dot(hv, -way), 0.0), 5.0)) * 0.9;
    if (i < 3) { float bend = (0.30 + max(dot(n, l), 0.0)) / (0.30 + max(dot(n0, l), 0.0)); vec3 e = uSourceOf[i].rgb * gone; sum += e * mix(1.0, bend, 0.85); }
    else sum += uSourceOf[i].rgb * ch * nl / d2;
  }
  vec3 to = uExtra.xyz - vP; float xd = max(dot(to, to), 0.02); sum += uExtraTint * uExtra.w * max(dot(n, normalize(to)) * 0.8 + 0.2, 0.0) / xd;
  vec3 rf = reflect(way, n); if (n0.y > 0.8) rf.y = abs(rf.y);
  float fr = pow(1.0 - nv, 5.0); vec3 show = (f0 + (max(vec3(1.0 - rough), f0) - f0) * fr) * (metal + (1.0 - metal) * coat);
  vec3 sky = dot(show, vec3(1.0)) > 0.004 ? seen(vec3(vP.x, vP.y - uGround, vP.z), normalize(rf + 1e-4), rough) : vec3(0.0);
  sum /= 1.0 + 0.20 * max(sum.r, max(sum.g, sum.b));                   // beside the fire a stone is bright, not blank
  if (kind == ${KIND.glass}) give *= 0.10 + 1.5 * pow(1.0 - nv, 2.2) + 0.5 * smoothstep(0.55, 0.75, fbm(s * 9.0));      // cut stone: dark through its middle, light at its edges
  vec3 outc = col * (1.0 - metal) * sum * deep + spec * deep + sky * show * deep * mix(open_, 1.0, 0.25) + give;
  gl_FragColor = vec4(outc * SHOWN, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export function lookOf({ THREE, rig }, { mode, plan, maps, set }) {
  const { out } = plan.door;
  const day = mode === 'day';
  const c = (css, k = 1) => { const v = rig.color(css, k); return new THREE.Vector3(v.r, v.g, v.b); };
  const G = set.ground;
  const uniforms = {
    uPaint: { value: LIST.map((p) => { const v = c(p[day ? 0 : 1]); return new THREE.Vector4(v.x, v.y, v.z, p[2]); }) },
    uKind: { value: LIST.map((p) => new THREE.Vector4(KIND[p[3]], p[4]?.metal ?? 0, p[4]?.lit ?? 0, 0)) },
    uMap: { value: null }, uGrainA: { value: maps[0] }, uGrainB: { value: maps[1] },
    uGlow: { value: new THREE.Vector3(1, 1, 1) }, uTint: { value: set.tint.map(([css, k]) => c(css, k)) }, uTop: { value: new THREE.Vector3(1, 1, 1) },
    uTime: { value: 0 }, uHot: { value: 0.85 }, uGround: { value: G }, uWet: { value: 1 },
    uSource: { value: set.sources.map((s) => new THREE.Vector4(s.at[0], s.at[1] + G, s.at[2], s.size)) },
    uSourceOf: { value: set.sources.map((s) => { const v = c(...s.tint); return new THREE.Vector4(v.x, v.y, v.z, s.strength ?? 1); }) },
    uAmb: { value: c(...set.ambient) }, uFire: { value: new THREE.Vector4(set.fire[0], set.fire[1], set.fire[2], set.fire[3]) },
    uCards: { value: new THREE.Vector4(0, 0, 0, 0) },
    uDoor: { value: new THREE.Vector4(out[0] ? out[0] * plan.room.x[out[0] < 0 ? 0 : 1] : out[1] * plan.room.z[out[1] < 0 ? 0 : 1], plan.door.mid, plan.door.h - 0.35, plan.door.w / 2) }, uDoorUp: { value: (() => { const v = c(...set.outside); return new THREE.Vector4(v.x, v.y, v.z, 1); })() },
    uLou: { value: new THREE.Vector4(...set.louvre) }, uExtra: { value: new THREE.Vector4(0, 0, 0, 0) }, uExtraTint: { value: c(...(set.extra ?? ['#ff9a48'])) },
  };
  const fill = { SOURCES: set.sources.length, LOW: v3([plan.room.x[0], 0, plan.room.z[0]]), HIGH: v3([plan.room.x[1], set.lid ?? plan.room.top - 1.2, plan.room.z[1]]), OUTWARD: 'vec2(' + out.map(f).join(', ') + ')', SIDEWAYS: 'vec2(' + [Math.abs(out[1]), Math.abs(out[0])].map(f).join(', ') + ')', HEARTH: String(set.fire[3] > 0), ...Object.fromEntries(Object.entries(set.pictures?.inks ?? {}).map(([k, css]) => [k, v3(c(css).toArray())])), ...set.pictures?.words, TRODDEN: 'vec2(' + (set.trodden ?? [32, 43.6]).map(f).join(', ') + ')', DADO_BRICK: v3(c(day ? '#9a5638' : '#7a4a48').toArray()), DADO: v3(c(...set.dado).toArray()), BAND: v3(c(...set.band).toArray()), PATINA: v3(c(day ? '#4f7560' : '#3f7c78').toArray()), TUB: 'vec2(' + f(set.tub[0]) + ', ' + f(set.tub[1]) + ')', RELIEF: f(1.0), SHOWN: f(set.shown ?? 1), DEEPER: f(set.deeper ?? 0.35) };
  const m = new THREE.ShaderMaterial({ uniforms, vertexShader: VERTEX, fragmentShader: Object.entries(fill).reduce((t, [k, v]) => t.replaceAll(new RegExp('\\b' + k + '\\b', 'g'), String(v)), FRAGMENT.replace('/* PICTURES */', () => set.pictures?.head ?? '').replace('/* KINDS */', () => set.pictures?.kinds ?? '')) });
  m.name = 'interior';
  // What came in its file: the light map, and how bright each of its three is where it is brightest.
  const lit = ({ map, top }) => { uniforms.uMap.value = map; uniforms.uTop.value.set(...top.map((v, i) => v * set.gain[i])); };
  return { material: m, uniforms, lit };
}
