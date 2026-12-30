// The east: the open ground behind the forges and the bakery, the odeon, and the aqueduct along the town's edge. index.js
// beside this says what each entry is; world-models/town/layout.py and places.py have the numbers.
const ODEON = [46.5, 14];                                             // the middle of its floor: the seats rise to the east, the stage is west
const TIER = { first: 4.2, tread: 0.95, rise: 0.42, count: 5 };
const STAGE = { x: [39.1, 42], z: [7.5, 20.5], y: 1.18 };
const STEPS = [8.5, 19.5];                                            // z of the two flights up to the stage, 1.4 wide
const HOUSE = { at: [34.825, 13.1], half: [2.425, 5.5] };              // the players' house, against the odeon's back wall (interiors/plan.js 'odeon' opens it)
const CLOCK = [42.2, 30.6];                                           // the sundial and the water clock on their round base
const PIERS = Array.from({ length: 31 }, (_, i) => 152 - 6.2 * i);

// Who is met here (world-models/town/districts/east_cast.py SPOTS has the same spots). Those on the seats sit on the edge of the second row.
const who = (day, night) => ({ day: { kind: 'roman', figure: day }, night: { kind: 'folk', figure: night } });
const seat = (degrees, r = TIER.first + TIER.tread + 0.21) => [ODEON[0] + r * Math.sin((degrees * Math.PI) / 180), ODEON[1] + r * Math.cos((degrees * Math.PI) / 180)].map((v) => Math.round(v * 1000) / 1000);
const facing = ([x, z], yaw) => [x + Math.sin((yaw * Math.PI) / 180), z + Math.cos((yaw * Math.PI) / 180)];
// The knees go straight over the edge of the row, or as much as 18 degrees round toward the stage.
const inward = ([x, z]) => {
  const to = (a, b) => (Math.atan2(a - x, b - z) * 180) / Math.PI;
  const turn = ((to(41, 14) - to(...ODEON) + 540) % 360) - 180;
  return to(...ODEON) + Math.max(-18, Math.min(18, turn));
};
// The rest of the audience, nobody to ask: a row (0 to 4) and degrees round from the south, as east_cast.py ROWS and COMPANY have them. A pair, a family of three,
// one with chin in hand, one asleep, one at the back, who after hours is a second young dragon.
const listener = (id, tier, degrees, more = {}) => {
  const at = seat(degrees, TIER.first + TIER.tread * tier + 0.21);
  return { id, at, faces: facing(at, inward(at)), pose: 'sit', verb: null, keeper: null, ...who(id + '-d', id + '-n'), ...more };
};
const LISTENERS = [
  listener('pair-a', 0, 118, { claps: true }), listener('pair-b', 0, 126), listener('kin-a', 2, 60), listener('kin-b', 2, 65.5), listener('kin-c', 2, 71),
  listener('chin', 1, 156), listener('asleep', 2, 162), listener('back', 3, 108, who('back-d', 'east-pup')),
];
const one = (id, at, yaw, pose, day, night) => ({ id, at, faces: facing(at, yaw), pose, verb: 'ask', keeper: null, ...who(day, night) });

export const east = {
  id: 'east',
  name: 'The odeon',
  bounds: { x: [27.5, 59], z: [-35, 153] },
  high: 14,
  solids: [
    ...[[39.625, 17.375], [30.625, 94.375]].map((at) => ({ id: 'snag', at, r: 0.12 })),      // quarter-metre spots the survey found something of the odeon's side standing in (scripts/village/survey.mjs, through)
    { id: 'aqueduct', at: [57.4, 59], half: [0.36, 93.5], bulk: 1.1 },          // a low wall in every arch
    ...PIERS.map((z) => ({ id: 'aqueduct-pier', at: [57.4, z], half: [1.27, 1.07] })),
    ...[PIERS[11], PIERS[20]].map((z) => ({ id: 'ivy', at: [55.85, z], half: [0.3, 0.32] })),                                      // its stems, out of the ground before two of them
    { id: 'town-wall', at: [34.3, 152], half: [24.8, 0.9] },
    { id: 'odeon-wall', at: ODEON, arc: { r: 9.3, from: 0, to: 180, half: 0.42 }, bulk: 3.3 },
    { id: 'odeon-end', from: [46.43, 18.1], to: [46.33, 23.6], r: 0.37, bulk: 2 },
    { id: 'odeon-end', from: [46.43, 9.9], to: [46.33, 4.4], r: 0.37, bulk: 2 },
    { id: 'odeon-back', at: [38.17, 14], half: [1.0, 6.6], bulk: 7.6 },
    { id: 'players-house', ...HOUSE },
    { id: 'odeon-store', at: [31.43, 10.35], half: [0.98, 2.75], bulk: 2.6 }, { id: 'house-bench', at: [32.08, 17.15], half: [0.18, 0.5] },
    ...[7.05, 20.95].map((z) => ({ id: 'odeon-lamp', at: [42.35, z], r: 0.26 })),
    ...[-5.6, -2.4, -1.5, 1.5, 2.4, 5.6].map((z) => ({ id: 'odeon-column', at: [39.65, 14 + z], r: 0.28 })),
    ...[7.92, 20.08].map((z) => ({ id: 'odeon-tripod', at: [39.62, z], r: 0.3 })), { id: 'odeon-stool', at: [41.5, 11.08], r: 0.27 },
    // The stage stands 1.2 m up: its edges, but for the two flights.
    { id: 'stage-edge', from: [42, 9.2], to: [42, 18.8], r: 0 },
    ...STAGE.z.flatMap((z, i) => [
      { id: 'stage-edge', from: [39.1, z], to: [42, z], r: 0 },
      { id: 'stage-edge', from: [42, z], to: [42, STEPS[i] + (i ? 0.7 : -0.7)], r: 0 },
      ...[-0.7, 0.7].map((s) => ({ id: 'stage-edge', from: [42, STEPS[i] + s], to: [43.1, STEPS[i] + s], r: 0 })),
    ]),
    // The water side: the tank against the aqueduct's foot, its trough, the plumber's pipe on its trestles, the pot of lead, the clock.
    { id: 'tank', at: [54.7, 65.2], half: [1.85, 3.55], bulk: 3.7 },
    { id: 'trough', at: [52.25, 65.2], half: [0.6, 3.46], bulk: 0.6 },
    { id: 'pipes', at: [54.65, 70.25], half: [1.05, 1.65], bulk: 0.2 },
    { id: 'trestles', at: [52.48, 70.2], half: [0.22, 1.08], bulk: 0.9 },
    { id: 'melting-pot', at: [52.15, 71.7], r: 0.3 },
    { id: 'clock', at: CLOCK, r: 1.62 },
    { id: 'bench', at: [39.4, 33], half: [0.86, 0.22], yaw: 135 }, { id: 'bench', at: [45.2, 28.4], half: [0.86, 0.22], yaw: 300 },
    ...[[44.35, 22.35], [44.35, 5.65]].map((at) => ({ id: 'laurel', at, r: 0.4 })),
    // Behind the houses: a lantern post by the way, logs and charcoal, the garden's beds, the washing's poles, the masons' scaffold.
    ...[[38.9, 37], [49, 52.6], [48.2, 73.6], [44.7, 98]].map((at) => ({ id: 'lantern-post', at, r: 0.17 })),
    { id: 'logs', at: [39.42, 40.5], half: [0.84, 2.62], bulk: 1.3 },      // out to the eaves, which are at a visitor's head
    ...[[44.2, 69.3, 0.8], [44.2, 73.05, 0.95]].map(([x, z, long]) => ({ id: 'washing', at: [x, z], half: [0.14, long], only: 'day' })), { id: 'washing', at: [41.6, 71.6], half: [0, 0.6], only: 'day' },      // the sheets that hang lowest
    { id: 'washing-prop', from: [42.2, 72.45], to: [41.84, 72.39], r: 0.05 },      // up to a visitor's head; over it, it leans to the line
    ...[45, 90, 135].map((degrees) => ({ id: 'seat-lantern', at: seat(degrees - 4.2, 8.45), r: 0.24 })),      // on the seats' back wall, at a visitor's head on the last row
    { id: 'charcoal', at: [39.5, 44.6], r: 0.86 }, { id: 'chopping-block', at: [39.55, 46.45], r: 0.45 },
    { id: 'muse', at: [41.4, 150.45], half: [0.42, 0.75], bulk: 2.4 }, { id: 'altar', at: [41.5, 149.67], r: 0.26 }, { id: 'wheels', at: [34.3, 150.8], half: [2.1, 0.45], bulk: 1.1 }, { id: 'muse', at: [42.9, -32.75], half: [0.4, 0.4], bulk: 2.4 },
    { id: 'milestone', at: [46, 45.6], r: 0.24 },
    ...[10.4, 9.4].map((z) => ({ id: 'store-post', at: [30.05, z], r: 0.35 })), { id: 'frons-pier', at: [39.6, 10.6], r: 0.25 },      // behind the stage building and at its front: what the survey found standing there
    { id: 'crate', at: [39.15, 49.3], half: [0.32, 0.42], bulk: 0.5 }, { id: 'crate', at: [39.1, 72], half: [0.32, 0.44], bulk: 0.9 },
    ...[55.15, 59.85].map((z) => ({ id: 'bed', at: [41.9, z], half: [1.42, 1.77], bulk: 0.3 })),
    ...[[44.9, 55], [45.4, 55.7], [44.4, 62.9], [45.3, 63.3], [41.3, 63.6], [45.9, 60.7]].map((at) => ({ id: 'hen', at, r: 0.17, only: 'day' })),
    { id: 'barrow', at: [44.6, 58.6], half: [0.36, 0.98], yaw: 24, bulk: 0.7 },
    ...[41.6, 44.2].flatMap((x) => [67.4, 76.2].map((z) => ({ id: 'washing-pole', at: [x, z], r: 0.08 }))),
    { id: 'faggots', at: [39.32, 66.88], half: [0.64, 0.68], bulk: 0.9 },
    { id: 'rods', at: [39.04, 67.79], r: 0.17 },                      // tied in a bundle, on end against the wall
    { id: 'sacks', at: [39.2, 69.65], half: [0.62, 0.62], bulk: 0.7 },
    { id: 'scaffold', at: [55.35, 80.7], half: [0.75, 2.62], bulk: 2.4 },
    { id: 'mason-ladder', at: [53.95, 79.3], half: [0.62, 0.24] },
    { id: 'cut-stone', at: [53.2, 85.05], half: [0.56, 0.86], bulk: 0.9 }, { id: 'cut-stone', at: [52, 85.2], half: [0.5, 0.32], yaw: 50, bulk: 0.5 },
    ...[[54.6, 41], [55.6, 42.1], [52.6, 88.5], [31.5, 94], [53, 104], [54.2, 105], [30.8, 112], [36, 104.6], [33.4, 128], [50.6, 141], [51.9, 140.4], [54, 27], [33, 4], [32, 5.2], [52, -6], [55.2, 56.4], [30, -12], [28.7, 26.3], [39.4, 29.4], [33.2, 19], [30.9, 21.4], [43.9, 24.1], [48, 36], [41.1, 46.9]].map((at) => ({ id: 'bush', at, r: 0.6 })),
    { id: 'cut-stone', at: [36.45, 87.05], half: [0.56, 0.86], bulk: 0.9 }, { id: 'cut-stone', at: [37.9, 86.3], half: [0.5, 0.34], yaw: 48, bulk: 0.5 }, { id: 'cut-stone', at: [34.4, 90.6], half: [0.42, 0.28], yaw: 25, bulk: 0.4 },
    { id: 'poles', at: [39.6, 88.35], half: [0.76, 0.26], yaw: 12, bulk: 0.3 },
    ...[[30, -24], [40, -6], [53.5, 33], [40, 116]].map((at) => ({ id: 'pine', at, r: 0.45 })),
    ...[[50, 78], [50, 100]].map((at) => ({ id: 'cypress', at, r: 0.75 })),
    ...[[44, 51.5], [46, 134], [36, 146], [48, -20]].map((at) => ({ id: 'olive', at, r: 0.5 })),
  ],
  surfaces: [
    ...Array.from({ length: TIER.count }, (_, k) => ({ at: ODEON, ring: [TIER.first + TIER.tread * k, TIER.first + TIER.tread * (k + 1)], from: 0, to: 180, y: TIER.rise * (k + 1) })),
    { at: [(STAGE.x[0] + STAGE.x[1]) / 2, 14], half: [(STAGE.x[1] - STAGE.x[0]) / 2, 6.5], y: STAGE.y },
    ...STEPS.map((z) => ({ ramp: [[43.5, z, 0], [42, z, STAGE.y]], wide: 1.4 })),
    { at: [35.2, 19.1], half: [1.22, 0.5], y: 0.14 },                  // the slab before the players' house
  ],
  ways: [],
  via: [[36, 34.6], [36, 22.4], [35.2, 20.4], [44.2, 21.5], [44.2, 6.5], [44.2, 14], ...STEPS.flatMap((z) => [[44.1, z], [41, z]]), [46.8, 14], [54.4, 14], [52, 8], [52, 20], [46.4, 75]],      // the last between the washing and the lantern post
  nodes: [],
  hides: [{ ...HOUSE, top: [3.1, 3.1] }],                             // to its low eave
  cast: [
    one('player', [40.5, 12.7], 80, 'stand', 'east-actor', 'east-cat'),
    one('first-row', seat(25), inward(seat(25)), 'sit', 'east-first', 'east-badger'),
    one('second-row', seat(70), inward(seat(70)), 'sit', 'east-second', 'east-pup'),
    one('water-drawer', [52.36, 61.42], 4, 'stand', 'east-drawer', 'east-mouse'),
    one('pipe-joiner', [52.98, 70.18], 270, 'point', 'east-joiner', 'east-raccoon'),
    ...LISTENERS,
  ],
  things: [
    { id: 'fourth-mask', at: [42.0, 10.01], half: [0.35, 0.5], y: [0.1, 1.05] },
    { id: 'stage-columns', at: [39.65, 15.95], half: [0.35, 0.75], y: [1.15, 4.6], reach: 10, sign: { top: 3.4, side: 0.9 } },
    { id: 'lions', at: [52.6, 65.2], half: [0.95, 3.4], y: [0, 2.7], reach: 10, sign: { top: 2.85 } },
    { id: 'clock', at: CLOCK, half: [1.1, 1.1], y: [0.3, 2.5], reach: 9 },
    { id: 'players-store', at: [31.45, 10.35], half: [0.95, 2.65], y: [0, 2.5], reach: 8 },
  ],
  posts: {
    // The odeon: what is performed, and who watches.
    player: 'swift-was-the-fourth-binding',                           // one part, spoken word for word through another mask
    'fourth-mask': 'swift-was-the-fourth-binding',                    // the last of the four cut along the stage's front
    'stage-columns': 'clickhouse-with-python-and-r',                  // it keeps everything by the column
    'first-row': 'classifying-call-center-agents-genesys',            // who sits idle, who is all attention: judged by the row they are in
    'second-row': 'classifying-call-center-agents-genesys',
    'players-store': 'streamlining-sharepoint-with-python',           // a store with a place for each thing, carried in and carried out
    // The water: what is carried, joined, drawn and measured.
    lions: 'five-bullets-four-routes',                                // one stream in, four ways out
    'pipe-joiner': 'advanced-sql-techniques',                         // joins, by someone who makes them every day
    'water-drawer': 'salesforce-with-python-and-soql',                // a query that only draws, and never pours back
    clock: 'production-python-on-windows-task-scheduler',             // jobs run by the hour, and the hour written down twice
  },
  lamps: { odeon: 0.9, 'odeon-front': 1.5, 'odeon-cavea': 1.1 },
};