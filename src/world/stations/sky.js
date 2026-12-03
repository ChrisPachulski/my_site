// Station sky: the page's aurora through the oculus and the slit windows, by night; a pale sky
// and the sun shaft onto the card, by day. Built for real by the foundation lane from ../sky.js.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates (the world's, here), cams,
// notes.
import { buildSky } from '../sky.js';

export const id = 'sky';

export const cams = {
  walk: { pos: [0, 1.7, 6.8], look: [0, 17, -0.6], fov: 68 },
  close: { pos: [0.4, 4.6, 2.4], look: [0, 17.5, -0.2], fov: 52 },
};

export const notes = {
  see: 'By night the page\'s aurora (cryo, magenta and violet washes with slow curtains) and steady stars through the open oculus and the slits; by day a pale sky and a sun shaft falling through the oculus onto the card.',
  input: 'None of its own: the Office hours / After hours switch changes the register of the whole room.',
  modelled: 'Nothing: the sky is a shader and the stars are points; the oculus collar is part of the shell.',
  content: 'The aurora washes from src/styles.css (html[data-vibe="cyberpunk"] body), the day washes from the light register.',
  fallback: 'The page keeps its own CSS aurora behind the document.',
};

export function build(ctx) {
  return buildSky(ctx).group;
}
