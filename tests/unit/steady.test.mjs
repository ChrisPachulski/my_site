import test from 'node:test';
import assert from 'node:assert/strict';
import { createSteady, STEPS, SLOW_MS, DOWN_MS } from '../../src/world/steady.js';

// A visitor on a machine: cost(ratio, now) is what a frame takes there. moving(now) says whether they move. Frames come every 16 ms, or as slowly as they cost; or every beat.
function walk(steady, { from = 0, ms, cost, moving = () => true, free = () => true, reads = () => false, script = 0, beat = 0 }) {
  let changes = 0;
  let was = steady.ratio;
  let now = from;
  while (now < from + ms) {
    const moves = moving(now);
    const ratio = steady.next(now, moves, free(now), reads(now));
    if (ratio !== was) changes += 1;
    was = ratio;
    const took = cost(ratio, now);
    now += beat || Math.max(16, took);
    if (moves && free(now)) steady.took(now, took, ratio, script);
  }
  return { now, changes, ratio: steady.ratio };
}
const pixels = (full, rest = 0.3) => (ratio) => full * (rest + (1 - rest) * (ratio / 2) ** 2);
const fresh = (top = 2) => { const s = createSteady(); s.screen(top, 0); return s; };

test('a machine that keeps up keeps every pixel', () => {
  assert.deepEqual(walk(fresh(), { ms: 60000, cost: pixels(SLOW_MS - 1) }).changes, 0);
});

test('nor does one whose card takes its time and misses no frame', () => {
  assert.equal(walk(fresh(), { ms: 60000, cost: () => 17, beat: 16.7 }).changes, 0);
});

test('one that does not gives way after a while, to the floor and no lower, and stays there', () => {
  const s = fresh();
  assert.equal(walk(s, { ms: 1500, cost: pixels(30) }).ratio, 2, 'the first moment does not count');
  const r = walk(s, { from: 1500, ms: 60000, cost: pixels(30) });
  assert.equal(r.ratio, STEPS.at(-1));
  assert.equal(r.changes, 1);
});

test('single long frames change nothing', () => {
  let n = 0;
  assert.equal(walk(fresh(), { ms: 30000, cost: () => ((n += 1) % 12 ? 9 : 300) }).changes, 0);
});

test('the picture is whole at rest, and what was learnt is taken up again with the next move', () => {
  const s = fresh();
  walk(s, { ms: 5000, cost: pixels(30) });
  assert.equal(s.owed, true);
  walk(s, { from: 5000, ms: 500, cost: pixels(30), moving: () => false });
  assert.equal(s.ratio, 2);
  assert.equal(s.owed, false);
  walk(s, { from: 5500, ms: 300, cost: pixels(30) });
  assert.equal(s.ratio, 1.5);
});

test('a panel or a post makes it whole at once', () => {
  const s = fresh();
  walk(s, { ms: 5000, cost: pixels(30) });
  assert.equal(s.next(5001, true, true, true), 2);
});

test('who walks and stands by turns sees it go down no oftener than every DOWN_MS', () => {
  const s = fresh();
  const falls = [];
  let was = 2;
  for (let now = 0; now < 60000; now += 30) {
    const moves = now % 1500 < 900;
    const ratio = s.next(now, moves, true);
    if (ratio < was) falls.push(now);
    was = ratio;
    if (moves) s.took(now, 30, ratio);
  }
  assert.ok(falls.length > 5);
  for (const [i, t] of falls.slice(1).entries()) assert.ok(t - falls[i] >= DOWN_MS, t - falls[i] + ' ms');
});

test('it does not hunt: a cost near the line, or one that swings, changes it a few times in five minutes', () => {
  for (const full of [15, 16, 17, 18, 20, 22, 25]) assert.ok(walk(fresh(), { ms: 300000, cost: pixels(full) }).changes <= 2, full + ' ms');
  const swing = walk(fresh(), { ms: 300000, cost: (ratio, now) => pixels(Math.floor(now / 6000) % 2 ? 24 : 7)(ratio) });
  assert.ok(swing.changes <= 40, swing.changes + ' changes');
});

test('with clear room it comes back up', () => {
  const s = fresh();
  walk(s, { ms: 5000, cost: pixels(30) });
  assert.equal(walk(s, { from: 5000, ms: 15000, cost: pixels(8) }).ratio, 2);
});

test('nothing gives way while something is built, where the page is what is slow, when held, or on a screen of one pixel', () => {
  assert.equal(walk(fresh(), { ms: 20000, cost: pixels(40), free: () => false }).changes, 0);
  assert.equal(walk(fresh(), { ms: 20000, cost: pixels(40), script: 35 }).changes, 0);
  assert.equal(walk(fresh(1), { ms: 20000, cost: () => 40 }).changes, 0);
  const s = fresh();
  walk(s, { ms: 5000, cost: pixels(30) });
  s.hold(2);
  assert.equal(walk(s, { from: 5000, ms: 20000, cost: pixels(40) }).ratio, 2);
});
