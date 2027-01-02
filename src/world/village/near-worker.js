// Beside the page: { id, file, plain, sheets } gives { id, doc, shapes, sinks, tint }, somebody's file read, their shapes made of it (near-shapes.js) and how they lie on the plain figure and it sinks into them (near-lay.js); and what colours it takes on before (tints()); plain: { position, part, index, turns, kind, lit }, or none; sheets: { cloth, skin, open }, three of their pictures as they were fetched; { id } alone gives the tiles all of them use. What is given is handed over, not copied.
import { Vector3 } from 'three/src/math/Vector3.js';      // this one file of it: from 'three' came seventy kilobytes more, and rig.js's is the whole room's
import { lay, mostly, standing, tints } from './near-lay.js';
import { DYES, read, shapes, tiles } from './near-shapes.js';

class BufferAttribute {
  constructor(array, itemSize, normalized = false) { Object.assign(this, { array, itemSize, normalized, count: array.length / itemSize }); }
}
class BufferGeometry {
  constructor() { Object.assign(this, { attributes: {}, index: null, groups: [], userData: {} }); }
  setAttribute(name, a) { this.attributes[name] = a; }
  setIndex(i) { this.index = Array.isArray(i) ? new BufferAttribute(new (i.some((n) => n >= 65535) ? Uint32Array : Uint16Array)(i), 1) : i; }      // as three's own does it
  addGroup(start, count, materialIndex) { this.groups.push({ start, count, materialIndex }); }
}

const numbers = ({ array, normalized }) => (normalized ? Float32Array.from(array, (v) => v / (array instanceof Uint16Array ? 65535 : 255)) : array);
// A picture as numbers, a quarter as fine: what is asked of it is the mean of a thumb's breadth.
async function small(blob) {
  const bitmap = await createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none', resizeWidth: 512, resizeHeight: 512, resizeQuality: 'medium' });
  const to = new OffscreenCanvas(512, 512).getContext('2d', { willReadFrequently: true });
  to.drawImage(bitmap, 0, 0);
  bitmap.close();
  return { data: to.getImageData(0, 0, 512, 512).data, w: 512, h: 512 };
}

self.onmessage = async ({ data: { id, file, plain, sheets } }) => {
  try {
    const given = new Set();
    let out;
    if (file) {
      const what = await read(file);
      const made = shapes({ Vector3, BufferGeometry, BufferAttribute }, what);
      let [sinks, tint] = [null, null];
      if (plain) {
        const { pose, limbs } = standing(what.doc, plain.turns);
        const of = (g, sort) => ({ position: g.attributes.position.array, index: sort === 'hair' ? null : g.index.array, bone: mostly(g.attributes.nfWho.array, g.attributes.nfMuch?.array), ...(sort !== 'hair' && { at: numbers(g.attributes.nfAt), kind: numbers(g.attributes.nfSort).filter((_, i) => i % 2 === 0), open: numbers(g.attributes.nfSort).filter((_, i) => i % 2) }) });
        const body = Object.fromEntries(Object.entries(made).map(([sort, g]) => [sort, of(g, sort)]));
        const laid = lay(body, { ...plain, pose }, limbs);
        for (const [sort, g] of Object.entries(made)) g.setAttribute('nfLies', new BufferAttribute(laid.lies[sort], 4));
        ({ sinks } = laid);
        given.add(sinks.buffer);
        try {
          const [cloth, skin, open] = await Promise.all([sheets.cloth, sheets.skin, sheets.open].map(small));
          tint = tints(body, laid.lies, { ...plain, pose }, limbs, { cloth, skin, open }, (what.doc.hair.dye ?? DYES)[1]);
          given.add(tint.buffer);
        } catch { /* a browser that cannot read a picture here: the plain one keeps its own colours */ }
      }
      for (const g of Object.values(made)) { for (const a of [g.index, ...Object.values(g.attributes)]) given.add(a.array.buffer); if (g.userData.spots) given.add(g.userData.spots.buffer); }
      out = { id, doc: what.doc, sinks, tint, shapes: Object.fromEntries(Object.entries(made).map(([name, { attributes, index, groups, userData }]) => [name, { attributes: Object.fromEntries(Object.entries(attributes).map(([k, a]) => [k, [a.array, a.itemSize, a.normalized]])), index: index.array, groups, userData }])) };
    } else {
      out = { id, tiles: tiles() };
      for (const { data } of Object.values(out.tiles)) given.add(data.buffer);
    }
    self.postMessage(out, [...given]);
  } catch (e) { self.postMessage({ id, error: String(e?.message ?? e) }); }
};
