// The faces nobody can ever see, left out of what is drawn: the back of what stands against a wall, a column's end under its capital. scripts/bury-village-faces.mjs finds them and
// writes them into each built file's own extras, scenes[0].extras.buried = { by, runs }: runs is how many triangles stay, how many go, how many stay, ... in the order of each()
// below, by is what hid them (the script's). A file built again has no list till that script is run again, and is drawn whole.
//
// Each mesh and each lay of the scene gets userData.gone = { list, at }: a byte a triangle, 1 for one that goes, and where its own begin; a lay's go piece by piece.

// What a file draws, always in one order: fn(object, triangles, places), an object being a mesh that stands, or a lay with its part's triangles for each of its places.
export function each(scene, fn) {
  const parts = new Map();
  const known = (o) => o.userData.name ?? o.name;                    // the loader gives a second of one name another
  const count = (o) => (o.geometry.index ?? o.geometry.attributes.position).count / 3;
  for (const o of scene.children) if (known(o).startsWith('part-')) parts.set(known(o).slice(5), o);
  for (const top of scene.children) {
    if (/^(part|fig)-/.test(known(top))) continue;
    top.traverse((o) => {
      if (o.isMesh) fn(o, count(o), 1);
      else if (o.isPoints) fn(o, count(parts.get(o.userData.part)), o.geometry.attributes.position.count);
    });
  }
}

// The counts as text, one letter for most: that a pattern comes again is left to be seen by whatever packs the file. A count of BASE or more has its low digit first, each digit
// but the last from the letters' second half. None of these letters is written another way in JSON.
const LETTERS = Array.from({ length: 95 }, (_, i) => String.fromCharCode(32 + i)).filter((c) => !'"\\<>&'.includes(c));
const BASE = LETTERS.length / 2;
export function told(list) {
  let text = '';
  for (let i = 0, was = 0; i < list.length; was = 1 - was) {
    let n = 0;
    for (; i < list.length && (list[i] ? 1 : 0) === was; i += 1) n += 1;
    for (; n >= BASE; n = Math.floor(n / BASE)) text += LETTERS[BASE + (n % BASE)];
    text += LETTERS[n];
  }
  return text;
}
export function counts(text) {
  const value = new Map(LETTERS.map((c, i) => [c, i]));
  const out = [];
  let [n, by] = [0, 1];
  for (const c of text) {
    const v = value.get(c);
    n += (v % BASE) * by;
    by *= BASE;
    if (v >= BASE) continue;
    out.push(n);
    [n, by] = [0, 1];
  }
  return out;
}
function untold(text, count) {
  const list = new Uint8Array(count);
  let at = 0;
  counts(text).forEach((n, i) => {
    if (i % 2) list.fill(1, at, at + n);
    at += n;
  });
  return at === count ? list : null;                                  // not this file's: nothing goes
}

export function unbury(scene) {
  const { buried } = scene.userData;
  if (!buried) return;
  let count = 0;
  each(scene, (o, triangles, places) => { count += triangles * places; });
  const list = untold(buried.runs, count);
  if (!list) return;
  let at = 0;
  each(scene, (o, triangles, places) => {
    o.userData.gone = { list, at };
    at += triangles * places;
  });
}
