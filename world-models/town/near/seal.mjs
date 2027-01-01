// What says that somebody near was made with the frozen tools and passed every gate, in the head of their own .near file ("made"), and that the tools are the frozen ones.
//   node seal.mjs tools                          exit 1 if a tool is not as TOOLS has it: changed since, or a new one. Nothing else may make anybody (TRIAL=1 in make-person.sh does, and says so in the file)
//   node seal.mjs freeze NAME                    writes TOOLS; then commit it and set the tag NAME on that commit
//   node seal.mjs made FILE.near SHEETS GATE.json        after pack.py, by make-person.sh: TRIAL=1 is written in too
//   node seal.mjs fit WHO FILE.near SHEETS       may it be installed: no trial, both gates passed, the sheets its own, the tools those of the tag, and looked at
//   node seal.mjs put WHO FILE.near FOLDER [THERE]       the finished file, with the sums of the four squeezed pictures in FOLDER, 800 kB and 1.2 ms at most. THERE: the folder of who is installed now
// person.json, "seen": the sum (shasum FILE.near) of exactly the file that was looked at in shoot-seen.mjs's pictures. No number tells whether eyes, lips and a face are alive: only the lead writes it, and
// whoever is made again has another sum, and is looked at again. "timed": the sum of the file their "cost" was measured of (set-cost.mjs). If that is another one, the cost is good for now where the
// one that is there has as many triangles, within 2 in a hundred, and "costFrom" in the file says whose it is: they are to be timed again before all of it goes on line.
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { gunzipSync, gzipSync } from 'node:zlib';

export const SHEETS = ['cloth', 'cloth-n', 'skin', 'skin-n'];
export const [MOST, DEAREST] = [800_000, 1.2];      // bytes, the file and its pictures; milliseconds at 0.6 m
const HERE = new URL('./', import.meta.url);
export const sum = (bytes) => createHash('sha1').update(bytes).digest('hex');
const ofFile = (path) => sum(readFileSync(path));

// what makes somebody, or lets them through; not what only takes pictures or times of them
const makers = () => readdirSync(HERE).filter((f) => /\.(py|sh|mjs)$/.test(f) && !/^(shoot|check-(come|two|all)|set-cost|stamp)/.test(f)).sort();
export function tools() {
  const said = existsSync(new URL('TOOLS', HERE)) ? JSON.parse(readFileSync(new URL('TOOLS', HERE))) : { name: null, files: {} };
  const now = Object.fromEntries(makers().map((f) => [f, ofFile(new URL(f, HERE))]));
  return { name: said.name, now, other: [...new Set([...Object.keys(now), ...Object.keys(said.files)])].filter((f) => now[f] !== said.files[f]) };
}

export function opened(bytes) {
  const raw = bytes[0] === 0x1f ? gunzipSync(bytes) : bytes;
  const long = raw.readUInt32LE(0);
  return { doc: JSON.parse(raw.subarray(4, 4 + long)), data: raw.subarray(4 + long) };
}
export function closed({ doc, data }) {
  const text = JSON.stringify(doc);
  const head = Buffer.from(text + ' '.repeat((4 - (Buffer.byteLength(text) % 4)) % 4));
  const size = Buffer.alloc(4);
  size.writeUInt32LE(head.length);
  return gzipSync(Buffer.concat([size, head, data]), { level: 9 });
}

// how much there is of them to draw: triangles, and locks of hair
const drawn = ({ meshes, hair }) => [meshes.reduce((n, m) => n + m.faces, 0), hair.locks];
const like = (a, b) => drawn(a).every((n, i) => Math.abs(n - drawn(b)[i]) <= 0.02 * drawn(b)[i]);
export const isSeen = (said, file) => typeof said === 'string' && said.length === 40 && said === file;

// Why somebody in folder may not be there, as a list of words: none, if all is well
export function wrong(who, folder) {
  const { doc, data } = opened(readFileSync(new URL(who + '.near', folder)));
  const { made } = doc;
  const files = SHEETS.map((n) => new URL(`${who}-${n}.avif`, folder));
  const size = [new URL(who + '.near', folder), ...files].reduce((n, f) => n + (existsSync(f) ? statSync(f).size : 0), 0);
  return [
    !made && 'no seal: it did not come through install.sh',
    made?.trial && 'made on trial',
    made && !made.tools && 'no frozen tools',
    made && !made.passed && 'the gate has not passed it',
    made && !made.seen && 'nobody has looked at them',
    made && made.data !== sum(data) && 'its shape is not the one that passed',
    ...files.map((f, i) => (!existsSync(f) ? 'no ' + SHEETS[i] : made && made.sheets?.[SHEETS[i]] !== ofFile(f) && SHEETS[i] + ' is another picture than the one it was sealed with')),
    !(doc.cost?.length === 3) && 'nobody has measured what it costs',
    doc.cost?.[0] > DEAREST && doc.cost[0] + ' ms at 0.6 m',
    size > MOST && Math.round(size / 1000) + ' kB',
  ].filter(Boolean);
}

function run([what, ...rest]) {
  const fail = (...words) => { console.error(...words); process.exit(1); };
  const { name, now, other } = tools();
  if (what === 'freeze') {
    writeFileSync(new URL('TOOLS', HERE), JSON.stringify({ name: rest[0], files: now }, null, 1) + '\n');
    console.log(Object.keys(now).length, 'tools frozen as', rest[0]);
  } else if (what === 'tools') {
    if (other.length) fail('these tools are not those of', name ?? 'any freeze', '-', other.join(', '));
    console.log('the tools are those of', name);
  } else if (what === 'made') {
    const [file, sheets, gate] = rest;
    const { doc, data } = opened(readFileSync(file));
    const trial = Boolean(process.env.TRIAL);
    if (!trial && other.length) fail('tools changed while they were made:', other.join(', '));
    doc.made = { tools: trial ? null : name, ...(trial && { trial }), passed: JSON.parse(readFileSync(gate)).passed, data: sum(data), sheets: Object.fromEntries(SHEETS.map((n) => [n, ofFile(`${sheets}/${n}.png`)])) };
    writeFileSync(file, closed({ doc, data }));
    console.log('SEALED', file, trial ? 'on trial' : name);
  } else if (what === 'fit') {
    const [who, file, sheets] = rest;
    const { made } = opened(readFileSync(file)).doc;
    if (!made) fail(who + ': no seal: make-person.sh has not made it');
    if (made.trial) fail(who + ': made on trial');
    if (!made.passed) fail(who + ': the gate has not passed it');
    const path = execFileSync('git', ['ls-files', '--full-name', 'TOOLS'], { cwd: fileURLToPath(HERE), encoding: 'utf8' }).trim();
    const tagged = execFileSync('git', ['show', made.tools + ':' + path], { cwd: fileURLToPath(HERE), encoding: 'utf8' });
    if (name !== made.tools || other.length || tagged !== readFileSync(new URL('TOOLS', HERE), 'utf8')) fail(who + ': the tools here are not those of the tag', made.tools, other.join(', '));
    for (const n of SHEETS) if (made.sheets[n] !== ofFile(`${sheets}/${n}.png`)) fail(who + ': ' + n + '.png is not the one it was made with');
    const { seen } = JSON.parse(readFileSync(new URL(`people/${who}/person.json`, HERE)));
    if (!isSeen(seen, ofFile(file))) fail(`${who}: "seen" in their person.json is ${seen ?? 'not there'}, and this file is ${ofFile(file)}: nobody has looked at it`);
    console.log(who + ': may be installed,', made.tools);
  } else if (what === 'put') {
    const [who, file, folder, there] = rest;
    const { doc, data } = opened(readFileSync(file));
    const { cost, timed } = JSON.parse(readFileSync(new URL(`people/${who}/person.json`, HERE)));
    doc.cost = cost;
    doc.made.seen = ofFile(file);
    if (timed !== ofFile(file)) {
      const old = `${there}/${who}.near`;
      if (!there || !existsSync(old)) fail(who + ': what they cost was not measured of this file: shoot-cost.mjs, then set-cost.mjs');
      const was = opened(readFileSync(old)).doc;
      if (!like(doc, was)) fail(`${who}: what they cost was measured of another file, with ${drawn(was).join(' triangles and ')} locks; this one has ${drawn(doc).join(' and ')}: shoot-cost.mjs, then set-cost.mjs`);
      doc.costFrom = was.costFrom ?? ofFile(old);
      console.log(who + ': to be timed again, the cost is that of', doc.costFrom.slice(0, 8));
    }
    doc.made.sheets = Object.fromEntries(SHEETS.map((n) => [n, ofFile(`${folder}/${who}-${n}.avif`)]));
    writeFileSync(`${folder}/${who}.near`, closed({ doc, data }));
    const faults = wrong(who, new URL('file://' + folder + '/'));
    if (faults.length) fail(who + ':', faults.join('; '));
    console.log(who + ': whole, sealed with', doc.made.tools);
  } else fail('seal.mjs tools | freeze | made | fit | put');
}
if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) run(process.argv.slice(2));
