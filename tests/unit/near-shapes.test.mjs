// Everybody near is read and made in Node by what the worker of the page runs (near-shapes.js): a fault there leaves the visitor with the plain figure and a word in the console that nobody sees.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { test } from 'node:test';
import * as THREE from 'three';
import { read, shapes, tiles } from '../../src/world/village/near-shapes.js';

const folder = new URL('../../public/world/near/', import.meta.url);
const people = readdirSync(folder).filter((f) => f.endsWith('.near'));
test('there is somebody', () => assert.ok(people.length > 0));
for (const file of people) {
  test(file + ' is read and made', async () => {
    const bytes = readFileSync(new URL(file, folder));
    const made = shapes(THREE, await read(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength)));
    assert.deepEqual(Object.keys(made).sort(), ['cloth', 'hair', 'skin']);
    for (const [name, g] of Object.entries(made)) {
      const n = g.attributes.position.count;
      assert.ok(n > 1000, name);
      for (const [k, a] of Object.entries(g.attributes)) { assert.equal(a.count, n, name + ' ' + k); assert.ok(a.array.every(Number.isFinite), name + ' ' + k); }
      assert.ok(g.index.array.every((i) => i < n), name);
    }
    assert.ok(made.hair.userData.flat <= made.hair.userData.all && made.hair.userData.all === made.hair.index.count);
  });
}

test('the tiles are whole', () => {
  const all = tiles();
  assert.deepEqual(Object.keys(all).sort(), ['fluff', 'hairs', 'pores', 'tabby', 'twill']);
  for (const [name, { data, w, h }] of Object.entries(all)) assert.equal(data.length, w * h * 4, name);
});
