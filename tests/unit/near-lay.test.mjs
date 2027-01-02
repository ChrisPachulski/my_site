import assert from 'node:assert/strict';
import { test } from 'node:test';
import { UNIT, GAINS, lay, limbOf, mostly, standing, stuffOf, tints } from '../../src/world/village/near-lay.js';

// a tube about the upright through x, r wide, from low to high, open at both ends
const tube = (x, r, low, high, bone, rows = 20, round = 24) => {
  const [position, index] = [[], []];
  for (let j = 0; j <= rows; j += 1) for (let i = 0; i < round; i += 1) { const a = (i / round) * 2 * Math.PI; position.push(x + Math.sin(a) * r, low + ((high - low) * j) / rows, Math.cos(a) * r); }
  for (let j = 0; j < rows; j += 1) for (let i = 0; i < round; i += 1) { const [a, b, c, d] = [j * round + i, j * round + ((i + 1) % round), (j + 1) * round + i, (j + 1) * round + ((i + 1) % round)]; index.push(a, b, c, b, d, c); }
  return { position: Float32Array.from(position), index: Uint32Array.from(index), bone: new Uint8Array(position.length / 3).fill(bone) };
};
const still = (n) => Float32Array.from({ length: n * 16 }, (_, i) => (i % 16 % 5 === 0 ? 1 : 0));
const plainOf = (t) => ({ position: t.position, part: t.bone, index: t.index, pose: still(3) });
const place = (P, lies, i) => [0, 1, 2].map((c) => P[i * 3 + c] + lies[i * 4 + c] * UNIT);

test('every corner lies on the plain figure, one layer over the other as they are worn, and the plain one sinks under them', () => {
  const [skin, cloth, plain] = [tube(0, 0.1, 0, 1, 0), tube(0, 0.16, 0, 1, 0), tube(0, 0.13, 0, 1, 0)];
  const { lies, sinks } = lay({ cloth, skin, hair: { ...cloth, index: null } }, plainOf(plain), [0, 2, 3]);
  const r = (at) => Math.hypot(at[0], at[2]);
  for (let i = 0; i < skin.bone.length; i += 1) {
    const [under, over] = [place(skin.position, lies.skin, i), place(cloth.position, lies.cloth, i)];
    assert.ok(Math.abs(r(under) - 0.13) < 0.01 && Math.abs(r(over) - 0.13) < 0.01);
    assert.ok(r(under) < r(over) - 0.004, 'the skin stays under the cloth');
    assert.equal(lies.cloth[i * 4 + 3], 0);
    assert.ok(Math.abs(place(cloth.position, lies.cloth, i)[1] - cloth.position[i * 3 + 1]) < 0.02);
  }
  const both = lay({ cloth, skin: tube(0, 0.155, 0, 1, 0) }, plainOf(tube(0, 0.2, 0, 1, 0)), [0, 2, 3]).sinks;
  for (let i = 0; i < both.length; i += 3) assert.ok(Math.hypot(both[i], both[i + 2]) < 0.16);
  for (let i = 0; i < sinks.length; i += 3) assert.ok(Math.hypot(sinks[i], sinks[i + 2]) < 0.16);
});

test('an arm lies on the arm and not on the trunk beside it, and what hangs free of everything grows from its own cloth, late', () => {
  const arm = tube(0.17, 0.03, 0, 0.6, 1);
  const body = tube(0, 0.13, 0, 1, 0);
  const plain = { position: Float32Array.of(...body.position, ...tube(0.2, 0.03, 0, 0.6, 1).position), index: Uint32Array.of(...body.index, ...arm.index.map((i) => i + body.bone.length)), bone: Uint8Array.of(...body.bone, ...arm.bone) };
  const long = tube(0, 0.135, 0.5, 1.6, 0, 60);
  const { lies } = lay({ cloth: long, skin: arm }, plainOf(plain), [0, 2, 3]);
  for (let i = 0; i < arm.bone.length; i += 1) assert.ok(Math.hypot(place(arm.position, lies.skin, i)[0] - 0.2, place(arm.position, lies.skin, i)[2]) < 0.045);
  let late = 0;
  for (let i = 0; i < long.bone.length; i += 1) { const y = place(long.position, lies.cloth, i)[1]; assert.ok(y < 1.03, 'nothing lies in the air: ' + y); late += lies.cloth[i * 4 + 3]; if (long.position[i * 3 + 1] > 1.12) assert.equal(lies.cloth[i * 4 + 3], 1); }
  assert.ok(late > 100 && late < long.bone.length);
});

test('the plain figure takes the colour of what is outermost over each corner, the mean of it there, and hair that of the dye', () => {
  const [skin, cloth, plain] = [tube(0, 0.1, 0, 1, 0), tube(0, 0.16, 0.5, 1, 0), tube(0, 0.13, 0, 1, 0)];
  const body = Object.fromEntries(Object.entries({ cloth, skin }).map(([k, t]) => [k, { ...t, at: new Float32Array(t.bone.length * 2).fill(0.5), kind: new Float32Array(t.bone.length).fill(k === 'cloth' ? 2 : 0), open: new Float32Array(t.bone.length).map((_, i) => (t.position[i * 3 + 1] > 0.5 ? 0.1 : 0.9)) }]));
  const one = (...c) => ({ data: Uint8ClampedArray.from({ length: 64 }, (_, i) => [...c, 255][i % 4]), w: 4, h: 4 });
  const given = { ...plainOf(plain), kind: new Uint8Array(plain.bone.length).fill(56), lit: new Uint8Array(plain.bone.length) };
  given.kind[0] = 55;
  given.lit[1] = 1;
  const limbs = [0, 2, 3];
  const ones = Object.fromEntries(Object.keys(GAINS).map((k) => [k, [1, 1, 1]]));
  const got = tints(body, lay(body, given, limbs).lies, given, limbs, { cloth: one(255, 0, 0), skin: one(0, 0, 255), open: one(128, 128, 230) }, [0.1, 0.2, 0.3], { ...ones, twill: [0.5, 1, 1] });
  const at = (i) => [0, 1, 2].map((c) => +got[i * 3 + c].toFixed(3));
  assert.deepEqual(at(0), [0.1, 0.2, 0.3]);
  assert.ok(Number.isNaN(got[3]));
  for (let i = 2; i < plain.bone.length; i += 1) { const y = plain.position[i * 3 + 1]; if (Math.abs(y - 0.5) > 0.03) assert.deepEqual(at(i), y > 0.5 ? [0.5, 0, 0] : [0, 0, 1]); }
  assert.deepEqual(['skin', 'cloth', 'cloth', 'cloth'].map((s, i) => stuffOf(s, [1, 1, 2, 4][i])), ['skin', 'wool', 'twill', 'thing']);
});

test('a bone that is turned is turned back: the plain figure sinks where it stands, in the numbers it was made in', () => {
  const plain = tube(0, 0.13, 0, 1, 0);
  const turn = [0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0.5, 0.2, -0.3, 1];      // a quarter about the upright, and moved
  const put = (P) => Float32Array.from(P, (_, k) => { const [i, r] = [Math.floor(k / 3) * 3, k % 3]; return turn[r] * P[i] + turn[4 + r] * P[i + 1] + turn[8 + r] * P[i + 2] + turn[12 + r]; });
  const cloth = tube(0, 0.1, 0, 1, 0);
  const { sinks } = lay({ cloth: { ...cloth, position: put(cloth.position) } }, { ...plainOf(plain), pose: Float32Array.from(turn) }, [0]);
  for (let i = 0; i < sinks.length; i += 3) assert.ok(Math.hypot(sinks[i], sinks[i + 2]) < 0.1 && Math.hypot(sinks[i], sinks[i + 2]) > 0.09);
});

test('the bones stand as they were posed, and those between two others stand to the chest', () => {
  const bones = [['pelvis', -1, [0, 1, 0]], ['chest', 0, [0, 1.3, 0]], ['upperarm.L', 1, [0.2, 1.4, 0]]];
  const turns = still(4);
  turns.set([5, 6, 7], 3 * 16 + 12);
  const { pose, limbs } = standing({ bones, pose: { chest: [0, 90, 0] } }, turns);
  assert.deepEqual([...limbs], [0, 0, 2, 2]);
  const at = (b, x, y, z) => [0, 1, 2].map((r) => pose[b * 16 + r] * x + pose[b * 16 + 4 + r] * y + pose[b * 16 + 8 + r] * z + pose[b * 16 + 12 + r]);
  const near = (p, q) => p.forEach((v, c) => assert.ok(Math.abs(v - q[c]) < 1e-5, p + ' and not ' + q));
  near(at(0, 1, 2, 3), [1, 2, 3]);
  near(at(1, 1, 1.3, 0), [0, 1.3, -1]);
  near(at(2, 1, 1.3, 0), [0, 1.3, -1]);
  near(at(3, 1, 1.3, 0), [7, 7.3, -6]);
  assert.deepEqual(['head', 'hand.L', 'forearm.R', 'thigh.L', 'chest'].map(limbOf), [1, 2, 3, 0, 0]);
  assert.deepEqual([...mostly(Uint8Array.of(4, 5, 6, 7, 1, 2, 3, 4), Uint8Array.of(0, 9, 3, 1, 5, 0, 0, 0))], [5, 1]);
});
