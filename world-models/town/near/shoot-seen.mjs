// The pictures somebody near is looked at in before they are installed, always the same ones, each with the first eight of the file's sum in its corner:
//   DEV=<address> node world-models/town/near/shoot-seen.mjs OUT WHO=FOLDER [WHO=FOLDER ...]      FOLDER: hd-out/WHO, with near/ and sheets/. MODES=day,night
// The face from 0.6 and 0.9 m and a standing visitor's eye; straight before them at 0.75 and at 0.45 m while they look at him; the neck from 280 degrees; all of them from four sides. By day, in their own place.
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
const [out, ...people] = process.argv.slice(2);
if (!people.length) { console.error('shoot-seen.mjs OUT WHO=FOLDER ...'); process.exit(2); }
const folders = Object.fromEntries(people.map((p) => p.split('=')).map(([who, folder]) => [who, resolve(folder)]));
const only = process.env.SHOTS?.split(',');      // SHOTS=1,9 takes those alone
// Who reads (figures.js, READS) looks up at one who has just come, for three seconds: 1, 2 and 9 are of that.
const reads = readFileSync(new URL('../../../src/world/village/figures.js', import.meta.url), 'utf8').match(/READS = new Set\(\[(.*?)\]\)/)[1];
const up = (id) => (reads.includes(`'${id}'`) ? { front: 1, comes: 1 } : {});
const shots = Object.keys(folders).flatMap((id) => [
  { name: id + '-1-looks-at-you', id, them: 1, front: 1, d: 0.75, deg: 0, stand: 1.6, fov: 34, ...up(id) },
  { name: id + '-2-face-0.6', id, them: 1, d: 0.6, deg: 0, stand: 1.6, fov: 34, ...up(id) },
  { name: id + '-3-face-0.9', id, them: 1, d: 0.9, deg: 30, stand: 1.6, fov: 30 },
  { name: id + '-4-neck', id, them: 1, d: 0.6, deg: 280, look: -0.12, eye: 0.08, fov: 40 },
  { name: id + '-9-looks-at-you-0.45', id, them: 1, front: 1, d: 0.45, deg: 0, stand: 1.6, fov: 40, ...up(id) },
  ...[0, 90, 180, 270].map((deg, i) => ({ name: `${id}-${5 + i}-whole-${deg}`, id, d: 2.6, deg, look: 0.9, eye: 1.6, fov: 46 })),
]).filter(({ name, id }) => !only || only.includes(name[id.length + 1]));
mkdirSync(out, { recursive: true });
writeFileSync(out + '/job.json', JSON.stringify({ out, modes: (process.env.MODES ?? 'day').split(','), folders, shots }));
execFileSync('node', [new URL('shoot-near.mjs', import.meta.url).pathname, out + '/job.json'], { stdio: 'inherit' });
