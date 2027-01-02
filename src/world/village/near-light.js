// Somebody who has a body of their own (near.js) as they are seen from further off: a light one made out of that same body, with the same corners' places on smaller sheets, the same bones and pose, its hair in fewer and
// thicker strands: public/world/near/<name>.light, fetched once the town stands, whoever the visitor is soonest at first.
//
//   the file, gzipped: a length (four bytes, the small end first), so much JSON, and after it the numbers, each list beginning at a multiple of four
//   { near, error, far, doc, parts, sheets }
//     near      the sum (sha1) of the .near file it was made of; error: metres it is off that one at worst; far: the same of the town's own figure of them, or nothing where that was not made of this body
//     doc       bones, pose, act, hair, eyes, shadeAt, cost as in that file; cost: what the light one takes, milliseconds, at MEASURED (one.js)
//     parts     cloth, skin, hair: { attributes: { <name>: [sort, numbers a corner, whether it is a share of the whole, where, how many] }, index: [sort, where, how many], groups, userData }, as near-shapes.js shapes() makes them;
//               sort: the kind of list, 'Float32Array' and so on
//     sheets    cloth, cloth-n, skin, skin-n: [where, how many bytes], an avif each
const LISTS = { Float32Array, Uint32Array, Uint16Array, Int16Array, Uint8Array, Int8Array };

// bytes: the file as it was fetched, an ArrayBuffer. Gives { near, error, far, doc, parts, sheets }, the lists made and the sheets as Blobs.
export async function lightOne(bytes) {
  const [a, b] = new Uint8Array(bytes, 0, 2);
  if (a === 0x1f && b === 0x8b) bytes = await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const long = new DataView(bytes).getUint32(0, true);
  const { parts, sheets, ...said } = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 4, long)));
  const from = 4 + long + ((4 - (long % 4)) % 4);
  const list = (sort, at, many) => new LISTS[sort](bytes, from + at, many);
  return {
    ...said,
    parts: Object.fromEntries(Object.entries(parts).map(([part, { attributes, index, groups = [], userData = {} }]) => [part, {
      attributes: Object.fromEntries(Object.entries(attributes).map(([k, [sort, size, share, at, many]]) => [k, [list(sort, at, many), size, share]])), index: list(...index), groups, userData,
    }])),
    sheets: Object.fromEntries(Object.entries(sheets).map(([k, [at, many]]) => [k, new Blob([new Uint8Array(bytes, from + at, many)], { type: 'image/avif' })])),
  };
}

// The same the other way, for whoever writes the file (not in the page): somebody as lightOne() gives them, but each sheet as a Uint8Array. Gives the bytes before they are gzipped.
export function lightFile({ parts, sheets, ...rest }) {
  const pieces = [];
  let at = 0;
  const put = (a) => { const here = at; const raw = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); pieces.push([here, raw]); at += raw.length + ((4 - (raw.length % 4)) % 4); return here; };
  const said = {
    ...rest,
    parts: Object.fromEntries(Object.entries(parts).map(([part, { attributes, index, groups, userData }]) => [part, {
      attributes: Object.fromEntries(Object.entries(attributes).map(([k, [a, size, share]]) => [k, [a.constructor.name, size, share, put(a), a.length]])), index: [index.constructor.name, put(index), index.length], groups, userData,
    }])),
    sheets: Object.fromEntries(Object.entries(sheets).map(([k, a]) => [k, [put(a), a.length]])),
  };
  const json = new TextEncoder().encode(JSON.stringify(said));
  const from = 4 + json.length + ((4 - (json.length % 4)) % 4);
  const out = new Uint8Array(from + at);
  new DataView(out.buffer).setUint32(0, json.length, true);
  out.set(json, 4);
  for (const [here, raw] of pieces) out.set(raw, from + here);
  return out;
}
