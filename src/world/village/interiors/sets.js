// Photographs laid over what a room is painted with: sets of a real plaster, wood or stone (its colour, the way its surface leans, how rough it is), an old
// painting, and the surface of a scanned head. Only a room whose LOOK asks for them (LOOK.photos, domus.js) has any of this in its shader or fetches a byte of it;
// where each comes from, and that it is free to use, is in world-models/town/SOURCES.md, and scripts/make-photos.py made the files.
//
//   photographed({ lay, pictures, laid, turned })   what LOOK.photos holds
//     lay        [{ set, paints, metres, colour, relief, rough, mixed, rows, cells }]   which paints (paints.js) wear which set: metres, how wide one picture of it lies;
//                colour, relief, rough: how strongly each shows. A set goes on as how far it strays from its own mean, so a paint keeps the colour it has and what is
//                drawn on it. mixed: laid twice, turned, by a slow noise, so that a wide floor or wall does not repeat. rows: the width of boards, each cut from elsewhere in it. cells: the same for panels,
//                each turned its own way too, as shader code for which panel a spot (s) is in
//     pictures   { uPainting: { file, srgb } }   pictures of the room's own, by the name its own shader code (LOOK.pictures.kinds) reads them by
//     photo      in the shader, how much of a set shows on a spot: 1, unless the room's own code has lowered it there (a white cube in a floor)
//     laid, turned   shader code of the room's own: where colour and roughness are done, and where the way the surface looks (n) is
//   .load({ THREE, renderer }, uniforms)   fetches them all, and turns uPhotos to 1 once they are there. One that does not come leaves the room as it is painted
//
// A set is laid by where a spot is on its piece (look.js s), so wood goes along its grain. Its relief fades as it gets too fine for the screen, or raked wood glitters. What a visitor sees by day and after hours are two rooms: each fetches what it lays.
import { PAINTS } from './paints.js';

const FROM = 'world/village/sets/';
// The mean of a set's colour, in linear light, and of its roughness, as make-photos.py prints them.
export const SETS = {
  plaster: { mean: [0.5144, 0.5138, 0.5016], rough: 0.499 },
  wood: { mean: [0.1409, 0.0612, 0.0318], rough: 0.664 },
  terrazzo: { mean: [0.3544, 0.2727, 0.1807], rough: 0.276 },
  marble: { mean: [0.5501, 0.4182, 0.2505], rough: 0.332 },
};
const f = (v) => Number(v).toFixed(4);

export function photographed({ lay, pictures = {}, laid = '', turned = '' }) {
  const names = [...new Set(lay.map((l) => l.set))];
  const files = { ...pictures };
  for (const n of names) {
    files['uColour_' + n] = { file: n + '/color.webp', srgb: true, round: true };
    files['uRelief_' + n] = { file: n + '/relief.webp', round: true };
  }
  const rule = {};
  lay.forEach((l, i) => { for (const p of l.paints) { if (!(p in PAINTS)) throw new Error('no paint is called ' + p); rule[p] = i + 1; } });
  const head = Object.keys(files).map((u) => 'uniform sampler2D ' + u + ';').join(' ') + ' uniform float uPhotos; float photo = 1.0;\n';
  const read = (l) => {
    const [c, r] = ['uColour_' + l.set, 'uRelief_' + l.set];
    const { mean, rough } = SETS[l.set];
    const both = l.mixed
      ? 'vec2 at2 = vec2(-at_.y, at_.x) * 0.83 + 0.37; float mix_ = smoothstep(0.40, 0.60, noise(s * ' + f(1.7 / l.metres) + ' + 5.0)); vec2 gx2 = vec2(-gx.y, gx.x) * 0.83; vec2 gy2 = vec2(-gy.y, gy.x) * 0.83; phC = mix(textureGrad(' + c + ', at_, gx, gy).rgb, textureGrad(' + c + ', at2, gx2, gy2).rgb, mix_); vec3 rb = textureGrad(' + r + ', at2, gx2, gy2).rgb; rb.xy = vec2(rb.y, 1.0 - rb.x); phR = mix(textureGrad(' + r + ', at_, gx, gy).rgb, rb, mix_);'
      : 'phC = textureGrad(' + c + ', at_, gx, gy).rgb; phR = textureGrad(' + r + ', at_, gx, gy).rgb;';
    return '{ vec2 at_ = s / ' + f(l.metres) + ';' + (l.cells ? ' vec2 cell_ = ' + l.cells + '; float tw_ = 6.2832 * hash(cell_ + 23.0); mat2 tw2_ = mat2(cos(tw_), sin(tw_), -sin(tw_), cos(tw_)); at_ = tw2_ * at_ + vec2(hash(cell_ + 11.0), hash(cell_ + 17.0));' : l.rows ? ' at_ += vec2(hash(vec2(floor(s.y / ' + f(l.rows) + '), 11.0)), hash(vec2(floor(s.y / ' + f(l.rows) + '), 17.0)));' : ' at_ += mapped ? 0.0 : seed * 7.0;')
      + ' vec2 gx = sx / ' + f(l.metres) + '; vec2 gy = sy / ' + f(l.metres) + '; ' + (l.cells ? 'gx = tw2_ * gx; gy = tw2_ * gy; ' : '') + both
      + ' phC = pow(max(phC, 0.001) / vec3(' + mean.map(f).join(', ') + '), vec3(' + f(l.colour ?? 1) + ')); phRough = pow(max(phR.z, 0.01) / ' + f(rough) + ', ' + f(l.rough ?? 1) + '); phLean = (phR.xy * 2.0 - 1.0) * ' + f(l.relief ?? 1) + ' * (1.0 - smoothstep(0.0015, 0.0070, px));' + (l.cells ? ' phLean = phLean * tw2_;' : '') + ' }';
  };
  // Where a spot's place on its piece jumps (a corner, a board's end) its slope on the screen is not the piece's: held to what the piece itself does there.
  const colours = '\n  int rule = int(vKind.w + 0.5); vec3 phC = vec3(1.0); vec3 phR = vec3(0.5); float phRough = 1.0; vec2 phLean = vec2(0.0); vec2 sx = dFdx(s); vec2 sy = dFdy(s);'
    + ' { float lx = 1.6 * length(dFdx(vP)) + 1e-6; float ly = 1.6 * length(dFdy(vP)) + 1e-6; sx *= min(1.0, lx / (length(sx) + 1e-9)); sy *= min(1.0, ly / (length(sy) + 1e-9)); }\n  '
    + lay.map((l, i) => 'if (rule == ' + (i + 1) + ') ' + read(l)).join('\n  else ')
    + '\n  photo *= uPhotos; if (rule > 0) { col *= mix(vec3(1.0), phC, photo); rough *= mix(1.0, phRough, photo); }\n' + laid;
  const leans = '\n  if (rule > 0) { vec3 pt = r1 * sx.x + r2 * sy.x; vec3 pb = r1 * sx.y + r2 * sy.y; n = normalize(n + (pt * phLean.x + pb * phLean.y) * photo * inversesqrt(max(max(dot(pt, pt), dot(pb, pb)), 1e-20))); }\n' + turned;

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
