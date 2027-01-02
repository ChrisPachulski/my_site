import test from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { ANTAE, BOUNDS, CAST, COLUMNS, FOUNTAIN, GROUND, PLACES, PROPS, STEPS, THINGS, TOWN as EDGE } from '../../src/world/village/plan.js';
import { POSTS, placeSign, postOf, titled } from '../../src/world/village/posts.js';
import { CATALOG } from '../../src/lib/catalog.js';
import { GLOW, PAINT, TOWN } from '../../src/world/village/paint.js';
import { DOOR, KEEPERS, height, makeGround } from '../../src/world/village/ground.js';
import { DISTRICTS } from '../../src/world/village/districts/index.js';
import { WALK } from '../../src/world/village/districts/west.js';
import { FOLLOW, FRIEND, makeCompanion } from '../../src/world/village/companion.js';
import { PROJECTS } from '../../src/content/projects.js';
import { full, gently, terse } from '../../src/world/terse.js';
import { changed, print, withList } from '../../scripts/village/buried.mjs';

const BODY = 0.305;                                                  // walk.js CLEAR
const frames = (pet, n, visitor) => { for (let i = 0; i < n; i += 1) pet.update(1 / 60, visitor(i)); };

test('the ground: eye level on the porch, 0.45 m lower on the piazza, a ramp between', () => {
  assert.equal(height(0, 20), 0);
  assert.equal(height(0, STEPS.z[0]), 0);
  assert.ok(Math.abs(height(0, (STEPS.z[0] + STEPS.z[1]) / 2) - GROUND / 2) < 1e-9);
  assert.equal(height(0, 40), GROUND);
  assert.equal(height(14, 28), GROUND);                              // beside the porch
});

test('the walk from the door to the fountain is open, and everything solid is not', () => {
  const g = makeGround();
  for (let z = DOOR.from; z <= FOUNTAIN.at[1] - FOUNTAIN.r - BODY; z += 0.1) assert.ok(g.clear(0, z) >= BODY, 'blocked at z ' + z.toFixed(1));
  for (const [x, z] of [...COLUMNS.at, ...ANTAE.at]) assert.ok(g.clear(x, z) < 0);
  for (const p of PLACES) assert.ok(g.clear(...p.at) < 0, p.id);
  for (const p of PROPS) assert.ok(g.clear(...(p.at ?? p.from)) < 0.03, p.id);
  for (let x = -40; x <= 40; x += 1.7) for (let z = 10; z <= 100; z += 1.7) assert.ok(Number.isFinite(g.clear(x, z)), 'no clearance at ' + x + ', ' + z);
  for (const [x, z] of [[7, 18], [-7, 18], [0, -14], [BOUNDS.x[1], 50], [BOUNDS.x[0], 50], [EDGE.x[0], 50], [EDGE.x[1], 50], [0, EDGE.z[0]], [0, EDGE.z[1]]]) assert.ok(g.clear(x, z) < BODY, x + ', ' + z);
});

test('the whole town can be walked to from the door: the gate, the garden, the top of the odeon, the stage, the fold, round the rotunda, the wall', () => {
  for (const mode of ['day', 'night']) {
    const g = makeGround();
    g.dress(mode);
    const to = { gate: [0, 151], garden: [17.5, 126], 'the top row': [54.9, 14], stage: [41, 14], fold: [-50, 16], 'behind the rotunda': [0, -20], 'the wall over the gate': [-12, 151.66], 'the wall in the west': [-62.66, 60], 'the wall in the north': [40, -33.66], 'the library porch': [-12, 78.4], 'the shrine porch': [16, 87.2], 'south-east': [50, 146], 'south-west': [-55, 146] };
    for (const [name, at] of Object.entries(to)) {
      const way = g.path([0, DOOR.hand], at);
      assert.ok(way, mode + ': no way to ' + name);
      for (let i = 1; i < way.length; i += 1) assert.ok(g.line(...way[i - 1], ...way[i], 0.3), name + ' leg ' + i);
    }
  }
  assert.ok(Math.abs(height(-30, 151.66) - GROUND - WALK.y) < 1e-9);
  assert.ok(Math.abs(height(54.9, 14) - GROUND - 2.1) < 1e-9);
});

test('nobody falls: along any way there is, the ground never drops or climbs by more than a step', () => {
  const g = makeGround();
  let most = 0;
  for (let x = -63; x <= 57; x += 0.25) for (let z = -34; z <= 152; z += 0.25) {
    if (g.still(x, z) < BODY) continue;
    for (const [dx, dz] of [[0.25, 0], [0, 0.25]]) if (g.still(x + dx, z + dz) >= BODY) most = Math.max(most, Math.abs(height(x + dx, z + dz) - height(x, z)));
  }
  assert.ok(most <= 0.5, most + ' m');
});

test('a district is whole: its ground inside its bounds, its things and people named once, each with a post', () => {
  for (const d of DISTRICTS) {
    for (const key of ['solids', 'surfaces', 'ways', 'via', 'nodes', 'hides', 'cast', 'things']) assert.ok(Array.isArray(d[key]), d.id + ' has no ' + key);
    for (const s of d.solids) {
      const [x, z] = s.at ?? s.from;
      assert.ok(x >= d.bounds.x[0] - 1 && x <= d.bounds.x[1] + 1 && z >= d.bounds.z[0] - 1 && z <= d.bounds.z[1] + 1, d.id + ': ' + s.id + ' at ' + x + ', ' + z);
    }
    for (const t of [...d.things, ...d.cast.filter((a) => a.verb === 'ask')]) assert.ok(postOf(t.kind ?? t.id), d.id + ': ' + t.id + ' has no post');
    for (const key of Object.keys(d.posts)) assert.ok([...d.things, ...d.cast].some((t) => (t.kind ?? t.id) === key), d.id + ': ' + key + ' is nothing a visitor can ask');
  }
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
  frames(pet, 60, () => ({ x: 0, z: 34, speed: 0, out: true }));       // it gets up first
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

test('its two friends wait by it, run with it, settle clear of everything and of each other, and never stand in anything solid', () => {
  const g = makeGround();
  const pet = makeCompanion(g);
  const { friends } = pet.at;
  assert.equal(friends.length, 2);
  const homes = friends.map((f) => [f.x, f.z]);
  for (const [x, z] of homes) assert.ok(g.still(x, z) >= FRIEND.r && Math.hypot(x - pet.at.x, z - pet.at.z) < 2.5);
  frames(pet, 60, () => ({ x: 0, z: 33, speed: 0, out: true }));
  assert.deepEqual(friends.map((f) => [f.x, f.z]), homes);
  assert.deepEqual([pet.at, ...friends].map((d) => d.rest), ['lie', 'lie', 'lie']);      // the three lie together till one is called
  pet.press();
  const up = [];                                                       // one after another: who has a chin on another's back first, who sleeps against it last
  frames(pet, 75, (i) => { [friends[0], pet.at, friends[1]].forEach((d, k) => { if (d.rest !== 'lie') up[k] ??= i; }); return { x: 0, z: 33, speed: 0, out: true }; });
  assert.ok(up[0] <= 2 && Math.abs(up[1] - up[0] - 30) <= 2 && Math.abs(up[2] - up[1] - 30) <= 2, 'up at frames ' + up);
  let worst = Infinity;
  // Out over the piazza at a run, round the fountain, in among the stalls and back through the porch.
  const legs = [[0, 34], [-12, 46], [-12, 62], [9, 66], [16, 50], [6, 40], [0, 26], [0, 18]];
  let at = legs[0];
  for (const to of legs.slice(1)) {
    const n = Math.ceil(Math.hypot(to[0] - at[0], to[1] - at[1]) / 0.12);
    const from = at;
    frames(pet, n, (i) => { for (const f of friends) worst = Math.min(worst, g.still(f.x, f.z)); return { x: from[0] + ((to[0] - from[0]) * i) / n, z: from[1] + ((to[1] - from[1]) * i) / n, speed: 7, out: true }; });
    at = to;
  }
  assert.ok(worst >= FRIEND.r - 0.05, 'clearance ' + worst);
  const visitor = { x: -12, z: 50, speed: 0, out: true };
  frames(pet, 60 * 8, () => visitor);
  pet.press();
  frames(pet, 60 * 6, () => visitor);
  const [a, b] = friends;
  for (const f of friends) {
    assert.equal(f.speed, 0);
    assert.ok(Math.hypot(f.x - pet.at.x, f.z - pet.at.z) < 1.8, 'it is ' + Math.hypot(f.x - pet.at.x, f.z - pet.at.z).toFixed(2) + ' m off');
    assert.ok(Math.hypot(f.x - visitor.x, f.z - visitor.z) > 0.6);
    assert.ok(g.still(f.x, f.z) >= FRIEND.r);
  }
  for (const d of [pet.at, ...friends]) assert.ok(Math.cos(d.yaw - Math.atan2(visitor.x - d.x, visitor.z - d.z)) > 0.9 && !d.turn, 'one sits with its back to who called');
  assert.ok(Math.hypot(a.x - b.x, a.z - b.z) > 0.5);
  assert.equal(a.rest, 'lie');
  assert.equal(b.rest, 'sit');
});

test('told to stay as soon as they are called, all three still turn to the visitor and settle', () => {
  for (const wait of [1, 20, 45, 70, 84, 100, 150]) {
    const pet = makeCompanion(makeGround());
    const visitor = { x: 0, z: 35.7, speed: 0, out: true };
    pet.press();
    frames(pet, wait, () => visitor);
    assert.equal(pet.press(), 'sit');
    frames(pet, 60 * 8, () => visitor);
    assert.deepEqual(pet.at.friends.map((f) => f.rest), ['lie', 'sit'], 'after ' + wait + ' frames');
    for (const d of [pet.at, ...pet.at.friends]) assert.ok(Math.cos(d.yaw - Math.atan2(visitor.x - d.x, visitor.z - d.z)) > 0.9 && !d.speed && !d.turn, 'after ' + wait + ' frames one has its back to them');
  }
});

test('after a run it comes to who called and stands by them before it leads them anywhere', () => {
  for (const fps of [15, 30, 60]) {
    const pet = makeCompanion(makeGround());
    const step = (v) => pet.update(1 / fps, v);
    for (let t = 0; t < 1; t += 1 / fps) step({ x: 0.25, z: 38.9, speed: 0, out: true });
    pet.press();
    let v = { x: 0.25, z: 38.9, speed: 0, out: true };
    for (let t = 0; t < 1; t += 1 / fps) step(v);
    for (let gone = 0; gone < 15.5; gone += 13 / fps) step(v = { x: 0.25 + gone * Math.SQRT1_2, z: 38.9 + gone * Math.SQRT1_2, speed: 13, out: true });
    v = { ...v, speed: 0 };
    let by = 0;
    for (let t = 0; t < 8 && pet.at.mode === 'follow'; t += 1 / fps) { step(v); if (pet.at.mode === 'follow' && !pet.at.speed && Math.hypot(pet.at.x - v.x, pet.at.z - v.z) < 3) by += 1 / fps; }
    assert.equal(pet.at.mode, 'lead');
    assert.ok(by > 0.8, 'by them for ' + by.toFixed(2) + ' s at ' + fps + ' frames a second');
  }
});

test('once called it never turns but on its feet: walking, or stepping where it stands', () => {
  for (const fps of [30, 60, 144]) {
    const pet = makeCompanion(makeGround());
    pet.press();
    let v = { x: 0, z: 36, speed: 0, out: true };
    const seen = { slid: 0, stepped: 0, squared: 0 };
    const step = () => {
      const was = pet.at.yaw;
      pet.update(1 / fps, v);
      const by = Math.abs(Math.atan2(Math.sin(pet.at.yaw - was), Math.cos(pet.at.yaw - was)));
      if (by < 1e-9) return;
      if (pet.at.speed > 0) return;
      if (pet.at.turn > 0) seen.stepped += 1;
      else seen.slid += 1;
    };
    const stay = (s) => { for (let t = 0; t < s; t += 1 / fps) step(); };
    stay(2);
    // Out, about, back and into the room, stopping at each for less than it takes to lead off.
    for (const [x, z] of [[-12, 46], [-12, 60], [10, 64], [14, 50], [2, 40], [0, 30]]) {
      const [ax, az] = [v.x, v.z];
      const n = Math.ceil((Math.hypot(x - ax, z - az) / 9) * fps);
      for (let i = 1; i <= n; i += 1) { v = { x: ax + ((x - ax) * i) / n, z: az + ((z - az) * i) / n, speed: 9, out: true }; step(); }
      v = { ...v, speed: 0 };
      stay(1.9);
      if (!pet.at.speed && !pet.at.turn && Math.cos(pet.at.yaw - Math.atan2(v.x - pet.at.x, v.z - pet.at.z)) > Math.cos(1.31)) seen.squared += 1;
    }
    v = { x: 0, z: 8, speed: 0, out: false };
    stay(5);
    assert.equal(seen.slid, 0, 'it slid round on ' + seen.slid + ' frames at ' + fps);
    assert.ok(seen.stepped > 5 && seen.squared >= 5, JSON.stringify(seen));
    assert.ok(!pet.at.speed && !pet.at.turn, 'it steps on for ever at the porch');
  }
});

test('till they are called the dachshunds lie and keep still, and the wyrmling stands and turns to who comes', () => {
  for (const [mode, rest, turned] of [['day', 'lie', false], ['night', null, true]]) {
    const g = makeGround();
    g.dress(mode);
    const pet = makeCompanion(g);
    const was = pet.at.yaw;
    frames(pet, 120, () => ({ x: 2, z: 36, speed: 0, out: true }));
    assert.equal(pet.at.rest, rest);
    assert.equal(Math.abs(pet.at.yaw - was) > 0.5, turned);
    assert.ok(pet.at.look);
  }
});

// They stop running together, so each picks its place while the other is still on its way to its own.
test('its two friends settle clear of each other wherever it stops: all over the piazza, and by every keeper', () => {
  const g = makeGround();
  const spots = [];
  for (let x = -24; x <= 24; x += 6) for (let z = 20; z <= 76; z += 7) if (g.still(x, z) >= 0.35) spots.push({ at: [x, z], keeper: null });
  for (const keeper of KEEPERS) {
    for (let k = 0; k < 12; k += 1) {
      const at = [keeper.actor.at[0] + Math.sin((k * Math.PI) / 6) * 6, keeper.actor.at[1] + Math.cos((k * Math.PI) / 6) * 6];
      if (g.still(...at) >= 0.35) spots.push({ at, keeper });
    }
  }
  let tried = 0;
  for (const { at, keeper } of spots) {
    const way = g.path([0, 33], at, 0.3);
    if (!way) continue;
    const ground = makeGround();
    const pet = makeCompanion(ground);
    for (const k of KEEPERS) if (k !== keeper) pet.meet(k.project);     // it leads to this one, or stays by the visitor
    pet.press();
    let v = { x: 0, z: 33, speed: 5, out: true };
    for (const [x, z] of way.slice(1)) {
      const from = v;
      const n = Math.max(1, Math.ceil(Math.hypot(x - from.x, z - from.z) / (5 / 60)));
      frames(pet, n, (i) => { v = { ...from, x: from.x + ((x - from.x) * (i + 1)) / n, z: from.z + ((z - from.z) * (i + 1)) / n }; return v; });
    }
    v = { ...v, speed: 0 };
    frames(pet, 60 * 15, () => v);
    const [a, b] = pet.at.friends;
    const where = 'the visitor at ' + at.map((n) => n.toFixed(1)) + (keeper ? ' by ' + keeper.project : '');
    assert.deepEqual([pet.at.speed, a.speed, b.speed], [0, 0, 0], where);
    const d = Math.hypot(a.x - b.x, a.z - b.z);
    assert.ok(d >= FRIEND.apart - 0.12, d.toFixed(2) + ' m apart, ' + where);      // each stops within 0.12 m of its place
    tried += 1;
  }
  assert.ok(tried >= 60, 'only ' + tried + ' stands tried');
});

// The plan and the models are two statements of one town: the figures stand where the plan has them.
test('every one of the cast is in their register\'s model, on the plan\'s spot, and every material has a paint', () => {
  for (const mode of ['day', 'night']) {
    const buf = readFileSync(new URL('../../public/world/village/town-' + mode + '.glb', import.meta.url));
    const gltf = JSON.parse(buf.subarray(20, 20 + buf.readUInt32LE(12)).toString('utf8'));
    for (const a of CAST) {
      if (a[mode].kind === 'nobody') continue;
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
  const all = [...CAST, ...THINGS, ...DISTRICTS.flatMap((d) => [...d.cast, ...d.things])];
  assert.equal(new Set(all.map((a) => a.id)).size, all.length, 'an id is used twice');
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
  assert.deepEqual(placeSign([0.1, 0.05], 0.3, [0.535, 0.1], [1.026, lens]), { x: 0.4, y: 0.05, k: 1, way: 'own' });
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

// terse() holds each against what full() makes of it, and gives null for one that would not come back the same.
test('the town\'s models come back from their shorter copies number for number', () => {
  const dir = new URL('../../public/world/village/', import.meta.url);
  const names = readdirSync(dir).filter((f) => f.endsWith('.glb') && f !== 'backdrop.glb');
  assert.equal(names.length, 12);
  for (const f of names) {
    const { buffer } = new Uint8Array(readFileSync(new URL(f, dir)));
    const short = terse(buffer);
    assert.ok(short, f + ' cannot be written shorter');
    assert.ok(gzipSync(short).length < 0.95 * gzipSync(new Uint8Array(buffer)).length, f + ' gains nothing by it');
  }
});

// scripts/bury-village-faces.mjs: a wall built again elsewhere no longer hides what it hid, and there would be a hole.
test('no built file leaves out a face that another hid before it was built again', () => {
  const dir = new URL('../../public/world/village/', import.meta.url);
  const files = Object.fromEntries(readdirSync(dir).filter((f) => f.endsWith('.glb') && f !== 'backdrop.glb').map((f) => [f.slice(0, -4), readFileSync(new URL(f, dir))]));
  const prints = Object.fromEntries(Object.entries(files).map(([name, bytes]) => [name, print(bytes)]));
  assert.equal(Object.keys(files).length, 12);
  for (const [name, bytes] of Object.entries(files)) assert.deepEqual(changed(bytes, prints) ?? [], [], name + ': node scripts/bury-village-faces.mjs');
  const some = withList(files['west-day'], new Uint8Array(20).fill(1, 3), { 'west-day': prints['west-day'], 'west-shell': 'another' });
  assert.equal(print(some), prints['west-day']);
  assert.deepEqual(changed(some, prints), ['west-shell']);
});

// rig.js takes the plain file when a copy throws, so one that came damaged has to: never a model with holes in it.
test('a shorter copy that came damaged is refused, and one read in slices is the same', async () => {
  const { buffer } = new Uint8Array(readFileSync(new URL('../../public/world/village/west-day.glb', import.meta.url)));
  const { buffer: short } = terse(buffer);
  const n = short.byteLength;
  for (const at of [0, 3, 7, 100, n >> 6, n >> 3, n >> 1, n - 4, n - 1]) {
    assert.throws(() => full(short.slice(0, at)), undefined, 'cut at ' + at + ' of ' + n);
    await assert.rejects(gently(short.slice(0, at)), undefined, 'cut at ' + at + ' of ' + n);
  }
  const wrong = short.slice(0);
  new Uint8Array(wrong)[0] ^= 1;
  assert.throws(() => full(wrong), /not a model/);
  assert.deepEqual(new Uint8Array(await gently(short)), new Uint8Array(full(short)));
});
