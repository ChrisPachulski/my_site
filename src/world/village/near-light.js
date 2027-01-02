// Somebody who has a body of their own (near.js) as they are seen from further off: a light one reduced out of that same body, with the same places on smaller sheets, the same bones and pose, its hair in fewer and thicker
// strands: public/world/near/<name>.light, fetched once the town stands, whoever the visitor is soonest at first.
//
//   the file: a length (four bytes, the small end first), so much JSON, and after it its five pieces, one after another
//   { near, error, look, far, farLook, hairs, cost, pieces: { body, cloth, 'cloth-n', skin, 'skin-n' } }
//     near      the sum (sha1) of the .near file it was made of; error: metres it is off that one at worst, outline and hair; look: the same for its sun, shade and colour (one.js, offBy()); far, farLook: the same two of the town's own figure of them,
//               or nothing where that was not made of this body
//     hairs     the share of its single hairs that is drawn, each as much thicker as the whole one's are where so few are (one.js, hairShare()); nothing: all, as they are
//     cost      what it takes to draw, milliseconds, at MEASURED (one.js)
//     pieces    how many bytes each is: body, a .near file of its own, gzipped (world-models/town/near/pack.py; light: true in its JSON); the others an avif each
export const PIECES = ['body', 'cloth', 'cloth-n', 'skin', 'skin-n'];

// bytes: the file as it was fetched, an ArrayBuffer. Gives the same with a Blob for each piece.
export function lightOne(bytes) {
  const long = new DataView(bytes).getUint32(0, true);
  const said = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 4, long)));
  let at = 4 + long;
  const pieces = {};
  for (const k of PIECES) {
    const many = said.pieces[k];
    if (!(many > 0) || at + many > bytes.byteLength) throw new Error('near: a light file without its ' + k);
    pieces[k] = new Blob([new Uint8Array(bytes, at, many)], k === 'body' ? {} : { type: 'image/avif' });
    at += many;
  }
  return { ...said, pieces };
}

// The same the other way, for whoever writes the file (not in the page): each piece a Uint8Array.
export function lightFile({ pieces, ...rest }) {
  const json = new TextEncoder().encode(JSON.stringify({ ...rest, pieces: Object.fromEntries(PIECES.map((k) => [k, pieces[k].length])) }));
  const out = new Uint8Array(4 + json.length + PIECES.reduce((n, k) => n + pieces[k].length, 0));
  new DataView(out.buffer).setUint32(0, json.length, true);
  out.set(json, 4);
  let at = 4 + json.length;
  for (const k of PIECES) { out.set(pieces[k], at); at += pieces[k].length; }
  return out;
}
