// A town model as a visitor fetches it. What export_site.py writes is a glTF that says each thing where glTF wants it: seven thousand accessors, each with its
// place in the file, and for every group of pieces a few rows of floats of its own. Gzip finds little to share in that. terse() says the same once: what can be
// counted is left out (names of lays, offsets, extremes), a matrix's numbers are whole ones again, as they were rounded, and all bytes of one kind follow one
// another through the whole file. full() counts it all up again and gives back the same model, number for number. It is a sixth less to fetch and nothing is lost.
//
// A build makes these copies (vite.config.js) and rig.js reads them; what is in public/ stays plain glTF, and a dev server sends that. terse() gives null for a
// file it could not say again exactly, which is then fetched as it is.
const MAGIC = 0x31475254;                                              // 'TRG1'
const PAD = (n) => (n + 3) & ~3;
// componentType, type, bytes a row, bytes a row the view says, target, normalized: as Glb.mesh() and Glb.lay() ask for them.
const KINDS = {
  POSITION: [5122, 'VEC3', 8, 8, 34962, true], NORMAL: [5120, 'VEC3', 4, 4, 34962, true], COLOR_0: [5121, 'VEC4', 4, undefined, 34962, true], I: [5123, 'SCALAR', 2, undefined, 34963, false],
  T: [5126, 'VEC3', 12, undefined, 34962, false], _X: [5126, 'VEC3', 12, undefined, 34962, false], _Y: [5126, 'VEC3', 12, undefined, 34962, false], _Z: [5126, 'VEC3', 12, undefined, 34962, false],
};
const MESH = ['POSITION', 'NORMAL', 'COLOR_0', 'I'];
const TOLD = ['POSITION', 'COLOR_0', 'I'];                             // a mesh of the south's, whose corners' ways the site works out
const LAY = ['T', '_X', '_Y', '_Z', 'COLOR_0'];
const FINE = { T: 512, _X: 1024, _Y: 1024, _Z: 1024 };                 // what a lay's numbers were rounded to

const zig = (v) => (v < 0 ? -2 * v - 1 : 2 * v);
const zag = (u) => (u % 2 ? -(u + 1) / 2 : u / 2);

// The model a list of nodes makes, its bytes still to be filled in: written out as the exporter does it, one pool for all that is alike in kind, and views of
// its own for each figure. spots: [the accessor, what it is, 'm' a mesh, 'p' a piece, 'l' a lay or 'f' a figure, where its bytes start, its grain].
function layOut({ head, cols }) {
  const at = Object.fromEntries(Object.keys(cols).map((k) => [k, 0]));
  const next = (k) => cols[k][at[k]++];
  const g = { asset: head.asset, extensionsUsed: head.uses, extensionsRequired: head.uses, scene: 0, scenes: [{ nodes: [...head.kinds].map((_, i) => i), extras: head.scene }], nodes: [], meshes: [],
    materials: head.materials.map((name) => ({ name })), accessors: [], bufferViews: [], buffers: [] };
  const names = head.names.split(' ');
  const parts = [];
  const pools = new Map();
  const spots = [];
  let end = 0;
  let lays = 0;
  const attr = (what, count, kind, grain) => {
    const [componentType, type, wide, stride, target, normalized] = KINDS[what];
    const a = { bufferView: 0, componentType, count, type };
    const spot = { a, what, kind, grain, from: 0, pool: null };
    if (kind === 'f') {
      end = PAD(end);
      a.bufferView = g.bufferViews.length;
      g.bufferViews.push({ buffer: 0, byteOffset: end, byteLength: wide * count, target, ...(stride && { byteStride: stride }) });
      spot.from = end;
      end += wide * count;
    } else {
      const key = componentType === 5123 ? 'I' : wide + ':' + componentType;
      if (!pools.has(key)) pools.set(key, { size: 0, target, stride: componentType === 5123 ? undefined : wide, index: pools.size, from: 0 });
      spot.pool = pools.get(key);
      spot.from = PAD(spot.pool.size);
      a.bufferView = spot.pool.index;
      if (spot.pool.size) a.byteOffset = spot.from;
      spot.pool.size = spot.from + wide * count;
    }
    if (normalized) a.normalized = true;
    g.accessors.push(a);
    spots.push(spot);
    return g.accessors.length - 1;
  };
  const pour = () => {
    for (const p of pools.values()) {
      end = PAD(end);
      p.from = end;
      g.bufferViews.push({ buffer: 0, byteOffset: end, byteLength: p.size, target: p.target, ...(p.stride && { byteStride: p.stride }) });
      end += p.size;
    }
  };
  const extras = new Map(head.extras);
  let own = 0;                                                         // which primitive this is, for what one has of its own
  let poured = false;
  [...head.kinds].forEach((kind, i) => {
    if (kind === 'f' && !poured) { pour(); poured = true; }
    if (kind === 'l') {
      const count = next('count');
      const attributes = {};
      for (const what of LAY) attributes[what === 'T' ? 'POSITION' : what] = attr(what, count, 'l');
      const name = 'lay-' + lays++;
      g.meshes.push({ name, primitives: [{ attributes, material: next('material'), mode: 0 }] });
      g.nodes.push({ name, mesh: i, extras: { part: parts[parts.length - 1 - next('part')], group: head.groups[next('group')] } });
      return;
    }
    const said = names.shift();
    if (kind === 'p') parts.push(said);
    const name = kind === 'p' ? 'part-' + said : said;
    const primitives = [];
    for (let left = next('prims'); left > 0; left -= 1) {
      const count = next('count');
      const step = kind === 'f' ? 0 : next('step');
      const mine = step ? { foretold: step } : head.own[own];
      const clipped = step || head.clipped.includes(own);               // its extremes are told, not counted up
      own += step ? 0 : 1;
      const attributes = {};
      let indices = 0;
      for (const what of step ? TOLD : MESH) {
        if (what === 'I') indices = attr(what, next('corners'), kind);
        else attributes[what] = attr(what, count, kind, clipped ? null : mine?.grain ?? 1);
      }
      primitives.push({ attributes, indices, material: next('material'), ...(mine && { extras: mine }) });
    }
    g.meshes.push({ name, primitives });
    const scale = next('scale') / 1e7;
    g.nodes.push({ name, mesh: i, translation: [next('x') / 1e5, next('y') / 1e5, next('z') / 1e5], scale: [scale, scale, scale], ...(extras.has(i) && { extras: extras.get(i) }) });
  });
  if (!poured) pour();
  for (const s of spots) if (s.pool) s.from += s.pool.from;
  g.buffers.push({ byteLength: PAD(end) });
  return { g, spots, size: PAD(end) };
}

// Where each kind of byte starts among the streams, in the order kinds are first met: a thing's own columns, or three for each of a lay's whole numbers.
const planesOf = (what) => (FINE[what] ? 9 : KINDS[what][2]);
function streams(spots) {
  const by = new Map();
  for (const { a, what, kind } of spots) by.set(kind + what, (by.get(kind + what) ?? 0) + a.count);
  let from = 0;
  for (const [key, n] of by) {
    const planes = planesOf(key.slice(1));
    by.set(key, Array.from({ length: planes }, (_, c) => from + c * n));
    from += planes * n;
  }
  return { by, size: from };
}

// The least and most of a list of points that is stored by column and as steps, times its grain.
function extremes(bin, from, n, grain) {
  const min = [];
  const max = [];
  for (let c = 0; c < 3; c += 1) {
    let [lo, hi, v] = [32768, -32768, 0];
    for (let i = 0, low = from + 2 * c * n, high = low + n; i < n; i += 1) {
      const u = bin[low + i] | (bin[high + i] << 8);
      v = ((v + (u & 1 ? -((u + 1) >> 1) : u >> 1)) << 16) >> 16;
      if (v < lo) lo = v;
      if (v > hi) hi = v;
    }
    min.push(lo * grain);
    max.push(hi * grain);
  }
  return { min, max };
}

const COLS = ['prims', 'count', 'corners', 'material', 'step', 'part', 'group', 'x', 'y', 'z', 'scale', 'low', 'high'];

// The columns, each a count and then its whole numbers by their four bytes.
function cut(view, bytes, at) {
  const cols = {};
  for (const name of COLS) {
    const n = view.getUint32(at, true);
    at += 4;
    cols[name] = Array.from({ length: n }, (_, i) => zag((bytes[at + i] | (bytes[at + n + i] << 8) | (bytes[at + 2 * n + i] << 16)) + bytes[at + 3 * n + i] * 16777216));
    at += 4 * n;
  }
  return { cols, at };
}

// Yields wherever it may be left for a while: gently() does, full() goes straight through.
function* filling(buffer) {
  const bytes = new Uint8Array(buffer);
  const view = new DataView(buffer);
  if (view.getUint32(0, true) !== MAGIC) throw new Error('not a model as terse() writes it');
  const n = view.getUint32(4, true);
  const head = JSON.parse(new TextDecoder().decode(bytes.subarray(8, 8 + n)));
  const { cols, at } = cut(view, bytes, 8 + n);
  yield;
  const { g, spots, size } = layOut({ head, cols });
  yield;
  const bin = new Uint8Array(size);
  const floats = new Float32Array(1);
  const raw = new Uint8Array(floats.buffer);
  const { by, size: held } = streams(spots);
  if (at + held !== bytes.length) throw new Error('a model cut short');
  let told = 0;
  for (const { a, what, kind, grain, from } of spots) {
    yield;
    const cursor = by.get(kind + what);
    const count = a.count;
    const fine = FINE[what];
    if (fine) {
      const least = [Infinity, Infinity, Infinity];
      const most = [-Infinity, -Infinity, -Infinity];
      for (let c = 0; c < 3; c += 1) for (let i = 0, last = 0; i < count; i += 1) {
        const k = at + cursor[c * 3] + i;
        let v = zag(bytes[k] | (bytes[at + cursor[c * 3 + 1] + i] << 8) | (bytes[at + cursor[c * 3 + 2] + i] << 16));
        if (what === 'T') { v += last; last = v; }
        floats[0] = v / fine;
        for (let b = 0; b < 4; b += 1) bin[from + (c * 4 + b) * count + i] = raw[b];
        if (floats[0] < least[c]) least[c] = floats[0];
        if (floats[0] > most[c]) most[c] = floats[0];
      }
      if (what === 'T') Object.assign(a, { min: least, max: most });
      for (let c = 0; c < 9; c += 1) cursor[c] += count;
      continue;
    }
    for (let c = 0; c < cursor.length; c += 1) {
      const k = at + cursor[c];
      bin.set(bytes.subarray(k, k + count), from + c * count);
      cursor[c] += count;
    }
    if (what === 'POSITION') {
      if (grain) Object.assign(a, extremes(bin, from, count, grain));
      else { a.min = cols.low.slice(told, told + 3); a.max = cols.high.slice(told, told + 3); told += 3; }
    }
  }
  yield;
  const text = new TextEncoder().encode(JSON.stringify(g));
  yield;
  const json = PAD(text.length);
  const out = new Uint8Array(28 + json + size);
  new Uint32Array(out.buffer, 0, 5).set([0x46546c67, 2, out.length, json, 0x4e4f534a]);
  out.fill(32, 20, 20 + json);
  out.set(text, 20);
  new Uint32Array(out.buffer, 20 + json, 2).set([size, 0x004e4942]);
  out.set(bin, 28 + json);
  return out.buffer;
}

export function full(buffer) {
  const work = filling(buffer);
  let step = work.next();
  while (!step.done) step = work.next();
  return step.value;
}

// The same in slices with the page's turn between them: at one go the forecourt's shell held a slow phone for a tenth of a second.
const SLICE_MS = 8;
export async function gently(buffer) {
  const work = filling(buffer);
  let since = performance.now();
  for (;;) {
    const step = work.next();
    if (step.done) return step.value;
    if (performance.now() - since < SLICE_MS) continue;
    await new Promise((go) => setTimeout(go, 0));
    since = performance.now();
  }
}

const same = (a, b) => {
  if (a === b) return true;
  if (typeof a !== 'object' || typeof b !== 'object' || !a || !b) return false;
  const [x, y] = [Object.keys(a), Object.keys(b)];
  return x.length === y.length && x.every((k) => same(a[k], b[k]));
};

function read(buffer) {
  const view = new DataView(buffer);
  if (view.getUint32(0, true) !== 0x46546c67) return null;
  const n = view.getUint32(12, true);
  return { g: JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, n))), bin: new Uint8Array(buffer, 28 + n) };
}

export function terse(buffer) {
  const { g, bin } = read(buffer) ?? {};
  if (!g?.scenes?.[0]?.extras?.planes) return null;
  const cols = Object.fromEntries(COLS.map((k) => [k, []]));
  const head = { asset: g.asset, uses: g.extensionsUsed, scene: g.scenes[0].extras, materials: g.materials.map((m) => m.name), kinds: '', names: '', groups: [], extras: [], own: [], clipped: [] };
  const names = [];
  const parts = [];
  let told = 0;
  for (const [i, node] of g.nodes.entries()) {
    const { primitives } = g.meshes[node.mesh];
    const kind = primitives[0].mode === 0 ? 'l' : node.name.startsWith('part-') ? 'p' : node.name.startsWith('fig-') ? 'f' : 'm';
    head.kinds += kind;
    if (kind === 'l') {
      const [p] = primitives;
      if (!head.groups.includes(node.extras.group)) head.groups.push(node.extras.group);
      cols.count.push(g.accessors[p.attributes.POSITION].count);
      cols.material.push(p.material);
      cols.part.push(parts.length - 1 - parts.lastIndexOf(node.extras.part));
      cols.group.push(head.groups.indexOf(node.extras.group));
      continue;
    }
    if (kind === 'p') parts.push(node.name.slice(5));
    names.push(kind === 'p' ? node.name.slice(5) : node.name);
    if (node.extras) head.extras.push([i, node.extras]);
    cols.prims.push(primitives.length);
    for (const p of primitives) {
      const a = g.accessors[p.attributes.POSITION];
      const step = p.extras?.foretold ?? 0;
      cols.count.push(a.count);
      cols.corners.push(g.accessors[p.indices].count);
      cols.material.push(p.material);
      if (kind !== 'f') cols.step.push(step);
      const got = !step && extremes(bin, g.bufferViews[a.bufferView].byteOffset + (a.byteOffset ?? 0), a.count, p.extras?.grain ?? 1);
      if (!got || !same(got, { min: a.min, max: a.max })) { cols.low.push(...a.min); cols.high.push(...a.max); }
      if (got && cols.low.length / 3 > told) head.clipped.push(head.own.length);
      told = cols.low.length / 3;
      if (got) head.own.push(p.extras ?? null);
    }
    ['x', 'y', 'z'].forEach((k, c) => cols[k].push(Math.round(node.translation[c] * 1e5)));
    cols.scale.push(Math.round(node.scale[0] * 1e7));
  }
  head.names = names.join(' ');
  while (head.own.length && !head.own.at(-1)) head.own.pop();
  const { spots } = layOut({ head, cols });
  if (spots.length !== g.accessors.length) return null;
  const { by, size } = streams(spots);
  const out = new Uint8Array(size);
  const rows = new Float32Array(1);
  const raw = new Uint8Array(rows.buffer);
  spots.forEach(({ what, kind }, i) => {
    const a = g.accessors[i];
    const from = g.bufferViews[a.bufferView].byteOffset + (a.byteOffset ?? 0);
    const cursor = by.get(kind + what);
    const fine = FINE[what];
    if (fine) for (let c = 0; c < 3; c += 1) for (let r = 0, last = 0; r < a.count; r += 1) {
      for (let b = 0; b < 4; b += 1) raw[b] = bin[from + (c * 4 + b) * a.count + r];
      const v = Math.round(rows[0] * fine);
      const u = zig(what === 'T' ? v - last : v);
      last = v;
      for (let b = 0; b < 3; b += 1) out[cursor[c * 3 + b] + r] = Math.floor(u / 256 ** b) & 255;
    } else cursor.forEach((to, c) => out.set(bin.subarray(from + c * a.count, from + (c + 1) * a.count), to));
    cursor.forEach((to, c) => { cursor[c] = to + a.count; });
  });
  const text = new TextEncoder().encode(JSON.stringify(head));
  const lists = COLS.map((k) => cols[k]);
  const file = new Uint8Array(8 + text.length + lists.reduce((n, list) => n + 4 + 4 * list.length, 0) + size);
  const view = new DataView(file.buffer);
  view.setUint32(0, MAGIC, true);
  view.setUint32(4, text.length, true);
  file.set(text, 8);
  let at = 8 + text.length;
  for (const list of lists) {
    view.setUint32(at, list.length, true);
    at += 4;
    list.forEach((v, i) => { for (let b = 0; b < 4; b += 1) file[at + b * list.length + i] = Math.floor(zig(v) / 256 ** b) & 255; });
    at += 4 * list.length;
  }
  file.set(out, at);
  // Read again and held against the first: the same words, the same bytes, and in a lay's floats the same numbers (nought may have lost its sign).
  const back = read(full(file.buffer));
  if (!same(back.g, g)) return null;
  const [F, G] = [back.bin, bin].map((b) => b.slice());
  for (const [i, { what }] of spots.entries()) if (FINE[what]) {
    const a = g.accessors[i];
    const from = g.bufferViews[a.bufferView].byteOffset + (a.byteOffset ?? 0);
    for (let k = 0; k < 3; k += 1) for (let r = 0; r < a.count; r += 1) {
      const [sign, zero] = [from + (k * 4 + 3) * a.count + r, [0, 1, 2].every((b) => G[from + (k * 4 + b) * a.count + r] === 0)];
      if (zero && G[sign] === 128) G[sign] = 0;
    }
  }
  return F.length === G.length && F.every((v, i) => v === G[i]) ? file : null;
}
