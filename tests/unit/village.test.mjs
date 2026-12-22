import test from 'node:test';
import assert from 'node:assert/strict';
import { BOUNDS, CAST, COLUMNS, FOUNTAIN, GROUND, PLACES, PROPS } from '../../src/world/village/plan.js';
import { GLOW, PAINT } from '../../src/world/village/paint.js';
import { DOOR, KEEPERS, height, makeGround } from '../../src/world/village/ground.js';
import { FOLLOW, makeCompanion } from '../../src/world/village/companion.js';
import { PROJECTS } from '../../src/content/projects.js';

const BODY = 0.305;                                                  // walk.js CLEAR
const frames = (pet, n, visitor) => { for (let i = 0; i < n; i += 1) pet.update(1 / 60, visitor(i)); };

test('the ground: eye level on the porch, 0.45 m lower on the piazza, a ramp between', () => {
  assert.equal(height(20), 0);
  assert.equal(height(31.5), 0);
  assert.ok(Math.abs(height(31.95) - GROUND / 2) < 1e-9);
  assert.equal(height(40), GROUND);
});

test('the walk from the door to the fountain is open, and everything solid is not', () => {
  const g = makeGround();
  for (let z = DOOR.from; z <= FOUNTAIN.at[1] - FOUNTAIN.r - BODY; z += 0.1) assert.ok(g.clear(0, z) >= BODY, 'blocked at z ' + z.toFixed(1));
  for (const [x, z] of COLUMNS.at) assert.ok(g.clear(x, z) < 0);
  for (const p of PLACES) assert.ok(g.clear(...p.at) < 0, p.id);
  for (const p of PROPS.filter((q) => q.r > 0)) assert.ok(g.clear(...p.at) < 0, p.model);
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

test('the cast is painted in both registers, and every paint reads', () => {
  for (const a of CAST) for (const mode of ['day', 'night']) for (const css of Object.values(a[mode].colors)) if (css) assert.match(css, /^#[0-9a-f]{6}$/);
  for (const table of [PAINT, GLOW]) for (const mode of ['day', 'night']) for (const [key, spec] of Object.entries(table[mode])) {
    assert.match(spec[0], /^#[0-9a-f]{6}$/, key);
    assert.equal(spec.length, 3, key);
  }
});
