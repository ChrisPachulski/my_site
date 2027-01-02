// What the worker hands the page for somebody whole: their lists for afar, and every number in as few bytes as do. Through the worker's own way in: once everybody came out of it with all their triangles, and a warning alone said so (2 January 2027).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from 'three';
import { opened } from '../../world-models/town/near/seal.mjs';
import { shapes } from '../../src/world/village/near-shapes.js';

test('somebody whole comes out of the worker with their lists, in the same shape and in fewer bytes', async () => {
  const said = [];
  globalThis.self = { postMessage: (m) => said.push(m) };
  await import('../../src/world/village/near-worker.js');
  const file = readFileSync(new URL('../../public/world/near/talk-a.near', import.meta.url));
  const whole = shapes(THREE, opened(file));
  const warned = [];
  const { warn } = console;
  console.warn = (...what) => warned.push(what.join(' '));
  try { await globalThis.self.onmessage({ data: { id: 1, file: new Uint8Array(file).buffer } }); } finally { console.warn = warn; }
  assert.deepEqual(warned, []);
  assert.equal(said[0].error, undefined);
  const size = (g) => Object.values(g.attributes).reduce((n, a) => n + (a.array ?? a[0]).byteLength, 0);
  const sums = { before: 0, after: 0 };
  for (const [name, g] of Object.entries(said[0].shapes)) {
    const was = whole[name];
    sums.before += size(was);
    sums.after += size(g);
    for (const [k, [array, itemSize, normalized, half]] of Object.entries(g.attributes)) {
      const now = new THREE.BufferAttribute(array, itemSize, normalized);
      const old = was.attributes[k];
      assert.equal(now.count, old.count, name + ' ' + k);
      for (let i = 0; i < old.count; i += 97) for (let c = 0; c < old.itemSize; c += 1) {
        const [p, q] = [old.getComponent(i, c), half ? THREE.DataUtils.fromHalfFloat(array[i * itemSize + c]) : now.getComponent(i, c)];
        assert.ok(Math.abs(p - q) <= Math.max(1e-6, half ? Math.abs(p) / 2000 : 0.005), [name, k, p, q].join(' '));
      }
    }
    if (name === 'hair') continue;
    assert.equal(g.userData.runs.length, 5, name);
    assert.ok(g.userData.runs[4][1] < g.userData.runs[0][1] / 3, name + ' afar');
    const last = g.userData.runs.at(-1);
    assert.equal(g.index.length, last[0] + last[1]);
    assert.equal(g.userData.spots.length, g.index.length);
  }
  assert.ok(sums.after < 0.66 * sums.before, JSON.stringify(sums));
});
