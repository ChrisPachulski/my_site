// Nobody is met close by who did not come through the gates: world-models/town/near/install.sh is the only way into public/world/near.
import assert from 'node:assert/strict';
import { readdirSync } from 'node:fs';
import { test } from 'node:test';
import { opened, closed, isSeen, look, sum, wrong } from '../../world-models/town/near/seal.mjs';

const folder = new URL('../../public/world/near/', import.meta.url);
for (const who of readdirSync(folder).filter((f) => f.endsWith('.near')).map((f) => f.slice(0, -5))) {
  test(`${who} is sealed, with the pictures they were sealed with`, () => assert.deepEqual(wrong(who, folder), []));
}

test('only the very file that was looked at counts as seen', () => {
  const file = sum(Buffer.from('one'));
  assert.equal(isSeen(file, file), true);
  for (const said of [undefined, null, '', file.slice(0, 8), sum(Buffer.from('another'))]) assert.equal(isSeen(said, file), false);
});

test('a look holds for the same shape and sheets under another seal or cost, and for nothing else', () => {
  const sheets = { cloth: 'a', 'cloth-n': 'b', skin: 'c', 'skin-n': 'd' };
  const one = { doc: { pose: { head: [1, 2, 3] }, made: { tools: 'one' }, cost: [1, 1, 1] }, data: Buffer.from([1, 2, 3]) };
  const was = look(one, sheets);
  assert.equal(look({ ...one, doc: { ...one.doc, made: { tools: 'two' }, cost: [2, 2, 2], costFrom: 'x' } }, sheets), was);
  assert.notEqual(look({ ...one, doc: { ...one.doc, pose: { head: [1, 2, 4] } } }, sheets), was);
  assert.notEqual(look({ ...one, data: Buffer.from([1, 2, 4]) }, sheets), was);
  assert.notEqual(look(one, { ...sheets, skin: 'e' }), was);
});

test('a file opened and closed again is the same', () => {
  const was = { doc: { who: 'nobody', cost: [1, 2, 3] }, data: Buffer.from([1, 2, 3, 4, 5]) };
  const now = opened(closed(was));
  assert.deepEqual(now.doc, was.doc);
  assert.deepEqual([...now.data], [...was.data]);
});
