// Has a plain figure of the town torn clothes? No browser, two minutes. To be run after every build of the figures, before it is committed:
//   node world-models/town/near/check-torn.mjs [ROOT]              ROOT: the worktree whose town is asked (public/world/village and the plan); else this one
//   node world-models/town/near/check-torn.mjs ROOT --accept       writes torn.json: only of a town somebody has looked at and taken
// ONLY=teller,player-b: these alone. MODE=day or night: that register alone. LOOK=folder: of each the side that is worst against before, slits in purple, openings at a hem or neck in green.
// A skirt pulled open by a lent body's other feet passed every check there was: no size, colour or hand was wrong. Here each figure is drawn from twelve sides at two distances from a standing eye, and two things are measured, in square
// millimetres from each side: "slit", from the waist down the inside of cloth, or skin of trunk or leg, that has cloth all round it; and "open", the same where it is not closed in, at a hem, a sleeve, a neck. Everybody has some of both;
// so each side is asked against the same side in torn.json, the accepted town's numbers, and more than MORE worse from any is refused (exit 1). Who is not in it yet may have no more of a slit than the worst accepted. Exit 2: nothing was measured.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import * as THREE from 'three';
import { plainOf } from './check-figure.mjs';

const args = process.argv.slice(2); const accept = args.includes('--accept'); const given = args.find((a) => !a.startsWith('--'));
const ROOT = given ? pathToFileURL(resolve(given) + '/') : new URL('../../../', import.meta.url);
const KEPT = new URL('torn.json', import.meta.url);
const MORE = { slit: 300, open: 2500 };                                // square millimetres. The same town by another Blender: 14 and 113; a foot moved, and good to look at: 196; the two skirts that tore on 1 Jan 2027: 1255 and 2115
const ROUND = 0.9;                                                     // so much of an opening's edge is cloth: it is closed in
const [DOTS, WIDE, SIDES, EYE, OFF] = [500, 1.5, 12, 1.6, [1.2, 2.2]];      // of a picture, and metres across it: three millimetres a dot
const V = THREE.Vector3;
const { CAST } = await import(new URL('src/world/village/plan.js', ROOT).href);
const { DISTRICTS } = await import(new URL('src/world/village/districts/index.js', ROOT).href);
const cast = [...CAST, ...DISTRICTS.flatMap((d) => d.cast)];

function drawn(tris, eye, to) {
  const near = new Float64Array(DOTS * DOTS); const which = new Int32Array(DOTS * DOTS).fill(-1);
  const ahead = to.clone().sub(eye); const off = ahead.length(); ahead.divideScalar(off); const right = new V().crossVectors(ahead, new V(0, 1, 0)).normalize(); const up = new V().crossVectors(right, ahead); const k = (DOTS / WIDE) * off;
  const q = new V();
  tris.forEach((t, n) => {
    const [a, b, c] = t.at.map((p) => { const f = q.copy(p).sub(eye).dot(ahead); return [DOTS / 2 + (q.dot(right) * k) / f, DOTS / 2 - (q.dot(up) * k) / f, 1 / f]; });
    const d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (Math.abs(d) < 1e-9) return;
    for (let y = Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1]))); y <= Math.min(DOTS - 1, Math.max(a[1], b[1], c[1])); y += 1) for (let x = Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0]))); x <= Math.min(DOTS - 1, Math.max(a[0], b[0], c[0])); x += 1) {
      const u = ((b[0] - x) * (c[1] - y) - (c[0] - x) * (b[1] - y)) / d; const v = ((c[0] - x) * (a[1] - y) - (a[0] - x) * (c[1] - y)) / d; const w = 1 - u - v; if (u < 0 || v < 0 || w < 0) continue;
      const z = u * a[2] + v * b[2] + w * c[2]; const i = y * DOTS + x; if (z > near[i]) { near[i] = z; which[i] = n; }
    }
  });
  return { which, size: (i) => (((1 / near[i]) * WIDE) / DOTS / off * 1000) ** 2 };
}
const faces = (t) => (t.faces ??= t.at[1].clone().sub(t.at[0]).cross(t.at[2].clone().sub(t.at[0])));

const from = (n) => OFF[Math.floor(n / SIDES)] + ' m, ' + (360 / SIDES) * (n % SIDES) + ' degrees';
function measured(tris, mid, old) {
  const all = { slit: [], open: [] }; let picture = null; let most_ = -1;
  for (const off of OFF) for (let side = 0; side < SIDES; side += 1) {
    const w = (2 * Math.PI * side) / SIDES; const eye = new V(mid.x + off * Math.sin(w), EYE, mid.z + off * Math.cos(w)); const { which, size } = drawn(tris, eye, mid);
    const e = new V(); const what = new Uint8Array(which.length);      // 1: whole cloth or a belt; openings: 2 from the waist down, 3 at the breast, neck or sleeve, 4 a bare shin, which is one only where cloth is all round it
    for (let i = 0; i < which.length; i += 1) {
      const t = tris[which[i]]; if (!t) continue; const back = e.copy(eye).sub(t.at[0]).dot(faces(t)) < 0;
      const low = /^(pelvis|spine|thigh|shin)/.test(t.bone);
      if (t.of === 'hide') what[i] = /^(shin|foot)/.test(t.bone) ? 0 : 1; else if (t.of === 'cloth') what[i] = !back ? 1 : low ? 2 : 3;      // a sandal closes nothing in: above it is the hem
      else if (t.of === 'skin') what[i] = /^shin/.test(t.bone) ? 4 : low ? 2 : t.bone === 'chest' ? 3 : 0;
    }
    const met = new Uint8Array(which.length); const slits = []; let [slit, open] = [0, 0];
    for (let s = 0; s < which.length; s += 1) {
      const kind = what[s]; if (kind < 2 || met[s]) continue; const spot = [s]; met[s] = 1; let [sum, edge, cloth] = [0, 0, 0];
      for (let n = 0; n < spot.length; n += 1) { const i = spot[n]; sum += size(i); for (const j of [i - 1, i + 1, i - DOTS, i + DOTS]) { if (what[j] !== kind) { edge += 1; cloth += what[j] === 1 ? 1 : 0; } else if (!met[j]) { met[j] = 1; spot.push(j); } } }
      if (kind !== 3 && cloth > ROUND * edge) { slit += sum; slits.push(...spot); } else if (kind !== 4) open += sum;
    }
    all.slit.push(Math.round(slit)); all.open.push(Math.round(open)); const more = slit - (old?.slit[all.slit.length - 1] ?? 0);
    if (process.env.LOOK && more > most_) {
      most_ = more;
      const dots = Buffer.alloc(which.length * 3, 220); which.forEach((n, i) => { const t = tris[n]; if (t) dots.set(t.colour.map((c) => Math.round(255 * c * (0.4 + 0.6 * Math.abs(e.copy(eye).sub(t.at[0]).normalize().dot(faces(t).clone().normalize()))))), i * 3); if (what[i] === 2 || what[i] === 3) dots.set([0, 200, 0], i * 3); });
      for (const i of slits) dots.set([255, 0, 255], i * 3); picture = dots;
    }
  }
  return { ...all, picture };
}

const only = process.env.ONLY?.split(','); const was = existsSync(KEPT) ? JSON.parse(readFileSync(KEPT)) : {}; const now = {}; let failed = 0; let asked = 0; const who = [];      // who failed, to be named in the last line, which is all that a log is read by
const top = (list) => Math.max(0, ...list); const most = top(Object.values(was).map((w) => top(w.slit)));
for (const mode of process.env.MODE ? [process.env.MODE] : ['day', 'night']) for (const actor of cast) {
  const figure = actor[mode]?.figure; if (!figure || !['roman', 'folk'].includes(actor[mode].kind) || now[figure] || (only && !only.includes(actor.id) && !only.includes(figure))) continue;
  const it = await plainOf(actor.id, { dir: new URL('public/world/village/', ROOT), cast, mode }); if (!it) { console.log('FAILED ' + figure.padEnd(16) + 'is in no file'); failed += 1; who.push(figure); continue; }
  const J = it.joints; if (!J.pelvis || !J.chest) { console.log('       ' + figure.padEnd(16) + 'is no person'); continue; }
  const knee = J['shin.L'] ? J['shin.L'].clone().lerp(J['shin.R'], 0.5) : J.pelvis.clone().setY(J.pelvis.y * 0.5); const old = was[figure]; const found = measured(it.tris, J.pelvis.clone().lerp(knee, 0.35), old); asked += 1;
  now[figure] = { slit: found.slit, open: found.open }; const said = [];
  const over = ['slit', 'open'].filter((k) => {                        // from each side against the same side: the worst side of all is often one where one looks in under a cloak, and hid a slit in a lap seen from another
    if (!old) { said.push(k + ' ' + top(found[k]) + ', not there before'); return k === 'slit' && top(found.slit) > most; }
    const more = found[k].map((v, n) => v - old[k][n]); const n = more.indexOf(Math.max(...more)); said.push(k + ' ' + (more[n] < 0 ? '' : '+') + more[n] + ' mm2' + (more[n] > MORE[k] ? ' (' + old[k][n] + ' before, limit +' + MORE[k] + ') from ' + from(n) : '')); return more[n] > MORE[k];
  });
  if (!accept && over.length) { failed += 1; who.push(figure); }
  console.log((over.length && !accept ? 'FAILED ' : 'ok     ') + figure.padEnd(16) + said.join('   '));
  if (process.env.LOOK) { mkdirSync(process.env.LOOK, { recursive: true }); writeFileSync(process.env.LOOK + '/' + figure + '.ppm', Buffer.concat([Buffer.from('P6 ' + DOTS + ' ' + DOTS + ' 255\n'), found.picture])); }
}
if (!asked) { console.error('check-torn: nobody was measured'); process.exit(2); }
if (accept) { writeFileSync(KEPT, '{\n' + Object.entries({ ...was, ...now }).map(([n, v]) => ' ' + JSON.stringify(n) + ': ' + JSON.stringify(v)).join(',\n') + '\n}\n'); console.log(asked + ' figures written down as accepted'); process.exit(0); }
console.log((failed ? 'FAILED' : 'PASSED') + ' check-torn: ' + failed + ' of ' + asked + ' figures are torn worse than the accepted ones' + (who.length ? ': ' + who.join(', ') : ''));
process.exit(failed ? 1 : 0);
