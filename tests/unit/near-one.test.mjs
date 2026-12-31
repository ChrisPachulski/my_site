import assert from 'node:assert/strict';
import { test } from 'node:test';
import { amongFirst, closest, comesAndGoes, costs, risen } from '../../src/world/village/one.js';

const person = () => ({ woken: 0, wake() { this.woken += 1; } });
// somebody so many radians from the middle of a view one radian wide to each side
const at = (off, cost = 0.5, far = 2) => ({ off, half: 1, far, cost });
const settled = (place, all, t) => { for (const [who, now] of all) place.asks(who, now, t); return all.map(([who, now]) => place.asks(who, now, t)); };

test('two in view are both drawn close while the two together stay under the time', () => {
  const place = closest({ time: 1.2 });
  const [a, b] = [person(), person()];
  assert.deepEqual(settled(place, [[a, at(0.1, 0.55)], [b, at(0.4, 0.5)]], 0), [true, true]);
  assert.deepEqual(settled(place, [[a, at(0.1, 0.8)], [b, at(0.4, 0.5)]], 1), [true, false]);
  assert.ok(b.woken > 0);
});

test('where two do not fit the one nearer the middle of the view wins, whoever is nearer', () => {
  const place = closest({ time: 1.2 });
  const [a, b] = [person(), person()];
  assert.deepEqual(settled(place, [[a, at(0.9, 1.1, 0.7)], [b, at(0, 0.7, 0.9)]], 0), [false, true]);
});

test('whoever is outside the view does not count, however near', () => {
  const place = closest();
  const [a, b] = [person(), person()];
  assert.deepEqual(settled(place, [[a, at(2.5, 1.1, 0.5)], [b, at(0.3, 0.9)]], 0), [false, true]);
});

test('never more than two, and a third takes the place of the one furthest from the middle', () => {
  const place = closest();
  const all = [person(), person(), person()];
  assert.deepEqual(settled(place, all.map((p, i) => [p, at([0.2, 0.7, 0.4][i], 0.3)]), 0), [true, false, true]);
});

test('two as far from the middle as each other do not change places at every breath', () => {
  const place = closest({ step: 0.12 });
  const [a, b] = [person(), person()];
  settled(place, [[a, at(0.3, 1)], [b, at(0.35, 1)]], 0);
  for (const off of [0.25, 0.35, 0.2]) assert.deepEqual(settled(place, [[a, at(0.3, 1)], [b, at(off, 1)]], 1), [true, false]);
  assert.deepEqual(settled(place, [[a, at(0.3, 1)], [b, at(0.1, 1)]], 2), [false, true]);
});

test('one who goes out of view keeps the place a moment, and is woken until it is over', () => {
  const place = closest({ lag: 0.5 });
  const a = person();
  assert.equal(place.asks(a, at(0.9), 0), true);
  assert.equal(place.asks(a, at(1.3), 1), true);       // a little outside
  assert.equal(a.woken, 0);
  assert.equal(place.asks(a, at(2), 1.3), true);
  assert.ok(a.woken > 0);
  assert.equal(place.asks(a, at(2), 1.6), false);
  assert.equal(place.asks(a, at(1.3), 1.7), false);
  assert.equal(place.asks(a, at(1.1), 1.8), true);
});

test('one who cannot be shown gives the place up at once', () => {
  const place = closest();
  const [a, b] = [person(), person()];
  settled(place, [[a, at(0, 1)], [b, at(0.5, 1)]], 0);
  assert.equal(place.asks(a, null, 1), false);
  assert.equal(place.asks(b, at(0.5, 1), 1), true);
});

test('what somebody costs lies between the distances it was measured at', () => {
  const table = [1.16, 0.88, 0.5];
  assert.equal(costs(table, 0.3), 1.16);
  assert.equal(costs(table, 0.9), 0.88);
  assert.equal(costs(table, 5), 0.5);
  assert.ok(costs(table, 1.5) < 0.88 && costs(table, 1.5) > 0.5);
  assert.equal(costs(undefined, 2), 1.2);
});

test('only the nearest few are made ready, and one who goes makes room', () => {
  const first = amongFirst(2);
  const [a, b, c] = [person(), person(), person()];
  assert.equal(first.asks(a, 5), true);
  assert.equal(first.asks(b, 6), true);
  assert.equal(first.asks(c, 7), false);
  assert.equal(first.asks(a, Infinity), false);
  assert.equal(first.asks(c, 7), true);
});

test('cloth follows an arm part of the way, and stays put for an arm that never moves', () => {
  assert.equal(risen(0.5, 1), 0.5);
  assert.equal(risen(3, 1), 1.1);
  for (const now of [0, 0.001, 1]) assert.equal(risen(now, 0), 0);
});

test('one who comes or goes does it in about 0.3 seconds, and turns back from where they are', () => {
  const fade = comesAndGoes(0.3);
  assert.equal(fade.show(false, 0), 0);
  assert.equal(fade.busy, false);
  let at = 1;
  let much = fade.show(true, at);
  assert.equal(fade.busy, true);
  for (; much < 1; at += 0.016) much = fade.show(true, at);
  assert.ok(at - 1 > 0.29 && at - 1 < 0.36, String(at));
  assert.equal(fade.busy, false);
  fade.show(false, at);
  const half = fade.show(false, at + 0.1);
  assert.ok(half > 0.6 && half < 0.7);
  assert.ok(fade.show(true, at + 0.15) > half);
});

test('a slow frame does not jump over the fade', () => {
  const fade = comesAndGoes(0.3);
  fade.show(true, 0);
  assert.ok(fade.show(true, 5) < 0.4);
});
