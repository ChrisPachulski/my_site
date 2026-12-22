// Shared helpers for the room's modules: THREE itself, colour (CSS hex and oklch() strings,
// converted exactly), the site's type families, stone and light materials, flat canvas signs and
// the text helpers that draw on them. Station modules get all of this through ctx.rig.
import {
  ACESFilmicToneMapping, AdditiveBlending, AlwaysDepth, BackSide, Box3, BoxGeometry, BufferAttribute,
  BufferGeometry, CanvasTexture, CapsuleGeometry, CatmullRomCurve3, CircleGeometry, Color, ConeGeometry,
  CylinderGeometry, DepthTexture, DirectionalLight, DoubleSide, Euler, ExtrudeGeometry, Float32BufferAttribute,
  FogExp2, FramebufferTexture, FrontSide, Group, HalfFloatType, HemisphereLight, InstancedBufferAttribute, InstancedMesh, LatheGeometry,
  LinearFilter, LinearSRGBColorSpace, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NoColorSpace, NormalBlending,
  Object3D, OrthographicCamera, PCFShadowMap, PMREMGenerator, PerspectiveCamera, PlaneGeometry, PointLight, Points,
  Quaternion, Raycaster, RedFormat, RingGeometry, SRGBColorSpace, Scene, ShaderChunk, ShaderMaterial, Shape, ShapeGeometry,
  Sphere, SphereGeometry, SpotLight, Sprite, SpriteMaterial, TextureLoader, TorusGeometry, TubeGeometry,
  UnsignedIntType, Vector2, Vector3, Vector4, WebGLRenderTarget, WebGLRenderer,
} from 'three';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

// The only module that imports three: everything else in src/world takes it from here. THREE is
// the part of three the room uses, named one by one so the bundle carries only that (a namespace
// handed round in ctx keeps all of three, about 45 kB gzip more). A member used anywhere in
// src/world must be listed here: in development a missing one throws at its first use.
const USED = {
  ACESFilmicToneMapping, AdditiveBlending, AlwaysDepth, BackSide, Box3, BoxGeometry, BufferAttribute,
  BufferGeometry, CanvasTexture, CapsuleGeometry, CatmullRomCurve3, CircleGeometry, Color, ConeGeometry,
  CylinderGeometry, DepthTexture, DirectionalLight, DoubleSide, Euler, ExtrudeGeometry, Float32BufferAttribute,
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
  draw(canvas.getContext('2d'), w, h);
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

// Matte stone in a CSS colour. o.rough, o.env (environment reflection), o.side, o.joints
// ('wall': coursed blocks on world position, radius for the vertical joints; 'plane': the same on a
// flat face, along its own x), o.roughVar and o.relief (the finish's roughness swing and relief
// strength; on by default where there are joints or grain), o.lift ({ color, strength, from }: the
// room's light reaching in from a point), o.halo
// ({ color, strength, height, base }: light that rises from the foot of the surface, as the
// site's panels are lit from underneath), o.halo2 ({ color, strength, height, top }: light that
// falls from a height, the aurora on the oculus), o.grain (strength of a faint travertine vein;
// 0, none, by default, so station props are unchanged), o.shade (the halo lights only faces
// turned down to it, as a cove does), o.footAo (the albedo where the surface meets the floor,
// occlusion at its foot fading out by 1.1 m) and o.ao (true: the geometry carries baked occlusion as vertex
// colours).
const STONE_NOISE = [
  'float sbHash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }',
  'float sbNoise(vec3 x) {',
  '  vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);',
  '  return mix(mix(mix(sbHash(i), sbHash(i + vec3(1, 0, 0)), f.x), mix(sbHash(i + vec3(0, 1, 0)), sbHash(i + vec3(1, 1, 0)), f.x), f.y),',
  '             mix(mix(sbHash(i + vec3(0, 0, 1)), sbHash(i + vec3(1, 0, 1)), f.x), mix(sbHash(i + vec3(0, 1, 1)), sbHash(i + vec3(1, 1, 1)), f.x), f.y), f.z);',
  '}',
].join('\n');
// The halo terms. With SB_SHADE the rising halo is a light from below (a cove): faces turned down
// take it, faces turned up do not; with baked occlusion both halos darken in the recesses.
const HALO = [
  'vec3 sbH = sbHalo * exp(-max(vSbWorld.y - sbHaloBase, 0.0) / sbHaloHeight);',
  'vec3 sbH2 = sbHalo2 * exp(-max(sbHalo2Top - vSbWorld.y, 0.0) / sbHalo2Height);',
  '#ifdef SB_SHADE',
  '  vec3 sbN = inverseTransformDirection(normal, viewMatrix);',
  '  sbH *= clamp(0.3 - 1.1 * sbN.y, 0.0, 1.0);',
  '#endif',
  '#ifdef USE_COLOR',
  '  vec3 sbAo = vColor.rgb * vColor.rgb;',
  '  sbH *= sbAo; sbH2 *= sbAo;',
  '#endif',
  'totalEmissiveRadiance += sbH + sbH2;',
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
// A surface's relief as a bent normal: pos is the view-space position, n the normal, h a height in
// metres, face three's faceDirection. Screen-space derivatives (Mikkelsen's bump mapping, as
// three's bumpmap does with a texture), so any procedural height can be used. Shared with the floor.
export const RELIEF = [
  'vec3 sbBump(vec3 pos, vec3 n, float h, float face) {',
  '  vec3 dpx = dFdx(pos); vec3 dpy = dFdy(pos);',
  '  vec3 r1 = cross(dpy, n); vec3 r2 = cross(n, dpx);',
  '  float det = dot(dpx, r1) * face;',
  '  vec3 grad = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2);',
  '  return normalize(abs(det) * n - grad);',
  '}',
].join('\n');
export function stone(css, o = {}) {
  const material = new THREE.MeshStandardMaterial({
    color: color(css),
    roughness: o.rough ?? 0.92,
    metalness: 0,
    envMapIntensity: o.env ?? 1,
    side: o.side ?? THREE.FrontSide,
    vertexColors: !!o.ao,
  });
  const grain = o.grain ?? 0;
  if (!o.joints && !o.halo && !o.halo2 && !o.lift && !grain && !o.footAo) return material;
  // Surfaces with joints or grain also get their finish: roughness that varies with the stone and
  // is matte in the joints, and a fine relief (the pits, the strata, the joints' bevel) bent into
  // the normal from screen derivatives, so light rakes across it. No textures; the relief fades out
  // where a pixel covers more than a few centimetres, so it never shimmers at a distance.
  const finish = !!(o.joints || grain);
  const uniforms = {
    sbHalo: { value: o.halo ? color(o.halo.color, o.halo.strength ?? 1) : new THREE.Color(0, 0, 0) },
    sbHaloHeight: { value: o.halo?.height ?? 1.2 },
    sbHaloBase: { value: o.halo?.base ?? 0 },
    sbHalo2: { value: o.halo2 ? color(o.halo2.color, o.halo2.strength ?? 1) : new THREE.Color(0, 0, 0) },
    sbHalo2Height: { value: o.halo2?.height ?? 1.2 },
    sbHalo2Top: { value: o.halo2?.top ?? 17 },
    sbCourse: { value: o.course ?? 1.6 },
    sbBlock: { value: o.block ?? 3.2 },
    sbJoint: { value: o.jointDepth ?? 0.22 },
    sbGrain: { value: grain },
    sbFoot: { value: o.footAo ?? 1 },
    sbRoughVar: { value: o.roughVar ?? (finish ? 0.22 : 0) },
    sbRelief: { value: o.relief ?? (finish ? 1 : 0) },
    sbLift: { value: o.lift ? color(o.lift.color, o.lift.strength ?? 1) : new THREE.Color(0, 0, 0) },
    sbLiftFrom: { value: new THREE.Vector3(...(o.lift?.from ?? [0, 6, 0])) },
  };
  material.userData.uniforms = uniforms;
  material.defines = { ...(o.shade ? { SB_SHADE: '' } : {}), ...(o.lift ? { SB_LIFT: '' } : {}) };
  material.customProgramCacheKey = () => 'sbstone3-' + (o.joints ?? 'none') + (o.shade ? '-shade' : '') + (o.lift ? '-lift' : '');
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vSbWorld;\nvarying vec3 vSbLocal;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvSbWorld = (modelMatrix * vec4(transformed, 1.0)).xyz;\nvSbLocal = transformed;');
    // Coursed blocks: 'wall' runs the blocks round the drum (arc length on world position); 'plane'
    // lays them along a flat face's own x, for the bays' straight walls. Courses are on world y.
    const along = o.joints === 'plane' ? 'vSbLocal.x' : 'atan(vSbWorld.x, -vSbWorld.z) * length(vSbWorld.xz)';
    const joints = o.joints ? [
      '{',
      '  float ang = ' + along + ';',
      '  float row = floor(vSbWorld.y / sbCourse);',
      '  float jy = abs(fract(vSbWorld.y / sbCourse + 0.5) - 0.5) * sbCourse;',
      '  float jx = abs(fract(ang / sbBlock + 0.5 * mod(row, 2.0) + 0.5) - 0.5) * sbBlock;',
      '  float wy = fwidth(vSbWorld.y) * 1.2 + 0.006;',
      '  float wx = fwidth(ang) * 1.2 + 0.006;',
      '  sbLine = max(1.0 - smoothstep(0.0, wy, jy), 1.0 - smoothstep(0.0, wx, jx));',
      '  sbSlab = fract(sin(dot(vec2(floor(ang / sbBlock + 0.5 * mod(row, 2.0)), row), vec2(12.9898, 78.233))) * 43758.5453);',
      '  diffuseColor.rgb *= (1.0 - sbJoint * sbLine) * (0.94 + 0.12 * sbSlab);',
      '}',
    ].join('\n') : '';
    // Travertine: faint strata (stretched along y) and a finer pitting, both on world position.
    const vein = [
      'sbStrata = sbNoise(vSbWorld * vec3(0.9, 6.5, 0.9)) - 0.5;',
      'sbPits = sbNoise(vSbWorld * vec3(7.0, 19.0, 7.0)) - 0.5;',
      'diffuseColor.rgb *= 1.0 + sbGrain * (sbStrata * 1.1 + sbPits * 0.5);',
      'diffuseColor.rgb *= mix(sbFoot, 1.0, smoothstep(0.0, 1.1, vSbWorld.y));',
    ].join('\n');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vSbWorld;\nvarying vec3 vSbLocal;\nuniform vec3 sbHalo; uniform float sbHaloHeight; uniform float sbHaloBase; uniform vec3 sbHalo2; uniform float sbHalo2Height; uniform float sbHalo2Top; uniform float sbCourse; uniform float sbBlock; uniform float sbJoint; uniform float sbGrain; uniform float sbFoot; uniform float sbRoughVar; uniform float sbRelief; uniform vec3 sbLift; uniform vec3 sbLiftFrom;\n' + STONE_NOISE + '\n' + RELIEF)
      .replace('#include <color_fragment>', '#include <color_fragment>\nfloat sbLine = 0.0; float sbSlab = 0.5; float sbStrata = 0.0; float sbPits = 0.0;\n' + joints + '\n' + vein)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = clamp(roughnessFactor + sbRoughVar * (sbStrata * 0.7 + sbPits * 0.6 + (sbSlab - 0.5) * 0.6) + sbRoughVar * sbLine, 0.12, 1.0);')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nif (sbRelief > 0.0) {\n  float sbFade = 1.0 - smoothstep(0.006, 0.03, length(fwidth(vSbWorld)));\n  normal = sbBump(-vViewPosition, normal, sbRelief * sbFade * (sbPits * 0.003 + sbStrata * 0.002 - sbLine * 0.004), faceDirection);\n}')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + HALO);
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
// the raw file. A plain fetch (mode cors, credentials same-origin) so the head's as=fetch preload
// is reused. Bytes that do not start with gzip's magic are parsed as they are (a server that
// decoded the file on the way). If the gzipped copy fails anywhere (fetch, no DecompressionStream,
// gunzip, parse), the raw public/world/models/<name>.glb is tried once.
//
// loadGlb(path, raw) is the same load for a model outside that list (the village's): its scene
// itself, shared and not to be changed, or null.
const models = {};
const rawModel = (name) => 'world/models/' + name + '.glb';
async function modelBytes(path) {
  const res = await fetch(import.meta.env.BASE_URL + path);
  if (!res.ok) throw new Error('world: ' + path + ' ' + res.status);
  const bytes = await res.arrayBuffer();
  const head = new Uint8Array(bytes, 0, Math.min(2, bytes.byteLength));
  if (head[0] !== 0x1f || head[1] !== 0x8b) return bytes;
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
const modelScene = (name) => loadGlb(__WORLD_MODELS__[name] ?? rawModel(name), rawModel(name));
export function loadGlb(path, raw) {
  return models[raw] ??= import('three/addons/loaders/GLTFLoader.js')
    .then(async ({ GLTFLoader }) => {
      const parse = async (from) => new GLTFLoader().parseAsync(await modelBytes(from), '');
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
