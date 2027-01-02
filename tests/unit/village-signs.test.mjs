// The sign of a post keeps off the heads of whoever is near (posts.js, placeSign()).
import test from 'node:test';
import assert from 'node:assert/strict';
import { THINGS } from '../../src/world/village/plan.js';
import { DISTRICTS } from '../../src/world/village/districts/index.js';
import { FOLK, height, makeGround } from '../../src/world/village/ground.js';
import { placeSign, postOf } from '../../src/world/village/posts.js';

const LENS = Math.tan(Math.PI / 6);                                  // walk.js FOV, 60 degrees
const HALF = [LENS * 1.6, LENS];
const CARD = [0.535, 0.13];                                          // index.js postSign(): its breadth, and a title of two lines and what is under it
const EYE = 1.6;
const on = (s, h, [wide, tall] = CARD) => Math.abs(h.x - s.x) < (wide * s.k) / 2 + h.rx && s.y < h.y + h.ry && s.y + tall * s.k > h.y - h.ry;

// What an eye at x, z sees that looks at a spot, [x, y, z]: a spot of the town in its view, as placeSign() has it.
function view(x, z, to, floor = height(x, z)) {
  const from = [x, floor + EYE, z];
  const d = to.map((n, i) => n - from[i]);
  const flat = Math.hypot(d[0], d[2]);
  const [yaw, pitch] = [Math.atan2(d[0], d[2]), Math.atan2(d[1], flat)];
  return (p) => {
    const [a, b, c] = p.map((n, i) => n - from[i]);
    const ahead = a * Math.sin(yaw) + c * Math.cos(yaw);
    const far = ahead * Math.cos(pitch) + b * Math.sin(pitch);
    return { far, x: (c * Math.sin(yaw) - a * Math.cos(yaw)) / far, y: (b * Math.cos(pitch) - ahead * Math.sin(pitch)) / far };
  };
}
// Everybody's head, about where it is; the exact places are the models' (figures.js).
const PEOPLE = (mode) => FOLK.filter((a) => a[mode] && a[mode].kind !== 'nobody' && !a.flock && a.verb !== 'call').map((a) => ({ id: a.id, at: [a.at[0], height(...a.at) + (a.pose === 'sit' ? 1.2 : 1.64), a.at[1]] }));
const headsIn = (people, see, x, z) => people.filter((p) => Math.hypot(p.at[0] - x, p.at[2] - z) < 4.6).flatMap(({ id, at }) => {
  const p = see(at);
  return p.far > 0.3 ? [{ id, x: p.x, y: p.y, rx: 0.12 / p.far, ry: 0.16 / p.far, off: Math.hypot(at[0] - x, at[2] - z) > 4 }] : [];
});
const ASKED = (mode) => [
  ...PEOPLE(mode).filter((p) => postOf(p.id)).map((p) => ({ id: p.id, x: p.at[0], z: p.at[2], top: p.at[1] + 0.28, side: 0, looks: [-0.9, -0.4, 0, 0.15].map((n) => p.at[1] + n) })),
  ...[...THINGS, ...DISTRICTS.flatMap((d) => d.things)].filter((t) => t.id !== 'sky').map((t) => ({ ...t, ...t[mode] })).map((t) => {
    const foot = t.foot ?? height(...t.at);
    return { id: t.id, x: t.at[0], z: t.at[1], top: foot + (t.sign?.top ?? t.y[1]), side: t.sign?.side ?? 0, looks: [0.25, 0.9].map((k) => foot + t.y[0] + (t.y[1] - t.y[0]) * k) };
  }),
];
const foot = (see, t) => { const p = see([t.x, t.top, t.z]); const far = Math.max(0.6, p.far); return [[(p.x * p.far) / far, (p.y * p.far) / far + 0.024], t.side / far]; };

test('no sign lies on anybody\'s head within 4 m, whoever or whatever in the town is looked at, from 0.75 to 3 m', () => {
  for (const mode of ['day', 'night']) {
    const ground = makeGround();
    ground.dress(mode);
    const people = PEOPLE(mode);
    let looks = 0;
    let before = 0;
    for (const t of ASKED(mode)) for (let far = 0.75; far <= 3; far += 0.45) for (let k = 0; k < 24; k += 1) {
      const [x, z] = [t.x + Math.sin((k * Math.PI) / 12) * far, t.z + Math.cos((k * Math.PI) / 12) * far];
      if (ground.clear(x, z) < 0.305) continue;
      for (const y of t.looks) {
        const see = view(x, z, [t.x, y, t.z]);
        const heads = headsIn(people, see, x, z);
        const s = placeSign(...foot(see, t), CARD, HALF, heads);
        looks += 1;
        for (const h of heads) assert.ok(h.off || !on(s, h), mode + ': the sign of ' + t.id + ' is on the head of ' + h.id + ' from ' + x.toFixed(2) + ', ' + z.toFixed(2));
        assert.ok(Math.abs(s.x) + CARD[0] / 2 <= HALF[0] && Math.abs(s.y) <= HALF[1] && s.y + CARD[1] <= HALF[1], t.id + ' is cut');
        if (heads.some((h) => !h.off && on(placeSign(...foot(see, t), CARD, HALF), h))) before += 1;
      }
    }
    assert.ok(looks > 10000, looks + ' looks');
    assert.ok(before > looks * 0.03, 'it would have been on one in ' + before + ' of ' + looks + ': the test looks at nobody');
  }
});

test('it stands where it stood without them while no head is there', () => {
  const size = [0.535, 0.1];
  const far = [{ id: 'a', x: -0.6, y: 0, rx: 0.05, ry: 0.07 }];
  const { x, y, k } = placeSign([0.1, 0.05], 0.3, size, HALF);
  assert.deepEqual(placeSign([0.1, 0.05], 0.3, size, HALF, far), { x, y, k, way: 'own' });
});

test('it does not go to and fro: on a walk up to somebody and back it changes its way a few times at most, and a step to and fro at any spot changes it once', () => {
  const people = PEOPLE('day');
  const all = [];
  for (const t of ASKED('day').filter((q) => people.some((p) => p.id === q.id))) for (let k = 0; k < 8; k += 1) {
    const way = [Math.sin((k * Math.PI) / 4), Math.cos((k * Math.PI) / 4)];
    const under = (far) => height(t.x + way[0] * far, t.z + way[1] * far);
    const sign = (far, kept, floor) => {
      const [x, z] = [t.x + way[0] * far, t.z + way[1] * far];
      const see = view(x, z, [t.x, t.looks[2], t.z], floor);
      return placeSign(...foot(see, t), CARD, HALF, headsIn(people, see, x, z), kept);
    };
    let kept = null;
    let turns = 0;
    const go = (far, floor) => { const s = sign(far, kept, floor); if (kept !== null && s.way !== kept) turns += 1; kept = s.way; };
    for (let far = 5; far >= 0.8; far -= 0.02) go(far, under(3));
    for (let far = 0.8; far <= 5; far += 0.02) go(far, under(3));
    assert.ok(turns <= 10, t.id + ': ' + turns + ' times on the way there and back');
    all.push(turns);
    for (let far = 0.8; far < 4; far += 0.1) {
      kept = null;
      turns = 0;
      for (let i = 0; i < 40; i += 1) go(far + (i % 2 ? 0.005 : -0.005), under(far));      // on one floor: a stair's edge moves the whole view
      assert.ok(turns <= 1, t.id + ' at ' + far.toFixed(1) + ' m: ' + turns + ' times');
    }
  }
  assert.ok(all.length > 100 && all.filter((n) => n === 0).length > all.length * 0.7, 'on most walks it has no need to move at all');
});

test('in a view too narrow to go beside, it is still whole, and covers as little of a head as it can', () => {
  const half = [LENS * 0.46, LENS];
  const head = { id: 'a', x: 0, y: 0.1, rx: 0.12, ry: 0.16 };
  const s = placeSign([0, 0.3], 0, CARD, half, [head]);
  assert.ok(Math.abs(s.x) + (CARD[0] * s.k) / 2 <= half[0] && s.y + CARD[1] * s.k <= half[1]);
  assert.ok(!on(s, head));
});
