import assert from 'node:assert/strict';
import { test } from 'node:test';
import { gaze, glances } from '../../src/world/village/reads.js';

test('a reader looks up when a visitor comes close, and goes back to the book while they stand there', () => {
  const looks = glances(0);
  assert.equal(looks(0, 6), false);
  assert.equal(looks(1, 3), false);
  assert.equal(looks(2, 2.4), true);
  assert.equal(looks(5, 1), true);
  assert.equal(looks(6, 1), false);
  assert.equal(looks(8, 3.5), false);                                  // a step back is not a new visit
  assert.equal(looks(9, 2), false);
  looks(10, 4.5);
  assert.equal(looks(11, 2), true);
  assert.equal(looks(20, 2), false);
  assert.equal(looks(32, 2), true);                                    // and now and then
});

test('the eyes go along a line, back to the next, and straight on at whoever is looked at', () => {
  const book = { down: 28, aside: 7 };
  const deg = (q) => q.map((v) => Math.round((v * 180) / Math.PI * 10) / 10);
  assert.deepEqual(deg(gaze(0, 0, book)), [28, 7]);
  assert.deepEqual(deg(gaze(2.4999, 0, book)), [28, -7]);
  assert.deepEqual(deg(gaze(2.6499, 0, book)), [28, 7]);
  assert.deepEqual(gaze(1, 1, book).map(Math.abs), [0, 0]);
});
