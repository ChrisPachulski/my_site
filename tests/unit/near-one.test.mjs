import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { HALF, MOST, SPOT, TIME, arrival, asDrawn, company, costs, dearest, dotAt, fetching, inSight, nextBody, offBy, risen, stock, together, total } from '../../src/world/village/one.js';

// the site's own paces, out of walk.js
const [WALK, JOG] = ['WALK', 'JOG'].map((name) => Number(readFileSync(new URL('../../src/world/walk.js', import.meta.url), 'utf8').match(new RegExp('^const ' + name + ' = ([0-9.]+);', 'm'))[1]));
const LENS = (60 * Math.PI) / 180;
const person = (id) => ({ id, woken: 0, wake() { this.woken += 1; } });
// somebody in a view half a radian and more to each side, so many radians round from the north
const at = (turn, soon, cost = 0.3, fixed = false) => ({ turn, half: 0.6, far: soon * 3, soon, cost, fixed });
const settled = (place, all) => { for (const [who, now] of all) place.asks(who, now); return all.map(([who, now]) => place.asks(who, now)); };

test('a dot is as many metres as it is on that screen, through that lens', () => {
  assert.ok(Math.abs(dotAt(14.35, LENS, 1080) - 0.01497) < 1e-4);
  assert.ok(dotAt(14, LENS, 2160) < dotAt(14, LENS, 1080) / 1.99 && dotAt(14, LENS * 1.1, 1080) > dotAt(14, LENS, 1080));
});

// Metres each of their bodies is off the whole one; a far one that was not made of theirs says nothing of itself.
const ERRORS = [[0.02, 0.007, 0], [0.03, 0.004, 0], [Infinity, 0.007, 0]];
const ALL = [true, true, true];

test('in view no body takes the place of another where more than half a dot lies between them, at any pace and on any screen', () => {
  let [steps, missed] = [[0, 0, 0], 0];
  for (const tall of [720, 1080, 2160]) for (const errors of ERRORS) for (const pace of [1.4, WALK, JOG]) for (const fps of [30, 60]) for (const late of [0, 6]) {
    let now = 0;
    for (let i = 0; i < 20 * fps; i += 1) {
      const t = i / fps;
      const far = Math.max(1, 90 - pace * t) + (t > 12 ? pace * (t - 12) : 0);
      const dot = dotAt(far, LENS, tall);
      const to = nextBody({ now, here: true, seen: true, has: [true, t >= late / 2, t >= late], errors, dot });
      if (to !== now) { assert.ok(Math.max(errors[to], errors[now]) <= HALF * dot, [tall, errors, pace, far].join()); steps[to] += 1; }
      if (!late && errors[0] < 1 && dotAt(90, LENS, tall) > 2.3 * errors[0] && errors[to] > HALF * dot) missed += 1;
      now = to;
    }
  }
  assert.ok(steps.every((n) => n > 10) && missed === 0, steps + ' steps, ' + missed + ' frames of a body whose faults can be seen');
});

test('a body that came late is not taken until nobody looks, and a far one that is not theirs gives way only then', () => {
  const near = { errors: ERRORS[0], dot: 0.002 };
  assert.equal(nextBody({ now: 0, here: true, seen: true, has: ALL, ...near }), 0);
  assert.equal(nextBody({ now: 1, here: true, seen: true, has: ALL, ...near }), 1);
  assert.equal(nextBody({ now: 1, here: true, seen: false, has: ALL, ...near }), 2);
  assert.equal(nextBody({ now: 0, here: false, seen: false, has: ALL, ...near }), 1, 'without a place the light one is the best there is');
  assert.equal(nextBody({ now: 2, here: false, seen: true, has: ALL, ...near }), 2);
  assert.equal(nextBody({ now: 0, here: true, seen: true, has: ALL, errors: ERRORS[2], dot: 1 }), 0);
  assert.equal(nextBody({ now: 0, here: true, seen: false, has: ALL, errors: ERRORS[2], dot: 1 }), 1);
  assert.equal(nextBody({ now: 0, here: true, seen: false, has: [true, false, false], errors: [Infinity, Infinity, 0], dot: 1 }), 0);
});

test('the outline and the look both count, the worse of them, and what is not known is not good enough', () => {
  assert.equal(offBy(0.007, 0.004), 0.007);
  assert.equal(offBy(0.004, 0.012), 0.012);
  for (const [a, b] of [[0.007, undefined], [undefined, 0.004], [undefined, undefined], [null, 0.004], [NaN, 0.004]]) assert.equal(offBy(a ?? undefined, b), Infinity);
  const far = (look) => Array.from({ length: 400 }, (_, i) => 40 - i * 0.1).find((d) => nextBody({ now: 1, here: true, seen: true, has: ALL, errors: [Infinity, offBy(0.007, look), 0], dot: dotAt(d, LENS, 1080) }) === 2);
  assert.ok(far(0.004) < 15 && far(0.014) > 28, 'a look that is told apart farther off brings the whole one in farther off');
  assert.equal(far(undefined), undefined);
});

test('nobody swings at an edge', () => {
  for (const [error, from] of [[0.007, 1], [0.02, 0]]) {
    let [now, changes] = [from, 0];
    for (let i = 0; i < 600; i += 1) { const to = nextBody({ now, here: true, seen: true, has: ALL, errors: ERRORS[0], dot: (error / HALF) * (1.12 + 0.08 * Math.sin(i)) }); if (to !== now) changes += 1; now = to; }
    assert.ok(changes <= 1, String(changes));
  }
});

test('whoever the visitor is soonest at comes first, by the pace they come at', () => {
  const [ahead, aside] = [arrival(), arrival()];
  let [a, b] = [0, 0];
  for (let t = 0; t <= 2; t += 1 / 60) { const z = 40 - WALK * t; a = ahead(Math.hypot(0, z), t); b = aside(Math.hypot(15, z - 30), t); }
  assert.ok(Math.abs(a - 22 / WALK) < 0.2 && b > a, a + ' ' + b);
  const still = arrival();
  for (let t = 0; t < 2; t += 1 / 60) a = still(6, t);
  assert.equal(a, 4);
});

test('the soonest have a place, as many as can be drawn in one view within the time', () => {
  const [a, b, c, d] = ['a', 'b', 'c', 'd'].map(person);
  assert.equal(MOST, 3);
  assert.deepEqual(settled(company({ pairs: [] }), [[a, at(0, 1, 0.1)], [b, at(0.2, 2, 0.1)], [c, at(-0.3, 3, 0.1)], [d, at(0.1, 4, 0.1)]]), [true, true, true, false]);
  assert.deepEqual(settled(company({ pairs: [] }), [[a, at(0, 1, 0.5)], [b, at(0.2, 2, 0.5)], [c, at(-0.3, 3, 0.5)]]), [true, true, false]);
  for (const cost of [TIME * 0.5, TIME, TIME * 3]) assert.equal(company().asks(a, at(0.1, 1, cost)), true, 'one alone is drawn whatever they cost');
});

test('who stands behind the visitor has a place beside those before them: no one view has both', () => {
  const [a, b, c] = ['a', 'b', 'c'].map(person);
  assert.deepEqual(settled(company({ pairs: [] }), [[a, at(0, 1, 0.9)], [b, at(Math.PI, 1, 0.9)], [c, at(0.4, 2, 0.9)]]), [true, true, false]);
});

test('whoever would be seen to change keeps their place, whoever else comes, and who loses one is woken', () => {
  const [a, b, c] = ['a', 'b', 'c'].map(person);
  const place = company({ pairs: [] });
  assert.deepEqual(settled(place, [[a, at(0, 2, 0.8)]]), [true]);
  assert.deepEqual(settled(place, [[a, at(0, 2, 0.8, true)], [b, at(0.3, 0.5, 0.8)]]), [true, false]);
  place.asks(b, null);
  assert.equal(place.asks(a, at(0, 2, 0.8)), true);
  assert.equal(place.asks(b, at(0.3, 0.5, 0.8)), true);
  assert.ok(a.woken > 0);
  assert.equal(place.asks(c, at(0.1, 0.49, 0.8)), false, 'two as far off as each other do not take turns');
  assert.equal(place.asks(b, null), false);
  assert.equal(place.asks(c, at(0.1, 0.49, 0.8)), true);
});

test('two who were timed together have a place both or neither, where both can be shown', () => {
  const pairs = [{ who: ['a', 'b'], at: [0.6, 2.2], cost: [1.19, 0.7], spot: true }];
  const [a, b, c] = ['a', 'b', 'c'].map(person);
  assert.deepEqual(settled(company({ pairs }), [[a, at(0, 2, 0.5)], [b, at(0.1, 3, 0.5)], [c, at(0.2, 2.5, 0.5)]]), [true, true, false]);
  assert.deepEqual(settled(company({ pairs }), [[a, at(0, 2, 0.5)], [c, at(0.2, 2.5, 0.5)]]), [true, true]);
});

test('only so many have their files here, those the visitor is soonest at, and nobody loses them while they are looked at', () => {
  const first = stock(2);
  const [a, b, c] = ['a', 'b', 'c'].map(person);
  assert.equal(first.asks(a, 5), true);
  assert.equal(first.asks(b, 6), true);
  assert.equal(first.asks(c, 7), false);
  assert.equal(first.asks(b, 6, true), true);
  assert.equal(first.asks(a, 5, true), true);
  assert.equal(first.asks(c, 4.5), false, 'hardly sooner is not enough');
  assert.equal(first.asks(c, 2), true);
  assert.equal(first.asks(b, 6, true), false);
  assert.equal(first.asks(b, 6, true, true), true);
  assert.equal(first.asks(a, Infinity), false);
});

test('the dearest view counts, and not all there are', () => {
  const q = (turn, ms, far = 3) => ({ id: 'x' + turn, ms, far, turn });
  const near = (x, y) => assert.ok(Math.abs(x - y) < 1e-9, x + ' and not ' + y);
  near(dearest([q(0, 0.5), q(0.5, 0.4), q(3, 0.7)], 0.6, []), 0.9);
  near(dearest([q(3.1, 0.5), q(-3.1, 0.4)], 0.6, []), 0.9);              // round the back, where the angle starts again
  near(dearest([q(0, 0.5), q(1, 0.5), q(2, 0.5)], 0.6, []), 1);
  near(dearest([q(0, 0.5), q(2, 0.5)], Math.PI, []), 1);
});

test('two who were timed together cost that, by the nearer of them, and a third adds his own', () => {
  const pairs = [{ who: ['a', 'b'], at: [0.6, 0.9, 2.2], cost: [1.1, 0.9, 0.6], spot: true }];
  const [a, b, c] = [['a', 0.8, 0.95], ['b', 0.7, 1.4], ['c', 0.4, 3]].map(([id, ms, far]) => ({ id, ms, far }));
  const near = (x, y) => assert.ok(Math.abs(x - y) < 1e-9, x + ' and not ' + y);
  near(total([a, b], pairs), 0.9);
  near(total([b, c, a], pairs), 1.3);
  near(total([a, b], []), 1.5);                                       // without a timing the sum counts
  near(total([a, c], pairs), 1.2);
  near(total([{ ...a, far: 0.3 }, b], pairs), 1.1);
  near(total([{ ...a, far: 0.89 }, b], pairs), 1.1);                  // between two distances the nearer one's
  near(total([{ ...a, far: 9 }, { ...b, far: 9 }], pairs), 0.8);      // never less than either alone,
  near(total([{ ...a, ms: 0.2 }, { ...b, ms: 0.3 }], pairs), 0.5);    // or more than both
});

test('whoever was timed with the old shade costs a little more, two together twice that, and whoever was timed with the new one nothing', () => {
  const same = (x, y) => assert.ok(Math.abs(x - y) < 1e-9, x + ' and not ' + y);
  assert.ok(SPOT > 0 && SPOT < 0.05);
  const was = [1, 0.8, 0.4];
  asDrawn({ cost: was }).forEach((ms, i) => same(ms, was[i] + SPOT));
  assert.deepEqual(asDrawn({ cost: was, costSpot: true }), was);
  assert.deepEqual(asDrawn({ cost: was, shadeAt: 'corners' }), was);      // who keeps the old one
  assert.deepEqual(was, [1, 0.8, 0.4]);
  assert.equal(asDrawn({}), undefined);                                // nobody has measured them: as dear as may be, and no more
  assert.equal(costs(asDrawn({}), 2), TIME);
  const line = { who: ['a', 'b'], at: [0.6, 0.9, 2.2], cost: [1.1, 0.9, 0.6] };
  const two = (spot) => ['a', 'b'].map((id) => ({ id, far: 1, ms: asDrawn({ cost: [0.8, 0.8, 0.8], costSpot: spot })[0] }));
  same(total(two(false), [line]), 0.9 + 2 * SPOT);                     // by their line,
  same(total(two(true), [{ ...line, spot: true }]), 0.9);
  same(total(two(false), [{ ...line, adds: 1 }]), 0.9 + SPOT);
  same(total(two(false), []), 1.6 + 2 * SPOT);                         // and by their sum
});

test('what somebody costs lies between the distances it was measured at', () => {
  const table = [1.16, 0.88, 0.5];
  assert.equal(costs(table, 0.3), 1.16);
  assert.equal(costs(table, 0.9), 0.88);
  assert.equal(costs(table, 5), 0.5);
  assert.ok(costs(table, 1.5) < 0.88 && costs(table, 1.5) > 0.5);
  assert.equal(costs(undefined, 2), 1.2);
});

test('cloth follows an arm part of the way, and stays put for an arm that never moves', () => {
  assert.equal(risen(0.5, 1), 0.5);
  assert.equal(risen(3, 1), 1.1);
  for (const now of [0, 0.001, 1]) assert.equal(risen(now, 0), 0);
});

test('whether somebody is in the view goes by the whole breadth of them, and a little beyond its edge', () => {
  const q = (turn, far) => inSight({ turn, far, look: 0, half: 0.6 });
  assert.ok(q(0.8, 9) && !q(1.0, 9) && q(1.2, 0.6) && !q(Math.PI, 2) && q(-0.8, 9));
});

// a clock of its own, and loads that are ended by hand
function trial(opts = {}) {
  const t = { now: 0, due: [], loads: [], got: [], warned: 0, spare: [], woken: 0 };
  t.pass = (s) => { t.now += s; for (const d of t.due.filter((q) => q.at <= t.now)) { t.due.splice(t.due.indexOf(d), 1); d.f(); } };
  t.it = fetching((signal, arrived) => new Promise((ok, no) => { t.loads.push({ ok, no, signal, arrived }); }), {
    done: (w) => t.got.push(w), warn: () => { t.warned += 1; }, spare: (w) => t.spare.push(w), wake: () => { t.woken += 1; }, patience: 30, pauses: [4, 12],
    later: (f, s) => { const d = { f, at: t.now + s }; t.due.push(d); return d; }, never: (d) => { if (t.due.includes(d)) t.due.splice(t.due.indexOf(d), 1); }, ...opts });
  return t;
}
const told = () => new Promise((r) => { setImmediate(r); });

test('a load that failed is tried again after a pause, a few times at most', async () => {
  const t = trial();
  for (const [i, pause] of [4, 12, 99].entries()) {
    t.it.ask();
    t.it.ask();
    assert.equal(t.loads.length, i + 1);
    t.loads[i].no(new Error('no'));
    await told();
    t.it.ask();
    assert.equal(t.loads.length, i + 1);
    t.pass(pause);
  }
  t.it.ask();
  assert.deepEqual([t.loads.length, t.warned, t.woken], [3, 3, 2]);
  t.it.drop();                                                         // who goes away and comes back may hope again
  t.it.ask();
  assert.equal(t.loads.length, 4);
});

test('a load that hangs is given up with a word, and what comes of it later is let go', async () => {
  const t = trial();
  t.it.ask();
  t.pass(31);
  assert.deepEqual([t.warned, t.loads[0].signal.aborted], [1, true]);
  t.pass(4);
  t.it.ask();
  t.loads[1].ok('second');
  t.loads[0].ok('first');
  await told();
  assert.deepEqual([t.got, t.spare], [['second'], ['first']]);
  t.pass(500);
  t.it.ask();
  assert.deepEqual([t.loads.length, t.warned], [2, 1]);
});

test('files that are in time may be worked on for two minutes: no second try beside the first', async () => {
  const t = trial();
  t.it.ask();
  t.pass(29);
  t.loads[0].arrived();
  t.pass(119);
  t.it.ask();
  assert.deepEqual([t.loads.length, t.warned, t.loads[0].signal.aborted], [1, 0, false]);
  t.loads[0].ok('slow');
  await told();
  assert.deepEqual([t.got, t.spare], [['slow'], []]);
});

test('files of a try already given up do not stop the clock of the next one', () => {
  const t = trial();
  t.it.ask();
  t.pass(30);
  t.pass(4);
  t.it.ask();
  t.loads[0].arrived();
  t.pass(60);
  assert.deepEqual([t.loads.length, t.warned, t.loads[1].signal.aborted], [2, 2, true]);
});

test('files that came and are never made into anything: each try is ended, two more are made, and then the plain figure stays', () => {
  const t = trial({ pauses: [4, 12, 30] });
  for (const [i, pause] of [4, 12, 30].entries()) {
    t.it.ask();
    assert.equal(t.loads.length, i + 1);
    t.loads[i].arrived();
    t.pass(119);
    assert.equal(t.loads[i].signal.aborted, false);
    t.pass(1);
    assert.deepEqual([t.loads[i].signal.aborted, t.warned], [true, i + 1]);
    t.pass(pause);
  }
  t.pass(999);
  t.it.ask();
  assert.deepEqual([t.loads.length, t.woken, t.due.length], [3, 2, 0]);
  t.it.drop();                                                         // who goes away and comes back may hope again
  t.it.ask();
  assert.equal(t.loads.length, 4);
});

test('whoever goes away while their files are worked on ends that work', () => {
  const t = trial();
  t.it.ask();
  t.loads[0].arrived();
  t.it.drop();
  assert.deepEqual([t.loads[0].signal.aborted, t.warned], [true, 0]);
});

// what all share, made by hand, on the same clock
function common() {
  const t = trial();
  t.made = [];
  const opts = { patience: 30, later: (f, s) => { const d = { f, at: t.now + s }; t.due.push(d); return d; }, never: (d) => { if (t.due.includes(d)) t.due.splice(t.due.indexOf(d), 1); } };
  t.ask = together((signal) => new Promise((ok, no) => { t.made.push({ ok, no, signal }); }), opts);
  return t;
}
const fate = (p) => p.then((w) => w, (e) => 'no: ' + e.message);

test('what all share is made once for all who ask, and anew for another renderer', async () => {
  const t = common();
  const [a, b] = [t.ask('one'), t.ask('one')];
  t.made[0].ok('kit');
  assert.deepEqual([await a, await b, await t.ask('one'), t.made.length], ['kit', 'kit', 'kit', 1]);
  t.pass(999);
  assert.equal(t.made[0].signal.aborted, false);
  t.ask('two');
  assert.equal(t.made.length, 2);
});

test('what all share hangs: all are told, the work is ended, and who asks next begins it again with twice the patience', async () => {
  const t = common();
  const both = [fate(t.ask('one')), fate(t.ask('one'))];
  t.pass(30);
  for (const w of await Promise.all(both)) assert.match(w, /^no: what all share was not made in 30 s/);
  assert.equal(t.made[0].signal.aborted, true);
  const next = t.ask('one');
  t.pass(59);                                                          // slow, and in time
  assert.equal(t.made[1].signal.aborted, false);
  t.made[0].ok('late');                                                // nobody is given what comes of the first
  t.made[1].ok('kit');
  assert.equal(await next, 'kit');
  assert.equal(await t.ask('one'), 'kit');
  assert.equal(t.made.length, 2);
});

test('what all share fails: it is begun again at the next asking', async () => {
  const t = common();
  const a = fate(t.ask('one'));
  t.made[0].no(new Error('broken'));
  assert.equal(await a, 'no: broken');
  const b = t.ask('one');
  t.made[1].ok('kit');
  assert.equal(await b, 'kit');
});
