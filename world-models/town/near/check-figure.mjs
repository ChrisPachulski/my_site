// The town's plain figures as a visitor has them, put together by the site's own figures.js, without a browser: for check-plain.mjs and check-torn.mjs.
//   plainOf(id, { dir, cast, mode }) -> { tris, joints, bones, pose, made, own, part, corners }      made: the figure itself, which update(t, dt) moves; own, part, corners: its points unposed, whose bone each is on, and three of them a triangle of tris
//        tris: triangles in the pose they hold, { at: three corners, bone, of: skin, cloth, hide, hair, eye or thing, colour: red to blue, 0 to 1 as on a screen }
import { readdirSync, readFileSync } from 'node:fs';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { unstep } from '../../../src/world/village/batch.js';
import { DISTRICTS } from '../../../src/world/village/districts/index.js';
import { makeFigure } from '../../../src/world/village/figures.js';
import { CAST } from '../../../src/world/village/plan.js';

const ROOT = new URL('../../../', import.meta.url);
const V = THREE.Vector3;
export const posed = (bones, pose) => {
  const all = []; const euler = new THREE.Euler();
  for (const [name, up, at] of bones) {
    const [x, y, z] = (pose[name] ?? [0, 0, 0]).map((a) => (a * Math.PI) / 180);
    const m = new THREE.Matrix4().makeRotationFromEuler(euler.set(x, y, z, 'ZYX')).setPosition(...at).multiply(new THREE.Matrix4().makeTranslation(-at[0], -at[1], -at[2]));
    all.push(up < 0 ? m : all[up].clone().multiply(m));
  }
  return all;
};
export const joints = (bones, pose) => { const all = posed(bones, pose); return Object.fromEntries(bones.map(([name, , at], i) => [name, new V(...at).applyMatrix4(all[i])])); };

const everybody = [...CAST, ...DISTRICTS.flatMap((d) => d.cast)];
// Who is called so: by the plan's id (player-b) or by the figure of theirs that the town's files and figure.mjs know (player-d0, player-a): a few are not called the same in both.
export const actorOf = (id, cast = everybody, mode = 'day') => cast.find((a) => a.id === id) ?? cast.find((a) => [id, id + '-' + mode[0]].includes(a[mode]?.figure));
export async function plainOf(id, { dir = new URL('public/world/village/', ROOT), cast = everybody, mode = 'day' } = {}) {
  const actor = actorOf(id, cast, mode);
  if (!actor) return null;
  const name = 'fig-' + actor[mode].figure;
  for (const file of readdirSync(dir).filter((f) => f.endsWith('-' + mode + '.glb'))) {
    const bytes = readFileSync(new URL(file, dir));
    if (!bytes.subarray(20, 20 + bytes.readUInt32LE(12)).includes('"' + name + '"')) continue;
    const { scene } = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '');
    unstep(scene);
    const fig = scene.getObjectByName(name);
    const any = () => ({ value: Array.from({ length: 64 }, () => new THREE.Vector4()) }); const uniforms = new Proxy({ vlLampAt: any() }, { get: (o, n) => o[n] ?? any(), has: () => true });      // nothing is drawn: the light may be any
    const made = await makeFigure({ THREE, mode, rig: { color: (c) => new THREE.Color(c) } }, actor, uniforms, fig);
    const { geometry } = made; const { bones, pose } = fig.userData; const turn = posed(bones, pose);
    made.update(0, 0, null, null);                                     // the cloth over a shoulder and an elbow is on bones between two others, which only the figure itself turns
    const own = (i) => new THREE.Matrix4().fromArray(made.turns, i * 16); const chest = bones.findIndex(([n]) => n === 'chest'); const still = turn[chest]?.clone().multiply(own(chest).invert());
    // The cloth over a joint is on bones between two others: each has its share of what the arm has turned from where the shoulder was sewn (figures.js, slings), here in the pose held. What update() left is a moment of the act, and a sleeve stood off its arm.
    const names = bones.map(([n]) => n); const act = fig.userData.act ?? {}; const way = fig.userData.sewn ?? 0; const slung = ['L', 'R'].map((s) => ['upperarm.' + s, 'chest', [1 / 3, 2 / 3, 1]]).concat(['L', 'R'].map((s) => ['forearm.' + s, 'upperarm.' + s, [1 / 2, 1]])).flatMap(([n, of, shares]) => shares.map((k) => [n, of, k]));
    for (let i = bones.length, n = 0; still && i * 16 < made.turns.length; i += 1, n += 1) {
      const [name, of, share] = slung[n] ?? ['', 'chest', 0]; const [j, k] = [names.indexOf(name), names.indexOf(of)]; const from = turn[k] ?? turn[chest]; const m = from.clone();
      if (way && j >= 0 && act[name]) { const at = new V(...bones[j][2]); const b = (pose[name] ?? [0, 0, 0]).map((v, c) => ((v + (act[name][c] - v) * way) * Math.PI) / 180); const to = turn[j].clone().multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...b, 'ZYX')).invert().setPosition(at).multiply(new THREE.Matrix4().makeTranslation(at.negate()))); m.elements.forEach((v, e) => { m.elements[e] = v + (to.elements[e] - v) * share; }); }
      turn.push(m); names.push('upperarm.L');
    }
    const { position: P, color: C, vlAux: A, vlPart: B } = geometry.attributes; const { start, count } = geometry.drawRange;
    const spot = Array.from({ length: P.count }, (_, i) => new V().fromBufferAttribute(P, i).applyMatrix4(turn[Math.round(B.getX(i))]));
    const tint = new THREE.Color(); const tris = [];
    for (let t = start; t < Math.min(start + count, geometry.index.count); t += 3) {
      const at = [0, 1, 2].map((k) => geometry.index.getX(t + k)); const bone = names[Math.round(B.getX(at[0]))];
      const [kind, rough] = [Math.round(A.getZ(at[0])), A.getX(at[0])];
      const colour = [0, 1, 2].map((c) => at.reduce((n, i) => n + C.getComponent(i, c), 0) / 3);
      const of = kind === 51 || (kind === 50 && rough > 70 && rough < 84 && /^(hand|foot)/.test(bone)) ? 'skin' : [55, 54, 52].includes(kind) ? 'hair' : [56, 63, 64, 70].includes(kind) ? 'cloth' : kind === 57 ? 'hide' : [60, 61].includes(kind) ? 'eye' : 'thing';
      tris.push({ at: at.map((i) => spot[i]), bone, of, colour: tint.setRGB(...colour).convertLinearToSRGB().toArray() });
    }
    return { tris, joints: joints(bones, pose), bones, pose, act: fig.userData.act ?? {}, made, own: P, part: (i) => Math.round(B.getX(i)), corners: geometry.index.array.slice(start, Math.min(start + count, geometry.index.count)) };
  }
  return null;
}
