import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from 'three';
import { rover, strider, wayOf } from '../../src/world/village/figures.js';
import { makeGround } from '../../src/world/village/ground.js';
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

const off = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)));

test('who walks: five minutes of each path, facing the way they go, with room on every side', () => {
  const ground = makeGround();
  ground.dress('day');
  for (const { a } of WALKERS) {
    const way = wayOf(a.path);
    const me = rover(a, way, a.pace, ground, { x: 0, z: 0 }, 0);
    let most = 0;
    let frames = 0;
    me.step(0, null, []);
    for (let t = 0; t < 300; t += 1 / 60) {
      const [x, z] = [me.x, me.z];
      me.step(1 / 60, null, []);
      assert.ok(ground.clear(me.x, me.z) >= 0.3, a.id + ' has ' + ground.clear(me.x, me.z).toFixed(2) + ' m at ' + me.x.toFixed(1) + ', ' + me.z.toFixed(1));
      if (t > 1) { most = Math.max(most, off(Math.atan2(me.x - x, me.z - z), me.yaw)); frames += 1; }
    }
    assert.ok(frames > 17000 && most < Math.PI / 4, a.id + ' goes ' + Math.round((most * 180) / Math.PI) + ' degrees off the way it faces');
  }
});

test('who walks: waits for a visitor who stands in the way, goes round them where there is room, and is back on its path; the children only wait', () => {
  const ground = makeGround();
  ground.dress('day');
  for (const { a } of WALKERS) {
    const way = wayOf(a.path);
    let [asked, went] = [0, 0];
    for (let on = 3; on < way.long - 3; on += 1.7) {
      const me = rover(a, way, Math.min(a.pace, 1.65), a.pace > 1.6 ? null : ground, { x: 0, z: 0 }, 0);
      me.step(0, null, []);
      const [x, z] = way.along(me.gone + on);
      const where = a.id + ', a visitor at ' + x.toFixed(1) + ', ' + z.toFixed(1) + ': ';
      let [covered, least, stood, most, gone] = [0, 99, 0, 0, me.gone];
      for (let t = 0; t < on / Math.min(a.pace, 1.65) + 20; t += 1 / 60) {
        const was = [me.x, me.z];
        me.step(1 / 60, { x, y: 1.6, z }, []);
        covered += (me.gone - gone + way.long) % way.long;
        gone = me.gone;
        least = Math.min(least, Math.hypot(me.x - x, me.z - z));
        if (me.pace < 0.05) stood += 1 / 60;
        else if (t > 1) most = Math.max(most, off(Math.atan2(me.x - was[0], me.z - was[1]), me.yaw));
        assert.ok(ground.clear(me.x, me.z) >= 0.3, where + 'pushed into something');
      }
      asked += 1;
      if (covered < on + 1) { assert.ok(least > 0.3 && stood > 5, where + 'neither waits nor goes round'); continue; }
      went += 1;
      assert.ok(least > 0.75, where + 'passed at ' + least.toFixed(2) + ' m');
      assert.ok(stood > 1 && stood < 4, where + 'waited ' + stood.toFixed(1) + ' s');
      assert.ok(most < Math.PI / 3, where + Math.round((most * 180) / Math.PI) + ' degrees off the way it faces');
      if (Math.hypot(me.x - x, me.z - z) > 5) assert.ok(Math.abs(me.aside) < 0.1, where + 'not back on its path');
    }
    assert.ok(a.pace > 1.6 ? !went : went >= asked * 0.7, a.id + ' went round ' + went + ' of ' + asked);
  }
});
