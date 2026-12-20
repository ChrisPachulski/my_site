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
    trim: 'oklch(0.36 0.012 285)',
    massing: 'oklch(0.46 0.01 285)',
    seam: 'oklch(0.21 0.012 285)',
    inset: 'oklch(0.285 0.012 285)',                  // the paving's second tone
  },
  sky: { zenith: 'oklch(0.13 0.05 280)', horizon: '#0d0b18' },
  light: {
    // Cool above, a warm low bounce from the floor: the stone's value varies warm to cool while the
    // violet slot and halos keep the voice.
    hemiSky: 'oklch(0.62 0.025 270)', hemiGround: 'oklch(0.42 0.03 60)', hemi: 3.4,
    slot: 0.85, halo: 0.14, haloHeight: 1.3, domeHalo: 0.05, hairColor: 'oklch(0.70 0.26 300)', hairline: 0.3, lineFloor: 0.55, seal: 0.9,
    slitGlow: '#8b95c4', slitGlowStrength: 0.09, joints: 0.22,
    // The bays take a faint warm light reaching in from the room (rig.stone's lift), so each alcove
    // reads as a volume over the violet at its foot, warm against the cool drum, not a black void.
    bayLift: 'oklch(0.72 0.04 70)', bayLiftStrength: 0.12,
    hero: 1.0, oculus: 0.7, sun: 0, bounce: 0, shaft: 0.012,
    // Walk mode: the fill times walkFill and a light of lantern candela carried over the eye and lanternBack
    // metres behind it, reaching lanternReach metres.
    walkFill: 2.3, lantern: 55, lanternBack: 0.9, lanternReach: 13, lanternColor: '#cbbcff',
    // The order: travertine grain, the cove light on the cornice (into the lowest coffers), the
    // aurora's tint on the collar, the collar's one hairline, letters cut in the stone.
    grain: 0.05, cove: 0.225, coveHeight: 2.6, auroraTint: 0.06, footAo: 0.85,
    collarLine: 'oklch(0.70 0.26 300)', collarLineStrength: 0.45,
    // Night letters catch the cove light: lighter than the frieze face, never emissive; the lip is the cut's shadow.
    cutInk: 'oklch(0.56 0.05 295)', cutLip: 'oklch(0.20 0.012 285)', friezeGround: 'oklch(0.31 0.012 285)',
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
    wall: '#ebe5d6',
    bay: '#ebe5d6',
    dome: '#f4efe4',
    trim: '#f4efe4',
    massing: '#c8bfa9',
    seam: '#c8bfa9',
    inset: '#cdc1a6',
  },
  sky: { zenith: 'oklch(0.91 0.025 225)', horizon: '#f4efe4' },
  light: {
    // Sunlit stone: a warm skylight from the oculus and a warmer bounce off the paving.
    hemiSky: '#fbf4e6', hemiGround: '#dccbab', hemi: 1.3,
    slot: 0.9, halo: 0.0, haloHeight: 1.0, domeHalo: 0.0, hairColor: '#c8bfa9', hairline: 1.0, lineFloor: 0, seal: 0,
    slitGlow: '#f4efe4', slitGlowStrength: 0, joints: 0.12,
    bayLift: '#fff3e0', bayLiftStrength: 0.0,
    // The sun: a directional light whose only way in is the oculus (and the slits and the door),
    // so it throws a crisp disc; the bounce is a warm point light just off where the disc lands.
    // By day the hero lights are mostly sunlight in their role's tint (lights.js DAY_WARM).
    hero: 0.8, oculus: 0, sun: 7.5, bounce: 60, shaft: 0.014,
    walkFill: 1, lantern: 0, lanternBack: 0.9, lanternReach: 13, lanternColor: '#fff0d6',   // the day room is lit already
    grain: 0.08, cove: 0, coveHeight: 1, auroraTint: 0, footAo: 0.62,
    collarLine: '#5b5347', collarLineStrength: 1,
    cutInk: '#5b5347', cutLip: '#f4efe4', friezeGround: '#ebe5d6',
  },
  post: { exposure: 0.95, bloom: 0, bloomRadius: 0.35, fog: '#efe7d6', fogDensity: 0.01, env: 0.55 },
};

export function palette(mode = 'night') {
  if (mode === 'night') return NIGHT;
  if (mode === 'day') return DAY;
  throw new Error('palette: no mode ' + JSON.stringify(mode) + ' (night or day)');
}

export const MODES = ['night', 'day'];
