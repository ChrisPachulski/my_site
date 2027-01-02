// Nobody is met close by who did not come through the gates: world-models/town/near/install.sh is the only way into public/world/near.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { lightOne } from '../../src/world/village/near-light.js';
import { PAIRS } from '../../src/world/village/pairs.js';
import { AFAR, TIME } from '../../src/world/village/one.js';
import { DEAREST, LIGHT, MENDS, TAKEN, opened, closed, drawnWith, isSeen, lightMaker, listed, look, sum, tools, untaken, wrong, wrongLight, wrongPair } from '../../world-models/town/near/seal.mjs';

const folder = new URL('../../public/world/near/', import.meta.url);
for (const who of readdirSync(folder).filter((f) => f.endsWith('.near')).map((f) => f.slice(0, -5))) {
  test(`${who} is sealed, with the pictures they were sealed with`, () => assert.deepEqual(wrong(who, folder), []));
}

test('whoever is there whole is there light, made of that very file, and nobody is there light alone', () => {
  const names = (end) => readdirSync(folder).filter((f) => f.endsWith(end)).map((f) => f.slice(0, -end.length)).sort();
  assert.ok(names('.near').length > 0);
  assert.deepEqual(names('.light'), names('.near'));
  for (const who of names('.near')) assert.deepEqual(wrongLight(who, folder), [], who);
});

test('a light file that is missing, broken, of another whole file or too far off is refused', () => {
  const dir = mkdtempSync(join(tmpdir(), 'light-'));
  const there = pathToFileURL(dir + '/');
  const [whole, light] = ['talk-a.near', 'talk-a.light'].map((f) => readFileSync(new URL(f, folder)));
  const put = (a, b) => { writeFileSync(join(dir, 'talk-a.near'), a); writeFileSync(join(dir, 'talk-a.light'), b); return wrongLight('talk-a', there); };
  writeFileSync(join(dir, 'talk-a.near'), whole);
  assert.match(wrongLight('talk-a', there)[0], /no light file/);
  assert.deepEqual(put(whole, light), []);
  const it = opened(whole);
  assert.match(put(closed({ ...it, doc: { ...it.doc, cost: [1, 1, 1] } }), light)[0], /another whole one/);
  assert.match(put(whole, light.subarray(0, 5000))[0], /cannot be read/);
  const at = light.indexOf('"error":') + 8;
  const far = Buffer.from(light);
  far.write('0.0', at); far.write('9', at + 3);
  assert.match(put(whole, far)[0], /off the whole one/);
  const other = Buffer.from(light);
  other[other.length - 1] ^= 1;
  assert.match(put(whole, other)[0], /another light body was compared/);
  assert.deepEqual(wrongLight('nobody', there), ['a light file of nobody who is there']);
  rmSync(dir, { recursive: true });
});

test('what mends, measures or lets in makes nobody: none of it is asked for among the makers', () => {
  for (const f of ['mend.mjs', 'light.mjs', 'set-look.mjs', 'flip-look.py', 'seal.mjs', 'install.sh']) assert.ok(!(f in tools().now), f);
});

test('what makes the light files is the one that is frozen', () => assert.equal(lightMaker(), LIGHT));

test('a light file made by another light.mjs, or by none that is told, is refused, and one by the frozen one is not for that', () => {
  const dir = mkdtempSync(join(tmpdir(), 'light-'));
  const bytes = readFileSync(new URL('talk-a.light', folder));
  const { pieces, ...rest } = lightOne(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length));
  const as = (by) => { const text = Buffer.from(JSON.stringify({ ...rest, by, pieces: Object.fromEntries(Object.entries(pieces).map(([k, p]) => [k, p.size])) })); const long = Buffer.alloc(4); long.writeUInt32LE(text.length); return Buffer.concat([long, text, bytes.subarray(4 + bytes.readUInt32LE(0))]); };
  writeFileSync(join(dir, 'talk-a.near'), readFileSync(new URL('talk-a.near', folder)));
  const refused = (by) => { writeFileSync(join(dir, 'talk-a.light'), as(by)); return wrongLight('talk-a', pathToFileURL(dir + '/')).some((why) => /not made by the frozen light.mjs/.test(why)); };
  assert.equal(refused(LIGHT), false);
  for (const by of ['0'.repeat(40), 'trial', undefined]) assert.equal(refused(by), true, String(by));
  rmSync(dir, { recursive: true });
});

test('whose light file has to be mended is refused without that mend, and nobody else may say it was', async () => {
  const people = new URL('../../world-models/town/near/people/', import.meta.url);
  const told = {};
  for (const who of readdirSync(people)) if (existsSync(new URL(who + '/mend.mjs', people))) told[who] = (await import(new URL(who + '/mend.mjs', people))).what;
  assert.deepEqual(told, MENDS);
  const dir = mkdtempSync(join(tmpdir(), 'mend-'));
  const refused = (who, mended) => {
    const bytes = readFileSync(new URL(who + '.light', folder));
    const { pieces, ...rest } = lightOne(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length));
    delete rest.mended;
    const text = Buffer.from(JSON.stringify({ ...rest, ...(mended && { mended }), pieces: Object.fromEntries(Object.entries(pieces).map(([k, p]) => [k, p.size])) }));
    const long = Buffer.alloc(4);
    long.writeUInt32LE(text.length);
    writeFileSync(join(dir, who + '.near'), readFileSync(new URL(who + '.near', folder)));
    writeFileSync(join(dir, who + '.light'), Buffer.concat([long, text, bytes.subarray(4 + bytes.readUInt32LE(0))]));
    return wrongLight(who, pathToFileURL(dir + '/')).some((why) => /mend/.test(why));
  };
  assert.equal(refused('reader', MENDS.reader), false);
  assert.equal(refused('reader'), true);
  assert.equal(refused('reader', MENDS.speaker), true);
  assert.equal(refused('talk-a'), false);
  assert.equal(refused('talk-a', 'beard'), true);
  rmSync(dir, { recursive: true });
});

test('two are let in by what they cost together only where it was measured of the very files that are there', () => {
  for (const pair of PAIRS) assert.deepEqual(wrongPair(pair, folder), [], pair.who.join(' and '));
  const all = PAIRS.flatMap(({ who }) => who);
  assert.equal(new Set(all).size, all.length, 'nobody is in two pairs');
  const who = ['talk-a', 'talk-b'];
  const near = who.map((name) => sum(readFileSync(new URL(name + '.near', folder))));
  const good = { who, near, at: [0.6, 0.9, 2.2], cost: [1.2, 0.9, 0.5], spot: true, card: 'AMD Radeon' };
  assert.deepEqual(wrongPair(good, folder), []);
  for (const bad of [{ near: near.toReversed() }, { near: [near[0], sum(Buffer.from('another'))] }, { near: undefined }, { who: ['talk-a', 'nobody'] }, { who: ['talk-a', 'talk-a'] }, { card: 'Apple M4' }, { card: undefined }, { cost: [1.21, 0.9, 0.5] }, { cost: [0.9, 1, 0.5] }, { cost: [1, 0.5] }, { cost: [1, null, 0.5] }, { at: [0.9, 1.5, 2.2] }, { at: [0.6, 0.9, 1.5] }]) assert.notDeepEqual(wrongPair({ ...good, ...bad }, folder), [], JSON.stringify(bad));
});

test('only the very file that was looked at counts as seen', () => {
  const file = sum(Buffer.from('one'));
  assert.equal(isSeen(file, file), true);
  for (const said of [undefined, null, '', file.slice(0, 8), sum(Buffer.from('another'))]) assert.equal(isSeen(said, file), false);
});

test('a look holds for the same shape and sheets under another seal or cost, and for nothing else', () => {
  const sheets = { cloth: 'a', 'cloth-n': 'b', skin: 'c', 'skin-n': 'd' };
  const one = { doc: { pose: { head: [1, 2, 3] }, made: { tools: 'one' }, cost: [1, 1, 1] }, data: Buffer.from([1, 2, 3]) };
  const was = look(one, sheets);
  assert.equal(look({ ...one, doc: { ...one.doc, made: { tools: 'two' }, cost: [2, 2, 2], costFrom: 'x', costHair: [1, 1, 1], costSpot: true } }, sheets), was);
  assert.notEqual(look({ ...one, doc: { ...one.doc, pose: { head: [1, 2, 4] } } }, sheets), was);
  assert.notEqual(look({ ...one, data: Buffer.from([1, 2, 4]) }, sheets), was);
  assert.notEqual(look(one, { ...sheets, skin: 'e' }), was);
});

test('who was made with a tag that is taken is let in whichever of them stands here, and a changed maker under an old name is not', () => {
  const tags = Object.fromEntries(TAKEN.map((tag, i) => [tag, { 'body.py': 'same', 'hair.py': 'of ' + i }]));
  const listOf = (tag) => tags[tag] ?? null;
  const here = (name, files = tags[name], other = []) => ({ name, now: files, other });
  for (const tree of TAKEN) for (const made of TAKEN) {
    assert.equal(untaken({ tools: made }, here(tree), listOf), null, made + ' in a tree of ' + tree);
    assert.equal(untaken({ tools: made, by: listed(tags[made]) }, here(tree), listOf), null);
  }
  const changed = { ...tags['near-tools-4'], 'hair.py': 'changed' };
  // changed since the freeze; frozen again under the old name; sealed elsewhere by such makers
  assert.match(untaken({ tools: 'near-tools-4' }, here('near-tools-4', changed, ['hair.py']), listOf), /not those of near-tools-4: hair\.py/);
  assert.match(untaken({ tools: 'near-tools-4' }, here('near-tools-4', changed), listOf), /not the makers of that tag: hair\.py/);
  assert.match(untaken({ tools: 'near-tools-3' }, here('near-tools-4', { ...tags['near-tools-4'], 'new.py': 'x' }), listOf), /new\.py/);
  assert.match(untaken({ tools: 'near-tools-4', by: listed(changed) }, here('near-tools-6'), listOf), /other makers than that tag/);
  // no other names, and no tag that is not there
  for (const name of ['near-tools-2', 'near-tools-99', undefined, null]) {
    assert.match(untaken({ tools: name }, here('near-tools-6'), listOf), /are taken/);
    assert.match(untaken({ tools: 'near-tools-4' }, here(name, tags['near-tools-4']), listOf), /are taken/);
  }
  assert.match(untaken({ tools: 'near-tools-3' }, here('near-tools-4'), (tag) => (tag === 'near-tools-3' ? null : listOf(tag))), /no tag near-tools-3/);
  // the door's own files are no makers
  assert.equal(listed({ ...changed, 'seal.mjs': 'a', 'check-skin.mjs': 'b' }), listed(changed));
  assert.ok(TAKEN.includes(tools().name));
});

test('nobody is allowed to cost more than the others', () => {
  const people = new URL('../../world-models/town/near/people/', import.meta.url);
  const more = readdirSync(people).filter((who) => existsSync(new URL(who + '/person.json', people)) && 'allowed' in JSON.parse(readFileSync(new URL(who + '/person.json', people))));
  assert.deepEqual(more, []);
});

test('over the page\'s own limit at any of the three distances is refused', () => {
  assert.equal(DEAREST, TIME);
  const dir = mkdtempSync(join(tmpdir(), 'dear-'));
  const it = opened(readFileSync(new URL('talk-a.near', folder)));
  const said = (cost) => { writeFileSync(join(dir, 'talk-a.near'), closed({ ...it, doc: { ...it.doc, cost, costHair: [1, 1, 0.563], costSpot: true } })); return wrong('talk-a', pathToFileURL(dir + '/')).filter((w) => / ms at /.test(w)); };
  const [just, over, more] = [0, 0.01, 0.1].map((v) => +(TIME + v).toFixed(2));
  assert.deepEqual(said([just, just, just]), []);
  assert.deepEqual(said([just, over, 0.5]), [over + ' ms at 0.9 m']);
  assert.deepEqual(said([more, 1, over]), [more + ' ms at 0.6 m', over + ' ms at 2.2 m']);
  rmSync(dir, { recursive: true });
});

test('a cost is good only with the hair the page draws at each distance, and numbers by hand are not taken', () => {
  assert.equal(drawnWith([1, 1, 0.563]), true);
  for (const hair of [undefined, null, [], [0.563, 0.563, 0.563], [1, 1], [1, 1, 1]]) assert.equal(drawnWith(hair), false);
  const dir = mkdtempSync(join(tmpdir(), 'cost-'));
  const near = sum(readFileSync(new URL('talk-a.near', folder)));
  const good = { who: 'talk-a', near, at: [0.6, 0.9, 2.2], cost: [1, 0.9, 0.5], hair: [1, 1, 0.563], fills: [0.5, 0.4, 0.1], sides: [[0.5, 0.4, 0.3, 0.2, 0.3, 0.4, 0.4, 0.4], [0.4, 0.3, 0.3, 0.2, 0.3, 0.3, 0.3, 0.3], Array(8).fill(0.1)], far: [0.65, 0.9, 2.2], wide: [3, 4, 5], card: 'AMD Radeon' };
  const refused = (...words) => spawnSync(process.execPath, [fileURLToPath(new URL('../../world-models/town/near/set-cost.mjs', import.meta.url)), ...words], { encoding: 'utf8' });
  const file = join(dir, 'said.json');
  for (const [bad, why] of [[{ hair: undefined }, /how many of the hairs/], [{ hair: [0.563, 0.563, 0.563] }, /not what the page draws/], [{ near: 'another' }, /another file/], [{ wide: undefined }, /by turns/], [{ fills: [0.08, 0.1, 0.1] }, /did not look at them/], [{ sides: undefined }, /dearest side/], [{ fills: [0.35, 0.4, 0.1] }, /dearest side/], [{ far: undefined }, /a visitor can stand/], [{ fills: [0.05, 0.4, 0.1], sides: [[0.05, 0, 0, 0, 0, 0, 0, 0], [0.4, 0, 0, 0, 0, 0, 0, 0], Array(8).fill(0.1)], far: [0.65, 0.9, 2.2] }, /did not look at them/], [{ wide: [3, 4, 11] }, /10 % wide/], [{ card: 'Apple M4' }, /deathstar/], [{ who: 'talk-b' }, /who was timed/], [{ cost: [1, 1] }, /three numbers/]]) {
    writeFileSync(file, JSON.stringify({ ...good, ...bad }));
    const said = refused('talk-a', file);
    assert.equal(said.status, 1, JSON.stringify(bad));
    assert.match(said.stderr, why);
  }
  assert.match(refused('talk-a', '1.16', '0.88', '0.50').stderr, /no numbers by hand/);
  rmSync(dir, { recursive: true });
});

test('a file opened and closed again is the same', () => {
  const was = { doc: { who: 'nobody', cost: [1, 2, 3] }, data: Buffer.from([1, 2, 3, 4, 5]) };
  const now = opened(closed(was));
  assert.deepEqual(now.doc, was.doc);
  assert.deepEqual([...now.data], [...was.data]);
});

test('the same shape with other sheets is to be timed again, and says whose the cost is', () => {
  const dir = mkdtempSync(join(tmpdir(), 'put-'));
  const [there, folder_, made] = ['there', 'out', 'made'].map((n) => { const d = join(dir, n); mkdirSync(d); return d; });
  const it = opened(readFileSync(new URL('talk-a.near', folder)));
  const { made: was, ...doc } = it.doc;
  delete doc.costFrom;
  const sheets = { cloth: 'a', 'cloth-n': 'b', skin: 'c', 'skin-n': 'd' };
  for (const n of Object.keys(sheets)) writeFileSync(join(folder_, 'talk-a-' + n + '.avif'), n);
  const put = (painted) => {
    writeFileSync(join(there, 'talk-a.near'), closed({ data: it.data, doc: { ...doc, made: { ...was, painted, seen: look({ doc, data: it.data }, painted) } } }));
    writeFileSync(join(made, 'talk-a.near'), closed({ data: it.data, doc: { ...doc, made: { tools: was.tools, sheets } } }));
    spawnSync(process.execPath, [fileURLToPath(new URL('../../world-models/town/near/seal.mjs', import.meta.url)), 'put', 'talk-a', join(made, 'talk-a.near'), folder_, there]);
    return opened(readFileSync(join(folder_, 'talk-a.near'))).doc.costFrom;
  };
  assert.equal(put(sheets), undefined);
  assert.equal(put({ ...sheets, skin: 'e' }), sum(readFileSync(join(there, 'talk-a.near'))));
  rmSync(dir, { recursive: true });
});

test('what somebody costs from far off has been timed on a quiet card', () => {
  assert.ok(!AFAR.provisional, 'src/world/village/one.js, AFAR: still a rough number. Time it with world-models/town/near/shoot-far.mjs on a quiet card, put it in and take "provisional" out; until then nothing lands');
});
