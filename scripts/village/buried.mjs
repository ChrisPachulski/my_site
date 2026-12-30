// The lists of faces nobody can see (src/world/village/buried.js) as they stand in the built files: written by scripts/bury-village-faces.mjs, held against what hid them by
// scripts/build-village-models.mjs.
import { createHash } from 'node:crypto';
import { counts, told } from '../../src/world/village/buried.js';

const read = (bytes) => {
  const n = bytes.readUInt32LE(12);
  return { json: JSON.parse(bytes.subarray(20, 20 + n).toString('utf8')), rest: bytes.subarray(20 + n) };
};
function made(json, rest) {
  const text = Buffer.from(JSON.stringify(json));
  const room = Math.ceil(text.length / 4) * 4;
  const out = Buffer.alloc(20 + room + rest.length, 32);
  out.writeUInt32LE(0x46546c67, 0);
  out.writeUInt32LE(2, 4);
  out.writeUInt32LE(out.length, 8);
  out.writeUInt32LE(room, 12);
  out.writeUInt32LE(0x4e4f534a, 16);
  text.copy(out, 20);
  rest.copy(out, 20 + room);
  return out;
}
const bare = ({ scenes: [{ extras: { buried, ...extras }, ...scene }, ...more], ...json }) => [{ ...json, scenes: [{ ...scene, extras }, ...more] }, buried];

// What stands in a file, in eight letters: the same with a list and without, and whoever its figures are (export_site.py --cast makes those alone).
const PARTS = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const WIDE = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 };
export function print(bytes) {
  const { json, rest } = read(bytes);
  const hash = createHash('sha256');
  for (const { mesh, ...node } of json.nodes) if (!node.name.startsWith('fig-')) {
    hash.update(JSON.stringify(node));
    for (const { attributes, indices, material, extras } of json.meshes[mesh].primitives) {
      hash.update(JSON.stringify([json.materials[material].name, extras ?? null]));
      for (const i of [...Object.keys(attributes).sort().map((k) => attributes[k]), ...(indices === undefined ? [] : [indices])]) {
        const { bufferView, byteOffset = 0, ...a } = json.accessors[i];
        const view = json.bufferViews[bufferView];
        const from = 8 + (view.byteOffset ?? 0) + byteOffset;            // past the second chunk's own head
        hash.update(JSON.stringify(a)).update(rest.subarray(from, from + a.count * (view.byteStride ?? WIDE[a.componentType] * PARTS[a.type])));
      }
    }
  }
  return hash.digest('hex').slice(0, 8);
}
// A file with its list, or without one. by: { file: print } of all that hid what goes, itself too.
export function withList(bytes, list = null, by = null) {
  const { json, rest } = read(bytes);
  const [out] = bare(json);
  if (list) out.scenes[0].extras.buried = { by, runs: told(list) };
  return made(out, rest);
}
// How many triangles a file's list leaves out, 0 without one.
export const goes = (bytes) => {
  const runs = read(bytes).json.scenes[0].extras?.buried?.runs;
  return runs ? counts(runs).reduce((n, c, i) => n + (i % 2 ? c : 0), 0) : 0;
};
// A file with a shorter list: where no more than so many triangles in a row go, they are drawn after all. They cost most to be told, for what they save.
export function thinned(bytes, least) {
  const { json, rest } = read(bytes);
  const [out, { by, runs }] = bare(json);
  const list = counts(runs).flatMap((n, i) => Array(n).fill(i % 2 && n > least ? 1 : 0));
  out.scenes[0].extras.buried = { by, runs: told(list) };
  return made(out, rest);
}
// Whether a file's list is of the files as they are now: null without one, else the names of those that have changed.
export function changed(bytes, prints) {
  const { buried } = read(bytes).json.scenes[0].extras ?? {};
  return buried ? Object.entries(buried.by).filter(([name, was]) => prints[name] !== was).map(([name]) => name) : null;
}
