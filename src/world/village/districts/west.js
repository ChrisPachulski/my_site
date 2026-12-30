// The west and the north: behind the taverns, the fold, the ground round the back of the rotunda, and the town wall with the walk along
// its top. index.js beside this says what each entry is; world-models/town/layout.py, places.py and civic.py have the numbers, and for what
// stands here besides the plan world-models/town/districts/west.py (SPOTS, TOWERS, PEOPLE), which must agree with this.
const FOLD = [-47, 14];
export const WALK = { y: 6.52, stairs: [[-21.5, 150.35], [8, -32.4]], run: 8.32, landing: 2, wide: 1.6 };   // over the open ground; each stair's foot (districts/west.py STAIRS)
const [SOUTH_STAIR, NORTH_STAIR] = WALK.stairs;
const top = WALK.run + WALK.landing;
const every = (from, to, step) => Array.from({ length: Math.floor((to - from) / step) + 1 }, (_, i) => from + step * i);
const RAD = Math.PI / 180;
// A thing's place, [x, z, yaw], and from it a spot by its own measure: x to the right of its front as it looks out, z before it.
const spot = ([x, z, yaw], a, b) => [x + Math.cos(yaw * RAD) * a + Math.sin(yaw * RAD) * b, z - Math.sin(yaw * RAD) * a + Math.cos(yaw * RAD) * b];
const box = (id, place, a, b, half, more = {}) => ({ id, at: spot(place, a, b), half, ...(place[2] % 180 ? { yaw: place[2] } : {}), ...more });

const SPOTS = {
  crane: [-9, -23.5, 100], scaffold: [-5.489, -15.082, 200], lodge: [-1.2, -31.4, 0], kitCart: [4.7, -26.2, 205], board: [9.5, -27, 0], blocks: [-15.4, -30.4, 14],
  sand: [-9.2, -30.7, 0], drums: [15.4, -25, 20], boards: [20.6, -27.6, 80], drying: [-44.5, 60, 270], packing: [-39.7, 45, 270], well: [-43.4, 71.6, 20], coop: [-40.1, 52.2, 270],
  hayBarn: [-55.6, -5.2, 28], vineyard: [-51.5, 114, 0], mason: [-3.6, -26.4, 24], harvest: [-48, 88, 0],
};
const BEDS = [60.8, 64.3, 67.8, 71.3].map((z) => [-53.4, z]);
// The towers on the wall's town side: solid to the walk, a guard post on top. w along the wall, d out from it, deep: how far in a visitor may go.
const TOWER = { w: 5.2, d: 3.3, deep: 2.25 };
const WEST = [17, 84];                                                // the west wall's, along z
const NORTH = -30;
const SOUTH = -51.5;
const open = TOWER.w / 2 - 0.35;
const towers = [...WEST.map((z) => ({ at: [-62.2 + TOWER.d / 2, z], half: [TOWER.d / 2, TOWER.w / 2] })), { at: [NORTH, -33.2 + TOWER.d / 2], half: [TOWER.w / 2, TOWER.d / 2] }, { at: [SOUTH, 151.2 - TOWER.d / 2], half: [TOWER.w / 2, TOWER.d / 2] }];

// The flock by Office hours, the hatchlings after them: the same seven places in the fold.
const FLOCK = [
  [-49.7, 17.7, 250, 'ewe-graze', 'hatch-newt'], [-53.3, 15.4, 75, 'ewe-stand', 'hatch-ember'], [-51.7, 12.9, 200, 'ewe-graze', null], [-45, 10.2, 330, 'ewe-graze', null],
  [-47.4, 20, 20, 'ewe-stand', 'hatch-lop'], [-48, 12.2, 205, 'ewe-stand', 'hatch-moth'], [-44.4, 12.6, 150, 'ewe-graze', null],
];
// Where the seventh stood one lies asleep, curled up, and one drinks from a bowl the keeper has put down.
const MORE = [[-44.44, 12.48, 288, 'hatch-feeler'], [-43.15, 16.6, 48, 'hatch-antler'], [-48.376, 10.14, 30, 'hatch-ram'], [-39.05, 16.65, 72, 'hatch-hoopoe'], [-41.815, 17.48, 300, 'hatch-hatched']];
const UP = [[-48.376, 10.14, 0.634], [-39.05, 16.65, 1.14], [-41.815, 17.48, 1.05]];      // three of them at a visitor's eye: on a board over the trough, on a perch by the way in (ground.py small()), in the keeper's arm
const PERCH = [-40.1, 10.7];                                          // two bales, one on the other
const who = (day, night) => ({ day: { kind: 'roman', figure: day }, night: { kind: 'folk', figure: night } });
const nobody = (figure) => ({ kind: 'nobody', figure });
const person = (id, x, z, yaw, pose, day, night) => ({ id, at: [x, z], faces: spot([x, z, yaw], 0, 1), pose, verb: 'ask', keeper: null, ...who(day, night) });
const kept = (id, x, z, yaw, day, night) => ({ id, at: [x, z], faces: spot([x, z, yaw], 0, 1), pose: 'stand', verb: 'none', keeper: null, touch: true, day, night });      // asked nothing: it lives here, and takes a hand on it

// What is in the wall's arches and at its foot: world-models/town/polish/west/wall.py has the same (SPRINGS, SHRINES, WHEELS, SEATS, arch_u()).
const RUN = { w: (u) => [-62.2, u, 90], n: (u) => [u, -33.2, 0], s: (u) => [u, 151.2, 180] };
const arch = { w: (i) => 152 - (i + 0.5) * 6.2, n: (i) => -63 + ((i + 0.5) * 122) / 19, s: (i) => -63 + ((i + 0.5) * 53.4) / 8 };
const inArch = (id, half, list, bulk) => list.map(([run, i, along = 0]) => box(id, RUN[run](arch[run](i) + along), 0, half[1], half, { bulk }));
const FOOT = [
  ...inArch('spring', [1.0, 0.5], [['w', 16], ['n', 6]], 0.8), ...inArch('wall-shrine', [0.62, 0.17], [['w', 9], ['w', 24], ['n', 3], ['s', 4]], 2),
  ...inArch('wall-seat', [1.05, 0.22], [['w', 12], ['w', 20], ['n', 2], ['s', 3], ['w', 4]], 0.45), ...inArch('wheel', [0.52, 0.2], [['w', 8, 1.2], ['n', 2, 2.2], ['w', 22, -0.5]], 1),
];
// By each tower's door, in its own measure (wall.py tower()): a bench by the first and the third, a cask by the others.
const POSTED = [[-62.2, 17, 90], [-62.2, 84, 90], [-30, -33.2, 0], [-51.5, 151.2, 180]].map((place, k) => (k % 2 ? { id: 'cask', at: spot(place, 1.55, 3.72), r: 0.33 } : box('tower-seat', place, 1.52, 3.6, [0.72, 0.21])));
// The bushes of the open ground (ground.py SHRUBS): x, z and how broad each is. Its stems are what stops a visitor, not its leaves.
const SHRUBS = [
  [-57.5, 92, 1.1], [-56.4, 93.2, 0.9], [-37.6, 98.5, 1.2], [-39.4, 82.5, 1], [-38.6, 81.6, 0.8], [-58.4, 134, 1.2], [-46.5, 146, 1], [-45.4, 146.9, 0.8],
  [-33.5, 129, 1.2], [-32.6, 128, 0.8], [-31.5, 112, 1.1], [-24.5, -29.8, 1.1], [-25.8, -30.6, 1], [-44.5, -28, 1.2], [-43.3, -29.2, 1], [-55.5, -24, 1.3],
  [24.4, -30.8, 1.1], [-29.5, -9, 1], [-30.3, -10.1, 0.8], [24.5, -14, 1.1], [-40.4, 77.4, 0.9], [-58.8, 77.5, 1.1], [-37, 146.5, 1.1], [-53.8, 40.2, 1.1],
  [-52.9, 41.3, 0.9], [-31.8, 30.6, 0.9], [-29.4, 20.2, 0.9], [-55.8, 147.6, 1.2],
].map(([x, z, wide]) => ({ id: 'bush', at: [x, z], r: 0.72 * wide - 0.1 }));
// What is planted along the drum's foot (rotunda.py foot()), drift by drift: from and to in degrees from the south, and how far out it comes.
const PLANTED = [
  [53.7, 57.1, 16.5], [62.2, 68.4, 16.63], [73.1, 74.1, 16.67], [81.7, 82.3, 16.5], [95.5, 104.7, 16.69], [109.7, 113.1, 16.65],
  [120.9, 124.3, 16.5], [131.8, 143.8, 16.68], [154.5, 157.9, 16.5], [162.9, 174.6, 16.58], [185.3, 185.9, 16.5], [213.3, 236.2, 16.66],
  [241.4, 244.7, 16.55], [258.1, 258.7, 16.5], [269.4, 269.8, 16.51], [275, 275.4, 16.58], [283.3, 286.7, 16.5], [294.5, 303.4, 16.52],
].map(([from, to, out]) => ({ id: 'planted', at: [0, 0], arc: { r: (16 + out) / 2, from, to, half: (out - 16) / 2 } }));

export const west = {
  id: 'west',
  name: 'Along the wall',
  bounds: { x: [-64, 27.5], z: [-35, 153] },
  areas: [{ x: [-64, -27.5], z: [-35, 153] }, { x: [-27.5, 27.5], z: [-35, 13] }],      // its two arms, down the west side and round the back
  high: 14,
  solids: [
    ...[[-48.625, 101.375], [-40.625, 10.125]].map((at) => ({ id: 'snag', at, r: 0.12 })),      // quarter-metre spots the survey found a vine and a hurdle standing in (scripts/village/survey.mjs, through)
    { id: 'town-wall', at: [-63, 59], half: [0.9, 93.9] },
    { id: 'town-wall', at: [-2.4, -34], half: [61.4, 0.9] },
    { id: 'town-wall', at: [-36.4, 152], half: [26.8, 0.9] },
    ...towers.map(({ at, half }) => ({ id: 'wall-tower', at, half: [half[0] + 0.1, half[1] + 0.1] })),
    ...FOOT, ...POSTED, ...SHRUBS, ...PLANTED, { id: 'creeper', at: [-11.7, 18.35], half: [0.2, 0.8] }, { id: 'stone', at: [-33.65, -32.8], r: 0.2 },
    box('shed-bench', [-47, 2.5, 15], -1.86, 2.36, [0.64, 0.2]), { id: 'pail', at: spot([-47, 2.5, 15], -0.98, 2.46), r: 0.18 },
    ...WALK.stairs.map(([x, z]) => ({ id: 'wall-stair', at: [x + top / 2, z], half: [top / 2 + 0.03, WALK.wide / 2 + 0.03] })),
    { id: 'fence', at: FOLD, arc: { r: 8.6, from: 98.2, to: 441.8, half: 0.13 }, bulk: 1.1 },
    { id: 'hurdle', from: [-38.4, 12.8], to: [-36.07, 12.22], r: 0.06 },
    { id: 'trough', at: [-49, 10.5], half: [1.3, 0.45], yaw: 30, bulk: 0.6 },
    { id: 'hay', at: [-52.2, 9.6], r: 0.75 }, { id: 'hay', at: [-52.6, 10.6], r: 0.75 },
    { id: 'shed', at: [-47, 2.5], half: [2.8, 2.1], yaw: 15, bulk: 3.4 },
    { id: 'hay', at: PERCH, half: [0.62, 0.42], yaw: 27 }, { id: 'stool', at: [-40.95, 16.55], r: 0.2 }, { id: 'pail', at: spot([-40.95, 16.55, 25], 0.42, 0.1), r: 0.16 }, { id: 'pup-basket', at: [-42.95, 18.75], r: 0.38 },
    box('hay-barn', SPOTS.hayBarn, 0, 0, [3.65, 1.4], { bulk: 2.4 }), box('hay-bale', SPOTS.hayBarn, 1, 2.3, [0.7, 0.35]), box('hay-bale', SPOTS.hayBarn, 2.4, 2.7, [0.6, 0.6]), { id: 'hay-fork', at: spot(SPOTS.hayBarn, 0.22, 1.8), r: 0.25 },
    // The builders' yard behind the rotunda.
    box('crane', SPOTS.crane, 0, -1.25, [1.95, 2.35], { bulk: 4 }), box('crane-stone', SPOTS.crane, 0, 2.55, [0.64, 0.46]),
    ...[-1, 1].map((s) => ({ id: 'crane-stay', from: spot(SPOTS.crane, 3.05 * s, -5.35), to: spot(SPOTS.crane, 2.45 * s, -3.75), r: 0.1 })),
    box('scaffold', SPOTS.scaffold, 0, 0.75, [3.25, 0.95], { bulk: 6 }),
    box('lodge', SPOTS.lodge, 0, -0.62, [3.72, 0.92], { bulk: 3 }), ...[-3.5, 0, 3.5].map((x) => ({ id: 'lodge-post', at: spot(SPOTS.lodge, x, 1.39), r: 0.2 })),
    { id: 'brazier', at: [3.6, -28.7], r: 0.36 }, box('kit-cart', SPOTS.kitCart, 0, -0.1, [0.84, 1.15]), box('kit-cart', SPOTS.kitCart, 0, 1.6, [0.46, 0.75]),
    box('works-board', SPOTS.board, 0, 0.05, [1.36, 0.2]), box('stock', SPOTS.blocks, 0, 0, [2, 0.62]), box('stock', SPOTS.blocks, 1.9, 1.15, [0.55, 0.5]),
    { id: 'stock', at: [-9.2, -30.7], r: 1.3 }, { id: 'stock', at: spot(SPOTS.sand, -1.9, 0.9), r: 0.74 },
    { id: 'stock', at: spot(SPOTS.drums, 0, 0), r: 0.55 }, { id: 'stock', at: spot(SPOTS.drums, 1.25, 0.25), r: 0.55 }, box('stock', SPOTS.drums, 0.52, -1.15, [0.5, 0.56]), { id: 'stock', at: spot(SPOTS.drums, 2.35, -0.6), r: 0.72 },
    box('stock', SPOTS.boards, 0, 0, [1.8, 0.6]), { id: 'banker-stone', at: spot(SPOTS.mason, -0.01, 0.61), r: 0.42 }, { id: 'mason-lamp', at: spot(SPOTS.mason, -0.8, 0.5), r: 0.1, only: 'night' }, { id: 'stool', at: spot(SPOTS.lodge, -0.62, 0.62), r: 0.2 },
    // Behind the taverns.
    ...[0.75, -0.75].map((z) => box('drying-line', SPOTS.drying, 0, z, [3.68, 0.16], { bulk: 2 })), ...[-1, 1].flatMap((s) => [-1, 1].map((t) => ({ id: 'line-stay', from: spot(SPOTS.drying, 3.6 * s, 0.75 * t), to: spot(SPOTS.drying, 4.22 * s, 1.09 * t), r: 0.04 }))), { id: 'wash-tub', at: spot(SPOTS.drying, 2.62, 2.05), r: 0.56 }, { id: 'wash-basket', at: spot(SPOTS.drying, 1.2, 1.75), r: 0.38 },
    box('packing', SPOTS.packing, 0.1, 0.05, [2.1, 0.5]), box('packing', SPOTS.packing, -1.1, 1.0, [0.95, 0.4]), box('packing', SPOTS.packing, 0.95, 0.85, [0.75, 0.35]), { id: 'packing', at: spot(SPOTS.packing, -2.2, 0.6), r: 0.25 },
    { id: 'wall-ladder', at: [-38.9, 59.86], half: [0.3, 0.3] }, { id: 'wall-bench', at: [-38.9, 62.62], half: [0.3, 0.55] }, { id: 'packing', at: [-38.93, 49], half: [0.31, 0.42] },
    { id: 'woodpile', at: [-39.2, 65.4], half: [0.55, 1.85] }, { id: 'chopping-block', at: spot([-38.62, 65.4, 270], 0.45, 1.7), r: 0.36 }, { id: 'amphora', at: [-39.3, 69.3], r: 0.6 }, { id: 'amphora', at: [-39.2, 41.2], r: 0.5 },
    { id: 'well', at: spot(SPOTS.well, 0, 0), r: 1.12 }, { id: 'pail', at: spot(SPOTS.well, 1.3, 0.5), r: 0.42 }, box('coop', SPOTS.coop, 0, 0, [1.08, 0.98]), box('coop', SPOTS.coop, 0, 1.15, [0.18, 0.4]),
    ...BEDS.map((at) => ({ id: 'bed', at, half: [2.26, 1.01], bulk: 0.4 })),
    { id: 'fold-lamp', at: [-48.6, 13.6], r: 0.08 },
    { id: 'ladder', from: spot(SPOTS.harvest, 1.15, 1.75), to: spot(SPOTS.harvest, 0.8, 1.05), r: 0.27 }, { id: 'olive-basket', at: spot(SPOTS.harvest, -1.35, 1.5), r: 0.33 }, { id: 'olive-basket', at: spot(SPOTS.harvest, -2, 0.9), r: 0.29 }, { id: 'olive-basket', at: spot(SPOTS.harvest, 1.75, 0.6), r: 0.33 },
    ...[[[-59, 99.3], [-47.2, 99.3]], [[-45.4, 101], [-45.4, 112.4]], [[-45.4, 115.2], [-45.4, 128.6]], [[-45.4, 128.9], [-57.6, 128.9]]].map(([from, to]) => ({ id: 'field-wall', from, to, r: 0.27 })),
    ...[56.4, 63.4].map((z) => ({ id: 'line-post', at: [-45.9, z], r: 0.3 })),                  // the washing lines' end posts
    ...[-2, -1, 0, 1, 2].map((k) => ({ id: 'vines', from: [SPOTS.vineyard[0] + 2.3 * k, 101], to: [SPOTS.vineyard[0] + 2.3 * k, 127], r: 0.26 })),
    ...[[-40, -22], [-34, -2], [-58, 27], [-30, 100], [-52, 136]].map((at) => ({ id: 'pine', at, r: 0.45 })),
    ...[[-60, 40], [-60, 70], [-60, 100], [-60, 130], [-60, 6]].map((at) => ({ id: 'cypress', at, r: 0.75 })),
    ...[[-52, 52], [-48, 88], [-36, 118], [-44, 140], [-50, -12]].map((at) => ({ id: 'olive', at, r: 0.5 })),
  ],
  surfaces: [
    { at: PERCH, half: [0.12, 0.12], y: 0.9 }, ...UP.map(([x, z, y]) => ({ at: [x, z], half: [0.05, 0.05], y })),
    { at: [-63, 59], half: [0.88, 93.88], y: WALK.y },
    { at: [-2.4, -34], half: [61.4, 0.88], y: WALK.y },
    { at: [-36.4, 152], half: [26.8, 0.88], y: WALK.y },
    ...towers.map(({ at, half }) => ({ at, half, y: WALK.y })),
    ...WALK.stairs.flatMap(([x, z]) => [{ ramp: [[x, z, 0], [x + WALK.run, z, WALK.y]], wide: WALK.wide }, { at: [x + WALK.run + WALK.landing / 2, z], half: [WALK.landing / 2, WALK.wide / 2], y: WALK.y }]),
  ],
  // The wall's walk: up by the gate, along the south wall to its corner, up the west side, and along the north to the aqueduct; down
  // behind the rotunda; and in at each tower's guard post. Its edge is as far as anybody goes: nobody falls.
  ways: [{
    id: 'wall-walk',
    outline: [
      [SOUTH_STAIR[0] - 1.6, 149.55], [SOUTH_STAIR[0] + top, 149.55], [SOUTH_STAIR[0] + top, 151.12], [-9.95, 151.12], [-9.95, 152.2],
      [-63.2, 152.2], [-63.2, -34.2], [56, -34.2], [56, -33.12],
      [NORTH_STAIR[0] + top, -33.12], [NORTH_STAIR[0] + top, -31.6], [NORTH_STAIR[0] - 1.6, -31.6], [NORTH_STAIR[0] - 1.6, -33.16], [NORTH_STAIR[0] + WALK.run, -33.16], [NORTH_STAIR[0] + WALK.run, -33.12],
      [NORTH + open, -33.12], [NORTH + open, -33.2 + TOWER.deep], [NORTH - open, -33.2 + TOWER.deep], [NORTH - open, -33.12],
      [-62.12, -33.12],
      ...WEST.flatMap((z) => [[-62.12, z - open], [-62.2 + TOWER.deep, z - open], [-62.2 + TOWER.deep, z + open], [-62.12, z + open]]),
      [-62.12, 151.12], [SOUTH - open, 151.12], [SOUTH - open, 151.2 - TOWER.deep], [SOUTH + open, 151.2 - TOWER.deep], [SOUTH + open, 151.12],
      [SOUTH_STAIR[0] + WALK.run, 151.12], [SOUTH_STAIR[0] + WALK.run, 151.16], [SOUTH_STAIR[0] - 1.6, 151.16],
    ],
  }],
  via: [
    [-36, 34.6], [-36, 20], [-36, 14.2], [-39.5, 14], [-43, 14.2], [-46.4, 16.2], [-50, 16], [-24, 6], [-19, -8], [0, -20], [19, -8], [21, 8],
    [0.2, -27.8], [4.2, -30.4], [4.4, -32.4], [-13, -27.6], [-42, 45], [-42.2, 58], [-47.4, 60], [-42, 68], [-57.4, 61], [-46.5, 97],
    ...WALK.stairs.flatMap(([x, z]) => [[x - 1.2, z], [x + 2, z], [x + 6, z], [x + WALK.run + 1, z]]),
    ...every(-60, -12, 6).map((x) => [x, 151.66]), ...every(-30, 150, 6).map((z) => [-62.66, z]), ...every(-60, 54, 6).map((x) => [x, -33.66]),
    [-12.2, 151.66], [-62.66, 151.66], [-62.66, -33.66], [17.3, -33.66], ...WEST.map((z) => [-61, z]), [NORTH, -32], [SOUTH, 150],
  ],
  nodes: [],
  hides: [],
  // People first: the shader gives the first of a district's figures a shadow of their own (material.js, BODIES). The flock's is in the model.
  cast: [
    person('shepherd', -41.7, 17.3, 300, 'stand', 'shepherd', 'goat-keeper'),
    person('mason', -3.6, -26.4, 24, 'strike', 'mason', 'boar-mason'),
    person('clerk', 10.95, -26.5, 285, 'point', 'clerk', 'fox-clerk'),
    person('laundress', -45.68, 59.05, 90, 'stand', 'laundress', 'mouse-laundress'),
    person('lookout', -49.95, 150.25, 63, 'stand', 'lookout', 'cat-watch'),
    { ...kept('pup-red', -42.95, 18.75, 120, { kind: 'roman', figure: 'pup-red' }, nobody('hatch-ember')), touch: false, stirs: true },         // F reads what their basket has to tell,
    { ...kept('pup-black', -42.3, 18.2, 215, { kind: 'roman', figure: 'pup-black' }, nobody('hatch-ember')), touch: false, stirs: true },       // so they wag at whoever comes up
    person('treader', -10.083, -23.309, 100, 'hold', 'treader', 'badger-treader'),
    ...FLOCK.map(([x, z, yaw, day, night], k) => kept('flock-' + (k + 1), x, z, yaw, { kind: 'roman', figure: day }, night ? { kind: 'folk', figure: night } : nobody('hatch-ember'))),
    ...MORE.map(([x, z, yaw, night]) => kept(night, x, z, yaw, nobody('ewe-stand'), { kind: 'folk', figure: night })),
    kept('hatch-gate', ...PERCH, 80, nobody('ewe-stand'), { kind: 'folk', figure: 'hatch-quartz' }),
  ],
  things: [
    { id: 'pups', at: [-42.75, 18.6], half: [0.6, 0.5], y: [0, 0.5] },      // after hours, the eggs
    { id: 'hay-barn', at: spot(SPOTS.hayBarn, 0, 0), half: [3.4, 2.4], y: [0, 2.6], reach: 9, sign: { top: 2.4, side: 0 } },
    { id: 'crane', at: spot(SPOTS.crane, 0, -1.4), half: [2.2, 1.3], y: [0, 4.4], reach: 10, sign: { top: 2.6, side: 3.2 } },
    { id: 'lodge', at: [-1.2, -31.5], half: [3.6, 1.4], y: [0.3, 2.6], reach: 8, sign: { top: 1.9 } },
    { id: 'kit-cart', at: [4.7, -26.2], half: [0.95, 1.2], y: [0, 2.3], reach: 8 },
    { id: 'works-board', at: [9.5, -27], half: [1.3, 0.25], y: [0.7, 2.5], reach: 9 },
    { id: 'linen', at: [-44.5, 60], half: [1.1, 3.6], y: [0.6, 2.05], reach: 9, sign: { top: 2.15 } },
    { id: 'packing', at: spot(SPOTS.packing, 0, 0.3), half: [0.9, 2.1], y: [0, 1.5], reach: 8 },
  ],
  posts: {
    shepherd: 'pet-shop-monitoring-with-r',                          // he keeps count of a litter: whose eye is on a fourth dachshund
    pups: 'pet-shop-monitoring-with-r',
    'hay-barn': 'bash-fun-download-organizer',                       // a bay for each day's hay, and today's left where it fell
    crane: 'autonomous-research-loop',                               // round and round until the stone sits true
    treader: 'autonomous-research-loop',
    lodge: 'r-and-python-comprehensive-setup',                       // two trades' benches laid out side by side
    mason: 'r-and-python-comprehensive-setup',
    'kit-cart': 'bash-fun-mac-sync-setup',                           // the whole kit, packed to start again on bare ground
    'works-board': 'streamlining-smartsheet-with-smartsheet-utils',  // rows and columns anybody can fill in
    clerk: 'streamlining-smartsheet-with-smartsheet-utils',          // and who reads them off
    linen: 'r-vs-python-google-sheets',                              // two ways to hang the same sheets
    laundress: 'r-vs-python-google-sheets',
    packing: 'r-vs-python-package-management',                       // crates in squares beside a bundle: two ways to pack
    lookout: 'traffic-flow-python-sql',                              // counts who comes along the road
  },
  lamps: { 'flock-shade': 0.12, cresset: 1.4, 'wall-lamp': 2.6, 'tower-own': 2.2, 'post-day': 4, 'wall-stair': 2, 'wall-dress': 1.0, 'drum-dress': 1.25, crane: 3.2, scaffold: 3.6, lodge: 2.2, 'lodge-day': 6.5, brazier: 0.9, 'works-board': 1.3, 'kit-cart': 0.6, drying: 1.1, well: 1.6, 'hay-barn': 2.4, fold: 4.0, 'kitchen-bed': 1.8, 'kitchen-bed-0': 1.8, 'back-wall': 2, vineyard: 3.0, harvest: 2.4, 'west-small': 2.4, 'crook-light': 1.1 },
};
