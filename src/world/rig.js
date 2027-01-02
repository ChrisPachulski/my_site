// Shared helpers for the room's modules: THREE itself, colour (CSS hex and oklch() strings,
// converted exactly), the site's type families, stone and light materials, flat canvas signs and
// the text helpers that draw on them. Station modules get all of this through ctx.rig.
import {
  ACESFilmicToneMapping, AdditiveBlending, AlwaysDepth, BackSide, Box3, BoxGeometry, BufferAttribute,
  BufferGeometry, CanvasTexture, CapsuleGeometry, CatmullRomCurve3, CircleGeometry, Color, ConeGeometry,
  CylinderGeometry, DataArrayTexture, DataTexture, DepthTexture, DirectionalLight, DoubleSide, Euler, ExtrudeGeometry, Float32BufferAttribute,
  FogExp2, FramebufferTexture, FrontSide, Group, HalfFloatType, HemisphereLight, InstancedBufferAttribute, InstancedMesh, LatheGeometry,
  LinearFilter, LinearSRGBColorSpace, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NoColorSpace, NormalBlending,
  Object3D, OrthographicCamera, PCFShadowMap, PMREMGenerator, PerspectiveCamera, PlaneGeometry, PointLight, Points,
  Quaternion, Raycaster, RedFormat, RingGeometry, SRGBColorSpace, Scene, ShaderChunk, ShaderMaterial, Shape, ShapeGeometry,
  Sphere, SphereGeometry, SpotLight, Sprite, SpriteMaterial, TextureLoader, TorusGeometry, TubeGeometry,
  UnsignedIntType, Vector2, Vector3, Vector4, WebGLRenderTarget, WebGLRenderer,
} from 'three';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { Data3DTexture } from 'three';
import { pacing } from './pace.js';
import { loadShade as shadeOf, shadeUniforms, lightsWithSky, SHADE_PARS, SHADE_AT, SHADE_BACK, SHADE_UNDER } from './shade.js';

// The only module that imports three: everything else in src/world takes it from here. THREE is
// the part of three the room uses, named one by one so the bundle carries only that (a namespace
// handed round in ctx keeps all of three, about 45 kB gzip more). A member used anywhere in
// src/world must be listed here: in development a missing one throws at its first use.
const USED = {
  ACESFilmicToneMapping, AdditiveBlending, AlwaysDepth, BackSide, Box3, BoxGeometry, BufferAttribute,
  BufferGeometry, CanvasTexture, CapsuleGeometry, CatmullRomCurve3, CircleGeometry, Color, ConeGeometry,
  CylinderGeometry, DataArrayTexture, DataTexture, DepthTexture, DirectionalLight, DoubleSide, Euler, ExtrudeGeometry, Float32BufferAttribute,
  FogExp2, FramebufferTexture, FrontSide, Group, HalfFloatType, HemisphereLight, InstancedBufferAttribute, InstancedMesh, LatheGeometry,
  LinearFilter, LinearSRGBColorSpace, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NoColorSpace, NormalBlending,
  Object3D, OrthographicCamera, PCFShadowMap, PMREMGenerator, PerspectiveCamera, PlaneGeometry, PointLight, Points,
  Quaternion, Raycaster, RedFormat, RingGeometry, SRGBColorSpace, Scene, ShaderChunk, ShaderMaterial, Shape, ShapeGeometry,
  Sphere, SphereGeometry, SpotLight, Sprite, SpriteMaterial, TextureLoader, TorusGeometry, TubeGeometry,
  UnsignedIntType, Vector2, Vector3, Vector4, WebGLRenderTarget, WebGLRenderer,
};
const THREE = import.meta.env.DEV
  ? new Proxy(USED, {
    get(target, key) {
      if (typeof key === 'string' && /^[A-Z]/.test(key) && !(key in target)) throw new Error('rig.js: THREE.' + key + ' is not imported; add it to the list at the top of rig.js');
      return target[key];
    },
  })
  : USED;
export { THREE, UnrealBloomPass, FullScreenQuad };

// three works out the full highlight and body of every lamp in the scene at every spot, those that are out or do not reach
// it too, and most slots of the engine's light pool are one or the other. Here a lamp that gives a spot nothing is passed
// over: the picture is the same, to the number, and each lit fragment costs less.
export const LAMP_HIT = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );';
ShaderChunk.lights_fragment_begin = ShaderChunk.lights_fragment_begin.replaceAll(LAMP_HIT, 'if ( directLight.color != vec3( 0.0 ) ) ' + LAMP_HIT);

// The room's soft light (shade.js), whose grids are made with the three above.
export const loadShade = () => shadeOf({ THREE, Data3DTexture });

// ---- colour ----

// oklch to linear-light sRGB, unclipped (Bjorn Ottosson's OKLab matrices). L in 0..1, C, H in degrees.
export function oklchToLinear(L, C, H) {
  const h = (H * Math.PI) / 180;
  const a = C * Math.cos(h);
  const b = C * Math.sin(h);
  const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
  const m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
  const s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3;
  return [
    4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
    -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
  ];
}

const clip = (x) => Math.min(1, Math.max(0, x));
const encode = (x) => (x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055);
const decode = (x) => (x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4);

// A CSS colour string (#rgb, #rrggbb or oklch(L C H [/ a])) as { linear: [r, g, b], alpha }.
// Out-of-gamut oklch is clipped per channel in linear light, as Chrome draws it on an sRGB canvas.
export function parseColor(css) {
  const s = String(css).trim();
  const ok = s.match(/^oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+)(?:deg)?\s*(?:\/\s*([\d.]+)(%?))?\s*\)$/i);
  if (ok) {
    const L = Number(ok[1]) / (ok[2] ? 100 : 1);
    const alpha = ok[5] === undefined ? 1 : Number(ok[5]) / (ok[6] ? 100 : 1);
    return { linear: oklchToLinear(L, Number(ok[3]), Number(ok[4])).map(clip), alpha };
  }
  const hex = s.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);
  if (hex) {
    const h = hex[1].length === 3 ? hex[1].replace(/./g, (c) => c + c) : hex[1];
    return { linear: [0, 2, 4].map((i) => decode(parseInt(h.slice(i, i + 2), 16) / 255)), alpha: 1 };
  }
  throw new Error('rig.parseColor: cannot read ' + JSON.stringify(css));
}

// A THREE.Color (linear working space) from a CSS colour string, times an optional strength.
export function color(css, strength = 1) {
  const { linear } = parseColor(css);
  return new THREE.Color().setRGB(linear[0] * strength, linear[1] * strength, linear[2] * strength, THREE.LinearSRGBColorSpace);
}

// The sRGB hex of a CSS colour string, for places that cannot take oklch().
export function hex(css) {
  const { linear } = parseColor(css);
  return '#' + linear.map((x) => Math.round(encode(x) * 255).toString(16).padStart(2, '0')).join('');
}

// A CSS colour string with an alpha, for canvas drawing: oklch keeps its own form.
export function alpha(css, a) {
  const s = String(css).trim();
  if (/^oklch\(/i.test(s)) return s.replace(/\s*(\/\s*[\d.]+%?)?\s*\)$/, ' / ' + a + ')');
  const { linear } = parseColor(s);
  const [r, g, b] = linear.map((x) => Math.round(encode(x) * 255));
  return 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')';
}

// Mix two CSS colours in linear light; t = 0 gives a. Returns a hex string.
export function mix(a, b, t) {
  const x = parseColor(a).linear;
  const y = parseColor(b).linear;
  const m = x.map((v, i) => v + (y[i] - v) * t);
  return '#' + m.map((v) => Math.round(encode(clip(v)) * 255).toString(16).padStart(2, '0')).join('');
}

// ---- type ----

// The site's families exactly as src/styles.css names them, with its fallbacks.
export const FONTS = {
  serif: '"Instrument Serif", "Source Serif Pro", Georgia, serif',
  sans: '"Inter Tight", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
  mono: '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace',
  display: 'Orbitron, sans-serif',
};

// A canvas font string: font('serif', 64, { italic: true }), font('mono', 22, { weight: 500 }).
export function font(role, px, o = {}) {
  return (o.italic ? 'italic ' : '') + (o.weight ?? (role === 'display' ? 600 : 400)) + ' ' + px + 'px ' + FONTS[role];
}

export function text(g, string, x, y, o = {}) {
  g.font = o.font ?? font('sans', 24);
  g.fillStyle = o.color ?? '#1a1713';
  g.textAlign = o.align ?? 'left';
  g.textBaseline = o.base ?? 'alphabetic';
  g.letterSpacing = o.track ?? '0px';
  g.fillText(string, x, y);
  const w = g.measureText(string).width;
  g.letterSpacing = '0px';
  return w;
}

// The largest px at or below size that keeps string inside maxWidth, for font(role, px, o).
export function fitPx(g, string, maxWidth, size, role, o = {}) {
  let px = size;
  for (;;) {
    g.font = font(role, px, o);
    g.letterSpacing = o.track ?? '0px';
    const width = g.measureText(string).width;
    g.letterSpacing = '0px';
    if (width <= maxWidth || px <= 8) return px;
    px -= 1;
  }
}

export function wrap(g, string, maxWidth) {
  const lines = [];
  let line = '';
  for (const word of string.split(' ')) {
    const trial = line ? line + ' ' + word : word;
    if (line && g.measureText(trial).width > maxWidth) {
      lines.push(line);
      line = word;
    } else {
      line = trial;
    }
  }
  if (line) lines.push(line);
  return lines;
}

// A headline in the Italic Pivot form ({ before, pivot, after } from content.json) on one line:
// serif, the pivot italic in its own colour. align 'left' | 'center' | 'right'. Returns its width.
export function pivotLine(g, h, x, y, o = {}) {
  const px = o.px ?? 64;
  const parts = [[h.before, false], [h.pivot, true], [h.after, false]].filter(([s]) => s);
  const widths = parts.map(([s, it]) => { g.font = font('serif', px, { italic: it }); return g.measureText(s).width; });
  const total = widths.reduce((a, b) => a + b, 0);
  let at = o.align === 'center' ? x - total / 2 : o.align === 'right' ? x - total : x;
  parts.forEach(([s, it], i) => {
    text(g, s, at, y, { font: font('serif', px, { italic: it }), color: it ? o.pivot : o.ink, base: o.base });
    at += widths[i];
  });
  return total;
}

// ---- textures and signs ----

// Pixels a metre a face needs where its closest camera sees it: face-on from dist metres, by a
// camera of vertical fov degrees on a view px device pixels tall (900 css px at the engine's top
// pixel ratio of 2). A face drawn denser than this is memory nobody sees.
export function resFor(dist, { fov = 50, px = 1800 } = {}) {
  return Math.ceil(px / (2 * dist * Math.tan((fov * Math.PI) / 360)));
}

// A canvas texture. Its canvas is drawn once and given back when the texture reaches the GPU
// (three calls onUpdate after each upload): only the GPU copy stays. A room is rebuilt from scratch
// after a lost context, which draws every canvas again. A face a station redraws after the build
// goes through redraw(texture, draw), which brings the canvas back at its size for that one upload.
// o.mips: false for a face never seen smaller than it is drawn (no mip chain, a third less
// memory); o.keep: true keeps the canvas (a texture shared beyond one room's life).
export function canvasTex(w, h, draw, o = {}) {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  draw(canvas.getContext('2d', o.beside ? { willReadFrequently: true } : undefined), w, h);      // beside: not drawn on the card, which a dozen sheets with their letters, asked for at once in the midst of a walk, held for 0.3 s
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  texture.userData.size = [w, h];
  if (o.mips === false) {
    texture.generateMipmaps = false;
    texture.minFilter = THREE.LinearFilter;
  }
  if (!o.keep) texture.onUpdate = releaseCanvas;
  return texture;
}
function releaseCanvas(texture) {
  const c = texture.image;
  if (c?.width > 1) {
    c.width = 1;                                                     // a canvas's backing store goes with its size
    c.height = 1;
  }
}

// Draws a canvas texture's face again, at the size it was made, and uploads it.
export function redraw(texture, draw) {
  const [w, h] = texture.userData.size ?? [texture.image.width, texture.image.height];
  const c = texture.image;
  if (c.width !== w || c.height !== h) {
    c.width = w;
    c.height = h;
  }
  draw(c.getContext('2d'), w, h);
  texture.needsUpdate = true;
}

// A face's self light derived from its own map, in place of a second canvas: the light is the
// map's colour wherever the map leaves its ground (the paper or stone it is printed on), scaled by
// emissive x emissiveIntensity as usual. o: ground (CSS, the face's ground colour), lo and hi (the
// distance from the ground, in linear RGB, over which the light comes up, default 0.03 to 0.3),
// tint and tintK (the light mixed toward a CSS colour), wash (light on the whole face, 0 to 1),
// halo ({ css, alpha, height }: a light rising from the face's foot, height a fraction of the face).
export function inkGlow(material, o = {}) {
  if (!material.map) throw new Error('rig.inkGlow: the material has no map');
  const u = {
    inkGround: { value: color(o.ground ?? '#000000') },
    inkRange: { value: new THREE.Vector2(o.lo ?? 0.03, o.hi ?? 0.3) },
    inkTint: { value: color(o.tint ?? '#ffffff') },
    inkTintK: { value: o.tintK ?? 0 },
    inkWash: { value: o.wash ?? 0 },
    inkHalo: { value: color(o.halo?.css ?? '#000000').multiplyScalar(o.halo?.alpha ?? 0) },
    inkHaloH: { value: Math.max(1e-3, o.halo?.height ?? 1) },
  };
  material.emissiveMap = null;
  if (material.emissive.r + material.emissive.g + material.emissive.b === 0) material.emissive.setRGB(1, 1, 1);
  material.userData.ink = u;
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
uniform vec3 inkGround;
uniform vec2 inkRange;
uniform vec3 inkTint;
uniform float inkTintK;
uniform float inkWash;
uniform vec3 inkHalo;
uniform float inkHaloH;`)
      .replace('#include <emissivemap_fragment>', `#ifdef USE_MAP
{
  vec3 inkC = texture2D( map, vMapUv ).rgb;
  float inkK = smoothstep( inkRange.x, inkRange.y, distance( inkC, inkGround ) );
  vec3 inkE = mix( inkC, inkTint, inkTintK ) * inkK + inkC * inkWash + inkHalo * clamp( 1.0 - vMapUv.y / inkHaloH, 0.0, 1.0 );
  totalEmissiveRadiance *= inkE;
}
#endif`);
  };
  material.customProgramCacheKey = () => 'rig.inkGlow';
  material.needsUpdate = true;
  return material;
}

// A flat sign of w x h metres with no frame, its face drawn on a canvas. ppm is the face's layout
// scale (draw's sizes are in pixels of ppm a metre); res the density it is drawn at, what its
// closest camera needs (resFor), the layout scaled down to it; ppm when absent.
// o: ppm, res, mips, x, y, z, rx, ry, rz, transparent, double, glow (unlit and outside tone mapping
// when true; lit stone-like paper when false, the default), emissive (strength of self light for
// lit signs: the face's own map, or with o.ink the light inkGlow derives from it, o.ink its options).
export function sign(parent, w, h, draw, o = {}) {
  const ppm = o.ppm ?? 200;
  const res = Math.min(ppm, o.res ?? ppm);
  const k = res / ppm;
  const paint = k === 1 ? draw : (g, pw, ph) => {
    g.scale(k, k);
    draw(g, pw / k, ph / k);
  };
  const texture = canvasTex(Math.max(2, Math.round(w * res)), Math.max(2, Math.round(h * res)), paint, { mips: o.mips });
  const material = o.glow
    ? new THREE.MeshBasicMaterial({ map: texture, transparent: o.transparent ?? true, toneMapped: false, depthWrite: !o.transparent, side: o.double ? THREE.DoubleSide : THREE.FrontSide, polygonOffset: true, polygonOffsetFactor: -2 })
    : new THREE.MeshStandardMaterial({ map: texture, roughness: 0.9, metalness: 0, transparent: !!o.transparent, side: o.double ? THREE.DoubleSide : THREE.FrontSide, emissive: o.emissive ? new THREE.Color(1, 1, 1) : new THREE.Color(0, 0, 0), emissiveMap: o.emissive && !o.ink ? texture : null, emissiveIntensity: o.emissive ?? 0, polygonOffset: true, polygonOffsetFactor: -2 });
  if (o.ink && !o.glow) inkGlow(material, o.ink);
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material);
  mesh.position.set(o.x ?? 0, o.y ?? 0, o.z ?? 0);
  mesh.rotation.set(o.rx ?? 0, o.ry ?? 0, o.rz ?? 0);
  parent.add(mesh);
  return mesh;
}

// Canvas 2D's filter is missing in Safari (WebKit ships it switched off): a blur set on the
// context drew nothing blurred there, so the card's aura stood behind it as a hard-edged slab.
// blurred() draws through the filter where it exists and blurs the pixels itself where it does
// not. sigma is the blur's standard deviation in canvas pixels, as in CSS blur().
const CANVAS_FILTER = typeof CanvasRenderingContext2D !== 'undefined' && 'filter' in CanvasRenderingContext2D.prototype;

// The half widths of three box passes that together come close to a Gaussian of this sigma.
function boxRadii(sigma) {
  let lo = Math.floor(Math.sqrt(4 * sigma * sigma + 1));
  if (lo % 2 === 0) lo -= 1;
  lo = Math.max(1, lo);
  const m = Math.round((12 * sigma * sigma - 3 * lo * lo - 12 * lo - 9) / (-4 * lo - 4));
  return [0, 1, 2].map((i) => ((i < m ? lo : lo + 2) - 1) / 2);
}

// One box pass over premultiplied RGBA, along the rows or down the columns; outside is clear.
function boxPass(src, dst, w, h, r, rows) {
  const n = rows ? w : h;
  const lines = rows ? h : w;
  const step = (rows ? 1 : w) * 4;
  const inv = 1 / (2 * r + 1);
  for (let l = 0; l < lines; l++) {
    const start = (rows ? l * w : l) * 4;
    for (let ch = 0; ch < 4; ch++) {
      let acc = 0;
      for (let i = 0; i <= r && i < n; i++) acc += src[start + i * step + ch];
      for (let i = 0; i < n; i++) {
        dst[start + i * step + ch] = acc * inv;
        if (i + r + 1 < n) acc += src[start + (i + r + 1) * step + ch];
        if (i - r >= 0) acc -= src[start + (i - r) * step + ch];
      }
    }
  }
}

function blurPixels(data, w, h, sigma) {
  const a = new Float32Array(data.length);
  const b = new Float32Array(data.length);
  for (let i = 0; i < data.length; i += 4) {
    const al = data[i + 3] / 255;
    a[i] = data[i] * al; a[i + 1] = data[i + 1] * al; a[i + 2] = data[i + 2] * al; a[i + 3] = data[i + 3];
  }
  for (const r of boxRadii(sigma)) {
    if (r < 1) continue;
    boxPass(a, b, w, h, r, true);
    boxPass(b, a, w, h, r, false);
  }
  for (let i = 0; i < data.length; i += 4) {
    const al = a[i + 3] / 255;
    data[i] = al > 0 ? a[i] / al : 0; data[i + 1] = al > 0 ? a[i + 1] / al : 0; data[i + 2] = al > 0 ? a[i + 2] / al : 0; data[i + 3] = a[i + 3];
  }
}

// Runs draw(context) with what it draws blurred by sigma, onto g.
export function blurred(g, sigma, draw) {
  if (CANVAS_FILTER) {
    g.save();
    g.filter = 'blur(' + sigma.toFixed(1) + 'px)';
    draw(g);
    g.restore();
    return;
  }
  const { width, height } = g.canvas;
  const scratch = document.createElement('canvas');
  scratch.width = width;
  scratch.height = height;
  const s = scratch.getContext('2d', { willReadFrequently: true });
  s.setTransform(g.getTransform());
  draw(s);
  const image = s.getImageData(0, 0, width, height);
  blurPixels(image.data, width, height, sigma);
  s.putImageData(image, 0, 0);
  g.save();
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.drawImage(scratch, 0, 0);
  g.restore();
  scratch.width = scratch.height = 0;                                // hand the bitmap back now, not at collection
}

let halo = null;

// A soft additive halo sprite in a CSS colour, size metres across.
export function glow(parent, css, size, x, y, z, opacity = 1) {
  halo ??= canvasTex(128, 128, (g) => {                              // kept: one halo for every room this page builds
    const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    r.addColorStop(0, 'rgba(255,255,255,1)');
    r.addColorStop(0.25, 'rgba(255,255,255,0.45)');
    r.addColorStop(0.6, 'rgba(255,255,255,0.08)');
    r.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = r;
    g.fillRect(0, 0, 128, 128);
  }, { keep: true });
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo, color: color(css), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity, fog: false, toneMapped: false }));
  sprite.scale.set(size, size, 1);
  sprite.position.set(x, y, z);
  parent.add(sprite);
  return sprite;
}

// ---- materials ----

// In the shader text below a comment is written ${'' /* so */}: the build folds it away, where one of GLSL's own would be sent to
// every visitor.
//
// Four small tiling maps (src/world/stone.webp, scripts/room-stone-maps.py), one a channel: brightness and height
// together, about one half. Every surface samples them in world space, so nothing needs UVs and no two walls are
// alike. loadStone() is awaited before a room is built; without the file every spot is the middle grey.
const STONE_PX = 512;
export const plain = (...rgba) => {
  const t = new THREE.DataTexture(new Uint8Array(rgba), 1, 1);
  t.needsUpdate = true;
  return t;
};
export const STONE_MAPS = { value: plain(128, 128, 128, 128) };                         // one uniform, shared by every material that reads it
// Random numbers for the surfaces' noise: one read a sample, where working them out took four hashes.
export const STONE_TABLE = { value: null };
{
  const rand = seeded(11);
  const t = new THREE.DataTexture(Uint8Array.from({ length: 65536 }, () => rand() * 256), 256, 256, THREE.RedFormat);
  t.wrapS = t.wrapT = 1000;                                          // three's RepeatWrapping
  t.magFilter = t.minFilter = THREE.LinearFilter;
  t.needsUpdate = true;
  STONE_TABLE.value = t;
}
// Four square maps px wide, one under another in a grey picture, into the uniform into, one a channel. Without the picture it keeps what it has.
export async function loadMaps(url, px, into) {
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(res.status);
    const n = px * px;
    const c = document.createElement('canvas');
    c.width = px;
    c.height = px * 4;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(await createImageBitmap(await res.blob()), 0, 0);
    const from = g.getImageData(0, 0, px, px * 4).data;
    const to = new Uint8Array(n * 4);
    for (let i = 0; i < n; i += 1) for (let k = 0; k < 4; k += 1) to[i * 4 + k] = from[(i + k * n) * 4];
    const t = new THREE.DataTexture(to, px, px);
    t.wrapS = t.wrapT = 1000;                                        // three's RepeatWrapping
    t.magFilter = THREE.LinearFilter;
    t.minFilter = 1008;                                              // and its LinearMipmapLinearFilter
    t.generateMipmaps = true;
    t.anisotropy = 4;
    t.needsUpdate = true;
    into.value = t;
  } catch (e) { console.info('world: the room goes without its stone maps', e); }
}
// The floor's four (paving.js): without them it goes with no veins, no crystals and no wear.
export const FLOOR_MAPS = { value: plain(0, 0, 77, 107) };
let stoneLoad = null;
export const loadStone = () => stoneLoad ??= Promise.all([loadMaps(new URL('./stone.webp', import.meta.url), STONE_PX, STONE_MAPS), loadMaps(new URL('./floor.webp', import.meta.url), 1024, FLOOR_MAPS)]);

// What a surface is made of: the map it reads, the one laid fine over it (the same when absent), a tile's size in metres [along, up], how far the map swings the paint
// (amp), how high it stands in metres (high), its roughness and how far that swings, and metal.
const FINISH = {
  cut: { map: [0, 0.8, 0, 0.2], fine: [0, 0.2, 0.3, 0.5], tile: [1.7, 1.7], amp: 0.3, high: 0.0005, rough: 0.66, swing: 0.16 },
  travertine: { map: [0.62, 0, 0, 0.38], fine: [0, 0, 0.3, 0.7], tile: [4.6, 1.7], amp: 0.52, high: 0.0022, rough: 0.92, swing: 0.2 },
  basalt: { map: [0, 0.75, 0, 0.25], fine: [0, 0.4, 0, 0.6], tile: [2.6, 2.1], amp: 0.95, high: 0.0022, rough: 0.86, swing: 0.26 },
  marble: { map: [0, 1, 0, 0], tile: [1.25, 1.25], amp: 0.75, high: 0, rough: 0.3, swing: 0.08 },
  plaster: { map: [0, 0, 0, 1], tile: [2.3, 2.3], amp: 0.6, high: 0.004, rough: 0.95, swing: 0.1 },
};

// Stone in a CSS colour. o.finish is a FINISH by name (when absent, cut for the room's own faces, travertine for a pale prop and
// basalt for a dark one); o.amp overrides how far its map swings the paint. o.rough, o.env (environment
// reflection), o.side, o.joints ('wall': the drum's slabs and, over the string course, blocks of o.course by o.block metres;
// 'plane': a flat face's, upright slabs o.block wide along its own x, in pairs opened like a book), o.vein how grey the marble's veins
// are, o.laid the order's: its mouldings in lengths, o.jointDepth how dark the joint is; o.beds (metres: the bed joints alone, up to the lintels, for what stands before the
// coursed wall; 1.6, the wall's own, where there is a footAo); o.wrap ('dome': laid on the dome's own sphere);
// o.relief scales the finish's relief; o.lift ({ color, strength, from }: the room's
// light reaching in from a point); o.halo ({ color, strength, height, base }: light that rises from the foot of the
// surface, as the site's panels are lit from underneath); o.halo2 ({ color, strength, height, top }: light that falls
// from a height, the aurora on the oculus); o.grain (over 0: the big faces of the room, which also take the stains and
// streaks of age, o.age); o.shade (the halo lights only faces turned down to it, as a cove does); o.footAo (the albedo
// where the surface meets the floor, fading out by 1.1 m) and o.ao (true: the geometry carries baked occlusion as
// vertex colours).
export const STONE_GLSL = `
uniform sampler2D sbMaps; uniform sampler2D sbTable;
float sbH2(vec2 p) { vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float sbN2(vec2 p) {
  vec2 f = fract(p);
  return textureLod(sbTable, (floor(p) + f * f * (3.0 - 2.0 * f) + 0.5) / 256.0, 0.0).r;
}
float sbF2(vec2 p) { return 0.6 * sbN2(p) + 0.28 * sbN2(p * 2.17 + 7.1) + 0.12 * sbN2(p * 4.6 + 3.7); }
${'' /* A map at p, in tiles, and over it another (fine) at a size that shares no repeat: above nought brighter and higher. sbRise is how much */}
${'' /* it climbs to the next pixel along and up the screen, asked for only where it would show (near). */}
vec2 sbRise = vec2(0.0);
float sbMap(vec4 which, vec4 fine, vec2 p, vec2 dx, vec2 dy, float near) {
  float a = dot(textureGrad(sbMaps, p, dx, dy), which);
  if (near > 0.0) sbRise = vec2(dot(textureGrad(sbMaps, p + dx, dx, dy), which), dot(textureGrad(sbMaps, p + dy, dx, dy), which)) - a;
  return 0.75 * (a - 0.5) + 0.5 * (dot(textureGrad(sbMaps, p * 3.17 + 0.37, dx * 3.17, dy * 3.17), fine) - 0.5);
}
${'' /* How much of a pixel px wide a line covers whose half width is w, d from its middle. Far off it keeps a share, so */}
${'' /* courses still read across the room. */}
float sbLineAt(float d, float w, float px) { return clamp((w - d) / (1.8 * px) + 0.55, 0.0, 1.0) * min(1.0, 2.6 * w / px + 0.16); }
${'' /* The normal n bent by a height whose rise to the next pixel along and up the screen is d (Mikkelsen's bump mapping). */}
vec3 sbBend(vec3 pos, vec3 n, vec2 d, float face) {
  vec3 dpx = dFdx(pos); vec3 dpy = dFdy(pos);
  vec3 r1 = cross(dpy, n); vec3 r2 = cross(n, dpx);
  float det = dot(dpx, r1) * face;
  return normalize(abs(det) * n - sign(det) * (d.x * r1 + d.y * r2));
}`;
// The surface, worked out where the paint is mixed: sbK the paint's multiplier, sbSlope the relief, sbGloss the
// change of roughness. sbWrap: 0 any piece, 1 round the drum, 2 a flat face's own x, 3 the dome.
const SURFACE = `
vec3 sbFace = vec3(0.0); vec3 sbK = vec3(1.0); vec2 sbSlope = vec2(0.0); float sbGloss = 0.0; float sbEdge = 0.0;
vec3 sbGn = inverseTransformDirection(normalize(vNormal), viewMatrix) * (gl_FrontFacing ? 1.0 : -1.0);
{
  vec3 q = vSbWorld; vec3 qx = dFdx(q); vec3 qy = dFdy(q);
  float px = max(length(qx), length(qy)) + 1e-5;
  float near = 1.0 - smoothstep(0.008, 0.028, px);
  float mid = 1.0 - smoothstep(0.02, 0.10, px);
  vec2 u; vec2 ux; vec2 uy;
  if (sbWrap > 2.5) {
    float r = length(q.xz); vec2 t = vec2(-q.z, q.x) / max(r, 0.01);
    vec2 s = vec2(q.x, q.z) / max(r, 0.01);
    u = vec2(atan(q.x, -q.z) * 9.0, atan(q.y - 10.0, r) * 10.0);
    ux = vec2(dot(qx.xz, t) * 9.0 / max(r, 0.5), length(vec2(dot(qx.xz, s), qx.y))); uy = vec2(dot(qy.xz, t) * 9.0 / max(r, 0.5), length(vec2(dot(qy.xz, s), qy.y)));
  } else if (abs(sbGn.y) > 0.7) { u = q.xz; ux = qx.xz; uy = qy.xz; }
  else {
    ${'' /* Along the face: its yaw to the nearest sixteenth of a turn, so a flat face is laid true and a round one in facets. */}
    float yaw = sbWrap > 0.5 && sbWrap < 1.5 ? atan(q.x, q.z) : floor(atan(sbGn.x, sbGn.z) / 0.3926991 + 0.5) * 0.3926991;
    vec2 t = vec2(cos(yaw), -sin(yaw));
    u = vec2(sbWrap > 1.5 ? vSbLocal.x : sbWrap > 0.5 ? atan(q.x, -q.z) * 13.0 : dot(q.xz, t), q.y);
    ux = vec2(dot(qx.xz, t), qx.y); uy = vec2(dot(qy.xz, t), qy.y);
  }
  float id = 0.5; vec2 own = vec2(0.0); float lip = 0.006; vec2 e = vec2(9.0); float turn = 0.0; bool laid = false; float x = 0.0; float w = 0.0;
  float r = length(q.xz);
  ${'' /* n and s: into the bay that is nearest, and across it. */}
  float yaw = floor(atan(q.x, -q.z) / 0.7853982 + 0.5) * 0.7853982; vec2 n = vec2(sin(yaw), -cos(yaw)); vec2 s = vec2(cos(yaw), sin(yaw)); float ds = dot(q.xz, s);
  ${'' /* Which way the wall looks that a moulding is laid on (mould.js FLATTER), where it lies close to one. */}
  if (sbLaid > 0.0 && q.y < 9.2) {
    if (r > (abs(q.y - 4.6) < 0.5 ? 12.7 : 12.86) && r < 13.02 && abs(ds) > 3.2) sbFace.xz = -q.xz / r;
    else if (abs(q.y - 4.53) < 0.34) sbFace.xz = -n;
    else if (r > 13.02 && q.y < 4.1) sbFace.xz = abs(ds) > 2.4 ? -sign(ds) * s : -n;
  }
  if (abs(sbGn.y) > 0.7 && r > 10.7 && sbWrap < 2.5 && (q.y > 3.9 || (sbCourse > 0.0 && q.y < 0.1))) {
    ${'' /* Soffits, the gallery's own deck and the door's sill are slabs: across a bay, or round the drum. */}
    bool in_ = dot(q.xz, n) > 12.76 && abs(ds) < 2.6;
    vec2 c = in_ ? vec2(ds + 2.5, dot(q.xz, n) - 12.76) : vec2(atan(q.x, -q.z) * 12.0, r - 9.6);
    vec2 size = in_ ? vec2(1.25, 1.1667) : vec2(1.5708, 20.0);
    vec2 k = floor(c / size); vec2 f = c - k * size; e = min(f, size - f); laid = true;
    id = sbH2(k + yaw * 3.0);
  }
  if (sbCourse > 0.0 && abs(sbGn.y) < 0.7 && (sbBlock < 100.0 || q.y < 4.1)) {
    laid = true; w = sbBlock; x = u.x / w;
    if (sbWrap > 0.5 && sbWrap < 1.5) {
      ${'' /* The drum below the string course: a rail under the panels, then slabs as tall as the panels are; over it, courses. */}
      float row = q.y < 4.2 ? step(0.58, q.y) + step(2.86, q.y) : 3.0 + floor((q.y - 4.2) / sbCourse);
      if (row > 0.5 && row < 2.5) x *= 1.5; else x += 0.5 * mod(row + 1.0, 2.0);
      if (row > 0.5 && row < 2.5) w *= 0.6667;
      e.y = row > 2.5 ? (0.5 - abs(fract((q.y - 4.2) / sbCourse) - 0.5)) * sbCourse : min(abs(q.y - 0.58), abs(q.y - 2.86));
      id = sbH2(vec2(floor(x), row) + 3.0);
    } else {
      ${'' /* A bay is faced in slabs from the skirting to the vault, sawn in pairs from one block and opened like a book. */}
      float pair = floor(x * 0.5) * 2.0 + 1.0;
      id = sbH2(vec2(pair + yaw * 6.0, sbGn.x + sbGn.z * 2.0) + 3.0);
      if (x > pair) { u.x = 2.0 * pair * w - u.x; ux.x = -ux.x; uy.x = -uy.x; }
    }
  } else if (!laid && sbLaid > 0.0) {
    laid = true;
    ${'' /* The order's mouldings are laid in lengths: a = degrees from the middle of a pier, s and n across a bay and into it. */}
    float a = atan(q.x, -q.z) * 57.29578; float k = floor(a / 45.0); a -= 45.0 * k + 22.5; k = mod(k, 8.0);
    float row = 0.0;
    if (q.y > 9.2) { row = 30.0 + step(9.7, q.y) + step(9.9, q.y); w = 1.2763; x = a * 0.22689; }
    else if (abs(a) < (r > 12.84 ? 9.4 : 8.3) && r < 13.02) {
      x = a * 0.22689;
      if (q.y < 0.43) { row = step(0.135, q.y) + step(0.332, q.y); w = 1.34; e.y = min(abs(q.y - 0.135), abs(q.y - 0.332)); }
      else if (q.y > 4.19 && q.y < 4.97) { row = 4.0; w = 1.06; }
      else if (abs(x) < 0.45 && q.y > 0.712 && q.y < 9.22) {
        ${'' /* A window's case: two uprights in lengths, a sill and a head, each with its bed along it, mitred. */}
        float in_ = 0.38 - abs(x); float end = min(q.y - 0.7, 9.2 - q.y); float len = floor(q.y / 1.72);
        bool post = end > in_; row = post ? 10.0 + len + 7.0 * step(0.0, x) : 25.0 + step(5.0, q.y);
        e.y = min(abs(end - in_) * 0.707, post ? (0.5 - abs(fract(q.y / 1.72) - 0.5)) * 1.72 : 9.0);
        if (post) { u = u.yx; ux = ux.yx; uy = uy.yx; }
        w = 6.0; x = 1.5;
      }
    } else if (q.y < 0.43 && dot(q.xz, n) > 12.5) { row = 6.0 + step(0.135, q.y); x = abs(dot(sbGn.xz, s)) > 0.7 ? dot(q.xz, n) - 12.757 : ds; w = 0.875; }
    if (w > 0.0) {
      x = x / w + 0.5 * mod(row + 1.0, 2.0);
      id = sbH2(vec2(floor(x) + 7.0 * k, row) + 5.0);
    } else {
    float one = q.y < 4.19 ? step(r, 13.33) : step(4.97, q.y) * step(2.6, abs(ds));
      if (abs(a) < 8.3) id = sbH2(vec2(k, 60.0 + sign(a) * step(2.1, abs(a)) + 3.0 * step(4.97, q.y)));
      else id = sbH2(vec2(mod(yaw * 1.2732396 + 8.5, 8.0), one * sign(ds) + 3.0 * step(4.19, q.y) + 3.0 * step(4.97, q.y) * step(r, 13.05)) + 9.0);
    }
  }
  if (laid) {
    if (w > 0.0) e.x = (0.5 - abs(fract(x) - 0.5)) * w;
    own = vec2(id * 17.3, fract(id * 7.7) * 9.1); turn = (fract(id * 23.7) - 0.5) * (sbLaid > 0.0 ? 0.6 : 3.1416);
    float rag = sbN2(u * 23.0 + own);
    float d = min(e.x, e.y) + (sbN2(u * 9.0) - 0.5) * 0.002 * near;                             ${'' /* the arris is worn, not ruled, and chipped here and there */}
    float chip = (0.0028 * smoothstep(0.66, 0.85, rag) + 0.009 * smoothstep(0.84, 0.97, sbN2(u * 6.7 + own)) * smoothstep(0.35, 0.6, rag)) * near;
    sbEdge = sbLineAt(max(d, 0.0), 0.0016, px);
    sbK *= (1.0 - sbJoint * 2.6 * sbEdge) * (1.0 - sbJoint * 0.9 * exp(-max(d, 0.0) / 0.028) * mid);
    sbK *= 1.0 + (w > 0.0 ? sbTone + 0.12 * sbLaid : 0.1) * (id - 0.5);
    sbK *= mix(vec3(1.022, 1.0, 0.965), vec3(0.982, 1.0, 1.03), fract(id * 5.3));                ${'' /* no two blocks from one bed */}
    lip = 0.006 * smoothstep(0.0, 0.012, d) + 0.004 * smoothstep(-0.003, 0.003, d - chip);
  }
  sbSlope += (1.0 - smoothstep(0.0007, 0.0018, px)) * vec2(dFdx(lip), dFdy(lip));                       ${'' /* out here: a slope taken inside the branch broke the joints into dashes */}
  vec2 u0 = u;                                                      ${'' /* what lies on the stone, not in it, does not turn with it */}
  if (turn != 0.0) { mat2 T = mat2(cos(turn), sin(turn), -sin(turn), cos(turn)); u = T * u; ux = T * ux; uy = T * uy; }      ${'' /* a block is laid with its bed any way up */}
  vec2 m = u / sbTile; vec2 mx = ux / sbTile; vec2 my = uy / sbTile;
  float g = sbMap(sbWhich, sbFine, m + own, mx, my, near);
  sbSlope += sbRelief * sbHigh * near * sbRise;
  sbK *= max(vec3(0.0), 1.0 + sbAmp * g * vec3(0.916, 1.0, 1.132));        ${'' /* the dark of a bed is warmer than its light */}
  if (sbVein > 0.0) {
    ${'' /* A white marble's grey: drawn-out veins, in some blocks many and in some hardly any, and the stone clouded round them. The same */}
    ${'' /* map's fourth part is wear: scuffs, where feet and brooms reach. */}
    const vec2 per = vec2(0.42, 0.62); vec2 at = u * per + own; vec2 ax = ux * per; vec2 ay = uy * per;
    vec4 v = textureGrad(sbVeins, at, ax, ay); float soak = textureLod(sbVeins, at, 5.0).g;
    float some = sbF2(u * 0.9 + own) + (sbWrap > 1.5 ? 0.2 : 0.5 * (fract(id * 41.3) - 0.5)); w = 0.05 + 85.0 * max(length(ax), length(ay));
    float vein = smoothstep(0.40 - w, 0.46 + w, v.g) * smoothstep(0.40, 0.80, some);
    sbK *= mix(vec3(1.0), vec3(0.68, 0.70, 0.74), sbVein * vein) * mix(vec3(1.0), vec3(0.84, 0.86, 0.89), sbVein * smoothstep(0.16, 0.42, soak) * smoothstep(0.3, 0.6, some));
    float kick = textureGrad(sbVeins, u0 * 2.4 * per + own.yx, ax * 2.4, ay * 2.4).a;
    sbK *= 1.0 - (0.4 * smoothstep(0.36, 0.12, kick) + 0.5 * step(0.55, fract(id * 71.3)) * smoothstep(0.62, 0.90, kick)) * mid * smoothstep(0.55, 0.05, q.y);
  }
  sbGloss = sbRoughVar * (-1.6 * g + (id - 0.5) * 0.5) + 0.3 * sbEdge;
  if (sbAge > 0.0) {
    ${'' /* Age, the same for every big face: broad stains, dust and damp at its foot, and water run down from what stands over it. */}
    float broad = sbF2(u0 * vec2(0.33, 0.41) + 11.0);
    sbK *= mix(vec3(1.0 - 0.30 * sbAge, 1.0 - 0.33 * sbAge, 1.0 - 0.38 * sbAge), vec3(1.0 + 0.05 * sbAge), smoothstep(0.24, 0.66, broad));
    if (sbLaid > 0.0 && sbGn.y > 0.7 && q.y < 0.6) sbK *= vec3(0.86, 0.83, 0.79) * (0.85 + 0.3 * sbN2(u0 * 9.0));       ${'' /* dust on a ledge */}
    if (abs(sbGn.y) < 0.7) {
      float wet = smoothstep(6.4, 9.3, q.y) * step(q.y, 10.0) + 0.8 * smoothstep(3.0, 4.15, q.y) * step(q.y, 4.25);
      if (wet > 0.0) {
        float at = u0.x + 0.10 * (sbN2(u0 * vec2(1.7, 1.1)) - 0.5) + 0.03 * (sbN2(u0 * vec2(6.0, 4.0)) - 0.5);        ${'' /* water wanders as it falls */}
        float run = sbN2(vec2(at * 3.4, u0.y * 0.16)) * 0.55 + sbN2(vec2(at * 12.0, u0.y * 0.35)) * 0.30 + 0.15 * sbN2(u0 * vec2(23.0, 5.0));
        sbK *= 1.0 - 0.42 * sbAge * smoothstep(0.46, 0.82, run) * wet;
      }
      if (q.y < 1.2) sbK *= mix(vec3(1.0), vec3(0.27, 0.22, 0.17), min(1.0, sbAge * (1.2 * exp(-max(q.y, 0.0) / 0.16) * (0.3 + sbN2(u0 * vec2(2.3, 7.0))) + 1.7 * exp(-max(q.y, 0.0) / (0.022 + 0.12 * pow(sbN2(u0 * 3.1 + 40.0), 2.0) + 0.012 * sbN2(u0 * 27.0))))));
    }
  }
  sbK *= mix(sbFoot, 1.0, smoothstep(0.0, 1.1, q.y));
  #ifdef SB_SHADE
  {
    ${'' /* The dome is over the oculus light's cone (lights.js), so what the sky gives a coffer is worked out from which way each */}
    ${'' /* face looks: the lower faces lit, the sides half, the upper in shade. After hours the low rings are lit from the cornice, the */}
    ${'' /* other way about. What the coffer's own edges throw is dome.js's. */}
    r = max(r, 0.1);
    vec3 in_ = -normalize(vec3(q.x / 169.0, (q.y - 10.0) / 52.0, q.z / 169.0));
    vec3 up = normalize(vec3(-q.x / r, 0.0, -q.z / r) - in_ * dot(vec3(-q.x / r, 0.0, -q.z / r), in_) + vec3(0.0, 0.001, 0.0));
    if (up.y < 0.0) up = -up;
    float t = dot(sbGn, up); bool night = sbHalo.r + sbHalo.b > 0.0;
    if (night) t *= mix(-1.0, 1.0, smoothstep(12.2, 15.0, q.y));
    float face = night ? 0.62 + 0.42 * t : 0.50 + (t > 0.0 ? 0.68 : 0.36) * t;
    sbK *= 1.1 * mix(face, 1.0, smoothstep(0.55, 0.9, dot(sbGn, in_)));
  }
  #endif
  #ifdef USE_COLOR
  sbK *= mix(vec3(1.0), vColor.rgb, sbDeep);                                                    ${'' /* the baked shade, deepened where the light is broad */}
  #endif
  diffuseColor.rgb *= sbK;
}`;
// The halo terms. The light stands at the surface's foot, so it rakes: what faces down to it takes most, what
// faces up least, and the relief shows in it. With SB_SHADE it is a cove's: only faces turned down take it. With baked
// occlusion both halos darken in the recesses.
const HALO = [
  '{',
  'float sbUp = max(vSbWorld.y - sbHaloBase, 0.0);',
  'vec3 sbNw = inverseTransformDirection(normal, viewMatrix);',
  'vec3 sbSkin = sbK;',
  // The line lies on the floor a hand's breadth before the face: brightest at its foot, down to a tenth at half a metre, and a
  // faint wash past that. It is strongest under the windows and dies away toward each portal, where the line stops.
  'float sbTurn = 0.5 - 0.5 * cos(8.0 * atan(vSbWorld.x, vSbWorld.z));',
  'float sbAlong = sbHaloNear > 0.0 ? mix(0.42 + 0.68 * sbTurn * sbTurn, 0.8, smoothstep(13.0, 13.3, length(vSbWorld.xz))) : 1.0;',
  'float sbLine = sbHaloNear > 0.0 ? 0.24 * exp(-sbUp / sbHaloHeight) + 1.9 * sbHaloNear / (1.0 + sbUp * sbUp / 0.036) : exp(-sbUp / sbHaloHeight);',
  'vec3 sbH = sbHalo * sbLine * sbAlong;',
  'vec3 sbH2_ = sbHalo2 * exp(-max(sbHalo2Top - vSbWorld.y, 0.0) / sbHalo2Height);',
  '#ifdef SB_SHADE',
  '  sbH *= clamp(0.3 - 1.1 * sbNw.y, 0.0, 1.0); sbH2_ *= max(0.0, 1.0 + dot(vSbWorld.xz, sbSoft.yz) / 3.6);',
  '#else',
  '  sbH *= clamp(1.0 - 0.95 * sbGn.y, 0.05, 1.6) * clamp(1.0 + 5.0 * (sbGn.y - sbNw.y), 0.25, 2.2) * sbOpen * sbOpen;',
  // The light from high up reaches an order's carving off the room: from before it and a little under, so it models what it lifts.
  '  sbH2_ *= 0.25 + 0.95 * max(dot(sbNw, normalize(vec3(-vSbWorld.x, -0.6 * length(vSbWorld.xz), -vSbWorld.z))), 0.0);',
  '#endif',
  '#ifdef USE_COLOR',
  '  vec3 sbAo = vColor.rgb * vColor.rgb;',
  '  sbH *= sbAo; sbH2_ *= sbAo;',
  '#endif',
  'totalEmissiveRadiance += (sbH + sbH2_) * sbSkin * sbSkin;',
  '}',
  // The lift: the room's light reaching into a recess from a point (o.lift.from), on the surface's
  // bent normal and through its joints and grain, falling off with distance, so a bay reads as a
  // volume, deeper toward its back, with its stone's relief, not as a flat glow.
  '#ifdef SB_LIFT',
  '{',
  '  vec3 sbLN = inverseTransformDirection(normal, viewMatrix);',
  '  vec3 sbLD = sbLiftFrom - vSbWorld;',
  '  float sbLd = max(length(sbLD), 1.0);',
  '  float sbLk = max(dot(sbLN, sbLD / sbLd), 0.0) * pow(12.5 / sbLd, 2.0);',
  '  totalEmissiveRadiance += sbLift * sbLk * diffuseColor.rgb / max(diffuse, vec3(1e-4));',
  '}',
  '#endif',
].join('\n');
const WRAP = { wall: 1, plane: 2, dome: 3 };
// What the dome and the ring at its top have more than any other surface (dome.js, which comes with the floor's chunk).
export const DOME_AGE = { glsl: '' };
export function stone(css, o = {}) {
  const paint = color(css);
  const dark = 0.21 * paint.r + 0.72 * paint.g + 0.07 * paint.b < 0.12;
  const big = (o.grain ?? 0) > 0 || !!o.joints;                      // a face of the room itself, not a prop
  const f = FINISH[o.finish ?? (o.shade ? 'plaster' : big ? 'cut' : dark ? 'basalt' : 'travertine')];  // the dome is poured, not laid; the room's own faces are cut marble
  const rough = o.rough ?? f.rough;
  const material = new THREE.MeshStandardMaterial({
    color: paint,
    roughness: rough,
    metalness: 0,
    envMapIntensity: o.env ?? 1,
    side: o.side ?? THREE.FrontSide,
    vertexColors: !!o.ao,
  });
  const plain = big && !o.joints && !o.ao && !o.shade;               // a lining: the door's reveal
  const bedded = (o.footAo && !o.joints) || plain;                    // it stands before the coursed wall
  const beds = o.beds ?? (bedded ? 1.6 : 0);
  const smooth = Math.min(1, Math.max(0.25, (rough - 0.15) / 0.4));  // what is polished or glazed shows less of its bed
  const uniforms = {
    sbWhich: { value: new THREE.Vector4(...f.map) },
    sbFine: { value: new THREE.Vector4(...(f.fine ?? f.map)) },
    sbTile: { value: new THREE.Vector2(...f.tile) },
    sbAmp: { value: (o.amp ?? f.amp) * (o.finish ? 1 : smooth) },
    sbVein: { value: o.vein ?? (f === FINISH.cut ? (o.laid ? 0.45 : 0.75) : 0) },
    sbLaid: { value: o.laid ? 1 : 0 },
    sbHigh: { value: f.high },
    sbWrap: { value: WRAP[o.wrap ?? (o.shade ? 'dome' : o.joints)] ?? 0 },
    sbAge: { value: o.age ?? (big ? 0.55 : 0) },
    sbTone: { value: o.tone ?? 0.24 },
    sbDeep: { value: o.deep ?? (o.shade ? -0.3 : 0.35) },
    sbHalo: { value: o.halo ? color(o.halo.color, o.halo.strength ?? 1) : new THREE.Color(0, 0, 0) },
    sbHaloHeight: { value: o.halo?.height ?? 1.2 },
    sbHaloBase: { value: o.halo?.base ?? 0 },
    sbHaloNear: { value: o.halo?.near ?? (o.halo && !o.shade && !o.halo.base && (o.halo.height ?? 1.2) < 10 ? 1.1 : 0) },
    sbHalo2: { value: o.halo2 ? color(o.halo2.color, o.halo2.strength ?? 1) : new THREE.Color(0, 0, 0) },
    sbHalo2Height: { value: o.halo2?.height ?? 1.2 },
    sbHalo2Top: { value: o.halo2?.top ?? 17 },
    sbCourse: { value: o.joints ? o.course ?? 1.6 : beds },
    sbBlock: { value: o.joints ? o.block ?? 3.2 : plain ? 1.5 : 1000 },
    sbJoint: { value: o.jointDepth ?? 0.22 },
    sbFoot: { value: o.footAo ?? 1 },
    sbRoughVar: { value: f.swing },
    sbRelief: { value: o.relief ?? (big ? 1 : 0.5) },
    sbLift: { value: o.lift ? color(o.lift.color, o.lift.strength ?? 1) : new THREE.Color(0, 0, 0) },
    sbLiftFrom: { value: new THREE.Vector3(...(o.lift?.from ?? [0, 6, 0])) },
  };
  material.userData.uniforms = uniforms;
  const soft = shadeUniforms();                                      // of the register being built
  material.defines = { ...(o.shade ? { SB_SHADE: '' } : {}), ...(o.lift ? { SB_LIFT: '' } : {}), ...(o.halo2 ? { SB_TOP: '' } : {}) };
  material.customProgramCacheKey = () => (o.halo2 && o.laid ? 'sbstone6' : 'sbstone5');                 // the defines are in three's own key
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniforms, soft, { sbMaps: STONE_MAPS, sbTable: STONE_TABLE, sbVeins: FLOOR_MAPS });      // not in userData: it outlives the room that is freed
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vSbWorld;\nvarying vec3 vSbLocal;\n#ifdef SB_SHADE\nattribute vec4 sbCell; varying vec4 vSbCell;\n#endif')
      .replace('#include <project_vertex>', `#include <project_vertex>
#ifdef SB_SHADE
vSbCell = sbCell;
#endif
vSbLocal = transformed;
vec4 sbAt = vec4(transformed, 1.0);
#ifdef USE_INSTANCING
sbAt = instanceMatrix * sbAt;
#endif
vSbWorld = (modelMatrix * sbAt).xyz;`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
varying vec3 vSbWorld; varying vec3 vSbLocal;
#ifdef SB_SHADE
varying vec4 vSbCell;
#endif
uniform sampler2D sbVeins; uniform float sbVein; uniform float sbLaid; uniform vec4 sbWhich; uniform vec4 sbFine; uniform vec2 sbTile; uniform float sbAmp; uniform float sbHigh; uniform float sbWrap; uniform float sbAge; uniform float sbTone; uniform float sbDeep;
uniform vec3 sbHalo; uniform float sbHaloHeight; uniform float sbHaloBase; uniform float sbHaloNear; uniform vec3 sbHalo2; uniform float sbHalo2Height; uniform float sbHalo2Top;
uniform float sbCourse; uniform float sbBlock; uniform float sbJoint; uniform float sbFoot; uniform float sbRoughVar; uniform float sbRelief; uniform vec3 sbLift; uniform vec3 sbLiftFrom;
${STONE_GLSL}${SHADE_PARS}`)
      .replace('#include <color_fragment>', '#include <color_fragment>\n' + SURFACE + (o.halo2 && !o.laid ? DOME_AGE.glsl : ''))
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = clamp(roughnessFactor + sbGloss, 0.08, 1.0);')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = sbBend(-vViewPosition, normal, sbSlope, faceDirection);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + SHADE_AT + '\n' + HALO)
      .replace('#include <lights_fragment_begin>', lightsWithSky(ShaderChunk.lights_fragment_begin))
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n' + SHADE_BACK + SHADE_UNDER);
  };
  return material;
}

// Self-lit line or slot in a CSS colour: unlit, outside tone mapping, so at strength 1 a
// saturated colour reaches the selective bloom and dimmer strengths stay a quiet line.
export function lit(css, strength = 1, o = {}) {
  return new THREE.MeshBasicMaterial({
    color: color(css, strength),
    toneMapped: false,
    fog: o.fog ?? false,
    side: o.side ?? THREE.FrontSide,
    transparent: o.opacity !== undefined || !!o.additive,
    opacity: o.opacity ?? 1,
    blending: o.additive ? THREE.AdditiveBlending : THREE.NormalBlending,
    depthWrite: !o.additive,
  });
}

// ---- geometry ----

export function place(parent, mesh, x = 0, y = 0, z = 0) {
  mesh.position.set(x, y, z);
  mesh.castShadow = false;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

// A box whose base sits at y (not its centre): box(parent, w, h, d, material, x, y, z).
export function box(parent, w, h, d, material, x = 0, y = 0, z = 0) {
  return place(parent, new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material), x, y + h / 2, z);
}

export function cyl(parent, rTop, rBottom, h, material, x = 0, y = 0, z = 0, segments = 32) {
  return place(parent, new THREE.Mesh(new THREE.CylinderGeometry(rTop, rBottom, h, segments), material), x, y + h / 2, z);
}

// A thin bar from a to b ([x, y, z] each), t metres square: hairlines where planes meet.
export function bar(parent, a, b, t, material) {
  const va = new THREE.Vector3(...a);
  const vb = new THREE.Vector3(...b);
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(t, t, va.distanceTo(vb)), material);
  mesh.position.copy(va).add(vb).multiplyScalar(0.5);
  mesh.lookAt(vb);
  parent.add(mesh);
  return mesh;
}

// The plain grey of a massing block: what a stub station is built from until it is designed.
export function massing(palette) {
  return stone(palette.stone.massing, { rough: 0.85 });
}

// Numbers that look like chance and are the same every run for one seed.
export function seeded(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Compass bearing (degrees, N = 0, E = 90) to a unit [x, z] on the floor: north is -z, east +x.
export function bearing(deg) {
  const r = (deg * Math.PI) / 180;
  return [Math.sin(r), -Math.cos(r)];
}

// ---- modelled props ----

// A prop built by world-models/ (public/world/models/<name>.glb), for a station's async build:
// resolves a fresh clone each call (geometry shared, one load per name), or null when the file
// does not load, so the station keeps its code-built stand-in; it never rejects and logs nothing.
// Every mesh keeps its material's name in userData.paint (stone-<key> or lit-<key>). With paint
// ({ palette, rough: { <key>: roughness }, strength }) the materials are re-tinted by that name:
// stone-<key> as rig.stone(palette.stone[key], { ao: true }) over the baked occlusion, lit-<key>
// as rig.lit(palette.role[key], strength), one material per name per call. GLTFLoader is in a
// chunk of its own, fetched with the first model. warmModels(names) starts those loads at once
// into the same cache and clones nothing; a later loadModel shares the load.
//
// Where each model is fetched from is __WORLD_MODELS__ (vite.config.js): in a build a gzipped copy
// under assets/models, which the server sends as it is, so the bytes are gunzipped here; in dev
// the raw file. The village's copies are written shorter before they are gzipped (terse.js), and made whole again here.
// A plain fetch (mode cors, credentials same-origin) so the head's as=fetch preload
// is reused. Bytes that do not start with gzip's magic are parsed as they are (a server that
// decoded the file on the way). If the gzipped copy fails anywhere (fetch, no DecompressionStream,
// gunzip, parse), the raw public/world/models/<name>.glb is tried once.
//
// loadGlb(path, raw) is the same load for a model outside that list (the village's): its scene
// itself, shared and not to be changed, or null.
const models = {};
const rawModel = (name) => 'world/models/' + name + '.glb';
async function modelBytes(path, later) {
  const bytes = await gunzipped(path, later);
  const glb = bytes.byteLength > 4 && new DataView(bytes).getUint32(0, true) === 0x46546c67;
  return glb ? bytes : (await import('./terse.js')).gently(bytes);
}
async function gunzipped(path, later = false) {
  const res = await fetch(import.meta.env.BASE_URL + path, later ? { priority: 'low' } : undefined);      // the town's: the page's own pictures go first
  if (!res.ok) throw new Error('world: ' + path + ' ' + res.status);
  const bytes = await res.arrayBuffer();
  const head = new Uint8Array(bytes, 0, Math.min(2, bytes.byteLength));
  if (head[0] !== 0x1f || head[1] !== 0x8b) return bytes;
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
const modelScene = (name) => load(__WORLD_MODELS__[name] ?? rawModel(name), rawModel(name));
export const loadGlb = (path, raw) => load(path, raw, true);
// A town file is some thousand meshes, which the loader makes in one task: here one after another, with the page's turn between.
const oneByOne = (parser) => {
  const pace = pacing(() => new Promise((go) => setTimeout(go, 0)));
  let last = Promise.resolve();
  return { name: 'one-by-one', loadMesh: (i) => (last = last.then(pace).then(() => parser.loadMesh(i))) };
};
function load(path, raw, many = false) {
  return models[raw] ??= import('three/addons/loaders/GLTFLoader.js')
    .then(async ({ GLTFLoader }) => {
      const parse = async (from) => {
        const loader = new GLTFLoader();
        if (many) loader.register(oneByOne);
        return loader.parseAsync(await modelBytes(from, many), '');
      };
      if (path === raw) return parse(raw);
      try {
        return await parse(path);
      } catch {
        return parse(raw);
      }
    })
    .then((gltf) => {
      gltf.scene.traverse((o) => {
        if (o.isMesh) o.userData.paint = o.material.name;
      });
      return gltf.scene;
    })
    .catch(() => null);
}
export function warmModels(names) {
  for (const name of names) modelScene(name);
}
export function loadModel(name, paint = null) {
  return modelScene(name).then((scene) => {
    if (!scene) return null;
    const model = scene.clone(true);
    if (paint) repaint(model, paint);
    return model;
  });
}

function repaint(model, { palette, rough = {}, strength = 1 }) {
  const made = {};
  model.traverse((o) => {
    if (!o.isMesh) return;
    const name = o.userData.paint;
    const [kind, key] = String(name).split('-');
    if (!made[name]) {
      if (kind === 'lit' && palette.role[key]) made[name] = lit(palette.role[key], strength);
      else if (kind === 'stone' && palette.stone[key]) made[name] = stone(palette.stone[key], { rough: rough[key] ?? 0.85, ao: true });
      else return;                                                       // a name the palette has no colour for keeps its own
    }
    o.material = made[name];
  });
}
