// How large the pictures of somebody near are on the card (src/world/village/sheets.js).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { FULL, PICTURES, bytes, fitting, mayGrow, nearest, next, purse, sideFor } from '../../src/world/village/sheets.js';

const FROM = [0.004, 0.012, 0.03];                                     // metres to a dot, from which 1024, 512 and 256 will do
test('a picture is as small as its numbers allow, never under its least, and whole for whoever has none', () => {
  assert.deepEqual([0.001, 0.004, 0.011, 0.02, 0.05].map((dot) => sideFor({ from: FROM }, dot)), [2048, 1024, 1024, 512, 256]);
  assert.equal(sideFor({ from: FROM }, 0.05, 512), 512);
  assert.equal(sideFor(undefined, 0.05), FULL);
  assert.deepEqual([0.001, 0.005, 0.02, 0.05].map((dot) => sideFor({ full: 1024, from: FROM }, dot)), [1024, 512, 256, 256], 'a file that is smaller itself');
});
test('whoever has numbers needs a dot no smaller for a smaller picture', () => {
  for (const f of readdirSync('public/world/near').filter((q) => q.endsWith('.light'))) {
    const b = readFileSync('public/world/near/' + f);
    const { sheets } = JSON.parse(b.subarray(4, 4 + b.readUInt32LE(0)));
    if (!sheets) continue;
    for (const k of PICTURES) {
      const { full, from } = sheets[k];
      assert.ok(from.length === 3 && from[0] >= 0 && from[0] <= from[1] && from[1] <= from[2], f + ' ' + k + ' ' + from);
      const avif = readFileSync('public/world/near/' + f.slice(0, -6) + '-' + k + '.avif');
      assert.equal(avif.readUInt32BE(avif.indexOf('ispe') + 8), full, f + ' ' + k + ': the file is not as wide as it says');
    }
  }
});
test('a larger picture is asked for before it is needed, and is put in only while nobody could see it', () => {
  const at = { has: 512, sheet: { from: FROM }, dot: 0.013, later: 0.002 };
  assert.deepEqual(next(at), { ask: 2048, load: true, cut: 0 });
  assert.equal(mayGrow({ ...at, seen: true }), true);
  assert.equal(mayGrow({ ...at, dot: 0.011, seen: true }), false, 'too late: it would sharpen before their eyes');
  assert.equal(mayGrow({ ...at, dot: 0.011, seen: false }), true);
  assert.equal(next({ has: 2048, sheet: { from: FROM }, dot: 0.005, later: 0.005 }).cut, 0, 'one step too large stays');
  assert.equal(next({ has: 2048, sheet: { from: FROM }, dot: 0.03, later: 0.03 }).cut, 512);
});
test('how near somebody is passed', () => {
  assert.equal(nearest(3, 40, { x: 0, z: 9 }, 10), 3);
  assert.equal(nearest(0, 40, { x: 0, z: 9 }, 2), 22);
  assert.equal(nearest(0, -5, { x: 0, z: 9 }, 2), 5, 'who was passed comes no nearer');
  assert.equal(nearest(3, 4, { x: 0, z: 0 }, 2), 5);
});
test('whoever is wanted first has what they like, who is whole in view keeps the least, and nobody later keeps them out', () => {
  const p = purse(100);
  const [far, near, last] = [{}, {}, {}];
  assert.equal(p.asks(far, { soon: 9, least: 10, most: 80, fixed: true }), 80);
  assert.equal(p.asks(near, { soon: 1, least: 10, most: 95, fixed: false }), 90);
  assert.equal(p.asks(far, { soon: 9, least: 10, most: 80, fixed: true }), 10);
  assert.equal(p.asks(last, { soon: 20, least: 10, most: 20, fixed: false }), 0);
  p.asks(near, null);
  assert.equal(p.asks(far, { soon: 9, least: 10, most: 80, fixed: true }), 80);
});
test('the largest picture gives way first, and none below its least', () => {
  assert.deepEqual(fitting([2048, 1024, 2048, 256], [512, 256, 256, 256], bytes(1024) * 3 + bytes(256)), [1024, 1024, 1024, 256]);
  assert.deepEqual(fitting([2048, 2048], [512, 256], 0), [512, 256]);
});
