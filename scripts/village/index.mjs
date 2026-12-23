// The districts' own stands and checks, one file each, beside what they show (src/world/village/districts/<id>.js).
//   STANDS   { name: { at: [x, z], look: [x, z], y, up?, mode? } }: where shoot-village.mjs stands, what it looks at, y metres over the
//            ground there; up: the eye over the ground where it stands, where a board's is not a visitor's 1.6; mode: 'day' or 'night' alone
//   WALKS    [{ name, from: [x, z], by: [[x, z], ...], high? }]: ways check-village.mjs walks by keys, each leg toward the next point; high: how far
//            over the open ground the feet get at most, where that is not nought
//   STOPS    [{ name, from: [x, z], to: [x, z], held: (s) => boolean }]: runs at something solid; held: whether s ({ x, z }) is where it should stop
import * as south from './south.mjs';
import * as east from './east.mjs';
import * as west from './west.mjs';

export const DISTRICT_CHECKS = { south, east, west };
