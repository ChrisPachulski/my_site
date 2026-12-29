// Finds the faces of the built town (public/world/village/) that nobody can ever see, and writes into each file which they are, so that the site does not draw them: the back of
// what stands against a wall, a column's end under its capital, a tile under the next (src/world/village/buried.js). Run after a whole build and before a landing.
//
//   node scripts/bury-village-faces.mjs [--grid 1] [--check 4] [--count]        --count: says what would go and writes nothing
//
// How they are found: the town is drawn from everywhere a visitor can stand (makeGround(), GRID metres apart, the houses' insides and the tower's stairs too) and from all over the
// south door's opening, six ways round, every triangle in a number of its own: what is in no pixel of any of them is not seen. From the stands
// the town is judged from (shoot-village.mjs) it is drawn five times finer than on a screen, and what comes within one of those pixels of showing is seen too. The sun, at every half hour it has here, and the moon look as well, from both sides of a face: what they
// meet first throws a shadow. Then CHECK times 6000 eyes look from anywhere at all, each at a height of its own. What they find that was missed is
// drawn too, and each time it is told how many of all their pixels showed such a face: what the last ones say is about what a visitor may still meet.
//
// The forecourt's files are judged by themselves, since they stand before any district has come; a district's by the whole town. Never hidden: what moves, what is seen through
// and what hides nothing (none(), below). A file keeps the prints of all that hid its faces: when one of those is built again, the build takes the list out and the file is drawn whole.
//
// It needs a graphics card with WebGPU (headless Chromium) and takes about three quarters of an hour.
import { chromium } from '@playwright/test';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import http from 'node:http';
import path from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { createServer } from 'vite';
import { unstep } from '../src/world/village/batch.js';
import { each } from '../src/world/village/buried.js';
import { DISTRICTS } from '../src/world/village/districts/index.js';
import { DOOR, height, makeGround } from '../src/world/village/ground.js';
import { TOWN as PAINTS } from '../src/world/village/paint.js';
import { TOWN } from '../src/world/village/plan.js';
import { terse } from '../src/world/terse.js';
import { print, withList } from './village/buried.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const flag = (name, or) => (args.includes('--' + name) ? args[args.indexOf('--' + name) + 1] : or);
const GRID = Number(flag('grid', 1));
const CHECK = Number(flag('check', 4));
const AGAIN = 6000;
const FROM = path.join(ROOT, 'public', 'world', 'village');
const EYE = 1.6;
const CLOSE = 0.28;                                                   // a visitor's half width, and a little less
const HOURS = Array.from({ length: 13 }, (_, i) => 9 + i / 2);         // sky.js: the sun keeps to nine till three
const MOON = [-0.62, 0.64, 0.45];                                    // village/index.js
const AWNING = { x: [24, 26.9], y: [2.2, 3.95], z: [36.9, 80.1] };     // the cloth that swings (material.js)
const SEEN_THROUGH = /sprig|blade|frond|needle|crown|glass|water|spray|splash|glow|blaze|fall|beam|^lit-/;
const TOWN_FILES = (m) => ['town-shell', 'town-' + m];
const REST = (m) => DISTRICTS.flatMap(({ id }) => [id + '-shell', id + '-' + m]);
const PASSES = ['day', 'night'].flatMap((mode) => [{ mode, files: TOWN_FILES(mode), judge: TOWN_FILES(mode) }, { mode, files: [...TOWN_FILES(mode), ...REST(mode)], judge: REST(mode) }]);

// ---- what is laid where ----
// A file as things, each a shape { P, I } laid at a matrix, in the order buried.js counts them.
async function lay(name) {
  const bytes = readFileSync(path.join(FROM, name + '.glb'));
  const { scene } = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length), '');
  unstep(scene);
  scene.updateMatrixWorld(true);
  const of = (o) => o.userData.name ?? o.name;
  const things = [];
  const shapes = new Map();
  const shape = (geometry) => {
    if (shapes.has(geometry)) return shapes.get(geometry);
    const { position } = geometry.attributes;
    const P = new Float32Array(position.count * 3);
    for (let i = 0; i < position.count; i += 1) P.set([position.getX(i), position.getY(i), position.getZ(i)], i * 3);
    const s = { P, I: geometry.index.array };
    shapes.set(geometry, s);
    return s;
  };
  const parts = new Map(scene.children.filter((o) => of(o).startsWith('part-')).map((o) => [of(o).slice(5), o]));
  const topOf = (o) => { let top = o; while (top.parent !== scene) top = top.parent; return of(top); };
  each(scene, (o, triangles, places) => {
    if (o.isMesh) {
      things.push({ shape: shape(o.geometry), matrix: o.matrixWorld.clone(), paint: o.material.name, group: topOf(o), laid: false });
      return;
    }
    const a = o.geometry.attributes;
    const [x, y, z] = ['_x', '_y', '_z'].map((k) => a[k] ?? a[k.toUpperCase()]);
    const part = parts.get(o.userData.part);
    for (let i = 0; i < places; i += 1) {
      const m = new THREE.Matrix4().set(x.getX(i), y.getX(i), z.getX(i), a.position.getX(i), x.getY(i), y.getY(i), z.getY(i), a.position.getY(i), x.getZ(i), y.getZ(i), z.getZ(i), a.position.getZ(i), 0, 0, 0, 1);
      things.push({ shape: shape(part.geometry), matrix: m.multiply(part.matrixWorld), paint: o.material.name, group: o.userData.group, laid: true });
    }
  });
  for (const t of things) t.finish = PAINTS[t.paint]?.[2] ?? '';
  return { name, things, print: print(bytes), by: {} };
}
// What is not drawn here at all, since it hides nothing: leaves, glass, water, lights, a pane (it is drawn a hair before its wall), doors, and what goes when a district comes.
const none = (t) => SEEN_THROUGH.test(t.paint) || t.finish === 'window' || /^(door-|until|sky)/.test(t.group);
// What stays, seen or not: the slopes under the tiles, which are the roof from afar (bundle.js).
const slope = (t) => !t.laid && /^(tile|slate)$/.test(t.finish);

// ---- the card's part, in the page ----
// Two passes a look (WebGPU): how far off the nearest face is in each pixel, then every face again, and where one is that near its number is marked in a list on
// the card. In a check the pixels are counted, by twos.
const PAGE = async () => {
  const adapter = await navigator.gpu?.requestAdapter({ powerPreference: 'high-performance' });
  if (!adapter) throw new Error('no WebGPU here: the count needs a graphics card');
  const { maxBufferSize, maxStorageBufferBindingSize } = adapter.limits;
  const gpu = await adapter.requestDevice({ requiredLimits: { maxBufferSize, maxStorageBufferBindingSize } });
  let wrong = null;
  gpu.addEventListener('uncapturederror', (e) => { wrong ??= e.error.message; });
  const code = gpu.createShaderModule({ code: `
    @group(0) @binding(0) var<uniform> m: mat4x4f;
    @group(1) @binding(0) var near: texture_depth_2d;
    @group(1) @binding(1) var<storage, read_write> seen: array<atomic<u32>>;
    struct Out { @builtin(position) @invariant at: vec4f, @location(0) @interpolate(flat) id: u32 };
    @vertex fn vertex(@location(0) p: vec3f, @builtin(vertex_index) i: u32) -> Out { return Out(m * vec4f(p, 1.0), i / 3u); }
    fn front(o: Out) -> bool { return o.at.z <= textureLoad(near, vec2i(o.at.xy), 0) + 1e-7; }
    @fragment fn mark(o: Out) -> @location(0) vec4f { if (front(o)) { atomicOr(&seen[o.id], 1u); } return vec4f(0.0); }
    @fragment fn stare(o: Out) -> @location(0) vec4f {
      var far = textureLoad(near, vec2i(o.at.xy), 0);
      let most = vec2i(textureDimensions(near)) - 1;
      for (var i = -1; i < 2; i++) { for (var j = -1; j < 2; j++) { far = max(far, textureLoad(near, clamp(vec2i(o.at.xy) + vec2i(i, j), vec2i(0), most), 0)); } }
      if (o.at.z <= far + 1e-7) { atomicOr(&seen[o.id], 1u); }
      return vec4f(0.0);
    }
    @fragment fn check(o: Out) -> @location(0) vec4f { if (front(o)) { atomicAdd(&seen[o.id], 2u); } return vec4f(0.0); }` });
  const SIZE = 1600;
  const SUN = 2048;
  const MOST = 512;                                                    // looks to a batch
  const one = gpu.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.VERTEX, buffer: { hasDynamicOffset: true, minBindingSize: 64 } }] });
  const two = gpu.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.FRAGMENT, texture: { sampleType: 'depth' } }, { binding: 1, visibility: GPUShaderStage.FRAGMENT, buffer: { type: 'storage' } }] });
  const vertex = { module: code, entryPoint: 'vertex', buffers: [{ arrayStride: 12, attributes: [{ shaderLocation: 0, offset: 0, format: 'float32x3' }] }] };
  const pipes = Object.fromEntries(['back', 'none'].map((cullMode) => [cullMode, {
    deep: gpu.createRenderPipeline({ layout: gpu.createPipelineLayout({ bindGroupLayouts: [one] }), vertex, primitive: { cullMode }, depthStencil: { format: 'depth32float', depthWriteEnabled: true, depthCompare: 'less' } }),
    ...Object.fromEntries(['mark', 'stare', 'check'].map((entryPoint) => [entryPoint, gpu.createRenderPipeline({ layout: gpu.createPipelineLayout({ bindGroupLayouts: [one, two] }), vertex, primitive: { cullMode }, fragment: { module: code, entryPoint, targets: [{ format: 'r8unorm', writeMask: 0 }] } })])),
  }]));
  const targets = Object.fromEntries([SIZE, SUN].map((n) => [n, {
    deep: gpu.createTexture({ size: [n, n], format: 'depth32float', usage: GPUTextureUsage.RENDER_ATTACHMENT | GPUTextureUsage.TEXTURE_BINDING }).createView(),
    flat: gpu.createTexture({ size: [n, n], format: 'r8unorm', usage: GPUTextureUsage.RENDER_ATTACHMENT }).createView(),
  }]));
  const looks = gpu.createBuffer({ size: 256 * MOST, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  const numbers = new Float32Array(64 * MOST);
  const through = gpu.createBindGroup({ layout: one, entries: [{ binding: 0, resource: { buffer: looks, size: 64 } }] });
  let points = null;
  let seen = null;
  let count = 0;
  let cells = [];
  let batch = [];
  const times = (a, b) => Float32Array.from({ length: 16 }, (_, i) => { let s = 0; for (let k = 0; k < 4; k += 1) s += a[k * 4 + (i % 4)] * b[(i >> 2) * 4 + k]; return s; });
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const looking = (r, u, b, e) => [r[0], u[0], b[0], 0, r[1], u[1], b[1], 0, r[2], u[2], b[2], 0, -dot(r, e), -dot(u, e), -dot(b, e), 1];
  function look(size, m, cull, sides, how = 'mark') {
    const runs = [];                                                  // cells next to one another are one draw
    for (const c of cells) {
      if (sides.some(([n, d]) => (n[0] > 0 ? c.hi[0] : c.lo[0]) * n[0] + (n[1] > 0 ? c.hi[1] : c.lo[1]) * n[1] + (n[2] > 0 ? c.hi[2] : c.lo[2]) * n[2] < d)) continue;
      if (runs.length && runs.at(-1)[1] === c.from) runs.at(-1)[1] = c.to;
      else runs.push([c.from, c.to]);
    }
    if (!runs.length) return;
    numbers.set(m, batch.length * 64);
    batch.push({ size, cull, runs, how });
    if (batch.length === MOST) send();
  }
  function send() {
    if (!batch.length) return;
    gpu.queue.writeBuffer(looks, 0, numbers, 0, batch.length * 64);
    const work = gpu.createCommandEncoder();
    batch.forEach(({ size, cull, runs, how }, i) => {
      const { deep, flat } = targets[size];
      for (const kind of ['deep', how]) {
        const pass = work.beginRenderPass(kind === 'deep' ? { colorAttachments: [], depthStencilAttachment: { view: deep, depthClearValue: 1, depthLoadOp: 'clear', depthStoreOp: 'store' } } : { colorAttachments: [{ view: flat, loadOp: 'clear', storeOp: 'discard' }] });
        pass.setPipeline(pipes[cull][kind]);
        pass.setBindGroup(0, through, [i * 256]);
        if (kind !== 'deep') pass.setBindGroup(1, targets[size].group);
        pass.setVertexBuffer(0, points);
        for (const [from, to] of runs) pass.draw((to - from) * 3, 1, from * 3);
        pass.end();
      }
    });
    gpu.queue.submit([work.finish()]);
    batch = [];
  }
  const settled = async () => { send(); await gpu.queue.onSubmittedWorkDone(); if (wrong) throw new Error('the card failed: ' + wrong); };
  const WAYS = [[[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[-1, 0, 0], [0, 1, 0], [0, 0, -1]], [[0, 0, 1], [0, 1, 0], [-1, 0, 0]], [[0, 0, -1], [0, 1, 0], [1, 0, 0]], [[1, 0, 0], [0, 0, 1], [0, -1, 0]], [[1, 0, 0], [0, 0, -1], [0, 1, 0]]];
  const [NEAR, FAR] = [0.05, 260];
  const wide = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, FAR / (NEAR - FAR), -1, 0, 0, (FAR * NEAR) / (NEAR - FAR), 0];
  window.town = {
    async load() {
      const P = new Float32Array(await (await fetch('/points')).arrayBuffer());
      count = P.length / 9;
      cells = [];
      for (let t = 0; t < count; t += 1) {
        const key = Math.floor((P[t * 9] + 100) / 8) * 64 + Math.floor((P[t * 9 + 2] + 100) / 8);
        let c = cells.at(-1);
        if (!c || c.key !== key) cells.push(c = { key, from: t, to: t, lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9] });
        c.to = t + 1;
        for (let k = 0; k < 9; k += 1) { const v = P[t * 9 + k]; if (v < c.lo[k % 3]) c.lo[k % 3] = v; if (v > c.hi[k % 3]) c.hi[k % 3] = v; }
      }
      points?.destroy();
      seen?.destroy();
      points = gpu.createBuffer({ size: P.byteLength, usage: GPUBufferUsage.VERTEX | GPUBufferUsage.COPY_DST });
      for (let i = 0; i < P.length; i += 1 << 22) gpu.queue.writeBuffer(points, i * 4, P, i, Math.min(1 << 22, P.length - i));
      seen = gpu.createBuffer({ size: count * 4, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC });
      for (const s of Object.values(targets)) s.group = gpu.createBindGroup({ layout: two, entries: [{ binding: 0, resource: s.deep }, { binding: 1, resource: { buffer: seen } }] });
    },
    async eyes(list, how) {
      for (const e of list) for (const [r, u, b] of WAYS) {
        const ahead = b.map((v) => -v);
        const sides = [r, u].flatMap((s) => [1, -1].map((k) => { const n = ahead.map((v, i) => v + k * s[i]); return [n, dot(n, e)]; }));
        look(SIZE, times(wide, looking(r, u, b, e)), 'back', sides, how);
      }
      await settled();
    },
    // From one place, each way in PIECES by PIECES pictures.
    async stare(e) {
      const PIECES = 4;
      for (const [r, u, b] of WAYS) for (let i = 0; i < PIECES * PIECES; i += 1) {
        const ahead = b.map((v) => -v);
        const from = [i % PIECES, Math.floor(i / PIECES)].map((k) => -1 + (2 * k) / PIECES);
        const sides = [r, u].flatMap((s, k) => [[1, -from[k]], [-1, from[k] + 2 / PIECES]].map(([way, edge]) => { const n = ahead.map((v, j) => v * edge + way * s[j]); return [n, dot(n, e)]; }));
        const piece = [PIECES, 0, 0, 0, 0, PIECES, 0, 0, 0, 0, 1, 0, ...from.map((v) => -PIECES * (v + 1 / PIECES)), 0, 1];
        look(SIZE, times(piece, times(wide, looking(r, u, b, e))), 'back', sides, 'stare');
      }
      await settled();
    },
    async sun(way) {
      const l = Math.hypot(...way);
      const b = way.map((v) => v / l);
      const q = Math.hypot(b[0], b[2]);
      const r = [b[2] / q, 0, -b[0] / q];
      const u = [b[1] * r[2] - b[2] * r[1], b[2] * r[0] - b[0] * r[2], b[0] * r[1] - b[1] * r[0]];
      const [xs, ys] = [r, u].map((s) => cells.flatMap((c) => [0, 1, 2, 3, 4, 5, 6, 7].map((k) => dot(s, [k & 1 ? c.hi[0] : c.lo[0], k & 2 ? c.hi[1] : c.lo[1], k & 4 ? c.hi[2] : c.lo[2]]))));
      const span = (a) => a.reduce(([lo, hi], v) => [Math.min(lo, v), Math.max(hi, v)], [1e9, -1e9]);
      const [[x0, x1], [y0, y1]] = [span(xs), span(ys)];
      const T = 16;
      for (let x = x0; x < x1; x += T) for (let y = y0; y < y1; y += T) {
        const mid = [0, 1, 2].map((i) => r[i] * (x + T / 2) + u[i] * (y + T / 2));
        const sides = [[r, x], [r.map((v) => -v), -x - T], [u, y], [u.map((v) => -v), -y - T]];
        look(SUN, times([2 / T, 0, 0, 0, 0, 2 / T, 0, 0, 0, 0, -1 / 500, 0, 0, 0, 0.5, 1], looking(r, u, b, mid)), 'none', sides);
      }
      await settled();
    },
    async done() {
      const back = gpu.createBuffer({ size: count * 4, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
      const work = gpu.createCommandEncoder();
      work.copyBufferToBuffer(seen, 0, back, 0, count * 4);
      gpu.queue.submit([work.finish()]);
      await back.mapAsync(GPUMapMode.READ);
      await fetch('/seen', { method: 'POST', body: back.getMappedRange().slice(0) });
      back.destroy();
    },
  };
};

// ---- at work ----
const ground = makeGround();
for (const r of Object.values(ground.rooms)) r.open = true;
function eyesOf(mode) {
  ground.dress(mode);
  const out = [];
  for (let x = TOWN.x[0]; x <= TOWN.x[1]; x += GRID) for (let z = TOWN.z[0]; z <= TOWN.z[1]; z += GRID) if (ground.still(x, z) >= CLOSE) out.push([x, height(x, z) + EYE, z]);
  for (let x = -DOOR.half; x <= DOOR.half; x += 0.5) for (let y = 0.3; y < DOOR.h; y += 0.5) out.push([x, y, DOOR.hand - 0.4]);      // whoever looks out from the room looks through one of these
  return out.map((e, i) => [Math.imul(i + 1, 2654435761) >>> 0, e]).sort((a, b) => a[0] - b[0]).map(([, e]) => e);
}
// The same places every time, and none of them the others'.
function anywhere(mode, turn) {
  ground.dress(mode);
  let seed = 20261229 + turn;
  const dice = () => { seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
  const out = [];
  while (out.length < AGAIN) {
    const [x, z] = [TOWN.x, TOWN.z].map(([a, b]) => a + (b - a) * dice());
    if (ground.still(x, z) >= CLOSE) out.push([x, height(x, z) + EYE - 0.05 + 0.1 * dice(), z]);
  }
  return out;
}
const STANDS = Object.values(JSON.parse(execFileSync(process.execPath, [path.join(ROOT, 'scripts', 'shoot-village.mjs'), '--stands'], { encoding: 'utf8', maxBuffer: 1 << 26 })));
const files = {};
for (const name of new Set(PASSES.flatMap((p) => p.files))) files[name] = await lay(name);
const vite = await createServer({ root: ROOT, logLevel: 'error', server: { middlewareMode: true, hmr: false }, appType: 'custom' });
const { sunDir } = await vite.ssrLoadModule('/src/world/sky.js');
const suns = HOURS.map((h) => sunDir(h)).map((v) => [v.x, v.y, v.z]);
await vite.close();

let points = null;
let got = null;
const server = http.createServer((q, a) => {
  if (q.url === '/points') { a.setHeader('content-type', 'application/octet-stream'); a.end(Buffer.from(points.buffer, points.byteOffset, points.byteLength)); return; }
  if (q.url === '/seen') { const parts = []; q.on('data', (d) => parts.push(d)); q.on('end', () => { got = Buffer.concat(parts); a.end('ok'); }); return; }
  a.setHeader('content-type', 'text/html');
  a.end('<!doctype html><title>buried faces</title>');
});
await new Promise((go) => server.listen(0, '127.0.0.1', go));
const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-webgpu'] });
const page = await browser.newPage();
await page.goto('http://127.0.0.1:' + server.address().port + '/');
await page.evaluate(PAGE);

for (const { files: drawn, judge, mode } of PASSES) {
  const started = Date.now();
  const list = [];                                                     // [cell, thing, triangle]
  const v = new THREE.Vector3();
  for (const name of drawn) for (const t of files[name].things) {
    if (none(t)) continue;
    const { P, I } = t.shape;
    const at = new Float32Array(P.length);
    for (let i = 0; i < P.length; i += 3) v.set(P[i], P[i + 1], P[i + 2]).applyMatrix4(t.matrix).toArray(at, i);
    t.at = at;
    const swings = t.finish === 'cloth';
    const judged = judge.includes(name);
    if (judged) t.stays ??= new Uint8Array(I.length / 3);
    for (let i = 0; i < I.length; i += 3) {
      const [a, b, c] = [I[i] * 3, I[i + 1] * 3, I[i + 2] * 3];
      const inside = ([x, y, z]) => Math.abs(x) > AWNING.x[0] && Math.abs(x) < AWNING.x[1] && y > AWNING.y[0] && y < AWNING.y[1] && z > AWNING.z[0] && z < AWNING.z[1];
      if (swings && [a, b, c].some((q) => inside([at[q], at[q + 1], at[q + 2]]))) { if (judged) t.stays[i / 3] = 1; continue; }
      if (judged && slope(t)) t.stays[i / 3] = 1;
      list.push([Math.floor((at[a] + 100) / 8) * 64 + Math.floor((at[a + 2] + 100) / 8), t, i]);
    }
  }
  list.sort((p, q) => p[0] - q[0]);
  points = new Float32Array(list.length * 9);
  list.forEach(([, t, i], n) => { for (let k = 0; k < 3; k += 1) for (let j = 0; j < 3; j += 1) points[n * 9 + k * 3 + j] = t.at[t.shape.I[i + k] * 3 + j]; });
  await page.evaluate(() => window.town.load());
  for (const name of judge) for (const by of drawn) files[name].by[by] = files[by].print;
  for (const s of mode === 'day' ? suns : [MOON]) await page.evaluate((w) => window.town.sun(w), s);
  const eyes = eyesOf(mode);
  for (let i = 0; i < eyes.length; i += 40) await page.evaluate((l) => window.town.eyes(l), eyes.slice(i, i + 40));
  for (const s of STANDS) if (!s.mode || s.mode === mode) await page.evaluate((e) => window.town.stare(e), [s.at[0], (s.level === 'floor' ? 0 : height(...s.at)) + EYE, s.at[1]]);
  await page.evaluate(() => window.town.done());
  const seen = () => new Uint32Array(got.buffer.slice(got.byteOffset, got.byteOffset + got.length));
  let hidden = 0;
  seen().forEach((s, n) => {
    const [, t, i] = list[n];
    if (s && t.stays) t.stays[i / 3] = 1;
    else if (t.stays && !t.stays[i / 3]) hidden += 1;
  });
  const said = [];
  for (let turn = 0; turn < CHECK; turn += 1) {
    const more = anywhere(mode, turn);
    for (let i = 0; i < more.length; i += 40) await page.evaluate((l) => window.town.eyes(l, 'check'), more.slice(i, i + 40));
    await page.evaluate(() => window.town.done());
    let [faces, pixels] = [0, 0];
    seen().forEach((s, n) => {
      const [, t, i] = list[n];
      if (!s || !t.stays || t.stays[i / 3]) return;
      t.stays[i / 3] = 1;
      faces += 1;
      pixels += s / 2;
    });
    said.push(faces + ' in ' + pixels + ' pixels');
  }
  for (const name of drawn) for (const t of files[name].things) delete t.at;
  console.log(mode + ', ' + judge.join(' and ') + ': ' + list.length + ' triangles drawn, from ' + eyes.length + ' eyes and ' + STANDS.length + ' stands; ' + hidden + ' not seen; found by ' + AGAIN + ' more, each time: ' + said.join(', ') + '; ' + ((Date.now() - started) / 1000).toFixed(0) + ' s');
}
await browser.close();
server.close();

let whole = 0;
for (const { name, things, by } of Object.values(files)) {
  const list = Buffer.concat(things.map((t) => (t.stays ? Buffer.from(t.stays.map((s) => 1 - s)) : Buffer.alloc(t.shape.I.length / 3))));
  for (let i = 0; i < list.length; i += 1) if (list[i] && !list[i - 1] && !list[i + 1]) list[i] = 0;      // one by itself costs a visitor more to be told than to draw
  const goes = list.reduce((n, g) => n + g, 0);
  whole += goes;
  console.log(name.padEnd(12) + String(goes).padStart(8) + ' of ' + list.length + ' triangles are not drawn');
  if (args.includes('--count')) continue;
  const file = path.join(FROM, name + '.glb');
  const out = withList(readFileSync(file), list, by);
  if (!terse(out.buffer.slice(out.byteOffset, out.byteOffset + out.length))) throw new Error(name + '.glb is not as the exporter writes one: terse.js cannot say it again');
  writeFileSync(file, out);
}
console.log(whole + ' in all');
