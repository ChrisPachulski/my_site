// The east district's own: what is there to be asked, who is there, and that the built files hold them (public/world/village/east-*.glb).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { east } from '../../src/world/village/districts/east.js';
import { postOf } from '../../src/world/village/posts.js';
import { DOOR, makeGround } from '../../src/world/village/ground.js';
import { CATALOG } from '../../src/lib/catalog.js';

const GIVEN = ['five-bullets-four-routes', 'swift-was-the-fourth-binding', 'classifying-call-center-agents-genesys', 'clickhouse-with-python-and-r', 'advanced-sql-techniques', 'salesforce-with-python-and-soql', 'streamlining-sharepoint-with-python', 'production-python-on-windows-task-scheduler'];
const keyOf = (t) => t.kind ?? t.id;
const nodes = (name) => {
  const glb = readFileSync(new URL('../../public/world/village/' + name + '.glb', import.meta.url));
  return JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)).toString('utf8')).nodes;
};

test('each post of the east has a thing or a figure to open it, and each is in the catalogue', () => {
  const asked = [...east.things, ...east.cast].map(keyOf);
  const slugs = new Set(CATALOG.map((p) => p.slug));
  for (const [key, slug] of Object.entries(east.posts)) {
    assert.ok(asked.includes(key), key + ' is nothing a visitor can ask');
    assert.ok(slugs.has(slug), slug + ' is not in the catalogue');
  }
  assert.deepEqual([...new Set(Object.values(east.posts))].sort(), [...GIVEN].sort());
});

test('everything here that can be asked opens its post', () => {
  for (const t of [...east.things, ...east.cast.filter((a) => a.verb)]) assert.equal(postOf(keyOf(t))?.slug ?? postOf(keyOf(t)), east.posts[keyOf(t)], t.id);
});

test('everybody of the plan is in the built files, by day and after hours', () => {
  for (const mode of ['day', 'night']) {
    const there = new Set(nodes('east-' + mode).map((n) => n.name));
    for (const a of east.cast) assert.ok(there.has('fig-' + a[mode].figure), mode + ': no fig-' + a[mode].figure);
  }
});

test('a visitor can walk from the door to within a few steps of each thing and figure', () => {
  for (const mode of ['day', 'night']) {
    const g = makeGround();
    g.dress(mode);
    for (const t of [...east.things, ...east.cast]) {
      const [x, z] = t.at;
      const spots = Array.from({ length: 24 }, (_, k) => [x + 3 * Math.sin((k * Math.PI) / 12), z + 3 * Math.cos((k * Math.PI) / 12)]);
      assert.ok(spots.some(([a, b]) => g.still(a, b) >= 0.305 && g.path([0, DOOR.hand], [a, b])), mode + ': no way to ' + t.id);
    }
  }
});
