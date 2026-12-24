// What a district's things are gathered into (src/world/village/bundle.js), and what a frame draws of it (sight.js).
import assert from 'node:assert/strict';
import test from 'node:test';
import * as THREE from 'three';
import { KIND, STEP, makeBundle } from '../../src/world/village/bundle.js';
import { FINISH, SURFACE, sortOf, surfaceOf } from '../../src/world/village/finish.js';
import { makeSight } from '../../src/world/village/sight.js';

const paint = (finish = FINISH.plaster) => ({ color: { r: 0.5, g: 0.4, b: 0.3 }, rough: 200, light: 0, finish });
const at = (x, y, z) => new THREE.Matrix4().makeTranslation(x, y, z);
const mesh = (geometry) => ({ geometry });
const ball = mesh(new THREE.SphereGeometry(0.5, 48, 32));
const camera = (from, to) => {
  const c = new THREE.PerspectiveCamera(60, 2, 0.1, 1000);
  c.position.set(...from);
  c.lookAt(...to);
  c.updateMatrixWorld(true);
  return c;
};
const drawn = (m) => m._multiDrawCounts.subarray(0, m._multiDrawCount).reduce((a, b) => a + b, 0) / 3;
const look = (m, sight, c) => {
  sight([m], c.position, null, c, 1080);
  return m.visible ? drawn(m) : 0;
};

test('every triangle given to a bundle is in it once, and each level is no more than the one before', async () => {
  const b = makeBundle({ THREE });
  for (let i = 0; i < 40; i += 1) b.add(ball, at(i * 3, 0, (i % 7) * 4), paint());
  const m = await b.build();
  const whole = (ball.geometry.index.count / 3) * 40;
  assert.equal(m.geometry.drawRange.count / 3, whole);
  assert.equal(m.userData.chunks.reduce((n, c) => n + c.levels[0][1], 0) / 3, whole);
  for (const c of m.userData.chunks) {
    assert.equal(c.levels.length, STEP.length + 1);
    c.levels.forEach(([, n], i) => assert.ok(i === 0 || n <= c.levels[i - 1][1]));
  }
  const last = m.userData.chunks.reduce((n, c) => n + c.levels.at(-1)[1], 0) / 3;
  assert.ok(last > 0 && last < whole / 4, 'the farthest level has ' + last + ' of ' + whole);
  assert.ok(m.geometry.index.array.every((i) => i < m.geometry.attributes.position.count));
});

test('what throws no shade and what is drawn from afar alone stand last in the index', async () => {
  const b = makeBundle({ THREE });
  b.add(ball, at(0, 0, 0), paint(), { kind: KIND.far });
  b.add(ball, at(0, 0, 0), paint(), { flat: true });
  b.add(ball, at(0, 0, 0), paint(), { kind: KIND.near });
  const m = await b.build();
  const n = ball.geometry.index.count;
  assert.equal(m.shades, n);
  assert.equal(m.geometry.drawRange.count, 2 * n);
});

test('a frame draws what is in the view, less of it from far off, and nothing behind a house', async () => {
  const b = makeBundle({ THREE });
  b.add(ball, at(0, 0, -10), paint());
  b.add(ball, at(0, 0, 10), paint());
  const m = await b.build();
  const n = ball.geometry.index.count / 3;
  const open = makeSight({ THREE }, [], 'day');
  assert.equal(look(m, open, camera([0, 0, 0], [0, 0, -1])), n);
  const far = look(m, open, camera([0, 0, 90], [0, 0, -1]));
  assert.ok(far > 0 && far < 1.4 * n, far + ' triangles of ' + 2 * n);
  const shut = makeSight({ THREE }, [{ at: [0, -5], half: [4, 1], top: [6, 6] }], 'day');
  assert.equal(look(m, shut, camera([0, 0, 0], [0, 0, -1])), 0);
  // What stands in the house itself shows through its arches: a shop's shelves.
  const round = makeSight({ THREE }, [{ at: [0, -10], half: [4, 4], top: [6, 6] }], 'day');
  assert.equal(look(m, round, camera([0, 0, 0], [0, 0, -1])), n);
});

test('a camera nobody has looked with gets the whole of it', async () => {
  const b = makeBundle({ THREE });
  b.add(ball, at(0, 0, -10), paint());
  const m = await b.build();
  look(m, makeSight({ THREE }, [], 'day'), camera([0, 0, 0], [0, 0, 1]));
  assert.equal(drawn(m), 0);
  m.onBeforeRender(null, null, camera([0, 0, 0], [0, 0, 1]));
  assert.equal(drawn(m), ball.geometry.index.count / 3);
});

test('of a bush the first part is every card once, whichever is asked for', async () => {
  const b = makeBundle({ THREE }, { cards: true });
  const card = mesh(new THREE.PlaneGeometry(0.4, 0.4));
  for (let again = 0; again < 3; again += 1) for (let i = 0; i < 50; i += 1) b.add(card, at(2 + (i % 5) * 0.2, 0, 2 + i * 0.02), paint(FINISH.sprig), { own: true, card: again });
  const m = await b.build();
  const [c] = m.userData.chunks;
  assert.equal(m.userData.chunks.length, 1);
  assert.deepEqual(c.levels.map(([, n]) => n / 6), [150, 75, 50, 30, 18]);
});

test('every finish is drawn by one program, and by one that has it', () => {
  const chain = [...SURFACE.matchAll(/^ {2}(?:\} else )?if \(\((kind == [^()]*)\)\) \{/gm)].flatMap(([, k]) => [...k.matchAll(/kind == (\d+)\.0/g)].map(([, n]) => Number(n)));
  assert.ok(chain.length > 30);
  for (const kind of chain) {
    for (const sort of ['wall', 'floor', 'stone', 'cards', 'soft']) {
      const has = new RegExp('^ {2}(?:\\} else )?if \\(.*kind == ' + kind + '\\.0', 'm').test(surfaceOf(sort));
      if (sort === sortOf(kind)) assert.ok(has, sort + ' lacks finish ' + kind);
    }
  }
  assert.ok(surfaceOf('wall').length < SURFACE.length * 0.75);
});
