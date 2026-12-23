// The west and the north: behind the taverns, the fold, the ground round the back of the rotunda, and the town wall with the walk along
// its top. index.js beside this says what each entry is; world-models/town/layout.py, places.py and civic.py have the numbers.
const FOLD = [-47, 14];
export const WALK = { y: 6.52, stairs: [[-21.5, 150.35], [8, -32.4]], run: 8.32, landing: 2, wide: 1.6 };   // over the open ground; each stair's foot (districts/west.py STAIRS)
const [SOUTH_STAIR, NORTH_STAIR] = WALK.stairs;
const top = WALK.run + WALK.landing;
const every = (from, to, step) => Array.from({ length: Math.floor((to - from) / step) + 1 }, (_, i) => from + step * i);

export const west = {
  id: 'west',
  name: 'The town wall',
  bounds: { x: [-64, 27.5], z: [-35, 153] },
  areas: [{ x: [-64, -27.5], z: [-35, 153] }, { x: [-27.5, 27.5], z: [-35, 13] }],      // its two arms, down the west side and round the back
  high: 14,
  solids: [
    { id: 'town-wall', at: [-63, 59], half: [0.9, 93.9] },
    { id: 'town-wall', at: [-2.4, -34], half: [61.4, 0.9] },
    { id: 'town-wall', at: [-36.4, 152], half: [26.8, 0.9] },
    ...WALK.stairs.map(([x, z]) => ({ id: 'wall-stair', at: [x + top / 2, z], half: [top / 2 + 0.03, WALK.wide / 2 + 0.03] })),
    { id: 'fence', at: FOLD, arc: { r: 8.6, from: 98.2, to: 441.8, half: 0.13 }, bulk: 1.1 },
    { id: 'hurdle', from: [-38.4, 12.8], to: [-36.07, 12.22], r: 0.06 },
    { id: 'trough', at: [-49, 10.5], half: [1.3, 0.45], yaw: 30, bulk: 0.6 },
    { id: 'hay', at: [-52.2, 9.6], r: 0.75 }, { id: 'hay', at: [-52.6, 10.6], r: 0.75 },
    { id: 'shed', at: [-47, 2.5], half: [2.8, 2.1], yaw: 15, bulk: 3.4 },
    ...[[-40, -22], [-34, -2], [-58, 27], [-30, 100], [-52, 136]].map((at) => ({ id: 'pine', at, r: 0.45 })),
    ...[[-60, 40], [-60, 70], [-60, 100], [-60, 130], [-60, 6]].map((at) => ({ id: 'cypress', at, r: 0.75 })),
    ...[[-52, 52], [-48, 88], [-36, 118], [-44, 140], [-50, -12]].map((at) => ({ id: 'olive', at, r: 0.5 })),
  ],
  surfaces: [
    { at: [-63, 59], half: [0.88, 93.88], y: WALK.y },
    { at: [-2.4, -34], half: [61.4, 0.88], y: WALK.y },
    { at: [-36.4, 152], half: [26.8, 0.88], y: WALK.y },
    ...WALK.stairs.flatMap(([x, z]) => [{ ramp: [[x, z, 0], [x + WALK.run, z, WALK.y]], wide: WALK.wide }, { at: [x + WALK.run + WALK.landing / 2, z], half: [WALK.landing / 2, WALK.wide / 2], y: WALK.y }]),
  ],
  // The wall's walk: up by the gate, along the south wall to its corner, up the west side, and along the north to the aqueduct; down
  // behind the rotunda. Its edge is as far as anybody goes: nobody falls.
  ways: [{
    id: 'wall-walk',
    outline: [
      [SOUTH_STAIR[0] - 1.6, 149.55], [SOUTH_STAIR[0] + top, 149.55], [SOUTH_STAIR[0] + top, 151.12], [-9.95, 151.12], [-9.95, 152.2],
      [-63.2, 152.2], [-63.2, -34.2], [56, -34.2], [56, -33.12],
      [NORTH_STAIR[0] + top, -33.12], [NORTH_STAIR[0] + top, -31.6], [NORTH_STAIR[0] - 1.6, -31.6], [NORTH_STAIR[0] - 1.6, -33.16], [NORTH_STAIR[0] + WALK.run, -33.16], [NORTH_STAIR[0] + WALK.run, -33.12],
      [-62.12, -33.12], [-62.12, 151.12], [SOUTH_STAIR[0] + WALK.run, 151.12], [SOUTH_STAIR[0] + WALK.run, 151.16], [SOUTH_STAIR[0] - 1.6, 151.16],
    ],
  }],
  via: [
    [-36, 34.6], [-36, 20], [-36, 14.2], [-39.5, 14], [-43, 14], [-47, 18], [-54, 14], [-24, 6], [-19, -8], [0, -20], [19, -8], [21, 8],
    ...WALK.stairs.flatMap(([x, z]) => [[x - 1.2, z], [x + 2, z], [x + 6, z], [x + WALK.run + 1, z]]),
    ...every(-60, -12, 6).map((x) => [x, 151.66]), ...every(-30, 150, 6).map((z) => [-62.66, z]), ...every(-60, 54, 6).map((x) => [x, -33.66]),
    [-12.2, 151.66], [-62.66, 151.66], [-62.66, -33.66], [17.3, -33.66],
  ],
  nodes: [],
  hides: [],
  cast: [],
  things: [],
  posts: {},
  lamps: {},
};
