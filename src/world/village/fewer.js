// Whoever of the town has no body of their own (near.js) is drawn from one body at every distance, and with fewer triangles of it only from so far off that nobody can tell: where what the fewer are off it is under a sixth of a dot
// of the very screen it is seen on (dotAt() of one.js). The corners stay those of the whole body, each where it is and with its bone and its colour; a step is another list of triangles over them.
// It is made in the page, when the town stands, by Arseny Kapoulkine's meshoptimizer (vendor/, MIT): five milliseconds a step and person. Until then, and whoever it fails for, they are drawn whole.
//
//   stepsOf(M, { position, normal, color, vlPart, vlAux, index })   a figure's attributes, as figures.js makes them: [{ list, off }], the finest first; off: metres at worst off the whole one, as the reducer says
//   stepAt(offs, dot)                                               which of them may be drawn where a dot is so many metres: 0 for the whole one, 1 for the first step ...
export const STEPS = [0.003, 0.006, 0.012];                           // metres. On a picture 1800 dots high they are seen from nowhere beyond 28, 56 and 113 m; on one of 900, half as far
const [LEANS, TINTS] = [0.5, 0.5];                                     // what a whole turn away and a whole colour away weigh, against metres of shape: with a fiftieth and a tenth the legs and aprons were lit otherwise, and that does not get less with the distance

const SHARE = 1 / 6;                                                   // of a dot. At a quarter, the rule of the light bodies, three of eight were told from themselves at 46 and 57 m (world-models/town/near/check-crowd.mjs), and at a sixth none

export const stepAt = (offs, dot) => { let n = 0; while (n < offs.length && offs[n] <= SHARE * dot) n += 1; return n; };

export function stepsOf(M, { position, normal, color, vlPart, vlAux, index }) {
  const many = position.count;
  const P = new Float32Array(many * 3);
  const A = new Float32Array(many * 6);
  for (let i = 0; i < many; i += 1) {
    P.set([position.getX(i), position.getY(i), position.getZ(i)], i * 3);
    A.set([normal.getX(i), normal.getY(i), normal.getZ(i), color.getX(i), color.getY(i), color.getZ(i)], i * 6);
  }
  // What stays as it is: a triangle between two bones, for how it lies changes as they turn; and where two finishes of one part meet on a spot, or the seam between them gapes.
  const kept = new Uint8Array(many);
  const whole = Uint32Array.from(index.array);
  for (let t = 0; t < whole.length; t += 3) {
    const at = [whole[t], whole[t + 1], whole[t + 2]];
    if (at.some((i) => vlPart.getX(i) !== vlPart.getX(at[0]))) for (const i of at) kept[i] = 1;
  }
  const spots = new Map();
  for (let i = 0; i < many; i += 1) {
    const key = [vlPart.getX(i), ...[0, 1, 2].map((c) => Math.round(P[i * 3 + c] * 1e5))].join();      // three pigeons lie in one place, a part each
    const on = spots.get(key);
    if (on === undefined) spots.set(key, i);
    else if (Math.round(vlAux.getZ(on)) !== Math.round(vlAux.getZ(i))) kept[on] = kept[i] = 1;
  }
  const weights = [LEANS, LEANS, LEANS, TINTS, TINTS, TINTS];
  return STEPS.map((most) => {
    const [list, off] = M.simplifyWithAttributes(whole, P, 3, A, 6, weights, kept, 3, most, ['ErrorAbsolute']);
    return { list: inOrder(list, many), off: Math.max(off, most) };
  }).filter(({ list }) => list.length && list.length < whole.length);
}

// The same of a light body (near.js), whose corners hang on up to four bones each and have a place on a sheet. Its triangles may not be judged in the pose it was made in alone: poses are the turns of its bones at the ends of what it does,
// and how far each of them takes a corner counts as its place does, in metres. So does where a corner lies on the sheet, as far as that is on the body.
//   one      a geometry of near-shapes.js: position, normal, nfAt, nfSort, nfWho, nfMuch and, of cloth, nfGive
//   poses    [Float32Array], sixteen numbers a bone, from the pose it was made in (waysOf())
//   steps    metres; the whole one's are finer (FINE), for it is the nearer one. Of these the lean and the openness may be off by as much at every step, LEANT of 1: the light falls otherwise by that, whatever the distance, and a weight that stays the same left a millimetre nothing to take away
const [PLACES, OPENS, MOVES] = [0.5, 0.05, 1];
export const FINE = [0.001, 0.002, 0.004, 0.008];                     // at 1080 lines from 6, 12, 23 and 46 m
const LEANT = 0.02;
export function stepsOfBody(M, { attributes: { position, normal, nfAt, nfSort, nfWho, nfMuch, nfGive }, index }, poses, steps = STEPS) {
  const many = position.count;
  const P = Float32Array.from(position.array);
  const whole = Uint32Array.from(index.array);
  const ratios = [];                                                  // metres on the body to one on the sheet
  for (let t = 0; t < whole.length; t += 3) {
    const [a, b] = [whole[t], whole[t + 1]];
    const on = Math.hypot(nfAt.getX(a) - nfAt.getX(b), nfAt.getY(a) - nfAt.getY(b));
    if (on > 1e-5) ratios.push(Math.hypot(P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]) / on);
  }
  const scale = ratios.sort((p, q) => p - q)[ratios.length >> 1] ?? 1;
  const wide = 6 + 3 * poses.length + (nfGive ? 3 : 0);
  const A = new Float32Array(many * wide);
  const kept = new Uint8Array(many);
  const spots = new Map();
  for (let i = 0; i < many; i += 1) {
    const [x, y, z] = [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]];
    let at = i * wide;
    for (const v of [normal.getX(i), normal.getY(i), normal.getZ(i), nfAt.getX(i) * scale, nfAt.getY(i) * scale, nfSort.getY(i)]) { A[at] = v; at += 1; }
    const much = [0, 1, 2, 3].map((j) => nfMuch.array[i * 4 + j]);
    const all = much[0] + much[1] + much[2] + much[3];
    for (const pose of poses) for (let c = 0; c < 3; c += 1) {
      let to = 0;
      for (let j = 0; j < 4; j += 1) if (much[j]) { const e = nfWho.array[i * 4 + j] * 16 + c; to += much[j] * (pose[e] * x + pose[e + 4] * y + pose[e + 8] * z + pose[e + 12]); }
      A[at] = to / all - P[i * 3 + c];
      at += 1;
    }
    if (nfGive) for (const v of [nfGive.getX(i), nfGive.getY(i), nfGive.getZ(i)]) { A[at] = v; at += 1; }
    const key = [x, y, z].map((v) => Math.round(v * 1e5)).join();      // where two finishes meet on a spot both stay, as above
    const on = spots.get(key);
    if (on === undefined) spots.set(key, i);
    else if (nfSort.getX(on) !== nfSort.getX(i)) kept[on] = kept[i] = 1;
  }
  return steps.map((most) => {
    const [leans, opens] = steps === FINE ? [most / LEANT, most / LEANT / 2] : [LEANS, OPENS];
    const weights = [leans, leans, leans, PLACES, PLACES, opens, ...new Array(wide - 6).fill(MOVES)];
    const [list, off] = M.simplifyWithAttributes(whole, P, 3, A, wide, weights, kept, 3, most, ['ErrorAbsolute']);
    return { list: inOrder(list, many), off: Math.max(off, most) };
  }).filter(({ list }) => list.length && list.length < whole.length);
}

// The ends of what somebody does, as turns of their bones from the pose they were made in, sixteen numbers a bone: the arm risen, and the head turned to either side as far as it goes after a visitor. In plain numbers, for the worker has no more of three than it needs.
//   doc: { bones: [[name, which it hangs on, [x, y, z]]], pose: { name: [degrees about x, y, z] }, act }; room: for so many bones
const RAD = Math.PI / 180;
const times = (a, b) => { const out = new Array(16); for (let c = 0; c < 4; c += 1) for (let r = 0; r < 4; r += 1) out[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return out; };
const undone = (m) => { const [x, y, z] = [m[12], m[13], m[14]]; return [m[0], m[4], m[8], 0, m[1], m[5], m[9], 0, m[2], m[6], m[10], 0, -(m[0] * x + m[1] * y + m[2] * z), -(m[4] * x + m[5] * y + m[6] * z), -(m[8] * x + m[9] * y + m[10] * z), 1]; };      // turned and moved, and no more
function stood(bones, pose) {
  const all = [];
  for (const [name, up, [px, py, pz]] of bones) {
    const [x, y, z] = (pose[name] ?? [0, 0, 0]).map((v) => v * RAD);
    const [a, b, c, d, e, f] = [Math.cos(x), Math.sin(x), Math.cos(y), Math.sin(y), Math.cos(z), Math.sin(z)];
    const m = [c * e, c * f, -d, 0, b * d * e - a * f, b * d * f + a * e, b * c, 0, a * d * e + b * f, a * d * f - b * e, a * c, 0, 0, 0, 0, 1];      // three's 'ZYX'
    for (let k = 0; k < 3; k += 1) m[12 + k] = [px, py, pz][k] - (m[k] * px + m[4 + k] * py + m[8 + k] * pz);
    all.push(up < 0 ? m : times(all[up], m));
  }
  return all;
}
export function waysOf({ bones, pose, act }, room) {
  const back = stood(bones, pose).map(undone);
  const [bow, aside, tilt] = pose.head ?? [0, 0, 0];
  return [{ ...pose, ...act }, ...[-66, 66].map((more) => ({ ...pose, head: [bow, aside + more, tilt] }))].map((one) => {
    const out = new Float32Array(room * 16);
    for (let i = 0; i < room; i += 1) for (let k = 0; k < 4; k += 1) out[i * 16 + k * 5] = 1;
    stood(bones, one).forEach((m, i) => out.set(times(m, back[i]), i * 16));
    return out;
  });
}

// The same triangles one after another as they share corners, for a card keeps the last it worked out (SIZE of them) and works out every other anew: 17 in a hundred fewer than as the reducer leaves them.
// Sander, Nehab and Barczak, Fast Triangle Reordering for Vertex Locality and Reduced Overdraw, 2007.
const SIZE = 20;
export function inOrder(list, many) {
  const live = new Uint32Array(many);                                 // how many triangles of a corner are still to come
  for (const v of list) live[v] += 1;
  const from = new Uint32Array(many + 1);
  for (let v = 0; v < many; v += 1) from[v + 1] = from[v] + live[v];
  const at = from.slice();
  const of = new Uint32Array(list.length);
  for (let i = 0; i < list.length; i += 1) { of[at[list[i]]] = Math.floor(i / 3); at[list[i]] += 1; }
  const done = new Uint8Array(list.length / 3);
  const when = new Uint32Array(many);
  const out = new Uint32Array(list.length);
  const back = [];                                                    // corners met, to go on from where the way ends
  let [n, now, next] = [0, SIZE + 1, 0];
  for (let fan = list[0]; fan >= 0;) {
    const beside = [];
    for (let k = from[fan]; k < from[fan + 1]; k += 1) {
      const t = of[k];
      if (done[t]) continue;
      done[t] = 1;
      for (let c = 0; c < 3; c += 1) {
        const v = list[t * 3 + c];
        out[n] = v;
        n += 1;
        back.push(v);
        beside.push(v);
        live[v] -= 1;
        if (now - when[v] > SIZE) { when[v] = now; now += 1; }
      }
    }
    fan = -1;
    let best = -1;
    for (const v of beside) {
      if (!live[v]) continue;
      const old = now - when[v] + 2 * live[v] <= SIZE ? now - when[v] : 0;      // the one that leaves soonest, if its triangles still find it there
      if (old > best) [best, fan] = [old, v];
    }
    while (fan < 0 && back.length) { const v = back.pop(); if (live[v]) fan = v; }
    while (fan < 0 && next < many) { if (live[next]) fan = next; next += 1; }
  }
  return out;
}
