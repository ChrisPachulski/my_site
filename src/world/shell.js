// The rotunda: floor (summoning seal and the inlaid commit graph), the wall with its eight slots
// (seven recessed bays and the south door), slit windows, the violet light slot at the wall's
// foot, the helical gallery with seven landings, its balustrade and the SSW stair, the coffered
// dome and the open oculus, and the pantheon's order over all of it (pantheon.js): bay portals
// with their lintel labels, attic panels, pier plinths, stepped slit reveals, the frieze and
// cornice, the oculus collar, the paved floor. Units are metres, +y up, north -z, east +x.
//
//   anchors(layout)       each station's world transform { pos, yaw, bearing?, kind }, and landings
//   buildShell(ctx)       { group, parts, anchors } for ctx = { THREE, rig, palette, mode, layout }
import { THREE, stone, lit, bar, canvasTex, alpha, bearing, sign, mix, color, RELIEF } from './rig.js';
import { Acc, cofferedDome, collar, COLLAR, arcBlock, boxIn, wedge, LINTELS, cutText, friezeTexture, bandGeometry } from './pantheon.js';

// The gallery first: the stair's open edge is the first landing's own edge.
const GALLERY = { inner: 11.45, landingInner: 10.85, outer: 13, thick: 0.14, landingHalf: 11, first: 5.0, rise: 0.6, rail: 1.0 };

export const ROOM = {
  radius: 13,  // floor and the wall's inner face
  wallTop: 10,
  oculus: { radius: 3.2, y: 17 },
  bay: { w: 5, h: 4.2, d: 3.5 },
  door: { w: 5.0, h: 4.2, d: 3.0 },                     // the eighth slot: as wide as a bay, a deep reveal
  slit: { w: 0.36, y0: 0.9, y1: 9.0, depth: 0.8 },
  // The order: a stepped base round the piers, the frieze band under a stepped cornice at the
  // springing (each cornice step [y0, y1, inner radius]), the bay portals' heights.
  plinth: [[0, 0.32, 12.88], [0.32, 0.42, 12.94]],
  frieze: { y0: 9.45, y1: 9.95, r: 12.975, architrave: [9.35, 9.45, 12.93] },
  cornice: [[9.95, 10.07, 12.82], [10.07, 10.2, 12.62], [10.2, 10.34, 12.42]],
  portal: { lintel: [4.2, 4.6], head: [[4.6, 4.72], [4.72, 4.82]], pilaster: 3.15 },
  gallery: GALLERY,
  // The stair: its bearings, its open edge (the first landing's, so the flight is one width from
  // the first step to the landing) and its wall side, the soffit's depth under the pitch line,
  // the nosing, and where the wall's handrail starts (past the door's pilaster).
  stair: { from: 192, to: 214, edge: GALLERY.landingInner, outer: 12.97, steps: 28, waist: 0.22, nose: 0.025, rail: 195.4 },
};

// The eight slots, clockwise from north. The door is S.
export const SLOTS = [
  { bearing: 0, slot: 'N', station: 'projects' },
  { bearing: 45, slot: 'NE', station: 'engine' },
  { bearing: 90, slot: 'E', station: 'skills' },
  { bearing: 135, slot: 'SE', station: 'contact' },
  { bearing: 180, slot: 'S', station: null },
  { bearing: 225, slot: 'SW', station: 'education' },
  { bearing: 270, slot: 'W', station: 'about' },
  { bearing: 315, slot: 'NW', station: 'writing' },
];

const RAD = Math.PI / 180;
const R = ROOM.radius;
const V3 = new THREE.Vector3();
const halfChord = (w) => Math.asin(w / 2 / R) / RAD;     // degrees of arc an opening w wide takes
const mouthAt = (w) => Math.sqrt(R * R - (w / 2) ** 2);  // distance from the centre to a w-wide mouth's plane

// The gallery's walking height at a bearing (degrees, unwrapped from 212 to 508): flat on each
// of the seven landings, a straight ramp between them.
export function galleryY(b) {
  const g = ROOM.gallery;
  for (let i = 0; i < 7; i += 1) {
    const c = 225 + 45 * i;
    if (Math.abs(b - c) <= g.landingHalf) return g.first + g.rise * i;
    if (b > c + g.landingHalf && b < c + 45 - g.landingHalf) {
      const t = (b - (c + g.landingHalf)) / (45 - 2 * g.landingHalf);
      return g.first + g.rise * (i + t);
    }
  }
  return b < 225 ? g.first : g.first + g.rise * 6;
}

// The underside of the flight at a bearing: its soffit, or the floor under the lowest steps.
export function stairSoffit(b) {
  const s = ROOM.stair;
  return Math.max(0, ((b - s.from) / (s.to - s.from)) * ROOM.gallery.first - s.waist);
}

// The gallery's inner edge at a bearing: the landings step out into the room, the ramps run
// narrower. The first landing's stair side does not taper: the flight arrives there at full width.
export function galleryInner(b) {
  const g = ROOM.gallery;
  for (let i = 0; i < 7; i += 1) {
    const d = Math.abs(b - (225 + 45 * i));
    if (d <= g.landingHalf - 1.5 || (i === 0 && b <= 225 && d <= g.landingHalf)) return g.landingInner;
    if (d <= g.landingHalf) return g.landingInner + (g.inner - g.landingInner) * ((d - (g.landingHalf - 1.5)) / 1.5);
  }
  return g.inner;
}

export function anchors(layout = 'rotunda') {
  if (layout !== 'rotunda') throw new Error('shell.anchors: no layout ' + JSON.stringify(layout) + ' (rotunda)');
  const out = {
    card: { kind: 'free', pos: [0, 0, 0], yaw: 0 },
    table: { kind: 'free', pos: [3.4, 0, 6.4], yaw: 0 },
    resume: { kind: 'free', pos: [0, 0, 0], yaw: 0 },
    sky: { kind: 'free', pos: [0, 0, 0], yaw: 0 },
  };
  const m = mouthAt(ROOM.bay.w);
  for (const s of SLOTS) {
    if (!s.station) continue;
    const [x, z] = bearing(s.bearing);
    out[s.station] = { kind: 'bay', slot: s.slot, bearing: s.bearing, pos: [x * m, 0, z * m], yaw: -s.bearing * RAD };
  }
  const g = ROOM.gallery;
  const mid = (g.landingInner + g.outer) / 2;
  out.landings = Array.from({ length: 7 }, (_, i) => {
    const b = (225 + 45 * i) % 360;
    const [x, z] = bearing(b);
    const y = g.first + g.rise * i;
    return { index: i, bearing: b, slot: SLOTS.find((s) => s.bearing === b).slot, y, pos: [x * mid, y, z * mid], yaw: -b * RAD, inner: g.landingInner, outer: g.outer, railY: y + g.rail };
  });
  return out;
}

// A station's local frame to the world: a Matrix4 from { pos, yaw }.
export function frame(anchor) {
  return new THREE.Matrix4().compose(new THREE.Vector3(...anchor.pos), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), anchor.yaw), new THREE.Vector3(1, 1, 1));
}

// ---- geometry ----

// A piece of the wall's inner face: bearings b0..b1 (degrees), heights y0..y1.
function wallPiece(material, b0, b1, y0, y1, r = R) {
  const seg = Math.max(2, Math.ceil((b1 - b0) / 1.5));
  const geo = new THREE.CylinderGeometry(r, r, y1 - y0, seg, 1, true, Math.PI - b1 * RAD, (b1 - b0) * RAD);
  const mesh = new THREE.Mesh(geo, material);
  mesh.position.y = (y0 + y1) / 2;
  return mesh;
}

// A strip of quads from rows of points: rows[i] = [a, b] edge points; normal per row given.
function stripGeometry(rows, normals) {
  const pos = [];
  const nor = [];
  for (let i = 0; i < rows.length - 1; i += 1) {
    const [a0, b0] = rows[i];
    const [a1, b1] = rows[i + 1];
    const n0 = normals[i];
    const n1 = normals[i + 1];
    pos.push(...a0, ...b0, ...a1, ...a1, ...b0, ...b1);
    nor.push(...n0, ...n0, ...n1, ...n1, ...n0, ...n1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  return geo;
}

const at = (b, r, y) => { const [x, z] = bearing(b); return [x * r, y, z * r]; };

// ---- the floor's face ----

const FLOOR_PX = 2048;                                              // the paving: soft tones, read from the walk camera as stone
const MASK_PX = 4096;                                               // the graph and the seal: hairlines, one channel
const toPx = (v, px = FLOOR_PX) => ((v + R) / (2 * R)) * px;

// The commit graph: a main line from the door to the card and on to the north bay, branches
// curving off it into each bay the way a git graph draws them. Each path is a list of bezier
// pieces in floor metres [x, z].
export function commitGraph() {
  const m = mouthAt(ROOM.bay.w);
  const mouth = (b) => bearing(b).map((v) => v * m);
  const towards = (b, d) => mouth(b).map((v, i) => v - bearing(b)[i] * d);
  const seal = 3.45;
  return {
    main: [[[0, mouthAt(ROOM.door.w)], [0, seal]], [[0, -seal], mouth(0)]],
    branches: [
      { to: 'education', from: [0, 9.6], c1: [0, 8.2], c2: towards(225, 2.4), end: mouth(225) },
      { to: 'contact', from: [0, 9.6], c1: [0, 8.2], c2: towards(135, 2.4), end: mouth(135) },
      { to: 'about', from: [-seal, 0], c1: [-6, 0], c2: towards(270, 2.5), end: mouth(270) },
      { to: 'skills', from: [seal, 0], c1: [6, 0], c2: towards(90, 2.5), end: mouth(90) },
      { to: 'writing', from: [0, -5.2], c1: [0, -6.6], c2: towards(315, 2.4), end: mouth(315) },
      { to: 'engine', from: [0, -5.2], c1: [0, -6.6], c2: towards(45, 2.4), end: mouth(45) },
    ],
    nodes: [[0, 11.6], [0, 9.6], [0, 7.6], [0, -5.2], [0, -9.2]],
    seal,
  };
}

// Draw the seal and the commit graph in one colour on a 2D context (floor pixels).
function drawGraph(g, css, o, px = FLOOR_PX) {
  const s = px / (2 * R);
  const P = ([x, z]) => [toPx(x, px), toPx(z, px)];
  const cg = commitGraph();
  g.lineCap = 'round';
  g.strokeStyle = alpha(css, o.line);
  g.lineWidth = 0.035 * s;
  for (const [a, b] of cg.main) { g.beginPath(); g.moveTo(...P(a)); g.lineTo(...P(b)); g.stroke(); }
  g.strokeStyle = alpha(css, o.branch);
  g.lineWidth = 0.028 * s;
  for (const br of cg.branches) {
    g.beginPath();
    g.moveTo(...P(br.from));
    g.bezierCurveTo(...P(br.c1), ...P(br.c2), ...P(br.end));
    g.stroke();
  }
  g.fillStyle = alpha(css, o.line);
  for (const n of cg.nodes) { g.beginPath(); g.arc(...P(n), 0.085 * s, 0, Math.PI * 2); g.fill(); }
  g.strokeStyle = alpha(css, o.branch);
  g.lineWidth = 0.025 * s;
  for (const br of cg.branches) { g.beginPath(); g.arc(...P(br.end.map((v) => v * 0.985)), 0.13 * s, 0, Math.PI * 2); g.stroke(); }
  // The summoning seal: concentric hairline rings, a dial of ticks, the card's own rectangle with
  // its corner brackets, as on the Izzet cards.
  const c = P([0, 0]);
  g.strokeStyle = alpha(o.sealCss ?? css, o.seal);
  for (const [r, w] of [[3.02, 0.018], [cg.seal - 0.07, 0.012], [cg.seal, 0.03]]) {
    g.lineWidth = w * s;
    g.beginPath(); g.arc(c[0], c[1], r * s, 0, Math.PI * 2); g.stroke();
  }
  g.lineWidth = 0.012 * s;
  for (let i = 0; i < 72; i += 1) {
    const a = (i / 72) * Math.PI * 2;
    const r0 = 3.02 + 0.03;
    const r1 = 3.02 + (i % 6 === 0 ? 0.3 : 0.13);
    g.beginPath();
    g.moveTo(c[0] + Math.cos(a) * r0 * s, c[1] + Math.sin(a) * r0 * s);
    g.lineTo(c[0] + Math.cos(a) * r1 * s, c[1] + Math.sin(a) * r1 * s);
    g.stroke();
  }
  const w = 3.0 * 1.06;                                // the card's own proportions, a little larger than it
  const h = 4.2 * 1.06;
  g.lineWidth = 0.022 * s;
  g.strokeRect(c[0] - (w / 2) * s, c[1] - (h / 2) * s, w * s, h * s);
  const k = 0.3 * s;
  const e = 0.1 * s;
  g.lineWidth = 0.03 * s;
  for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
    const x = c[0] + sx * ((w / 2) * s + e);
    const y = c[1] + sy * ((h / 2) * s + e);
    g.beginPath(); g.moveTo(x, y - sy * k); g.lineTo(x, y); g.lineTo(x - sx * k, y); g.stroke();
  }
}

// The paving, on the Pantheon's pattern: a grid of large squares, alternately inset with a circle
// and a square in a second, close tone of stone, laid on the main axis so the seal sits in a
// plain round centre field. Each slab carries its own faint shade.
const PAVE = { module: 2.4, field: 3.75 };
function floorAlbedo(p, mode) {
  return canvasTex(FLOOR_PX, FLOOR_PX, (g) => {
    const s = FLOOR_PX / (2 * R);
    const c = FLOOR_PX / 2;
    const day = mode === 'day';
    const tone = p.stone.floor;
    const inset = p.stone.inset ?? tone;
    g.fillStyle = tone;
    g.fillRect(0, 0, FLOOR_PX, FLOOR_PX);
    const M = PAVE.module;
    const n = Math.ceil(R / M) + 1;
    const shade = (i, j) => { const v = Math.sin(i * 12.9898 + j * 78.233) * 43758.5453; return (v - Math.floor(v)) - 0.5; };
    const tint = (k) => (k > 0 ? 'rgba(255,255,255,' + (k * (day ? 0.06 : 0.035)).toFixed(3) + ')' : 'rgba(0,0,0,' + (-k * (day ? 0.07 : 0.06)).toFixed(3) + ')');
    for (let i = -n; i <= n; i += 1) {
      for (let j = -n; j <= n; j += 1) {
        const x = i * M - M / 2;
        const z = j * M - M / 2;
        const px = toPx(x);
        const pz = toPx(z);
        const m = M * s;
        g.fillStyle = tint(shade(i, j));
        g.fillRect(px, pz, m, m);
        g.fillStyle = inset;
        if ((i + j) % 2 === 0) {
          g.beginPath(); g.arc(px + m / 2, pz + m / 2, m * 0.36, 0, Math.PI * 2); g.fill();
          g.strokeStyle = p.stone.seam; g.lineWidth = 0.01 * s; g.stroke();
        } else {
          const e = m * 0.2;
          g.fillRect(px + e, pz + e, m - 2 * e, m - 2 * e);
          g.strokeStyle = p.stone.seam; g.lineWidth = 0.01 * s; g.strokeRect(px + e, pz + e, m - 2 * e, m - 2 * e);
        }
        g.strokeStyle = p.stone.seam;
        g.lineWidth = 0.014 * s;
        g.strokeRect(px, pz, m, m);
      }
    }
    // Occlusion where the floor meets the wall: a band darkening toward the wall's foot.
    const foot = g.createRadialGradient(c, c, 11.6 * s, c, c, 13 * s);
    foot.addColorStop(0, 'rgba(0,0,0,0)');
    foot.addColorStop(1, 'rgba(0,0,0,' + (day ? 0.3 : 0.2) + ')');
    g.fillStyle = foot;
    g.beginPath(); g.arc(c, c, 13 * s, 0, Math.PI * 2); g.fill();
    // The centre field: one round slab under the seal, bordered by a joint.
    g.fillStyle = tone;
    g.beginPath(); g.arc(c, c, PAVE.field * s, 0, Math.PI * 2); g.fill();
    g.strokeStyle = p.stone.seam;
    g.lineWidth = 0.02 * s;
    g.stroke();
  });
}

// The commit graph and the seal in one channel, at twice the paving's density (their hairlines
// are a centimetre wide), white on black. By day it is coverage at the alphas they are inked with,
// and the material inks it onto the paving (the seal in violet, the rest in the dim ink). At night
// it is the glow itself in linear light: each alpha raised to 2.2 (what the sRGB glow canvas this
// replaces decoded to) and the strokes added where they cross, so the shader's filtering averages
// light as the old texture's did. The spill at the wall's foot is computed in the shader.
const NIGHT_INK = { line: 0.55, branch: 0.38, seal: 1 };
function floorMask(day) {
  const texture = canvasTex(MASK_PX, MASK_PX, (g) => {
    g.fillStyle = '#000000';
    g.fillRect(0, 0, MASK_PX, MASK_PX);
    if (day) drawGraph(g, '#ffffff', { line: 0.75, branch: 0.5, seal: 0.85 }, MASK_PX);
    else {
      g.globalCompositeOperation = 'lighter';
      drawGraph(g, '#ffffff', Object.fromEntries(Object.entries(NIGHT_INK).map(([k, a]) => [k, a ** 2.2])), MASK_PX);
    }
  });
  texture.format = THREE.RedFormat;
  texture.colorSpace = THREE.NoColorSpace;
  return texture;
}

// The floor's material: the paving, with the mask inked onto it in the canvas's own (sRGB) blend by
// day, or lit from it at night (the glow canvas this replaces held violet at the stroke's alpha,
// so its light was violet x alpha^2.2 in linear terms).
function floorMaterial(p, mode, L) {
  const day = mode === 'day';
  const mat = new THREE.MeshStandardMaterial({ map: floorAlbedo(p, mode), roughness: 1, metalness: 0, envMapIntensity: 1 });
  const u = {
    floorMask: { value: floorMask(day) },
    floorInk: { value: color(p.ui.inkDim) },
    floorSeal: { value: color(p.role.violet) },
    floorSealR: { value: (commitGraph().seal + 0.35) / (2 * R) },
    floorInkK: { value: day ? 1 : 0 },
    floorGlow: { value: day ? new THREE.Color(0, 0, 0) : color(p.role.violet).multiplyScalar(L.lineFloor) },
    floorSpill: { value: new THREE.Vector3(11.4 / (2 * R), 13 / (2 * R), 0.22) },   // from, to (uv radius) and its alpha at the wall
    // The paving's finish, slab by slab: honed field, polished insets, each slab a little apart,
    // matte joints with a bevel the light catches (PAVE in metres; the field is one round slab).
    floorRough: { value: new THREE.Vector3(day ? 0.62 : 0.5, day ? 0.4 : 0.36, 0.07) },   // field, insets, the swing between slabs
    floorPave: { value: new THREE.Vector3(2 * R, PAVE.module, PAVE.field) },
  };
  mat.userData.floor = u;
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
uniform sampler2D floorMask;
uniform vec3 floorInk;
uniform vec3 floorSeal;
uniform float floorSealR;
uniform float floorInkK;
uniform vec3 floorGlow;
uniform vec3 floorSpill;
uniform vec3 floorRough;
uniform vec3 floorPave;
${RELIEF}`)
      .replace('#include <map_fragment>', `#include <map_fragment>
float floorM = texture2D( floorMask, vMapUv ).r;
{
  vec3 ink = distance( vMapUv, vec2( 0.5 ) ) < floorSealR ? floorSeal : floorInk;
  vec3 under = pow( diffuseColor.rgb, vec3( 1.0 / 2.2 ) );
  diffuseColor.rgb = mix( diffuseColor.rgb, pow( mix( under, pow( ink, vec3( 1.0 / 2.2 ) ), floorM ), vec3( 2.2 ) ), floorInkK );
}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
vec2 pvW = ( vec2( vMapUv.x, 1.0 - vMapUv.y ) - 0.5 ) * floorPave.x;
float pvM = floorPave.y;
vec2 pvCell = floor( ( pvW + 0.5 * pvM ) / pvM );
vec2 pvL = ( fract( ( pvW + 0.5 * pvM ) / pvM ) - 0.5 ) * pvM;
float pvAa = length( fwidth( pvW ) ) * 1.2 + 0.004;
float pvR = length( pvW );
float pvField = step( pvR, floorPave.z );
float pvIn = mod( pvCell.x + pvCell.y, 2.0 ) < 0.5 ? length( pvL ) - 0.36 * pvM : max( abs( pvL.x ), abs( pvL.y ) ) - 0.3 * pvM;
float pvJoint = 1.0 - smoothstep( 0.0, pvAa, 0.5 * pvM - max( abs( pvL.x ), abs( pvL.y ) ) - 0.007 );
pvJoint = max( pvJoint, ( 1.0 - smoothstep( 0.0, pvAa, abs( pvIn ) - 0.005 ) ) * 0.6 );
float pvInset = 1.0 - smoothstep( -pvAa, 0.0, pvIn );
pvJoint = mix( pvJoint, 1.0 - smoothstep( 0.0, pvAa, abs( pvR - floorPave.z ) - 0.01 ), pvField );
pvInset *= 1.0 - pvField;
float pvSlab = fract( sin( dot( pvCell + pvField * 7.0, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ) - 0.5;
roughnessFactor = mix( mix( floorRough.x, floorRough.y, pvInset ) + floorRough.z * pvSlab, 0.92, pvJoint );`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
normal = sbBump( -vViewPosition, normal, ( 1.0 - smoothstep( 0.006, 0.03, pvAa ) ) * ( -0.003 * pvJoint + 0.0006 * pvSlab * pvInset ), faceDirection );`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
{
  float r = distance( vMapUv, vec2( 0.5 ) );
  float spill = r < floorSpill.y ? floorSpill.z * clamp( ( r - floorSpill.x ) / ( floorSpill.y - floorSpill.x ), 0.0, 1.0 ) : 0.0;
  totalEmissiveRadiance += floorGlow * ( 1.1 * floorM + pow( spill, 2.2 ) );
}`);
  };
  mat.customProgramCacheKey = () => 'shell.floor';
  return mat;
}

// ---- the room ----

export function buildShell(ctx) {
  const p = ctx.palette;
  const mode = ctx.mode;
  const L = p.light;
  const group = new THREE.Group();
  group.name = 'shell';
  const parts = {};
  for (const name of ['floor', 'wall', 'bays', 'door', 'slits', 'slot', 'gallery', 'rail', 'trace', 'stair', 'dome', 'ribs', 'oculus', 'hairlines', 'order', 'cornice', 'frieze']) {
    parts[name] = new THREE.Group();
    parts[name].name = name;
    group.add(parts[name]);
  }

  const violet = p.role.violet;
  const grain = L.grain;
  const footAo = L.footAo;
  const wallMat = stone(p.stone.wall, { side: THREE.BackSide, joints: 'wall', jointDepth: L.joints, course: 1.6, block: 3.25, grain, footAo, halo: { color: violet, strength: L.halo, height: L.haloHeight } });
  // The bays' walls are flat: their blocks are laid along each face (joints 'plane'), in courses of
  // ashlar a third the drum's, so a close frame reads cut stone, not a stretched grid. By night a
  // faint warm light from the room reaches in over the violet rising from its foot.
  const bayMat = stone(p.stone.bay, { side: THREE.DoubleSide, joints: 'plane', jointDepth: L.joints * 0.75, course: 0.7, block: 1.45, grain, footAo, halo: { color: violet, strength: L.halo * 0.9, height: L.haloHeight * 0.7 }, ...(L.bayLiftStrength > 0 ? { lift: { color: L.bayLift, strength: L.bayLiftStrength, from: [0, 6, 0] } } : {}) });
  const trimMat = stone(p.stone.trim, { side: THREE.DoubleSide, grain });
  // By day the wall, the bays and the door get a back: unseen faces a quarter metre behind the
  // ones the room shows, drawn only into the sun's shadow map. That map otherwise holds single
  // thin sheets, and where another surface meets one (the stair's treads and the gallery's slab
  // at the wall, a bay's wall at its ceiling and its mouth) its bias lets a sawtooth of sunlight
  // through along the joint. Walk mode's plan skips them (walk.js ghost).
  const shadeMat = new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false, colorWrite: false, side: THREE.DoubleSide });
  const shade = (parent, mesh) => {
    if (mode !== 'day') return;
    mesh.userData.shade = true;
    parent.add(mesh);
  };
  // A hood over a recess w wide, h high and d deep in its own frame (the recess runs back to -d):
  // two sides and a top, and a back where the recess is closed.
  const hood = (parent, w, h, d, closed) => {
    const depth = d - 0.02 + (closed ? 0.25 : 0);
    const geo = new THREE.BoxGeometry(w + 0.5, h + 0.25, depth);
    const faces = closed ? [0, 1, 2, 5] : [0, 1, 2];               // +x, -x, +y and the back (-z); never the mouth or the floor
    geo.setIndex(Array.from(geo.index.array).filter((_, i) => faces.includes(Math.floor(i / 6))));
    const mesh = new THREE.Mesh(geo, shadeMat);
    mesh.position.set(0, (h + 0.25) / 2, -0.02 - depth / 2);
    shade(parent, mesh);
  };
  // The order's stone: the wall's halo rises over the plinths and portals as it does the wall.
  const orderMat = stone(p.stone.trim, { side: THREE.DoubleSide, ao: true, grain, footAo, halo: { color: violet, strength: L.halo * 0.8, height: L.haloHeight } });
  // The dome: the cove light on the cornice washes up into the lowest coffers and falls off;
  // the aurora tints the collar and the upper rings.
  const cove = { color: violet, strength: L.cove, height: L.coveHeight, base: ROOM.cornice[2][1] };
  const aurora = { color: mix(p.role.cryo, violet, 0.5), strength: L.auroraTint, height: 1.4, top: ROOM.oculus.y };
  const domeMat = stone(p.stone.dome, { side: THREE.DoubleSide, rough: 0.95, ao: true, shade: true, grain, halo: cove, halo2: aurora });
  const slot = lit(violet, L.slot);
  const baySlot = lit(violet, L.slot * 0.5);

  // Floor.
  const floorMat = floorMaterial(p, mode, L);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(R, 256), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  parts.floor.add(floor);
  parts.floorMesh = floor;

  // Openings round the wall, in bearings: bays, door and the slits between them.
  const bayHalf = halfChord(ROOM.bay.w);
  const doorHalf = halfChord(ROOM.door.w);
  const slitHalf = halfChord(ROOM.slit.w);
  const openings = [];
  for (const s of SLOTS) {
    const half = s.station ? bayHalf : doorHalf;
    openings.push({ b0: s.bearing - half, b1: s.bearing + half, y0: 0, y1: s.station ? ROOM.bay.h : ROOM.door.h });
    const sb = s.bearing + 22.5;
    openings.push({ b0: sb - slitHalf, b1: sb + slitHalf, y0: ROOM.slit.y0, y1: ROOM.slit.y1, slit: sb });
  }
  openings.sort((a, b) => a.b0 - b.b0);
  // Walk the circle from the first opening's start; full-height wall between openings, the
  // wall above and below each opening.
  const start = openings[0].b0;
  for (let i = 0; i < openings.length; i += 1) {
    const o = openings[i];
    const next = openings[(i + 1) % openings.length];
    const nb0 = i === openings.length - 1 ? next.b0 + 360 : next.b0;
    parts.wall.add(wallPiece(wallMat, o.b1, nb0, 0, ROOM.wallTop));
    if (o.y0 > 0) parts.wall.add(wallPiece(wallMat, o.b0, o.b1, 0, o.y0));
    parts.wall.add(wallPiece(wallMat, o.b0, o.b1, o.y1, ROOM.wallTop));
    // The wall's back (shadeMat above): between the openings, and over the bays and the door.
    shade(parts.wall, wallPiece(shadeMat, o.b1, nb0, 0, ROOM.wallTop, R + 0.25));
    if (!o.slit) shade(parts.wall, wallPiece(shadeMat, o.b0, o.b1, o.y1, ROOM.wallTop, R + 0.25));
  }
  void start;

  // The piers' stepped plinth, portal to portal, and the light slot along its foot.
  const order = new Acc();
  const portalHalf = (s) => Math.asin(((s.station ? ROOM.portal.pilaster : 3.35) + 0.1) / R) / RAD;
  for (let i = 0; i < SLOTS.length; i += 1) {
    const a = SLOTS[i];
    const b = SLOTS[(i + 1) % SLOTS.length];
    const from = a.bearing + portalHalf(a);
    const to = (b.bearing || 360) - portalHalf(b);
    for (const [y0, y1, r0] of ROOM.plinth) arcBlock(order, r0, R, from, to, y0, y1, 'inner top');
    parts.slot.add(wallPiece(slot, from, to, 0.0, 0.03, ROOM.plinth[0][2] - 0.01));
  }

  // Slit windows: deep reveals so the wall reads thick, sky beyond.
  for (const o of openings.filter((x) => x.slit)) {
    const f = new THREE.Group();
    const [x, z] = bearing(o.slit);
    f.position.set(x * R, 0, z * R);
    f.rotation.y = -o.slit * RAD;
    const sw = ROOM.slit.w;
    const d = ROOM.slit.depth;
    // The reveals take the sky's light, so a slit reads as a tall line of it, not a dark post.
    const revealMat = stone(p.stone.trim, { halo: { color: L.slitGlow, strength: L.slitGlowStrength, height: 1000 } });
    for (const side of [-1, 1]) {
      const jamb = new THREE.Mesh(new THREE.BoxGeometry(0.4, ROOM.slit.y1 - ROOM.slit.y0, d), revealMat);
      jamb.position.set(side * (sw / 2 + 0.2), (ROOM.slit.y0 + ROOM.slit.y1) / 2, -d / 2 - 0.02);  // its face just behind the wall's
      f.add(jamb);
    }
    for (const y of [ROOM.slit.y0 - 0.2, ROOM.slit.y1 + 0.2]) {
      const sill = new THREE.Mesh(new THREE.BoxGeometry(sw + 0.8, 0.4, d), revealMat);
      sill.position.set(0, y, -d / 2 - 0.02);
      f.add(sill);
    }
    f.userData.slit = o.slit;
    parts.slits.add(f);
    // The stepped surround on the room side: an outer frame and a deeper inner one, so the slit
    // reads as a window cut through a thick wall.
    f.updateMatrix();
    const m = f.matrix;
    const { y0, y1 } = ROOM.slit;
    for (const [e, zf, pad] of [[0.32, 0.06, 0.3], [0.15, 0.12, 0.14]]) {
      for (const side of [-1, 1]) boxIn(order, m, side > 0 ? sw / 2 : -sw / 2 - e, side > 0 ? sw / 2 + e : -sw / 2, y0 - pad, y1 + pad, -0.06, zf);
      boxIn(order, m, -sw / 2, sw / 2, y0 - pad, y0, -0.06, zf);
      boxIn(order, m, -sw / 2, sw / 2, y1, y1 + pad, -0.06, zf);
    }
  }

  // The attic: a shallow recessed panel (a frame proud of the wall, a second frame stepped inside
  // it) on each bay's axis, in the wall the helix leaves free: under the gallery where it climbs
  // high enough, over it where it is still low, so the panels themselves climb with it.
  const G0 = ROOM.gallery;
  const panelHalf = Math.asin(2.6 / R) / RAD;
  const panel = (c, y0, y1) => {
    if (y1 - y0 < 0.6) return;
    for (const [r0, e, bar0] of [[R - 0.06, 0, 0.12], [R - 0.03, 0.12, 0.05]]) {
      const half = panelHalf - (e / R) / RAD;
      const ya = y0 + e;
      const yb = y1 - e;
      const db = (bar0 / R) / RAD;
      arcBlock(order, r0, R, c - half, c + half, yb - bar0, yb);
      arcBlock(order, r0, R, c - half, c + half, ya, ya + bar0);
      arcBlock(order, r0, R, c - half, c - half + db, ya + bar0, yb - bar0, 'inner ends');
      arcBlock(order, r0, R, c + half - db, c + half, ya + bar0, yb - bar0, 'inner ends');
    }
  };
  const atticTop = ROOM.frieze.architrave[0] - 0.25;
  const atticFoot = ROOM.portal.head[1][1] + 0.13;
  function attic(c, unwrapped) {
    if (unwrapped === 180) { panel(c, atticFoot + 0.15, atticTop); return; }
    const gy = galleryY(unwrapped);
    panel(c, atticFoot, gy - G0.thick - 0.2);
    panel(c, gy + G0.rail + 0.3, atticTop);
  }

  // Bays: recessed alcoves 5 wide, 4.2 high, 3.5 deep, in each station's own frame.
  const A = anchors(ctx.layout ?? 'rotunda');
  const B = ROOM.bay;
  const bayFloor = stone(p.stone.floor, { rough: mode === 'day' ? 0.62 : 0.5, grain: grain * 0.6, roughVar: 0.16 });
  for (const s of SLOTS.filter((x) => x.station)) {
    const f = new THREE.Group();
    f.name = 'bay-' + s.station;
    f.applyMatrix4(frame(A[s.station]));
    const back = new THREE.Mesh(new THREE.PlaneGeometry(B.w, B.h), bayMat);
    back.position.set(0, B.h / 2, -B.d);
    f.add(back);
    for (const side of [-1, 1]) {
      const wall = new THREE.Mesh(new THREE.PlaneGeometry(B.d, B.h), bayMat);
      wall.rotation.y = side * -Math.PI / 2;
      wall.position.set(side * B.w / 2, B.h / 2, -B.d / 2);
      f.add(wall);
    }
    const ceiling = new THREE.Mesh(new THREE.PlaneGeometry(B.w, B.d + 0.3), trimMat);
    ceiling.rotation.x = Math.PI / 2;
    ceiling.position.set(0, B.h, -B.d / 2 + 0.15);
    f.add(ceiling);
    const bfloor = new THREE.Mesh(new THREE.PlaneGeometry(B.w, B.d), bayFloor);
    bfloor.rotation.x = -Math.PI / 2;
    bfloor.position.set(0, -0.002, -B.d / 2);
    bfloor.receiveShadow = true;
    f.add(bfloor);
    hood(f, B.w, B.h, B.d, true);
    // The slot runs on round the bay's foot as a thin glow line the stone catches, at half the
    // room slot's strength, so a close frame does not read it as a tube; hairlines draw the mouth.
    bar(f, [-B.w / 2 + 0.01, 0.009, -B.d + 0.01], [B.w / 2 - 0.01, 0.009, -B.d + 0.01], 0.016, baySlot);
    for (const side of [-1, 1]) bar(f, [side * (B.w / 2 - 0.01), 0.009, -B.d + 0.01], [side * (B.w / 2 - 0.01), 0.009, 0], 0.016, baySlot);
    parts.bays.add(f);
    // The portal: an aedicule of flat planes round the clear 5 x 4.2 opening, two stepped
    // pilasters on bases, a lintel cut with the section's label, a head stepped twice.
    const m = frame(A[s.station]);
    const P = ROOM.portal;
    for (const side of [-1, 1]) {
      const span = (a, b) => (side > 0 ? [a, b] : [-b, -a]);
      boxIn(order, m, ...span(B.w / 2 + 0.002, P.pilaster), 0, B.h, -0.3, 0.24);
      boxIn(order, m, ...span(B.w / 2 + 0.002, 2.8), 0, B.h, -0.3, 0.32);
      boxIn(order, m, ...span(B.w / 2 + 0.002, P.pilaster + 0.1), 0, ROOM.plinth[1][1], -0.3, 0.4);
    }
    // A lintel or head course from -half to half. The education bay's runs under the stair's top
    // steps: there it is laid in short lengths, each stopped under the flight's soffit, so nothing
    // of it stands up through the steps.
    const course = (half, y0, y1, z1) => {
      if (s.station !== 'education') return boxIn(order, m, -half, half, y0, y1, -0.3, z1);
      const cap = (x) => {
        const [wx, , wz] = V3.set(x, 0, z1).applyMatrix4(m).toArray();
        const b = (Math.atan2(wx, -wz) / RAD + 360) % 360;
        return b < ROOM.stair.to ? stairSoffit(b) - 0.01 : Infinity;
      };
      const n = Math.round((2 * half) / 0.1);
      const w = (2 * half) / n;
      let from = -half;
      let top = Math.min(y1, cap(-half), cap(-half + w));
      for (let i = 1; i <= n; i += 1) {                             // lengths of one height are laid as one piece
        const x = -half + w * i;
        const next = i < n ? Math.min(y1, cap(x), cap(x + w)) : NaN;
        if (next === top) continue;
        if (top > y0 + 0.01) boxIn(order, m, from, x, y0, top, -0.3, z1);
        from = x;
        top = next;
      }
      return undefined;
    };
    course(P.pilaster, P.lintel[0] + 0.002, P.lintel[1], 0.28);
    P.head.forEach(([y0, y1], i) => course(P.pilaster + 0.15 * (i + 1), y0, y1, 0.36 + 0.08 * i));
    const label = LINTELS[s.station];
    sign(f, 6.2, P.lintel[1] - P.lintel[0], (g, w, h) => cutText(g, label, w / 2, h / 2, Math.round(h * 0.42), L.cutInk, L.cutLip, { track: 0.24 }), { ppm: 320, y: (P.lintel[0] + P.lintel[1]) / 2, z: 0.283, transparent: true });
    attic(s.bearing, s.bearing < 212 ? s.bearing + 360 : s.bearing);
  }

  // The door: a deep reveal to the south, open to the sky beyond.
  {
    const D = ROOM.door;
    const f = new THREE.Group();
    const m = mouthAt(D.w);
    f.position.set(0, 0, m);
    f.rotation.y = Math.PI;
    for (const side of [-1, 1]) {
      const wall = new THREE.Mesh(new THREE.PlaneGeometry(D.d, D.h), trimMat);
      wall.rotation.y = side * -Math.PI / 2;
      wall.position.set(side * D.w / 2, D.h / 2, -D.d / 2);
      f.add(wall);
    }
    const head = new THREE.Mesh(new THREE.PlaneGeometry(D.w, D.d), trimMat);
    head.rotation.x = Math.PI / 2;
    head.position.set(0, D.h, -D.d / 2);
    f.add(head);
    hood(f, D.w, D.h, D.d, false);
    const dfloor = new THREE.Mesh(new THREE.PlaneGeometry(D.w, D.d + 6), stone(p.stone.floor, { rough: 0.6 }));
    dfloor.rotation.x = -Math.PI / 2;
    dfloor.position.set(0, -0.002, -(D.d + 6) / 2);
    dfloor.name = 'door-apron';                                      // hidden while the village's own porch lies there (village/index.js)
    f.add(dfloor);
    // The threshold slab, and on its room edge one violet line, where the commit graph starts.
    f.updateMatrix();
    boxIn(order, f.matrix, -D.w / 2 - 0.25, D.w / 2 + 0.25, 0, 0.06, -D.d, 0.55, 'back bottom');
    bar(f, [-D.w / 2, 0.072, 0.5], [D.w / 2, 0.072, 0.5], 0.024, slot);
    // The door portal, the deepest in the room: pilasters stepped three times, a lintel and a
    // head stepped three times, no label. Then the attic panel over it.
    for (const side of [-1, 1]) {
      const span = (a, b) => (side > 0 ? [a, b] : [-b, -a]);
      [[3.35, 0.24], [3.0, 0.36], [2.7, 0.48]].forEach(([x1, z1]) => boxIn(order, f.matrix, ...span(D.w / 2 + 0.002, x1), 0, D.h, -0.3, z1));
      boxIn(order, f.matrix, ...span(D.w / 2 + 0.002, 3.45), 0, ROOM.plinth[1][1], -0.3, 0.56);
    }
    boxIn(order, f.matrix, -3.35, 3.35, D.h + 0.002, D.h + 0.45, -0.3, 0.4);
    [0, 1, 2].forEach((i) => boxIn(order, f.matrix, -3.5 - 0.15 * i, 3.5 + 0.15 * i, D.h + 0.45 + 0.1 * i, D.h + 0.55 + 0.1 * i, -0.3, 0.48 + 0.08 * i));
    attic(180, 180);
    parts.door.add(f);
  }

  // The helical gallery: a thin slab climbing the wall above the bays, from SW (5.0) to SE (8.6).
  // Each landing is a platform that steps out into the room; the ramps between run narrower.
  const G = ROOM.gallery;
  const b0 = 225 - G.landingHalf;
  const b1 = 225 + 45 * 6 + G.landingHalf;
  const samples = [];
  for (let b = b0; b <= b1 + 1e-6; b += 0.5) samples.push(b);
  const top = [];
  const bottom = [];
  const inner = [];
  const up = [];
  const down = [];
  const inward = [];
  for (const b of samples) {
    const y = galleryY(b);
    const r = galleryInner(b);
    const [x, z] = bearing(b);
    top.push([at(b, G.outer - 0.01, y), at(b, r, y)]);
    bottom.push([at(b, r, y - G.thick), at(b, G.outer - 0.01, y - G.thick)]);
    inner.push([at(b, r, y), at(b, r, y - G.thick)]);
    up.push([0, 1, 0]);
    down.push([0, -1, 0]);
    inward.push([-x, 0, -z]);
  }
  const galleryMat = stone(p.stone.trim, { side: THREE.DoubleSide });
  for (const [rows, normals] of [[top, up], [bottom, down], [inner, inward]]) {
    const mesh = new THREE.Mesh(stripGeometry(rows, normals), galleryMat);
    mesh.receiveShadow = true;
    parts.gallery.add(mesh);
  }
  for (const b of [b0, b1]) {
    const y = galleryY(b);
    const r = galleryInner(b);
    parts.gallery.add(new THREE.Mesh(stripGeometry([[at(b, r, y), at(b, G.outer, y)], [at(b, r, y - G.thick), at(b, G.outer, y - G.thick)]], [[1, 0, 0], [1, 0, 0]]), galleryMat));
  }
  // A hairline along the slab's inner edge draws the climb from SW to SE.
  const along = (dr, dy) => new THREE.CatmullRomCurve3(samples.map((b) => new THREE.Vector3(...at(b, galleryInner(b) + dr, galleryY(b) + dy))));
  parts.hairlines.add(new THREE.Mesh(new THREE.TubeGeometry(along(-0.004, -G.thick / 2), 1400, 0.009, 6), lit(L.hairColor, L.hairline)));

  // The stair at SSW: a stone flight built into the wall between the door and the first landing,
  // one width from the first step to the last, its open edge on the first landing's own edge.
  // Solid steps with closed risers and a nosing, over one smooth soffit; on the room side the
  // string is cut to the steps, so the flight shows its profile. Its balustrade and the wall's
  // handrail follow the gallery's own, below.
  const S = ROOM.stair;
  const treadArc = (S.to - S.from) / S.steps;
  const rise = G.first / S.steps;
  const lineY = (b) => ((b - S.from) / (S.to - S.from)) * G.first;  // the pitch line, through each step's inner corner
  const noseArc = S.nose / (S.edge * RAD);
  const noseLip = 0.045;                                            // the nosing's depth
  const flight = new Acc();
  const [r0, r1] = [S.edge, S.outer];
  for (let k = 0; k < S.steps; k += 1) {
    const a = S.from + k * treadArc;
    const b = a + treadArc;
    const n = a - noseArc;
    const y = (k + 1) * rise;
    const [sa, sb] = [stairSoffit(a), stairSoffit(b)];
    flight.quad(at(n, r0, y), at(b, r0, y), at(b, r1, y), at(n, r1, y), [1, 1, 0.86, 0.86]);                                                    // the tread
    flight.quad(at(n, r1, y - noseLip), at(n, r0, y - noseLip), at(n, r0, y), at(n, r1, y), [0.82, 0.9, 0.98, 0.9]);                            // its nosing
    flight.quad(at(n, r1, y - noseLip), at(a, r1, y - noseLip), at(a, r0, y - noseLip), at(n, r0, y - noseLip), [0.6, 0.6, 0.6, 0.6]);          // the nosing's underside
    flight.quad(at(n, r0, y - noseLip), at(a, r0, y - noseLip), at(a, r0, y), at(n, r0, y), [0.9, 0.9, 1, 1]);                                  // and its end
    flight.quad(at(a, r1, y - rise), at(a, r0, y - rise), at(a, r0, y - noseLip), at(a, r1, y - noseLip), [0.62, 0.7, 0.76, 0.68]);             // the riser
    flight.quad(at(a, r0, sa), at(b, r0, sb), at(b, r0, y), at(a, r0, y), [0.8, 0.8, 0.96, 0.96]);                                              // the string, cut to the step
    if (sb > 0) flight.quad(at(a, r1, sa), at(b, r1, sb), at(b, r0, sb), at(a, r0, sa), [0.6, 0.6, 0.74, 0.74]);                                // the soffit
  }
  // The flight's head, from its soffit up to the landing's underside, so the slab and the flight
  // meet as one piece seen from below.
  flight.quad(at(S.to, r0, stairSoffit(S.to)), at(S.to, r1, stairSoffit(S.to)), at(S.to, r1, G.first - G.thick), at(S.to, r0, G.first - G.thick), [0.6, 0.6, 0.7, 0.7]);
  parts.stair.add(flight.mesh(stone(p.stone.trim, { ao: true, side: THREE.DoubleSide, grain }), 'flight'));
  // One hairline on the string, under the steps' corners, from just over the floor at the foot to
  // the landing's own line.
  {
    const run = [];
    for (let b = S.from + (0.085 / G.first) * (S.to - S.from); b < S.to; b += 0.5) run.push(new THREE.Vector3(...at(b, S.edge - 0.004, lineY(b) - 0.07)));
    run.push(new THREE.Vector3(...at(S.to, S.edge - 0.004, G.first - 0.07)));
    parts.hairlines.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(run), 160, 0.009, 6), lit(L.hairColor, L.hairline)));
  }
  const railMat = stone(p.stone.trim, { rough: 0.6 });

  // The balustrade: square posts, a flat top rail and one mid rail along the inner edge, landing
  // 1 to HEAD, with the trace on the top rail (the palette's trace role: chartreuse by day, Cryo
  // Blue after hours). Rails are swept square sections.
  const rails = new Acc();
  // A square section w by h swept along bearings bs, its top face at rOf(b), yOf(b).
  const sweepAlong = (acc, bs, rOf, yOf, w, h) => {
    for (let i = 0; i < bs.length - 1; i += 1) {
      const [a, b] = [bs[i], bs[i + 1]];
      const q = (bb, dr, dy) => at(bb, rOf(bb) + dr, yOf(bb) + dy);
      acc.quad(q(a, -w / 2, 0), q(b, -w / 2, 0), q(b, w / 2, 0), q(a, w / 2, 0));
      acc.quad(q(a, -w / 2, -h), q(b, -w / 2, -h), q(b, -w / 2, 0), q(a, -w / 2, 0), [0.9, 0.9, 1, 1]);
      acc.quad(q(b, w / 2, -h), q(a, w / 2, -h), q(a, w / 2, 0), q(b, w / 2, 0), [0.9, 0.9, 1, 1]);
      acc.quad(q(a, w / 2, -h), q(b, w / 2, -h), q(b, -w / 2, -h), q(a, -w / 2, -h), [0.8, 0.8, 0.8, 0.8]);
    }
  };
  // A square post, half its side h, from y0 to y1 at a bearing and radius.
  const post = (acc, b, r, y0, y1, h) => {
    const t = new THREE.Object3D();
    t.position.set(...at(b, r, y0));
    t.rotation.y = -b * RAD;
    t.updateMatrix();
    boxIn(acc, t.matrix, -h, h, 0, y1 - y0, -h, h, 'bottom');
  };
  const sweep = (rOff, yTop, w, h) => sweepAlong(rails, samples, (b) => galleryInner(b) + rOff, (b) => galleryY(b) + yTop, w, h);
  sweep(0.06, G.rail + 0.014, 0.055, 0.04);
  sweep(0.06, G.rail * 0.48, 0.03, 0.03);
  for (let b = b0 + 0.6; b <= b1; b += 2.6) post(rails, b, galleryInner(b) + 0.06, galleryY(b), galleryY(b) + G.rail - 0.026, 0.02);
  parts.rail.add(rails.mesh(stone(p.stone.trim, { rough: 0.6, ao: true, side: THREE.DoubleSide, grain }), 'balustrade'));

  // The stair's balustrade: the gallery's, brought down the flight's whole open edge to a newel at
  // the first riser. Its top rail keeps 0.9 m over the nosings and runs into the gallery's at the
  // landing, on the same line, the trace with it. On the wall, a handrail from past the door's
  // pilaster. Walk mode keeps visitors on the flight by the lane's own edges (walk.js), so on the
  // path neither is in the way (offPath); from the floor both are.
  {
    const guard = new Acc();
    const railTop = G.first + G.rail + 0.014;
    const railY = (b) => Math.min(lineY(b) + rise + 0.9, railTop);
    const railR = () => S.edge + 0.06;                               // the gallery's rail line
    const bs = [];
    for (let b = S.from; b < S.to; b += 0.5) bs.push(b);
    bs.push(S.to);
    sweepAlong(guard, bs, railR, railY, 0.055, 0.04);
    sweepAlong(guard, bs, railR, (b) => railY(b) - (railTop - G.first - G.rail * 0.48), 0.03, 0.03);
    for (let k = 2; k < S.steps - 1; k += 2) {
      const b = S.from + (k + 0.5) * treadArc;
      post(guard, b, railR(b), (k + 1) * rise, railY(b) - 0.026, 0.02);
    }
    post(guard, S.from, railR(S.from), 0, railY(S.from) + 0.06, 0.045);   // the newel
    const balustrade = guard.mesh(stone(p.stone.trim, { rough: 0.6, ao: true, side: THREE.DoubleSide, grain }), 'stair-balustrade');
    balustrade.userData.offPath = true;
    parts.rail.add(balustrade);
    const handrail = [];
    for (let b = S.rail; b <= S.to + 1e-6; b += 0.5) handrail.push(new THREE.Vector3(...at(b, R - 0.2, lineY(b) + rise + 0.9)));   // clear of the piers' faces
    const wallRail = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(handrail), 200, 0.018, 6), railMat);
    wallRail.userData.offPath = true;
    parts.rail.add(wallRail);
    // It returns to the wall at both ends and stands on a stub every few steps between (clear of
    // the slit at 202.5), so it reads as fixed to the stone, not a bar hung in the air.
    for (const b of [S.rail, 199.2, 206.4, 210.2, S.to]) {
      const y = lineY(b) + rise + 0.9;
      const stub = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(...at(b, R - 0.2, y)), new THREE.Vector3(...at(b, R, y))]), 1, 0.014, 6), railMat);
      stub.userData.offPath = true;
      parts.rail.add(stub);
    }
    // The trace comes down the top rail with it, so the line that climbs the wall starts at the foot.
    const line = bs.map((b) => new THREE.Vector3(...at(b, railR(b) - 0.01, railY(b) + 0.006)));
    const down = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(line), 240, 0.006, 6), lit(p.role.trace, mode === 'day' ? 1 : 0.42));
    down.name = 'stair-trace';
    parts.trace.add(down);
  }

  // Under the slab: sharp wedge brackets on the ramps, in pairs either side of each slit; under
  // each landing's plaque, a plinth stepped twice (the plaque is the resume station's).
  const under = new Acc();
  for (let i = 0; i < 6; i += 1) {
    const c = 225 + 45 * i;
    for (const off of [15.5, 19, 26, 29.5]) {
      const b = c + off;
      wedge(under, b, galleryInner(b) + 0.25, galleryY(b) - G.thick, 0.55, 0.12);
    }
  }
  const rf = G.landingInner - 0.05;
  for (let i = 0; i < 7; i += 1) {
    const c = 225 + 45 * i;
    const foot = G.first + G.rise * i - 0.62;
    arcBlock(under, rf - 0.035, G.landingInner + 0.03, c - 9.8, c + 9.8, foot - 0.07, foot, 'inner outer top bottom ends');
    arcBlock(under, rf - 0.005, G.landingInner, c - 9.2, c + 9.2, foot - 0.13, foot - 0.07, 'inner outer bottom ends');
  }
  parts.gallery.add(under.mesh(stone(p.stone.trim, { ao: true, side: THREE.DoubleSide, grain }), 'brackets'));
  const tracePath = samples.map((b) => new THREE.Vector3(...at(b, galleryInner(b) + 0.05, galleryY(b) + G.rail + 0.02)));
  const trace = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(tracePath), 1400, 0.006, 6), lit(p.role.trace, mode === 'day' ? 1 : 0.42));
  trace.name = 'rail-trace';
  parts.trace.add(trace);

  // The coffered dome: five rings of 32 stepped coffers between the springing and the collar,
  // the plain bands faceted on the same 32 (pantheon.js).
  const coffers = new Acc();
  cofferedDome(coffers);
  parts.dome.add(coffers.mesh(domeMat, 'coffers'));
  const neck = new Acc();
  collar(neck);
  parts.oculus.add(neck.mesh(stone(p.stone.trim, { side: THREE.DoubleSide, ao: true, grain, halo2: { ...aurora, strength: L.auroraTint * 2.2 } }), 'collar'));
  // The collar's one hairline, at the throat's lower edge.
  const lip = new THREE.Mesh(new THREE.RingGeometry(COLLAR.r[0], COLLAR.r[0] + 0.035, 192), lit(L.collarLine, L.collarLineStrength, { side: THREE.DoubleSide }));
  lip.rotation.x = Math.PI / 2;
  lip.position.y = COLLAR.y[0] - 0.002;
  parts.oculus.add(lip);

  // The entablature at the springing: an architrave step, the frieze band with its inscription,
  // a cornice stepped three times, and on the cornice's top a hidden cove light.
  const ent = new Acc();
  const FZ = ROOM.frieze;
  arcBlock(ent, FZ.architrave[2], R, 0, 360, FZ.architrave[0], FZ.architrave[1], 'inner top bottom');
  for (const [y0, y1, r0] of ROOM.cornice) arcBlock(ent, r0, R, 0, 360, y0, y1, 'inner top bottom');
  parts.cornice.add(ent.mesh(orderMat, 'cornice'));
  const motto = ctx.content.contact.motto;
  const segLen = (FZ.r * Math.PI) / 4;
  const friezeMap = friezeTexture(motto.toUpperCase(), segLen, FZ.y1 - FZ.y0, L.friezeGround, L.cutInk, L.cutLip);
  const friezeMat = stone('#ffffff', { grain, halo: { color: violet, strength: L.cove * 0.2, height: 0.6, base: FZ.y1 } });
  friezeMat.map = friezeMap;
  for (let k = 0; k < 8; k += 1) {
    const c = 22.5 + 45 * k;                           // each phrase centred over a pier, between two portals
    parts.frieze.add(new THREE.Mesh(bandGeometry(FZ.r, c - 22.5, c + 22.5, FZ.y0, FZ.y1, 48), friezeMat));
  }
  if (L.cove > 0) {
    const shelf = ROOM.cornice[2];
    const strip = new THREE.Mesh(new THREE.RingGeometry(shelf[2] + 0.04, shelf[2] + 0.2, 256), lit(violet, 0.9, { side: THREE.DoubleSide }));
    strip.rotation.x = -Math.PI / 2;
    strip.position.y = shelf[1] + 0.004;
    strip.name = 'cove';
    parts.cornice.add(strip);
  }
  parts.order.add(order.mesh(orderMat, 'order'));

  // Day: every opaque surface of the shell takes the sun's shadow and casts it, so the oculus
  // throws a disc and the coffers, reveals and portals shade themselves. Night: no shadows but
  // the card's.
  const day = mode === 'day';
  group.traverse((m) => {
    if (!m.isMesh) return;
    const solid = !m.material.transparent && !m.material.isMeshBasicMaterial;
    m.castShadow = day && (solid || !!m.userData.shade);
    m.receiveShadow = solid;
  });
  floor.receiveShadow = true;
  return { group, parts, anchors: A, stats: { coffers: coffers.triangles, collar: neck.triangles, order: order.triangles, cornice: ent.triangles, balustrade: rails.triangles, brackets: under.triangles } };
}
