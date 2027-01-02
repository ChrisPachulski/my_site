// Writes into light files from where on nobody can tell them from the whole ones, as it was measured of these very files (the seamless check, light against whole in the town):
//   node world-models/town/near/set-look.mjs FOLDER WHO=METRES [WHO=METRES ...]      METRES: half a dot of the screen on somebody, at the nearest distance at which the two could not be told apart
// With it goes the sum of what was compared (lookOf): a light body made again has no such number any more, and is refused (seal.mjs, wrongLight()) until it has been compared again.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { lightFile, lightOne } from '../../../src/world/village/near-light.js';
import { drawnOf } from './seal.mjs';

const [folder, ...said] = process.argv.slice(2);
const all = said.map((s) => s.split('='));
if (!all.length || all.some(([who, look]) => !who || !(look > 0 && look < 0.1))) { console.error('set-look.mjs FOLDER WHO=METRES ...'); process.exit(2); }
for (const [who, look] of all) {
  const path = join(folder, who + '.light');
  const bytes = readFileSync(path);
  const { pieces, ...rest } = lightOne(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length));
  const kept = {};
  for (const [name, blob] of Object.entries(pieces)) kept[name] = new Uint8Array(await blob.arrayBuffer());
  writeFileSync(path, lightFile({ ...rest, look: Number(look), lookOf: drawnOf(bytes), pieces: kept }));
  console.log(who, 'look', look);
}
