// Somebody of the town as they are met at arm's reach: a body, clothes and hair of their own with pictures of their own, fetched only when a visitor comes near and drawn in the
// place of the one everybody sees from further off (figures.js), whose bones move them. A trial (branch trial/near-folk): one person, the old man by the fountain, by day.
//
//   public/world/near/<name>.near            made by world-models/town/near/ (pack.py says how it is written), gzipped as it stands
//   public/world/near/<name>-cloth.avif      the cloths laid flat, the leather, the papyrus and the bronze; -cloth-n: which way each spot leans, and how open it lies
//   public/world/near/<name>-skin.avif       his skin and an eye; -skin-n: which way it leans, and how it shines
//
// What is finer than those is worked out here and not fetched: the thread of the two weaves, the skin's grain, and the hairs of a lock.
//
//   const near = makeNear(ctx, f, name)      f: the figure (makeFigure()), whose district's light it has
//   near.update(eye, camera)                 once a frame; eye { x, y, z } or null
//   near.dispose()                           when its town is put away
/* global __NEAR_PEOPLE__ */
import { PARTS } from './material.js';
import { lightBytes, lightOne, unstuck, wholeBytes, within } from './near-light.js';
import { DYES } from './near-shapes.js';
import { MOST, QUARTER, TIME, asDrawn, company, costs, dotAt, entrance, fetching, hairShare, heading, inSight, nextBody, offBy, risen, soonest, stock, toMake, together, needed, wanted } from './one.js';
import { stepAt, stepsOfBody, waysOf } from './fewer.js';
import { gaze } from './reads.js';
import { FULL, LEAST, LEAST_CLOTH, PICTURES, bytes, fitting, mayGrow, nearest, opening, next as nextSheet, purse } from './sheets.js';

const STRONG = (globalThis.navigator?.deviceMemory ?? 8) >= 8 && !!globalThis.matchMedia?.('(pointer: fine)').matches;      // less only for who says so: Safari and Firefox never say, and with 250 all eighteen stood before the visitor with pictures too small (2 January 2027)
const ALL = STRONG ? 400e6 : 250e6;                                   // bytes on the card for all whole bodies together
const BEFORE = 6;                                                     // seconds: while the town is still being put together only who is wanted sooner than that is made ready. The town works up to forty milliseconds in a frame, and a body's own pieces in the same frames made half as many again over sixty (2 January 2027)
const FORESEEN = 6;                                                   // seconds ahead a larger picture is asked for: that long it took at the worst from its file to the card, on a busy machine
// The shade somebody throws on themselves is drawn anew once any bone has gone so far, metres, and else by turns, one of all a frame. A spot takes itself for shaded by what stands twelve millimetres or more before it (nfOwn(): five along its
// own way out, seven toward the sun): drawn by turns alone, seventeen frames late, a light hand went black in patches as it moved out of the place its map had it in.
const STIR = 0.008;
const REACH = 0.7;                                                    // metres from where somebody stands to the farthest of them
const LEASTS = [LEAST_CLOTH, LEAST, LEAST, LEAST];
// A device with little memory, or whose owner saves on data, makes nobody ready who is not near, and has three places and the milliseconds for the rest: it keeps the light ones longer.
const SPARE = !globalThis.navigator?.connection?.saveData && !(globalThis.navigator?.deviceMemory < 4);
const FETCH = SPARE ? Infinity : 90;                                  // metres off at which the whole one is asked for
const SHADED = 40;                                                    // and nobody who is out of view farther off than this keeps a map of their own shade: whoever is drawn has one, or they would change in full view
const AT_ONCE = 2;                                                    // so many are fetched, and so many unpacked, at the same time
const AGAIN = 10;                                                     // seconds before a file that failed in the background is asked for again
const SHADE = 512;                                                    // a side of the map of its own shadow on itself
const [WIDE, HIGH, NIGH, LONG] = [1.9, 2.1, 0.1, 5.9];                // what the sun's camera sees of them, metres: across, up, from how far off it, and how deep
const RAD = Math.PI / 180;

// ---- the file ----

// What takes long is worked out beside the page (near-worker.js), which is let go of when nobody waits for it.
let worker = null;
let asked = 0;
const waiting = new Map();
function beside(message, give = []) {
  if (!worker) {
    const mine = worker = new Worker(new URL('./near-worker.js', import.meta.url), { type: 'module' });
    const answered = ({ id, error, ...what }) => {
      const one = waiting.get(id);
      waiting.delete(id);
      if (!waiting.size) { mine.terminate(); worker = null; }
      if (error) one?.failed(new Error('near: ' + error)); else one?.done(what);
    };
    mine.onmessage = ({ data }) => answered(data);
    mine.onerror = (e) => { for (const id of [...waiting.keys()]) answered({ id, error: e.message || 'the worker did not start' }); };
  }
  asked += 1;
  const id = asked;
  return new Promise((done, failed) => { waiting.set(id, { done, failed }); worker.postMessage({ ...message, id }, give); });
}
// A worker whose own file never comes answers nobody: all who wait for it are told.
function halted() {
  const all = [...waiting.values()];
  waiting.clear();
  worker?.terminate();
  worker = null;
  for (const one of all) one.failed(new Error('near: the worker did not answer'));
}
// And what only the page can do is done a piece a frame. A page that is hidden has no frames: it waits no longer than a moment.
const frame = () => new Promise((done) => { const t = setTimeout(done, 200); requestAnimationFrame(() => { clearTimeout(t); setTimeout(done); }); });      // after that frame is drawn, not in it
// signal: what this is a piece of is given up, and ends here.
const breath = async (signal) => { await frame(); signal?.throwIfAborted(); };

async function opened({ THREE }, blob) {
  const file = await blob.arrayBuffer();
  const { doc, shapes } = await beside({ file }, [file]);
  return { doc, geometry: shaped(THREE, shapes) };
}
function shaped(THREE, parts) {
  const geometry = {};
  for (const [name, { attributes, index, groups, userData }] of Object.entries(parts)) {
    const g = geometry[name] = new THREE.BufferGeometry();
    for (const [k, [array, itemSize, normalized, half]] of Object.entries(attributes)) g.setAttribute(k, Object.assign(new THREE.BufferAttribute(array, itemSize, normalized), half && { isFloat16BufferAttribute: true }));      // half: numbers of 16 bits, by the mark three asks for
    g.setIndex(new THREE.BufferAttribute(index, 1));
    for (const { start, count, materialIndex } of groups) g.addGroup(start, count, materialIndex);
    g.userData = userData;
  }
  return geometry;
}

// ---- pictures ----

// Room for a picture on the card, with nothing in it yet: the one sort three does not fill itself.
const roomFor = ({ THREE, renderer }, width, height, colour) => Object.assign(new THREE.FramebufferTexture(width, height), { generateMipmaps: true, minFilter: 1008, magFilter: 1006, anisotropy: Math.min(4, renderer.capabilities.getMaxAnisotropy()), colorSpace: colour ? THREE.SRGBColorSpace : THREE.NoColorSpace });
async function picture(ctx, blob, colour, undo) {
  const bitmap = await createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  const map = roomFor(ctx, bitmap.width, bitmap.height, colour);      // laid() fills it
  undo.push(() => { bitmap.close(); map.dispose(); });
  return { map, bitmap };
}
// A picture goes to the card in strips, one a frame: whole it holds the page for twenty milliseconds.
const STRIP = 256;
async function laid({ renderer }, { map, bitmap }, signal) {
  const { width, height } = bitmap;
  const gl = renderer.getContext();
  const onMap = (work) => { renderer.state.bindTexture(gl.TEXTURE_2D, renderer.properties.get(map).__webglTexture); work(); renderer.state.unbindTexture(); };
  await breath(signal);
  renderer.initTexture(map);
  for (let y = 0; y < height; y += STRIP) {
    const strip = await createImageBitmap(bitmap, 0, y, width, Math.min(STRIP, height - y), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    try {
      await breath(signal);
      onMap(() => gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, gl.RGBA, gl.UNSIGNED_BYTE, strip));
    } finally { strip.close(); }
  }
  await breath(signal);
  onMap(() => gl.generateMipmap(gl.TEXTURE_2D));
  bitmap.close();
}
// The same picture without its finest levels: those the card made of it, copied as they are, so that a spot which needs none of the finest looks the same out of either.
function lesser(ctx, from, side) {
  const { THREE, renderer } = ctx;
  const step = Math.round(Math.log2(from.image.width / side));
  const [wide, tall] = [from.image.width >> step, from.image.height >> step];
  const map = roomFor(ctx, wide, tall, from.colorSpace === THREE.SRGBColorSpace);
  renderer.initTexture(map);
  const gl = renderer.getContext();
  const was = gl.getParameter(gl.READ_FRAMEBUFFER_BINDING);
  const window_ = gl.createFramebuffer();
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER, window_);
  renderer.state.bindTexture(gl.TEXTURE_2D, renderer.properties.get(map).__webglTexture);
  for (let level = 0; Math.max(wide, tall) >> level; level += 1) {
    gl.framebufferTexture2D(gl.READ_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, renderer.properties.get(from).__webglTexture, level + step);
    gl.copyTexSubImage2D(gl.TEXTURE_2D, level, 0, 0, 0, 0, Math.max(1, wide >> level), Math.max(1, tall >> level));
  }
  renderer.state.unbindTexture();
  gl.bindFramebuffer(gl.READ_FRAMEBUFFER, was);
  gl.deleteFramebuffer(window_);
  return map;
}
// From which of its levels on a picture is looked at, the card's own bound: a larger one put in with as many shut as it is larger by looks as the smaller one did, for that is its very levels.
function shut({ renderer }, map, levels) {
  const gl = renderer.getContext();
  renderer.initTexture(map);
  renderer.state.bindTexture(gl.TEXTURE_2D, renderer.properties.get(map).__webglTexture);
  gl.texParameterf(gl.TEXTURE_2D, gl.TEXTURE_MIN_LOD, levels);
  renderer.state.unbindTexture();
}
// A picture of that side, out of its file. The whole of it is on the card for a moment, for its levels are made there.
async function pictureOf(ctx, blob, colour, side, signal) {
  const undo = [];
  const one = await picture(ctx, blob, colour, undo);
  try {
    await laid(ctx, one, signal);
    return side < one.map.image.width ? lesser(ctx, one.map, side) : one.map;
  } catch (e) { for (const f of undo) f(); throw e; } finally { if (side < one.map.image.width) one.map.dispose(); }
}
// What is broad in a weave, half a metre of it, drawn once from the weave's own tile so that a spot needs one look and not eight: red, threads spun thicker
// and thinner; green, several together of one fleece; blue, where the fuller has trodden it close; alpha, bars of looser and of closer rows.
async function streaks({ THREE, renderer }, fine, signal, undo) {
  const target = new THREE.WebGLRenderTarget(1024, 1024, { depthBuffer: false, generateMipmaps: true, minFilter: 1008, wrapS: 1000, wrapT: 1000, anisotropy: 4 });      // the numbers tile() uses
  undo.push(() => target.dispose());
  const material = new THREE.ShaderMaterial({
    depthTest: false, depthWrite: false, uniforms: { nfFine: { value: fine } }, vertexShader: 'varying vec2 at; void main() { at = uv; gl_Position = vec4(position.xy * 2.0, 0.0, 1.0); }',
    fragmentShader: `uniform sampler2D nfFine; varying vec2 at; float z(vec2 k, float o) { return texture2D(nfFine, at * k + o).z; }
void main() { gl_FragColor = vec4(0.5 * (z(vec2(1.0, 14.0), 0.21) + z(vec2(14.0, 1.0), 0.43)), 0.5 * (z(vec2(1.0, 5.0), 0.57) + z(vec2(5.0, 1.0), 0.11)), smoothstep(0.9, 1.3, z(vec2(1.0), 0.4) + 0.5 * z(vec2(2.0), 0.2)), smoothstep(0.35, 0.75, 0.6 * z(vec2(1.0, 5.0), 0.13) + 0.6 * z(vec2(1.0, 12.0), 0.61))); }`,
  });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), material);
  quad.frustumCulled = false;
  const eye = new THREE.OrthographicCamera();
  const was = renderer.getRenderTarget();
  renderer.setRenderTarget(target);
  const linked = renderer.compileAsync(quad, eye);
  renderer.setRenderTarget(was);
  try {
    await linked;
    await breath(signal);
    renderer.setRenderTarget(target);
    renderer.render(quad, eye);
    renderer.setRenderTarget(was);
  } finally {
    quad.geometry.dispose();
    material.dispose();
  }
  return target.texture;
}
// ---- the shaders ----

// A hair goes with one bone, and with the whole of it.
const HAIR_TURN = 'mat4 vlTurn = vlPart(int(nfWho.x + 0.5));';
const TURN = `mat4 vlTurn = vlPart(int(nfWho.x + 0.5)) * nfMuch.x + vlPart(int(nfWho.y + 0.5)) * nfMuch.y + vlPart(int(nfWho.z + 0.5)) * nfMuch.z + vlPart(int(nfWho.w + 0.5)) * nfMuch.w;`;
// NF_MANY: the light ones are drawn all in one (manyOf()), and what is each one's own stands in a row of a picture, nfBook: how their bones stand in the town, and after them what follows here. nfOne says at each corner whose it is.
const [OF_SHADE, OF_SKULL, OF_DYE, OF_MORE] = [PARTS * 4, PARTS * 4 + 4, PARTS * 4 + 5, PARTS * 4 + 8];      // OF_MORE: whether they are drawn, how far the arm has risen, where their lips are, and how much colour their hair keeps in shade
const BOOK = PARTS * 4 + 9;
const PARTED = `
#ifdef NF_MANY
uniform highp sampler2D nfBook; attribute float nfOne;
vec4 nfRead(int at) { return texelFetch(nfBook, ivec2(at, int(nfOne + 0.5)), 0); }
mat4 nfFour(int at) { return mat4(nfRead(at), nfRead(at + 1), nfRead(at + 2), nfRead(at + 3)); }
mat4 vlPart(int i) { return nfFour(i * 4); }
#else
uniform mat4 vlParts[${PARTS}];
#define vlPart(i) vlParts[i]
#endif`;
// Their maps of their own shade lie side by side in one.
const TILES = 5;
const DOWN = Math.ceil(__NEAR_PEOPLE__.length / TILES);
const SHADES = `
#ifdef NF_MANY
float nfShadeAt(vec3 s) { float row = floor(NF_ROW + 0.5); return textureLod(nfShade, vec3((s.xy + vec2(mod(row, ${TILES}.0), floor(row / ${TILES}.0))) / vec2(${TILES}.0, ${DOWN}.0), s.z), 0.0); }
#else
#define nfShadeAt(s) textureLod(nfShade, s, 0.0)
#endif`;
// The town's daylight (material.js), as much of it as falls on somebody who stands in the open: the sun, the sky and the warm paving, the shade of what stands round them, and
// their own. No lamps, no shops, no room. How much of the town's sun a corner has, and how much sunlit ground lies before it, is worked out at the corners.
const LIGHT = `
uniform vec3 nfLight; uniform vec3 nfWarm; uniform vec3 nfCool; uniform vec3 vlSunDir; uniform vec3 vlSky; uniform vec3 vlEarth; uniform vec3 vlShut;
uniform highp sampler2DShadow nfShade;
#ifndef NF_MANY
uniform mat4 nfShadeM;
#endif${SHADES}
vec3 nfAir(vec3 n, float open_, float sunny, float ground) {
  float seen = smoothstep(0.05, 0.75, open_);
  vec3 sum = 0.92 * mix(vlEarth, vlSky, 0.5 + 0.5 * n.y) * mix(vlShut, vec3(1.0), smoothstep(0.0, 0.95, open_));
  vec3 back = nfWarm * ((0.5 - 0.5 * n.y) * (0.26 + 0.90 * ground) * mix(0.42, 1.0, seen));
  back += nfCool * ((0.62 * max(n.y, 0.0) + 0.11 * (1.0 - abs(n.y))) * mix(0.16, 1.0, seen));
  return sum + back * (1.0 - 0.85 * sunny);
}`;
// What shade a wool has (CLOTH_LIT) is asked at every spot: asked at the corners, the brown for pale wool ran from a cream edge into the red or blue beside it. NF_CORNERS: whoever would take longer than there is
// with it has it asked at the corners, as everybody had it until 1 Jan 2027 (shadeAt: 'corners' in their file).
const DYED = `
// CLOTH_LIT's numbers for wool in shade were found for undyed wool, the brown of its stripes, and a madder red mantle. How far another dye is from those, and what its own shade is:
vec4 nfDyed(float kind, vec3 c) {
  bool twill = kind > 1.5; vec3 hue = c / max(dot(c, twill ? vec3(0.45, 0.45, 0.10) : vec3(0.30, 0.55, 0.15)), 0.001);
  vec3 off = hue - (twill ? vec3(1.61, 0.53, 0.34) : vec3(1.16, 1.0, 0.68)); float brown = twill ? 0.0 : clamp(dot(off, vec3(1.038, -0.449, -0.351)), 0.0, 1.0);
  return vec4(twill ? mix(vec3(1.0), hue, 0.4) : hue * vec3(0.94, 1.0, 1.20), smoothstep(0.10, 0.17, length(off - brown * vec3(0.74, -0.32, -0.25)) - 0.15 * brown));
}`;
const CORNERS = `
attribute vec4 nfWho; attribute vec2 nfSort;
#ifndef NF_HAIR
attribute vec4 nfMuch;
#endif
attribute vec2 nfAt;${PARTED}
#ifdef NF_MANY
#define NF_ROW nfOne
mat4 nfShadeM; vec4 nfSkull; vec3 nfDye[3]; float nfHue; float nfFar;
#ifndef NF_HAIR
flat varying mat4 vNfShadeM; flat varying vec2 vNfMine;
#endif
#endif
#ifdef NF_CLOTH
attribute vec3 nfGive;
#ifndef NF_MANY
uniform float nfFar;
#endif
#ifdef NF_CORNERS
uniform sampler2D nfColour; varying vec4 vNfDye;${DYED}
#endif
#endif
varying vec2 vNf;
#ifdef NF_SKIN
varying vec3 vNfFace;
#endif
#ifdef NF_GAZE
uniform vec3 nfEyes[2]; uniform vec3 nfGaze[3]; uniform vec3 nfEyeAt; uniform float nfReads;
// The balls stay as they are, and the lids' shade with them: what goes is where on the sheet's round each corner reads.
vec2 nfSeen(vec3 p) {
  bool left = distance(p, nfEyes[0]) < distance(p, nfEyes[1]); vec3 e = normalize(p - (left ? nfEyes[0] : nfEyes[1])); vec3 d = vec3(dot(e, nfGaze[0]), dot(e, nfGaze[1]), dot(e, nfGaze[2])); vec2 s = vec2(left ? d.x : -d.x, -d.y);
  return nfEyeAt.xy + s / max(length(s), 0.0001) * (nfEyeAt.z * min(1.0, acos(clamp(d.z, -1.0, 1.0)) / 1.8325957));
}
#endif
#ifdef NF_HAIR
attribute vec3 nfWay; attribute float nfFat; attribute float nfStep;
#ifndef NF_MANY
uniform vec4 nfSkull; uniform vec3 nfDye[3]; uniform float nfHue;
#endif
uniform float nfTall; uniform float nfMore; varying vec3 vNfLit;
#ifdef NF_ONE
varying float vNfThin;
#else
varying float vNfLane;
#endif
#else
varying vec2 vNfSort; varying vec3 vNfRest; varying vec3 vVlPos; varying vec3 vVlNormal; varying vec2 vNfTown;
#endif
#ifndef NF_FIRST
uniform highp sampler2DShadow vlShadow; uniform mat4 vlShadowM; uniform float vlTexel;
float nfTownAt(vec3 p) { vec3 s = (vlShadowM * vec4(p, 1.0)).xyz; return all(greaterThan(s.xy, vec2(0.004))) && all(lessThan(s.xy, vec2(0.996))) && s.z < 1.0 ? textureLod(vlShadow, vec3(s.xy, s.z - 0.0006), 0.0) : 1.0; }
float nfTownOn(vec3 p) { vec3 a = vec3(1.0, 0.0, 0.0) * 0.03, b = vec3(0.0, 0.0, 1.0) * 0.03; return 0.25 * (nfTownAt(p + a) + nfTownAt(p - a) + nfTownAt(p + b) + nfTownAt(p - b)); }
float nfGround(vec3 p, vec3 n) { float r = 0.9 + 0.62 * max(p.y + 0.45, 0.0); vec3 m = vec3(p.x + n.x * r * 1.15, -0.20, p.z + n.z * r * 1.15); r *= 0.7;
  return 0.25 * (nfTownAt(m + vec3(r, 0.0, 0.2 * r)) + nfTownAt(m - vec3(r, 0.0, 0.2 * r)) + nfTownAt(m + vec3(-0.2 * r, 0.0, r)) + nfTownAt(m - vec3(-0.2 * r, 0.0, r))); }
${LIGHT}
#endif
invariant gl_Position; uniform float nfFiner;      // how many times half as fine as the whole one's the sheets are
void main() {
  #ifdef NF_MANY
  vec4 more = nfRead(${OF_MORE});
  if (more.x < 0.5) { gl_Position = vec4(0.0); return; }
  nfShadeM = nfFour(${OF_SHADE}); nfFar = more.y;
  #ifdef NF_HAIR
  nfSkull = nfRead(${OF_SKULL}); nfDye[0] = nfRead(${OF_DYE}).rgb; nfDye[1] = nfRead(${OF_DYE + 1}).rgb; nfDye[2] = nfRead(${OF_DYE + 2}).rgb; nfHue = more.w;
  #else
  vNfShadeM = nfShadeM; vNfMine = vec2(nfOne, more.z);
  #endif
  #endif
  #ifdef NF_HAIR
  ${HAIR_TURN}
  #else
  ${TURN}
  #endif
  mat4 m = modelMatrix * vlTurn; vec3 at = position;
  #ifdef NF_CLOTH
  at += nfGive * nfFar;
  #endif
  vec4 w = m * vec4(at, 1.0); w /= w.w;      // the bones' shares are whole bytes and may come to 254: so far from the town's middle that is a hand's breadth
  vec4 mv = viewMatrix * w; vNf = nfAt;
  #ifdef NF_GAZE
  #ifdef NF_MANY
  if (nfSort.x > 5.5 && abs(nfOne - nfReads) < 0.5) vNf = nfSeen(position);      // of all in the batch only the one who reads
  #else
  if (nfSort.x > 5.5) vNf = nfSeen(position);
  #endif
  #endif
  #if !defined(NF_FIRST)
  #ifdef NF_HAIR
  // Behind a ball inside his own head nothing of it is seen, and it is not lit: so far inside that the next spots of the same hair are behind it too. 
  vec3 ray = w.xyz - cameraPosition; float off = length(ray); ray /= off; vec3 skull = nfSkull.xyz - cameraPosition; float along = dot(skull, ray); float inside = nfSkull.w - nfStep;
  if (inside > 0.0 && off > along + nfStep && along > 0.0 && dot(skull, skull) - along * along < inside * inside) { vNfLit = vec3(0.0); gl_Position = vec4(0.0); return; }
  #endif
  vec3 n = mat3(m) * normal; n /= max(length(n), 0.001);
  #ifndef NF_HAIR
  float ground = nfGround(w.xyz, n); float town = nfTownOn(w.xyz + n * 0.07);
  vNfSort = nfSort; vNfRest = position; vVlPos = w.xyz; vVlNormal = n; vNfTown = vec2(town, ground);
  #ifdef NF_SKIN
  vNfFace = normal;
  #endif
  #ifdef NF_CORNERS
  vNfDye = nfDyed(nfSort.x, textureLod(nfColour, nfAt, 3.0 - nfFiner).rgb);
  #endif
  #endif
  #endif
  #ifdef NF_HAIR
  vec3 way = normalize(mat3(m) * nfWay); vec3 to = normalize(cameraPosition - w.xyz);
  #ifdef NF_ONE
  const bool one = true;
  #else
  const bool one = false;
  #endif
  float of = nfSort.x - 2.0; float t = nfAt.y; float level = floor(nfSort.y * 0.5); float tone = one ? nfSort.y - 2.0 * level : 0.45 + 0.4 * fract(nfSort.y * 0.5);
  if (!one && level < 0.5) tone = nfSort.y < 0.0 ? -nfSort.y : 0.72;      // below nothing: said by a light file, which has flat locks alone
  float open_ = !one ? 0.55 * mix(0.20, 1.0, smoothstep(0.1, 0.9, t)) : of > 2.5 ? 0.9 : mix(0.13, 1.0, smoothstep(0.0, 0.75, t));
  if (level > 0.5) open_ = (level < 1.5 ? 0.22 : level < 2.5 ? 0.58 : 0.95) * (one ? 1.0 : 0.62);      // lies so deep in the hair
  vec3 c = mix(mix(nfDye[0], nfDye[1], min(1.0, tone * 2.0)), nfDye[2], max(0.0, tone * 2.0 - 1.0)) * mix(0.58, 1.0, open_);
  float ndl = dot(n, vlSunDir); float sunny = ndl > -0.20 ? nfTownOn(w.xyz + n * 0.07) * smoothstep(-0.20, 0.08, ndl) : 0.0; float sun = 0.0;      // where no sun comes no shade is looked up
  if (sunny > 0.0) {
  vec3 s = (nfShadeM * vec4(w.xyz + n * (0.005 + 0.013 * (1.0 - clamp(ndl, 0.0, 1.0))), 1.0)).xyz;
  float own = all(greaterThan(s, vec3(0.002))) && all(lessThan(s, vec3(0.998))) ? nfShadeAt(vec3(s.xy, s.z - 0.0012)) : 1.0;
  sun = sunny * own * smoothstep(0.02, 0.30, open_ + 0.06); }
  sunny *= mix(0.45, 1.0, sun) * smoothstep(0.05, 0.50, ndl);
  vec3 ind = nfAir(n, 0.12 + 0.88 * open_, sunny, sunny > 0.97 || n.y > 0.97 ? 0.85 : nfGround(w.xyz, n)) * c * 0.3183;
  ind = mix(vec3(dot(ind, vec3(0.30, 0.55, 0.15))) * vec3(1.12, 1.0, 0.86), ind, nfHue) * 1.38;
  vNfLit = ind;
  if (sun > 0.0) { float g = sqrt(max(0.0, 1.0 - pow(dot(way, normalize(vlSunDir + to)), 2.0))); vNfLit += nfLight * sun * (c * (0.3183 * 1.16 * max(ndl, 0.0)) + open_ * (one && of > 2.5 ? 0.12 : 1.0) * (0.055 * pow(g, 90.0) + c * (0.07 * pow(g, 14.0) + 0.10 * max(0.0, -ndl)))); }
  // A hair is drawn at least a pixel and a half wide and as faint as it is thinner than that.
  #ifdef NF_ONE
    vec3 out_ = normalize(cross(mat3(viewMatrix) * way, mv.xyz) + 1e-7); float px = -mv.z * 2.0 / (projectionMatrix[1][1] * nfTall);
    float fat = 0.5 * nfFat * nfMore * mix(1.0, 0.45, t * t); float half_ = max(fat, 0.75 * px); vNfThin = fat / half_;
    mv.xyz += out_ * ((nfAt.x * 2.0 - 1.0) * half_);
  #else
  vNfLane = nfSort.x;
  #endif
  #endif
  gl_Position = projectionMatrix * mv;
}`;
const SHARED = `
varying vec2 vNf; varying vec2 vNfSort; varying vec3 vNfRest; varying vec3 vVlPos; varying vec3 vVlNormal; varying vec2 vNfTown;
float nfGrit(vec2 p) { vec2 i = floor(p); vec2 f = p - i; f *= f * (3.0 - 2.0 * f); vec4 h = fract(sin(vec4(i.x, i.x + 1.0, i.x, i.x + 1.0) * 127.1 + vec4(i.yy, i.yy + 1.0) * 311.7) * 4375.85); return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y); }
#ifdef NF_MANY
flat varying mat4 vNfShadeM; flat varying vec2 vNfMine; uniform highp sampler2DArray nfColour; uniform highp sampler2DArray nfLean;
#define NF_ROW vNfMine.x
#define nfLips vNfMine.y
#define nfShadeM vNfShadeM
#define nfPaint(q) texture(nfColour, vec3(q, vNfMine.x))
#define nfPaintAt(q, l) textureLod(nfColour, vec3(q, vNfMine.x), l)
#define nfSlope(q) texture(nfLean, vec3(q, vNfMine.x))
#else
uniform float nfLips; uniform sampler2D nfColour; uniform sampler2D nfLean;
#define nfPaint(q) texture2D(nfColour, q)
#define nfPaintAt(q, l) textureLod(nfColour, q, l)
#define nfSlope(q) texture2D(nfLean, q)
#endif
uniform sampler2D nfFine; uniform sampler2D nfTwill; uniform sampler2D nfStreaks; uniform sampler2D nfNap; uniform vec2 nfSheet; uniform float nfFiner;
float nfOpen = 1.0; float nfRough = 0.8; float nfDeep = 1.0; float nfSun = 1.0; float nfOff = 1.0; vec3 nfFineN = vec3(0.0, 0.0, 1.0); vec2 nfAcross; vec2 nfDown;      // the last two: how the place on the sheet changes from pixel to pixel
${LIGHT}
${'' /* his own shadow on himself. On cloth each of the four looks is for where the cloth itself is there, as it slopes toward the sun (tilt): with one depth for all four a sleeve the sun only grazes shaded itself in stripes, and a finer map drew them sharper */}
float nfOwn(vec3 n) {
  vec3 s = (nfShadeM * vec4(vVlPos + n * (nfOff * (0.005 + 0.013 * (1.0 - clamp(dot(n, vlSunDir), 0.0, 1.0)))), 1.0)).xyz;
  if (any(lessThan(s, vec3(0.002))) || any(greaterThan(s, vec3(0.998)))) return 1.0;
  // Four looks, sixteen spots weighted as a tent three wide (material.js vlShade()). Five in a round that is turned from pixel to pixel are as soft, but at the edge of the shade lay on his skin as a woven grid.
  vec2 g = s.xy * ${SHADE}.0 - 0.5; vec2 f = fract(g); vec2 base = (floor(g) + 0.5) / ${SHADE}.0; float z = s.z - 0.0012;
  vec2 w0 = 3.0 - 2.0 * f; vec2 w1 = 1.0 + 2.0 * f; vec4 at = vec4(base + ((2.0 - f) / w0 - 1.0) / ${SHADE}.0, base + (f / w1 + 1.0) / ${SHADE}.0);
  vec4 deep = vec4(z);
  #ifdef NF_CLOTH
  // the sun's camera is ${WIDE} m wide, ${HIGH} high and ${LONG} long
  vec2 tilt = vec2(${(WIDE ** 2).toFixed(2)} * dot(n, vec3(nfShadeM[0].x, nfShadeM[1].x, nfShadeM[2].x)), ${(HIGH ** 2).toFixed(2)} * dot(n, vec3(nfShadeM[0].y, nfShadeM[1].y, nfShadeM[2].y))) / (${LONG.toFixed(1)} * max(dot(n, vlSunDir), 0.1));
  vec4 by = (at - s.xyxy) * tilt.xyxy; deep += by.xzxz + by.yyww;
  #endif
  return (w0.x * w0.y * nfShadeAt(vec3(at.xy, deep.x)) + w1.x * w0.y * nfShadeAt(vec3(at.zy, deep.y)) + w0.x * w1.y * nfShadeAt(vec3(at.xw, deep.z)) + w1.x * w1.y * nfShadeAt(vec3(at.zw, deep.w))) / 16.0;
}`;
// Along and down a sheet on the surface, as paint.py had them (frames()), from how the places on it change from pixel to pixel.
const LEAN = `
{
  vec3 q0 = dFdx(vVlPos); vec3 q1 = dFdy(vVlPos); vec2 s0 = nfAcross; vec2 s1 = nfDown;
  vec3 a = cross(q1, normal); vec3 b = cross(normal, q0);
  vec3 t = a * s0.x + b * s1.x; vec3 d = a * s0.y + b * s1.y;
  float l = max(dot(t, t), dot(d, d)); float k = l == 0.0 ? 0.0 : inversesqrt(l);
  vec2 g = nfFineN.xy;
  normal = normalize(t * (k * g.x) + d * (k * g.y) + normal * sqrt(max(0.05, 1.0 - dot(g, g))));
}`;
const CLOTH = `
{
  vec4 c = nfPaint(vNf); vec4 l = nfSlope(vNf); vec2 m = vNf * nfSheet; float kind = floor(vNfSort.x + 0.5);
  vec2 stray = 0.0009 * vec2(sin(m.y * 37.0 + 2.0 * sin(m.x * 11.0)), sin(m.x * 41.0 + 2.0 * sin(m.y * 13.0)));      // no row of a hand loom is straight
  bool wool = kind < 2.5; vec4 broad = texture2D(nfStreaks, m / 0.5);
  vec3 w = kind < 1.5 ? texture2D(nfFine, (m + stray) / 0.0400).xyz : texture2D(nfTwill, m / 0.0400).xyz;
  float px = length((abs(nfAcross) + abs(nfDown)) * nfSheet); float near = 1.0 - smoothstep(0.0006, 0.0030, px);
  nfOpen = wool ? l.b : vNfSort.y; vec2 lean = l.rg * 2.0 - 1.0;
  float down = m.y - 1.365;
  if (kind < 1.5 && abs(down - 0.055) < 0.065 && m.x < 2.07) {      // a tunic's front and back are painted apart and meet over the shoulders (shape.py, TUNIC_AT): there each goes over into the tone between the two
    vec2 q = vec2(m.x, 1.387) / nfSheet; vec3 mine = nfPaintAt(q, 3.0 - nfFiner).rgb; q.x = 2.070 / nfSheet.x - q.x;
    c.rgb *= mix(vec3(1.0), sqrt(nfPaintAt(q, 3.0 - nfFiner).rgb / max(mine, 0.01)), 1.0 - smoothstep(0.02, 0.12, down));
  }
  if (wool) {
    #ifdef NF_CORNERS
    nfShady = vNfDye;
    #else
    nfShady = nfDyed(kind, nfPaintAt(vNf, 2.0 - nfFiner).rgb);
    #endif
    float dyed = kind < 1.5 ? 1.0 - smoothstep(0.020, 0.075, dot(c.rgb, vec3(0.30, 0.55, 0.15))) : 0.0;      // his tunic's stripes: beaten so close that only the one thread is seen
    float slack = kind < 1.5 ? broad.a : 0.0;      // bars of looser and of closer rows
    float fulled = kind < 1.5 ? 0.0 : 0.45 + 0.45 * broad.b;      // trodden in the fuller's vat until the weave shows only here and there
    vec2 lies = (w.xy * 2.0 - 1.0) * (kind < 1.5 ? 0.80 + 0.20 * slack : 0.62 * (1.0 - fulled)); float deep = 0.50 + 0.98 * smoothstep(0.10 + 0.16 * slack, 0.86, w.z);
    if (dyed > 0.0) { float row = 6.2832 * (m.y + stray.y) / 0.0015; lies = mix(lies, vec2(0.10 * sin(6.2832 * m.x / 0.0021), 0.42 * sin(row)), dyed); deep = mix(deep, 0.86 + 0.28 * cos(row), dyed); }
    lean += lies * near;
    c.rgb *= mix(1.0, deep, 0.85 * near);
    if (kind < 1.5) {      // here and there a thread spun double or from a darker fleece, and a burr
      vec2 th = (m + stray) / 0.00125; vec2 nr = floor(th);
      vec2 odd = fract(sin(nr * 12.9898 + 4.1) * 43758.5453); vec2 part = fract(sin(floor(th.yx / 60.0) * 7.31 + nr * 3.7) * 9631.77);
      c.rgb *= 1.0 - near * (1.0 - dyed) * (0.09 * step(0.975, odd.x) * step(0.6, part.x) + 0.11 * step(0.96, odd.y) * step(0.5, part.y) - 0.08 * step(odd.y, 0.05));
      vec2 cell = floor(m / 0.045);
      if (fract(dot(cell, vec2(0.37, 0.71))) >= 0.78) {      // one cell in five has a burr
        vec2 at = (cell + 0.2 + 0.6 * fract(sin(cell.yx * 31.7 + cell * 17.3) * 5123.1)) * 0.045; float burr = (1.0 - smoothstep(0.0006, 0.0021, length((m - at) * vec2(0.6, 1.0)))) * (1.0 - dyed);
        c.rgb *= 1.0 + 0.10 * burr * near; lean += (m - at) / 0.0021 * burr * near * 0.35;
      }
    }
    if (kind < 1.5) c.rgb *= 1.0 - 0.07 * (slack - 0.5) * (1.0 - dyed);
    float slub = 2.0 * broad.r;      // threads spun thicker and thinner, dyed deeper and paler
    c.rgb *= 1.0 + (kind < 1.5 ? 0.08 : 0.42) * (slub - 1.10);
    float heather = 2.0 * broad.g;      // and several together, of one fleece
    c.rgb *= 1.0 + (kind < 1.5 ? 0.05 : 0.50) * (heather - 1.10);
    if (kind > 1.5) {      // a nap of loose fibres lies over it, combed no way in particular
      vec3 f0 = texture2D(nfNap, m / 0.05).xyz;
      lean += (f0.xy * 2.0 - 1.0) * 0.60 * near * fulled; c.rgb *= mix(1.0, 0.62 + 0.84 * f0.z, near * fulled);
    }
    nfRough = 0.94;
  } else if (kind < 3.5) { float g = dot(c.rgb, vec3(0.33)); nfRough = clamp(0.70 - 1.0 * g, 0.40, 0.75); lean += (texture2D(nfFine, m / 0.021 + 0.37).xy * 2.0 - 1.0) * 0.10 * near; }
  else if (kind < 4.5) nfRough = 0.34;
  else if (kind < 6.5) nfRough = 0.82;
  else {      // 7: fired clay, dry here and wet there, its gloss in the blue of the second picture; what is finer than the pictures, its sand and pinholes, is made here
    nfRough = clamp(1.0 - l.b, 0.08, 0.95); vec2 q = m / 0.0009; float a = nfGrit(q); float b = nfGrit(q * 2.3 + 17.0); float dry = near * mix(0.35, 1.0, smoothstep(0.45, 0.75, nfRough));
    c.rgb *= 1.0 + dry * (0.26 * (a - 0.5) + 0.22 * (b - 0.5) - 0.42 * smoothstep(0.86, 0.95, nfGrit(q * 0.55 + 41.0)));
    lean += (vec2(a, b) - 0.5) * 0.30 * dry;
  }
  if (!gl_FrontFacing) { nfOpen = 0.42; lean = -lean; c.rgb *= 0.86; }
  nfFineN.xy = clamp(lean, -0.9, 0.9); diffuseColor.rgb = c.rgb; nfDeep = kind;
}`;
const SKIN = `
{
  vec4 c = nfPaint(vNf); vec4 l = nfSlope(vNf); float kind = floor(vNfSort.x + 0.5); nfDeep = kind; nfOpen = vNfSort.y; vec2 lean = l.rg * 2.0 - 1.0;
  vec3 p = vNfRest / 0.022; vec3 n = abs(vNfFace); float px = length(fwidth(vNfRest)); float near = 1.0 - smoothstep(0.0004, 0.0018, px);
  if (kind < 0.5) {
    vec3 f = n.z > max(n.x, n.y) ? texture2D(nfFine, p.xy).xyz : n.x > n.y ? texture2D(nfFine, p.zy).xyz : texture2D(nfFine, p.xz).xyz;
    lean += (f.xy * 2.0 - 1.0) * (0.42 * near); c.rgb *= 1.0 + 0.30 * near * (f.z - 0.72); nfRough = clamp(1.0 - l.b + 0.12 * (0.75 - f.z) * near, 0.34, 0.95);
  } else { nfRough = 0.08; }
  if (!gl_FrontFacing && vNfRest.y > nfLips) { c.rgb = vec3(0.05, 0.018, 0.012); lean *= 0.0; nfOpen = 0.1; nfRough = 0.9; }      // between his lips
  // where skin turns in a few millimetres, at the edge of a lid, it is looked up at the spot itself: a finger's breadth out from there the sun shone already, and the lid had a white edge
  // but not where it turns inward, as beside the nose at the corner of an eye: there the map's own squares showed, a dark line in steps
  nfOff = dot(dFdx(vVlNormal), dFdx(vVlPos)) + dot(dFdy(vVlNormal), dFdy(vVlPos)) < 0.0 ? 1.0 : 1.0 - smoothstep(200.0, 450.0, length(fwidth(vVlNormal)) / max(length(fwidth(vVlPos)), 1e-6));
  nfFineN.xy = clamp(lean, -0.9, 0.9); diffuseColor.rgb = c.rgb;
}`;
const HAIR = `
uniform sampler2D nfFine; varying vec2 vNf; varying vec3 vNfLit;
#ifdef NF_ONE
varying float vNfThin;
#else
varying float vNfLane;
#endif
void main() {
  float a; vec3 c = vNfLit;
  #ifdef NF_ONE
  a = min(1.0, 1.7 * vNfThin) * (1.0 - smoothstep(0.35, 1.0, abs(vNf.x * 2.0 - 1.0)));
  #else
    vec4 h = texture2D(nfFine, vec2((floor(vNfLane * 4.0 + 0.01) + 0.02 + 0.96 * vNf.x) / 4.0, vNf.y));
    float wide = length(fwidth(vNf * vec2(64.0, 256.0)));
    a = smoothstep(0.0, 1.0, (h.g - 0.42) / max(fwidth(h.g), 0.0001) + 0.5); a = mix(a, smoothstep(0.16, 0.40, h.g), smoothstep(2.0, 6.0, wide));
    a *= 0.70 * smoothstep(0.02, 0.35, vNf.y) * (1.0 - smoothstep(0.50, 0.92, vNf.y)) * (1.0 - smoothstep(0.30, 0.50, abs(vNf.x - 0.5)));      // the flat ones have no edge
    c *= 0.70 + 0.60 * h.r;
  #endif
  if (a < 0.04) discard;
  gl_FragColor = vec4(c, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
// What the light does on cloth and on skin. The surface has been worked out before it: diffuseColor, nfFineN, nfOpen, nfRough, nfDeep.
const LIT = `
  float side = gl_FrontFacing ? 1.0 : -1.0; vec3 face = normalize(vVlNormal) * side; vec3 normal = face;
  ${LEAN}
  vec3 to = normalize(cameraPosition - vVlPos); vec3 light = nfLight; float ndl = dot(normal, vlSunDir); float edge = 1.0 - clamp(dot(normal, to), 0.0, 1.0);
  float sunny = vNfTown.x * smoothstep(-0.20, 0.08, dot(face, vlSunDir)) ; nfSun = sunny > 0.01 ? sunny * nfOwn(face) * smoothstep(0.02, 0.30, nfOpen + 0.06) : 0.0;
  sunny *= mix(0.45, 1.0, nfSun) * smoothstep(0.05, 0.50, dot(vVlNormal, vlSunDir));
  float metal = abs(nfDeep - 4.0) < 0.5 ? 0.75 : 0.0; vec3 paint = diffuseColor.rgb; vec3 glint = vec3(0.04); if (metal > 0.0) { diffuseColor.rgb *= 1.0 - metal; glint = mix(glint, paint, metal); }
  float open_ = 0.12 + 0.88 * nfOpen;
  vec3 air = nfAir(normal, open_, sunny, sunny > 0.97 || normal.y > 0.97 ? 0.85 : vNfTown.y); float brow = 0.0;
  #ifdef NF_SKIN
  // Under a brow the skin is painted redder than a cheek, and no sun comes there: all its light is the warm one off the paving, and lids and sockets were orange. That light loses its colour on them, and on nothing paler
  brow = vNfTown.x * (1.0 - nfSun * smoothstep(0.0, 0.3, ndl)) * (1.0 - smoothstep(0.22, 0.34, paint.b / max(paint.r, 0.01)));
  air = mix(air, dot(air, vec3(0.30, 0.55, 0.15)) * vec3(0.92, 1.02, 1.10), brow);
  #endif
  vec3 ind = air * diffuseColor.rgb * 0.3183;
  vec3 sum = diffuseColor.rgb * light * (1.16 * 0.3183 * nfSun * max(ndl, 0.0));
  if (NF_GLINTS && nfSun * ndl > 0.0) {      // the sun's glint (GGX); wool has none to speak of
    vec3 h = normalize(vlSunDir + to); float a = nfRough * nfRough; float a2 = a * a; float nh = clamp(dot(normal, h), 0.0, 1.0); float nv = clamp(dot(normal, to), 0.001, 1.0); float d = nh * nh * (a2 - 1.0) + 1.0;
    float v = 0.5 / max(ndl * sqrt(a2 + (1.0 - a2) * nv * nv) + nv * sqrt(a2 + (1.0 - a2) * ndl * ndl), 1e-5); float f = exp2((-5.55473 * clamp(dot(to, h), 0.0, 1.0) - 6.98316) * clamp(dot(to, h), 0.0, 1.0));
    sum += light * (1.16 * nfSun * ndl) * (glint * (1.0 - f) + f) * (v * 0.3183 * a2 / (d * d));
  }
  if (NF_GLINTS) { vec3 r = reflect(-to, normal); vec4 k = nfRough * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04); float q = min(k.x * k.x, exp2(-9.28 * (1.0 - edge))) * k.x + k.y;      // and what of the sky and the paving it gives back
    vec2 ab = vec2(-1.04, 1.04) * q + k.zw; sum += NF_BACK * mix(vlEarth, vlSky, smoothstep(-0.4, 0.6, r.y)) * (glint * ab.x + ab.y) * smoothstep(0.0, 0.8, nfOpen); }
`;
const CLOTH_LIT = `
  // undyed wool in shade is grey: its folds light one another with their own colour, not the sky's; and dyed wool in shade is browner, not redder
  if (nfDeep < 1.5) ind = mix(vec3(dot(ind, vec3(0.30, 0.55, 0.15))) * mix(mix(vec3(1.10, 1.0, 0.80), vec3(1.05, 1.0, 0.86), nfOpen) * mix(vec3(1.30, 0.94, 0.72), vec3(1.0), smoothstep(0.08, 0.26, diffuseColor.g)), nfShady.rgb, nfShady.a), ind, 0.18) * (1.0 + 0.25 * (1.0 - nfOpen));
  else if (nfDeep < 2.5) ind = mix(vec3(dot(ind, vec3(0.45, 0.45, 0.10))) * mix(vec3(1.25, 0.92, 0.80), nfShady.rgb, nfShady.a), ind, 0.62) * 1.12;
  // wool has a down that catches what light there is along its edges
  if (nfDeep < 2.5) {
    float rim = edge * edge * edge; vec3 down = vlSky * (0.45 * nfOpen);
    if (nfDeep > 1.5) { down *= mix(vec3(1.1, 0.85, 0.62), vec3(0.95), nfShady.a); rim *= 1.7; }
    sum += (light * (nfSun * (0.10 + 0.30 * clamp(ndl + 0.4, 0.0, 1.0))) + down) * (diffuseColor.rgb * (0.7 * rim) + 0.05 * rim);
  }`;
const SKIN_LIT = `
  // blood under it: light that went in where the sun is comes out a little way round the corner, red
  if (nfDeep < 0.5) sum += light * nfSun * diffuseColor.rgb * 0.3183 * (clamp((ndl + 0.35) / 1.35, 0.0, 1.0) - clamp(ndl, 0.0, 1.0)) * vec3(0.55, 0.17, 0.10) * (1.0 - 0.7 * brow);`;
const ENDS = `
  gl_FragColor = vec4(sum + ind, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

// How high they are, metres: what is seen from behind above their chin is the inside of their mouth.
function topOf({ attributes: { position } }) {
  let top = 0;
  for (let i = 0; i < position.count; i += 1) top = Math.max(top, position.getY(i));
  return top;
}

function clad({ THREE }, uniforms, own, sort, first, one) {
  const m = new THREE.ShaderMaterial({
    side: THREE.DoubleSide, uniforms: { ...uniforms, ...own }, defines: { ['NF_' + sort.toUpperCase()]: '', NF_BACK: '0.30', NF_GLINTS: sort === 'cloth' ? '(nfDeep > 2.5)' : 'true', ...(first ? { NF_FIRST: '' } : {}), ...(one ? { NF_ONE: '' } : {}), ...(own.nfGaze && !first ? { NF_GAZE: '' } : {}), ...(own.nfAtCorners ? { NF_CORNERS: '' } : {}), ...(uniforms.nfBook ? { NF_MANY: '' } : {}) }, vertexShader: CORNERS,
    fragmentShader: first ? 'void main() {}' : sort === 'hair' ? HAIR : SHARED + (sort === 'cloth' ? '\nvec4 nfShady = vec4(0.0);\n#ifdef NF_CORNERS\nvarying vec4 vNfDye;\n#endif' + DYED : '\nvarying vec3 vNfFace;') + '\nvoid main() {\n  vec4 diffuseColor = vec4(1.0); nfAcross = dFdx(vNf); nfDown = dFdy(vNf);\n' + (sort === 'cloth' ? CLOTH : SKIN) + LIT + (sort === 'cloth' ? CLOTH_LIT : SKIN_LIT) + ENDS,
  });
  m.name = 'village-near-' + sort + (first ? '-first' : uniforms.nfBook ? '-many' : '');
  if (first) m.colorWrite = false;      // how far off he is and no more
  else if (sort !== 'hair') m.depthFunc = 4;      // EqualDepth
  // laid over what is behind it as fire and water are (material.js, 'soft'), but it keeps its depth
  if (sort === 'hair') Object.assign(m, { transparent: true, blending: 5, blendEquation: 100, blendSrc: 204, blendDst: 205, blendSrcAlpha: 200, blendDstAlpha: 201 });
  return m;
}

// ---- one of them ----

// Where his bones are in the pose he holds, turned back: what they turn from there on moves a body made in that pose.
function heldBack(THREE, { bones, pose }) {
  const all = [];
  const euler = new THREE.Euler();
  for (const [name, up, at] of bones) {
    const [x, y, z] = pose[name] ?? [0, 0, 0];
    const m = new THREE.Matrix4().makeRotationFromEuler(euler.set(x * RAD, y * RAD, z * RAD, 'ZYX')).setPosition(...at).multiply(new THREE.Matrix4().makeTranslation(-at[0], -at[1], -at[2]));
    all.push(up < 0 ? m : new THREE.Matrix4().multiplyMatrices(all[up], m));
  }
  return all.map((m) => m.clone().invert());
}

// For whoever films it or looks after it, on a dev server: how each of them stands; force: { <name>: 'light', 'whole' or 'nobody' }, to be that whatever can be seen; sides: { <name>: [four] }, how large their pictures are to be; slow: milliseconds every larger picture comes late; maps: how many maps of somebody's own shade were drawn so far; every: true for the light ones with all their triangles from wherever (fewer.js); room: bytes, in the place of ALL.
const told = new Map();
if (import.meta.env.DEV) window.__near = Object.assign(() => [...told.values()], { force: {}, sides: {}, maps: 0, every: false, room: 0 });

const free = import.meta.env.DEV && window.__many;                     // for who times them: as many as there are (shoot-far.mjs)
// Whoever is there whole in the few metres in which the change cannot be seen has a place, whatever they all take together: that is the one chance there is, and who was refused it stayed light as long as they were looked at (the watcher down to 2.9 m, 2 January 2027).
// What it takes is saved on them by their distance, their hair (hairShare()), and never by leaving somebody out. How many that are is for the memory to say (purse()).
const place = company({ most: Infinity, sure: SPARE ? Infinity : MOST, time: TIME });
const money = purse(free ? Infinity : () => (import.meta.env.DEV && window.__near.room) || ALL);
const growing = new Set();                                            // whose larger pictures are being made: so many at the same time as are unpacked
// And whose turn it is for either: whoever the visitor is soonest at. Once there were places for more than three, whoever had asked first came first, and somebody at two metres waited with a picture of 256 for others at thirty.
const [opens, grows] = [stock(AT_ONCE), stock(AT_ONCE)];
const going = heading();
const next = stock(AT_ONCE);                                          // whose whole files are fetched in the background, packed: in the end everybody's
const coming = new Set();
// Each light body keeps a map of its own shade; they are drawn anew by turns, one a frame, for an arm moves slowly and the sun hardly.
const turnsOf = [];
let [turn, turnAt] = [0, -1];
function theirTurn(me) {
  const at = performance.now();
  if (at !== turnAt) { [turn, turnAt] = [turn + 1, at]; }
  return turnsOf[turn % turnsOf.length] === me;
}

// What moves one of them: their bones' turns from the pose they were made in, and how far the right arm has risen toward the other end of what they do, which the tunic follows.
function movedAs(THREE, doc, f) {
  const turns = new Float32Array(PARTS * 16);
  for (let i = 0; i < PARTS; i += 1) turns[i * 16 + 15] = 1;
  const back = heldBack(THREE, doc);
  const [head, arm, chest] = ['head', 'forearm.R', 'chest'].map((name) => doc.bones.findIndex(([b]) => b === name));
  const rise = { value: 0 };
  const [m, h, a, c] = [0, 1, 2, 3].map(() => new THREE.Matrix4());
  const angle = ([p, q]) => { m.copy(q).invert().multiply(p); const e = m.elements; return Math.acos(Math.min(1, Math.max(-1, (e[0] + e[5] + e[10] - 1) / 2))); };
  const whole = heldBack(THREE, { ...doc, pose: { ...doc.pose, ...doc.act } }).map((b, i) => b.invert().multiply(back[i]));
  const most = angle([whole[arm], whole[chest]]);
  const follow = () => {
    back.forEach((b, i) => h.multiplyMatrices(m.fromArray(f.turns, i * 16), b).toArray(turns, i * 16));
    rise.value = risen(angle([a.fromArray(turns, arm * 16), c.fromArray(turns, chest * 16)]), most);
  };
  // How far any bone's far end has gone since settle(), metres: the end of the next, or as far again past the last joint, a fingertip.
  const ends = doc.bones.map(([, up, at], i) => { const next = doc.bones.find(([, of]) => of === i)?.[2]; const from = up < 0 ? at : doc.bones[up][2]; return next ?? at.map((v, k) => v + 0.8 * (v - from[k])); });
  const were = new Float32Array(ends.length * 3);
  const now = new Float32Array(ends.length * 3);
  const stirred = () => {
    let far = 0;
    ends.forEach(([x, y, z], i) => {
      for (let k = 0; k < 3; k += 1) now[i * 3 + k] = turns[i * 16 + k] * x + turns[i * 16 + 4 + k] * y + turns[i * 16 + 8 + k] * z + turns[i * 16 + 12 + k];
      far = Math.max(far, Math.hypot(now[i * 3] - were[i * 3], now[i * 3 + 1] - were[i * 3 + 1], now[i * 3 + 2] - were[i * 3 + 2]));
    });
    return far;
  };
  return { turns, rise, head, follow, stirred, settle: () => { stirred(); were.set(now); } };
}
// The eyes of who reads (skin.py, "reads"): mid, their two middles; frame, which way is left, up and ahead of them; at, where the sheet has the eye.
function readsAs(THREE, book, f) {
  const [aside, up, ahead] = (book?.frame ?? []).map((v) => new THREE.Vector3(...v));
  const [s, u, a_] = [0, 1, 2].map(() => new THREE.Vector3());
  const eyed = book ? { nfEyes: { value: book.mid.map((v) => new THREE.Vector3(...v)) }, nfGaze: { value: [s, u, a_] }, nfEyeAt: { value: new THREE.Vector3(...book.at) } } : {};
  const reads = book && ((t) => {
    const [down, off] = gaze(t, f.attends(), book);
    s.copy(aside).multiplyScalar(Math.cos(off)).addScaledVector(ahead, -Math.sin(off));
    a_.copy(ahead).multiplyScalar(Math.cos(off)).addScaledVector(aside, Math.sin(off));
    u.copy(up).multiplyScalar(Math.cos(down)).addScaledVector(a_, Math.sin(down));
    a_.multiplyScalar(Math.cos(down)).addScaledVector(up, -Math.sin(down));
  });
  return { eyed, reads };
}
// The town's sun on them, and its camera, which sees one of them alone. What no spot changes is worked out here once and not at every spot: the sunlight, what of it the paving gives back, and the sky a little greyer.
function sunOn({ THREE, scene }, uniforms) {
  let sun = null;                                                     // a lamp of the scene's: its colour is asked for each time, for it goes over into the evening's
  scene.traverse((o) => { if (o.isDirectionalLight) sun ??= o; });
  const light = { nfLight: { value: new THREE.Vector3() }, nfWarm: { value: new THREE.Vector3() }, nfCool: { value: new THREE.Vector3() } };
  const camera = new THREE.OrthographicCamera(-WIDE / 2, WIDE / 2, HIGH / 2, -HIGH / 2, NIGH, NIGH + LONG);
  const bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  const mid = new THREE.Vector3();
  // stands: where they are; into: a matrix that is given the way from the town to their map, where that is drawn anew
  const shines = (stands, into) => {
    mid.setFromMatrixPosition(stands).add({ x: 0, y: 0.92, z: 0 });
    camera.position.copy(mid).addScaledVector(uniforms.vlSunDir.value, 3);
    camera.lookAt(mid);
    camera.updateMatrixWorld(true);
    if (into) into.copy(bias).multiply(camera.projectionMatrix).multiply(camera.matrixWorldInverse);
    const [s, c] = [uniforms.vlSun.value, uniforms.vlSky.value];
    light.nfLight.value.set(sun.color.r * s.r, sun.color.g * s.g, sun.color.b * s.b).multiplyScalar(sun.intensity);
    light.nfWarm.value.set(0.40, 0.335, 0.255).multiply(light.nfLight.value);
    light.nfCool.value.set(c.r, c.g, c.b).multiplyScalar(0.58).addScalar(0.42 * (0.3 * c.r + 0.6 * c.g + 0.1 * c.b));
  };
  return { light, camera, shines };
}
// Their depth alone, as the sun sees them.
const DEEP = `attribute vec4 nfWho; attribute vec4 nfMuch;${PARTED}
void main() { ${TURN}
#ifdef NF_MANY
gl_Position = projectionMatrix * viewMatrix * vlTurn * vec4(position, 1.0);
#else
gl_Position = projectionMatrix * modelViewMatrix * vlTurn * vec4(position, 1.0);
#endif
}`;

// What all of them use and none has for their own: the weaves, the wool's nap, the pores, the hairs, and, as only one is drawn at a time, the map of their own shadow.
const ofAll = together(async (signal, ctx) => {
  const { THREE, renderer } = ctx;
  const mine = { looks: [], spare: [] };
  const undo = [];
  try {
    signal.addEventListener('abort', halted);
    const { tiles } = await beside({});
    signal.removeEventListener('abort', halted);
    const map = ({ data, w, h }, more) => Object.assign(new THREE.DataTexture(data, w, h), { magFilter: 1006, minFilter: 1008, generateMipmaps: true, anisotropy: 4, needsUpdate: true, ...more });      // three's LinearFilter, LinearMipmapLinearFilter
    for (const [name, one] of Object.entries(tiles)) {
      mine[name] = map(one, name === 'hairs' ? {} : { wrapS: 1000, wrapT: 1000 });      // and RepeatWrapping
      undo.push(() => mine[name].dispose());
      await breath(signal);
      renderer.initTexture(mine[name]);
    }
    mine.broad = await streaks(ctx, mine.tabby, signal, undo);
    // maps for their shadow on themselves: for as many as are drawn at once, and for one more who comes while one of them goes
    mine.looking = () => {
      const depth = new THREE.DepthTexture(SHADE, SHADE, THREE.UnsignedIntType);
      depth.compareFunction = 515;
      depth.minFilter = depth.magFilter = THREE.LinearFilter;
      return { map: depth, target: new THREE.WebGLRenderTarget(SHADE, SHADE, { format: THREE.RedFormat, depthTexture: depth }), of: null };
    };
    mine.looks.push(mine.looking());                                  // one that is nobody's, for what has to be made before they are seen
    return mine;
  } catch (e) { for (const f of undo) f(); throw e; }
});
const shared = (ctx) => ofAll(ctx.renderer, ctx);

// Their corners by place alone (near-shapes.js, bare()), for the look for depth and the sun's.
function spotsOf(THREE, g) {
  const out = new THREE.BufferGeometry();
  for (const [name, a] of Object.entries(g.attributes)) out.setAttribute(name, a);
  return out.setIndex(new THREE.BufferAttribute(g.userData.spots, 1));
}

// One of their two bodies, whole or light, drawn by the same words: group is what stands in the town. what: { doc, geometry }; pictures: the cloth's and the skin's, colours and lean. undo has how to let go of what was made so far, for when this ends
// before they are there.
async function bodied(ctx, f, uniforms, what, pictures, light_, { signal, undo, me }) {
  const { THREE, renderer } = ctx;
  const common = shared(ctx);
  const { turns, rise, head, follow, stirred, settle } = movedAs(THREE, what.doc, f);
  const { geometry } = what;
  const { skull } = geometry.skin.userData;
  const { looks, looking, spare, tabby, twill, broad, fluff, pores: pore, hairs: strands } = await common;
  const maps = pictures.map(({ map }) => map);
  const [cloth, clothN, skin, skinN] = maps;
  for (const one of pictures) if (one.bitmap) await laid(ctx, one, signal);
  const shadeM = { value: new THREE.Matrix4() };
  const look = { value: looks[0].map };
  const own = (colour, lean, fine) => ({ nfStreaks: { value: broad }, nfNap: { value: fluff }, nfColour: { value: colour }, nfLean: { value: lean }, nfFine: { value: fine }, nfTwill: { value: twill }, nfSheet: { value: new THREE.Vector2(2.88, 2.78) }, nfShade: look, nfShadeM: shadeM });
  const sun = sunOn(ctx, uniforms);
  const light = { ...uniforms, ...sun.light, vlParts: { value: turns }, nfShown: me.shown, nfFiner: { value: Math.log2(FULL / cloth.image.width) }, nfLips: { value: Math.min(1.5, 0.84 * topOf(geometry.skin)) } };
  const firsts = [];
  const group = new THREE.Group();
  const [tall, more] = [{ value: 1000 }, { value: 1 }];               // pixels the picture is high; and how much thicker each hair is where fewer are drawn
  const size = new THREE.Vector2();
  const [ball, heart] = [{ value: new THREE.Vector4() }, new THREE.Vector3()];
  const { eyed, reads } = readsAs(THREE, what.doc.eyes, f);
  const parts = { cloth: { ...own(cloth, clothN, tabby), nfFar: rise, ...(what.doc.shadeAt === 'corners' && { nfAtCorners: { value: 1 } }) }, skin: { ...own(skin, skinN, pore), ...eyed }, hair: { ...own(null, null, strands), nfTall: tall, nfMore: more, nfSkull: ball, nfDye: { value: (what.doc.hair.dye ?? DYES).map((v) => new THREE.Vector3(...v)) }, nfHue: { value: what.doc.hair.dye ? 0.45 : 0.18 } } };
  const depth = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { vlParts: { value: turns } }, vertexShader: DEEP, fragmentShader: 'void main() { gl_FragColor = vec4(1.0); }' });
  // Another size of one of the four pictures, in the place of the one there is.
  const shownIn = [parts.cloth.nfColour, parts.cloth.nfLean, parts.skin.nfColour, parts.skin.nfLean];
  const put = (i, map) => {
    maps[i].dispose();
    shownIn[i].value = maps[i] = map;
    if (!i) light.nfFiner.value = Math.log2(FULL / map.image.width);      // the one picture whose levels are asked for by number (CLOTH)
  };
  for (const [sort, own_] of Object.entries(parts)) {
    const material = clad(ctx, light, own_, sort, false, sort === 'hair');      // the single hairs; the flat locks have a shader of their own
    // the flat locks keep no depth: a hair behind their thin ends is still to be seen
    const mesh = new THREE.Mesh(geometry[sort], sort === 'hair' ? [Object.assign(clad(ctx, light, own_, sort), { depthWrite: false }), material] : material);
    if (light_ && sort !== 'hair') material.depthFunc = 3;          // LessEqualDepth: it is not worth a look for its depth first
    mesh.name = (light_ ? 'light-' : 'near-') + sort;
    mesh.renderOrder = -11;
    mesh.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.95, 0), 1.25);
    group.add(mesh);
  }
  // All of him but his hair is drawn first for its depth alone, so that no fold behind another is worked out only to be covered.
  if (!light_) for (const sort of ['cloth', 'skin']) {
    const mesh = new THREE.Mesh(spotsOf(THREE, geometry[sort]), clad(ctx, light, parts[sort], sort, true));
    mesh.geometry.boundingSphere = geometry[sort].boundingSphere;      // out of the view together, or the one would be drawn and the other not
    mesh.name = 'near-first-' + sort;
    mesh.userData.of = geometry[sort];
    firsts.push(mesh);
    mesh.renderOrder = -11.5;
    group.add(mesh);
  }
  group.visible = false;
  const { camera } = sun;                                             // the sun's look at him alone
  const cast = new THREE.Scene();
  cast.overrideMaterial = depth;
  const m = new THREE.Matrix4();
  // They have a map of their own shade while they are drawn.
  let kept = null;
  const lent = () => { if (!kept) { kept = spare.pop() ?? looking(); turnsOf.push(me); } return kept; };
  const rest = () => { if (!kept) return; turnsOf.splice(turnsOf.indexOf(me), 1); kept.of = null; spare.push(kept); kept = null; };
  const mine = () => {
    const one = lent();
    one.of = me;
    look.value = one.map;
    return one.target;
  };
  const casts = light_ ? group.children.slice(0, 2) : group.children.slice(3, 5);      // cloth and skin
  const shade = (anew = true, slack = STIR, cast_ = true) => {      // cast_: whether their map may be drawn anew; not for who is out of the picture
    anew = cast_ ? anew || !kept || stirred() > slack : !kept;
    if (anew) settle();
    heart.fromArray(skull.at).applyMatrix4(m.fromArray(turns, head * 16)).applyMatrix4(f.mesh.matrixWorld);
    ball.value.set(heart.x, heart.y, heart.z, skull.r - 0.004);      // less the breadth of a hair: from nine metres it is drawn three millimetres wide
    sun.shines(f.mesh.matrixWorld, anew && shadeM.value);
    if (!anew) return;
    const was = renderer.getRenderTarget();
    const auto = renderer.autoClear;
    if (import.meta.env.DEV) window.__near.maps += 1;
    cast.children = casts;                                          // lent, not moved
    cast.matrixWorldAutoUpdate = false;
    renderer.autoClear = true;
    renderer.setRenderTarget(mine());
    renderer.render(cast, camera);
    renderer.setRenderTarget(was);
    renderer.autoClear = auto;
    cast.children = [];
  };
  // near: metres to a dot of the screen on the nearest of them
  const thinned = (far, near) => {
    for (const g of [geometry.cloth, geometry.skin]) {
      const { runs, offs } = g.userData;
      if (!runs) continue;
      const run = runs[import.meta.env.DEV && window.__near.every ? 0 : stepAt(offs, near)];
      g.setDrawRange(...run);
      for (const mesh of firsts) if (mesh.userData.of === g) mesh.geometry.setDrawRange(...run);      // the look for depth with the very same ones, or nothing is equal to it
    }
    tall.value = renderer.getDrawingBufferSize(size).y;
    const part = light_ ? what.hairs ?? 1 : hairShare(far);
    const { flat, all } = geometry.hair.userData;
    geometry.hair.setDrawRange(0, flat + Math.floor(((all - flat) * part) / 36) * 36);
    more.value = part ** -0.6;
  };
  const free = () => {
    f.mesh.remove(group);
    for (const mesh of group.children) { mesh.geometry.dispose(); for (const one of [mesh.material].flat()) one.dispose(); }
    for (const one of [...maps, depth]) one.dispose();
    rest();
  };
  undo.push(free);
  // Their shaders, and then their shapes one by one, before anybody sees them.
  const all = [...group.children];
  const ask = async (list, scene) => { const some = new THREE.Group(); some.children = list; await renderer.compileAsync(some, camera, scene); };      // lent, as above
  await ask(all, ctx.scene);
  signal.throwIfAborted();
  const now = renderer.getRenderTarget();
  renderer.setRenderTarget(looks[0].target);                         // a shader is made for where it is drawn
  const last = ask([new THREE.Mesh(geometry.cloth, depth)], cast);
  renderer.setRenderTarget(now);
  await last;
  for (const q of all) for (const one of [q.material].flat()) { await breath(signal); renderer.properties.get(one).currentProgram?.getUniforms(); }
  for (const q of all) {
    await breath(signal);
    const was = renderer.getRenderTarget();
    cast.children = [q];
    q.frustumCulled = false;
    renderer.setRenderTarget(looks[0].target);
    renderer.render(cast, camera);
    q.frustumCulled = true;
    renderer.setRenderTarget(was);
    cast.children = [];
  }
  return { group, follow, reads, shade, rest, thinned, free, maps, put, cost: asDrawn(what.doc) };
}

// ---- the light ones, all in one ----
// Eighteen light bodies of their own were three draws each and two more for the shade, 71 more in the square than there had been. So their corners lie in one heap of cloth, one of skin and one of hair, their sheets one behind another in one picture, and
// each is a row of nfBook: three draws for all of them, by the very words each alone is drawn by. Who cannot be seen takes no room in the picture: their corners all fall on one spot.

// Corners and faces of everybody, one after another; who comes later is added behind, and the card is given what is new.
const ROOM = 2.6;                                                     // in the index, for each of them whole and with fewer triangles besides (fewer.js): 0.65, 0.48 and 0.36 of their cloth and skin
function heap(THREE) {
  let [corners, faces] = [0, 0];
  const mine = { geometry: null, alone: null };                       // alone: the same again, to draw one of them by
  const made = (attributes, room, n, was) => {
    const g = new THREE.BufferGeometry();
    for (const [name, { array, itemSize, normalized }] of Object.entries(attributes)) {
      const all = new array.constructor(room * itemSize);
      if (was) all.set(was.attributes[name].array.subarray(0, corners * itemSize));
      g.setAttribute(name, new THREE.BufferAttribute(all, itemSize, normalized));
    }
    const index = new Uint32Array(Math.ceil(n * ROOM));
    if (was) index.set(was.index.array.subarray(0, faces));
    return g.setIndex(new THREE.BufferAttribute(index, 1));
  };
  const put = (a, from, values) => { a.array.set(values, from); a.addUpdateRange(from, values.length); a.needsUpdate = true; };
  mine.free = () => { mine.geometry?.dispose(); mine.alone?.dispose(); };
  // gives back where their faces are
  mine.add = ({ attributes }, index, row) => {
    const count = attributes.position.count;
    const all = { ...attributes, nfOne: new THREE.BufferAttribute(new Float32Array(count).fill(row), 1) };
    const was = mine.geometry;
    if (!was || was.attributes.position.count < corners + count || was.index.count < faces + index.length * ROOM) {
      const share = was ? 1.5 : 1.2 * __NEAR_PEOPLE__.length;          // the first says how much room so many want
      const g = made(all, Math.ceil((corners + count) * share), Math.ceil((faces + index.length) * share), was);
      mine.free();
      [mine.geometry, mine.alone] = [g, new THREE.BufferGeometry().setIndex(g.index)];
      for (const [name, a] of Object.entries(g.attributes)) mine.alone.setAttribute(name, a);
    }
    for (const [name, a] of Object.entries(all)) put(mine.geometry.attributes[name], corners * a.itemSize, a.array);
    put(mine.geometry.index, faces, Uint32Array.from(index, (i) => i + corners));
    const at = Object.assign([faces, index.length], { base: corners, offs: [], steps: [] });
    [corners, faces] = [corners + count, faces + index.length];
    return at;
  };
  // Another list of triangles over somebody's corners; nothing where there is no more room, and they go on with those they have.
  mine.also = (list, base) => {
    if (faces + list.length > mine.geometry.index.count) return null;
    put(mine.geometry.index, faces, Uint32Array.from(list, (i) => i + base));
    faces += list.length;
    return [faces - list.length, list.length];
  };
  return mine;
}

// Whether a ball lies wholly outside one of the frame's four sides, or behind the eye. e: the camera's two matrices together
function outside(e, x, y, z, r) {
  for (let k = 0; k < 5; k += 1) {
    const [s, i] = k < 4 ? [k % 2 ? 1 : -1, k >> 1] : [0, 0];
    const [a, b, c, d] = [0, 4, 8, 12].map((q) => e[q + 3] + s * e[q + i]);
    if (a * x + b * y + c * z + d < -r * Math.hypot(a, b, c)) return true;
  }
  return false;
}

let many = null;
function manyOf(ctx, uniforms, common, [first, , face]) {
  if (many?.uniforms === uniforms) return many;
  const { THREE, renderer } = ctx;
  const people = __NEAR_PEOPLE__.length;
  const rows = new Array(people).fill(null);
  const data = new Float32Array(BOOK * people * 4);
  // three's RGBAFormat and FloatType, which rig.js does not bring along
  const book = new THREE.DataTexture(data, BOOK, people, 1023, 1015);
  const sheets = [first, first, face, face].map(({ width, height }, i) => {
    const map = new THREE.DataArrayTexture(null, width, height, people);
    map.source.dataReady = false;                                     // three makes room for it and puts nothing in: laidIn() does
    return Object.assign(map, { generateMipmaps: true, minFilter: 1008, magFilter: 1006, anisotropy: Math.min(4, renderer.capabilities.getMaxAnisotropy()), colorSpace: i % 2 ? THREE.NoColorSpace : THREE.SRGBColorSpace, needsUpdate: true });
  });
  const deep = new THREE.DepthTexture(SHADE * TILES, SHADE * DOWN, THREE.UnsignedIntType);
  deep.compareFunction = 515;
  deep.minFilter = deep.magFilter = THREE.LinearFilter;
  const target = new THREE.WebGLRenderTarget(SHADE * TILES, SHADE * DOWN, { format: THREE.RedFormat, depthTexture: deep });
  target.scissorTest = true;
  const sun = sunOn(ctx, uniforms);
  const tall = { value: 1000 };
  const light = { ...uniforms, ...sun.light, nfBook: { value: book }, nfFiner: { value: Math.log2(2048 / first.width) } };
  const own = (colour, lean, fine) => ({ nfStreaks: { value: common.broad }, nfNap: { value: common.fluff }, nfColour: { value: colour }, nfLean: { value: lean }, nfFine: { value: fine }, nfTwill: { value: common.twill }, nfSheet: { value: new THREE.Vector2(2.88, 2.78) }, nfShade: { value: deep } });
  const eyes = { nfEyes: { value: [0, 1].map(() => new THREE.Vector3()) }, nfGaze: { value: [0, 1, 2].map(() => new THREE.Vector3()) }, nfEyeAt: { value: new THREE.Vector3() }, nfReads: { value: -9 } };      // of the one among them who reads
  const parts = { cloth: own(sheets[0], sheets[1], common.tabby), skin: { ...own(sheets[2], sheets[3], common.pores), ...eyes }, hair: { ...own(null, null, common.hairs), nfTall: tall } };
  const group = new THREE.Group();
  group.name = 'village-near-many';
  const heaps = {};
  const meshes = {};
  for (const [sort, maps] of Object.entries(parts)) {
    heaps[sort] = heap(THREE);
    const material = clad(ctx, light, maps, sort);
    if (sort === 'hair') material.depthWrite = false; else material.depthFunc = 3;      // as when each was drawn alone (bodied())
    const mesh = meshes[sort] = Object.assign(new THREE.Mesh(undefined, material), { name: 'many-' + sort, renderOrder: -11, frustumCulled: false, matrixAutoUpdate: false, matrixWorldAutoUpdate: false, isBatchedMesh: true, _matricesTexture: null, _indirectTexture: null, _colorsTexture: null, _multiDrawStarts: new Int32Array(people), _multiDrawCounts: new Int32Array(people), _multiDrawCount: 0 });      // their bones stand in the town already; each is a stretch of the index of their own, as in figures.js, throng()
    mesh.onBeforeRender = (_, scene, camera) => runs(sort, mesh, camera);
    group.add(mesh);
  }
  // Asked as the picture is drawn: what a house hides is found out after everybody was moved on (index.js, placeFrame()), and told a frame ahead the first to come out from behind one was missing for a frame.
  Object.defineProperty(group, 'visible', { get: () => rows.some((one, row) => one && lit(row)), set() {} });
  const lit = (row) => rows[row].group.visible && rows[row].f.mesh.visible;
  // who is to be seen is asked for as the picture is drawn
  const flags = () => {
    for (let row = 0; row < people; row += 1) {
      const at = (row * BOOK + OF_MORE) * 4;
      const on = rows[row] && lit(row) ? 1 : 0;
      if (data[at] !== on) { data[at] = on; book.needsUpdate = true; }
    }
  };
  // Who is drawn and with how many triangles: fewer only where that is off the light body by under a sixth of a dot (fewer.js), from the nearest of them on, a hand held out.
  const eye = new THREE.Matrix4();
  const runs = (sort, mesh, camera) => {
    if (sort === 'cloth') flags();
    eye.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    const e = camera.matrixWorld.elements;
    const high = renderer.getDrawingBufferSize(size).y;
    let n = 0;
    for (let row = 0; row < people; row += 1) {
      if (!rows[row]?.at || !lit(row)) continue;
      const at = rows[row].at[sort];
      const { x, y, z } = rows[row].f.mesh.position;
      if (outside(eye.elements, x, y + 0.95, z, 1.25)) continue;      // by the camera that draws, not by where it looked a frame ago: whoever turns round at once finds them there
      const far = Math.hypot(e[12] - x, Math.max(0, Math.abs(e[13] - y) - 1.8), e[14] - z);
      const step = import.meta.env.DEV && window.__near.every ? 0 : stepAt(at.offs, dotAt(far - REACH + 0.35, 2 * Math.atan(1 / camera.projectionMatrix.elements[5]), high));
      const [from, count] = step ? at.steps[step - 1] : at;
      mesh._multiDrawStarts[n] = from * 4;
      mesh._multiDrawCounts[n] = count;
      n += 1;
    }
    mesh._multiDrawCount = n;
  };
  const depth = new THREE.ShaderMaterial({ side: THREE.DoubleSide, defines: { NF_MANY: '' }, uniforms: { nfBook: { value: book } }, vertexShader: DEEP, fragmentShader: 'void main() { gl_FragColor = vec4(1.0); }' });
  const cast = new THREE.Scene();
  cast.matrixWorldAutoUpdate = false;
  const alone = ['cloth', 'skin'].map((sort) => { const mesh = new THREE.Mesh(undefined, depth); mesh.frustumCulled = false; cast.add(mesh); return [sort, mesh]; });
  const size = new THREE.Vector2();
  let folk = null;                                                    // what their shade on the town is drawn from (folk.js): another object whenever somebody comes or goes
  const mine = many = {
    folk: { who: new Array(people).fill(null) },
    family: () => (folk && folk.who.every((one, k) => one === mine.folk.who[k]) && folk.geometry === heaps.cloth.alone ? folk : folk = { light: true, geometry: heaps.cloth.alone, shapes: () => [heaps.cloth.alone, heaps.skin.alone], who: [...mine.folk.who] }),
    uniforms, group, rows, data, sheets, tall, sun, eyes, reader: null,
    fits: (pictures) => pictures.every(({ bitmap }, i) => bitmap.width === sheets[i].image.width && bitmap.height === sheets[i].image.height),
    add(row, geometry) {
      const at = {};
      for (const sort of Object.keys(parts)) { at[sort] = heaps[sort].add(geometry[sort], geometry[sort].index.array, row); meshes[sort].geometry = heaps[sort].geometry; }
      return at;
    },
    also: (sort, list, base) => heaps[sort].also(list, base),
    seen() {
      if (!group.parent) rows.find(Boolean)?.f.mesh.parent?.add(group);      // they are made before they stand in the town
      tall.value = renderer.getDrawingBufferSize(size).y;
      book.needsUpdate = true;
    },
    // one of them as the sun sees them, into their own place in the one map
    casts(row, at) {
      if (import.meta.env.DEV) window.__near.maps += 1;
      for (const [sort, mesh] of alone) { mesh.geometry = heaps[sort].alone; mesh.geometry.setDrawRange(...at[sort]); }
      book.needsUpdate = true;
      for (const box of [target.viewport, target.scissor]) box.set((row % TILES) * SHADE, Math.floor(row / TILES) * SHADE, SHADE, SHADE);
      const [was, auto] = [renderer.getRenderTarget(), renderer.autoClear];
      renderer.autoClear = true;
      renderer.setRenderTarget(target);
      renderer.render(cast, sun.camera);
      renderer.setRenderTarget(was);
      renderer.autoClear = auto;
    },
    gone(row) {
      rows[row] = null;
      mine.folk.who[row] = null;
      if (rows.some(Boolean)) return;
      if (many === mine) many = null;
      group.removeFromParent();
      for (const one of Object.values(heaps)) one.free();
      for (const one of [...Object.values(meshes).map((mesh) => mesh.material), depth, book, target, deep, ...sheets]) one.dispose();
    },
  };
  // The shaders, once there is a corner to make them for.
  let linked = null;
  mine.linked = () => linked ??= (async () => {
    const some = new THREE.Group();
    some.children = Object.values(meshes);                            // lent
    const one = renderer.compileAsync(some, sun.camera, ctx.scene);
    const was = renderer.getRenderTarget();
    renderer.setRenderTarget(target);                                 // a shader is made for where it is drawn
    for (const [sort, mesh] of alone) mesh.geometry = heaps[sort].alone;
    const other = renderer.compileAsync(cast, sun.camera, cast);
    renderer.setRenderTarget(was);
    await Promise.all([one, other]);
  })();
  return mine;
}
// Their four pictures each into its place behind the others'.
async function laidIn({ renderer }, sheets, pictures, row, signal) {
  const gl = renderer.getContext();
  for (const [i, { bitmap }] of pictures.entries()) {
    await breath(signal);
    renderer.initTexture(sheets[i]);
    renderer.state.bindTexture(gl.TEXTURE_2D_ARRAY, renderer.properties.get(sheets[i]).__webglTexture);
    gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, row, bitmap.width, bitmap.height, 1, gl.RGBA, gl.UNSIGNED_BYTE, bitmap);
    gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
    renderer.state.unbindTexture();
  }
}
// One light body among them: what bodied() gives back. Nothing where they want something of their own: sheets of another size, or eyes that read where somebody else's do already.
async function joined(ctx, f, uniforms, what, pictures, { signal, undo, me }) {
  const { THREE } = ctx;
  const { doc, geometry } = what;
  const { flat, all } = geometry.hair.userData;
  if (doc.shadeAt === 'corners' || flat !== all) return null;
  const common = await shared(ctx);
  signal.throwIfAborted();
  const row = __NEAR_PEOPLE__.indexOf(me.id);
  const us = manyOf(ctx, uniforms, common, pictures.map(({ bitmap }) => bitmap));
  if (!us.fits(pictures) || us.rows[row] || (doc.eyes && us.reader)) return null;
  const group = new THREE.Group();
  group.visible = false;
  group.add(Object.assign(new THREE.Object3D(), { name: 'light-cloth' }));      // that they have one, for whoever looks for it (check-village.mjs, check-only.mjs)
  us.rows[row] = { f, group };
  const { eyed, reads } = readsAs(THREE, doc.eyes, f);
  if (doc.eyes) { us.reader = me; for (const k of Object.keys(eyed)) us.eyes[k].value = eyed[k].value; us.eyes.nfReads.value = row; }
  let free = () => { free = () => {}; if (us.reader === me) [us.reader, us.eyes.nfReads.value] = [null, -9]; f.mesh.remove(group); rest(); us.gone(row); };
  let had = false;
  let kept = false;                                                   // their own shade is in its place
  const rest = () => { if (!kept) return; turnsOf.splice(turnsOf.indexOf(me), 1); kept = false; };
  undo.push(() => free());
  const at = us.rows[row].at = us.add(row, geometry);
  await laidIn(ctx, us.sheets, pictures, row, signal);
  for (const { bitmap } of pictures) bitmap.close();
  await us.linked();
  signal.throwIfAborted();
  const { turns, rise, head, follow, stirred, settle } = movedAs(THREE, doc, f);
  const { skull } = geometry.skin.userData;
  const lips = Math.min(1.5, 0.84 * topOf(geometry.skin));
  const [m, w, shadeM, heart] = [new THREE.Matrix4(), new THREE.Matrix4(), new THREE.Matrix4(), new THREE.Vector3()];
  const put = (where, ...values) => us.data.set(values, (row * BOOK + where) * 4);
  (doc.hair.dye ?? DYES).forEach((v, i) => put(OF_DYE + i, ...v));
  const shade = (anew = true, slack = STIR, cast_ = true) => {      // cast_: whether their map may be drawn anew; not for who is out of the picture
    anew = cast_ ? anew || !kept || stirred() > slack : !had;      // had: once, or whoever is turned round to at once would have no shade of their own for a frame
    had = true;
    if (anew) settle();
    const stands = f.mesh.matrixWorld;
    for (let i = 0; i < PARTS; i += 1) w.multiplyMatrices(stands, m.fromArray(turns, i * 16)).toArray(us.data, (row * BOOK + i * 4) * 4);
    heart.fromArray(skull.at).applyMatrix4(m.fromArray(turns, head * 16)).applyMatrix4(stands);
    put(OF_SKULL, heart.x, heart.y, heart.z, skull.r - 0.004);
    us.data.set([rise.value, lips, doc.hair.dye ? 0.45 : 0.18], (row * BOOK + OF_MORE) * 4 + 1);
    us.sun.shines(stands, anew && shadeM);
    if (!anew) return;
    put(OF_SHADE, ...shadeM.elements);
    us.casts(row, at);
    if (!kept) { kept = true; turnsOf.push(me); }
  };
  // M: meshoptimizer's reducer; slice: awaited between one list and the next
  const fewer = async (M, slice) => {
    for (const sort of ['cloth', 'skin']) {
      const steps = stepsOfBody(M, geometry[sort], waysOf(doc, PARTS));
      await slice();
      if (us.rows[row]?.group !== group) return;                      // gone meanwhile
      for (const { list, off } of steps) {
        const run = us.also(sort, list, at[sort].base);
        if (!run) return;
        at[sort].steps.push(run);
        at[sort].offs.push(off);
      }
      await slice();
    }
  };
  us.folk.who[row] = { f, turns, follow, runs: () => [at.cloth, at.skin] };
  return { group, follow, reads, shade, rest, seen: us.seen, folk: us.family, fewer, thinned() {}, free: () => free(), cost: asDrawn(doc) };
}

export function makeNear(ctx, f, uniforms, name, wake = () => {}) {
  const { THREE, renderer } = ctx;
  let [whole, light] = [null, null];                                  // their two bodies, once each is there
  let tried = null;
  const there = new Promise((done) => { tried = done; });             // their light body is, or could not be had at the first try
  let [packed, again, began] = [null, 0, 0];                          // true while their whole files come, 'here' once they are
  const shown = { value: 0 };                                         // 1 while it is the whole one
  const me = { id: name, shown, wake };
  const sheets_ = [{}, {}, {}, {}];                                   // how small each of their pictures may be, out of their light file (sheets.js)
  const learnt = (i, map, asked) => { if (map.image.width < asked) sheets_[i].full = map.image.width; };      // a file that is no larger is not asked for again and again
  let shape = 7.7e6;                                                  // bytes of their shape: the mean of the eighteen, until their own file is open
  let goal = LEASTS;                                                  // how large each picture should be by the time it is there
  let come = [null, null, null, null];                                // a larger one that is there, and waits until it can be put in
  let closed = [0, 0, 0, 0];                                          // how many of the finest levels of each are shut still, and since when they open (sheets.js, opening())
  let opened_ = 0;
  let growth = null;
  const side = (i) => whole.maps[i].image.width;
  // One of their pictures a size up or down, where that is wanted. near: metres to a dot of the screen on the nearest of them; seen: whether anybody would see it; forced: these sides, whatever can be seen (on a dev server)
  const resize = (near, seen, forced, soon) => {
    const now = performance.now() / 1000;
    const gone = now - opened_;
    opened_ = now;
    for (let i = 0; i < 4; i += 1) if (closed[i]) { closed[i] = opening(closed[i], gone, seen); shut(ctx, whole.maps[i], closed[i]); wake(); }
    const wants = [0, 1, 2, 3].some((i) => !come[i] && (forced ? forced[i] : goal[i]) > side(i));
    const turn = grows.asks(me, wants ? soon : Infinity, growing.has(me));
    for (let i = 0; i < 4; i += 1) {
      const at = { has: side(i), sheet: sheets_[i], dot: near, least: LEASTS[i], seen };
      if (come[i] && come[i].image.width <= at.has) { come[i].dispose(); come[i] = null; }      // they were walked away from meanwhile
      if (come[i]) {
        if (!forced && seen && (closed[i] || !mayGrow(at))) { closed[i] += Math.log2(come[i].image.width / at.has); shut(ctx, come[i], closed[i]); } else closed[i] = 0;      // it came too late to be put in unseen: as what was there, and then sharper little by little
        whole.put(i, come[i]);
        come[i] = null;
        return;
      }
      const cut = forced ? (forced[i] < at.has ? forced[i] : 0) : goal[i] < at.has && mayGrow({ ...at, has: goal[i] }) ? (goal[i] * 4 <= at.has ? goal[i] * 2 : pressed ? goal[i] : 0) : 0;
      if (cut) {
        const map = lesser(ctx, whole.maps[i], cut);
        closed[i] = Math.max(0, closed[i] - Math.log2(at.has / cut));
        if (closed[i]) shut(ctx, map, closed[i]);
        whole.put(i, map);
        return;
      }
      const aim = forced ? forced[i] : goal[i];
      if (aim <= at.has || (!forced && money.over()) || growing.has(me) || !turn || growing.size > AT_ONCE) continue;      // one more than that for who comes in between
      growing.add(me);
      growth ??= new AbortController();
      const { signal } = growth;
      wholeBytes(name).then(async (sheets) => { if (import.meta.env.DEV && window.__near.slow) await new Promise((on) => setTimeout(on, window.__near.slow)); return sheets; }).then((sheets) => pictureOf(ctx, sheets[i + 1], i % 2 === 0, aim, signal)).then((map) => { learnt(i, map, aim); if (signal.aborted) map.dispose(); else come[i] = map; }).catch((e) => { if (!signal.aborted) console.warn('world: no larger picture', e); }).finally(() => { if (!signal.aborted) growing.delete(me); wake(); });
      return;
    }
  };
  let pressed = false;                                                // somebody who is wanted sooner needs the room
  const comes = entrance();
  const size = new THREE.Vector2();

  const trying = (make) => async (signal, arrived) => {
    const undo = [];
    try { return await make(signal, arrived, undo); } catch (e) { for (const undone of undo) undone(); throw e; }
  };
  const dressed = async (signal, undo, what, sheets, light_) => {
    const pictures = [];
    if (light_) pictures.push(...await Promise.all(sheets.map((sheet, i) => picture(ctx, sheet, i % 2 === 0, undo))));      // colours first of each two
    else for (const [i, sheet] of sheets.entries()) { const asked = goal[i]; const map = await pictureOf(ctx, sheet, i % 2 === 0, asked, signal); learnt(i, map, asked); undo.push(() => map.dispose()); pictures.push({ map }); }      // one after another: each is whole on the card for a moment
    signal.throwIfAborted();
    return Object.assign((light_ && await joined(ctx, f, uniforms, what, pictures, { signal, undo, me })) || await bodied(ctx, f, uniforms, what, pictures, light_, { signal, undo, me }), { off: offBy(Math.max(what.error, what.fringe ?? 0, what.tress ?? 0), what.look) });
  };
  const ofWhole = fetching(trying(async (signal, arrived, undo) => {
    shared(ctx).catch(() => {});                                      // beside the files, and with a clock of its own; told when it is waited for
    me.stage = 'bytes';
    const [body, ...sheets] = await within(wholeBytes(name), signal);
    me.stage = 'worker';
    arrived();
    began = performance.now();
    const what = await opened(ctx, body);
    const { cloth, skin, hair } = what.geometry;
    shape = [cloth, skin, hair].reduce((sum, g) => sum + Object.values(g.attributes).reduce((s, a) => s + a.array.byteLength, g.index.array.byteLength + (g.userData.spots?.byteLength ?? 0)), 0);
    const read = performance.now();
    me.stage = 'card';
    return dressed(signal, undo, what, sheets, false).then((they) => { if (import.meta.env.DEV) (window.__near.took ??= {})[name] = { worker: Math.round(read - began), card: Math.round(performance.now() - read) }; return they; });
  }), { done: (they) => { coming.delete(me); whole = they; f.mesh.add(they.group); wake(); }, spare: (they) => they.free(), warn: (e) => { coming.delete(me); unstuck(name); console.warn('world: nobody nearer', e); }, wake });
  const ofLight = fetching(trying(async (signal, arrived, undo) => {
    shared(ctx).catch(() => {});
    const file = await within(lightBytes(name), signal);
    arrived();
    const { pieces: { body, ...sheets }, ...said } = lightOne(await file.arrayBuffer());
    PICTURES.forEach((k, i) => Object.assign(sheets_[i], said.sheets?.[k]));
    return dressed(signal, undo, { ...await opened(ctx, body), ...said }, ['cloth', 'cloth-n', 'skin', 'skin-n'].map((k) => sheets[k]), true);
  }), { done: (they) => { light = they; f.mesh.add(they.group); tried(); wake(); }, spare: (they) => they.free(), warn: (e) => { tried(); unstuck(name + '.light'); console.warn('world: ' + name + ' is not there', e); }, wake });
  ofLight.ask();
  const forgotten = () => {
    coming.delete(me);
    ofWhole.drop();
    shown.value = 0;
    growth?.abort();
    growth = null;
    growing.delete(me);
    for (const map of come) map?.dispose();
    come = [null, null, null, null];
    closed = [0, 0, 0, 0];
    whole?.free();
    whole = null;
  };

  return {
    id: name,
    get here() { return !!light; },
    folk: () => (many ? [many.family()] : []),
    get ready() { return !!whole; },
    there,
    fewer: async (M, slice) => { await there; await light?.fewer?.(M, slice); },      // once they stand in the town: lists of fewer triangles for afar
    // eye { x, y, z }: the visitor, or the page's camera while nobody walks (walking); camera: what is seen with
    // busy: the town is still being put together
    update(eye, camera, walking = true, busy = false) {
      ofLight.ask();                                                  // again, where it failed
      const { x, y, z } = f.mesh.position;
      const far = eye ? Math.hypot(eye.x - x, Math.max(0, Math.abs((eye.y ?? y) - y) - 1.8), eye.z - z) : 99;      // along the ground: height counts from a wall down
      const e = camera?.matrixWorld.elements;
      const sight = eye && camera && { far, turn: Math.atan2(x - eye.x, z - eye.z), look: Math.atan2(-e[8], -e[10]), half: Math.atan(1 / camera.projectionMatrix.elements[0]) };
      const ahead = !sight || inSight(sight);
      const seen = ahead && f.mesh.visible;                           // and no house before them
      const dot = camera ? dotAt(far, 2 * Math.atan(1 / camera.projectionMatrix.elements[5]), renderer.getDrawingBufferSize(size).y) : 1;
      const t = performance.now() / 1000;
      const way = eye && going(eye.x, eye.z, t);
      const at = eye ? soonest(x - eye.x, z - eye.z, way) : 99;
      const by = eye && camera && light ? wanted(x - eye.x, z - eye.z, way, needed(light.off, 2 * Math.atan(1 / camera.projectionMatrix.elements[5]), renderer.getDrawingBufferSize(size).y)) : 99;      // and when their whole one has to be there, which is sooner: what is made ready goes by that
      const near = dot * Math.max(0.3, far - REACH) / Math.max(far, 0.01);      // a hand held out is nearer than they are
      const fixed = seen && shown.value === 1 && light.off > QUARTER * dot;
      // their files: packed, for everybody, the soonest first, once all the light ones are in and the visitor walks
      if (next.asks(me, packed === 'here' || !walking || !light || t < again ? Infinity : by, packed === true) && !packed) {
        packed = true;
        wholeBytes(name).then(() => { packed = 'here'; wake(); }, () => { [packed, again] = [null, performance.now() / 1000 + AGAIN]; });
      }
      // and unpacked, for the few they are wanted of first
      const later = eye ? dot * Math.max(0.3, nearest(x - eye.x, z - eye.z, way, FORESEEN) - REACH) / Math.max(far, 0.01) : near;
      // Everybody's whole one is made ready as soon as the visitor walks, the soonest first, as far as the memory goes, and not from some distance on: two are made at a time, two to three seconds each, and six who stand together are nine seconds, which is 80 m at a walk and 270 at a run.
      const likes = LEASTS.map((least, i) => nextSheet({ has: 0, sheet: sheets_[i], dot: near, later, least }).ask);
      const sum = (sides) => shape + sides.reduce((s, q) => s + bytes(q), 0);
      const room = money.asks(me, walking && far < FETCH && light ? { soon: by * (whole || coming.has(me) ? 0.7 : 1), there: at, least: sum(LEASTS), most: sum(likes), fixed, holds: whole ? sum(whole.maps.map((q) => q.image.width)) : 0 } : null);
      const mayHave = room > 0;
      goal = fitting(likes, LEASTS, room - shape);
      pressed = money.over() || room < sum(likes);
      const begins = toMake({ mayHave, whole, lost: ofWhole.lost, coming: coming.has(me), early: !busy || by < BEFORE });
      const first = opens.asks(me, begins ? by : Infinity, coming.has(me));
      if (begins && (coming.has(me) || (first && coming.size <= AT_ONCE))) { coming.add(me); ofWhole.ask(); }
      if (!mayHave && (whole || coming.has(me))) forgotten();
      // which of the two
      const may = whole && light && sight && (shown.value === 1 || !seen || light.off <= QUARTER * dot);      // who could be seen to change needs no place: they stay light
      const here = place.asks(me, may ? { ...sight, soon: at, cost: costs(whole.cost, far), fixed } : null);
      const force = import.meta.env.DEV ? window.__near.force[name] : null;
      if (light) shown.value = whole && (force ? force !== 'light' : nextBody({ whole: shown.value === 1, here, seen, off: light.off, dot })) ? 1 : 0;
      const now = comes(!!light, seen) && force !== 'nobody' ? (shown.value ? whole : light) : null;
      if (import.meta.env.DEV) told.set(name, { id: name, far, ready: !!whole, light: !!light, body: !now ? 'nobody' : shown.value ? 'whole' : 'light', held: here, seen, dot, off: light?.off, soon: at, stage: whole ? 'there' : me.stage, coming: coming.has(me), may: mayHave, packed, sides: whole?.maps.map((q) => q.image.width), shut: closed, goal, room, sheets: sheets_, near, bytes: whole ? shape + whole.maps.reduce((s, q) => s + bytes(q.image.width), 0) : 0 });
      // Whoever is not in the picture is posed all the same, and left out only where it is drawn: ahead goes by the camera of the last frame, and a quick turn of the head found nobody there for one.
      for (const one of [whole, light]) if (one) one.group.visible = one === now && (ahead || one === light || far < SHADED);
      light?.seen?.();
      for (const one of [whole, light]) if (one && (now !== one || (!seen && far > SHADED))) one.rest();
      if (whole) resize(near, seen && now === whole, import.meta.env.DEV ? window.__near.sides[name] : null, at);
      else grows.asks(me, Infinity);
      if (!now?.group.visible || !camera) return;
      now.follow();
      now.reads?.(t);
      now.thinned(far, near);
      f.mesh.updateWorldMatrix(true, true);
      now.shade(ahead && theirTurn(me), ahead ? Math.min(STIR, dot / 2) : Infinity, ahead);              // and no edge of it lags by more than half a dot where that is less
    },
    // The town they stood in is put away: their places go to whoever stands in the next one, or nobody there would ever be drawn close again.
    dispose() {
      money.asks(me, null);
      for (const line of [next, opens, grows]) line.asks(me, Infinity);
      place.asks(me, null);
      forgotten();
      ofLight.drop();
      light?.free();
      light = null;
      told.delete(name);
    },
  };
}
