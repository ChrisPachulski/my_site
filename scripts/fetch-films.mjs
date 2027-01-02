// The films are too large for git. Before a build this brings each one src/content/films.json names, and that
// public/films/ does not hold, from the repository's "films" release. A missing or changed film fails the build, so
// Netlify keeps serving the last good release.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url)), FROM = 'https://github.com/ChrisPachulski/my_site/releases/download/films/';
const films = Object.values(JSON.parse(readFileSync(root + 'src/content/films.json', 'utf8')));
mkdirSync(root + 'public/films', { recursive: true });
const todo = films.filter((f) => !existsSync(root + 'public/films/' + f.file)), had = films.length - todo.length, count = todo.length;
async function bring({ file, sha256 }) {
  const response = await fetch(FROM + file, { signal: AbortSignal.timeout(120000) });
  if (!response.ok) throw new Error('film ' + file + ': ' + response.status);
  const bytes = Buffer.from(await response.arrayBuffer());
  if (createHash('sha256').update(bytes).digest('hex') !== sha256) throw new Error('film ' + file + ' differs from films.json');
  writeFileSync(root + 'public/films/' + file + '.part', bytes);
  renameSync(root + 'public/films/' + file + '.part', root + 'public/films/' + file);
}
await Promise.all(Array.from({ length: 4 }, async () => { while (todo.length) await bring(todo.shift()); }));
console.log('films: ' + count + ' fetched, ' + had + ' here already');
