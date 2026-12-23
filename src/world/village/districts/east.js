// The east: the open ground behind the forges and the bakery, the odeon, and the aqueduct along the town's edge. index.js
// beside this says what each entry is; world-models/town/layout.py and places.py have the numbers.
const ODEON = [46.5, 14];                                             // the middle of its floor: the seats rise to the east, the stage is west
const TIER = { first: 4.2, tread: 0.95, rise: 0.42, count: 5 };
const STAGE = { x: [39.1, 42], z: [7.5, 20.5], y: 1.18 };
const STEPS = [8.5, 19.5];                                            // z of the two flights up to the stage, 1.4 wide
const PIERS = Array.from({ length: 31 }, (_, i) => 152 - 6.2 * i);

export const east = {
  id: 'east',
  name: 'The odeon',
  bounds: { x: [27.5, 59], z: [-35, 153] },
  high: 14,
  solids: [
    { id: 'aqueduct', at: [57.4, 59], half: [0.36, 93.5], bulk: 1.1 },          // a low wall in every arch
    ...PIERS.map((z) => ({ id: 'aqueduct-pier', at: [57.4, z], half: [1.27, 1.07] })),
    { id: 'town-wall', at: [34.3, 152], half: [24.8, 0.9] },
    { id: 'odeon-wall', at: ODEON, arc: { r: 9.3, from: 0, to: 180, half: 0.42 }, bulk: 3.3 },
    { id: 'odeon-end', from: [46.43, 18.1], to: [46.33, 23.6], r: 0.37, bulk: 2 },
    { id: 'odeon-end', from: [46.43, 9.9], to: [46.33, 4.4], r: 0.37, bulk: 2 },
    { id: 'odeon-back', at: [38.55, 14], half: [0.62, 6.6], bulk: 7.2 },
    ...[-5.6, -2.4, -1.5, 1.5, 2.4, 5.6].map((z) => ({ id: 'odeon-column', at: [39.65, 14 + z], r: 0.28 })),
    // The stage stands 1.2 m up: its edges, but for the two flights.
    { id: 'stage-edge', from: [42, 9.2], to: [42, 18.8], r: 0 },
    ...STAGE.z.flatMap((z, i) => [
      { id: 'stage-edge', from: [39.1, z], to: [42, z], r: 0 },
      { id: 'stage-edge', from: [42, z], to: [42, STEPS[i] + (i ? 0.7 : -0.7)], r: 0 },
      ...[-0.7, 0.7].map((s) => ({ id: 'stage-edge', from: [42, STEPS[i] + s], to: [43.1, STEPS[i] + s], r: 0 })),
    ]),
    ...[[30, -24], [40, -6], [53.5, 33], [40, 116]].map((at) => ({ id: 'pine', at, r: 0.45 })),
    ...[[50, 78], [50, 100]].map((at) => ({ id: 'cypress', at, r: 0.75 })),
    ...[[44, 51.5], [46, 134], [36, 146], [48, -20]].map((at) => ({ id: 'olive', at, r: 0.5 })),
  ],
  surfaces: [
    ...Array.from({ length: TIER.count }, (_, k) => ({ at: ODEON, ring: [TIER.first + TIER.tread * k, TIER.first + TIER.tread * (k + 1)], from: 0, to: 180, y: TIER.rise * (k + 1) })),
    { at: [(STAGE.x[0] + STAGE.x[1]) / 2, 14], half: [(STAGE.x[1] - STAGE.x[0]) / 2, 6.5], y: STAGE.y },
    ...STEPS.map((z) => ({ ramp: [[43.5, z, 0], [42, z, STAGE.y]], wide: 1.4 })),
  ],
  ways: [],
  via: [[36, 34.6], [36, 22.4], [44.2, 21.5], [44.2, 6.5], [44.2, 14], ...STEPS.flatMap((z) => [[44.1, z], [41, z]]), [46.8, 14], [54.4, 14], [52, 8], [52, 20]],
  nodes: [],
  hides: [],
  cast: [],
  things: [],
  posts: {},
  lamps: { odeon: 3 },
};
