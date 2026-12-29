// Pictures of the insides (src/world/village/interiors/), from where a visitor stands: walks into the live page in a headless
// browser against a running dev server, sets the visitor down at each stand below, waits for the inside to be in and its door
// open, and saves what the screen shows, in both registers. The frames are for a person to judge; nothing here passes or fails them.
//
//   node scripts/shoot-interior.mjs <outdir> [--url http://localhost:5261/] [--id smithy] [--only name,name] [--mode day|night]
//                                   [--size 1600x1000] [--hud] [--work id,id [--wait ms]] [--at x,z,lx,lz,y]
//
// --work: things worked (as F works them) two seconds before the picture is taken, or --wait. --at: one picture from a spot of your own.
// CHROMIUM_PATH names the browser; without it Playwright's own is used.
import { chromium } from '@playwright/test';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { INTERIORS, toDoor } from '../src/world/village/interiors/plan.js';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const out = path.resolve(args[0] && !args[0].startsWith('--') ? args[0] : 'interior-frames');
const url = flag('url', 'http://localhost:5261/');
const id = flag('id', 'smithy');
const room = INTERIORS.find((r) => r.id === id);
if (!room) { console.log('no inside is called ' + id + ' (' + INTERIORS.map((r) => r.id).join(', ') + ')'); process.exit(1); }
const only = flag('only')?.split(',') ?? null;
const [width, height] = flag('size', '1600x1000').split('x').map(Number);
const MODES = flag('mode') ? [flag('mode')] : ['day', 'night'];
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];

// [x, z] of the stand, [x, z] of what it looks at, and how high over the ground there.
const from = (at, look, y = 1.6, more = {}) => ({ at, look, y, ...more });
const PATIENCE = 60000;                                               // how long a door is waited for
const STANDS = {
  smithy: {
    piazza: from([17.2, 47.6], [27, 43.4], 2.4),
    'piazza-near': from([21.4, 43.8], [30, 44.0], 1.9),
    front: from([23.2, 43.9], [30, 44.2], 1.8),
    doorway: from([27.0, 44.0], [34, 44.1], 1.55),
    hearth: from([32.9, 44.9], [35.3, 43.9], 1.35),
    bellows: from([33.4, 42.6], [35.2, 41.2], 0.9),
    anvil: from([31.0, 44.3], [32.0, 43.55], 0.85),
    mould: from([30.4, 46.3], [31.0, 47.75], 0.85),
    balance: from([31.3, 41.4], [29.9, 41.3], 1.25),
    north: from([31.4, 41.6], [30.6, 38.7], 1.35),
    south: from([33.4, 44.9], [30.4, 49.2], 1.3),
    'from-back': from([34.0, 42.0], [27.2, 44.6], 1.5),
    'from-corner': from([28.0, 40.0], [35.5, 46.6], 1.5),
    east: from([31.0, 44.8], [36.0, 41.6], 1.4),
    up: from([29.2, 43.0], [33.4, 45.6], 6.2),
  },
  tavern: {
    piazza: from([-17.0, 45.2], [-27, 47.0], 1.8),
    front: from([-23.2, 45.0], [-30.5, 47.3], 1.4),
    doorway: from([-26.9, 46.95], [-34, 46.95], 1.35),
    table: from([-30.0, 48.75], [-31.1, 46.9], 0.80),
    hand: from([-31.25, 49.05], [-31.05, 47.3], 0.86),
    lifted: from([-31.25, 49.05], [-31.05, 47.3], 0.90, { work: ['tavern-hand'], wait: 1500 }),
    far: from([-31.0, 44.75], [-31.05, 46.9], 0.86),
    cabinet: from([-32.45, 48.2], [-34.4, 46.95], 1.55),
    turned: from([-32.2, 47.6], [-34.4, 46.95], 1.55, { work: ['tavern-cabinet'], wait: 6500 }),
    deck: from([-31.5, 45.0], [-30.9, 43.2], 1.45),
    counter: from([-32.0, 48.6], [-32.2, 50.5], 1.25),
    jar: from([-32.2, 49.2], [-32.5, 50.4], 0.98, { work: ['tavern-jar'], wait: 2450 }),
    'from-back': from([-33.9, 45.3], [-27.2, 47.4], 1.4),
    'from-corner': from([-27.9, 44.3], [-33.8, 49.6], 1.2),
    east: from([-33.5, 48.9], [-28, 44.0], 1.2),
    up: from([-28.6, 45.6], [-32.0, 47.4], 3.8),
  },
  assay: {
    piazza: from([-17.0, 71.2], [-27, 71.6], 1.8),
    front: from([-22.6, 71.9], [-30.5, 71.2], 1.4),
    doorway: from([-26.9, 71.6], [-34, 70.6], 1.35),
    cup: from([-29.55, 71.05], [-30.95, 70.85], 1.08),
    wheel: from([-31.0, 69.0], [-30.95, 67.5], 1.55),
    ten: from([-31.0, 69.1], [-30.95, 67.5], 1.62, { work: ['assay-wheel'], wait: 2400 }),
    bench: from([-33.6, 71.9], [-32.6, 70.7], 1.05),
    pour: from([-33.75, 70.5], [-32.6, 70.95], 1.05, { work: ['assay-cup'], wait: 2000 }),
    compared: from([-33.8, 70.95], [-31.0, 70.85], 1.12, { wait: 4200 }),
    ledger: from([-30.95, 72.35], [-30.75, 73.9], 1.05),
    furnace: from([-32.7, 69.75], [-33.42, 68.4], 1.05, { work: ['assay-furnace'], wait: 1800 }),
    vials: from([-32.2, 72.6], [-34.0, 73.0], 1.2),
    judge: from([-29.3, 73.3], [-30.05, 72.4], 0.95),
    'from-back': from([-33.6, 72.0], [-27.2, 70.6], 1.4),
    'from-corner': from([-27.9, 68.7], [-33.8, 72.6], 1.2),
    up: from([-28.6, 70.2], [-32.0, 71.2], 3.8),
  },
  'counting-house': {
    piazza: from([14.6, 61.2], [27, 57.6], 2.4),
    'piazza-near': from([21.2, 59.8], [30, 58.2], 1.9),
    front: from([23.4, 58.4], [30, 58.4], 1.9),
    doorway: from([27.0, 58.4], [33, 58.4], 1.9),
    engine: from([30.55, 58.75], [33.0, 58.3], 2.0),
    wheels: from([31.1, 58.0], [32.6, 58.45], 0.9),
    beads: from([31.35, 58.2], [33.0, 58.7], 2.2),
    lever: from([31.0, 59.2], [32.4, 59.6], 1.3),
    slip: from([30.05, 59.95], [30.0, 61.8], 1.15),
    slate: from([32.4, 56.15], [34.3, 55.9], 1.8),
    scales: from([30.35, 57.0], [30.2, 55.4], 1.35),
    ledgers: from([32.1, 56.5], [33.6, 55.1], 1.4),
    south: from([29.2, 57.3], [32.4, 61.6], 1.3),
    'from-back': from([31.5, 60.2], [27.2, 57.8], 1.6),
    'from-corner': from([28.0, 55.6], [33.0, 60.4], 1.7),
    'from-door-side': from([28.0, 61.0], [33.0, 57.0], 1.8),
    up: from([30.2, 58.4], [33.2, 58.4], 6.0),
    floor: from([28.2, 57.2], [30.2, 58.8], 0.1),
    'portrait-door': from([28.0, 57.9], [31.6, 61.4], 1.7),
    portrait: from([31.35, 60.45], [31.95, 61.7], 1.62),
    'portrait-near': from([31.42, 61.0], [31.92, 61.7], 1.62),
    'portrait-side': from([31.05, 61.25], [31.95, 61.68], 1.66),
    'painting-door': from([28.4, 58.6], [31.9, 55.0], 1.7),
    painting: from([31.8, 56.7], [31.86, 54.9], 1.9),
    'painting-near': from([31.95, 55.75], [31.84, 54.9], 1.92),
  },
  library: {
    piazza: from([-12.6, 65.6], [-16, 82], 2.6),
    'piazza-near': from([-16.2, 75.4], [-16, 84], 1.9),
    front: from([-16.2, 78.9], [-16, 84], 1.7),
    doorway: from([-16, 81.3], [-16, 88], 2.0),
    drum: from([-14.35, 82.75], [-13.1, 83.5], 1.15),
    turned: from([-15.2, 83.6], [-10.4, 85.0], 1.7, { work: ['library-drum'], wait: 3000 }),
    table: from([-16.95, 84.2], [-15.5, 85.6], 0.9),
    rod: from([-16.3, 84.15], [-16.2, 85.6], 0.8, { work: ['library-rod'], wait: 3400 }),
    'table-south': from([-17.9, 87.1], [-15.8, 85.5], 0.9),
    shelf: from([-19.95, 85.6], [-21.7, 85.38], 1.5),
    'shelf-near': from([-20.6, 85.35], [-21.6, 85.42], 1.55),
    'shelf-back': from([-13.1, 88.55], [-12.7, 90.4], 1.6),
    goddess: from([-16.4, 88.2], [-16, 91], 2.1),
    lot: from([-16.35, 88.65], [-16.9, 89.8], 0.95, { work: ['library-lot'], wait: 2200 }),
    years: from([-20.35, 82.95], [-20.4, 81.1], 1.55, { work: ['library-years'], wait: 2200 }),
    pegs: from([-11.7, 82.95], [-11.6, 81.1], 1.5),
    tag: from([-11.5, 82.2], [-11.48, 81.3], 1.6, { work: ['library-peg'], wait: 2600 }),
    signal: from([-15.0, 88.1], [-14.25, 89.4], 1.8),
    raised: from([-15.0, 88.1], [-14.25, 89.4], 1.9, { work: ['library-lamp'], wait: 1200 }),
    gallery: from([-14.0, 84.0], [-21.5, 87.0], 4.3),
    flight: from([-13.6, 84.0], [-20.7, 84.0], 4.4, { work: ['library-lamp'], wait: 1500 }),
    'from-back': from([-17.6, 88.5], [-14.8, 81.1], 1.7),
    'from-corner': from([-20.2, 88.4], [-12, 83.2], 2.0),
    'from-door-side': from([-11.6, 82.6], [-18, 90], 2.2),
    lampstand: from([-17.6, 82.5], [-18.9, 83.5], 1.2),
    up: from([-16.4, 83.0], [-16, 87.2], 6.2),
    floor: from([-18.6, 82.4], [-16.6, 84.6], 0.1),
    // The two authors on the columns past the table and the old painting across from the caller's lamp: close, a step off, and from the door.
    homer: from([-19.93, 85.98], [-20.585, 86.585], 1.64),
    'homer-side': from([-19.80, 86.75], [-20.585, 86.585], 1.64),
    'homer-name': from([-19.55, 85.85], [-20.585, 86.585], 1.45),
    plato: from([-12.07, 85.98], [-11.415, 86.585], 1.64),
    'plato-side': from([-11.62, 85.80], [-11.415, 86.585], 1.64),
    'plato-name': from([-12.45, 85.85], [-11.415, 86.585], 1.45),
    authors: from([-16.8, 82.6], [-20.2, 86.6], 1.7),
    'authors-east': from([-15.4, 82.6], [-11.8, 86.6], 1.7),
    muse: from([-17.75, 87.35], [-17.75, 89.2], 1.72),
    'muse-near': from([-17.62, 88.40], [-17.68, 89.2], 1.85),
    'muse-door': from([-16.6, 83.2], [-17.2, 89.2], 1.7),
  },
  shrine: {
    piazza: from([12.6, 70.4], [16, 88], 3.0),
    'piazza-near': from([16, 81.9], [16, 90], 2.6),
    front: from([16, 86.6], [16, 92], 2.0),
    doorway: from([16, 89.5], [16, 94.4], 2.15),
    tree: from([15.1, 92.55], [15.9, 94.6], 2.3),
    crown: from([14.35, 92.35], [16.1, 94.6], 3.0),
    'tree-near': from([16.9, 93.2], [17.1, 94.6], 2.75),
    threads: from([16.5, 92.75], [16.1, 93.9], 0.95),
    flame: from([14.75, 90.9], [16, 91.75], 1.0),
    lens: from([18.1, 92.1], [19.35, 92.1], 1.15),
    map: from([17.85, 92.1], [19.6, 92.1], 1.6),
    west: from([15.6, 92.9], [12.5, 91.7], 1.45),
    faces: from([13.75, 92.1], [12.5, 92.1], 1.55),
    blank: from([18.0, 93.2], [19.4, 93.45], 1.5),
    'from-back': from([17.9, 93.2], [15.0, 89.4], 1.7),
    'from-corner': from([13.4, 93.3], [18.6, 90.2], 1.6),
    'from-door-side': from([13.4, 90.1], [17.6, 94.2], 2.0),
    up: from([15.0, 90.4], [16.3, 93.6], 6.2),
    floor: from([13.4, 90.2], [16.4, 92.2], 0.1),
  },
};
// The domus is on the street: its door from up and down it, and from across.
STANDS.domus = {
  street: from([0.4, 101.2], [-5, 110.6], 2.2),
  'street-far': from([-0.6, 122.5], [-5, 110.4], 2.4),
  across: from([1.6, 110.4], [-5, 110.5], 2.0),
  front: from([-1.5, 110.0], [-7, 110.6], 1.5),
  open: from([-0.4, 110.3], [-8, 110.6], 1.55),
  doorway: from([-4.75, 110.5], [-12, 110.5], 1.75),
  wheel: from([-9.95, 110.5], [-12.3, 110.5], 1.95),
  turned: from([-9.95, 110.9], [-12.3, 110.9], 1.85, { work: ['domus-wheel'], wait: 2600 }),
  board: from([-10.9, 111.9], [-12.4, 112.36], 1.75),
  dresser: from([-8.9, 109.0 - 0.62], [-8.9, 106.4], 1.55),
  jars: from([-9.5, 107.75], [-9.4, 106.5], 1.30),
  shelves: from([-8.0, 107.7], [-7.9, 106.4], 1.95),
  popped: from([-10.1, 107.85], [-10.2, 106.6], 1.45, { work: ['domus-jars'], wait: 2200 }),
  duck: from([-7.9, 107.9], [-7.55, 106.6], 1.45, { mode: 'none' }),
  table: from([-7.1, 110.3], [-8.5, 110.5], 0.78),
  book: from([-7.75, 110.5], [-8.32, 110.5], 0.80),
  read: from([-7.75, 110.5], [-8.32, 110.5], 0.80, { work: ['domus-book'], wait: 2600 }),
  supper: from([-7.55, 109.9], [-8.35, 109.85], 0.78),
  hearth: from([-9.0, 112.6], [-9.0, 114.4], 1.15),
  pot: from([-9.2, 112.95], [-9.2, 113.75], 1.10, { work: ['domus-pot'], wait: 1500 }),
  slate: from([-8.6, 112.75], [-8.9, 114.2], 2.25, { wait: 3500 }),
  dogs: from([-6.5, 112.9], [-6.35, 114.3], 0.45),
  poppy: from([-5.95, 113.45], [-5.70, 114.24], 0.10),
  'red-box': from([-6.25, 107.75], [-5.0, 107.62], 1.0),
  breathe: from([-6.05, 107.68], [-5.05, 107.62], 1.05, { work: ['domus-box'], wait: 2300 }),
  steps: from([-6.05, 107.68], [-5.05, 107.62], 1.05, { wait: 5200 }),
  play: from([-10.7, 107.9], [-11.9, 106.95], 0.62),
  cradle: from([-10.75, 113.2], [-11.9, 114.1], 0.80),
  'from-back': from([-11.3, 109.3], [-5.0, 111.3], 1.35),
  'from-corner': from([-10.6, 113.2], [-7.4, 107.0], 1.35),
  'from-door-side': from([-5.7, 108.6], [-11.6, 112.6], 1.45),
  up: from([-6.9, 111.6], [-8.9, 110.2], 4.2),
  floor: from([-6.2, 109.2], [-7.6, 110.6], 0.0),
  // The portrait by the wheel, the old painting beside the hearth, and what is near enough to be read as stone, plaster and wood.
  portrait: from([-11.45, 108.18], [-12.24, 107.96], 1.30),
  'portrait-side': from([-11.72, 108.70], [-12.24, 107.96], 1.30),
  'portrait-door': from([-5.6, 110.3], [-12.05, 107.95], 1.5),
  painting: from([-6.3, 111.9], [-6.25, 114.6], 2.05),
  'painting-near': from([-6.7, 113.35], [-6.9, 114.6], 1.75),
  'painting-door': from([-5.3, 110.4], [-6.6, 114.6], 1.8),
  'floor-near': from([-6.9, 108.7], [-7.3, 109.3], 0.0),
  'wall-near': from([-11.6, 112.9], [-12.4, 113.0], 1.5),
  'wood-near': from([-7.4, 110.0], [-8.2, 110.0], 0.72),
  'hearth-near': from([-9.6, 113.0], [-9.75, 113.75], 0.70),
};
// The copy house, across the street from it and a little up it.
STANDS.tenement = {
  'street-far': from([-0.8, 97.4], [5, 110.4], 2.4),
  street: from([0.2, 115.6], [5, 110.0], 2.0),
  across: from([-2.4, 110.2], [5, 110.3], 1.9),
  front: from([1.7, 110.8], [7, 110.2], 1.6),
  doorway: from([4.75, 110.275], [12, 110.275], 1.55),
  inside: from([5.9, 109.9], [12, 110.4], 1.45),
  desk: from([7.35, 110.275], [8.75, 110.275], 1.12),
  machine: from([7.65, 109.95], [8.72, 109.88], 1.12),
  page: from([7.65, 110.60], [8.75, 110.66], 1.18),
  flagged: from([7.35, 110.275], [8.75, 110.275], 1.12, { work: ['tenement-machine'], wait: 2400 }),
  two: from([7.35, 110.275], [8.75, 110.275], 1.12, { work: ['tenement-machine'], wait: 2400 }),
  three: from([7.50, 110.55], [8.75, 110.45], 1.15, { work: ['tenement-machine'], wait: 2400 }),
  trial: from([7.3, 109.95], [7.3, 108.2], 1.50),
  falls: from([7.35, 109.75], [7.35, 108.2], 1.35, { work: ['tenement-trial'], wait: 2000 }),
  basket: from([7.35, 109.35], [7.35, 108.4], 0.45, { wait: 3000 }),
  proved: from([7.45, 109.75], [7.45, 108.2], 1.50, { work: ['tenement-trial'], wait: 1700 }),
  ladder: from([10.0, 110.75], [10.0, 108.2], 1.55),
  climbs: from([10.0, 110.55], [10.0, 108.2], 1.55, { work: ['tenement-ladder'], wait: 1700 }),
  caught: from([10.0, 110.0], [10.05, 108.2], 1.10, { work: ['tenement-ladder'], wait: 2800 }),
  judge: from([7.25, 110.65], [7.25, 112.3], 1.45),
  tags: from([7.15, 111.25], [7.2, 112.2], 0.98),
  key: from([7.25, 110.75], [7.25, 112.3], 1.40, { work: ['tenement-tags'], wait: 4200 }),
  answers: from([7.15, 111.25], [7.2, 112.2], 0.98),
  scanner: from([10.05, 110.6], [10.05, 112.2], 1.45),
  works: from([10.15, 111.15], [10.15, 112.2], 1.40),
  sinks: from([10.05, 110.6], [10.05, 112.2], 1.35, { work: ['tenement-scanner'], wait: 1600 }),
  deleted: from([10.05, 110.8], [10.05, 112.2], 1.45, { wait: 4200 }),
  'close-machine': from([8.12, 109.88], [8.75, 109.90], 1.02),
  'close-page': from([8.05, 110.62], [8.72, 110.66], 1.25),
  'close-desk': from([8.05, 110.70], [8.55, 110.75], 0.80),
  'close-trial': from([7.15, 109.05], [6.95, 108.35], 0.95),
  'close-lantern': from([10.5, 109.35], [10.54, 108.5], 0.45),
  'close-tags': from([7.1, 111.55], [7.15, 112.1], 0.95),
  heron: from([8.55, 111.55], [9.6, 110.7], 1.35),
  evergreen: from([10.35, 109.9], [11.8, 110.3], 1.35),
  rolls: from([10.9, 109.6], [12.3, 108.7], 1.40),
  'from-back': from([11.3, 111.2], [5.0, 109.9], 1.40),
  'from-corner': from([11.0, 109.0], [5.6, 111.8], 1.45),
  'from-door-side': from([5.9, 111.4], [11.6, 109.2], 1.50),
  up: from([6.4, 110.0], [10.2, 110.4], 4.0),
  floor: from([6.2, 109.7], [7.7, 110.6], 0.0),
};
// The gate house is at the south gate, its door on the street.
STANDS.gatehouse = {
  street: from([0.4, 128.9], [4.3, 142.0], 1.9),
  front: from([-0.2, 141.6], [4.3, 141.85], 1.6),
  open: from([2.2, 141.75], [9, 142.3], 1.5),
  doorway: from([4.6, 141.85], [10.4, 142.3], 1.6),
  gate: from([8.4, 142.45], [10.2, 142.5], 1.45),
  main: from([8.75, 142.5], [10.2, 142.5], 1.0),
  engine: from([8.2, 144.15], [9.9, 144.65], 1.35),
  catch: from([8.75, 144.35], [9.8, 144.55], 1.6, { work: ['gatehouse-loop'], wait: 2100 }),
  tests: from([7.5, 141.7], [7.5, 139.7], 1.45),
  tablet: from([7.55, 140.95], [7.55, 140.0], 0.95),
  knobs: from([8.15, 143.95], [8.15, 145.3], 1.45),
  asks: from([6.3, 143.95], [6.3, 145.3], 1.5),
  pending: from([6.3, 143.95], [6.3, 145.3], 1.5, { work: ['gatehouse-asks'], wait: 2200 }),
  desk: from([6.35, 142.9], [7.6, 142.95], 0.85),
  coins: from([6.85, 143.75], [7.6, 143.25], 0.85),
  contract: from([6.55, 142.95], [7.45, 142.95], 0.85, { work: ['gatehouse-contract'], wait: 2600 }),
  bench: from([6.55, 144.0], [4.9, 144.15], 0.85),
  keys: from([6.1, 144.1], [4.85, 144.1], 1.7),
  stopped: from([5.95, 144.35], [5.1, 145.15], 1.05),
  spears: from([5.75, 141.2], [5.3, 139.8], 0.95),
  brazier: from([8.75, 141.3], [9.75, 140.3], 0.75),
  'from-back': from([9.2, 141.5], [4.9, 142.6], 1.5),
  'from-corner': from([5.7, 143.4], [10.2, 141.2], 1.5),
  'from-south': from([8.9, 144.0], [6.4, 139.8], 1.5),
  up: from([5.6, 141.2], [8.4, 142.6], 4.2),
  floor: from([5.9, 141.2], [7.2, 142.2], 0.0),
  hollow: from([7.75, 141.55], [7.55, 139.9], 1.35, { work: ['gatehouse-tests'], wait: 3600 }),
  red: from([7.75, 141.55], [7.55, 139.9], 1.35, { work: ['gatehouse-tests'], wait: 1950 }),      // after hollow: a press before the tests have run their 2.8 s is not taken
  proved: from([7.75, 141.55], [7.55, 139.9], 1.35, { wait: 2600 }),
  drawn: from([7.6, 142.1], [10.2, 142.6], 1.45, { work: ['gatehouse-bolt'], wait: 4200 }),
  turned: from([8.15, 143.95], [8.15, 145.3], 1.45, { work: ['gatehouse-knobs'], wait: 780 }),
};
// The bakery, by the south end of the piazza's east side.
STANDS.bakery = {
  piazza: from([14.8, 72.4], [27, 76.2], 2.2),
  'piazza-near': from([20.4, 75.4], [28, 76.7], 1.8),
  front: from([23.6, 76.4], [30, 76.7], 1.6),
  doorway: from([27.0, 76.7], [34, 76.0], 1.5),
  mill: from([28.7, 75.5], [30.4, 74.1], 0.95),
  slate: from([31.75, 75.1], [29.9, 71.5], 1.45),
  ground: from([29.9, 75.6], [29.9, 71.5], 1.55, { work: ['bakery-mill'], wait: 3600 }),
  trough: from([29.9, 73.15], [29.9, 71.8], 0.85),
  oven: from([31.75, 76.95], [34, 76.2], 1.35),
  mouth: from([32.55, 76.72], [33.8, 76.2], 1.15),
  note: from([32.2, 77.3], [33.2, 77.46], 1.42),
  burning: from([31.95, 77.1], [33.2, 76.9], 1.45, { work: ['bakery-note'], wait: 1450 }),
  measure: from([33.0, 74.35], [34.8, 74.1], 1.30),
  idle: from([32.1, 74.8], [34.2, 75.4], 1.40, { work: ['bakery-wood'], wait: 2400 }),
  bench: from([30.75, 76.45], [30.7, 78.3], 1.20),
  knock: from([30.75, 76.55], [30.7, 78.3], 1.25, { work: ['bakery-bench'], wait: 1750 }),
  loaf: from([30.85, 77.2], [30.72, 78.1], 0.95),
  rack: from([32.0, 73.35], [32.0, 71.6], 1.35),
  sacks: from([33.2, 73.5], [34.1, 72.0], 0.72),
  hatch: from([28.9, 72.75], [27.1, 72.4], 1.50),
  opened: from([28.7, 72.65], [27.0, 72.4], 1.50, { work: ['bakery-hatch'], wait: 3200 }),
  'from-back': from([32.4, 74.2], [27.2, 75.6], 1.45),
  'from-corner': from([33.0, 73.6], [28.6, 78.2], 1.35),
  'from-door-side': from([27.9, 77.6], [33.0, 72.4], 1.45),
  up: from([28.6, 76.4], [31.8, 75.0], 4.2),
  floor: from([28.6, 76.6], [30.0, 75.3], 0.1),
};
// The post, at the end of the street: a shaft one looks up in.
STANDS.post = {
  street: from([2.9, 138.6], [-6.5, 143], 2.6),
  front: from([-2.4, 142.6], [-9, 143], 1.9),
  doorway: from([-6.9, 143], [-12, 143], 2.0),
  up: from([-8.0, 143.9], [-10.9, 142.3], 9.4),
  'up-north': from([-9.6, 144.5], [-9.6, 140.5], 8.6),
  'up-middle': from([-9.3, 143.05], [-9.9, 142.95], 4.2),
  'up-corner': from([-8.2, 144.4], [-11.6, 141.0], 6.2),
  desk: from([-10.75, 143], [-12, 143], 1.45),
  hers: from([-10.2, 143.2], [-12, 143], 3.45),
  bays: from([-9.4, 142.45], [-9.4, 140.5], 1.65),
  asked: from([-10.45, 143], [-12, 143], 1.85, { work: ['post-seed'], wait: 5200 }),
  picked: from([-10.95, 143.1], [-11.9, 143.0], 1.12, { work: ['post-always'], wait: 1200 }),
  flying: from([-8.3, 141.4], [-10.6, 143.6], 2.3, { work: ['post-always'], wait: 1500 }),
  seed: from([-11.0, 142.2], [-12.0, 141.72], 1.0),
  fed: from([-11.0, 142.2], [-12.0, 141.72], 1.0, { work: ['post-seed'], wait: 700 }),
  dark: from([-9.0, 141.95], [-9.1, 140.5], 1.5, { work: ['post-bays'], wait: 3200 }),
  perch: from([-10.0, 141.75], [-10.3, 140.5], 1.5),
  orrery: from([-10.45, 141.9], [-11.52, 141.06], 0.92),
  flown: from([-10.6, 141.75], [-11.52, 141.06], 1.25, { work: ['post-orrery'], wait: 1500 }),
  counter: from([-10.1, 143.6], [-10.1, 145.5], 1.6),
  rack: from([-10.7, 144.3], [-10.75, 145.5], 1.6),
  letter: from([-10.75, 144.45], [-10.95, 145.5], 1.52, { work: ['post-letters'], wait: 2600 }),
  scales: from([-9.2, 144.3], [-9.18, 145.5], 1.7),
  weighed: from([-9.2, 144.3], [-9.18, 145.5], 1.7, { work: ['post-scales'], wait: 4200 }),
  jet: from([-9.2, 144.3], [-9.18, 145.5], 1.7, { work: ['post-scales'], wait: 4200 }),
  cage: from([-10.9, 144.35], [-11.9, 145.2], 0.75),
  floor: from([-7.6, 143.2], [-9.4, 143], 0.0),
  'from-back': from([-11.2, 142.4], [-7.0, 143.2], 1.7),
  'from-corner': from([-8.0, 144.6], [-11.8, 141.4], 1.9),
};
// The stair hall is on the street's west side, up the street from the gate.
STANDS.bellhall = {
  'street-far': from([1.4, 137.0], [-4.6, 126.6], 2.0),
  across: from([2.4, 126.3], [-5, 126.6], 1.9),
  front: from([-1.7, 126.4], [-7, 126.6], 1.6),
  doorway: from([-4.75, 126.625], [-12, 126.625], 1.95),
  inside: from([-6.6, 126.7], [-12.4, 126.6], 1.95),
  doors: from([-9.5, 126.625], [-12.4, 126.625], 1.95),
  first: from([-10.6, 128.0], [-12.4, 128.17], 1.85),
  rung: from([-9.3, 127.3], [-12.4, 127.3], 2.05, { work: ['bellhall-one'], wait: 1350 }),
  long: from([-9.3, 126.6], [-12.4, 126.6], 2.05, { work: ['bellhall-two'], wait: 2300 }),
  third: from([-9.3, 126.1], [-12.4, 126.1], 2.05, { work: ['bellhall-three'], wait: 1500 }),
  all: from([-8.6, 126.625], [-12.4, 126.625], 2.0, { work: ['bellhall-one', 'bellhall-two', 'bellhall-three', 'bellhall-four'], wait: 1300 }),
  slates: from([-10.6, 126.6], [-12.4, 126.6], 1.35, { wait: 9000 }),
  hatch: from([-11.1, 127.05], [-12.4, 127.14], 1.62, { work: ['bellhall-two'], wait: 1800 }),
  bird: from([-10.7, 126.75], [-11.85, 127.14], 2.65, { wait: 300 }),
  'birds-near': from([-10.3, 126.625], [-12.0, 126.625], 2.70),
  cock: from([-10.75, 128.0], [-12.0, 128.17], 2.72),
  heron: from([-10.75, 127.0], [-12.0, 127.14], 2.72),
  wren: from([-10.75, 126.2], [-12.0, 126.11], 2.72),
  hoopoe: from([-10.75, 125.2], [-12.0, 125.08], 2.72),
  names: from([-8.92, 126.9], [-8.92, 128.7], 1.68),
  taken: from([-9.4, 126.2], [-11.0, 128.0], 1.8, { work: ['bellhall-names'], wait: 700 }),
  bash: from([-9.0, 126.625], [-12.4, 126.625], 2.0, { wait: 1500 }),
  dealt: from([-9.0, 126.625], [-12.4, 126.625], 2.0, { work: ['bellhall-names'], wait: 2600 }),
  hooks: from([-8.7, 126.2], [-8.7, 124.5], 1.68),
  asks: from([-9.3, 126.1], [-12.4, 126.9], 1.95, { work: ['bellhall-hooks'], wait: 1800 }),
  cutter: from([-6.9, 126.3], [-6.9, 124.6], 1.45),
  clicks: from([-6.9, 126.2], [-6.9, 124.6], 1.35, { work: ['bellhall-cutter'], wait: 700 }),
  quiet: from([-6.9, 126.2], [-6.9, 124.6], 1.35, { work: ['bellhall-cutter'], wait: 2700 }),
  'close-comb': from([-6.6, 125.45], [-6.95, 124.7], 1.10),
  porter: from([-6.7, 127.0], [-6.7, 128.6], 1.25),
  'close-book': from([-6.7, 127.65], [-6.7, 128.4], 1.02),
  read: from([-6.7, 127.65], [-6.7, 128.4], 1.02, { work: ['bellhall-book'], wait: 2200 }),
  boots: from([-10.7, 127.1], [-10.82, 128.6], 0.95),
  sleeper: from([-11.0, 127.85], [-11.08, 128.5], 0.50),
  stair: from([-10.0, 126.2], [-10.15, 124.0], 1.6),
  'from-back': from([-11.3, 126.0], [-5.0, 127.0], 1.6),
  'from-corner': from([-11.2, 127.9], [-6.0, 124.9], 1.7),
  up: from([-6.2, 126.4], [-9.4, 126.7], 5.0),
  floor: from([-6.0, 126.9], [-8.4, 126.4], 0.0),
};
// The gate's two towers, their doors across the passage from each other.
STANDS.watch = {
  street: from([-0.8, 143.6], [2.6, 151.1], 1.7),
  front: from([-0.9, 150.7], [2.6, 151.1], 1.4),
  open: from([1.0, 151.0], [8, 151.9], 1.5),
  doorway: from([2.9, 151.07], [8.3, 152.1], 1.6),
  lamp: from([4.55, 151.75], [5.75, 152.0], 1.45),
  map: from([6.75, 152.0], [8.4, 152.0], 1.55),
  'map-near': from([7.55, 152.5], [8.4, 152.7], 1.35),
  lit: from([4.75, 151.2], [8.3, 152.2], 1.5, { work: ['watch-lamp'], wait: 2600 }),
  slates: from([5.95, 151.05], [5.95, 149.5], 1.35),
  sent: from([5.95, 151.05], [5.95, 149.5], 1.35, { work: ['watch-slates'], wait: 3000 }),
  sleeper: from([5.2, 152.95], [5.2, 154.5], 1.25),
  half: from([5.2, 152.95], [5.2, 154.5], 1.25, { work: ['watch-sleeper'], wait: 5200 }),
  awake: from([5.2, 152.95], [5.2, 154.5], 1.25, { wait: 7600 }),
  keys: from([7.45, 153.3], [7.5, 154.6], 1.5),
  matched: from([7.45, 153.3], [7.5, 154.6], 1.5, { work: ['watch-keys'], wait: 3000 }),
  log: from([4.25, 153.55], [3.5, 153.95], 0.95),
  read: from([4.25, 153.55], [3.5, 153.95], 0.95, { work: ['watch-log'], wait: 2600 }),
  brazier: from([7.1, 150.7], [8.0, 149.7], 0.9),
  slit: from([6.3, 153.1], [6.3, 154.9], 1.65),
  'from-back': from([7.7, 153.4], [3.1, 150.9], 1.4),
  'from-corner': from([4.0, 153.0], [8.2, 150.0], 1.4),
  'from-north': from([4.3, 150.3], [7.2, 154.6], 1.4),
  up: from([4.3, 151.0], [6.0, 152.1], 4.2),
  floor: from([4.2, 150.7], [5.6, 151.9], 0.0),
};
STANDS.customs = {
  street: from([0.8, 143.6], [-2.6, 151.1], 1.7),
  front: from([0.9, 150.7], [-2.6, 151.1], 1.4),
  open: from([-1.0, 151.0], [-8, 151.9], 1.5),
  doorway: from([-2.9, 151.07], [-8.3, 152.1], 1.5),
  desk: from([-4.6, 151.6], [-5.9, 151.9], 0.95),
  letter: from([-5.05, 151.7], [-5.85, 151.7], 0.85),
  stamp: from([-4.95, 152.6], [-5.8, 152.65], 1.1),
  returned: from([-4.95, 152.4], [-5.8, 152.4], 1.0, { work: ['customs-stamp'], wait: 2200 }),
  whole: from([-4.95, 151.7], [-5.85, 151.7], 0.9, { work: ['customs-letter'], wait: 2800 }),
  passes: from([-4.75, 152.3], [-5.8, 152.2], 1.0, { work: ['customs-stamp'], wait: 2400 }),
  pegs: from([-7.05, 152.55], [-8.4, 152.1], 1.62),
  counted: from([-7.2, 152.2], [-8.4, 152.0], 1.5, { work: ['customs-pegs'], wait: 3600 }),
  crates: from([-5.6, 152.75], [-5.6, 154.5], 1.12),
  split: from([-5.6, 152.75], [-5.6, 154.5], 1.12, { work: ['customs-crates'], wait: 3000 }),
  builds: from([-5.9, 151.0], [-5.9, 149.5], 1.35),
  submitted: from([-5.9, 151.0], [-5.9, 149.5], 1.35, { work: ['customs-builds'], wait: 2600 }),
  clerk: from([-7.6, 153.3], [-6.5, 151.9], 1.0),
  'from-back': from([-7.7, 153.4], [-3.1, 150.9], 1.4),
  'from-corner': from([-4.0, 153.0], [-8.2, 150.0], 1.4),
  'from-north': from([-4.3, 150.3], [-7.2, 154.6], 1.4),
  up: from([-4.3, 151.0], [-6.0, 152.1], 4.2),
  floor: from([-4.2, 150.7], [-5.6, 151.9], 0.0),
};
const PUT = ({ at, look, y }) => {
  const g = window.__village.ground;
  const [dx, dz] = [look[0] - at[0], look[1] - at[1]];
  window.__walk.debug().run({ from: { x: at[0], z: at[1], level: 'town', stair: false, pitch: Math.atan2(g.height(...look) + y - g.height(...at) - 1.6, Math.hypot(dx, dz)) }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
};

// The players' house behind the odeon: its door is at the end of the paved path, the picture on its far wall straight ahead of it.
STANDS.odeon = {
  path: from([36, 27.4], [35.2, 14], 1.9),
  'path-near': from([35.7, 21.4], [35.1, 12], 1.6),
  front: from([35.3, 20.1], [35.1, 10], 1.55),
  doorway: from([35.2, 18.0], [35.0, 8.3], 1.55),
  inside: from([35.0, 15.6], [34.9, 8.3], 1.6),
  picture: from([35.95, 12.55], [34.9, 8.3], 1.75),
  playing: from([34.9, 13.3], [34.95, 8.3], 1.7, { work: ['odeon-button'], wait: 2600 }),
  plays: from([34.9, 13.3], [34.95, 8.3], 1.7, { wait: 6500 }),
  resume: from([34.9, 13.3], [34.95, 8.3], 1.7, { work: ['odeon-button'], wait: 2200 }),
  button: from([36.10, 12.35], [36.03, 11.5], 0.92),
  couch: from([35.4, 13.2], [34.66, 11.75], 0.55),
  'couch-front': from([35.3, 10.1], [34.6, 11.8], 0.55),
  lantern: from([34.55, 14.9], [33.42, 14.05], 1.45),
  'lantern-near': from([34.15, 13.75], [33.42, 14.1], 1.62),
  minder: from([34.15, 15.35], [33.3, 14.95], 0.95),
  masks: from([35.35, 15.35], [37.1, 15.35], 1.5),
  'masks-near': from([36.0, 14.95], [37.1, 14.85], 1.42),
  king: from([35.35, 15.35], [37.1, 15.35], 1.5, { work: ['odeon-masks'], wait: 2600 }),
  cards: from([35.35, 12.95], [37.1, 12.95], 1.6),
  moved: from([35.6, 12.9], [37.1, 12.95], 1.6, { work: ['odeon-cards'], wait: 1800 }),
  pad: from([36.2, 12.9], [37.0, 12.95], 1.0),
  pair: from([34.15, 10.2], [33.3, 9.75], 1.2),
  held: from([34.15, 10.2], [33.3, 9.75], 1.2, { work: ['odeon-pair'], wait: 2500 }),
  five: from([35.55, 9.95], [37.0, 9.85], 1.5),
  tried: from([35.55, 9.95], [37.0, 9.85], 1.5, { work: ['odeon-five'], wait: 1300 }),
  bill: from([35.95, 16.68], [36.8, 16.7], 0.98),
  tour: from([35.95, 16.68], [36.8, 16.7], 0.98, { work: ['odeon-bill'], wait: 2600 }),
  wardrobe: from([34.6, 16.2], [33.0, 16.55], 1.25),
  bills: from([34.75, 12.95], [32.95, 12.5], 1.6),
  stage: from([35.0, 9.7], [35.0, 8.4], 0.6),
  crest: from([35.4, 10.4], [35.9, 8.3], 3.1),
  'from-back': from([36.6, 9.6], [34.9, 18.0], 1.5),
  'from-corner': from([33.5, 9.0], [36.6, 16.8], 1.5),
  up: from([35.6, 16.6], [34.0, 13.6], 4.0),
  floor: from([35.2, 17.2], [35.1, 14.6], 0.0),
  // The old painting behind the lantern, and the two poets beside it.
  'west-wall': from([35.6, 16.3], [32.95, 14.9], 1.7),
  painting: from([34.75, 15.25], [32.92, 14.55], 1.9),
  'painting-near': from([34.05, 14.95], [32.92, 14.55], 2.0),
  portrait: from([34.15, 16.45], [33.1, 15.79], 1.27),
  'portrait-side': from([34.2, 15.79], [33.1, 15.79], 1.27),
  'portrait-back': from([33.98, 15.0], [33.1, 15.79], 1.27),
  'portrait-near': from([33.62, 16.42], [33.1, 15.79], 1.30),
};
// The shrine's portrait at the right of the tree and the old painting at its left.
Object.assign(STANDS.shrine, {
  portrait: from([18.45, 93.45], [19.0, 94.27], 1.62),
  'portrait-front': from([18.15, 92.85], [19.0, 94.27], 1.55),
  'portrait-side': from([18.05, 93.62], [19.0, 94.27], 1.62),
  'portrait-open': from([18.05, 93.10], [19.1, 94.1], 1.50, { work: ['shrine-blank'], wait: 2400 }),
  'portrait-door': from([16, 90.3], [19.0, 94.3], 1.6),
  painting: from([13.55, 92.55], [13.0, 94.5], 1.72),
  'painting-near': from([13.2, 93.62], [13.0, 94.5], 2.02),
  'painting-door': from([16, 90.3], [13.1, 94.5], 1.6),
  'front-west': from([15.2, 92.6], [13.1, 89.7], 1.35),
  'front-east': from([16.8, 92.6], [18.9, 89.7], 1.35),
});
// The tavern's portrait and its old painting, either side of the cabinet.
Object.assign(STANDS.tavern, {
  portrait: from([-33.45, 49.40], [-34.35, 49.484], 1.80),
  'portrait-side': from([-33.60, 48.90], [-34.35, 49.484], 1.80),
  'portrait-face': from([-33.80, 49.25], [-34.35, 49.45], 1.78),
  'portrait-door': from([-28.4, 47.6], [-34.35, 49.3], 1.6),
  painting: from([-32.6, 44.35], [-34.6, 44.06], 1.75),
  'painting-near': from([-33.55, 44.2], [-34.6, 44.10], 1.80),
  'painting-door': from([-28.4, 46.3], [-34.6, 44.2], 1.6),
  boards: from([-32.6, 45.0], [-33.8, 43.15], 1.5),
  crates: from([-28.9, 48.4], [-28.4, 50.75], 1.4),
});
// The customs desk's portrait in the corner beyond the slit and its old painting to the right of the pegs.
Object.assign(STANDS.customs, {
  portrait: from([-7.02, 153.62], [-7.56, 154.40], 1.50),
  'portrait-side': from([-6.75, 154.12], [-7.56, 154.40], 1.55),
  'portrait-face': from([-7.22, 153.88], [-7.56, 154.40], 1.60),
  'portrait-door': from([-3.7, 151.2], [-7.7, 154.4], 1.5),
  'portrait-name': from([-7.45, 153.35], [-7.56, 154.40], 1.10),
  painting: from([-6.75, 150.75], [-8.4, 150.22], 1.55),
  'painting-near': from([-7.55, 150.35], [-8.4, 150.22], 1.60),
  'painting-door': from([-3.7, 151.2], [-8.4, 150.4], 1.5),
});
Object.assign(STANDS.watch, {
  portrait: from([7.35, 153.90], [8.25, 153.98], 1.60),
  'portrait-side': from([7.62, 153.50], [8.25, 153.98], 1.62),
  'portrait-face': from([7.72, 153.88], [8.25, 153.96], 1.62),
  'portrait-door': from([4.3, 151.5], [8.25, 153.9], 1.55),
  painting: from([7.05, 150.35], [8.4, 150.05], 1.48),
  'painting-near': from([7.75, 150.15], [8.4, 150.08], 1.62),
  'painting-door': from([4.3, 151.2], [8.4, 150.1], 1.5),
  jar: from([4.9, 151.2], [4.5, 149.7], 1.2),
});
// The gate house's watchman at the left of the fire, and the old painting of a gate beside the small one.
Object.assign(STANDS.gatehouse, {
  portrait: from([8.32, 140.72], [8.92, 139.87], 1.50),
  'portrait-face': from([8.62, 140.38], [8.92, 139.87], 1.54),
  'portrait-near': from([8.52, 140.24], [8.90, 139.86], 1.62),
  'portrait-cloak': from([9.35, 140.62], [8.92, 139.87], 1.50),
  'portrait-side': from([8.98, 140.98], [8.92, 139.87], 1.45),
  'portrait-door': from([5.6, 141.6], [9.3, 139.9], 1.5),
  painting: from([8.75, 140.95], [10.5, 140.54], 1.75),
  'painting-near': from([9.25, 140.70], [10.5, 140.54], 1.65),
  'painting-top': from([9.25, 140.70], [10.5, 140.54], 2.20),
  'painting-door': from([5.6, 141.9], [10.5, 140.6], 1.7),
});
// The assay room's portrait and its old painting, on the wall of the ledger.
Object.assign(STANDS.assay, {
  portrait: from([-31.75, 73.15], [-32.225, 73.885], 1.58),
  'portrait-front': from([-32.25, 72.75], [-32.225, 73.885], 1.50),
  'portrait-side': from([-32.95, 73.35], [-32.225, 73.885], 1.58),
  'portrait-face': from([-31.98, 73.36], [-32.225, 73.885], 1.60),
  'portrait-door': from([-28.6, 72.9], [-32.225, 73.885], 1.5),
  painting: from([-30.95, 72.45], [-30.95, 74.15], 2.02),
  'painting-near': from([-30.85, 73.15], [-30.90, 74.15], 2.0),
  'painting-door': from([-28.4, 72.55], [-30.95, 74.15], 1.7),
  both: from([-32.35, 72.15], [-31.70, 74.1], 1.75),
});
// The bakery's portrait beside the oven, and the old painting over the sleeper.
Object.assign(STANDS.bakery, {
  portrait: from([31.45, 77.25], [32.28, 78.21], 1.60),
  'portrait-front': from([32.15, 77.05], [32.28, 78.21], 1.55),
  'portrait-side': from([31.05, 77.5], [32.28, 78.21], 1.62),
  'portrait-face': from([31.70, 77.68], [32.28, 78.21], 1.62),
  'portrait-door': from([28.6, 76.7], [32.4, 77.6], 1.55),
  painting: from([33.05, 72.9], [34.9, 72.50], 1.68),
  'painting-near': from([33.90, 72.75], [34.9, 72.50], 1.72),
  'painting-door': from([28.9, 76.2], [34.9, 72.9], 1.6),
  both: from([30.4, 75.6], [34.0, 76.6], 1.6),
});
// The smithy's portrait by the casting place and its old painting past the hearth.
Object.assign(STANDS.smithy, {
  portrait: from([32.35, 47.10], [32.95, 47.95], 1.62),
  'portrait-front': from([32.72, 46.85], [32.95, 47.95], 1.58),
  'portrait-side': from([32.10, 47.75], [32.95, 47.95], 1.60),
  'portrait-face': from([32.55, 47.42], [32.95, 47.95], 1.70),
  'portrait-name': from([32.95, 47.05], [32.95, 47.95], 1.05),
  'portrait-door': from([28.6, 44.4], [32.95, 47.95], 1.55),
  painting: from([34.75, 46.45], [36.4, 46.72], 1.95),
  'painting-near': from([35.40, 46.50], [36.4, 46.72], 1.90),
  'painting-door': from([28.6, 44.4], [36.4, 46.5], 1.6),
  both: from([31.6, 45.0], [35.2, 48.2], 1.6),
  drake: from([33.3, 43.0], [35.3, 41.2], 1.25),
});
// The copy house's logician between the trial and the ladder, and the papyrus across from him.
Object.assign(STANDS.tenement, {
  portrait: from([8.30, 109.32], [8.64, 108.42], 1.52),
  'portrait-front': from([8.66, 109.42], [8.66, 108.3], 1.45),
  'portrait-side': from([7.98, 108.92], [8.64, 108.40], 1.56),
  'portrait-face': from([8.36, 108.98], [8.62, 108.42], 1.58),
  'portrait-east': from([9.20, 109.12], [8.66, 108.40], 1.56),
  'portrait-door': from([5.5, 110.1], [8.6, 108.4], 1.6),
  painting: from([8.35, 111.10], [8.615, 112.25], 1.66),
  'painting-near': from([8.46, 111.58], [8.615, 112.25], 1.63),
  'painting-left': from([8.62, 111.78], [8.74, 112.23], 1.58),
  'painting-side': from([7.70, 111.40], [8.62, 112.26], 1.62),
  'painting-door': from([5.5, 110.5], [8.6, 112.3], 1.6),
  back: from([10.6, 110.0], [11.3, 108.2], 1.7),
});
// The stair hall's man without a name, between the porter's desk and the rack of names, and the piece of a painted wall over the desk.
Object.assign(STANDS.bellhall, {
  portrait: from([-6.95, 127.55], [-7.74, 128.46], 1.50),
  'portrait-face': from([-7.28, 127.93], [-7.74, 128.46], 1.55),
  'portrait-side': from([-7.86, 127.45], [-7.74, 128.46], 1.50),
  'portrait-door': from([-4.75, 126.5], [-7.74, 128.46], 1.5),
  'portrait-name': from([-7.70, 127.40], [-7.74, 128.46], 1.0),
  painting: from([-6.85, 126.95], [-6.82, 128.72], 1.85),
  'painting-near': from([-6.85, 127.75], [-6.82, 128.72], 1.95),
  'painting-door': from([-4.75, 126.5], [-6.82, 128.72], 1.8),
  both: from([-6.45, 126.2], [-7.20, 128.72], 1.65),
  keys: from([-5.95, 127.1], [-5.58, 128.72], 1.75),
});
// The post's portrait in the corner by the counter, and its old painting between him and the desk.
Object.assign(STANDS.post, {
  portrait: from([-11.10, 144.35], [-11.90, 145.26], 1.50),
  'portrait-face': from([-11.42, 144.72], [-11.90, 145.26], 1.56),
  'portrait-side': from([-11.92, 144.42], [-11.86, 145.26], 1.55),
  'portrait-door': from([-7.6, 142.9], [-11.90, 145.0], 1.5),
  'portrait-name': from([-11.35, 144.70], [-11.90, 145.26], 0.95),
  painting: from([-10.75, 144.25], [-12.18, 144.29], 1.95),
  'painting-near': from([-11.35, 144.30], [-12.18, 144.29], 2.05),
  'painting-door': from([-7.6, 143.3], [-12.18, 144.5], 1.7),
  both: from([-10.35, 143.85], [-12.18, 144.75], 1.65),
});
mkdirSync(out, { recursive: true });
const own = flag('at')?.split(',').map(Number);
const shots = own ? { [flag('name', 'at')]: from([own[0], own[1]], [own[2], own[3]], own[4]) } : STANDS[id];
const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: GPU });
let bad = 0;
try {
  for (const mode of MODES) {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(e.message));
    await page.addInitScript((theme) => localStorage.setItem('display-mode', theme), mode === 'day' ? 'office-hours' : 'after-hours');
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('html[data-world="live"]', { timeout: 240000 });
    await page.locator('.walk-enter').click();
    await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 240000 });
    if (!args.includes('--soon')) await page.evaluate(() => window.__village.settled());
    if (!args.includes('--hud')) await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
    for (const [name, s] of Object.entries(shots)) {
      if ((only && !only.includes(name)) || (s.mode && s.mode !== mode)) continue;
      await page.evaluate(PUT, s);
      // Until its door stands as it will stand there: open, or, for a stand it does not open for, shut or not asked for. Some never settle (a room that throws, a district that did not come): then this says so and goes on.
      if (!args.includes('--before')) {
        const off = toDoor(room, ...s.at);                             // the page's own answer is the last stand's until its next frame
        const settled = await page.waitForFunction(({ which, near, opens, off }) => { const i = window.__village.probe().interiors?.[which]; return !i ? 'none' : i.state === 'open' || (i.state === 'far' && off >= near) || (i.state === 'shut' && off >= opens) ? i.state : null; }, { which: id, near: room.near, opens: room.door.open, off }, { timeout: PATIENCE }).then((h) => h.jsonValue(), () => null);
        const it = await page.evaluate((which) => window.__village.probe().interiors?.[which], id);
        if (settled === null) {
          bad += 1;
          console.log('gave up on ' + name + ' (' + mode + ') after ' + PATIENCE / 1000 + ' s: ' + (it.far === null ? 'the walk has not begun' : off.toFixed(1) + ' m from the door of ' + id + ', which is asked for within ' + room.near + ' m and opens at ' + room.door.open + ' m, it is still "' + it.state + '"') + (errors.length ? '; ' + errors.at(-1).slice(0, 300) : ''));
          continue;
        }
        if (settled === 'shut') console.log(name + ' (' + mode + '): the door is shut, being ' + off.toFixed(1) + ' m off, and opens at ' + room.door.open + ' m');
      }
      for (const w of flag('work')?.split(',') ?? s.work ?? []) await page.evaluate((k) => window.__world.inspect().annex.village.indoors.press(k), w);
      await page.waitForTimeout(Number(flag('wait')) || (s.wait ?? 2200));
      const seen = await page.evaluate(() => window.__world.stats());
      const file = name + '-' + mode + '.png';
      await page.screenshot({ path: path.join(out, file), timeout: 180000 });
      console.log(file.padEnd(36) + String(seen.calls).padStart(5) + ' draw calls ' + String(seen.triangles).padStart(8) + ' triangles');
    }
    if (errors.length) {
      bad += 1;
      console.log('console: ' + errors.slice(0, 6).join(' | ').slice(0, 2500));
    }
    await page.close();
  }
} finally {
  await browser.close();
}
console.log('frames in ' + out);
if (bad) process.exitCode = 1;
