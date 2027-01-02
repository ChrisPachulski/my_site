// The south district: what a visitor meets there opens the writing it stands for, and stands where its models put it.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { CATALOG } from '../../src/lib/catalog.js';
import { makeGround } from '../../src/world/village/ground.js';
import { postOf } from '../../src/world/village/posts.js';
import { south } from '../../src/world/village/districts/south.js';

const BODY = 0.305;                                                  // walk.js CLEAR
const WRITING = [
  'r-twitter-automation', 'automating-microsoft-365-without-azure', 'mtgban-newspaper-updater', 'product-level-analysis-with-r',
  'trading-card-market-analytics-r', 'r-for-client-revenue-analytics', 'revenue-optimization-with-r', 'advertising-analytics-with-r', 'social-advertising-automation-python-sql',
  'r-vs-python-lazy-evaluation', 'baby-hospital-tour-r-docker', 'rtb-win-rate-analysis',
];
const nodes = (mode) => {
  const file = readFileSync(new URL('../../public/world/village/south-' + mode + '.glb', import.meta.url));
  return JSON.parse(file.subarray(20, 20 + file.readUInt32LE(12))).nodes;
};

test('every key of the south\'s posts is a figure or a thing there, and every slug is in the catalogue', () => {
  const asked = [...south.cast.filter((a) => a.verb === 'ask'), ...south.things].map((a) => a.kind ?? a.id);
  assert.deepEqual(Object.keys(south.posts).sort(), [...asked].sort());
  for (const [key, slug] of Object.entries(south.posts)) {
    assert.ok(CATALOG.some((p) => p.slug === slug), key + ' opens ' + slug + ', which is not in the catalogue');
    assert.equal(postOf(key).slug, slug, key);
  }
});

test('each piece of writing given to the south has one place there', () => {
  assert.deepEqual(Object.values(south.posts).sort(), [...WRITING].sort());
});

test('each figure is in its register\'s models, where the plan has it', () => {
  for (const mode of ['day', 'night']) {
    const made = new Map(nodes(mode).filter((n) => n.name.startsWith('fig-')).map((n) => [n.name.slice(4), n.extras]));
    const here = south.cast.filter((a) => a[mode].kind !== 'nobody');      // the post's doves are of the day alone, and three meshes of one bird
    assert.equal(made.size, new Set(here.map((a) => a[mode].figure)).size, mode);
    for (const a of here) {
      const at = made.get(a[mode].figure)?.at;
      assert.ok(at, mode + ': ' + a.id + ' has no ' + a[mode].figure);
      assert.ok(Math.hypot(at[0] - a.at[0], at[1] - a.at[1]) < 0.06, a.id + ' is at ' + at);
    }
  }
});

test('each can be walked up to from the forecourt', () => {
  const g = makeGround();
  for (const { id, at, half = [0.34, 0.34] } of [...south.cast, ...south.things]) {
    const near = [];
    for (let x = at[0] - 4; x <= at[0] + 4; x += 0.25) for (let z = at[1] - 4; z <= at[1] + 4; z += 0.25) {
      const d = Math.hypot(Math.max(0, Math.abs(x - at[0]) - half[0]), Math.max(0, Math.abs(z - at[1]) - half[1]));
      if (d < 2 && g.clear(x, z) >= BODY) near.push([x, z]);
    }
    assert.ok(near.some((to) => g.path([0, 80], to)), id + ': no way to within 2 m of it');
  }
});
