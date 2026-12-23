// The room's order: a Corinthian pilaster either side of every bay and of the door, on a pedestal that runs
// round the drum as its plinth; an entablature over them that runs on round the piers as a string course; an
// attic of narrow piers, panels and blind windows that climbs with the gallery; the great entablature under
// the dome; a coffered vault over each bay; and the stair and the gallery dressed to match. After the
// Pantheon in Rome; its proportions are in README.md, "The order".
//
// Everything a ruler could draw is run from profiles here (mould.js); what is carved (capitals, consoles,
// rosettes, the finial) comes from world-models/room/order.py as order.glb. What repeats round the room (a
// bay, a pier, an eighth of the cornice, a landing with its ramp) is made once and set in place as many
// meshes of one geometry, so a view draws only the ones it sees; and all of it is made once for both registers.
//
//   dress(shell parts, materials)   adds the whole of it to the shell's groups
//   windows(bearing)                the openings the attic's blind windows take in the wall over a bay
import { THREE, bearing, loadModel } from './rig.js';
import { at } from './pantheon.js';
import { Stone, profile, scaled, plane, drum, vault, ring, course, frame, fill, block, disc, flutes, turned, rod } from './mould.js';
import { ROOM, SLOTS, anchors, frame as placed, galleryY, galleryInner, stairSoffit } from './shell.js';

const RAD = Math.PI / 180;
const R = 13;

// ---- the profiles, metres: out, up ----

// The pedestal under each pilaster and the plinth round the piers: base, die and cap.
const PEDESTAL = profile([0.12, 0], ['l', 0.12, 0.095], ['l', 0.112, 0.1], ['b', 0.008, 0.122], ['v', 0.094, 0.134], ['h', 0.078, 0.158], ['l', 0.078, 0.33], ['l', 0.086, 0.334], ['h', 0.108, 0.366], ['l', 0.115, 0.368], ['l', 0.115, 0.402], ['l', 0.1, 0.42], ['l', -0.1, 0.42]);
// The Attic base: plinth, torus, fillet, scotia, fillet, torus, apophyge.
const BASE = profile([0.065, 0], ['l', 0.065, 0.07], ['l', 0.043, 0.07], ['b', 0.024, 0.128], ['l', 0.041, 0.128], ['l', 0.041, 0.138], ['h', 0.017, 0.156], ['v', 0.032, 0.172], ['l', 0.034, 0.18], ['l', 0.026, 0.18], ['b', 0.016, 0.21], ['l', 0.02, 0.21], ['l', 0.02, 0.22], ['h', 0, 0.24]);
const NECK = profile([0, 0], ['l', 0.007, 0.002], ['l', 0.007, 0.01], ['b', 0.012, 0.034], ['l', 0, 0.036]);
// The entablature over the pilasters: three fasciae, the frieze the label is cut in, dentils, corona, cyma.
const ORDER = profile([-0.58, 0], ['l', -0.022, 0], ['l', -0.022, 0.034], ['l', -0.011, 0.037], ['l', -0.011, 0.072], ['l', 0, 0.075], ['l', 0, 0.092], ['h', 0.018, 0.106], ['l', 0.024, 0.107], ['l', 0.024, 0.118], ['l', 0, 0.12],
  ['l', 0, 0.284], ['h', 0.018, 0.304], ['l', 0.026, 0.305], ['l', 0.026, 0.374], ['l', 0.066, 0.376], ['h', 0.098, 0.404], ['l', 0.176, 0.406], ['l', 0.176, 0.466], ['l', 0.184, 0.468], ['l', 0.184, 0.478], ['h', 0.21, 0.51], ['v', 0.236, 0.542], ['l', 0.242, 0.543], ['l', 0.242, 0.566], ['l', -0.1, 0.62]);
const DENTIL = { y0: 0.31, y1: 0.374, z: 0.064, w: 0.056, pitch: 0.09 };
// The great entablature: an architrave under the frieze's inscription, and the cornice over it (from the drum's face).
const ARCHITRAVE = profile([0, 0], ['l', 0.03, 0], ['l', 0.03, 0.058], ['l', 0.042, 0.062], ['l', 0.042, 0.128], ['l', 0.054, 0.132], ['l', 0.054, 0.165], ['h', 0.076, 0.188], ['l', 0.082, 0.189], ['l', 0.082, 0.21], ['l', -0.02, 0.21]);
const CORNICE = profile([-0.02, 0], ['l', 0.034, 0], ['h', 0.074, 0.034], ['l', 0.084, 0.036], ['l', 0.084, 0.118], ['l', 0.148, 0.12], ['h', 0.196, 0.152], ['l', 0.21, 0.154], ['l', 0.21, 0.206], ['l', 0.456, 0.21], ['l', 0.456, 0.278], ['l', 0.468, 0.28], ['l', 0.468, 0.292], ['h', 0.516, 0.33], ['v', 0.566, 0.366], ['l', 0.58, 0.367], ['l', 0.58, 0.39], ['l', -0.15, 0.39]);   // into the wall, or the sun comes in between its chords and the dome's
// Round a panel, a window, a coffer: out of the face, then inward from its edge.
const PANEL = profile([0, 0], ['l', 0.022, 0], ['l', 0.022, 0.016], ['h', 0.036, 0.034], ['v', 0.02, 0.054], ['l', 0.016, 0.056], ['l', 0.016, 0.066], ['h', 0.006, 0.08], ['l', 0.006, 0.088]);
// The same for the attic and the gallery's underside, never nearer than four metres: its curves are single facets.
const HIGH = profile([0, 0], ['l', 0.024, 0], ['l', 0.036, 0.032], ['l', 0.018, 0.056], ['l', 0.006, 0.08], ['l', 0.006, 0.088]);
const WINDOW = profile([0, 0], ['l', 0.034, 0], ['l', 0.034, 0.02], ['h', 0.058, 0.044], ['l', 0.058, 0.058], ['l', 0.044, 0.06], ['l', 0.044, 0.115], ['l', 0.032, 0.118], ['l', 0.032, 0.165], ['b', 0.012, 0.185], ['l', 0.024, 0.19], ['l', 0.024, 0.2], ['l', -0.12, 0.2]);
const NICHE = profile([0, 0], ['l', 0.03, 0], ['l', 0.03, 0.014], ['h', 0.052, 0.036], ['l', 0.052, 0.048], ['l', 0.038, 0.05], ['l', 0.038, 0.1], ['l', 0.028, 0.102], ['l', 0.028, 0.14], ['l', -0.16, 0.14]);
const COFFER = profile([0, 0], ['l', 0, 0.082], ['l', -0.045, 0.082], ['l', -0.045, 0.125], ['l', -0.088, 0.125], ['l', -0.088, 0.168], ['l', -0.13, 0.168], ['l', -0.13, 0.2]);
const IMPOST = profile([0, 0], ['l', 0.012, 0], ['l', 0.012, 0.05], ['l', 0.02, 0.054], ['l', 0.02, 0.1], ['h', 0.048, 0.13], ['l', 0.06, 0.132], ['l', 0.06, 0.172], ['h', 0.08, 0.196], ['l', 0.088, 0.197], ['l', 0.088, 0.22], ['l', 0, 0.22]);
const ARCHIVOLT = profile([0, 0], ['l', 0.03, 0], ['l', 0.03, 0.03], ['h', 0.05, 0.05], ['l', 0.04, 0.054], ['l', 0.04, 0.13], ['l', 0.026, 0.134], ['l', 0.026, 0.18], ['l', 0, 0.184]);
const TORUS = profile([0, 0], ['l', 0.01, 0], ['b', 0.024, 0.04], ['l', 0.004, 0.044]);
// The stair and the gallery.
const NOSE = profile([0, -0.062], ['v', 0.012, -0.046], ['l', 0.016, -0.045], ['l', 0.016, -0.038], ['b', 0.016, -0.004], ['l', 0.016, 0], ['l', 0, 0]);
const STRING = profile([-0.03, 0], ['l', 0.022, 0], ['l', 0.022, 0.036], ['h', 0.032, 0.05], ['v', 0.012, 0.066], ['l', 0, 0.068]);
const EDGE = profile([-0.05, -0.17], ['l', 0.01, -0.17], ['b', 0.01, -0.146], ['l', 0, -0.143], ['l', 0, -0.05], ['h', 0.024, -0.024], ['l', 0.03, -0.023], ['l', 0.03, 0], ['l', -0.01, 0]);
const SKIRT = profile([0.02, 0], ['l', 0.02, 0.1], ['h', 0.004, 0.13], ['l', 0, 0.13]);
const HANDRAIL = profile([-0.022, -0.054], ['l', 0.022, -0.054], ['l', 0.022, -0.042], ['h', 0.038, -0.024], ['v', 0, 0], ['h', -0.038, -0.024], ['v', -0.022, -0.042], ['l', -0.022, -0.054]);
const LOWRAIL = profile([-0.012, -0.018], ['l', 0.012, -0.018], ['l', 0.012, 0], ['l', -0.012, 0], ['l', -0.012, -0.018]);
const WALLRAIL = profile([0, -0.021], ['h', 0.021, 0], ['v', 0, 0.021], ['h', -0.021, 0], ['v', 0, -0.021]);
const LEDGE = profile([-0.06, -0.13], ['l', 0.055, -0.13], ['l', 0.055, -0.07], ['h', 0.085, -0.04], ['l', 0.085, 0], ['l', -0.06, 0], ['l', -0.06, -0.13]);
// The oculus: from the dome's last band in and down to the throat (out toward the axis from r 4.4, up from the
// throat's lower edge), and the bronze ring round the throat itself.
const COLLAR = profile([-0.15, 0.5], ['l', 0, 0.5], ['l', 0, 0.272], ['l', 0.04, 0.265], ['l', 0.3, 0.255], ['h', 0.35, 0.215], ['v', 0.42, 0.155], ['l', 0.45, 0.153], ['l', 0.45, 0.125], ['l', 0.74, 0.112], ['h', 0.78, 0.08], ['v', 0.84, 0.03], ['l', 0.87, 0.028], ['l', 0.87, 0], ['l', 1.2, 0], ['l', 1.2, 1.25], ['l', -0.6, 1.25]);
const RIM = profile([1.06, 0], ['l', 1.06, -0.02], ['v', 1.1, -0.045], ['l', 1.19, -0.05], ['h', 1.215, -0.02], ['l', 1.215, 0.2], ['l', 1.2, 0.22]);

// The order's own sizes: a shaft 0.44 m wide (D), base 0.55 D, capital 1.16 D, 8.6 D over the pedestal.
const D = 0.44;
export const PILASTER = { x: 2.845, w: D, base: 0.42, shaft: 0.66, neck: 3.655, capital: 3.69, top: 4.2 };
const FOOT = 4.96;                                                   // the attic stands on the string course
const HEAD = 9.24;                                                   // and ends under the great entablature (shell.js ROOM.frieze)

// The marbles, as shares of the paint: honey in the tall panels, a rosy one in the attic, grey in the discs.
const PLAIN = [1, 1, 1];
const ROSE = [0.93, 0.85, 0.8];
const GREY = [0.76, 0.74, 0.79];

const range = (a, b, step) => { const n = Math.max(1, Math.round((b - a) / step)); return Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n); };
const asDeg = (x, r = R) => Math.asin(x / r) / RAD;
const m4 = (x, y, z, yaw = 0) => new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z);
const eight = [0, 1, 2, 3, 4, 5, 6, 7];

// The heights the gallery leaves free on a bay's axis, under it and over it, at a bearing as the gallery counts it.
const zones = (u) => { const y = galleryY(u); return [[FOOT, y - ROOM.gallery.thick - 0.16], [y + 0.26, HEAD - 0.12]]; };
// The openings the blind windows take in the wall over the bay at b: half their width in degrees, foot and head.
export const windows = (b) => (Math.abs(b - 180) < 1 ? [] : zones(b < 212 ? b + 360 : b).filter(([a, c]) => c - a > 1).map(([a, c]) => [0.6 / R / RAD, a + 0.14, c - over(c - a) - 0.14]));

// What stands over a window in a row h high: a pediment, a cornice where there is only room for that, or nothing.
const over = (h) => (h > 1.75 ? 0.4 : h > 1.5 ? 0.2 : 0);

let kept = null;
function carve() {
  // What is made: [the shell's group, the material's key, a Stone, where it stands (bearing it is turned to,
  // metres it is lifted), whether walk mode's path passes it by].
  const made = [];
  const once = [[0, 0]];
  const make = (group, key, turns = once, offPath = false) => { const s = new Stone(); made.push([group, key, s, turns, offPath]); return s; };
  const tone = make('order', 'inset');                               // the marble fields are few: one mesh for the room
  const grille = make('order', 'bronze');                            // and the windows' lattices
  const carved = [];                                                 // [the carved part, its matrix, the turns it is set at]
  const A = anchors();

  // One pair of pilasters and the entablature over them, in an opening's own frame.
  const dentils = (acc, S, x0, x1, y, z, deep, cap) => {
    const n = Math.round((x1 - x0) / DENTIL.pitch);
    for (let i = 0; i < n; i += 1) {
      const c = x0 + ((x1 - x0) * (i + 0.5)) / n;
      if (cap && cap(c, z + deep) < y + DENTIL.y1) continue;
      block(acc, S, c - DENTIL.w / 2, c + DENTIL.w / 2, y + DENTIL.y0, y + DENTIL.y1, z + 0.012, z + deep, 'ends bottom');
    }
  };
  const pilasters = (acc, m, { z, ante, half }, turns) => {
    const S = plane(m);
    for (const s of [-1, 1]) {
      const x = s * PILASTER.x;
      block(acc, S, ...(s > 0 ? [2.502, half] : [-half, -2.502]), 0, PILASTER.top, -0.3, ante, 'ends');
      course(acc, S, PEDESTAL, x - D / 2, x + D / 2, 0, z, -0.3);
      course(acc, S, BASE, x - D / 2, x + D / 2, PILASTER.base, z, ante);
      block(acc, S, x - D / 2, x + D / 2, PILASTER.neck, PILASTER.capital, ante, z, 'ends');
      for (const e of [-1, 1]) {
        const p = [[ante, PILASTER.shaft], [z, PILASTER.shaft], [z, PILASTER.neck], [ante, PILASTER.neck]].map(([d, y]) => S.p(x + (e * D) / 2, y, d));
        const n = S.n(0, 0, e, 0, 0);
        acc.face(p, [n, n, n, n], [0.55, 0.95, 0.95, 0.55]);
      }
      flutes(acc, S, x, D, PILASTER.shaft, PILASTER.neck, z);
      course(acc, S, NECK, x - D / 2, x + D / 2, PILASTER.neck, z, ante);
      carved.push(['capital', m.clone().multiply(m4(x, PILASTER.capital, z)), turns]);
    }
  };
  const entablature = (acc, m, { z, half, cap }) => {
    const S = plane(m);
    const y = PILASTER.top + 0.002;
    course(acc, S, ORDER, -half, half, y, z, -0.3, { cap, step: cap ? 0.1 : 0 });
    dentils(acc, S, -half - 0.05, half + 0.05, y, z, DENTIL.z, cap);
  };
  // A coffered field on a surface: nx by ny cells, a rosette in each.
  const coffers = (acc, S, x0, x1, y0, y1, nx, ny, turns) => {
    const [w, h] = [(x1 - x0) / nx, (y1 - y0) / ny];
    const f = Math.min(w, h) / 0.8;
    const P = COFFER.map(([a, b, ...rest]) => [[a[0] * f, a[1] * f], [b[0] * f, b[1] * f], ...rest]);
    const T = { p: S.p, n: S.n };                                     // a cell is small enough to be flat
    for (let i = 0; i < nx; i += 1) {
      for (let j = 0; j < ny; j += 1) {
        const [a, c] = [x0 + i * w, y0 + j * h];
        frame(acc, T, P, a, a + w, c, c + h, 0, 0.92);
        const e = 0.2 * f;
        fill(acc, T, a + e, a + w - e, c + e, c + h - e, -0.13 * f, 0.58);
        const [x, y] = [a + w / 2, c + h / 2];
        const axis = (...n) => new THREE.Vector3(...S.n(x, y, ...n));
        carved.push(['rosette', new THREE.Matrix4().makeBasis(axis(1, 0, 0), axis(0, 1, 0), axis(0, 0, 1)).scale(new THREE.Vector3(0.32 * f, 0.32 * f, 0.32 * f)).setPosition(...S.p(x, y, -0.13 * f)), turns]);
      }
    }
  };

  // A bay, at north and turned to the other six: the pilasters; its walls framed over a skirting; an impost at
  // the lintel's height, and over it a coffered vault on a segmental arch (span 5 m, rise 1.05 m), closed at
  // the back by a lunette with a disc.
  {
    const bays = SLOTS.filter((q) => q.station).map((q) => [q.bearing, 0]);
    const whole = bays.filter(([b]) => b !== 225);
    const acc = make('order', 'stone', whole);
    const fields = new Stone();
    const m = placed(A.projects);
    const S = plane(m);
    pilasters(acc, m, { z: 0.28, ante: 0.19, half: ROOM.portal.pilaster }, bays);
    const entire = new Stone();
    entablature(entire, m, { z: 0.28, half: ROOM.portal.pilaster });
    // Nothing of the education bay's head stands up through the stair that passes over it.
    const edu = placed(A.education);
    const V = new THREE.Vector3();
    const clipped = make('order', 'stone');
    entablature(clipped, edu, { z: 0.28, half: ROOM.portal.pilaster, cap: (x, z) => {
      V.set(x, 0, z).applyMatrix4(edu);
      const b = (Math.atan2(V.x, -V.z) / RAD + 360) % 360;
      return b < ROOM.stair.to ? Math.max(PILASTER.top, stairSoffit(b) - 0.01) : Infinity;
    } });

    const [w, d, h] = [ROOM.bay.w / 2, ROOM.bay.d, ROOM.bay.h];
    const foot = scaled(PEDESTAL, 0.36);
    for (const [q, x0, x1] of [[m4(-w, 0, 0, Math.PI / 2), 0.3, d], [m4(w, 0, 0, -Math.PI / 2), -d, -0.3]]) {
      const W = plane(m.clone().multiply(q));
      course(acc, W, foot, x0, x1, 0, 0, 0, { ends: [x0 > 0 ? -1 : 1] });
      course(acc, W, IMPOST, ...(x0 > 0 ? [0.4, d] : [-d, -0.4]), h, 0, 0, { ends: [] });
      const a = x0 < 0 ? x0 + 0.3 : x0 + 0.22;
      frame(acc, W, PANEL, a, a + d - 0.82, 0.68, h - 0.24);
      fill(fields, W, a + 0.088, a + d - 0.908, 0.768, h - 0.328, 0.006, 0.82, 0.95);
    }
    const back = plane(m.clone().multiply(m4(0, 0, -d)));
    course(acc, back, foot, -w, w, 0, 0, 0, { ends: [] });
    course(acc, back, IMPOST, -w, w, h, 0, 0, { ends: [] });
    const spring = h + 0.22;
    const rise = 1.05;
    const rho = (w * w + rise * rise) / (2 * rise);
    const half = Math.asin(w / rho);
    const crown = spring + rise;
    coffers(acc, vault(m, rho, crown), 0.46, d, -half * rho, half * rho, 4, 7, bays);
    block(acc, S, -2.56, 2.56, h + 0.002, h + 0.1, -0.46, -0.29, 'bottom');  // the lintel's underside, on to the vault
    const arcs = range(-half, half, 0.14);
    for (const [z, n, k] of [[-d, 1, 0.82], [-0.46, -1, 0.8]]) {       // the lunette, and the wall over the mouth seen from inside
      const N = S.n(0, 0, 0, 0, n);
      const lo = n < 0 ? h : spring;
      for (let i = 0; i < arcs.length - 1; i += 1) {
        const [[xa, ya], [xb, yb]] = [arcs[i], arcs[i + 1]].map((t) => [Math.sin(t) * rho, crown - rho + Math.cos(t) * rho]);
        acc.face([S.p(xa, lo, z), S.p(xb, lo, z), S.p(xb, yb, z), S.p(xa, ya, z)], [N, N, N, N], [k, k, k * 0.7, k * 0.7]);
      }
    }
    const L = { p: (t, y, z) => S.p(Math.sin(t) * (rho - y), crown - rho + Math.cos(t) * (rho - y), -d + z), n: (t, y, a, b, c) => S.n(0, 0, -Math.sin(t) * b, -Math.cos(t) * b, c) };
    course(acc, L, ARCHIVOLT, -half, half, 0, 0, 0, { ends: [], step: 0.14 });
    fields.tint = GREY;
    disc(acc, back, PANEL, 0, spring + 0.42, 0.33, 0, fields, 28);
    fields.tint = PLAIN;
    clipped.stamp(acc, [[225, 0]]);
    acc.stamp(entire, once);
    tone.stamp(fields, bays);
  }

  // The door: the same order, standing further out, its reveal panelled and its head coffered, and at the
  // town's end a casing of bronze that the town's timber frame is set in.
  {
    const m = m4(0, 0, Math.sqrt(R * R - (ROOM.door.w / 2) ** 2), Math.PI);
    const acc = make('order', 'stone');
    const metal = make('door', 'bronze');
    const S = plane(m);
    pilasters(acc, m, { z: 0.4, ante: 0.3, half: 3.2 }, [[0, 0]]);
    entablature(acc, m, { z: 0.4, half: 3.2 });
    for (const s of [-1, 1]) block(acc, S, ...(s < 0 ? [-3.35, -3.2] : [3.2, 3.35]), 0, PILASTER.top + 0.3, -0.3, 0.14, 'ends top');
    const [w, h, d] = [ROOM.door.w / 2, ROOM.door.h, ROOM.door.d];
    for (const [s, q] of [[-1, m4(-w, 0, 0, Math.PI / 2)], [1, m4(w, 0, 0, -Math.PI / 2)]]) {
      const W = plane(m.clone().multiply(q));
      const X = (a, b) => (s < 0 ? [a, b] : [-b, -a]);
      fill(acc, W, ...X(0, d), 0, h, 0, 0.78, 0.9);
      course(acc, W, scaled(PEDESTAL, 0.32), ...X(0, d - 0.32), 0, 0, 0, { ends: [] });
      for (const [a, b] of [[0.42, 1.42], [1.56, 2.56]]) {
        const [x0, x1] = X(a, b);
        frame(acc, W, PANEL, x0, x1, 0.64, 2.5);
        fill(tone, W, x0 + 0.088, x1 - 0.088, 0.728, 2.412, 0.006, 0.9);
        frame(acc, W, PANEL, x0, x1, 2.64, h - 0.16);
        tone.tint = GREY;
        disc(acc, W, PANEL, (x0 + x1) / 2, (2.64 + h - 0.16) / 2, 0.4, 0.006, tone, 20);
        tone.tint = PLAIN;
      }
      for (const [a, b, z] of [[d - 0.32, d, 0.03], [d - 0.24, d, 0.05]]) block(acc, W, ...X(a, b), 0, h, 0, z, 'ends');
      block(metal, W, ...X(d - 0.11, d + 0.02), 0, h, 0, 0.085, 'ends');
      block(metal, W, ...X(d - 0.145, d - 0.11), 0, h, 0, 0.065, 'ends');
    }
    const C = plane(m.clone().multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2).setPosition(0, h, 0)));
    coffers(acc, C, -w, w, -(d - 0.32), -0.1, 5, 3, [[0, 0]]);
    fill(acc, C, -w, w, -0.1, 0.3, 0, 0.9);
    for (const [a, z] of [[d - 0.32, 0.03], [d - 0.24, 0.05]]) block(acc, C, -w, w, -d, -a, 0, z, 'top');
    block(metal, C, -w, w, -d - 0.02, -d + 0.11, 0, 0.085, 'top');
    block(metal, C, -w, w, -d + 0.11, -d + 0.145, 0, 0.065, 'top');
  }

  // A pier, between north and north-east and turned to the rest: plinth, string course, the slit's window case,
  // and either side of it a tall panel under a square one with a disc, the floor's own circle and square. The
  // stair climbs across the pier clockwise from the door, so there the string course is a flat band.
  {
    const c = 22.5;
    const piers = eight.map((i) => [45 * i, 0]);
    const acc = new Stone();
    const fields = new Stone();
    const S = drum(c);
    const [b0, b1] = [asDeg(3.08), 45 - asDeg(3.08)];
    const hw = ROOM.slit.w / 2;
    const slit = (hw + 0.2) / R / RAD;
    ring(acc, PEDESTAL, R, 0, range(b0, b1, 1.7));
    const bands = [];
    for (const [k, turns] of [[0.45, piers.filter(([b]) => b !== 180)], [0.17, [[180, 0]]]]) {
      const band = make('order', 'stone', turns);
      bands.push(band);
      for (const [a, b] of [[b0, c - slit], [c + slit, b1]]) {
        ring(band, scaled(ORDER, k), R - 0.012, PILASTER.top + 0.002, range(a, b, 1.7));
        if (k > 0.2) dentils(band, S, (a - c) * RAD * R, (b - c) * RAD * R, PILASTER.top + 0.002, 0.012, 0.045);
      }
    }
    const [y0, y1] = [ROOM.slit.y0, ROOM.slit.y1];
    frame(acc, { p: S.p, n: S.n }, WINDOW, -hw - 0.2, hw + 0.2, y0 - 0.2, y1 + 0.2);
    course(acc, S, scaled(IMPOST, 1, 0.5), -hw - 0.22, hw + 0.22, y0 - 0.3, 0.03, 0);
    const outer = (b1 - c) * RAD * R - 0.24;
    for (const x of [[-outer, -hw - 0.36], [hw + 0.36, outer]]) {
      frame(acc, S, PANEL, ...x, 0.62, 2.78);
      fill(fields, S, x[0] + 0.088, x[1] - 0.088, 0.708, 2.692, 0.006, 0.86, 1);
      frame(acc, S, PANEL, ...x, 2.94, 4.04);
      fields.tint = GREY;
      disc(acc, S, PANEL, (x[0] + x[1]) / 2, 3.49, Math.min(0.42, (x[1] - x[0]) / 2 - 0.13), 0.004, fields, 28);
      fields.tint = PLAIN;
    }
    for (const band of bands) band.stamp(acc, once);
    tone.stamp(fields, piers);
  }

  // An eighth of the great entablature, its dentils and the brackets under its corona, with the attic's narrow
  // piers that carry it from over the pilasters.
  {
    const acc = make('cornice', 'stone', eight.map((i) => [45 * i, 0]));
    const y = ROOM.frieze.y1;
    const bs = range(-22.5, 22.5, 3);
    ring(acc, ARCHITRAVE, R, HEAD, bs);
    ring(acc, CORNICE, R, y, bs);
    const S = drum(0);
    const pitch = (22.5 * RAD * R) / 30;
    for (let j = -30; j < 30; j += 1) {
      const x = (j + 0.5) * pitch;
      block(acc, S, x - 0.052, x + 0.052, y + 0.042, y + 0.118, 0.07, 0.146, 'ends bottom');
      if (j % 4 === 0) block(acc, S, x - 0.085, x + 0.085, y + 0.158, y + 0.206, 0.2, 0.4, 'ends bottom');
    }
    for (const s of [-1, 1]) {
      const P = drum(s * asDeg(PILASTER.x));
      block(acc, P, -0.17, 0.17, FOOT - 0.14, HEAD, 0, 0.05, 'ends');
      course(acc, P, scaled(PEDESTAL, 0.3, 0.7), -0.17, 0.17, FOOT - 0.14, 0.05, 0);
      course(acc, P, scaled(IMPOST, 0.55, 0.8), -0.17, 0.17, HEAD - 0.176, 0.05, 0);
      frame(acc, P, scaled(HIGH, 0.7), -0.12, 0.12, FOOT + 0.24, HEAD - 0.26, 0.05);
    }
  }

  // Between them, wherever the climbing gallery leaves the height, a row of panels and a blind window.
  {
    let acc;
    const row = (S, x0, x1, y0, y1, window) => {
      const h = y1 - y0;
      if (h < 0.42) return;
      if (!window || h <= 1) {
        frame(acc, S, HIGH, x0, x1, y0, y1);
        tone.tint = ROSE;
        if (h > 0.6) fill(tone, S, x0 + 0.088, x1 - 0.088, y0 + 0.088, y1 - 0.088, 0.006, 0.9, 0.76);
        tone.tint = PLAIN;
        return;
      }
      const top = y1 - over(h);
      frame(acc, S, NICHE, x0, x1, y0, top);
      const [a, b, u, v] = [x0 + 0.14, x1 - 0.14, y0 + 0.14, top - 0.14];
      fill(tone, S, a, b, u, v, -0.16, 0.6, 0.42);
      if (over(h) > 0.3) {
        // The pediment: a low cornice, and the same moulding raked over a triangle, as over the Pantheon's attic windows.
        const [mid, half, foot] = [(x0 + x1) / 2, (x1 - x0) / 2 + 0.02, top + 0.08];
        const rise = 0.19;
        const rake = { p: (x, y, z) => S.p(x, y + rise * (1 - Math.abs(x - mid) / half), z), n: S.n };
        course(acc, S, scaled(IMPOST, 0.9, 0.36), mid - half, mid + half, top + 0.002, 0.03, 0);
        for (const s of [-1, 1]) course(acc, rake, scaled(IMPOST, 0.9, 0.36), ...(s < 0 ? [mid - half, mid] : [mid, mid + half]), foot + 0.02, 0.03, 0, { ends: [s] });
        const n = S.n(mid, foot, 0, 0, 1);
        tone.tri(S.p(mid - half, foot, 0.02), S.p(mid + half, foot, 0.02), S.p(mid, foot + rise, 0.02), 0.8, 0.8, 0.6, [n, n, n]);
      } else if (h > 1.5) course(acc, S, scaled(IMPOST, 1, 0.8), x0 - 0.02, x1 + 0.02, top + 0.002, 0.03, 0);
      const pitch = (b - a) / 4;                                     // the bronze lattice, a hand behind the face
      const more = Math.ceil((v - u) / pitch);
      for (const s of [-1, 1]) {
        for (let k = -more; k < 4; k += 1) {
          const [t0, t1] = [Math.max(0, -k * pitch), Math.min(v - u, b - a - k * pitch)];
          if (t1 - t0 < 0.05) continue;
          const [p, q] = [t0, t1].map((t) => S.p(s > 0 ? a + k * pitch + t : b - k * pitch - t, u + t, -0.07 + s * 0.008));
          rod(grille, p, q, 0.022, 0.016, S.n((a + b) / 2, u, s, -1, 0));
        }
      }
      for (const [p, q] of [[[a, u], [b, u]], [[a, v], [b, v]], [[a, u], [a, v]], [[b, u], [b, v]]]) rod(grille, S.p(...p, -0.07), S.p(...q, -0.07), 0.05, 0.03, S.n(0, u, ...(p[1] === q[1] ? [0, 1, 0] : [1, 0, 0])));
    };
    for (const i of eight) {
      if (i % 2 === 0) acc = make('order', 'stone');
      const b = 45 * i;
      if (b !== 180) {                                               // over the door the career graph's slab stands
        for (const [y0, y1] of zones(b < 212 ? b + 360 : b)) {
          row(drum(b), -0.74, 0.74, y0, y1, true);
          row(drum(b), -2.52, -0.9, y0, y1);
          row(drum(b), 0.9, 2.52, y0, y1);
        }
      }
      const c = b + 22.5;                                             // and over the pier that follows, either side of its slit
      for (const [x0, x1] of [[-1.88, -0.54], [0.54, 1.88]]) {
        const S = drum(c);
        const ys = [x0, x1].map((x) => c + x / R / RAD).map((q) => galleryY(q < 192 ? q + 360 : q));
        const open = c > 130 && c < 214;                              // no gallery there: two even rows
        row(S, x0, x1, FOOT, open ? 6.98 : Math.min(...ys) - ROOM.gallery.thick - 0.56);
        row(S, x0, x1, open ? 7.14 : Math.max(...ys) + 0.26, HEAD - 0.12);
      }
    }
  }

  // The gallery, a landing and the ramp after it, set six times round and up, and the last landing by itself: a
  // moulded edge, a skirting along its wall, panels between the consoles underneath, a ledge under the plaque,
  // and a bronze rail, crossed bars and a ring between turned posts, as the Romans railed a precinct.
  const G = ROOM.gallery;
  const POST = [[0.024, 0], [0.024, 0.05], [0.012, 0.075], [0.019, 0.47], [0.012, 0.87], [0.022, 0.9], [0.022, 0.97]];
  const HOOP = [[[0, 0], [0.012, 0.012], [0.7, -0.7], [0.7, -0.7], 0.9, 1], [[0.012, 0.012], [0, 0.024], [0.7, 0.7], [0.7, 0.7], 1, 0.9]];
  const crossed = (acc, a, b, rOf, lo, hi, round = 10) => {
    const p = [at(a, rOf(a), lo(a)), at(b, rOf(b), hi(b)), at(a, rOf(a), hi(a)), at(b, rOf(b), lo(b))];
    const [sx, sz] = bearing((a + b) / 2);
    rod(acc, p[0], p[1], 0.012, 0.018, [sx, 0, sz]);
    rod(acc, p[2], p[3], 0.012, 0.018, [sx, 0, sz]);
    const mid = [0, 1, 2].map((k) => (p[0][k] + p[1][k] + p[2][k] + p[3][k]) / 4);
    disc(acc, plane(m4(...mid, -((a + b) / 2) * RAD)), HOOP, 0, 0, 0.1, -0.012, null, round);
  };
  const railR = (b) => galleryInner(b) + 0.06;
  const MID = 11.9 * RAD;                                             // metres of arc to a degree under the slab and the flight
  const slab = (z0) => ({ step: 0.65, p: (x, y, z) => at(x / MID, y, z0(x / MID) - z), n: (x, y, u, v, w) => { const [sx, cx] = bearing(x / MID); return [-cx * u + sx * v, -w, sx * u + cx * v]; } });
  const c0 = 225;
  const climb = (n) => Array.from({ length: n }, (_, i) => [45 * i, G.rise * i]);
  const flightOf = (end, turns, posts) => {
    const acc = make('gallery', 'stone', turns);
    const metal = make('rail', 'bronze', turns);
    const path = [-11, -10.6, -10, -9.5, -9, -6, -3, 0, 3, 6, 9, 9.5, 10, 10.6, 11, 12.5, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34].filter((o) => o <= end).map((o) => c0 + o);
    ring(acc, EDGE, galleryInner, galleryY, path);
    ring(acc, SKIRT, R - 0.004, galleryY, path);
    ring(acc, LEDGE, G.landingInner, G.first - 0.62, range(c0 - 9.6, c0 + 9.6, 1.6));
    ring(metal, HANDRAIL, railR, (b) => galleryY(b) + G.rail + 0.014, path);
    ring(metal, LOWRAIL, railR, (b) => galleryY(b) + 0.11, path);
    const pitch = 45 / 17;
    for (let k = 0; k <= posts; k += 1) {
      const b = c0 - 10.7 + k * pitch;
      turned(metal, at(b, railR(b), galleryY(b)), POST);
      if (k < posts || end > 12) crossed(metal, b, b + pitch, railR, (q) => galleryY(q) + 0.12, (q) => galleryY(q) + G.rail - 0.05);
    }
    const under = slab((x) => galleryY(x) - G.thick);
    for (const [a, b, r] of [[-10, -3.4, 11.02], [-3, 3, 11.02], [3.4, 10, 11.02], [12, 14.9, 11.62], [15.9, 18.5, 11.62], [19.5, 25.5, 11.62], [26.5, 29.1, 11.62], [30.1, 33, 11.62]]) if (b < end) frame(acc, under, HIGH, (c0 + a) * MID, (c0 + b) * MID, r, 12.86);
  };
  flightOf(34, climb(6), 16);
  flightOf(11, [[270, G.rise * 6]], 8);
  for (const off of [15.5, 19, 26, 29.5]) {
    const b = c0 + off;
    const y = galleryY(b) - G.thick + 0.003;
    const k = Math.min(1, (y - 4.84) / 0.47);                        // over the string course the first ones are shallow
    const m = m4(...at(b, R, y), -b * RAD);
    carved.push(['console', m, climb(6).slice(1)], ['console', m.clone().multiply(new THREE.Matrix4().makeScale(1, k, 1)), [[0, 0]]]);
  }

  // The stair: each tread with a moulded nosing returned round its end over a carved scroll, the string's
  // foot moulded, its soffit panelled, a pedestal and a bronze pine cone at its foot.
  const T = ROOM.stair;
  const arc = (T.to - T.from) / T.steps;
  const rise = G.first / T.steps;
  const line = (b) => ((b - T.from) / (T.to - T.from)) * G.first;
  const flight = make('stair', 'stone');
  for (let k = 0; k < T.steps; k += 1) {
    const b = T.from + k * arc;
    const y = (k + 1) * rise;
    const [s, c] = bearing(b);
    const S = { p: (x, h, z) => [s * x + c * z, h, c * x - s * z], n: (x, h, u, v, w) => [s * u + c * w, v, c * u - s * w] };
    course(flight, S, NOSE, T.edge, T.outer, y, 0, -arc * RAD * T.edge - 0.01, { ends: [-1] });
    if (k > 1) carved.push(['scroll', m4(...at(b + 0.32, T.edge, y - 0.064), -(b + 0.32) * RAD).multiply(new THREE.Matrix4().makeScale(-1, 1, 1)), [[0, 0]]]);
  }
  ring(flight, STRING, T.edge, (q) => stairSoffit(q) - 0.001, range(T.from + (T.waist / G.first) * (T.to - T.from), T.to, 1.5));
  for (const [a, b] of [[197, 200.2], [200.6, 203.8], [204.2, 207.4], [207.8, 211]]) frame(flight, slab(stairSoffit), PANEL, a * MID, b * MID, T.edge + 0.16, T.outer - 0.12);

  const nb = T.from - 0.62;                                          // the newel's bearing
  const POLE = 1.2;                                                  // and its height
  const guard = make('rail', 'bronze', undefined, true);
  const bs = range(T.from, T.to, 1.5);
  const railY = (b) => Math.min(line(b) + rise + 0.9, G.first + G.rail + 0.014);
  const rr = () => T.edge + 0.06;
  const low = (b) => Math.min(line(b) + rise + 0.09, G.first + 0.11);
  ring(guard, HANDRAIL, rr, railY, [nb, ...bs]);                      // let into the newel at its foot
  ring(guard, LOWRAIL, rr, low, range(T.from + 0.7, T.to, 1.5));
  let last = null;
  for (let k = 1; k < T.steps; k += 3) {
    const b = T.from + (k + 0.5) * arc;
    const y = (k + 1) * rise;
    const h = (railY(b) - 0.04 - y) / 0.97;
    turned(guard, at(b, rr(), y), POST.map(([r, t]) => [r, t * h]));
    if (last) crossed(guard, last, b, rr, low, (q) => railY(q) - 0.05, 20);
    last = b;
  }
  // On the wall side a round handrail, returned to the stone at both ends and on a stub every few steps between
  // (clear of the slit at 202.5).
  const wallY = (b) => line(b) + rise + 0.9;
  ring(guard, WALLRAIL, R - 0.2, wallY, range(T.rail, T.to, 1.5));
  for (const b of [T.rail, 199.2, 206.4, 210.2, T.to]) {
    const [sx, sz] = bearing(b);
    rod(guard, at(b, R - 0.2, wallY(b)), at(b, R, wallY(b) - 0.03), 0.022, 0.022, [-sz, 0, sx]);
    block(guard, drum(b), -0.036, 0.036, wallY(b) - 0.075, wallY(b) + 0.015, 0, 0.014);
  }
  const newel = make('rail', 'stone', undefined, true);
  for (const yaw of [0, Math.PI / 2, Math.PI, -Math.PI / 2]) {
    const S = plane(m4(...at(nb, rr(), 0), yaw - nb * RAD));
    const e = 0.095;
    course(newel, S, scaled(PEDESTAL, 0.5, 0.5), -e, e, 0, e, e, { ends: [], miter: true });
    course(newel, S, scaled(IMPOST, 0.5, 0.5), -e, e, POLE - 0.11, e, e, { ends: [], miter: true });
    fill(newel, S, -e, e, 0.2, POLE - 0.1, e, 0.85, 1);
    frame(newel, S, scaled(PANEL, 0.5, 0.4), -0.07, 0.07, 0.25, 1.0, e);
  }
  const N = plane(m4(...at(nb, rr(), 0), -nb * RAD));
  newel.face([[-0.1, 0.1], [0.1, 0.1], [0.1, -0.1], [-0.1, -0.1]].map(([x, z]) => N.p(x, POLE, z)), Array(4).fill([0, 1, 0]));

  const round = range(0, 360, 4);
  ring(make('oculus', 'collar'), COLLAR, 4.4, 16.35, round);
  ring(make('oculus', 'bronze'), RIM, 4.4, 16.35, round);

  return { made: made.filter(([, , s]) => s.triangles).map(([group, key, s, turns, off]) => [group, key, s.geometry(), turns, off]), carved, finial: at(nb, rr(), POLE), parts: null };
}

// The carved parts, those that stand at the same turns together.
function cut(K, scene) {
  const geo = Object.fromEntries(['capital', 'console', 'finial', 'rosette', 'scroll'].map((n) => { const g = scene.getObjectByName(n).geometry; return [n, g.index ? g.toNonIndexed() : g]; }));
  const sets = new Map();
  for (const [part, m, turns] of K.carved) {
    const key = part[0] + JSON.stringify(turns);                     // those of one kind and one place together, so a view draws few
    if (!sets.has(key)) sets.set(key, [new Stone(), turns]);
    sets.get(key)[0].part(geo[part], m, part === 'scroll' ? 1.4 : 1);  // the scroll lies in the open: its own hollows are shade enough
  }
  const cone = new Stone();
  cone.part(geo.finial, new THREE.Matrix4().makeTranslation(...K.finial));
  return [...[...sets.values()].map(([s, turns]) => ['order', 'stone', s.geometry(), turns, false]), ['rail', 'bronze', cone.geometry(), [[0, 0]], true]];
}

// materials: { stone, inset, bronze, collar }; finish(mesh) is called on every mesh as it is added.
export function dress(parts, materials, finish) {
  const K = kept ??= carve();
  const put = ([group, key, geo, turns, offPath]) => {
    for (const [b, lift] of turns) {
      const mesh = new THREE.Mesh(geo, materials[key]);
      mesh.name = 'order-' + key;
      mesh.rotation.y = -b * RAD;
      mesh.position.y = lift;
      if (offPath) mesh.userData.offPath = true;
      parts[group].add(mesh);
      finish(mesh);
    }
  };
  K.made.forEach(put);
  // The carving comes with the props' own load (rig.warmModels). Without it the order stands uncarved: plain
  // necks under the lintels, empty coffers.
  loadModel('order').then((scene) => {
    if (scene) (K.parts ??= cut(K, scene)).forEach(put);
  });
}
