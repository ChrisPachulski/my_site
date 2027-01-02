// Who keeps the visitor further off than others do (plan.js, ROOM). It makes somebody cheaper to draw without making them lighter, so it may not become the easy way past the clock: it has a limit, whoever
// has it is named here, and what they cost counts only from the place it was timed at.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { BODY, FOLK, joinsOf, makeGround } from '../../src/world/village/ground.js';
import { ROOM } from '../../src/world/village/plan.js';

const VISITOR = 0.305;                                 // walk.js CLEAR
const FURTHEST = 0.85;                                 // metres from the middle of them to the visitor's eye: further off than that nobody is near any more, and who is still too dear there has to be built lighter
// The nearest place from which shoot-cost.mjs has timed them ("far" in what it writes). Another room is another cost: time them again, set-cost.mjs, and then write the new place here.
const TIMED = { 'talk-a': 0.81, 'chat-a': 0.74 };
const nearest = (g, a) => Math.min(...Array.from({ length: 72 }, (_, i) => {
  const t = (i * Math.PI) / 36;
  for (let k = 40; k <= 600; k += 1) if (g.clear(a.at[0] + (Math.sin(t) * k) / 100, a.at[1] + (Math.cos(t) * k) / 100) >= VISITOR) return k / 100;
  return Infinity;
}));

test('who keeps the visitor further off is named, was timed from there, and is still near', () => {
  const g = makeGround();
  assert.deepEqual(Object.keys(ROOM).sort(), Object.keys(TIMED).sort());
  for (const [id, room] of Object.entries(ROOM)) {
    const a = FOLK.find((f) => f.id === id);
    assert.equal(a?.room, room, id + ' has the room the plan gives them');
    assert.ok(room > BODY, id + ': nobody lets the visitor nearer than the others do');
    const d = nearest(g, a);
    assert.ok(d <= FURTHEST, id + ' is seen from ' + d + ' m at the nearest, over ' + FURTHEST);
    assert.equal(d, TIMED[id], id + ' was timed from another place than one can stand at now');
  }
});

test('everybody else is as wide as ever, and no way is shut or opened by a room', () => {
  const { solids } = makeGround();
  const things = solids.filter((s) => !s.hull);
  const others = FOLK.filter((a) => a.verb !== 'call' && !(a.id in ROOM));
  assert.ok(others.length > 30);
  for (const a of others) assert.ok(things.some((s) => s.id === a.id && s.x === a.at[0] && s.z === a.at[1] && s.r === BODY), a.id);
  const slopes = (list) => joinsOf(list).map(({ id, only }) => id + (only ?? '')).sort();
  assert.deepEqual(slopes(things), slopes(things.map((s) => (s.id in ROOM ? { ...s, r: BODY } : s))));
});
