import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { west } from '../../src/world/village/districts/west.js';
import { TOWN } from '../../src/world/village/paint.js';
import { makeGround } from '../../src/world/village/ground.js';
import { CATALOG } from '../../src/lib/catalog.js';

const model = (layer) => {
  const buf = readFileSync(new URL('../../public/world/village/west-' + layer + '.glb', import.meta.url));
  return JSON.parse(buf.subarray(20, 20 + buf.readUInt32LE(12)).toString('utf8'));
};
// The posts this district keeps, all nine: one lost in an edit would leave its place standing and opening nothing.
const KEPT = [
  'autonomous-research-loop', 'bash-fun-download-organizer', 'bash-fun-mac-sync-setup', 'pet-shop-monitoring-with-r', 'r-and-python-comprehensive-setup',
  'r-vs-python-google-sheets', 'r-vs-python-package-management', 'streamlining-smartsheet-with-smartsheet-utils', 'traffic-flow-python-sql',
];

test('the west opens its nine posts, each from a thing or a figure that stands there', () => {
  const there = [...west.things, ...west.cast.filter((a) => a.verb === 'ask')].map((t) => t.id);
  for (const [key, slug] of Object.entries(west.posts)) {
    assert.ok(there.includes(key), key + ' is nothing a visitor can ask');
    assert.ok(CATALOG.some((p) => p.slug === slug), key + ' opens ' + slug + ', which is not in the catalogue');
  }
  for (const id of there) assert.ok(west.posts[id], id + ' opens nothing');
  assert.deepEqual([...new Set(Object.values(west.posts))].sort(), KEPT);
});

test('everybody in the west is in their register\'s model, and whoever has a model to themselves is on the plan\'s spot', () => {
  for (const mode of ['day', 'night']) {
    const gltf = model(mode);
    const shared = (figure) => west.cast.filter((a) => a[mode].figure === figure && a[mode].kind !== 'nobody').length > 1;
    for (const a of west.cast) {
      const { kind, figure } = a[mode];
      const f = gltf.nodes.find((n) => n.name === 'fig-' + figure);
      if (kind === 'nobody') continue;
      assert.ok(f, mode + ': no ' + figure + ' for ' + a.id);
      if (!shared(figure)) assert.ok(Math.hypot(f.extras.at[0] - a.at[0], f.extras.at[1] - a.at[1]) < 0.06, a.id + ' is at ' + f.extras.at);
    }
    for (const m of gltf.materials) assert.ok(TOWN[m.name], m.name);
  }
});

test('whoever is asked something in the west can be stood before, in both registers', () => {
  for (const mode of ['day', 'night']) {
    const g = makeGround();
    g.dress(mode);
    for (const a of west.cast.filter((p) => p.verb === 'ask')) {
      const near = Array.from({ length: 48 }, (_, i) => i * (Math.PI / 24)).some((t) => [1.6, 2.2, 2.8].some((d) => g.still(a.at[0] + Math.sin(t) * d, a.at[1] + Math.cos(t) * d) >= 0.305));
      assert.ok(near, mode + ': nowhere to stand by ' + a.id);
    }
  }
});
