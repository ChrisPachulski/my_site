// The sheet the leaves and the grass are cut from: finish.js works a card out leaf by leaf, which is dear, and in a frame many cards lie over
// one another, each worked out at every spot it covers. So each kind is drawn here once, SHEET.many ways, when a register is built, and
// the town reads it. Each size (mip) of the sheet is drawn for itself and not from the one above: from further off a card has fewer, larger leaves and
// not a grey of small ones. Red is how much of the spot is covered; green that times how lit it is, halved.
//
//   await cardSheet(ctx, table, pace)   -> { texture, dispose }    table: the random numbers (index.js randoms())
import { CARD, FINISH, HASH, JOINS, SHEET, TABLED } from './finish.js';

const [REPEAT_NOT, LINEAR, ONE_MIP, RG] = [1001, 1006, 1007, 1030];      // three's ClampToEdgeWrapping, LinearFilter, LinearMipmapNearestFilter (one size and never two mixed: each has leaves of its own), RGFormat
const ASLANT = 8;                                                     // looks the card may take along a card seen aslant
const KINDS = ['frond', 'needle', 'sprig', 'sprig', 'broad', 'blade', 'broad'];        // a row each; the first sprig and the last broad are a tree's or a bush's own, grown as one crown

export async function cardSheet({ THREE, renderer }, table, pace = async () => {}) {
  const [w, h] = [SHEET.side * SHEET.many, SHEET.side * SHEET.rows];
  const target = new THREE.WebGLRenderTarget(w, h, { format: RG, minFilter: ONE_MIP, anisotropy: ASLANT, magFilter: LINEAR, wrapS: REPEAT_NOT, wrapT: REPEAT_NOT, depthBuffer: false });
  target.texture.mipmaps = Array.from({ length: SHEET.levels }, (_, i) => ({ width: w >> i, height: h >> i }));     // so three makes a size to draw to for each
  const scene = new THREE.Scene();
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    uniforms: { vlTable: { value: table.texture }, side: { value: SHEET.side } },
    vertexShader: 'void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `uniform float side;\n${HASH}\n${TABLED}\n${CARD}
void main() {
  vec2 on = gl_FragCoord.xy / side; vec2 at = fract(on); float row = floor(on.y);
  float kind = ${KINDS.slice(0, -1).map((k, i) => 'row < ' + i + '.5 ? ' + FINISH[k] + '.0 : ').join('')}${FINISH[KINDS.at(-1)]}.0;
  float cov; float deep;
  float step_ = log2(${SHEET.side}.0 / side) - (row == 1.0 ? ${JOINS.needle[1]}.0 : ${JOINS.leaf[1]}.0); float far = (row < 1.5 ? 0.7 : 1.2) / side;      // a tree's fronds and needles are mostly seen aslant
  // Each card's number is as good as any piece's: numbers evenly apart are all one to the hash, and every leaf came out short.
  vlCardOf(kind, row == 2.0 || row == 6.0, at.x - 0.5, at.y, fract((floor(on.x) + 1.0) * 0.61803 + row * 0.2371), 1.0 / side, far, step_, cov, deep);
  gl_FragColor = vec4(cov, cov * deep * 0.5, 0.0, 1.0);
}`,
    depthTest: false, depthWrite: false, toneMapped: false,
  }));
  m.frustumCulled = false;
  scene.add(m);
  const camera = new THREE.OrthographicCamera();
  for (let level = 0; level < SHEET.levels; level += 1) {
    m.material.uniforms.side.value = SHEET.side >> level;
    target.viewport.set(0, 0, w >> level, h >> level);
    const was = renderer.getRenderTarget();
    renderer.setRenderTarget(target, 0, level);
    renderer.render(scene, camera);
    renderer.setRenderTarget(was);
    await pace();
  }
  m.geometry.dispose();
  m.material.dispose();
  return target;
}
