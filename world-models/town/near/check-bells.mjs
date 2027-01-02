// Is there anything in the town with the shape of a bell? There is to be none, seen or heard. node world-models/town/near/check-bells.mjs [FOLDER]      FOLDER: other built files than public/world/village
//   LIST=1     every shape that is like one, also what is allowed
// No browser, a minute. Every shape that is laid in the twelve built files, each connected piece by itself, as it stands: round about an upright line, broadest near its foot, drawn in above, 2 cm to 1.6 m high.
// What is like that and is none is allowed by name in bells.json: [{ what, of: its paints, w: [from, to] and h: [from, to] in metres, light: true, why }]. light: there has to be a flame or a glass under it, or it is no lantern.
// Cloth that hangs is asked more: drawn in at its head, wide and round at its foot, it is a bell, whatever its folds (the players' costumes were). A row with never: true has the corners of a shape that was one: if it is not known for a bell any more, the check is blind and says so.
// It does not see the figures, the leaves of doors, nor the rooms behind the doors (public/world/village/interiors): who models there looks for themselves. Exit 1: something is like a bell and not allowed; 2: nothing was looked at.
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { unstep } from '../../../src/world/village/batch.js';

const V = THREE.Vector3;
const LIGHT = /^(lit-|stone-(glass|wax))/;

// How like a bell these corners are: null, or { w, h, at }.
export function like(points) {
  const box = new THREE.Box3().setFromPoints(points); const s = box.getSize(new V());
  const wide = Math.max(s.x, s.z); const tall = s.y / wide;
  if (points.length < 18 || s.y < 0.02 || s.y > 1.6 || Math.min(s.x, s.z) < 0.86 * wide || tall < 0.45 || tall > 1.9) return null;
  const c = box.getCenter(new V()); const r = Array(10).fill(0); const ways = new Set();
  for (const p of points) {
    const off = Math.hypot(p.x - c.x, p.z - c.z); const k = Math.min(9, Math.floor(((p.y - box.min.y) / s.y) * 10));
    r[k] = Math.max(r[k], off); if (off > 0.425 * wide) ways.add(Math.round(Math.atan2(p.x - c.x, p.z - c.z) / (Math.PI / 6)));
  }
  const most = (from, to) => Math.max(...r.slice(from, to)) / (wide / 2);
  return most(0, 2) >= 0.9 && most(4, 7) <= 0.93 && most(8, 10) <= 0.55 && ways.size >= 7 ? { w: wide, h: s.y, at: c } : null;
}

// Cloth hung up that widens to a round foot: a skirt or a sleeve cut like a bell.
export const CLOTH = /^stone-(cloth-|petal-white$)/;
export function flared(points) {
  const box = new THREE.Box3().setFromPoints(points); const tall = box.max.y - box.min.y;
  if (points.length < 18 || tall < 0.15 || tall > 1.6) return null;
  const across = (from, to) => {
    const ring = points.filter((p) => p.y >= box.min.y + from * tall && p.y <= box.min.y + to * tall); let [most, least] = [0, 1e9];
    for (let k = 0; k < 18; k += 1) { const [s, c] = [Math.sin((k * Math.PI) / 18), Math.cos((k * Math.PI) / 18)]; const at = ring.map((p) => p.x * s + p.z * c); const w = Math.max(...at) - Math.min(...at); most = Math.max(most, w); least = Math.min(least, w); }
    return ring.length < 5 ? null : { most, least };
  };
  const [foot, head] = [across(0, 0.2), across(0.75, 1)]; const long = Math.hypot(box.max.x - box.min.x, box.max.z - box.min.z);      // two heaps some metres apart are one mesh, and no skirt
  return foot && long <= 2 * foot.most && head && foot.most >= 0.15 && foot.most >= 1.3 * head.most && foot.least >= 0.5 * foot.most && tall >= 0.7 * foot.most && tall <= 3.5 * foot.most ? { w: foot.most, h: tall, at: box.getCenter(new V()) } : null;
}

// A mesh as its connected pieces, and whole if they are few: a lid and its knob.
function pieces(geometry) {
  if (geometry.userData.pieces) return geometry.userData.pieces;
  const { position } = geometry.attributes; const { index } = geometry;
  const at = Array.from({ length: position.count }, (_, i) => new V().fromBufferAttribute(position, i));
  const up = at.map((_, i) => i); const top = (i) => { let k = i; while (up[k] !== k) { up[k] = up[up[k]]; k = up[k]; } return k; };
  const seen = new Map(); at.forEach((p, i) => { const key = p.toArray().map((v) => Math.round(v * 5000)).join(); if (seen.has(key)) up[top(i)] = top(seen.get(key)); else seen.set(key, i); });
  for (let t = 0; t < index.count; t += 3) for (const k of [1, 2]) up[top(index.getX(t + k))] = top(index.getX(t));
  const by = new Map(); at.forEach((p, i) => { const k = top(i); if (!by.has(k)) by.set(k, []); by.get(k).push(p); });
  geometry.userData.pieces = [...by.values(), ...(by.size > 1 && by.size < 14 ? [at] : [])];
  return geometry.userData.pieces;
}

export async function bells(dir) {
  const found = []; const lights = { day: [], night: [], shell: [] }; let looked = 0;
  for (const file of readdirSync(dir).filter((f) => /-(shell|day|night)\.glb$/.test(f))) {
    const mode = file.match(/-(\w+)\.glb$/)[1]; const bytes = readFileSync(new URL(file, dir));
    const { scene } = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '');
    unstep(scene); scene.updateMatrixWorld(true);
    const parts = new Map(scene.children.filter((o) => o.name.startsWith('part-')).map((o) => [o.name.slice(5), o])); const done = new Map();
    const look = (mesh, matrix, paint, group) => {
      const lit = LIGHT.test(paint); const e = matrix.elements; const long = Math.hypot(e[1], e[5], e[9]);
      pieces(mesh.geometry).forEach((points, n) => {
        if (lit) lights[mode].push(new THREE.Box3().setFromPoints(points).applyMatrix4(matrix));
        const key = [mesh.uuid, n, paint, ...[e[1], e[5], e[9]].map((v) => Math.round((8 * v) / long))].join();      // the same piece at the same tilt is looked at once, and each is asked for its light
        if (done.has(key) && !done.get(key)) return;
        looked += done.has(key) ? 0 : 1; const here = points.map((p) => p.clone().applyMatrix4(matrix)); const it = like(here) ?? (CLOTH.test(paint) ? flared(here) : null); done.set(key, !!it);
        if (it) found.push({ ...it, file, mode, group, paint: paint.replace('stone-', '') });
      });
    };
    for (const o of scene.children) {
      if (/^(part|fig)-|^door-/.test(o.name)) continue;
      if (!o.name.startsWith('lay-')) { o.traverse((m) => { if (m.isMesh) look(m, m.matrixWorld, m.material.name, o.name); }); continue; }
      const mesh = parts.get(o.userData.part); if (mesh.userData.sown === true) continue;
      const { position: p, _x: x, _y: y, _z: z } = o.geometry.attributes;
      for (let i = 0; i < p.count; i += 1) look(mesh, new THREE.Matrix4().set(x.getX(i), y.getX(i), z.getX(i), p.getX(i), x.getY(i), y.getY(i), z.getY(i), p.getY(i), x.getZ(i), y.getZ(i), z.getZ(i), p.getZ(i), 0, 0, 0, 1).multiply(mesh.matrixWorld), o.material.name, o.userData.group);
    }
  }
  for (const f of found) {                                            // a light under it, no further off than five times its breadth, and no further aside than one and a half: a lantern's panes stand round its head
    const { x, y, z } = f.at; const under = new THREE.Box3(new V(x - 1.5 * f.w, y - 5 * f.w - f.h, z - 1.5 * f.w), new V(x + 1.5 * f.w, y, z + 1.5 * f.w));
    f.light = (f.mode === 'shell' ? [...lights.shell, ...lights.day, ...lights.night] : [...lights.shell, ...lights[f.mode]]).some((b) => b.intersectsBox(under));
  }
  return { found, looked };
}
export const known = (r) => { const points = r.points.map((p) => new V(...p)); const it = like(points) ?? flared(points); return !!it && r.of.every((paint) => !allowed([r], { ...it, paint, light: false })); };
export const allowed = (rows, f) => rows.find((r) => !r.never && r.of.includes(f.paint) && f.w >= r.w[0] && f.w <= r.w[1] && f.h >= r.h[0] && f.h <= r.h[1] && (!r.light || f.light));

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const dir = process.argv[2] ? pathToFileURL(resolve(process.argv[2]) + '/') : new URL('../../../public/world/village/', import.meta.url);
  const rows = JSON.parse(readFileSync(new URL('bells.json', import.meta.url)));
  const blind = rows.filter((r) => r.never && !known(r)); if (blind.length) { console.error('FAILED check-bells: it does not know a bell any more: ' + blind.map((r) => r.what).join(', ')); process.exit(1); }
  const { found, looked } = await bells(dir);
  if (!looked) { console.error('check-bells: nothing was looked at'); process.exit(2); }
  const lines = new Map(); let bad = 0;
  for (const f of found) {
    const ok = allowed(rows, f); bad += ok ? 0 : 1; if (ok && !process.env.LIST) continue;
    const line = (ok ? 'ok     ' + ok.what + ': ' : 'FAILED ') + f.paint + ' ' + f.w.toFixed(3) + ' wide ' + f.h.toFixed(3) + ' high, ' + f.file + ' ' + f.group + (f.light ? ', lit' : '');
    if (!lines.has(line)) lines.set(line, { n: 0, at: f.at }); lines.get(line).n += 1;
  }
  for (const [line, { n, at }] of lines) console.log(line + ', ' + n + ' of them, one at ' + at.toArray().map((v) => v.toFixed(2)).join(', '));
  console.log((bad ? 'FAILED' : 'PASSED') + ' check-bells: ' + bad + ' like a bell and not allowed, of ' + looked + ' shapes looked at');
  process.exit(bad ? 1 : 0);
}
