// Beside the page: { id, file } gives { id, doc, shapes }, somebody's file read and their shapes made of it (near-shapes.js); { id } alone gives the tiles all of them use. What is given is handed over, not copied.
import { Vector3 } from 'three/src/math/Vector3.js';      // this one file of it: from 'three' came seventy kilobytes more, and rig.js's is the whole room's
import { FINE, stepsOfBody, waysOf } from './fewer.js';
import { read, shapes, tiles } from './near-shapes.js';
import { MeshoptSimplifier } from './vendor/meshopt_simplifier.js';

class BufferAttribute {
  constructor(array, itemSize, normalized = false, half = false) { Object.assign(this, { array, itemSize, normalized, half, count: array.length / itemSize, most: normalized ? 2 ** (8 * array.BYTES_PER_ELEMENT) - 1 : 1 }); }      // most: what stands for one
  getX(i) { return this.array[i * this.itemSize] / this.most; }
  getY(i) { return this.array[i * this.itemSize + 1] / this.most; }
  getZ(i) { return this.array[i * this.itemSize + 2] / this.most; }
}
class BufferGeometry {
  constructor() { Object.assign(this, { attributes: {}, index: null, groups: [], userData: {} }); }
  setAttribute(name, a) { this.attributes[name] = a; }
  setIndex(i) { this.index = Array.isArray(i) ? new BufferAttribute(new (i.some((n) => n >= 65535) ? Uint32Array : Uint16Array)(i), 1) : i; }      // as three's own does it
  addGroup(start, count, materialIndex) { this.groups.push({ start, count, materialIndex }); }
}

// The whole one with fewer triangles besides, for afar (fewer.js): one index after another in one, and the same for where the corners are alone (spots). userData.runs: [[from, how many], ...], all of them first; offs: how far each of the others is off it, metres. Without them they are drawn with all.
async function lists(doc, made) {
  try {
    await MeshoptSimplifier.ready;
    const ways = waysOf(doc, doc.bones.length);
    for (const g of [made.cloth, made.skin]) {
      const steps = stepsOfBody(MeshoptSimplifier, g, ways, FINE);
      const [all, spots] = [g.index.array, g.userData.spots];
      const same = new Uint32Array(g.attributes.position.count);
      all.forEach((v, i) => { same[v] = spots[i]; });
      const many = steps.reduce((n, { list }) => n + list.length, all.length);
      const [index, bare] = [new all.constructor(many), new all.constructor(many)];
      index.set(all);
      bare.set(spots);
      const [runs, offs] = [[[0, all.length]], []];
      let at = all.length;
      for (const { list, off } of steps) { index.set(list, at); bare.set(list.map((v) => same[v]), at); runs.push([at, list.length]); offs.push(off); at += list.length; }
      g.setIndex(new BufferAttribute(index, 1));
      Object.assign(g.userData, { spots: bare, runs, offs });
    }
  } catch (e) {
    if (import.meta.env?.DEV) throw e;                                // then nobody is ever whole and no check can pass: this once failed for everybody, and a warning alone said so (2 January 2027)
    console.warn('world: somebody near with all their triangles', e);      // a visitor still gets them, only dearer
  }
}

// The whole one as the card gets it, in as few bytes as do: three quarters of a body are its hair, 64 bytes a corner as it is made and 36 so. Where somebody lies stays in 32 bits; which way a hair goes needs no more than a byte each way, cloth and skin, which shine, two.
const LEAST = 2 ** -24;                                               // what the last bit of half a number stands for, next to nothing
function halved(v) {
  const [sign, much] = [v < 0 ? 0x8000 : 0, Math.abs(v)];
  if (much < 2 ** -14) return sign | Math.round(much / LEAST);
  const up = Math.min(15, Math.floor(Math.log2(much)));
  return sign | Math.min(0x7bff, ((up + 15) << 10) + Math.round((much / 2 ** up - 1) * 1024));
}
export function slim({ cloth, skin, hair }) {
  const turned = (g, name, Kind, most) => { const { array, count } = g.attributes[name]; const out = new Kind(count * 4); for (let i = 0; i < count; i += 1) for (let c = 0; c < 3; c += 1) out[i * 4 + c] = Math.round(Math.max(-1, Math.min(1, array[i * 3 + c])) * most); g.setAttribute(name, new BufferAttribute(out, 4, true)); };
  for (const g of [cloth, skin]) turned(g, 'normal', Int16Array, 32767);
  for (const name of ['normal', 'nfWay']) turned(hair, name, Int8Array, 127);
  for (const name of ['nfAt', 'nfSort', 'nfFat', 'nfStep']) { const { array, itemSize } = hair.attributes[name]; hair.setAttribute(name, new BufferAttribute(Uint16Array.from(array, halved), itemSize, false, true)); }
}

self.onmessage = async ({ data: { id, file } }) => {
  try {
    const given = new Set();
    let out;
    if (file) {
      const what = await read(file);
      const made = shapes({ Vector3, BufferGeometry, BufferAttribute }, what);
      if (!what.doc.light) { await lists(what.doc, made); slim(made); }
      for (const g of Object.values(made)) { for (const a of [g.index, ...Object.values(g.attributes)]) given.add(a.array.buffer); if (g.userData.spots) given.add(g.userData.spots.buffer); }
      out = { id, doc: what.doc, shapes: Object.fromEntries(Object.entries(made).map(([name, { attributes, index, groups, userData }]) => [name, { attributes: Object.fromEntries(Object.entries(attributes).map(([k, a]) => [k, [a.array, a.itemSize, a.normalized, a.half]])), index: index.array, groups, userData }])) };
    } else {
      out = { id, tiles: tiles() };
      for (const { data } of Object.values(out.tiles)) given.add(data.buffer);
    }
    self.postMessage(out, [...given]);
  } catch (e) { self.postMessage({ id, error: String(e?.message ?? e) }); }
};
