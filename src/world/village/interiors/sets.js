// Photographs laid over what a room is painted with: sets of a real wood or marble (its colour, the way its surface leans, how rough it is), an old
// painting, and the surface of a scanned head. Only a room whose LOOK asks for them (LOOK.photos, domus.js) has any of this in its shader or fetches a byte of it;
// where each comes from, and that it is free to use, is in world-models/town/SOURCES.md, and scripts/make-photos.py made the files.
//
//   photographed({ day, wood, stone, lay, painting, scans, head, laid })   what LOOK.photos holds, for one register: day, or after hours
//     lay        [{ set, paints, metres, colour, relief, rough, tint, mixed, rows, cells }]   which paints (paints.js) wear which set: metres, how wide one picture of it lies;
//                colour, relief, rough: how strongly each shows. A set goes on as how far it strays from its own mean, so a paint keeps the colour it has and what is
//                drawn on it, but for one thing: under a photographed wood or stone the drawn grain is taken off (INSTEAD below), for two grains across each other are
//                neither. Joints, wear and the paint's tone stay. tint: the paint's colour made that much of itself.
//                mixed: laid twice, turned, by a slow noise, so that a wide floor or wall does not repeat. rows: the width of boards, each cut from elsewhere in it. cells: the same for panels,
//                each turned its own way too, as shader code for which panel a spot (s) is in
//     wood, stone   [{ paints, ...MADE.waxed, ... }], [{ paints, ...STONES.verde, near, ... }]   what the furniture is made of, by its paints: boards, and blocks. TIMBER and BLOCK below have every setting with
//                what it is for. What floors and walls wear goes in lay
//     painting   the folder of an old painting: uPainting in the room's own shader code. letIn() below writes what is the same wherever one is let into a wall
//     scans      [{ scan, high, gaze, ... }]   heads from scan.py: the folder of its picture, how tall it is, which way it looks (radians, as it stands in the room's script), and what is
//                otherwise with it than HEAD below has it. at: where its foot is over the floor, for one that has no mesh of its own to be the middle of. bust_ is true on a head, in laid
//     photo      in the shader, how much of a set shows on a spot: 1, unless the room's own code has lowered it there (a white cube in a floor)
//     head, laid   shader code of the room's own: functions; and where colour and roughness are done, after all the above
//                laid may be a list of pieces. Each goes into those shaders alone that have a kind it names (look.js shares()), so it must name them (kind == n), but for one that goes by place on the kinds of over
//     everywhere the same, for whatever lies there, of any kind but the shared ones
//     over       kinds (paints.js) of which laid changes boards or blocks too: those pieces are then drawn by the room's own shader and not the one all share
//   .grained(parts)   finds the boards and blocks of a room's meshes: the first line of its make()
//   .load({ THREE, renderer }, uniforms)   fetches them all, and turns uPhotos to 1 once they are there. One that does not come leaves the room as it is painted
//
// A set is laid by where a spot is on its piece (look.js s), so wood goes along its grain. Its relief fades as it gets too fine for the screen, or raked wood glitters. What a visitor sees by day and after hours are two rooms: each fetches what it lays.
import { strips } from '../strips.js';
import { KIND, PAINTS } from './paints.js';

const FROM = 'world/village/sets/';
// The mean of a set's colour, in linear light, and of its roughness, as make-photos.py prints them. pores: a set whose colour is all that is fetched. What is dark in it lies
// deep and is dull, which for a wood is true: how strongly, and how far apart (a share of the picture) its slope is read.
export const SETS = {
  wood: { mean: [0.1395, 0.0606, 0.0316], pores: 0.42, apart: 0.0022 },
  marble: { mean: [0.5500, 0.4180, 0.2504], rough: 0.332 },            // its colour alone is kept, for the scanned heads: to lay it, let make-photos.py write its relief again
};
const f = (v) => Number(v).toFixed(4);
const v3 = (a) => 'vec3(' + a.map(f).join(', ') + ')';

// What a photograph lies in place of, by the kind of paint it is laid on: the paint's own colour, joints and wear as look.js has them, without its drawn grain.
const INSTEAD = [
  [['boards'], () => 'float bd_ = floor(s.y / 0.21); float bc_ = fract(s.y / 0.21); float gap_ = smoothstep(0.0, 0.05, min(bc_, 1.0 - bc_)); vec3 own_ = vPaint.rgb * phTint * (0.70 + 0.55 * hash(vec2(bd_, floor(s.x / 2.7 + hash(vec2(bd_, 1.0)))))) * (0.80 + 0.32 * grime) * phC * mix(0.12, 1.0, gap_); col = mix(col, own_, 0.95 * photo); h = mix(h, 0.008 * gap_, photo);'],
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
  faces: ['vO.xy', 'vO.zz'],                                           // the way its finest grain lies: across what it looks along, or the grain is drawn out into stripes there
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
    own_ *= (0.93 + ${f(o.cloud)} * (fbm(q.xy * 3.1 + q.zx * 1.7) - 0.5)) * mix(vec3(1.0), vec3(0.78, 0.76, 0.77), ${f(o.vein)} * vein_) * (1.0 + 0.10 * (fbm(${o.faces[0]} * 34.0 + ${o.faces[1]} * 21.0) - 0.5) + 0.10 * (1.0 - smoothstep(0.0008, 0.003, px)) * (noise(${o.faces[0]} * 420.0 + ${o.faces[1]} * 310.0) - 0.5));${o.stone ? `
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

// ---- wood and marble ----

// What furniture is made of. A board is cut from a trunk: its rings run through it, so a side shows them as long arches, its end as part of a round, and at a corner the two meet. Over that lies a real wood
// (sets/wood) for its pores and fibres. Marble is veined right through, and what lies a little under its polish shifts as one walks by. grained() below finds, once a room's file is there, what a board
// is, which way it was cut and where its middle is; a piece it has not seen (the door's leaf, what a room makes itself) goes by the place on it that it brought, along x. Of a pair the first is by day, the second after hours.
const TIMBER = {
  tint: [1, 1, 1], spread: 0.34,                                       // what is made of its paint's colour, and how far one board is from the next
  year: 0.0052, ring: 0.42, figure: 0.55, trunk: 0.09, wave: 1,        // a year's growth, metres; how dark the end of it is; how strongly some years are darker than others; how far from the heart it was cut, metres; how crooked the tree grew
  photo: 0.85, metres: 0.60, rough: null, coat: [0.55, 0.45],          // how strongly the real wood shows, and how wide its picture lies; how rough it is (or as its paint says), and how much of the room it shows
  worn: 0.6, dirt: 0.5,                                                // at its edges and where hands lie; low down and in patches
};
// How a thing was finished, for a room to begin from: { paints, ...MADE.polished }.
export const MADE = {
  polished: { ring: 0.34, figure: 0.85, year: 0.0042, rough: [0.29, 0.34], coat: [0.80, 0.60], worn: 0.40, dirt: 0.30 },      // a rich desk, a cabinet: oiled for years
  waxed: { rough: [0.42, 0.46], coat: [0.55, 0.45] },                  // chairs, tables, chests in use
  scrubbed: { tint: [1.45, 1.70, 2.10], ring: 0.50, figure: 0.30, rough: [0.70, 0.74], coat: [0.10, 0.10], worn: 0.85, dirt: 0.40 },      // a work table: washed with sand, never waxed
  hewn: { ring: 0.50, figure: 0.50, year: 0.0068, wave: 1.7, trunk: 0.07, metres: 0.80, rough: [0.84, 0.84], coat: [0.06, 0.06], worn: 0.50, dirt: 0.85 },      // beams, posts, a workshop's shelves
};
const BLOCK = {
  tint: [1, 1, 1], spread: 0.10, scale: 3.6, cloud: [0.80, 1.10],      // how close its veins lie (more: closer), and how dark and how light its clouds are
  vein: [0.42, 0.40, 0.44], strong: 0.66, wide: 0.026, hair: 0.55,       // what a vein makes of its colour, how strongly, how wide; the fine ones
  pale: [1.18, 1.16, 1.12], chips: [2.3, 0.55, 0.75],                  // what its pale places make of it, how close they lie (more: closer), and from where to where they come in: near each other, and they are chips
  fleck: 0,                                                            // crystals: how many of the largest fit in a metre (0: none). They take pale, and chips are then left out
  deep: 0.007, rough: [0.30, 0.38], coat: [0.55, 0.40], dirt: 0.6,     // how deep under its polish the veins lie, metres; dirt: along its foot, under what juts out, in patches
};
// The stones a town like this one bought, for a room to begin from as well: { paints, ...STONES.verde }. near: [[x, z], ...] keeps it to what stands at those places; the rest of that paint is a wall's.
export const STONES = {
  marble: {},
  giallo: { scale: 3.2, cloud: [0.72, 1.16], vein: [0.36, 0.20, 0.26], strong: 0.85, hair: 0.45, pale: [1.25, 1.45, 2.10], rough: [0.26, 0.34], coat: [0.65, 0.45] },
  verde: { scale: 5.2, cloud: [0.50, 1.25], vein: [3.2, 2.1, 2.4], strong: 0.60, wide: 0.030, hair: 0.60, pale: [1.30, 1.22, 1.25], rough: [0.24, 0.30], coat: [0.75, 0.55], dirt: 0.4 },      // dark, in a net of pale veins
  porphyry: { scale: 5.0, cloud: [0.82, 1.14], vein: [0.62, 0.55, 0.58], strong: 0.30, hair: 0.10, pale: [3.0, 10.0, 8.6], fleck: 130, rough: [0.22, 0.28], coat: [0.75, 0.55], dirt: 0.4 },      // no veins to speak of: pale crystals, few of them large
  pavon: { scale: 3.4, cloud: [0.84, 1.12], vein: [0.50, 0.33, 0.45], strong: 0.72, wide: 0.026, hair: 0.60 },      // white, and a purple run through it
};
const SOLID = `
float solid(vec3 p) { float k = floor(p.z); float g = p.z - k; return mix(noise(p.xy + k * vec2(37.0, 17.0)), noise(p.xy + (k + 1.0) * vec2(37.0, 17.0)), g * g * (3.0 - 2.0 * g)); }
`;
const STUFF = `
vec3 wayOf(float k) { vec2 e = vec2(mod(k, 63.0), floor(k / 63.0)) / 31.0 - 1.0; vec3 g = vec3(e, 1.0 - abs(e.x) - abs(e.y)); if (g.z < 0.0) g.xy = (1.0 - abs(g.yx)) * vec2(g.x >= 0.0 ? 1.0 : -1.0, g.y >= 0.0 ? 1.0 : -1.0); return normalize(g); }
`;
const pair = (v, now) => (Array.isArray(v) ? v[now] : v);
// What a room set for each of its rules stands in numbers (settings() below) and not in the text, so that all of them have one shader for it: seven times four a rule, the last of them which sort it is.
const [RULES, EACH] = [10, 7];
const at = (k) => 'uRule[rule * ' + EACH + ' - ' + (EACH - k) + ']';
const MADE_OF = `int rule = int(vKind.w + 0.5); vec4 sort_ = rule > 0 ? ${at(6)} : vec4(0.0); bool wooden_ = sort_.x == 1.0; bool blocked_ = !mapped && !toned && sort_.x == 2.0 && (sort_.y == 0.0 || vUv2.x > 4000.0); bool made = wooden_ || blocked_;`;
const TIMBERED = `
  if (wooden_) {
    vec4 a0_ = ${at(0)}; vec4 a1_ = ${at(1)}; vec4 a2_ = ${at(2)}; vec4 a3_ = ${at(3)};
    vec3 tint_ = a0_.rgb; float spread_ = a0_.a; float year_ = a1_.x; float ring_ = a1_.y; float figure_ = a1_.z; float trunk_ = a1_.w; float wave_ = a2_.x; float lay_ = a2_.y; float wide_ = a2_.z; float rough_ = a2_.w < 0.0 ? vPaint.a : a2_.w; float coat_ = a3_.x; float worn_ = a3_.y; float dirt_ = a3_.z;
    float sd_ = seed; vec3 look_ = normalize(vNo); float al; vec2 q; vec2 da; vec2 qx; vec2 qy; float end_ = 0.0; float turned_ = 0.0; vec3 g_ = vec3(0.0); vec3 b_ = vec3(0.0); vec3 c_ = vec3(0.0);
    if (mapped || vUv2.x > 4000.0) {
      g_ = !mapped ? wayOf(floor(vUv2.x - 4095.5)) : vOwn.y < 0.7 ? vec3(1.0, 0.0, 0.0) : vOwn.y < 0.9 ? vec3(0.0, 1.0, 0.0) : vOwn.y > 1.1 || (an.x > an.z && an.x > an.y) ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
      b_ = normalize(cross(g_, abs(g_.y) > 0.9 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0))); c_ = cross(g_, b_); al = dot(vO, g_); q = vec2(dot(vO, b_), dot(vO, c_));
      if (!mapped) { float k_ = floor(vUv2.y - 4095.5); q = mod(q - vec2(mod(k_, 512.0), floor(k_ / 512.0)) / 128.0 + 2.0, 4.0) - 2.0; }
      da = vec2(dot(ox_, g_), dot(oy_, g_)); qx = vec2(dot(ox_, b_), dot(ox_, c_)); qy = vec2(dot(oy_, b_), dot(oy_, c_));
      end_ = smoothstep(0.80, 0.93, abs(dot(look_, g_))); vec2 to_ = abs(vec2(dot(look_, b_), dot(look_, c_))); turned_ = smoothstep(0.35, 0.65, to_.x / (to_.x + to_.y + 1e-4));
    } else { al = s.x; q = vec2(s.y, 0.04); da = vec2(sx.x, sy.x); qx = vec2(sx.y, 0.0); qy = vec2(sy.y, 0.0); }
    float dot_ = max(length(vec3(da.x, qx)), length(vec3(da.y, qy))); float ac_ = mix(q.x, q.y, step(0.5, turned_)); px = dot_ + 1e-5; s = vec2(al, ac_ + 0.37 * step(0.5, turned_));
    // Its rings: how far from the heart of the tree a spot was, the tree a little crooked.
    float round_ = 6.2832 * fract(sd_ * 7.7); vec2 w_ = q - trunk_ * (0.30 + 1.2 * fract(sd_ * 13.3)) * vec2(cos(round_), sin(round_));
    w_ += 0.036 * wave_ * (vec2(noise(vec2(al * 0.75 + sd_ * 91.0, 2.5)), noise(vec2(al * 0.75 + sd_ * 57.0, 6.5))) - 0.5) + 0.005 * wave_ * (noise(vec2(al * 4.0 + sd_ * 31.0, (q.x + q.y) * 20.0)) - 0.5);
    float r_ = max(length(w_), 0.001); vec2 out_ = w_ / r_; float years_ = r_ / year_ + 0.8 * noise(vec2(r_ * 70.0, sd_ * 40.0)); float rate_ = length(vec2(dot(out_, qx), dot(out_, qy))) / year_;
    float late_ = fract(years_); late_ = mix(0.42, smoothstep(0.10, 0.80, late_) * (1.0 - smoothstep(0.88, 1.0, late_)), 1.0 - smoothstep(0.22, 0.75, rate_)); float broad_ = mix(0.5, 0.62 * noise(vec2(years_ * 0.17 + sd_ * 71.0, al * 0.30)) + 0.38 * noise(vec2(years_ * 0.47 + sd_ * 23.0, al * 0.55)), 1.0 - smoothstep(0.8, 2.4, rate_));
    float patch_ = 0.66 * noise(vec2(al * 1.3, ac_ * 3.1) + sd_ * 19.0) + 0.34 * noise(vec2(al * 3.7, ac_ * 8.3) + sd_ * 7.0);
    vec3 own_ = vPaint.rgb * tint_ * (1.0 + spread_ * (fract(sd_ * 5.3) - 0.5)) * mix(vec3(1.0), vec3(1.05, 0.97, 0.90), 2.0 * spread_ * (fract(sd_ * 17.9) - 0.5)) * (1.0 + 0.24 * (patch_ - 0.5));
    own_ *= (1.0 + 0.30 * ring_) * mix(vec3(1.0), vec3(0.42, 0.35, 0.30), ring_ * late_) * (1.0 + figure_ * 1.5 * (broad_ - 0.5));
    // The real wood over it, on the side it looks to; on something turned from one into the other.
    vec3 real_ = vec3(0.0); float slope_ = 0.0; vec2 from_ = vec2(sd_ * 7.0, sd_ * 3.7);
    if (turned_ < 0.99) { vec2 at_ = vec2(al, q.x) / wide_ + from_; vec2 gx = vec2(da.x, qx.x) / wide_; vec2 gy = vec2(da.y, qy.x) / wide_; vec3 a_ = textureGrad(uColour_wood, at_, gx, gy).rgb; real_ += a_ * (1.0 - turned_); if (turned_ < 0.5 && px < 0.004) slope_ = dot(textureGrad(uColour_wood, at_ + vec2(0.0, 0.0024), gx, gy).rgb - a_, vec3(4.3)); }
    if (turned_ > 0.01) { vec2 at_ = vec2(al, q.y) / wide_ + from_; vec2 gx = vec2(da.x, qx.y) / wide_; vec2 gy = vec2(da.y, qy.y) / wide_; vec3 a_ = textureGrad(uColour_wood, at_, gx, gy).rgb; real_ += a_ * turned_; if (turned_ >= 0.5 && px < 0.004) slope_ = dot(textureGrad(uColour_wood, at_ + vec2(0.0, 0.0024), gx, gy).rgb - a_, vec3(4.3)); }
    real_ = mix(vec3(1.0), pow(max(real_, 0.001) / ${v3(SETS.wood.mean)}, vec3(lay_)), uPhotos); float pore_ = 1.0 - smoothstep(0.35, 0.85, dot(real_, vec3(0.3333)));
    vec3 across_ = own_; if (end_ > 0.01) { float cut_ = px > 0.0025 ? 0.0 : noise(q * 900.0) * (1.0 - smoothstep(0.0006, 0.0025, px)); across_ = own_ * mix(vec3(1.0), vec3(0.60, 0.54, 0.50), ring_ * late_) * (0.66 + 0.22 * (cut_ - 0.3)) * (1.0 - 0.45 * smoothstep(0.80, 0.90, noise(out_ * 7.0 + sd_ * 50.0)) * smoothstep(0.004, 0.03, r_)); }      // an end: rounds, the mouths of its pores, a crack or two toward the heart
    own_ = mix(own_ * real_, across_, end_);
    // Hands and time.
    float hand_ = smoothstep(0.80, 0.95, n0.y) * smoothstep(0.30, 0.42, p.y) * smoothstep(1.32, 1.18, p.y) * smoothstep(0.62, 0.36, patch_); float rub_ = edge > 0.01 ? worn_ * edge * (0.55 + 0.45 * noise(vec2(al * 14.0, ac_ * 9.0) + sd_ * 5.0)) : 0.0;
    own_ = mix(own_, own_ * vec3(1.30, 1.26, 1.20) + 0.008, 0.55 * worn_ * hand_); own_ = mix(own_, own_ * 1.70 + 0.020, rub_);
    float foul_ = dirt_ * max(0.55 * smoothstep(0.52, 0.80, patch_), 0.60 * smoothstep(0.32, 0.0, p.y + 0.16 * patch_)); own_ *= mix(vec3(1.0), vec3(0.50, 0.44, 0.40), foul_ * (1.0 - rub_));
    col = mix(own_, vec3(0.03, 0.025, 0.022), 0.6 * soot * smoothstep(1.9, 3.4, p.y)); metal = 0.0; h = 0.0; deep = 1.0;
    rough = rough_ * (1.0 - 0.22 * worn_ * max(hand_, edge)) + 0.12 * foul_ + 0.20 * pore_ + 0.18 * end_ + 0.05 * (0.5 - late_); coat = coat_ * (1.0 - 0.55 * pore_) * (1.0 - 0.7 * end_) * (1.0 - 0.5 * foul_);
    tilt_ = (mix(b_, c_, step(0.5, turned_)) * clamp(-slope_ * 0.30 * lay_, -0.35, 0.35) * uPhotos * (1.0 - smoothstep(0.0010, 0.0040, px)) + g_ * 0.055 * (broad_ - 0.5)) * (1.0 - end_);
  }`;
const BLOCKED = `
  if (blocked_) {
    vec4 a0_ = ${at(0)}; vec4 a1_ = ${at(1)}; vec4 a2_ = ${at(2)}; vec4 a3_ = ${at(3)}; vec4 a4_ = ${at(4)}; vec4 a5_ = ${at(5)};
    vec3 tint_ = a0_.rgb; float spread_ = a0_.a; float scale_ = a1_.x; float low_ = a1_.y; float high_ = a1_.z; float strong_ = a1_.w; vec3 vein_ = a2_.rgb; float wide_ = a2_.w; vec3 pale_ = a3_.rgb; float hair_ = a3_.w; vec3 chips_ = a4_.rgb; float fleck_ = a4_.w; float under_ = a5_.x; float rough_ = a5_.y; float coat_ = a5_.z; float dirt_ = a5_.w;
    float dot_ = max(length(ox_), length(oy_)); px = dot_ + 1e-5; float blur_ = dot_ * scale_; float sd_ = seed; vec3 in_ = vO + refract(way, n0, 0.66) * under_;      // where the eye meets what lies under the polish
    vec3 top_ = vO * scale_ + sd_ * vec3(37.0, 91.0, 53.0); vec3 m_ = in_ * scale_ + sd_ * vec3(37.0, 91.0, 53.0); s = vec2(vO.x + 0.7 * vO.z, vO.y + 0.4 * vO.z);
    float cloud_ = 0.65 * solid(m_ * 1.3 + 5.0) + 0.35 * noise(m_.xz * 2.9 + m_.y * vec2(2.1, 1.7)); float other_ = solid(m_ * 1.2 + 8.0); float jag_ = noise(m_.xy * 5.3 + m_.z * vec2(3.1, 4.7)) - 0.5;
    // A vein is a crack that filled: a sheet right through the block, bent a little, so on a side it is a line that runs on and never closes. Two sets of them cross.
    float line_ = abs(fract(dot(m_, vec3(0.50, 0.70, -0.51)) * 1.05 + 0.50 * (cloud_ + other_) + 0.12 * jag_ + sd_ * 13.0) - 0.5); float big_ = smoothstep(wide_ + blur_, wide_ * 0.15, line_) * smoothstep(0.24, 0.50, 1.0 - other_); big_ = max(big_, 0.30 * smoothstep(wide_ * 4.0 + blur_, 0.0, line_) * smoothstep(0.75, 0.45, other_));      // and the stone stained beside it
    float fine_ = 0.0; if (blur_ < 0.25) fine_ = smoothstep(0.030 + 2.7 * blur_, 0.006, abs(fract(dot(top_, vec3(-0.62, 0.45, 0.64)) * 2.6 + 0.8 * (cloud_ + other_) + 0.26 * jag_) - 0.5)) * (1.0 - smoothstep(0.05, 0.25, blur_)) * smoothstep(0.40, 0.64, cloud_);      // a hairline runs a while, and is lost
    vec3 own_ = vPaint.rgb * tint_ * (1.0 + spread_ * (fract(sd_ * 5.3) - 0.5)) * mix(low_, high_, smoothstep(0.22, 0.78, cloud_)); 
    if (fleck_ > 0.0) {                                                // a crystal to a cell, turned its own way and cut through where the face happens to meet it; then finer ones between
      float all_ = dot_ * fleck_; vec3 c1_ = vec3(1.0); const mat3 lattice_ = mat3(0.70, 0.52, -0.49, -0.17, 0.79, 0.59, 0.69, -0.33, 0.64);      // askew to every face, or they stand in rows
      if (all_ < 1.2) for (int i = 0; i < 2; i++) {
        float k_ = i == 0 ? 1.0 : 2.3; vec3 u_ = lattice_ * vO * fleck_ * k_ + sd_ * vec3(37.0, 91.0, 53.0) + 19.0 * float(i); vec3 e_ = floor(u_); vec2 t_ = e_.xy + e_.z * vec2(37.0, 17.0); float a_ = hash(t_); float b2_ = hash(t_ + 71.0); float t2_ = hash(t_ + 143.0);
        float big2_ = 0.07 + 0.40 * a_ * a_ * a_; vec3 d_ = fract(u_) - 0.5 - (0.5 - big2_) * (vec3(b2_, t2_, fract(a_ * 17.0)) * 2.0 - 1.0); float w1_ = 6.2832 * b2_; float w2_ = 6.2832 * t2_; d_.xy = mat2(cos(w1_), -sin(w1_), sin(w1_), cos(w1_)) * d_.xy; d_.yz = mat2(cos(w2_), -sin(w2_), sin(w2_), cos(w2_)) * d_.yz; d_ = abs(d_);
        float soft2_ = all_ * k_; float in2_ = smoothstep(0.55 * soft2_, -0.55 * soft2_, max(max(d_.x, 1.9 * d_.y + 0.35 * d_.x), 1.5 * d_.z + 0.25 * d_.x) - big2_) * (1.0 - smoothstep(0.35, 1.1, soft2_)) + 0.07 * smoothstep(0.35, 1.1, soft2_);
        c1_ = max(c1_, mix(vec3(1.0), pale_, in2_ * (0.35 + 0.65 * fract(t2_ * 7.0)) * step(0.25 + 0.35 * other_, fract(b2_ * 11.0))));
      } else c1_ = mix(vec3(1.0), pale_, 0.06);
      own_ *= c1_;
    } else { float chip_ = blur_ * chips_.x; own_ *= mix(vec3(1.0), pale_, mix(smoothstep(chips_.y - 0.5 * chip_, chips_.z + 0.5 * chip_, solid(m_ * chips_.x + 1.6 * other_ + 17.0)), 0.12, smoothstep(0.5, 1.5, chip_))); }
    own_ *= mix(vec3(1.0), vein_, strong_ * big_); own_ *= mix(vec3(1.0), mix(vein_, vec3(1.0), 0.35), hair_ * fine_); if (px < 0.008) own_ *= 1.0 + 0.09 * (1.0 - smoothstep(0.004, 0.008, px)) * (noise(s * 95.0) - 0.5) + (px < 0.003 ? 0.10 * (1.0 - smoothstep(0.0008, 0.003, px)) * (noise(s * 420.0) - 0.5) : 0.0);
    float patch_ = 0.66 * noise(s * 4.9 + sd_ * 31.0) + 0.34 * noise(s * 12.7 + sd_ * 11.0); float foot_ = vUv2.x > 4000.0 ? vO.y - ((vUv2.x - 4096.0) / 200.0 - 2.0) : 1.0; float foul_ = dirt_ * max(max(0.55 * smoothstep(0.55, 0.82, patch_), 0.80 * smoothstep(0.026, 0.0, foot_ + 0.012 * patch_) * step(abs(n0.y), 0.8)), 0.55 * smoothstep(-0.25, -0.75, n0.y));
    own_ *= mix(vec3(1.0), vec3(0.50, 0.43, 0.35), foul_); own_ = mix(own_, own_ * 1.16 + 0.012, edge * 0.8);
    col = own_; metal = 0.0; h = 0.0; deep = 1.0; rough = rough_ + 0.30 * foul_ + 0.05 * (patch_ - 0.5) + 0.06 * big_; coat = coat_ * (1.0 - 0.7 * foul_);
  }`;

// The text of both, for the shader all rooms share (look.js): the same letters whatever a room set. uHeld: a room that lays sets besides holds its slopes (photographed() below), and its boards go by those.
const HOLD = '{ float lx = 1.6 * length(dFdx(vP)) + 1e-6; float ly = 1.6 * length(dFdy(vP)) + 1e-6; sx *= min(1.0, lx / (length(sx) + 1e-9)); sy *= min(1.0, ly / (length(sy) + 1e-9)); }';
export const FURNITURE = {
  head: 'uniform sampler2D uColour_wood; uniform float uPhotos; uniform float uHeld; uniform vec4 uRule[' + RULES * EACH + '];\n' + STUFF + SOLID,
  made: MADE_OF,
  colours: '\n  vec3 tilt_ = vec3(0.0); vec3 ox_ = dFdx(vO); vec3 oy_ = dFdy(vO); vec2 sx = dFdx(s); vec2 sy = dFdy(s); if (uHeld > 0.5) ' + HOLD + TIMBERED + BLOCKED + '\n',
  leans: '\n  n = normalize(n + tilt_);\n',
};
const round = (v) => Number(f(v));                                     // as they stood in the text once: four places
function settings(lay, wood, stone, now) {
  const out = new Float32Array(RULES * EACH * 4);
  const three = (v) => (Array.isArray(v[0]) ? v[now] : v);
  const put = (rule, rows) => rows.forEach((row, k) => out.set(row.map(round), ((rule - 1) * EACH + k) * 4));
  wood.forEach((own, i) => {
    const o = { ...TIMBER, ...own };
    put(lay.length + i + 1, [[...three(o.tint), o.spread], [o.year, o.ring, o.figure, o.trunk], [o.wave, o.photo, o.metres, o.rough === null ? -1 : pair(o.rough, now)], [pair(o.coat, now), o.worn, o.dirt, 0], [], [], [1, 0, 0, 0]]);
  });
  stone.forEach((own, i) => {
    const o = { ...BLOCK, ...own };
    put(lay.length + wood.length + i + 1, [[...three(o.tint), o.spread], [o.scale, ...o.cloud, o.strong], [...o.vein, o.wide], [...o.pale, o.hair], [...o.chips, o.fleck], [o.deep, pair(o.rough, now), pair(o.coat, now), o.dirt], [2, o.near ? 1 : 0, 0, 0]]);
  });
  return out;
}

// What the furniture of a room is: each board by itself, whichever way it was cut, and each block of stone. A piece whose own grain is known goes by that (room.py laid()); of one that has none it runs the long way.
// It is written where such a corner kept its place on its piece, which nothing else reads: 4096 and more, the way of the grain (wayOf above) and the board's middle across it; of a stone, its foot and its top.
function grained(parts, wood, stone, near) {
  const ids = Object.keys(PAINTS);
  const is = ids.map((name) => (wood.has(name) ? 1 : stone.has(name) ? 2 : 0));
  const coded = (g) => {
    const l = Math.abs(g[0]) + Math.abs(g[1]) + Math.abs(g[2]);
    let [x, y] = [g[0] / l, g[1] / l];
    if (g[2] < 0) [x, y] = [(1 - Math.abs(y)) * (x >= 0 ? 1 : -1), (1 - Math.abs(x)) * (y >= 0 ? 1 : -1)];
    return Math.round((y + 1) * 31) * 63 + Math.round((x + 1) * 31);
  };
  const wayOf = (k) => {
    let [x, y] = [(k % 63) / 31 - 1, Math.floor(k / 63) / 31 - 1];
    const z = 1 - Math.abs(x) - Math.abs(y);
    if (z < 0) [x, y] = [(1 - Math.abs(y)) * (x >= 0 ? 1 : -1), (1 - Math.abs(x)) * (y >= 0 ? 1 : -1)];
    const l = Math.hypot(x, y, z);
    return [x / l, y / l, z / l];
  };
  const longest = (T) => {                                             // the way most of what was summed up in T lies, and how much of it does
    let v = [T[0], T[3], T[5]].map((d, i, all) => (d === Math.max(...all) ? 1 : 0.13 + 0.05 * i));
    let l = 0;
    for (let k = 0; k < 24; k += 1) {
      v = [T[0] * v[0] + T[1] * v[1] + T[2] * v[2], T[1] * v[0] + T[3] * v[1] + T[4] * v[2], T[2] * v[0] + T[4] * v[1] + T[5] * v[2]];
      l = Math.hypot(...v) || 1;
      v = v.map((c) => c / l);
    }
    const most = v.findIndex((c) => Math.abs(c) > 0.9992);
    return { way: most < 0 ? v : [0, 1, 2].map((k) => Number(k === most)), sure: l / (T[0] + T[3] + T[5] || 1) };
  };
  for (const { geometry, position: at0 } of parts) {
    const [P, U, O, X] = [geometry.attributes.position, geometry.attributes.uv, geometry.attributes.aOwn, geometry.index].map((a) => a.array);
    const up = new Int32Array(X.length / 3).map((_, i) => i);
    const top = (i) => { while (up[i] !== i) { up[i] = up[up[i]]; i = up[i]; } return i; };
    const spots = new Int32Array(P.length / 3).fill(-1);
    for (let from = 0; from < X.length;) {
      const [paint, seed, flag] = [O[X[from] * 4], O[X[from] * 4 + 1], O[X[from] * 4 + 2]];
      let to = from;
      while (to < X.length && O[X[to] * 4] === paint && O[X[to] * 4 + 1] === seed && O[X[to] * 4 + 2] === flag) to += 3;
      if (!is[paint] || flag > 1.5) { from = to; continue; }
      const at = new Map();                                            // corners at one spot are one, and two triangles with a side in common are of one board; four have it where two boards touch
      const edges = new Map();
      for (let i = from; i < to; i += 1) {
        const v = X[i];
        if (spots[v] >= 0) continue;
        const spot = (Math.round(P[v * 3] * 1000) + 262144) * 8589934592 + (Math.round(P[v * 3 + 1] * 1000) + 8192) * 524288 + Math.round(P[v * 3 + 2] * 1000) + 262144;
        const first = at.get(spot);
        if (first === undefined) { at.set(spot, v); spots[v] = v; } else spots[v] = first;
      }
      const thin = (i) => { const [a, b, c] = [spots[X[i]], spots[X[i + 1]], spots[X[i + 2]]]; return a === b || b === c || a === c; };
      for (let i = from; i < to; i += 3) {
        if (thin(i)) continue;
        for (let k = 0; k < 3; k += 1) {
          const [a, b] = [spots[X[i + k]], spots[X[i + ((k + 1) % 3)]]];
          const side = a < b ? a * 65536 + b : b * 65536 + a;
          const met = edges.get(side);
          if (met === undefined) edges.set(side, i / 3); else edges.set(side, met >= 0 ? -1 - met * 4194304 - i / 3 : -Infinity);
        }
      }
      for (const met of edges.values()) if (met < 0 && met > -Infinity) { const both = -1 - met; up[top(both % 4194304)] = top(Math.floor(both / 4194304)); }
      const boards = new Map();
      for (let i = from; i < to; i += 3) {
        if (thin(i)) continue;
        const k = top(i / 3);
        let b = boards.get(k);
        if (!b) boards.set(k, b = { corners: new Set(), low: [1e9, 1e9, 1e9], high: [-1e9, -1e9, -1e9], T: [0, 0, 0, 0, 0, 0], C: [0, 0, 0, 0, 0, 0], M: [0, 0, 0], area: 0, square: 0 });
        const [a, c, d] = [X[i], X[i + 1], X[i + 2]];
        const [e1, e2] = [c, d].map((v) => [0, 1, 2].map((j) => P[v * 3 + j] - P[a * 3 + j]));
        const n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
        const l = Math.hypot(...n);
        for (const v of [a, c, d]) { b.corners.add(v); for (let j = 0; j < 3; j += 1) { const w = P[v * 3 + j]; if (w < b.low[j]) b.low[j] = w; if (w > b.high[j]) b.high[j] = w; } }
        if (l < 1e-9 || is[paint] === 2) continue;
        b.area += l;
        if (Math.max(Math.abs(n[0]), Math.abs(n[1]), Math.abs(n[2])) > 0.985 * l) b.square += l;
        const mid = [0, 1, 2].map((j) => P[a * 3 + j] + (e1[j] + e2[j]) / 3);
        for (let j = 0, t = 0; j < 3; j += 1) { b.M[j] += mid[j] * l; for (let m = j; m < 3; m += 1, t += 1) b.C[t] += mid[j] * mid[m] * l; }
        if (flag > 0.5) continue;
        const [u1, u2] = [U[c * 2] - U[a * 2], U[d * 2] - U[a * 2]];      // which way over the triangle its place along the grain grows
        const g = [0, 1, 2].map((j) => u1 * (e2[(j + 1) % 3] * n[(j + 2) % 3] - e2[(j + 2) % 3] * n[(j + 1) % 3]) + u2 * (n[(j + 1) % 3] * e1[(j + 2) % 3] - n[(j + 2) % 3] * e1[(j + 1) % 3]));
        const s = Math.hypot(...g);
        if (s > 0.2 * l * l) for (let j = 0, t = 0; j < 3; j += 1) for (let m = j; m < 3; m += 1, t += 1) b.T[t] += (g[j] * g[m] * l) / (s * s);
      }
      for (const b of boards.values()) {
        const mid = [0, 1, 2].map((j) => (b.low[j] + b.high[j]) / 2);
        const own = (((seed * 7.31 + mid[0] * 3.17 + mid[1] * 5.71 + mid[2] * 1.93) % 1) + 1) % 1;
        if (is[paint] === 2) {
          if (flag > 0.5 || (near[ids[paint]] && !near[ids[paint]].some(([x, z]) => Math.hypot(mid[0] + at0.x - x, mid[2] + at0.z - z) < 0.30))) continue;
          const [foot, head] = [b.low[1], b.high[1]].map((y) => 4096 + Math.round((y + 2) * 200));
          for (const v of b.corners) { U[v * 2] = foot; U[v * 2 + 1] = head; O[v * 4 + 1] = own; }
          continue;
        }
        const told = longest(b.T);
        const long = [0, 1, 2].map((j) => b.high[j] - b.low[j]);
        let way = told.way;
        if (b.T[0] + b.T[3] + b.T[5] > 0.2 * b.area) { if (told.sure < 0.72) continue; }      // it was bent, and its grain with it: its own place on it says more
        else if (b.square > 0.5 * b.area) { const most = Math.max(...long); const k = long[1] > 0.87 * most ? 1 : long.indexOf(most); way = [0, 1, 2].map((j) => Number(j === k)); }
        else { const m = b.M.map((c) => c / b.area); way = longest(b.C.map((c, t) => c / b.area - m[[0, 0, 0, 1, 1, 2][t]] * m[[0, 1, 2, 1, 2, 2][t]])).way; }
        if (flag > 0.5) { const k = way.map(Math.abs); const tag = [0.6, 0.8, 1.2][k.indexOf(Math.max(...k))]; for (const v of b.corners) { O[v * 4 + 2] = tag; O[v * 4 + 1] = own; } continue; }
        const code = coded(way);
        const g = wayOf(code);
        const side = Math.abs(g[1]) > 0.9 ? [0, g[2], -g[1]] : [-g[2], 0, g[0]];      // as the shader has them: g x X, or g x Y
        const l = Math.hypot(...side);
        const B = side.map((c) => c / l);
        const C = [g[1] * B[2] - g[2] * B[1], g[2] * B[0] - g[0] * B[2], g[0] * B[1] - g[1] * B[0]];
        const span = [1e9, -1e9, 1e9, -1e9];
        for (const v of b.corners) {
          const [q, r] = [B, C].map((a) => a[0] * P[v * 3] + a[1] * P[v * 3 + 1] + a[2] * P[v * 3 + 2]);
          span[0] = Math.min(span[0], q); span[1] = Math.max(span[1], q); span[2] = Math.min(span[2], r); span[3] = Math.max(span[3], r);
        }
        const [mq, mr] = [(span[0] + span[1]) / 2, (span[2] + span[3]) / 2].map((c) => Math.round(((((c % 4) + 4) % 4) * 128)) % 512);
        for (const v of b.corners) { U[v * 2] = 4096 + code; U[v * 2 + 1] = 4096 + mq + 512 * mr; O[v * 4 + 1] = own; }
      }
      from = to;
    }
  }
}

export function photographed({ day = true, lay = [], wood = [], stone = [], painting = null, scans = [], head: own = '', laid = '', everywhere = '', over = [] }) {
  const names = [...new Set([...lay.map((l) => l.set), ...(wood.length ? ['wood'] : []), ...scans.map((s) => s.stone).filter(Boolean)])];
  const files = { ...(painting && { uPainting: { file: painting + '/color.webp', srgb: true } }), ...Object.fromEntries(scans.map((s, i) => ['uScan' + i, { file: s.scan + '/relief.webp', round: true }])) };
  for (const n of names) {
    files['uColour_' + n] = { file: n + '/color.webp', srgb: true, round: true };
    if (!SETS[n].pores && lay.some((l) => l.set === n)) files['uRelief_' + n] = { file: n + '/relief.webp', round: true };
  }
  const rule = {};
  const known = (p) => { if (!(p in PAINTS)) throw new Error('no paint is called ' + p); return p; };
  [...lay, ...wood, ...stone].forEach((l, i) => { for (const p of l.paints) rule[known(p)] = i + 1; });
  const now = day ? 0 : 1;
  if (lay.length + wood.length + stone.length > RULES) throw new Error('more than ' + RULES + ' rules');
  // Of such pieces the room's own shader has the code of wood, of stone, or of both: what is among them.
  const among = (list) => list.some((o) => o.paints.some((p) => over.includes(PAINTS[p][3])));
  const [boards, blocks] = [among(wood), among(stone)];
  const mixed = boards || blocks;
  const heads = scans.map((s, i) => scanned(s, i, day)).join('');
  const head = Object.keys(files).map((u) => 'uniform sampler2D ' + u + ';').join(' ') + ' uniform float uPhotos; float photo = 1.0;\n' + GIVEN + (mixed ? 'uniform vec4 uRule[' + RULES * EACH + '];\n' + (boards ? STUFF : '') + (blocks ? SOLID : '') : '') + own;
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
      + (l.tint ? ' phTint = ' + v3(l.tint) + ';' : '') + ' }';
  };
  const worn = new Set(lay.flatMap((l) => l.paints.map((p) => PAINTS[p][3])));
  const instead = (some) => INSTEAD.map(([kinds, code]) => [kinds.filter((k) => worn.has(k) && some.includes(k)), code]).filter(([kinds]) => kinds.length)
    .map(([kinds, code]) => 'if (rule > 0 && rule <= ' + lay.length + ' && (' + kinds.map((k) => 'kind == ' + KIND[k]).join(' || ') + ')) { ' + code() + ' }').join('\n  else ');
  // Where a spot's place on its piece jumps (a corner, a board's end) its slope on the screen is not the piece's: held to what the piece itself does there.
  // The boards and blocks are drawn by the shader all rooms share (FURNITURE), but in a room that lays something of its own over some of them too.
  const PLAINLY = 'int rule = int(vKind.w + 0.5); const bool made = false;';
  const wears = (some) => lay.map((l, i) => [l, i + 1]).filter(([l]) => l.paints.some((p) => some.includes(PAINTS[p][3])));
  const layed = (some) => (!lay.length ? '' : ' vec3 phC = vec3(1.0); vec3 phR = vec3(0.5); float phRough = 1.0; vec2 phLean = vec2(0.0); vec3 phTint = vec3(1.0); vec2 sx = dFdx(s); vec2 sy = dFdy(s);'
    + ' ' + HOLD + '\n  '
    + wears(some).map(([l, i]) => 'if (rule == ' + i + ') ' + read(l)).join('\n  else ')
    + '\n  photo *= uPhotos; if (rule > 0 && rule <= ' + lay.length + ') { col *= mix(vec3(1.0), phC, photo); rough *= mix(1.0, phRough, photo); }\n  ' + instead(some) + '\n');
  const furnished = (slopes) => (mixed ? '\n  vec3 tilt_ = vec3(0.0); vec3 ox_ = dFdx(vO); vec3 oy_ = dFdy(vO);' + (slopes ? '' : ' vec2 sx = dFdx(s); vec2 sy = dFdy(s);' + (lay.length ? ' ' + HOLD : '')) + (boards ? TIMBERED : '') + (blocks ? BLOCKED : '') : '') + '\n';
  const busts = (heads && '  bool bust_ = false; vec3 cast_ = n0; float true_ = 0.0; vec3 ex_ = dFdx(vP); vec3 ey_ = dFdy(vP);      // these outside of every branch, or hairlines show along the triangles' + heads);
  const layedLeans = (!lay.length ? '' : '\n  if (rule > 0 && rule <= ' + lay.length + ') { vec3 pt = r1 * sx.x + r2 * sy.x; vec3 pb = r1 * sx.y + r2 * sy.y; n = normalize(n + (pt * phLean.x + pb * phLean.y) * photo * inversesqrt(max(max(dot(pt, pt), dot(pb, pb)), 1e-20))); }\n');
  // Which kinds each of these is for; and the code for a shader that has these kinds and no others: nothing in it that none of them asks for.
  // Each piece of laid says by kind what it is for; or else it goes by place, on the kinds of over.
  const named = (piece) => [...piece.matchAll(/kind == (\d+)/g)].map(([, k]) => Object.keys(KIND).find((name) => KIND[name] === Number(k)));
  const laidBy = [laid].flat().filter(Boolean).map((piece) => { const on = named(piece); return [on.length ? on : over, piece]; });
  if (laidBy.some(([on]) => !on.length)) throw new Error('what is laid names no kind');
  const laidOn = [...new Set(laidBy.flatMap(([on]) => on))];
  const ties = [...laidBy.map(([on]) => on), mixed ? over : []].filter((t) => t.length);
  function code(kinds) {
    const has = (list) => list.some((k) => kinds.includes(k));
    const [a, b, d] = [has([...worn]), !!heads && has(['carved']), mixed && has(over)];
    return { made: d ? MADE_OF : PLAINLY, colours: (a ? layed(kinds) : '') + (d ? furnished(a) : '') + (b ? busts : '') + laidBy.filter(([on]) => has(on)).map(([, piece]) => piece).join('') + everywhere, leans: (a ? layedLeans : '') + (d ? FURNITURE.leans : '') + (b ? '  if (bust_) n = normalize(mix(n, cast_, true_));\n' : '') };
  }

  async function load(ctx, uniforms) {
    const come = async ({ file }) => {
      const res = await fetch(import.meta.env.BASE_URL + FROM + file);
      if (!res.ok) throw new Error(file + ' ' + res.status);
      return createImageBitmap(await res.blob(), { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    };
    const all = await Promise.allSettled(Object.values(files).map(come));
    const lost = all.find((a) => a.status === 'rejected');
    if (lost) { console.warn('world: a photograph did not come, and the room stands as it is painted', lost.reason); return; }
    for (const [i, [name, { srgb, round }]] of Object.entries(files).entries()) uniforms[name].value = await strips(ctx, all[i].value, { colour: !!srgb, round: !!round, anisotropy: 8 });
    uniforms.uPhotos.value = 1;
  }
  return {
    rule, head, code, ties, load, over, laidOn,
    // whether a corner of a rule's paint is of the shared wood (1) or stone (2), by its numbers in the file, as MADE_OF has it
    sort: (k, flag, u) => (k > lay.length && k <= lay.length + wood.length ? 1 : k > lay.length + wood.length && flag <= 0.5 && (!stone[k - 1 - lay.length - wood.length].near || u > 4000) ? 2 : 0),
    grained: (parts) => grained(Object.values(parts), new Set(wood.flatMap((o) => o.paints)), new Set(stone.flatMap((o) => o.paints)), Object.fromEntries(stone.flatMap((o) => (o.near ? o.paints.map((p) => [p, o.near]) : [])))),
    uniforms: () => ({ uPhotos: { value: 0 }, uHeld: { value: lay.length ? 1 : 0 }, uRule: { value: settings(lay, wood, stone, now) }, ...Object.fromEntries(Object.keys(files).map((u) => [u, { value: null }])) }),
    dispose(uniforms) { for (const u of Object.keys(files)) uniforms[u].value?.dispose(); },
  };
}
