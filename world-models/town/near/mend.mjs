// What was seen on one light body after light.mjs was frozen is mended on that one alone, by what people/WHO/mend.mjs says: the frozen maker's own words are run once more with one place of them changed, and only the piece that is meant is
// taken from it. All else stays byte for byte what the frozen maker made; the file says itself what was done to it (mended), and has to be compared with the whole one anew (look). Whoever makes one of them anew mends it again: seal.mjs refuses it without.
//   node world-models/town/near/mend.mjs WHO FOLDER-OF-THE-WHOLE-FILE LIGHT OUT
// people/WHO/mend.mjs: what, its name; push: corners of the cloth, [their place, how far they go], metres; lit: [their place, which way they look, how much of the sky they have]; or words: [as light.mjs has it, as it is to be], or several of them, and take: the pieces that are new by it
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { lightFile, lightOne } from '../../../src/world/village/near-light.js';
import { LIGHT } from './seal.mjs';

const MADE = 'less[1].I = out_.skin;';
const pushed = (push = [], lit = []) => MADE + ` { const m = parts.cloth; const all = (at, what) => { let n = 0; for (let i = 0; i < m.n; i += 1) if (Math.hypot(...sub(at3(m.P, i), at)) < 0.0015) { what(i); n += 1; } return n > 0; };
  const met = [...${JSON.stringify(push)}.map(([at, by]) => all(at, (i) => by.forEach((v, e) => { m.P[i * 3 + e] += v; }))), ...${JSON.stringify(lit)}.map(([at, n, sky]) => all(at, (i) => { n.forEach((v, e) => { m.N[i * 3 + e] = v; }); m.sort[i * 2 + 1] = sky; }))]; said.push('MENDS ' + met.every(Boolean)); }`;

const [who, folder, from, out] = process.argv.slice(2);
const its = new URL('people/' + who + '/mend.mjs', import.meta.url);
if (!out || !existsSync(its)) { console.error('mend.mjs WHO FOLDER LIGHT OUT, and people/WHO/mend.mjs'); process.exit(2); }
const { what, push, lit, words = [MADE, pushed(push, lit)], take = ['body'] } = await import(its);
const open = (path) => { const b = readFileSync(path); return lightOne(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
const bytes = async (pieces) => Object.fromEntries(await Promise.all(Object.entries(pieces).map(async ([k, blob]) => [k, new Uint8Array(await blob.arrayBuffer())])));
const maker = readFileSync(new URL('light.mjs', import.meta.url), 'utf8');
const pairs = Array.isArray(words[0]) ? words : [words];
for (const [was] of pairs) if (maker.split(was).length !== 2) throw new Error('light.mjs no longer has one: ' + was);
const own = new URL('light-mend-' + process.pid + '.mjs', import.meta.url);
const dir = mkdtempSync(join(tmpdir(), 'mend-'));
try {
  writeFileSync(own, pairs.reduce((s, [was, is]) => s.replace(was, () => is), maker));
  // a body that came out too far off is made again with more triangles: the last one counts
  const told = execFileSync('node', [own.pathname, dir, who], { stdio: ['ignore', 'pipe', 'inherit'], env: { ...process.env, FOLDER: folder } }).toString();
  console.log(told.trim());
  if (words[0] === MADE && told.match(/MENDS \w+/g)?.at(-1) !== 'MENDS true') throw new Error('no corner where it was told');
  const { pieces, look, lookOf, mended, ...rest } = open(from);
  if (rest.by !== LIGHT || mended) throw new Error('not a file as the frozen maker made it');
  const again = open(join(dir, who + '.light'));
  const [mine, more] = [await bytes(pieces), await bytes(again.pieces)];
  const off = take.includes('body') ? { error: again.error, fringe: again.fringe, tress: again.tress } : {};
  writeFileSync(out, lightFile({ ...rest, ...off, mended: what, pieces: { ...mine, ...Object.fromEntries(take.map((k) => [k, more[k]])) } }));
  console.log('MENDED', who + ':', what + ', new:', take.join(', ') + '; alike besides:', Object.keys(mine).filter((k) => Buffer.compare(Buffer.from(mine[k]), Buffer.from(more[k])) === 0).join(', '));
} finally { rmSync(own, { force: true }); rmSync(dir, { recursive: true, force: true }); }
