// The pictures somebody near is looked at in before they are installed, always the same ones, each with the first eight of the file's sum in its corner:
//   DEV=<address> node world-models/town/near/shoot-seen.mjs OUT WHO=FOLDER [WHO=FOLDER ...]      FOLDER: hd-out/WHO, with near/ and sheets/; WHO alone: as they are installed. MODES=day,night
// The face from 0.6 and 0.9 m and a standing visitor's eye; straight before them at 0.75 and at 0.45 m while they look at him; the neck from 280 degrees; all of them from four sides. By day, in their own place.
// And from 0.5 m what those nine did not show (a wrist through the cloth, a seam down an arm, a stiff fold): a and b their upper arms straight from the side, c and d their wrists, e and f the neck under each ear, g the back of the shoulders, h the hem in front: L their left.
// They come together on a second sheet, OUT/WHO-sides-day.jpg: who is signed is signed on both.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
const [out, ...people] = process.argv.slice(2);
if (!people.length) { console.error('shoot-seen.mjs OUT WHO=FOLDER ...'); process.exit(2); }
const folders = Object.fromEntries(people.map((p) => p.split('=')).filter(([, folder]) => folder).map(([who, folder]) => [who, resolve(folder)]));
const ids = people.map((p) => p.split('=')[0]);
const only = process.env.SHOTS?.split(',');      // SHOTS=1,9 takes those alone
// Who reads (figures.js, READS) looks up at one who has just come, for three seconds: 1, 2 and 9 are of that.
const reads = readFileSync(new URL('../../../src/world/village/figures.js', import.meta.url), 'utf8').match(/READS = new Set\(\[(.*?)\]\)/)[1];
const up = (id) => (reads.includes(`'${id}'`) ? { front: 1, comes: 1 } : {});
const SIDES = [['a', 'arm.L'], ['b', 'arm.R'], ['c', 'wrist.L', { eye: 0.12, fov: 38 }], ['d', 'wrist.R', { eye: 0.12, fov: 38 }], ['e', 'ear.L', { look: -0.03, fov: 42 }], ['f', 'ear.R', { look: -0.03, fov: 42 }], ['g', 'back', { fov: 58, eye: 0.05 }], ['h', 'hem', { eye: 0.34, look: 0.24 }]];
const shots = ids.flatMap((id) => [
  { name: id + '-1-looks-at-you', id, them: 1, front: 1, d: 0.75, deg: 0, stand: 1.6, fov: 34, ...up(id) },
  { name: id + '-2-face-0.6', id, them: 1, d: 0.6, deg: 0, stand: 1.6, fov: 34, ...up(id) },
  { name: id + '-3-face-0.9', id, them: 1, d: 0.9, deg: 30, stand: 1.6, fov: 30 },
  { name: id + '-4-neck', id, them: 1, d: 0.6, deg: 280, look: -0.12, eye: 0.08, fov: 40 },
  { name: id + '-9-looks-at-you-0.45', id, them: 1, front: 1, d: 0.45, deg: 0, stand: 1.6, fov: 40, ...up(id) },
  ...SIDES.map(([letter, part, more]) => ({ name: `${id}-${letter}-${part}`, id, part, d: 0.5, fov: 48, ...more })),
  ...[0, 90, 180, 270].map((deg, i) => ({ name: `${id}-${5 + i}-whole-${deg}`, id, d: 2.6, deg, look: 0.9, eye: 1.6, fov: 46 })),
]).filter(({ name, id }) => !only || only.includes(name[id.length + 1]));
mkdirSync(out, { recursive: true });
const modes = (process.env.MODES ?? 'day').split(',');
writeFileSync(out + '/job.json', JSON.stringify({ out, modes, folders, shots }));
execFileSync('node', [new URL('shoot-near.mjs', import.meta.url).pathname, out + '/job.json'], { stdio: 'inherit' });
for (const id of ids) for (const mode of modes) {
  const all = SIDES.map(([letter, part]) => `${out}/${id}-${letter}-${part}-${mode}.png`);
  if (!all.every((f) => existsSync(f))) continue;
  execFileSync('ffmpeg', ['-v', 'error', '-y', ...all.flatMap((f) => ['-i', f]), '-filter_complex', all.map((_, i) => `[${i}]scale=900:-1[s${i}]`).join(';') + ';' + all.map((_, i) => `[s${i}]`).join('') + 'xstack=inputs=8:layout=' + all.map((_, i) => `${(i % 4) * 900}_${Math.floor(i / 4) * 1000}`).join('|'), '-q:v', '3', `${out}/${id}-sides-${mode}.jpg`]);
}
