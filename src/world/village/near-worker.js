// Beside the page: { id, file, plain } gives { id, doc, shapes, sinks }, somebody's file read, their shapes made of it (near-shapes.js) and how they lie on the plain figure and it sinks into them (near-lay.js); plain: { position, part, index, turns }, or none; { id } alone gives the tiles all of them use. What is given is handed over, not copied.
import { Vector3 } from 'three/src/math/Vector3.js';      // this one file of it: from 'three' came seventy kilobytes more, and rig.js's is the whole room's
import { lay, mostly, standing } from './near-lay.js';
import { read, shapes, tiles } from './near-shapes.js';

class BufferAttribute {
  constructor(array, itemSize, normalized = false) { Object.assign(this, { array, itemSize, normalized, count: array.length / itemSize }); }
}
class BufferGeometry {
  constructor() { Object.assign(this, { attributes: {}, index: null, groups: [], userData: {} }); }
  setAttribute(name, a) { this.attributes[name] = a; }
  setIndex(i) { this.index = Array.isArray(i) ? new BufferAttribute(new (i.some((n) => n >= 65535) ? Uint32Array : Uint16Array)(i), 1) : i; }      // as three's own does it
  addGroup(start, count, materialIndex) { this.groups.push({ start, count, materialIndex }); }
}

self.onmessage = async ({ data: { id, file, plain } }) => {
  try {
    const given = new Set();
    let out;
    if (file) {
      const what = await read(file);
      const made = shapes({ Vector3, BufferGeometry, BufferAttribute }, what);
      let sinks = null;
      if (plain) {
        const { pose, limbs } = standing(what.doc, plain.turns);
        const of = (g, sort) => ({ position: g.attributes.position.array, index: sort === 'hair' ? null : g.index.array, bone: mostly(g.attributes.nfWho.array, g.attributes.nfMuch?.array) });
        const laid = lay(Object.fromEntries(Object.entries(made).map(([sort, g]) => [sort, of(g, sort)])), { ...plain, pose }, limbs);
        for (const [sort, g] of Object.entries(made)) g.setAttribute('nfLies', new BufferAttribute(laid.lies[sort], 4));
        ({ sinks } = laid);
        given.add(sinks.buffer);
      }
      for (const g of Object.values(made)) { for (const a of [g.index, ...Object.values(g.attributes)]) given.add(a.array.buffer); if (g.userData.spots) given.add(g.userData.spots.buffer); }
      out = { id, doc: what.doc, sinks, shapes: Object.fromEntries(Object.entries(made).map(([name, { attributes, index, groups, userData }]) => [name, { attributes: Object.fromEntries(Object.entries(attributes).map(([k, a]) => [k, [a.array, a.itemSize, a.normalized]])), index: index.array, groups, userData }])) };
    } else {
      out = { id, tiles: tiles() };
      for (const { data } of Object.values(out.tiles)) given.add(data.buffer);
    }
    self.postMessage(out, [...given]);
  } catch (e) { self.postMessage({ id, error: String(e?.message ?? e) }); }
};
