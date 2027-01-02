// node scripts/add-film.mjs <id> <file.mp4> [...<id> <file>] [--silent id] : names a film by its hash, puts it in public/films/
// and writes src/content/films.json. The file itself goes to the repository's "films" release:
//   gh release upload films public/films/<name>
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import process from 'node:process';

const root = fileURLToPath(new URL('../', import.meta.url)), list = root + 'src/content/films.json';
const films = JSON.parse(readFileSync(list, 'utf8')), args = process.argv.slice(2);
mkdirSync(root + 'public/films', { recursive: true });
for (let i = 0; i + 1 < args.length; i += 2) {
  if (args[i] === '--silent') { films[args[i + 1]].silent = true; continue; }
  const [id, from] = [args[i], args[i + 1]], bytes = readFileSync(from), sha256 = createHash('sha256').update(bytes).digest('hex');
  const seconds = Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', from], { encoding: 'utf8' }));
  const file = id + '-' + sha256.slice(0, 8) + '.mp4';
  copyFileSync(from, root + 'public/films/' + file);
  films[id] = { file, sha256, bytes: bytes.length, seconds: Math.round(seconds * 10) / 10 };
}
writeFileSync(list, JSON.stringify(films, null, 2) + '\n');
