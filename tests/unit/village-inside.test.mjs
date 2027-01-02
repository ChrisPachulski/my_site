// Nobody at the stalls, by the porch or at the cart stands in anything: world-models/town/near/check-inside.mjs asks it of the whole town, in two minutes; here it is asked of a few, and whether it still finds what it is for.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { DISTRICTS } from '../../src/world/village/districts/index.js';
import { CAST } from '../../src/world/village/plan.js';
import { allowed, everybody } from '../../world-models/town/near/check-inside.mjs';

const allow = JSON.parse(readFileSync(new URL('../../world-models/town/near/inside.json', import.meta.url)));
const line = (h) => h.id + ' ' + h.mode + ': ' + h.bone + ' ' + h.mm + ' mm in ' + h.thing + ' (' + h.group + ')';

test('who sells, buys, reads by the porch or sits by the cart stands in nothing', async () => {
  const only = ['seller-a', 'seller-b', 'seller-c', 'buyer-a', 'buyer-b', 'buyer-c', 'reader', 'carter'];
  const found = await everybody({ only });
  assert.equal(found.asked, only.length * 2);
  assert.deepEqual(found.filter((h) => h.missing || !allowed(allow, h)).map((h) => (h.missing ? h.id + ' is in no file' : line(h))), []);
});

test('the check finds somebody who is put into the stall', async () => {
  const seller = CAST.find((a) => a.id === 'seller-a');
  const found = await everybody({ only: ['seller-a'], modes: ['day'], move: [-15.18 - seller.at[0], 44.27 - seller.at[1]] });      // where they stood until January 2027, a shelf through the face
  assert.ok(found.some((h) => h.bone === 'head' && h.mm > 40), found.map(line).join('; '));
  assert.ok(found.some((h) => h.bone === 'pelvis' && h.mm > 100));
});

test('what is allowed is said of somebody there is, with a limit and a reason', () => {
  const folk = new Set([...CAST, ...DISTRICTS.flatMap((d) => d.cast)].map((a) => a.id));
  for (const [id, rows] of Object.entries(allow)) {
    assert.ok(folk.has(id), id);
    for (const r of rows) assert.ok(r.thing && r.why && r.most > 0 && r.most <= 205, id + ' ' + JSON.stringify(r));
  }
});

test('the first seller and who buys there look at each other', () => {
  const [s, b] = ['seller-a', 'buyer-a'].map((id) => CAST.find((a) => a.id === id));
  const off = (from, to) => { const [p, q] = [from.faces, to.at].map(([x, z]) => Math.atan2(x - from.at[0], z - from.at[1])); return Math.abs(Math.atan2(Math.sin(p - q), Math.cos(p - q))); };
  assert.ok(off(s, b) < 0.1 && off(b, s) < 0.1);
});
