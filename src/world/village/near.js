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
//   near.update(eye)                         once a frame; eye { x, y, z } or null
import { PARTS, villageMaterial } from './material.js';

const FETCH = 16;                                                     // metres off at which it is asked for,
const SHOWN = 9;                                                      // and nearer than which it stands there
const SHADE = 1024;                                                   // a side of the map of its own shadow on itself
const RAD = Math.PI / 180;
const need = (source, find, put) => {
  if (!source.includes(find)) throw new Error('village/near.js: the material no longer has ' + JSON.stringify(find));
  return source.replace(find, () => put);
};

// ---- the file ----

async function opened(path) {
  const res = await fetch(import.meta.env.BASE_URL + path, { priority: 'low' });
  if (!res.ok) throw new Error('near: ' + path + ' ' + res.status);
  let bytes = await res.arrayBuffer();
  const [a, b] = new Uint8Array(bytes, 0, 2);
  if (a === 0x1f && b === 0x8b) bytes = await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const long = new DataView(bytes).getUint32(0, true);
  return { doc: JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 4, long))), data: new Uint8Array(bytes, 4 + long) };
}
// Rows of n numbers, each what it differs by from the last, byte by byte.
function rows(data, at, count, n, wide) {
  const out = wide === 2 ? new Uint16Array(count * n) : new Uint8Array(count * n);
  for (let c = 0; c < n; c += 1) {
    const low = at + c * count;
    const high = low + n * count;
    let v = 0;
    for (let i = 0; i < count; i += 1) out[i * n + c] = v = (v + data[low + i] + (wide === 2 ? data[high + i] << 8 : 0)) & (wide === 2 ? 0xffff : 0xff);
  }
  return out;
}
function leaning(q) {
  const out = new Float32Array((q.length / 2) * 3);
  for (let i = 0; i < q.length / 2; i += 1) {
    let x = (q[i * 2] - 128) / 127;
    let y = (q[i * 2 + 1] - 128) / 127;
    const z = 1 - Math.abs(x) - Math.abs(y);
    if (z < 0) [x, y] = [(1 - Math.abs(y)) * (x < 0 ? -1 : 1), (1 - Math.abs(x)) * (y < 0 ? -1 : 1)];
    const l = Math.hypot(x, y, z) || 1;
    out.set([x / l, y / l, z / l], i * 3);
  }
  return out;
}
// The triangles, told as a walk from one to the next across an open side (pack.py, walked, says the steps), and for each corner the three it is expected from.
function walked(data, { corners, faces, walk, older, olds }) {
  const face = new Uint16Array(faces * 3);
  const around = new Uint16Array(corners * 3);
  const [from, to, behind, before, after, there] = [0, 1, 2, 3, 4, 5].map(() => new Int32Array(faces * 3));      // the sides
  const begins = new Int32Array(corners).fill(-1);                     // the newest side that begins at a corner
  const open = [];
  let [many, made, sides, step, old] = [0, 0, 0, walk, 0];
  const met = (a, b, c) => { around.set([a, b, c], many * 3); many += 1; return many - 1; };
  const side = (u, v, w, p, q) => {
    const k = sides;
    sides += 1;
    [from[k], to[k], behind[k], before[k], after[k], there[k]] = [u, v, w, p, q, 1];
    begins[u] = k;
    if (p >= 0) after[p] = k;
    if (q >= 0) before[q] = k;
    open.push(k);
    return k;
  };
  const back = () => { const b = data[older + old] + (data[older + olds + old] << 8); old += 1; return b; };
  while (made < faces) {
    while (open.length && !there[open[open.length - 1]]) open.pop();
    const s = data[step];
    step += 1;
    if (s === 6) {
      const [a, b, c] = [0, 1, 2].map(() => { const b_ = back(); const last = Math.max(0, many - 1); return b_ ? many - b_ : met(last, last, last); });
      face.set([a, b, c], made * 3);
      made += 1;
      const p = side(a, b, c, -1, -1);
      side(c, a, b, side(b, c, a, p, -1), p);
      continue;
    }
    const h = open.pop();
    if (!s) continue;
    const [u, v, p, q] = [from[h], to[h], before[h], after[h]];
    there[h] = 0;
    const w = s === 1 ? met(u, v, behind[h]) : s === 5 ? many - back() : s === 3 ? to[q] : from[p];
    face.set([v, u, w], made * 3);
    made += 1;
    if (s === 2 || s === 4) there[p] = 0;
    if (s === 3 || s === 4) there[q] = 0;
    if (s === 4) { after[before[p]] = after[q]; before[after[q]] = before[p]; }
    else if (s === 2) side(w, v, u, before[p], q);
    else if (s === 3) side(u, w, v, p, after[q]);
    else {
      const k = s === 5 && begins[w] >= 0 && there[begins[w]] ? begins[w] : -1;      // the rim is pinched in two there
      const last = k < 0 ? 0 : before[k];
      const one = side(u, w, v, p, k < 0 ? q : k);
      side(w, v, u, k < 0 ? one : last, q);
    }
  }
  return { face, around };
}
// Rows of n numbers, each what it differs by from what the corners round it lead one to expect: a + b - c of a place, a's own of anything else.
function grown(data, at, count, n, wide, around, places) {
  const out = wide === 2 ? new Uint16Array(count * n) : new Uint8Array(count * n);
  for (let c = 0; c < n; c += 1) {
    const low = at + c * count;
    for (let i = 0; i < count; i += 1) {
      const z = data[low + i] + (wide === 2 ? data[low + n * count + i] << 8 : 0);
      const [a, b, d] = [around[i * 3], around[i * 3 + 1], around[i * 3 + 2]];
      const was = !i ? 0 : places ? out[a * n + c] + out[b * n + c] - out[d * n + c] : out[a * n + c];
      out[i * n + c] = was + (z & 1 ? -(z + 1) / 2 : z / 2);      // it wraps round at 16 bits, or 8
    }
  }
  return out;
}
const placed = (q, { step, start }) => Float32Array.from(q, (v, i) => v * step + start[i % 3]);

// ---- pictures ----

async function picture({ THREE, renderer }, path, colour) {
  const res = await fetch(import.meta.env.BASE_URL + path, { priority: 'low' });
  const map = new THREE.CanvasTexture(await createImageBitmap(await res.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
  Object.assign(map, { flipY: false, anisotropy: Math.min(8, renderer.capabilities.getMaxAnisotropy()), colorSpace: colour ? THREE.SRGBColorSpace : THREE.NoColorSpace });
  return map;
}
const chance = (seed) => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function tile(THREE, w, h, high, strong) {
  const data = new Uint8Array(w * h * 4);
  const at = (x, y) => high[((y + h) % h) * w + ((x + w) % w)];
  for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) {
    const gx = (at(x + 1, y) - at(x - 1, y)) * strong;
    const gy = (at(x, y + 1) - at(x, y - 1)) * strong;
    const l = Math.hypot(gx, gy, 1);
    data.set([127.5 - 127.5 * (gx / l), 127.5 - 127.5 * (gy / l), Math.min(255, 255 * at(x, y)), 255], (y * w + x) * 4);
  }
  const map = new THREE.DataTexture(data, w, h);
  Object.assign(map, { wrapS: 1000, wrapT: 1000, magFilter: 1006, minFilter: 1008, generateMipmaps: true, anisotropy: 8, needsUpdate: true });      // three's RepeatWrapping, LinearFilter, LinearMipmapLinearFilter
  return map;
}
// A weave: over(i, j), whether the end i lies over the pick j. Threads are round, spun, thick and thin, and each goes under where another goes over.
function weave(THREE, threads, each, over, seed) {
  const size = threads * each;
  const next = chance(seed);
  const waves = () => { const w = [1, 2, 3, 5].map((k) => [k, next() * 6.283, next() / Math.sqrt(k)]); return (t) => w.reduce((s, [k, p, a]) => s + a * Math.sin(6.283 * k * t + p), 0); };
  const make = () => Array.from({ length: threads }, () => ({ fat: 0.86 + 0.22 * next(), off: 0.16 * (next() - 0.5), way: waves(), tone: next(), twist: next() * 6.283 }));
  const [ends, picks] = [make(), make()];
  const high = new Float32Array(size * size);
  const one = (thread, u, v, t, up) => {                             // u: across it from its middle, half a thread is 0.5; v: along it, in threads
    const wide = 0.52 * thread.fat * (1 + 0.10 * thread.way(t));
    const x = (u - thread.off * 0.6 - 0.05 * thread.way(t * 1.0 + 0.37)) / wide;
    if (Math.abs(x) >= 1) return 0;
    const round = Math.sqrt(1 - x * x);
    const fibre = 0.055 * Math.sin((x * 1.6 + v * 1.9) * 6.283 + thread.twist) + 0.03 * Math.sin((x * 3.1 + v * 3.3) * 6.283 + 2 * thread.twist);      // it is spun to one side
    return Math.max(0, 0.18 + 0.44 * up + 0.34 * round + fibre * round + 0.05 * thread.tone);
  };
  for (let y = 0; y < size; y += 1) for (let x = 0; x < size; x += 1) {
    const [u, v] = [(x + 0.5) / each, (y + 0.5) / each];
    const [i, j] = [Math.floor(u), Math.floor(v)];
    let best = 0.05;
    for (const di of [-1, 0, 1]) {
      const n = (i + di + threads) % threads;
      const lift = (jj) => (over(n, (jj + threads) % threads) ? 1 : 0);
      const f = v - j - 0.5; const k = Math.abs(f); const o = lift(f < 0 ? j - 1 : j + 1);
      best = Math.max(best, one(ends[n], u - i - di - 0.5, v, v / threads, lift(j) * (1 - k) + ((lift(j) + o) / 2) * k * 1.0));
      const m = (j + di + threads) % threads;
      const lie = (ii) => (over((ii + threads) % threads, m) ? 0 : 1);
      const g = u - i - 0.5; const q = Math.abs(g); const p = lie(g < 0 ? i - 1 : i + 1);
      best = Math.max(best, one(picks[m], v - j - di - 0.5, u, u / threads, lie(i) * (1 - q) + ((lie(i) + p) / 2) * q * 1.0));
    }
    high[y * size + x] = best;
  }
  return tile(THREE, size, size, high, 2.1);
}
// Loose short fibres on fulled wool, some lying one way and some another: a tile five centimetres wide.
function nap(THREE, seed) {
  const size = 512;
  const next = chance(seed);
  const high = new Float32Array(size * size);
  for (let k = 0; k < 9000; k += 1) {
    let [x, y, way] = [next() * size, next() * size, next() * 6.283];
    const [long, bend, up] = [8 + 26 * next() ** 2, 0.09 * (next() - 0.5), 0.25 + 0.75 * next()];
    for (let t = 0; t < long; t += 0.8) {
      x += 0.8 * Math.cos(way);
      y += 0.8 * Math.sin(way);
      way += bend;
      const [i, j] = [Math.floor(x), Math.floor(y)];
      const tall = up * Math.sin((3.1416 * t) / long);
      for (let q = 0; q < 4; q += 1) {
        const [a, b] = [i + (q & 1), j + (q >> 1)];
        const at = ((b + size * 4) % size) * size + ((a + size * 4) % size);
        high[at] = Math.max(high[at], tall * (1 - Math.abs(x - a)) * (1 - Math.abs(y - b)));
      }
    }
  }
  return tile(THREE, size, size, high.map((v) => 0.12 + 0.88 * v), 1.8);
}
// What is broad in a weave, half a metre of it, drawn once from the weave's own tile so that a spot needs one look and not eight: red, threads spun thicker
// and thinner; green, several together of one fleece; blue, where the fuller has trodden it close; alpha, bars of looser and of closer rows.
function streaks({ THREE, renderer }, fine) {
  const target = new THREE.WebGLRenderTarget(1024, 1024, { depthBuffer: false, generateMipmaps: true, minFilter: 1008, wrapS: 1000, wrapT: 1000, anisotropy: 4 });      // the numbers tile() uses
  const material = new THREE.ShaderMaterial({
    depthTest: false, depthWrite: false, uniforms: { nfFine: { value: fine } }, vertexShader: 'varying vec2 at; void main() { at = uv; gl_Position = vec4(position.xy * 2.0, 0.0, 1.0); }',
    fragmentShader: `uniform sampler2D nfFine; varying vec2 at; float z(vec2 k, float o) { return texture2D(nfFine, at * k + o).z; }
void main() { gl_FragColor = vec4(0.5 * (z(vec2(1.0, 14.0), 0.21) + z(vec2(14.0, 1.0), 0.43)), 0.5 * (z(vec2(1.0, 5.0), 0.57) + z(vec2(5.0, 1.0), 0.11)), smoothstep(0.9, 1.3, z(vec2(1.0), 0.4) + 0.5 * z(vec2(2.0), 0.2)), smoothstep(0.35, 0.75, 0.6 * z(vec2(1.0, 5.0), 0.13) + 0.6 * z(vec2(1.0, 12.0), 0.61))); }`,
  });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), material);
  quad.frustumCulled = false;
  const was = renderer.getRenderTarget();
  renderer.setRenderTarget(target);
  renderer.render(quad, new THREE.OrthographicCamera());
  renderer.setRenderTarget(was);
  quad.geometry.dispose();
  material.dispose();
  return target.texture;
}
// Skin at a hand's breadth: small cells with creases between them, pores in some.
function pores(THREE, seed) {
  const size = 256;
  const many = 34;
  const next = chance(seed);
  const spot = Array.from({ length: many * many }, () => [next(), next(), next()]);
  const high = new Float32Array(size * size);
  for (let y = 0; y < size; y += 1) for (let x = 0; x < size; x += 1) {
    const [u, v] = [(x / size) * many, (y / size) * many];
    let [a, b, who] = [9, 9, 0];
    for (let j = -1; j < 2; j += 1) for (let i = -1; i < 2; i += 1) {
      const [p, q] = [Math.floor(u) + i, Math.floor(v) + j];
      const s = spot[((q + many) % many) * many + ((p + many) % many)];
      const d = Math.hypot(p + s[0] - u, q + s[1] - v);
      if (d < a) [b, a, who] = [a, d, s[2]]; else if (d < b) b = d;
    }
    high[y * size + x] = 0.5 + 0.40 * Math.min(1, (b - a) * 2.4) - (who > 0.72 ? 0.45 * Math.max(0, 1 - a * 3.2) : 0);
  }
  return tile(THREE, size, size, high, 0.9);
}
// Four locks side by side, each of many hairs that run together to a point: red, how light a hair is; green, how much of the spot is hair.
function hairs(THREE, seed) {
  const [w, h] = [256, 256];
  const next = chance(seed);
  const data = new Uint8Array(w * h * 4);
  const [tone, much] = [new Float32Array(w * h).fill(0.45), new Float32Array(w * h)];
  for (let k = 0; k < 4; k += 1) for (let n = 0; n < 38; n += 1) {
    const from = 5 + 54 * ((n + next()) / 38);
    const to = 32 + (from - 32) * (0.45 + 0.50 * next()) + 12 * (next() - 0.5);
    const [long, bow, p, light, fat] = [0.45 + 0.55 * next(), 9 * (next() - 0.5), next() * 6.283, next(), 0.55 + 0.65 * next()];
    for (let y = 0; y < h * long; y += 1) {
      const t = y / h;
      const x = k * 64 + from + (to - from) * t ** 1.25 + bow * Math.sin(3.14 * t) + 1.1 * Math.sin(t * 9 + p);
      const r = fat * (1 - 0.75 * (t / long) ** 3);
      for (let i = Math.floor(x - 2); i <= x + 2; i += 1) {
        const a = Math.min(1, Math.max(0, r + 0.5 - Math.abs(i + 0.5 - x))) * Math.min(1, y / 6 + 0.4);
        if (i < k * 64 + 1 || i >= k * 64 + 63 || a <= 0) continue;
        const at = y * w + i;
        tone[at] += (0.15 + 0.85 * light - tone[at]) * a;
        much[at] = Math.max(much[at], a);
      }
    }
  }
  for (let i = 0; i < w * h; i += 1) data.set([tone[i] * 255, much[i] * 255, 0, 255], i * 4);
  const map = new THREE.DataTexture(data, w, h);
  Object.assign(map, { magFilter: 1006, minFilter: 1008, generateMipmaps: true, anisotropy: 4, needsUpdate: true });
  return map;
}

// ---- the shaders ----

const HEAD = `
attribute vec4 nfWho; attribute vec4 nfMuch; attribute vec2 nfSort; attribute vec2 nfAt;
#ifdef NF_CLOTH
attribute vec3 nfGive; uniform float nfFar;
#endif
varying vec2 vNf; varying vec2 vNfSort; varying vec3 vNfRest;
#ifdef NF_HAIR
attribute vec3 nfWay; varying vec3 vNfWay;
#endif`;
const TURN = `mat4 vlTurn = vlParts[int(nfWho.x + 0.5)] * nfMuch.x + vlParts[int(nfWho.y + 0.5)] * nfMuch.y + vlParts[int(nfWho.z + 0.5)] * nfMuch.z + vlParts[int(nfWho.w + 0.5)] * nfMuch.w;`;
const SHARED = `
varying vec2 vNf; varying vec2 vNfSort; varying vec3 vNfRest;
uniform sampler2D nfColour; uniform sampler2D nfLean; uniform sampler2D nfFine; uniform sampler2D nfTwill; uniform sampler2D nfStreaks; uniform sampler2D nfNap; uniform vec2 nfSheet;
uniform highp sampler2DShadow nfShade; uniform mat4 nfShadeM;
float nfOpen = 1.0; float nfRough = 0.8; float nfDeep = 1.0; float nfSun = 1.0; vec3 nfFineN = vec3(0.0, 0.0, 1.0);
${'' /* his own shadow on himself */}
float nfOwn(vec3 n) {
  vec3 s = (nfShadeM * vec4(vVlPos + n * (0.005 + 0.013 * (1.0 - clamp(dot(n, vlSunDir), 0.0, 1.0))), 1.0)).xyz;
  if (any(lessThan(s, vec3(0.002))) || any(greaterThan(s, vec3(0.998)))) return 1.0;
  float sum = 0.0; float a = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))); vec2 way = vec2(cos(a), sin(a));
  for (int i = 0; i < 12; i++) {
    float r = sqrt((float(i) + 0.5) / 12.0) * 4.6 / ${SHADE}.0; float t = float(i) * 2.39996;
    vec2 d = vec2(cos(t), sin(t)); d = vec2(d.x * way.x - d.y * way.y, d.x * way.y + d.y * way.x) * r;
    sum += texture(nfShade, vec3(s.xy + d, s.z - 0.0012));
  }
  return sum / 12.0;
}
`;
// Along and down a sheet on the surface, as paint.py had them (frames()), from how the places on it change from pixel to pixel.
const LEAN = `
{
  vec3 q0 = dFdx(-vViewPosition); vec3 q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(vNf); vec2 s1 = dFdy(vNf);
  vec3 a = cross(q1, normal); vec3 b = cross(normal, q0);
  vec3 t = a * s0.x + b * s1.x; vec3 d = a * s0.y + b * s1.y;
  float l = max(dot(t, t), dot(d, d)); float k = l == 0.0 ? 0.0 : inversesqrt(l);
  vec2 g = nfFineN.xy;
  normal = normalize(t * (k * g.x) + d * (k * g.y) + normal * sqrt(max(0.05, 1.0 - dot(g, g))));
}`;
const CLOTH = `
{
  vec4 c = texture2D(nfColour, vNf); vec4 l = texture2D(nfLean, vNf); vec2 m = vNf * nfSheet; float kind = floor(vNfSort.x + 0.5);
  vec2 stray = 0.0009 * vec2(sin(m.y * 37.0 + 2.0 * sin(m.x * 11.0)), sin(m.x * 41.0 + 2.0 * sin(m.y * 13.0)));      // no row of a hand loom is straight
  bool wool = kind < 2.5; vec2 mx = dFdx(m); vec2 my = dFdy(m); vec4 broad = texture2D(nfStreaks, m / 0.5);
  vec3 w = kind < 1.5 ? textureGrad(nfFine, (m + stray) / 0.0400, mx / 0.0400, my / 0.0400).xyz : textureGrad(nfTwill, m / 0.0400, mx / 0.0400, my / 0.0400).xyz;
  float px = length(fwidth(m)); float near = 1.0 - smoothstep(0.0006, 0.0030, px);
  nfOpen = wool ? l.b : vNfSort.y; vec2 lean = l.rg * 2.0 - 1.0;
  if (wool) {
    float dyed = kind < 1.5 ? 1.0 - smoothstep(0.020, 0.075, dot(c.rgb, vec3(0.30, 0.55, 0.15))) : 0.0;      // his tunic's stripes: beaten so close that only the one thread is seen
    float slack = kind < 1.5 ? broad.a : 0.0;      // bars of looser and of closer rows
    float row = 6.2832 * (m.y + stray.y) / 0.0015;
    float fulled = kind < 1.5 ? 0.0 : 0.45 + 0.45 * broad.b;      // trodden in the fuller's vat until the weave shows only here and there
    lean += mix((w.xy * 2.0 - 1.0) * (kind < 1.5 ? 0.80 + 0.20 * slack : 0.62 * (1.0 - fulled)), vec2(0.10 * sin(6.2832 * m.x / 0.0021), 0.42 * sin(row)), dyed) * near;
    c.rgb *= mix(1.0, mix(0.50 + 0.98 * smoothstep(0.10 + 0.16 * slack, 0.86, w.z), 0.86 + 0.28 * cos(row), dyed), 0.85 * near);
    if (kind < 1.5) {      // here and there a thread spun double or from a darker fleece, and a burr
      vec2 th = (m + stray) / 0.00125; vec2 nr = floor(th);
      vec2 odd = fract(sin(nr * 12.9898 + 4.1) * 43758.5453); vec2 part = fract(sin(floor(th.yx / 60.0) * 7.31 + nr * 3.7) * 9631.77);
      c.rgb *= 1.0 - near * (1.0 - dyed) * (0.09 * step(0.975, odd.x) * step(0.6, part.x) + 0.11 * step(0.96, odd.y) * step(0.5, part.y) - 0.08 * step(odd.y, 0.05));
      vec2 cell = floor(m / 0.045); vec2 at = (cell + 0.2 + 0.6 * fract(sin(cell.yx * 31.7 + cell * 17.3) * 5123.1)) * 0.045; float burr = (1.0 - smoothstep(0.0006, 0.0021, length((m - at) * vec2(0.6, 1.0)))) * step(0.78, fract(dot(cell, vec2(0.37, 0.71)))) * (1.0 - dyed);
      c.rgb *= 1.0 + 0.10 * burr * near; lean += (m - at) / 0.0021 * burr * near * 0.35;
    }
    if (kind < 1.5) c.rgb *= 1.0 - 0.07 * (slack - 0.5) * (1.0 - dyed);
    float slub = 2.0 * broad.r;      // threads spun thicker and thinner, dyed deeper and paler
    c.rgb *= 1.0 + (kind < 1.5 ? 0.08 : 0.42) * (slub - 1.10);
    float heather = 2.0 * broad.g;      // and several together, of one fleece
    c.rgb *= 1.0 + (kind < 1.5 ? 0.05 : 0.50) * (heather - 1.10);
    if (kind > 1.5) {      // a nap of loose fibres lies over it, combed no way in particular
      vec3 f0 = textureGrad(nfNap, m / 0.05, mx / 0.05, my / 0.05).xyz;
      lean += (f0.xy * 2.0 - 1.0) * 0.60 * near * fulled; c.rgb *= mix(1.0, 0.62 + 0.84 * f0.z, near * fulled);
    }
    nfRough = 0.94;
  } else if (kind < 3.5) { float g = dot(c.rgb, vec3(0.33)); nfRough = clamp(0.70 - 1.0 * g, 0.40, 0.75); lean += (texture2D(nfFine, m / 0.021 + 0.37).xy * 2.0 - 1.0) * 0.10 * near; }
  else if (kind < 4.5) nfRough = 0.34;
  else nfRough = 0.82;
  if (!gl_FrontFacing) { nfOpen = 0.42; lean = -lean; c.rgb *= 0.86; }
  nfFineN.xy = clamp(lean, -0.9, 0.9); diffuseColor.rgb = c.rgb; nfDeep = kind;
}`;
const SKIN = `
{
  vec4 c = texture2D(nfColour, vNf); vec4 l = texture2D(nfLean, vNf); float kind = floor(vNfSort.x + 0.5); nfDeep = kind; nfOpen = vNfSort.y; vec2 lean = l.rg * 2.0 - 1.0;
  vec3 p = vNfRest / 0.022; vec3 n = abs(normalize(vVlNormal)); float px = length(fwidth(vNfRest)); float near = 1.0 - smoothstep(0.0004, 0.0018, px);
  if (kind < 0.5) {
    vec3 f = n.z > max(n.x, n.y) ? texture2D(nfFine, p.xy).xyz : n.x > n.y ? texture2D(nfFine, p.zy).xyz : texture2D(nfFine, p.xz).xyz;
    lean += (f.xy * 2.0 - 1.0) * (0.30 * near); c.rgb *= 1.0 + 0.16 * near * (f.z - 0.72); nfRough = clamp(1.0 - l.b + 0.12 * (0.75 - f.z) * near, 0.34, 0.95);
  } else { nfRough = 0.08; }
  if (!gl_FrontFacing && vNfRest.y > 1.5) { c.rgb = vec3(0.05, 0.018, 0.012); lean *= 0.0; nfOpen = 0.1; nfRough = 0.9; }      // between his lips
  nfFineN.xy = clamp(lean, -0.9, 0.9); diffuseColor.rgb = c.rgb;
}`;
const HAIR = `
{
  float lane = floor(vNfSort.x * 4.0 + 0.01); vec2 at = vec2((lane + 0.02 + 0.96 * vNf.x) / 4.0, vNf.y); vec4 h = texture2D(nfFine, at);
  float wide = length(fwidth(vNf * vec2(64.0, 256.0))); float a = h.g;
  a = smoothstep(0.0, 1.0, (a - 0.42) / max(fwidth(a), 0.0001) + 0.5); a = mix(a, smoothstep(0.16, 0.40, h.g), smoothstep(2.0, 6.0, wide));      // a lock far off keeps its breadth
  if (a < 0.06) discard;
  diffuseColor.a = a; nfOpen = mix(0.20, 1.0, smoothstep(0.0, 0.75, vNf.y)) * mix(1.0, 0.75, fract(vNfSort.x * 7.3)); nfRough = 0.62;
  diffuseColor.rgb = mix(vec3(0.42, 0.355, 0.285), vec3(0.94, 0.84, 0.70), clamp(h.r * 0.95 + 0.25 * (vNfSort.y - 0.5), 0.0, 1.0)) * mix(0.62, 1.0, nfOpen); nfDeep = 7.0;
}`;

function clad(ctx, mode, uniforms, turns, own, sort, first) {
  const { THREE } = ctx;
  const smooth = ctx.renderer.getContextAttributes().antialias;
  const m = villageMaterial(ctx, mode, uniforms, { parts: turns });
  m.name = 'village-near-' + sort;
  m.vertexColors = false;
  
  m.defines = { ...m.defines, ['NF_' + sort.toUpperCase()]: '' };
  if (sort === 'hair' && smooth) m.alphaToCoverage = true;
  const base = m.onBeforeCompile;
  m.customProgramCacheKey = () => 'village-near-2-' + sort + (first ? '-first' : '');
  if (first) m.colorWrite = false;
  m.onBeforeCompile = (shader, renderer) => {
    base(shader, renderer);
    Object.assign(shader.uniforms, own);
    let v = shader.vertexShader;
    v = need(v, 'attribute float vlPart;', HEAD);
    v = need(v, 'mat4 vlTurn = vlParts[int(vlPart + 0.5)];', TURN);
    v = need(v, 'vVl = vlAux;', 'vVl = vec4(200.0, 0.0, 0.0, 255.0); vNf = nfAt; vNfSort = nfSort; vNfRest = position;' + (sort === 'hair' ? '\nvNfWay = mat3(modelMatrix) * mat3(vlTurn) * nfWay;' : ''));
    v = need(v, 'attribute vec4 vlAux;', '');
    if (sort === 'cloth') v = need(v, '#include <begin_vertex>', '#include <begin_vertex>\ntransformed += nfGive * nfFar;');
    shader.vertexShader = 'invariant gl_Position;\n' + v;
    if (first) { shader.fragmentShader = 'void main() {}'; return; }      // how far off he is and no more
    let f = shader.fragmentShader;
    f = need(f, '#include <color_fragment>', '#include <color_fragment>\n' + { cloth: CLOTH, skin: SKIN, hair: HAIR }[sort]);
    f = need(f, 'float vlShade(vec3 n) {', SHARED + (sort === 'hair' ? '\nvarying vec3 vNfWay;' : '') + '\nfloat vlShade(vec3 n) {');
    f = need(f, 'float roughnessFactor = vVl.x / 255.0;', 'float roughnessFactor = nfRough;');
    f = need(f, '#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nif (abs(nfDeep - 4.0) < 0.5) metalnessFactor = 0.75;');
    if (sort !== 'hair') f = need(f, '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + LEAN);
    f = need(f, 'float vlOpen = vVl.w / 255.0;', 'float vlOpen = 0.12 + 0.88 * nfOpen;');
    if (mode === 'day') {
      f = need(f, 'vlSunny = (dot(vVlNormal, vlSunDir) > -0.25 ? vlShade(normalize(vVlNormal)) : 0.0);', 'vec3 nfFace = normalize(vVlNormal) * (gl_FrontFacing ? 1.0 : -1.0); vlSunny = vlShade(nfFace) * smoothstep(-0.20, 0.08, dot(nfFace, vlSunDir));');
      f = need(f, 'directLight.color *= vlSun * (1.16 * vlSunny);', `nfSun = vlSunny * nfOwn(nfFace) * smoothstep(0.02, 0.30, nfOpen + 0.06);
  vec3 nfLight = directLight.color * vlSun * (1.16 * nfSun); directLight.color = nfLight; vlSunny *= mix(0.45, 1.0, nfSun);`);
      f = need(f, '#include <aomap_fragment>', `#include <aomap_fragment>
{
  vec3 to = normalize(cameraPosition - vVlPos); vec3 n = inverseTransformDirection(normal, viewMatrix); float edge = 1.0 - clamp(dot(n, to), 0.0, 1.0);
  #if NUM_DIR_LIGHTS > 0
  vec3 sun_ = directionalLights[0].color * vlSun; float ndl = dot(n, vlSunDir);
  #if defined(NF_SKIN)
  ${'' /* blood under it: light that went in where the sun is comes out a little way round the corner, red */}
  if (nfDeep < 0.5) reflectedLight.directDiffuse += sun_ * nfSun * diffuseColor.rgb * RECIPROCAL_PI * (clamp((ndl + 0.35) / 1.35, 0.0, 1.0) - clamp(ndl, 0.0, 1.0)) * vec3(0.55, 0.17, 0.10);
  #elif defined(NF_CLOTH)
  ${'' /* wool has a down that catches what light there is along its edges */}
  ${'' /* undyed wool in shade is grey: its folds light one another with their own colour, not the sky's */}
  if (nfDeep < 1.5) { vec3 ind = reflectedLight.indirectDiffuse; reflectedLight.indirectDiffuse = mix(vec3(dot(ind, vec3(0.30, 0.55, 0.15))) * mix(vec3(1.10, 1.0, 0.80), vec3(1.05, 1.0, 0.86), nfOpen) * mix(vec3(1.30, 0.94, 0.72), vec3(1.0), smoothstep(0.08, 0.26, diffuseColor.g)), ind, 0.18) * (1.0 + 0.25 * (1.0 - nfOpen)); }
  if (nfDeep > 1.5 && nfDeep < 2.5) { vec3 ind = reflectedLight.indirectDiffuse; float g = dot(ind, vec3(0.45, 0.45, 0.10)); reflectedLight.indirectDiffuse = mix(vec3(g) * vec3(1.25, 0.92, 0.80), ind, 0.62) * 1.12; }      ${'' /* and dyed wool in shade is browner, not redder */}
  if (nfDeep < 2.5) { float down = edge * edge * edge * (nfDeep > 1.5 ? 1.7 : 1.0); reflectedLight.directDiffuse += (sun_ * nfSun * (0.10 + 0.30 * clamp(ndl + 0.4, 0.0, 1.0)) + vlSky * 0.45 * nfOpen * (nfDeep > 1.5 ? vec3(1.1, 0.85, 0.62) : vec3(1.0))) * (diffuseColor.rgb * 0.7 + 0.05) * down; }
  #elif defined(NF_HAIR)
  reflectedLight.indirectDiffuse = mix(vec3(dot(reflectedLight.indirectDiffuse, vec3(0.30, 0.55, 0.15))) * vec3(1.10, 1.0, 0.87), reflectedLight.indirectDiffuse, 0.35) * 1.3;      ${'' /* white hair takes the sky's blue; so many of them together do not */}
  { vec3 w = normalize(vNfWay); vec3 h = normalize(vlSunDir + to); float s = sqrt(max(0.0, 1.0 - pow(dot(w, h), 2.0)));
    reflectedLight.directSpecular *= 0.0; reflectedLight.directDiffuse += sun_ * nfSun * nfOpen * (0.055 * pow(s, 90.0) + diffuseColor.rgb * 0.07 * pow(s, 14.0) + diffuseColor.rgb * 0.10 * max(0.0, -ndl)); }
  #endif
  #endif
  reflectedLight.indirectSpecular *= smoothstep(0.0, 0.8, nfOpen);
}`);
    }
    shader.fragmentShader = f;
  };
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

// Rounded: where a side of a triangle spans a bend it is given a corner in its middle, out where a round through both its ends would have it, so that
// his outline has no corners to be seen against what is behind him. It is worked out here and not sent. Corners at one spot go by one normal, or a seam opened.
const BENDS = 0.00025;      // how far out a middle has to be to be worth a corner, in metres
function rounded(THREE, g) {
  const old = Object.entries(g.attributes);
  const P = g.attributes.position.array;
  const n = P.length / 3;
  const face = g.index.array;
  const spots = new Map();
  const of = new Uint32Array(n);
  for (let i = 0; i < n; i += 1) {
    const key = P[i * 3] + ' ' + P[i * 3 + 1] + ' ' + P[i * 3 + 2];
    if (!spots.has(key)) spots.set(key, spots.size);
    of[i] = spots.get(key);
  }
  // which way each spot looks by the triangles round it; the edge of a lid or a nail, where they look all ways, is left as it is
  const lean = new Float32Array(spots.size * 3);
  const round = new Float32Array(spots.size);
  const [p, q, r] = [0, 1, 2].map(() => new THREE.Vector3());
  for (let t = 0; t < face.length; t += 3) {
    p.fromArray(P, face[t] * 3);
    q.fromArray(P, face[t + 1] * 3).sub(p);
    r.fromArray(P, face[t + 2] * 3).sub(p);
    q.cross(r);
    const much = q.length();
    for (let c = 0; c < 3; c += 1) { const s = of[face[t + c]]; lean[s * 3] += q.x; lean[s * 3 + 1] += q.y; lean[s * 3 + 2] += q.z; round[s] += much; }
  }
  for (let s = 0; s < round.length; s += 1) round[s] = Math.hypot(lean[s * 3], lean[s * 3 + 1], lean[s * 3 + 2]) > 0.80 * round[s] ? 1 : 0;
  // and then the way it was sent with, which is the body's own from before it was thinned
  lean.fill(0);
  for (let i = 0; i < n; i += 1) for (let c = 0; c < 3; c += 1) lean[of[i] * 3 + c] += g.attributes.normal.array[i * 3 + c];
  for (let s = 0; s < lean.length; s += 3) { const l = Math.hypot(lean[s], lean[s + 1], lean[s + 2]) || 1; for (let c = 0; c < 3; c += 1) lean[s + c] /= l; }
  const made = Object.fromEntries(old.map(([name]) => [name, []]));
  const middles = new Map();
  let many = n;
  const middle = (i, j) => {
    const [a, b] = i < j ? [i, j] : [j, i];
    const key = a * n + b;
    if (middles.has(key)) return middles.get(key);
    const e = [0, 1, 2].map((c) => P[b * 3 + c] - P[a * 3 + c]);
    const [u, v] = [of[a] * 3, of[b] * 3];
    const [x, y] = [u, v].map((s) => e[0] * lean[s] + e[1] * lean[s + 1] + e[2] * lean[s + 2]);
    const out = [0, 1, 2].map((c) => (y * lean[v + c] - x * lean[u + c]) / 8);
    const [far, long] = [Math.hypot(...out), Math.hypot(...e)];
    let at = -1;
    if (far > BENDS && round[of[a]] && round[of[b]]) {
      const k = Math.min(1, (0.07 * long) / far);
      at = many;
      many += 1;
      for (const [name, { array, itemSize }] of old) {
        if (name === 'nfWho' || name === 'nfMuch') continue;
        for (let c = 0; c < itemSize; c += 1) made[name].push((array[a * itemSize + c] + array[b * itemSize + c]) / 2 + (name === 'position' ? out[c] * k : 0));
      }
      const t = made.normal.length - 3;
      const l = Math.hypot(made.normal[t], made.normal[t + 1], made.normal[t + 2]) || 1;
      for (let c = 0; c < 3; c += 1) made.normal[t + c] /= l;
      // the four bones that have most of the two of them
      const who = new Map();
      for (const q of [a, b]) for (let c = 0; c < 4; c += 1) { const bone = g.attributes.nfWho.array[q * 4 + c]; who.set(bone, (who.get(bone) ?? 0) + g.attributes.nfMuch.array[q * 4 + c]); }
      const best = [...who].sort((p, q) => q[1] - p[1] || p[0] - q[0]).slice(0, 4);
      const sum = best.reduce((s, [, w]) => s + w, 0);
      for (let c = 0; c < 4; c += 1) { made.nfWho.push(best[c]?.[0] ?? 0); made.nfMuch.push(best[c] ? (best[c][1] / sum) * 255 : 0); }
    }
    middles.set(key, at);
    return at;
  };
  const I = [];
  for (let t = 0; t < face.length; t += 3) {
    let [a, b, c] = face.subarray(t, t + 3);
    let [x, y, z] = [middle(a, b), middle(b, c), middle(c, a)];
    const cuts = (x >= 0) + (y >= 0) + (z >= 0);
    // turned until the sides that are cut come first
    while ((cuts === 1 && x < 0) || (cuts === 2 && z >= 0)) [a, b, c, x, y, z] = [b, c, a, y, z, x];
    if (cuts === 0) I.push(a, b, c);
    else if (cuts === 1) I.push(a, x, c, x, b, c);
    else if (cuts === 2) I.push(x, b, y, a, x, y, a, y, c);
    else I.push(a, x, z, x, b, y, z, y, c, x, y, z);
  }
  const whole = new THREE.BufferGeometry();
  for (const [name, { array, itemSize, normalized }] of old) {
    const all = new array.constructor(many * itemSize);
    all.set(array);
    all.set(made[name], array.length);
    whole.setAttribute(name, new THREE.BufferAttribute(all, itemSize, normalized));
  }
  whole.setIndex(I);
  return whole;
}

// Which way each corner of the cloths looks, from the triangles round its spot. Those that turn more than 60 degrees from its own are left out: that is an edge of leather or bronze.
function facing(P, face) {
  const n = P.length / 3;
  const own = new Float32Array(n * 3);
  for (let t = 0; t < face.length; t += 3) {
    const [a, b, c] = [face[t] * 3, face[t + 1] * 3, face[t + 2] * 3];
    const [ux, uy, uz, vx, vy, vz] = [P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2], P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]];
    const [x, y, z] = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx];
    for (const k of [a, b, c]) { own[k] += x; own[k + 1] += y; own[k + 2] += z; }
  }
  const spots = new Map();
  for (let i = 0; i < n; i += 1) {
    const key = P[i * 3] + ' ' + P[i * 3 + 1] + ' ' + P[i * 3 + 2];
    if (spots.has(key)) spots.get(key).push(i * 3); else spots.set(key, [i * 3]);
  }
  const out = new Float32Array(n * 3);
  const long = (A, i) => Math.hypot(A[i], A[i + 1], A[i + 2]) || 1;
  for (const all of spots.values()) for (const i of all) {
    for (const j of all) {
      const same = own[i] * own[j] + own[i + 1] * own[j + 1] + own[i + 2] * own[j + 2];
      if (i === j || same > 0.5 * long(own, i) * long(own, j)) for (let c = 0; c < 3; c += 1) out[i + c] += own[j + c];
    }
    const l = long(out, i);
    for (let c = 0; c < 3; c += 1) out[i + c] /= l;
  }
  return out;
}

// The cords along the tunic's edges and the mantle's fringe, spun round the lines they were sent as, and put to the cloths they hang from.
function spun(THREE, g, { doc, data }) {
  const L = doc.lines;
  const row = (at, n, wide) => rows(data, at, L.points, n, wide);
  const [P, fat, who, much, sort, give] = [placed(row(L.place, 3, 2), doc), row(L.fat, 1, 1), row(L.who, 4, 1), row(L.much, 4, 1), row(L.sort, 2, 1), row(L.give, 3, 2)];
  const more = { position: [], normal: [], nfAt: [], nfWho: [], nfMuch: [], nfSort: [], nfGive: [] };
  const face = [...g.index.array];
  const first = g.attributes.position.count;
  const [p, way, a, b, ring] = [0, 1, 2, 3, 4].map(() => new THREE.Vector3());
  let at = 0;
  let many = first;
  for (const [points, sides, kind, u0, u1] of L.each) {
    const [v0, dv] = L.across[kind];
    a.set(0.3, 0.9, 0.2);
    for (let i = 0; i < points; i += 1) {
      const k = at + i;
      const [before, after] = [at + Math.max(0, i - 1), at + Math.min(points - 1, i + 1)];
      way.fromArray(P, after * 3).sub(p.fromArray(P, before * 3)).normalize();
      p.fromArray(P, k * 3);
      if (!i) a.cross(way);
      a.addScaledVector(way, -a.dot(way)).normalize();
      b.crossVectors(way, a);
      for (let s = 0; s <= sides; s += 1) {
        const t = (s / sides) * 2 * Math.PI;
        ring.copy(a).multiplyScalar(Math.cos(t)).addScaledVector(b, Math.sin(t));
        more.normal.push(...ring);
        more.position.push(...ring.multiplyScalar(fat[k] * 0.00002).add(p));
        more.nfAt.push((u0 + ((u1 - u0) * i) / (points - 1)) * 65535, (v0 + (dv * s) / sides) * 65535);
        for (let c = 0; c < 4; c += 1) { more.nfWho.push(who[k * 4 + c]); more.nfMuch.push(much[k * 4 + c]); }
        more.nfSort.push(sort[k * 2], sort[k * 2 + 1] / 31);
        for (let c = 0; c < 3; c += 1) more.nfGive.push((give[k * 3 + c] - 32768) * 0.0005);
        const q = many + i * (sides + 1) + s;
        if (i && s) face.push(q - sides - 2, q - sides - 1, q, q - sides - 2, q, q - 1);
      }
    }
    for (const [i, turn] of [[0, 1], [points - 1, 0]]) {               // its two ends are shut
      const q = many + i * (sides + 1);
      for (let s = 2; s < sides; s += 1) face.push(q, q + s - turn, q + s - 1 + turn);
    }
    many += points * (sides + 1);
    at += points;
  }
  const whole = new THREE.BufferGeometry();
  for (const [name, { array, itemSize, normalized }] of Object.entries(g.attributes)) {
    const all = new array.constructor(many * itemSize);
    all.set(array);
    all.set(more[name], array.length);
    whole.setAttribute(name, new THREE.BufferAttribute(all, itemSize, normalized));
  }
  whole.setIndex(face);
  return whole;
}

function shapes(THREE, { doc, data }) {
  const out = {};
  for (const m of doc.meshes) {
    const g = new THREE.BufferGeometry();
    const n = m.corners;
    const { face, around } = walked(data, m);
    g.setAttribute('position', new THREE.BufferAttribute(placed(grown(data, m.place, n, 3, 2, around, true), doc), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(m.lean === undefined ? facing(g.attributes.position.array, face) : leaning(grown(data, m.lean, n, 2, 1, around)), 3));
    g.setAttribute('nfAt', new THREE.BufferAttribute(grown(data, m.spot, n, 2, 2, around, true).map((v) => (v * 65535) / 8191), 2, true));
    g.setAttribute('nfWho', new THREE.BufferAttribute(grown(data, m.who, n, 4, 1, around), 4));
    g.setAttribute('nfMuch', new THREE.BufferAttribute(grown(data, m.much, n, 4, 1, around), 4, true));
    g.setAttribute('nfSort', new THREE.BufferAttribute(Float32Array.from(grown(data, m.sort, n, 2, 1, around), (v, i) => (i % 2 ? v / 31 : v)), 2));
    g.setIndex(new THREE.BufferAttribute(face, 1));
    if (m.gives) {
      const far = new Float32Array(n * 3);
      const which = rows(data, m.which, m.gives, 1, 2);
      rows(data, m.give, m.gives, 3, 2).forEach((v, i) => { far[which[(i / 3) | 0] * 3 + (i % 3)] = (v - 32768) * 0.0005; });
      g.setAttribute('nfGive', new THREE.BufferAttribute(far, 3));
    }
    out[m.name] = m.name === 'skin' ? rounded(THREE, g) : spun(THREE, g, { doc, data });      // thin things with sharp edges, his belt and his hems, are only crumpled by it
  }
  // The locks: each a ribbon along a bow through its three points, a little hollow across, in five rows of three corners.
  const { locks, who } = doc.hair;
  const ends = placed(rows(data, doc.hair.ends, locks, 9, 2), doc);
  const [side, up, sort] = [leaning(rows(data, doc.hair.side, locks, 2, 1)), leaning(rows(data, doc.hair.up, locks, 2, 1)), rows(data, doc.hair.sort, locks, 2, 1)];
  const [R, C] = [5, 3];
  const n = locks * R * C;
  const [P, N, D, A, S] = [3, 3, 3, 2, 2].map((k) => new Float32Array(n * k));
  const I = [];
  const next = chance(99);
  const [p, d, s, u] = [0, 1, 2, 3].map(() => new THREE.Vector3());
  for (let k = 0; k < locks; k += 1) {
    const [a, b, c] = [0, 3, 6].map((o) => new THREE.Vector3().fromArray(ends, k * 9 + o));
    const wide = sort[k * 2] / 10000;
    const [lane, tone] = [Math.floor(next() * 4) / 4 + 0.01, next()];
    s.fromArray(side, k * 3);
    u.fromArray(up, k * 3);
    for (let i = 0; i < R; i += 1) {
      const t = i / (R - 1);
      for (let j = 0; j < C; j += 1) {
        const x = j / (C - 1) - 0.5;
        const at = (k * R + i) * C + j;
        p.copy(a).multiplyScalar((1 - t) ** 2).addScaledVector(b, 2 * t * (1 - t)).addScaledVector(c, t * t);
        d.copy(b).sub(a).multiplyScalar(1 - t).addScaledVector(c, t).addScaledVector(b, -t).normalize();
        p.addScaledVector(s, x * wide * (1 - 0.35 * t)).addScaledVector(u, -Math.abs(x) * wide * 0.45);
        p.toArray(P, at * 3);
        u.clone().addScaledVector(s, x * 0.45).addScaledVector(d, 0.2).normalize().toArray(N, at * 3);
        d.toArray(D, at * 3);
        A.set([x + 0.5, t], at * 2);
        S.set([lane, tone], at * 2);
        if (i && j) I.push(at - C - 1, at - C, at - 1, at - 1, at - C, at);
      }
    }
  }
  const h = new THREE.BufferGeometry();
  for (const [name, array, size] of [['position', P, 3], ['normal', N, 3], ['nfWay', D, 3], ['nfAt', A, 2], ['nfSort', S, 2]]) h.setAttribute(name, new THREE.BufferAttribute(array, size));
  const whole = new Uint8Array(n * 4);
  const much = new Uint8Array(n * 4);
  for (let i = 0; i < n; i += 1) { whole[i * 4] = who; much[i * 4] = 255; }
  h.setAttribute('nfWho', new THREE.BufferAttribute(whole, 4));
  h.setAttribute('nfMuch', new THREE.BufferAttribute(much, 4, true));
  h.setIndex(I);
  out.hair = h;
  return out;
}

export function makeNear(ctx, f, uniforms, name) {
  const { THREE, mode, renderer } = ctx;
  let state = null;
  let coming = null;
  const turns = new Float32Array(PARTS * 16);
  for (let i = 0; i < PARTS; i += 1) turns[i * 16 + 15] = 1;

  async function fetched() {
    const file = (part) => 'world/near/' + name + part;
    const [what, cloth, clothN, skin, skinN] = await Promise.all([opened(file('.near')), picture(ctx, file('-cloth.avif'), true), picture(ctx, file('-cloth-n.avif')), picture(ctx, file('-skin.avif'), true), picture(ctx, file('-skin-n.avif'))]);
    const back = heldBack(THREE, what.doc);
    const geometry = shapes(THREE, what);
    const tabby = weave(THREE, 32, 8, (i, j) => (i + j) % 2 === 0, 5);
    const twill = weave(THREE, 32, 8, (i, j) => (i + j) % 4 < 2, 17);
    const map = new THREE.DepthTexture(SHADE, SHADE, THREE.UnsignedIntType);
    map.compareFunction = 515;
    map.minFilter = map.magFilter = THREE.LinearFilter;
    const target = new THREE.WebGLRenderTarget(SHADE, SHADE, { format: THREE.RedFormat, depthTexture: map });
    const shadeM = { value: new THREE.Matrix4() };
    const broad = streaks(ctx, tabby);
    const fluff = nap(THREE, 23);
    const own = (colour, lean, fine) => ({ nfStreaks: { value: broad }, nfNap: { value: fluff }, nfColour: { value: colour }, nfLean: { value: lean }, nfFine: { value: fine }, nfTwill: { value: twill }, nfSheet: { value: new THREE.Vector2(2.88, 2.78) }, nfShade: { value: map }, nfShadeM: shadeM });
    const group = new THREE.Group();
    const rise = { value: 0 };
    const parts = { cloth: { ...own(cloth, clothN, tabby), nfFar: rise }, skin: own(skin, skinN, pores(THREE, 3)), hair: own(null, null, hairs(THREE, 41)) };
    const depth = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { vlParts: { value: turns } }, vertexShader: `attribute vec4 nfWho; attribute vec4 nfMuch; uniform mat4 vlParts[${PARTS}]; void main() { ${TURN} gl_Position = projectionMatrix * modelViewMatrix * vlTurn * vec4(position, 1.0); }`, fragmentShader: 'void main() { gl_FragColor = vec4(1.0); }' });
    for (const [sort, maps] of Object.entries(parts)) {
      const mesh = new THREE.Mesh(geometry[sort], clad(ctx, mode, uniforms, turns, maps, sort));
      mesh.name = 'near-' + sort;
      mesh.renderOrder = -11;
      mesh.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.95, 0), 1.25);
      group.add(mesh);
    }
    // All of him but his hair is drawn first for its depth alone, so that no fold behind another is worked out only to be covered.
    for (const sort of ['cloth', 'skin']) {
      const mesh = new THREE.Mesh(geometry[sort], clad(ctx, mode, uniforms, turns, parts[sort], sort, true));
      mesh.name = 'near-first-' + sort;
      mesh.renderOrder = -11.5;
      group.add(mesh);
    }
    group.visible = false;
    f.mesh.add(group);
    // the sun's look at him alone
    const camera = new THREE.OrthographicCamera(-0.95, 0.95, 1.05, -1.05, 0.1, 6);
    const cast = new THREE.Scene();
    cast.overrideMaterial = depth;
    const bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
    const mid = new THREE.Vector3();
    const shade = () => {
      mid.setFromMatrixPosition(f.mesh.matrixWorld).add({ x: 0, y: 0.92, z: 0 });
      camera.position.copy(mid).addScaledVector(uniforms.vlSunDir.value, 3);
      camera.lookAt(mid);
      camera.updateMatrixWorld(true);
      shadeM.value.copy(bias).multiply(camera.projectionMatrix).multiply(camera.matrixWorldInverse);
      const was = renderer.getRenderTarget();
      const auto = renderer.autoClear;
      cast.children = [group.children[0], group.children[1]];          // lent, not moved
      cast.matrixWorldAutoUpdate = false;
      renderer.autoClear = true;
      renderer.setRenderTarget(target);
      renderer.render(cast, camera);
      renderer.setRenderTarget(was);
      renderer.autoClear = auto;
      cast.children = [];
    };
    const [m, h] = [new THREE.Matrix4(), new THREE.Matrix4()];
    // How far his right arm has risen toward the other end of what he does, which the tunic follows.
    const arm = what.doc.bones.findIndex(([b]) => b === 'forearm.R');
    const chest = what.doc.bones.findIndex(([b]) => b === 'chest');
    const angle = ([p, q]) => { m.copy(q).invert().multiply(p); const e = m.elements; return Math.acos(Math.min(1, Math.max(-1, (e[0] + e[5] + e[10] - 1) / 2))); };
    const whole = heldBack(THREE, { ...what.doc, pose: { ...what.doc.pose, ...what.doc.act } }).map((b, i) => b.invert().multiply(back[i]));
    const most = angle([whole[arm], whole[chest]]);
    const [a, c] = [new THREE.Matrix4(), new THREE.Matrix4()];
    const follow = () => {
      back.forEach((b, i) => h.multiplyMatrices(m.fromArray(f.turns, i * 16), b).toArray(turns, i * 16));
      rise.value = Math.min(1.1, angle([a.fromArray(turns, arm * 16), c.fromArray(turns, chest * 16)]) / most);
    };
    state = { group, follow, shade };
  }

  return {
    get ready() { return !!state; },
    update(eye) {
      const { x, y, z } = f.mesh.position;
      const far = eye ? Math.hypot(eye.x - x, (eye.y ?? y) - y, eye.z - z) : 99;
      if (far < FETCH) coming ??= fetched().catch((e) => console.warn('world: nobody nearer', e));
      const here = !!state && far < SHOWN;
      f.worn = here;                                                  // the throng leaves him out
      if (!state) return;
      state.group.visible = here;
      if (!here) return;
      state.follow();
      f.mesh.updateWorldMatrix(true, true);
      state.shade();
    },
  };
}
