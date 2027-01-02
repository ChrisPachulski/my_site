// Whoever of the town has no body of their own (near.js) is drawn from one body at every distance, and with fewer triangles of it only from so far off that nobody can tell: where what the fewer are off it is under a quarter of a dot
// of the very screen it is seen on (one.js, QUARTER and dotAt(), the rule the light bodies go by). The corners stay those of the whole body, each where it is and with its bone and its colour; a step is another list of triangles over them.
// It is made in the page, when the town stands, by Arseny Kapoulkine's meshoptimizer (vendor/, MIT): five milliseconds a step and person. Until then, and whoever it fails for, they are drawn whole.
//
//   stepsOf(M, { position, normal, color, vlPart, vlAux, index })   a figure's attributes, as figures.js makes them: [{ list, off }], the finest first; off: metres at worst off the whole one, as the reducer says
//   stepAt(offs, dot)                                               which of them may be drawn where a dot is so many metres: 0 for the whole one, 1 for the first step ...
import { QUARTER } from './one.js';

export const STEPS = [0.003, 0.006, 0.012];                           // metres. On a picture 1800 dots high they are seen from nowhere beyond 19, 38 and 75 m; on one of 900, half as far
const [LEANS, TINTS] = [0.02, 0.1];                                    // what a whole turn away and a whole colour away weigh, against metres of shape

export const stepAt = (offs, dot) => { let n = 0; while (n < offs.length && offs[n] <= QUARTER * dot) n += 1; return n; };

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
    return { list, off: Math.max(off, most) };
  }).filter(({ list }) => list.length && list.length < whole.length);
}
