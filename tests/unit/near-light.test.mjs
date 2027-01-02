import assert from 'node:assert/strict';
import { test } from 'node:test';
import { PIECES, lightFile, lightOne } from '../../src/world/village/near-light.js';

const one = { near: 'sum', error: 0.006, look: 0.007, far: 0.02, farLook: 0.03, hairs: 0.22, pieces: Object.fromEntries(PIECES.map((k, i) => [k, Uint8Array.from({ length: 5 + i }, (_, n) => n * 7 + i)])) };
const buffer = (b) => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);

test('the light file gives back what was put in', async () => {
  const { pieces, ...rest } = lightOne(buffer(lightFile(one)));
  const { pieces: put, ...was } = one;
  assert.deepEqual(rest, was);
  for (const k of PIECES) assert.deepEqual(new Uint8Array(await pieces[k].arrayBuffer()), put[k]);
});

test('a light file that is cut short, or a page in its place, is refused', () => {
  assert.throws(() => lightOne(buffer(lightFile(one)).slice(0, -3)), /without its skin-n/);
  assert.throws(() => lightOne(buffer(new TextEncoder().encode('<!doctype html><html><body>nobody here</body></html>'))));
});
