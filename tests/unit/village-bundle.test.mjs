// What a district's things are gathered into (src/world/village/bundle.js), and what a frame draws of it (sight.js).
import assert from 'node:assert/strict';
import test from 'node:test';
import * as THREE from 'three';
import { unstep } from '../../src/world/village/batch.js';
import { told, unbury } from '../../src/world/village/buried.js';
import { ROWS, inRows, outline } from '../../src/world/village/blades.js';
import { KIND, STEP, makeBundle } from '../../src/world/village/bundle.js';
import { CUTOUT, FINISH, GRAINED, SOWN, SURFACE, sortOf, surfaceOf } from '../../src/world/village/finish.js';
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

// buried.js: what nobody can see is left out, and what is left stands at every level as it did beside it.
test('a face that is left out moves no other, near or far', async () => {
  const goes = (t) => t % 5 < 2;
  const n = ball.geometry.index.count / 3;
  const build = (gone) => {
    const b = makeBundle({ THREE });
    for (let i = 0; i < 6; i += 1) b.add(ball, at(i * 3, 0, (i % 3) * 4), paint(), { flat: i === 5, gone });
    return b.build();
  };
  const [whole, less] = [await build(null), await build({ list: Uint8Array.from({ length: n + 7 }, (_, t) => (t >= 7 && goes(t - 7) ? 1 : 0)), at: 7 })];
  const stay = Array.from({ length: n }, (_, t) => t).filter((t) => !goes(t)).length;
  assert.equal(less.geometry.drawRange.count / 3, 6 * stay);
  assert.equal(less.shades / 3, 5 * stay);
  const faces = (m, [from, count]) => Array.from({ length: count / 3 }, (_, t) => [0, 1, 2].map((k) => m.geometry.index.array[from + t * 3 + k]).join());
  whole.userData.chunks.forEach((c, i) => {
    const d = less.userData.chunks[i];
    assert.deepEqual(d.box, c.box);
    c.levels.forEach((level, l) => {
      const had = new Set(faces(whole, level));
      const has = faces(less, d.levels[l]);
      assert.ok(has.length > 0 && has.length < had.size && has.every((f) => had.has(f)), 'chunk ' + i + ' level ' + l);
      assert.equal(d.sides[l].ends.at(-1), d.levels[l][1]);
      const all = [...has, ...faces(less, d.backs[l])];
      assert.deepEqual(all.sort(), faces(whole, level).sort(), 'chunk ' + i + ' level ' + l + ' with what is left out');
    });
  });
  // From inside a house it is drawn as if there were no list, and outside again without.
  const c = camera([8, 3, 30], [8, 0, 0]);
  const from = (m, inside) => { makeSight({ THREE }, [], 'day')([m], c.position, null, c, 1080, inside); return m.visible ? drawn(m) : 0; };
  assert.ok(from(whole, false) > from(less, false) && from(less, false) > 0);
  assert.ok(from(less, true) >= from(whole, true));
  assert.equal(from(whole, true), from(whole, false));
});

test('a file\'s list of what nobody can see finds each mesh and each place a piece is laid at', () => {
  const scene = new THREE.Group();
  const add = (name, o, extras = {}) => scene.add(Object.assign(o, { name, userData: extras }));
  const box = () => new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1));      // twelve triangles
  const places = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)));
  add('part-jar', box());
  add('wall', box());
  add('lay-0', places, { part: 'jar', group: 'wall' });
  add('fig-smith', box());
  add('door', box());
  const list = Uint8Array.from({ length: 12 * 5 }, (_, i) => (i === 0 || (i > 11 && i < 30) || i === 59 ? 1 : 0));
  scene.userData.buried = { by: {}, runs: told(list) };
  unbury(scene);
  const of = (name) => scene.children.find((o) => o.name === name).userData.gone;
  assert.deepEqual([of('wall').at, of('lay-0').at, of('door').at, of('fig-smith'), of('part-jar')], [0, 12, 48, undefined, undefined]);
  assert.deepEqual([...of('wall').list], [...list]);
  const long = Uint8Array.from({ length: 70000 }, (_, i) => (i > 300 && i < 50000 ? 1 : 0));
  const other = new THREE.Group();
  other.add(box());
  other.userData.buried = { by: {}, runs: told(long) };                // another file's: nothing goes
  unbury(other);
  assert.equal(other.children[0].userData.gone, undefined);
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

test('from afar nothing in a house shows, but its shut door does', async () => {
  const b = makeBundle({ THREE });
  b.add(ball, at(0, 0, -60), paint());
  const m = await b.build();
  const [c] = m.userData.chunks;
  const from = (z) => look(m, makeSight({ THREE }, [{ at: [0, -63], half: [6, 4], top: [6, 6] }], 'day'), camera([0, 1, z], [0, 0, -60]));
  assert.ok(from(-30) > 0, 'seen into from near by');
  assert.equal(from(0), 0);
  c.door = { front: -59, out: [0, 1] };
  assert.ok(from(0) > 0, 'a door');
  assert.equal(from(-130), 0, 'nor a door from behind the house');
  const aside = makeSight({ THREE }, [{ at: [0, -63], half: [6, 4], top: [6, 6] }], 'day');
  assert.equal(look(m, aside, camera([70, 1, -57], [0, 0, -60])), 0, 'nor along the wall, where the jamb hides it');
  const behind = makeSight({ THREE }, [{ at: [0, -20], half: [6, 1], top: [6, 6] }], 'day');
  assert.equal(look(m, behind, camera([0, 1, 0], [0, 0, -60])), 0, 'another house hides a door too');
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

// blades.js cuts a grass card by the numbers that finish.js draws its blades by. If this fails, what changed in the one is to change in the other.
test('a grass card is cut by the numbers its blades are drawn by, and counts as one card at every level', async () => {
  for (const line of [
    'float half_ = low_ && !heads_ ? mix(0.10, 0.44, smoothstep(-0.02, 0.36, t)) : mix(0.085 + 0.045 * l, 0.27 + 0.045 * l, pow(t, 0.8));',
    'float bow_ = ((h1 - 0.5) * (heads_ ? 0.30 : 0.62) + 0.06 * (l - 1.5)) * t * t;',
    'float n = floor((heads_ ? 9.0 + 2.0 * l : low_ ? 24.0 : 13.0 + 2.0 * l) * many_ + 0.5);',
    'float tall = low_ ? (0.16 + 0.26 * h) * (1.0 - 0.4 * edge_) : (heads_ ? 0.46 + 0.52 * h : 0.30 + 0.68 * h * (0.5 + 0.5 * g)) * (1.0 - 0.34 * edge_ * edge_);',
  ]) assert.ok(CUTOUT.includes(line), 'finish.js no longer has: ' + line);
  const b = makeBundle({ THREE }, { cards: true });
  const sheet = inRows({ THREE }, mesh(new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0)));
  for (let again = 0; again < 3; again += 1) for (let i = 0; i < 50; i += 1) b.add(sheet, at(2 + (i % 5) * 0.2, 0, 2 + i * 0.02), paint(FINISH.blade), { own: true, card: again, rows: true, laid: { shade: 1, sky: 1, tone: 1 } });
  const m = await b.build();
  const each = (ROWS - 1) * 6;
  assert.deepEqual(m.userData.chunks[0].levels.map(([, n]) => n / each), [150, 75, 50, 30, 18]);
  const { array } = m.geometry.attributes.position;
  for (let i = 0; i < array.length; i += 3) assert.ok(array[i + 1] >= 0 && array[i + 1] <= 1);
  assert.ok(outline(7).every(([, left, right]) => left <= 0.5 && right <= 0.5));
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

test('what the paving lies on is drawn after the paving, near or far', async () => {
  const b = makeBundle({ THREE });
  b.add(mesh(new THREE.PlaneGeometry(4, 4).rotateX(-Math.PI / 2)), at(1, -0.1, -4), paint(), { flat: true });      // the bed, nearer the eye than the last of the stones
  for (let i = 0; i < 5; i += 1) b.add(ball, at(1, -0.5, -3 - i * 6), paint(), { flat: true });
  const m = await b.build();
  const c = camera([1, 2, 2], [1, 0, -12]);
  look(m, makeSight({ THREE }, [], 'day'), c);
  const { index } = m.geometry;
  const large = [];
  for (let r = 0; r < m._multiDrawCount; r += 1) {
    const from = m._multiDrawStarts[r] / index.array.BYTES_PER_ELEMENT;
    const [p, q] = [0, 1].map((k) => new THREE.Vector3().fromBufferAttribute(m.geometry.attributes.position, index.array[from + k]));
    large.push(p.distanceTo(q) > 3);
  }
  assert.ok(large.includes(true) && large.includes(false));
  assert.equal(large.indexOf(true), large.lastIndexOf(false) + 1);
});

test('a floor is given the lamps before the eye, in their order, and none that is behind it', () => {
  const lamps = [[0, 2, -10], [0, 2, 10], [40, 2, -1], [3, 2, -30], [0.3, 2, 0.4]];
  const own = Object.fromEntries(['vlLampAt', 'vlLampOf', 'vlGlintAt', 'vlGlintOf'].map((k) => [k, { value: new Float32Array(32).fill(k.startsWith('vlGlint') ? 9 : 0) }]));
  lamps.forEach((p, i) => { own.vlLampAt.value.set([...p, 6], i * 4); own.vlLampOf.value.set([i + 1, 0, 0, 1], i * 4); });
  const c = camera([0, 1.6, 0], [0, 1, -10]);
  const floor = { material: { defines: { VL_OF_FLOOR: '' }, userData: { uniforms: own } }, userData: { gone: true } };
  const shown = () => { const n = []; for (let i = 0; own.vlGlintAt.value[i + 3] > 0; i += 4) n.push(own.vlGlintOf.value[i]); return n; };
  makeSight({ THREE }, [], 'night')([floor], c.position, null, c, 1080);
  assert.deepEqual(shown(), [1, 4, 5]);                                 // ahead, ahead, and one an arm's length off, wherever it is
  makeSight({ THREE }, [], 'night')([floor], c.position, null, camera([0, 1.6, 0], [0, -8, -1]), 1080);
  assert.deepEqual(shown(), [1, 2, 3, 4, 5]);                           // looked straight down, a floor lies every way
});

test('every finish is drawn by one program, and by one that has it', () => {
  const chain = [...SURFACE.matchAll(/^ {2}(?:\} else )?if \(\((kind == [^()]*)\)\) \{/gm)].flatMap(([, k]) => [...k.matchAll(/kind == (\d+)\.0/g)].map(([, n]) => Number(n)));
  assert.ok(chain.length > 30);
  for (const kind of chain) {
    for (const sort of ['wall', 'floor', 'land', 'stone', 'cards', 'soft']) {
      const has = new RegExp('^ {2}(?:\\} else )?if \\(.*kind == ' + kind + '\\.0', 'm').test(surfaceOf(sort));
      if (sort === sortOf(kind)) assert.ok(has, sort + ' lacks finish ' + kind);
    }
  }
  assert.ok(surfaceOf('wall').length < SURFACE.length * 0.75);
});

test('what a file stores column by column and in steps comes back as it was', () => {
  const zig = (d) => (d < 0 ? -2 * d - 1 : 2 * d);
  const pack = (rows, Kind, stepped) => {                              // as export_site.py planes() and steps() write it
    const wide = rows[0].length;
    const a = Kind.from(rows.flatMap((r, i) => r.map((v, c) => (stepped ? zig(((v - (rows[i - 1]?.[c] ?? 0) + 2 ** (8 * Kind.BYTES_PER_ELEMENT - 1)) & (2 ** (8 * Kind.BYTES_PER_ELEMENT) - 1)) - 2 ** (8 * Kind.BYTES_PER_ELEMENT - 1)) : v))));
    const from = new Uint8Array(a.buffer);
    const [n, across] = [rows.length, wide * Kind.BYTES_PER_ELEMENT];
    const to = new Uint8Array(from.length);
    for (let i = 0; i < n; i += 1) for (let c = 0; c < across; c += 1) to[c * n + i] = from[i * across + c];
    return new Kind(to.buffer);
  };
  const points = [[-32767, 32767, 5, 0], [32767, -32767, -5, 0], [0, 1, 300, 0]];
  const normals = [[126, -126, 0, 0], [-126, 126, 2, 0], [0, 0, -126, 0]];
  const shade = [[255, 0, 128, 7], [0, 255, 1, 2], [9, 8, 7, 6]];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(pack(points, Int16Array, true), 4), 3, 0));
  g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(pack(normals, Int8Array, true), 4), 3, 0));
  g.setAttribute('color', new THREE.BufferAttribute(pack(shade, Uint8Array, false), 4));
  g.setIndex(new THREE.BufferAttribute(pack([[0], [zig(2)], [zig(-1)]], Uint16Array, false), 1));
  const scene = new THREE.Group();
  scene.userData.planes = true;
  scene.add(new THREE.Mesh(g));
  unstep(scene);
  unstep(scene);                                                       // a second time changes nothing
  assert.deepEqual([...g.attributes.position.data.array], points.flat());
  assert.deepEqual([...g.attributes.normal.data.array], normals.flat());
  assert.deepEqual([...g.attributes.color.array], shade.flat());
  assert.deepEqual([...g.index.array], [0, 2, 1]);
});

test('every finish has a number of its own that fits a corner\'s byte, with a board\'s grain or a tree\'s mark', async () => {
  const numbers = Object.values(FINISH);
  assert.equal(new Set(numbers).size, numbers.length, 'two finishes have one number');
  assert.ok(Math.max(...numbers) <= GRAINED && GRAINED + 3 < SOWN && SOWN + GRAINED <= 255);
  for (const way of [0, 1, 2, 3]) {
    const g = new THREE.BoxGeometry(1, 1, 1);
    g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(24 * 4).map((_, i) => [255, 255, 128, way * 64][i % 4]), 4, true));
    const b = makeBundle({ THREE });
    b.add(mesh(g), at(0, 0, 0), paint(FINISH.wood));
    assert.equal((await b.build()).geometry.attributes.vlAux.getZ(0), way ? GRAINED + way : FINISH.wood);
  }
});
