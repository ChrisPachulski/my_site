import assert from 'node:assert/strict';
import { test } from 'node:test';
import { BEGIN, CLOSE, DONE, GONE, KEEP, LONG, MOST, SPOT, TIME, amongFirst, asDrawn, changing, company, costs, dearest, fetching, WHOLE, TINGE, inSight, risen, stages, tinging, together, total } from '../../src/world/village/one.js';

const person = (id) => ({ id, woken: 0, wake() { this.woken += 1; } });
// somebody so many radians from where the visitor looks, in a view half a radian and more to each side
const at = (turn, far, cost = 0.3, look = 0) => ({ turn, look, half: 0.6, far, cost });
const settled = (place, all) => { for (const [who, now, much] of all) place.asks(who, now, much); return all.map(([who, now, much]) => place.asks(who, now, much)); };

test('the nearest have a place, as many as can be drawn in one view within the time', () => {
  const [a, b, c, d] = ['a', 'b', 'c', 'd'].map(person);
  assert.deepEqual(settled(company({ pairs: [] }), [[a, at(0, 9)], [b, at(0.2, 10)], [c, at(-0.3, 11)], [d, at(0.1, 12)]]), [true, true, true, false]);      // 0.9 of 1.2; a fourth would only just fit
  assert.deepEqual(settled(company({ pairs: [] }), [[a, at(0, 9, 0.1)], [b, at(0.2, 10, 0.1)], [c, at(-0.3, 11, 0.1)], [d, at(0.1, 12, 0.1)]]), [true, true, true, true]);
  for (const cost of [TIME * 0.5, TIME, TIME * 3]) assert.equal(company().asks(a, at(0.1, 9, cost)), true, 'one alone is drawn whatever they cost');
  const many = Array.from({ length: MOST + 2 }, (_, i) => [person('p' + i), at(0.1 * i, 9 + i * 0.1, 0.01)]);
  assert.equal(settled(company(), many).filter(Boolean).length, MOST);
});

test('who stands behind the visitor has a place beside those before them: no one view has both', () => {
  const [a, b, c] = ['a', 'b', 'c'].map(person);
  const place = company({ pairs: [] });
  assert.deepEqual(settled(place, [[a, at(0, 7, 0.9)], [b, at(Math.PI, 7, 0.9)], [c, at(0.4, 9, 0.9)]]), [true, true, false]);
  for (let look = 0; look < 6.4; look += 0.1) assert.deepEqual(settled(place, [[a, at(0, 3, 0.9, look), 1], [b, at(Math.PI, 3, 0.9, look), 1], [c, at(0.4, 9, 0.9, look), 0]]), [true, true, false], 'a turn on the spot changes nobody');
});

test('the dearest view counts, and not all there are', () => {
  const q = (turn, ms, far = 3) => ({ id: 'x' + turn, ms, far, turn });
  const near = (x, y) => assert.ok(Math.abs(x - y) < 1e-9, x + ' and not ' + y);
  near(dearest([q(0, 0.5), q(0.5, 0.4), q(3, 0.7)], 0.6, []), 0.9);
  near(dearest([q(3.1, 0.5), q(-3.1, 0.4)], 0.6, []), 0.9);              // round the back, where the angle starts again
  near(dearest([q(0, 0.5), q(1, 0.5), q(2, 0.5)], 0.6, []), 1);
  near(dearest([q(0, 0.5), q(2, 0.5)], Math.PI, []), 1);
});

test('nobody close by loses their place in full view, and who is there without one gets it where there is room', () => {
  const [a, b] = ['a', 'b'].map(person);
  const place = company({ pairs: [] });
  assert.equal(place.asks(a, at(0, CLOSE - 1), 0), true);                // their files came late
  assert.deepEqual(settled(place, [[a, at(0, 5, 0.8), 1], [b, at(0.3, 9, 0.3), 1]]), [true, true]);
  const c = person('c');
  assert.deepEqual(settled(place, [[b, at(0.3, 5, 0.5), 1], [a, at(0, 1, 1.1), 1], [c, at(0.1, 0.8, 0.5)]]), [true, true, false]);      // both are close: both stay, though it takes longer, and a third nearer than either gets no place
  place.asks(c, null);
  assert.deepEqual(settled(place, [[a, at(0, 1, 1.1), 1], [b, at(0.3, 8, 0.5), 1]]), [true, false]);     // further off one may go, slowly
});

test('who comes waits until whoever goes for it is gone, where all of them together would take too long', () => {
  const [a, b] = ['a', 'b'].map(person);
  const place = company({ pairs: [] });
  assert.equal(place.asks(a, at(0, 10, 0.8), 0), true);
  assert.equal(place.asks(a, at(0, 10, 0.8), 1), true);
  assert.equal(place.asks(b, at(0.2, 7, 0.8), 0), false);
  assert.equal(place.asks(a, at(0, 10, 0.8), 0.6), false);
  assert.equal(place.asks(b, at(0.2, 7, 0.8), 0), false);
  const woken = b.woken;
  assert.equal(place.asks(a, at(0, 10, 0.8), 0), false);
  assert.ok(b.woken > woken);
  assert.equal(place.asks(b, at(0.2, 7, 0.8), 0), true);
});

test('two as far off as each other do not take turns, and whoever loses a place is woken', () => {
  const [a, b] = ['a', 'b'].map(person);
  const place = company({ pairs: [] });
  let first = null;
  for (let k = 0; k < 40; k += 1) {
    const got = settled(place, [[a, at(0, 9 + 0.5 * Math.sin(k), 0.8)], [b, at(0.3, 9 + 0.5 * Math.cos(k), 0.8)]]);
    assert.equal(got.filter(Boolean).length, 1);
    first ??= got.indexOf(true);
    assert.equal(got.indexOf(true), first);
  }
  place.asks(first ? a : b, at(0, 6.5, 0.8));
  assert.ok((first ? b : a).woken > 0);
  assert.equal(place.asks(first ? b : a, null), false);
});

test('two who were timed together have a place both or neither, where both can be shown', () => {
  const pairs = [{ who: ['a', 'b'], at: [0.6, 2.2], cost: [1.19, 0.7], spot: true }];
  const [a, b, c] = ['a', 'b', 'c'].map(person);
  assert.deepEqual(settled(company({ pairs }), [[a, at(0, 9, 0.5)], [b, at(0.1, 11, 0.5)], [c, at(0.2, 10, 0.5)]]), [true, true, false]);
  assert.deepEqual(settled(company({ pairs }), [[a, at(0, 9, 0.5)], [c, at(0.2, 10, 0.5)]]), [true, true]);
});

// A walk with its clock: path(t) gives { far, seen, here }, t in seconds.
const walked = (path, long, dt = 1 / 60) => { const one = changing(); const out = []; for (let t = 0; t <= long; t += dt) { const { far, seen = true, here = true } = path(t); out.push({ t, far, much: one.show(here, far, seen, t), busy: one.busy }); } return out; };

test('whoever is walked up to has changed long before the visitor is there, a little at a time', () => {
  for (const pace of [1.4, 5, 9, 18]) {
    const all = walked((t) => ({ far: Math.max(1, 40 - pace * t) }), 30);
    assert.equal(all[0].much, 0);
    all.forEach((q, i) => assert.ok(!i || (q.much >= all[i - 1].much && q.much - all[i - 1].much < 1 / 60 / LONG[1][1] + 1e-9)));
    assert.ok(all.every(({ far, much }) => far < BEGIN || much === 0));
    const done = all.find(({ much }) => much === 1);
    assert.ok(done.far > (pace < 10 ? DONE - 0.2 : 0.99), pace + ' m/s: whole at ' + done.far.toFixed(1) + ' m');
  }
});

test('whoever has begun is brought so far that nothing is seen through, also when the visitor stops; only the growing stands still', () => {
  for (const stop of [25.9, 24, 20, 13, 9.5]) {
    const still = walked((t) => ({ far: Math.max(stop, 30 - 9 * t) }), 30).slice(-600);
    assert.ok(still[0].much >= WHOLE && still.every((q) => q.much === still[0].much && !q.busy), stop + ' m: ' + still[0].much);
    assert.ok(stages(still[0].much).veil === 1 && stages(still[0].much).sunk === 1);
  }
  assert.ok(walked((t) => ({ far: Math.max(15, 30 - 9 * t) }), 30).at(-1).much < 0.8);
});

test('the way back is the same road, and turning round on it never jumps or begins anew', () => {
  const back = walked((t) => ({ far: t < 10 ? Math.max(5, 30 - 9 * t) : Math.min(GONE + 1, 5 + 9 * (t - 10)) }), 30);
  assert.ok(back.filter((q) => q.t > 8 && q.far < KEEP).every((q) => q.much === 1));
  assert.equal(back.at(-1).much, 0);
  for (const [mid, wide, speed] of [[10, 1, 5], [14, 4, 9], [26, 1, 5], [26, 4, 9], [30, 5, 9], [20, 15, 18]]) {
    const all = walked((t) => ({ far: mid + wide * Math.sin((speed / wide) * t) }), 60);
    all.forEach((q, i) => assert.ok(!i || Math.abs(q.much - all[i - 1].much) < 1 / 60 / LONG[1][1] + 1e-9));
    if (mid === 10 && wide === 1) assert.ok(all.slice(600).every((q) => q.much >= WHOLE), 'nobody begins anew at ten metres');
    for (let i = 300; i < all.length; i += 1) if (all.slice(i - 300, i).every((q) => q.much === all[i].much)) assert.ok(all[i].much === 0 || all[i].much >= WHOLE);
  }
});

test('one whose files came late changes slowly wherever the visitor stands, and at once only where nobody looks', () => {
  const late = walked((t) => ({ far: 4, here: t > 1 }), 8);
  const whole = late.find((q) => q.much === 1);
  assert.ok(whole.t - 1 >= LONG[0][1] - 0.05 && LONG[0][1] > LONG[1][1] && LONG.every(([, s]) => s >= 1.5), String(whole.t));
  late.forEach((q, i) => assert.ok(!i || q.much - late[i - 1].much < 1 / 60 / LONG[0][1] + 1e-9));
  const gone = walked((t) => ({ far: 2, seen: t < 1 || t > 2, here: t > 1.5 }), 3);
  assert.ok(gone.every((q) => q.much === 0 || q.much === 1));
  assert.equal(gone.at(-1).much, 1);
  const one = changing();
  one.show(true, 2, true, 0);
  assert.ok(one.show(true, 2, true, 5) < 0.07, 'a slow frame is not a jump');
  one.show(true, 2, false, 6);
  one.drop();
  assert.equal(one.show(false, 2, true, 7), 0);
});

test('the plain figure has the colours of the other before that one begins, and gives them back after', () => {
  const walk = (path, long) => { const [dye, one] = [tinging(), changing()]; const out = []; let k = 0; for (let t = 0; t < long; t += 1 / 60) { const far = path(t); const c = dye.show(k > 0, far, true, t); k = one.show(true, far, true, t, c === 1); out.push({ far, c, k }); } return out; };
  for (const path of [(t) => Math.max(1, 50 - 3 * t), (t) => Math.max(1, 60 - 18 * t), () => 4, (t) => 26 + 24 * Math.cos(t / 6), (t) => 26 + 24 * Math.cos(t / 3)]) {
    const all = walk(path, 40);
    assert.ok(all.every(({ c, k }) => k === 0 || c === 1));
    all.forEach((q, i) => assert.ok(!i || Math.abs(q.c - all[i - 1].c) < 1 / 60 / TINGE[2] + 1e-9));
    assert.ok(all.some(({ k }) => k === 1));
  }
  assert.ok(walk((t) => Math.max(1, 60 - 3 * t), 40).every(({ far, c }) => far < TINGE[0] || c === 0));
});

test('they hide the plain figure before it sinks, and it is gone into them before they grow', () => {
  assert.deepEqual(stages(0), { veil: 0, sunk: 0, grow: 0, fine: 0 });
  assert.deepEqual(stages(1), { veil: 1, sunk: 1, grow: 1, fine: 1 });
  for (let k = 0; k <= 1; k += 0.01) { const s = stages(k); if (s.sunk > 0) assert.equal(s.veil, 1); if (s.grow > 0) assert.equal(s.sunk, 1); }
});

test('whether somebody is in the view goes by the whole breadth of them, and a little beyond its edge', () => {
  const q = (turn, far) => inSight({ turn, far, look: 0, half: 0.6 });
  assert.ok(q(0.8, 9) && !q(1.0, 9) && q(1.2, 0.6) && !q(Math.PI, 2) && q(-0.8, 9));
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

test('only the nearest few are made ready, and one who goes makes room', () => {
  const first = amongFirst(2);
  const [a, b, c] = [person(), person(), person()];
  assert.equal(first.asks(a, 5), true);
  assert.equal(first.asks(b, 6), true);
  assert.equal(first.asks(c, 7), false);
  assert.equal(first.asks(a, Infinity), false);
  assert.equal(first.asks(c, 7), true);
});

test('cloth follows an arm part of the way, and stays put for an arm that never moves', () => {
  assert.equal(risen(0.5, 1), 0.5);
  assert.equal(risen(3, 1), 1.1);
  for (const now of [0, 0.001, 1]) assert.equal(risen(now, 0), 0);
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
