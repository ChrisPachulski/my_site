// Fewer triangles of the same body for who is far (fewer.js).
import assert from 'node:assert/strict';
import { test } from 'node:test';
import * as THREE from 'three';
import { STEPS, inOrder, stepAt, waysOf } from '../../src/world/village/fewer.js';

test('a step is drawn only where it is off the whole by less than a sixth of a dot', () => {
  for (let dot = 0.0002; dot < 0.2; dot *= 1.07) {
    const n = stepAt(STEPS, dot);
    if (n) assert.ok(STEPS[n - 1] <= dot / 6);
    if (n < STEPS.length) assert.ok(STEPS[n] > dot / 6);
  }
  assert.equal(stepAt([], 1), 0, 'whoever has no steps is whole');
});

test('the order of the triangles changes none of them, and the card works out fewer corners', () => {
  const N = 40;
  const list = [];
  for (let y = 0; y < N; y += 1) for (let x = 0; x < N; x += 1) { const a = y * (N + 1) + x; list.push([a, a + 1, a + N + 1], [a + 1, a + N + 2, a + N + 1]); }
  let seed = 7;
  const mixed = list.map((t) => { seed = (seed * 16807) % 2147483647; return [seed, t]; }).sort((p, q) => p[0] - q[0]).flatMap(([, t]) => t);
  const out = inOrder(Uint32Array.from(mixed), (N + 1) ** 2);
  const faces = (l) => Array.from({ length: l.length / 3 }, (_, t) => { const f = [...l.slice(t * 3, t * 3 + 3)]; const k = f.indexOf(Math.min(...f)); return [f[k], f[(k + 1) % 3], f[(k + 2) % 3]].join(); }).sort();      // which corner is first is no matter, which way round is
  assert.deepEqual(faces(out), faces(mixed));
  const worked = (l) => { const last = []; let n = 0; for (const v of l) if (!last.includes(v)) { last.push(v); n += 1; if (last.length > 24) last.shift(); } return n / (l.length / 3); };
  assert.ok(worked(out) < 0.8 && worked(mixed) > 2, worked(mixed).toFixed(2) + ' to ' + worked(out).toFixed(2));
});

test('the ends of what somebody does are the turns three gives for the same pose', () => {
  const doc = { bones: [['chest', -1, [0, 1.2, 0.05]], ['head', 0, [0.02, 1.5, 0.1]], ['hand', 1, [0.3, 1.4, 0.2]]], pose: { chest: [8, -12, 3], head: [20, 15, -6] }, act: { hand: [-40, 10, 70], chest: [2, 5, 1] } };
  const stood = (pose) => { const all = []; for (const [name, up, at] of doc.bones) { const m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...(pose[name] ?? [0, 0, 0]).map((v) => (v * Math.PI) / 180), 'ZYX')).setPosition(...at).multiply(new THREE.Matrix4().makeTranslation(...at.map((v) => -v))); all.push(up < 0 ? m : all[up].clone().multiply(m)); } return all; };
  const back = stood(doc.pose).map((m) => m.invert());
  const [risen, left] = waysOf(doc, 4);
  for (const [got, pose] of [[risen, { ...doc.pose, ...doc.act }], [left, { ...doc.pose, head: [20, 15 - 66, -6] }]]) stood(pose).forEach((m, i) => { const want = m.multiply(back[i]).elements; for (let k = 0; k < 16; k += 1) assert.ok(Math.abs(got[i * 16 + k] - want[k]) < 1e-6, i + ' ' + k); });
  assert.deepEqual([...risen.slice(48)], [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1], 'room that no bone has');
});
