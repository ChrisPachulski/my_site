import assert from 'node:assert/strict';
import { test } from 'node:test';
import { changed, side, verdict } from '../../scripts/village/verdict.mjs';

test('the run of 1 Jan 2027, whose pages lay further apart than its differences, has shown nothing', () => {
  const ran = { street: [[11.37, 11.83, 12.36], [11.65, 12.43, 12.90]], piazza: [[12.73, 13.59, 15.00], [12.70, 13.27, 13.27]], fountain: [[11.44, 11.50, 12.17], [11.21, 12.04, 12.05]] };
  for (const [stand, [base, here]] of Object.entries(ran)) assert.equal(verdict(base, here, 0.3, 3).word, 'nothing', stand);
});

test('a difference is over the limit, or within it, only where the clock can tell', () => {
  const near = (ms) => [ms - 0.05, ms, ms + 0.02, ms + 0.08, ms - 0.09];
  assert.equal(verdict(near(12), near(12.5), 0.3).word, 'over');
  assert.equal(verdict(near(12), near(12.1), 0.3).word, 'ok');
  assert.equal(verdict(near(12), near(11.5), 0.3).word, 'ok');
  assert.equal(verdict(near(12), [12.0, 12.6, 12.1, 12.9, 12.5], 0.3).word, 'nothing');
  assert.equal(verdict(near(12).slice(1), near(12.1), 0.3).word, 'nothing');      // a page is missing
});

test('one page of five that had company does not count', () => {
  assert.ok(side([12, 12.05, 12.1, 12.08, 15]).apart < 0.1);
  assert.equal(verdict([12, 12.05, 12.1, 12.08, 15], [12.1, 12.05, 12.12, 12.0, 12.11], 0.3).word, 'ok');
});

test('a machine whose load changed during the run is told; the load from before it does not count', () => {
  assert.deepEqual(changed([3, 11, 12, 20, 33]), { low: 11, high: 33 });
  assert.equal(changed([2, 11, 12, 14, 13]), null);
  assert.equal(changed([1, 2, 5, 3]), null);                            // twice as much of very little
  assert.equal(changed([5, 10, 6, 6, 3]), null);                        // the night of 1 Jan 2027, refused over this: twenty cores, calm all the while
  assert.equal(changed([5, 6, 12]), null);
  assert.deepEqual(changed([5, 6.5, 13]), { low: 6.5, high: 13 });
  assert.equal(changed([5, 7, 13]), null);                              // over twelve, but not twice as much
  assert.equal(changed([2, 30]), null);
});
