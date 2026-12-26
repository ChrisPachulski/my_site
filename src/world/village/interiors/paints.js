// What an inside's pieces are painted with (world-models/town/interiors/paints.py has the same names in the same order: a piece carries its
// paint's number). [colour by day, after hours, roughness, KIND, more]. metal: 0 to 1, how much of its light is its reflection. lit: a strength
// it gives off itself, on the scale of what falls on it. No three: node reads it.
export const KIND = { plain: 0, brick: 1, plaster: 2, flag: 3, stone: 4, wood: 5, forged: 6, polished: 7, clay: 8, coal: 9, weave: 10, ember: 11, hot: 12, flame: 13, glass: 14, water: 15, scale: 16, boards: 17, skin: 18, mosaic: 19, fresco: 20, card: 21, back: 22, glaze: 23, gem: 24, gilt: 25, veined: 26, sectile: 27, starred: 28, cubes: 29, joinery: 30, carved: 31, domusGarden: 32, domusFloor: 33, domusRug: 34, domusDay: 35, domusSky: 36, domusJar: 37, libraryfloor: 40, librarystack: 41, librarylid: 42, libraryroll: 43, librarybook: 44, librarygiallo: 45, librarywall: 46, tenementwall: 60, tenementfloor: 61, tenementsky: 62, tenementfir: 63, tenementwood: 64, tenementplume: 65, tenementpaint: 66, tenementcrumple: 67, gatehouseWall: 70, gatehouseFloor: 71, gatehouseVault: 72, gatehouseVista: 73, gatehouseLamp: 74, gatehousePane: 75, gatehouseShade: 76, gatehouseCloth: 77 };
export const PAINTS = {
  brick: ['#9c5638', '#7d4a44', 0.88, 'brick'],
  plaster: ['#d3b98e', '#8d7a86', 0.9, 'plaster'],
  flag: ['#8d8375', '#6e6876', 0.72, 'flag'],
  stone: ['#b7aa92', '#8b8494', 0.78, 'stone'],
  oak: ['#7e5530', '#5e4034', 0.62, 'wood'],
  oakdark: ['#4a3020', '#3a2a2a', 0.72, 'wood'],
  iron: ['#3b3a3c', '#34343d', 0.52, 'forged', { metal: 0.75 }],
  ironworn: ['#8b8a88', '#8a8794', 0.30, 'forged', { metal: 0.95 }],
  bronze: ['#c08a3e', '#c98f48', 0.26, 'polished', { metal: 0.95 }],
  clay: ['#b26a45', '#96604f', 0.82, 'clay'],
  coal: ['#1b1a1c', '#17161c', 0.55, 'coal'],
  ash: ['#5b554f', '#4f4a52', 1, 'coal'],
  leather: ['#5d3520', '#4a2a26', 0.55, 'plain'],
  cloth: ['#a03d2a', '#5b2f6e', 0.95, 'weave'],
  rope: ['#a98d5e', '#8d7762', 0.95, 'weave'],
  straw: ['#c2a050', '#93794e', 0.95, 'plain'],
  wax: ['#c9953f', '#c08a4a', 0.4, 'carved'],
  marble: ['#d8d0c0', '#b3adc0', 0.35, 'stone'],
  ember: ['#ff6a22', '#ff6426', 0.9, 'ember', { lit: 1.25 }],
  hot: ['#ff9a3c', '#ff9240', 0.6, 'hot', { lit: 1.5 }],
  flame: ['#ffb35c', '#ffc070', 0.9, 'flame', { lit: 3 }],
  glass: ['#7fb0a0', '#5fd7e0', 0.08, 'glass'],
  water: ['#1f2b2c', '#143a44', 0.05, 'water'],
  scale: ['#7c2f22', '#a8462c', 0.38, 'scale', { metal: 0.25 }],
  horn: ['#cdb994', '#c9b7a0', 0.42, 'plain'],
  eye: ['#e0a030', '#ffc648', 0.1, 'plain', { lit: 0.22 }],
  copper: ['#c06a40', '#c8703f', 0.28, 'polished', { metal: 0.95 }],
  soot: ['#201c1a', '#1c1a20', 0.95, 'plain'],
  limewash: ['#cfc2a8', '#8f8798', 0.92, 'plain'],
  lead: ['#6d7074', '#5f6272', 0.45, 'forged', { metal: 0.7 }],
  parch: ['#d6bf8e', '#c0a888', 0.85, 'plain'],
  crystal: ['#9fd0e0', '#58c8dc', 0.08, 'glass', { lit: 0.12 }],
  boards: ['#56381f', '#443030', 0.8, 'boards'],
  membrane: ['#6e3a2c', '#6a3230', 0.5, 'skin'],
  mosaic: ['#d9cdb4', '#a79fb4', 0.42, 'mosaic'],
  fresco: ['#d8c49a', '#a99a9c', 0.8, 'fresco'],
  card: ['#e2d2ac', '#e6d8ba', 0.5, 'card'],
  back: ['#7a2a20', '#33265e', 0.45, 'back'],
  lacquer: ['#5e2b1c', '#54241f', 0.34, 'wood'],
  felt: ['#4c6b3a', '#1f6a47', 0.95, 'weave'],
  glaze: ['#ffffff', '#ffffff', 0.16, 'glaze'],
  gem: ['#ffffff', '#ffffff', 0.08, 'gem', { lit: 1 }],
  shade: ['#d9a04a', '#2fae62', 0.12, 'glass', { lit: 0.55 }],
  gold: ['#eeb045', '#e6b050', 0.24, 'gilt', { metal: 0.55 }],
  paper: ['#e4d2a6', '#e8c98e', 0.9, 'plain', { lit: 0.10 }],
  sky: ['#cfe2ff', '#4a4f9a', 1, 'plain', { lit: 1.6 }],
  feather: ['#8d7355', '#8a7a70', 0.75, 'scale'],
  hide: ['#6d6a3c', '#5f7a44', 0.42, 'plain'],
  touch: ['#3c4148', '#23262e', 0.22, 'plain'],
  phial: ['#ffffff', '#ffffff', 0.08, 'gem', { lit: 0.20 }],
  wine: ['#7a1522', '#8c1a30', 0.06, 'water', { lit: 0.22 }],
  streak: ['#e0ab4a', '#e6b050', 0.42, 'plain', { metal: 0.25 }],
  // The shrine's: cut stone, polished; a floor of it in a pattern; a blue ground with gilt stars; red paint; gilding.
  sectile: ['#b9ab98', '#8f8698', 0.30, 'sectile'],
  pavon: ['#d6c9ba', '#a89fb4', 0.32, 'veined'],
  giallo: ['#c8923f', '#b07a48', 0.30, 'veined'],
  porphyry: ['#6b2326', '#5c2434', 0.26, 'veined'],
  verde: ['#2c5a44', '#275a58', 0.28, 'veined'],
  azure: ['#1f4574', '#1b2c96', 0.7, 'starred'],
  rubro: ['#8e2f20', '#7a2a3a', 0.8, 'plain'],
  gilt: ['#dca23c', '#dba24a', 0.24, 'polished', { metal: 0.95 }],
  cubes: ['#d8cdb8', '#9d94a8', 0.42, 'cubes'],                       // the counting house's floor: black and white cubes
  walnut: ['#7a4a2a', '#604038', 0.40, 'joinery'],                   // furniture: planed, and waxed for years
  walnutdark: ['#452a1b', '#3a292a', 0.46, 'joinery'],
  statuary: ['#cdbfa8', '#8d84a2', 0.50, 'carved'],                   // a portrait's marble: close-grained, rubbed smooth
  imago: ['#dcc9a2', '#a8957c', 0.62, 'carved'],                     // an old mask's wax, gone pale and dull
  deal: ['#8a6038', '#70503a', 0.74, 'joinery'],                     // a work table's: scrubbed, and never waxed
  // The library's (library.js draws them): a floor of large squares and rounds, the shelves of the gallery with what stands on them, the painted ground of its ceiling.
  libraryfloor: ['#c4b69e', '#94899c', 0.30, 'libraryfloor'],
  librarystack: ['#4a3020', '#3a2a2a', 0.7, 'librarystack'],
  librarylid: ['#7a1f18', '#1d2358', 0.7, 'librarylid'],
  libraryroll: ['#d6bf8e', '#c0a888', 0.8, 'libraryroll'],                // a roll's end and side, and a bound book's back, for the shelves within reach
  librarybook: ['#ffffff', '#ffffff', 0.46, 'librarybook'],
  librarygiallo: ['#c8923f', '#b28d60', 0.22, 'librarygiallo'],              // its columns: the shrine's yellow marble, veined right through
  librarywall: ['#d0c2ae', '#ab9da8', 0.30, 'librarywall'],                 // its walls: purple-veined marble in slabs
  libraryband: ['#6a1f18', '#571a22', 0.85, 'plain'],                      // the band the subjects are written on, and a cushion
  libraryniche: ['#24634a', '#5e1c24', 0.25, 'librarygiallo'],              // behind the statue: green porphyry, after hours red
  // The domus's: a garden painted on its walls, its floor, a braided rug, the skies on its wheel of the day (domus.js has their kinds), and what is in the house.
  'domus-garden': ['#a9c3b4', '#23474c', 0.82, 'domusGarden'],
  'domus-floor': ['#a4583f', '#6a4a36', 0.46, 'domusFloor'],
  'domus-rug': ['#c9a878', '#a98f86', 0.95, 'domusRug'],
  'domus-day': ['#e0cf9f', '#d6c4a4', 0.55, 'domusDay'],
  'domus-green': ['#3f6a3c', '#2f6440', 0.42, 'wood'],
  'domus-red': ['#b3261c', '#b02a2a', 0.34, 'plain'],
  'domus-cream': ['#e6d8b8', '#cdbda6', 0.60, 'plain'],
  'domus-blue': ['#2f5f9a', '#2f4f9c', 0.55, 'plain'],
  'domus-coat': ['#7c4420', '#6a4230', 0.70, 'plain'],
  'domus-crust': ['#b9783a', '#a56a3a', 0.85, 'plain'],
  'domus-foil': ['#8fc0e0', '#7ab4e6', 0.22, 'plain', { metal: 0.45 }],
  'domus-puff': ['#e8953a', '#e88a34', 0.80, 'plain'],
  'domus-sky': ['#a9cce6', '#222a66', 1, 'domusSky'],
  'domus-wool': ['#e4d9bd', '#a79fc4', 0.95, 'weave'],
  'domus-moss': ['#5f7a45', '#3d6a50', 0.95, 'weave'],
  'domus-jar': ['#ffffff', '#ffffff', 0.12, 'domusJar', { lit: 0.62 }],
  'domus-glass': ['#ffffff', '#ffffff', 0.06, 'domusJar', { lit: 0.62 }],
  'domus-lantern': ['#ffffff', '#ffffff', 0.24, 'domusJar', { lit: 0.62 }],
  'domus-copper': ['#c06a40', '#c8703f', 0.46, 'polished', { metal: 0.45 }],      // cooked with every day: it shows the fire, not the room
  // The copy house's: its painted walls, a floor of small bricks laid in ears of corn, the light court behind its window, a fir's shade, a heron's feathers (tenement.js has their kinds).
  tenementwall: ['#e6d9ba', '#1d3a35', 0.78, 'tenementwall'],
  tenementfloor: ['#c08a5a', '#6a4632', 0.42, 'tenementfloor'],
  tenementsky: ['#bfd8ea', '#1c2560', 1, 'tenementsky'],
  tenementfir: ['#3f6f3c', '#2a5f4a', 0.6, 'tenementfir'],
  tenementplume: ['#8d97a2', '#8a93b4', 0.62, 'tenementplume'],
  tenementgreen: ['#27543c', '#1f4a40', 0.34, 'tenementpaint'],                 // painted cupboards and boards
  tenementred: ['#a52a1e', '#7c2029', 0.30, 'tenementpaint'],
  tenementenamel: ['#eee4cc', '#dccdb0', 0.20, 'plain'],
  tenementblue: ['#2a5590', '#2f56a8', 0.24, 'plain'],
  tenementamber: ['#d98a2a', '#e09438', 0.14, 'plain', { lit: 0.10 }],
  tenementbrass: ['#c79a4c', '#c8964e', 0.34, 'polished', { metal: 0.80 }],   // handled every day: it shows the lamp, not the room
  tenementpear: ['#a06a3a', '#80503a', 0.38, 'tenementwood'],                // three woods more, so that not all of it came out of one tree
  tenementmahogany: ['#532619', '#4a2224', 0.26, 'tenementwood'],
  tenementebony: ['#4e382b', '#33272b', 0.24, 'tenementwood'],
  tenementcrumple: ['#e6dabb', '#ece0c8', 0.9, 'tenementcrumple'],           // a sheet rolled up between two hands
  // The gate house's: its ashlar over a painted foot, its floor of bricks on edge, the brick of its vault, the road behind the small gate, the lamps of the tests, a lit glass (gatehouse.js has their kinds).
  'gatehouse-wall': ['#c4ad86', '#8a7f92', 0.80, 'gatehouseWall'],
  'gatehouse-floor': ['#a9674a', '#74504a', 0.56, 'gatehouseFloor'],
  'gatehouse-vault': ['#a8674a', '#7c4f4c', 0.88, 'gatehouseVault'],
  'gatehouse-vista': ['#ffffff', '#ffffff', 1, 'gatehouseVista'],
  'gatehouse-lamp': ['#ffffff', '#ffffff', 0.10, 'gatehouseLamp'],
  'gatehouse-pane': ['#ffffff', '#ffffff', 0.30, 'gatehousePane'],
  'gatehouse-shade': ['#d9a04a', '#1f9a58', 0.10, 'gatehouseShade'],
  'gatehouse-wool': ['#4c6b3a', '#35603c', 0.97, 'gatehouseCloth'],
  'gatehouse-linen': ['#b9a684', '#74655a', 0.97, 'gatehouseCloth'],
  'gatehouse-walnut': ['#573119', '#4a2c20', 0.46, 'joinery'],
  'gatehouse-coat': ['#a86a34', '#8a5a34', 0.72, 'gatehouseCloth'],
};
