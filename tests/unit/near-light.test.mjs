import assert from 'node:assert/strict';
import { test } from 'node:test';
import { gzipSync } from 'node:zlib';
import { lightFile, lightOnes } from '../../src/world/village/near-light.js';

test('the light file gives back what was put in, gzipped or not', async () => {
  const one = (k) => ({ near: 'sum' + k, error: 0.006, doc: { bones: [['pelvis', -1, [0, 1, 0]]], pose: {}, hair: { dye: null } },
    parts: { cloth: { attributes: { position: [Float32Array.of(1, 2, 3, k), 3, false], nfWho: [Uint8Array.of(1, 2, 3, 4, k), 4, false], nfAt: [Uint16Array.of(7, 8, k), 2, true] }, index: Uint32Array.of(0, 1, k), groups: [{ start: 0, count: 3, materialIndex: 0 }], userData: { skull: { r: 0.1 } } } },
    sheets: { cloth: Uint8Array.of(9, 9, k) } });
  const raw = lightFile(new Map([['a', one(5)], ['b', one(6)]]));
  for (const bytes of [raw, gzipSync(raw)]) {
    const got = await lightOnes(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    assert.deepEqual([...got.keys()], ['a', 'b']);
    for (const [name, k] of [['a', 5], ['b', 6]]) {
      const { sheets, ...they } = got.get(name);
      const { sheets: put, ...was } = one(k);
      assert.deepEqual(they, was);
      assert.deepEqual(new Uint8Array(await sheets.cloth.arrayBuffer()), put.cloth);
    }
  }
});
