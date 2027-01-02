// The south: the street (the cardo) from the forecourt to the gate, its houses, the walled garden, the dovecote. index.js
// beside this says what each entry is; world-models/town/layout.py has the numbers.
import { CROSSING } from '../plan.js';

// Where the children run with their hoop: up the street and down it, both ways between the stones of its crossing (CROSSING).
const ROUND = [[0.7, 102.6], [0.72, 116], [0.72, 120], [0.95, 134], [1.5, 134.2], [1.5, 121.4], [0.84, 119.6], [0.84, 116.4], [1.4, 114.6], [1.4, 102.4]];
// The birds in the cages by the post: x, the cage's floor (the town's ground is at -0.45), z and which way, radians.
const CAGED = [[-6.21, -0.436, 145.41, 0.7], [-6.11, -0.436, 144.91, 2.97], [-6.16, -0.029, 145.24, 5.9]];
const HOUSES = [
  { id: 'domus', at: [-12.3, 110.5], half: [8, 8.5], top: [10.6, 7.5] },
  { id: 'insula-west', at: [-11.3, 128.5], half: [7, 7.5], top: [10.6, 7.5] },
  { id: 'insula-east', at: [11.3, 108.4], half: [7, 7.5], top: [10.6, 7.5] },
  { id: 'gate-house', at: [9.8, 144.6], half: [5.5, 5.5], top: [7.5, 7.5] },
];
const GARDEN = { at: [15.7, 128], half: [10, 9.5] };
const inGarden = (x, z) => [GARDEN.at[0] + x, GARDEN.at[1] + z];
const who = (figure) => ({ day: { kind: 'roman', figure: figure + '-d' }, night: { kind: 'folk', figure: figure + '-n' } });

export const south = {
  id: 'south',
  name: 'The street',
  bounds: { x: [-27.5, 27.5], z: [91, 156] },
  high: 17,
  solids: [
    ...[[3.875, 104.375], [-3.875, 131.375]].map((at) => ({ id: 'snag', at, r: 0.12 })),      // quarter-metre spots the survey found something of the street standing in (scripts/village/survey.mjs, through)
    ...HOUSES.map(({ id, at, half }) => ({ id, at, half })),
    { id: 'dovecote', at: [-9.6, 143], half: [3.2, 3.2], bulk: 10 },
    ...[-1, 1].flatMap((s) => [
      { id: 'gate-tower', at: [6.2 * s, 152], half: [3.65, 4.1] },
      { id: 'gate-jamb', at: [2.45 * s, 149.6], half: [0.2, 0.65] },
    ]),
    { id: 'portcullis', at: [0, 152.3], half: [2.6, 0.12] },
    // The awnings' poles stand in the road, by Office hours, two of them 0.66 m apart where two awnings meet: no thicker than drawn, so that one walks between.
    ...[[2.03, 104.98], [2.03, 108.07], [2.03, 108.73], [2.03, 111.82], [2.03, 112.48], [2.03, 115.57], [-2.03, 115.93], [-2.03, 118.67], [-2.03, 128.83], [-2.03, 131.92]].map((at) => ({ id: 'awning-pole', at, r: 0.02, only: 'day' })),
    { id: 'cart', at: [-1.2, 117.25], half: [0.85, 1.75] }, { id: 'draught', at: [-1.2, 115.1], half: [0.42, 0.72], bulk: 1.1 },
    { id: 'amphora', at: [-5, 97], r: 0.5 }, { id: 'amphora', at: [5, 99.6], r: 0.6 }, { id: 'amphora', at: [4.9, 117.2], r: 0.3 }, { id: 'amphora', at: [-5, 137], r: 0.38 },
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
    ...[[24.72, 126.38], [24.72, 129.62], [21.05, 130.05]].map((at) => ({ id: 'lemon', at, r: 0.3 })),
    // What stands out along the street's walls (south_street.py).
    { id: 'card-tray', at: [-3.62, 104.1], half: [0.42, 0.8] }, { id: 'card-slate', at: [-3.8, 102.92], half: [0.2, 0.34] },
    { id: 'cradle', at: [-3.82, 108.25], half: [0.32, 0.46] }, { id: 'laurel', at: [-4.0, 112.02], r: 0.24 }, { id: 'laurel', at: [-4.0, 108.98], r: 0.24 },
    { id: 'crates', at: [3.95, 107.77], half: [0.32, 1.1] }, { id: 'baskets', at: [3.97, 112.33], half: [0.28, 0.56] }, { id: 'baskets', at: [-3.97, 118.15], half: [0.28, 0.88] },
    { id: 'crates', at: [-3.96, 121.57], half: [0.36, 0.42] }, { id: 'basket', at: [-3.98, 128.5], r: 0.27 }, { id: 'basket', at: [-3.96, 132], r: 0.27 },
    { id: 'bid-urn', at: [-3.55, 120.05], half: [0.34, 0.34] }, { id: 'bid-basket', at: [-3.43, 119.43], r: 0.27 }, { id: 'drapery', at: [-3.92, 134.1], half: [0.29, 1.46] },
    ...[[-5, 120.3], [4.86, 117.95], [-5.15, 138.35]].map((at) => ({ id: 'barrel', at, r: 0.32 })), { id: 'crate', at: [4.72, 137.9], half: [0.4, 0.34] }, { id: 'crate', at: [-5.35, 119.35], half: [0.4, 0.34] },
    ...[[-4.22, 102.05], [-4.22, 118.95], [-4.22, 121.05], [-4.22, 135.95], [4.22, 100.95], [4.22, 115.85], [4.22, 139.15]].map((at) => ({ id: 'guard-stone', at, r: 0.18 })),
    { id: 'crier-block', at: [3.05, 103.3], half: [0.35, 0.35] },
    // Between the piazza and the first house: the fingerpost and a lamp's stone. Nothing solid stands nearer the piazza than this district's bounds.
    { id: 'fingerpost', at: [3.05, 90.6], r: 0.14 }, { id: 'lamp-stone', at: [5.3, 90], r: 0.16 },
    { id: 'lamp-post', at: [12.6, 97.7], r: 0.17 }, { id: 'lamp-post', at: [-8.6, 97.4], r: 0.17 },    // The watch's fire, its bench, its split wood and its water; the gardener's bench and can at one end of the walk, the barrow at the other.
    { id: 'fire-basket', at: [-7.05, 147.42], r: 0.28 }, { id: 'watch-bench', at: [-8.45, 147.5], half: [0.76, 0.2] }, { id: 'split-wood', at: [-9.95, 147.62], half: [0.52, 0.25] }, { id: 'bucket', at: [-7.62, 147.02], r: 0.17 },
    { id: 'potting-bench', at: inGarden(0, -8.62), half: [0.82, 0.34] }, { id: 'can', at: inGarden(0.62, -8.0), r: 0.16 }, { id: 'barrow', at: inGarden(-0.15, 8.42), half: [0.95, 0.34] },
    { id: 'toll-table', at: [3.36, 144.75], half: [0.35, 0.73] }, { id: 'toll-chest', at: [3.62, 143.35], half: [0.27, 0.41] }, { id: 'toll-bar', at: [2.42, 146.27], half: [0.29, 0.24] },
    { id: 'spear-rack', at: [-4.95, 147.55], half: [1.25, 0.35] }, { id: 'spear-rack', from: [-3.55, 146.85], to: [-4.6, 147.3], r: 0.4 }, { id: 'news-bench', at: [5.33, 122.4], half: [0.26, 1.7] }, { id: 'paint-bench', at: [5.39, 136], half: [0.2, 0.65] }, { id: 'ivy', at: [4.2, 101.4], r: 0.3 }, { id: 'cages', at: [-6.16, 145.0], half: [0.32, 0.72] }, { id: 'ladder', at: [-5.85, 144.9], half: [0.14, 0.26] },
  ],
  surfaces: [
    { at: [0, 115.55], half: [2.2, 35.95], y: 0.03 },
    ...[-1, 1].map((s) => ({ at: [3.25 * s, 115.55], half: [1.05, 35.95], y: 0.14 })),
    { at: GARDEN.at, half: [9.5, 9], y: 0.02 },
    ...[-1, 1].map((s) => ({ at: [2.4 * s, 151.08], half: [0.21, 0.78], y: 0.14 })),      // the step before each of the gate's towers
    ...[118, 140].flatMap((z) => CROSSING.map(([x, half]) => ({ at: [x, z], half: [half, 0.42], y: 0.25 }))),
  ],
  ways: [],
  via: [[0, 93], [0, 98], [0.9, 112], [0.9, 115.2], [0.9, 118.5], [3.4, 128], [7.4, 128], [0, 148], [0, 151], ...[-8.95, 8.95].flatMap((x) => [-2, 2].map((z) => inGarden(x, z))), ...[-2, 2].flatMap((z) => [-2.45, 2.45].map((x) => inGarden(x, z))), inGarden(-2.45, 0), inGarden(2.45, 0), inGarden(7, 0)],
  nodes: [[-3.2, 110.5], [3.8, 128], [-5.6, 143], [0, 150.6]],
  hides: [...HOUSES.map(({ at, half, top }) => ({ at, half, top })), { at: [-9.6, 143], half: [3, 3], top: [9.4, 9.4] }, ...[-1, 1].map((s) => ({ at: [6.2 * s, 152], half: [3.5, 3.9], top: [12, 12] })),
    { at: inGarden(0, -9.25), half: [9.9, 0.2], top: [2.6, 2.6] }, { at: inGarden(0, 9.25), half: [9.9, 0.2], top: [2.6, 2.6] }, { at: inGarden(9.75, 0), half: [0.2, 9.4], top: [2.6, 2.6] }, ...[-1, 1].map((s) => ({ at: inGarden(-9.75, 6 * s), half: [0.2, 3.2], top: [2.6, 2.6] }))],      // the garden's walls hide its beds from the street
  // Who is met here: south_people.py makes them, at the same places (tests/unit/village-south.test.mjs).
  cast: [
    { id: 'crier', at: [3.05, 103.3], faces: [0, 100.2], pose: 'stand', verb: 'ask', keeper: null, ...who('crier') },
    { id: 'mother', at: [-3.45, 111.75], faces: [0, 109.6], pose: 'stand', shade: 0.3, verb: 'ask', keeper: null, ...who('mother') },
    { id: 'gardener', at: [21.75, 129.7], faces: [21.05, 130.05], pose: 'point', shade: 0.4, verb: 'ask', keeper: null, ...who('gardener') },
    { id: 'sleeper', at: [24.7, 128], faces: [20, 128], pose: 'sit', verb: 'ask', keeper: null, ...who('sleeper') },
    { id: 'postmaster', at: [-5.35, 141], faces: [0, 138.6], pose: 'stand', shade: 0.5, verb: 'ask', keeper: null, ...who('post') },
    { id: 'toll-taker', at: [4.1, 144.75], faces: [0, 144.75], pose: 'sit', verb: 'ask', keeper: null, ...who('toll') },
    { id: 'gate-guard', at: [-3.35, 146.6], faces: [0, 142], pose: 'stand', shade: 0.3, verb: 'ask', keeper: null, ...who('guard') },
    // Nobody to ask (south_people.py, COMPANY): at the tray, by the wall, the carter, his beast, and three that go up and down, whose at is the cart (figures.js, walk()).
    { id: 'buyer', at: [-3.72, 105.42], faces: [-3.62, 104.1], pose: 'point', shade: 0.3, verb: null, keeper: null, ...who('buyer') },
    { id: 'sheller', at: [-3.74, 107.02], faces: [0, 106.2], pose: 'sit', shade: 0, verb: null, keeper: null, ...who('sheller') },
    { id: 'carter', at: [-0.56, 115.14], faces: [-0.56, 118], pose: 'sit', shade: 0.4, verb: null, keeper: null, ...who('carter') },
    { id: 'draught', at: [-1.2, 115.74], faces: [-1.2, 110], pose: 'stand', shade: 0.6, verb: null, keeper: null, touch: [[-0.1, 0.42], [0.42, 0.30], [0.80, 0.26]], turn: [-0.3, 1.15], day: { kind: 'roman', figure: 'donkey' }, night: { kind: 'folk', figure: 'beetle' } },
    { id: 'carrier', at: [-1.2, 117.25], faces: [-1.2, 118], pose: 'walk', robe: true, verb: null, keeper: null, pace: 0.85, from: 4, free: ['L'], path: [[2.95, 105.6], [2.95, 138.4], [2.6, 138.4], [2.6, 105.6]], ...who('carrier') },
    { id: 'hooper', at: [-1.2, 116.4], faces: [-1.2, 118], pose: 'walk', verb: null, keeper: null, pace: 2.1, robe: 'night', from: 6, free: ['L'], path: ROUND, ...who('hooper') },
    { id: 'chaser', at: [-1.2, 118.2], faces: [-1.2, 119], pose: 'walk', verb: null, keeper: null, pace: 2.1, robe: 'night', from: 3.2, behind: 2.8, path: ROUND, ...who('chaser') },
    // The post's doves by Office hours, the piazza's pigeon in white, fawn and slate: six about the grain, and three in their cages (gate.py birds(), whose places these are). at is in the dovecote's own footprint.
    ...[['doves-1', { flock: [0, 3], coats: [4, 5, 1] }], ['doves-2', { flock: [3, 3], coats: [0, 4, 4] }], ['doves-caged', { flock: [0, 3], coats: [1, 4, 5], perch: CAGED }]].map(([id, more]) => ({ id, at: [-6.6, 144.6], faces: [-5.6, 144.6], pose: 'flock', verb: null, keeper: null, about: 0.95, roosts: [[-4.5, 144.4], [-14, 138], [-16.25, 146], [-22.5, 133.5]], ...more, day: { kind: 'birds', figure: 'pigeon' }, night: { kind: 'nobody', figure: 'beetle' } })),
  ],
  things: [
    { id: 'card-tray', at: [-3.62, 104.1], half: [0.45, 0.85], y: [0.6, 1.25] },
    { id: 'bid-urn', at: [-3.55, 120.05], half: [0.36, 0.36], y: [0, 1.75] },
    { id: 'news-board', at: [5.55, 122.4], half: [0.2, 1.7], y: [0.75, 2.3] },
    { id: 'notices', at: [5.58, 133.9], half: [0.2, 1.9], y: [0.6, 2.3] },
    { id: 'drapery', at: [-3.95, 134.1], half: [0.35, 1.6], y: [0.6, 2.4], sign: { top: 1.6 } },
  ],
  posts: {
    crier: 'social-advertising-automation-python-sql',                  // his whole trade is telling the street
    mother: 'baby-hospital-tour-r-docker',                              // a child of a few days, and the cradle by the door
    gardener: 'revenue-optimization-with-r',                            // cuts back to get more fruit
    sleeper: 'r-vs-python-lazy-evaluation',                             // does nothing until it has to
    postmaster: 'r-twitter-automation',                                 // sends the birds out, the same round every day
    'toll-taker': 'r-for-client-revenue-analytics',                     // who came, what each paid, who stopped coming
    'gate-guard': 'automating-microsoft-365-without-azure',             // the way in that needs nobody's pass
    'card-tray': 'trading-card-market-analytics-r',                     // cards for sale, and a slate of which are up
    'bid-urn': 'rtb-win-rate-analysis',                                 // sealed offers, one wins
    'news-board': 'mtgban-newspaper-updater',                           // the day's news, painted over each morning
    notices: 'advertising-analytics-with-r',                            // two advertisements side by side
    drapery: 'product-level-analysis-with-r',                           // every length with its own tag
  },
  lamps: { 'south-backs': 4, 'garden-crooks': 0.5, 'garden-dark': 2.3, 'garden-low': 1 },                 // two posts on black grass; what hangs a metre from an urn and two walls
};
