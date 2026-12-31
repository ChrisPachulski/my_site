import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from 'three';
import { strider } from '../../src/world/village/figures.js';
import { CAST } from '../../src/world/village/plan.js';
import { DISTRICTS } from '../../src/world/village/districts/index.js';

const WALKERS = [...CAST.map((a) => ({ a, file: 'town' })), ...DISTRICTS.flatMap((d) => d.cast.map((a) => ({ a, file: d.id })))].filter(({ a }) => a.path);
const files = {};
const figureOf = (name, figure) => {
  files[name] ??= (() => { const b = readFileSync(new URL('../../public/world/village/' + name, import.meta.url)); return JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString('utf8')).nodes; })();
  return files[name].find((n) => n.name === 'fig-' + figure).extras;
};
// One of them without a body: its bones as makeFigure() has them, and its gait.
function walker(a, file, mode) {
  const { bones, pose } = figureOf(file + '-' + mode + '.glb', a[mode].figure);
  const rest = new Map();
  const root = new THREE.Group();
  const joints = bones.map(([name, parent, head]) => {
    const o = new THREE.Object3D();
    o.position.set(...head.map((v, k) => v - (parent < 0 ? 0 : bones[parent][2][k])));
    rest.set(name, { o, y: o.position.y, base: pose[name] ?? [0, 0, 0] });
    return { o, parent };
  });
  for (const { o, parent } of joints) (parent < 0 ? root : joints[parent].o).add(o);
  const low = bones.find(([b]) => b === 'foot.L')[2][1];
  const foot = { low, heel: low * 0.9, toe: low * 2 };
  return { root, rest, foot, gait: strider(THREE, bones, rest, foot, { ran: a.pace > 1.6, robed: a.robe === true || a.robe === mode }) };
}
const spot = new THREE.Vector3();

test('who walks: a foot that is down stays where it was put, and the leg reaches it, at a walk and as they stop', () => {
  let steps = 0;
  for (const { a, file } of WALKERS) for (const mode of ['day', 'night']) for (const dt of [1 / 30, 1 / 60, 1 / 144]) {
    const { root, rest, foot, gait } = walker(a, file, mode);
    const who = a.id + ' ' + mode + ' at ' + Math.round(1 / dt);
    let z = 0;
    let speed = 0;
    const held = [null, null];
    const heights = [];
    for (let t = 0; t < 9; t += dt) {
      const want = t < 6 ? Math.min(a.pace, 1.65) : 0;
      speed += (want - speed) * (1 - Math.exp(-dt / (want ? 0.4 : 0.16)));
      z += speed * dt;
      gait.step(dt, speed, (s) => [0, z + s, 0], () => 0);
      gait.stand(0, 0, z, 0);
      root.updateMatrixWorld(true);
      if (t > 3 && t < 6) heights.push(rest.get('pelvis').o.position.y);
      gait.legs.forEach((leg, i) => {
        const at = spot.setFromMatrixPosition(rest.get('foot.' + 'LR'[i]).o.matrixWorld);
        if (leg.up) { if (held[i]) steps += 1; held[i] = null; return; }
        // where it touches the ground: under its toes, or its heel
        const edge = leg.tip > 0 ? foot.toe : -foot.heel;
        const touch = at.z + z - foot.low * Math.sin(leg.tip) + edge * Math.cos(leg.tip) - edge;
        held[i] ??= touch;
        assert.ok(Math.abs(touch - held[i]) < 0.005, who + ': a foot that is down went ' + (100 * Math.abs(touch - held[i])).toFixed(1) + ' cm');
        assert.ok(Math.abs(at.y - (foot.low * Math.cos(leg.tip) + edge * Math.sin(leg.tip))) < 0.005, who + ': a foot that is down is off the ground');
      });
    }
    assert.ok(heights.every((h, i) => !i || Math.abs(h - heights[i - 1]) < 0.75 * dt), who + ': the hips jump ' + (Math.max(...heights.map((h, i) => (i ? Math.abs(h - heights[i - 1]) : 0))) / dt).toFixed(2) + ' m/s');
    assert.ok(gait.legs.every((leg) => !leg.up && Math.abs(leg.z - z) < 0.06), who + ': stands with its feet apart');
  }
  assert.ok(steps > 500, steps + ' steps');
});

test('who walks: as many steps a minute as such legs take', () => {
  for (const { a, file } of WALKERS) for (const mode of ['day', 'night']) {
    const { gait } = walker(a, file, mode);
    const ran = a.pace > 1.6;
    const robed = a.robe === true || a.robe === mode;
    const speed = Math.min(a.pace, robed ? (ran ? 1.65 : 1.035 * gait.round) : 9);      // makeFigure()
    const many = (120 * speed) / gait.round;
    assert.ok(ran ? many > 160 && many < 235 : many > 90 && many < 126, a.id + ' ' + mode + ': ' + Math.round(many));
  }
});
