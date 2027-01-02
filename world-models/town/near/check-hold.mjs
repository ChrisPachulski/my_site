// Is every hand that holds something on it, all through what it does? node world-models/town/near/check-hold.mjs [ROOT]      ROOT: another checkout of the site, or a scratch copy of its built files, src/ and plan
//   ONLY=apprentice,smith   these alone, by the plan's id        MODE=day    that register alone        ALL=1    everybody named is listed, not only who fails
//   FIND=1   who is named nowhere and has a hand on something at either end: for whoever adds to the list
// The town's built files, without a browser: each of the plan's people as the site puts them together (check-figure.mjs), their bones taken from the pose to the other end of what they do as figures.js does it,
// each angle by itself, and back. Who holds what is named in holds.json:
//   { id: [{ of: 'day' | 'night' or neither, hand: 'L' | 'R', thing: a word of its name, how: 'round' | 'on', own: 'hand.R' if it is carried by that bone of theirs, long: [least, most] metres from end to end of it, most: millimetres if it is not MOST, and then allowed: the reason, why }] }
// round: a closed fist about a pole, a staff, a roll: how far the middle of the fist is from the middle of the pole, for a fist that hangs under it touches it too, and holds nothing. on: how far the nearest of the hand is from the thing.
// "here" is the worst of it; "page" the same with the breath and the sway that the page gives everybody besides: for that there is no limit, it is only said.
// A plain figure's hand is asked. Whoever is drawn near has another, turned and raised by "hands" in person.json: look at it at both ends.
// The files leave out the faces nobody sees, so a few millimetres of "on" prove little: look at a picture too (LOOK=folder ONLY=... check-inside.mjs). It becomes a unit test in the commit that carries the town built with the boy's and
// the laundress's new arms; before that it fails, by what the files still have. Exit 1: somebody lets go; 2: nobody was asked.
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import * as THREE from 'three';
import { ConvexHull } from 'three/examples/jsm/math/ConvexHull.js';
import { plainOf, posed } from './check-figure.mjs';
import { pieces, things } from './check-inside.mjs';

const V = THREE.Vector3;
const M4 = THREE.Matrix4;
export const MOST = 5;                                                // millimetres
const [STEPS, NEAR, SMALL] = [20, 0.16, 0.45];                        // looks between the two ends; metres about a hand in which a thing is asked; from corner to corner: what is smaller than this, a cup, a loaf, is taken as a round whole
const GRIP = [0.034, -0.088, 0.004];                                  // the middle of a closed hand off its wrist, for one of 1.72 m, as people.py has it
const KEPT = new URL('holds.json', import.meta.url);

// How far p is from a thing's nearest face, and whether it is inside (the solid angle of all its faces seen from there).
const [a_, b_, c_, q_] = Array.from({ length: 4 }, () => new V());
const face = new THREE.Triangle();
function from(p, at) {
  let best = 1e9; let angle = 0;
  for (let n = 0; n < at.length; n += 9) {
    a_.set(at[n], at[n + 1], at[n + 2]); b_.set(at[n + 3], at[n + 4], at[n + 5]); c_.set(at[n + 6], at[n + 7], at[n + 8]);
    best = Math.min(best, face.set(a_, b_, c_).closestPointToPoint(p, q_).distanceToSquared(p));
    a_.sub(p); b_.sub(p); c_.sub(p); const [x, y, z] = [a_.length(), b_.length(), c_.length()];
    angle += 2 * Math.atan2(a_.dot(q_.crossVectors(b_, c_)), x * y * z + a_.dot(b_) * z + b_.dot(c_) * x + c_.dot(a_) * y);
  }
  return { far: Math.sqrt(best), inside: Math.abs(angle) > 2 * Math.PI };
}
const whole = (at) => { const box = new THREE.Box3().setFromArray(at); if (box.getSize(new V()).length() > SMALL) return null; const points = []; for (let n = 0; n < at.length; n += 3) points.push(new V(at[n], at[n + 1], at[n + 2])); try { return new ConvexHull().setFromPoints(points); } catch { return null; } };
// The line down the middle of something long: of what of it is near the hand, the way that spreads most.
function middleOf(at, p) {
  let all = []; const [u, v, w_] = [new V(), new V(), new V()];
  for (let n = 0; n < at.length; n += 9) {
    u.set(at[n], at[n + 1], at[n + 2]); v.set(at[n + 3], at[n + 4], at[n + 5]); w_.set(at[n + 6], at[n + 7], at[n + 8]); const big = a_.subVectors(v, u).cross(b_.subVectors(w_, u)).length();
    const k = Math.max(1, Math.min(40, Math.ceil(Math.max(u.distanceTo(v), v.distanceTo(w_), w_.distanceTo(u)) / 0.03)));
    for (let i = 0; i < k; i += 1) for (let j = 0; i + j < k; j += 1) { const [r, s] = [(i + 1 / 3) / k, (j + 1 / 3) / k]; all.push([new V().addScaledVector(u, 1 - r - s).addScaledVector(v, r).addScaledVector(w_, s), big / (k * (k + 1) / 2)]); }
  }
  const close = all.filter(([c]) => c.distanceTo(p) < 0.14); if (close.length > 11) all = close;
  const sum = all.reduce((s, [, w]) => s + w, 0); const mid = new V(); for (const [c, w] of all) mid.addScaledVector(c, w / sum);
  let way = new V(0.3, 1, 0.2).normalize(); for (let i = 0; i < 60; i += 1) { const next = new V(); for (const [c, w] of all) { a_.subVectors(c, mid); next.addScaledVector(a_, a_.dot(way) * w); } way = next.normalize(); }
  const t = a_.subVectors(p, mid).dot(way); return p.distanceTo(mid.clone().addScaledVector(way, t)) * 1000;
}
const out_ = (p, thing) => { const { far, inside } = from(p, thing); return inside ? 0 : far * 1000; };

const beyond = (hull, p) => { let d = 0; for (const f of hull.faces) d = Math.max(d, f.distanceToPoint(p)); return d * 1000; };
const longOf = (t) => Math.max(...t.box.getSize(new V()).toArray());

// Somebody's own things, by the bone that carries them and by what hangs together, in their place at rest.
function carried(it) {
  const by = new Map();
  it.tris.forEach((t, k) => { if (t.of === 'skin' || t.of === 'eye') return; if (!by.has(t.bone)) by.set(t.bone, []); const l = by.get(t.bone); for (const c of [0, 1, 2]) { const i = it.corners[k * 3 + c]; l.push(it.own.getX(i), it.own.getY(i), it.own.getZ(i)); } });
  return [...by].flatMap(([bone, at]) => pieces(at).map((one) => ({ name: 'their own', bone, at: Float64Array.from(one), box: new THREE.Box3().setFromArray(one) })));
}
const turnedBy = (at, m) => { const out = new Float64Array(at.length); for (let n = 0; n < at.length; n += 3) { q_.set(at[n], at[n + 1], at[n + 2]).applyMatrix4(m); out[n] = q_.x; out[n + 1] = q_.y; out[n + 2] = q_.z; } return out; };

export async function holding({ root = new URL('../../../', import.meta.url), modes = ['day', 'night'], only = null, kept = {}, find = false, say = () => {} } = {}) {
  const plan = await import(new URL('src/world/village/plan.js', root).href);
  const { DISTRICTS } = await import(new URL('src/world/village/districts/index.js', root).href);
  const cast = [...plan.CAST, ...DISTRICTS.flatMap((d) => d.cast)]; const dir = new URL('public/world/village/', root); const out = [];
  out.asked = 0; out.people = 0;
  for (const mode of modes) {
    const people = [];
    for (const actor of cast) {
      if (!actor[mode] || actor[mode].kind === 'nobody' || actor.pose === 'flock' || (only && !only.includes(actor.id))) continue;
      const named = (kept[actor.id] ?? []).filter((h) => !h.of || h.of === mode);
      if (!named.length && !find) continue;
      const it = await plainOf(actor.id, { dir, cast, mode });
      if (!it) { out.push({ id: actor.id, mode, missing: true }); continue; }
      const names = it.bones.map(([n]) => n); const { made } = it; const { mesh } = made;
      if (!names.includes('hand.L')) continue;
      const size = it.bones.find(([n]) => n === 'head')[2][1] / 1.53; const act = made.act ?? it.act ?? {};
      made.update(0, 0, null, null); mesh.updateMatrixWorld(true);
      const root_ = mesh.matrixWorld.clone().multiply(new M4().fromArray(made.turns, 0)).multiply(posed(it.bones, it.pose)[0].invert());
      const ends = Array.from({ length: STEPS + 1 }, (_, i) => { const k = i / STEPS; const pose = { ...it.pose }; for (const [n, to] of Object.entries(act)) pose[n] = [0, 1, 2].map((c) => (it.pose[n]?.[c] ?? 0) + ((to[c] ?? 0) - (it.pose[n]?.[c] ?? 0)) * k); return posed(it.bones, pose).map((m) => m.premultiply(root_)); });
      const page = []; if (!actor.path) for (let t = 0.1; t < 12; t += 0.1) { made.update(t, 0.1, null); mesh.updateMatrixWorld(true); page.push(names.map((_, i) => new M4().fromArray(made.turns, i * 16).premultiply(mesh.matrixWorld))); }
      const hands = Object.fromEntries(['L', 'R'].map((g) => {
        const i = names.indexOf('hand.' + g); const sg = g === 'L' ? -1 : 1; const j = it.bones[i][2];
        // the hand itself; a beast's fur is not told from what it holds, so there it is every piece no longer than a hand
        const all = []; const fur = []; it.corners.forEach((c, n) => { if (it.part(c) !== i) return; fur.push(it.own.getX(c), it.own.getY(c), it.own.getZ(c)); if (it.tris[Math.floor(n / 3)].of === 'skin') all.push(it.own.getX(c), it.own.getY(c), it.own.getZ(c)); });
        const hand = all.length > 90 ? all : pieces(fur).filter((one) => longOf({ box: new THREE.Box3().setFromArray(one) }) < 0.21 * size).flat();
        const skin = new Map(); for (let n = 0; n < hand.length; n += 3) skin.set([0, 1, 2].map((k) => Math.round(hand[n + k] * 400)).join(), new V(hand[n], hand[n + 1], hand[n + 2]));
        return [g, { i, middle: new V(j[0] + sg * GRIP[0] * size, j[1] + GRIP[1] * size, j[2] + GRIP[2] * size), skin: [...skin.values()] }];
      }));
      people.push({ actor, named, names, ends, page, hands, mine: carried(it) });
    }
    out.people += people.length;
    const spots = people.flatMap((p) => Object.values(p.hands).flatMap((h) => p.ends.map((e) => new THREE.Box3().setFromCenterAndSize(h.middle.clone().applyMatrix4(e[h.i]), new V(NEAR, NEAR, NEAR).multiplyScalar(2)))));
    const town = (await things(dir, mode, (b) => spots.some((c) => c.intersectsBox(b)))).map((t) => ({ name: t.name, what: t.group, at: t.at, box: new THREE.Box3().setFromArray(t.at) }));
    say(mode + ': ' + people.length + ' people, ' + town.length + ' things of the town about their hands');
    for (const p of people) {
      const gap = (h, how, thing, turns) => {
        const m = turns[h.i]; const bone = thing.bone && turns[p.names.indexOf(thing.bone)];
        const to = bone ? bone.clone().invert().multiply(m) : m;             // a thing of their own stays, and the hand comes to it
        if (how === 'round') return middleOf(thing.at, h.middle.clone().applyMatrix4(to));
        // the files are without the faces nobody sees, and where a palm lies on a loaf neither has any: so the closest round shapes about the hand and about a small thing are asked too
        if (thing.round === undefined) thing.round = whole(thing.at);
        h.round ??= new ConvexHull().setFromPoints(h.skin); const back = to.clone().invert(); let best = 1e9;
        for (const s of h.skin) { const q = s.clone().applyMatrix4(to); best = Math.min(best, thing.round ? beyond(thing.round, q) : 1e9, out_(q, thing.at)); if (!best) return 0; }
        for (let n = 0; n < thing.at.length; n += 3) best = Math.min(best, beyond(h.round, new V(thing.at[n], thing.at[n + 1], thing.at[n + 2]).applyMatrix4(back))); return best;
      };
      const ask = (w, thing) => { const h = p.hands[w.hand]; const all = p.ends.map((e) => gap(h, w.how, thing, e)); return { all, worst: Math.max(...all), when: all.indexOf(Math.max(...all)) / STEPS }; };
      const about = (g) => { const h = p.hands[g]; const spot = new THREE.Box3(); for (const e of p.ends) spot.expandByPoint(h.middle.clone().applyMatrix4(e[h.i])); spot.expandByScalar(NEAR); return [...town.filter((t) => t.box.intersectsBox(spot)), ...p.mine.filter((t) => t.bone !== 'hand.' + g)]; };
      for (const w of p.named) {
        out.asked += 1;
        // of several things so called, that which the hand is best on
        const found = (w.own ? p.mine : about(w.hand)).filter((t) => (w.own ? t.bone === w.own : !t.bone && (t.name + ' ' + t.what).includes(w.thing)) && (!w.long || (longOf(t) >= w.long[0] && longOf(t) <= w.long[1]))).map((t) => ({ t, ...ask(w, t) })).sort((x, y) => x.worst - y.worst)[0];
        if (!found) { out.push({ id: p.actor.id, mode, ...w, mm: Infinity }); continue; }
        out.push({ id: p.actor.id, mode, ...w, size: longOf(found.t), what: found.t.name, mm: found.worst, when: found.when, first: found.all[0], page: p.page.length ? Math.max(...p.page.map((e) => gap(p.hands[w.hand], w.how, found.t, e))) : null });
      }
      if (find) for (const g of ['L', 'R']) for (const t of about(g)) for (const how of ['round', 'on']) {
        if (p.named.some((w) => w.hand === g)) continue;
        const two = [p.ends[0], p.ends[STEPS]].map((e) => gap(p.hands[g], how, t, e));
        if (Math.min(...two) <= MOST) out.push({ id: p.actor.id, mode, hand: g, how, thing: t.name, own: t.bone, what: t.what, find: two });
      }
    }
  }
  return out;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const given = process.argv[2]; const mm = (n) => (n === Infinity ? 'not there' : n.toFixed(1) + ' mm');
  const found = await holding({ root: given ? pathToFileURL(resolve(given) + '/') : undefined, modes: process.env.MODE ? [process.env.MODE] : undefined, only: process.env.ONLY?.split(',') ?? null, kept: existsSync(KEPT) ? JSON.parse(readFileSync(KEPT)) : {}, find: !!process.env.FIND, say: (s) => console.error(s) });
  for (const h of found.filter((q) => q.find)) console.log('not named  ' + h.id + ' ' + h.mode + ' ' + h.hand + ' ' + h.how + ' ' + (h.own ? 'their own on ' + h.own : h.thing + ' (' + h.what + ')') + ': ' + h.find.map(mm).join(' and ') + ' at the two ends');
  const asked = found.filter((h) => !h.find); const bad = asked.filter((h) => h.missing || h.mm > (h.most ?? MOST)).sort((x, y) => (y.mm ?? 1e9) - (x.mm ?? 1e9));
  for (const h of asked.filter((q) => q.allowed && !bad.includes(q))) if (!process.env.ALL) console.log('allowed ' + h.id + ' ' + h.mode + ' ' + h.hand + ' ' + h.thing + ': ' + mm(h.mm) + ', ' + h.allowed);
  for (const h of process.env.ALL ? asked : bad) console.log((bad.includes(h) ? 'FAILED ' : 'ok     ') + h.id + ' ' + h.mode + (h.missing ? ' is in no file' : ' ' + h.hand + ' ' + h.how + ' ' + h.thing + (h.what ? ' [' + h.what + ', ' + h.size.toFixed(2) + ' m]' : '') + ': here ' + mm(h.mm) + (h.when === undefined ? '' : ' at ' + h.when.toFixed(2) + ' of the way, ' + mm(h.first) + ' as they stand') + (h.page == null ? '' : ', page ' + mm(h.page)) + ' (' + h.why + ')'));
  if (!found.asked && !process.env.FIND) { console.error('check-hold: nobody was asked'); process.exit(2); }
  console.log((bad.length ? 'FAILED' : 'PASSED') + ' check-hold: ' + bad.length + ' of ' + found.asked + ' hands are not on what they hold, ' + found.people + ' people');
  process.exit(bad.length ? 1 : 0);
}
