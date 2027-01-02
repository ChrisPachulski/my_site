// Everybody of the built town is put together as the page does it, without a page: by both registers, in every district. One who throws
// here leaves the visitor without a town (index.js, people()), and build-village-models.mjs --check does not see it. MODELS=folder takes other files than public/world/village's.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { test } from 'node:test';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { unstep } from '../../src/world/village/batch.js';
import { makeCompanion } from '../../src/world/village/companion.js';
import { DISTRICTS } from '../../src/world/village/districts/index.js';
import { makeFigure, throng } from '../../src/world/village/figures.js';
import { makeGround } from '../../src/world/village/ground.js';
import { lightOne } from '../../src/world/village/near-light.js';
import { CAST } from '../../src/world/village/plan.js';
import { MeshoptSimplifier } from '../../src/world/village/vendor/meshopt_simplifier.js';

const FOLDER = process.env.MODELS ? new URL('file://' + process.env.MODELS + '/') : new URL('../../public/world/village/', import.meta.url);
// nothing is drawn: the light may be any, as long as every name the materials ask for is there
const asked = ['figures', 'material', 'index'].flatMap((f) => readFileSync(new URL('../../src/world/village/' + f + '.js', import.meta.url), 'utf8').match(/\bvl[A-Z]\w*/g));
const light = () => Object.fromEntries([...new Set(asked)].map((name) => [name, { value: Array.from({ length: 64 }, () => new THREE.Vector4()) }]));      // a district's own: it counts who has a shade there
const pets = makeCompanion(makeGround()).at;
const rig = { color: (c) => new THREE.Color(c) };

async function town(name) {
  const bytes = readFileSync(new URL(name + '.glb', FOLDER));
  const { scene } = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '');
  unstep(scene);
  scene.updateMatrixWorld(true);
  return scene;
}

for (const mode of ['day', 'night']) for (const [file, cast] of [['town', CAST], ...DISTRICTS.map((d) => [d.id, d.cast])]) {
  test(`all of ${file} by ${mode} can be put together`, async () => {
    const scene = await town(file + '-' + mode);
    const ctx = { THREE, mode, rig };
    const uniforms = light();
    const wrong = [];
    let made = 0;
    for (const actor of cast.filter((a) => a[mode])) {
      const source = scene.getObjectByName('fig-' + actor[mode].figure);
      if (!source) continue;                                         // a stand-in's (index.js, standin()); that every figure is there is asked by --check
      const roams = actor.verb === 'call';
      try {
        const f = await makeFigure(ctx, actor, uniforms, source);
        f.update(0, 0, null, roams ? pets : null);
        made += 1;
      } catch (e) { wrong.push(actor.id + ' (' + actor[mode].figure + '): ' + e.message + ' ' + (e.stack.split('\n')[1] ?? '').trim()); }
    }
    assert.deepEqual(wrong, []);
    assert.ok(made > 0, 'nobody was made');
  });
}

test('whoever has a body of their own is never drawn as the town\'s plain figure: not in the throng, from no distance, and not as a likeness for afar', async () => {
  const scene = await town('town-day');
  const ctx = { THREE, mode: 'day', rig };
  const uniforms = light();
  const all = [];
  for (const actor of CAST.filter((a) => a.day && a.verb !== 'call' && scene.getObjectByName('fig-' + a.day.figure)).slice(0, 8)) all.push(await makeFigure(ctx, actor, uniforms, scene.getObjectByName('fig-' + actor.day.figure), async () => {}, true));
  const people = all.filter((f) => f.turns);
  assert.ok(people.length > 3);
  const [own, ...others] = people;
  own.near = true;
  const mesh = await throng(ctx, uniforms, people);
  assert.equal(mesh.geometry.attributes.position.count, others.reduce((n, f) => n + f.geometry.attributes.position.count, 0), 'their corners are not even sent');
  assert.equal(own.mesh.material.visible, false);
  const camera = new THREE.PerspectiveCamera(60, 1.6, 0.1, 500);
  for (let far = 1; far < 200; far *= 1.3) {
    camera.position.copy(own.mesh.position).add({ x: 0, y: 1.2, z: far });
    camera.lookAt(own.mesh.position.x, own.mesh.position.y + 1, own.mesh.position.z);
    camera.updateMatrixWorld(true);
    for (const f of people) { f.show(camera.position, false); f.mesh.updateMatrixWorld(true); }
    assert.equal(own.mesh.visible, true, 'what hangs on them is drawn from ' + far.toFixed(0) + ' m too');
    mesh.onBeforeRender(null, null, camera);
    assert.ok(!mesh.userData.drawn.includes(own.id));
  }
});

// Four lookers saw a man change his face and his arm in one picture, fifteen metres off (2 Jan 2027): a still likeness stood for him from there on, and he had five bodies, each coarser than the one before.
test('everybody else is the same body from arm\'s length to the far end of the town: with fewer triangles of it only where that is under a quarter of a dot, never a likeness, never gone', async () => {
  await MeshoptSimplifier.ready;
  let [whole, fewer] = [0, 0];
  for (const mode of ['day', 'night']) for (const [file, cast] of [['town', CAST], ...DISTRICTS.map((d) => [d.id, d.cast])]) {
    const scene = await town(file + '-' + mode);
    const ctx = { THREE, mode, rig };
    const uniforms = light();
    const all = [];
    for (const actor of cast.filter((a) => a[mode] && a.verb !== 'call' && scene.getObjectByName('fig-' + a[mode].figure))) all.push(await makeFigure(ctx, actor, uniforms, scene.getObjectByName('fig-' + actor[mode].figure)));
    const people = all.filter((f) => f.turns);
    const mesh = await throng(ctx, uniforms, people);
    await mesh.userData.fewer(MeshoptSimplifier, async () => {});
    const camera = new THREE.PerspectiveCamera(60, 1.6, 0.1, 500);
    for (const [at, f] of people.entries()) {
      const { runs, offs } = mesh.userData.runs()[at];
      assert.ok(offs.length >= 2 || f.actor.flock, f.id + ' has found no room for fewer');      // a pigeon's feathers are sheets with two sides on one spot, which the reducer leaves alone: it is drawn whole
      whole += runs[0][1];
      fewer += runs.at(-1)[1];
      assert.equal(f.likeness ?? f.far, undefined, f.id);
      let last = Infinity;
      f.update(0, 0, null, null);                                     // who walks is somewhere on their way
      for (const far of [1, 2.9, 3.1, 4.9, 5.1, 8.6, 8.9, 14.9, 15.1, 19, 21, 24.9, 25.1, 33, 54, 56, 61, 90, 150]) {
        const eye = new THREE.Vector3().copy(f.mesh.position).add({ x: 0, y: 1.6, z: far });
        f.update(0, 0, eye, null);
        if (f.box.h) f.show(eye, false);
        f.mesh.updateMatrixWorld(true);
        camera.position.copy(eye);
        camera.lookAt(f.geometry.boundingSphere.center.clone().applyMatrix4(f.mesh.matrixWorld));      // pigeons go up before one who comes so near
        camera.updateMatrixWorld(true);
        mesh.onBeforeRender({ domElement: { height: 1800 } }, null, camera);
        const n = mesh.userData.drawn.indexOf(f.id);
        assert.ok(n >= 0, f.id + ' is gone at ' + far + ' m');
        const step = runs.findIndex(([start, count]) => start * 4 === mesh._multiDrawStarts[n] && count === mesh._multiDrawCounts[n]);
        const dot = (far * 2 * Math.tan(Math.PI / 6)) / 1800;
        assert.ok(step === 0 || (step > 0 && offs[step - 1] <= 0.27 * dot), f.id + ' at ' + far + ' m: step ' + step);      // the eye is a little over them, so a little farther
        assert.ok(runs[step][1] <= last, f.id);
        last = runs[step][1];
      }
    }
    assert.ok(people.length > 5);
  }
  assert.ok(fewer < 0.25 * whole, 'the last step leaves ' + (fewer / whole).toFixed(2));
});

test('whoever has a whole body has a light one made of that very body: else the plain figure would be drawn', () => {
  const folder = new URL('../../public/world/near/', import.meta.url);
  const wrong = [];
  for (const who of readdirSync(folder).filter((f) => f.endsWith('.near')).map((f) => f.slice(0, -5))) {
    const path = new URL(who + '.light', folder);
    if (!existsSync(path)) { wrong.push(who + ': no light file'); continue; }
    const bytes = readFileSync(path);
    const { near, error, look } = lightOne(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
    if (near !== createHash('sha1').update(readFileSync(new URL(who + '.near', folder))).digest('hex')) wrong.push(who + ': made of another file');
    if (!(error > 0 && look > 0)) wrong.push(who + ': does not say how far it is off');
  }
  assert.deepEqual(wrong, []);
});
