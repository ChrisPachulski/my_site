// How much of a grass card its blades take. The card is a sheet, and finish.js (CUTOUT, FINISH.blade) works four sheaves out in every spot of it before it knows that nothing is
// there: six in ten are air, and three sheets stand to a tuft. So the sheet is cut to its blades as the town is built (bundle.js): the same picture, for half the spots.
//
//   SEEDS                  so many tufts there are, no two alike; a card's number is one of them, worked out here and told to the shader (vlSeed), which cannot be asked for it
//   outline(k, heads)      [[t, left, right], ...] of tuft k, from its foot up: how far to either side of its middle the sheet must reach at so much of its height. heads: lavender's
//
// What a blade's place and height are is finish.js's, number for number: whoever changes them there changes them here (tests/unit/village-bundle.test.mjs asks both).
export const SEEDS = 256;
export const seedOf = (k) => (k + 0.5) / SEEDS;
const KNEES = [0.27];                                                 // where a sheet bends: at the short growth's widest. A second bend over it won three hundredths of a sheet
export const ROWS = KNEES.length + 2;                                 // its rows of corners: its foot, those, the top of its tallest blade
const STEPS = 24;
const SPARE = 0.012;                                                  // of the card's size: the card's sums are not these to the last digit

const fract = (x) => x - Math.floor(x);
const mix = (a, b, t) => a + (b - a) * t;
const ease = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const hash = (x, y) => {                                              // vlH2
  const [a, b] = [fract(x * 0.1031), fract(y * 0.1031)];
  const d = a * (b + 33.33) + b * (a + 33.33) + a * (a + 33.33);
  return fract((a + d + b + d) * (a + d));
};
const upto = (h, by) => (h < 2 * by ? 1 : Math.min(1, h + by));       // as much as the card may take it for: a number by nought is by one as well
// Of points under a line from a to b, how high the lowest such line stands at both ends.
function over(points, a, b) {
  const mid = (a + b) / 2;
  let [best, ends] = [-Infinity, [0, 0]];
  for (const [p, u] of points) for (const [q, v] of points) {
    if (p > mid || q < mid) continue;
    const slope = q > p ? (v - u) / (q - p) : 0;
    const at = u + slope * (mid - p);
    if (at > best) [best, ends] = [at, [u + slope * (a - p), u + slope * (b - p)]];
  }
  return ends;
}

const known = new Map();
export function outline(k, heads = false) {
  const key = k * 2 + (heads ? 1 : 0);
  if (known.has(key)) return known.get(key);
  const sd = seedOf(k);
  const far = [0, 1].map(() => new Float64Array(STEPS + 1));          // how far to its left, and to its right, at each step of its height
  let top = 0;
  for (const l of heads ? [0, 1, 2, 3] : [0, 1, 3]) {
    const low = l === 3;
    const h1 = hash(l + 2, sd * 70);
    const off = 0.05 * (fract(h1 * 31.7) - 0.5);
    for (const many of [1, 2, 4, 8].map((n) => n ** -0.75)) {         // from further off it has fewer, wider ones
      const n = Math.floor((heads ? 9 + 2 * l : low ? 24 : 13 + 2 * l) * many + 0.5);
      for (let id = 0; id < n; id += 1) {
        const one = hash(id + 1, l * 7 + sd * 70);
        const h = upto(one, 0.004);
        const g = upto(fract(one * 17.3), 0.07);
        const edge = Math.abs((2 * (id + 0.5)) / n - 1);
        const tall = (low ? (0.16 + 0.26 * h) * (1 - 0.4 * edge) : (heads ? 0.46 + 0.52 * h : 0.30 + 0.68 * h * (0.5 + 0.5 * g)) * (1 - 0.34 * edge * edge)) + 0.004;
        top = Math.max(top, tall);
        for (let s = 0; s <= STEPS && (s - 1) / STEPS < tall; s += 1) {
          const t = s / STEPS;
          const half = low && !heads ? mix(0.10, 0.44, ease(-0.02, 0.36, t)) : mix(0.085 + 0.045 * l, 0.27 + 0.045 * l, t ** 0.8);
          const mid = ((h1 - 0.5) * (heads ? 0.30 : 0.62) + 0.06 * (l - 1.5)) * t * t + off;
          const thick = (heads ? 0.017 : 0.012) / many;               // a blade's own width, its ear's with it
          far[0][s] = Math.max(far[0][s], SPARE - mid - 2 * half * ((id + 0.13) / n - 0.5) + Math.min(thick, 0.5 * half / n + thick));
          far[1][s] = Math.max(far[1][s], SPARE + mid + 2 * half * ((id + 0.87) / n - 0.5) + Math.min(thick, 0.5 * half / n + thick));
        }
      }
    }
  }
  top = Math.min(1, top);
  const [left, right] = far.map((f) => {
    const all = Array.from(f, (v, s) => [s / STEPS, v]).filter(([t]) => t <= top + 1 / STEPS);
    const at = [0, ...KNEES, top];
    const need = at.map(() => 0.02);
    for (let i = 0; i + 1 < at.length; i += 1) over(all.filter(([t]) => t >= at[i] - 1 / STEPS && t <= at[i + 1] + 1 / STEPS), at[i], at[i + 1]).forEach((v, j) => { need[i + j] = Math.max(need[i + j], v); });
    return need.map((v) => Math.min(0.5, v));
  });
  const rows = [0, ...KNEES, top].map((t, i) => [t, left[i], right[i]]);
  known.set(key, rows);
  return rows;
}
// Which tuft stands at a spot, from its place in sixteenths of a metre: neighbours are not alike.
export const tuftAt = ([x, y, z]) => ((Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) * 2654435761 % 4294967296 + 4294967296) % 4294967296 >>> 24;

// A card, or two crossed, as rows of corners for bundle.js to move: y is the row, x or z the side.
export function inRows({ THREE }, { geometry }) {
  const { position, normal, color } = geometry.attributes;
  const cards = position.count / 4;
  const [P, N, C, I] = [[], [], [], []];
  const put = (list, a, i) => { for (let j = 0; j < a.itemSize; j += 1) list.push(a.getComponent(i, j)); };
  for (let c = 0; c < cards; c += 1) {
    const at = P.length / 3;
    const foot = [0, 1, 2, 3].map((i) => c * 4 + i).filter((i) => position.getY(i) < 0.5);
    if (foot.length !== 2) throw new Error('a grass card is not a sheet a metre high');
    for (let r = 0; r < ROWS; r += 1) for (const i of foot) {
      P.push(position.getX(i), r, position.getZ(i));
      put(N, normal, i);
      if (color) put(C, color, i);
    }
    for (let r = 0; r < ROWS - 1; r += 1) { const a = at + r * 2; I.push(a, a + 1, a + 3, a, a + 3, a + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  if (color) g.setAttribute('color', new THREE.Float32BufferAttribute(C, color.itemSize));
  g.setIndex(I);
  return { geometry: g };
}
