import assert from 'node:assert/strict';
import { test } from 'node:test';
import { gzipSync } from 'node:zlib';
import { lightFile, lightOne } from '../../src/world/village/near-light.js';

test('the light file gives back what was put in, gzipped or not', async () => {
  const one = (k) => ({ near: 'sum' + k, error: 0.006, far: 0.02, doc: { bones: [['pelvis', -1, [0, 1, 0]]], pose: {}, hair: { dye: null } },
    parts: { cloth: { attributes: { position: [Float32Array.of(1, 2, 3, k), 3, false], nfWho: [Uint8Array.of(1, 2, 3, 4, k), 4, false], nfAt: [Uint16Array.of(7, 8, k), 2, true] }, index: Uint32Array.of(0, 1, k), groups: [{ start: 0, count: 3, materialIndex: 0 }], userData: { skull: { r: 0.1 } } } },
    sheets: { cloth: Uint8Array.of(9, 9, k) } });
  for (const k of [5, 6]) for (const pack of [(b) => b, gzipSync]) {
    const bytes = pack(lightFile(one(k)));
    const { sheets, ...they } = await lightOne(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    const { sheets: put, ...was } = one(k);
    assert.deepEqual(they, was);
    assert.deepEqual(new Uint8Array(await sheets.cloth.arrayBuffer()), put.cloth);
  }
});
