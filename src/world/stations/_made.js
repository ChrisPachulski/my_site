// The furniture's material and what the stations share to use it: one program and one material a register for every
// modelled thing (world-models/), whatever it is made of.
//
//   prop(ctx, name, glow)     a model's parts by name, painted, each in a group of its own; null when it does not load
//   made(ctx)                 a promise of the register's material, for geometry built here and given its finish by dress()
//   dress(THREE, geo, kind, axis)  a code-built geometry's finish: KIND, and which way its grain runs (0 x, 1 y, 2 z)
//   blocks(ctx, kind, list)   plain boxes [w, h, d, x, y, z] in one mesh: what stands in for a model that does not load
//   merged(THREE, parts)      [{ geo, m }] as one geometry; pieces(object) gives a model's
//   inked(ctx, face, ground, w, h, y)  by day, a face's words as ink on a marble field
//   contact(ctx, parent, at)  the shade under what stands on the floor, or behind what hangs on a wall
//
// A corner carries what the shader needs (kit.py): how open the spot is, how much of a rubbed edge, the grain's way and
// the piece's own number, its finish. The rest is worked out from the spot's place on the thing, in metres, and three
// small tiling maps (made.webp: oak grain, marble veins, cast metal; world-models/materials/made_maps.py), no UVs.
// carved: a gilt moulding whose ornament the shader cuts (moulded, below).
export const KIND = { stone: 0, marble: 1, dark: 2, oak: 3, bronze: 4, brass: 5, leather: 6, paper: 7, cloth: 8, walnut: 9, carved: 10 };

const TONES = {
  day: (p) => [p.stone.trim, '#e4dac8', 'oklch(0.40 0.030 50)', 'oklch(0.52 0.056 68)', 'oklch(0.56 0.066 80)', 'oklch(0.76 0.092 86)', 'oklch(0.35 0.070 32)', '#e6dabb', 'oklch(0.42 0.15 300)', 'oklch(0.41 0.046 61)', 'oklch(0.72 0.098 82)'],
  night: (p) => [p.stone.trim, 'oklch(0.46 0.016 285)', 'oklch(0.24 0.015 285)', 'oklch(0.355 0.052 72)', 'oklch(0.50 0.050 72)', 'oklch(0.62 0.085 80)', 'oklch(0.27 0.045 12)', 'oklch(0.27 0.018 285)', 'oklch(0.42 0.16 300)', 'oklch(0.32 0.046 62)', 'oklch(0.56 0.070 78)'],
};

// ---- the maps ----

const SIDE = 512;
let strip = null;
// The three grey maps side by side in one picture's red, green and blue; null when they do not load (a flat finish).
const maps = () => (strip ??= fetch(new URL('./made.webp', import.meta.url))
  .then((r) => (r.ok ? r.blob() : Promise.reject(new Error('made.webp ' + r.status))))
  .then((b) => createImageBitmap(b))
  .then((img) => {
    const c = document.createElement('canvas');
    c.width = SIDE;
    c.height = 3 * SIDE;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(img, 0, 0);
    const from = g.getImageData(0, 0, SIDE, 3 * SIDE).data;
    const out = new ImageData(SIDE, SIDE);
    const n = SIDE * SIDE * 4;
    for (let i = 0; i < n; i += 4) {
      for (let k = 0; k < 3; k += 1) out.data[i + k] = from[i + k * n];
      out.data[i + 3] = 255;
    }
    return out;
  })
  .catch(() => null));

// ---- the material ----

const HEAD = `#include <common>
varying vec3 vMdP; varying vec3 vMdN; varying float vMdY;
uniform sampler2D mdMap; uniform vec3 mdTone[11]; uniform vec3 mdHalo; uniform float mdShine;
vec2 mdRise = vec2(0.0); float mdRough = 0.8; float mdMetal = 0.0; float mdOpen = 1.0; float mdWood = 0.0;
${'' /* A gilt moulding's carving at p, repeats along it and 0 to 1 across: beads and reels, or water leaves with a dart between. How high, 0 to 1. */}
float mdCut(vec2 p, bool beads) {
  float a = abs(fract(p.x) - 0.5) * 2.0; float b = p.y - 0.5;
  if (beads) return max(sqrt(max(0.0, 1.0 - a * a / 0.50 - b * b / 0.24)), 0.55 * smoothstep(0.80, 0.86, a) * sqrt(max(0.0, 1.0 - b * b / 0.14)));
  float w = 0.88 * sqrt(max(0.0, 1.0 - p.y * p.y)); float q = a / max(w, 0.01);
  float leaf = smoothstep(1.0, 0.72, q) * (0.55 + 0.45 * abs(q - 0.12)) * (0.7 + 0.3 * smoothstep(0.0, 0.10, a)) * (0.75 + 0.25 * cos(26.0 * (p.y + 0.35 * q)));
  return max(leaf, 0.75 * smoothstep(0.80, 0.95, a) * smoothstep(0.35, 0.75, p.y));
}`;
const SURFACE = `
{
  int kind = int(vColor.a * 15.94);
  float pack = floor(vColor.b * 255.0 + 0.5); float axis = floor(pack / 80.0); float seed = pack / 80.0 - axis;
  float open = vColor.r; float arris = vColor.g;
  vec3 dx = dFdx(vMdP); vec3 dy = dFdy(vMdP); vec3 n = abs(vMdN);
  float px = length(dx) + length(dy);
  // The spot on the face it is on, x along the grain.
  int side = n.x > n.y ? (n.x > n.z ? 0 : 2) : (n.y > n.z ? 1 : 2);
  #define MD_FACE(v) (side == 0 ? (v).zy : side == 1 ? (v).xz : (v).xy)
  vec2 way = MD_FACE(vec3(axis < 0.5, axis > 0.5 && axis < 1.5, axis > 1.5));
  vec2 u = MD_FACE(vMdP); vec2 ux = MD_FACE(dx); vec2 uy = MD_FACE(dy);
  if (way.y > 0.5) { u = u.yx; ux = ux.yx; uy = uy.yx; }
  bool wood = kind == 3 || kind == 9; bool cut = kind == 10; bool metal = kind == 4 || kind == 5 || cut; bool veined = kind == 1 || kind == 2;
  bool end = wood && way.x + way.y < 0.5;
  vec3 which = wood ? vec3(1.0, 0.0, 0.0) : veined ? vec3(0.0, 1.0, 0.0) : vec3(0.0, 0.0, 1.0);
  float tile = 1.0 / (wood ? 0.24 : veined ? 1.55 : 0.30);
  u = u * tile + seed * vec2(7.3, 3.9); ux *= tile; uy *= tile;
  if (wood && !end) { u.x *= 0.42; ux.x *= 0.42; uy.x *= 0.42; }        // the figure drawn out along the board
  float h = dot(textureGrad(mdMap, u, ux, uy).rgb, which) - 0.5;
  float fine = dot(textureGrad(mdMap, u * 2.7 + 0.31, ux * 2.7, uy * 2.7).rgb, which) - 0.5;
  float wide = textureGrad(mdMap, u * 0.19 + 0.63, ux * 0.19, uy * 0.19).b - 0.5;
  float near = 1.0 - smoothstep(0.002, 0.010, px);
  if (near > 0.0) mdRise = near * vec2(dot(textureGrad(mdMap, u + ux, ux, uy).rgb, which) - 0.5 - h, dot(textureGrad(mdMap, u + uy, ux, uy).rgb, which) - 0.5 - h) * (wood ? 0.0003 : metal ? 0.0004 : veined ? 0.0 : 0.0005);
  if (cut) {
    vec3 along = vec3(axis < 0.5, axis > 0.5 && axis < 1.5, axis > 1.5); bool beads = seed < 0.5; float pitch = (beads ? 0.017 : 0.030) * (1.0 + (seed - (beads ? 0.0 : 0.5)) * 2.1);
    vec2 p = vec2(dot(vMdP, along) / pitch, arris); vec2 px2 = vec2(dot(dx, along) / pitch, dFdx(arris)); vec2 py2 = vec2(dot(dy, along) / pitch, dFdy(arris));
    float far = smoothstep(0.25, 0.7, length(vec2(px2.x, py2.x)));
    float high = mdCut(p, beads);
    mdRise = (1.0 - far) * (beads ? 0.004 : 0.0035) * (vec2(mdCut(p + px2, beads), mdCut(p + py2, beads)) - high);
    open *= mix(0.52 + 0.48 * high, 0.75, far); arris = mix(0.9 * high * high, 0.35, far); seed = 0.4;
  }
  float worn = clamp(arris * (0.75 + 2.2 * h + 1.6 * wide), 0.0, 1.0);
  float dirt = smoothstep(0.12, 0.90, 1.15 * (1.0 - open) - (veined ? 0.0 : 0.4) * h - 0.4 * wide + 0.16 * exp(-vMdY * 14.0));
  vec3 tone = mdTone[kind]; vec3 c = tone;
  if (wood) {
    mdWood = 1.0;
    float g = h + 0.4 * fine;
    if (end) {
      // Sawn across: the years about a heart outside the piece, a pale ring and a dark line each, and checks that run out from it.
      vec2 q = MD_FACE(vMdP) - vec2(0.05 * seed - 0.02, -0.045 - 0.04 * seed); float r = length(q) + 0.0035 * h;
      float year = fract(r / 0.0046); float seen = 1.0 - smoothstep(0.0010, 0.0035, px);
      float ring = smoothstep(0.35, 0.92, year) * smoothstep(1.0, 0.94, year);
      float check = smoothstep(0.06, 0.0, abs(fract(atan(q.y, q.x) * 5.0 + 3.0 * seed + 0.4 * wide) - 0.5)) * smoothstep(0.0, 0.25, h + 0.3 * wide);
      c *= (0.60 + 0.20 * seed + 0.3 * h) * mix(vec3(0.80), mix(vec3(1.18, 1.12, 1.0), vec3(0.52, 0.45, 0.38), ring), seen) * (1.0 - 0.7 * check * seen);
      g = -0.2;
    } else {
      // A board's own colour, its figure, and its pores: short dark strokes along it.
      float pore = smoothstep(0.10, 0.34, -fine - 0.3 * h);
      c *= (0.80 + 0.36 * seed) * (1.0 + 0.62 * g + 0.30 * wide) * mix(vec3(0.80, 0.74, 0.67), vec3(1.08, 1.05, 1.0), smoothstep(-0.26, 0.20, g)) * (1.0 - 0.35 * pore * near);
    }
    c = mix(c, tone * vec3(1.95, 1.80, 1.58), 0.62 * worn);
    mdRough = 0.52 - 0.35 * g - 0.14 * worn + 0.25 * dirt;
  } else if (metal) {
    bool gilt = kind == 5 || cut;
    float old = smoothstep(0.30, 1.05, (gilt ? 0.06 : 0.36) + 1.4 * (1.0 - open) + (gilt ? 0.45 : 1.0) * h + (gilt ? 0.6 : 1.1) * wide - 0.75 * arris);
    if (cut) old *= 0.45;
    c = mix(tone * (1.0 + 0.45 * h), mix(tone * vec3(0.50, 0.42, 0.34), vec3(0.13, 0.19, 0.15) * (0.3 + 2.0 * tone.g) + 0.30 * tone * tone, smoothstep(0.0, 0.18, wide + 0.4 * h)), old);
    c = mix(c, min(tone * 1.6, vec3(0.95)), 0.75 * worn * (1.0 - 0.6 * old));
    mdMetal = mdShine * (1.0 - 0.75 * old);
    mdRough = mix(gilt ? 0.33 : 0.40, 0.74, old) + 0.25 * h - 0.06 * worn;
  } else if (veined) {
    // Two families of long lines a hand or two apart, bent by the map far blurred so none closes on itself, each wide
    // here and a hair there, over soft clouds. A face of nothing but arris (inked) has them faint: words are read on it.
    float bend = textureLod(mdMap, u * 0.31 + 0.17, 4.0).b - 0.5; float bow = textureLod(mdMap, u * 1.3 + 0.6, 3.0).b - 0.5;
    vec2 s = vec2(dot(u, vec2(-0.42, 0.91)) * 3.1 + 5.0 * bend + 0.8 * bow, dot(u, vec2(0.28, 0.96)) * 5.3 - 4.0 * bend + 1.3 * bow) + 0.05 * h;
    float girth = smoothstep(-0.12, 0.20, wide + 1.5 * bow);
    vec2 girths = vec2(mix(0.006, 0.060, girth * girth), 0.012) + px * tile * vec2(3.1, 5.3);
    vec2 lines = 1.0 - smoothstep(vec2(0.15), vec2(1.0), abs(fract(s) - 0.5) / girths);
    float vein = max(lines.x * (0.35 + 0.65 * girth), 0.55 * lines.y * smoothstep(0.02, 0.16, wide - bow));
    vein *= 1.0 - 0.6 * step(0.98, arris);
    float cloud = 0.35 * h + 1.0 * wide;
    c *= 1.0 + (kind == 1 ? 0.42 : 0.30) * cloud;
    c = mix(c, kind == 1 ? tone * vec3(0.44, 0.41, 0.42) : tone * 2.2 + 0.03, (kind == 1 ? 0.78 : 0.30) * vein);
    c = mix(c, tone * (kind == 1 ? 1.08 : 1.7), 0.35 * worn);
    mdRough = (kind == 1 ? 0.26 : 0.40) + 0.12 * vein + 0.25 * worn + 0.35 * dirt;
  } else if (kind == 6) {
    c *= (1.0 + 0.9 * h + 0.6 * fine + 0.4 * wide);
    c = mix(c, tone * 2.1, 0.5 * worn);
    mdRough = 0.52 + 0.4 * h;
  } else if (kind == 7) {
    float leaf = abs(fract(vMdP.y / 0.0021 + 0.9 * h + 0.6 * wide) - 0.5) * 2.0;
    c *= 1.0 - 0.38 * smoothstep(0.35, 0.95, leaf) * (1.0 - smoothstep(0.0008, 0.0030, px)) + 0.5 * wide;
    mdRough = 0.95;
  } else {
    c *= 1.0 + 0.55 * h + 0.3 * fine + 0.45 * wide;
    c = mix(c, tone * 1.08, 0.4 * worn);
    mdRough = 0.86 + 0.3 * h;
  }
  c *= mix(vec3(1.0), kind == 1 || kind == 0 ? vec3(0.56, 0.47, 0.36) : vec3(0.42, 0.37, 0.33), (metal ? 0.40 : veined ? 0.62 : 0.72) * dirt);
  mdOpen = open;
  diffuseColor.rgb = max(c, 0.0) * mix(1.0, open, veined ? 0.85 : 0.5);
}`;
const need = (source, find, put) => {
  if (!source.includes(find)) throw new Error('stations/_made.js: three no longer has ' + JSON.stringify(find));
  return source.replace(find, () => put);
};

function skin(ctx, px) {
  const { THREE, rig, palette: p, mode } = ctx;
  const map = rig.canvasTex(SIDE, SIDE, (g) => {
    if (px) { g.putImageData(px, 0, 0); return; }
    g.fillStyle = '#808080';
    g.fillRect(0, 0, SIDE, SIDE);
  });
  map.colorSpace = '';
  map.wrapS = map.wrapT = 1000;                                        // three's RepeatWrapping
  const uniforms = {
    mdMap: { value: map },
    mdShine: { value: mode === 'day' ? 1 : 0.62 },                      // by night there is little round it to mirror: less of a mirror, more of its own colour
    mdTone: { value: TONES[mode](p).map((css) => rig.color(css)) },
    mdHalo: { value: rig.color(p.role.violet, p.light.halo * 1.5) },    // the slot's light on what stands near the floor, as rig.stone's halo
  };
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, vertexColors: true, envMapIntensity: mode === 'day' ? 1.25 : 1.6 });
  m.name = 'made';
  m.userData.made = uniforms;                                          // where the engine finds the map to free
  m.customProgramCacheKey = () => 'made-4';
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader = need(need(shader.vertexShader, '#include <common>', '#include <common>\nvarying vec3 vMdP; varying vec3 vMdN; varying float vMdY;'), '#include <project_vertex>', `#include <project_vertex>
vMdP = transformed * vec3(length(modelMatrix[0].xyz), length(modelMatrix[1].xyz), length(modelMatrix[2].xyz));
vMdN = normal; vMdY = max((modelMatrix * vec4(transformed, 1.0)).y, 0.0);`);
    let f = need(shader.fragmentShader, '#include <common>', HEAD);
    f = need(f, '#include <color_fragment>', SURFACE);
    f = need(f, '#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(mdRough, 0.16, 1.0);');
    f = need(f, '#include <metalnessmap_fragment>', 'float metalnessFactor = mdMetal;');
    f = need(f, '#include <normal_fragment_maps>', `{
  vec3 r1 = cross(dFdy(-vViewPosition), normal); vec3 r2 = cross(normal, dFdx(-vViewPosition));
  float det = dot(dFdx(-vViewPosition), r1) * faceDirection;
  normal = normalize(abs(det) * normal - sign(det) * (mdRise.x * r1 + mdRise.y * r2));
}`);
    f = need(f, '#include <emissivemap_fragment>', 'totalEmissiveRadiance += mdHalo * mix(vec3(0.12 + 1.6 * dot(diffuseColor.rgb, vec3(0.3, 0.6, 0.1))), 0.03 + 2.2 * diffuseColor.rgb, mdWood) * exp(-vMdY / 0.45) * mdOpen * mdOpen * (1.0 - 0.7 * mdMetal);');
    // By night a lamp close by would bleach gilt and brass white: its glint is held to their own colour.
    f = need(f, '#include <lights_fragment_end>', '#include <lights_fragment_end>\n{ vec3 s = reflectedLight.directSpecular; reflectedLight.directSpecular = s / (1.0 + max(s.r, max(s.g, s.b)) * mdMetal / (mdShine < 0.9 ? 0.60 : 4.0)); if (mdShine < 0.9) reflectedLight.directDiffuse *= 1.0 - 0.9 * mdMetal; }');
    f = need(f, '#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= mdOpen; reflectedLight.indirectSpecular *= mdOpen * mdOpen;');
    shader.fragmentShader = f;
  };
  return m;
}

const skins = new WeakMap();                                           // by the register being built
export function made(ctx) {
  if (!skins.has(ctx.landings)) skins.set(ctx.landings, maps().then((px) => skin(ctx, px)));
  return skins.get(ctx.landings);
}

// ---- models ----

// A geometry kept as its half, or its quarter, made whole: a copy the other side of nought on each axis folded.
function unfold(geo, axes) {
  for (const axis of axes) {
    const k = 'xyz'.indexOf(axis);
    const { position, normal, color } = geo.attributes;
    const n = position.count;
    const twice = (a, turn) => {
      const from = a.data?.array ?? a.array;
      const to = new from.constructor(from.length * 2);
      to.set(from);
      to.set(from, from.length);
      if (turn) for (let i = from.length + k; i < to.length; i += 4) to[i] = turn(to[i]);
      return a.data ? new a.constructor(new a.data.constructor(to, 4), 3, 0, true) : new a.constructor(to, a.itemSize, a.normalized);
    };
    const { array } = geo.index;
    const index = new Uint32Array(array.length * 2);
    index.set(array);
    for (let i = 0; i < array.length; i += 3) index.set([array[i] + n, array[i + 2] + n, array[i + 1] + n], array.length + i);
    geo.setIndex(new geo.index.constructor(index, 1));
    geo.setAttribute('position', twice(position, (v) => -v));
    if (normal) geo.setAttribute('normal', twice(normal, (v) => -v));
    if (color) geo.setAttribute('color', twice(color));
  }
  geo.computeBoundingBox();
  geo.computeBoundingSphere();
}

export async function prop(ctx, name, glow = 1) {
  const [scene, material] = await Promise.all([ctx.rig.loadModel(name), made(ctx)]);
  if (!scene) return null;
  const lines = {};
  const parts = {};
  for (const node of [...scene.children]) {
    const [part, axes = ''] = node.name.split('_');
    node.traverse((o) => {
      if (!o.isMesh) return;
      const { index, userData } = o.geometry;
      if (!userData.counted) {                                          // the file keeps each index as how far it is under the next new one (kit.py)
        let high = 0;
        for (let i = 0; i < index.count; i += 1) {
          const code = index.array[i];
          index.array[i] = high - code;
          if (!code) high += 1;
        }
        unfold(o.geometry, axes);
        userData.counted = true;
      }
      const line = String(o.userData.paint).split('lit-')[1];
      o.material = line ? (lines[line] ??= ctx.rig.lit(ctx.palette.role[line], glow)) : material;
      o.receiveShadow = !line;
    });
    parts[part] = new ctx.THREE.Group().add(node);
  }
  return parts;
}

// ---- built here ----

// What is behind times what is drawn: three's CustomBlending, ZeroFactor, SrcColorFactor, ZeroFactor and OneFactor by
// number, which rig's THREE does not carry.
const DARKEN = { blending: 5, blendSrc: 200, blendDst: 202, blendSrcAlpha: 200, blendDstAlpha: 201 };

// Words drawn on a flat ground, by day, made ink on the marble itself: the face only darkens what is behind it, by its
// own colour over its ground's, and behind it goes a marble field w by h, its rim in the shade of the frame round it.
export async function inked(ctx, face, ground, w, h, y = 0) {
  if (ctx.mode !== 'day') return;
  const { THREE, rig } = ctx;
  const g = rig.color(ground);
  const old = face.material;
  face.material = new THREE.MeshBasicMaterial({ map: old.map, color: new THREE.Color(1 / g.r, 1 / g.g, 1 / g.b), transparent: true, depthWrite: false, toneMapped: false, fog: false, ...DARKEN });
  old.dispose();
  const geo = dress(THREE, new THREE.PlaneGeometry(w, h, 3, 3), 'marble', 0, 1);
  const line = (k, full) => [-full / 2, 0.035 - full / 2, full / 2 - 0.035, full / 2][k];
  for (let i = 0; i < 16; i += 1) {
    const [col, row] = [i % 4, i >> 2];
    geo.attributes.position.setXY(i, line(col, w), -line(row, h));
    if (!(col % 3 && row % 3)) geo.attributes.color.setX(i, 0.5);
  }
  const field = new THREE.Mesh(geo, await made(ctx));
  field.receiveShadow = true;
  field.position.set(0, y, -0.0012);
  face.add(field);
}

// A length of moulding for dress()'s 'carved' finish: band says for each corner how far across it lies, 0 to 1; bold (1 to 2): how much
// larger than drawn the moulding is, and its repeats with it.
export function moulded(THREE, geo, axis, beads, bold, band) {
  dress(THREE, geo, 'carved', axis);
  const { color } = geo.attributes;
  for (let i = 0; i < color.count; i += 1) { color.setY(i, band[i]); color.setZ(i, (axis * 80 + (beads ? 0 : 40) + Math.round((bold - 1) * 38)) / 255); }
  return geo;
}

let count = 0;
export function dress(THREE, geo, kind, axis = 0, edge = 0) {
  count = (count + 37) % 80;
  const n = geo.attributes.position.count;
  const c = new Uint8Array(n * 4);
  for (let i = 0; i < n; i += 1) c.set([250, edge * 250, axis * 80 + count, KIND[kind] * 16 + 8], i * 4);
  geo.setAttribute('color', new THREE.BufferAttribute(c, 4, true));
  return geo;
}

export async function blocks(ctx, kind, list) {
  const { THREE } = ctx;
  const parts = list.map(([w, h, d, x = 0, y = 0, z = 0]) => ({ geo: dress(THREE, new THREE.BoxGeometry(w, h, d).translate(x, y + h / 2, z), kind, w > d ? 0 : 2) }));
  return new THREE.Mesh(merged(THREE, parts), await made(ctx));
}

// Every mesh under an object as merged() takes them, placed where they stand under it and moved by m.
export function pieces(object, m = null) {
  const out = [];
  object.updateMatrixWorld(true);
  const back = object.matrixWorld.clone().invert();
  object.traverse((o) => {
    if (!o.isMesh) return;
    const at = back.clone().multiply(o.matrixWorld);
    out.push({ geo: o.geometry, m: m ? at.premultiply(m) : at });
  });
  return out;
}

const SIZES = { position: 3, normal: 3, uv: 2, color: 4 };
export function merged(THREE, parts) {
  const n = parts.reduce((s, { geo }) => s + (geo.index ?? geo.attributes.position).count, 0);
  const out = new THREE.BufferGeometry();
  const v = new THREE.Vector3();
  for (const [key, size] of Object.entries(SIZES)) {
    if (!parts.some(({ geo }) => geo.attributes[key])) continue;
    const a = new THREE.BufferAttribute(key === 'color' ? new Uint8Array(n * size) : new Float32Array(n * size), size, key === 'color');
    let to = 0;
    for (const { geo, m } of parts) {
      if (key === 'normal' && !geo.attributes.normal) geo.computeVertexNormals();
      const from = geo.attributes[key];
      const last = (geo.index ?? geo.attributes.position).count;
      for (let i = 0; i < last; i += 1, to += 1) {
        const at = geo.index ? geo.index.getX(i) : i;
        if (!from) continue;
        if (size === 3) {
          v.fromBufferAttribute(from, at);
          if (m) v[key === 'normal' ? 'transformDirection' : 'applyMatrix4'](m);
          a.setXYZ(to, v.x, v.y, v.z);
        } else for (let k = 0; k < size; k += 1) a.setComponent(to, k, from.getComponent(at, k));
      }
    }
    out.setAttribute(key, a);
  }
  return out;
}

// The shade where a thing meets what it stands on: tight at the line itself and wide round it, one small soft picture for all of at,
// footprints [x, z, w, d] in metres (a fifth true for a round one, a sixth how much of a shade, 1 unless given). o.y: the floor. o.wall: the wall's z instead, at then [x, y, w, h].
export function contact(ctx, parent, at, o = {}) {
  const { THREE, rig, mode } = ctx;
  const out = o.out ?? 0.34;
  const [x0, x1] = [Math.min(...at.map((b) => b[0] - b[2] / 2)) - out, Math.max(...at.map((b) => b[0] + b[2] / 2)) + out];
  const [z0, z1] = [Math.min(...at.map((b) => b[1] - b[3] / 2)) - out, Math.max(...at.map((b) => b[1] + b[3] / 2)) + out];
  const px = 160 / Math.max(x1 - x0, z1 - z0);
  const flip = o.wall !== undefined;                                    // a wall's picture is read from its top
  const map = rig.canvasTex(Math.ceil((x1 - x0) * px), Math.ceil((z1 - z0) * px), (g) => {
    for (const [sigma, strength, grow] of o.soft ? [[out * 0.36, 0.9, 0]] : [[out * 0.30, 0.55, 0.03], [out * 0.10, 0.72, 0.016], [out * 0.035, 0.85, 0.005]]) {   // soft: under a thing that hangs clear
      rig.blurred(g, sigma * px, (b) => {
        for (const [x, z, w, d, round, share = 1] of at) {
          b.fillStyle = 'rgba(0,0,0,' + strength * share + ')';
          const [cx, cz, rw, rd] = [(x - x0) * px, (flip ? z1 - z : z - z0) * px, (w / 2 + grow) * px, (d / 2 + grow) * px];
          b.beginPath();
          if (round) b.ellipse(cx, cz, rw, rd, 0, 0, Math.PI * 2);
          else b.rect(cx - rw, cz - rd, 2 * rw, 2 * rd);
          b.fill();
        }
      });
    }
  }, { mips: false });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), new THREE.MeshBasicMaterial({ map, color: rig.color(mode === 'day' ? '#2a1d0e' : '#000000'), transparent: true, opacity: (o.k ?? 1) * (mode === 'day' ? 0.80 : 0.92), depthWrite: false }));
  mesh.name = 'contact';
  if (flip) mesh.position.set((x0 + x1) / 2, (z0 + z1) / 2, o.wall);
  else {
    mesh.rotation.x = -Math.PI / 2;
    mesh.position.set((x0 + x1) / 2, o.y ?? 0.0035, (z0 + z1) / 2);
  }
  parent.add(mesh);
  return mesh;
}
