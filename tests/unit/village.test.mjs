import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { ANTAE, BOUNDS, CAST, COLUMNS, FOUNTAIN, GROUND, PLACES, PROPS, STEPS, THINGS } from '../../src/world/village/plan.js';
import { POSTS, placeSign, postOf, titled } from '../../src/world/village/posts.js';
import { CATALOG } from '../../src/lib/catalog.js';
import { GLOW, PAINT, TOWN } from '../../src/world/village/paint.js';
import { DOOR, KEEPERS, height, makeGround } from '../../src/world/village/ground.js';
import { FOLLOW, makeCompanion } from '../../src/world/village/companion.js';
import { PROJECTS } from '../../src/content/projects.js';

const BODY = 0.305;                                                  // walk.js CLEAR
const frames = (pet, n, visitor) => { for (let i = 0; i < n; i += 1) pet.update(1 / 60, visitor(i)); };

test('the ground: eye level on the porch, 0.45 m lower on the piazza, a ramp between', () => {
  assert.equal(height(20), 0);
  assert.equal(height(STEPS.z[0]), 0);
  assert.ok(Math.abs(height((STEPS.z[0] + STEPS.z[1]) / 2) - GROUND / 2) < 1e-9);
  assert.equal(height(40), GROUND);
});

test('the walk from the door to the fountain is open, and everything solid is not', () => {
  const g = makeGround();
  for (let z = DOOR.from; z <= FOUNTAIN.at[1] - FOUNTAIN.r - BODY; z += 0.1) assert.ok(g.clear(0, z) >= BODY, 'blocked at z ' + z.toFixed(1));
  for (const [x, z] of [...COLUMNS.at, ...ANTAE.at]) assert.ok(g.clear(x, z) < 0);
  for (const p of PLACES) assert.ok(g.clear(...p.at) < 0, p.id);
  for (const p of PROPS) assert.ok(g.clear(...p.at) < 0, p.id);
  for (let x = -40; x <= 40; x += 1.7) for (let z = 10; z <= 100; z += 1.7) assert.ok(Number.isFinite(g.clear(x, z)), 'no clearance at ' + x + ', ' + z);
  for (const [x, z] of [[7, 18], [-7, 18], [14, 28], [BOUNDS.x[1], 50], [BOUNDS.x[0], 50], [0, BOUNDS.z[1]], [30, 34.6]]) assert.ok(g.clear(x, z) < BODY, x + ', ' + z);
});

test('every keeper can be walked up to from the door, and has a case study', () => {
  const g = makeGround();
  assert.deepEqual(KEEPERS.map((k) => k.project).sort(), ['grandline', 'mortgage-ops', 'recask']);
  for (const { project, actor } of KEEPERS) {
    assert.ok(PROJECTS.some((p) => p.id === project), project);
    const stand = g.snap(actor.at[0] + (actor.at[0] > 0 ? -2.6 : 2.6), actor.at[1], BODY);
    const way = g.path([0, DOOR.hand], stand);
    assert.ok(way, 'no way to ' + project);
    for (let i = 1; i < way.length; i += 1) assert.ok(g.line(...way[i - 1], ...way[i], 0.3), project + ' leg ' + i);
  }
});

test('the companion waits, follows when called, and never stands in anything solid', () => {
  const g = makeGround();
  const pet = makeCompanion(g);
  const start = [pet.at.x, pet.at.z];
  frames(pet, 60, () => ({ x: 0, z: 34, speed: 0, out: true }));
  assert.deepEqual([pet.at.x, pet.at.z], start);
  assert.equal(pet.press(), 'follow');
  let worst = Infinity;
  const walk = (i) => { worst = Math.min(worst, g.still(pet.at.x, pet.at.z)); return { x: -Math.min(12, i * 0.15), z: 34 + Math.min(12, i * 0.15), speed: i < 80 ? 9 : 0, out: true }; };
  frames(pet, 110, walk);
  assert.ok(Math.hypot(pet.at.x + 12, pet.at.z - 46) < 3, 'it is ' + Math.hypot(pet.at.x + 12, pet.at.z - 46).toFixed(2) + ' m away');
  assert.ok(worst >= FOLLOW.r - 0.05, 'clearance ' + worst);
  assert.equal(pet.press(), 'sit');
  const sat = [pet.at.x, pet.at.z];
  frames(pet, 60, (i) => ({ x: -12 + i * 0.1, z: 46, speed: 6, out: true }));
  assert.deepEqual([pet.at.x, pet.at.z], sat);
});

test('while the visitor stands, it leads to the nearest keeper not yet met and looks back', () => {
  const g = makeGround();
  const pet = makeCompanion(g);
  const visitor = { x: 14, z: 50, speed: 0, out: true };
  pet.press();
  let worst = Infinity;
  const seen = [];
  for (let k = 0; k < 3; k += 1) {
    frames(pet, 60 * 25, () => { worst = Math.min(worst, g.still(pet.at.x, pet.at.z)); return visitor; });
    assert.equal(pet.at.mode, 'lead');
    const { project, actor } = KEEPERS.map((q) => ({ ...q, d: Math.hypot(q.actor.at[0] - pet.at.x, q.actor.at[1] - pet.at.z) })).sort((a, b) => a.d - b.d)[0];
    assert.ok(Math.abs(Math.hypot(actor.at[0] - pet.at.x, actor.at[1] - pet.at.z) - FOLLOW.stop) < 0.4, project);
    assert.ok(Math.cos(pet.at.yaw - Math.atan2(visitor.x - pet.at.x, visitor.z - pet.at.z)) > 0.95, 'not looking back');
    seen.push(project);
    pet.meet(project);
    frames(pet, 1, () => ({ ...visitor, speed: 1 }));
  }
  assert.equal(new Set(seen).size, 3);
  assert.ok(worst >= FOLLOW.r - 0.05, 'clearance ' + worst);
  frames(pet, 60 * 20, () => visitor);
  assert.equal(pet.at.mode, 'follow');                               // nobody left to lead to: it stays by the visitor
});

// The plan and the models are two statements of one town: the figures stand where the plan has them.
test('every one of the cast is in their register\'s model, on the plan\'s spot, and every material has a paint', () => {
  for (const mode of ['day', 'night']) {
    const buf = readFileSync(new URL('../../public/world/village/town-' + mode + '.glb', import.meta.url));
    const gltf = JSON.parse(buf.subarray(20, 20 + buf.readUInt32LE(12)).toString('utf8'));
    for (const a of CAST) {
      const f = gltf.nodes.find((n) => n.name === 'fig-' + a[mode].figure);
      assert.ok(f, a[mode].figure);
      assert.ok(f.extras.bones.length <= 32, a[mode].figure + ' has more bones than the material turns');
      const off = a.id === 'watcher' ? 0.6 : 0.06;                       // they stand clear of the stool the layout puts them in
      assert.ok(Math.hypot(f.extras.at[0] - a.at[0], f.extras.at[1] - a.at[1]) < off, a.id + ' is at ' + f.extras.at);
    }
    for (const m of gltf.materials) assert.ok(TOWN[m.name], m.name);
  }
});

test('everything that can be asked opens a post of the catalogue, under the post\'s own title', () => {
  const asked = [...CAST.filter((a) => a.verb === 'ask').map((a) => a.id), ...THINGS.map((t) => t.kind ?? t.id)];
  for (const key of asked) assert.ok(postOf(key), key + ' has no post');
  for (const [key, slug] of Object.entries(POSTS)) {
    assert.ok(CATALOG.some((p) => p.slug === slug), key + ' opens ' + slug + ', which is not in the catalogue');
    assert.ok(asked.includes(key), key + ' is nothing a visitor can ask');
  }
  assert.equal(new Set([...CAST, ...THINGS].map((a) => a.id)).size, CAST.length + THINGS.length, 'an id is used twice');
  for (const p of CATALOG) {
    const { short, hook } = titled(p);
    assert.equal(hook ? short + ': ' + hook : short, p.title);
  }
});

test('a sign is whole inside the view wherever its thing is, and where it was put when that is inside', () => {
  const lens = Math.tan(Math.PI / 6);                                // walk.js FOV, 60 degrees
  for (const aspect of [0.46, 1, 16 / 9, 2576 / 1079]) for (const tall of [0.08, 0.24]) {
    const half = [lens * aspect, lens];
    for (let x = -40; x <= 40; x += 0.37) for (let y = -40; y <= 40; y += 0.37) for (const side of [0, 0.4, 6]) {
      const s = placeSign([x, y], side, [0.535, tall], half);
      assert.ok(Math.abs(s.x) + (0.535 * s.k) / 2 <= half[0] && s.y >= -half[1] && s.y + tall * s.k <= half[1], aspect + ': ' + [x, y, side]);
    }
  }
  assert.deepEqual(placeSign([0.1, 0.05], 0.3, [0.535, 0.1], [1.026, lens]), { x: 0.4, y: 0.05, k: 1 });
});

test('everything that can be asked can be stood before', () => {
  const g = makeGround();
  for (const thing of THINGS) for (const mode of ['day', 'night']) {
    const t = { ...thing, ...thing[mode] };
    const [x, z] = t.at;
    const near = [];
    for (let px = BOUNDS.x[0]; px <= BOUNDS.x[1]; px += 1) for (let pz = Math.max(33, t.past ?? 0); pz <= BOUNDS.z[1]; pz += 1) {
      if (g.clear(px, pz) >= BODY) near.push(Math.hypot(Math.max(0, Math.abs(px - x) - t.half[0]), Math.max(0, Math.abs(pz - z) - t.half[1])));
    }
    assert.ok(Math.min(...near) < (t.reach ?? 7) - 1, t.id + ' is ' + Math.min(...near).toFixed(1) + ' m from anywhere to stand');
  }
});

test('every paint reads', () => {
  for (const [key, [day, night, , ...light]] of Object.entries(TOWN)) {
    for (const css of [day, night]) assert.match(css, /^#[0-9a-f]{6}$/, key);
    assert.ok(light.length === 2 && light.every((v) => v >= 0), key);
  }
  for (const table of [PAINT, GLOW]) for (const mode of ['day', 'night']) for (const [key, spec] of Object.entries(table[mode])) {
    assert.match(spec[0], /^#[0-9a-f]{6}$/, key);
    assert.equal(spec.length, 3, key);
  }
});
