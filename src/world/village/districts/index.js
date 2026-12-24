// The town's districts beyond the forecourt, which is plan.js. Each file here is one district's own: what stands
// there, what a visitor meets there and what it opens. A district is added by its file and a line below, with its models from
// world-models/town/districts/<id>.py and its stands and checks in scripts/village/<id>.mjs. No three and no DOM: node reads these too.
//
// A district:
//   id, bounds     { x: [from, to], z: [from, to] }: its ground, and what its shadow map covers
//   name           what the HUD calls it while a visitor is in it
//   areas          where that is not one oblong: its parts, each as bounds
//   high           how tall its tallest thing is, for that map
//   solids         what stops a visitor: { id, at: [x, z] } and one of r, half: [x, z] (with yaw, degrees from +z toward +x) or
//                  arc: { r, from, to, half } (degrees the same way round); or { id, from, to, r }, a bar between two points. A bar with r 0 is an edge
//                  too high to step off. only: 'day' or 'night': there in that register alone. bulk: how high its plain stand-in is, for
//                  what would be missed before the models are in (standins.js); a surface has one of itself
//   surfaces       what is higher or lower than the open ground, metres over it: { at, half, y } | { at, ring: [r, r], from, to, y } |
//                  { ramp: [[x, z, y], [x, z, y]], wide }: between two points
//   ways           ground over something solid (a wall's walk): { id, outline: [[x, z], ...] }
//   via            [x, z] stands the way round goes by, where the lattice's own may miss a gate
//   nodes          where the inlaid line ends: a faint light each
//   hides          what nothing is seen through: { at, half, top: [by day, after hours] }
//   cast, things   as CAST and THINGS in plan.js; posts: { id or kind: slug }, as POSTS in posts.js
//   lamps          { name: factor }: a lamp's light, by the model that carries it, made stronger or weaker
import { south } from './south.js';
import { east } from './east.js';
import { west } from './west.js';

export const DISTRICTS = [south, east, west];
