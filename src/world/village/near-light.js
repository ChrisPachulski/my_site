// Somebody who has a body of their own (near.js) as they are seen from further off: a light one reduced out of that same body, with the same places on smaller sheets, the same bones and pose, its hair in fewer and thicker
// strands: public/world/near/<name>.light, there before the door to the town opens.
//
//   the file: a length (four bytes, the small end first), so much JSON, and after it its five pieces, one after another
//   { near, error, fringe, tress, look, hairs, cost, pieces: { body, cloth, 'cloth-n', skin, 'skin-n' } }
//     near      the sum (sha1) of the .near file it was made of; error: metres its outline is off that one at worst, fringe and tress: the same of its loose threads and of its hair; look: the same for its sun, shade and colour (one.js, offBy())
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

// ---- fetched, and not yet opened ----
// Each light file is asked for with the town's own first files, and each whole one in the background once the door is open: then all that is left when a visitor comes is to unpack them. All of them together are some twelve megabytes here, and
// nothing on the card. A file that failed is forgotten, for whoever asks again.
export const WHOLE = ['.near', '-cloth.avif', '-cloth-n.avif', '-skin.avif', '-skin-n.avif'];
const kept = new Map();
function keep(name, make) {
  if (!kept.has(name)) {
    const stop = new AbortController();
    const one = { stop, came: false, bytes: make(stop.signal) };
    kept.set(name, one);
    one.bytes.then(() => { one.came = true; }, () => { if (kept.get(name) === one) kept.delete(name); });
  }
  return kept.get(name).bytes;
}
// A file that hangs is let go of, and asked for anew by whoever wants it next: who waited for it is told it failed.
export function unstuck(name) {
  const one = kept.get(name);
  if (!one || one.came) return;
  kept.delete(name);
  one.stop.abort();
}
const brought = async (path, priority, signal) => {
  const res = await fetch(import.meta.env.BASE_URL + 'world/near/' + path, { priority, signal });
  if (!res.ok) throw new Error('near: ' + path + ' ' + res.status);
  return res.blob();
};
export const lightBytes = (name) => keep(name + '.light', (signal) => brought(name + '.light', 'auto', signal));
export const wholeBytes = (name) => keep(name, (signal) => Promise.all(WHOLE.map((part) => brought(name + part, 'low', signal))));
// given up after so long by whoever waits for it: the file itself goes on coming, and is there for the next try
export const within = (promise, signal) => new Promise((done, failed) => { promise.then(done, failed); signal.addEventListener('abort', () => failed(signal.reason), { once: true }); });
