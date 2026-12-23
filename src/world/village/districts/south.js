// The south: the street (the cardo) from the forecourt to the gate, its houses, the walled garden, the dovecote. index.js
// beside this says what each entry is; world-models/town/layout.py has the numbers.
const HOUSES = [
  { id: 'domus', at: [-12.3, 110.5], half: [8, 8.5], top: [10.6, 7.5] },
  { id: 'insula-west', at: [-11.3, 128.5], half: [7, 7.5], top: [10.6, 7.5] },
  { id: 'insula-east', at: [11.3, 108.4], half: [7, 7.5], top: [10.6, 7.5] },
  { id: 'gate-house', at: [9.8, 144.6], half: [5.5, 5.5], top: [7.5, 7.5] },
];
const GARDEN = { at: [15.7, 128], half: [10, 9.5] };
const inGarden = (x, z) => [GARDEN.at[0] + x, GARDEN.at[1] + z];

export const south = {
  id: 'south',
  name: 'The street',
  bounds: { x: [-27.5, 27.5], z: [91, 156] },
  high: 17,
  solids: [
    ...HOUSES.map(({ id, at, half }) => ({ id, at, half })),
    { id: 'dovecote', at: [-9.6, 143], half: [3.2, 3.2], bulk: 10 },
    ...[-1, 1].flatMap((s) => [
      { id: 'gate-tower', at: [6.2 * s, 152], half: [3.65, 4.1] },
      { id: 'gate-jamb', at: [2.45 * s, 149.6], half: [0.2, 0.65] },
    ]),
    { id: 'portcullis', at: [0, 152.3], half: [2.6, 0.12] },
    // The awnings' poles stand in the road, by Office hours.
    ...[[2.03, 104.98], [2.03, 108.07], [2.03, 108.73], [2.03, 111.82], [2.03, 112.48], [2.03, 115.57], [-2.03, 115.93], [-2.03, 118.67], [-2.03, 128.83], [-2.03, 131.92]].map((at) => ({ id: 'awning-pole', at, r: 0.1, only: 'day' })),
    { id: 'cart', at: [-1.2, 117.25], half: [0.85, 1.75] },
    { id: 'amphora', at: [-5, 97], r: 0.5 }, { id: 'amphora', at: [5, 99.6], r: 0.6 }, { id: 'amphora', at: [4.9, 117.2], r: 0.3 }, { id: 'amphora', at: [-5, 137], r: 0.5 },
    // The garden: its walls, the leaves of its gate, the beds, the pool.
    { id: 'garden-wall', at: inGarden(0, -9.25), half: [10.05, 0.33], bulk: 2.7 },
    { id: 'garden-wall', at: inGarden(0, 9.25), half: [10.05, 0.33], bulk: 2.7 },
    { id: 'garden-wall', at: inGarden(9.75, 0), half: [0.33, 9.5], bulk: 2.7 },
    ...[-1, 1].map((s) => ({ id: 'garden-wall', at: inGarden(-9.75, 5.7 * s), half: [0.36, 3.85], bulk: 2.7 })),
    ...[-1, 1].map((s) => ({ id: 'garden-leaf', from: inGarden(-9.45, 1.82 * s), to: inGarden(-7.7, 2.06 * s), r: 0.07 })),
    ...[-1, 1].flatMap((sx) => [-1, 1].map((sz) => ({ id: 'bed', at: inGarden(5.75 * sx, 5.3 * sz), half: [2.77, 2.72], bulk: 0.4 }))),
    { id: 'pool', at: inGarden(0, 0), half: [1.8, 1.3], bulk: 0.4 },
    ...[-1, 1].flatMap((sx) => [-1, 1].map((sz) => ({ id: 'urn', at: inGarden(9 * sx, 8.5 * sz), r: 0.4 }))),
    { id: 'bench', at: inGarden(9, 0), half: [0.25, 0.92] },
    ...[[24.4, 119.8], [24.4, 136.2], [7, 136.2]].map((at) => ({ id: 'cypress', at, r: 0.75 })),
  ],
  surfaces: [
    { at: [0, 115.55], half: [2.2, 35.95], y: 0.03 },
    ...[-1, 1].map((s) => ({ at: [3.25 * s, 115.55], half: [1.05, 35.95], y: 0.14 })),
    { at: GARDEN.at, half: [9.5, 9], y: 0.02 },
  ],
  ways: [],
  via: [[0, 93], [0, 98], [3.4, 128], [7.4, 128], [0, 148], [0, 151], ...[-8.95, 8.95].flatMap((x) => [-2, 2].map((z) => inGarden(x, z))), ...[-2, 2].flatMap((z) => [-2.45, 2.45].map((x) => inGarden(x, z))), inGarden(-2.45, 0), inGarden(2.45, 0), inGarden(7, 0)],
  nodes: [[-3.2, 110.5], [3.8, 128], [-5.6, 143], [0, 150.6]],
  hides: [...HOUSES.map(({ at, half, top }) => ({ at, half, top })), { at: [-9.6, 143], half: [3, 3], top: [9.4, 9.4] }, ...[-1, 1].map((s) => ({ at: [6.2 * s, 152], half: [3.5, 3.9], top: [12, 12] }))],
  cast: [],
  things: [],
  posts: {},
  lamps: {},
};
