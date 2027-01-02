// The village's paints (SPEC.md, "Materials"): what each paint-<key> and glow-<key> material in a
// village model is painted with, per register. [css colour, roughness, emission]. Emission is a
// strength on the scale of rig.lit: 0 is unlit. A key a register never shows may be missing there.
// stone-<key> and lit-<key> stay the room's (palette.js): masonry that should match the rotunda
// uses stone-wall, stone-trim, stone-floor, stone-inset, stone-massing and stone-seam.
//
// The day values are the storyboard's (~/my_site-wt/village-storyboard/blender/village.py, DAY);
// the night ones its NIGHT_PAL. Emission figures there were for a path tracer: these are starting
// points for the room's renderer and are tuned on the frames.
export const PAINT = {
  day: {
    tile: ['#b9603a', 0.85, 0], tileDark: ['#a4502f', 0.85, 0],
    stucco: ['#e6c891', 0.9, 0], stuccoRose: ['#dba88a', 0.9, 0], stuccoPale: ['#efe3c4', 0.9, 0], dado: ['#b5583c', 0.9, 0],
    wood: ['#7a5a3c', 0.8, 0], void: ['#3a2f28', 1, 0], inlay: ['#8d7d55', 0.6, 0],
    awningViolet: ['#7a3fb0', 0.8, 0], awningCream: ['#f1e6c8', 0.8, 0], awningRed: ['#a8402e', 0.8, 0],
    water: ['#6fb3c8', 0.15, 0], cypress: ['#2f4a2e', 0.9, 0], pine: ['#3f6a3a', 0.9, 0], olive: ['#7d8f5a', 0.9, 0], trunk: ['#6b5038', 0.9, 0],
    grass: ['#a9b77a', 1, 0], dirt: ['#cdb98f', 1, 0], hill: ['#b5bd86', 1, 0],
    iron: ['#55524e', 0.5, 0], bronze: ['#9a7436', 0.45, 0], clay: ['#b7714a', 0.85, 0], gold: ['#e0b23c', 0.4, 0], bread: ['#d9a55a', 0.9, 0],
    fruit: ['#c7452f', 0.7, 0], fruitGold: ['#e0b23c', 0.7, 0], dark: ['#2e2a28', 0.9, 0], white: ['#f4f1ea', 0.8, 0], horn: ['#e8dcc0', 0.6, 0],
  },
  night: {
    tile: ['#2b2444', 0.8, 0], tileDark: ['#223040', 0.8, 0],
    plaster: ['#6d6478', 0.9, 0], plasterCool: ['#5c6076', 0.9, 0], timber: ['#241a18', 0.9, 0], slate: ['#2b2444', 0.8, 0], slateCool: ['#223040', 0.8, 0],
    chimney: ['#3f3c4b', 0.9, 0], dado: ['#35323f', 0.9, 0],
    wood: ['#3a2a22', 0.8, 0], void: ['#0d0b14', 1, 0], inlay: ['#2fe3e6', 0.6, 1.0],
    awningViolet: ['#5a2d8a', 0.8, 0], awningCream: ['#2b6f78', 0.8, 0], awningRed: ['#7a2a2a', 0.8, 0],
    water: ['#2fe3e6', 0.15, 0.5], cypress: ['#15262a', 0.9, 0], pine: ['#1a2e30', 0.9, 0], olive: ['#2a3a3a', 0.9, 0], trunk: ['#2a2020', 0.9, 0],
    grass: ['#1c2632', 1, 0], dirt: ['#262431', 1, 0], hill: ['#171826', 1, 0],
    iron: ['#3a3a44', 0.45, 0], bronze: ['#7a5c30', 0.45, 0], clay: ['#5a3c34', 0.85, 0], gold: ['#e0b23c', 0.35, 0.05], bread: ['#b98a4a', 0.9, 0],
    fruit: ['#2fe3e6', 0.3, 1.2], fruitGold: ['#ff4fc0', 0.3, 1.2], dark: ['#15131c', 0.9, 0], white: ['#e8e4dc', 0.8, 0], horn: ['#e8dcc0', 0.6, 0],
  },
};
// glow-<key>: self-lit pieces. A register that should not light one gives it emission 0.
export const GLOW = {
  day: { ember: ['#ff7a2a', 0.9, 1.0], node: ['#6f6038', 0.6, 0], eye: ['#2e2a28', 0.9, 0], seal: ['#c9bda2', 0.9, 0], slit: ['#4a4038', 1, 0] },
  night: {
    ember: ['#ff5a2a', 0.9, 2.4], node: ['#2fe3e6', 0.6, 1.2], eye: ['#ffd23a', 0.9, 2.5], seal: ['#b45cff', 0.9, 1.4], slit: ['#b45cff', 1, 1.6],
    window: ['#ffbd66', 0.9, 1.0], lantern: ['#ffb45a', 0.9, 2.4], cryo: ['#2fe3e6', 0.9, 2.0], magenta: ['#ff4fc0', 0.9, 2.0], lime: ['#b8f03a', 0.9, 2.0], violet: ['#b45cff', 0.9, 2.0],
  },
};
// Paints as the room's renderer wants them, over the starting points above (batch.js reads these first):
// its bloom takes what is strongly coloured (glow.js) and adds it round itself, which turned the
// storyboard's amber windows lemon. Paler, they stay lamplight and stay out of it. By day the open
// ground, lit whole by sun and sky, went to cream: deeper greens come out as the board's.
export const TUNED = {
  day: { 'paint-hill': ['#64694a', 1, 0], 'paint-grass': ['#666a48', 1, 0] },
  night: { 'paint-hill': ['#262a3e', 1, 0], 'paint-grass': ['#28323f', 1, 0], 'glow-window': ['#e3b988', 0.9, 0.92], 'glow-lantern': ['#ffd9a8', 0.9, 1.0], 'glow-ember': ['#f0682c', 0.9, 1.0] },
};
// The lights the night adds: a pooled point light at every lamp the town's models list (lantern, and
// ember in both registers), at the fountain (cryo), at each trace node (cryo, faint) and at the seal.
export const LIGHT = {
  lantern: { color: '#ffb06a', candela: 15, distance: 8 },
  porch: { color: '#ffa552', candela: 48, distance: 13 },
  shop: { color: '#ffae62', candela: 9, distance: 6, day: 0.14 },   // a lamp back in a shop, seen by what it lights
  ember: { color: '#ff8238', candela: 30, distance: 8, day: 0.08 },
  fountain: { color: '#2fe3e6', candela: 27, distance: 13 },
  node: { color: '#2fe3e6', candela: 3, distance: 4 },
  seal: { color: '#cdb4ff', candela: 160, distance: 26 },
  cyan: { color: '#5fe9ee', candela: 14, distance: 9 },                 // the garden's lit mushrooms, the stage's lamps, a wisp under the pergola
  magenta: { color: '#ff7fd2', candela: 11, distance: 8 },
  violet: { color: '#b88cff', candela: 26, distance: 12 },
  wisp: { color: '#fff0c4', candela: 9, distance: 7 },
};

// ---- the town ----
//
// Every key the town's generators use (world-models/town/palette.py, the one list), as this renderer
// draws it: [day, night, finish, light by day, light after hours]. The line is paler than the boards'
// '#58e2ee': the bloom takes strong colour (glow.js) and made a band of it.
// Light is on rig.lit's scale; the
// boards' glow is a path tracer's and is not. finish: material.js. The town's own table is read before
// the room's: both have a lit-fire and a lit-violet.
export const TOWN = {
  'stone-travertine': ['#d0c6b2', '#66647c', 'stone', 0, 0],
  'stone-marble': ['#cbc4b7', '#6a6884', 'marble', 0, 0],
  'stone-tufa': ['#a3957b', '#454458', 'ashlar', 0, 0],
  'stone-brick': ['#a06a4e', '#54424e', 'brick', 0, 0],
  'stone-granite': ['#d2cbbd', '#6a6884', 'granite', 0, 0],
  'stone-lead': ['#8f928f', '#4c4e66', 'ashlar', 0, 0],
  'stone-plaster': ['#d8ccb4', '#6a6478', 'plaster', 0, 0],
  'stone-plaster-ochre': ['#d3a967', '#7d7168', 'plaster', 0, 0],
  'stone-plaster-rose': ['#ca8c6e', '#7a5f64', 'plaster', 0, 0],
  'stone-dado': ['#8e4535', '#5a3440', 'dado', 0, 0],
  'stone-paving': ['#898683', '#4a4a5e', 'slab', 0, 0],
  'stone-paving-inset': ['#6b665e', '#3a3a4e', 'slab', 0, 0],
  'stone-basalt': ['#77736d', '#34344a', 'basalt', 0, 0],
  'stone-earth': ['#837361', '#454452', 'earth', 0, 0],
  'stone-grass': ['#8a9a5c', '#31454a', 'earth', 0, 0],
  'stone-hill': ['#a3b57c', '#2a3546', 'earth', 0, 0],
  'stone-ashlar': ['#bcb09a', '#56546c', 'ashlar', 0, 0],
  'stone-drum': ['#e0d6c1', '#5e5b73', 'drum', 0, 0],
  'stone-room': ['#a88a62', '#7a6250', 'room', 0, 0],
  'stone-counter': ['#c4bcae', '#66627a', 'counter', 0, 0],
  'stone-dark': ['#1e1712', '#0c0a13', 'flat', 0, 0],
  'stone-tile': ['#a86a4c', '#5a3c44', 'tile', 0, 0],
  'stone-slate': ['#4a4c5e', '#363a56', 'slate', 0, 0],
  'stone-timber': ['#74502f', '#3e2f33', 'wood', 0, 0],
  'stone-timber-dark': ['#40291a', '#251c24', 'wood', 0, 0],
  'stone-infill': ['#ece4d2', '#9a90a0', 'infill', 0, 0],
  'stone-thatch': ['#b99a5a', '#4a4350', 'earth', 0, 0],
  'stone-bronze': ['#8a6a34', '#6d5c4c', 'bronze', 0, 0],
  'stone-iron': ['#3b3b40', '#1f1f28', 'metal', 0, 0],
  'stone-gold': ['#c79a34', '#8a6a34', 'bronze', 0, 0],
  'stone-clay': ['#b57f5f', '#5e4048', 'clay', 0, 0],
  'stone-rope': ['#b59a6a', '#4b4450', 'sacking', 0, 0],
  'stone-cloth-violet': ['#5b3aa6', '#7a44d6', 'cloth', 0, 0],
  'stone-cloth-red': ['#b03a2a', '#70283a', 'cloth', 0, 0],
  'stone-cloth-cream': ['#f0e9d8', '#8f8aa0', 'cloth', 0, 0],
  'stone-cloth-blue': ['#2f5f9a', '#2a3c78', 'cloth', 0, 0],
  'stone-cloth-ochre': ['#d49a2a', '#8a6a3a', 'cloth', 0, 0],
  'stone-cloth-green': ['#3d7040', '#2c5648', 'cloth', 0, 0],
  'stone-cloth-brown': ['#7a5536', '#4a3838', 'cloth', 0, 0],
  'stone-cloth-teal': ['#2f8c8c', '#237078', 'cloth', 0, 0],
  'stone-wash-cream': ['#e8e0cd', '#8a869a', 'hung', 0, 0],
  'stone-wash-raw': ['#cdbb98', '#766d7a', 'hung', 0, 0],
  'stone-wash-ochre': ['#d8961c', '#8a6a3a', 'hung', 0, 0],
  'stone-wash-blue': ['#1e5294', '#2a3c78', 'hung', 0, 0],
  'stone-wash-red': ['#b4301f', '#70283a', 'hung', 0, 0],
  'stone-wash-teal': ['#1f8a88', '#237078', 'hung', 0, 0],
  'stone-wash-violet': ['#5630a8', '#7a44d6', 'hung', 0, 0],
  'stone-wash-green': ['#3c7438', '#2c5648', 'hung', 0, 0],
  'stone-frond-cypress': ['#43582f', '#213a3a', 'frond', 0, 0],
  'stone-frond-pine': ['#4b6c36', '#28463e', 'frond', 0, 0],
  'stone-needle-pine': ['#6d8238', '#33503f', 'needle', 0, 0],
  'stone-needle-rosemary': ['#66794a', '#33504a', 'needle', 0, 0],
  'stone-blade-grass': ['#7f8449', '#34474a', 'blade', 0, 0],
  'stone-blade-lavender': ['#8d74b8', '#5b5474', 'blade', 0, 0],
  'stone-crown-far': ['#35481f', '#161f28', 'crown', 0, 0],
  'lit-spray': ['#a9c8d4', '#63dfe8', 'spray', 0, 0.8],
  'lit-splash': ['#d2e2e8', '#8feaf0', 'splash', 0, 0.8],
  'stone-sprig-olive': ['#727f5a', '#364a4e', 'sprig', 0, 0],
  'stone-sprig-box': ['#56763f', '#365459', 'broad', 0, 0],
  'lit-blaze': ['#ff8a3a', '#ff8a3a', 'blaze', 1, 1.3],
  'lit-fall': ['#cfe2ea', '#63dfe8', 'fall', 0.25, 0.8],
  'stone-leaf-cypress': ['#7ba062', '#1d3338', 'leaf', 0, 0],
  'stone-leaf-pine': ['#4c7436', '#223f38', 'leaf', 0, 0],
  'stone-leaf-olive': ['#87936a', '#33464a', 'leaf', 0, 0],
  'stone-leaf-dry': ['#8f6a40', '#3a3444', 'leaf', 0, 0],      // fallen, and brown
  'stone-leaf-box': ['#54743c', '#3c5a60', 'leaf', 0, 0.14],
  'stone-bark': ['#80756c', '#352c36', 'bark', 0, 0],
  'stone-bark-olive': ['#8b8475', '#3a323a', 'gnarl', 0, 0],
  'stone-bread': ['#d9a65a', '#8a6a4a', 'bread', 0, 0],
  'stone-fruit-red': ['#c8402e', '#7a2c3a', 'fruit', 0, 0],
  'stone-fruit-gold': ['#e0a52e', '#8f6c36', 'fruit', 0, 0],
  'stone-fruit-plum': ['#533468', '#3f2a78', 'fruit', 0, 0],
  'stone-skin': ['#d9a27e', '#8a6a6c', 'flat', 0, 0],
  'stone-skin-deep': ['#8f5c3e', '#5a4048', 'flat', 0, 0],
  'stone-hair': ['#2c221c', '#17131b', 'flat', 0, 0],
  'stone-hair-grey': ['#9a968e', '#5a5868', 'flat', 0, 0],
  'stone-fur-tan': ['#c48a4e', '#8a6248', 'flat', 0, 0],
  'stone-fur-brown': ['#6e4a30', '#4c3632', 'flat', 0, 0],
  'stone-fur-grey': ['#8d8d94', '#5c5c6e', 'flat', 0, 0],
  // Leaves as large as a hand, each cut out of a card of its own (LEAF, below, says which leaf). Of each its old ones and its young.
  'stone-sprig-ivy': ['#44692f', '#28493c', 'broad', 0, 0],
  'stone-sprig-ivy-young': ['#547736', '#335c4a', 'broad', 0, 0],
  'stone-sprig-vine': ['#3f6a2c', '#28493c', 'broad', 0, 0],
  'stone-sprig-vine-young': ['#4d7430', '#2f5847', 'broad', 0, 0],
  'stone-sprig-laurel': ['#41692a', '#28493c', 'broad', 0, 0],
  'stone-sprig-laurel-young': ['#769540', '#335c4a', 'broad', 0, 0],
  'stone-sprig-acanthus': ['#3d692c', '#2a5443', 'broad', 0, 0],
  'stone-leaf-cabbage': ['#6f9a4a', '#30584a', 'leaf', 0, 0],
  'stone-leaf-heart': ['#86a552', '#3a6852', 'leaf', 0, 0],
  'stone-bract': ['#b04fc4', '#7a52c4', 'leaf', 0, 0],
  'stone-box': ['#3b5a2a', '#17322a', 'box', 0, 0],                   // clipped: one skin of small leaves
  'stone-cap-blue': ['#3f6468', '#33498c', 'cap', 0, 0],             // a toadstool's skin
  'stone-cap-red': ['#83391f', '#7e2c3c', 'cap', 0, 0],
  'lit-cap-cyan': ['#8fc7d8', '#7ff0ff', 'cap', 0, 1.4],          // a small mushroom's, lit from its gills
  'lit-cap-magenta': ['#b06aa0', '#ff6ad8', 'cap', 0, 1.4],
  'lit-cap-violet': ['#3a3344', '#c184ff', 'cap', 0, 1.4],
  'stone-fur-white': ['#efeadf', '#a5a2b8', 'flat', 0, 0],
  'stone-fur-black': ['#26242a', '#15141c', 'flat', 0, 0],
  'stone-fur-fox': ['#d0672a', '#9a4c2e', 'flat', 0, 0],
  'stone-fur-green': ['#6f9a4a', '#4a7a48', 'flat', 0, 0],
  'stone-scale-teal': ['#2f8a8a', '#2a7c84', 'scale', 0, 0],
  'stone-scale-red': ['#8a1f24', '#7a1c28', 'scale', 0, 0],
  'stone-scale-gold': ['#c79632', '#6c522a', 'scale', 0, 0],
  'stone-membrane': ['#5a1620', '#4a1424', 'cloth', 0, 0],
  'stone-wing': ['#6a2028', '#7a2a5e', 'cloth', 0, 0.30],
  'stone-horn': ['#e6dcc4', '#b0a8b0', 'flat', 0, 0],
  'stone-beak': ['#e0a030', '#b07a30', 'flat', 0, 0],
  'stone-feather': ['#4a3220', '#2a2026', 'flat', 0, 0],
  'stone-eye': ['#0e0c0c', '#0a0810', 'gloss', 0, 0],
  'lit-line': ['#8a6a35', '#72e5ef', 'brass', 0, 0.96],
  'lit-node': ['#5f8f3e', '#b8fbff', 'inlay', 0.06, 1.5],
  'lit-window': ['#241a12', '#ffdcae', 'window', 0, 0.95],
  'lit-lamp': ['#e9e2d0', '#ffe2b0', 'lamp', 0, 1.25],
  'lit-fire': ['#ff7a2e', '#ff7a2e', 'flame', 1, 1.5],
  'lit-ember': ['#ffb060', '#ffb060', 'flame', 1, 1.35],
  'lit-violet': ['#3a3344', '#c184ff', 'glow', 0, 1.4],
  'lit-cyan': ['#8fc7d8', '#7ff0ff', 'glow', 0, 1.4],
  'lit-water': ['#8fc0d8', '#4fcfda', 'water', 0, 0.55],
  'lit-wisp': ['#f4efe4', '#fff6c8', 'flat', 0, 1.5],
  'lit-eye': ['#0e0c0c', '#ffd24a', 'flat', 0, 1.8],
  'lit-seal': ['#a48440', '#efe0ff', 'seal', 0, 1.3],
  'lit-beam': ['#ffffff', '#b89cff', 'beam', 0, 0],
  'lit-magenta': ['#b06aa0', '#ff6ad8', 'glow', 0, 1.4],
  // The forecourt's trades (world-models/town/polish/).
  'stone-glaze-green': ['#5f6b38', '#2f5c56', 'glaze', 0, 0],
  'stone-glaze-blue': ['#3f6468', '#2c4684', 'glaze', 0, 0],
  'stone-glaze-honey': ['#8f5f28', '#7a5236', 'glaze', 0, 0],
  'stone-glaze-red': ['#83391f', '#6a2a30', 'glaze', 0, 0],
  'stone-glass': ['#a9c4b8', '#5e8290', 'glass', 0, 0],
  'stone-wicker': ['#a98450', '#5e4e4c', 'wicker', 0, 0],
  'stone-straw': ['#c9ac66', '#6c6052', 'straw', 0, 0],
  'stone-leather': ['#6e4326', '#46302e', 'leather', 0, 0],
  'stone-copper': ['#94573a', '#6c463e', 'bronze', 0, 0],
  'stone-paint-red': ['#96301f', '#5e2a34', 'painted', 0, 0],
  'stone-paint-blue': ['#2f5a78', '#2e3e6c', 'painted', 0, 0],
  'stone-paint-green': ['#3f6a48', '#29504a', 'painted', 0, 0],
  'stone-shutter-green': ['#76876a', '#3c4a4a', 'painted', 0, 0],      // paint the sun has had for years
  'stone-shutter-blue': ['#728892', '#3e4a62', 'painted', 0, 0],
  'stone-shutter-red': ['#8c5a49', '#563c40', 'painted', 0, 0],
  'stone-shutter-ochre': ['#a58b5e', '#5c5048', 'painted', 0, 0],
  // Flat paint on plaster (world-models/town/polish/fresco.py), and the duller half of what a dyer sells.
  'stone-fresco-red': ['#93372a', '#5c2a34', 'fresco', 0, 0],
  'stone-fresco-wine': ['#5c2220', '#3e202c', 'fresco', 0, 0],
  'stone-fresco-clay': ['#b4754e', '#694a52', 'fresco', 0, 0],
  'stone-fresco-brown': ['#6f472e', '#44313a', 'fresco', 0, 0],
  'stone-fresco-black': ['#302a27', '#1f1c24', 'fresco', 0, 0],
  'stone-fresco-grey': ['#7d766f', '#4a475a', 'fresco', 0, 0],
  'stone-fresco-cream': ['#e0d4b6', '#8c8698', 'fresco', 0, 0],
  'stone-fresco-ochre': ['#c08d42', '#756355', 'fresco', 0, 0],
  'stone-fresco-gold': ['#d9b064', '#857060', 'fresco', 0, 0],
  'stone-fresco-green': ['#4f6a46', '#2f4d49', 'fresco', 0, 0],
  'stone-fresco-violet': ['#5b3d60', '#42345e', 'fresco', 0, 0],
  'stone-fresco-blue': ['#4a6b80', '#35476a', 'fresco', 0, 0],
  'stone-cloth-madder': ['#8e4a3b', '#5a333c', 'cloth', 0, 0],
  'stone-cloth-sage': ['#7d8566', '#464f52', 'cloth', 0, 0],
  'stone-cloth-slate': ['#5a6673', '#38405a', 'cloth', 0, 0],
  'stone-cloth-dun': ['#ab9472', '#5f555a', 'cloth', 0, 0],
  'stone-clay-old': ['#93705a', '#53424a', 'clay', 0, 0],            // what has stood out in the rain: pipes, the leaves along an eave
  'stone-chamber': ['#8a6a48', '#17152a', 'window', 0, 0],           // a room behind a window that stands open by day; after hours, one with no lamp in it
  'stone-paint-cream': ['#ddd0b0', '#8a8496', 'painted', 0, 0],
  'stone-paint-black': ['#2a2522', '#1b1922', 'painted', 0, 0],
  'stone-wood-worn': ['#8f6d48', '#584640', 'wood', 0, 0],
  'stone-wood-handled': ['#5f4129', '#40302f', 'ware', 0, 0],        // where a hand has been for years: dark, and smooth
  'stone-wood-red': ['#74391f', '#4c2c2c', 'wood', 0, 0],
  'stone-wood-grey': ['#827867', '#4e4c5a', 'wood', 0, 0],
  'stone-soot': ['#1c1815', '#110e13', 'ware', 0, 0],
  'stone-ash': ['#9a948a', '#5c5866', 'ware', 0, 0],
  'stone-paper': ['#d8c296', '#a3928a', 'paper', 0, 0],
  'stone-wax': ['#e6d9bc', '#c8b8a4', 'ware', 0, 0],
  'stone-petal-red': ['#c23a34', '#d2557a', 'ware', 0, 0.38],
  'stone-petal-poppy': ['#b4140a', '#7a2434', 'ware', 0, 0],
  'stone-petal-white': ['#eee8dc', '#cfcae2', 'ware', 0, 0.22],
  'stone-petal-violet': ['#7a55b8', '#6a48b0', 'ware', 0, 0],
  'stone-petal-mauve': ['#a5859a', '#6d5a8e', 'ware', 0, 0],         // an acanthus' hoods
  'stone-petal-lip': ['#d6c3cb', '#9486b4', 'ware', 0, 0],           // and what hangs out from under them
  'stone-petal-gold': ['#e2ae34', '#94743c', 'ware', 0, 0],
  'stone-cheese': ['#dccb9a', '#8c7e5e', 'cheese', 0, 0],
  'stone-sooty': ['#40302a', '#1d1517', 'metal', 0, 0],
  'lit-char': ['#1f1713', '#120d0c', 'char', 0, 1],
  'stone-steel': ['#6c6f72', '#4a5162', 'metal', 0, 0],
  'stone-fish': ['#98a5ab', '#6c7a8c', 'ware', 0, 0],
  'stone-fruit-green': ['#7f9a44', '#46664c', 'fruit', 0, 0],
  'stone-fruit-rose': ['#cf7a62', '#c47c92', 'fruit', 0, 0.3],
  'lit-phial-cyan': ['#a3b574', '#3fdfee', 'phial', 0, 1.1],
  'lit-phial-magenta': ['#7a1b1e', '#ff5fcf', 'phial', 0, 1.1],
  'lit-phial-amber': ['#c4822a', '#ffb347', 'phial', 0, 1.1],
  'lit-phial-green': ['#988a2c', '#5ff08a', 'phial', 0, 1.1],
  'lit-phial-violet': ['#8f4a2a', '#a878ff', 'phial', 0, 1.1],
  // Along the wall (world-models/town/polish/west/).
  'stone-hay': ['#c2a868', '#8c7a5c', 'hay', 0, 0],
  // Clays of other kilns, papyrus brown with age, a cheese's rind.
  'stone-clay-red': ['#ad6c4d', '#5c3e44', 'clay', 0, 0],
  'stone-clay-buff': ['#be9b7a', '#665759', 'clay', 0, 0],
  'stone-clay-ochre': ['#bf9565', '#6a564e', 'clay', 0, 0],
  'stone-clay-rose': ['#bf9079', '#6c525a', 'clay', 0, 0],
  'stone-clay-pale': ['#d2b69c', '#787080', 'clay', 0, 0],
  'stone-paper-old': ['#a98654', '#7a665c', 'paper', 0, 0],
  'stone-melon': ['#6f8a1e', '#3f6420', 'fruit', 0, 0],
  'stone-rind': ['#a8804a', '#6b5238', 'cheese', 0, 0],
  'stone-bronze-old': ['#5f5434', '#4e4a42', 'bronze', 0, 0],
  'stone-ham': ['#7a5638', '#584238', 'ware', 0, 0],
  'stone-meat': ['#6a2a1c', '#4a2430', 'leather', 0, 0],
  'stone-sand': ['#c6a368', '#625968', 'grit', 0, 0],
  'stone-soil': ['#59442f', '#3d3743', 'grit', 0, 0],
};

// Which large leaf the shader cuts out of a card of these paints (finish.js, CUTOUT); of any other it cuts its finish's own sprays.
const LEAVES = ['ivy', 'vine', 'laurel', 'acanthus'];
export const LEAF = Object.fromEntries(LEAVES.flatMap((leaf, i) => [leaf, leaf + '-young'].map((k) => ['stone-sprig-' + k, i + 1])));
