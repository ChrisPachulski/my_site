// No bell in the town, seen or heard: world-models/town/near/check-bells.mjs looks at every shape of the built files, and still knows one when it sees it.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import * as THREE from 'three';
import { allowed, bells, like } from '../../world-models/town/near/check-bells.mjs';

const rows = JSON.parse(readFileSync(new URL('../../world-models/town/near/bells.json', import.meta.url)));
const turned = (line) => { const { position } = new THREE.LatheGeometry(line.map(([r, y]) => new THREE.Vector2(r, y)), 16).attributes; return Array.from({ length: position.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(position, i)); };

test('nothing in the town has the shape of a bell but what is allowed by name', async () => {
  const { found, looked } = await bells(new URL('../../public/world/village/', import.meta.url));
  assert.ok(looked > 40000, 'only ' + looked + ' shapes looked at');
  assert.deepEqual(found.filter((f) => !allowed(rows, f)).map((f) => f.paint + ' ' + f.w.toFixed(3) + ' x ' + f.h.toFixed(3) + ' in ' + f.file + ' at ' + f.at.toArray().map((v) => v.toFixed(2))), []);
});

test('a bell is known for one, and a disc, a bowl and a post are not', () => {
  const bell = like(turned([[0.10, 0], [0.092, 0.02], [0.066, 0.07], [0.055, 0.12], [0.040, 0.15], [0.012, 0.16], [0.010, 0.18]]));
  assert.ok(bell);
  for (const paint of ['bronze', 'iron', 'copper', 'gold']) assert.equal(allowed(rows, { ...bell, paint, light: false }), undefined);
  assert.equal(like(turned([[0, 0], [0.02, 0], [0.02, 0.016], [0, 0.016]])), null);
  assert.equal(like(turned([[0.02, 0], [0.06, 0.04], [0.10, 0.10]])), null);
  assert.equal(like(turned([[0.05, 0], [0.05, 0.05], [0.05, 0.10], [0.05, 0.15]])), null);
});
