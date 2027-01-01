// Is somebody near the person the town's plain figure is? No browser, a few seconds. Run from anywhere:
//   node world-models/town/near/check-plain.mjs WHO                        WHO as they are sent: public/world/near/WHO.near
//   node world-models/town/near/check-plain.mjs WHO FILE.near SHEETS       as they were just packed; SHEETS: the folder of cloth.png and skin.png
//   node world-models/town/near/check-plain.mjs WHO FIGURE.json            before any cloth falls: by what person.json says they will be. FIGURE.json: figure.mjs's, or the one they are held by, if they have another
// LIKE=ID: the figure of the town they stand in for, if it is not called WHO. step.sh runs it by itself, before the first cloth falls and after the file is packed, and stops there if it fails.
// One line a part: what the plain figure has, what the near one has, how far apart, the limit. It fails (exit 1) on hair against none or of another colour; on a colour of their clothes at the shoulder, breast,
// hip, knee or shin; on bare skin where the other is clothed; on how much of breast, belly and lap each of their cloths covers (of a packed file only); on hands, things held, belts, height, and what is on their feet. Exit 2: nothing could be compared.
// person.json, for what is not made yet:
//   "wears"    {"hair": true (seen on the upper half of their head; not if they are bald or veiled), "shoulder": "#8a4f36", "breast": ..., "hip": ..., "knee": ..., "shin": "skin", "feet": "sandals" (or "shoes", "bare"), "belt": true, "holds": ["L"], "small": ["R"]}      a colour each, or "skin"; small: a thing held that is under SMALL across, a coin: it may be in "holds" too, and is not counted
//   "differs"  {"hair": "why", ...}: a part that is to be another; its line is written, and does not fail. Only the lead writes one.
// The plain one is put together by the site's own figures.js and the near one read by the site's own near.js, so neither can be told here otherwise than a visitor has it.
import { execFileSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { unstep } from '../../../src/world/village/batch.js';
import { DISTRICTS } from '../../../src/world/village/districts/index.js';
import { makeFigure } from '../../../src/world/village/figures.js';
import { CAST } from '../../../src/world/village/plan.js';

const ROOT = new URL('../../../', import.meta.url);
const ZONES = ['shoulder', 'breast', 'hip', 'knee', 'shin'];
// From the accepted ones: each is a little over the furthest that any of them is from their plain figure.
// (31 Dec 2026, smith, porter, schoolmaster, woman with the jar, fair child: colour 20, hair 21, cover 0.18, bare 0.46, hands 44, held 68, height 56, belt 0.17; the reader, who was not: cover 0.79, colour 25, hands 244, held 232)
// share, how much of a band is of another cloth, or bare: the six who were in by then have 0.27 at the breast and 0.51 at the belly (the old man) and 0.16 at the lap (the smith); the muleteer, whose
// wrap lay round his waist where the plain one's goes over the shoulder, 0.37 at the breast.
const LIMIT = { colour: 22, hair: 26, cover: 0.35, bare: 0.5, hands: 50, held: 90, height: 70, belt: 0.5, share: { breast: 0.30, belly: 0.55, lap: 0.20 } };
const TWO = 20;                                                        // as far apart as this two cloths are two: less, and light and wear make as much of one
const SMALL = 0.030;                                                   // metres: a thing held that is no larger, a coin, is about three pixels where the near one takes over, and is not counted
const [who, source, sheets] = process.argv.slice(2);
if (!who) { console.error('check-plain.mjs WHO [FILE.near SHEETS | FIGURE.json]'); process.exit(2); }
const like = process.env.LIKE || who;
const V = THREE.Vector3;

// ---- what both are measured by: triangles in the pose they hold, each with the bone it is on, what it is of (skin, cloth, hide, hair, thing) and its colour, red to blue, 0 to 1 as on a screen ----
const posed = (bones, pose) => {
  const all = []; const euler = new THREE.Euler();
  for (const [name, up, at] of bones) {
    const [x, y, z] = (pose[name] ?? [0, 0, 0]).map((a) => (a * Math.PI) / 180);
    const m = new THREE.Matrix4().makeRotationFromEuler(euler.set(x, y, z, 'ZYX')).setPosition(...at).multiply(new THREE.Matrix4().makeTranslation(-at[0], -at[1], -at[2]));
    all.push(up < 0 ? m : all[up].clone().multiply(m));
  }
  return all;
};
const joints = (bones, pose) => { const all = posed(bones, pose); return Object.fromEntries(bones.map(([name, , at], i) => [name, new V(...at).applyMatrix4(all[i])])); };

async function plainOf(id) {
  const dir = new URL('public/world/village/', ROOT);
  const actor = [...CAST, ...DISTRICTS.flatMap((d) => d.cast)].find((a) => a.id === id);
  if (!actor) return null;
  const name = 'fig-' + actor.day.figure;
  for (const file of readdirSync(dir).filter((f) => f.endsWith('-day.glb'))) {
    const bytes = readFileSync(new URL(file, dir));
    if (!bytes.subarray(20, 20 + bytes.readUInt32LE(12)).includes('"' + name + '"')) continue;
    const { scene } = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '');
    unstep(scene);
    const fig = scene.getObjectByName(name);
    const uniforms = new Proxy({}, { get: () => ({ value: Array.from({ length: 64 }, () => new THREE.Vector4()) }), has: () => true });      // nothing is drawn: the light may be any
    const made = await makeFigure({ THREE, mode: 'day', rig: { color: (c) => new THREE.Color(c) } }, actor, uniforms, fig);
    const { geometry } = made; const { bones, pose } = fig.userData; const turn = posed(bones, pose);
    made.update(0, 0, null, null);                                     // the cloth over a shoulder and an elbow is on bones between two others, which only the figure itself turns
    const own = (i) => new THREE.Matrix4().fromArray(made.turns, i * 16); const chest = bones.findIndex(([n]) => n === 'chest'); const still = turn[chest].clone().multiply(own(chest).invert());
    const names = bones.map(([n]) => n); for (let i = bones.length; i * 16 < made.turns.length; i += 1) { turn.push(still.clone().multiply(own(i))); names.push('upperarm.L'); }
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
    return { tris, joints: joints(bones, pose), bones, pose };
  }
  return null;
}

// near.js keeps how it reads a file to itself: its own words are taken, not written again here
function reader() {
  const text = readFileSync(new URL('src/world/village/near.js', ROOT), 'utf8');
  const take = (name) => { const from = text.indexOf('\nfunction ' + name + '('); const to = text.indexOf('\n}\n', from); if (from < 0 || to < 0) throw new Error('near.js has no ' + name + '() any more: check-plain.mjs reads by it'); return text.slice(from, to + 3); };
  return new Function(['rows', 'walked', 'grown'].map(take).join('') + 'return { rows, walked, grown };')();
}
const picture = (file) => {                                           // small: each of its spots is the mean of some
  const size = 512;
  const raw = execFileSync('ffmpeg', ['-v', 'fatal', '-i', file, '-vf', 'scale=' + size + ':' + size + ':flags=area', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], { maxBuffer: 1e8 });
  return (u, v) => { const i = (Math.min(size - 1, Math.floor(v * size)) * size + Math.min(size - 1, Math.floor(u * size))) * 3; return [raw[i] / 255, raw[i + 1] / 255, raw[i + 2] / 255]; };
};
function nearOf(file, folder) {
  const { rows, walked, grown } = reader();
  let bytes = readFileSync(file); if (bytes[0] === 0x1f) bytes = gunzipSync(bytes);
  const long = bytes.readUInt32LE(0); const doc = JSON.parse(bytes.subarray(4, 4 + long)); const data = new Uint8Array(bytes.subarray(4 + long));
  const sheet = (name) => { const found = (folder ? [folder + '/' + name + '.png'] : [file.replace(/\.near$/, '-' + name + '.avif')]).find((f) => existsSync(f)); if (!found) throw new Error('no picture ' + name + ' beside ' + file); return picture(found); };
  const names = doc.bones.map(([n]) => n); const tris = [];
  for (const m of doc.meshes) {
    const { face, around } = walked(data, m); const n = m.corners; const paint = sheet(m.name);
    const P = grown(data, m.place, n, 3, 2, around, true); const S = grown(data, m.spot, n, 2, 2, around, true);
    const [W, H, K] = [grown(data, m.who, n, 4, 1, around), grown(data, m.much, n, 4, 1, around), grown(data, m.sort, n, 2, 1, around)];
    const spot = Array.from({ length: n }, (_, i) => new V(...[0, 1, 2].map((c) => P[i * 3 + c] * doc.step + doc.start[c])));
    const bone = (i) => { let k = 0; for (let c = 1; c < 4; c += 1) if (H[i * 4 + c] > H[i * 4 + k]) k = c; return names[W[i * 4 + k]]; };
    for (let t = 0; t < face.length; t += 3) {
      const at = [face[t], face[t + 1], face[t + 2]]; const [u, v] = [0, 1].map((c) => at.reduce((q, i) => q + S[i * 2 + c], 0) / 3 / 8191);
      const kind = K[at[0] * 2];
      tris.push({ at: at.map((i) => spot[i]), bone: bone(at[0]), of: ['skin', 'cloth', 'cloth', 'hide', 'thing', 'thing', 'eye'][kind] ?? 'thing', colour: paint(u, v) });
    }
  }
  const { locks } = doc.hair; const ends = rows(data, doc.hair.ends, locks, 9, 2); const sort = rows(data, doc.hair.sort, locks, 2, 1);
  const hair = []; for (let k = 0; k < locks; k += 1) if ((sort[k * 2 + 1] & 7) === 2) for (const q of [0, 3, 6]) hair.push(new V(...[0, 1, 2].map((c) => ends[k * 9 + q + c] * doc.step + doc.start[c])));      // of their head; not brows, lashes, beard, arms
  const dyes = doc.hair.dye ?? [[0.050, 0.034, 0.024], [0.36, 0.30, 0.235], [1.0, 0.93, 0.80]];
  return { tris, hair, dyes, joints: joints(doc.bones, doc.pose), bones: doc.bones, pose: doc.pose };
}

// ---- measuring ----
const hit = (from, way, tris) => {
  let best = null; let far = Infinity; const ray = new THREE.Ray(from, way); const on = new V();
  for (const t of tris) if (ray.intersectTriangle(t.at[0], t.at[1], t.at[2], false, on)) { const d = on.distanceTo(from); if (d < far) [far, best] = [d, t]; }
  return best;
};
const mean = (list) => (list.length ? [0, 1, 2].map((c) => list.reduce((n, t) => n + t[c], 0) / list.length) : null);
const area = (t) => t.at[1].clone().sub(t.at[0]).cross(t.at[2].clone().sub(t.at[0])).length() / 2;
const middle = (list) => { const m = new V(); let n = 0; for (const t of list) { const a = area(t); n += a; for (const p of t.at) m.addScaledVector(p, a / 3); } return n ? m.divideScalar(n) : null; };
const lab = (c) => {
  const [r, g, b] = c.map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)); const f = (v) => (v > 0.008856 ? Math.cbrt(v) : 7.787 * v + 16 / 116);
  const [x, y, z] = [f((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505), f(0.2126 * r + 0.7152 * g + 0.0722 * b), f((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089)];
  return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
};
const apart = (a, b) => Math.hypot(...lab(a).map((v, i) => v - lab(b)[i]));
const hex = (c) => '#' + c.map((v) => Math.round(Math.min(1, Math.max(0, v)) * 255).toString(16).padStart(2, '0')).join('');
const unhex = (s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16) / 255);

const broad = (list) => { const p = list.flatMap((t) => t.at); return Math.max(...['x', 'y', 'z'].map((c) => p.reduce((n, q) => Math.max(n, q[c]), -9) - p.reduce((n, q) => Math.min(n, q[c]), 9))); };

// J: the plain figure's joints for both, so that one place is asked of both
function measured(it, J, size) {
  const out = {}; const mid = (a, b, t = 0.5) => a.clone().lerp(b, t); const both = (n) => mid(J[n + '.L'], J[n + '.R']);
  const body = it.tris.filter((t) => !/^(forearm|hand|head)/.test(t.bone) && t.of !== 'eye');
  const round = (c, high, list) => { const got = []; for (const dy of [-0.03, 0, 0.03]) for (let k = 0; k < 24; k += 1) { const a = (k * Math.PI) / 12; const way = new V(-Math.sin(a), 0, -Math.cos(a)); const from = new V(c.x, high + dy * size, c.z).addScaledVector(way, -0.8 * size); got.push(hit(from, way, list.filter((q) => { const y = q.at.map((p) => p.y); return Math.min(...y) <= from.y && Math.max(...y) >= from.y; }))); } return got; };
  const [sh, hip, knee, ankle] = [both('upperarm'), J.pelvis, both('shin'), both('foot')];
  const trunk = body.filter((t) => !/^upperarm/.test(t.bone));
  const shoulder = []; for (const side of ['L', 'R']) for (const t of [0.45, 0.65, 0.85]) for (const dz of [-0.03, 0, 0.03]) { const p = mid(J.neck, J['upperarm.' + side], t); shoulder.push(hit(new V(p.x, p.y + 0.5 * size, p.z + dz * size), new V(0, -1, 0), body)); }
  const at = { shoulder, breast: round(mid(J.spine, sh, 0.6), mid(J.spine, sh, 0.6).y, trunk), hip: round(hip, hip.y - 0.06 * size, trunk), knee: round(knee, knee.y, trunk), shin: round(mid(ankle, knee, 0.45), mid(ankle, knee, 0.45).y, trunk) };
  for (const z of ZONES) { const there = at[z].filter(Boolean); const worn = there.filter((t) => t.of !== 'skin'); out[z] = { n: there.length, each: at[z].map((t) => (t?.of === 'cloth' ? t.colour : null)), bare: 1 - worn.length / Math.max(1, there.length), colour: mean(worn.filter((t) => t.of === 'cloth').map((t) => t.colour)) ?? mean(worn.map((t) => t.colour)) }; }
  // what of them each kind of cloth covers, skirt or cloak or tunic, asked from all round at three bands of the trunk
  const up = (t) => mid(J.pelvis, sh, t); const low = mid(hip, knee, 0.5);
  out.bands = Object.fromEntries([['breast', up(0.62), up(0.92)], ['belly', up(0.12), up(0.42)], ['lap', low, up(-0.08)]].map(([name, from, to]) => {
    const got = []; for (let h = 0; h < 6; h += 1) { const c = from.clone().lerp(to, (h + 0.5) / 6); const list = trunk.filter((q) => { const y = q.at.map((p) => p.y); return Math.min(...y) <= c.y && Math.max(...y) >= c.y; });
      for (let k = 0; k < 36; k += 1) { const a = (k * Math.PI) / 18; const way = new V(-Math.sin(a), 0, -Math.cos(a)); got.push(hit(c.clone().addScaledVector(way, -0.8 * size), way, list)); } }
    return [name, got.filter(Boolean).map((t) => (t.of === 'cloth' ? t.colour : t.of))];
  }));
  // leather or metal all round the waist
  const waist = [0.02, -0.03, -0.07].map((dy) => round(J.spine, J.spine.y + dy * size, trunk)).map((got) => got.filter((t) => t?.of === 'hide' || t?.of === 'thing').length / got.length);
  out.belt = Math.max(...waist);
  out.hands = Object.fromEntries(['L', 'R'].map((s) => [s, middle(it.tris.filter((t) => t.bone === 'hand.' + s && t.of === 'skin'))]));
  out.holds = Object.fromEntries(['L', 'R'].map((s) => { const own = it.tris.filter((t) => t.bone === 'hand.' + s && !['skin', 'hair', 'cloth'].includes(t.of)); return [s, own.reduce((n, t) => n + area(t), 0) > 0.0006 * size * size && broad(own) > SMALL ? middle(own) : null]; }));
  const feet = it.tris.filter((t) => /^foot/.test(t.bone)); const [skin, all] = [feet.filter((t) => t.of === 'skin'), feet].map((l) => l.reduce((n, t) => n + area(t), 0));
  const leather = all - skin; out.feet = leather < 0.08 * all ? 'bare' : skin > 0.22 * all ? 'sandals' : 'shoes'; out.feetShare = skin / all;
  const own = it.tris.filter((t) => !/^hand/.test(t.bone)).flatMap((t) => t.at.map((p) => p.y)); out.height = middle(it.tris.filter((t) => t.of === 'eye' && t.bone === 'head')).y - own.reduce((a, b) => Math.min(a, b), 9);      // of their eyes over the ground: hair and hats are not height
  // the upper half of the head, asked from all round: hair there or not
  const c = J.head.clone().add(new V(0, 0.11 * size, 0.01 * size)); const head = it.tris.filter((t) => /^head/.test(t.bone)); let [covered, asked] = [0, 0]; const tone = [];
  for (let k = 0; k < 120; k += 1) {
    const y = 0.15 + (0.85 * (k + 0.5)) / 120; const a = k * 2.39996; const r = Math.sqrt(1 - y * y); const way = new V(Math.sin(a) * r, y, Math.cos(a) * r); if (way.z > 0.55 && y < 0.6) continue;      // not their brow
    asked += 1;
    if (it.hair) { if (it.hair.some((p) => { const d = p.clone().sub(c); return d.normalize().dot(way) > 0.985; })) covered += 1; } else { const t = hit(c.clone().addScaledVector(way, 0.5), way.clone().negate(), head); if (t?.of === 'hair') { covered += 1; tone.push(t.colour); } }
  }
  out.cover = covered / asked; out.hair = it.hair ? new THREE.Color(...it.dyes[1]).convertLinearToSRGB().toArray() : mean(tone);
  return out;
}

// ---- and side by side ----
const plain = who.startsWith('proof-') ? null : await plainOf(like);      // the proofs of the tools are nobody of the town
if (!plain) { console.log('NOT COMPARED ' + who + ': nobody in the town is called ' + (who.startsWith('proof-') ? who : like) + ' by day'); process.exit(who.startsWith('proof-') ? 0 : 2); }
const size = plain.bones.find(([n]) => n === 'pelvis')[2][1] / 0.98;
const A = measured(plain, plain.joints, size);
const person = JSON.parse(readFileSync(new URL('people/' + who + '/person.json', import.meta.url)));
const before = source?.endsWith('.json');
let B;
if (!before) {
  const file = source ?? new URL('public/world/near/' + who + '.near', ROOT).pathname;
  if (!existsSync(file)) { console.error('no file ' + file); process.exit(2); }
  B = measured(nearOf(file, sheets), plain.joints, size);
} else {
  const { wears = null, hair = {} } = person; const fig = JSON.parse(readFileSync(source));
  const need = ['hair', ...ZONES, 'feet', 'belt', 'holds'].filter((k) => wears?.[k] === undefined);
  if (need.length) { console.log('FAILED ' + who + ': person.json does not say what they will have: "wears" lacks ' + need.join(', ') + '. Their plain figure has\n  "wears": ' + JSON.stringify({ hair: A.cover > 0.35, ...Object.fromEntries(ZONES.map((z) => [z, A[z].bare > 0.5 ? 'skin' : hex(A[z].colour)])), feet: A.feet, belt: A.belt > 0.5, holds: ['L', 'R'].filter((s) => A.holds[s]) })); process.exit(1); }
  const J = joints(fig.bones, fig.pose); const move = (s) => J['hand.' + s].clone().sub(plain.joints['hand.' + s]);
  B = { ...Object.fromEntries(ZONES.map((z) => [z, { n: 72, bare: wears[z] === 'skin' ? 1 : 0, colour: wears[z] === 'skin' ? null : unhex(wears[z]) }])), feet: wears.feet, belt: wears.belt ? 1 : 0, height: A.height * (person.taller ?? 1), cover: wears.hair ? Math.max(0.9, A.cover) : Math.min(0.1, A.cover), hair: unhex(hair.colour ?? '#a2958a'),
    hands: Object.fromEntries(['L', 'R'].map((s) => [s, A.hands[s].clone().add(move(s))])), holds: Object.fromEntries(['L', 'R'].map((s) => [s, wears.holds.includes(s) && !wears.small?.includes(s) ? (A.holds[s] ?? A.hands[s]).clone().add(move(s)) : null])) };
  if (hair.grey) B.hair = B.hair.map((v) => v + (0.75 - v) * hair.grey);
}
let [failed, lines] = [0, 0];
const line = (part, a, b, off, limit, bad) => {
  const why = person.differs?.[part]; lines += 1; if (bad && !why) failed += 1;
  console.log((bad ? (why ? 'differs ' : 'FAILED  ') : 'ok      ') + part.padEnd(10) + ' plain ' + String(a).padEnd(18) + ' near ' + String(b).padEnd(18) + ' apart ' + String(off).padEnd(8) + ' limit ' + limit + (bad && why ? '   wanted: ' + why : ''));
};
// The two cloths of the plain one by their colours, or one if they are as good as one; and how much of a band is of each, of leather and bare. The near one's are found in the same way, and each is the plain one's that it is most like: theirs may all be a little darker.
function twoOf(colours) {
  if (!colours.length) return [];
  const tone = colours.map(lab); const off = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]));
  let two = [tone.reduce((a, b) => (b[0] < a[0] ? b : a)), tone.reduce((a, b) => (b[0] > a[0] ? b : a))];
  for (let n = 0; n < 12; n += 1) { const sets = [[], []]; for (const t of tone) sets[off(t, two[0]) <= off(t, two[1]) ? 0 : 1].push(t); two = two.map((c, i) => mean(sets[i]) ?? c); }
  return off(...two) < TWO ? [mean(tone)] : two;
}
function asThose(two, those) {
  const off = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]));
  if (two.length < 2 || those.length < 2) return two;
  return off(two[0], those[0]) + off(two[1], those[1]) <= off(two[0], those[1]) + off(two[1], those[0]) ? two : [two[1], two[0]];
}
function shares(list, two) {
  const many = {}; const off = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]));
  for (const q of list) { const kind = typeof q === 'string' ? q : two.length < 2 ? 'cloth' : 'cloth ' + (off(lab(q), two[0]) <= off(lab(q), two[1]) ? 1 : 2); many[kind] = (many[kind] ?? 0) + 1 / list.length; }
  return many;
}
const some = (n) => (n > 0.5 ? 'hair' : n > 0.2 ? 'some hair' : 'none'); const mm = (v) => Math.round(v * 1000) + ' mm'; const place = (p) => (p ? p.toArray().map((v) => v.toFixed(2)).join(' ') : 'nothing');
line('hair', some(A.cover) + ' ' + A.cover.toFixed(2), some(B.cover) + ' ' + B.cover.toFixed(2), Math.abs(A.cover - B.cover).toFixed(2), LIMIT.cover, Math.abs(A.cover - B.cover) > LIMIT.cover);
if (A.cover > 0.2 && B.cover > 0.2) { const d = apart(A.hair, B.hair); line('hair-tone', hex(A.hair), hex(B.hair), d.toFixed(0), LIMIT.hair, d > LIMIT.hair); }
for (const z of ZONES) {
  const [a, b] = [A[z], B[z]]; const say = (q) => (q.bare > 0.5 ? 'skin' : hex(q.colour)) + (q.bare > 0.02 && q.bare < 0.98 ? ' bare ' + q.bare.toFixed(2) : '');
  if (!a.n || !b.n) { console.log('FAILED  ' + z + ': nothing was there to measure'); failed += 1; continue; }
  // spot by spot, and the middle one of them: in a mean, cream over rust and rust over cream are one brown
  const ways = a.each.map((q, i) => { const to = b.each ? b.each[i] : b.colour; return q && to ? apart(q, to) : null; }).filter((q) => q !== null).sort((p, q) => p - q);
  const d = a.bare <= 0.5 && b.bare <= 0.5 && ways.length ? ways[Math.floor(ways.length / 2)] : 0; const bare = Math.abs(a.bare - b.bare);
  line(z, say(a), say(b), d ? d.toFixed(0) : 'bare ' + bare.toFixed(2), d ? LIMIT.colour : LIMIT.bare, d > LIMIT.colour || bare > LIMIT.bare);
}
if (!before) {
  const [two, near_] = [A, B].map((q) => twoOf(Object.values(q.bands).flat().filter((c) => typeof c !== 'string')));
  const theirs = near_.length === two.length ? asThose(near_, two) : two;
  if (process.env.TELL) console.log('cloths', JSON.stringify([two, near_].map((q) => q.map((c) => c.map(Math.round)))));
  for (const band of Object.keys(A.bands)) {
    const [a, b] = [shares(A.bands[band], two), shares(B.bands[band], theirs)]; const say = (q) => Object.entries(q).sort().map(([k, v]) => k.replace('cloth ', 'c') + ' ' + v.toFixed(2)).join(' ');
    const d = [...new Set([...Object.keys(a), ...Object.keys(b)])].reduce((n, k) => n + Math.abs((a[k] ?? 0) - (b[k] ?? 0)) / 2, 0);
    line('of-' + band, say(a), say(b), d.toFixed(2), LIMIT.share[band], d > LIMIT.share[band]);
  }
}
for (const s of ['L', 'R']) {
  const d = A.hands[s] && B.hands[s] ? A.hands[s].distanceTo(B.hands[s]) * 1000 : Infinity; line('hand-' + s, place(A.hands[s]), place(B.hands[s]), Math.round(d) + ' mm', LIMIT.hands + ' mm', d > LIMIT.hands);
  const [a, b] = [A.holds[s], B.holds[s]]; if (!a && !b) continue;
  const e = a && b ? a.distanceTo(b) * 1000 : Infinity; line('holds-' + s, place(a), place(b), a && b ? Math.round(e) + ' mm' : 'one only', LIMIT.held + ' mm', e > LIMIT.held);
}
line('belt', A.belt.toFixed(2), B.belt.toFixed(2), Math.abs(A.belt - B.belt).toFixed(2), LIMIT.belt, Math.abs(A.belt - B.belt) > LIMIT.belt);
line('height', mm(A.height), mm(B.height), mm(Math.abs(A.height - B.height)), LIMIT.height + ' mm', Math.abs(A.height - B.height) * 1000 > LIMIT.height);
line('feet', A.feet + ' ' + A.feetShare?.toFixed(2), B.feet + ' ' + (B.feetShare?.toFixed(2) ?? ''), A.feet === B.feet ? 'same' : 'other', 'the same', A.feet !== B.feet);
console.log((failed ? 'FAILED ' : 'PASSED ') + who + (before ? ', by what person.json says' : '') + ': ' + failed + ' of ' + lines + ' parts are not the plain figure\'s');
process.exit(failed ? 1 : 0);
