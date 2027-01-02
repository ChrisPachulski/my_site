// The shade people throw (src/world/village/folk.js): who is drawn again and when, and whom a spot of ground is told of.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import * as THREE from 'three';
import { makeFolk, roughly } from '../../src/world/village/folk.js';

const PARTS = 32;
const body = () => {
  const geometry = new THREE.BoxGeometry(0.4, 1.7, 0.3).translate(0, 0.85, 0);
  geometry.setAttribute('vlPart', new THREE.BufferAttribute(new Float32Array(geometry.attributes.position.count), 1));
  return geometry;
};
const figure = (id, x, z) => {
  const turns = new Float32Array(PARTS * 16);
  for (let i = 0; i < PARTS; i += 1) new THREE.Matrix4().toArray(turns, i * 16);
  const mesh = new THREE.Mesh(body());
  mesh.position.set(x, 0, z);
  return { id, mesh, turns, geometry: mesh.geometry };
};
const town = (...figures) => {
  let drawn = 0;
  const renderer = { autoClear: true, getRenderTarget: () => null, setRenderTarget() {}, render() { drawn += 1; } };
  const folk = makeFolk({ THREE, renderer }, new THREE.Vector3(0.5, 0.8, 0.3).normalize(), PARTS);
  const family = { light: false, shapes: () => [figures[0].geometry], who: figures.map((f) => ({ f, turns: f.turns, runs: () => [[0, 36]] })) };
  const over = (x, z) => [...folk.uniforms.vlFolkOf.value.image.data.subarray(((z + 35) * 123 + x + 64) * 8, ((z + 35) * 123 + x + 64) * 8 + 8)].filter(Boolean);
  return { folk, over, step: () => { folk.update([family]); return folk.told.moved; }, draws: () => drawn };
};

test('who stands still is drawn once, and who moves by half a spot again, alone', () => {
  const [a, b] = [figure('a', 0, 50), figure('b', 6, 50)];
  const { step, draws } = town(a, b);
  assert.equal(step(), 2);
  assert.equal(step(), 0);
  assert.equal(draws(), 1);
  a.mesh.position.x += 0.006;
  assert.equal(step(), 0);
  a.mesh.position.x += 0.006;
  assert.equal(step(), 1);
  b.turns[13] += 0.05;      // one limb
  assert.equal(step(), 1);
  assert.equal(draws(), 3);
});

test('the ground under somebody and where the sun throws them knows of them, the rest of nobody; two who stand together are both told', () => {
  const [a, b] = [figure('a', 0.5, 50.5), figure('b', 1.1, 50.5)];
  const { step, over } = town(a, b);
  step();
  assert.deepEqual(over(0, 50).sort(), [1, 2]);
  assert.ok(over(-1, 50).includes(1));      // 1.7 m high, the sun from the other side
  assert.deepEqual(over(8, 50), []);
  a.mesh.position.x = 20.5;
  step();
  assert.deepEqual(over(0, 50), [2]);
  assert.deepEqual(over(20, 50), [1]);
});

test('a picture keeps to a grid that lies still on the ground', () => {
  const a = figure('a', 0, 50);
  const { step, folk } = town(a);
  for (let i = 0; i < 20; i += 1) {
    a.mesh.position.x += 0.0233;
    step();
    const [x, z, spot] = folk.uniforms.vlFolkAt.value.image.data;
    for (const v of [x, z]) assert.ok(Math.abs(v / spot - Math.round(v / spot)) < 2e-3, v + ' of ' + spot);
  }
});

test('a body for its shade has fewer triangles and is no smaller', () => {
  const geometry = new THREE.SphereGeometry(0.3, 128, 96);
  geometry.setAttribute('vlPart', new THREE.BufferAttribute(new Float32Array(geometry.attributes.position.count), 1));
  const few = roughly(geometry);
  assert.ok(few.length < geometry.index.count * 0.8 && few.length > 300, few.length + ' of ' + geometry.index.count);
  const { position } = geometry.attributes;
  for (const k of [0, 1, 2]) assert.ok(Math.max(...few.map((i) => position.array[i * 3 + k])) > 0.28);
});
