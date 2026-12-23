// Station skills: Skills, "the proof cabinet", in the E bay (izzet fire, violet at its base).
// The page and this station divide the work and say each thing once. The page beside it is the
// ledger of words: each skill's name and what it covers, with a small map of where its proof
// stands (src/components/AboutSkills.jsx, src/world/world.css). This cabinet carries the proof
// itself and nothing else: six lit cubbies, two across and three high in the page's reading order,
// each with the proof figure large and its unit, and the things it counts, one per unit
// (src/lib/skillProof.js), made as objects: fourteen packages stacked as crates on the shelf, five
// machines standing on it, a release flag planted on it, ten ticked criteria and seven year blocks
// set on the back board, 2,100 bench pairs as a lit matrix in blocks of a hundred. No names here,
// no marks on the page beside it. The headline sign "Here's where I can help." hangs on the wall
// above, hidden while the page is beside it.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates, cams (at least walk and
// close), notes { see, input, modelled, content, fallback }. ctx = { THREE, rig, palette, mode,
// content, state, tween, landings, anchor, asset, texture, shell }. The group carries
// userData.update(state): state is { row } (a row index, or null), or the bridge's whole snapshot
// with this station's under state.skills. Optional: hero (replaces this station's
// default hero lights in lights.js HERO). Bay frame: origin at the centre of the mouth on the
// floor, the bay runs back to z = -3.5, 5 wide, 4.2 high; the visitor stands at +z.

import { proofOf, countGrid, fieldBlocks, BLOCK, GLYPHS, MORE } from '../../lib/skillProof.js';
import { blocks, contact, made, merged, pieces, prop } from './_made.js';

export const id = 'skills';

const BACK = -3.5;                                         // the bay's back wall
// The cabinet: 3.4 m wide on a recessed plinth, 0.44 m deep against the back wall, its top 3.4 m
// up so the headline fits between it and the 4.2 m lintel.
const CAB = { x0: -1.7, x1: 1.7, y0: 0.3, y1: 3.4, zBack: -3.48, zFront: -3.04 };
const FR = 0.07;                                           // a stile or rail of the cabinet's frame
const COLS = 2;
const ROWS = 3;
export const MAX_ROWS = COLS * ROWS;                       // one cubby a skill
const CW = (CAB.x1 - CAB.x0 - (COLS + 1) * FR) / COLS;     // a cubby's opening, 1.595 m
const CH = (CAB.y1 - CAB.y0 - (ROWS + 1) * FR) / ROWS;     // 0.94 m
const BOARD_Z = CAB.zFront - 0.18;                         // the cubby's back board, 18 cm in
// A board's layout in metres from its top left corner: the figure and its unit on one line across
// the top (the figure shrinks to figMin and the unit to unitMin to share lineRoom), and under it
// the marks' region, which runs down to the shelf. src/world/content.js holds every row to those
// floors (LIMITS.skills).
export const BOARD = {
  pad: 0.08,
  fig: 0.34, figMin: 0.2, figY: 0.36, gap: 0.06,
  unit: 0.1, unitMin: 0.06,
  lineRoom: 1.595 - 2 * 0.08,
  marks: { x: 0.08, y: 0.44, w: 1.435, h: 0.44 },
};
const PROUD = 0.03;                                        // how far a board-set mark stands off the board
const SINK = CH - BOARD.marks.y - BOARD.marks.h;             // the marks' region ends this far over the shelf: what stands goes down to it
const SHELF_D = CAB.zFront - BOARD_Z;                      // the cubby's floor, board to lip, 0.18 m
const LIFT = 0.06;                                         // how far a pointed cubby's marks come forward
const EASE_MS = 260;                                       // inside the spec's 180 to 320 ms
// How far each face is from its closest camera, the close camera (its fov is cams.close.fov): the
// faces are drawn at rig.resFor that distance, no denser. The boards are drawn a little finer than
// the close camera needs, for the document camera on a 2560 px screen.
const NEAR = { board: 3.0, wall: 4.5 };

export const cams = {
  walk: { pos: [0, 1.7, 4.6], look: [0, 1.85, -3.2], fov: 50 },
  close: { pos: [0, 1.85, 1.0], look: [0, 1.85, -3.2], fov: 50 },
  doc: { pos: [-3, 1.7, 9], look: [-3.169, 0.49, 4.151], fov: 36, side: 'right' },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// the cabinet from its plinth to its cap, 3.5 x 3.15 m. The headline on the wall above it is
// hidden in this view (docHide below), where the page beside the frame carries the same words.
export const subject = { min: [-1.76, 0.3, -3.48], max: [1.76, 3.45, -3.04] };

export const notes = {
  see: 'A stone cabinet filling the fire-lit east bay: six lit cubbies, two across and three high, each with a proof figure and its unit large, and what it counts as objects: crates stacked on the shelf, monitors standing on it, a release flag planted on it, ticked tiles and year blocks on the board, a lit matrix of 2,100 pairs; the headline "Here\'s where I can help." on the wall above. The names and what each skill covers are on the page beside it, not here.',
  input: 'Pointing at a skill on the page lights its cubby, brings its objects forward and steps the other five back; a click or F opens the Skills section.',
  modelled: 'Code-built: the cabinet\'s stiles, rails, cap and plinth; crates, monitors, tiles, year blocks, the pair matrix (one instanced mesh) and the flag, in the room\'s stone and lit fire; boards and glyphs as canvas faces.',
  content: 'AboutSkills.jsx Skills, in the page\'s order: 7+ years, 14 packages, 2.1K bench pairs, 10 criteria, 5 machines, v1.0 App Store (figures, units and marks only; the names and uses are the page\'s); the h2 with "where" as the pivot and the // SELECT skill, proof FROM work; label on the wall.',
  fallback: 'Without the live room the page\'s Skills tiles carry everything: name, figure, unit, marks and what it covers.',
};

// The station's own light: a fire key from above the mouth onto the cabinet and the fire spill
// across the mouth. The violet at its foot is the bay's slot; a point light there lit the floor
// as a hot orb under the cabinet.
export const hero = [
  { kind: 'spot', role: 'fire', pos: [0, 4.0, 0.6], target: [0, 1.9, CAB.zFront], intensity: 20, angle: 0.7, penumbra: 0.9, distance: 12 },
  { kind: 'point', role: 'fire', pos: [0, 2.9, 0.4], intensity: 8, distance: 7 },
];

// ---- layout ----

// Cubby i's opening centre (x, y), in reading order: left to right, top row first.
export function cubby(i) {
  const col = i % COLS;
  const row = Math.floor(i / COLS);
  return [CAB.x0 + FR + col * (CW + FR) + CW / 2, CAB.y1 - FR - row * (CH + FR) - CH / 2];
}

// Where a proof's things go, in the marks region R (metres from its top left, y down; the region's
// foot is the shelf). Standing things (crates, machines, the flag) stand on the shelf; board things
// (tiles, year blocks, pair blocks) are set on the back board.
export function layoutMarks(p, R = BOARD.marks) {
  const tiles = [];
  if (p.kind === 'count' && p.glyph === 'package') {
    // Crates stacked on the shelf, up to seven a layer, the layers as even as they can be.
    const layers = Math.max(1, Math.ceil(p.n / 7));
    const per = Math.ceil(p.n / layers);
    const s = Math.min(0.17, (R.h - 0.02) / layers, R.w / (per * 1.2));
    for (let i = 0; i < p.n; i++) {
      const layer = Math.floor(i / per);
      const inLayer = Math.min(per, p.n - layer * per);
      const k = i - layer * per;
      const x0 = (R.w - (inLayer * s * 1.2 - s * 0.2)) / 2;
      tiles.push({ x: x0 + k * s * 1.2, y: R.h - (layer + 1) * s, w: s, h: s, stand: true });
    }
    return { kind: 'crates', tiles, s };
  }
  if (p.kind === 'count' && p.glyph === 'machine') {
    // As large as the region allows: five monitors span the cubby and stand most of its height.
    const s = Math.min(0.34, R.h / 1.36, R.w / (p.n * 1.08));
    const x0 = (R.w - (p.n * s * 1.08 - s * 0.08)) / 2;
    for (let i = 0; i < p.n; i++) tiles.push({ x: x0 + i * s * 1.08, y: R.h - s * 1.32, w: s, h: s * 1.32, stand: true });
    return { kind: 'machines', tiles, s };
  }
  if (p.kind === 'count') {
    const { cells } = countGrid(p.n, p.open);
    const fit = (rows) => Math.min(R.w / Math.ceil(cells / rows), R.h / rows);
    const rows = [1, 2, 3, 4].reduce((best, r) => (fit(r) > fit(best) + 1e-9 ? r : best), 1);
    const cols = Math.ceil(cells / rows);
    const cell = Math.min(fit(rows), 0.26);
    // The columns spread over the region's whole width, the rows over its height.
    const px = R.w / cols;
    const py = R.h / rows;
    const t = cell * 0.84;
    for (let i = 0; i < cells; i++) tiles.push({ x: (i % cols) * px + (px - t) / 2, y: Math.floor(i / cols) * py + (py - t) / 2, w: t, h: t, more: i >= p.n });
    return { kind: 'count', tiles, cell };
  }
  if (p.kind === 'span') {
    const cells = p.n + (p.open ? 1 : 0);
    const gap = 0.03;
    const w = (R.w - gap * (cells - 1)) / cells;
    const h = 0.16;
    const y = R.h / 2 - h / 2;
    for (let i = 0; i < p.n; i++) tiles.push({ x: i * (w + gap), y, w, h });
    return { kind: 'span', tiles, tail: p.open ? { x: p.n * (w + gap), y: R.h / 2, w: R.w - p.n * (w + gap) } : null };
  }
  if (p.kind === 'field') {
    const f = fieldBlocks(p.n, 7);
    const gap = 0.03;
    // The blocks fill the region: as wide and as tall as it lets them, so each cell is a little
    // wider than tall rather than leaving the board empty either side.
    const bw = (R.w - gap * (f.cols - 1)) / f.cols;
    const bh = Math.min(bw, (R.h - gap * (f.rows - 1)) / f.rows);
    const y0 = (R.h - (f.rows * bh + (f.rows - 1) * gap)) / 2;
    for (let i = 0; i < f.blocks; i++) tiles.push({ x: (i % f.cols) * (bw + gap), y: y0 + Math.floor(i / f.cols) * (bh + gap), w: bw, h: bh, last: i === f.blocks - 1 });
    return { kind: 'field', tiles, f, cell: bh / BLOCK, cellW: bw / BLOCK };
  }
  if (p.kind === 'release') {
    return { kind: 'release', tiles: [], line: { y: R.h * 0.62, node: R.w * 0.56 }, pole: R.h - 0.03 };
  }
  return { kind: 'none', tiles };
}

// ---- canvas faces ----

// The fire the proof burns in: by day a darker fire, to hold its contrast on the light boards.
const fireOf = (ctx) => (ctx.mode === 'day' ? 'oklch(0.52 0.20 29)' : ctx.palette.role.fire);

// A cubby's back board: the proof figure large and its unit beside it on the top line, the rest
// plain board for the marks. No name: the page beside the cabinet carries the names.
function boardFace(ctx, r, ppm) {
  const { rig, palette } = ctx;
  const ui = palette.ui;
  const day = ctx.mode === 'day';
  const B = BOARD;
  return (g, w, h) => {
    const m = (v) => v * ppm;
    g.fillStyle = ui.bgCard;
    g.fillRect(0, 0, w, h);
    // The cubby's own shade on its back board: deepest under the rail above it, softer down the
    // stiles, so the board sits 18 cm back in a box, not flush on the face.
    const shade = (x0, y0, x1, y1, a) => {
      const grad = g.createLinearGradient(x0, y0, x1, y1);
      grad.addColorStop(0, 'rgba(20,14,10,' + a + ')');
      grad.addColorStop(1, 'rgba(20,14,10,0)');
      g.fillStyle = grad;
      g.fillRect(0, 0, w, h);
    };
    const deep = day ? 0.2 : 0.5;
    shade(0, 0, 0, m(0.16), deep);
    shade(0, 0, m(0.09), 0, deep * 0.6);
    shade(w, 0, w - m(0.09), 0, deep * 0.6);
    shade(0, h, 0, h - m(0.05), deep * 0.4);
    const ix = m(B.pad);
    const fpx = rig.fitPx(g, r.fig, m(B.lineRoom * 0.62), m(B.fig), 'mono', { weight: 600 });
    const fw = rig.text(g, r.fig, ix, m(B.figY), { font: rig.font('mono', fpx, { weight: 600 }), color: fireOf(ctx) });
    const upx = rig.fitPx(g, r.unit, m(B.lineRoom) - fw - m(B.gap), m(B.unit), 'mono', { weight: 500 });
    rig.text(g, r.unit, ix + fw + m(B.gap), m(B.figY), { font: rig.font('mono', upx, { weight: 500 }), color: day ? ui.ink : ui.inkDim });
    // a hairline under the figure line
    g.fillStyle = day ? ui.lineBright : ui.line;
    g.fillRect(ix, m(B.figY + 0.05), m(B.lineRoom), Math.max(1, m(0.003)));
  };
}

// One glyph (src/lib/skillProof.js GLYPHS) in fire on a transparent square, for the face of a crate
// or a tile; shared by every mark of its kind.
function glyphFace(ctx, glyph) {
  return (g, w) => {
    g.clearRect(0, 0, w, w);
    g.save();
    g.scale(w / 24, w / 24);
    g.strokeStyle = fireOf(ctx);
    g.lineWidth = 1.6;
    g.lineCap = 'round';
    g.lineJoin = 'round';
    g.stroke(new Path2D(GLYPHS[glyph] ?? GLYPHS.unit));
    g.restore();
  };
}

// What is drawn rather than made, on a transparent face over the marks' region: a count's open
// cell, a span's open tail, a release's line and node.
function marksFace(ctx, p, L, ppm) {
  return (g, w, h) => {
    const m = (v) => v * ppm;
    g.clearRect(0, 0, w, h);
    g.strokeStyle = fireOf(ctx);
    g.fillStyle = fireOf(ctx);
    g.lineCap = 'round';
    g.lineJoin = 'round';
    g.lineWidth = m(0.01);
    const dashed = (fn) => { g.save(); g.setLineDash([m(0.016), m(0.016)]); g.globalAlpha = 0.85; fn(); g.restore(); };
    const arrow = (x, y) => { g.beginPath(); g.moveTo(x - m(0.05), y - m(0.035)); g.lineTo(x, y); g.lineTo(x - m(0.05), y + m(0.035)); g.stroke(); };
    if (L.kind === 'count') {
      for (const t of L.tiles) if (t.more) dashed(() => { g.strokeRect(m(t.x), m(t.y), m(t.w), m(t.h)); g.beginPath(); g.moveTo(m(t.x + t.w / 2), m(t.y + t.h * 0.3)); g.lineTo(m(t.x + t.w / 2), m(t.y + t.h * 0.7)); g.moveTo(m(t.x + t.w * 0.3), m(t.y + t.h / 2)); g.lineTo(m(t.x + t.w * 0.7), m(t.y + t.h / 2)); g.stroke(); });
    } else if (L.kind === 'span' && L.tail) {
      const y = m(L.tail.y);
      dashed(() => { g.beginPath(); g.moveTo(m(L.tail.x) + m(0.01), y); g.lineTo(w - m(0.02), y); g.stroke(); });
      arrow(w - m(0.012), y);
    } else if (L.kind === 'field') {
      const c = m(L.cell);
      const cw = m(L.cellW ?? L.cell);
      for (const t of L.tiles) {
        const n = t.last ? L.f.rest : BLOCK * BLOCK;
        for (let j = 0; j < n; j++) {
          const x = m(t.x) + (j % BLOCK) * cw;
          const y = m(t.y) + Math.floor(j / BLOCK) * c;
          if (p.glyph === 'pair') { g.fillRect(x + cw * 0.12, y + c * 0.25, cw * 0.32, c * 0.5); g.fillRect(x + cw * 0.56, y + c * 0.25, cw * 0.32, c * 0.5); }
          else g.fillRect(x + cw * 0.22, y + c * 0.22, cw * 0.56, c * 0.56);
        }
      }
      if (p.open) {
        const t = L.tiles[L.tiles.length - 1];
        dashed(() => g.strokeRect(m(t.x) - m(0.008), m(t.y) - m(0.008), m(t.w) + m(0.016), m(t.h) + m(0.016)));
      }
    } else if (L.kind === 'release') {
      const y = m(L.line.y);
      const x = m(L.line.node);
      dashed(() => { g.beginPath(); g.moveTo(m(0.01), y); g.lineTo(x - m(0.06), y); g.stroke(); });
      g.beginPath(); g.moveTo(x + m(0.06), y); g.lineTo(w - m(0.02), y); g.stroke();
      arrow(w - m(0.012), y);
      g.beginPath(); g.arc(x, y, m(0.045), 0, Math.PI * 2); g.stroke();
    }
  };
}

// The row the state points at, or -1. Anything that is not a row index is none.
function rowOf(state, n) {
  const own = state && typeof state[id] === 'object' && state[id] !== null ? state[id] : state;
  const v = own?.row;
  return Number.isInteger(v) && v >= 0 && v < n ? v : -1;
}

// Movement eases through the engine's tween helper: ctx.tween(ms, step) calls step(t) with t eased
// from 0 to 1, a frame drawn each time, and may return a cancel. Without it the end state lands at once.
function ease(ctx, ms, step) {
  if (typeof ctx.tween !== 'function') {
    step(1);
    return null;
  }
  const stop = ctx.tween(ms, step);
  return typeof stop === 'function' ? stop : null;
}

// ---- build ----

export async function build(ctx) {
  const { THREE, rig, palette, mode, content } = ctx;
  const day = mode === 'day';
  const role = palette.role;
  const ui = palette.ui;
  const rows = content.skills.rows;
  const g = new THREE.Group();
  const PPM = Object.fromEntries(Object.entries(NEAR).map(([k, d]) => [k, rig.resFor(d, { fov: cams.close.fov })]));

  // The case (world-models/cabinet.py): an oak cabinet with a cornice, a plinth and bronze bosses, a violet hairline where
  // it meets the floor's light. Its stand-in is the back, the stiles and the rails as plain boards.
  const kit = await prop(ctx, 'cabinet', day ? 1 : 0.6);
  const depth = CAB.zFront - BOARD_Z;
  const boards = [[CAB.x1 - CAB.x0, CAB.y1, 0.2, 0, 0, -0.32]];
  for (let c = 0; c <= COLS; c++) boards.push([FR, CAB.y1 - CAB.y0, depth, CAB.x0 + FR / 2 + c * (CW + FR), CAB.y0, -depth / 2]);
  for (let r = 0; r <= ROWS; r++) boards.push([CAB.x1 - CAB.x0, FR, depth, 0, CAB.y0 + r * (CH + FR), -depth / 2]);
  const carcass = kit?.case ?? await blocks(ctx, 'oak', boards);
  carcass.position.z = CAB.zFront;
  g.add(carcass);
  contact(ctx, g, [[0, (CAB.zBack + CAB.zFront) / 2, CAB.x1 - CAB.x0, CAB.zFront - CAB.zBack]], { out: 0.45 });
  // The things' finish: one mesh a cubby, however many it holds. A tile, a label and a plate are the pale marble by day and the
  // dark one by night, so the fire glyphs on them keep their contrast.
  const skin = await made(ctx);
  const plain = kit ? null : pieces(await blocks(ctx, day ? 'marble' : 'dark', [[1, 1, 1, 0, -0.5, 0]]));
  const shapes = {
    crate: kit && pieces(kit.crate), monitor: kit && pieces(kit.monitor), pole: kit && pieces(kit.pole),
    plate: kit ? pieces(day ? kit.plate : kit.plateNight) : plain,
  };

  // Self light by state: at rest (nothing pointed), lit (the pointed cubby) and aside (the others
  // while one is pointed), so the pointed proof stands out of the six.
  const fire = rig.color(role.fire);
  // The step back is deep on purpose: the cabinet carries no names, so the pointed cubby has to
  // be unmistakable from across the room for the page's row to say what its figure is.
  const LIP = { rest: day ? 0.7 : 0.45, lit: day ? 1.2 : 2.2, aside: day ? 0.4 : 0.1 };
  const BOARD_LIGHT = { rest: day ? 0.4 : 0.5, lit: day ? 0.7 : 0.95, aside: day ? 0.12 : 0.1 };  // the board's own light, over what falls on it
  const MARK_LIGHT = { rest: day ? 1 : 0.85, lit: day ? 1 : 1.7, aside: day ? 0.75 : 0.18 };
  const MARK_ALPHA = { rest: 1, lit: 1, aside: day ? 0.3 : 0.45 };
  const RING = day ? 1.1 : 2.4;                                    // the pointed cubby's fire frame, at full
  const R = BOARD.marks;
  const glyphTex = {};
  const glyphOf = (name) => (glyphTex[name] ??= rig.canvasTex(128, 128, glyphFace(ctx, name)));
  // A monitor's screen: dark glass with a prompt and a few lines of output in fire.
  let screenFace = null;
  const screenTex = () => (screenFace ??= rig.canvasTex(256, 210, (c, w, h) => {
    c.fillStyle = day ? ui.ink : '#120807';
    c.fillRect(0, 0, w, h);
    c.fillStyle = day ? 'oklch(0.72 0.17 32)' : role.fire;
    const line = (y, len) => c.fillRect(w * 0.1, h * y, w * len, h * 0.07);
    c.font = '600 ' + Math.round(h * 0.2) + 'px ' + rig.FONTS.mono;
    c.textBaseline = 'middle';
    c.fillText('>_', w * 0.09, h * 0.2);
    line(0.4, 0.62); line(0.56, 0.44); line(0.72, 0.7);
  }));
  const cubbies = rows.map((r, i) => {
    const [cx, cy] = cubby(i);
    const left = cx - CW / 2;
    const top = cy + CH / 2;
    // The board is lit paper that also lights itself a little: the room's light and the cubby's
    // shade fall on it, and its own light keeps the ink at the page's contrast. Out of the fog.
    const board = rig.sign(g, CW, CH, boardFace(ctx, r, PPM.board), { ppm: PPM.board, x: cx, y: cy, z: BOARD_Z, emissive: BOARD_LIGHT.rest });
    board.material.fog = false;
    // A fire frame round the opening, lit only while this cubby is pointed.
    const ringMat = rig.lit(role.fire, 0);
    const ring = new THREE.Group();
    const zf = CAB.zFront + 0.004;
    for (const [w, h, x, y] of [[CW + 0.02, 0.012, cx, cy + CH / 2 + 0.004], [CW + 0.02, 0.012, cx, cy - CH / 2 - 0.016], [0.012, CH + 0.02, cx - CW / 2 - 0.016, cy - CH / 2 - 0.01], [0.012, CH + 0.02, cx + CW / 2 + 0.004, cy - CH / 2 - 0.01]]) rig.box(ring, w, h, 0.006, ringMat, x, y, zf);
    ring.visible = false;
    g.add(ring);
    const lip = new THREE.Mesh(new THREE.PlaneGeometry(CW - 0.04, 0.006), rig.lit(role.fire, LIP.rest));
    lip.position.set(cx, cy - CH / 2 + 0.012, BOARD_Z + 0.002);
    g.add(lip);

    // The things, in a group that comes forward when pointed. lit: this cubby's own fire, so its
    // light can rise and fall alone; glow: the glyph faces' material, likewise.
    const p = proofOf(r);
    const L = layoutMarks(p, R);
    const marks = new THREE.Group();
    marks.position.set(0, 0, BOARD_Z);
    g.add(marks);
    const lit = rig.lit(role.fire, 1);
    const glows = [];
    const rx = left + R.x;                                         // the region's top left, in the bay
    const ry = top - R.y;
    const X = (t) => rx + t.x + t.w / 2;                           // a thing's centre in the bay
    const Y = (t) => ry - t.y - t.h / 2;
    // The cubby's things and its glyphs, each gathered here and drawn as one mesh.
    const things = [];
    const faces = [];
    const feet = [];
    const shelfY = ry - R.h - SINK;
    const put = (shape, w, h, d, x, y, z) => {
      const at = new THREE.Matrix4().makeScale(w, h, d).setPosition(x, y, z);
      for (const { geo, m } of shapes[shape] ?? []) things.push({ geo, m: at.clone().multiply(m) });
    };
    const plate = (w, h, d, x, y, z) => put('plate', w, h, d, x, y, z);      // about its middle
    const glyphPlane = (s, x, y, z) => faces.push({ geo: new THREE.PlaneGeometry(s, s).translate(x, y, z) });
    if (L.kind === 'crates') {
      // Crates on the shelf, the stack centred in the cubby's depth; each with its glyph on its face.
      const zc = SHELF_D * 0.45;
      for (const t of L.tiles) {
        const y = Y(t) - SINK;
        put('crate', t.w, t.h, t.w, X(t), y - t.h / 2, zc);
        plate(t.w * 0.8, t.h * 0.8, 0.012, X(t), y, zc + t.w / 2);
        glyphPlane(t.w * 0.72, X(t), y, zc + t.w / 2 + 0.008);
        if (t.y + t.h > R.h - 0.01) feet.push([X(t), zc, t.w, t.w]);
      }
    } else if (L.kind === 'machines') {
      // Monitors standing on the shelf: a foot, a neck, a bezel and a screen showing a few lines
      // of a terminal in fire (one face shared by the five), set clear of the bezel's front.
      const zc = SHELF_D * 0.5;
      const screenMat = new THREE.MeshBasicMaterial({ map: screenTex(), transparent: true, depthWrite: false, toneMapped: false, fog: false });
      glows.push(screenMat);
      for (const t of L.tiles) {
        const s = t.w;
        const by = shelfY + s * 0.445;
        const bez = { w: s, h: s * 0.88 };
        put('monitor', s, s, s, X(t), shelfY, zc);
        feet.push([X(t), zc, s * 0.48, s * 0.48, true]);
        const screen = new THREE.Mesh(new THREE.PlaneGeometry(bez.w * 0.88, bez.h * 0.82), screenMat);
        screen.position.set(X(t), by + bez.h / 2, zc + s * 0.030 + 0.004);
        screen.renderOrder = 2;
        marks.add(screen);
      }
    } else if (L.kind === 'count') {
      // Tiles set on the board, each with its glyph (a dashed cell for the open "+", on the face).
      for (const t of L.tiles) {
        if (t.more) continue;
        plate(t.w, t.h, PROUD, X(t), Y(t), PROUD / 2);
        glyphPlane(t.w * 0.86, X(t), Y(t), PROUD + 0.002);
      }
    } else if (L.kind === 'span') {
      // Year blocks: lit fire, set on the board in a row.
      for (const t of L.tiles) rig.box(marks, t.w, t.h, 0.04, lit, X(t), ry - t.y - t.h, 0.02);
    } else if (L.kind === 'field') {
      // The pairs: blocks of a hundred on dark plates; the marks themselves are drawn on the marks'
      // face (marksFace), filtered like any face, so the fine matrix never shimmers.
      for (const t of L.tiles) plate(t.w + 0.012, t.h + 0.012, 0.012, X(t), Y(t), 0.006);
    } else if (L.kind === 'release') {
      // The release flag planted on the shelf at the line's node: a foot, a pole, a lit flag.
      const zc = SHELF_D * 0.4;
      const x = rx + L.line.node;
      put('pole', 1, (L.pole + SINK) / 0.41, 1, x, shelfY, zc);
      feet.push([x, zc, 0.12, 0.12, true]);
      const fw = 0.38;
      const fh = 0.22;
      const shape = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(fw, 0), new THREE.Vector2(fw - 0.05, -fh / 2), new THREE.Vector2(fw, -fh), new THREE.Vector2(0, -fh)]);
      const flag = new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: 0.012, bevelEnabled: false }), lit);
      flag.position.set(x + 0.007, shelfY + SINK + L.pole - 0.01, zc - 0.006);
      marks.add(flag);
    }
    if (feet.length) contact(ctx, marks, feet, { y: shelfY + 0.0015, out: 0.035 });
    if (things.length) marks.add(new THREE.Mesh(merged(THREE, things), skin));
    if (faces.length) {
      const mat = new THREE.MeshBasicMaterial({ map: glyphOf(L.kind === 'crates' ? 'package' : p.glyph), transparent: true, depthWrite: false, toneMapped: false, fog: false });
      glows.push(mat);
      const mesh = new THREE.Mesh(merged(THREE, faces), mat);
      mesh.renderOrder = 2;
      marks.add(mesh);
    }
    const face = rig.sign(marks, R.w, R.h, marksFace(ctx, p, L, PPM.board), { ppm: PPM.board, glow: true, x: rx + R.w / 2, y: ry - R.h / 2, z: L.kind === 'field' ? 0.0135 : 0.003 });
    face.renderOrder = 2;
    if (day) face.material.fog = false;
    glows.push(face.material);
    return { board, lip, marks, lit, glows, ring, ringMat, now: 0 };
  });

  // A pointed row: its things come forward, its board and its fire brighten, its lip lights, and
  // the other five step back. k runs from -1 (aside) through 0 (rest) to 1 (lit); nothing pointed
  // eases every cubby back to rest.
  const by = (s, k) => (k >= 0 ? s.rest + (s.lit - s.rest) * k : s.rest + (s.aside - s.rest) * -k);
  const show = (c, k) => {
    c.marks.position.z = BOARD_Z + LIFT * Math.max(0, k);
    c.board.material.emissiveIntensity = by(BOARD_LIGHT, k);
    c.lit.color.copy(fire).multiplyScalar(by(MARK_LIGHT, k));
    for (const mat of c.glows) {
      mat.color.setScalar(by(MARK_LIGHT, k));
      mat.opacity = by(MARK_ALPHA, k);
    }
    c.lip.material.color.copy(fire).multiplyScalar(by(LIP, k));
    c.ring.visible = k > 0.01;
    c.ringMat.color.copy(fire).multiplyScalar(RING * Math.max(0, k));
    c.now = k;
  };
  let at = -1;
  let stop = null;
  const update = (state, instant = false) => {
    const next = rowOf(state, rows.length);
    if (next === at) return;
    at = next;
    const from = cubbies.map((c) => c.now);
    const to = cubbies.map((c, i) => (next < 0 ? 0 : i === next ? 1 : -1));
    stop?.();
    const step = (t) => cubbies.forEach((c, i) => show(c, from[i] + (to[i] - from[i]) * t));
    stop = instant ? (step(1), null) : ease(ctx, EASE_MS, step);
  };
  cubbies.forEach((c) => show(c, 0));
  g.userData.update = (state) => update(state);
  update(ctx.state, true);

  // The headline on the back wall over the cabinet, and the section's mono label above it. Flat
  // signs, no frame. Hidden while the document camera is on this station, where the page beside
  // the frame carries the same words; the engine toggles them, so walk mode still reads them.
  const head = content.skills.headline;
  const docHidden = new THREE.Group();
  docHidden.userData.docHide = true;
  g.add(docHidden);
  rig.sign(docHidden, 4.4, 0.46, (c, w, h) => {
    rig.pivotLine(c, head, w / 2, h * 0.76, { px: Math.round(h * 0.72), align: 'center', ink: ui.ink, pivot: ui.accent });
  }, { ppm: PPM.wall, glow: true, y: 3.74, z: BACK + 0.012 });
  rig.sign(docHidden, 4.4, 0.1, (c, w, h) => {
    rig.text(c, '// ' + content.skills.label, w / 2, h * 0.72, { font: rig.font('mono', Math.round(h * 0.6), { weight: 500 }), color: ui.inkMute, align: 'center', track: (h * 0.05).toFixed(1) + 'px' });
  }, { ppm: PPM.wall, glow: true, y: 4.06, z: BACK + 0.012 });

  // A low breathing aura over the cabinet's cap (still here): violet round it.
  rig.glow(g, role.violet, 4.6, 0, 3.7, BACK + 0.2, day ? 0.04 : 0.1);
  return g;
}
