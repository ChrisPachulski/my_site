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
    grass: ['#a9b77a', 1, 0], dirt: ['#cdb98f', 1, 0], hill: ['#b5bd86', 1, 0], hillFar: ['#c7ceae', 1, 0],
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
    grass: ['#1c2632', 1, 0], dirt: ['#262431', 1, 0], hill: ['#171826', 1, 0], hillFar: ['#1d1e30', 1, 0],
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
  day: { 'paint-hill': ['#74874a', 1, 0], 'paint-hillFar': ['#8b9b78', 1, 0], 'paint-grass': ['#82904f', 1, 0] },
  night: { 'glow-window': ['#e3b988', 0.9, 0.92], 'glow-lantern': ['#ffd9a8', 0.9, 1.0], 'glow-ember': ['#f0682c', 0.9, 1.0] },
};
// The lights the night adds: a pooled point light at every node named lantern-<n> (warm) and
// ember-<n> (both registers), at the fountain (cryo) and at each trace node (cryo, faint).
export const LIGHT = {
  lantern: { color: '#ffb873', candela: 30, distance: 9 },
  ember: { color: '#ff6a2a', candela: 60, distance: 10, day: 0.25 },
  fountain: { color: '#2fe3e6', candela: 40, distance: 12 },
  node: { color: '#2fe3e6', candela: 3, distance: 4 },
};
