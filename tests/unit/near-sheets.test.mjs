// How large the pictures of somebody near are on the card (src/world/village/sheets.js).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { FULL, PICTURES, bytes, fitting, mayGrow, nearest, next, opening, purse, sideFor } from '../../src/world/village/sheets.js';
import { heading, needed, stock, wanted } from '../../src/world/village/one.js';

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
  assert.equal(mayGrow({ ...at, dot: 0.011, seen: true }), false, 'too late to be put in unseen: then it opens little by little');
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
  assert.equal(p.asks(last, { soon: 20, least: 10, most: 20, fixed: false }), 10, 'the last has its least before the first has all it would like');
  assert.equal(p.asks(near, { soon: 1, least: 10, most: 95, fixed: false }), 80);
  p.asks(near, null);
  assert.equal(p.asks(far, { soon: 9, least: 10, most: 80, fixed: true }), 80);
  const q = purse(30);
  const [a, b, c] = [{}, {}, {}];
  q.asks(a, { soon: 5, least: 10, most: 10, fixed: false });
  q.asks(c, { soon: 9, least: 10, most: 10, fixed: true });
  assert.equal(q.asks(b, { soon: 7, least: 10, most: 10, fixed: false }), 0, 'no room for a third, and whoever could be seen to go stays');
  assert.equal(q.asks(c, { soon: 9, least: 10, most: 10, fixed: true }), 10);
});
test('the largest picture gives way first, and none below its least', () => {
  assert.deepEqual(fitting([2048, 1024, 2048, 256], [512, 256, 256, 256], bytes(1024) * 3 + bytes(256)), [1024, 1024, 1024, 256]);
  assert.deepEqual(fitting([2048, 2048], [512, 256], 0), [512, 256]);
});

test('the purse says when more is held than there is room for, by who needs it no longer', () => {
  const money = purse(100);
  const [a, b] = [{}, {}];
  money.asks(a, { soon: 1, least: 10, most: 10, holds: 80 });
  assert.equal(money.over(), false);
  money.asks(b, { soon: 2, least: 10, most: 40, holds: 30 });
  assert.equal(money.over(), true);
  money.asks(a, { soon: 1, least: 10, most: 10, holds: 20 });
  assert.equal(money.over(), false);
});

// Forty people, as many as are to come, and ten megabytes each: none of this rests on all of them having room. Two are made ready at a time, three seconds each, as check-ready.mjs finds it in the page.
test('with forty people and room for some, whoever has no room is far off, at a walk, a jog and a run', () => {
  const [LENS, TALL] = [(70 * Math.PI) / 180, 1080];
  let n = 5;
  const chance = () => { n = (n * 16807) % 2147483647; return n / 2147483647; };
  for (const [room, farther] of [[250e6, 0], [400e6, 10]]) for (const pace of [9, 18, 30]) {
    const people = Array.from({ length: 40 }, () => ({ x: -45 + 90 * chance(), z: 20 + 115 * chance(), from: needed(0.004 + 0.0035 * chance(), LENS, TALL) }));
    const [money, opens, go] = [purse(room), stock(2), heading()];
    let [at, t, least, most] = [{ x: 0, z: 17 }, 0, Infinity, 0];
    const frame = () => {
      t += 1 / 30;
      const way = go(at.x, at.z, t);
      let used = 0;
      for (const p of people) {
        const far = Math.hypot(p.x - at.x, p.z - at.z);
        const by = wanted(p.x - at.x, p.z - at.z, way, p.from);
        p.now = { soon: by * (p.ready || p.coming ? 0.7 : 1), least: 10e6, most: 10e6 + 72e6 * Math.min(1, (9 / far) ** 2), fixed: false };
        const has = money.asks(p, p.now);
        const turn = opens.asks(p, has && !p.ready ? by : Infinity, !!p.coming);
        if (!has) [p.ready, p.coming] = [false, 0];
        else if (!p.ready && !p.coming && turn) p.coming = t;
        if (p.coming && t - p.coming > 3) [p.ready, p.coming] = [true, 0];
        if (!has && t > 1) least = Math.min(least, far - p.from);
      }
      for (const p of people) used += money.asks(p, p.now);           // once all have said where they are
      most = Math.max(most, used);
    };
    for (let i = 0; i < 900; i += 1) frame();                        // half a minute on the steps
    for (let k = 0; k < 24; k += 1) {                                 // then from one to another, and a second with each
      const to = people[Math.floor(chance() * 40)];
      const [x, z] = [at.x, at.z];
      const long = Math.hypot(to.x - x, to.z - z);
      for (let d = 0; d < long - 1.8; d += pace / 30) { at = { x: x + ((to.x - x) * d) / long, z: z + ((to.z - z) * d) / long }; frame(); }
      for (let i = 0; i < 30; i += 1) frame();
    }
    assert.ok(least >= farther, room / 1e6 + ' MB at ' + pace + ' m/s: no room for somebody ' + least.toFixed(1) + ' m beyond where it would be seen');
    assert.ok(most <= room + 1, 'used ' + most);
  }
});

test('a picture that came too late opens about a level in a second, never by a leap, and at once where nobody looks', () => {
  assert.equal(opening(3, 0.5, false), 0);
  let [closed, t, worst] = [3, 0, 0];
  while (closed > 0) { const next_ = opening(closed, 1 / 60, true); worst = Math.max(worst, closed - next_); closed = next_; t += 1 / 60; }
  assert.ok(Math.abs(t - 3) < 0.1 && worst < 0.02);
  assert.ok(opening(3, 20, true) >= 2.9, 'a page that stood still for a while does not open them all in one picture');
  assert.equal(opening(3, 0, true), 3);
  assert.equal(opening(0, 1, true), 0);
});

test('the large pictures go to whoever the visitor is soonest beside, and the bodies as before to whoever must be whole soonest', () => {
  const q = (soon, there) => ({ soon, there, least: 10, most: 80, fixed: false, holds: 0 });
  const money = purse(200);
  const ids = [['beside', q(1, 12)], ['ahead', q(2, 2)], ['aside', q(1.5, 9)]];
  for (const [id, now] of ids) money.asks(id, now);
  assert.deepEqual(ids.map(([id, now]) => money.asks(id, now)), [40, 80, 80]);
  const old = purse(200);
  for (const [id, now] of ids) old.asks(id, { ...now, there: undefined });
  assert.deepEqual(ids.map(([id, now]) => old.asks(id, { ...now, there: undefined })), [80, 40, 80]);
  const tight = purse(20);                                            // room for the least of one alone: by soon, whoever is beside the way
  for (const [id, now] of ids) tight.asks(id, now);
  assert.deepEqual(ids.map(([id, now]) => tight.asks(id, now) > 0), [true, false, false]);
});
