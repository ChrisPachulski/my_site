// The village's plan (SPEC.md): where everything outside the door stands. Plain data, no imports,
// so node, the model lanes and the engine all read the same numbers.
//
// Frame: the room's own (src/world/shell.js). Metres, +y up, north -z, east +x. The room's floor is
// y = 0 and its centre the origin; the door is the south slot, so the town lies at +z.
// A position is [x, z] on the ground unless it has three numbers. yaw is radians about +y for a
// model whose front is +z (world-models' rule): 0 faces south, Math.PI / 2 east, Math.PI north.
// A figure has no yaw: it faces the point in "faces".

export const GROUND = -0.45;                              // the town's ground under the room's floor: three risers of 0.15

// The Pantheon's front, as modelled in pantheon.glb (world frame, no placement).
export const STYLOBATE = { x: [-11.5, 11.5], z: [13.0, 31.5], y: 0 };
export const STEPS = { x: [-12.4, 12.4], z: [31.5, 32.4], risers: 3, rise: 0.15, tread: 0.45 };   // walked as a ramp
export const COLUMNS = {
  h: 9.2, r: 0.62, base: 0.78,                            // base: half the side of the square base block
  at: [
    ...[0, 1, 2, 3, 4, 5, 6, 7].map((i) => [-10.15 + 2.9 * i, 30.5]),
    ...[27.2, 23.9].flatMap((z) => [0, 2, 5, 7].map((i) => [-10.15 + 2.9 * i, z])),
  ],
};
export const PASSAGE = { x: [-3.2, 3.2], z: [15.76, 22.0], h: 9.0 };   // between the wings, from the door's reveal to the porch
export const DRUM = { inner: 13.0, outer: 17.6, top: 13.2, door: 5.0 };

// The piazza and what stands in it.
export const PIAZZA = { x: [-27, 27], z: [33, 80] };
export const FOUNTAIN = { at: [0, 55], r: 3.5 };
// Where a visitor may stand in the first build: the stylobate, the steps and the piazza, less every
// footprint. The cardo's mouth (x -4..4 at z 80) is closed by the cart; the two paths that leave the
// north corners (z 33..36.2, beyond x -27 and 27) are closed by a pair of cypresses each.
export const BOUNDS = { x: [-27, 27], z: [13, 80] };

// The floor's commit graph carried outdoors: an inlaid line 0.24 wide. Each run ends in a node.
export const TRACE = {
  main: [[[0, 13], [0, 50.6]], [[0, 59.4], [0, 80]]],     // through the door, down the steps, to the fountain's ring and on
  ring: { at: [0, 55], r: 4.42 },
  branches: [
    { to: 'recask', run: [[0, 44], [26.2, 44]] },
    { to: 'grandline', run: [[0, 47.5], [-26.2, 47.5]] },
    { to: 'mortgage-ops', run: [[0, 62], [26.2, 62]] },
  ],
};

// Places. size is [width across the front, depth]; the model is authored centred, front toward +z,
// standing on y = 0 (the placement puts it on GROUND). project is src/content/projects.js's id.
export const PLACES = [
  { id: 'row-west', model: 'row-west', at: [-32.5, 56], yaw: Math.PI / 2, size: [36, 11], project: 'grandline' },
  { id: 'smithy', model: 'smithy', at: [32.5, 44], yaw: -Math.PI / 2, size: [13, 11], project: 'recask' },
  { id: 'counting-house', model: 'counting-house', at: [32.5, 58.5], yaw: -Math.PI / 2, size: [12, 11], project: 'mortgage-ops' },
  { id: 'bakery', model: 'bakery', at: [32.5, 72], yaw: -Math.PI / 2, size: [13, 11], project: null },
  { id: 'library', model: 'library', at: [-16, 88], yaw: Math.PI, size: [20, 12], project: null },
  { id: 'shrine', model: 'shrine', at: [16, 89], yaw: Math.PI, size: [11, 16], project: null },
  { id: 'fountain', model: 'fountain', at: [0, 55], yaw: 0, size: [7, 7], project: null },
];

// Smaller things. Each blocks its own footprint (r, metres) unless r is 0.
export const PROPS = [
  { model: 'stall', at: [-15.5, 45.5], yaw: -2.0, r: 1.7, goods: 'fruit' },
  { model: 'stall', at: [-14.5, 65], yaw: -1.22, r: 1.7, goods: 'bread' },
  { model: 'stall', at: [14.5, 66.5], yaw: 2.0, r: 1.7, goods: 'clay' },
  { model: 'cart', at: [0, 81.4], yaw: Math.PI / 2, r: 0 },            // parked across the cardo: BOUNDS already stops there
  { model: 'tavern-table', at: [-24.6, 62], yaw: Math.PI / 2, r: 1.5 },
  { model: 'anvil', at: [24.6, 44.6], yaw: -Math.PI / 2, r: 0.5 },
  { model: 'furnace', at: [26.2, 40.2], yaw: -Math.PI / 2, r: 1.3 },
  { model: 'counting-table', at: [25.2, 58.5], yaw: -Math.PI / 2, r: 1.2 },
  ...[[-19.5, 48], [-19, 48.7], [-12.5, 62.5], [17.5, 64], [10.5, 52.5], [-26, 42]].map((at) => ({ model: 'amphora', at, yaw: 0, r: 0.3 })),
];
export const TREES = [
  ...[[21.5, 31, 11], [-21.5, 31, 11], [24.5, 24, 9.5], [-24.5, 24, 9.5]].map(([x, z, h]) => ({ model: 'cypress', at: [x, z], h })),
  ...[[28.2, 33.6, 8], [28.2, 35.6, 8], [-28.2, 33.6, 8], [-28.2, 35.6, 8]].map(([x, z, h]) => ({ model: 'cypress', at: [x, z], h })),   // the closed north corners
  ...[[53, 31, 9], [-58, 27, 9], [40, -6, 8], [-34, -2, 8]].map(([x, z, h]) => ({ model: 'pine', at: [x, z], h })),
  ...[[-20, 26.5, 1.3], [21, 27.5, 1.2], [25.5, 83, 2.3]].map(([x, z, h]) => ({ model: 'olive', at: [x, z], h })),
];

// The cast. One slot, two occupants: the register changes who stands there, never where or what they do.
// kind: 'dog' | 'wyrmling' | 'roman' | 'folk' (a biped with the named head). colors are CSS, by the
// figure's own material keys (SPEC.md, "Figures"). keeper: the project whose case study F opens.
const R = (cloth, o = {}) => ({ kind: 'roman', colors: { cloth, drape: o.drape ?? null, skin: o.skin ?? '#d9a37c', hair: o.hair ?? '#3b2a1e' }, long: o.long ?? true });
const F = (head, fur, cloth, o = {}) => ({ kind: 'folk', head, colors: { fur, fur2: o.fur2 ?? '#f1e7d6', cloth }, long: o.long ?? true });
export const CAST = [
  { id: 'companion', at: [3.2, 37.6], faces: [0, 30], pose: 'stand', verb: 'call', keeper: null,
    day: { kind: 'dog', colors: { fur: '#b98a54', fur2: '#f0e4cc' } },
    night: { kind: 'wyrmling', colors: { scale: '#2f8a8a', belly: '#bfe8d0', wing: '#1f5a6a' } } },
  { id: 'player-a', at: [-24.6, 63.0], faces: [-24.6, 62], pose: 'sit', verb: 'ask', keeper: 'grandline',
    day: R('#a8402e', { long: false }), night: F('boar', '#6a4a3a', '#4a3426', { long: false }) },
  { id: 'player-b', at: [-24.6, 61.0], faces: [-24.6, 62], pose: 'sit', verb: 'ask', keeper: 'grandline',
    day: R('#7b5a3f', { long: false }), night: F('cat', '#8a8a96', '#5a2d8a') },
  { id: 'watcher', at: [-25.9, 61.6], faces: [-24.6, 62], pose: 'stand', verb: 'ask', keeper: 'grandline', scale: [1, 0.62],
    day: R('#f4f1ea', { drape: '#f6f1e6' }), night: F('mouse', '#b0a79a', '#3a4a7a') },
  { id: 'smith', at: [24.2, 43.6], faces: [24.6, 44.6], pose: 'strike', verb: 'ask', keeper: 'recask', holds: 'hammer',
    day: R('#7b5a3f', { long: false }), night: F('badger', '#4a4a52', '#4a3426', { long: false, fur2: '#e8e4dc' }) },
  { id: 'apprentice', at: [25.6, 46.4], faces: [24.6, 44.6], pose: 'stand', verb: 'ask', keeper: 'recask', scale: [1, 0.62],
    day: R('#a8402e', { long: false }), night: F('mouse', '#b0a79a', '#3a4a7a') },
  { id: 'banker', at: [26.2, 58.5], faces: [24, 58.5], pose: 'sit', verb: 'ask', keeper: 'mortgage-ops',
    day: R('#f4f1ea', { drape: '#f6f1e6', hair: '#8a8a86' }), night: F('raccoon', '#77777f', '#5a2d8a', { fur2: '#e8e4dc' }) },
  { id: 'client', at: [23.9, 59.6], faces: [26.2, 58.5], pose: 'point', verb: 'ask', keeper: 'mortgage-ops', scale: [1, 1.18],
    day: R('#3e5f8a', { drape: '#f6f1e6', skin: '#b9825e' }), night: F('drake', '#3f6a5a', '#7a2a2a', { long: false, fur2: '#c9a23a' }) },
];
// scale: [day, night] where the two differ from 1 (a child by day, a small folk at night; the drake is tall).

// The keeper's line is the question its project's card already asks (src/content/projects.js, the title after the dot).
export const KEEPER_VERB = { ask: 'Ask', call: 'Call' };
