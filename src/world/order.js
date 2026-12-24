// The room's order: a Corinthian pilaster either side of every bay and of the door, on a pedestal that runs
// round the drum as its plinth; an entablature over them that runs on round the piers as a string course; an
// attic of narrow piers, panels and blind windows that climbs with the gallery; the great entablature under
// the dome; a coffered vault over each bay; and the stair and the gallery dressed to match. After the
// Pantheon in Rome; its proportions are in README.md, "The order".
//
// Everything a ruler could draw is run from profiles here (mould.js); what is carved or cast (capitals, rosettes; brackets,
// the rails' posts and knots, the finial) comes from world-models/room/order.py and fittings.py as order.glb and fittings.glb. What repeats round the room (a
// bay, a pier, an eighth of the cornice, a landing with its ramp) is made once and set in place as many
// meshes of one geometry, so a view draws only the ones it sees; and all of it is made once for both registers.
//
// What stands in the slits and the door's reveal and hangs under the gallery is openings.glb, built from the same profiles by
// world-models/room/openings.mjs; openings.js, a chunk of its own, sets it down.
//
//   dress(shell parts, materials, finish, mode)   adds the whole of it to the shell's groups
//   windows(bearing)                the openings the attic's blind windows take in the wall over a bay
import { THREE, loadModel, color, canvasTex } from './rig.js';
import { at } from './pantheon.js';
import { Stone, around, profile, scaled, plane, drum, vault, arch, ring, course, frame, fill, block, disc, rod } from './mould.js';
import { ROOM, SLOTS, anchors, frame as placed, galleryY, galleryInner, stairSoffit, treadWear, TROD } from './shell.js';

const later = import('./openings.js').catch(() => null);               // asked for at once, so it is there before the models are
const RAD = Math.PI / 180;
const R = 13;

// ---- the profiles: out, up, in steps of 5 mm (mould.js) ----

// The plinth round the piers, which runs on as each pilaster's pedestal (order.py has it too, in millimetres): base, die and cap.
const PEDESTAL = profile('24 0 l24 19 l22 20 b2 24 v19 27 h16 32 l16 66 l17 67 h22 73 l23 74 l23 80 l20 84 l-20 84');
const PLINTH = profile('24 0 l24 19 l22 20 b2 24 v19 27 l0 27');      // its base alone
// And the rest of it, past a mouth's jamb, where it may take no floor (walk.js: a face in the opening from 0.3 m up shuts five
// centimetres of it): its die as far as that, and its cap cut a millimetre and a half deep and shaded as the cap it carries on.
const DIE = profile('19 27 h16 32 l16 55 v13 59 l0 59');
const DADO = scaled(profile('16 59 l16 66 l17 67 h22 73 l23 74 l23 80 l20 84'), 0.36).map(([a, b, ...rest]) => [[a[0] / 30, a[1]], [b[0] / 30, b[1]], ...rest]);
// The entablature over the pilasters: three fasciae, the frieze the label is cut in, dentils, corona, cyma.
const ORDER = profile('-116 0 l-4 0 l-4 7 l-2 7 l-2 14 l0 15 l0 18 h4 21 l5 21 l5 24 l0 24 l0 57 h4 61 l5 61 l5 75 l13 75 h20 81 l35 81 l35 93 l37 94 l37 96 h42 102 v47 108 l48 109 l48 113 l-20 124');
// The great entablature: an architrave under the frieze's inscription, and the cornice over it (from the drum's face).
const ARCHITRAVE = profile('0 0 l6 0 l6 12 l8 12 l8 26 l11 26 l11 33 h15 38 l16 38 l16 42 l-4 42');
const BED = profile('-4 0 l7 0 h15 7 l17 7 l17 24 l30 24 h39 30 l42 31 l42 41 l91 42');                              // what the corona overhangs: into the wall, or the sun comes in between its chords and the dome's
const CORONA = profile('91 42 l91 56 l94 56 l94 58 h103 66 v113 73 l116 73 l116 78 l-30 78');
// Round a panel, a window, a coffer: out of the face, then inward from its edge.
const PANEL = profile('0 0 l4 0 l4 3 h7 7 v4 11 l3 11 l3 13 h1 16 l1 18');
// The same for the attic and the gallery's underside, never nearer than four metres: its curves are single facets.
const HIGH = profile('0 0 l5 0 l7 6 l4 11 l1 16 l1 18');
const NICHE = profile('0 0 l6 0 l6 3 h10 7 l10 10 l8 10 l8 20 l6 20 l6 28 l-40 28');
const COFFER = profile('0 0 l0 16 l-9 16 l-9 25 l-18 25 l-18 34 l-26 34 l-26 40');
const IMPOST = profile('0 0 l2 0 l2 10 l4 11 l4 20 h10 26 l12 26 l12 34 h16 39 l18 39 l18 44 l0 44');
// The stair and the gallery.
const NOSE = profile('0 -12 v2 -9 l3 -9 l3 -8 b3 -1 l3 0 l0 0');
const STRING = profile('-6 0 l4 0 l4 7 h6 10 v2 13 l0 14');
const EDGE = profile('-10 -34 l2 -34 b2 -29 l0 -29 l0 -10 h5 -5 l6 -5 l6 0 l-2 0');
const SKIRT = profile('4 0 l4 20 h1 26 l0 26');
const HANDRAIL = profile('-4 -11 l4 -11 l4 -8 h8 -5 v0 0 h-8 -5 v-4 -8 l-4 -11');
const LOWRAIL = scaled(HANDRAIL, 0.5, 0.4);
const WALLRAIL = profile('0 -4 h4 0 v0 4 h-4 0 v0 -4');
const LEDGE = profile('-12 -26 l11 -26 l11 -14 h17 -8 l17 0 l-12 0 l-12 -26');
// The oculus: from the dome's last band in and down to the throat (out toward the axis from r 4.4, up from the
// throat's lower edge), and the bronze ring round the throat itself.
const COLLAR = profile('-30 100 l0 100 l0 54 l8 53 l60 51 h70 43 v84 31 l90 31 l90 25 l148 22 h156 16 v168 6 l174 6 l174 0 l240 0 l240 250 l-120 250');
const RIM = profile('212 0 l212 -4 v220 -9 l238 -10 h243 -4 l243 40 l240 44');

// The pilasters (order.py): where they stand either side of an opening, and the lintel on them.
const PILASTER = { x: 2.845, top: 4.2 };
const FOOT = 4.96;                                                   // the attic stands on the string course
const HEAD = 9.24;                                                   // and ends under the great entablature (shell.js ROOM.frieze)

// The marbles, as shares of the paint: honey in the tall panels, a rosy one in the attic, grey in the discs.
const PLAIN = [1, 1, 1];
const ROSE = [0.93, 0.85, 0.8];
const GREY = [0.76, 0.74, 0.79];
const DARK = [0.17, 0.15, 0.14];                                     // nothing behind a window but the dark

const range = (a, b, step) => { const n = Math.max(1, Math.round((b - a) / step)); return Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n); };
const asDeg = (x, r = R) => Math.asin(x / r) / RAD;
const m4 = (x, y, z, yaw = 0) => new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z);
const stand = (b, r, y) => m4(...at(b, r, y), -b * RAD);               // at a bearing, facing the room's axis
const eight = [0, 1, 2, 3, 4, 5, 6, 7];

// The heights the gallery leaves free on a bay's axis, under it and over it, at a bearing as the gallery counts it.
const zones = (u) => { const y = galleryY(u); return [[FOOT, y - ROOM.gallery.thick - 0.16], [y + 0.26, HEAD - 0.12]]; };
// The openings the blind windows take in the wall over the bay at b: half their width in degrees, foot and head.
export const windows = (b) => (Math.abs(b - 180) < 1 ? [] : zones(b < 212 ? b + 360 : b).filter(([a, c]) => c - a > 1).map(([a, c]) => [0.6 / R / RAD, a + 0.14, c - over(c - a) - 0.14]));

// What a window's pediment takes of a row h high, where there is room for one.
const over = (h) => (h > 1.5 ? 0.4 : 0);

// The landings and ramps after the first n, a turn and a rise each.
const climb = (n) => Array.from({ length: n }, (_, i) => [45 * i, ROOM.gallery.rise * i]);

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
    const n = Math.round((x1 - x0) / 0.09);
    for (let i = 0; i < n; i += 1) {
      const c = x0 + ((x1 - x0) * (i + 0.5)) / n;
      if (cap && cap(c, z + deep) < y + 0.374) continue;
      block(acc, S, c - 0.028, c + 0.028, y + 0.31, y + 0.374, z + 0.012, z + deep, 'ends bottom');
    }
  };
  const pilasters = (acc, m, { z, ante, half }, turns) => {
    const S = plane(m);
    for (const s of [-1, 1]) {
      const x = s * PILASTER.x;
      block(acc, S, ...(s > 0 ? [2.502, half] : [-half, -2.502]), 0, PILASTER.top, -0.3, ante, 'ends');
      const at0 = m.clone().multiply(m4(x, 0, z));
      carved.push(['pilaster', at0, turns], ['shaft', at0, turns], ['capital', at0.clone().multiply(m4(0, 3.69, 0)), turns]);
    }
  };
  const entablature = (acc, m, { z, half, cap }) => {
    const S = plane(m);
    const y = PILASTER.top + 0.002;
    course(acc, S, ORDER, -half, half, y, z, -0.3, { cap, step: cap ? 0.1 : 0 });
    dentils(acc, S, -half - 0.05, half + 0.05, y, z, 0.064, cap);
  };
  // A coffered field on a surface: nx by ny cells, a rosette in each.
  const coffers = (acc, S, x0, x1, y0, y1, nx, ny, turns) => {
    const [w, h] = [(x1 - x0) / nx, (y1 - y0) / ny];
    const f = Math.min(w, h) / 0.8;
    const P = scaled(COFFER, f, f);
    const T = { p: S.p, n: S.n };                                     // a cell is small enough to be flat
    for (let i = 0; i < nx; i += 1) {
      for (let j = 0; j < ny; j += 1) {
        const [a, c] = [x0 + i * w, y0 + j * h];
        frame(acc, T, P, a, a + w, c, c + h);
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
      const s = Math.sign(x0);
      const W = plane(m.clone().multiply(q));
      course(acc, W, foot, x0, x1, 0, 0, 0, { ends: [-s] });
      course(acc, W, scaled(PLINTH, 0.36), ...(s > 0 ? [-0.18, 0.3] : [-0.3, 0.18]), 0, 0, 0, { ends: [-s] });      // its base goes on to the pilaster's, lower than a body meets (walk.js BODY)
      course(acc, W, scaled(DIE, 0.36), ...(s > 0 ? [-0.18, 0.3] : [-0.3, 0.18]), 0, 0, 0, { ends: [-s] });
      course(acc, W, DADO, ...(s > 0 ? [-0.18, 0.3] : [-0.3, 0.18]), 0, -0.0016, 0, { ends: [] });
      course(acc, W, IMPOST, ...(x0 > 0 ? [0.4, d] : [-d, -0.4]), h, 0, 0, { ends: [] });
      fill(acc, W, ...(x0 > 0 ? [0.4, d] : [-d, -0.4]), h - 0.1, h + 0.3, -0.006, 0.45, 0.45);      // behind the impost's foot: the bay's wall stands a hair back from it (shell.js), and the sky showed between the two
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
    coffers(acc, vault(arch(S, 0, crown - rho, rho), rho), 0.46, d, -half * rho, half * rho, 4, 7, bays);
    block(acc, S, -2.56, 2.56, h + 0.002, h + 0.1, -0.46, -0.29, 'bottom');  // the lintel's underside, on to the vault
    // The lunette, and the wall over the mouth seen from inside; what stands past the vault's curve is behind it.
    fill(acc, back, -w, w, spring, crown, 0, 0.82, 0.6);
    fill(acc, plane(m.clone().multiply(m4(0, 0, -0.46, Math.PI))), -w, w, h, crown, 0, 0.8, 0.55);
    course(acc, arch(back, 0, crown - rho, rho), scaled(NICHE, 1, 1.25), -half, half, 0, 0, 0, { ends: [], step: 0.14 });
    fields.tint = GREY;
    disc(acc, back, PANEL, 0, spring + 0.42, 0.33, 0, fields, 28);
    fields.tint = PLAIN;
    clipped.stamp(acc, [[225, 0]]);
    acc.stamp(entire, once);
    tone.stamp(fields, bays);
  }

  // The door: the same order, standing further out, its head coffered. Its reveal, and the passage past it,
  // are openings.glb's.
  {
    const m = m4(0, 0, Math.sqrt(R * R - (ROOM.door.w / 2) ** 2), Math.PI);
    const acc = make('order', 'stone');
    const S = plane(m);
    pilasters(acc, m, { z: 0.4, ante: 0.3, half: 3.2 }, once);
    entablature(acc, m, { z: 0.4, half: 3.2 });
    for (const s of [-1, 1]) block(acc, S, ...(s < 0 ? [-3.35, -3.2] : [3.2, 3.35]), 0, PILASTER.top + 0.3, -0.3, 0.14, 'ends top');
    const [w, h, d] = [ROOM.door.w / 2, ROOM.door.h, ROOM.door.d];
    for (const s of [-1, 1]) course(acc, plane(m.clone().multiply(m4(s * w, 0, 0, -s * Math.PI / 2))), scaled(DIE, 0.32), ...(s < 0 ? [-0.28, 0.077] : [-0.077, 0.28]), 0, 0, 0, { ends: [s] });      // the rest of it is openings.glb's
    const C = plane(m.clone().multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2).setPosition(0, h, 0)));
    coffers(acc, C, -w, w, -(d - 0.32), -0.1, 5, 3, once);
    fill(acc, C, -w, w, -0.1, 0.3, 0, 0.9);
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
    frame(acc, { p: S.p, n: S.n }, scaled(NICHE, 1.1, 1.3), -hw - 0.2, hw + 0.2, y0 - 0.2, y1 + 0.2);
    course(acc, S, scaled(IMPOST, 1, 0.5), -hw - 0.22, hw + 0.22, y0 - 0.3, 0.03, 0);
    const outer = (b1 - c) * RAD * R - 0.24;
    for (const x of [[-outer, -hw - 0.36], [hw + 0.36, outer]]) {
      frame(acc, S, PANEL, ...x, 0.62, 2.78);
      fill(fields, S, x[0] + 0.088, x[1] - 0.088, 0.708, 2.692, 0.006, 0.86, 1);
      frame(acc, S, PANEL, ...x, 2.94, 4.04);
      fields.tint = GREY;
      disc(acc, S, PANEL, (x[0] + x[1]) / 2, 3.49, Math.min(0.42, (x[1] - x[0]) / 2 - 0.13), 0.004, fields, 44);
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
    acc.tint = [0.4, 0.36, 0.32];                                    // one dark line all the way round, under a bright lip
    ring(acc, BED, R, y, bs);
    acc.tint = PLAIN;
    ring(acc, CORONA, R, y, bs);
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
      tone.tint = DARK;
      fill(tone, S, a, b, u, v, -0.125);                              // close behind the lattice, or the head's underside shows lit over it
      tone.tint = PLAIN;
      course(acc, S, scaled(IMPOST, 1, 0.4), x0 - 0.03, x1 + 0.03, y0 - 0.085, 0.03, 0);
      if (over(h)) {
        // The pediment: a low cornice, and the same moulding raked over a triangle, as over the Pantheon's attic windows.
        const [mid, half, foot] = [(x0 + x1) / 2, (x1 - x0) / 2 + 0.02, top + 0.08];
        const rise = 0.19;
        const rake = { step: half, p: (x, y, z) => S.p(x, y + rise * (1 - Math.abs(x - mid) / half), z), n: S.n };
        const P = scaled(IMPOST, 0.9, 0.36);
        course(acc, S, P, mid - half, mid + half, top + 0.002, 0.03, 0);
        course(acc, rake, P, mid - half, mid + half, foot + 0.02, 0.03, 0);
        fill(tone, rake, x0 + 0.02, x1 - 0.02, foot - rise, foot + 0.03, 0.02, 0.8, 0.6);
      }
      const pitch = (b - a) / 4;                                     // the bronze lattice, a hand behind the face
      const more = Math.ceil((v - u) / pitch);
      for (const s of [-1, 1]) {
        for (let k = -more; k < 4; k += 1) {
          const [t0, t1] = [Math.max(0, -k * pitch), Math.min(v - u, b - a - k * pitch)];
          if (t1 - t0 < 0.05) continue;
          const [p, q] = [t0, t1].map((t) => S.p(s > 0 ? a + k * pitch + t : b - k * pitch - t, u + t, -0.1 + s * 0.008));
          rod(grille, p, q, 0.022, 0.016, S.n((a + b) / 2, u, s, -1, 0));
        }
      }
      frame(grille, S, scaled(HIGH, 0.6, 0.4), a, b, u, v, -0.11);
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
  // Two bars crossed under a cast rosette in a ring, sleeved where a post or the ring holds them (end: how far
  // from the post, ring: how far from the middle, in metres).
  const crossed = (acc, a, b, rOf, lo, hi, turns, offPath, end = 0.045, ring = 0) => {
    const p = [at(a, rOf(a), lo(a)), at(b, rOf(b), hi(b)), at(a, rOf(a), hi(a)), at(b, rOf(b), lo(b))].map((q) => new THREE.Vector3(...q));
    const c = (a + b) / 2;
    const out = new THREE.Vector3(...around(c, 0, 0, 1));
    for (const i of [0, 2]) {
      rod(acc, p[i].toArray(), p[i + 1].toArray(), 0.012, 0.018, at(c, 1, 0));
      const way = p[i + 1].clone().sub(p[i]);
      const long = way.length();
      way.normalize();
      const across = new THREE.Vector3().crossVectors(way, out).normalize();
      const turned = new THREE.Matrix4().makeBasis(across, way, new THREE.Vector3().crossVectors(across, way));
      for (const t of [end, long - end, ...(ring ? [long / 2 - ring, long / 2 + ring] : [])]) carved.push(['clasp', turned.clone().setPosition(p[i].clone().addScaledVector(way, t)), turns, offPath]);
    }
    carved.push(['knot', stand(c, rOf(c), (lo(a) + lo(b) + hi(a) + hi(b)) / 4), turns, offPath]);
  };
  const railR = (b) => galleryInner(b) + 0.06;
  const MID = 11.9 * RAD;                                             // metres of arc to a degree under the slab and the flight
  const slab = (z0) => ({ step: 0.65, p: (x, y, z) => at(x / MID, y, z0(x / MID) - z), n: (x, y, u, v, w) => around(x / MID, u, -w, -v) });
  const c0 = 225;
  const flightOf = (c0, end, turns, posts) => {
    const acc = make('gallery', 'stone', turns);
    const metal = make('rail', 'bronze', turns);
    const path = [-11, -9.5, -6, -3, 0, 3, 6, 9.5, ...range(11, 34, 2)].filter((o) => o <= end).map((o) => c0 + o);
    ring(acc, EDGE, galleryInner, galleryY, path);
    ring(acc, SKIRT, R - 0.004, galleryY, path);
    ring(acc, LEDGE, G.landingInner, galleryY(c0) - 0.62, range(c0 - 9.6, c0 + 9.6, 1.6));
    ring(metal, HANDRAIL, railR, (b) => galleryY(b) + G.rail + 0.014, path);
    ring(metal, LOWRAIL, railR, (b) => galleryY(b) + 0.11, path);
    const pitch = 45 / 17;
    for (let k = 0; k <= posts; k += 1) {
      const b = c0 - 10.7 + k * pitch;
      carved.push(['post', stand(b, railR(b), galleryY(b)), turns]);
      if (k < posts || end > 12) crossed(metal, b, b + pitch, railR, (q) => galleryY(q) + 0.12, (q) => galleryY(q) + G.rail - 0.05, turns);
    }
  };
  // The first landing takes the flight at full width, so it is made by itself; the others narrow at both ends.
  flightOf(c0, 34, once, 16);
  flightOf(c0 + 45, 34, climb(5), 16);
  flightOf(c0 + 45, 11, [[225, G.rise * 5]], 8);
  for (const off of [15.5, 19, 26, 29.5]) {
    const b = c0 + off;
    const y = galleryY(b) - G.thick + 0.003;
    const k = Math.min(1, (y - 4.84) / 0.47);                        // over the string course the first ones are shallow
    const m = stand(b, R, y);
    carved.push(['console', m, climb(6).slice(1)], ['console', m.clone().scale(new THREE.Vector3(1, k, 1)), once]);
  }
  // Two corbels under each sign's front, from the slab.
  for (const turns of [climb(6).slice(1), once, climb(7).slice(6)]) for (const s of [-1, 1]) carved.push(['corbel', stand(c0 + s * 6.2, 11.5, galleryY(c0) - G.thick), turns]);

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
    const S = plane(m4(0, 0, 0, Math.PI / 2 - b * RAD).scale(new THREE.Vector3(1, 1, -1)));
    const worn = { p: (x, h, z) => S.p(x, h - treadWear(k, x - T.edge) * Math.max(0, 1 - (y - h) / 0.05), z), n: S.n };       // down with its tread, less at its foot
    course(flight, worn, NOSE, T.edge - 0.032, T.outer, y, 0, -arc * RAD * T.edge - 0.01, { ends: [-1], xs: [T.edge - 0.032, ...TROD.map((d) => T.edge + d), T.outer] });
    if (k > 1) carved.push(['scroll', stand(b, T.edge, y - 0.06), once]);
  }
  ring(flight, scaled(STRING, 0.6, 0.6), T.edge, (q) => stairSoffit(q) - 0.001, range(T.from + (T.waist / G.first) * (T.to - T.from), T.to, 1.5));
  for (const [a, b] of [[197, 200.2], [200.6, 203.8], [204.2, 207.4], [207.8, 211]]) frame(flight, slab(stairSoffit), PANEL, a * MID, b * MID, T.edge + 0.16, T.outer - 0.12);

  const nb = T.from - 0.62;                                          // the newel's bearing
  const guard = make('rail', 'bronze', undefined, true);
  const bs = range(T.from, T.to, 1.5);
  const railY = (b) => Math.min(line(b) + rise + 0.9, G.first + G.rail + 0.014);
  const rr = () => T.edge + 0.06;
  const low = (b) => Math.min(line(b) + rise + 0.09, G.first + 0.11);
  ring(guard, HANDRAIL, rr, railY, [nb, ...bs]);                      // let into the newel at its foot
  ring(guard, LOWRAIL, rr, low, range(T.from + 1.5 * arc, T.to, 1.5));      // from its first post
  let last = null;
  for (let k = 1; k < T.steps; k += 3) {
    const b = T.from + (k + 0.5) * arc;
    const y = (k + 1) * rise;
    const h = (railY(b) - 0.04 - y) / 0.97;
    carved.push(['post', stand(b, rr(), y).scale(new THREE.Vector3(1, h, 1)), once, true]);
    if (last) crossed(guard, last, b, rr, low, (q) => railY(q) - 0.05, once, true, 0.05, 0.1);
    last = b;
  }
  // The low rail stands on every tread: a foot where there is no post.
  for (let k = 2; k < T.steps; k += 1) {
    if (k % 3 === 1) continue;
    const b = T.from + (k + 0.5) * arc;
    carved.push(['foot', stand(b, rr(), (k + 1) * rise).scale(new THREE.Vector3(1, (low(b) - (k + 1) * rise) / 0.18, 1)), once, true]);
  }
  // On the wall side a round handrail, turned at both ends, on a bracket every few steps (clear of the slit at 202.5).
  const wallY = (b) => line(b) + rise + 0.9;
  ring(guard, WALLRAIL, R - 0.2, wallY, range(T.rail, T.to, 1.5));
  for (const b of [T.rail + 0.7, 199.2, 206.4, 210.2, T.to - 0.7]) carved.push(['bracket', stand(b, R, wallY(b)), once, true]);
  const pitch = Math.atan2(G.first, (T.to - T.from) * RAD * (R - 0.2));
  for (const [b, turn] of [[T.rail, Math.PI], [T.to, 0]]) carved.push(['knob', stand(b, R - 0.2, wallY(b)).multiply(new THREE.Matrix4().makeRotationZ(pitch + turn)), once, true]);
  const round = range(0, 360, 4);
  ring(make('oculus', 'collar'), COLLAR, 4.4, 16.35, round);
  ring(make('oculus', 'bronze'), RIM, 4.4, 16.35, round);

  const foot = stand(nb, rr(), 0);
  const tall = new THREE.Vector3(1, 1.07, 1);                         // its cap clear of the handrail let into it
  carved.push(['socket', foot.clone().multiply(m4(0.095, railY(nb + 0.095 / rr() / RAD) - 0.035, 0, Math.PI / 2)), once, true]);
  carved.push(['newel', foot.clone().scale(tall), once, true], ['finial', foot.clone().multiply(m4(0, 1.284, 0)), once, true]);
  return { made: made.filter(([, , s]) => s.triangles).map(([group, key, s, turns, off]) => [group, key, s.geometry(), turns, off]), carved, parts: null };
}

// The carved parts, those of one kind that stand at the same turns together, so a view draws few. One with a plainer twin
// (<part>-far) has both in its mesh, the finer first, and draws the one its distance asks for.
const FAR = 9;                                                       // metres: a capital is 55 pixels wide there on a view 1000 high
const CAST = ['post', 'knot', 'clasp', 'foot', 'socket', 'finial', 'bracket', 'knob'];
function cut(K, scenes) {
  const find = (name) => scenes.map((s) => s?.getObjectByName(name)).find(Boolean);
  const sets = new Map();
  const near = new Map();
  const hung = new Set();                                            // the brackets: off the wall, and out of the wide light's shade (engine.js)
  const twins = K.carved.filter(([part]) => find(part + '-far')).map(([part, ...rest]) => [part + '-far', ...rest]);
  for (const [name, m, turns, offPath] of [...K.carved, ...twins]) {
    const part = name.replace('-far', '');
    const one = find(name);                                          // its places are in 16 bits: the node has its size
    if (!one) continue;
    // What is cast is one mesh, but for what is drawn at any distance; and the brackets one.
    const metal = CAST.includes(part);
    const kin = metal ? (part === 'clasp' || find(part + '-far') ? 'rail' : 'cast') : part === 'corbel' ? 'console' : part;
    const key = kin + JSON.stringify([turns, offPath]);
    if (!sets.has(key)) sets.set(key, [metal || offPath ? 'rail' : 'order', metal ? 'bronze' : part === 'shaft' ? part : 'stone', new Stone(), turns, offPath]);
    const stone = sets.get(key)[2];
    if (kin === 'console') hung.add(stone);
    if (part !== name && !near.has(stone)) near.set(stone, stone.pos.length / 3);
    one.updateMatrix();
    stone.part(one.geometry, m.clone().multiply(one.matrix));
  }
  return [...sets.values()].map(([group, key, s, ...rest]) => {
    const geo = s.geometry();
    geo.userData.near = near.get(s);
    geo.userData.hung = hung.has(s);
    geo.userData.far = key === 'bronze' && !rest[1] ? FAR_CAST : FAR;
    return [group, key, geo, ...rest];
  });
}
const FAR_CAST = 5;                                                   // the gallery's rail, whose posts are 5 cm thick
const V = new THREE.Vector3();
function pick(renderer, scene, camera) {                             // a mesh's onBeforeRender
  const geo = this.geometry;
  const { near, far } = geo.userData;
  if (V.copy(geo.boundingSphere.center).applyMatrix4(this.matrixWorld).distanceTo(camera.position) < far) geo.setDrawRange(0, near);
  else geo.setDrawRange(near, Infinity);
}

// materials: { stone, inset, bronze, collar, shaft }; finish(mesh) is called on every mesh as it is added.
export function dress(parts, materials, finish, mode) {
  const K = kept ??= carve();
  const put = ([group, key, geo, turns, offPath]) => {
    for (const [b, lift] of turns) {
      const mesh = new THREE.Mesh(geo, materials[key]);
      mesh.name = 'order-' + key;
      mesh.rotation.y = -b * RAD;
      mesh.position.y = lift;
      mesh.userData.offPath = offPath;
      mesh.userData.hung = !!geo.userData.hung;
      if (geo.userData.near) {
        geo.computeBoundingSphere();
        mesh.onBeforeRender = pick;
      }
      parts[group].add(mesh);
      finish(mesh);
    }
  };
  K.made.forEach(put);
  // The carving comes with the props' own load (rig.warmModels). Without it the walls stand plain: antae under the
  // lintels, empty coffers.
  Promise.all([loadModel('order'), loadModel('fittings')]).then((scenes) => {
    if (scenes[0]) (K.parts ??= cut(K, scenes)).forEach(put);
  });
  Promise.all([later, loadModel('openings')]).then(([mod, scene]) => {
    if (!mod || !scene) return;
    const { place, paints } = mod.default({ THREE, color, canvasTex, Stone, climb });
    Object.assign(materials, paints(mode));
    (K.openings ??= place(scene)).forEach(put);
  });
}
