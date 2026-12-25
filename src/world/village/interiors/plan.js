// The insides a visitor can walk into, as the walk, the aim and the checks need them. Plain data, no imports: node reads it too.
// world-models/town/interiors/rooms.py is the same rooms for the models, and scripts/check-interior.mjs holds the two together.
//
// Metres in the room's own frame (src/world/shell.js): [x, z] on the ground, +x east, +z south; heights are over the ground there.
//
//   name      what the place is called while a visitor is in it
//   project   src/content/projects.js's id, the project the building stands for
//   near      how close to the door a visitor comes before anything of the inside is fetched. At the walk's 9 m/s, NEAR is
//             1.6 s away from it, in which 350 kB arrive over 2 MB/s and are built; from the middle of the piazza (x 0) it is 26.6 m off,
//             so whoever only passes through the town asks for none of it
//   door      its opening: front, the wall's outer face; inner, its inner face, where the leaves hinge; mid, w: its middle and width;
//             out: which way is out of it, [x, z]; open: how close the visitor is when its leaves swing
//             square: a lintel over it, not an arch, at h. leaf: the paint its bronze has in the room's light (paints.js), if not bronze
//   floor     how far its floor is over the ground outside (0 if not said). Every other height here is over that floor
//   room      x and z between its walls; top: under its ridge
//   box       the building round it, which nothing outdoors is asked through
//   windows   what else is seen through: [z from, z to, y from, y to] in the front
//   solids    what stands in it, as plan.js PROPS has them
//   things    what is asked or worked in it, as plan.js THINGS has them. work: what the sign says it will do; post: what it opens
//             (src/lib/catalog.js), at once, or once it has been worked
export const NEAR = 14;

export const INTERIORS = [
  {
    id: 'smithy', name: 'The smithy', project: 'recask', near: NEAR,
    door: { front: 26.6, inner: 27.1, mid: 44, w: 3.4, h: 4.0, spring: 2.3, out: [-1, 0], open: 12 },
    room: { x: [27.12, 36.4], z: [38.4, 49.6], top: 7.2 },
    box: { x: [26.6, 38.6], z: [37, 51] },
    windows: [[38.93, 39.73, 2.35, 3.15], [43.52, 44.48, 5.43, 6.73]],
    solids: [
      { id: 'leaf-north', at: [27.2, 41.45], half: [0.12, 0.87] },
      { id: 'leaf-south', at: [27.2, 46.55], half: [0.12, 0.87] },
      { id: 'hearth', at: [35.35, 44], half: [1.1, 1.62] },
      { id: 'bellows', at: [35.4, 41.03], half: [1.0, 1.27] },           // after hours the drake's shelf, which is longer
      { id: 'anvil', at: [32.0, 43.55], r: 0.46 },
      { id: 'tub', at: [33.0, 46.3], r: 0.5 },
      { id: 'casting', at: [31.0, 47.75], half: [0.95, 0.55] },
      { id: 'shelf', at: [30.9, 49.4], half: [2.7, 0.24] },
      { id: 'coal', at: [35.35, 48.4], half: [1.06, 1.2] },
      { id: 'bench', at: [30.7, 38.8], half: [2.2, 0.42] },
      { id: 'balance', at: [29.9, 41.3], half: [0.34, 0.62] },
      { id: 'stock', at: [34.9, 38.85], half: [1.5, 0.45] },
      { id: 'logs', at: [27.6, 48.75], half: [0.5, 0.85] },
      { id: 'wheel', at: [36.1, 46.42], half: [0.3, 0.5] },
      { id: 'pail', at: [33.62, 46.95], r: 0.17 },
      { id: 'stool', at: [31.55, 39.75], r: 0.2 },
    ],
    things: [
      { id: 'smithy-mould', at: [31.0, 47.75], half: [0.95, 0.55], y: [0.2, 1.9], reach: 5, sign: { top: 2.0 }, work: { day: 'Pour the bronze', night: 'Pour the bronze' }, post: 'a-rosetta-in-reverse' },
      { id: 'smithy-bellows', at: [35.2, 41.2], half: [0.9, 0.9], y: [0, 1.6], reach: 5, sign: { top: 1.7 }, work: { day: 'Work the bellows', night: 'Wake the forge drake' } },
      { id: 'smithy-anvil', at: [32.0, 43.55], half: [0.5, 0.5], y: [0.4, 1.35], reach: 4.5, sign: { top: 1.5 }, work: { day: 'Strike the iron', night: 'Strike the iron' } },
      { id: 'smithy-balance', at: [29.9, 41.3], half: [0.4, 0.7], y: [0.7, 2.1], reach: 4.5, sign: { top: 2.15 }, work: { day: 'Weigh the copy against the original', night: 'Weigh the copy against the original' }, post: 'a-rosetta-in-reverse' },
    ],
  },
  {
    id: 'counting-house', name: 'The counting house', project: 'mortgage-ops', near: NEAR,
    door: { front: 26.6, inner: 27.1, mid: 58.4, w: 3.2, h: 3.75, spring: 2.15, out: [-1, 0], open: 10 },
    room: { x: [27.12, 34.4], z: [54.9, 61.9], top: 6.6 },
    box: { x: [26.6, 38.6], z: [51.8, 65] },
    windows: [],
    solids: [
      { id: 'leaf-north', at: [27.2, 55.95], half: [0.12, 0.85] },
      { id: 'leaf-south', at: [27.2, 60.85], half: [0.12, 0.85] },
      { id: 'engine', at: [33.15, 58.4], half: [1.15, 1.5] },
      { id: 'scales', at: [30.2, 55.7], half: [1.05, 0.42] },
      { id: 'desk', at: [30.0, 61.2], half: [1.0, 0.45] },
      { id: 'ledgers', at: [33.4, 55.2], half: [0.95, 0.28] },
      { id: 'chest', at: [33.55, 61.35], half: [0.7, 0.45] },
      { id: 'stool', at: [30.0, 60.35], r: 0.2 },
    ],
    things: [
      { id: 'counting-lever', at: [33.0, 58.4], half: [0.95, 1.35], y: [0.3, 3.0], reach: 6, sign: { top: 1.9, side: 1.9 }, work: { day: 'Pull the lever', night: 'Pull the lever' }, post: 'math-correctness-first-mortgage-ops' },
      { id: 'counting-slip', at: [30.0, 61.2], half: [0.95, 0.45], y: [0.6, 1.9], reach: 4.5, sign: { top: 2.0 }, work: { day: 'Post a slip with a bare number on it', night: 'Post a slip with a bare number on it' } },
      { id: 'counting-scales', at: [30.2, 55.7], half: [1.0, 0.42], y: [0.6, 2.2], reach: 4.5, sign: { top: 2.25 }, work: { day: 'Weigh two lenders, and slide the years along', night: 'Weigh two lenders, and slide the years along' } },
    ],
  },
  {
    id: 'shrine', name: 'The shrine of the ancestors', project: 'family-tree', near: NEAR, floor: 1.7,
    door: { front: 89.1, inner: 89.6, mid: 16, w: 2.2, h: 3.7, spring: 3.7, square: true, out: [0, -1], open: 9 },
    room: { x: [12.32, 19.68], z: [89.62, 94.58], top: 6.7 },
    box: { x: [11.8, 20.2], z: [89.1, 95.1] },
    windows: [],
    solids: [
      { id: 'leaf-west', at: [14.35, 89.74], half: [0.56, 0.1] },
      { id: 'leaf-east', at: [17.65, 89.74], half: [0.56, 0.1] },
      { id: 'flame', at: [16, 91.75], r: 0.42 },
      { id: 'shelf', at: [16, 94.2], half: [2.45, 0.38] },
      { id: 'stand-west', at: [12.82, 94.24], half: [0.24, 0.22] },
      { id: 'stand-east', at: [19.18, 94.24], half: [0.24, 0.22] },
      { id: 'cupboards-west', at: [12.56, 92.1], half: [0.24, 1.85] },
      { id: 'cupboard-east', at: [19.44, 90.75], half: [0.24, 0.5] },
      { id: 'desk', at: [19.22, 92.1], half: [0.46, 0.62] },
      { id: 'cupboard-blank', at: [19.44, 93.45], half: [0.24, 0.5] },
    ],
    things: [
      { id: 'shrine-tree', at: [16, 94.3], half: [1.9, 0.3], y: [1.35, 4.6], reach: 6, sign: { top: 2.1, side: 2.1 }, work: { day: 'Carry the lamp along the records', night: 'Carry the lamp along the records' }, post: 'not-found-beats-a-guess' },
      { id: 'shrine-threads', at: [16, 93.86], half: [0.95, 0.1], y: [0.35, 1.3], reach: 4.5, sign: { top: 1.35 }, work: { day: 'Pull a thread', night: 'Pull a thread' } },
      { id: 'shrine-lens', at: [19.2, 92.1], half: [0.45, 0.6], y: [0.7, 2.3], reach: 4.5, sign: { top: 2.35 }, work: { day: 'Turn the lens on the 1923 marriage act', night: 'Turn the lens on the 1923 marriage act' } },
      { id: 'shrine-blank', at: [19.44, 93.45], half: [0.3, 0.5], y: [0.3, 2.3], reach: 4.5, sign: { top: 2.4 }, work: { day: 'Open the last cupboard', night: 'Open the last cupboard' }, post: 'not-found-beats-a-guess' },
    ],
  },
];

// The ground of one: its floor and the way in, as one outline. It reaches LAP out of the front, over the town's own ground, so nobody is
// stopped between the two (ground.js).
const LAP = 0.95;
export function outlineOf({ door, room }) {
  const [x0, x1] = room.x;
  const [z0, z1] = room.z;
  const [a, b] = [door.mid - door.w / 2, door.mid + door.w / 2];
  if (door.out[0]) {
    const [near, far] = door.out[0] < 0 ? [x0, x1] : [x1, x0];
    const lip = door.front + door.out[0] * LAP;
    return [[lip, a], [near, a], [near, z0], [far, z0], [far, z1], [near, z1], [near, b], [lip, b]];
  }
  const [near, far] = door.out[1] < 0 ? [z0, z1] : [z1, z0];
  const lip = door.front + door.out[1] * LAP;
  return [[a, lip], [a, near], [x0, near], [x0, far], [x1, far], [x1, near], [b, near], [b, lip]];
}
export const within = ({ room }, x, z, by = 0) => x > room.x[0] - by && x < room.x[1] + by && z > room.z[0] - by && z < room.z[1] + by;
// How far a spot is from the middle of a door, on the ground.
export const toDoor = ({ door }, x, z) => (door.out[0] ? Math.hypot(x - door.front, Math.max(0, Math.abs(z - door.mid) - door.w / 2)) : Math.hypot(z - door.front, Math.max(0, Math.abs(x - door.mid) - door.w / 2)));

// Whether a building's walls are between two spots, [x, y, z] each, y over the ground: one is in it and the other is not, and the line does not
// pass its door (while that is open) or a window; or neither is, and the line goes through it.
export function walled(it, open, a, b) {
  const { box, door, windows } = it;
  let [near, far] = [0, 1];
  for (const [o, d, [lo, hi]] of [[a[0], b[0] - a[0], box.x], [a[2], b[2] - a[2], box.z]]) {
    if (Math.abs(d) < 1e-9) {
      if (o < lo || o > hi) return false;
      continue;
    }
    near = Math.max(near, Math.min((lo - o) / d, (hi - o) / d));
    far = Math.min(far, Math.max((lo - o) / d, (hi - o) / d));
  }
  if (near >= far) return false;
  const [inA, inB] = [near === 0, far === 1];
  if (inA && inB) return false;
  if (!inA && !inB) return true;
  const i = door.out[0] ? 0 : 2;                                     // through the front, at the wall's middle
  const plane = (door.front + door.inner) / 2;
  const t = (plane - a[i]) / (b[i] - a[i]);
  if (!(t >= 0 && t <= 1)) return true;
  const along = a[2 - i] + (b[2 - i] - a[2 - i]) * t;
  const up = a[1] + (b[1] - a[1]) * t;
  if (open && Math.abs(along - door.mid) < door.w / 2 && up > 0 && up < door.h) return false;
  return !windows.some(([p, q, y0, y1]) => along > p && along < q && up > y0 && up < y1);
}
