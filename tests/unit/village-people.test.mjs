// Everybody of the built town is put together as the page does it, without a page: by both registers, in every district, and on the square by their coarse bodies first and their own after. One who throws
// here leaves the visitor without a town (index.js, people()), and neither build-village-models.mjs --check nor check-plain.mjs sees a coarse body. MODELS=folder takes other files than public/world/village's.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { unstep } from '../../src/world/village/batch.js';
import { makeCompanion } from '../../src/world/village/companion.js';
import { DISTRICTS } from '../../src/world/village/districts/index.js';
import { makeFigure } from '../../src/world/village/figures.js';
import { makeGround } from '../../src/world/village/ground.js';
import { CAST } from '../../src/world/village/plan.js';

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
        const f = await makeFigure(ctx, actor, uniforms, source, async () => {}, file === 'town' && !roams);
        f.update(0, 0, null, roams ? pets : null);
        if (f.fill) f.take(await f.fill(async () => {}));
        made += 1;
      } catch (e) { wrong.push(actor.id + ' (' + actor[mode].figure + '): ' + e.message + ' ' + (e.stack.split('\n')[1] ?? '').trim()); }
    }
    assert.deepEqual(wrong, []);
    assert.ok(made > 0, 'nobody was made');
  });
}
