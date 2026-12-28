// Photographs laid over what a room is painted with: sets of a real wood or marble (its colour, the way its surface leans, how rough it is), an old
// painting, and the surface of a scanned head. Only a room whose LOOK asks for them (LOOK.photos, domus.js) has any of this in its shader or fetches a byte of it;
// where each comes from, and that it is free to use, is in world-models/town/SOURCES.md, and scripts/make-photos.py made the files.
//
//   photographed({ lay, pictures, scans, laid, turned })   what LOOK.photos holds
//     lay        [{ set, paints, metres, colour, relief, rough, tint, sheen, mixed, rows, cells }]   which paints (paints.js) wear which set: metres, how wide one picture of it lies;
//                colour, relief, rough: how strongly each shows. A set goes on as how far it strays from its own mean, so a paint keeps the colour it has and what is
//                drawn on it, but for one thing: under a photographed wood or stone the drawn grain is taken off (INSTEAD below), for two grains across each other are
//                neither. Joints, wear and the paint's tone stay. tint: the paint's colour made that much of itself (a whiter marble). sheen: how rough a stone is rubbed.
//                mixed: laid twice, turned, by a slow noise, so that a wide floor or wall does not repeat. rows: the width of boards, each cut from elsewhere in it. cells: the same for panels,
//                each turned its own way too, as shader code for which panel a spot (s) is in
//     pictures   { uPainting: { file, srgb } }   pictures of the room's own, by the name its own shader code (LOOK.pictures.kinds) reads them by
//     scans      [{ picture, paint, high, gaze, stone }]   heads from scan.py: which of pictures is its surface, the paint it alone wears, how tall it is and which way it looks (radians, as it stands
//                in the room's script); stone: a set whose colour shows faintly in it
//     photo      in the shader, how much of a set shows on a spot: 1, unless the room's own code has lowered it there (a white cube in a floor)
//     laid, turned   shader code of the room's own: where colour and roughness are done, and where the way the surface looks (n) is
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

// A scanned head: its few triangles take the way its surface looks, and how deep it lies there, from the scan itself, laid out round its axis (scan.py). What the picture does not
// see (a neck behind a lock of hair) it says by its blue, how far from the axis it saw, and there the corners' own way holds, which scan.py took from the scan too.
const scanned = ({ picture, high, gaze, stone }, id) => ({
  laid: '\n  if (int(vKind.w + 0.5) == ' + id + ') { bust_ = true;'
    + '\n    float r2_ = max(dot(vO.xz, vO.xz), 1e-5); float turn_ = atan(vO.x, vO.z); vec2 at_ = vec2(fract(0.5 + (turn_ - ' + f(gaze) + ') / 6.2831853), vO.y / ' + f(high) + ');'
    + '\n    vec3 ox = dFdx(vO); vec3 oy = dFdy(vO); vec2 gx = vec2((vO.z * ox.x - vO.x * ox.z) / r2_ / 6.2831853, ox.y / ' + f(high) + '); vec2 gy = vec2((vO.z * oy.x - vO.x * oy.z) / r2_ / 6.2831853, oy.y / ' + f(high) + ');'
    + '\n    vec3 m_ = textureGrad(' + picture + ', at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));'
    + '\n    cast_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); true_ = smoothstep(0.10, 0.50, dot(cast_, n0)) * (1.0 - smoothstep(0.004, 0.009, abs(m_.z * 0.16 - sqrt(r2_)))) * uPhotos;'
    + (stone ? '\n    col *= mix(vec3(1.0), pow(textureGrad(uColour_' + stone + ', vO.zy * 1.9 + 0.3, ox.zy * 1.9, oy.zy * 1.9).rgb / ' + v3(SETS[stone].mean) + ', vec3(0.55)), 0.8 * uPhotos);' : '')
    // look.js darkens a carved thing by which way its corners look: here by which way its surface does, or a curl is shaded in flats
    + '\n    vec3 fine_ = normalize(mix(n0, cast_, true_)); vec2 form_ = 0.5 + 0.5 * vec2(dot(vec3(abs(n0.x), n0.y, abs(n0.z)), vec3(0.355, 0.865, 0.355)), dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)));'
    + '\n    form_ = smoothstep(vec2(0.24), vec2(0.88), form_); col *= mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.y) / mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.x);'
    + '\n    float deep_ = 0.5 + (textureLod(' + picture + ', at_, 1.6).b - textureLod(' + picture + ', at_, 5.0).b) * 0.16 / 0.0150; deep_ = mix(max(tone_, 0.55 - 40.0 * (sqrt(r2_) - 0.045)), clamp(deep_, 0.0, 1.0), 0.85 * true_ * smoothstep(0.030, 0.055, sqrt(r2_)));      // hollows, from the same picture: how much nearer the axis a spot is than what is round it. Its crown, where the picture runs together, has none'
    + '\n    col *= mix(vec3(1.0), mix(vec3(0.40, 0.35, 0.31), vec3(1.10), smoothstep(0.10, 0.62, deep_)), 0.85 * uPhotos);'
    + '\n  }\n',
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
});

export function photographed({ lay, pictures = {}, scans = [], laid = '', turned = '' }) {
  const names = [...new Set([...lay.map((l) => l.set), ...scans.map((s) => s.stone).filter(Boolean)])];
  const files = { ...pictures };
  for (const n of names) {
    files['uColour_' + n] = { file: n + '/color.webp', srgb: true, round: true };
    if (!SETS[n].pores) files['uRelief_' + n] = { file: n + '/relief.webp', round: true };
  }
  const rule = {};
  const known = (p) => { if (!(p in PAINTS)) throw new Error('no paint is called ' + p); return p; };
  lay.forEach((l, i) => { for (const p of l.paints) rule[known(p)] = i + 1; });
  const heads = scans.map((s, i) => scanned(s, 100 + i));               // no set of lay is theirs
  for (const [i, s] of scans.entries()) rule[known(s.paint)] = 100 + i;
  const head = Object.keys(files).map((u) => 'uniform sampler2D ' + u + ';').join(' ') + ' uniform float uPhotos; float photo = 1.0;\n';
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
    + (heads.length ? '  bool bust_ = false; vec3 cast_ = n0; float true_ = 0.0;' + heads.map((s) => s.laid).join('') : '') + laid;
  const leans = '\n  if (rule > 0) { vec3 pt = r1 * sx.x + r2 * sy.x; vec3 pb = r1 * sx.y + r2 * sy.y; n = normalize(n + (pt * phLean.x + pb * phLean.y) * photo * inversesqrt(max(max(dot(pt, pt), dot(pb, pb)), 1e-20))); }\n' + (heads[0]?.turned ?? '') + turned;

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
