// The great dragon that has the Workshop's roof after hours: how it moves, and what its hide and its wings are drawn with. index.js hands it the
// model (the night file's group 'sky'), and calls update() with the rest of the town.
//
// Its shape is sculpted by world-models/town/polish/temple.py (great_dragon()), over the lines in SHAPE below, which that script reads out of this
// file: the spine from the head to the tail's tip, the legs and the wings' arms from the body out, a wing's four fingers from its wrist, its two great horns (these in the head's own frame and size: to its left, up,
// along the snout), one of them broken long ago. [x, y, z, how thick], in the room's metres. Here they say which bone a corner of the model goes with, and where on the beast it is: the rows of its scales are
// counted along these lines, so they are as large as what they lie on is thick, and nothing of that is downloaded.
//
// It breathes, turns its head some way after a visitor, shifts its wings now and then, and smokes when it breathes out. All of that comes out of the
// time that has passed frame by frame, so it holds still when the page sleeps, and goes on from there; under reduced motion it does not move at all.
//
// makeDrakes() below lays out its three young, asleep on the aqueduct (flyers.js asks for them): the same hide and the same skin, in colours of their own.

/* SHAPE */
export const SHAPE = {
  "spine": [[3.3, 30.2, 29.7, 0.56], [2.15, 29.75, 29.55, 0.62], [1.5, 28.5, 29.6, 0.68], [2.0, 27.1, 29.9, 0.78], [3.0, 25.7, 30.2, 0.92], [2.9, 24.2, 30.3, 1.12], [2.0, 22.95, 29.9, 1.40], [0.8, 21.9, 29.0, 1.66], [-0.8, 21.4, 26.9, 1.42], [-2.4, 20.9, 24.8, 1.46], [-4.0, 20.3, 23.2, 1.16], [-5.9, 19.6, 22.7, 0.90], [-8.2, 19.0, 23.5, 0.69], [-10.4, 18.7, 25.2, 0.51], [-12.3, 18.9, 27.0, 0.37], [-13.8, 19.9, 28.4, 0.25], [-14.4, 21.3, 29.0, 0.17], [-14.2, 22.6, 29.2, 0.10]],
  "chest": 7,
  "head": { "at": [3.3, 30.2, 29.7], "to": [0.93, -0.24, 0.30], "size": 1.12 },
  "horns": {
    "R": [[-0.27, 0.40, -0.02, 0.225], [-0.46, 0.78, -0.42, 0.212], [-0.70, 1.02, -0.92, 0.190], [-0.86, 1.16, -1.34, 0.174]],
    "L": [[0.27, 0.40, -0.02, 0.225], [0.40, 0.98, -0.34, 0.212], [0.50, 1.62, -0.80, 0.188], [0.54, 2.20, -1.42, 0.156], [0.50, 2.82, -2.02, 0.108], [0.34, 3.62, -2.24, 0.014]]
  },
  "legs": {
    "fore.R": [[-0.4, 21.6, 29.4, 0.90], [-1.2, 19.6, 28.9, 0.58], [-0.4, 18.2, 30.3, 0.37], [-0.05, 17.76, 30.85, 0.36]],
    "fore.L": [[1.9, 21.4, 28.6, 0.88], [2.85, 19.2, 28.4, 0.57], [3.05, 17.2, 30.1, 0.36], [3.2, 16.56, 30.85, 0.36]],
    "hind.R": [[-3.2, 20.7, 25.3, 1.24], [-4.5, 18.6, 27.1, 0.80], [-4.8, 17.1, 25.3, 0.42], [-4.7, 16.0, 26.3, 0.38]],
    "hind.L": [[-1.4, 20.6, 24.2, 1.20], [0.3, 19.2, 25.9, 0.78], [0.45, 18.2, 24.3, 0.42], [0.3, 17.5, 25.4, 0.38]]
  },
  "wings": {
    "R": { "arm": [[0.0, 22.8, 28.8, 0.66], [-3.6, 25.6, 28.7, 0.44], [-7.4, 29.2, 28.2, 0.32]], "root": [-3.0, 21.3, 25.4],
      "tips": [[-12.9, 31.7, 27.2], [-14.6, 27.9, 26.8], [-12.2, 23.9, 26.6], [-7.6, 21.9, 26.2]] },
    "L": { "arm": [[1.4, 22.7, 27.9, 0.66], [5.2, 25.2, 26.6, 0.44], [9.2, 28.5, 25.2, 0.32]], "root": [-1.5, 21.3, 24.3],
      "tips": [[14.6, 31.1, 23.6], [16.4, 27.3, 23.0], [14.0, 23.3, 23.0], [8.8, 21.4, 23.4]] }
  }
};
/* SHAPE ends */

// Its young kin, asleep on the aqueduct's rim: one of them, curled, in a frame of its own: x along the rim, y up from the stone, z out over the edge toward the
// town. world-models/town/roost.py sculpts it over these lines. at: where the model lies in the east's file, x, y, z, its turn and its size; roosts: where along the rim each lies, how large, and -1 for one that lies the other way round.
/* DRAKE */
export const DRAKE = {
  "at": [56.08, 10.62, 74.4, 270, 1.35],
  "roosts": [[74.4, 1.35, 1], [71.0, 1.18, -1], [79.6, 1.45, 1]],
  "spine": [[0.30, 0.300, -0.17, 0.110], [0.60, 0.350, -0.24, 0.128], [0.90, 0.400, -0.50, 0.165], [0.92, 0.420, -0.90, 0.270], [0.45, 0.450, -1.16, 0.345], [-0.22, 0.420, -1.12, 0.335], [-0.76, 0.330, -0.84, 0.225], [-1.02, 0.215, -0.46, 0.140], [-0.84, 0.125, -0.10, 0.105], [-0.42, 0.085, 0.045, 0.082], [-0.10, -0.03, 0.150, 0.066], [0.02, -0.38, 0.150, 0.052], [-0.10, -0.74, 0.150, 0.038], [0.06, -1.04, 0.165, 0.022], [0.20, -1.12, 0.175, 0.012]],
  "chest": 3,
  "head": { "at": [0.30, 0.300, -0.17], "to": [-0.93, -0.13, 0.36], "size": 0.215 },
  "legs": {
    "fore.L": [[0.92, 0.38, -0.72, 0.185], [1.10, 0.20, -0.40, 0.120], [0.78, 0.10, -0.12, 0.082], [0.58, 0.06, 0.02, 0.078]],
    "hind.L": [[-0.48, 0.40, -0.86, 0.270], [-0.62, 0.32, -0.42, 0.165], [-0.42, 0.13, -0.36, 0.090], [-0.24, 0.07, -0.20, 0.078]]
  },
  "wings": {
    "L": { "arm": [[0.76, 0.66, -0.86, 0.120], [0.10, 0.70, -0.66, 0.080], [0.66, 0.98, -0.60, 0.060]], "root": [-0.52, 0.64, -0.92],
      "tips": [[-0.98, 0.84, -0.66], [-1.16, 0.60, -0.54], [-0.92, 0.36, -0.46]] },
    "R": { "arm": [[0.94, 0.66, -1.14, 0.120], [0.30, 0.74, -1.44, 0.080], [0.82, 1.06, -1.44, 0.060]], "root": [-0.40, 0.66, -1.28],
      "tips": [[-0.80, 0.98, -1.50], [-1.02, 0.74, -1.56], [-0.86, 0.50, -1.60]] }
  }
};
/* DRAKE ends */

const STEP = 6;                                                       // spots between two points of a line (sculpt.py curve())
const ROUND = 14;                                                     // scales round the body, of whatever thickness it is there
const ROW = 0.36;                                                     // a row's height, of that thickness
const PANELS = [96, 96, 96, 112, 48, 48];                             // triangles in each piece of a wing's skin, in the order temple.py wing() lays them: three between the fingers, the last finger to the flank, along the flank, before the elbow
const CYCLE = 7.4;                                                    // seconds a breath takes
const OUT = 0.52;                                                     // and how far into it the breath goes out
const PUFFS = 26;
const TURN = 0.34;                                                    // how far its head turns after a visitor, radians
const ramp = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// A line through points as the sculptor's (temple.py Line): places, thickness, which way its back is.
function lineOf(V3, pts, start, back, round = ROUND) {
  const at = (i, k) => (i < 0 ? 2 * pts[0][k] - pts[1][k] : i >= pts.length ? 2 * pts.at(-1)[k] - pts.at(-2)[k] : pts[i][k]);
  const rows = [];
  for (let i = 0; i < pts.length - 1; i += 1) for (let j = 0; j < STEP; j += 1) {
    const t = j / STEP;
    rows.push([0, 1, 2, 3].map((k) => { const [a, b, c, d] = [-1, 0, 1, 2].map((o) => at(i + o, k)); return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); }));
  }
  rows.push(pts.at(-1).slice(0, 4));
  const P = rows.map((r) => new V3(r[0], r[1], r[2]));
  const n = P.length;
  const T = P.map((_, i) => new V3().subVectors(P[Math.min(n - 1, i + 1)], P[Math.max(0, i - 1)]).normalize());
  const B = [];
  const first = new V3(...back).addScaledVector(T[start * STEP], -new V3(...back).dot(T[start * STEP])).normalize();
  for (const way of [1, -1]) {
    const b = first.clone();
    for (let i = start * STEP; i >= 0 && i < n; i += way) B[i] = b.addScaledVector(T[i], -b.dot(T[i])).normalize().clone();
  }
  const S = B.map((b, i) => new V3().crossVectors(b, T[i]));
  const r = rows.map((q) => Math.max(q[3], 0.03));
  const row = [0];
  for (let i = 1; i < n; i += 1) row[i] = row[i - 1] + P[i].distanceTo(P[i - 1]) / (((ROW * ROUND) / round) * 0.5 * (r[i] + r[i - 1]));
  const ab = new V3();
  const q = new V3();
  return (v) => {                                                     // { u: in points along it, off: in thicknesses, turn: from its back round, row }
    let best = Infinity;
    const out = { u: 0, off: 0, turn: 0, row: 0, round };
    for (let i = 0; i < n - 1; i += 1) {
      ab.subVectors(P[i + 1], P[i]);
      q.subVectors(v, P[i]);
      const t = Math.min(1, Math.max(0, q.dot(ab) / ab.lengthSq()));
      const d = q.addScaledVector(ab, -t).length();
      if (d >= best) continue;
      best = d;
      out.u = (i + t) / STEP;
      out.off = d / (r[i] + (r[i + 1] - r[i]) * t);
      out.turn = Math.atan2(q.dot(S[i]), q.dot(B[i]));
      out.row = row[i] + (row[i + 1] - row[i]) * t;
    }
    return out;
  };
}

const NOISE = `
float dgH(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float dgN(vec3 p) { vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(dgH(i), dgH(i + vec3(1, 0, 0)), f.x), mix(dgH(i + vec3(0, 1, 0)), dgH(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(dgH(i + vec3(0, 0, 1)), dgH(i + vec3(1, 0, 1)), f.x), mix(dgH(i + vec3(0, 1, 1)), dgH(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
`;
// What lights it, up there over the lamps: the moon, the aurora all round, the oculus's column behind it, and the piazza's lamps from below.
const LIGHT = `
uniform vec3 dgMoon; uniform vec3 dgMoonC; uniform vec3 dgSkyC; uniform vec3 dgTealC; uniform vec3 dgBeamC; uniform vec3 dgLampC;
vec3 dgBeamWay(vec3 p) { return normalize(vec3(-p.x, 2.0, -p.z)); }
float dgBeamAt(vec3 p) { float d = length(p.xz); return 26.0 * 26.0 / (d * d + 60.0); }
vec3 dgLight(vec3 p, vec3 n, float open_) {
  vec3 sum = dgMoonC * max(dot(n, dgMoon), 0.0);
  sum += mix(dgSkyC, dgTealC, 0.5 + 0.5 * n.x) * (0.34 + 0.66 * smoothstep(-0.7, 0.9, n.y)) * open_;
  sum += dgBeamC * dgBeamAt(p) * max(dot(n, dgBeamWay(p)) * 0.85 + 0.15, 0.0);
  sum += dgLampC * max(dot(n, normalize(vec3(0.10, -0.78, 0.62))) * 0.8 + 0.2, 0.0) * smoothstep(34.0, 17.0, p.y) * (0.4 + 0.6 * open_);
  return sum;
}
`;
const TURNED = `
attribute vec4 bone; attribute vec4 share; attribute float lung;
uniform mat4 dgBones[BONES]; uniform float dgBreath; uniform float dgGrain;
mat4 dgSkin() { return dgBones[int(bone.x + 0.5)] * share.x + dgBones[int(bone.y + 0.5)] * share.y + dgBones[int(bone.z + 0.5)] * share.z + dgBones[int(bone.w + 0.5)] * share.w; }
`;
const HIDE_V = TURNED + `
attribute vec4 mark; attribute vec2 shade;
varying vec3 vP; varying vec3 vN; varying vec4 vMark; varying vec2 vShade; varying vec3 vRest;
void main() {
  mat4 m = dgSkin();
  vP = (m * vec4(position + normal * lung * dgBreath, 1.0)).xyz;
  vN = mat3(m) * normal; vMark = mark; vShade = shade; vRest = position * dgGrain;
  gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.0);
}`;
const HIDE_F = NOISE + LIGHT + `
varying vec3 vP; varying vec3 vN; varying vec4 vMark; varying vec2 vShade; varying vec3 vRest;
uniform vec3 dgRed; uniform vec3 dgDeep; uniform vec3 dgFlank; uniform vec3 dgGold; uniform vec3 dgHorn; uniform vec3 dgDark; uniform vec3 dgEye; uniform float dgLid; uniform float dgGone;
#ifdef OLD
uniform vec3 dgHeadO; uniform vec3 dgHeadX; uniform vec3 dgHeadY; uniform vec3 dgHeadZ; uniform vec3 dgWorn; uniform vec3 dgBite;
// Small round scales thrown close together: (height, how deep between two, one number each).
vec3 dgBeads(vec2 p) {
  vec2 i = floor(p); vec2 f = fract(p); float a = 9.0; float b = 9.0; vec2 who = i;
  for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec2 c = vec2(x, y); vec2 r = c + 0.5 + 0.36 * (vec2(dgH(vec3(i + c, 1.0)), dgH(vec3(i + c, 8.0))) * 2.0 - 1.0) - f; float d = dot(r, r); if (d < a) { b = a; a = d; who = i + c; } else b = min(b, d); }
  float gap = sqrt(b) - sqrt(a);
  return vec3(0.75 * smoothstep(0.0, 0.45, gap), 1.0 - smoothstep(0.02, 0.20, gap), dgH(vec3(who, 5.0)));
}
#endif
// Lapped scales, tips toward the tail: (height, how deep in the gap under the tip over it, one number a scale).
vec3 dgScales(vec2 p) {
  float r = floor(p.y); float y = fract(p.y);
  float c1 = p.x + 0.5 * mod(r, 2.0); float x1 = fract(c1) - 0.5;      // this row's
  float c0 = p.x + 0.5 * mod(r - 1.0, 2.0); float x0 = fract(c0) - 0.5; // the row before, whose tips lie over it
  float tip = 0.80 * (1.0 - pow(abs(x0) * 2.0, 1.9));
  bool over = y < tip;
  float along = over ? 1.0 + y : y; float x = over ? x0 : x1;
  float id = dgH(over ? vec3(floor(c0), r - 1.0, 3.0) : vec3(floor(c1), r, 3.0));
  float h = 0.62 * along - 1.1 * x * x + 0.22 * exp(-60.0 * x * x);     // it rises to its tip, falls to its sides, a keel down the middle
  float gap = over ? 0.0 : exp(-max(y - tip, 0.0) * 5.5);
  float rim = over ? smoothstep(0.26, 0.02, tip - y) : 0.0;
  return vec3(h, gap - rim, id);
}
void main() {
  if (dgGone > 0.0 && dgN(vP * 5.0) * 0.6 + dgN(vP * 13.0) * 0.4 < dgGone * 1.1) discard;      // a drake that leaves its roost goes into the mist, and comes out of it in the air
  float kind = floor(vMark.z + 0.5);
  vec3 n = normalize(vN); vec3 to = normalize(cameraPosition - vP);
  if (dot(n, to) < 0.0 && kind == 3.0) n = -n;
  vec3 paint; float gloss = 0.35; float rough = 26.0; float h = 0.0; float deep = 0.0; float raise = 0.0; vec3 glow = vec3(0.0);
  float mottle = dgN(vRest * 0.9) * 0.6 + dgN(vRest * 3.1) * 0.4;
  if (kind < 1.5) {
    vec2 p = vMark.xy; float px = max(fwidth(p.x), fwidth(p.y)); float near = (1.0 - smoothstep(0.16, 0.62, px));
    float side = vMark.w;                                             // 0 along the back, 1 under the belly
    if (kind < 0.5) {
      vec3 s = dgScales(p); h = s.x; deep = max(s.y, 0.0) * near; raise = max(-s.y, 0.0) * near;
      paint = mix(dgDeep, dgRed, smoothstep(0.05, 0.34, side + 0.22 * (mottle - 0.5)));
      paint = mix(paint, dgFlank, 0.75 * smoothstep(0.40, 0.74, side + 0.25 * (mottle - 0.5)));
      float bar = smoothstep(0.50, 0.68, dgN(vec3(p.y * 0.21, 3.0, 1.0)) + 0.22 * (mottle - 0.5));      // dark bars over its back, none two alike
      paint = mix(paint, dgDeep * 0.8, 0.80 * bar * smoothstep(0.52, 0.22, side));
      paint *= mix(1.0, 0.76 + 0.48 * s.z, near) * (0.70 + 0.56 * mottle);
#ifdef OLD
      // Its head: large lapped scales on the cheek go over into beads on the muzzle and round the eye; the skin lies in folds under the eye, behind the
      // nostril and over the bridge; and what has rubbed for a few hundred years is worn pale.
      vec3 hq = vRest - dgHeadO; hq = vec3(dot(hq, dgHeadX), dot(hq, dgHeadY), dot(hq, dgHeadZ)); float on = smoothstep(-0.25, 0.25, hq.z) * step(abs(hq.x), 1.2) * step(abs(hq.y), 1.1);
      if (on > 0.0) {
        vec3 e = vec3(abs(hq.x), hq.yz) - vec3(0.50, 0.25, 0.67); float de = length(e * vec3(0.8, 1.25, 0.85));
        vec3 no = vec3(abs(hq.x), hq.yz) - vec3(0.24, 0.15, 1.81); float dn = length(no);
        float nose = smoothstep(0.80, 1.45, hq.z + 0.5 * (mottle - 0.5)); float lid = smoothstep(0.46, 0.20, de);
        float small = on * max(nose, lid); vec3 b = dgBeads(p * mix(1.7, 2.6, nose));
        h = mix(h, b.x, small); deep = mix(deep, b.y * near, small); raise = mix(raise, 0.0, small); s.z = mix(s.z, b.z, small);
        float wob = 2.2 * dgN(hq * 5.0);
        float fold = sin(de * 40.0 + wob) * smoothstep(0.62, 0.30, de) * smoothstep(0.10, 0.17, de) * smoothstep(0.20, -0.10, e.y + 0.5 * e.z)      // bags under it and behind it
          + sin(dn * 34.0 + wob) * smoothstep(0.62, 0.30, dn) * smoothstep(0.14, 0.24, dn) * smoothstep(0.10, -0.10, no.z)
          + 0.8 * sin(hq.z * 30.0 + 2.0 * wob) * smoothstep(0.16, 0.30, hq.y) * smoothstep(0.96, 1.10, hq.z) * smoothstep(1.62, 1.44, hq.z);
        fold *= on; h += 0.45 * fold; float crease = smoothstep(0.35, 1.0, -fold); deep = max(deep, 0.75 * crease * near);
        paint = mix(paint, dgWorn * (0.55 + 0.75 * mottle), on * (0.16 + 0.44 * nose * smoothstep(0.30, 0.62, mottle + 0.25 * hq.y) + 0.34 * smoothstep(0.20, 0.52, hq.y) * smoothstep(0.35, 0.60, mottle)));
        paint = mix(paint, dgDeep * 0.55, on * max(0.80 * smoothstep(0.33, 0.17, de), 0.85 * smoothstep(0.17, 0.07, dn)));                          // the eye lies in a dark ring, the nostril is a hole
        paint = mix(paint, dgFlank * 0.7, 0.55 * on * smoothstep(-0.12, -0.26, hq.y) * smoothstep(0.7, 1.0, hq.z));
        float cut = abs(e.z * 0.55 + e.y - 0.02 + 0.03 * wob * 0.3 - 0.30); paint = mix(paint, dgWorn * 1.15, on * step(0.0, -hq.x) * smoothstep(0.045, 0.012, cut) * smoothstep(0.62, 0.40, length(e.yz - vec2(0.16, 0.26))));      // one old cut over the near brow
      }
#endif
      paint = mix(paint, dgFlank * 1.25, 0.50 * raise);
      paint *= 1.0 - 0.80 * deep;
    } else {
      float q = p.y * 0.62 + 0.55 * pow(abs(side - 1.0) * 3.4, 2.0) * 0.35; float y = fract(q);     // broad plates across, lapped toward the tail, their edges bowed
      h = 1.15 * y; deep = (1.0 - smoothstep(0.0, 0.20, y)) * near; raise = smoothstep(0.72, 0.96, y) * near;
      paint = dgGold * (0.80 + 0.36 * dgH(vec3(floor(q), 5.0, 1.0))) * (0.72 + 0.50 * mottle);
      paint = mix(paint, dgFlank, 0.45 * smoothstep(0.16, 0.30, abs(side - 1.0)));
      float fine = dgN(vec3(p.x * 9.0, p.y * 2.0, 4.0)); paint *= 0.80 + 0.40 * fine;                  // the grain of old horn, along each
      paint *= (1.0 - 0.80 * deep) * (1.0 + 0.35 * raise); h += 0.12 * fine;
      gloss = 0.40;
    }
    // the relief, by how its height changes over a pixel
    vec3 dx = dFdx(vP); vec3 dy = dFdy(vP); float size = 0.16 * near / max(length(dFdx(p)) + length(dFdy(p)), 1e-4) * (length(dx) + length(dy));
    float hx = clamp(dFdx(h), -0.5, 0.5) * size; float hy = clamp(dFdy(h), -0.5, 0.5) * size;
    vec3 r1 = cross(dy, n); vec3 r2 = cross(n, dx); float det = dot(dx, r1);
    n = normalize(abs(det) * n - sign(det) * (hx * r1 + hy * r2));
  } else if (kind < 2.5) {
    paint = dgHorn * (0.55 + 0.75 * mottle) * (0.80 + 0.35 * dgN(vRest * vec3(9.0, 14.0, 9.0))); gloss = 0.7; rough = 40.0;
#ifdef OLD
    if (vMark.w > 0.5) {                                              // a great horn: a ring for every winter, crowded at the root, dirt between them, polished toward the tip and split along
      float u = vMark.y; float ring = u * mix(5.2, 2.6, u / 5.0) + 0.35 * dgN(vRest * 2.2); float y = fract(ring); float px = fwidth(ring); float seen = 1.0 - smoothstep(0.25, 0.8, px);
      float groove = smoothstep(0.30, 0.0, y) * seen; float split = smoothstep(0.62, 0.70, dgN(vec3(vMark.x * 5.0, u * 0.7, 2.0))) * 0.6;
      vec3 bone = mix(dgHorn * vec3(0.46, 0.40, 0.36), dgHorn * vec3(1.04, 0.94, 0.78), smoothstep(0.2, 3.6, u + 1.6 * (mottle - 0.5)));
      paint = bone * (0.62 + 0.62 * mottle) * (0.80 + 0.34 * dgH(vec3(floor(ring), 2.0, 7.0))) * (1.0 - 0.62 * groove) * (1.0 - 0.45 * split);
      vec3 bh = vRest - dgBite; float bite = smoothstep(0.30, 0.16, length(bh) + 0.10 * dgN(vRest * 9.0)); paint = mix(paint, dgHorn * vec3(0.30, 0.20, 0.17) * (0.6 + 0.8 * dgN(vRest * vec3(4.0, 22.0, 4.0))), bite);      // where something bit it, down to the pith
      deep = 0.6 * groove; gloss = mix(0.25, 0.65, smoothstep(1.0, 4.0, u)); vec3 gx = dFdx(vP); vec3 gy = dFdy(vP); vec2 gu = vec2(dFdx(u), dFdy(u)); vec3 along = normalize(gx * gu.x + gy * gu.y + 1e-5); n = normalize(n + 0.55 * seen * (0.45 - y) * along);
    }
#endif
  } else if (kind < 3.5) {
    paint = mix(mix(dgDark, dgDeep, 0.35 + 0.5 * mottle), dgRed * (0.6 + 0.6 * mottle), vMark.w); gloss = 0.4;      // and the blade its tail ends in, of the hide's own red
#ifdef OLD
    if (vMark.w > 1.5) {                                              // the frill behind each cheek: skin on ribs, thin and worn toward its torn edge, light coming through it
      vec3 fq = vRest - dgHeadO; fq = vec3(abs(dot(fq, dgHeadX)), dot(fq, dgHeadY), dot(fq, dgHeadZ)) - vec3(0.38, -0.05, -0.10);
      float out_ = clamp(length(fq) / 1.25, 0.0, 1.0); float a = atan(fq.y, -fq.z) * 2.29 + 0.5; float rib = 1.0 - smoothstep(0.05, 0.13 + fwidth(a), abs(fract(a) - 0.5));
      float vein = smoothstep(0.55, 0.70, dgN(vec3(a * 5.0, out_ * 9.0, 2.0)));
      paint = mix(mix(dgRed * 0.8, dgFlank, out_), dgDeep * 0.7, max(0.85 * rib, max(0.35 * vein, 0.7 * smoothstep(0.30, 0.12, out_)))) * (0.6 + 0.8 * mottle);
      glow = vec3(1.0, 0.30, 0.10) * 0.10 * smoothstep(0.25, 0.8, out_) * (1.0 - 0.9 * rib) * (1.0 - 0.5 * vein);
    }
#endif
  } else { paint = dgDark; glow = dgEye * mix(0.02, 1.0, smoothstep(0.018, 0.034, abs(vMark.w)));
#ifdef OLD
    glow *= 1.0 + 3.0 * smoothstep(0.03, 0.12, fwidth(vMark.w));      // an ember that still shows across the square
#endif
    
#ifdef OLD
    if (vMark.y > dgLid || vMark.y < -0.98) {
#else
    if (abs(vMark.y) > dgLid) {
#endif
      paint = dgRed * (0.5 + 0.7 * mottle); glow = vec3(0.0); } }      // a slit for a pupil, and the lids over it
  float open_ = 0.30 + 0.70 * vShade.x * mix(0.45, 1.0, vShade.y);
  vec3 lit = dgLight(vP, n, open_) * mix(0.55, 1.0, vShade.x);
  vec3 col = paint * lit;
  float edge = pow(1.0 - max(dot(n, to), 0.0), 3.0);
  vec3 half1 = normalize(dgMoon + to); vec3 way = dgBeamWay(vP); vec3 half2 = normalize(way + to); vec3 half3 = normalize(normalize(vec3(0.10, -0.78, 0.62)) + to);
  float dry = (1.0 - 0.85 * deep) * open_ * (0.55 + 0.9 * dgN(vRest * 7.0));
  col += gloss * dry * (dgMoonC * pow(max(dot(n, half1), 0.0), rough) * 0.55 + dgBeamC * dgBeamAt(vP) * (pow(max(dot(n, half2), 0.0), rough) * 0.7 + 0.42 * edge * max(dot(n, way) + 0.45, 0.0)) + dgLampC * pow(max(dot(n, half3), 0.0), 18.0) * 0.5);
  col += edge * dry * mix(dgSkyC, dgTealC, 0.5 + 0.5 * n.x) * 0.20;
#ifdef OLD
  // It stands against the aurora: a rim of it along every upper edge. And the lamps and windows of the piazza reach its throat and its jaw.
  float up = smoothstep(-0.25, 0.55, n.y); vec3 sky = mix(vec3(0.62, 0.30, 0.95), vec3(0.16, 0.80, 0.78), smoothstep(-0.5, 0.6, dot(n.xz, normalize(vec2(0.8, -0.6)))));
  col += (0.30 + paint) * sky * pow(1.0 - max(dot(n, to), 0.0), 2.6) * up * dry * 0.60;
  float below = max(dot(n, normalize(vec3(0.16, -0.84, 0.52))) * 0.90 + 0.10, 0.0);
  col += paint * vec3(1.0, 0.52, 0.20) * below * below * 0.46 * open_ * (kind > 1.5 ? 0.5 : 1.0);
#endif
  gl_FragColor = vec4(col + glow, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const SKIN_V = TURNED + `
attribute vec3 place;
varying vec3 vP; varying vec3 vN; varying vec3 vPlace; varying vec3 vRest;
void main() { mat4 m = dgSkin(); vP = (m * vec4(position, 1.0)).xyz; vN = mat3(m) * normal; vPlace = place; vRest = position * dgGrain; gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.0); }`;
const SKIN_F = NOISE + LIGHT + `
// The lines between cells thrown at random: a net of vessels.
float dgNet(vec2 p, float wide) {
  vec2 i = floor(p); vec2 f = fract(p); vec2 near = vec2(0.0); float best = 9.0;
  for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec2 c = vec2(x, y); vec2 r = c + vec2(dgH(vec3(i + c, 1.0)), dgH(vec3(i + c, 8.0))) - f; float d = dot(r, r); if (d < best) { best = d; near = r; } }
  float edge = 9.0;
  for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec2 c = vec2(x, y); vec2 r = c + vec2(dgH(vec3(i + c, 1.0)), dgH(vec3(i + c, 8.0))) - f; vec2 o = r - near; if (dot(o, o) > 0.0001) edge = min(edge, dot(0.5 * (near + r), normalize(o))); }
  return 1.0 - smoothstep(wide * 0.4, wide * 1.5, edge);
}
varying vec3 vP; varying vec3 vN; varying vec3 vPlace; varying vec3 vRest;
uniform vec3 dgSkinC; uniform vec3 dgThrough; uniform vec3 dgDark;
uniform float dgGone;
void main() {
  if (dgGone > 0.0 && dgN(vP * 5.0) * 0.6 + dgN(vP * 13.0) * 0.4 < dgGone * 1.1) discard;
  vec3 n = normalize(vN); vec3 to = normalize(cameraPosition - vP); if (dot(n, to) < 0.0) n = -n;
  float t = vPlace.x; float v = vPlace.y; float px = length(fwidth(vRest));
  float mid = 4.0 * v * (1.0 - v);                                     // 0 at a finger, 1 half way between two
  if (vPlace.z > 2.5 && vPlace.z < 3.5 && v > 0.5) mid = 1.0 - (v - 0.5) * (v - 0.5);      // the last piece runs on into the one along the flank, with no finger between
  // veins: a stem down the middle of each piece, branches off it to the rim, a net between them
  vec2 on = vec2(v * (1.2 + 5.0 * t), t * 7.0); vec2 bent = on + 0.34 * vec2(dgN(vRest * 1.6), dgN(vRest * 1.6 + 9.0));
  float vein = max(0.66 * dgNet(bent * vec2(0.95, 0.70), 0.020 + px * 0.55), 0.42 * dgNet(bent * 2.9 + 3.0, 0.034 + px * 2.2) * (1.0 - smoothstep(0.06, 0.20, px)));      // cells within cells, wider toward the rim as the skin is
  float cord = vPlace.z > 2.5 && vPlace.z < 3.5 ? 1.0 : 0.45;          // short cords across it that draw it in when it folds, most by the arm
  vein = max(vein, cord * 0.60 * (1.0 - smoothstep(0.06, 0.16 + px, abs(fract(t * 13.0 + 1.2 * dgN(vRest * 0.7)) - 0.5))) * smoothstep(0.52, 0.70, dgN(vec3(v * 7.0, floor(t * 13.0 + 1.2 * dgN(vRest * 0.7)) * 3.7, 2.0))));
  float thick = max(1.0 - smoothstep(0.0, 0.30, mid), max(1.0 - smoothstep(0.02, 0.30, t), 0.85 * smoothstep(0.93, 1.0, t)));      // by a finger, by the wrist and along the free edge
  float thin = (1.0 - 0.82 * thick) * (1.0 - 0.62 * vein) * (0.78 + 0.44 * dgN(vRest * 0.55 + 7.0));
  // the column of light, where it stands behind the skin as this eye has it
  vec2 way = normalize(vP.xz - cameraPosition.xz); vec2 off = -vP.xz; float beyond = dot(off, way);
  float beam = beyond > 0.0 ? exp(-pow(abs(off.x * way.y - off.y * way.x) / 4.6, 2.0) * 1.2) : 0.0;
  vec3 through = dgThrough * (0.30 + 0.16 * smoothstep(20.0, 32.0, vP.y)) + mix(dgThrough, dgLampC, 0.55) * (1.05 * beam);      // red at its thickest, gold where the light is behind it
  // It hangs: pleats that run out from the wrist between two fingers and open toward the rim, and by the arm and along the flank long folds that sag from one side to the other.
  float loose = vPlace.z > 2.5 ? 1.0 : 0.0; float wob = dgN(vRest * 0.45) + 0.4 * dgN(vRest * 1.3);
  float pleat = 0.5 + 0.5 * cos(6.2832 * (v * mix(2.0, 3.0, loose) + 0.80 * wob)); float sag = 0.5 + 0.5 * cos(6.2832 * (t * 3.5 - 1.1 * v * (1.0 - v) * 4.0 + 0.7 * wob));
  float open_ = smoothstep(0.04, 0.22, t) * (1.0 - 0.55 * smoothstep(0.35, 1.0, t)) * smoothstep(0.02, 0.20, v) * smoothstep(0.98, 0.80, v);
  float hang = mix(pleat * open_, 0.45 * pleat * open_ + 0.55 * sag * smoothstep(0.02, 0.28, v) * smoothstep(0.98, 0.72, v) * (1.0 - 0.5 * t), loose);
  { vec3 dx = dFdx(vP); vec3 dy = dFdy(vP); float hx = clamp(dFdx(hang) * 1.1, -1.1 * length(dx), 1.1 * length(dx)); float hy = clamp(dFdy(hang) * 1.1, -1.1 * length(dy), 1.1 * length(dy));
    vec3 r1 = cross(dy, n); vec3 r2 = cross(n, dx); float det = dot(dx, r1); n = normalize(abs(det) * n - sign(det) * (hx * r1 + hy * r2)); }
  thin *= (1.0 - 0.74 * hang * hang) * (1.0 + 0.45 * open_ * (1.0 - hang));                                    // two or three deep in a fold: less comes through
  vec3 lit = dgLight(vP, n, 1.0) * (1.0 - 0.45 * (1.0 - hang) * open_) * (1.0 + 0.7 * hang * hang);
  vec3 col = mix(dgSkinC, dgDark, max(thick * 0.75, vein * 0.55)) * lit + through * thin;
  gl_FragColor = vec4(col, mix(0.97, 0.66, thin));
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
// Its breath in the cold: puffs that leave each nostril while it breathes out, slow, swell, and go with the town's one wind (material.js). Each is told apart by
// its corners' own numbers, and where it is comes of the time alone.
const SMOKE_V = `
attribute vec3 corner; attribute float each;
uniform vec3 dgNose[2]; uniform vec3 dgSnout; uniform float dgTime; varying vec2 vAt; varying float vAge; varying float vEach;
void main() {
  float k = floor(each / 2.0); float side = mod(each, 2.0);
  float born = ${(OUT * CYCLE).toFixed(3)} + (k + 0.5 * side) * ${((0.40 * CYCLE) / (PUFFS / 2)).toFixed(4)};
  float age = mod(dgTime - born, ${CYCLE.toFixed(2)}); float life = clamp(age / 6.4, 0.0, 1.0);
  vec3 at = side < 0.5 ? dgNose[0] : dgNose[1];
  at += dgSnout * 1.9 * (1.0 - exp(-1.3 * age)) + vec3(0.0, 0.10 * age + 0.085 * age * age, 0.0) + vec3(-0.6, 0.0, -0.8) * 0.13 * age * age;      // out along the snout, up, and back over its head with the wind
  at += 0.34 * life * vec3(sin(age * 1.9 + k * 0.55), 0.6 * cos(age * 1.9 + k * 0.55), sin(age * 1.4 + k * 0.4));
  vAt = corner.xy; vAge = life; vEach = each;
  vec4 p = viewMatrix * vec4(at, 1.0); p.xy += corner.xy * (0.15 + 1.40 * life);
  gl_Position = projectionMatrix * p;
}`;
const SMOKE_F = NOISE + `
varying vec2 vAt; varying float vAge; varying float vEach; uniform vec3 dgSmoke; uniform vec3 dgSpark;
void main() {
  float r = length(vAt); if (r > 1.0 || vAge <= 0.0 || vAge >= 1.0) discard;
  vec2 q = vAt * 1.4; float a = 1.6 * vAge + vEach; q = mat2(cos(a), -sin(a), sin(a), cos(a)) * q;
  float c = dgN(vec3(q * 1.5, vAge * 2.0 + vEach * 3.7)) * 0.62 + dgN(vec3(q * 3.6, vAge * 3.0 + vEach)) * 0.38;
  float body = smoothstep(1.0, 0.15, r + 0.7 * (c - 0.5)) * smoothstep(0.28, 0.66, c);
  float fade = smoothstep(0.0, 0.05, vAge) * pow(1.0 - vAge, 1.5);
  gl_FragColor = vec4(dgSmoke * (0.75 + 0.6 * c) + dgSpark * exp(-vAge * 26.0), body * fade * 0.85);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

// source: the model's group 'sky' (its matrices up to date). -> { group, update(t, dt, eye), dispose() }, or null when what is there is no such dragon.
// In steps (pace.js sliced()).
export function* makeDragon({ THREE, rig }, source) {
  const { Vector3: V3, Matrix4: M4 } = THREE;
  const parts = [];
  source.traverse((o) => { if (o.isMesh) parts.push(o); });
  const named = (o) => o.userData.paint ?? o.material.name;
  const sail = parts.find((o) => named(o) === 'stone-wing');
  if (!sail || !parts.some((o) => named(o) === 'stone-scale-red')) return null;

  const spine = lineOf(V3, SHAPE.spine, SHAPE.chest, [0, 1, 0]);
  const limbs = [...Object.values(SHAPE.legs).map((leg) => lineOf(V3, leg, 0, [0, 0.3, -1], 9)), ...['R', 'L'].map((s) => lineOf(V3, SHAPE.wings[s].arm, 0, [0, 1, 0], 8))];      // fewer round a limb, or its scales were a grain beside the flank's
  const arms = limbs.slice(4);
  const last = SHAPE.spine.length - 1;
  const point = SHAPE.spine.at(-1).slice(0, 3);
  const at = (p) => new V3(p[0], p[1], p[2]);
  const chest = at(SHAPE.spine[SHAPE.chest]);
  const snout = at(SHAPE.head.to).normalize();
  const left = new V3(0, 1, 0).cross(snout).normalize();
  const crown = new V3().crossVectors(snout, left);
  const head = at(SHAPE.head.at);
  const skull = lineOf(V3, [[2.4, 0.30], [1.6, 0.36], [0.9, 0.46], [-0.1, 0.60]].map(([z, r]) => [...head.clone().addScaledVector(snout, z).toArray(), r]), 0, crown.toArray(), 20);      // its scales run back from the snout, more of them round it than round the neck
  const inHead = ([x, y, z, r]) => [...head.clone().addScaledVector(left, x * SHAPE.head.size).addScaledVector(crown, y * SHAPE.head.size).addScaledVector(snout, z * SHAPE.head.size).toArray(), r * SHAPE.head.size];
  const horns = Object.values(SHAPE.horns).map((line) => lineOf(V3, line.map(inHead), 0, crown.toArray()));
  limbs.push(skull);

  // ---- its bones ----
  //
  // 0 stands still. 1 to 6 are the neck, from the chest up, the last of them the head's; 7 to 9 the tail; then each wing's arm and its hand.
  const NECK = [1, 2, 3, 4, 5, 6].map((k) => at(SHAPE.spine[SHAPE.chest - k]));
  const TAIL = [10, 12, 14].map((k) => at(SHAPE.spine[k]));
  const WINGS = ['R', 'L'].map((s) => SHAPE.wings[s].arm).map((a) => [at(a[0]), at(a[2])]);
  const bones = Array.from({ length: 22 }, () => new M4());             // and two a leg, above its knee and below, which the one on the roof keeps still
  const blend = (f, first, last) => {                                  // between two bones of a chain, f from 0, the still one, to last
    const k = Math.min(last, Math.max(0, f));
    const i = Math.min(last - 1, Math.floor(k));
    const w = ramp(0, 1, k - i);
    return [[i ? first + i - 1 : 0, 1 - w], [first + i, w]];
  };
  const local = new V3();
  function boneOf(v, name) {                                          // [[bone, how much]]
    const set = bodyBone(v, name);
    if (v.y > 22.4 || set[0][0] === 6 || set[0][0] > 9) return set;
    if (name === 'stone-horn') { const claw = Object.values(SHAPE.legs).findIndex((leg) => v.distanceTo(at(leg[3])) < 2); if (claw >= 0) return [[15 + 2 * claw, 1]]; }
    const [leg, own] = limbs.slice(0, 4).map((f, i) => [i, f(v)]).filter(([, f]) => f.u > 0.1).sort((a, b) => a[1].off - b[1].off)[0] ?? [];
    const k = own ? ramp(0.15, 0.95, own.u) * ramp(2.1, 1.4, own.off - 0.6 * own.u) * ramp(1.15, 1.65, spine(v).off) : 0;
    const low = own ? ramp(0.70, 1.35, own.u) : 0;
    return k ? [[14 + 2 * leg, k * (1 - low)], [15 + 2 * leg, k * low], ...set.map(([bone, w]) => [bone, w * (1 - k)])] : set;
  }
  function bodyBone(v, name) {
    local.subVectors(v, head);
    const [x, z] = [local.dot(left), local.dot(snout)];
    const horn = name === 'stone-horn' || name === 'lit-eye' || name === 'stone-membrane';
    const near = spine(v);
    if (local.length() < 5.4 && ((z > 0.1 && near.u < 0.7) || (horn && v.y > 28 && (name !== 'stone-membrane' || Math.abs(x) > 0.22)))) return [[6, 1]];
    const w = v.x > 0.6 ? 1 : 0;
    if (name === 'stone-membrane' && near.off * Math.max(0.1, SHAPE.spine[Math.round(near.u)][3]) > 2.8) return [[11 + 2 * w, 1]];
    if (name === 'stone-horn' && v.distanceTo(WINGS[w][1]) < 1.6) return [[11 + 2 * w, 1]];
    const arm = arms[w](v);
    const k = ramp(0.14, 0.75, arm.u) * ramp(3.2, 1.8, arm.off);
    if (k > 0) return [[10 + 2 * w, k], [0, 1 - k]];
    if (near.u < 14 && near.off * SHAPE.spine[Math.round(near.u)][3] > 3.2) return [[0, 1]];
    return near.u < SHAPE.chest ? blend(SHAPE.chest - 0.5 - near.u, 1, 6) : blend((near.u - 9) / 2, 7, 3);
  }

  // ---- the hide ----
  //
  // Each triangle is numbered along the limb it lies on, so a corner two limbs share is there twice.
  const out = { position: [], normal: [], bone: [], share: [], lung: [], mark: [], shade: [], index: [] };
  const put = (into, v, n, set) => {
    into.position.push(v.x, v.y, v.z);
    into.normal.push(n.x, n.y, n.z);
    const four = [...set, [0, 0], [0, 0], [0, 0]].slice(0, 4);
    into.bone.push(...four.map((q) => q[0]));
    into.share.push(...four.map((q) => q[1]));
    into.lung.push(0.13 * Math.exp(-v.distanceToSquared(chest) / 5.5));
  };
  const KINDS = { 'stone-scale-red': 0, 'stone-scale-gold': 1, 'stone-horn': 2, 'stone-membrane': 3, 'lit-eye': 4 };
  const mid = new V3();
  for (const o of parts) {
    const kind = KINDS[named(o)];
    if (o === sail || kind === undefined) continue;
    if (kind > 1) {
      o.geometry.deleteAttribute('normal');                           // theirs say nothing (temple.py hard())
      o.geometry.computeVertexNormals();
    }
    const { position, normal, color } = o.geometry.attributes;    const V = Array.from({ length: position.count }, (_, i) => new V3().fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld));
    const N = V.map((_, i) => new V3().fromBufferAttribute(normal, i).normalize());
    const blade = (v) => kind === 3 && spine(v).u >= last - 0.9 && v.distanceTo(mid.fromArray(point)) < 4;
    yield;
    const sets = [];
    for (const [i, v] of V.entries()) {
      sets.push(boneOf(v, named(o)));
      if (i % 400 === 399) yield;
    }
    const seen = new Map();
    const spots = [spine, ...limbs].map(() => new Map());
    const spot = (l, i) => { if (!spots[l].has(i)) spots[l].set(i, (l ? limbs[l - 1] : spine)(V[i])); return spots[l].get(i); };
    const I = o.geometry.index;
    for (let k = 0; k < I.count; k += 3) {
      if (k % 900 === 0) yield;
      const three = [I.getX(k), I.getX(k + 1), I.getX(k + 2)];
      let l = 0;
      if (kind === 0) {
        mid.copy(V[three[0]]).add(V[three[1]]).add(V[three[2]]).divideScalar(3);
        let best = spine(mid).off;
        limbs.forEach((f, j) => { if (f === skull) return; const q = f(mid); if (q.u > 0.12 && q.off < best) { best = q.off; l = j + 1; } });
      }
      if (kind < 2 && three.every((i) => sets[i][0][0] === 6 && sets[i][0][1] === 1) && skull(V[three[0]]).off < 2) l = limbs.length;
      let first = null;
      for (const i of three) {
        const s = spot(l, i);
        first ??= s.turn;
        const turn = s.turn + 2 * Math.PI * Math.round((first - s.turn) / (2 * Math.PI));
        const key = l + '|' + i + '|' + Math.round(turn * 50);
        if (!seen.has(key)) {
          seen.set(key, out.lung.length);
          put(out, V[i], N[i], sets[i]);
          const grown = kind === 2 && V[i].distanceTo(head) < 5.2 ? horns.map((f) => f(V[i])).find((h) => h.off < (h.u > 2.5 ? 4 : 1.6)) : null;      // on one of its great horns: how far along
          const lid = kind === 4 ? (mid.subVectors(V[i], head).dot(crown) / SHAPE.head.size - 0.255) / 0.10 : 0;      // up the eye, -1 to 1 (temple.py)
          const side = kind === 2 ? (grown ? 1 : 0) : kind === 4 ? mid.subVectors(V[i], head).dot(snout) / SHAPE.head.size - 0.665 : l === limbs.length ? 0.10 + 0.55 * Math.abs(s.turn) / Math.PI : l ? 0.35 : kind === 3 && V[i].distanceTo(head) < 2.2 && Math.abs(mid.subVectors(V[i], head).dot(left)) > 0.30 ? 2 : blade(V[i]) ? 1 : kind === 3 ? 0 : Math.abs(s.turn) / Math.PI;
          out.mark.push(((grown ?? s).turn / (2 * Math.PI)) * s.round + (grown ? 0 : ((turn - s.turn) / (2 * Math.PI)) * s.round), grown ? grown.u : kind === 4 ? lid : s.row, kind, side);
          out.shade.push(color.getX(i), color.getY(i));
        }
        out.index.push(seen.get(key));
      }
    }
  }
  yield;
  // ---- the wings' skin ----
  const skin = { position: [], normal: [], bone: [], share: [], lung: [], place: [], index: [] };
  {
    const { position, normal } = sail.geometry.attributes;
    const I = sail.geometry.index;
    const known = I.count / 3 === 2 * PANELS.reduce((a, b) => a + b, 0);
    let tri = 0;
    for (const w of [0, 1]) PANELS.forEach((many, panel) => {
      const seen = new Map();
      for (let k = 0; k < (known ? many : w || panel ? 0 : I.count / 3); k += 1, tri += 1) {
        for (let c = 0; c < 3; c += 1) {
          const i = I.getX(tri * 3 + c);
          if (!seen.has(i)) {
            seen.set(i, skin.lung.length);
            const v = new V3().fromBufferAttribute(position, i).applyMatrix4(sail.matrixWorld);
            const z = Math.max(0.2, normal.getZ(i));                  // where on the skin it is (temple.py sheet())
            const across = [6, 6, 6, 7, 3, 3][panel];
            const t = Math.round((normal.getX(i) / z / 0.8) * 8) / 8;
            const s = Math.round((normal.getY(i) / z / 0.8) * across) / across;
            const [arm, hand] = [10 + 2 * w, 11 + 2 * w];
            const set = !known ? [[0, 1]] : panel < 3 ? [[hand, 1]] : panel === 3 ? [[hand, 1 - s], [arm, s * (1 - t)], [0, s * t]] : panel === 4 ? [[arm, (1 - s) * (1 - t)], [0, 1 - (1 - s) * (1 - t)]] : [[arm, 1 - s * t], [0, s * t]];
            put(skin, v, new V3(0, 0, 1), set);
            skin.place.push(panel > 4 ? 0.5 : t, panel === 4 ? 0.25 - 0.17 * s : panel > 4 ? 0.3 + 0.4 * s : s, panel);
          }
          skin.index.push(seen.get(i));
        }
      }
    });
  }
  const made = (from, sizes) => {
    const g = new THREE.BufferGeometry();
    for (const [name, size] of Object.entries(sizes)) g.setAttribute(name, new THREE.Float32BufferAttribute(from[name], size));
    g.setIndex(from.index);
    g.boundingSphere = new THREE.Sphere(new V3(0.8, 23.5, 27), 19);
    return g;
  };
  const hide = made(out, { position: 3, normal: 3, bone: 4, share: 4, lung: 1, mark: 4, shade: 2 });
  const wings = made(skin, { position: 3, bone: 4, share: 4, lung: 1, place: 3 });
  wings.computeVertexNormals();
  const smoke = new THREE.BufferGeometry();
  {
    const corners = [[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]];
    const all = Array.from({ length: PUFFS }, (_, i) => i);
    smoke.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(PUFFS * 12), 3));
    smoke.setAttribute('corner', new THREE.Float32BufferAttribute(all.flatMap(() => corners.flat()), 3));
    smoke.setAttribute('each', new THREE.Float32BufferAttribute(all.flatMap((i) => [i, i, i, i]), 1));
    smoke.setIndex(all.flatMap((i) => [0, 1, 2, 0, 2, 3].map((k) => i * 4 + k)));
    smoke.boundingSphere = hide.boundingSphere;
  }

  const c = (css, k = 1) => ({ value: rig.color(css, k) });
  const uniforms = {
    dgBones: { value: bones }, dgBreath: { value: 0 }, dgTime: { value: 0 }, dgNose: { value: [new V3(), new V3()] }, dgSnout: { value: snout.clone() },
    dgMoon: { value: new V3(-0.62, 0.64, 0.45).normalize() }, dgMoonC: c('#b4b8f0', 0.72), dgSkyC: c('#8a62ea', 0.34), dgTealC: c('#2fa8c4', 0.28), dgBeamC: c('#c9a6ff', 0.40), dgLampC: c('#ffa44e', 0.34),
    dgRed: c('#8c1f28'), dgDeep: c('#3a1226'), dgFlank: c('#a63c26'), dgGold: c('#c9a056'), dgHorn: c('#cdbfa8'), dgDark: c('#2c0f1c'), dgEye: c('#ffc23a', 2.6),
    dgGrain: { value: 1 }, dgGone: { value: 0 }, dgLid: { value: 0.5 }, dgWorn: c('#a8785a'),
    dgBite: { value: at(inHead([0.53, 2.14, -1.14, 1])) }, dgHeadO: { value: head.clone() }, ...Object.fromEntries([['dgHeadX', left], ['dgHeadY', crown], ['dgHeadZ', snout]].map(([k, v]) => [k, { value: v.clone().divideScalar(SHAPE.head.size) }])),
    dgSkinC: c('#7a1a26'), dgThrough: c('#ff6a26', 0.46), dgSmoke: c('#8f86b8', 0.55), dgSpark: c('#ff8a3a', 1.2),
  };
  const defines = { BONES: bones.length, OLD: 1 };
  // three's CustomBlending (100 is Add): the canvas keeps its own alpha, as in material.js.
  const clear = { transparent: true, blending: 5, blendEquation: 100, blendSrc: 204, blendDst: 205, blendSrcAlpha: 200, blendDstAlpha: 201 };
  const material = (vertexShader, fragmentShader, more) => new THREE.ShaderMaterial({ uniforms, defines, vertexShader, fragmentShader, fog: false, ...more });
  const group = new THREE.Group();
  group.name = 'village-dragon';
  [[hide, material(HIDE_V, HIDE_F, {}), -11], [wings, material(SKIN_V, SKIN_F, { ...clear, side: THREE.DoubleSide }), -10.45], [smoke, material(SMOKE_V, SMOKE_F, { ...clear, depthWrite: false }), -10.4]].forEach(([g, m, order], i) => {
    const mesh = new THREE.Mesh(g, m);
    mesh.name = ['dragon', 'dragon-wings', 'dragon-breath'][i];
    mesh.renderOrder = order;
    group.add(mesh);
  });
  // The dark under its paws, where the tiles see no sky: a soft spot each, lying as the roof does there (the fore paws' over the gable's edge).
  {
    const g = new THREE.BufferGeometry();
    const [P, C] = [[], []];
    for (const [name, leg] of Object.entries(SHAPE.legs)) {
      const [x, y, z] = leg.at(-1);
      const front = name.startsWith('fore');
      const face = new V3(x > 0.2 ? 0.34 : x < -0.2 ? -0.34 : 0, 0.94, front ? 0.55 : 0).normalize();
      const across = new V3(0, 0, 1).cross(face).negate().normalize();
      const down = new V3().crossVectors(face, across);
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
        P.push(...new V3(x, y - 0.24, z + (front ? 0.12 : 0.1)).addScaledVector(across, a * 1.25).addScaledVector(down, b * 1.25).toArray());
        C.push(a, b);
      }
    }
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('corner', new THREE.Float32BufferAttribute(C, 2));
    g.setIndex([0, 1, 2, 3].flatMap((i) => [0, 1, 2, 0, 2, 3].map((k) => i * 4 + k)));
    const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
      vertexShader: 'attribute vec2 corner; varying vec2 vAt; void main() { vAt = corner; vec4 p = modelViewMatrix * vec4(position, 1.0); p.xyz *= 0.994; gl_Position = projectionMatrix * p; }',
      fragmentShader: 'varying vec2 vAt; void main() { float r = length(vAt); gl_FragColor = vec4(vec3(1.0 - 0.86 * pow(max(1.0 - r * r, 0.0), 1.8)), 1.0); }',
      blending: 4, premultipliedAlpha: true, transparent: true, side: THREE.DoubleSide, depthWrite: false, toneMapped: false, fog: false,      // 4: three's MultiplyBlending
    }));
    mesh.name = 'dragon-shade';
    mesh.renderOrder = -10.58;
    group.add(mesh);
  }

  const turnAt = (m, pivot, q) => m.makeRotationFromQuaternion(q).setPosition(mid.copy(pivot).applyQuaternion(q).negate().add(pivot));      // about pivot
  const q = new THREE.Quaternion();
  const q2 = new THREE.Quaternion();
  const up = new V3(0, 1, 0);
  const along = at(SHAPE.spine[SHAPE.chest]).sub(at(SHAPE.spine[SHAPE.chest + 2])).normalize();
  const one = new M4();

  // ---- a young one in the air ----
  //
  // It is this one's own shape, a fifth of its size, in a drake's colours: laid out along the way it flies, its neck and tail straight, its wings turned from
  // before it to beside it, its legs back along its belly. coat: the colours. -> { meshes, uniforms, pose(where, ahead, bank, beat, spread, climb) }
  function flier(coat) {
    const own = Array.from({ length: bones.length }, () => new M4());
    const u = { ...uniforms, ...coat, dgBones: { value: own }, dgBreath: { value: 2.6 }, dgGone: { value: 1 }, dgLid: { value: 1.1 }, dgWorn: coat.dgFlank };
    const meshes = [[hide, HIDE_V, HIDE_F, {}, -10.97], [wings, SKIN_V, SKIN_F, { ...clear, side: THREE.DoubleSide }, -10.44]].map(([g, v, f, more, order], i) => {
      const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, defines, vertexShader: v, fragmentShader: f, fog: false, ...more }));
      Object.assign(mesh, { name: ['drake-flier', 'drake-flier-wings'][i], renderOrder: order, matrixAutoUpdate: false, visible: false });
      return mesh;
    });
    const ahead0 = along.clone();
    const left0 = new V3().crossVectors(up, ahead0).normalize();
    const up0 = new V3().crossVectors(ahead0, left0);
    const middle = at(SHAPE.spine[SHAPE.chest]).lerp(at(SHAPE.spine[SHAPE.chest + 2]), 0.5);
    const frame = (d, side) => { const a = d.clone().normalize(); const b = side.clone().addScaledVector(a, -a.dot(side)).normalize(); return new M4().makeBasis(a, b, new V3().crossVectors(a, b)); };
    const level = new M4().makeBasis(left0, up0, ahead0).transpose().multiply(new M4().makeTranslation(-middle.x, -middle.y, -middle.z));
    // A chain laid straight: which way each piece lies at rest, and how it is turned to lie toward want(i).
    const chain = (pivots, end, first, sideOf) => {
      const joints = [...pivots, end];
      const rests = pivots.map((p, i) => frame(joints[i + 1].clone().sub(p), sideOf(i)).transpose());
      return (want) => {
        const p = pivots[0].clone();
        pivots.forEach((pivot, i) => {
          const turn = frame(want(i), left0).multiply(rests[i]);
          own[first + i].makeTranslation(p.x, p.y, p.z).multiply(turn).multiply(one.makeTranslation(-pivot.x, -pivot.y, -pivot.z));
          p.add(joints[i + 1].clone().sub(pivot).applyMatrix4(turn));
        });
      };
    };
    const neck = chain(NECK, head.clone().add(snout), 1, (i) => left0.clone().lerp(left, i / 5));
    const tail = chain(TAIL, at(SHAPE.spine[last]), 7, () => left0);
    const legs = Object.values(SHAPE.legs).map((leg, i) => chain([at(leg[0]), at(leg[1])], at(leg[3]), 14 + 2 * i, () => left0));      // the fore ones first
    const grow = WINGS.map(([p]) => new M4().makeTranslation(p.x, p.y, p.z).multiply(one.makeScale(1.2, 1.2, 1.2)).multiply(new M4().makeTranslation(-p.x, -p.y, -p.z)));      // a wing that carries it is larger than one held up on a roof
    const [world, face, w] = [new M4(), new M4(), new V3()];
    const toward = (a, b) => w.copy(ahead0).multiplyScalar(a).addScaledVector(up0, b).clone();
    function pose(where, way, bank, beat, spread, climb) {
      own[0].identity();
      const [flap, lag] = [Math.sin(beat), Math.sin(beat - 0.9)];
      neck((i) => toward(1, [0.55, 0.42, 0.22, 0.06, -0.02, -0.10][i] - 0.05 * lag));
      tail((i) => toward(-1, -0.02 - 0.10 * (i + 1) * Math.sin(beat - 1.4 - 0.7 * i) - 0.25 * climb));
      WINGS.forEach(([shoulder, wrist], i) => {
        const side = i ? 1 : -1;
        q.setFromAxisAngle(ahead0, side * (0.10 + 0.52 * flap * spread)).multiply(q2.setFromAxisAngle(left0, 1.36 + 0.16 * lag * spread));
        turnAt(own[10 + 2 * i], shoulder, q).multiply(grow[i]);
        q.setFromAxisAngle(ahead0, side * (0.42 * lag * spread - 0.06));
        own[11 + 2 * i].multiplyMatrices(own[10 + 2 * i], turnAt(new M4(), wrist, q));
      });
      // In the air its forelegs are folded to the breast and its hind legs lie back along the tail; where it leaves or lands they are let down.
      const down = Math.min(1, 1.4 * climb);
      legs.forEach((lay, i) => lay((part) => {
        const [a, b] = i < 2 ? (part ? [0.97, 0.10] : [-0.92, -0.34]) : part ? [-1, 0.02 + 0.05 * lag] : [-0.96, -0.20];
        return toward(a + ((part ? 0.25 : i < 2 ? 0.1 : -0.1) - a) * down, b + (-1 - b) * down);
      }));
      const z = way.clone().normalize();
      const x = new V3().crossVectors(up, z).normalize();
      face.makeBasis(x, new V3().crossVectors(z, x), z);
      world.makeTranslation(where.x, where.y + 0.22 * Math.sin(beat + 2.2) * spread, where.z).multiply(face).multiply(one.makeRotationZ(bank)).multiply(one.makeScale(0.2, 0.2, 0.2)).multiply(level);
      for (const b of own) b.premultiply(world);
      for (const mesh of meshes) { mesh.matrix.copy(world); mesh.matrixWorldNeedsUpdate = true; }
    }
    return { meshes, uniforms: u, pose };
  }

  // ---- how it moves ----

  const still = window.matchMedia('(prefers-reduced-motion: reduce)');
  const look = { yaw: 0, pitch: 0 };
  let clock = 0;                                                      // its own: what a hidden tab or a sleeping page lets pass is no time to it
  let posed = false;
  const nostril = [-1, 1].map((s) => head.clone().addScaledVector(snout, 2.10 * SHAPE.head.size).addScaledVector(crown, 0.22 * SHAPE.head.size).addScaledVector(left, s * 0.17 * SHAPE.head.size));
  function update(t, dt, eye) {
    group.children[2].visible = !still.matches;
    if (still.matches && posed) return;                               // it stays as it is, its head where it had turned it
    posed = true;
    clock += dt;
    const s = clock;
    const beat = (s / CYCLE) % 1;
    const breath = beat < OUT ? ramp(0, OUT - 0.06, beat) : 1 - ramp(OUT, 0.96, beat);      // in, held a moment, and out
    uniforms.dgBreath.value = breath;
    uniforms.dgTime.value = s % CYCLE;
    const nap = s % 11.3;                                             // a lid that is heavy at any time, and shuts slowly now and then
    uniforms.dgLid.value = 0.62 - 1.8 * ramp(9.0, 9.35, nap) * (1 - ramp(9.6, 10.2, nap));
    // Its head after the visitor, by as much as it can be bothered.
    let [ty, tp] = [0, 0];
    if (eye) {
      mid.set(eye.x, eye.y, eye.z).sub(head);
      ty = Math.atan2(mid.x, mid.z) - Math.atan2(snout.x, snout.z);
      ty = TURN * Math.sin(Math.max(-Math.PI / 2, Math.min(Math.PI / 2, Math.atan2(Math.sin(ty), Math.cos(ty)))));
      tp = 0.16 * ramp(70, 18, Math.hypot(mid.x, mid.z));
    }
    const k = 1 - Math.exp(-dt / 1.5);
    look.yaw += (ty - look.yaw) * k;
    look.pitch += (tp - look.pitch) * k;
    const yaw = look.yaw + 0.05 * Math.sin(s * 0.23);
    const pitch = look.pitch + 0.035 * Math.sin(s * 0.31 + 1) - 0.05 * (breath - 0.5);
    NECK.forEach((pivot, i) => {
      const share = [0.06, 0.09, 0.13, 0.17, 0.22, 0.33][i];
      q.setFromAxisAngle(up, yaw * share).multiply(q2.setFromAxisAngle(left, pitch * share));
      bones[1 + i].multiplyMatrices(i ? bones[i] : one.identity(), turnAt(new M4(), pivot, q));
    });
    TAIL.forEach((pivot, i) => {
      const a = [0.018, 0.035, 0.07][i];
      q.setFromAxisAngle(up, a * Math.sin(s * 0.42 - i * 0.9)).multiply(q2.setFromAxisAngle(along, a * 0.8 * Math.sin(s * 0.31 - i * 0.8)));
      bones[7 + i].multiplyMatrices(i ? bones[6 + i] : one.identity(), turnAt(new M4(), pivot, q));
    });
    // The wings ride on the breath, and every so often are lifted, shaken out and set down again.
    const far = (s % 31) / 31;
    const shift = ramp(0.06, 0.12, far) * (1 - ramp(0.16, 0.26, far));
    WINGS.forEach(([shoulder, wrist], i) => {
      const side = i ? 1 : -1;
      const lift = 0.022 * breath + 0.13 * shift + 0.012 * Math.sin(s * 0.9 + i);
      turnAt(bones[10 + 2 * i], shoulder, q.setFromAxisAngle(along, side * lift));
      q.setFromAxisAngle(along, -side * (0.20 * shift + 0.02 * Math.sin(s * 0.7 + i * 2))).multiply(q2.setFromAxisAngle(up, side * 0.10 * shift));
      bones[11 + 2 * i].multiplyMatrices(bones[10 + 2 * i], turnAt(new M4(), wrist, q));
    });
    nostril.forEach((p, i) => uniforms.dgNose.value[i].copy(p).applyMatrix4(bones[6]));
    uniforms.dgSnout.value.copy(snout).transformDirection(bones[6]);
  }
  BROOD.flier = flier;
  update(0, 0, null);
  return { group, update, dispose() { for (const o of group.children) { o.geometry.dispose(); o.material.dispose(); } } };
}

// ---- its young ----

const COATS = [
  { dgRed: '#1f6f6a', dgDeep: '#0e2c3a', dgFlank: '#36957c', dgGold: '#b9a56a', dgSkinC: '#1c5068', dgThrough: '#2fa6b0', dgEye: '#ffc23a' },
  { dgRed: '#54308a', dgDeep: '#201440', dgFlank: '#8452a8', dgGold: '#b89c8c', dgSkinC: '#43206a', dgThrough: '#a848bc', dgEye: '#8ff0d8' },
  { dgRed: '#94591f', dgDeep: '#381b10', dgFlank: '#b98238', dgGold: '#cdb67e', dgSkinC: '#743a1a', dgThrough: '#e8883a', dgEye: '#ffd36a' },
];
const LEAN = 0.24;                                                    // how far they lie over toward the town
const FINGER = 'stone-scale-teal';                                    // what roost.py calls a wing's fingers, to tell them from the crest
const SHEETS = [[48, 4], [48, 4], [48, 4]];                            // triangles in each piece of a drake's wing, and how many cells across (roost.py)

// source: the east's group 'roost-drake'. -> { group, update(dt), dispose() }, or null when what is there is no drake.
// Now and then the one that sleeps lightly leaves the aqueduct, makes one wide round over the town and settles again. OVER: where it goes, x, y, z: out over the
// square, round by the west, over the great one's head, and in from beyond the aqueduct. BROOD: what makeDragon() hands makeDrakes(), the maker of a flier.
const BROOD = { flier: null };
const OVER = [[55.4, 11.5, 74.4], [49.5, 11.9, 75.5], [37, 20, 78], [8, 31, 69], [-26, 38, 80], [-48, 42, 66], [-48, 44, 38], [-30, 50, 15], [3, 56, 6], [38, 47, 2], [62, 32, 26], [70, 20, 56], [63.5, 14.2, 72], [57.6, 11.9, 74.4]];
const [FIRST, EVERY, LONG] = [48, 230, 44];                           // seconds till the first, from one to the next, and in the air

export function makeDrakes({ THREE, rig }, source) {
  const { Vector3: V3, Matrix4: M4, Quaternion: Q } = THREE;
  const parts = [];
  source.traverse((o) => { if (o.isMesh) parts.push(o); });
  const named = (o) => o.userData.paint ?? o.material.name;
  if (!parts.some((o) => named(o) === 'stone-scale-red')) return null;
  const [x0, y0, , yaw0] = DRAKE.at;
  const turn = new Q().setFromAxisAngle(new V3(0, 1, 0), (yaw0 * Math.PI) / 180);
  const lean = new Q().setFromAxisAngle(new V3(1, 0, 0), LEAN);         // over the edge a little, or from the ground there was a rim, a tail and no head
  const frame = (z, size, flip = 1) => new M4().compose(new V3(x0, y0, z), turn, new V3(size * flip, size, size));
  const laid = (z, size, flip) => new M4().compose(new V3(x0 - 0.10, y0 - 0.02, z), turn.clone().multiply(lean), new V3(size * flip, size, size));
  const back = frame(DRAKE.at[2], DRAKE.at[4]).invert();
  const at = (p) => new V3(p[0], p[1], p[2]);
  const spine = lineOf(V3, DRAKE.spine, DRAKE.chest, [0, 1, 0]);
  const limbs = [...Object.values(DRAKE.legs).map((leg) => lineOf(V3, leg, 0, [0, 0.3, -1], 9)), ...['L', 'R'].map((s) => lineOf(V3, DRAKE.wings[s].arm, 0, [0, 1, 0], 8))];
  const arms = limbs.slice(-2);
  const head = at(DRAKE.head.at);
  const snout = at(DRAKE.head.to).normalize();
  const left = new V3(0, 1, 0).cross(snout).normalize();
  const crown = new V3().crossVectors(snout, left);
  const long = DRAKE.head.size;
  const skull = lineOf(V3, [[2.4, 0.30], [1.6, 0.34], [0.8, 0.46], [-0.1, 0.60]].map(([z, r]) => [...head.clone().addScaledVector(snout, z * long).toArray(), r * long]), 0, crown.toArray());
  const chest = new V3(0.45, 0.5, -1.05);
  const [mid, e] = [new V3(), new V3()];
  // 0 still, 1 the neck and the head, 2 the end of the tail that hangs, 3 and 4 its wings, the near one first
  const HINGE = [null, at(DRAKE.spine[2]), at(DRAKE.spine[10]), at(DRAKE.wings.L.arm[0]), at(DRAKE.wings.R.arm[0])];
  const off = (v, a, b) => { const ab = mid.subVectors(b, a); const t = Math.min(1, Math.max(0, (v.x * ab.x + v.y * ab.y + v.z * ab.z - a.dot(ab)) / ab.lengthSq())); return Math.hypot(v.x - a.x - ab.x * t, v.y - a.y - ab.y * t, v.z - a.z - ab.z * t); };
  function boneOf(v, name) {
    for (const [i, s] of ['L', 'R'].entries()) {
      const { arm, tips } = DRAKE.wings[s];
      const wrist = at(arm[2]);
      if (name === FINGER) { if (tips.some((tip) => off(v, wrist, at(tip)) < 0.14)) return [[3 + i, 1]]; }
      else if (name === 'stone-horn') { if (v.distanceTo(wrist) < 0.16) return [[3 + i, 1]]; }
      else if (name !== 'stone-membrane' && name !== 'lit-eye') { const a = arms[i](v); const k = ramp(0.3, 0.9, a.u) * ramp(2.4, 1.5, a.off); if (k > 0) return [[3 + i, k], [0, 1 - k]]; }
    }
    const near = spine(v);
    const from = skull(v).off;
    if (v.distanceTo(head) < 0.62 && from < 3.4 && near.off > (near.u > 1 ? 1.6 : 0) && limbs.slice(0, 2).every((f) => f(v).off > from)) return [[1, 1]];      // the head, its horns; not the foot it lies beside
    if (near.off > 2.6) return [[0, 1]];
    const k = near.u < 5 ? ramp(1.9, 0.5, near.u) : ramp(10, 12, near.u);
    return [[near.u < 5 ? 1 : 2, k], [0, 1 - k]];
  }
  const out = { position: [], normal: [], bone: [], share: [], lung: [], mark: [], shade: [], index: [] };
  const skin = { position: [], bone: [], share: [], lung: [], place: [], index: [] };
  const put = (into, v, set) => {
    const four = [...set, [0, 0], [0, 0], [0, 0]].slice(0, 4);
    into.position.push(v.x, v.y, v.z);
    into.bone.push(...four.map((q) => q[0]));
    into.share.push(...four.map((q) => q[1]));
    into.lung.push(0.030 * Math.exp(-v.distanceToSquared(chest) / 0.16));
  };
  const KINDS = { 'stone-scale-red': 0, 'stone-scale-gold': 1, 'stone-horn': 2, 'stone-membrane': 3, 'lit-eye': 4, [FINGER]: 3 };
  // Which way each corner faces is worked out here; the hide's red and its gold are two meshes and one skin, so a corner of both faces one way.
  const facing = new Map();
  const spotOf = (v) => [v.x, v.y, v.z].map((a) => Math.round(a * 500)).join();
  const solid = parts.filter((o) => KINDS[named(o)] !== undefined).map((o) => {
    const kind = KINDS[named(o)];
    const { position, color } = o.geometry.attributes;
    const into = back.clone().multiply(o.matrixWorld);
    const V = Array.from({ length: position.count }, (_, i) => new V3().fromBufferAttribute(position, i).applyMatrix4(into));
    const keys = V.map((v, i) => (kind < 2 ? spotOf(v) : o.id + '|' + i));
    const I = o.geometry.index;
    for (let k = 0; k < I.count; k += 3) {
      const [a, b, d] = [0, 1, 2].map((j) => I.getX(k + j));
      const n = new V3().subVectors(V[b], V[a]).cross(e.subVectors(V[d], V[a]));
      for (const i of [a, b, d]) facing.set(keys[i], (facing.get(keys[i]) ?? new V3()).add(n));
    }
    return { o, kind, color, V, keys, I };
  });
  for (const { o, kind, color, V, keys, I } of solid) {
    const N = keys.map((key) => facing.get(key)?.clone().normalize() ?? new V3(0, 1, 0));
    const seen = new Map();
    const lines = [spine, ...limbs, skull];
    const spots = lines.map(() => new Map());
    const spot = (l, i) => { if (!spots[l].has(i)) spots[l].set(i, lines[l](V[i])); return spots[l].get(i); };
    for (let k = 0; k < I.count; k += 3) {
      const three = [I.getX(k), I.getX(k + 1), I.getX(k + 2)];
      const middle = V[three[0]].clone().add(V[three[1]]).add(V[three[2]]).divideScalar(3);
      let l = 0;
      if (kind < 2) {
        let best = spine(middle).off;
        limbs.forEach((f, j) => { const q = f(middle); if (q.u > 0.12 && q.off < best) { best = q.off; l = j + 1; } });
        if (mid.subVectors(middle, head).dot(snout) > 0.02 && middle.distanceTo(head) < 0.62 && skull(middle).off < 2) l = lines.length - 1;
      }
      let first = null;
      for (const i of three) {
        const s = spot(l, i);
        first ??= s.turn;
        const round = s.turn + 2 * Math.PI * Math.round((first - s.turn) / (2 * Math.PI));
        const key = l + '|' + i + '|' + Math.round(round * 50);
        if (!seen.has(key)) {
          seen.set(key, out.lung.length);
          put(out, V[i], boneOf(V[i], named(o)));
          out.normal.push(N[i].x, N[i].y, N[i].z);
          mid.subVectors(V[i], head);
          const lid = (mid.dot(crown) / long - 0.263) / 0.144;         // up the eye, -1 to 1 (roost.py: where it is in the skull, and its radius)
          const side = kind === 4 ? mid.dot(snout) / long - 0.58 : l === lines.length - 1 ? 0.10 + 0.55 * Math.abs(s.turn) / Math.PI : l ? 0.35 : kind === 3 ? 0 : Math.abs(s.turn) / Math.PI;
          out.mark.push((round / (2 * Math.PI)) * s.round, kind === 4 ? lid : s.row, kind, side);
          out.shade.push(color.getX(i), color.getY(i));
        }
        out.index.push(seen.get(key));
      }
    }
  }
  for (const sail of parts.filter((o) => named(o) === 'stone-wing')) {
    const { position, normal } = sail.geometry.attributes;
    const into = back.clone().multiply(sail.matrixWorld);
    const I = sail.geometry.index;
    const known = I.count / 3 === 2 * SHEETS.reduce((a, [b]) => a + b, 0);
    let tri = 0;
    for (const w of [0, 1]) SHEETS.forEach(([many, across], panel) => {
      const seen = new Map();
      for (let k = 0; k < (known ? many : 0); k += 1, tri += 1) for (let c = 0; c < 3; c += 1) {
        const i = I.getX(tri * 3 + c);
        if (!seen.has(i)) {
          seen.set(i, skin.lung.length);
          e.fromBufferAttribute(normal, i).transformDirection(into);   // where on the skin it is (temple.py sheet()), turned as the model lies
          const t = Math.round((e.x / Math.max(0.2, e.z) / 0.8) * 6) / 6;
          const s = Math.round((e.y / Math.max(0.2, e.z) / 0.8) * across) / across;
          const k3 = panel < 2 ? 1 : 1 - 0.9 * s * t;
          put(skin, new V3().fromBufferAttribute(position, i).applyMatrix4(into), [[3 + w, k3], [0, 1 - k3]]);
          skin.place.push(t, s, panel < 2 ? panel : 3);
        }
        skin.index.push(seen.get(i));
      }
    });
  }
  const made = (from, sizes) => {
    const g = new THREE.BufferGeometry();
    for (const [name, size] of Object.entries(sizes)) g.setAttribute(name, new THREE.Float32BufferAttribute(from[name], size));
    g.setIndex(from.index);
    g.boundingSphere = new THREE.Sphere(new V3(0, 0, -0.5), 2.2);
    return g;
  };
  const hide = made(out, { position: 3, normal: 3, bone: 4, share: 4, lung: 1, mark: 4, shade: 2 });
  const wings = made(skin, { position: 3, bone: 4, share: 4, lung: 1, place: 3 });
  wings.computeVertexNormals();

  const c = (css, k = 1) => ({ value: rig.color(css, k) });
  const group = new THREE.Group();
  group.name = 'village-drakes';
  const all = DRAKE.roosts.map(([z, size, flip], i) => {
    const stands = laid(z, size, flip);
    const bones = HINGE.map(() => stands.clone());
    const uniforms = {
      dgBones: { value: bones }, dgBreath: { value: 0 }, dgGrain: { value: 7 }, dgGone: { value: 0 }, dgLid: { value: 0 },
      dgMoon: { value: new V3(-0.62, 0.64, 0.45).normalize() }, dgMoonC: c('#b4b8f0', 0.85), dgSkyC: c('#8a62ea', 0.42), dgTealC: c('#2fa8c4', 0.34), dgBeamC: c('#c9a6ff', 0.40), dgLampC: c('#ffa44e', 0.40),
      dgHorn: c('#cdbfa8'), dgDark: c('#140a1c'), ...Object.fromEntries(Object.entries(COATS[i % COATS.length]).map(([k, css]) => [k, c(css, k === 'dgEye' ? 2.6 : k === 'dgThrough' ? 0.42 : 1)])),
    };
    const material = (vertexShader, fragmentShader, more) => new THREE.ShaderMaterial({ uniforms, defines: { BONES: bones.length }, vertexShader, fragmentShader, side: THREE.DoubleSide, fog: false, ...more });
    [[hide, material(HIDE_V, HIDE_F, {}), -10.98, 'drake'], [wings, material(SKIN_V, SKIN_F, { transparent: true, blending: 5, blendEquation: 100, blendSrc: 204, blendDst: 205, blendSrcAlpha: 200, blendDstAlpha: 201 }), -10.46, 'drake-wings']].forEach(([g, m, order, name]) => {
      const mesh = new THREE.Mesh(g, m);
      mesh.name = name;
      mesh.renderOrder = order;
      mesh.matrixAutoUpdate = false;
      mesh.matrix.copy(stands);                                       // the bones have it already: this is for what is out of the frame
      group.add(mesh);
    });
    return { uniforms, bones, stands, wakes: i === 0, i };
  });

  // Asleep: a breath each at its own pace, a tail's end that stirs. The first of them sleeps lightly: every so often it lifts its near wing and lays it down
  // again, and between times it opens an eye, raises its head a little and looks at the town.
  const still = window.matchMedia('(prefers-reduced-motion: reduce)');
  const [q, q2, m] = [new Q(), new Q(), new M4()];
  const X = new V3(1, 0, 0);
  const Y = new V3(0, 1, 0);
  const Z = new V3(0, 0, 1);
  const bend = (d, k) => d.bones[k].multiplyMatrices(d.stands, m.makeRotationFromQuaternion(q).setPosition(e.copy(HINGE[k]).applyQuaternion(q).negate().add(HINGE[k])));
  // The round: a smooth line through OVER, gone along at a speed that gathers at the start and is spent at the end.
  const air = BROOD.flier?.(Object.fromEntries(['dgRed', 'dgDeep', 'dgFlank', 'dgGold', 'dgSkinC', 'dgThrough', 'dgEye', 'dgDark'].map((k) => [k, all[0].uniforms[k]])));
  const course = new THREE.CatmullRomCurve3(OVER.map((p) => at(p)), false, 'centripetal');
  const aloft = new THREE.Object3D();                                 // where it is, and visible only while it flies: sound.js has its wings there
  aloft.name = 'drake-aloft';
  aloft.visible = false;
  if (air) group.add(...air.meshes, aloft);
  let due = FIRST;
  let bank = 0;
  let wing = 0;
  const [here, way, next] = [new V3(), new V3(), new V3()];
  group.userData.fly = () => { due = clock; };                         // for a picture or a check: now
  // -> how far the one on the roost is gone, 0 to 1
  function round(dt) {
    const s = still.matches ? -1 : clock - due;
    if (s > LONG + 2) { due += Math.max(EVERY, s + 60); return 0; }
    const up_ = air && s > 1.2 && s < LONG + 1.2;
    for (const o of [...(air?.meshes ?? []), aloft]) o.visible = !!up_;
    if (!air || s < 0) return 0;
    if (up_) {
      const t = (s - 1.2) / LONG;
      const far = t < 0.12 ? (t * t) / 0.24 : t > 0.86 ? 0.87 - ((1 - t) * (1 - t)) / 0.28 : t - 0.06;      // gathers, holds, is spent
      const k = Math.min(1, Math.max(0, far / 0.87));
      course.getPointAt(k, here);
      course.getPointAt(Math.min(1, k + 0.012), next);
      if (next.distanceToSquared(here) > 0.01) way.subVectors(next, here);
      course.getPointAt(Math.min(1, k + 0.05), next).sub(here);
      const turn_ = Math.atan2(way.z * next.x - way.x * next.z, way.x * next.x + way.z * next.z);
      bank += (Math.max(-0.75, Math.min(0.75, -2.2 * turn_)) - bank) * (1 - Math.exp(-dt / 0.6));
      const slow = Math.max(ramp(0.10, 0.0, t), ramp(0.90, 1.0, t));      // it works at the start and the end; between, a few beats and a glide
      const work = Math.max(slow, ramp(-0.1, 0.5, Math.sin(s * 0.75)));
      wing += dt * (4.4 + 4.6 * slow);
      air.pose(here, way, bank, wing, 0.18 + 0.82 * work, slow);
      aloft.position.copy(here);
      air.uniforms.dgGone.value = Math.max(ramp(1.9, 1.2, s), ramp(LONG + 0.4, LONG + 1.2, s));
    }
    return Math.min(ramp(0.7, 1.7, s), ramp(LONG + 1.7, LONG + 0.7, s));
  }
  const gone = (k) => { all[0].uniforms.dgGone.value = k; group.children[0].visible = group.children[1].visible = k < 1; };
  let clock = 0;
  let posed = false;
  function update(dt) {
    if (still.matches && posed) { gone(round(0)); return; }
    posed = true;
    clock += dt;
    gone(round(dt));
    for (const d of all) {
      const s = clock + d.i * 2.7;
      const beat = (s / (4.6 + 0.7 * d.i)) % 1;
      const breath = beat < 0.45 ? ramp(0, 0.42, beat) : 1 - ramp(0.45, 0.95, beat);
      d.uniforms.dgBreath.value = breath;
      const wake = d.wakes ? s % 19 : 0;
      const eye = ramp(3.0, 3.5, wake) * (1 - ramp(8.4, 9.2, wake)) * (1 - 0.95 * ramp(5.6, 5.7, wake) * (1 - ramp(5.8, 5.95, wake)));      // open, one blink, shut
      d.uniforms.dgLid.value = eye * 1.1;
      const up = ramp(3.4, 5.0, wake) * (1 - ramp(7.6, 9.6, wake));
      q.setFromAxisAngle(Y, 0.30 * up + 0.012 * breath).multiply(q2.setFromAxisAngle(Z, -0.34 * up - 0.020 * breath));
      bend(d, 1);
      const stir = 0.05 + 0.16 * ramp(0.62, 0.70, (s % 13) / 13) * (1 - ramp(0.80, 0.98, (s % 13) / 13));
      q.setFromAxisAngle(Z, stir * Math.sin(s * 1.7)).multiply(q2.setFromAxisAngle(X, -LEAN - 0.06 + 0.5 * stir * Math.sin(s * 1.1 + 1)));      // it hangs straight, whichever way the rest leans
      bend(d, 2);
      const lift = ramp(11.0, 12.6, wake) * (1 - ramp(14.2, 16.2, wake));
      q.setFromAxisAngle(Z, -0.018 * breath - 0.55 * lift - 0.05 * lift * Math.sin(s * 9)).multiply(q2.setFromAxisAngle(X, 0.42 * lift));
      bend(d, 3);
      q.setFromAxisAngle(Z, -0.018 * breath - 0.10 * lift);
      bend(d, 4);
    }
  }
  update(0);
  return { group, update, dispose() { for (const o of group.children) { o.geometry?.dispose(); o.material?.dispose(); } } };
}
