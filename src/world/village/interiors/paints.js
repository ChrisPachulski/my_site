// What an inside's pieces are painted with (world-models/town/interiors/paints.py has the same names in the same order: a piece carries its
// paint's number). [colour by day, after hours, roughness, KIND, more]. metal: 0 to 1, how much of its light is its reflection. lit: a strength
// it gives off itself, on the scale of what falls on it. No three: node reads it.
export const KIND = { plain: 0, brick: 1, plaster: 2, flag: 3, stone: 4, wood: 5, forged: 6, polished: 7, clay: 8, coal: 9, weave: 10, ember: 11, hot: 12, flame: 13, glass: 14, water: 15, scale: 16, boards: 17, skin: 18, veined: 19, sectile: 20, starred: 21, mosaic: 22, joinery: 23, carved: 24 };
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
  // The shrine's: cut stone, polished; a floor of it in a pattern; a blue ground with gilt stars; red paint; gilding.
  sectile: ['#b9ab98', '#8f8698', 0.30, 'sectile'],
  pavon: ['#d6c9ba', '#a89fb4', 0.32, 'veined'],
  giallo: ['#c8923f', '#b07a48', 0.30, 'veined'],
  porphyry: ['#6b2326', '#5c2434', 0.26, 'veined'],
  verde: ['#2c5a44', '#275a58', 0.28, 'veined'],
  azure: ['#1f4574', '#1b2c96', 0.7, 'starred'],
  rubro: ['#8e2f20', '#7a2a3a', 0.8, 'plain'],
  gilt: ['#dca23c', '#dba24a', 0.24, 'polished', { metal: 0.95 }],
  mosaic: ['#d8cdb8', '#9d94a8', 0.42, 'mosaic'],                     // the counting house's floor: black and white cubes
  walnut: ['#7a4a2a', '#604038', 0.40, 'joinery'],                   // furniture: planed, and waxed for years
  walnutdark: ['#452a1b', '#3a292a', 0.46, 'joinery'],
  statuary: ['#cdbfa8', '#8d84a2', 0.50, 'carved'],                   // a portrait's marble: close-grained, rubbed smooth
  imago: ['#dcc9a2', '#a8957c', 0.62, 'carved'],                     // an old mask's wax, gone pale and dull
  deal: ['#8a6038', '#70503a', 0.74, 'joinery'],                     // a work table's: scrubbed, and never waxed
};
