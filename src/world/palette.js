// The site's two registers as the 3D room uses them. Every colour is a CSS string exactly as
// src/styles.css ships it (hex or oklch()); rig.color() turns one into a THREE.Color and
// rig.hex() into sRGB hex, and canvas drawing takes the string as it is.
//
//   palette('night')  After hours, the default: the room at 2am.
//   palette('day')    Office hours: the same room by day.
//
// ui:     the page tokens (html[data-vibe="cyberpunk"][data-accent="violet"] and
//         html[data-theme="light"][data-accent="violet"]), for the HUD and in-world signs.
// role:   the accents by the job each does in the One Voice Rule.
// aurora: the page's background washes, for the sky.
// stone:  albedos of the room's surfaces (what light falls on, not how they finally read).
// light, post: strengths for lights.js and the renderer.

const NIGHT = {
  mode: 'night',
  name: 'After hours',
  ui: {
    bg: '#07060d', bgElev: '#0d0b18', bgCard: '#0f0d1f',
    ink: '#e8ecff', inkDim: '#8b95c4', inkMute: 'oklch(0.60 0.07 275)',
    line: '#1a1832', lineBright: '#2a2852', lineQuiet: '#141128',
    accent: 'oklch(0.70 0.26 300)', accentSoft: 'oklch(0.70 0.26 300 / 0.22)', accentInk: '#07060d', accent2: 'oklch(0.82 0.21 195)',
  },
  role: {
    violet: 'oklch(0.70 0.26 300)',
    cryo: 'oklch(0.82 0.21 195)',
    sapphire: 'oklch(0.70 0.22 250)',
    fire: 'oklch(0.68 0.25 28)',
    chartreuse: 'oklch(0.88 0.20 125)',
    trace: 'oklch(0.82 0.21 195)',       // the gallery rail's neon: Cryo Blue after hours (SPEC.md, Phase 8)
    stamp: 'oklch(0.62 0.22 25)',
    reading: 'oklch(0.80 0.09 70)',
  },
  aurora: [
    { color: 'oklch(0.82 0.21 195)', alpha: 0.22 },
    { color: 'oklch(0.72 0.28 340)', alpha: 0.20 },
    { color: 'oklch(0.70 0.26 300)', alpha: 0.16 },
  ],
  stone: {
    floor: 'oklch(0.30 0.012 285)',
    wall: 'oklch(0.31 0.012 285)',
    bay: 'oklch(0.30 0.012 285)',
    dome: 'oklch(0.27 0.012 285)',
    trim: 'oklch(0.352 0.014 288)',
    massing: 'oklch(0.46 0.01 285)',
    seam: 'oklch(0.21 0.012 285)',
    inset: 'oklch(0.285 0.012 285)',
    // The paving's stones (paving.js) after hours, dark and polished; polish is each one's (marble, giallo, porphyry,
    // granite), shine how much of the room the floor gives back, veins how strongly the marble is drawn.
    paving: { marble: 'oklch(0.33 0.016 280)', vein: 'oklch(0.44 0.035 285)', giallo: 'oklch(0.30 0.035 310)', porphyry: 'oklch(0.21 0.045 320)', granite: 'oklch(0.25 0.014 260)', polish: [1.0, 0.95, 1.0, 0.7], shine: 1.45, veins: 0.75 },
  },
  sky: { zenith: 'oklch(0.13 0.05 280)', horizon: '#0d0b18' },
  light: {
    // Little broad light, cool above and violet off the floor: what models the stone is the sky's light from the oculus
    // (sky, below), the slot at the wall's foot and the lamps of the bays.
    hemiSky: 'oklch(0.62 0.035 268)', hemiGround: 'oklch(0.60 0.07 300)', hemi: 4.7,
    slot: 0.85, halo: 0.24, haloHeight: 0.9, domeHalo: 0.05, hairColor: 'oklch(0.70 0.26 300)', hairline: 0.3, lineFloor: 0.55, lineSpill: 1.0, slotSpill: 0.95, seal: 0.9,
    slitGlow: '#8b95c4', slitGlowStrength: 0.09, joints: 0.22,
    // The bays take a faint warm light reaching in from the room (rig.stone's lift), so each alcove
    // reads as a volume over the violet at its foot in neutral night stone, not a black void.
    bayLift: 'oklch(0.62 0.02 260)', bayLiftStrength: 0.06,
    // The sky's light from the oculus (lights.js): candela, how far it reaches, its half angle and the softness of its shades.
    sky: { color: 'oklch(0.78 0.07 265)', strength: 950, reach: 27, angle: 1.13, soft: 2.4 },
    // The soft light (shade.js register).
    soft: { open: 0.5, lean: 0.12, toward: [-0.34, -0.94], back: 7.6, from: [0, 1.4, 0] },
    hero: 1.0, oculus: 0.7, sun: 0, bounce: 0, shaft: 0.012,
    // Walk mode: the fill times walkFill and a light of lantern candela carried over the eye and lanternBack
    // metres behind it, reaching lanternReach metres.
    walkFill: 1.5, lantern: 34, lanternBack: 0.9, lanternReach: 13, lanternColor: '#cbbcff',
    // The order: travertine grain, the cove light on the cornice (into the lowest coffers), the
    // aurora's tint on the collar, the collar's one hairline, letters cut in the stone.
    grain: 0.05, cove: 0.225, coveHeight: 2.6, auroraTint: 0.06, footAo: 0.85,
    collarLine: 'oklch(0.70 0.26 300)', collarLineStrength: 0.45,
    // Night letters catch the cove light: lighter than the frieze face, never emissive; the lip is the cut's shadow.
    cutInk: 'oklch(0.78 0.06 295)', cutLip: 'oklch(0.20 0.012 285)', friezeGround: 'oklch(0.31 0.012 285)',
  },
  post: { exposure: 1.3, bloom: 0.5, bloomRadius: 0.42, fog: '#0d0b18', fogDensity: 0.0065, env: 0.45 },
};

const DAY = {
  mode: 'day',
  name: 'Office hours',
  ui: {
    bg: '#f4efe4', bgElev: '#ebe5d6', bgCard: 'oklch(0.99 0.005 280)',
    ink: '#1a1713', inkDim: '#5b5347', inkMute: '#6a6357',
    line: '#ddd5c3', lineBright: '#c8bfa9', lineQuiet: '#e6dfcc',
    accent: 'oklch(0.52 0.18 300)', accentSoft: 'oklch(0.52 0.18 300 / 0.16)', accentInk: '#f4efe4', accent2: 'oklch(0.47 0.09 195)',
  },
  role: {
    violet: 'oklch(0.52 0.18 300)',
    cryo: 'oklch(0.47 0.09 195)',
    sapphire: 'oklch(0.70 0.22 250)',
    fire: 'oklch(0.68 0.25 28)',
    chartreuse: 'oklch(0.55 0.16 125)',
    trace: 'oklch(0.55 0.16 125)',       // by day the chartreuse it has always been
    stamp: 'oklch(0.62 0.22 25)',
    reading: 'oklch(0.80 0.09 70)',
  },
  aurora: [
    { color: 'oklch(0.52 0.18 300)', alpha: 0.16 },
    { color: 'oklch(0.52 0.18 300)', alpha: 0.10 },
    { color: 'oklch(0.70 0.14 300)', alpha: 0.12 },
  ],
  stone: {
    floor: '#d8ceb6',
    wall: '#e4dcc9',
    bay: '#e8e1d0',
    dome: '#f4efe4',
    trim: '#f4efe4',
    massing: '#c8bfa9',
    seam: '#c8bfa9',
    inset: '#cdc1a6',                                 // the card's paper, a shade down
    paving: { marble: '#ded7c9', vein: '#5b5a62', giallo: '#bb9a5e', porphyry: '#64463f', granite: '#837f7b', polish: [0.95, 0.9, 1.0, 0.6], shine: 1.0, veins: 0.9 },
  },
  sky: { zenith: 'oklch(0.91 0.025 225)', horizon: '#f4efe4' },
  light: {
    // Sunlit stone: a warm skylight from the oculus and a warmer bounce off the paving.
    hemiSky: '#f3f1ec', hemiGround: '#cdbd9f', hemi: 0.2,
    slot: 0.9, halo: 0.0, haloHeight: 1.0, domeHalo: 0.0, hairColor: '#c8bfa9', hairline: 1.0, lineFloor: 0, seal: 0,
    slitGlow: '#f4efe4', slitGlowStrength: 0, joints: 0.17,
    bayLift: '#fff3e0', bayLiftStrength: 0.0,
    // The sun: a directional light whose only way in is the oculus (and the slits and the door),
    // so it throws a crisp disc; the bounce is a warm point light just off where the disc lands.
    // By day the hero lights are mostly sunlight in their role's tint (lights.js DAY_WARM).
    sky: { color: '#fbf6ea', strength: 800, reach: 27, angle: 1.13, soft: 2.4 },
    soft: { open: 0.9, lean: 0.14, toward: [-0.34, -0.94], back: 0.97, from: [-3.3, 0.4, -9.0] },
    hero: 0.45, oculus: 0, sun: 6.0, beam: 11, bounce: 9, shaft: 0.004,
    walkFill: 1, lantern: 0, lanternBack: 0.9, lanternReach: 13, lanternColor: '#fff0d6',   // the day room is lit already
    grain: 0.08, cove: 0, coveHeight: 1, auroraTint: 0.27, footAo: 0.62,
    collarLine: '#5b5347', collarLineStrength: 1,
    cutInk: '#463d31', cutLip: '#f4efe4', friezeGround: '#ebe5d6',
  },
  post: { exposure: 0.95, bloom: 0, bloomRadius: 0.35, fog: '#efe7d6', fogDensity: 0.0022, env: 0.2 },
};

export function palette(mode = 'night') {
  if (mode === 'night') return NIGHT;
  if (mode === 'day') return DAY;
  throw new Error('palette: no mode ' + JSON.stringify(mode) + ' (night or day)');
}

export const MODES = ['night', 'day'];
