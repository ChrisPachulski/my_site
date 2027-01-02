// What says that somebody near was made with the frozen tools and passed every gate, in the head of their own .near file ("made"), and that the tools are the frozen ones.
// The tools are of two kinds. What MAKES somebody (the scripts here, all but the other kind) is frozen in TOOLS and has a tag. The DOOR (the checks, this file, install.sh) may change by a commit of its own: a
// new check is run over who is there, and nobody is made again for it.
//   node seal.mjs tools                          exit 1 if a maker is not as TOOLS has it: changed since, or a new one. Nothing else may make anybody (TRIAL=1 in make-person.sh does, and says so in the file)
//   node seal.mjs freeze NAME                    writes TOOLS; then commit it and set the tag NAME on that commit
//   node seal.mjs made FILE.near SHEETS GATE.json        after pack.py, by make-person.sh: TRIAL=1 is written in too, and BEFORE=1 that they were made before there was a tag, by scripts of their own
//   node seal.mjs fit WHO FILE.near SHEETS       may it be installed: no trial, both gates passed, the sheets its own, made with the tools of one of the tags that are taken (TAKEN), and looked at
//   node seal.mjs look FILE.near SHEETS          the sum that "seen" has to be
//   node seal.mjs same A.near B.near             whether two files have the same shape, pose and colours, whatever their seals: for KEEP=1 in install.sh
//   node seal.mjs carry WHO FILE.near SHEETS     who was looked at when "seen" was the sum of the whole file: if it is that of this one, "seen" and the seal of who is installed are put into the new form
//   node seal.mjs put WHO FILE.near FOLDER [THERE]       the finished file, with the sums of the four squeezed pictures in FOLDER, 800 kB and 1.2 ms at most. THERE: the folder of who is installed now
//   node seal.mjs shade WHO corners|spot        where the shade of their wool is asked (near.js): at the corners, the old form, for who would take longer than there is with the new one. Their file, person.json, and the pair they are of
//   node seal.mjs pair TIMING.json               what two cost together (shoot-cost.mjs A+B, SAY=TIMING.json), put into src/world/village/pairs.js: only of the two files that are there, timed on the deathstar
// person.json, "seen": the sum of what was looked at in shoot-seen.mjs's pictures: the shape, the four sheets as they were painted, and of the file's head what has to do with their looks (pose, bones, dyes,
// eyes), not its seal nor what it costs. No number tells whether eyes, lips and a face are alive: only the lead writes it, and whoever comes out otherwise when made again is looked at again. "timed": the sum of the file their "cost" was measured of (set-cost.mjs). If that is another one, the cost is good for now where the
// one that is there has as many triangles, within 2 in a hundred, and "costFrom" in the file says whose it is: they are to be timed again before all of it goes on line.
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { gunzipSync, gzipSync } from 'node:zlib';
import { MEASURED, SPOT, TIME, asDrawn, hairShare } from '../../../src/world/village/one.js';
import { PAIRS } from '../../../src/world/village/pairs.js';
import { lightOne } from '../../../src/world/village/near-light.js';

export const SHEETS = ['cloth', 'cloth-n', 'skin', 'skin-n'];
export const CARD = /Radeon/;      // the deathstar's: another card's milliseconds are others
export const [MOST, DEAREST] = [800_000, TIME];      // bytes, the file and its pictures; milliseconds, at every distance that is timed: the page's own limit, which is moved in one.js alone
const HERE = new URL('./', import.meta.url);
export const sum = (bytes) => createHash('sha1').update(bytes).digest('hex');
const ofFile = (path) => sum(readFileSync(path));

// what makes somebody; not the door, nor what only takes pictures or times of them, nor light.mjs and mend.mjs, which work the light file out of a finished one. (TOOLS of near-tools-1 to -3 has some of the door's in it: they are not asked for)
const isMaker = (f) => !/^(shoot|check-|set-cost|stamp|seal|install|light|sizes|set-look|flip-look|mend)/.test(f);
const makers = () => readdirSync(HERE).filter((f) => /\.(py|sh|mjs)$/.test(f) && isMaker(f)).sort();
const differ = (a, b) => [...new Set([...Object.keys(a), ...Object.keys(b)])].filter((f) => isMaker(f) && a[f] !== b[f]);
export function tools() {
  const said = existsSync(new URL('TOOLS', HERE)) ? JSON.parse(readFileSync(new URL('TOOLS', HERE))) : { name: null, files: {} };
  const now = Object.fromEntries(makers().map((f) => [f, ofFile(new URL(f, HERE))]));
  return { name: said.name, now, other: differ(now, said.files) };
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

// what was looked at: painted are the sums of the four sheets before they were squeezed
export function look({ doc, data }, painted) {
  const { made, cost, costFrom, costHair, costSpot, shadeAt, ...head } = doc;
  return sum([JSON.stringify(head), sum(data), ...SHEETS.map((n) => painted[n])].join(' '));
}

// Whose seals are taken, by name: the order in which the tags were merged does not decide who is let in. A new tag is written in here.
export const TAKEN = ['near-tools-3', 'near-tools-4', 'near-tools-5', 'near-tools-6'];
// the makers of a list in one sum, for the seal: a name alone says nothing of what stood in the files
export const listed = (files) => sum(JSON.stringify(Object.entries(files).filter(([f]) => isMaker(f)).sort(([a], [b]) => (a < b ? -1 : 1))));
// Why somebody made so is not taken, or null. made: their seal; tree: tools(); listOf: the files of the TOOLS that a tag has, or null if there is no such tag.
// The makers here have to be those of the tag that TOOLS here is called by, whichever that is, and the seal has to be of a tag that is taken: a changed maker under an old name is refused, in the tree and in the seal.
export function untaken(made, { name, now, other }, listOf) {
  if (other.length) return 'the makers here are not those of ' + (name ?? 'any freeze') + ': ' + other.join(', ');
  for (const [tag, whose] of [[name, 'the makers here are called'], [made.tools, 'they are made with']]) {
    if (!TAKEN.includes(tag)) return whose + ' ' + (tag ?? 'nothing') + ', and only ' + TAKEN.join(', ') + ' are taken';
    if (!listOf(tag)) return 'there is no tag ' + tag + ' here to compare with';
  }
  const not = differ(now, listOf(name));
  if (not.length) return 'TOOLS here is called ' + name + ', but these are not the makers of that tag: ' + not.join(', ');
  if (made.by && made.by !== listed(listOf(made.tools))) return 'sealed as ' + made.tools + ', but with other makers than that tag has';
  return null;
}

// how much there is of them to draw: triangles, and locks of hair
const drawn = ({ meshes, hair }) => [meshes.reduce((n, m) => n + m.faces, 0), hair.locks];
const like = (a, b) => drawn(a).every((n, i) => Math.abs(n - drawn(b)[i]) <= 0.02 * drawn(b)[i]);
// what somebody costs is good for the hair that the page draws at each of the three distances, and for no other (shoot-cost.mjs says which it was)
export const drawnWith = (hair) => hair?.length === 3 && MEASURED.every((d, i) => Math.abs(hair[i] - hairShare(d)) < 0.01);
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
    made && !made.tools && !made.before && 'no frozen tools',
    made && !made.passed && 'the gate has not passed it',
    made && (!made.seen || !made.painted || made.seen !== look({ doc, data }, made.painted)) && 'nobody has looked at them as they are',
    made && made.data !== sum(data) && 'its shape is not the one that passed',
    ...files.map((f, i) => (!existsSync(f) ? 'no ' + SHEETS[i] : made && made.sheets?.[SHEETS[i]] !== ofFile(f) && SHEETS[i] + ' is another picture than the one it was sealed with')),
    !(doc.cost?.length === 3) && 'nobody has measured what it costs',
    doc.cost?.length === 3 && !drawnWith(doc.costHair) && 'timed with other hair than the page draws from there',
    ...(asDrawn(doc) ?? []).map((ms, i) => ms > DEAREST + 1e-9 && +ms.toFixed(3) + ' ms at ' + MEASURED[i] + ' m'),
    size > MOST && Math.round(size / 1000) + ' kB',
  ].filter(Boolean);
}

// Why the light file of somebody in folder (light.mjs) may not be there, in the words of wrong(): it has to be made of the very whole file that is there
export const OFF = 0.010;      // metres, body and cloth: more is a bad reduction
// what of a light file is drawn: its five pieces. "look", from how large a dot nobody can tell it from the whole one, was measured of those and of no others (lookOf, set-look.mjs)
export const drawnOf = (bytes) => sum(bytes.subarray(4 + bytes.readUInt32LE(0)));
// What makes the light files is frozen too, by its own sum, which every one of them carries: a change to it is written in here, and then all of them are made again and looked at again. Made with a setting of its own it is a trial.
export const LIGHT = '77ce0692ebcfb8b85851a2b80a64ade90c04d3c8';
export const lightMaker = () => (["FACES","SHEET","LEAN","PLACE","KEEP","WHOLE","FLAGS","LETS","REACH","NOBAKE","Q","NEED"].some((k) => process.env[k]) ? 'trial' : sum(['light.mjs', 'vendor/meshopt_simplifier.js'].map((f) => ofFile(new URL(f, HERE))).join(' ')));
// whose light file light.mjs alone does not make right: it has to carry the name of what people/WHO/mend.mjs mends on it (mend.mjs)
export const MENDS = { reader: 'fold on the left arm and left sleeve', speaker: 'fold on the belly', 'seller-b': 'beard', 'talk-a': 'colour of the head', 'talk-b': 'shape of the staff' };
export function wrongLight(who, folder) {
  const [light, whole] = ['.light', '.near'].map((end) => new URL(who + end, folder));
  if (!existsSync(whole)) return ['a light file of nobody who is there'];
  if (!existsSync(light)) return ['no light file: node world-models/town/near/light.mjs there ' + who];
  let it; const b = readFileSync(light); try { it = lightOne(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); } catch (e) { return ['the light file cannot be read: ' + e.message]; }
  return [it.by !== LIGHT && 'the light file was not made by the frozen light.mjs', it.mended !== MENDS[who] && (MENDS[who] ? 'the light file is as light.mjs makes it, and has to be mended: node world-models/town/near/mend.mjs ' + who : 'the light file says it was mended, and there is no such mend'), it.near !== ofFile(whole) && 'the light file was made of another whole one', !(it.error > 0 && it.error <= OFF) && 'the light body is ' + it.error + ' m off the whole one',
    !(it.look > 0) ? 'nobody has compared the light body with the whole one (look)' : it.lookOf !== drawnOf(b) && 'another light body was compared with the whole one (look) than this'].filter(Boolean);
}

// for how many of two the new shade is to be added to what they took together: not for who keeps the old one
const adding = (who, folder) => who.filter((name) => opened(readFileSync(new URL(name + '.near', folder))).doc.shadeAt !== 'corners').length;
// Why two may not be let in by what was measured of them together, in the words of wrong()
export function wrongPair({ who, near, at, cost, spot, adds = 2, card } = {}, folder) {
  const more = spot ? 0 : adds * SPOT;
  if (!(who?.length === 2 && who[0] !== who[1])) return ['not two people'];
  const file = (name) => new URL(name + '.near', folder);
  const numbers = Array.isArray(at) && Array.isArray(cost) && at.length === cost.length && [...at, ...cost].every((n) => Number.isFinite(n) && n > 0);
  return [
    ...who.map((name, i) => (!existsSync(file(name)) ? name + ' is not there' : near?.[i] !== ofFile(file(name)) && 'another ' + name + ' was timed than is there')),
    !spot && who.every((name) => existsSync(file(name))) && adds !== adding(who, folder) && 'the new shade is added for ' + adds + ' of them and not for ' + adding(who, folder),
    !CARD.test(card) && 'not timed on the deathstar: ' + card,
    !numbers && 'no milliseconds for every distance',
    numbers && !(at[0] <= 0.6 && at.at(-1) >= 2.2 && at.length > 2 && at.every((d, i) => !i || d > at[i - 1])) && 'not timed from 0.6 to 2.2 m',
    numbers && cost.some((ms, i) => i && ms > cost[i - 1]) && 'dearer from farther off',
    numbers && Math.max(...cost) + more > DEAREST + 1e-9 && +(Math.max(...cost) + more).toFixed(3) + ' ms together',
  ].filter(Boolean);
}

const listing = (pairs) => readFileSync(new URL('../../../src/world/village/pairs.js', HERE), 'utf8').replace(/export const PAIRS = [^]*$/, () => 'export const PAIRS = [\n' + pairs.map((p) => '  ' + JSON.stringify(p) + ',\n').join('') + '];\n');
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
    const before = Boolean(process.env.BEFORE);
    doc.made = { tools: trial || before ? null : name, ...(!trial && !before && { by: listed(now) }), ...(trial && { trial }), ...(before && { before }), passed: JSON.parse(readFileSync(gate)).passed, data: sum(data), sheets: Object.fromEntries(SHEETS.map((n) => [n, ofFile(`${sheets}/${n}.png`)])) };
    writeFileSync(file, closed({ doc, data }));
    console.log('SEALED', file, trial ? 'on trial' : name);
  } else if (what === 'fit') {
    const [who, file, sheets] = rest;
    const { made } = opened(readFileSync(file)).doc;
    if (!made) fail(who + ': no seal: make-person.sh has not made it');
    if (made.trial) fail(who + ': made on trial');
    if (!made.passed) fail(who + ': the gate has not passed it');
    if (made.before) {
      if (!process.env.KEEP) fail(who + ': made before there was a tag: only who is there already may stay so (KEEP=1)');
    } else {
      const path = execFileSync('git', ['ls-files', '--full-name', 'TOOLS'], { cwd: fileURLToPath(HERE), encoding: 'utf8' }).trim();
      const listOf = (tag) => { try { return JSON.parse(execFileSync('git', ['show', 'refs/tags/' + tag + ':' + path], { cwd: fileURLToPath(HERE), encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] })).files; } catch { return null; } };
      const why = untaken(made, { name, now, other }, listOf);
      if (why) fail(who + ':', why);
    }
    for (const n of SHEETS) if (made.sheets[n] !== ofFile(`${sheets}/${n}.png`)) fail(who + ': ' + n + '.png is not the one it was made with');
    const { seen } = JSON.parse(readFileSync(new URL(`people/${who}/person.json`, HERE)));
    const they = look(opened(readFileSync(file)), made.sheets);
    if (!isSeen(seen, they)) fail(`${who}: "seen" in their person.json is ${seen ?? 'not there'}, and they are ${they}: nobody has looked at them`);
    console.log(who + ': may be installed,', made.tools ?? 'made before there was a tag');
  } else if (what === 'look') {
    const it = opened(readFileSync(rest[0]));
    console.log(look(it, Object.fromEntries(SHEETS.map((n) => [n, ofFile(`${rest[1]}/${n}.png`)]))));
  } else if (what === 'same') {
    const [a, b] = rest.map((f) => look(opened(readFileSync(f)), {}));
    if (a !== b) fail('the one that is installed has another shape, pose or colours');
    console.log('the same as is installed');
  } else if (what === 'carry') {
    const [who, file, sheets] = rest;
    const person = new URL(`people/${who}/person.json`, HERE);
    const text = readFileSync(person, 'utf8');
    const { seen } = JSON.parse(text);
    if (seen !== ofFile(file)) fail(who + ': "seen" is not the sum of', file);
    const it = opened(readFileSync(file));
    const there = new URL(`../../../public/world/near/${who}.near`, HERE);
    const is = opened(readFileSync(there));
    for (const n of SHEETS) if (it.doc.made.sheets[n] !== ofFile(`${sheets}/${n}.png`)) fail(who + ': ' + n + '.png is not the one it was made with');
    const they = look(it, it.doc.made.sheets);
    if (is.doc.made?.seen !== seen || look(is, it.doc.made.sheets) !== they) fail(who + ': who is installed is not who was looked at');
    Object.assign(is.doc.made, { seen: they, painted: it.doc.made.sheets });
    writeFileSync(there, closed(is));
    writeFileSync(person, text.replace(seen, they));
    console.log(who + ': seen is', they);
  } else if (what === 'put') {
    const [who, file, folder, there] = rest;
    const { doc, data } = opened(readFileSync(file));
    const { cost, costHair, costSpot, shadeAt, timed } = JSON.parse(readFileSync(new URL(`people/${who}/person.json`, HERE)));
    doc.cost = cost;
    doc.costHair = costHair;
    if (costSpot) doc.costSpot = costSpot;
    if (shadeAt) doc.shadeAt = shadeAt;
    doc.made.painted = doc.made.sheets;
    doc.made.seen = look({ doc, data }, doc.made.painted);
    const old = `${there}/${who}.near`;
    const before = there && existsSync(old) ? opened(readFileSync(old)) : null;
    const same = !!before?.doc.made?.painted && !before.doc.costFrom && look(before, before.doc.made.painted) === doc.made.seen;      // the very one that is there, by the sheets it was painted with itself
    if (timed !== ofFile(file) && !same) {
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
  } else if (what === 'shade') {
    const [who, where] = rest;
    if (!['corners', 'spot'].includes(where)) fail('seal.mjs shade WHO corners|spot');
    const there = new URL('../../../public/world/near/' + who + '.near', HERE);
    const was = ofFile(there);
    const it = opened(readFileSync(there));
    const person = new URL(`people/${who}/person.json`, HERE);
    const text = readFileSync(person, 'utf8').replace(/,?\s*"shadeAt": "\w+"/, '');
    delete it.doc.shadeAt;
    if (where === 'corners') it.doc.shadeAt = where;
    writeFileSync(there, closed(it));
    writeFileSync(person, where === 'spot' ? text : text.replace(/\s*\}\s*$/, () => ',\n  "shadeAt": "corners"\n}\n'));
    // the pair they are of was timed of the same shape: it goes on with the file as it is now
    const all = PAIRS.map((p) => { const i = p.who.indexOf(who); if (i < 0) return p; if (p.spot || p.near[i] !== was) fail(who + ': the pair was timed of another file, or with the new shade: time it again'); const { card, adds: _, ...rest_ } = p; return { ...rest_, near: p.near.map((s, j) => (j === i ? ofFile(there) : s)), adds: adding(p.who, new URL('./', there)), card }; });
    writeFileSync(new URL('../../../src/world/village/pairs.js', HERE), listing(all));
    console.log(who + ': the shade is asked at the', where === 'spot' ? 'spot' : 'corners', '- now make the light file again (light.mjs)');
  } else if (what === 'pair') {
    const it = JSON.parse(readFileSync(rest[0]));
    const faults = wrongPair(it, new URL('../../../public/world/near/', HERE));
    if (faults.length) fail((it.who ?? []).join(' and ') + ':', faults.join('; '));
    const list = PAIRS.filter(({ who }) => !(it.who.includes(who[0]) && it.who.includes(who[1])));
    const taken = list.find(({ who }) => who.some((name) => it.who.includes(name)));
    if (taken) fail('one of them is timed with another already:', taken.who.join(' and '));
    const { who, near, at, cost, spot, adds, card } = it;
    writeFileSync(new URL('../../../src/world/village/pairs.js', HERE), listing([...list, { who, near, at, cost, ...(spot && { spot }), ...(adds !== undefined && { adds }), card }]));
    console.log(who.join(' and ') + ':', cost.join(' / '), 'ms at', at.join(' / '), 'm');
  } else fail('seal.mjs tools | freeze | made | fit | look | same | carry | put | shade | pair');
}
if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) run(process.argv.slice(2));
