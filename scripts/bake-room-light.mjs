// The room's soft light, worked out once from the room itself and shipped as three small pictures (src/world/light.js reads
// them): opens the running dev server, stands the built room in a grid of 8 cm cells and walks rays through it on the GPU.
//
//   node scripts/bake-room-light.mjs [--url http://localhost:5191/] [--out src/world] [--raw dir] [--check]
//
// --check bakes nothing: it stands the room in the same cells and compares what fills them with what the last bake saw
// (shade.fit.json, written beside the pictures), and exits 1 when the room has moved under its light.
//
//   shade.webp          two grey atlases, one over the other: how much of the room's broad light reaches each spot of the ring
//                       the wall, the bays and the gallery stand in, and how much of the oculus it sees
//   bounce-day.webp     what the sun's disc on the floor and the picture lamps throw back at it (square roots, over PEAK)
//   bounce-night.webp   the same of the lit bays, the windows and the lamps after hours
//
// Run it again when a wall, a cornice, the gallery or a station's large pieces move. Mouldings under 8 cm are not in it.
import { chromium } from '@playwright/test';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
const args = process.argv.slice(2);
const flag = (n, or = null) => { const i = args.indexOf('--' + n); return i < 0 ? or : args[i + 1]; };
const url = flag('url', 'http://localhost:5191/');
const check = args.includes('--check');
const out = path.resolve(flag('out', 'src/world'));
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader'];

function bake() {
  const log = [];
  // ---- the ring's grid: light.js reads it back with the same sums ----
  const BIG = [512, 64, 28];
  const SMALL = [512, 40, 24];
  const HIGH = 10.4;
  const rOf = (w) => (w < 0.25 ? 10.4 + w * 7.2 : w < 0.625 ? 12.2 + (w - 0.25) / 0.375 : 13.2 + ((w - 0.625) / 0.375) * 3.4);
  // ---- the room as cells ----
  const CELL = 0.08;
  const N = [420, 132, 420];
  const HALF = (N[0] * CELL) / 2;
  const cells = new Uint8Array(N[0] * N[1] * N[2]);
  const plainCells = new Uint8Array(cells.length);                    // without the gallery's brackets and rail: under so wide a light each threw a blot on the wall
  let small = false;
  const scene = window.__scenes.filter((s) => s.getObjectByName('shell')).at(-1);
  scene.updateMatrixWorld(true);
  const card = scene.getObjectByName('card-stand');
  const skip = new Set();
  card?.traverse((o) => skip.add(o));
  let tris = 0;
  const M = scene.matrixWorld.clone();
  const mark = (x, y, z) => {
    const i = Math.floor((x + HALF) / CELL); const j = Math.floor(y / CELL); const k = Math.floor((z + HALF) / CELL);
    if (i >= 0 && j >= 0 && k >= 0 && i < N[0] && j < N[1] && k < N[2]) { cells[(k * N[1] + j) * N[0] + i] = 255; if (!small) plainCells[(k * N[1] + j) * N[0] + i] = 255; }
  };
  for (const root of scene.children) {
    if (root.name !== 'shell' && !root.name.startsWith('station-')) continue;
    root.traverse((o) => {
      if (!o.isMesh || skip.has(o)) return;
      const m = o.material;
      if (o.userData.shade || o.userData.floor || m.transparent || m.isMeshBasicMaterial || m.isShaderMaterial) return;
      small = (o.parent?.name === 'gallery' && o.name !== 'slab') || o.parent?.name === 'rail' || (o.parent?.name === 'order' && !!o.userData.hung);
      const p = o.geometry.getAttribute('position');
      const ix = o.geometry.index;
      const n = ix ? ix.count : p.count;
      for (let c = 0; c < (o.isInstancedMesh ? o.count : 1); c += 1) {
        M.copy(o.matrixWorld);
        if (o.isInstancedMesh) { const im = M.clone(); o.getMatrixAt(c, im); M.multiply(im); }
        const e = M.elements;
        const at = (i) => { const v = ix ? ix.getX(i) : i; const x = p.getX(v); const y = p.getY(v); const z = p.getZ(v); return [e[0] * x + e[4] * y + e[8] * z + e[12], e[1] * x + e[5] * y + e[9] * z + e[13], e[2] * x + e[6] * y + e[10] * z + e[14]]; };
        for (let i = 0; i < n; i += 3) {
          const [a, b, d] = [at(i), at(i + 1), at(i + 2)];
          if (Math.min(a[1], b[1], d[1]) > 10.6) continue;
          tris += 1;
          const l1 = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]); const l2 = Math.hypot(d[0] - a[0], d[1] - a[1], d[2] - a[2]); const l3 = Math.hypot(b[0] - d[0], b[1] - d[1], b[2] - d[2]);
          const s = Math.max(1, Math.ceil(Math.max(l1, l2, l3) / (CELL * 0.45)));
          for (let u = 0; u <= s; u += 1) for (let v = 0; v <= s - u; v += 1) { const f = u / s; const g = v / s; mark(a[0] + (b[0] - a[0]) * f + (d[0] - a[0]) * g, a[1] + (b[1] - a[1]) * f + (d[1] - a[1]) * g, a[2] + (b[2] - a[2]) * f + (d[2] - a[2]) * g); }
        }
      }
    });
  }
  log.push('triangles ' + tris + ', cells filled ' + cells.reduce((a, b) => a + (b ? 1 : 0), 0));
  // What the bake stood in, as a few numbers a later run can be held against: how many cells are stone, how many of them throw the
  // wide light's shade, and where those lie on the whole.
  const fit = { triangles: tris, cells: 0, plain: 0, at: [0, 0, 0] };
  for (let k = 0, q = 0; k < N[2]; k += 1) for (let j = 0; j < N[1]; j += 1) for (let i = 0; i < N[0]; i += 1, q += 1) {
    if (cells[q]) fit.cells += 1;
    if (plainCells[q]) { fit.plain += 1; fit.at[0] += i; fit.at[1] += j; fit.at[2] += k; }
  }
  fit.at = fit.at.map((v) => +(v / Math.max(1, fit.plain)).toFixed(4));
  if (window.__fitOnly) return { fit, log };
  // ---- what shines ----
  const lin = (h) => [1, 3, 5].map((i) => { const x = parseInt(h.slice(i, i + 2), 16) / 255; return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; });
  const day = []; const night = [];                                  // each: position, normal, colour times its share of candela
  const put = (list, at, n, css, k) => { const c = lin(css); list.push([...at, 0, ...n, 0, c[0] * k, c[1] * k, c[2] * k, 0]); };
  const MOUTH = Math.sqrt(169 - 6.25);
  const inBay = (deg, x, y, z) => { const b = (deg * Math.PI) / 180; const [s, c] = [Math.sin(b), Math.cos(b)]; return [s * (MOUTH - z) + c * x, y, -c * (MOUTH - z) + s * x]; };
  const out3 = (deg, x, y, z) => { const b = (deg * Math.PI) / 180; const [s, c] = [Math.sin(b), Math.cos(b)]; return [-s * z + c * x, y, c * z + s * x]; };
  // The sun's disc on the paving: 11 o'clock's (sky.js), as wide as the oculus and drawn out along the beam.
  const SUN = window.__sun;
  const hit = [-SUN[0] * 17 / SUN[1], -SUN[2] * 17 / SUN[1]];
  log.push('sun disc at ' + hit.map((v) => v.toFixed(2)));
  for (let i = 0; i < 28; i += 1) {
    const r = 3.0 * Math.sqrt((i + 0.5) / 28); const a = i * 2.399963;
    put(day, [hit[0] + r * Math.cos(a), 0.03, hit[1] + r * Math.sin(a)], [0, 1, 0], '#ffe3bf', 0.55 / 28);
  }
  window.__lit = { inBay, out3, put, day, night };
  window.__sources({ inBay, out3, put, day, night });
  // ---- the GPU's part ----
  const canvas = document.createElement('canvas');
  const gl = canvas.getContext('webgl2');
  gl.getExtension('EXT_color_buffer_float');
  const tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_3D, tex);
  gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  gl.texImage3D(gl.TEXTURE_3D, 0, gl.R8, N[0], N[1], N[2], 0, gl.RED, gl.UNSIGNED_BYTE, cells);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_R, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_3D, k, v);
  const HEAD = `#version 300 es
precision highp float; precision highp sampler3D;
uniform sampler3D cells; uniform vec3 grid; uniform int part; out vec4 o;
const float CELL = ${CELL}; const float HALF = ${HALF.toFixed(3)};
float solid(vec3 p) { if (p.y < 0.0) return 1.0; if (p.y > 10.5) return 0.0; return texture(cells, vec3((p.x + HALF) / CELL / ${N[0]}.0, p.y / CELL / ${N[1]}.0, (p.z + HALF) / CELL / ${N[2]}.0)).r; }
float rOf(float w) { return w < 0.25 ? 10.4 + w * 7.2 : w < 0.625 ? 12.2 + (w - 0.25) / 0.375 : 13.2 + (w - 0.625) / 0.375 * 3.4; }
vec3 at() { vec2 f = floor(gl_FragCoord.xy); float slice = floor(f.y / grid.y); float a = (f.x + 0.5) / grid.x * 6.28318531; float y = (mod(f.y, grid.y) + 0.5) / grid.y * ${HIGH.toFixed(1)}; float r = rOf((slice + 0.5) / grid.z); return vec3(sin(a) * r, y, -cos(a) * r); }
`;
  const program = (body) => {
    const p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, '#version 300 es\nvoid main() { vec2 p = vec2(gl_VertexID == 1 ? 3.0 : -1.0, gl_VertexID == 2 ? 3.0 : -1.0); gl_Position = vec4(p, 0.0, 1.0); }'], [gl.FRAGMENT_SHADER, HEAD + body]]) {
      const sh = gl.createShader(t); gl.shaderSource(sh, s); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
      gl.attachShader(p, sh);
    }
    gl.linkProgram(p);
    return p;
  };
  const run = (body, size, parts, each = () => {}) => {
    const [w, h] = [size[0], size[1] * size[2]];
    const t = gl.createTexture();
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, w, h);
    const fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    const p = program(body);
    gl.useProgram(p);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_3D, tex);
    gl.uniform1i(gl.getUniformLocation(p, 'cells'), 0);
    gl.uniform3f(gl.getUniformLocation(p, 'grid'), ...size);
    gl.viewport(0, 0, w, h);
    gl.enable(gl.SCISSOR_TEST);
    const sum = new Float32Array(w * h * 4);
    const buf = new Float32Array(w * size[1] * 4);
    for (let part = 0; part < parts; part += 1) {
      gl.uniform1i(gl.getUniformLocation(p, 'part'), part);
      each(p, part);
      for (let s = 0; s < size[2]; s += 1) {                         // a slice at a time, so no draw runs long
        gl.scissor(0, s * size[1], w, size[1]);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
        gl.readPixels(0, s * size[1], w, size[1], gl.RGBA, gl.FLOAT, buf);
        const base = s * size[1] * w * 4;
        for (let i = 0; i < buf.length; i += 1) sum[base + i] += buf[i];
      }
    }
    return sum;
  };
  // Near things take most of the broad light, and of what is left the open room gives more than a recess does.
  const open = run(`
void main() {
  vec3 p = at(); float near_ = 0.0; float room = 0.0;
  for (int i = part * 32; i < part * 32 + 32; i++) {
    float y = 1.0 - (float(i) + 0.5) / 96.0; float a = float(i) * 2.399963; float r = sqrt(max(0.0, 1.0 - y * y));
    vec3 d = vec3(cos(a) * r, y, sin(a) * r); float t = 0.10; float got = -1.0;
    for (int s = 0; s < 120; s++) { vec3 q = p + d * t; if (solid(q) > 0.5) { got = t; break; } if (q.z > 15.7 && abs(q.x) < 2.6 && q.y > 0.0) { got = 100.0; break; } if (length(q.xz) < 10.3 && q.y > 0.0) { if (t > 1.6) { got = 100.0; break; } } if (q.y > 10.5) { got = 100.0; break; } t += t < 1.6 ? 0.05 : 0.09; if (t > 9.0) break; }
    if (got > 0.0 && got < 1.6) near_ += pow(1.0 - got / 1.6, 1.5);
    if (got > 50.0) room += 1.0;
  }
  o = vec4(near_ / 96.0, room / 96.0, solid(p), 0.0) * vec4(1.0, 1.0, 1.0 / 3.0, 1.0);
}`, BIG, 3);
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_3D, tex);
  gl.texSubImage3D(gl.TEXTURE_3D, 0, 0, 0, 0, N[0], N[1], N[2], gl.RED, gl.UNSIGNED_BYTE, plainCells);
  const seen = run(`
void main() {
  vec3 p = at(); float k = 0.0;
  for (int i = part * 16; i < part * 16 + 16; i++) {
    float r = 1.5 * sqrt((float(i) + 0.5) / 48.0); float a = float(i) * 2.399963;
    vec3 to = vec3(cos(a) * r, 16.4, sin(a) * r) - p; vec3 d = normalize(to); float t = 0.16; float got = 1.0;
    for (int s = 0; s < 260; s++) { vec3 q = p + d * t; if (q.y > 10.45) break; if (solid(q) > 0.5) { got = 0.0; break; } t += 0.06; }
    k += got;
  }
  o = vec4(k / 48.0, 0.0, 0.0, 0.0);
}`, BIG, 3);
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_3D, tex);
  gl.texSubImage3D(gl.TEXTURE_3D, 0, 0, 0, 0, N[0], N[1], N[2], gl.RED, gl.UNSIGNED_BYTE, cells);
  const light = (list) => run(`
uniform vec4 from[96];
void main() {
  vec3 p = at(); vec3 sum = vec3(0.0);
  for (int i = 0; i < 32; i++) {
    vec4 a = from[i * 3]; vec3 c = from[i * 3 + 2].rgb; if (c.r + c.g + c.b <= 0.0) continue;
    vec3 to = a.xyz - p; float l = length(to); vec3 d = to / l; float cosine = max(dot(-d, from[i * 3 + 1].xyz), 0.0);
    if (cosine <= 0.0) continue; float t = 0.12; float got = 1.0;
    for (int s = 0; s < 240; s++) { if (t > l - 0.14) break; if (solid(p + d * t) > 0.5) { got = 0.0; break; } t += 0.07; }
    sum += c * got * cosine / (l * l + 0.04);
  }
  o = vec4(sum, 1.0);
}`, SMALL, Math.ceil(list.length / 32), (p, part) => {
    const some = new Float32Array(96 * 4);
    list.slice(part * 32, part * 32 + 32).forEach((s, i) => some.set(s, i * 12));
    gl.uniform4fv(gl.getUniformLocation(p, 'from'), some);
  });
  const suns = light(day);
  const lamps = light(night);
  // ---- what lies inside the stone takes its neighbours' light, so none of the dark in there is mixed in at its face ----
  const inRoom = (size) => {
    const ok = new Uint8Array(size[0] * size[1] * size[2]);
    for (let s = 0; s < size[2]; s += 1) for (let j = 0; j < size[1]; j += 1) for (let i = 0; i < size[0]; i += 1) {
      const r = rOf((s + 0.5) / size[2]); const deg = ((i + 0.5) / size[0]) * 360; const y = ((j + 0.5) / size[1]) * HIGH;
      const off = ((deg + 22.5) % 45 - 22.5) * Math.PI / 180; const x = r * Math.sin(off); const z = r * Math.cos(off) - MOUTH;
      let good = r < 12.97 || (Math.abs(x) < 2.47 && z < 3.45 && y < 4.2 + (Math.abs(deg - 180) < 23 ? 0 : 1.2 * Math.sqrt(1 - (x / 2.5) ** 2)));
      const a = (deg / 360) * 2 * Math.PI; const q = [Math.sin(a) * r, y, -Math.cos(a) * r];
      if (good && cells[(Math.floor((q[2] + HALF) / CELL) * N[1] + Math.floor(y / CELL)) * N[0] + Math.floor((q[0] + HALF) / CELL)]) good = false;
      ok[(s * size[1] + j) * size[0] + i] = good ? 1 : 0;
    }
    return ok;
  };
  const spread = (data, size, ok, n) => {
    let good = ok.slice();
    const [w, h, d] = size;
    for (let pass = 0; pass < 3; pass += 1) {
      const next = good.slice();
      for (let s = 0; s < d; s += 1) for (let j = 0; j < h; j += 1) for (let i = 0; i < w; i += 1) {
        const at = (s * h + j) * w + i;
        if (good[at]) continue;
        let c = 0; const v = [0, 0, 0, 0];
        for (const [di, dj, ds] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) {
          const [jj, ss] = [j + dj, s + ds];
          if (jj < 0 || ss < 0 || jj >= h || ss >= d) continue;
          const b = (ss * h + jj) * w + ((i + di + w) % w);
          if (good[b]) { c += 1; for (let k = 0; k < n; k += 1) v[k] += data[b * 4 + k]; }
        }
        if (c) { next[at] = 1; for (let k = 0; k < n; k += 1) data[at * 4 + k] = v[k] / c; }
      }
      good = next;
    }
    // Deeper in the stone nothing reads it: it is filled as smoothly as can be, which costs the picture least.
    for (let s = 1; s < d; s += 1) for (let at = s * w * h; at < (s + 1) * w * h; at += 1) if (!good[at]) for (let k = 0; k < n; k += 1) data[at * 4 + k] = data[(at - w * h) * 4 + k];
    for (let pass = 0; pass < 50; pass += 1) for (let s = 0; s < d; s += 1) for (let j = 0; j < h; j += 1) for (let i = 0; i < w; i += 1) {
      const row = (s * h + j) * w;
      if (good[row + i]) continue;
      const [a, b, c, e] = [row + ((i + 1) % w), row + ((i + w - 1) % w), j > 0 ? row + i - w : row + i, j < h - 1 ? row + i + w : row + i];
      for (let k = 0; k < n; k += 1) data[(row + i) * 4 + k] = 0.25 * (data[a * 4 + k] + data[b * 4 + k] + data[c * 4 + k] + data[e * 4 + k]);
    }
  };
  // One step of a blur round the room and up it: the light is that soft already, and the picture packs to half.
  const ease = (a, from, [w, h, d]) => {
    const was = a.slice(from, from + w * h * d);
    const at = (i, j, s) => was[(s * h + Math.min(h - 1, Math.max(0, j))) * w + ((i + w) % w)];
    for (let s = 0; s < d; s += 1) for (let j = 0; j < h; j += 1) for (let i = 0; i < w; i += 1) a[from + (s * h + j) * w + i] = 0.36 * at(i, j, s) + 0.11 * (at(i + 1, j, s) + at(i - 1, j, s) + at(i, j + 1, s) + at(i, j - 1, s)) + 0.05 * (at(i + 1, j + 1, s) + at(i - 1, j + 1, s) + at(i + 1, j - 1, s) + at(i - 1, j - 1, s));
  };
  const okBig = inRoom(BIG); const okSmall = inRoom(SMALL);
  spread(open, BIG, okBig, 2); spread(seen, BIG, okBig, 1); spread(suns, SMALL, okSmall, 3); spread(lamps, SMALL, okSmall, 3);
  // The plain wall between two mouldings is the measure: what it has is all there is to have.
  const flat = [[], []];
  for (let i = 0; i < BIG[0]; i += 1) { const deg = ((i + 0.5) / BIG[0]) * 360; const off = Math.abs(((deg + 22.5) % 45) - 22.5); if (off < 13.5 || off > 20) continue; const at = ((Math.floor(0.485 * BIG[2]) * BIG[1] + Math.floor(0.2 * BIG[1])) * BIG[0] + i) * 4; flat[0].push(open[at]); flat[1].push(open[at + 1]); }
  const mid = (l) => l.sort((a, b) => a - b)[l.length >> 1];
  const [f0, f1] = flat.map(mid);
  log.push('flat wall: near ' + f0.toFixed(3) + ', room ' + f1.toFixed(3));
  const big = new Float32Array(BIG[0] * BIG[1] * BIG[2] * 2);
  const count = big.length / 2;
  for (let i = 0; i < count; i += 1) {
    const near = Math.min(1.12, (1 - open[i * 4]) / (1 - f0)); const room = Math.min(1.25, open[i * 4 + 1] / f1);
    big[i] = Math.min(1, 0.86 * Math.max(0, near) ** 2.2 * (0.3 + 0.7 * room ** 0.7));
    big[count + i] = seen[i * 4];
  }
  ease(big, 0, BIG); ease(big, count, BIG);
  const grey = (a, w, h, get) => {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d'); const px = g.createImageData(w, h);
    for (let i = 0; i < w * h; i += 1) { const v = get(a, i); px.data.set([v[0], v[1], v[2], 255], i * 4); }
    g.putImageData(px, 0, 0);
    return c.toDataURL('image/webp', h > 2000 ? (window.__q ?? 0.3) : 0.6);
  };
  const files = { shade: grey(big, BIG[0], BIG[1] * BIG[2] * 2, (a, i) => { const v = Math.round(a[i] * 255); return [v, v, v]; }) };
  const peaks = {};
  for (const [name, a] of [['bounce-day', suns], ['bounce-night', lamps]]) {
    const all = [];
    for (let i = 0; i < a.length; i += 4) if (okSmall[i / 4]) all.push(Math.max(a[i], a[i + 1], a[i + 2]));
    all.sort((x, y) => x - y);
    const peak = all[Math.floor(all.length * (name === 'bounce-day' ? 0.995 : 0.985))] || 1;
    peaks[name] = peak;
    log.push(name + ': peak ' + peak.toExponential(3) + ', middle ' + all[all.length >> 1].toExponential(3));
    files[name] = grey(a, SMALL[0], SMALL[1] * SMALL[2], (b, i) => [0, 1, 2].map((k) => Math.round(255 * Math.sqrt(Math.min(1, b[i * 4 + k] / peak)))));
  }
  return { files, log, peaks, fit };
}

// What shines in the room, by register: candela a square metre are not needed, only the lamps' shares of each other.
function sources({ inBay, out3, put, day, night }) {
  const panel = (list, deg, x0, x1, y0, y1, z, css, k, nx = 4, ny = 3) => {
    for (let i = 0; i < nx; i += 1) for (let j = 0; j < ny; j += 1) put(list, inBay(deg, x0 + ((i + 0.5) / nx) * (x1 - x0), y0 + ((j + 0.5) / ny) * (y1 - y0), z), out3(deg, 0, 0, 1), css, k / nx / ny);
  };
  // The whole paving, lit by the oculus, lights what looks down on it: soffits, vaults, the capitals' undersides.
  for (let i = 0; i < 40; i += 1) { const r = 11.3 * Math.sqrt((i + 0.5) / 40); const a = i * 2.399963; put(day, [r * Math.cos(a), 0.03, r * Math.sin(a)], [0, 1, 0], '#fff0d8', 2.5 / 40); }
  // The south door stands open: the day comes in along the passage, off the sky outside and off its sunlit paving.
  for (let i = 0; i < 12; i += 1) put(day, inBay(180, -2.0 + (i % 4) * 1.33, 0.5 + Math.floor(i / 4) * 1.3, -3.3), out3(180, 0, 0, 1), '#f5efe3', 0.017);
  for (let i = 0; i < 12; i += 1) put(day, inBay(180, -2.0 + (i % 4) * 1.33, 0.04, -3.4 + Math.floor(i / 4) * 0.5), [0, 1, 0], '#ffe9c8', 0.013);
  // The bays' lit things: where they hang, their colour and their share.
  panel(night, 0, -1.9, 1.9, 0.4, 3.9, -3.38, '#ff9a72', 1.25, 5, 4);
  panel(night, 90, -1.75, 1.75, 0.35, 3.6, -3.3, '#ff3b26', 1.35, 4, 4);
  panel(night, 45, -1.0, 1.0, 0.6, 2.6, -1.9, '#1fd8e0', 1.2);
  panel(night, 270, -0.8, 0.8, 1.0, 2.0, -1.5, '#4a8dff', 0.7);
  panel(night, 315, -0.85, 0.85, 0.7, 3.2, -3.3, '#d9a678', 1.2);
  panel(night, 135, -0.9, 0.9, 0.5, 2.2, -1.5, '#a45cff', 0.85);
  panel(night, 225, -0.9, 0.9, 1.1, 2.1, -3.35, '#a45cff', 0.6);
  // What stands free in its bay lights the wall behind it too.
  const behind = (deg, x0, x1, y0, y1, z, css, k) => { for (let i = 0; i < 6; i += 1) put(night, inBay(deg, x0 + ((i % 3) + 0.5) / 3 * (x1 - x0), y0 + (i < 3 ? 0.25 : 0.75) * (y1 - y0), z), out3(deg, 0, 0, -1), css, k / 6); };
  behind(270, -0.7, 0.7, 1.2, 2.3, -2.5, '#86a9f2', 0.2);
  behind(45, -1.0, 1.0, 0.8, 2.6, -2.2, '#1fd8e0', 0.5);
  behind(135, -0.8, 0.8, 0.6, 2.2, -2.0, '#a45cff', 0.5);
  // The violet line at the wall's foot and its shine on the polished floor: what comes up from it holds the undersides overhead.
  for (let i = 0; i < 64; i += 1) { const a = ((i + 0.5) / 64) * 2 * Math.PI; put(night, [Math.sin(a) * 11.9, 0.06, -Math.cos(a) * 11.9], [0, 1, 0], '#9a63ff', 0.03); }
  // The windows' aurora, each its own mixture, from sill to head.
  const sky = ['#b44cff', '#2fd9d2', '#ff4fb4', '#8f5cff'];
  for (let w = 0; w < 8; w += 1) for (let j = 0; j < 24; j += 1) {
    const b = ((22.5 + 45 * w) * Math.PI) / 180;
    put(night, [Math.sin(b) * 12.93, 1.1 + j * 0.33, -Math.cos(b) * 12.93], [-Math.sin(b), 0, Math.cos(b)], sky[(w * 3 + Math.floor(j / 6)) % 4], 0.011);
  }
  // The picture lamps: a bar over each frame that shines down and back on the wall it hangs from.
  for (const [deg, x, y, half, k] of window.__lamps) for (const list of [day, night]) for (let i = 0; i < 4; i += 1) {
    const n = out3(deg, 0, 0, -0.55); n[1] = -0.835;
    put(list, inBay(deg, x + half * (i / 1.5 - 1), y, -3.3), n, '#ffc98a', (list === day ? 0.05 : 0.10) * k);
  }
}

const browser = await chromium.launch({ headless: true, args: GPU, executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.setDefaultTimeout(300000);
  await page.addInitScript(() => {
    localStorage.setItem('display-mode', 'office-hours');
    window.__scenes = [];
    window.__THREE_DEVTOOLS__ = new EventTarget();
    window.__THREE_DEVTOOLS__.addEventListener('observe', (e) => { if (e.detail.isScene) window.__scenes.push(e.detail); });
  });
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]', { timeout: 60000 });
  // The carving and the openings come after the room: both are in the cells.
  await page.waitForFunction(() => {
    const s = window.__scenes.filter((x) => x.getObjectByName('shell')).at(-1);
    if (!s?.getObjectByName('order-sill')) return false;
    let n = 0;
    s.traverse(() => { n += 1; });
    if (n !== window.__count) { window.__count = n; window.__since = performance.now(); }
    return performance.now() - window.__since > 2500;                 // nothing more has come for a while
  }, null, { timeout: 120000, polling: 500 });
  await page.waitForTimeout(3000);
  await page.evaluate(async () => { window.__sun = (await import('/src/world/sky.js')).sunDir(11).toArray(); });
  // Each: its bay's bearing, how far along the wall, how high, half its length, its share.
  await page.evaluate(() => { window.__lamps = [[0, 0, 3.93, 0.5, 1.5], [0, -0.9, 1.75, 0.45, 0.8], [0, 0.9, 1.75, 0.45, 0.8], [315, 0, 3.55, 0.4, 1.4]]; });
  await page.evaluate('window.__sources = ' + sources.toString());
  if (flag('q')) await page.evaluate((q) => { window.__q = q; }, Number(flag('q')));
  if (check) await page.evaluate(() => { window.__fitOnly = true; });
  const got = await page.evaluate(bake);
  const fitPath = path.join(out, 'shade.fit.json');
  if (check) {
    const was = JSON.parse(readFileSync(fitPath, 'utf8'));
    const now = got.fit;
    const share = (a, b) => Math.abs(a - b) / Math.max(1, b);
    const moved = Math.max(...now.at.map((v, i) => Math.abs(v - was.at[i])));
    const stale = share(now.plain, was.plain) > 0.002 || share(now.cells, was.cells) > 0.005 || moved > 0.02;
    console.log('baked on  ' + JSON.stringify(was));
    console.log('the room  ' + JSON.stringify(now));
    console.log(stale ? 'STALE: the room has moved under its soft light; run the bake again (without --check) and look at the frames' : 'the soft light fits the room');
    process.exitCode = stale ? 1 : 0;
  } else {
  mkdirSync(out, { recursive: true });
  for (const [name, data] of Object.entries(got.files)) {
    const bytes = Buffer.from(data.split(',')[1], 'base64');
    writeFileSync(path.join(out, name + '.webp'), bytes);
    console.log(name.padEnd(14) + bytes.length + ' bytes');
  }
  console.log(got.log.join('\n'));
  console.log('peaks ' + JSON.stringify(got.peaks));
  writeFileSync(fitPath, JSON.stringify({ ...got.fit, peaks: got.peaks }) + '\n');
  }
} finally { await browser.close(); }
