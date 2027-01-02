// Whoever holds something has a hand on it, all through what they do: world-models/town/near/check-hold.mjs asks it of everybody named in holds.json; after every build of the town, in half a minute; here it is asked of those who once let go, and whether it still finds what it is for.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { holding, MOST } from '../../world-models/town/near/check-hold.mjs';

const kept = JSON.parse(readFileSync(new URL('../../world-models/town/near/holds.json', import.meta.url)));

test('who works the bellows or hangs out the washing never lets go of what they hold, by day or by night', async () => {
  const only = ['apprentice', 'laundress'];
  const found = await holding({ kept, only });
  assert.ok(found.asked === 6, String(found.asked));
  assert.deepEqual(found.filter((h) => h.missing || h.mm > (h.most ?? MOST)).map((h) => h.id + ' ' + h.mode + ' ' + h.hand + ' ' + h.thing + ': ' + h.mm), []);
});

test('the check finds a hand that is asked for what it does not hold', async () => {
  const found = await holding({ kept: { apprentice: kept.apprentice.map((w) => ({ ...w, hand: w.hand === 'R' ? 'L' : 'R' })) }, only: ['apprentice'] });
  assert.ok(found.length && found.every((h) => h.mm > 100), JSON.stringify(found.map((h) => h.mm)));
});
