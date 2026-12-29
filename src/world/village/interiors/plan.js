// The insides a visitor can walk into, as the walk, the aim and the checks need them. Plain data: node reads it too. It imports the catalogue alone, for the library's shelves.
// world-models/town/interiors/rooms.py is the same rooms for the models, and scripts/check-interior.mjs holds the two together.
//
// Metres in the room's own frame (src/world/shell.js): [x, z] on the ground, +x east, +z south; heights are over the ground there.
//
//   name      what the place is called while a visitor is in it
//   project   src/content/projects.js's id, the project the building stands for
//   district  the district it is in (districts/), where that is not the forecourt: its door is in that district's files, and nothing of it is asked for
//             before they stand
//   near      how close to the door a visitor comes before anything of the inside is fetched. At the walk's 9 m/s, NEAR is
//             1.6 s away from it, in which 350 kB arrive over 2 MB/s and are built; from the middle of the piazza (x 0) it is 26.6 m off,
//             so whoever only passes through the town asks for none of it
//   door      its opening: front, the wall's outer face; inner, its inner face, where the leaves hinge; mid, w: its middle and width;
//             out: which way is out of it, [x, z]; open: how close the visitor is when its leaves swing; wide: how far each goes, degrees, where a wall
//             is in its way (170 without it)
//             square: a lintel over it, not an arch, at h. leaf: the paint its bronze has in the room's light (paints.js), if not bronze
//   floor     how far its floor is over the ground outside (0 if not said). Every other height here is over that floor
//   room      x and z between its walls; top: under its ridge
//   box       the building round it, which nothing outdoors is asked through
//   windows   what else is seen through: [z from, z to, y from, y to] in the front
//   solids    what stands in it, as plan.js PROPS has them (only: 'day' or 'night', there in that register alone)
//   things    what is asked or worked in it, as plan.js THINGS has them. work: what the sign says it will do; post: what it opens
//             (src/lib/catalog.js), at once, or once it has been worked; verb: one word for working it, as the HUD puts it by the F key
//             (WalkHud.jsx; without one it reads Work)
//   way       where something stands before the door: the places, [x, z], a visitor comes by from the piazza, for the checks
import { CATALOG } from '../../../lib/catalog.js';

export const NEAR = 14;

// The library's eight cupboards, clockwise from the right hand of whoever comes in: at, the middle of its foot on the wall; out, the way it looks. Each keeps the
// posts about one subject, a scroll a post, in the order of the catalogue. A post is where its slug says, or else where the first of the
// subjects whose word is among its categories is: a new one finds a place by itself.
export const BAYS = [
  { at: [-22, 82.65], out: [1, 0] }, { at: [-22, 85.38], out: [1, 0] }, { at: [-22, 88.1], out: [1, 0] }, { at: [-19.3, 90.6], out: [0, -1] },
  { at: [-12.7, 90.6], out: [0, -1] }, { at: [-10, 88.1], out: [-1, 0] }, { at: [-10, 85.38], out: [-1, 0] }, { at: [-10, 82.65], out: [-1, 0] },
];
export const SUBJECTS = [
  { name: 'Agents at work', word: /Claude|Codex|Herdr|AI/, has: ['four-terminals-four-sounds'] },
  { name: 'Emerald Exchange', word: /Plex|tvOS|Swift/, has: ['the-model-was-a-coin-flip', 'emerald-exchange-household', 'emerald-exchange-becomes-the-player'] },
  { name: 'Proof', word: /Epistemology|Philosophy|Evals/, has: ['math-correctness-first-mortgage-ops'] },
  { name: 'House and family', word: /Family|Genealogy|Home/, has: ['baby-hospital-tour-r-docker', 'pet-shop-monitoring-with-r'] },
  { name: 'Cards and games', word: /MTG|Blockchain|Games/, has: ['every-card-owned', 'card-kingdom-api-analysis', 'mtgban-newspaper-updater', 'journeys-end-buying-support', 'inventory-acquisition-google-sheets'] },
  { name: 'Ports and set-ups', word: /Rust|arm64|Bash|macOS/, has: ['r-and-python-comprehensive-setup', 'r-vs-python-package-management'] },
  { name: 'Python at the office', word: /Microsoft|Smartsheet|Salesforce|Genesys|SharePoint|Gmail|Windows/, has: [] },
  { name: 'R, SQL and data', word: /./, has: [] },
];
const FIRST = [3, 5, 4, 1, 2, 6, 0, 7];                               // which subject's word is looked for first: the narrow ones before the wide
export const COLUMNS = 5;                                             // places in a row, and how high the middle of each row is
export const ROWS = [1.82, 1.46, 1.10];
export const STEP = 0.42;
export const subjectOf = ({ slug, cats }) => { const own = SUBJECTS.findIndex((s) => s.has.includes(slug)); return own >= 0 ? own : FIRST.find((k) => SUBJECTS[k].word.test(cats)); };
export const SHELVED = SUBJECTS.map((_, k) => CATALOG.filter((p) => subjectOf(p) === k));
// Where the n-th place of a cupboard is, its front: right as the visitor sees it, along the wall.
export const placeOf = (bay, n) => { const { at, out } = BAYS[bay]; const u = ((n % COLUMNS) - (COLUMNS - 1) / 2) * STEP; return [at[0] + out[0] * 0.44 + out[1] * u, ROWS[Math.floor(n / COLUMNS)], at[1] + out[1] * 0.44 - out[0] * u]; };
const SCROLLS = SHELVED.flatMap((posts, bay) => posts.slice(0, COLUMNS * ROWS.length).map((p, n) => {
  const [x, y, z] = placeOf(bay, n);
  return { id: 'library-scroll-' + p.slug, kind: 'library-scroll', bay, n, at: [x, z], half: BAYS[bay].out[0] ? [0.07, 0.2] : [0.2, 0.07], y: [y - 0.17, y + 0.17], reach: 4.5, off: 1.5, sign: { top: y + 0.24 }, post: p.slug };
}));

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
      { id: 'pail', at: [34.08, 46.93], r: 0.17 },
      { id: 'herakles', at: [32.95, 47.95], half: [0.2, 0.2] },
      { id: 'stool', at: [31.55, 39.75], r: 0.2 },
    ],
    things: [
      { id: 'smithy-mould', at: [31.0, 47.75], half: [0.95, 0.55], y: [0.2, 1.9], reach: 5, sign: { top: 2.0 }, verb: 'pour', work: { day: 'Pour the bronze', night: 'Pour the bronze' }, post: 'a-rosetta-in-reverse' },
      { id: 'smithy-bellows', at: [35.2, 41.2], half: [0.9, 0.9], y: [0, 1.6], reach: 5, sign: { top: 1.7 }, verb: 'blow', work: { day: 'Work the bellows', night: 'Wake the forge drake' } },
      { id: 'smithy-anvil', at: [32.0, 43.55], half: [0.5, 0.5], y: [0.4, 1.35], reach: 4.5, sign: { top: 1.5 }, verb: 'strike', work: { day: 'Strike the iron', night: 'Strike the iron' } },
      { id: 'smithy-balance', at: [29.9, 41.3], half: [0.4, 0.7], y: [0.7, 2.1], reach: 4.5, sign: { top: 2.15 }, verb: 'weigh', work: { day: 'Weigh the copy against the original', night: 'Weigh the copy against the original' }, post: 'a-rosetta-in-reverse' },
    ],
  },
  {
    id: 'tavern', name: 'The tavern', project: 'grandline', near: NEAR,
    door: { front: -26.6, inner: -27.1, mid: 46.95, w: 3.0, h: 3.65, spring: 2.15, out: [1, 0], open: 12 },
    room: { x: [-34.6, -27.12], z: [43.15, 50.75], top: 3.92 },
    box: { x: [-38.6, -26.6], z: [42.7, 51.2] },
    windows: [],
    way: [[-10.6, 48.4], [-18.4, 48.2], [-20.6, 45.0], [-24.6, 45.4]],
    solids: [
      { id: 'leaf-north', at: [-27.2, 44.68], half: [0.12, 0.77] },
      { id: 'leaf-south', at: [-27.2, 49.22], half: [0.12, 0.77] },
      { id: 'table', at: [-31.05, 46.95], r: 0.82 },
      { id: 'chair-south', at: [-31.0, 48.26], half: [0.27, 0.32] },
      { id: 'chair-north', at: [-31.08, 45.67], half: [0.27, 0.32] },
      { id: 'cabinet', at: [-34.33, 46.95], half: [0.29, 1.72] },
      { id: 'desk', at: [-31.05, 43.44], half: [1.2, 0.3] },
      { id: 'counter', at: [-31.8, 50.42], half: [1.8, 0.4] },
      { id: 'keg', at: [-29.43, 50.3], half: [0.34, 0.45] },
      { id: 'bench-north', at: [-34.35, 44.06], half: [0.25, 0.82] },
      { id: 'bench-south', at: [-34.35, 49.52], half: [0.25, 0.82] },
      { id: 'jars', at: [-27.98, 43.5], half: [0.78, 0.35] },
      { id: 'crates', at: [-27.8, 50.42], half: [0.68, 0.33] },
    ],
    things: [
      { id: 'tavern-hand', at: [-31.05, 47.42], half: [0.42, 0.3], y: [0.7, 1.25], reach: 4.5, off: 1.8, sign: { top: 1.5, side: 0.75 }, verb: 'lift', work: { day: 'Lift a tablet: what may be played rises with it', night: 'Lift a card: what may be played rises with it' } },
      { id: 'tavern-cabinet', at: [-34.3, 46.95], half: [0.3, 1.65], y: [0.5, 3.0], reach: 5, off: 2.6, sign: { top: 3.15 }, verb: 'turn', work: { day: 'Turn every tablet over', night: 'Turn every card over' }, post: 'every-card-owned' },
      { id: 'tavern-deck', at: [-31.05, 43.3], half: [1.1, 0.15], y: [0.8, 2.4], reach: 5, off: 2.4, sign: { top: 1.9, side: 1.75 }, verb: 'add', work: { day: 'Add a tablet to the deck', night: 'Add a card to the deck' } },
      { id: 'tavern-jar', at: [-32.45, 50.4], half: [0.65, 0.4], y: [0.85, 1.4], reach: 4.5, off: 1.8, sign: { top: 1.30, side: 0.8 }, verb: 'ladle', work: { day: 'Ladle out the hot wine', night: 'Ladle out the hot wine' } },
    ],
  },
  {
    id: 'assay', name: 'The assay room', project: 'research-loop', near: NEAR,
    door: { front: -26.6, inner: -27.1, mid: 71.6167, w: 3.0, h: 3.65, spring: 2.15, out: [1, 0], open: 12, wide: [170, 128] },
    room: { x: [-34.1, -27.12], z: [67.45, 74.15], top: 3.92 },
    box: { x: [-38.6, -26.6], z: [67.0, 74.7] },
    windows: [],
    solids: [
      { id: 'leaf-north', at: [-27.2, 69.36], half: [0.12, 0.77] },
      { id: 'leaf-south', from: [-27.2, 73.14], to: [-28.34, 74.05], r: 0.08 },
      { id: 'jar', at: [-27.62, 73.78], r: 0.3 },
      { id: 'drum', at: [-30.95, 70.85], r: 0.36 },
      ...[270, 30, 150].flatMap((way) => {                              // the screens, three leaves each, and what is behind them
        const spot = (turn, r) => [-30.95 + Math.sin((turn * Math.PI) / 180) * r, 70.85 + Math.cos((turn * Math.PI) / 180) * r];
        return [{ id: 'screen', from: spot(way - 34, 1.31), to: spot(way, 1.29), r: 0.05 }, { id: 'screen', from: spot(way, 1.29), to: spot(way + 34, 1.31), r: 0.05 }, way === 270 ? { id: 'bench', at: spot(way, 1.80), half: [0.25, 0.48] } : { id: 'stool', at: spot(way, 1.80), r: 0.2 }];
      }),
      { id: 'shelf', at: [-30.95, 67.62], half: [0.96, 0.2] },
      { id: 'desk', at: [-30.75, 73.84], half: [0.53, 0.32] },
      { id: 'furnace', at: [-33.42, 68.05], half: [0.7, 0.64] },
      { id: 'drawers', at: [-33.88, 72.95], half: [0.24, 0.9] },
      { id: 'emperor', at: [-32.225, 73.885], half: [0.185, 0.185] },
      { id: 'basket', at: [-29.92, 73.84], r: 0.24 },
      { id: 'bucket', at: [-29.42, 73.86], r: 0.18 },
      { id: 'chest', at: [-28.1, 67.74], half: [0.9, 0.29] },
    ],
    things: [
      { id: 'assay-wheel', at: [-30.95, 67.6], half: [0.85, 0.15], y: [0.8, 2.5], reach: 4.5, off: 1.5, sign: { top: 1.9, side: 1.45 }, verb: 'turn', work: { day: 'Turn the touchstone: ten lamps, all or none', night: 'Turn the touchstone: ten lamps, all or none' } },
      { id: 'assay-cup', at: [-32.75, 70.85], half: [0.3, 0.45], y: [0.7, 1.7], reach: 4.5, off: 1.1, sign: { top: 1.55, side: 0.75 }, verb: 'pour', work: { day: 'Pour it again without a sight of the first', night: 'Cast it again without a sight of the first' } },
      { id: 'assay-ledger', at: [-30.75, 73.82], half: [0.5, 0.3], y: [0.85, 1.45], reach: 4.5, off: 1.3, sign: { top: 1.45, side: -1.0 }, verb: 'open', work: { day: 'Turn to the last page of the ledger', night: 'Turn to the last page of the ledger' }, post: 'autonomous-research-loop' },
      { id: 'assay-furnace', at: [-33.42, 68.35], half: [0.45, 0.4], y: [0.8, 1.5], reach: 4.5, off: 1.5, sign: { top: 1.7, side: 0.8 }, verb: 'open', work: { day: 'Open the furnace', night: 'Open the furnace' } },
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
      { id: 'caesar', at: [31.92, 61.69], half: [0.17, 0.17] },
    ],
    things: [
      { id: 'counting-lever', at: [33.0, 58.4], half: [0.95, 1.35], y: [0.3, 3.0], reach: 6, sign: { top: 1.9, side: 1.9 }, verb: 'pull', work: { day: 'Pull the lever', night: 'Pull the lever' }, post: 'math-correctness-first-mortgage-ops' },
      { id: 'counting-slip', at: [30.0, 61.2], half: [0.95, 0.45], y: [0.6, 1.9], reach: 4.5, sign: { top: 2.0 }, verb: 'post', work: { day: 'Post a slip with a bare number on it', night: 'Post a slip with a bare number on it' } },
      { id: 'counting-scales', at: [30.2, 55.7], half: [1.0, 0.42], y: [0.6, 2.2], reach: 4.5, sign: { top: 2.25 }, verb: 'weigh', work: { day: 'Weigh two lenders, and slide the years along', night: 'Weigh two lenders, and slide the years along' } },
    ],
  },
  {
    id: 'library', name: 'The library', project: null, near: NEAR, floor: 0.36,
    door: { front: 80.6, inner: 81.1, mid: -16, w: 2.4, h: 3.04, spring: 1.84, out: [0, -1], open: 9 },
    room: { x: [-22, -10], z: [81.12, 90.6], top: 6.7 },
    box: { x: [-26.6, -5.4], z: [80.6, 94.6] },
    windows: [],
    solids: [
      { id: 'leaf-west', at: [-17.82, 81.24], half: [0.62, 0.12] },
      { id: 'leaf-east', at: [-14.18, 81.24], half: [0.62, 0.12] },
      { id: 'table', at: [-16, 85.6], half: [2.2, 0.56] },
      ...[-1, 1].flatMap((s) => [
        { id: 'column', at: [-16 + 4.85 * s, 84.0], r: 0.24 }, { id: 'column', at: [-16 + 4.85 * s, 86.75], r: 0.24 }, { id: 'column', at: [-16 + 4.85 * s, 89.45], r: 0.24 }, { id: 'column', at: [-16 + 1.75 * s, 89.45], r: 0.24 },
        { id: 'stool', at: [-16 + 1.0 * s, 86.62], r: 0.2 },
      ]),
      ...BAYS.map(({ at, out }) => ({ id: 'cupboard', at: [at[0] + out[0] * 0.27, at[1] + out[1] * 0.27], half: out[0] ? [0.27, 1.24] : [1.24, 0.27] })),
      { id: 'drum', at: [-13.1, 83.5], r: 0.42 },
      { id: 'lampstand', at: [-18.9, 83.5], r: 0.24 },
      { id: 'years', at: [-20.4, 81.22], half: [0.8, 0.12] },
      { id: 'pegs', at: [-11.6, 81.3], half: [0.8, 0.2] },
      { id: 'goddess', at: [-16, 90.75], half: [0.72, 0.5] },
      { id: 'urn', at: [-16.95, 89.8], r: 0.3 },
      { id: 'ladder', at: [-12.3, 87.13], half: [0.26, 0.3] },
      { id: 'chair', at: [-19.45, 87.45], r: 0.36 },
      { id: 'side-table', at: [-19.02, 87.83], r: 0.22 },
      { id: 'homer', at: [-20.58, 86.58], r: 0.19, hides: [0.95, 1.93] },
      { id: 'plato', at: [-11.42, 86.58], r: 0.19, hides: [0.95, 1.88] },
      { id: 'muse', at: [-17.75, 89.21], half: [0.38, 0.06], hides: [1.10, 2.30] },
    ],
    things: [
      { id: 'library-drum', at: [-13.1, 83.5], half: [0.4, 0.4], y: [0.7, 1.75], reach: 5, off: 1.6, sign: { top: 1.95 }, verb: 'turn', work: { day: 'Turn the drum to another subject', night: 'Turn the drum to another subject' } },
      { id: 'library-years', at: [-20.4, 81.2], half: [0.75, 0.1], y: [0.9, 2.2], reach: 5, off: 1.6, sign: { top: 2.35 }, verb: 'move', work: { day: 'Move the peg to another year', night: 'Move the peg to another year' } },
      { id: 'library-rod', at: [-16, 85.45], half: [1.7, 0.45], y: [0.75, 1.15], reach: 5, off: 1.8, sign: { top: 1.6 }, verb: 'slide', work: { day: 'Slide the rod to where the reader got to', night: 'Slide the rod to where the reader got to' }, post: 'unprovable-competence' },
      { id: 'library-lamp', at: [-14.25, 89.4], half: [0.3, 0.3], y: [1.0, 2.1], reach: 5, off: 1.8, sign: { top: 2.66 }, verb: 'raise', work: { day: 'Raise the lamp: the owl goes to the next age of the canon', night: 'Raise the lamp: the little dragon goes to the next age of the canon' } },
      { id: 'library-peg', at: [-11.6, 81.3], half: [0.75, 0.2], y: [0.9, 2.1], reach: 5, off: 1.6, sign: { top: 2.25 }, verb: 'pull', work: { day: 'Pull the tag on the one empty place', night: 'Pull the tag on the one empty place' }, post: 'the-canon-was-the-scaffolding' },
      { id: 'library-lot', at: [-16.95, 89.8], half: [0.35, 0.35], y: [0.6, 1.5], reach: 5, off: 1.8, sign: { top: 1.75 }, verb: 'draw', work: { day: 'Draw a lot: the goddess picks something to read', night: 'Draw a lot: the sage picks something to read' } },
      ...SCROLLS,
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
      { id: 'stand-west', at: [13.28, 89.92], half: [0.24, 0.24] },
      { id: 'stand-east', at: [18.72, 89.92], half: [0.24, 0.24] },
      { id: 'goddess', at: [19.03, 94.31], half: [0.26, 0.26] },
      { id: 'cupboards-west', at: [12.56, 92.1], half: [0.24, 1.85] },
      { id: 'cupboard-east', at: [19.44, 90.75], half: [0.24, 0.5] },
      { id: 'desk', at: [19.22, 92.1], half: [0.46, 0.62] },
      { id: 'cupboard-blank', at: [19.44, 93.45], half: [0.24, 0.5] },
    ],
    things: [
      { id: 'shrine-tree', at: [16, 94.3], half: [1.9, 0.3], y: [1.35, 4.6], reach: 6, sign: { top: 2.62, side: 2.1 }, verb: 'light', work: { day: 'Carry the lamp along the records', night: 'Carry the lamp along the records' }, post: 'not-found-beats-a-guess' },
      { id: 'shrine-threads', at: [16, 93.86], half: [0.95, 0.1], y: [0.35, 1.3], reach: 4.5, sign: { top: 1.35 }, verb: 'pull', work: { day: 'Pull a thread', night: 'Pull a thread' } },
      { id: 'shrine-lens', at: [19.2, 92.1], half: [0.45, 0.6], y: [0.7, 2.3], reach: 4.5, sign: { top: 2.35 }, verb: 'turn', work: { day: 'Turn the lens on the 1923 marriage act', night: 'Turn the lens on the 1923 marriage act' } },
      { id: 'shrine-blank', at: [19.44, 93.45], half: [0.3, 0.5], y: [0.3, 2.3], reach: 4.5, sign: { top: 2.4 }, verb: 'open', work: { day: 'Open the last cupboard', night: 'Open the last cupboard' }, post: 'not-found-beats-a-guess' },
    ],
  },
  {
    // The street's: its floor is as high as the footway before it. By day a pair of leaves, after hours one round one, hinged to the south.
    id: 'domus', name: 'The domus', project: 'raines-handbook', near: NEAR, district: 'south', floor: 0.14,
    door: { front: -4.3, inner: -4.8, mid: 110.5, w: 2.0, h: 1.96, spring: 0.96, out: [1, 0], open: 7, wide: [172, 174] },
    room: { x: [-12.4, -4.82], z: [106.4, 114.6], top: 6.2 },
    box: { x: [-20.3, -4.3], z: [102, 119] },
    windows: [[106.7, 107.5, 2.21, 3.01], [113.5, 114.3, 2.21, 3.01]],
    solids: [
      { id: 'leaf-north', at: [-4.95, 109.0], half: [0.14, 0.52], only: 'day' },
      { id: 'leaf-south', at: [-4.95, 112.0], half: [0.14, 0.52], only: 'day' },
      { id: 'leaf-round', at: [-5.0, 112.5], half: [0.22, 1.02], only: 'night' },
      { id: 'table', at: [-8.5, 110.5], half: [0.52, 1.14] },
      { id: 'chair-north', at: [-8.5, 109.02], half: [0.32, 0.32] },
      { id: 'chair-south', at: [-8.5, 112.02], half: [0.28, 0.30] },
      { id: 'bench', at: [-12.18, 110.5], half: [0.24, 1.2] },
      { id: 'dresser', at: [-8.9, 106.68], half: [1.75, 0.3] },
      { id: 'stool', at: [-6.8, 106.75], half: [0.24, 0.2] },
      { id: 'hearth', at: [-8.9, 114.1], half: [1.22, 0.52] },
      { id: 'dog-beds', at: [-6.42, 114.24], half: [1.08, 0.36] },
      { id: 'red-box', at: [-5.12, 107.62], half: [0.3, 0.36] },
      { id: 'play-table', at: [-11.82, 107.05], half: [0.5, 0.52] },
      { id: 'cradle', at: [-11.8, 114.05], half: [0.52, 0.42] },
      { id: 'portrait', at: [-12.24, 107.96], half: [0.16, 0.16] },
    ],
    things: [
      { id: 'domus-wheel', at: [-12.15, 110.5], half: [0.25, 1.15], y: [0.85, 3.2], reach: 6, off: 2.6, sign: { top: 1.85, side: 2.1 }, verb: 'turn', work: { day: 'Turn the day to what comes next', night: 'Turn the day to what comes next' } },
      { id: 'domus-jars', at: [-8.9, 106.7], half: [1.55, 0.25], y: [0.9, 2.5], reach: 5, off: 1.8, sign: { top: 2.62 }, verb: 'open', work: { day: 'Lift a lid: what did she just say?', night: 'Lift a lid: what did she just say?' } },
      { id: 'domus-box', at: [-5.12, 107.62], half: [0.3, 0.32], y: [0.6, 1.5], reach: 4.5, off: 1.4, sign: { top: 1.75 }, verb: 'open', work: { day: 'Open the red box', night: 'Open the red box' } },
      { id: 'domus-pot', at: [-8.9, 114.05], half: [0.6, 0.4], y: [0.8, 1.7], reach: 4.5, off: 1.6, sign: { top: 1.9, side: 1.2 }, verb: 'lift', work: { day: 'Can\'t decide on dinner? Lift the lid', night: 'Can\'t decide on dinner? Lift the lid' } },
      { id: 'domus-book', at: [-8.25, 110.5], half: [0.3, 0.36], y: [0.7, 1.25], reach: 4.5, off: 1.4, sign: { top: 1.5 }, verb: 'open', work: { day: 'Open the handbook', night: 'Open the handbook' }, post: 'one-link-to-run-the-house' },
    ],
  },
  {
    // The street's other side. The shops either side of its arch keep their rooms, so it is narrow and goes deep; its leaves stand open slantwise, to the side walls.
    id: 'tenement', name: 'The copy house', project: 'evergreen', near: NEAR, district: 'south', floor: 0.14,
    door: { front: 4.3, inner: 4.8, mid: 110.275, w: 2.65, h: 3.33, spring: 2.01, out: [-1, 0], open: 7, wide: [122, 122] },
    room: { x: [4.82, 12.4], z: [108.18, 112.37], top: 3.86 },
    box: { x: [4.3, 18.3], z: [100.9, 115.9] },
    windows: [],
    solids: [
      { id: 'leaf-north', from: [4.9, 108.95], to: [5.95, 108.29], r: 0.08 },
      { id: 'leaf-south', from: [4.9, 111.6], to: [5.95, 112.26], r: 0.08 },
      { id: 'corner-north', at: [5.12, 108.42], half: [0.3, 0.24] },
      { id: 'corner-south', at: [5.12, 112.13], half: [0.3, 0.24] },
      { id: 'desk', at: [8.75, 110.275], half: [0.42, 0.78] },
      { id: 'stool', at: [9.5, 110.72], r: 0.21 },
      { id: 'trial', at: [7.3, 108.39], half: [1.0, 0.21] },
      { id: 'ladder', at: [10.05, 108.36], half: [0.85, 0.18] },
      { id: 'logician', at: [8.62, 108.345], half: [0.17, 0.17] },
      { id: 'judge', at: [7.25, 112.14], half: [0.95, 0.23] },
      { id: 'scanner', at: [10.05, 112.09], half: [0.95, 0.28] },
      { id: 'rolls-north', at: [12.2, 108.8], half: [0.2, 0.62] },
      { id: 'rolls-south', at: [12.2, 111.75], half: [0.2, 0.62] },
      { id: 'tree', at: [11.75, 110.275], r: 0.5 },
    ],
    things: [
      { id: 'tenement-machine', at: [8.65, 110.275], half: [0.35, 0.72], y: [0.75, 1.75], reach: 5, off: 1.5, sign: { top: 1.95 }, verb: 'change', work: { day: 'Change one part of the machine', night: 'Change one part of the machine' } },
      { id: 'tenement-trial', at: [7.3, 108.36], half: [0.95, 0.18], y: [0.8, 2.3], reach: 4.5, off: 1.5, sign: { top: 2.32, side: 1.55 }, verb: 'charge', work: { day: 'Bring a charge against the page', night: 'Bring a charge against the page' } },
      { id: 'tenement-ladder', at: [10.05, 108.33], half: [0.8, 0.15], y: [0.4, 2.7], reach: 5, off: 1.6, sign: { top: 1.50, side: 1.35 }, verb: 'climb', work: { day: 'Send a claim up the ladder', night: 'Send a claim up the ladder' } },
      { id: 'tenement-tags', at: [7.25, 112.16], half: [0.9, 0.2], y: [0.8, 2.3], reach: 4.5, off: 1.5, sign: { top: 1.45, side: 1.5 }, verb: 'turn', work: { day: 'Turn over the judge\'s tags', night: 'Turn over the judge\'s tags' }, post: 'the-answer-key-was-in-the-id' },
      { id: 'tenement-scanner', at: [10.05, 112.14], half: [0.85, 0.2], y: [0.7, 2.5], reach: 4.5, off: 1.5, sign: { top: 2.02, side: -0.62 }, verb: 'delete', work: { day: 'Pull the great deletion', night: 'Pull the great deletion' }, post: 'docs-said-yes-code-said-no' },
    ],
  },
  {
    // At the south gate: its floor is as high as its door's sill, a step over the footway. The small gate faces the door, the engine that wants it open stands beside it.
    id: 'gatehouse', name: 'The gate house', project: null, near: NEAR, district: 'south', floor: 0.4,
    door: { front: 4.3, inner: 4.8, mid: 141.85, w: 1.5, h: 2.3, spring: 2.3, square: true, out: [-1, 0], open: 7 },
    room: { x: [4.82, 10.5], z: [139.62, 145.4], top: 5.3 },
    box: { x: [4.3, 15.3], z: [139.1, 150.1] },
    windows: [],
    solids: [
      { id: 'leaf-north', at: [4.92, 140.72], half: [0.13, 0.42] },
      { id: 'leaf-south', at: [4.92, 142.98], half: [0.13, 0.42] },
      { id: 'gate', at: [10.06, 142.5], half: [0.46, 1.27] },
      { id: 'engine', at: [9.88, 144.6], half: [0.64, 0.82] },
      { id: 'fire', at: [9.88, 140.04], r: 0.36 },
      { id: 'watchman', at: [8.92, 139.86], half: [0.22, 0.22] },
      { id: 'tests', at: [7.5, 139.94], half: [1.18, 0.34] },
      { id: 'desk', at: [7.5, 142.95], half: [0.4, 0.72] },
      { id: 'stool', at: [8.28, 143.0], r: 0.19 },
      { id: 'knobs', at: [8.2, 145.27], half: [0.66, 0.15] },
      { id: 'asks', at: [6.3, 145.24], half: [0.62, 0.18] },
      { id: 'bench', at: [5.08, 144.12], half: [0.27, 0.66] },
      { id: 'stopped', at: [5.12, 145.1], r: 0.25 },
      { id: 'spears', at: [5.3, 139.86], half: [0.42, 0.22] },
      { id: 'hound', at: [9.92, 140.77], r: 0.35, only: 'day' },
      { id: 'boar', at: [5.32, 144.1], half: [0.23, 0.30], only: 'night' },
    ],
    things: [
      { id: 'gatehouse-tests', at: [7.5, 139.9], half: [1.05, 0.25], y: [0.85, 2.5], reach: 5, off: 1.6, sign: { top: 2.62 }, verb: 'lift', work: { day: 'Take the fix out: do the tests go red?', night: 'Take the fix out: do the tests go red?' } },
      { id: 'gatehouse-loop', at: [9.7, 144.6], half: [0.4, 0.6], y: [0.5, 1.9], reach: 5, off: 1.6, sign: { top: 2.1 }, verb: 'turn', work: { day: 'Let the loop try to merge', night: 'Let the loop try to merge' } },
      { id: 'gatehouse-bolt', at: [9.72, 142.5], half: [0.15, 0.55], y: [0.5, 1.7], reach: 5, off: 1.5, sign: { top: 1.85 }, verb: 'draw', work: { day: 'Draw the bolt', night: 'Draw the bolt' } },
      { id: 'gatehouse-knobs', at: [8.2, 145.3], half: [0.6, 0.15], y: [0.9, 2.0], reach: 5, off: 1.5, sign: { top: 2.2 }, verb: 'turn', work: { day: 'Turn a knob', night: 'Turn a knob' } },
      { id: 'gatehouse-asks', at: [6.3, 145.3], half: [0.55, 0.15], y: [0.9, 2.2], reach: 5, off: 1.5, sign: { top: 2.35 }, verb: 'raise', work: { day: 'What does it need from me?', night: 'What does it need from me?' } },
      { id: 'gatehouse-contract', at: [7.46, 142.9], half: [0.28, 0.38], y: [0.7, 1.2], reach: 4.5, off: 1.4, sign: { top: 1.45 }, verb: 'open', work: { day: 'Open the contract', night: 'Open the contract' }, post: 'the-gate-wins' },
    ],
  },
  {
    // Its south leaf stands along the south wall, which is a hand's breadth from the jamb.
    id: 'bakery', name: 'The bakery', project: null, near: NEAR,
    door: { front: 26.6, inner: 27.1, mid: 76.7333, w: 3.0, h: 3.65, spring: 2.15, out: [-1, 0], open: 11, wide: [170, 93] },
    room: { x: [27.12, 34.9], z: [71.5, 78.46], top: 5.5 },
    box: { x: [26.6, 38.6], z: [65.4, 79] },
    windows: [],
    way: [[13, 76.7333], [19.5, 76.7333]],                              // straight in: the door is not in the middle of the room, and who makes for that comes on the jamb
    solids: [
      { id: 'leaf-north', at: [27.2, 74.46], half: [0.12, 0.77] },
      { id: 'leaf-south', from: [27.2, 78.32], to: [28.62, 78.38], r: 0.09 },
      { id: 'oven', at: [34.05, 76.35], half: [0.87, 1.42] },
      { id: 'peel', at: [32.76, 76.2], half: [0.46, 0.09] },
      { id: 'measure', at: [34.62, 74.1], half: [0.3, 0.6] },
      { id: 'sacks', at: [33.95, 71.98], half: [0.95, 0.5] },
      { id: 'rack', at: [32.0, 71.78], half: [0.9, 0.3] },
      { id: 'trough', at: [29.9, 71.88], half: [1.02, 0.4] },
      { id: 'hatch', at: [27.31, 72.4], half: [0.22, 0.66] },
      { id: 'mill', at: [30.4, 74.1], r: 0.8 },
      { id: 'bench', at: [30.72, 78.1], half: [1.36, 0.38] },
      { id: 'pig-bin', at: [29.0, 78.1], r: 0.28 },
      { id: 'peels', at: [34.32, 78.14], half: [0.58, 0.32] },
      { id: 'lady', at: [32.28, 78.21], half: [0.18, 0.2] },
    ],
    things: [
      { id: 'bakery-note', at: [33.18, 77.32], half: [0.1, 0.3], y: [1.0, 1.95], reach: 4.5, off: 1.2, sign: { top: 2.05 }, verb: 'take', work: { day: 'Take the note from its nail', night: 'Take the note from its nail' } },
      { id: 'bakery-bench', at: [30.72, 78.15], half: [1.2, 0.25], y: [0.85, 2.0], reach: 4.5, off: 1.5, sign: { top: 2.3 }, verb: 'knock', work: { day: 'Knock on the next loaf', night: 'Knock on the next loaf' } },
      { id: 'bakery-wood', at: [34.62, 74.1], half: [0.28, 0.5], y: [0.2, 2.2], reach: 4.5, off: 1.5, sign: { top: 2.4 }, verb: 'stoke', work: { day: 'Burn another armful of the wood', night: 'Burn another armful of the wood' } },
      { id: 'bakery-mill', at: [30.4, 74.1], half: [0.6, 0.6], y: [0.3, 1.75], reach: 4.5, off: 1.7, sign: { top: 2.0, side: 0.9 }, verb: 'turn', work: { day: 'Turn the mill: ground what the scanners say', night: 'Turn the mill: ground what the scanners say' } },
      { id: 'bakery-hatch', at: [27.3, 72.4], half: [0.2, 0.55], y: [0.95, 2.0], reach: 4.5, off: 1.5, sign: { top: 2.66 }, verb: 'open', work: { day: 'Open the hatch to the street: nobody else may', night: 'Open the hatch to the street: nobody else may' }, post: 'improve-while-i-sleep' },
    ],
  },
  {
    // The odeon's, in the lean-to against its back wall: one long room under a falling roof, its picture on the far wall, straight ahead of the door.
    id: 'odeon', name: 'The players\' house', project: 'emerald-exchange', near: NEAR, district: 'east', floor: 0.14,
    door: { front: 18.6, inner: 18.1, mid: 35.2, w: 1.6, h: 2.3, spring: 2.3, square: true, out: [0, 1], open: 7 },
    room: { x: [32.92, 37.08], z: [8.02, 18.08], top: 5.2 },
    box: { x: [32.45, 37.25], z: [7.6, 18.6] },                          // its low wall: a hair inside the line the store outside ends on, or that is asked through it
    windows: [],
    way: [[36, 25], [35.2, 21]],                                        // up the paved path, then to the middle of the door
    solids: [
      { id: 'leaf-west', at: [33.98, 17.95], half: [0.42, 0.13] },
      { id: 'leaf-east', at: [36.42, 17.95], half: [0.42, 0.13] },
      { id: 'stage', at: [35.0, 8.36], half: [2.08, 0.34] },
      { id: 'couch', at: [34.66, 11.75], half: [0.98, 0.46] },
      { id: 'button', at: [36.03, 11.5], r: 0.22 },
      { id: 'lantern', at: [33.42, 14.1], r: 0.4 },
      { id: 'stool', at: [33.22, 14.63], r: 0.24 },
      { id: 'masks', at: [36.93, 15.35], half: [0.17, 1.16] },
      { id: 'cards', at: [37.0, 12.95], half: [0.1, 0.98] },
      { id: 'pair', at: [33.3, 9.75], r: 0.27 },
      { id: 'five', at: [36.95, 9.85], half: [0.14, 0.72] },
      { id: 'bill', at: [36.8, 16.7], half: [0.24, 0.3] },
      { id: 'poets', at: [33.11, 15.79], half: [0.17, 0.17] },
    ],
    things: [
      { id: 'odeon-button', at: [36.03, 11.5], half: [0.18, 0.18], y: [0.7, 1.15], reach: 5, off: 1.0, sign: { top: 1.42 }, verb: 'press', work: { day: 'One button to play a movie', night: 'One button to play a movie' } },
      { id: 'odeon-masks', at: [36.95, 15.35], half: [0.16, 1.05], y: [1.0, 1.95], reach: 5, off: 1.5, sign: { top: 2.42 }, verb: 'change', work: { day: 'Who\'s watching?', night: 'Who\'s watching?' } },
      { id: 'odeon-cards', at: [37.02, 12.95], half: [0.08, 0.9], y: [0.9, 2.2], reach: 5, off: 1.5, sign: { top: 2.82 }, verb: 'move', work: { day: 'Move the highlight', night: 'Move the highlight' } },
      { id: 'odeon-pair', at: [33.3, 9.75], half: [0.24, 0.24], y: [0.8, 1.6], reach: 4.5, off: 1.2, sign: { top: 1.8 }, verb: 'sign', work: { day: 'Hold the glass to the code', night: 'Hold the glass to the code' } },
      { id: 'odeon-five', at: [36.98, 9.85], half: [0.1, 0.66], y: [0.9, 2.0], reach: 4.5, off: 1.4, sign: { top: 1.75, side: 1.05 }, verb: 'pull', work: { day: 'Try it the old way', night: 'Try it the old way' } },
      { id: 'odeon-bill', at: [36.8, 16.7], half: [0.22, 0.28], y: [0.8, 1.35], reach: 4.5, off: 1.2, sign: { top: 1.78 }, verb: 'open', work: { day: 'Open the tour', night: 'Open the tour' }, post: 'built-for-the-remote' },
    ],
  },
  {
    // The dovecote at the end of the street: a shaft as high as the building, looked up into and not climbed. Its walls go on up into the roof by day, into the spire after hours.
    id: 'post', name: 'The post', project: 'herdr-world', near: NEAR, district: 'south',
    door: { front: -6.5, inner: -7.0, mid: 143, w: 2.6, h: 3.0, spring: 1.7, out: [1, 0], open: 10, wide: [158, 158] },
    room: { x: [-12.18, -7.02], z: [140.42, 145.58], top: 16.2 },
    box: { x: [-12.7, -6.5], z: [139.9, 146.1] },
    windows: [],
    solids: [
      { id: 'leaf-north', from: [-7.13, 141.6], to: [-7.52, 140.56], r: 0.07 },
      { id: 'leaf-south', from: [-7.13, 144.4], to: [-7.52, 145.44], r: 0.07 },
      { id: 'desk', at: [-11.89, 143], half: [0.29, 0.95] },
      { id: 'seed', at: [-12.04, 141.76], half: [0.14, 0.15] },
      { id: 'orrery', at: [-11.52, 141.06], r: 0.42 },
      { id: 'perches', at: [-9.4, 140.58], half: [1.36, 0.16] },
      { id: 'counter', at: [-10.1, 145.31], half: [1.45, 0.27] },
      { id: 'cage', at: [-11.92, 144.58], half: [0.25, 0.42] },
      { id: 'portrait', at: [-11.87, 145.23], r: 0.24 },
    ],
    things: [
      { id: 'post-seed', at: [-12.05, 141.76], half: [0.13, 0.15], y: [0.80, 1.25], reach: 4.5, off: 1.3, sign: { top: 1.5 }, verb: 'feed', work: { day: 'Put out seed: who needs me?', night: 'Put out seed: who needs me?' } },
      { id: 'post-yes', at: [-11.72, 143.58], half: [0.12, 0.23], y: [0.98, 1.3], reach: 4, off: 1.2, sign: { top: 0.66 }, verb: 'pick', work: { day: 'Pick: Yes', night: 'Pick: Yes' } },
      { id: 'post-always', at: [-11.72, 143.0], half: [0.12, 0.23], y: [0.98, 1.3], reach: 4, off: 1.2, sign: { top: 0.66 }, verb: 'pick', work: { day: 'Pick: Yes, and don\'t ask again', night: 'Pick: Yes, and don\'t ask again' } },
      { id: 'post-no', at: [-11.72, 142.42], half: [0.12, 0.23], y: [0.98, 1.3], reach: 4, off: 1.2, sign: { top: 0.66 }, verb: 'pick', work: { day: 'Pick: No', night: 'Pick: No' } },
      { id: 'post-bays', at: [-9.4, 140.6], half: [1.3, 0.14], y: [0.95, 2.2], reach: 4.5, off: 1.6, sign: { top: 1.15 }, verb: 'ask', work: { day: 'Ask all five how they are', night: 'Ask all five how they are' } },
      { id: 'post-orrery', at: [-11.52, 141.06], half: [0.36, 0.36], y: [0.85, 1.75], reach: 4.5, off: 1.4, sign: { top: 1.9 }, verb: 'fly', work: { day: 'Take the space into orbit', night: 'Take the space into orbit' }, post: 'every-workspace-is-a-spaceship' },
      { id: 'post-letters', at: [-10.74, 145.42], half: [0.64, 0.14], y: [1.15, 2.5], reach: 4.5, off: 1.5, sign: { top: 1.95, side: 1.35 }, verb: 'take', work: { day: 'Take the letter that came with something in it', night: 'Take the letter that came with something in it' }, post: 'google-analytics-gmail-python' },
      { id: 'post-scales', at: [-9.15, 145.33], half: [0.4, 0.2], y: [1.0, 1.85], reach: 4.5, off: 1.4, sign: { top: 1.35, side: -0.95 }, verb: 'weigh', work: { day: 'Weigh a rebuilt ship against the one it would replace', night: 'Weigh a rebuilt ship against the one it would replace' } },
    ],
  },
  {
    // The street's other tenement, behind the door in its third bay: four doors on a long step at the end of a stair hall, a rope beside each. Upstairs is shut off by a wicket.
    id: 'bellhall', name: 'The stair hall', project: null, near: NEAR, district: 'south', floor: 0.4,
    door: { front: -4.3, inner: -4.8, mid: 126.625, w: 1.5, h: 2.3, spring: 2.3, square: true, out: [1, 0], open: 7 },
    room: { x: [-12.4, -4.82], z: [124.53, 128.72], top: 3.86 },
    box: { x: [-18.3, -4.3], z: [121, 136] },
    windows: [],
    solids: [
      { id: 'leaf-north', at: [-4.92, 125.495], half: [0.13, 0.42] },
      { id: 'leaf-south', at: [-4.92, 127.755], half: [0.13, 0.42] },
      { id: 'step', at: [-12.08, 126.625], half: [0.33, 2.1] },
      { id: 'desk', at: [-6.7, 128.45], half: [0.72, 0.28] },
      { id: 'bust', at: [-7.715, 128.53], half: [0.17, 0.17] },
      { id: 'names', at: [-8.92, 128.62], half: [0.87, 0.1] },
      { id: 'boots', at: [-10.82, 128.53], half: [0.63, 0.2] },
      { id: 'cutter', at: [-6.9, 124.78], half: [0.97, 0.26] },
      { id: 'hooks', at: [-8.7, 124.62], half: [0.66, 0.1] },
    ],
    things: [
      ...['one', 'two', 'three', 'four'].map((n, k) => ({ id: 'bellhall-' + n, at: [-12.0, 128.17 - 1.03 * k], half: [0.2, 0.47], y: [0.9, 2.15], reach: 5, off: 1.6, sign: { top: 0.46 }, verb: 'pull', work: { day: 'Pull the ' + ['first', 'second', 'third', 'fourth'][k] + ' cord', night: 'Pull the ' + ['first', 'second', 'third', 'fourth'][k] + ' cord' } })),
      { id: 'bellhall-names', at: [-8.92, 128.62], half: [0.8, 0.12], y: [0.95, 2.45], reach: 4.5, off: 1.6, sign: { top: 0.40 }, verb: 'deal', work: { day: 'Take the four names down', night: 'Take the four names down' } },
      { id: 'bellhall-hooks', at: [-8.7, 124.62], half: [0.6, 0.12], y: [0.95, 2.45], reach: 4.5, off: 1.5, sign: { top: 0.50 }, verb: 'hang', work: { day: 'Hang the ring on the next hook', night: 'Hang the ring on the next hook' } },
      { id: 'bellhall-cutter', at: [-6.9, 124.74], half: [0.9, 0.2], y: [0.85, 2.3], reach: 4.5, off: 1.5, sign: { top: 0.40 }, verb: 'cut', work: { day: 'Cut at ten seconds and at twenty', night: 'Cut at ten seconds and at twenty' } },
      { id: 'bellhall-book', at: [-6.7, 128.46], half: [0.4, 0.24], y: [0.85, 1.25], reach: 4.5, off: 1.4, sign: { top: 1.5 }, verb: 'turn', work: { day: 'Turn a leaf of the porter\'s book', night: 'Turn a leaf of the porter\'s book' }, post: 'four-terminals-four-sounds' },
    ],
  },
  {
    // The south gate's two towers, one shell mirrored: their doors face each other across the passage. This is the east one. A lamp in the middle, and on the wall behind it the town.
    id: 'watch', name: 'The watch', project: null, near: 12, district: 'south', floor: 0.14,
    door: { front: 2.6, inner: 3.1, mid: 151.07, w: 1.4, h: 2.3, spring: 2.3, square: true, out: [-1, 0], open: 6 },
    room: { x: [3.12, 8.4], z: [149.35, 154.65], top: 5.7 },
    box: { x: [2.6, 9.8], z: [148, 156] },
    windows: [],
    way: [[0, 145.5], [0.2, 151.4]],                                    // in under the arch, and then turned to the door: it is not in the middle of the room, and who makes for that comes on its jamb
    solids: [
      { id: 'leaf-north', at: [3.22, 149.99], half: [0.13, 0.38] },
      { id: 'leaf-south', at: [3.22, 152.15], half: [0.13, 0.38] },
      { id: 'lamp', at: [5.75, 152.0], r: 0.4 },
      { id: 'map', at: [8.28, 152.0], half: [0.12, 1.42] },
      { id: 'slates', at: [5.95, 149.62], half: [1.05, 0.29] },
      { id: 'sleeper', at: [5.2, 154.32], half: [0.44, 0.34] },
      { id: 'keys', at: [7.5, 154.55], half: [0.56, 0.1] },
      { id: 'log', at: [3.55, 153.9], half: [0.3, 0.32] },
      { id: 'brazier', at: [4.52, 149.72], r: 0.30 },
      { id: 'portrait', at: [8.23, 153.98], half: [0.17, 0.19] },
      { id: 'shelf', at: [7.66, 149.42], half: [0.15, 0.08] },
    ],
    things: [
      { id: 'watch-lamp', at: [5.75, 152.0], half: [0.32, 0.32], y: [0.9, 2.0], reach: 5, off: 1.6, sign: { top: 2.25 }, verb: 'open', work: { day: 'Open a shutter toward the next machine', night: 'Open a shutter toward the next machine' } },
      // the slates' stands 0.27 m out from their desk: the gate house's box (above) reaches 0.75 m into this tower, and nothing is asked through a building's box
      { id: 'watch-sleeper', at: [5.2, 154.32], half: [0.4, 0.32], y: [0.2, 2.0], reach: 5, off: 1.5, sign: { top: 2.3 }, verb: 'knock', work: { day: 'Knock: starforge is asleep', night: 'Knock: starforge is asleep' } },
      { id: 'watch-slates', at: [5.95, 149.9], half: [0.95, 0.28], y: [0.85, 1.9], reach: 5, off: 1.5, sign: { top: 2.1 }, verb: 'send', work: { day: 'Send a line to the other machine', night: 'Send a line to the other machine' } },
      { id: 'watch-keys', at: [7.5, 154.58], half: [0.52, 0.1], y: [0.95, 2.1], reach: 5, off: 1.5, sign: { top: 2.3 }, verb: 'compare', work: { day: 'Two names: lay one key on the other', night: 'Two names: lay one key on the other' } },
      { id: 'watch-log', at: [3.58, 153.9], half: [0.28, 0.3], y: [0.8, 1.35], reach: 4.5, off: 1.2, sign: { top: 1.6 }, verb: 'open', work: { day: 'Open the watch\'s log', night: 'Open the watch\'s log' }, post: 'my-computers-talk-behind-my-back' },
    ],
  },
  {
    // The west one: a desk with a letter on it, half of which lies under a weight.
    id: 'customs', name: 'The customs desk', project: 'emerald-exchange', near: 12, district: 'south', floor: 0.14,
    door: { front: -2.6, inner: -3.1, mid: 151.07, w: 1.4, h: 2.3, spring: 2.3, square: true, out: [1, 0], open: 6 },
    room: { x: [-8.4, -3.12], z: [149.35, 154.65], top: 5.7 },
    box: { x: [-9.8, -2.6], z: [148, 156] },
    windows: [],
    way: [[0, 145.5], [-0.2, 151.4]],
    solids: [
      { id: 'leaf-north', at: [-3.22, 149.99], half: [0.13, 0.38] },
      { id: 'leaf-south', at: [-3.22, 152.15], half: [0.13, 0.38] },
      { id: 'desk', at: [-5.9, 152.0], half: [0.44, 0.97] },
      { id: 'clerk', at: [-6.72, 152.0], r: 0.27 },
      { id: 'holes', at: [-3.28, 153.62], half: [0.17, 0.65] },
      { id: 'pegs', at: [-8.32, 152.0], half: [0.1, 1.15] },
      { id: 'crates', at: [-5.6, 154.35], half: [0.97, 0.3] },
      { id: 'builds', at: [-5.9, 149.62], half: [1.12, 0.28] },
      { id: 'magistrate', at: [-7.56, 154.41], half: [0.2, 0.22] },
    ],
    things: [
      { id: 'customs-stamp', at: [-5.88, 152.66], half: [0.24, 0.19], y: [0.88, 1.66], reach: 4.5, off: 1.4, sign: { top: 1.86 }, verb: 'stamp', work: { day: 'Stamp it: is it through?', night: 'Stamp it: is it through?' } },
      { id: 'customs-letter', at: [-5.85, 151.88], half: [0.3, 0.4], y: [0.85, 1.05], reach: 4.5, off: 1.4, sign: { top: 1.6 }, verb: 'lift', work: { day: 'Lift the weight: is that the whole letter?', night: 'Lift the weight: is that the whole letter?' }, post: 'half-a-rejection-is-a-month' },
      { id: 'customs-pegs', at: [-8.33, 152.0], half: [0.08, 1.05], y: [0.9, 2.2], reach: 5, off: 1.5, sign: { top: 2.4 }, verb: 'count', work: { day: 'Count the days it took', night: 'Count the days it took' } },
      { id: 'customs-crates', at: [-5.6, 154.35], half: [0.9, 0.26], y: [0.3, 1.2], reach: 5, off: 1.6, sign: { top: 1.05, side: 1.3 }, verb: 'split', work: { day: 'Take out what the letter objects to', night: 'Take out what the letter objects to' } },
      { id: 'customs-builds', at: [-5.9, 149.62], half: [1.05, 0.25], y: [0.8, 2.0], reach: 5, off: 1.6, sign: { top: 2.2 }, verb: 'submit', work: { day: 'Hand in the next build', night: 'Hand in the next build' } },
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

// Whether a solid that hides what is behind it (hides: from how high over the floor to how high) stands between two spots: who looks at a portrait is not
// told of the scroll on the shelf behind it.
function hidden({ at, r, half: [w, d] = [r, r], hides: [lo, hi] }, a, b) {
  const steps = Math.ceil(Math.hypot(b[0] - a[0], b[2] - a[2]) / 0.05);
  for (let k = 1; k < steps; k += 1) {
    const [x, y, z] = [0, 1, 2].map((i) => a[i] + ((b[i] - a[i]) * k) / steps);
    if (Math.abs(x - at[0]) < w && Math.abs(z - at[1]) < d && y > lo && y < hi) return true;
  }
  return false;
}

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
  if (inA && inB) return it.solids.some((s) => s.hides && hidden(s, a, b));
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
