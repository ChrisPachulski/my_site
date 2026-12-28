// Photographs laid over what a room is painted with: sets of a real wood or marble (its colour, the way its surface leans, how rough it is), an old
// painting, and the surface of a scanned head. Only a room whose LOOK asks for them (LOOK.photos, domus.js) has any of this in its shader or fetches a byte of it;
// where each comes from, and that it is free to use, is in world-models/town/SOURCES.md, and scripts/make-photos.py made the files.
//
//   photographed({ day, lay, painting, scans, head, laid })   what LOOK.photos holds, for one register: day, or after hours
//     lay        [{ set, paints, metres, colour, relief, rough, tint, sheen, mixed, rows, cells }]   which paints (paints.js) wear which set: metres, how wide one picture of it lies;
//                colour, relief, rough: how strongly each shows. A set goes on as how far it strays from its own mean, so a paint keeps the colour it has and what is
//                drawn on it, but for one thing: under a photographed wood or stone the drawn grain is taken off (INSTEAD below), for two grains across each other are
//                neither. Joints, wear and the paint's tone stay. tint: the paint's colour made that much of itself (a whiter marble). sheen: how rough a stone is rubbed.
//                mixed: laid twice, turned, by a slow noise, so that a wide floor or wall does not repeat. rows: the width of boards, each cut from elsewhere in it. cells: the same for panels,
//                each turned its own way too, as shader code for which panel a spot (s) is in
//     painting   the folder of an old painting: uPainting in the room's own shader code. letIn() below writes what is the same wherever one is let into a wall
//     scans      [{ scan, high, gaze, ... }]   heads from scan.py: the folder of its picture, how tall it is, which way it looks (radians, as it stands in the room's script), and what is
//                otherwise with it than HEAD below has it. at: where its foot is over the floor, for one that has no mesh of its own to be the middle of. bust_ is true on a head, in laid
//     photo      in the shader, how much of a set shows on a spot: 1, unless the room's own code has lowered it there (a white cube in a floor)
//     head, laid   shader code of the room's own: functions; and where colour and roughness are done, after all the above
//   .load({ THREE, renderer }, uniforms)   fetches them all, and turns uPhotos to 1 once they are there. One that does not come leaves the room as it is painted
//
// A set is laid by where a spot is on its piece (look.js s), so wood goes along its grain. Its relief fades as it gets too fine for the screen, or raked wood glitters. What a visitor sees by day and after hours are two rooms: each fetches what it lays.
import { KIND, PAINTS } from './paints.js';

const FROM = 'world/village/sets/';
// The mean of a set's colour, in linear light, and of its roughness, as make-photos.py prints them. pores: a set whose colour is all that is fetched. What is dark in it lies
// deep and is dull, which for a wood is true: how strongly, and how far apart (a share of the picture) its slope is read.
export const SETS = {
  wood: { mean: [0.1395, 0.0606, 0.0316], pores: 0.42, apart: 0.0022 },
  marble: { mean: [0.5500, 0.4180, 0.2504], rough: 0.332 },
};
const f = (v) => Number(v).toFixed(4);
const v3 = (a) => 'vec3(' + a.map(f).join(', ') + ')';

// What a photograph lies in place of, by the kind of paint it is laid on: the paint's own colour, joints and wear as look.js has them, without its drawn grain.
const INSTEAD = [
  [['wood', 'joinery'], () => 'vec3 own_ = vPaint.rgb * phTint * (0.86 + 0.30 * seed) * (0.84 + 0.32 * grime) * phC; own_ = mix(own_, own_ * 1.4 + 0.010, edge * 0.5); col = mix(col, own_, 0.92 * photo); h *= 1.0 - 0.92 * photo;'],
  [['boards'], () => 'float bd_ = floor(s.y / 0.21); float bc_ = fract(s.y / 0.21); float gap_ = smoothstep(0.0, 0.05, min(bc_, 1.0 - bc_)); vec3 own_ = vPaint.rgb * phTint * (0.70 + 0.55 * hash(vec2(bd_, floor(s.x / 2.7 + hash(vec2(bd_, 1.0)))))) * (0.80 + 0.32 * grime) * phC * mix(0.12, 1.0, gap_); col = mix(col, own_, 0.95 * photo); h = mix(h, 0.008 * gap_, photo);'],
  [['stone'], () => 'vec3 own_ = vPaint.rgb * phTint * (0.95 + 0.12 * grime) * phC; own_ = mix(own_, own_ * 1.15, edge * 0.6); col = mix(col, own_, 0.95 * photo); h *= 1.0 - 0.95 * photo; if (phSheen > 0.0) { rough = mix(rough, phSheen, 0.85 * photo); coat = max(coat, 0.55 * photo); }'],
];

// ---- a scanned head ----

// A scanned head: its few triangles take the way its surface looks, and how deep it lies there, from the scan itself, laid out round its axis (scan.py). What the picture does not see (a neck
// behind a lock of hair) it says by its blue, how far from the axis it saw, and there the corners' own way holds, which scan.py took from the scan too. HEAD is what holds for a head nobody has
// looked at yet; a room says what is otherwise with its own. Of a pair the first is for smooth skin, the second for what is cut deep and has few triangles (hair, a beard, folds), unless it says day and night.
const HEAD = {
  size: 1024, reach: 0.16, bow: 0, down: 0, ahead: 0,                  // of its picture: how wide, and what its blue counts to, in metres (scan.py wide, REACH; more for a head made larger); of a head that bows: what its .json says
  where: '',                                                          // shader code: which of what wears its paint it is, where that is more than one thing
  face: null, loose: '0.0', bare: '1.0', flat: '0.0',                  // face: [its foot, its top, half its width]: shares of the height, and metres. Or loose, shader code from 0 on skin to 1 in hair; bare: 1 where the picture holds, 0 under the neck, where a smooth breast has its corners' own way; flat: 1 where nothing is a hollow (a bare nape, a helmet).
  //                                                                     They may use up_ (0 at its foot, 1 at its crown), turn_ (radians from straight ahead), o3 (metres: x across, y up, z ahead), r_ (from the axis); loose also flat_, and bare also near_, jump_ (torn, below) and o_ (0 where the axis sees a surface edge on)
  keep: [[-0.40, 0.05], [0.10, 0.50]],                                 // how far the picture's way may be from the corners', as their dot product. Of a face the picture sees all there is, and a lid wears it whichever way its few triangles look
  near: [[0.006, 0.012], [0.008, 0.017]],                              // how far, in metres, a spot may lie from what the picture saw
  wide: [0.010, 0.022],                                                // the same for hollow and ridge: by distance alone. Weighed by the way it looks they were lost in the hollows themselves, and white specks stood at lids and locks
  past: [0.170, 0.215],                                                // past reach the blue says nothing: its distance is held there, and the picture fades out between these two (metres from the axis)
  torn: [0.050, 0.120],                                                // where the blue jumps so far within a finger's breadth, the picture goes from a lock to what is behind it, and says nothing of either
  soft: [1.25, 1.0], fold: [2.2, 1.1],                                 // how much softer than the screen asks the picture is read, for the way it looks, and for hollow and ridge: sharp, lids and lips crackle
  cut: [0.45, 1.0], ridge: 0.30, most: [3.0, 1.15],                    // how strongly hollow and ridge show, how bright a ridge may come, and how much brighter than its corners a spot may: with no limit a hollow in the hair shines
  tone: [0.45, 1.0], deep: [0.0, 0.5], dust: [0.10, 0.62], dark: 0.40, brown: 1,      // the dust in its hollows: from what is baked at its corners, how much of that from the picture, where it begins and ends, how dark it is, how brown
  cloud: 0.26, vein: 0.40, stone: null,                                // its marble: clouds, veins, and a set whose colour shows faintly in it
  tint: [[1, 1, 1], [1.42, 1.48, 1.02]], rough: [0.42, 0.56], coat: [0.30, 0.08], light: [[1, 1, 1], [1, 1, 1]],      // by day and after hours: its colour, its polish, and how much of each of the room's three lights falls on it
  paint: null, own: '',                                               // the marble's own colour, for a head whose paint is not one; and shader code of the room's, after all this
};
const GIVEN = `
vec3 formed(vec3 n) { return mix(vec3(0.34, 0.29, 0.31), vec3(1.16), smoothstep(0.24, 0.88, 0.5 + 0.5 * dot(vec3(abs(n.x), n.y, abs(n.z)), vec3(0.355, 0.865, 0.355)))); }      // the shade look.js puts on a carved thing
float arched(vec2 c, float wide) { return (c.y < 0.0 ? abs(c.x) : length(c)) - wide; }      // how far outside a round-headed ground a spot is; c from the middle of its round
vec3 grounded(vec3 paint, vec2 s, vec3 ga, vec3 gb) { return paint * (0.62 + 0.80 * fbm(s * 4.0 + 9.0)) * (1.0 + 0.6 * ga.g + 0.4 * gb.b); }      // an old dark ground for marble to stand out from
`;
function scanned(own, id, day) {
  const o = { ...HEAD, ...own };
  const [picture, H, now] = ['uScan' + id, f(o.high), day ? 0 : 1];
  const two = ([a, b]) => (a === b ? f(a) : 'mix(' + f(a) + ', ' + f(b) + ', loose_)');
  const fades = ([a, b]) => 'smoothstep(' + two([a[0], b[0]]) + ', ' + two([a[1], b[1]]) + ', ';
  // The turn that holds it upright with its face along z, a column a line; the way found in the picture comes back by the same.
  const [gs, gc, bs, bc] = [Math.sin(o.gaze), Math.cos(o.gaze), Math.sin(o.bow), Math.cos(o.bow)];
  const upright = 'mat3(' + [[gc, bs * gs, bc * gs], [0, bc, -bs], [-gs, bs * gc, bc * gc]].flat().map((v) => v.toFixed(6)).join(', ') + ')';
  const [low, high, half] = o.face ?? [];
  const loose = o.face ? `max(max(smoothstep(${f(half - 0.008)}, ${f(half + 0.008)}, abs(o3.x)), smoothstep(0.02, 0.0, o3.z)), max(smoothstep(${f(high)}, ${f(high + 0.025)}, up_), smoothstep(${f(low)}, ${f(low - 0.025)}, up_)))` : o.loose;
  const lod = Math.log2(o.size / 1024);
  const is = o.at ? `dot(q_.xz, q_.xz) < 0.055 && q_.y > 0.0086 && q_.y < ${f(o.high + 0.004)}` : 'vPaint.a > 0.45';
  return `
  if (kind == ${KIND.carved}) { vec3 q_ = ${o.at ? 'p - ' + v3(o.at) : 'vO'}; if (${is}${o.where && ' && ' + o.where}) {
    bust_ = true;${o.paint ? ` col = ${o.paint} * formed(n0);` : ''} const mat3 upright_ = ${upright}; vec3 o3 = upright_ * q_ - vec3(0.0, ${f(o.down)}, ${f(o.ahead)}); vec3 ox = upright_ * ex_; vec3 oy = upright_ * ey_;
    float r_ = max(length(o3.xz), 0.0032); vec2 e_ = o3.xz / r_; float turn_ = atan(o3.x, o3.z); float up_ = o3.y / ${H}; vec2 at_ = vec2(0.5 + turn_ / 6.2831853, up_);
    vec2 gx = vec2((o3.z * ox.x - o3.x * ox.z) / (r_ * r_ * 6.2831853), ox.y / ${H}); vec2 gy = vec2((o3.z * oy.x - o3.x * oy.z) / (r_ * r_ * 6.2831853), oy.y / ${H});
    float flat_ = ${o.flat}; float loose_ = clamp(${loose}, 0.0, 1.0); float least_ = 0.0014 / max(length(gx), length(gy)); float soft_ = max(${two(o.soft)}, least_); float fold_ = max(${two(o.fold)}, least_);
    vec3 m_ = textureGrad(${picture}, at_, gx * soft_, gy * soft_).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); cast_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, o_ * e_.y - l_.x * e_.x)) * upright_;
    float near_ = abs(m_.z * ${f(o.reach)} - min(r_, ${f(o.reach)}));
    gx *= fold_; gy *= fold_; vec3 e1_ = textureGrad(${picture}, at_ + vec2(0.0030, 0.0), gx, gy).rgb; vec3 e2_ = textureGrad(${picture}, at_ - vec2(0.0030, 0.0), gx, gy).rgb; vec3 e3_ = textureGrad(${picture}, at_ + vec2(0.0, 0.0030), gx, gy).rgb; vec3 e4_ = textureGrad(${picture}, at_ - vec2(0.0, 0.0030), gx, gy).rgb;
    float jump_ = max(abs(e1_.b - e2_.b), abs(e3_.b - e4_.b)); float bare_ = ${o.bare};
    float sees_ = bare_ * smoothstep(0.010, 0.030, r_) * (1.0 - smoothstep(${o.past.map(f).join(', ')}, r_)) * (1.0 - smoothstep(${o.torn.map(f).join(', ')}, jump_)) * uPhotos;
    float wide_ = sees_ * (1.0 - smoothstep(${o.wide.map(f).join(', ')}, near_)); true_ = sees_ * ${fades(o.keep)}dot(cast_, n0)) * (1.0 - ${fades(o.near)}near_));
    col *= min(formed(normalize(mix(n0, cast_, true_))) / formed(n0), vec3(${two(o.most)}));
    // Hollow or ridge, from how the way it leans changes: what chisel and drill left between the locks, finer than the triangles are. And how much nearer the axis a spot is than what is round it.
    float cut_ = clamp((e1_.r - e2_.r + e3_.g - e4_.g) * 1.5, -0.62, ${f(o.ridge)}) * ${two(o.cut)} * (1.0 - 0.75 * flat_) * wide_;
    float deep_ = clamp(0.54 + (textureLod(${picture}, at_, ${f(1.6 + lod)}).b - textureLod(${picture}, at_, ${f(5 + lod)}).b) * ${f(o.reach / 0.015)}, 0.0, 1.0); float hollow_ = mix(mix(0.60, mix(tone_, max(tone_, 0.52), flat_), ${two(o.tone)} * bare_), deep_, ${two(o.deep)} * wide_ * (1.0 - flat_));
    vec3 q = vO * 9.0; float vein_ = smoothstep(0.050, 0.0, abs(fbm(q.xy * 0.55 + q.z * 0.5 + 11.0) - 0.47)); vec3 own_ = mix(${v3([1, 0.875, 0.775].map((v) => v * o.dark))}, vec3(1.02), smoothstep(${o.dust.map(f).join(', ')}, hollow_)) * (1.0 + cut_);
    own_ *= mix(vec3(1.0), mix(vec3(0.86, 0.71, 0.56), vec3(1.0), smoothstep(-0.30, 0.02, cut_) * smoothstep(0.15, 0.50, hollow_)), ${f(o.brown)} * bare_ * (1.0 - flat_));
    own_ *= (0.93 + ${f(o.cloud)} * (fbm(q.xy * 3.1 + q.zx * 1.7) - 0.5)) * mix(vec3(1.0), vec3(0.78, 0.76, 0.77), ${f(o.vein)} * vein_) * (1.0 + 0.10 * (fbm(vO.xy * 34.0 + vO.zz * 21.0) - 0.5) + 0.10 * (1.0 - smoothstep(0.0008, 0.003, px)) * (noise(vO.xy * 420.0 + vO.zz * 310.0) - 0.5));${o.stone ? `
    own_ *= pow(textureGrad(uColour_${o.stone}, vO.zy * 1.9 + 0.3, ex_.zy * 1.9, ey_.zy * 1.9).rgb / ${v3(SETS[o.stone].mean)}, vec3(0.28));` : ''}
    col *= mix(vec3(1.0), own_ * ${v3(o.tint[now])}, 0.95 * uPhotos); rough = mix(rough, ${f(o.rough[now])}, 0.9 * uPhotos); coat = mix(coat, ${f(o.coat[now])}, uPhotos); L3 *= mix(vec3(1.0), ${v3(o.light[now])}, uPhotos);
    float pit_ = smoothstep(0.34, 0.06, hollow_) * loose_ * bare_ * uPhotos; rough = mix(rough, 0.96, pit_); coat *= 1.0 - pit_;      // nothing shines in the hollows of the hair
    ${o.own}
  } }
`;
}

// ---- an old painting let into a wall ----

// letIn({ w, big, ... })   shader code for a wall's own branch, in two pieces, between which the room paints what it has round it (a border, its own panels) into t:
//   .edge     w: where a spot is on the piece, metres from its lower left; big: its size; out_: how far inside its frame; e: inside its broken edge; lime_, kept_: how much of the bed it was set in, and of the piece itself, shows there
//   .lies     lays bed and piece into t, and says how high and how dull they are: h_, over_ (1 on either)
// line: true where head holds the line it broke along, given to outline(): then out_ is from that, and not from a frame.
// ragged: how far its edge wanders, how far it is broken small. gap: the least and the most of the bed that shows. lap: how far the bed laps over it here and there. bed: its colour, shader code.
// tone: what is done to its colours, old_, so that the room's lamps show it as it is, shader code. proud: it stands out from the wall by a finger's breadth, and shades what is under it so strongly;
// rim: how dark a line runs along its broken edge. Without proud it lies a little deeper than the wall, and lip is how dark the shade is that the wall's edge throws on it, from the side the light is on: 'w.x', 'big.x - w.x' or both, 'in2.x'.
export function letIn({ w, big, line = false, ragged = [0.010, 0.004], gap = [0.001, 0.013], lap = 0, rim = 0, bed = 'vec3(0.42, 0.34, 0.25) * (0.42 + 0.40 * noise(s * 90.0))', tone = 'old_', proud = null, lip = 0.42, side = 'in2.x', into = 't' }) {
  const lapped = lap ? ` - ${f(lap)} * smoothstep(0.52, 0.80, noise(s * 8.5 + 31.0))` : '';
  const stands = proud !== null;
  return {
    edge: `vec2 big = vec2(${big.map(f).join(', ')}); vec2 w = ${w}; vec2 in2 = min(w, big - w); float out_ = ${line ? 'broken(w) - 0.0035' : 'min(in2.x, in2.y)'};
      float e = out_ + ${f(ragged[0])} * (${line ? 'noise(s * 46.0) - 0.5' : 'fbm(s * 7.0) - 0.60'}) + ${f(ragged[1])} * (noise(s * ${line ? '120.0' : '53.0'}) - 0.5)${lapped}; float sand_ = ${stands ? 'fbm(s * 90.0)' : '0.5'}; float jw = ${f(gap[0])} + ${f(gap[1] - gap[0])} * ${stands ? 'smoothstep(0.34, 0.70, fbm(s * 4.0 + 7.0))' : 'smoothstep(0.35, 0.85, noise(s * 9.0 + 2.0))'};
      float lime_ = smoothstep(-jw - ${stands ? '0.005' : 'px'}, -jw + ${stands ? '0.003' : '0.001'}, e + 0.009 * (sand_ - 0.5)); float kept_ = smoothstep(-0.001 - px * 0.5, 0.001 + px * 0.5, e);`,
    lies: `${into} = mix(${into}, ${bed}, ${stands ? '0.94 * ' : ''}lime_);${line && proud ? ` if (e < 0.0 && e > -0.040) ${into} *= 1.0 - ${f(proud)} * smoothstep(-0.003, 0.007, broken(w + vec2(-0.003, 0.009)));` : ''}
      vec3 old_ = texture2D(uPainting, clamp(w / big, 0.0, 1.0)).rgb; old_ = ${tone};${stands ? ` old_ = mix(old_, ${bed}, 0.70 * smoothstep(0.0065, 0.0020, e - 0.005 * noise(s * 60.0)));` : ''} ${into} = mix(${into}, old_, kept_); float over_ = max(lime_, kept_);
      ${into} *= 1.0 - ${f(stands ? 0.28 : rim)} * smoothstep(0.0034 + px, 0.0004, abs(e));${stands || !lip ? '' : ` ${into} *= 1.0 - ${f(lip)} * smoothstep(0.012, 0.0, min(${side}, big.y - w.y) + e - out_) * kept_;`}
      float h_ = mix(${stands ? '0.0040 + 0.0028 * sand_' : '0.0030 * ga.g + 0.0040 * smoothstep(-0.010, -0.002, e) * noise(s * 60.0)'}, 0.0012 * dot(old_, vec3(0.33)) + 0.0012 * ga.g ${stands ? '+ 0.006' : '- 0.004'}, kept_);`,
  };
}

// The line a piece broke along, traced from the museum's photograph: [x, y] in metres of the piece as it hangs, round it once. As shader code: broken(w), how far inside it a spot is.
// inner: a box so far inside [x, y, x, y] that nobody asks how far.
export const outline = (points, inner) => `
const vec2 EDGE_[${points.length}] = vec2[${points.length}](${points.map((q) => 'vec2(' + q.map(f).join(', ') + ')').join(', ')});
float broken(vec2 q) {
  vec2 off_ = max(-q, q - vec2(${[0, 1].map((k) => f(Math.max(...points.map((p) => p[k])))).join(', ')})); if (max(off_.x, off_.y) > 0.12) return -0.12;
  if (q.x > ${f(inner[0])} && q.y > ${f(inner[1])} && q.x < ${f(inner[2])} && q.y < ${f(inner[3])}) return 0.080;
  float d_ = 9.0; float in_ = -1.0; vec2 b = EDGE_[${points.length - 1}];
  for (int i = 0; i < ${points.length}; i++) { vec2 a = EDGE_[i]; vec2 e = b - a; vec2 w = q - a; vec2 r = w - e * clamp(dot(w, e) / dot(e, e), 0.0, 1.0); d_ = min(d_, dot(r, r)); if ((a.y > q.y) != (b.y > q.y) && q.x < e.x * w.y / e.y + a.x) in_ = -in_; b = a; }
  return in_ * sqrt(d_);
}
`;

export function photographed({ day = true, lay = [], painting = null, scans = [], head: own = '', laid = '' }) {
  const names = [...new Set([...lay.map((l) => l.set), ...scans.map((s) => s.stone).filter(Boolean)])];
  const files = { ...(painting && { uPainting: { file: painting + '/color.webp', srgb: true } }), ...Object.fromEntries(scans.map((s, i) => ['uScan' + i, { file: s.scan + '/relief.webp', round: true }])) };
  for (const n of names) {
    files['uColour_' + n] = { file: n + '/color.webp', srgb: true, round: true };
    if (!SETS[n].pores) files['uRelief_' + n] = { file: n + '/relief.webp', round: true };
  }
  const rule = {};
  const known = (p) => { if (!(p in PAINTS)) throw new Error('no paint is called ' + p); return p; };
  lay.forEach((l, i) => { for (const p of l.paints) rule[known(p)] = i + 1; });
  const heads = scans.map((s, i) => scanned(s, i, day)).join('');
  const head = Object.keys(files).map((u) => 'uniform sampler2D ' + u + ';').join(' ') + ' uniform float uPhotos; float photo = 1.0;\n' + GIVEN + own;
  const read = (l) => {
    const [c, r] = ['uColour_' + l.set, 'uRelief_' + l.set];
    const { mean, rough, pores, apart } = SETS[l.set];
    if (pores && l.mixed) throw new Error(l.set + ' has no relief of its own to lay twice');
    const lum = (at) => 'dot(textureGrad(' + c + ', ' + at + ', gx, gy).rgb, vec3(0.3333))';
    const both = pores
      ? 'phC = textureGrad(' + c + ', at_, gx, gy).rgb; float up_ = dot(phC, vec3(0.3333)); vec2 lean_ = (vec2(' + lum('at_ + vec2(' + f(apart) + ', 0.0)') + ', ' + lum('at_ + vec2(0.0, ' + f(apart) + ')') + ') - up_) / ' + f((mean[0] + mean[1] + mean[2]) / 3) + ';'
      : l.mixed
        ? 'vec2 at2 = vec2(-at_.y, at_.x) * 0.83 + 0.37; float mix_ = smoothstep(0.40, 0.60, noise(s * ' + f(1.7 / l.metres) + ' + 5.0)); vec2 gx2 = vec2(-gx.y, gx.x) * 0.83; vec2 gy2 = vec2(-gy.y, gy.x) * 0.83; phC = mix(textureGrad(' + c + ', at_, gx, gy).rgb, textureGrad(' + c + ', at2, gx2, gy2).rgb, mix_); vec3 rb = textureGrad(' + r + ', at2, gx2, gy2).rgb; rb.xy = vec2(rb.y, 1.0 - rb.x); phR = mix(textureGrad(' + r + ', at_, gx, gy).rgb, rb, mix_);'
        : 'phC = textureGrad(' + c + ', at_, gx, gy).rgb; phR = textureGrad(' + r + ', at_, gx, gy).rgb;';
    return '{ vec2 at_ = s / ' + f(l.metres) + ';' + (l.cells ? ' vec2 cell_ = ' + l.cells + '; float tw_ = 6.2832 * hash(cell_ + 23.0); mat2 tw2_ = mat2(cos(tw_), sin(tw_), -sin(tw_), cos(tw_)); at_ = tw2_ * at_ + vec2(hash(cell_ + 11.0), hash(cell_ + 17.0));' : l.rows ? ' at_ += vec2(hash(vec2(floor(s.y / ' + f(l.rows) + '), 11.0)), hash(vec2(floor(s.y / ' + f(l.rows) + '), 17.0)));' : ' at_ += mapped ? 0.0 : seed * 7.0;')
      + ' vec2 gx = sx / ' + f(l.metres) + '; vec2 gy = sy / ' + f(l.metres) + '; ' + (l.cells ? 'gx = tw2_ * gx; gy = tw2_ * gy; ' : '') + both
      + ' phC = pow(max(phC, 0.001) / ' + v3(mean) + ', vec3(' + f(l.colour ?? 1) + '));'
      + (pores ? ' phRough = pow(max(up_, 0.004) / ' + f((mean[0] + mean[1] + mean[2]) / 3) + ', ' + f(-0.5 * (l.rough ?? 1)) + '); phLean = clamp(-lean_ * ' + f(pores * (l.relief ?? 1)) + ', -0.6, 0.6)' : ' phRough = pow(max(phR.z, 0.01) / ' + f(rough) + ', ' + f(l.rough ?? 1) + '); phLean = (phR.xy * 2.0 - 1.0) * ' + f(l.relief ?? 1))
      + ' * (1.0 - smoothstep(0.0015, 0.0070, px));' + (l.cells ? ' phLean = phLean * tw2_;' : '')
      + (l.tint ? ' phTint = ' + v3(l.tint) + ';' : '') + (l.sheen ? ' phSheen = ' + f(l.sheen) + ';' : '') + ' }';
  };
  const worn = new Set(lay.flatMap((l) => l.paints.map((p) => PAINTS[p][3])));
  const instead = INSTEAD.map(([kinds, code]) => [kinds.filter((k) => worn.has(k)), code]).filter(([kinds]) => kinds.length)
    .map(([kinds, code]) => 'if (rule > 0 && (' + kinds.map((k) => 'kind == ' + KIND[k]).join(' || ') + ')) { ' + code() + ' }').join('\n  else ');
  // Where a spot's place on its piece jumps (a corner, a board's end) its slope on the screen is not the piece's: held to what the piece itself does there.
  const colours = '\n  int rule = int(vKind.w + 0.5); vec3 phC = vec3(1.0); vec3 phR = vec3(0.5); float phRough = 1.0; vec2 phLean = vec2(0.0); vec3 phTint = vec3(1.0); float phSheen = 0.0; vec2 sx = dFdx(s); vec2 sy = dFdy(s);'
    + ' { float lx = 1.6 * length(dFdx(vP)) + 1e-6; float ly = 1.6 * length(dFdy(vP)) + 1e-6; sx *= min(1.0, lx / (length(sx) + 1e-9)); sy *= min(1.0, ly / (length(sy) + 1e-9)); }\n  '
    + lay.map((l, i) => 'if (rule == ' + (i + 1) + ') ' + read(l)).join('\n  else ')
    + '\n  photo *= uPhotos; if (rule > 0) { col *= mix(vec3(1.0), phC, photo); rough *= mix(1.0, phRough, photo); }\n  ' + instead + '\n'
    + (heads && '  bool bust_ = false; vec3 cast_ = n0; float true_ = 0.0; vec3 ex_ = dFdx(vP); vec3 ey_ = dFdy(vP);      // these outside of every branch, or hairlines show along the triangles' + heads) + laid;
  const leans = '\n  if (rule > 0) { vec3 pt = r1 * sx.x + r2 * sy.x; vec3 pb = r1 * sx.y + r2 * sy.y; n = normalize(n + (pt * phLean.x + pb * phLean.y) * photo * inversesqrt(max(max(dot(pt, pt), dot(pb, pb)), 1e-20))); }\n' + (heads && '  if (bust_) n = normalize(mix(n, cast_, true_));\n');

  async function load({ THREE, renderer }, uniforms) {
    const come = async ([name, { file, srgb, round }]) => {
      const res = await fetch(import.meta.env.BASE_URL + FROM + file);
      if (!res.ok) throw new Error(file + ' ' + res.status);
      const map = new THREE.CanvasTexture(await createImageBitmap(await res.blob(), { imageOrientation: 'flipY', colorSpaceConversion: 'none' }));
      map.flipY = false;
      map.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      if (round) map.wrapS = map.wrapT = 1000;                          // three's RepeatWrapping
      map.anisotropy = 8;
      uniforms[name].value = map;
      return map;
    };
    const all = await Promise.allSettled(Object.entries(files).map(come));
    const lost = all.find((a) => a.status === 'rejected');
    if (lost) { console.warn('world: a photograph did not come, and the room stands as it is painted', lost.reason); return; }
    for (const { value } of all) {                                     // one at a time, with room for a frame between: each is some milliseconds of the card's
      renderer.initTexture?.(value);
      await new Promise((r) => { setTimeout(r, 0); });
    }
    uniforms.uPhotos.value = 1;
  }
  return {
    rule, head, colours, leans, load,
    uniforms: () => ({ uPhotos: { value: 0 }, ...Object.fromEntries(Object.keys(files).map((u) => [u, { value: null }])) }),
    dispose(uniforms) { for (const u of Object.keys(files)) uniforms[u].value?.dispose(); },
  };
}
