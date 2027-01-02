import assert from 'node:assert/strict';
import { test } from 'node:test';
import { SPOT, TIME, amongFirst, asDrawn, closest, comesAndGoes, costs, fetching, risen, together, total } from '../../src/world/village/one.js';

const person = () => ({ woken: 0, wake() { this.woken += 1; } });
// somebody so many radians from the middle of a view one radian wide to each side
const at = (off, cost = 0.5, far = 2) => ({ off, half: 1, far, cost });
const settled = (place, all, t) => { for (const [who, now] of all) place.asks(who, now, t); return all.map(([who, now]) => place.asks(who, now, t)); };

test('two in view are both drawn close while the two together stay under the time', () => {
  const place = closest({ time: 1.2 });
  const [a, b] = [person(), person()];
  assert.deepEqual(settled(place, [[a, at(0.1, 0.55)], [b, at(0.4, 0.5)]], 0), [true, true]);
  assert.deepEqual(settled(place, [[a, at(0.1, 0.8)], [b, at(0.4, 0.5)]], 1), [true, false]);
  assert.ok(b.woken > 0);
});

test('one alone is drawn close whatever they cost, and another beside them only where both stay under the time', () => {
  for (const cost of [TIME * 0.5, TIME, TIME * 1.2, TIME * 3]) {
    const place = closest();
    const [a, b] = [person(), person()];
    for (let t = 0; t < 3; t += 0.1) assert.equal(place.asks(a, at(0.1, cost), t, Math.min(1, t)), true, cost + ' ms, alone');
    assert.equal(place.asks(b, at(0.4, TIME * 0.4), 3), cost + TIME * 0.4 <= TIME * 0.95, cost + ' ms, and another');
    assert.equal(place.asks(a, at(0.1, cost), 3.1, 1), true);
  }
});

test('where two do not fit the one nearer the middle of the view wins, whoever is nearer', () => {
  const place = closest({ time: 1.2 });
  const [a, b] = [person(), person()];
  assert.deepEqual(settled(place, [[a, at(0.9, 1.1, 0.7)], [b, at(0, 0.7, 0.9)]], 0), [false, true]);
});

test('who comes waits for who goes, where all of them together would take too long', () => {
  const place = closest({ time: 1.2 });
  const [a, b, c] = [person(), person(), person()];
  assert.equal(place.asks(a, at(0.1, 0.9), 0), true);
  assert.equal(place.asks(a, at(0.9, 0.9), 1, 1), true);
  assert.equal(place.asks(b, at(0, 0.7), 1), false);                   // nearer the middle, but the other is still drawn
  assert.equal(place.asks(a, at(0.9, 0.9), 1.1, 0.5), false);          // who goes now,
  assert.equal(place.asks(b, at(0, 0.7), 1.1), false);
  assert.equal(place.asks(a, at(0.9, 0.9), 1.2, 0), false);
  assert.equal(place.asks(b, at(0, 0.7), 1.2), true);                  // and then the other comes
  assert.equal(place.asks(c, at(0.3, 0.3), 1.3), true);                // a third who fits beside waits for nobody
});

test('who is fading does not come back while another stands there and both would take too long', () => {
  const place = closest({ time: 1.2 });
  const [a, b] = [person(), person()];
  place.asks(a, at(0.9, 0.9), 0, 0.1);                                 // a was there, and loses the place to b once faded
  place.asks(b, at(0, 0.9), 0);
  for (let t = 0.1; t < 1; t += 0.1) { place.asks(a, at(0.9, 0.9), t, 0); place.asks(b, at(0, 0.9), t, 1); }
  assert.equal(place.asks(b, at(0, 0.9), 1, 1), true);
  assert.equal(place.asks(b, at(0.9, 0.9), 1.1, 1), true);
  assert.equal(place.asks(a, at(0, 0.9), 1.1, 0.05), false);           // in the middle now and a little of them still drawn, but b is whole
});

// Six who stand as they do round the fountain, and a visitor who jumps from anywhere to close before anybody, or walks, at five frames a second: no frame may draw more than there is time for.
const SQUARE = [['talk-a', 0, 0, [1.16, 0.88, 0.5]], ['talk-b', 1.6, 0.3, [0.99, 0.73, 0.44]], ['knot-a', 4, 2, [0.77, 0.6, 0.35]], ['knot-b', 5.2, 2.4, [1.03, 0.63, 0.41]], ['dabble', 1.5, 3.5, [0.8, 0.53, 0.42]], ['water', 3, 4.5, [1.09, 0.83, 0.44]]];
// the same by the cost of two who sit together, and a third beside them
const BENCH = [['teller', 0, 0, [1.1, 0.85, 0.5]], ['hearer', 0.61, 0, [1.0, 0.8, 0.45]], ['talk-b', 2.2, 0.4, [0.99, 0.73, 0.44]], ['dabble', 1.4, 2.6, [0.5, 0.4, 0.3]]];
const TOGETHER = [{ who: ['teller', 'hearer'], at: [0.6, 0.9, 1.5, 2.2], cost: [1.19, 1.05, 0.9, 0.7], spot: true }];
for (const [name, people, pairs] of [['all who are drawn stay under the time', SQUARE, []], ['so do two who were timed together, whoever is beside them, and neither is drawn without the other', BENCH, TOGETHER]]) test('however few the frames and however far the jump, ' + name, () => {
  let [frames, two, three, fading, together] = [0, 0, 0, 0, 0];
  const visit = (spots, dt) => {
    const place = closest({ pairs });
    const all = people.map(([name, x, z, table]) => {
      const fade = comesAndGoes();
      const one = { id: name, name, x, z, table, fade, much: 0, speed: 0, was: null, wake() {}, cut() { fade.drop(); one.much = 0; } };
      return one;
    });
    spots.forEach(([x, z, yaw], i) => {
      const at = i * dt;
      for (const one of i % 2 ? all : all.toReversed()) {
        const far = Math.hypot(one.x - x, one.z - z);
        if (one.was !== null) one.speed = Math.min(3, Math.max(0, (one.was - far) / dt));
        one.was = far;
        const turn = Math.abs(Math.atan2(Math.sin(Math.atan2(one.x - x, one.z - z) - yaw), Math.cos(Math.atan2(one.x - x, one.z - z) - yaw)));
        const now = far < 9 ? { off: Math.max(0, turn - Math.atan2(0.3, far)), half: 0.6, far, near: far - one.speed * 0.6, cost: costs(one.table, far - one.speed * 0.6), real: costs(one.table, far) } : null;
        one.much = one.fade.show(place.asks(one, now, at, one.much), at);
      }
      const seen = all.filter((one) => one.much > 0);
      const ms = total(seen.map((one) => ({ id: one.id, ms: costs(one.table, one.was), far: one.was })), pairs);
      const [a, b] = pairs.length ? all.slice(0, 2).sort((p, q) => q.much - p.much) : [];
      if (a?.much === 1 && Math.max(a.was, b.was) < 8) { assert.ok(b.much > 0, `${a.name} at ${a.was.toFixed(1)} m without ${b.name} at ${b.was.toFixed(1)} m`); together += b.much === 1; }
      [frames, two, three, fading] = [frames + 1, two + (seen.length > 1), three + (seen.length > 2), fading + seen.some((one) => one.much < 1)];
      assert.ok(ms <= 1.2 + 1e-9, `${ms.toFixed(2)} ms: ${seen.map((one) => `${one.name} at ${one.was.toFixed(1)} m, ${one.much.toFixed(2)}`).join('; ')}`);
    });
  };
  for (const [, ax, az] of people) for (const [, bx, bz] of people) {
    if (ax === bx) continue;
    for (const side of [0, 1, 2, 3, 4, 5]) {
      const a = side * 1.05;
      const before = (x, z, d) => [x + Math.sin(a) * d, z + Math.cos(a) * d, a + Math.PI];      // d metres off and looking at them
      const stay = (spot, n) => Array.from({ length: n }, () => spot);
      visit([...stay(before(ax, az, 2.5), 6), ...stay(before(bx, bz, 0.6), 2), ...stay(before(ax, az, 0.6), 3), ...stay(before(bx, bz, 2.2), 4)], 0.2);
      visit(Array.from({ length: 30 }, (_, i) => before(bx, bz, Math.max(0.6, 5 - i * 0.3))), 0.2);
      visit(Array.from({ length: 30 }, (_, i) => before(bx, bz, Math.max(0.6, 5 - i * 0.9))), 0.6);
    }
  }
  assert.ok(frames > 2000 && two > 500 && three > 50 && fading > 200 && (!pairs.length || together > 500), [frames, two, three, fading, together].join(' '));
});

// Three at one table, and a visitor who stands before it at every distance, comes up to it and goes back: all three when their sum is within the time, and never when it is over.
test('a third is drawn close too where all three together stay within the time, at every distance', () => {
  let [all, fewer] = [0, 0];
  for (const tables of [[[1.1, 0.7, 0.3], [0.9, 0.6, 0.35], [0.8, 0.5, 0.4]], [[1.16, 0.88, 0.5], [0.99, 0.73, 0.44], [0.77, 0.6, 0.35]], [[0.5, 0.4, 0.2], [0.45, 0.35, 0.2], [0.4, 0.3, 0.2]]]) {
    const near = (i, d) => d + [0, 0.15, 0.3][i];
    for (let d = 0.4; d < 9; d += 0.05) {
      const place = closest();
      const people = tables.map(() => person());
      const here = settled(place, people.map((p, i) => [p, at([0.05, 0.3, 0.45][i], costs(tables[i], near(i, d)), near(i, d))]), 0);
      const sum = tables.reduce((n, t, i) => n + costs(t, near(i, d)), 0);
      const drawn = tables.reduce((n, t, i) => n + (here[i] ? costs(t, near(i, d)) : 0), 0);
      assert.ok(drawn <= 1.2 + 1e-9, `${drawn.toFixed(2)} ms at ${d.toFixed(2)} m`);
      if (sum <= 1.2 * 0.95) assert.deepEqual(here, [true, true, true], `${sum.toFixed(2)} ms at ${d.toFixed(2)} m`);
      if (sum > 1.2) assert.ok(here.includes(false));
      if (here.every(Boolean)) all += 1; else fewer += 1;
    }
    const place = closest();                                           // and in and out again, each fading as they come and go
    const people = tables.map(() => { const fade = comesAndGoes(); const one = { much: 0, wake() {}, cut() { fade.drop(); one.much = 0; }, fade }; return one; });
    for (let k = 0; k < 400; k += 1) {
      const d = 0.5 + 3.5 * Math.abs(Math.cos(k * 0.03));
      people.forEach((one, i) => { const cost = costs(tables[i], near(i, d)); one.much = one.fade.show(place.asks(one, at([0.05, 0.3, 0.45][i], cost, near(i, d)), k * 0.05, one.much), k * 0.05); });
      const ms = people.reduce((n, one, i) => n + (one.much > 0 ? costs(tables[i], near(i, d)) : 0), 0);
      assert.ok(ms <= 1.2 + 1e-9, `${ms.toFixed(3)} ms at ${d.toFixed(2)} m, frame ${k}`);
    }
  }
  assert.ok(all > 100 && fewer > 30, [all, fewer].join(' '));
});

test('who was given a place a moment ago, in this very frame, counts for who asks after them', () => {
  const place = closest({ time: 1.2 });
  const [a, b] = [person(), person()];
  assert.equal(place.asks(a, at(0.3, 0.9), 0), true);                  // a is drawn from this frame on,
  assert.equal(place.asks(b, at(0, 0.9), 0), false);                   // so b, nearer the middle, waits until a has gone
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

test('two who were timed together come and go together, and without a timing one of them does', () => {
  const pairs = [{ who: ['a', 'b'], at: [0.6, 0.9, 2.2], cost: [1.19, 1, 0.6], spot: true }];
  const seen = (place, off, c) => { const all = [{ id: 'a', wake() {} }, { id: 'b', wake() {} }, { id: 'c', wake() {} }]; return settled(place, [[all[0], at(off, 1, 0.6)], [all[1], at(off + 0.8, 0.9, 0.9)], [all[2], at(c, 0.3)]], 0); };
  assert.deepEqual(seen(closest({ pairs }), 0.1, 0.9), [true, true, false]);
  assert.deepEqual(seen(closest({ pairs }), 0.6, 0.9), [true, true, false]);      // the second a little out of the view
  assert.deepEqual(seen(closest({ pairs }), 0.6, 0.1), [false, false, true]);     // somebody else has the first place: the two do not fit beside
  assert.deepEqual(seen(closest({ pairs: [] }), 0.1, 2), [true, false, false]);
});

test('whoever is outside the view does not count, however near', () => {
  const place = closest();
  const [a, b] = [person(), person()];
  assert.deepEqual(settled(place, [[a, at(2.5, 1.1, 0.5)], [b, at(0.3, 0.9)]], 0), [false, true]);
});

test('never more than three, and a fourth takes the place of the one furthest from the middle', () => {
  const place = closest();
  const all = [person(), person(), person(), person()];
  assert.deepEqual(settled(place, all.map((p, i) => [p, at([0.2, 0.7, 0.4, 0.3][i], 0.2)]), 0), [true, false, true, true]);
});

test('two as far from the middle as each other do not change places at every breath', () => {
  const place = closest({ step: 0.12 });
  const [a, b] = [person(), person()];
  settled(place, [[a, at(0.3, 1)], [b, at(0.35, 1)]], 0);
  for (const off of [0.25, 0.35, 0.2]) assert.deepEqual(settled(place, [[a, at(0.3, 1)], [b, at(off, 1)]], 1), [true, false]);
  assert.deepEqual(settled(place, [[a, at(0.3, 1)], [b, at(0.1, 1)]], 2), [false, true]);
});

test('one who goes out of view keeps the place a moment, and is woken until it is over', () => {
  const place = closest({ lag: 0.5 });
  const a = person();
  assert.equal(place.asks(a, at(0.9), 0), true);
  assert.equal(place.asks(a, at(1.3), 1), true);       // a little outside
  assert.equal(a.woken, 0);
  assert.equal(place.asks(a, at(2), 1.3), true);
  assert.ok(a.woken > 0);
  assert.equal(place.asks(a, at(2), 1.6), false);
  assert.equal(place.asks(a, at(1.3), 1.7), false);
  assert.equal(place.asks(a, at(1.1), 1.8), true);
});

test('one who cannot be shown gives the place up at once', () => {
  const place = closest();
  const [a, b] = [person(), person()];
  settled(place, [[a, at(0, 1)], [b, at(0.5, 1)]], 0);
  assert.equal(place.asks(a, null, 1), false);
  assert.equal(place.asks(b, at(0.5, 1), 1), true);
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

test('one who comes or goes does it in about 0.3 seconds, and turns back from where they are', () => {
  const fade = comesAndGoes(0.3);
  assert.equal(fade.show(false, 0), 0);
  assert.equal(fade.busy, false);
  let at = 1;
  let much = fade.show(true, at);
  assert.equal(fade.busy, true);
  for (; much < 1; at += 0.016) much = fade.show(true, at);
  assert.ok(at - 1 > 0.29 && at - 1 < 0.36, String(at));
  assert.equal(fade.busy, false);
  fade.show(false, at);
  const half = fade.show(false, at + 0.1);
  assert.ok(half > 0.6 && half < 0.7);
  assert.ok(fade.show(true, at + 0.15) > half);
});

test('who was let go of while they stood there is not there at once when they are fetched again', () => {
  const fade = comesAndGoes();
  fade.show(true, 0);
  for (let t = 0.1; t < 1; t += 0.1) fade.show(true, t);
  assert.equal(fade.show(true, 1), 1);
  fade.drop();
  assert.equal(fade.show(false, 9), 0);
});

test('a slow frame does not jump over the fade', () => {
  const fade = comesAndGoes(0.3);
  fade.show(true, 0);
  assert.ok(fade.show(true, 5) < 0.4);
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
