// The counting house: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/counting-house.py what they look like).
//
//   lever     the engine pays a loan down: a runner goes along thirty wires, one a year, and drops each year's beads, amber for interest and green for
//             what is paid off, while the number wheels count the balance to nothing. From then on it opens the post
//   slip      a slip with a bare number on it goes in at the mouth and comes back with the field ringed and no guess; the next, in quotes, is answered
//   scales    one lender's price in the left pan, what it saves a month in the right: every press slides the years along
//
// Every figure here is worked out below, in whole cents, as the project does it (src/content/projects.js mortgage-ops): the sample loan is its own, 400000.00
// at 0.065000 over 360 months. The engine owns the numbers; the signs only say them.
import { shaft, steam } from './air.js';
import { many, paper, wicks } from './many.js';
import { KIND } from './paints.js';
import { letIn, photographed } from './sets.js';

// Two things in the room are real and old (world-models/town/SOURCES.md). Between the desk and the strongbox a portrait of Julius Caesar, a museum's scan; its few triangles take the way
// its surface looks from the scan itself, laid out round its axis, as domus.js has it. Past the scales a baker of Pompeii and his wife, who has the tablets and the pen: they were painted
// under Nero in their own house, and are let into this wall half as large again as they are there, which makes their heads as large as life.
const BUST = {
  scan: 'julius-caesar', x: 31.92, foot: 1.29, z: 61.69, high: 0.52, gaze: (214 * Math.PI) / 180, where: 'dot(vO.xz, vO.xz) < 0.04 && vO.y < 0.54',      // the mouth in the wall is not on an axis of its own
  bare: 'smoothstep(0.33, 0.37, up_)', fold: [1.7, 1.7], cut: [0.66, 0.66], ridge: 0.20, tone: [1, 1], dust: [0.02, 0.56], dark: 0.42, brown: 0.35, cloud: 0.20, vein: 0.45, tint: [[0.98, 0.95, 0.90], [1.40, 1.42, 0.94]],
};
const COUPLE = { x: 31.86, y: 1.500, w: 0.80, h: 0.8976 };            // its middle on the north wall, its foot, its size
const ARCH = 32.03;                                                   // the middle of the painted arch behind him
const f4 = (v) => v.toFixed(4);
const LET = (day) => letIn({
  w: `vec2(p.x - ${f4(COUPLE.x - COUPLE.w / 2)}, p.y - ${f4(COUPLE.y)})`, big: [COUPLE.w, COUPLE.h], ragged: [0.007, 0.006], gap: [0.003, 0.028], lap: 0.010, rim: 0.40, lip: 0.46, side: 'big.x - w.x',
  bed: 'vec3(0.42, 0.35, 0.26) * (0.46 + 0.42 * noise(s * 90.0) + 0.34 * grime)', tone: 'pow(old_, vec3(1.10)) * ' + (day ? 'vec3(1.24, 1.34, 1.50)' : 'vec3(0.84, 1.14, 1.62)'),
});
const laid = (day) => `  if (kind == ${KIND.plaster} && p.y > 1.0 && p.y < 2.62 && an.z > 0.6) {
    float hand_ = 0.0040 * (noise(s * 11.0) - 0.5); float worn_ = smoothstep(0.50, 0.85, fbm(s * 5.0 + 3.0) + 0.5 * (ga.r + gb.g));
    if (p.z > HI.z - 0.05 && abs(p.x - ${f4(ARCH)}) < 0.52) {           // behind him a dark ground, arched, on a painted sill, for the marble to stand out from: a little to the side, so that it is behind him for whoever comes in
      vec2 wr_ = vec2(p.x - 31.82, p.y - 2.07); col = mix(col, vPaint.rgb * (0.90 + 0.22 * grime) * (1.0 + 0.55 * ga.g + 0.35 * gb.b), smoothstep(0.34, 0.26, length(wr_)));      // no wreath over the arch
      vec2 c = vec2(p.x - ${f4(ARCH)}, p.y - 1.860); float d = arched(c, 0.325) + hand_ * 0.7; float on_ = step(1.345, p.y);
      vec3 in_ = DADO * ${day ? '0.62' : '0.70'} * (0.62 + 0.62 * grime) * (1.0 + 0.5 * ga.g + 0.3 * gb.b); in_ = mix(in_, vPaint.rgb, 0.020 * worn_);
      vec3 t = mix(col, BAND * (0.80 + 0.35 * grime) * (1.0 - 0.35 * worn_), 0.90 * smoothstep(0.036 + px, 0.036, d)); t = mix(t, in_, smoothstep(px, -px, d)); t = mix(t, BAND * 0.9, 0.75 * smoothstep(0.0030 + px, 0.0018, abs(d + 0.024 + hand_ * 0.3)));
      vec2 sill_ = vec2(abs(c.x) - 0.405, abs(p.y - 1.345) - 0.021); float sl_ = max(sill_.x, sill_.y) + hand_ * 0.6; float k_ = max(on_ * smoothstep(0.038, 0.034, d), smoothstep(px, -px, sl_)); t = mix(col, t, on_);
      t = mix(t, BAND * (0.92 + 0.35 * grime) * (1.0 - 0.30 * worn_), smoothstep(px, -px, sl_)); t = mix(t, in_, 0.85 * smoothstep(0.0026 + px, 0.0014, abs(sl_ + 0.007))); t *= 1.0 - 0.30 * smoothstep(0.022, 0.0, sill_.y) * step(p.y, 1.345) * step(0.0, sl_) * step(sill_.x, 0.0);
      col = t; h = mix(h, 0.0016 * ga.g, k_); rough = mix(rough, 0.74, k_); deep = mix(deep, 1.0, k_);
    } else if (uPhotos > 0.5 && p.z < LO.z + 0.05 && abs(p.x - ${f4(COUPLE.x)}) < 0.86) {      // the piece of an older wall, in a bed of mortar, a painted border round it; the panel it hangs in has lost its red lines
      vec2 bx_ = vec2(abs(p.x - 31.82), abs(p.y - 2.14)) - vec2(0.74, 0.66); float bd_ = max(bx_.x, bx_.y); vec2 wr_ = vec2(p.x - 31.82, p.y - 2.07);
      col = mix(col, vPaint.rgb * (0.90 + 0.22 * grime) * (1.0 + 0.55 * ga.g + 0.35 * gb.b), max(smoothstep(0.050, 0.038, abs(bd_ + 0.015)), smoothstep(0.34, 0.26, length(wr_))));
      ${LET(day).edge} float ring_ = max(-in2.x, -in2.y) + hand_;
      float rub_ = smoothstep(0.58, 0.80, fbm(s * 9.5 + 17.0) + 0.10 * smoothstep(0.050, 0.082, ring_) + 0.30 * ga.g) * (w.y < 0.0 && abs(w.x - 0.40) < 0.40 ? 0.35 : 1.0);      // its green rubbed away, most at its edge
      vec3 t = mix(col, mix(DADO * (0.70 + 0.62 * grime), col, 0.42 * rub_), smoothstep(0.080 + px, 0.080, ring_ + 0.003 * (noise(s * 60.0) - 0.5))); t = mix(t, BAND, 0.80 * (1.0 - 0.9 * rub_) * smoothstep(0.0042 + px, 0.0028, abs(ring_ - 0.092)));
      ${LET(day).lies}
      float cr_ = min(abs(w.y - 0.262 - 0.42 * (w.x - big.x) - 0.030 * noise(vec2(w.x * 23.0, 3.0))) + step(w.x, big.x - 0.01) + step(big.x + 0.150, w.x), abs(w.x - 0.105 + 0.55 * (w.y - big.y) - 0.034 * noise(vec2(w.y * 21.0, 8.0))) + step(w.y, big.y - 0.01) + step(big.y + 0.210, w.y)); t *= 1.0 - 0.62 * smoothstep(0.0016 + px * 0.7, 0.0004, cr_);      // two of its cracks have gone on into the new wall
      col = t; float k_ = smoothstep(0.082, 0.078, ring_); h = mix(h, h_ + 0.0024 * kept_, k_); rough = mix(rough, mix(0.80, 0.94, kept_), k_); deep = mix(deep, 1.0, k_); coat = 0.0;
    }
  }
  if (kind == ${KIND.stone} && vPaint.r > 0.4 && abs(p.x - ${f4(BUST.x)}) < 0.18 && abs(p.z - ${f4(BUST.z)}) < 0.18 && p.y < ${f4(BUST.foot + 0.01)}) {      // what he stands on: a finer marble than the engine's step, rubbed smooth
    vec3 q = vP * 9.0; float vein_ = smoothstep(0.055, 0.0, abs(fbm(q.xy * 0.45 + q.z * 0.4 + 3.0) - 0.47)); vec3 own_ = vPaint.rgb * (0.80 + 0.26 * fbm(q.xy * 3.1 + q.zx * 1.7)) * mix(vec3(1.0), vec3(0.70, 0.68, 0.70), 0.55 * vein_);
    col = mix(col, mix(own_, own_ * 1.2, edge * 0.7), uPhotos); h *= 1.0 - 0.92 * uPhotos; rough = mix(rough, 0.42, uPhotos);
  }
`;
const photos = (day) => photographed({ day, painting: 'terentius-neo', scans: [BUST], laid: laid(day) });

export const LOOK = {
  day: {
    photos: photos(true),
    tint: [['#ffa050', 1], ['#fff1d6', 1], ['#c4d8f4', 1]], gain: [2.2, 2.1, 1.8],
    sources: [{ at: [30.1, 3.28, 58.4], size: 0.4, tint: ['#ffa050', 1] }, { at: [33.0, 6.6, 58.6], size: 1.2, tint: ['#fff1d6', 1] }, { at: [26.4, 2.1, 58.4], size: 1.6, tint: ['#c4d8f4', 1] }],
    ambient: ['#a89684', 0.050], fire: [30.1, 3.28, 58.4, 0.4], hearth: false, bare: 0.062, worn: 0.22, whole: 0.4, plainAt: 30.1, rim: 0.6528, lines: 0.75, leaf: 0.42, outside: ['#dfe6ee', 1.5], louvre: [33.0, 6.4, 58.6, 4], dado: ['#23473c', 1], band: ['#b98a3a', 1], tub: [29.35, 58.4], shown: 1, deeper: 0.42,
  },
  night: {
    photos: photos(false),
    tint: [['#ffa24c', 1], ['#8f9cf0', 1], ['#8a86e8', 1]], gain: [2.6, 2.0, 1.7],
    sources: [{ at: [30.1, 3.28, 58.4], size: 0.4, tint: ['#ffa24c', 1] }, { at: [33.0, 6.6, 58.6], size: 1.2, tint: ['#8f9cf0', 1] }, { at: [26.4, 2.1, 58.4], size: 1.6, tint: ['#8a86e8', 1] }],
    ambient: ['#6a5a90', 0.070], fire: [30.1, 3.28, 58.4, 0.4], hearth: false, bare: 0.062, worn: 0.22, whole: 0.4, plainAt: 30.1, rim: 0.6528, lines: 0.62, leaf: 0.34, outside: ['#5a56a8', 0.9], louvre: [33.0, 6.4, 58.6, 0.8], dado: ['#2c2440', 1], band: ['#c08a3e', 1], tub: [29.35, 58.4], shown: 1, deeper: 0.42,
  },
};

const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));
const TONED = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';

// ---- the sums, in cents ----

// A month's interest on a balance: rate is in millionths a year, halves go up.
const interest = (balance, rate) => Math.floor((balance * rate * 2 + 12e6) / 24e6);
// What pays a loan off in n months, to the cent.
function payment(principal, rate, n) {
  const r = rate / 12e6;
  const f = (1 + r) ** n;
  return Math.floor((principal * r * f) / (f - 1) + 0.5);
}
// Year by year: what went to interest, what was paid off, and what is left; and the last payment, which makes it come out at nothing.
function schedule(principal, rate, n) {
  const pay = payment(principal, rate, n);
  const months = [principal];
  const years = [];
  let [left, last] = [principal, pay];
  for (let m = 0; m < n; m += 1) {
    const i = interest(left, rate);
    if (m === n - 1) last = left + i;
    const off = m === n - 1 ? left : pay - i;
    left -= off;
    months.push(left);
    const y = Math.floor(m / 12);
    years[y] ??= { interest: 0, off: 0 };
    years[y].interest += i;
    years[y].off += off;
  }
  return { pay, last, months, years };
}
const LOAN = schedule(40000000, 65000, 360);
// Two lenders for the same loan: one asks a point on the day and a quarter less a year.
const POINT = 400000;
const SAVED = LOAN.pay - payment(40000000, 62500, 360);
const TRIES = [3, 5, 6, 8, 10, 1];                                     // the first press is one the beam answers
const money = (cents) => (cents / 100).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

const YEARS = 30;
const BEADS = 24;
const HALF = 1.12;                                                    // half the row of wires, as counting-house.py has it
const [LOW, HIGH] = [1.50, 2.86];
const PITCH = 0.0405;
const RUN = 9.5;                                                      // seconds a loan takes

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE, rig } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const css = (c, k = 1) => { const v = rig.color(c, k); return new THREE.Vector3(v.r, v.g, v.b); };
  const done = (state.done ??= {});
  const kept = (state.kept ??= { slip: 0, year: -1 });
  const now = { pull: -99, post: -99, slide: -99 };
  let clock = 0;

  // ---- the beads: thirty wires of them, looking west ----

  const shared = { uTime: { value: 0 }, uTo: { value: 0 }, uKey: { value: css(day ? '#fff1d6' : '#8f9cf0', day ? 0.8 : 0.25) }, uSky: { value: css(day ? '#c4d8f4' : '#8a86e8', day ? 0.6 : 0.25) }, uWarm: { value: css('#ffa050', day ? 0.3 : 0.9) }, uLit: { value: day ? 0.26 : 0.62 }, uAmber: { value: css('#ff9a1f') }, uGreen: { value: css(day ? '#16c98a' : '#1fe0b0') }, uGold: { value: css('#ffe2a0') } };
  const n = YEARS * BEADS;
  const [at, of] = [new Float32Array(n * 3), new Float32Array(n * 4)];
  LOAN.years.forEach((y, k) => {
    const share = y.off / (y.off + y.interest);                       // of the year's twelve payments, what went to the loan itself: from the foot up
    for (let j = 0; j < BEADS; j += 1) {
      const i = k * BEADS + j;
      at.set([spots.board[0], G, spots.board[2] - HALF + (2 * HALF * (k + 0.5)) / YEARS], i * 3);
      of.set([k, j, Math.min(1, Math.max(0, share * BEADS - j)), k === YEARS - 1 && j === BEADS - 1 ? 1 : 0], i * 4);
    }
  });
  const bead = new THREE.Mesh(many(THREE, beadShape(), n, [['aAt', at, 3], ['aOf', of, 4]]), new THREE.ShaderMaterial({
    uniforms: shared,
    vertexShader: `attribute vec3 aAt; attribute vec4 aOf; uniform float uTo; varying vec3 vP; varying vec3 vN; varying vec4 vOf; varying float vY;
void main() {
  float t = clamp((uTo - aOf.x) * 0.9 - aOf.y * 0.022, 0.0, 1.0); float fall = t * t * 1.9; fall = fall > 1.0 ? 1.0 - 0.10 * abs(sin((t - 0.7255) * 11.44)) * (1.0 - t) * 3.0 : fall;
  float up = ${HIGH.toFixed(3)} - (${BEADS.toFixed(1)} - aOf.y - 0.5) * 0.0195 - 0.012; float down = ${LOW.toFixed(3)} - 0.012 + (aOf.y + 0.5) * ${PITCH.toFixed(4)};
  vec3 p = position; p.y *= mix(0.47, 1.0, smoothstep(0.0, 0.25, t));
  vec4 w = modelMatrix * vec4(p + aAt + vec3(0.0, mix(up, down, min(fall, 1.0)), 0.0), 1.0); vP = w.xyz; vN = normal; vOf = aOf; vY = position.y / 0.0405 + 0.5; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `uniform float uTime; uniform vec3 uKey; uniform vec3 uSky; uniform vec3 uWarm; uniform vec3 uAmber; uniform vec3 uGreen; uniform vec3 uGold; uniform float uLit; uniform float uTo; varying vec3 vP; varying vec3 vN; varying vec4 vOf; varying float vY;
void main() {
  vec3 n = normalize(vN); vec3 way = normalize(vP - cameraPosition); vec3 r = reflect(way, n); float nv = abs(dot(n, way)); float rim = pow(1.0 - nv, 1.5);
  float seed = fract(sin(dot(vOf.xy, vec2(12.98, 78.2))) * 43758.5);
  vec3 c = mix(uAmber, uGreen, step(vY, vOf.z)); c = mix(c, uGold, vOf.w); c *= 0.80 + 0.40 * seed;
  float vein = smoothstep(0.80, 0.98, 0.5 + 0.5 * sin(vP.z * 170.0 + 4.0 * sin(vP.y * 90.0 + seed * 9.0) + seed * 30.0));
  float hi = pow(max(dot(r, normalize(vec3(-0.35, 0.9, 0.2))), 0.0), 60.0) * 2.2; float win = smoothstep(0.80, 0.93, dot(r, normalize(vec3(-1.0, -0.02, 0.0))));
  vec3 o = c * (0.10 + 0.55 * rim + 0.20 * vein) * (uKey * 0.7 + uSky * 0.7 + uWarm * 0.6) + c * uLit * (0.55 + 0.85 * rim + 0.35 * vein) * (1.0 + vOf.w * smoothstep(29.5, 31.0, uTo) * (1.6 + 0.8 * sin(uTime * 3.0)));
  o += (uKey + uWarm * 0.6) * hi + uSky * win * 0.35;
  gl_FragColor = vec4(o, 1.0); ${TONED} }`,
  }));
  bead.name = 'beads';
  bead.frustumCulled = false;
  bead.renderOrder = -10.85;
  // Their light on the board behind: amber over the line the years draw, green under it.
  const curve = new THREE.DataTexture(new Uint8Array(LOAN.years.flatMap((y) => [Math.round((255 * y.off) / (y.off + y.interest)), 0, 0, 255])), YEARS, 1);
  curve.magFilter = curve.minFilter = THREE.LinearFilter;
  curve.needsUpdate = true;
  const wash = new THREE.Mesh(new THREE.PlaneGeometry(2 * HALF + 0.16, HIGH - LOW + 0.08), new THREE.ShaderMaterial({
    uniforms: { ...shared, uCurve: { value: curve }, uUp: { value: day ? 0.30 : 0.55 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec2 vS; void main() { vS = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D uCurve; uniform float uTo; uniform float uUp; uniform vec3 uAmber; uniform vec3 uGreen; varying vec2 vS; void main() { float full = ' + ((BEADS * PITCH) / (HIGH - LOW + 0.08)).toFixed(3) + '; float cut = texture2D(uCurve, vec2(vS.x, 0.5)).r * full; float k = vS.x * 30.0; float down = smoothstep(k, k + 1.4, uTo); float a = mix(smoothstep(0.62, 0.74, vS.y) * smoothstep(1.02, 0.86, vS.y), smoothstep(full + 0.06, full - 0.10, vS.y), down); vec3 c = mix(mix(uAmber, uGreen, 0.35), mix(uGreen, uAmber, smoothstep(cut - 0.05, cut + 0.05, vS.y)), down); a *= smoothstep(0.0, 0.05, vS.x) * smoothstep(1.0, 0.95, vS.x) * uUp; gl_FragColor = vec4(c * a, a); ' + TONED + ' }',
  }));
  wash.rotation.y = -Math.PI / 2;
  wash.position.set(spots.board[0] + 0.055, (LOW + HIGH) / 2 + G, spots.board[2]);
  wash.renderOrder = 1;
  wash.name = 'wash';

  // ---- the number wheels: 400,000.00 on nine of them ----

  const strip = rig.canvasTex(64, 960, (g, w, h) => {
    g.fillStyle = '#efe4c8';
    g.fillRect(0, 0, w, h);
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    for (let k = 0; k < 12; k += 1) {
      g.font = rig.font('serif', 78);
      g.fillStyle = '#1c120c';
      g.fillText(k === 11 ? '.' : String(k % 10), w / 2, (h * (k + 0.54)) / 12);
      g.fillStyle = 'rgba(60, 40, 20, 0.35)';
      g.fillRect(0, (h * k) / 12 - 1, w, 2);
    }
  });
  strip.generateMipmaps = false;
  strip.minFilter = THREE.LinearFilter;
  const W = 0.106;
  const slot = Float32Array.from({ length: 9 }, (_, i) => i);
  const digits = new THREE.Mesh(many(THREE, { position: [[-W / 2, -0.066, 0, W / 2, -0.066, 0, W / 2, 0.066, 0, -W / 2, 0.066, 0], 3], index: [0, 1, 2, 0, 2, 3] }, 9, [['aSlot', slot, 1]]), new THREE.ShaderMaterial({
    uniforms: { uStrip: { value: strip }, uAt: { value: new Float32Array(9) }, uKey: { value: css(day ? '#fff1d6' : '#ffb468', day ? 0.62 : 0.60) } },
    vertexShader: 'attribute float aSlot; uniform float uAt[9]; varying vec2 vS; varying float vAt; varying float vSlot; void main() { vS = position.xy / vec2(' + W.toFixed(3) + ', 0.132); vAt = uAt[int(aSlot + 0.5)]; vSlot = aSlot; gl_Position = projectionMatrix * modelViewMatrix * vec4(position + vec3((aSlot - 4.0) * 0.1085, 0.0, 0.0), 1.0); }',
    fragmentShader: 'uniform sampler2D uStrip; uniform vec3 uKey; varying vec2 vS; varying float vAt; varying float vSlot; void main() { float y = asin(clamp(vS.y * 1.8, -1.0, 1.0)) / 1.8; float row = vAt + 0.5 - y * 1.05; vec3 c = texture2D(uStrip, vec2(vS.x + 0.5, 1.0 - row / 12.0)).rgb; float round_ = sqrt(max(0.0, 1.0 - vS.y * vS.y * 3.2)); c *= mix(vec3(1.0), vec3(1.0, 0.72, 0.62), step(6.5, vSlot)); float side = smoothstep(0.5, 0.44, abs(vS.x)); gl_FragColor = vec4(c * c * uKey * (0.12 + 0.95 * round_) * mix(0.25, 1.0, side) * (0.75 + 0.5 * smoothstep(-0.4, 0.4, vS.y)), 1.0); ' + TONED + ' }',
  }));
  digits.name = 'digits';
  digits.rotation.y = -Math.PI / 2;
  digits.position.set(spots.digits[0], spots.digits[1] + G, spots.digits[2]);
  digits.frustumCulled = false;
  const show = (cents) => {
    const list = digits.material.uniforms.uAt.value;
    const whole = Math.round(cents);
    for (let i = 0; i < 9; i += 1) {
      if (i === 6) { list[i] = 11; continue; }
      const p = i < 6 ? 7 - i : 8 - i;                                 // the power of ten a wheel stands for, in cents
      list[i] = Math.floor(whole / 10 ** p) % 10;
    }
  };
  const balance = (years) => { const m = Math.min(360, Math.max(0, years * 12)); const i = Math.floor(m); return i >= 360 ? 0 : LOAN.months[i] + (LOAN.months[i + 1] - LOAN.months[i]) * (m - i); };

  // ---- what is written ----

  const [ink, red] = ['#241710', '#a3261c'];
  const put = (at_, u, v, w, h, draw, px) => { const m = paper(ctx, [at_[0], at_[1] + G, at_[2]], u, v, w, h, draw, px); group.add(m); return m; };
  put(spots.slate, [0, 0, 1], [0, 1, 0], 0.86, 0.62, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.fillStyle = 'rgba(236, 232, 220, 0.86)';
    g.textAlign = 'center';
    g.font = rig.font('serif', h * 0.150, { italic: true });
    g.fillText('ALWAYS shell out', w / 2, h * 0.25);
    g.fillText('to scripts for math;', w / 2, h * 0.43);
    g.fillText('NEVER compute', w / 2, h * 0.66);
    g.fillText('numbers inline.', w / 2, h * 0.84);
  }, 700);
  for (const [s, a, b] of [[-1, 'the loan', money(LOAN.months[0])], [1, 'at 6.5 in the hundred', '360 months']]) put([spots.plate[0] - 0.010, spots.plate[1], spots.plate[2] + s * 0.97], [0, 0, 1], [0, 1, 0], 0.62, 0.14, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.fillStyle = 'rgba(46, 24, 8, 0.92)';
    g.textAlign = 'center';
    g.font = rig.font('serif', h * 0.36, { italic: true });
    g.fillText(a, w / 2, h * 0.42);
    g.font = rig.font('serif', h * 0.44);
    g.fillText(b, w / 2, h * 0.86);
  }, 1100);
  put(spots.name, [-1, 0, 0], [0, 1, 0], 0.25, 0.16, (g, w, h) => {      // cut into the pillar and gilt
    g.clearRect(0, 0, w, h);
    g.fillStyle = day ? '#e2b45e' : '#d9a552';
    g.textAlign = 'center';
    g.font = rig.font('serif', h * 0.30);
    g.fillText('JULIUS', w / 2, h * 0.42);
    g.fillText('CAESAR', w / 2, h * 0.80);
  }, 700);
  put(spots.couple, [1, 0, 0], [0, 1, 0], 0.76, 0.046, (g, w, h) => {      // on the painted border under them
    g.clearRect(0, 0, w, h);
    g.fillStyle = day ? 'rgba(214, 170, 92, 0.92)' : 'rgba(206, 150, 78, 0.92)';
    g.textAlign = 'center';
    g.font = rig.font('serif', h * 0.74);
    g.fillText('TERENTIUS NEO AND HIS WIFE', w / 2, h * 0.76);
  }, 1500);
  // The slips: what goes in, and what comes back. The first is the bare number the project's own sample refuses.
  const slipOf = (k) => (g, w, h) => {
    g.fillStyle = '#e4d2a4';
    g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(120, 84, 40, 0.16)';
    for (let i = 0; i < 26; i += 1) g.fillRect(0, (h * i) / 26, w, h * 0.012);
    const line = (a, b, y, css_ = ink) => { g.fillStyle = css_; g.textAlign = 'left'; g.font = rig.font('serif', h * 0.135, { italic: true }); g.fillText(a, w * 0.07, y); g.textAlign = 'right'; g.font = rig.font('serif', h * 0.150); g.fillText(b, w * 0.93, y); };
    line('principal', k % 2 ? '"400000.00"' : '400000.00', h * 0.24);
    line('rate', '"0.065000"', h * 0.42);
    line('months', '360', h * 0.60);
    if (k === 0 || k === 1) return;
    if (k === 2) {                                                     // the wrong field ringed, and no number offered
      g.strokeStyle = red;
      g.lineWidth = h * 0.018;
      g.beginPath();
      g.ellipse(w * 0.70, h * 0.19, w * 0.27, h * 0.125, -0.04, 0.3, 6.75);
      g.stroke();
      g.fillStyle = red;
      g.textAlign = 'left';
      g.font = rig.font('serif', h * 0.105, { italic: true });
      g.fillText('loan.principal: string required', w * 0.07, h * 0.78);
      g.fillText('no estimate offered', w * 0.07, h * 0.92);
      return;
    }
    g.fillStyle = '#1d5a40';
    g.fillRect(w * 0.07, h * 0.665, w * 0.86, h * 0.008);
    line('a month', money(LOAN.pay), h * 0.80, '#1d5a40');
    line('the last', money(LOAN.last), h * 0.95, '#1d5a40');
  };
  const faces = [0, 1, 2, 3].map((k) => rig.canvasTex(720, 420, slipOf(k)));
  const slip = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.257), new THREE.MeshBasicMaterial({ map: faces[0], side: THREE.DoubleSide, color: new THREE.Color(day ? 0.62 : 0.55, day ? 0.60 : 0.46, day ? 0.56 : 0.38) }));
  slip.name = 'inside-slip';
  group.add(slip);
  const tray = [spots.tray[0], spots.tray[1] + G + 0.004, spots.tray[2]];
  const mouth = [spots.slot[0], spots.slot[1] + G, spots.slot[2]];

  // ---- the coins that are saved ----

  const coin = new THREE.Mesh(many(THREE, coinShape(), 10, [['aK', Float32Array.from({ length: 10 }, (_, i) => i), 1]]), new THREE.ShaderMaterial({
    uniforms: { ...shared, uMany: { value: 0 } },
    vertexShader: 'attribute float aK; uniform float uMany; varying vec3 vN; varying vec3 vP; void main() { float on = clamp(uMany - aK, 0.0, 1.0); float a = aK * 2.4; float ring = mod(aK, 5.0); vec3 p = position * step(0.001, on); p += vec3(0.075 * cos(a) * step(0.5, ring), 0.004 + 0.022 * floor(aK / 5.0) + (1.0 - on) * (1.0 - on) * 0.35, 0.075 * sin(a) * step(0.5, ring)); vec4 w = modelMatrix * vec4(p, 1.0); vP = w.xyz; vN = normal; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: 'uniform vec3 uKey; uniform vec3 uSky; uniform vec3 uWarm; uniform vec3 uGreen; uniform float uLit; varying vec3 vN; varying vec3 vP; void main() { vec3 n = normalize(vN); vec3 way = normalize(vP - cameraPosition); float rim = pow(1.0 - abs(dot(n, way)), 1.5); vec3 r = reflect(way, n); float hi = pow(max(dot(r, normalize(vec3(0.5, 0.8, 0.3))), 0.0), 50.0) * 1.6; gl_FragColor = vec4(uGreen * (0.16 + 0.6 * rim) * (uKey + uSky + uWarm) + uGreen * uLit * (0.6 + 0.8 * rim) + (uKey + uWarm) * hi, 1.0); ' + TONED + ' }',
  }));
  coin.name = 'saved';
  coin.frustumCulled = false;
  const pan = parts['pan-b'];
  coin.position.set(spots.saved[0], spots.saved[1] + G, spots.saved[2]).sub(pan.position);
  pan.add(coin);

  // ---- the air ----

  const beam = day ? shaft(ctx, { corner: [32.55, 6.35 + G, 57.35], u: [1.7, 0, 0], v: [0, 0, 2.3], way: [-0.167, -0.872, -0.46], long: 6.6, tint: [1.0, 0.92, 0.76], strength: 0.15 })
    : shaft(ctx, { corner: [32.55, 6.35 + G, 57.35], u: [1.7, 0, 0], v: [0, 0, 2.3], way: [0.0, -1, 0], long: 5.5, tint: [0.46, 0.50, 1.0], strength: 0.045 });
  const breath = steam(ctx, 14, { size: 0.16, life: 2.6, tint: day ? [0.86, 0.84, 0.80] : [0.66, 0.60, 0.88], strength: day ? 0.03 : 0.06 });
  const lamps = wicks(ctx, spots.flames, G);
  group.add(bead, wash, digits, beam.mesh, breath.mesh, lamps.mesh);

  // ---- what moves ----

  const wheels = [['wheel-a', 44, 1], ['wheel-b', 22, -1], ['wheel-c', 24, 1], ['wheel-d', 24, -1]].map(([name, teeth, s]) => [parts[name], (44 / teeth) * s]);
  const { lever, runner, slide, dial } = parts;
  const rest = new Map([runner, slide, parts['pan-a'], pan].map((m) => [m, m.position.clone()]));
  const thing = (id) => plan.things.find((q) => q.id === id);
  const slidAt = (k) => (k < 0 ? 0 : TRIES[k]);
  const axis = new THREE.Vector3(-1, 0, 0);                             // the wheels lie across the engine's face, which looks west

  return {
    verb: (id) => (done[id] && thing(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && thing(id).post) return null;
      if (id === 'counting-slip' && kept.slip) return kept.slip % 2 ? 'Refused, the field ringed. Post it again in quotes' : 'Answered: ' + money(LOAN.pay) + ' a month. Post a bare number again';
      if (id === 'counting-scales' && kept.year >= 0) {
        const y = TRIES[kept.year];
        const won = SAVED * 12 * y - POINT;
        return 'Year ' + y + ': the loan ' + (won > 0 ? 'with a point' : 'without points') + ' is ahead by ' + money(Math.abs(won));
      }
      return thing(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && thing(id).post) return thing(id).post;
      if (id === 'counting-lever') now.pull = t;
      if (id === 'counting-slip') { kept.slip += 1; now.post = t; }
      if (id === 'counting-scales') { kept.from = slidAt(kept.year); kept.year = (kept.year + 1) % TRIES.length; now.slide = t; }
      done[id] = true;
      return null;
    },
    update(t) {
      clock = t;
      const time = uniforms.uTime.value;
      shared.uTime.value = time;
      beam.uniforms.uTime.value = time;
      lamps.uniforms.uTime.value = time;
      breath.uniforms.uTime.value = time;
      glow.x = 1 + 0.03 * Math.sin(time * 7.3) + 0.02 * Math.sin(time * 13.1);

      // The engine.
      const s = t - now.pull;
      const ran = done['counting-lever'];
      const live = now.pull > 0 && s < RUN + 1.2;
      const p = ran ? (live ? Math.min(1, Math.max(0, (s - 0.7) / (RUN - 0.7))) : 1) : 0;
      const years = p * YEARS;
      shared.uTo.value = ran ? (live ? years + Math.max(0, s - RUN) * 1.2 : 32) : 0;
      show(balance(years));
      lever.rotation.z = 0.36 - 0.72 * (live ? span(s, 0, 0.55) * (1 - span(s, RUN, RUN + 1)) : 0);
      runner.position.z = rest.get(runner).z + years * ((2 * HALF) / YEARS) * (1 + 0.05 / HALF);
      wheels.forEach(([m, k], i) => { m.quaternion.setFromAxisAngle(axis, p * Math.PI * 9 * k + (i ? Math.PI / (i === 1 ? 22 : 24) : 0)); });
      dial.quaternion.setFromAxisAngle(axis, (Math.PI * 2 * years) / YEARS);
      const strike = live && s > RUN - 0.1 ? Math.exp(-(s - RUN + 0.1) * 2.2) : 0;
      uniforms.uExtra.value.set(spots.board[0] - 0.45, 1.95 + G, spots.board[2] + (live ? -HALF + 2 * HALF * p : 0), (day ? 0.02 : 0.16) + (live ? 0.05 + 0.35 * strike : 0));        // after hours the beads light what is before them

      // The slip.
      const q = now.post > 0 ? t - now.post : 99;
      const odd = kept.slip % 2 === 1;
      const inn = span(q, 0.1, 1.2);
      const came = span(q, 2.3, 3.3);
      const coming = q > 2.2;
      slip.material.map = kept.slip && coming ? faces[odd ? 2 : 3] : faces[kept.slip === 0 || odd ? 0 : 1];
      slip.visible = !(q > 1.2 && q < 2.25);
      const k = coming ? (kept.slip ? 1 - came : 0) : inn;               // 0 on the tray, 1 in the mouth
      const lean = 1 - Math.min(1, k * 2.2);                            // it stands on its easel, facing whoever posts it, and lies down to go in
      slip.position.set(tray[0] + (mouth[0] - tray[0]) * k, tray[1] + 0.137 + (mouth[1] - tray[1] - 0.137) * ease(k), tray[2] + 0.055 + (mouth[2] - 0.10 - tray[2] - 0.055) * k + (k > 0.55 ? (k - 0.55) * 0.75 : 0));
      slip.rotation.set(-Math.PI / 2 + 1.22 * lean, Math.PI, 0, 'YXZ');
      if (q > 1.15 && q < 2.3) { uniforms.uExtra.value.set(mouth[0], mouth[1] + 0.1, mouth[2] - 0.12, 0.05 * (0.6 + 0.4 * Math.sin(t * 30))); if (now.puffed !== now.post) { now.puffed = now.post; breath.burst([mouth[0], mouth[1] + 0.05, mouth[2] - 0.05], [0, 0.25, -0.35], 0.10); } }

      // The scales.
      const g = now.slide > 0 ? span(t - now.slide, 0, 0.9) : 1;
      const y = kept.year < 0 ? 0 : (kept.from ?? 0) + (slidAt(kept.year) - (kept.from ?? 0)) * g;
      slide.position.x = rest.get(slide).x + 0.15 * y;
      coin.material.uniforms.uMany.value = y;
      const over = Math.max(-1, Math.min(1, ((SAVED * 12 * y - POINT) / POINT) * 1.25));
      const settle = now.slide > 0 ? Math.exp(-(t - now.slide - 0.6) * 1.1) * Math.cos((t - now.slide) * 3.4) * (t - now.slide > 0.6 ? 0.10 : 0) : 0;
      const a = -0.20 * over + settle + 0.005 * Math.sin(time * 0.9);
      parts.beam.rotation.z = a;
      for (const [m, side] of [[parts['pan-a'], -1], [pan, 1]]) {
        m.position.copy(rest.get(m));
        m.position.x += side * 0.585 * (Math.cos(a) - 1);
        m.position.y += side * 0.585 * Math.sin(a);
      }
    },
  };
}

// A bead: a flattened ring of glass about its wire.
function beadShape() {
  const [P, Q, I] = [[], [], []];
  const N = 10;
  const rings = [[0.010, -0.5, 0.2, -1], [0.0305, -0.20, 1, -0.45], [0.0305, 0.20, 1, 0.45], [0.010, 0.5, 0.2, 1]];
  for (const [r, y, out, up] of rings) for (let k = 0; k < N; k += 1) { const a = (Math.PI * 2 * (k + 0.5)) / N; const l = Math.hypot(out, up); P.push(r * Math.cos(a), y * PITCH * 0.94, r * Math.sin(a)); Q.push((Math.cos(a) * out) / l, up / l, (Math.sin(a) * out) / l); }
  for (let j = 0; j < 3; j += 1) for (let k = 0; k < N; k += 1) { const [a, b] = [j * N + k, j * N + ((k + 1) % N)]; I.push(a, a + N, b, b, a + N, b + N); }
  return { position: [P, 3], normal: [Q, 3], index: I };
}
function coinShape() {
  const [P, Q, I] = [[], [], []];
  const N = 18;
  for (const [r, y, out, up] of [[0.040, 0, 1, 0], [0.042, 0.010, 1, 0.3], [0.036, 0.019, 0.4, 1]]) for (let k = 0; k < N; k += 1) { const a = (Math.PI * 2 * k) / N; const l = Math.hypot(out, up); P.push(r * Math.cos(a), y, r * Math.sin(a)); Q.push((Math.cos(a) * out) / l, up / l, (Math.sin(a) * out) / l); }
  for (let j = 0; j < 2; j += 1) for (let k = 0; k < N; k += 1) { const [a, b] = [j * N + k, j * N + ((k + 1) % N)]; I.push(a, a + N, b, b, a + N, b + N); }
  P.push(0, 0.020, 0);
  Q.push(0, 1, 0);
  for (let k = 0; k < N; k += 1) I.push(2 * N + k, 3 * N, 2 * N + ((k + 1) % N));
  return { position: [P, 3], normal: [Q, 3], index: I };
}