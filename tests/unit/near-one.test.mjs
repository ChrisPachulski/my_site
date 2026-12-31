import assert from 'node:assert/strict';
import { test } from 'node:test';
import { amongFirst, oneAtATime, risen } from '../../src/world/village/one.js';

const person = () => ({ left: 0, leave() { this.left += 1; } });

test('only the nearest of two is drawn close up, and the last one is told to go', () => {
  const place = oneAtATime(0.6);
  const [a, b] = [person(), person()];
  assert.equal(place.asks(a, 4), true);
  assert.equal(place.asks(b, 2), true);
  assert.equal(a.left, 1);
  assert.equal(place.asks(a, 4), false);
});

test('two at nearly the same distance do not change places', () => {
  const place = oneAtATime(0.6);
  const [a, b] = [person(), person()];
  place.asks(a, 2);
  for (const far of [1.9, 2.1, 1.5, 1.45]) assert.equal(place.asks(b, far), false);
  assert.equal(a.left, 0);
  assert.equal(place.asks(b, 1.3), true);
  assert.equal(place.asks(a, 1.0), false);
});

test('one who walks out of reach gives the place up at once', () => {
  const place = oneAtATime(0.6);
  const [a, b] = [person(), person()];
  place.asks(a, 2);
  assert.equal(place.asks(a, Infinity), false);
  assert.equal(place.asks(b, 8), true);
  assert.equal(a.left, 0);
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
