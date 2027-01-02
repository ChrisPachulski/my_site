import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { AFAR, MOST, QUARTER, SPOT, TIME, asDrawn, company, costs, dearest, dotAt, entrance, fetching, heading, inSight, nextBody, offBy, risen, soonest, stock, toMake, together, total, needed, wanted } from '../../src/world/village/one.js';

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

test('in view the one body never takes the place of the other where more than a quarter of a dot lies between them, at any pace and on any screen', () => {
  let [came, missed] = [0, 0];
  for (const tall of [720, 1080, 2160]) for (const off of [0.004, 0.007, 0.012]) for (const pace of [1.4, WALK, JOG]) for (const fps of [30, 60]) for (const late of [0, 6]) {
    let whole = false;
    for (let i = 0; i < 20 * fps; i += 1) {
      const t = i / fps;
      const far = Math.max(1, 120 - pace * t) + (t > 12 ? pace * (t - 12) : 0);
      const dot = dotAt(far, LENS, tall);
      const to = nextBody({ whole, here: t >= late, seen: true, off, dot });
      if (to !== whole) { assert.ok(off <= QUARTER * dot, [tall, off, pace, far].join()); came += to; }
      if (!late && dotAt(120, LENS, tall) * QUARTER > 1.3 * off && off > QUARTER * dot && !to) missed += 1;
      whole = to;
    }
  }
  assert.ok(came > 20 && missed === 0, came + ' came, ' + missed + ' frames light where it can be seen');
});

test('who came late, or has no place, stays as they are until nobody looks', () => {
  const near = { off: 0.007, dot: 0.002 };
  assert.equal(nextBody({ whole: false, here: true, seen: true, ...near }), false);
  assert.equal(nextBody({ whole: true, here: false, seen: true, ...near }), true);
  assert.equal(nextBody({ whole: false, here: true, seen: false, ...near }), true);
  assert.equal(nextBody({ whole: true, here: false, seen: false, ...near }), false);
});

test('the outline and the look both count, the worse of them, and what is not known is not good enough at any distance', () => {
  assert.equal(offBy(0.007, 0.004), 0.007);
  assert.equal(offBy(0.004, 0.012), 0.006);
  for (const [a, b] of [[0.007, undefined], [undefined, 0.004], [undefined, undefined], [NaN, 0.004]]) {
    assert.equal(offBy(a, b), Infinity);
    for (let d = 0.5; d < 400; d += 0.5) assert.equal(nextBody({ whole: false, here: true, seen: true, off: offBy(a, b), dot: dotAt(d, LENS, 1080) }), false);
  }
});

test('who was missing when the town was seen comes in only while nobody looks, and then stays; who was there from the start is there at once', () => {
  const late = entrance();
  for (const [there, seen, want] of [[false, true, false], [false, false, false], [true, true, false], [true, true, false], [true, false, true], [true, true, true], [true, true, true]]) assert.equal(late(there, seen), want);
  const there = entrance();
  assert.equal(there(true, true), true);
  const unseen = entrance();                                           // missing, and nobody had looked there yet
  assert.equal(unseen(false, false), false);
  assert.equal(unseen(true, true), true);
  const again = entrance();
  again(true, true);
  assert.equal(again(false, true), false);
  assert.equal(again(true, true), false, 'gone in view, they do not come back in view');
});

test('nobody swings at the edge', () => {
  let [whole, changes] = [false, 0];
  for (let i = 0; i < 600; i += 1) { const to = nextBody({ whole, here: true, seen: true, off: 0.007, dot: (0.007 / QUARTER) * (1.5 + 0.15 * Math.sin(i)) }); if (to !== whole) changes += 1; whole = to; }
  assert.ok(changes <= 1, String(changes));
});

test('whoever stands straight ahead goes before who is nearer but beside the way, and for one who stands still the nearest are first', () => {
  const walk = (pace) => { const go = heading(); let g = null; for (let t = 0; t <= 2; t += 1 / 60) g = go(0, pace * t, t); return g; };
  for (const pace of [WALK, JOG]) {
    const going = walk(pace);
    assert.ok(Math.abs(going.z - pace) < 0.1 && Math.abs(going.x) < 1e-9);
    const [ahead, beside, behind, near] = [[0, 33], [12, 15], [0, -6], [1, 5]].map(([x, z]) => soonest(x, z, going));
    assert.ok(near < ahead && ahead < beside && Math.abs(ahead - 33 / pace) < 0.1, [near, ahead, beside].join());
    assert.ok(behind > soonest(0, 20, going), 'who was passed is not wanted');
  }
  const still = { x: 0, z: 0 };
  assert.ok(soonest(3, 4, still) < soonest(0, 6, still));
  const put = heading();
  put(0, 0, 0);
  assert.deepEqual({ ...put(50, 0, 1 / 60) }, { x: 0, z: 0 }, 'put somewhere else is not walked there');
  const same = heading();
  same(0, 0, 0);
  const first = { ...same(0, 0.15, 1 / 60) };
  assert.deepEqual({ ...same(0, 0.15, 1 / 60) }, first, 'asked twice in a frame it says the same');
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
  assert.equal(costs(table, 2.2), 0.5);
  const far = [2.2, 5, 10, 15, 20, 30].map((d) => costs(table, d));
  assert.ok(far.every((ms, i) => !i || ms < far[i - 1]) && Math.abs(far[5] - 0.5 * AFAR.share.at(-1)) < 1e-9 && costs(table, 60) === far[5], far.join());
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

test('files that came and are never made into anything: each try is ended, two more are made, and then there is a rest', () => {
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
  t.pass(89);
  t.it.ask();
  assert.deepEqual([t.loads.length, t.woken, t.it.lost], [3, 2, true]);
  t.it.drop();                                                         // who goes away and comes back may hope again
  t.it.ask();
  assert.deepEqual([t.loads.length, t.it.lost], [4, false]);
});

test('whoever was given up is begun again after two minutes of rest, one try for each rest, and nobody stays light for good', async () => {
  const t = trial({ pauses: [4, 12, 30] });
  for (const pause of [4, 12, 30]) {
    t.it.ask();
    t.loads.at(-1).arrived();
    t.pass(120);
    t.pass(pause);
  }
  assert.deepEqual([t.loads.length, t.it.lost], [3, true]);
  t.pass(89);
  t.it.ask();
  assert.equal(t.loads.length, 3);
  for (const n of [4, 5]) {
    t.pass(1);
    assert.deepEqual([t.it.lost, t.due.length], [false, 0]);           // and nothing runs on until they are asked for
    t.it.ask();
    assert.equal(t.loads.length, n);
    t.loads.at(-1).arrived();
    t.pass(120);
    assert.deepEqual([t.it.lost, t.warned], [true, n]);
    t.pass(119);
    t.it.ask();
    assert.equal(t.loads.length, n);
  }
  t.pass(1);
  t.it.ask();
  t.loads.at(-1).ok('at last');
  await told();
  assert.deepEqual([t.got, t.it.lost], [['at last'], false]);
});

test('a line that fails every time is given up too, and asked again after the rest', async () => {
  const t = trial();
  for (const pause of [4, 12, 119]) {
    t.it.ask();
    t.loads.at(-1).no(new Error('no'));
    await told();
    t.pass(pause);
  }
  t.it.ask();
  assert.deepEqual([t.loads.length, t.it.lost], [3, true]);
  t.pass(1);
  t.it.ask();
  assert.deepEqual([t.loads.length, t.it.lost], [4, false]);
});

test('who has given up holds no place for making: two of them by the visitor, and the third is begun', () => {
  const opens = stock(2);
  const people = [1, 2, 3].map((by) => ({ by, lost: by < 3 }));
  const turn = (q) => opens.asks(q, toMake({ mayHave: true, whole: null, lost: q.lost, coming: false, early: true }) ? q.by : Infinity);
  for (const q of people) turn(q);
  assert.deepEqual(people.map(turn), [false, false, true]);
  for (const q of people) q.lost = false;                              // and after the rest the soonest come first again
  for (const q of people) turn(q);
  assert.deepEqual(people.map(turn), [true, true, false]);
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
test('the three the visitor is soonest at have a place whatever the others take, and nobody farther off keeps them out', () => {
  const place = company({ most: Infinity, sure: 3 });
  const one = (id) => ({ id, wake() {} });
  const at = (soon, cost, far, fixed = false) => ({ soon, far, cost, turn: 0, half: 0.7, fixed });
  const near = ['a', 'b', 'c'].map(one);
  const many = Array.from({ length: 12 }, (_, i) => one('far' + i));
  many.forEach((q, i) => place.asks(q, at(3 + i, 0.3, 25)));
  near.forEach((q, i) => place.asks(q, at(0.2 + i / 10, 0.9, 1)));
  assert.deepEqual(near.map((q, i) => place.asks(q, at(0.2 + i / 10, 0.9, 1))), [true, true, true]);
  assert.ok(many.every((q, i) => !place.asks(q, at(3 + i, 0.3, 25))), 'who is farther off waits');
});

test('whoever the visitor will first be near enough to tell goes first, and who is that near already before them', () => {
  const north = { x: 0, z: -9 };
  const from = needed(0.006, (70 * Math.PI) / 180, 1080);
  assert.ok(from > 20 && from < 30, String(from));
  assert.ok(wanted(0, -10, north, from) < wanted(0, -20, north, from));
  assert.ok(wanted(0, -20, north, from) < wanted(0, -40, north, from));
  assert.ok(Math.abs(wanted(0, -60, north, 24) - 0.1 - 4) < 1e-9);
  assert.ok(wanted(0, -60, north, 24) < wanted(0, 60, north, 24), 'ahead before behind');
  assert.ok(wanted(0, -60, north, 30) < wanted(0, -60, north, 13), 'who is told from farther off first');
  assert.ok(Number.isFinite(wanted(40, 40, { x: 0, z: 0 }, 20)));
});
