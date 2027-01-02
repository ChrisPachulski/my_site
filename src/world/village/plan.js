// The village's plan: where everything outside the door stands. Plain data, no imports, so node, the
// checks and the engine all read the same numbers. What a visitor sees comes whole, in place, from
// world-models/town/export_site.py; this is that plan (world-models/town/layout.py) as the ground, the
// figures and the aim need it, and the two must agree.
//
// Frame: the room's own (src/world/shell.js). Metres, +y up, north -z, east +x. The room's floor is
// y = 0 and its centre the origin; the door is the south slot, so the town lies at +z.
// A position is [x, z] on the ground. A figure has no yaw: it faces the point in "faces".

export const GROUND = -0.45;                              // the town's ground under the room's floor: three risers of 0.15

// The Workshop's front, as modelled (civic.py rotunda()).
export const STYLOBATE = { x: [-12.2, 12.2], z: [13.0, 31.2], y: 0 };
export const STEPS = { x: [-12.2, 12.2], z: [31.2, 32.44], risers: 3, rise: 0.15, tread: 0.62 };   // walked as a ramp
const COLUMN_X = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => -10.8 + (21.6 / 7) * i);
export const COLUMNS = {
  h: 9.6, r: 0.64, base: 0.93,                            // base: half the side of the square base block
  at: [...COLUMN_X.map((x) => [x, 30]), ...[26.4, 22.8].flatMap((z) => [0, 2, 5, 7].map((i) => [COLUMN_X[i], z]))],
};
export const ANTAE = { half: [0.62, 0.36], at: [0, 2, 5, 7].map((i) => [COLUMN_X[i], 19.15]) };      // the piers where the porch meets the block
export const PASSAGE = { x: [-2.2, 2.2], z: [15.76, 19.0], h: 4.2 };   // through the block, between the bronze leaves folded back
export const DRUM = { inner: 13.0, outer: 15.6, foot: 16.02, top: 13.2, door: 5.0 };
export const WINGS = { x: [2.2, 11.5], z: [11, 19], top: 13.4 };         // the block the porch stands against, one to each side of the passage

// The piazza and what stands in it.
export const PIAZZA = { x: [-26.6, 26.6], z: [33, 79.6] };
export const FOUNTAIN = { at: [0, 55], r: 4.95 };         // its lower step
// The porch and the piazza: the forecourt's own ground. Its street's mouth (x -4..4 at z 79.6) and the two paths that leave the
// north corners (z 33.5..35.7, beyond x -27 and 27, a cypress either side of each) lead on into the other districts (districts/).
export const BOUNDS = { x: [-26.6, 26.6], z: [13, 79.6] };
// What the town wall and the aqueduct enclose, to the middle of each, and the gate's portcullis: nobody stands past it.
export const TOWN = { x: [-63.9, 57.4], z: [-34.9, 152.3] };

// The floor's commit graph carried outdoors: an inlaid line (index.js wayLine()), every run by its middle. A branch starts on the main line
// and ends in a node.
export const TRACE = {
  width: 0.22, plate: 1.2, node: 0.55,                    // its plates' length, about; and a node's radius
  stones: { z: [84, 118, 140], half: 0.47 },              // the street's stepping stones stand on its way (civic.py ground()): each carries its own length of it
  main: [[[0, 32.44], [0, 49.6]], [[0, 60.4], [0, 151]]],  // from the steps to the fountain's ring, and on down the street to the gate
  ring: { at: [0, 55], r: 5.4 },
  branches: [
    { to: 'grandline', run: [[0, 48.4], [-24.4, 48.4]] },
    { to: 'recask', run: [[0, 43.6], [24.4, 43.6]] },
    { to: 'mortgage-ops', run: [[0, 62.4], [24.4, 62.4]] },
  ],
  more: [                                                 // to the fold, the odeon, the library and the shrine, which keep no project
    { run: [[0, 34.6], [-36, 34.6], [-36, 19], [-38, 19]] },
    { run: [[0, 34.6], [36, 34.6], [36, 22.4], [40.6, 22.4]] },
    { run: [[0, 75.6], [-16, 75.6], [-16, 77.4]] },
    { run: [[0, 77], [7.2, 77], [7.2, 78.6]] },
  ],
  street: [                                               // to the domus, the garden and the post, over the road, up its kerb and across the footway
    { run: [[0, 110.5], [-3.2, 110.5]] },
    { run: [[0, 128], [3.8, 128]] },
    { run: [[0, 143], [-5.6, 143]] },
  ],
};

// Places. size is [width across the front, depth], yaw the way the front faces (radians about +y from +z:
// 0 south, Math.PI / 2 east, Math.PI north). project is src/content/projects.js's id.
export const PLACES = [
  { id: 'row-west', at: [-32.6, 56.2], yaw: Math.PI / 2, size: [37, 12], project: 'grandline' },
  { id: 'smithy', at: [32.6, 44], yaw: -Math.PI / 2, size: [14, 12], project: 'recask' },
  { id: 'counting-house', at: [32.6, 58.4], yaw: -Math.PI / 2, size: [13.2, 12], project: 'mortgage-ops' },
  { id: 'bakery', at: [32.6, 72.2], yaw: -Math.PI / 2, size: [13.6, 12], project: null },
  { id: 'library', at: [-16, 87.6], yaw: Math.PI, size: [21.2, 14], project: null },           // its porch is walked on (SURFACES)
  { id: 'shrine', at: [16, 92.35], yaw: Math.PI, size: [9.44, 6.6], project: null },           // its closed room, behind the porch at the top of its steps
  { id: 'fountain', at: [0, 55], yaw: 0, size: [10, 10], project: null },
];

// Smaller things that stand in the way: a circle (r) or a box (half: [x, z]).
export const PROPS = [
  { id: 'stall', at: [-15.4, 44.6], r: 1.9 },
  { id: 'stall', at: [-14.6, 65.4], r: 1.9 },
  { id: 'stall', at: [14.6, 66.4], r: 1.9 },
  { id: 'tavern-table', at: [-23.6, 47.4], r: 1.3 },                  // round, with those who sit and stand at it: a gap between two of them, too narrow for a visitor, held whoever walked straight at the tavern's door
  { id: 'tavern-table', at: [-23.9, 60.5], r: 1.3 },
  { id: 'forge', at: [25.7, 48.6], half: [0.8, 1.25] },
  { id: 'bellows', at: [25.8, 50.8], half: [0.7, 0.75] },
  { id: 'anvil', at: [23.8, 48.9], r: 0.4 },
  { id: 'trough', at: [24.1, 46.75], half: [0.35, 0.5] },
  { id: 'counting-table', at: [24.2, 53.4], r: 1.5 },                  // round, with the client, the banker and the pot, as the tavern's is: the gap between table and client held whoever came along the shops
  { id: 'strongbox', at: [24.2, 55.1], r: 0.8 },
  { id: 'oven', at: [24.7, 66.6], half: [1.6, 1.6] },
  { id: 'loaves', at: [22.8, 69.2], half: [0.6, 0.95] },
  { id: 'bench', at: [-7.5, 55], half: [0.25, 0.92] },
  { id: 'bench', at: [7.5, 55], half: [0.25, 0.92] },
  ...[[-22, 36.5], [22, 36.5], [-22, 75.4], [22.6, 79.0]].map((at) => ({ id: 'brazier', at, r: 0.36 })),      // the third stood in a column of the library's porch: it is out in front of the porch's step
  ...[[-25.6, 69.2], [-25.6, 63.03], [-25.6, 56.86], [-25.6, 50.69], [-25.6, 44.52], [-25.6, 38.35], [25.8, 65], [-25.4, 79]].map((at) => ({ id: 'amphora', at, r: 0.38 })),      // the jars, and not the spill beside them: so one steps between them and the wall, beside the tavern's door and the assay room's
  ...[[-13, 80], [-19, 80], [26, 39.5], [26, 53], [-26, 39]].map((at) => ({ id: 'pot', at, r: 0.4 })),
  // The library's porch and the shrine's: columns, a rack, the altar, the cheeks of the steps, and the podium's edges, 1.7 m up.
  ...[-26, -22, -18, -14, -10, -6].map((x) => ({ id: 'library-column', at: [x, 77.4], r: 0.34 })),
  ...[-7.6, -24.4].map((x) => ({ id: 'lectern', at: [x, 79.55], r: 0.35 })),
  { id: 'scroll-rack', at: [-22.4, 80.4], half: [0.85, 0.25] },
  { id: 'altar', at: [16, 79.1], half: [0.92, 0.62] },
  ...[-1, 1].flatMap((s) => [
    { id: 'shrine-cheek', at: [16 + 4.1 * s, 83.8], half: [0.68, 1.38] },
    { id: 'shrine-edge', from: [16 + 4.7 * s, 85.1], to: [16 + 4.7 * s, 89.1], r: 0.02 },
    { id: 'shrine-column', at: [16 + 3.95 * s, 85.8], r: 0.5 }, { id: 'shrine-column', at: [16 + 1.32 * s, 85.8], r: 0.5 }, { id: 'shrine-column', at: [16 + 3.95 * s, 88.5], r: 0.5 },
  ]),
  // By Office hours the awnings' poles. Where two awnings meet their poles stand 0.66 m apart: as thin as they are drawn, or nobody fits between them and whoever walks there is held.
  ...[0, 1, 2, 3, 4, 5].flatMap((i) => [-2.753, 2.753].map((d) => ({ id: 'awning-pole', at: [-24.33, 74.7 - 6.1667 * (i + 0.5) + d], r: 0.02, only: 'day' }))),
  { id: 'awning-pole', at: [24.33, 69.6], r: 0.09, only: 'day' },      // the bakery's awning has one: where the other would stand is the oven's dome, and that corner hangs from the wall
  { id: 'firewood', at: [23.9, 68.6], half: [0.35, 0.25] },
  ...[-1, 1].map((s) => ({ id: 'porch-niche', at: [7.65 * s, 19.35], r: 0.35 })),
  // Beside the ways out of it, and round the porch.
  { id: 'cart', at: [3.3, 84.4], half: [0.85, 1.75] },
  { id: 'ancestors', at: [9.1, 87], half: [0.55, 4.05] },
  { id: 'library-tower', at: [-5.1, 82.8], r: 2.5, only: 'night' },
  { id: 'old-olive', at: [7.9, 81.8], r: 0.8 },
  ...[-1, 1].flatMap((s) => [32.2, 36.3].map((z) => ({ id: 'cypress', at: [28.4 * s, z], r: 0.5 }))),
  ...[-1, 1].flatMap((s) => [[23.6, 24.5], [21.2, 30.4]].map(([x, z]) => ({ id: 'cypress', at: [s * (s > 0 && x > 23 ? 24.6 : x), z], r: 0.75 }))),
  { id: 'olive', at: [-19.5, 27], r: 0.5 },
  { id: 'olive', at: [20, 27.5], r: 0.5 },
];

// The street's stepping stones across it (town/civic.py crossings()), [x, half as wide]: the middle pair, sawn for the way line, is one to the feet.
export const CROSSING = [[-1.44, 0.28], [0, 0.36], [1.43, 0.28]];

// What is higher than the piazza, metres over it (districts/index.js, surfaces); the Workshop's own porch and steps are STYLOBATE and STEPS.
export const SURFACES = [
  { at: [-16, 78.75], half: [10.6, 1.85], y: 0.36 },
  { ramp: [[-16, 76.2, 0], [-16, 76.9, 0.36]], wide: 21.2 },
  { at: [16, 87.1], half: [4.7, 2.02], y: 1.7 },
  { ramp: [[16, 82.5, 0], [16, 85.1, 1.7]], wide: 7 },
  ...CROSSING.map(([x, half]) => ({ at: [x, 84], half: [half, 0.42], y: 0.25 })),
];

// What nothing behind it is seen through: boxes [x, z] with half their size, and how high over the ground they are solid, by day and
// after hours (sight.js).
export const HIDES = [
  { at: [-32.6, 56.2], half: [5.8, 18.3], top: [7.4, 7.4] },
  { at: [32.6, 44], half: [5.8, 6.8], top: [7.4, 7.4] },
  { at: [32.6, 58.4], half: [5.8, 6.4], top: [7.4, 7.4] },
  { at: [32.6, 72.2], half: [5.8, 6.6], top: [7.4, 7.4] },
  { at: [-16, 87.6], half: [10.4, 6.8], top: [7.4, 7.4] },
  { at: [0, 0], half: [10.9, 10.9], top: [13, 13] },
  { at: [0, 0], half: [14.4, 5.8], top: [13, 13] },
  { at: [0, 0], half: [5.8, 14.4], top: [13, 13] },
  { at: [-6.85, 17.1], half: [4.45, 1.8], top: [13.6, 13.6] },                              // the Workshop's front, either side of its passage
  { at: [6.85, 17.1], half: [4.45, 1.8], top: [13.6, 13.6] },
];

// The cast. One slot, two occupants: the register changes who stands there, never where or what they do.
// kind: 'dog' | 'wyrmling' | 'roman' | 'folk'; figure: the model's fig-<name> (its register's file).
// keeper: the project they keep, by which the companion knows whom to lead to; the post they open is in posts.js.
// pose names what figures.js moves; the pose itself is the model's.
const who = (day, night) => ({ day: { kind: 'roman', figure: day }, night: { kind: 'folk', figure: night } });
// Who keeps the visitor further off than the others do: the radius they take up on the ground, metres (ground.js, BODY, is everybody else's). For one who fills so much of the view from arm's reach that
// drawing them takes too long there (world-models/town/near/shoot-cost.mjs). tests/unit/village-people.test.mjs says how far it may go, and that no way between two of them is shut by it.
export const ROOM = { 'talk-a': 0.5, 'chat-a': 0.43 };
export const CAST = [
  { id: 'companion', at: [-0.95, 34.5], faces: [-0.61, 33.56], pose: 'wait', verb: 'call', keeper: null, day: { kind: 'dog', figure: 'dachshund-1' }, night: { kind: 'wyrmling', figure: 'wyrmling-wait' } },
  // Its two friends, by Office hours: friend is which of companion.js's friends each is. F on either calls the one that answers.
  // After hours the wyrmling comes alone.
  { id: 'companion-2', friend: 0, at: [-1.273, 34.414], faces: [-0.333, 34.756], pose: 'wait', verb: 'call', keeper: null, day: { kind: 'dog', figure: 'dachshund-2' }, night: { kind: 'nobody', figure: 'wyrmling-wait' } },
  { id: 'companion-3', friend: 1, at: [-0.827, 34.587], faces: [-1.401, 35.406], pose: 'wait', verb: 'call', keeper: null, day: { kind: 'dog', figure: 'dachshund-3' }, night: { kind: 'nobody', figure: 'wyrmling-wait' } },
  // The six nearest the visitor have a shadow of the shader's (index.js, nearest()). shade: what the others have in its place (figures.js, shaded()): nought is a
  // soft spot under the feet, more is how dark a long one from the sun is besides.
  // Who is about besides the keepers: nobody to ask. Their bodies are lent by the others (world-models/town/forecourt.py, COMPANY, which has the same places;
  // where they stand is the storyboard's, cast_place.py, but for the pair by the fountain, who leave the way round it free).
  // On the fountain's step with a jar, and beside her; on the Workshop's steps with a roll; two pairs talking.
  ...[
    ['talk-a', [3.4, 46.6], [4.5, 45.4]], ['talk-b', [4.5, 45.4], [3.4, 46.6]], ['chat-a', [-9.6, 40.6], [-8.2, 41.3]], ['chat-b', [-8.2, 41.3], [-9.6, 40.6]],
    ['water', [4.34, 55.85], [2, 53.6]], ['dabble', [3.66, 54.15], [0, 54.15]], ['reader', [-6.2, 32.08], [-4.8, 40]],
    // Four in a knot on the open paving, a child among them; two by the way into the street; one at the bakery's loaves, one before the shops across from it.
    ['knot-a', [-3.62, 44.55], [-4.65, 44.4]], ['knot-b', [-4.45, 43.38], [-4.65, 44.4]], ['knot-c', [-5.65, 44.25], [-4.65, 44.4]], ['knot-d', [-4.8, 45.42], [-4.6, 44.4]],
    ['mouth-a', [-4.4, 72.6], [-5.6, 71.7]], ['mouth-b', [-5.6, 71.7], [-4.4, 72.6]], ['customer', [22.7, 70.6], [22.8, 69.3], 0.4], ['shopper', [-23.1, 65.6], [-26, 65.9], 0.3],
    // Behind each stall and before it.
    ['seller-a', [-15.18, 44.27], [-14.15, 47.09], 0.3], ['buyer-a', [-15.88, 46.64], [-14.9, 44.9], 0.5], ['seller-b', [-16.41, 64.9], [-15.38, 62.08], 0.3],
    ['buyer-b', [-12.75, 65.45], [-14.5, 65.55], 0.5], ['seller-c', [13.08, 66.95], [12.05, 64.13], 0.3], ['buyer-c', [15.08, 64.36], [14.6, 66.1], 0.5],
    // At the library, one speaking from its porch, after hours an owl with a light over its hand, and three who listen.
    ['speaker', [-16.7, 77.2], [-19.5, 73.6], 0], ['listen-a', [-20.2, 72.8], [-16.7, 77.2], 0.5], ['listen-b', [-18.2, 73], [-16.7, 77.2], 0.5], ['listen-c', [-16.4, 73.7], [-16.7, 77.2], 0.5],
  ].map(([id, at, faces, shade = 0.62]) => ({ id, at, faces, pose: 'stand', shade, verb: null, keeper: null, ...(ROOM[id] ? { room: ROOM[id] } : {}), ...who(id + '-d', id + '-n') })),
  // On the bench, one telling and one hearing.
  ...[['teller', [-7.4, 54.42], [0, 54.42]], ['hearer', [-7.4, 55.03], [0, 55.03]]].map(([id, at, faces]) => ({ id, at, faces, pose: 'sit', shade: 0.5, verb: null, keeper: null, ...who(id + '-d', id + '-n') })),
  { id: 'player-a', at: [-23.6, 46.3], faces: [-23.6, 47.4], pose: 'sit', shade: 0, verb: 'ask', keeper: 'grandline', ...who('player-a-d', 'player-n1') },
  { id: 'watcher', at: [-22.2, 47.4], faces: [-22.9, 46.2], pose: 'stand', shade: 0.4, verb: 'ask', keeper: 'grandline', ...who('watcher-d', 'watcher-n') },
  { id: 'player-b', at: [-23.6, 48.5], faces: [-23.6, 47.4], pose: 'sit', shade: 0, verb: 'ask', keeper: 'grandline', ...who('player-d0', 'player-n0') },
  { id: 'smith', at: [23.7, 48.1], faces: [23.7, 49.1], pose: 'strike', shade: 0.3, verb: 'ask', keeper: 'recask', ...who('caster', 'badger-smith') },
  { id: 'apprentice', at: [25.2, 51.5], faces: [25.2, 50.5], pose: 'hold', shade: 0, verb: 'ask', keeper: 'recask', ...who('caster-boy', 'bellows-mouse') },
  { id: 'banker', at: [24.95, 53.3], faces: [23.9, 53.3], pose: 'sit', shade: 0, verb: 'ask', keeper: 'mortgage-ops', ...who('changer', 'raccoon-banker') },
  { id: 'client', at: [22.9, 53.7], faces: [23.9, 53.7], pose: 'point', shade: 0.3, verb: 'ask', keeper: 'mortgage-ops', ...who('client-d', 'client-n') },
  // Three walk, round and round (figures.js, walk()): path, how fast, how far along it at first, which arm swings. One crosses with a sack on the shoulder, one goes
  // down one side of the way line and up the other, one comes out of the street with a basket on the head and goes back into it, between the stones of its crossing. at is a stall, a bench and the cart, for the pigeons' reason.
  { id: 'porter', at: [-14.6, 65.4], faces: [-14.6, 66.4], pose: 'walk', verb: null, keeper: null, pace: 0.95, from: 21, free: ['L'], path: [[-18, 37.6], [-3, 37.4], [6.5, 42.4], [13.2, 50], [12.2, 62], [10.6, 69.5], [1, 68], [0.5, 77], [-5, 75], [-10.4, 70.5], [-19, 70], [-19.5, 56], [-19, 47]], ...who('porter-d', 'porter-n') },
  { id: 'stroller', at: [7.5, 55], faces: [7.5, 56], pose: 'walk', robe: true, verb: null, keeper: null, pace: 0.7, from: 3, free: ['R'], path: [[1.4, 36.6], [1.4, 47.8], [5.2, 51], [6.1, 55], [5.2, 59], [1.5, 62.4], [1.5, 73], [-1.5, 73], [-1.5, 62.4], [-5, 59.2], [-6, 55], [-5, 50.8], [-1.4, 47.8], [-1.4, 36.6]], ...who('stroller-d', 'stroller-n') },
  { id: 'comer', at: [3.3, 84.4], faces: [3.3, 85.4], pose: 'walk', verb: null, keeper: null, pace: 0.9, from: 2, free: ['L'], path: [[-0.78, 90], [-0.78, 79.5], [-3, 76.4], [-2.9, 68], [-2.4, 65.4], [2.4, 65.4], [7.2, 64.4], [9, 68.2], [4, 72.4], [0.78, 79], [0.78, 90]], ...who('comer-d', 'comer-n') },
  // The pigeons, by Office hours: twelve, three to a mesh. flock: the first's number, how many; roosts: where they settle, the first where they are met. at is the bench: whoever
  // is of the cast is solid there (ground.js), and it is so already. Nobody to ask.
  ...[0, 3, 6, 9].map((first, i) => ({ id: 'pigeons-' + (i + 1), at: [7.5, 55], faces: [7.5, 56], pose: 'flock', verb: null, keeper: null, flock: [first, 3], roosts: [[9.6, 59.2], [-9.6, 60.6], [-10.4, 46.4], [10.2, 41.4], [6.2, 71.6]], day: { kind: 'birds', figure: 'pigeon' }, night: { kind: 'nobody', figure: 'wyrmling-wait' } })),
];

export const KEEPER_VERB = { ask: 'Ask', call: 'Call' };

// The things that offer a piece of writing, as the cast does (posts.js says which): a box about [x, z] on the
// ground, half: [x, z], and y: from and to, over the ground there (over foot, for what stands on a porch). The models are the town's; these are where they
// stand (world-models/town/layout.py, props.py, places.py). kind: the entry in posts.js that several share.
// reach: from how far the thing can be asked, where 7 m is not it. sign: where its sign stands, where that is not
// over the middle of its box: top (over the ground), and side, metres to the right as the visitor sees it.
const several = (id, kind, box) => PROPS.filter((p) => p.id === id).map((p, i) => ({ id: kind + '-' + (i + 1), kind, at: p.at, ...box }));
export const THINGS = [
  { id: 'tavern-table', at: [-23.6, 47.4], half: [0.45, 0.75], y: [0.6, 1.0] },
  { id: 'spare-table', at: [-23.9, 60.5], half: [0.85, 1.1], y: [0, 1.0] },
  { id: 'forge', at: [25.6, 48.6], half: [0.75, 1.1], y: [0.4, 3.1] },
  { id: 'hoard', at: [24.2, 55.05], half: [0.65, 0.7], y: [0, 1.2], night: { y: [0, 1.6], sign: { top: 1.65 } } },                // a drake sleeps on it after hours
  { id: 'oven', at: [24.6, 66.6], half: [1.4, 1.5], y: [0, 2.4] },
  { id: 'loaves', at: [22.8, 69.2], half: [0.6, 0.95], y: [0.5, 1.1] },
  { id: 'scrolls', at: [-22.4, 80.4], half: [0.85, 0.3], y: [0.3, 2.5], foot: GROUND, reach: 9 },
  { id: 'lectern-1', kind: 'lectern', at: [-7.6, 79.55], half: [0.4, 0.4], y: [0.3, 1.7], foot: GROUND, reach: 8 },
  { id: 'lectern-2', kind: 'lectern', at: [-24.4, 79.55], half: [0.4, 0.4], y: [0.3, 1.7], foot: GROUND, reach: 8 },
  { id: 'shrine', at: [16, 79.1], half: [0.95, 0.7], y: [0, 1.8], reach: 10 },
  { id: 'olive', at: [7.9, 81.8], half: [1.4, 1.4], y: [0, 5], reach: 10, sign: { top: 1.3, side: 2.6 } },
  { id: 'fountain', at: FOUNTAIN.at, half: [2.7, 2.7], y: [0, 4.4], reach: 10, sign: { top: 1.9, side: 4.4 } },
  { id: 'bench-west', at: [-7.5, 55], half: [0.35, 0.95], y: [0, 0.75] },
  { id: 'bench-east', at: [7.5, 55], half: [0.35, 0.95], y: [0, 0.75] },
  { id: 'stall-cream', at: [-15.4, 44.6], half: [1.4, 1.1], y: [0, 2.7] },
  { id: 'stall-red', at: [-14.6, 65.4], half: [1.4, 1.1], y: [0, 2.7] },
  { id: 'stall-violet', at: [14.6, 66.4], half: [1.4, 1.1], y: [0, 2.7] },
  { id: 'cart', at: [3.3, 84.0], half: [0.85, 1.6], y: [0, 1.5], reach: 9 },
  ...several('brazier', 'brazier', { half: [0.4, 0.4], y: [0, 1.8], sign: { top: 2.15 } }),
  ...several('amphora', 'amphora', { half: [0.5, 0.5], y: [0, 0.95] }),
  ...[[-26.05, 50.9], [-26.05, 63.6], [26.05, 41.65], [26.05, 56.15], [26.05, 74.6]].map((at, i) => ({ id: 'shop-sign-' + (i + 1), kind: 'shop-sign', at, half: [0.4, 0.25], y: [2.65, 3.45], reach: 8 })),
  ...[-1, 1].map((s, i) => ({ id: 'cypress-' + (i + 1), kind: 'cypress', at: [28.4 * s, 32.2], half: [0.8, 0.8], y: [0, 5], reach: 9, sign: { top: 1.3, side: 3.4 } })),
  { id: 'fork', at: [0, 43.6], half: [0.6, 0.6], y: [-0.05, 0.1] },
  // On the Workshop's roof: the eagle on the pediment's peak, and after hours the dragon that stands on it. past: asked from
  // this far south and no nearer, where the Workshop's own front is not in the way; off: how far off is a good look at it.
  { id: 'sky', reach: 70, day: { at: [0, 30.5], half: [1.5, 1], y: [16.8, 19.2], past: 38, off: 28 }, night: { at: [0.5, 27], half: [8, 5], y: [17.5, 32.5], past: 46, off: 38, sign: { top: 35 } } },
];
