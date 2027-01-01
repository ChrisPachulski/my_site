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
import { PARTS } from './material.js';
import { FADE, amongFirst, closest, comesAndGoes, costs, fetching, hairShare, risen } from './one.js';
import { gaze } from './reads.js';

const FETCH = 16;                                                     // metres off at which it is asked for,
const FORGET = 28;                                                    // further off than which it is let go again
const SHOWN = 9;                                                      // and nearer than which it stands there
const SHADE = 512;                                                    // a side of the map of its own shadow on itself
const RAD = Math.PI / 180;

// ---- the file ----

async function opened(path, signal) {
  const res = await fetch(import.meta.env.BASE_URL + path, { priority: 'low', signal });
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

async function picture({ THREE, renderer }, path, signal, colour) {
  const res = await fetch(import.meta.env.BASE_URL + path, { priority: 'low', signal });
  if (!res.ok) throw new Error('near: ' + path + ' ' + res.status);
  const map = new THREE.CanvasTexture(await createImageBitmap(await res.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
  Object.assign(map, { flipY: false, anisotropy: Math.min(4, renderer.capabilities.getMaxAnisotropy()), colorSpace: colour ? THREE.SRGBColorSpace : THREE.NoColorSpace });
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
  Object.assign(map, { wrapS: 1000, wrapT: 1000, magFilter: 1006, minFilter: 1008, generateMipmaps: true, anisotropy: 4, needsUpdate: true });      // three's RepeatWrapping, LinearFilter, LinearMipmapLinearFilter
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

// A hair goes with one bone, and with the whole of it.
const HAIR_TURN = 'mat4 vlTurn = vlParts[int(nfWho.x + 0.5)];';
const TURN = `mat4 vlTurn = vlParts[int(nfWho.x + 0.5)] * nfMuch.x + vlParts[int(nfWho.y + 0.5)] * nfMuch.y + vlParts[int(nfWho.z + 0.5)] * nfMuch.z + vlParts[int(nfWho.w + 0.5)] * nfMuch.w;`;
// The town's daylight (material.js), as much of it as falls on somebody who stands in the open: the sun, the sky and the warm paving, the shade of what stands round them, and
// their own. No lamps, no shops, no room. How much of the town's sun a corner has, and how much sunlit ground lies before it, is worked out at the corners.
const LIGHT = `
uniform vec3 nfSunOf; uniform vec3 vlSun; uniform vec3 vlSunDir; uniform vec3 vlSky; uniform vec3 vlEarth; uniform vec3 vlShut;
uniform highp sampler2DShadow nfShade; uniform mat4 nfShadeM;
vec3 nfAir(vec3 n, float open_, float sunny, float ground) {
  float seen = smoothstep(0.05, 0.75, open_);
  vec3 sum = 0.92 * mix(vlEarth, vlSky, 0.5 + 0.5 * n.y) * mix(vlShut, vec3(1.0), smoothstep(0.0, 0.95, open_));
  vec3 back = nfSunOf * vlSun * vec3(0.40, 0.335, 0.255) * ((0.5 - 0.5 * n.y) * (0.26 + 0.90 * ground) * mix(0.42, 1.0, seen));
  back += mix(vlSky, vec3(dot(vlSky, vec3(0.3, 0.6, 0.1))), 0.42) * ((0.62 * max(n.y, 0.0) + 0.11 * (1.0 - abs(n.y))) * mix(0.16, 1.0, seen));
  return sum + back * (1.0 - 0.85 * sunny);
}`;
const CORNERS = `
attribute vec4 nfWho; attribute vec2 nfSort;
#ifndef NF_HAIR
attribute vec4 nfMuch;
#endif
attribute vec2 nfAt; uniform mat4 vlParts[${PARTS}];
#ifdef NF_CLOTH
attribute vec3 nfGive; uniform float nfFar; uniform sampler2D nfColour; varying vec4 vNfDye;
// CLOTH_LIT's numbers for wool in shade were found for undyed wool, the brown of its stripes, and a madder red mantle. How far another dye is from those, and what its own shade is:
vec4 nfDyed(float kind, vec3 c) {
  bool twill = kind > 1.5; vec3 hue = c / max(dot(c, twill ? vec3(0.45, 0.45, 0.10) : vec3(0.30, 0.55, 0.15)), 0.001);
  vec3 off = hue - (twill ? vec3(1.61, 0.53, 0.34) : vec3(1.16, 1.0, 0.68)); float brown = twill ? 0.0 : clamp(dot(off, vec3(1.038, -0.449, -0.351)), 0.0, 1.0);
  return vec4(twill ? mix(vec3(1.0), hue, 0.4) : hue * vec3(0.94, 1.0, 1.20), smoothstep(0.10, 0.17, length(off - brown * vec3(0.74, -0.32, -0.25)) - 0.15 * brown));
}
#endif
varying vec2 vNf;
#ifdef NF_SKIN
varying vec3 vNfFace;
#endif
#ifdef NF_GAZE
uniform vec3 nfEyes[2]; uniform vec3 nfGaze[3]; uniform vec3 nfEyeAt;
// The balls stay as they are, and the lids' shade with them: what goes is where on the sheet's round each corner reads.
vec2 nfSeen(vec3 p) {
  bool left = distance(p, nfEyes[0]) < distance(p, nfEyes[1]); vec3 e = normalize(p - (left ? nfEyes[0] : nfEyes[1])); vec3 d = vec3(dot(e, nfGaze[0]), dot(e, nfGaze[1]), dot(e, nfGaze[2])); vec2 s = vec2(left ? d.x : -d.x, -d.y);
  return nfEyeAt.xy + s / max(length(s), 0.0001) * (nfEyeAt.z * min(1.0, acos(clamp(d.z, -1.0, 1.0)) / 1.8325957));
}
#endif
#ifdef NF_HAIR
attribute vec3 nfWay; attribute float nfFat; attribute float nfStep; uniform vec4 nfSkull; uniform vec3 nfDye[3]; uniform float nfHue; uniform float nfTall; uniform float nfMore; varying vec3 vNfLit;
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
invariant gl_Position; uniform float nfShown;
void main() {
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
  if (nfSort.x > 5.5) vNf = nfSeen(position);
  #endif
  #if !defined(NF_FIRST)
  #ifdef NF_HAIR
  // Behind a ball inside his own head nothing of it is seen, and it is not lit: so far inside that the next spots of the same hair are behind it too. Not while they come or go: then there are holes in the skin.
  vec3 ray = w.xyz - cameraPosition; float off = length(ray); ray /= off; vec3 skull = nfSkull.xyz - cameraPosition; float along = dot(skull, ray); float inside = nfSkull.w - nfStep;
  if (nfShown == 1.0 && inside > 0.0 && off > along + nfStep && along > 0.0 && dot(skull, skull) - along * along < inside * inside) { vNfLit = vec3(0.0); gl_Position = vec4(0.0); return; }
  #endif
  vec3 n = mat3(m) * normal; n /= max(length(n), 0.001);
  #ifndef NF_HAIR
  float ground = nfGround(w.xyz, n); float town = nfTownOn(w.xyz + n * 0.07);
  vNfSort = nfSort; vNfRest = position; vVlPos = w.xyz; vVlNormal = n; vNfTown = vec2(town, ground);
  #ifdef NF_SKIN
  vNfFace = normal;
  #endif
  #ifdef NF_CLOTH
  vNfDye = nfDyed(nfSort.x, textureLod(nfColour, nfAt, 3.0).rgb);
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
  if (!one && level < 0.5) tone = 0.72;
  float open_ = !one ? 0.55 * mix(0.20, 1.0, smoothstep(0.1, 0.9, t)) : of > 2.5 ? 0.9 : mix(0.13, 1.0, smoothstep(0.0, 0.75, t));
  if (level > 0.5) open_ = (level < 1.5 ? 0.22 : level < 2.5 ? 0.58 : 0.95) * (one ? 1.0 : 0.62);      // lies so deep in the hair
  vec3 c = mix(mix(nfDye[0], nfDye[1], min(1.0, tone * 2.0)), nfDye[2], max(0.0, tone * 2.0 - 1.0)) * mix(0.58, 1.0, open_);
  float ndl = dot(n, vlSunDir); float sunny = ndl > -0.20 ? nfTownOn(w.xyz + n * 0.07) * smoothstep(-0.20, 0.08, ndl) : 0.0; float sun = 0.0;      // where no sun comes no shade is looked up
  if (sunny > 0.0) {
  vec3 s = (nfShadeM * vec4(w.xyz + n * (0.005 + 0.013 * (1.0 - clamp(ndl, 0.0, 1.0))), 1.0)).xyz;
  float own = all(greaterThan(s, vec3(0.002))) && all(lessThan(s, vec3(0.998))) ? textureLod(nfShade, vec3(s.xy, s.z - 0.0012), 0.0) : 1.0;
  sun = sunny * own * smoothstep(0.02, 0.30, open_ + 0.06); }
  sunny *= mix(0.45, 1.0, sun) * smoothstep(0.05, 0.50, ndl);
  vec3 ind = nfAir(n, 0.12 + 0.88 * open_, sunny, sunny > 0.97 || n.y > 0.97 ? 0.85 : nfGround(w.xyz, n)) * c * 0.3183;
  ind = mix(vec3(dot(ind, vec3(0.30, 0.55, 0.15))) * vec3(1.12, 1.0, 0.86), ind, nfHue) * 1.38;
  vNfLit = ind;
  if (sun > 0.0) { float g = sqrt(max(0.0, 1.0 - pow(dot(way, normalize(vlSunDir + to)), 2.0))); vNfLit += nfSunOf * vlSun * sun * (c * (0.3183 * 1.16 * max(ndl, 0.0)) + open_ * (one && of > 2.5 ? 0.12 : 1.0) * (0.055 * pow(g, 90.0) + c * (0.07 * pow(g, 14.0) + 0.10 * max(0.0, -ndl)))); }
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
  if (nfShown < 1.0) { vec4 nearer = projectionMatrix * (mv + vec4(0.0, 0.0, 0.10, 0.0)); gl_Position.z = nearer.z / nearer.w * gl_Position.w; }      // while they come or go, before the plain figure in the same place
}`;
// Dot by dot: only the look at how far off they are leaves dots out, and what is drawn after it keeps to its depth.
const DOTS = `
uniform float nfShown;
void main() {
  if (nfShown < 1.0 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) >= nfShown) discard;
  gl_FragColor = vec4(1.0);
}`;
const SHARED = `
varying vec2 vNf; varying vec2 vNfSort; varying vec3 vNfRest; varying vec3 vVlPos; varying vec3 vVlNormal; varying vec2 vNfTown;
float nfGrit(vec2 p) { vec2 i = floor(p); vec2 f = p - i; f *= f * (3.0 - 2.0 * f); vec4 h = fract(sin(vec4(i.x, i.x + 1.0, i.x, i.x + 1.0) * 127.1 + vec4(i.yy, i.yy + 1.0) * 311.7) * 4375.85); return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y); }
uniform float nfLips; uniform sampler2D nfColour; uniform sampler2D nfLean; uniform sampler2D nfFine; uniform sampler2D nfTwill; uniform sampler2D nfStreaks; uniform sampler2D nfNap; uniform vec2 nfSheet;
float nfOpen = 1.0; float nfRough = 0.8; float nfDeep = 1.0; float nfSun = 1.0; float nfOff = 1.0; vec3 nfFineN = vec3(0.0, 0.0, 1.0);
${LIGHT}
${'' /* his own shadow on himself */}
float nfOwn(vec3 n) {
  vec3 s = (nfShadeM * vec4(vVlPos + n * (nfOff * (0.005 + 0.013 * (1.0 - clamp(dot(n, vlSunDir), 0.0, 1.0)))), 1.0)).xyz;
  if (any(lessThan(s, vec3(0.002))) || any(greaterThan(s, vec3(0.998)))) return 1.0;
  // Four looks, sixteen spots weighted as a tent three wide (material.js vlShade()). Five in a round that is turned from pixel to pixel are as soft, but at the edge of the shade lay on his skin as a woven grid.
  vec2 g = s.xy * ${SHADE}.0 - 0.5; vec2 f = fract(g); vec2 base = (floor(g) + 0.5) / ${SHADE}.0; float z = s.z - 0.0012;
  vec2 w0 = 3.0 - 2.0 * f; vec2 w1 = 1.0 + 2.0 * f; vec4 at = vec4(base + ((2.0 - f) / w0 - 1.0) / ${SHADE}.0, base + (f / w1 + 1.0) / ${SHADE}.0);
  return (w0.x * w0.y * textureLod(nfShade, vec3(at.xy, z), 0.0) + w1.x * w0.y * textureLod(nfShade, vec3(at.zy, z), 0.0) + w0.x * w1.y * textureLod(nfShade, vec3(at.xw, z), 0.0) + w1.x * w1.y * textureLod(nfShade, vec3(at.zw, z), 0.0)) / 16.0;
}`;
// Along and down a sheet on the surface, as paint.py had them (frames()), from how the places on it change from pixel to pixel.
const LEAN = `
{
  vec3 q0 = dFdx(vVlPos); vec3 q1 = dFdy(vVlPos); vec2 s0 = dFdx(vNf); vec2 s1 = dFdy(vNf);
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
  float down = m.y - 1.365;
  if (kind < 1.5 && abs(down - 0.055) < 0.065 && m.x < 2.07) {      // a tunic's front and back are painted apart and meet over the shoulders (shape.py, TUNIC_AT): there each goes over into the tone between the two
    vec2 q = vec2(m.x, 1.387) / nfSheet; vec3 mine = textureLod(nfColour, q, 3.0).rgb; q.x = 2.070 / nfSheet.x - q.x;
    c.rgb *= mix(vec3(1.0), sqrt(textureLod(nfColour, q, 3.0).rgb / max(mine, 0.01)), 1.0 - smoothstep(0.02, 0.12, down));
  }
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
  vec4 c = texture2D(nfColour, vNf); vec4 l = texture2D(nfLean, vNf); float kind = floor(vNfSort.x + 0.5); nfDeep = kind; nfOpen = vNfSort.y; vec2 lean = l.rg * 2.0 - 1.0;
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
uniform sampler2D nfFine; uniform float nfShown; varying vec2 vNf; varying vec3 vNfLit;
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
  a *= nfShown;
  if (a < 0.04) discard;
  gl_FragColor = vec4(c, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
// What the light does on cloth and on skin. The surface has been worked out before it: diffuseColor, nfFineN, nfOpen, nfRough, nfDeep.
const LIT = `
  float side = gl_FrontFacing ? 1.0 : -1.0; vec3 face = normalize(vVlNormal) * side; vec3 normal = face;
  ${LEAN}
  vec3 to = normalize(cameraPosition - vVlPos); vec3 light = nfSunOf * vlSun; float ndl = dot(normal, vlSunDir); float edge = 1.0 - clamp(dot(normal, to), 0.0, 1.0);
  float sunny = vNfTown.x * smoothstep(-0.20, 0.08, dot(face, vlSunDir)) ; nfSun = sunny > 0.01 ? sunny * nfOwn(face) * smoothstep(0.02, 0.30, nfOpen + 0.06) : 0.0;
  sunny *= mix(0.45, 1.0, nfSun) * smoothstep(0.05, 0.50, dot(vVlNormal, vlSunDir));
  float metal = abs(nfDeep - 4.0) < 0.5 ? 0.75 : 0.0; vec3 paint = diffuseColor.rgb; diffuseColor.rgb *= 1.0 - metal; vec3 glint = mix(vec3(0.04), paint, metal);
  float open_ = 0.12 + 0.88 * nfOpen;
  vec3 ind = nfAir(normal, open_, sunny, sunny > 0.97 || normal.y > 0.97 ? 0.85 : vNfTown.y) * diffuseColor.rgb * 0.3183;
  vec3 sum = light * (1.16 * nfSun * max(ndl, 0.0)) * diffuseColor.rgb * 0.3183;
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
  if (nfDeep < 1.5) ind = mix(vec3(dot(ind, vec3(0.30, 0.55, 0.15))) * mix(mix(vec3(1.10, 1.0, 0.80), vec3(1.05, 1.0, 0.86), nfOpen) * mix(vec3(1.30, 0.94, 0.72), vec3(1.0), smoothstep(0.08, 0.26, diffuseColor.g)), vNfDye.rgb, vNfDye.a), ind, 0.18) * (1.0 + 0.25 * (1.0 - nfOpen));
  else if (nfDeep < 2.5) ind = mix(vec3(dot(ind, vec3(0.45, 0.45, 0.10))) * mix(vec3(1.25, 0.92, 0.80), vNfDye.rgb, vNfDye.a), ind, 0.62) * 1.12;
  // wool has a down that catches what light there is along its edges
  if (nfDeep < 2.5) sum += (light * nfSun * (0.10 + 0.30 * clamp(ndl + 0.4, 0.0, 1.0)) + vlSky * 0.45 * nfOpen * (nfDeep > 1.5 ? mix(vec3(1.1, 0.85, 0.62), vec3(0.95), vNfDye.a) : vec3(1.0))) * (diffuseColor.rgb * 0.7 + 0.05) * (edge * edge * edge * (nfDeep > 1.5 ? 1.7 : 1.0));`;
const SKIN_LIT = `
  // blood under it: light that went in where the sun is comes out a little way round the corner, red
  if (nfDeep < 0.5) sum += light * nfSun * diffuseColor.rgb * 0.3183 * (clamp((ndl + 0.35) / 1.35, 0.0, 1.0) - clamp(ndl, 0.0, 1.0)) * vec3(0.55, 0.17, 0.10);`;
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

function clad({ THREE }, uniforms, own, sort, first, dots, one) {
  const m = new THREE.ShaderMaterial({
    side: THREE.DoubleSide, uniforms: { ...uniforms, ...own }, defines: { ['NF_' + sort.toUpperCase()]: '', NF_BACK: '0.30', NF_GLINTS: sort === 'cloth' ? '(nfDeep > 2.5)' : 'true', ...(first ? { NF_FIRST: '' } : {}), ...(one ? { NF_ONE: '' } : {}), ...(own.nfGaze && !first ? { NF_GAZE: '' } : {}) }, vertexShader: CORNERS,
    fragmentShader: first ? (dots ? DOTS : 'void main() {}') : sort === 'hair' ? HAIR : SHARED + (sort === 'cloth' ? '\nvarying vec4 vNfDye;' : '\nvarying vec3 vNfFace;') + '\nvoid main() {\n  vec4 diffuseColor = vec4(1.0);\n' + (sort === 'cloth' ? CLOTH : SKIN) + LIT + (sort === 'cloth' ? CLOTH_LIT : SKIN_LIT) + ENDS,
  });
  m.name = 'village-near-' + sort + (first ? '-first' : '');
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
  if (!L) return g;                                                    // no cords and no fringe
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

// The corners laid down as they are asked for, so that the card finds those of one triangle beside each other.
function inOrder(THREE, g) {
  const I = g.index.array;
  const n = g.attributes.position.count;
  const to = new Uint32Array(n).fill(n);
  let many = 0;
  for (let i = 0; i < I.length; i += 1) { if (to[I[i]] === n) { to[I[i]] = many; many += 1; } I[i] = to[I[i]]; }
  for (const [name, { array, itemSize, normalized }] of Object.entries(g.attributes)) {
    const out = new array.constructor(many * itemSize);
    for (let i = 0; i < n; i += 1) if (to[i] < n) for (let c = 0; c < itemSize; c += 1) out[to[i] * itemSize + c] = array[i * itemSize + c];
    g.setAttribute(name, new THREE.BufferAttribute(out, itemSize, normalized));
  }
  return g;
}

// The triangles of a cloth or a skin one beside another (Sander, Nehab and Barczak 2007): a corner that the card has just worked out is not worked out again for the next triangle it is in.
const KEPT = 16;      // corners a card remembers, at the least
function besides(THREE, g) {
  const I = g.index.array;
  const n = g.attributes.position.count;
  const from = new Uint32Array(n + 1);
  for (const i of I) from[i + 1] += 1;
  for (let i = 0; i < n; i += 1) from[i + 1] += from[i];
  const [left, fill] = [Uint32Array.from({ length: n }, (_, i) => from[i + 1] - from[i]), from.slice(0, n)];
  const at = new Uint32Array(I.length);
  for (let k = 0; k < I.length; k += 1) { at[fill[I[k]]] = (k / 3) | 0; fill[I[k]] += 1; }
  const [when, done, out] = [new Int32Array(n).fill(-KEPT - 1), new Uint8Array(I.length / 3), new (n < 65536 ? Uint16Array : Uint32Array)(I.length)];      // half the bytes to fetch where they do
  const back = [];
  let [now, filled, next, one] = [0, 0, 0, 0];
  while (one >= 0) {
    const round = [];
    for (let k = from[one]; k < from[one + 1]; k += 1) {
      const t = at[k];
      if (done[t]) continue;
      done[t] = 1;
      for (let c = 0; c < 3; c += 1) {
        const i = I[t * 3 + c];
        out[filled] = i;
        filled += 1;
        round.push(i);
        back.push(i);
        left[i] -= 1;
        if (now - when[i] > KEPT) { when[i] = now; now += 1; }
      }
    }
    let best = -1;
    one = -1;
    for (const i of round) if (left[i]) { const age = now - when[i]; const worth = age + 2 * left[i] <= KEPT ? age : 0; if (worth > best) [best, one] = [worth, i]; }
    while (one < 0 && back.length) { const i = back.pop(); if (left[i]) one = i; }
    while (one < 0 && next < n) { if (left[next]) one = next; next += 1; }
  }
  g.setIndex(new THREE.BufferAttribute(out, 1));
  return inOrder(THREE, g);
}

// The same triangles for who asks only where they are, the look for depth and the sun's: corners in one place that go with the same bones are one.
function bare(THREE, g) {
  const list = ['position', 'nfWho', 'nfMuch', 'nfGive'].map((name) => g.attributes[name]).filter(Boolean);
  const met = new Map();
  const same = Uint32Array.from({ length: g.attributes.position.count }, (_, i) => {
    let key = '';
    for (const { array, itemSize } of list) for (let c = 0; c < itemSize; c += 1) key += array[i * itemSize + c] + ' ';
    if (!met.has(key)) met.set(key, i);
    return met.get(key);
  });
  const out = new THREE.BufferGeometry();
  for (const [name, a] of Object.entries(g.attributes)) out.setAttribute(name, a);
  out.setIndex(new THREE.BufferAttribute(g.index.array.map((i) => same[i]), 1));
  return out;
}

// How big a ball has room in their head, { at, r }: what is behind it is behind their skin (CORNERS). Held against every triangle of the skin, the mouth's inside and the eyes too.
function skullOf(THREE, { attributes: { position, nfWho, nfMuch }, index }, bone) {
  const P = position.array;
  const [lo, hi, p] = [new THREE.Vector3(9, 9, 9), new THREE.Vector3(-9, -9, -9), new THREE.Vector3()];
  for (let i = 0; i < position.count; i += 1) { let much = 0; for (let c = 0; c < 4; c += 1) if (nfWho.array[i * 4 + c] === bone) much += nfMuch.array[i * 4 + c]; if (much > 250) { p.fromArray(P, i * 3); lo.min(p); hi.max(p); } }
  const best = { at: lo.clone().add(hi).multiplyScalar(0.5), r: 0 };
  if (hi.x < lo.x) return best;
  const near = [];
  for (let t = 0; t < index.count; t += 3) {
    const three = [0, 1, 2].map((c) => index.array[t + c] * 3);
    if (Math.hypot(P[three[0]] - best.at.x, P[three[0] + 1] - best.at.y, P[three[0] + 2] - best.at.z) > 0.25) continue;
    near.push([...three, Math.max(...three.map((a, c) => { const b = three[(c + 1) % 3]; return (P[a] - P[b]) ** 2 + (P[a + 1] - P[b + 1]) ** 2 + (P[a + 2] - P[b + 2]) ** 2; })) / 3]);
  }
  // no spot of a triangle is further from the nearest of its corners than its longest side by the root of three
  const room = ({ x, y, z }) => { let least = 1; for (const [a, b, c, off] of near) for (const k of [a, b, c]) least = Math.min(least, (P[k] - x) ** 2 + (P[k + 1] - y) ** 2 + (P[k + 2] - z) ** 2 - off); return Math.sqrt(Math.max(0, least)); };
  best.r = room(best.at);
  for (let go = 0.02; go > 0.002; go /= 2) for (let more = true; more;) {
    more = false;
    for (const way of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) { p.set(...way).multiplyScalar(go).add(best.at); const r = room(p); if (r > best.r + 1e-4) { best.at.copy(p); best.r = r; more = true; } }
  }
  return best;
}

// What grows round each guide that is sent, by what it is of: flat locks that fill the depth, and single hairs over them: how many, in how many steps, how far round
// the guide (of its width) and how much longer or shorter; how thick in mm; how it waves, of its length; and its tones, 0 dark, 1 white.
const GROWN = [
  { flat: 1, hairs: 9, steps: 3, wide: 1.7, long: [0.55, 1.35], fat: 0.12, wave: 0.075, tone: [0.70, 1.0], odd: 0.07 },      // beard
  { flat: 1, hairs: 11, steps: 3, wide: 1.6, long: [0.60, 1.30], fat: 0.115, wave: 0.060, tone: [0.66, 1.0], odd: 0.07 },      // moustache
  { flat: 1, hairs: 10, steps: 3, wide: 1.7, long: [0.60, 1.40], fat: 0.08, wave: 0.060, tone: [0.72, 1.0], odd: 0.05 },      // round the back
  { flat: 0, hairs: 4, steps: 4, wide: 1.6, long: [0.45, 1.25], fat: 0.10, wave: 0.080, tone: [0.55, 1.0], odd: 0.22 },       // brows
  { flat: 0, hairs: 2, steps: 3, wide: 1.0, long: [0.70, 1.10], fat: 0.07, wave: 0.0, tone: [0.03, 0.22], odd: 0 },           // lashes
  { flat: 0, hairs: 3, steps: 2, wide: 1.6, long: [0.55, 1.15], fat: 0.055, wave: 0.050, tone: [0.18, 0.62], odd: 0.2 },      // arms
];
// Its darkest, its middle and its lightest colour, where a file brings none: white hair with some dark in it, which in shade is grey.
const DYES = [[0.050, 0.034, 0.024], [0.36, 0.30, 0.235], [1.0, 0.93, 0.80]];
function grownHair(THREE, { doc, data }) {
  const { locks, grown: kinds = GROWN } = doc.hair;                    // whose hair is not the old man's brings its own table (near/hair.py)
  const ends = placed(rows(data, doc.hair.ends, locks, 9, 2), doc);
  const [side, up, sort, who] = [leaning(rows(data, doc.hair.side, locks, 2, 1)), leaning(rows(data, doc.hair.up, locks, 2, 1)), rows(data, doc.hair.sort, locks, 2, 1), rows(data, doc.hair.who, locks, 1, 1)];
  // a lock told in several guides: the rest of its second number says how deep in the hair each lies, 1 to 3, for such a one has no root of its own to be dark at; and 32 more, that it is the last of its lock
  const deep = (k) => (sort[k * 2 + 1] >> 3) & 3;
  const last = (k) => sort[k * 2 + 1] > 31;
  const kind = (k) => sort[k * 2 + 1] & 7;
  const thick = (k) => sort[k * 2] > (kind(k) === 2 ? (deep(k) ? 60 : 85) : 55);      // where hair begins it is thin, and only single
  let [corners, many] = [0, 0];
  for (let k = 0; k < locks; k += 1) { const s = kinds[kind(k)]; const flats = thick(k) ? s.flat : 0; corners += flats * 15 + s.hairs * (s.steps + 1) * 2; many += flats * 48 + s.hairs * s.steps * 6; }
  const [P, N, D] = [0, 1, 2].map(() => new Float32Array(corners * 3));
  const [A, S] = [0, 1].map(() => new Float32Array(corners * 2));
  const fat = new Float32Array(corners);
  const whose = new Uint8Array(corners * 4);
  const step = new Float32Array(corners);                              // how far off the next spots of the same hair or lock are, at most
  const [flat, hairs] = [[], []];
  const next = chance(99);
  const some = ([lo, hi]) => lo + (hi - lo) * next();
  const [p, d, s, u, a, b, c, e, f] = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(() => new THREE.Vector3());
  let at = 0;
  const put = (x, t, lane, tone, wide, bone) => {
    p.toArray(P, at * 3);
    d.toArray(D, at * 3);
    A.set([x, t], at * 2);
    S.set([lane, tone], at * 2);
    fat[at] = wide;
    whose[at * 4] = bone;
    at += 1;
  };
  const steps = (from, row) => {
    for (let i = from; i < at; i += 1) for (let j = Math.max(from, i - 2 * row); j < i; j += 1) { const far = Math.hypot(P[i * 3] - P[j * 3], P[i * 3 + 1] - P[j * 3 + 1], P[i * 3 + 2] - P[j * 3 + 2]); step[i] = Math.max(step[i], far); step[j] = Math.max(step[j], far); }
  };
  const bow = (t) => { p.copy(a).multiplyScalar((1 - t) ** 2).addScaledVector(b, 2 * t * (1 - t)).addScaledVector(c, t * t); d.copy(b).sub(a).multiplyScalar(1 - t).addScaledVector(c, t).addScaledVector(b, -t).normalize(); };
  for (let k = 0; k < locks; k += 1) {
    const how = kinds[kind(k)];
    const [level, end] = [deep(k), last(k)];
    const wide = sort[k * 2] / 10000;
    s.fromArray(side, k * 3);
    u.fromArray(up, k * 3);
    const guide = [0, 3, 6].map((o) => new THREE.Vector3().fromArray(ends, k * 9 + o));
    const long = guide[2].distanceTo(guide[0]);
    for (let n = 0; n < (thick(k) ? how.flat : 0); n += 1) {
      const from = at;
      [a, b, c].forEach((v, i) => v.copy(guide[i]).addScaledVector(u, -0.0012 * i));
      const [lane, tone] = [Math.floor(next() * 4) / 4 + 0.01, next()];
      for (let i = 0; i < 5; i += 1) for (let j = 0; j < 3; j += 1) {
        const [t, x] = [i / 4, j / 2 - 0.5];
        bow(t);
        p.addScaledVector(s, x * wide * 1.15).addScaledVector(u, -Math.abs(x) * wide * 0.45);
        e.copy(u).addScaledVector(s, x * 0.45).addScaledVector(d, 0.2).normalize().toArray(N, at * 3);
        if (i && j) flat.push(at - 4, at - 3, at - 1, at - 1, at - 3, at);
        put(x + 0.5, level ? (end ? 0.12 + 0.86 * t : 0.06 + 0.5 * t) : t, lane, tone + 2 * level, 0, who[k]);
      }
      steps(from, 3);
    }
    for (let n = 0; n < how.hairs; n += 1) {
      const [x, y, more] = [(next() - 0.5) * wide * how.wide, (next() - 0.5) * wide * 0.7, some(how.long)];
      const stray = (next() < 0.12 ? 0.55 : 0.16) * (how.stray ?? 1);                       // one in eight goes its own way
      a.copy(guide[0]);
      d.copy(guide[1]).sub(guide[0]).normalize();
      a.addScaledVector(s, x).addScaledVector(d, y);
      e.set(next() - 0.5, next() - 0.5, next() - 0.5).multiplyScalar(long * stray);
      f.set(next() - 0.5, next() - 0.5, next() - 0.5).multiplyScalar(long * stray * 1.6);
      if (e.dot(u) < 0) e.addScaledVector(u, -e.dot(u));
      if (f.dot(u) < 0) f.addScaledVector(u, -f.dot(u));
      b.copy(guide[1]).sub(guide[0]).multiplyScalar(more).addScaledVector(s, level ? 0 : -x * 0.25).add(e).add(a);
      c.copy(guide[2]).sub(guide[0]).multiplyScalar(more).addScaledVector(s, level && !end ? -x * 0.08 : -x * 0.65).add(f).add(a);
      const [turn, over] = [next() * 6.283, 3 + 5 * next()];
      const tone = next() < how.odd ? 0.10 + 0.4 * next() : some(how.tone);
      const mine = [];
      const from = at;
      for (let i = 0; i <= how.steps; i += 1) {
        const t = i / how.steps;
        bow(t);
        p.addScaledVector(s, Math.sin(turn + over * t) * how.wave * long * t).addScaledVector(u, Math.cos(turn * 1.7 + over * t) * how.wave * 0.7 * long * t);
        for (const j of [0, 1]) {
          e.copy(u).addScaledVector(s, 0.5 * Math.sin(turn)).normalize().toArray(N, at * 3);
          if (i && j) mine.push(at - 3, at - 2, at - 1, at - 1, at - 2, at);
          put(j, level ? (end ? 0.3 + 0.7 * t : 0.15 + 0.3 * t) : t, 2 + kind(k), tone + 2 * level, how.fat / 1000, who[k]);
        }
      }
      steps(from, 2);
      hairs.push(mine);
    }
  }
  // the single hairs in no order, so that the first half of them is a thinner beard and not half a one
  for (let i = hairs.length - 1; i > 0; i -= 1) { const j = Math.floor(next() * (i + 1)); [hairs[i], hairs[j]] = [hairs[j], hairs[i]]; }
  const face = new Uint32Array(many);
  face.set(flat);
  let filled = flat.length;
  for (const h of hairs) { face.set(h, filled); filled += h.length; }
  const h = new THREE.BufferGeometry();
  for (const [name, array, size] of [['position', P, 3], ['normal', N, 3], ['nfWay', D, 3], ['nfAt', A, 2], ['nfSort', S, 2], ['nfFat', fat, 1], ['nfStep', step, 1]]) h.setAttribute(name, new THREE.BufferAttribute(array, size));
  h.setAttribute('nfWho', new THREE.BufferAttribute(whose, 4));
  h.setIndex(new THREE.BufferAttribute(face, 1));
  inOrder(THREE, h);
  h.addGroup(0, flat.length, 0);
  h.addGroup(flat.length, many - flat.length, 1);
  h.userData = { flat: flat.length, all: many };
  return h;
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
    out[m.name] = besides(THREE, m.name === 'skin' ? rounded(THREE, g) : spun(THREE, g, { doc, data }));      // thin things with sharp edges, his belt and his hems, are only crumpled by it
  }
  out.hair = grownHair(THREE, { doc, data });
  return out;
}

const place = closest();
const first = amongFirst(3);

// What all of them use and none has for their own: the weaves, the wool's nap, the pores, the hairs, and, as only one is drawn at a time, the map of their own shadow.
let kit = null;
function shared(ctx) {
  if (kit?.renderer === ctx.renderer) return kit;
  const { THREE, renderer } = ctx;
  // maps for their shadow on themselves: for two, and for a third who comes while one of them goes
  const looks = [0, 1, 2].map(() => {
    const map = new THREE.DepthTexture(SHADE, SHADE, THREE.UnsignedIntType);
    map.compareFunction = 515;
    map.minFilter = map.magFilter = THREE.LinearFilter;
    return { map, target: new THREE.WebGLRenderTarget(SHADE, SHADE, { format: THREE.RedFormat, depthTexture: map }), of: null };
  });
  const tabby = weave(THREE, 32, 8, (i, j) => (i + j) % 2 === 0, 5);
  kit = {
    renderer, looks, tabby, twill: weave(THREE, 32, 8, (i, j) => (i + j) % 4 < 2, 17), broad: streaks(ctx, tabby), fluff: nap(THREE, 23), pores: pores(THREE, 3), hairs: hairs(THREE, 41),
  };
  return kit;
}

export function makeNear(ctx, f, uniforms, name, wake = () => {}) {
  const { THREE, renderer } = ctx;
  let state = null;
  const shown = { value: 0 };
  const fade = comesAndGoes();
  const turns = new Float32Array(PARTS * 16);
  for (let i = 0; i < PARTS; i += 1) turns[i * 16 + 15] = 1;

  async function fetched(signal) {
    const file = (part) => 'world/near/' + name + part;
    const [what, cloth, clothN, skin, skinN] = await Promise.all([opened(file('.near'), signal), picture(ctx, file('-cloth.avif'), signal, true), picture(ctx, file('-cloth-n.avif'), signal), picture(ctx, file('-skin.avif'), signal, true), picture(ctx, file('-skin-n.avif'), signal)]);
    const back = heldBack(THREE, what.doc);
    const geometry = shapes(THREE, what);
    await new Promise((done) => { setTimeout(done); });              // a frame in between: all of it at once would be a hitch
    const skull = skullOf(THREE, geometry.skin, what.doc.bones.findIndex(([b]) => b === 'head'));
    const depths = { cloth: bare(THREE, geometry.cloth), skin: bare(THREE, geometry.skin) };
    const { looks, tabby, twill, broad, fluff, pores: pore, hairs: strands } = shared(ctx);
    const shadeM = { value: new THREE.Matrix4() };
    const look = { value: looks[0].map };
    const own = (colour, lean, fine) => ({ nfStreaks: { value: broad }, nfNap: { value: fluff }, nfColour: { value: colour }, nfLean: { value: lean }, nfFine: { value: fine }, nfTwill: { value: twill }, nfSheet: { value: new THREE.Vector2(2.88, 2.78) }, nfShade: look, nfShadeM: shadeM });
    // the town's sun is a lamp of the scene's: its colour is asked for each time, for it goes over into the evening's
    let sun = null;
    ctx.scene.traverse((o) => { if (o.isDirectionalLight) sun ??= o; });
    const light = { ...uniforms, vlParts: { value: turns }, nfSunOf: { value: new THREE.Color() }, nfShown: shown, nfLips: { value: Math.min(1.5, 0.84 * topOf(geometry.skin)) } };
    const group = new THREE.Group();
    const rise = { value: 0 };
    const [tall, more] = [{ value: 1000 }, { value: 1 }];               // pixels the picture is high; and how much thicker each hair is where fewer are drawn
    const size = new THREE.Vector2();
    const head = what.doc.bones.findIndex(([b]) => b === 'head');
    const [ball, heart] = [{ value: new THREE.Vector4() }, new THREE.Vector3()];
    // the eyes of who reads (skin.py, "reads"): mid, their two middles; frame, which way is left, up and ahead of them; at, where the sheet has the eye
    const book = what.doc.eyes;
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
    const parts = { cloth: { ...own(cloth, clothN, tabby), nfFar: rise }, skin: { ...own(skin, skinN, pore), ...eyed }, hair: { ...own(null, null, strands), nfTall: tall, nfMore: more, nfSkull: ball, nfDye: { value: (what.doc.hair.dye ?? DYES).map((v) => new THREE.Vector3(...v)) }, nfHue: { value: what.doc.hair.dye ? 0.45 : 0.18 } } };
    const depth = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { vlParts: { value: turns } }, vertexShader: `attribute vec4 nfWho; attribute vec4 nfMuch; uniform mat4 vlParts[${PARTS}]; void main() { ${TURN} gl_Position = projectionMatrix * modelViewMatrix * vlTurn * vec4(position, 1.0); }`, fragmentShader: 'void main() { gl_FragColor = vec4(1.0); }' });
    for (const [sort, maps] of Object.entries(parts)) {
      const material = clad(ctx, light, maps, sort, false, false, sort === 'hair');      // the single hairs; the flat locks have a shader of their own
      // the flat locks keep no depth: a hair behind their thin ends is still to be seen
      const mesh = new THREE.Mesh(geometry[sort], sort === 'hair' ? [Object.assign(clad(ctx, light, maps, sort), { depthWrite: false }), material] : material);
      mesh.name = 'near-' + sort;
      mesh.renderOrder = -11;
      mesh.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.95, 0), 1.25);
      group.add(mesh);
    }
    // All of him but his hair is drawn first for its depth alone, so that no fold behind another is worked out only to be covered.
    for (const sort of ['cloth', 'skin']) {
      const [whole, dotted] = [false, true].map((dots) => clad(ctx, light, parts[sort], sort, true, dots));
      const mesh = new THREE.Mesh(depths[sort], whole);
      mesh.geometry.boundingSphere = geometry[sort].boundingSphere;      // out of the view together, or the one would be drawn and the other not
      Object.assign(mesh.userData, { whole, dotted });                // a shader that can leave dots out costs 0.08 ms more, so it is there only while they come or go
      mesh.name = 'near-first-' + sort;
      mesh.renderOrder = -11.5;
      group.add(mesh);
    }
    group.visible = false;
    // the sun's look at him alone
    const camera = new THREE.OrthographicCamera(-0.95, 0.95, 1.05, -1.05, 0.1, 6);
    const cast = new THREE.Scene();
    cast.overrideMaterial = depth;
    const bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
    const mid = new THREE.Vector3();
    // whichever map nobody who is still seen has; if there is none, that of whoever is most nearly gone
    const mine = () => {
      const one = looks.find((l) => l.of === me) ?? looks.find((l) => !l.of || l.of.shown.value === 0) ?? looks.reduce((a, b) => (a.of.shown.value < b.of.shown.value ? a : b));
      one.of = me;
      look.value = one.map;
      return one.target;
    };
    const shade = () => {
      heart.copy(skull.at).applyMatrix4(m.fromArray(turns, head * 16)).applyMatrix4(f.mesh.matrixWorld);
      ball.value.set(heart.x, heart.y, heart.z, skull.r - 0.004);      // less the breadth of a hair: from nine metres it is drawn three millimetres wide
      mid.setFromMatrixPosition(f.mesh.matrixWorld).add({ x: 0, y: 0.92, z: 0 });
      camera.position.copy(mid).addScaledVector(uniforms.vlSunDir.value, 3);
      camera.lookAt(mid);
      camera.updateMatrixWorld(true);
      shadeM.value.copy(bias).multiply(camera.projectionMatrix).multiply(camera.matrixWorldInverse);
      light.nfSunOf.value.copy(sun.color).multiplyScalar(sun.intensity);
      const was = renderer.getRenderTarget();
      const auto = renderer.autoClear;
      cast.children = [group.children[3], group.children[4]];          // lent, not moved
      cast.matrixWorldAutoUpdate = false;
      renderer.autoClear = true;
      renderer.setRenderTarget(mine());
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
      rise.value = risen(angle([a.fromArray(turns, arm * 16), c.fromArray(turns, chest * 16)]), most);
    };
    const thinned = (far) => {
      const part = hairShare(far);
      const { flat, all } = geometry.hair.userData;
      geometry.hair.setDrawRange(0, flat + Math.floor(((all - flat) * part) / 36) * 36);
      more.value = part ** -0.6;
      tall.value = renderer.getDrawingBufferSize(size).y;
    };
    const free = () => {
      f.mesh.remove(group);
      for (const mesh of group.children) { mesh.geometry.dispose(); for (const one of [mesh.material, ...Object.values(mesh.userData)].flat()) one.dispose?.(); }
      for (const one of [cloth, clothN, skin, depth, skinN]) one.dispose();
    };
    return { group, follow, reads, shade, thinned, free, cost: what.doc.cost };
  }

  const me = { shown, wake, cut() { fade.drop(); shown.value = 0; f.worn = false; if (state) state.group.visible = false; wake(); } };
  const walk = { far: null, at: 0, speed: 0 };                         // how fast the visitor comes nearer, metres a second: somebody is as dear as they will be once another has faded
  const load = fetching(fetched, { done: (they) => { state = they; f.mesh.add(they.group); wake(); }, spare: (they) => they.free(), warn: (e) => console.warn('world: nobody nearer', e), wake });
  const forgotten = () => {
    load.drop();
    fade.drop();
    shown.value = 0;
    f.worn = false;
    state?.free();
    state = null;
  };
  // How far from the middle of the view they are, and how wide that is, level with the ground: { off, half } in radians. The breadth of a body is taken off: close by they fill the view though its middle is past them.
  const inView = (camera) => {
    if (!camera) return { off: 0, half: Math.PI };
    const { elements: e } = camera.matrixWorld;
    const [x, z] = [f.mesh.position.x - e[12], f.mesh.position.z - e[14]];
    const turn = Math.abs(Math.atan2(-e[8] * z + e[10] * x, -e[8] * x - e[10] * z));
    return { off: Math.max(0, turn - Math.atan2(0.3, Math.hypot(x, z))), half: Math.atan(1 / camera.projectionMatrix.elements[0]) };
  };

  return {
    get ready() { return !!state; },
    // eye { x, y, z } or null; camera: what the visitor sees with
    update(eye, camera) {
      const { x, y, z } = f.mesh.position;
      const far = eye ? Math.hypot(eye.x - x, Math.max(0, Math.abs((eye.y ?? y) - y) - 1.8), eye.z - z) : 99;      // along the ground: height counts from a wall down
      if (first.asks(me, far < FETCH ? far : Infinity)) load.ask();
      if (far > FORGET) forgotten();                                  // the files are still in the browser's own store
      const at = performance.now() / 1000;
      if (walk.far !== null && at > walk.at) walk.speed += (Math.min(3, Math.max(0, (walk.far - far) / (at - walk.at))) - walk.speed) * (1 - Math.exp((walk.at - at) / 0.1));
      Object.assign(walk, { far, at });
      const here = place.asks(me, state && far < SHOWN ? { ...inView(camera), far, cost: costs(state.cost, far - walk.speed * 2 * FADE), real: costs(state.cost, far) } : null, at, shown.value);
      if (!state) return;
      shown.value = fade.show(here, at);
      if (fade.busy) wake();
      f.worn = shown.value === 1;                                     // only then the throng leaves the plain figure out: until then it stands behind
      state.group.visible = shown.value > 0;
      for (const mesh of state.group.children) if (mesh.userData.dotted) mesh.material = shown.value < 1 ? mesh.userData.dotted : mesh.userData.whole;
      if (!shown.value) return;
      state.follow();
      state.reads?.(at);
      state.thinned(far);
      f.mesh.updateWorldMatrix(true, true);
      state.shade();
    },
    // The town they stood in is put away: their places go to whoever stands in the next one, or nobody there would ever be drawn close again.
    dispose() {
      first.asks(me, Infinity);
      place.asks(me, null, 0);
      for (const look of shared(ctx).looks) if (look.of === me) look.of = null;
      forgotten();
    },
  };
}
