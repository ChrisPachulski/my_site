// Station about: About, "the study", in the W bay (izzet sapphire, violet at its base).
// A monolithic lectern carries one large open grimoire: the left page is the About h2 with
// "done right" as the italic violet pivot, the right page is the six-row fact list with mono keys.
// Three small dachshund figurines stand on a ledge on the back wall, the bay's one playful object.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates, cams (at least walk and
// close), notes { see, input, modelled, content, fallback }. ctx = { THREE, rig, palette, mode,
// content, state, tween, landings, anchor, asset, texture, shell }. The group carries
// userData.update(state): state is { fact } (a fact row index, or null), or the bridge's whole
// snapshot with this station's under state.about. Optional: hero (replaces this station's
// default hero lights in lights.js HERO). Bay frame: origin at the centre of the mouth on the
// floor, the bay runs back to z = -3.5, 5 wide, 4.2 high; the visitor stands at +z.

export const id = 'about';

const LECTERN_Z = -1.55;              // the book's centre line over the floor
const DESK_Y = 1.38;                  // the book's centre height: read at eye height 1.7 without looking down
const TILT = (60 * Math.PI) / 180;    // the open book stands 60 degrees from horizontal, facing the mouth
const PAGE_W = 0.6;                   // one page, metres
const PAGE_D = 0.86;
const SHELF_Y = 2.2;                  // top of the dachshunds' ledge, clear above the standing book
const BACK = -3.5;                    // the bay's back wall
// How far the close camera, the pages' closest, is from their middle (its fov is cams.close.fov):
// the pages are drawn at rig.resFor that distance, no denser. Their nearest edge is 1.16 m away.
const PAGE_NEAR = 1.42;
// The pages' type is set smaller, down to FIT_MIN of its size, when the content runs longer than
// a page holds; past that it would run off the page, and npm run build fails on it first
// (scripts/check-world-content.mjs).
export const FIT_MIN = 0.8;
// The fact rows' layout on the right page in page units (a hundredth of the page's width), shared
// with the build's content check (src/world/content.js) so the two cannot drift: the side margin
// and the key column; the value's mono type and its advance (JetBrains Mono, 0.6 em); the key's
// type, its tracking (em) and the gap it keeps from the value; a row's head and foot and a line's
// height at full size; where the first row starts and where the last must end, 8 units above the
// page's foot.
export const FACT_PAGE = {
  pad: 9, keyW: 22, type: 3.5, advance: 0.6, keyType: 2.7, keyTrack: 0.08, keyGap: 2,
  head: 4.6, foot: 3.6, line: 5.1, top: 13, bottom: (100 * (PAGE_D - 0.004)) / (PAGE_W - 0.004) - 8,
};
// The dachshunds on the ledge as many as the About copy names, by count: x along the ledge and
// the turn of each. The ledge holds four; more fails npm run build.
const DOGS = {
  one: [[0, 0.3]],
  two: [[-0.32, 0.3], [0.32, Math.PI - 0.35]],
  three: [[-0.62, 0.3], [0.0, Math.PI - 0.35], [0.6, 0.15]],
  four: [[-0.93, 0.3], [-0.31, Math.PI - 0.35], [0.31, 0.15], [0.93, Math.PI - 0.2]],
};
export const DOG_WORDS = Object.keys(DOGS);
const EASE_MS = 260;                  // a fact row's lift, inside the spec's 180 to 320 ms

// The desk's normal (toward the walker) and a point on its back face at a given z, in the bay frame.
const N = [0, Math.cos(TILT), Math.sin(TILT)];
const backY = (z) => DESK_Y + (-0.05 - N[2] * (z - LECTERN_Z)) / N[1];

export const cams = {
  walk: { pos: [0, 1.7, 2.8], look: [0, 1.45, -1.8], fov: 42 },
  close: { pos: [0, 1.72, -0.2], look: [0, DESK_Y, LECTERN_Z], fov: 44 },
  doc: { pos: [-0.2, 1.7, 3.0], look: [2.8, 2.45, -3.4], fov: 42, side: 'left' },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// the open book on the lectern's desk, and the three dachshunds on the ledge behind it. Two boxes in
// this station's frame, round the props themselves: a box round the whole bay (floor to ledge, mouth
// to back wall) fitted the bay, so on a wide screen the book was a fifth of the room's side and its
// type 7 px at 2560. The column under the desk and the floor seal fall below the frame.
export const subject = [
  { min: [-0.72, 0.88, -1.85], max: [0.72, 1.82, -1.24] },
  { min: [-0.8, 2.2, -3.45], max: [0.8, 2.44, -3.25] },                 // to the dogs' ears, so the frame's top never cuts them
];

export const notes = {
  see: 'An open grimoire standing up on a dark monolithic lectern in the sapphire-lit west bay, tilted 60 degrees toward the walker: the About headline on the left page, the six facts on the right, three dachshund figurines on the ledge behind.',
  input: 'The pages read at eye height as the visitor walks past the bay; walking up frames them whole; a click or F opens the About panel with the full copy. Pointing at a fact row lifts it, as the row slides on the site.',
  modelled: 'The lectern (plinth, a column cut to the desk\'s slope, the steep desk with a book ledge at its foot), the grimoire (two boards, two page blocks with a gentle page curl, the spine), the back-wall ledge and three dachshund figurines; the two pages are canvas textures from AboutSkills.jsx.',
  content: 'AboutSkills.jsx About: the h2 "Data done right feels like the lights finally coming on." with "done right" as the pivot, the first paragraph, the six fact rows (role, current, experience, previously, education, location), and the three dachshunds the copy names.',
  fallback: 'The About section stays exactly as the site has it; the still frame shows the open book in the sapphire bay.',
};

// The station's own light: a sapphire key over the reader's shoulder onto the pages, a low violet
// wash at the lectern's foot (the base the Izzet pair stands on), a small sapphire fill on the
// ledge, and the sapphire spill across the mouth that flanks the card from the door.
export const hero = [
  { kind: 'spot', role: 'sapphire', pos: [0, 3.6, 0.9], target: [0, DESK_Y, LECTERN_Z], intensity: 26, angle: 0.62, penumbra: 1.0, distance: 12 },
  { kind: 'point', role: 'violet', pos: [0, 0.22, LECTERN_Z - 0.75], intensity: 0.8, distance: 2.5 },
  { kind: 'point', role: 'sapphire', pos: [0, 2.95, BACK + 0.7], intensity: 0.9, distance: 2.4 },
  { kind: 'point', role: 'sapphire', pos: [0, 2.9, 0.4], intensity: 9, distance: 7 },
];

// ---- type helpers (canvas) ----

// A headline in the Italic Pivot form, wrapped to maxW: serif, the pivot italic in its own colour,
// never broken across lines. Returns the y of the last baseline.
function pivotWrap(g, rig, h, x, y, maxW, px, lh, ink, pivot) {
  const words = [];
  const push = (s, it) => s.split(' ').filter(Boolean).forEach((w) => words.push([w, it]));
  push(h.before, false);
  words.push([h.pivot, true]);
  push(h.after, false);
  const width = ([w, it]) => { g.font = rig.font('serif', px, { italic: it }); return g.measureText(w).width; };
  g.font = rig.font('serif', px);
  const space = g.measureText(' ').width;
  const lines = [[]];
  let used = 0;
  for (const word of words) {
    const w = width(word);
    const line = lines[lines.length - 1];
    if (line.length && used + space + w > maxW) { lines.push([word]); used = w; } else { line.push(word); used += (line.length > 1 ? space : 0) + w; }
  }
  lines.forEach((line, i) => {
    let at = x;
    for (const word of line) {
      rig.text(g, word[0], at, y + i * lh, { font: rig.font('serif', px, { italic: word[1] }), color: word[1] ? pivot : ink });
      at += width(word) + space;
    }
  });
  return y + (lines.length - 1) * lh;
}

// The Izzet seal: a 1 px rectangle and four corner brackets, as the site draws round its cards.
function seal(g, x, y, w, h, css, line, arm) {
  g.strokeStyle = css;
  g.lineWidth = line;
  g.strokeRect(x, y, w, h);
  g.lineWidth = line * 3;
  const c = [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]];
  for (const [cx, cy, sx, sy] of c) {
    g.beginPath();
    g.moveTo(cx + sx * arm, cy - sy * line * 4);
    g.lineTo(cx - sx * line * 4, cy - sy * line * 4);
    g.lineTo(cx - sx * line * 4, cy + sy * arm);
    g.stroke();
  }
}

// ---- the pages ----

// The left page's type, in page pixels (u = w / 100): the scale that fits the headline and the
// first paragraph on the page, its type unit v and the headline's last baseline. Shared by the page
// and the headline slip so the slip at rest sits exactly where the page would have drawn it.
function leftLayout(ctx, w, h) {
  const { rig, palette, content } = ctx;
  const ui = palette.ui;
  const u = w / 100;
  const pad = 11 * u;
  const paras = content.about.paragraphs.slice(0, 1);
  // Where the text ends with its type at s of full size, set on a scratch canvas.
  const scratch = document.createElement('canvas').getContext('2d');
  const end = (s) => {
    const last = pivotWrap(scratch, rig, content.about.headline, pad, 25 * u, w - 2 * pad, 13 * u * s, 13 * u * s, ui.ink, ui.accent);
    scratch.font = rig.font('sans', 3.55 * u * s);
    return last + 16 * u * s + paras.reduce((n, p) => n + rig.wrap(scratch, p, w - 2 * pad).length * 5.5 * u * s + 3.5 * u * s, 0);
  };
  let s = 1;
  while (s > FIT_MIN && end(s) > h - 8 * u) s = Math.max(FIT_MIN, s - 0.025);
  const v = u * s;                                                     // the page's type unit
  const last = pivotWrap(scratch, rig, content.about.headline, pad, 25 * u, w - 2 * pad, 13 * v, 13 * v, ui.ink, ui.accent);
  return { u, v, pad, paras, last, w, end: end(s) };
}

// The left page with the headline hidden (document mode, where the page beside the frame carries
// it): the first paragraph takes the page from the top, under a short sapphire rule level with the
// right page's first rule, set as large as the page holds up to DOC_MAX times its size beside the
// headline. Without this the paragraph stayed at the foot and the top half of the page was blank.
const DOC_MAX = 1.6;
function docLayout(ctx, w, h) {
  const { rig, content } = ctx;
  const u = w / 100;
  const pad = 11 * u;
  const rule = FACT_PAGE.top * u;
  const paras = content.about.paragraphs.slice(0, 1);
  const scratch = document.createElement('canvas').getContext('2d');
  const end = (s) => {
    scratch.font = rig.font('sans', 3.55 * u * s);
    return rule + 9 * u * s + paras.reduce((n, p) => n + rig.wrap(scratch, p, w - 2 * pad).length * 5.5 * u * s + 3.5 * u * s, 0);
  };
  let s = DOC_MAX;
  while (s > FIT_MIN && end(s) > h - 8 * u) s = Math.max(FIT_MIN, s - 0.025);
  return { u, v: u * s, pad, paras, rule, end: end(s) };
}

// The page's ground and seal, and a run of paragraphs from the first baseline y at type unit v.
function pageGround(ctx, g, w, h) {
  const { rig, palette } = ctx;
  const u = w / 100;
  g.fillStyle = pageColour(ctx);
  g.fillRect(0, 0, w, h);
  seal(g, 4 * u, 4 * u, w - 8 * u, h - 8 * u, rig.alpha(palette.role.sapphire, 0.55), 0.18 * u, 5 * u);
}
function paragraphs(ctx, g, paras, pad, y, v, w) {
  const { rig, palette } = ctx;
  g.font = rig.font('sans', 3.55 * v);
  for (const para of paras) {
    for (const line of rig.wrap(g, para, w - 2 * pad)) {
      rig.text(g, line, pad, y, { font: rig.font('sans', 3.55 * v), color: palette.ui.inkDim });
      y += 5.5 * v;
    }
    y += 3.5 * v;
  }
}

// The left page as walk mode reads it: the headline, the rule under it and the paragraph. It is a
// slip over the page (x0, y0: its top left in page pixels, lw: the page's width), hidden while the
// page beside the room carries the same headline (docHide), which uncovers docPage under it.
function walkSlip(ctx, lay, x0, y0, lw, lh) {
  const { rig, palette, content } = ctx;
  const ui = palette.ui;
  return (g) => {
    g.save();
    g.translate(-x0, -y0);
    pageGround(ctx, g, lw, lh);
    pivotWrap(g, rig, content.about.headline, lay.pad, 25 * lay.u, lay.w - 2 * lay.pad, 13 * lay.v, 13 * lay.v, ui.ink, ui.accent);
    g.fillStyle = rig.alpha(palette.role.sapphire, 0.7);
    g.fillRect(lay.pad, lay.last + 7 * lay.v, 14 * lay.u, 0.35 * lay.u);
    paragraphs(ctx, g, lay.paras, lay.pad, lay.last + 16 * lay.v, lay.v, lw);
    g.restore();
  };
}

// The left page itself, as document mode shows it (docLayout); walk mode's slip lies over it.
function leftPage(ctx) {
  const { rig, palette } = ctx;
  return (g, w, h) => {
    const d = docLayout(ctx, w, h);
    pageGround(ctx, g, w, h);
    g.fillStyle = rig.alpha(palette.role.sapphire, 0.7);
    g.fillRect(d.pad, d.rule, 14 * d.u, 0.35 * d.u);
    paragraphs(ctx, g, d.paras, d.pad, d.rule + 9 * d.v, d.v, w);
  };
}

// The fact list's layout on the right page, in page pixels (u = w / 100): each row's key, its value
// wrapped to the value column, the rule above it and the row's height. Shared by the page and the
// row slips so a slip at rest sits exactly where the page would have drawn its row.
function factRows(ctx, w) {
  const { rig, content } = ctx;
  const F = FACT_PAGE;
  const u = w / 100;
  const pad = F.pad * u;
  const keyW = F.keyW * u;
  const g = document.createElement('canvas').getContext('2d');
  const lay = (s) => {
    const v = u * s;                                   // the rows' type unit, s of full size
    g.font = rig.font('mono', F.type * v);
    let y = F.top * u;
    return content.about.facts.map((f) => {
      const lines = rig.wrap(g, f.v, w - 2 * pad - keyW);
      const rowH = (F.head + lines.length * F.line + F.foot) * v;
      const row = { k: f.k, lines, top: y, h: rowH, pad, keyW, u: v };
      y += rowH;
      return row;
    });
  };
  const end = (rows) => (rows.length ? rows[rows.length - 1].top + rows[rows.length - 1].h : 0);
  let s = 1;
  let rows = lay(s);
  while (s > FIT_MIN && end(rows) > F.bottom * u) rows = lay((s = Math.max(FIT_MIN, s - 0.025)));
  return rows;
}

// The right page itself: ground, seal and the hairline rules; the rows are slips laid over it.
function rightPage(ctx) {
  const { rig, palette } = ctx;
  const ui = palette.ui;
  return (g, w, h) => {
    const u = w / 100;
    g.fillStyle = pageColour(ctx);
    g.fillRect(0, 0, w, h);
    seal(g, 4 * u, 4 * u, w - 8 * u, h - 8 * u, rig.alpha(palette.role.sapphire, 0.55), 0.18 * u, 5 * u);
    const pad = 9 * u;
    const rule = (y) => { g.fillStyle = ui.lineBright; g.fillRect(pad, y, w - 2 * pad, 0.22 * u); };
    const rows = factRows(ctx, w);
    if (rows.length) rule(rows[0].top);
    for (const r of rows) rule(r.top + r.h);
  };
}

// One fact row as a slip of page between its rules: the key in mono caps, the value beside it.
// x0 and y0 are the slip's top left on the page, in page pixels.
function factSlip(ctx, r, x0, y0) {
  const { rig, palette } = ctx;
  const ui = palette.ui;
  const u = r.u;
  return (g, w, h) => {
    g.fillStyle = pageColour(ctx);
    g.fillRect(0, 0, w, h);
    const base = r.top + 8.3 * u - y0;
    rig.text(g, r.k.toUpperCase(), r.pad - x0, base, { font: rig.font('mono', FACT_PAGE.keyType * u, { weight: 500 }), color: ui.inkMute, track: (FACT_PAGE.keyTrack * FACT_PAGE.keyType * u).toFixed(1) + 'px' });
    r.lines.forEach((line, i) => rig.text(g, line, r.pad + r.keyW - x0, base + i * FACT_PAGE.line * u, { font: rig.font('mono', FACT_PAGE.type * u), color: ui.ink }));
  };
}

const pageColour = (ctx) => (ctx.mode === 'day' ? ctx.palette.ui.bg : ctx.palette.ui.bgCard);

// ---- figures ----

// A dachshund figurine about 0.3 m long, facing +x, standing on its own thin base.
function dachshund(THREE, rig, mat, baseMat) {
  const d = new THREE.Group();
  const add = (geo, m, x, y, z, rx = 0, ry = 0, rz = 0, s = [1, 1, 1]) => {
    const mesh = new THREE.Mesh(geo, m);
    mesh.position.set(x, y, z);
    mesh.rotation.set(rx, ry, rz);
    mesh.scale.set(...s);
    d.add(mesh);
    return mesh;
  };
  add(new THREE.BoxGeometry(0.3, 0.012, 0.1), baseMat, 0, 0.006, 0);                                         // base
  add(new THREE.CapsuleGeometry(0.036, 0.16, 6, 18), mat, 0, 0.085, 0, 0, 0, Math.PI / 2);                   // body
  for (const [x, z] of [[0.075, 0.02], [0.075, -0.02], [-0.075, 0.02], [-0.075, -0.02]]) {
    add(new THREE.CylinderGeometry(0.011, 0.012, 0.052, 10), mat, x, 0.038, z);                              // legs
  }
  add(new THREE.CylinderGeometry(0.02, 0.026, 0.06, 14), mat, 0.112, 0.118, 0, 0, 0, -0.75);                 // neck
  add(new THREE.SphereGeometry(0.03, 18, 14), mat, 0.134, 0.15, 0, 0, 0, 0, [1.15, 0.95, 0.9]);              // head
  add(new THREE.CylinderGeometry(0.011, 0.019, 0.055, 12), mat, 0.18, 0.141, 0, 0, 0, -Math.PI / 2 - 0.12);  // muzzle
  for (const z of [0.026, -0.026]) {
    add(new THREE.SphereGeometry(0.02, 12, 10), mat, 0.122, 0.132, z, 0, 0, 0.25, [0.6, 1.35, 0.32]);        // ears
  }
  add(new THREE.CylinderGeometry(0.004, 0.009, 0.075, 8), mat, -0.122, 0.112, 0, 0, 0, 0.95);                // tail
  return d;
}

// The fact row the state points at, or -1. Anything that is not a row index is none.
function factOf(state, n) {
  const own = state && typeof state[id] === 'object' && state[id] !== null ? state[id] : state;
  const v = own?.fact;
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

export function build(ctx) {
  const { THREE, rig, palette, mode } = ctx;
  const day = mode === 'day';
  const role = palette.role;
  const g = new THREE.Group();

  const halo = { color: role.violet, strength: palette.light.halo * 1.2, height: 0.4 };
  const basalt = rig.stone(palette.stone.seam, { rough: 0.7, halo });
  const basaltTop = rig.stone(palette.stone.seam, { rough: 0.62 });
  const hair = rig.lit(day ? palette.light.hairColor : role.violet, day ? 1 : 0.55);

  // The lectern: a plinth, a column whose top is cut to the desk's slope, and the steep desk with
  // a ledge at its foot that the book rests on, all sharp edged.
  const desk = new THREE.Group();
  desk.position.set(0, DESK_Y, LECTERN_Z);
  desk.rotation.x = TILT;
  g.add(desk);
  const foot = LECTERN_Z + 0.12;                                       // the column's front and back faces
  const heel = LECTERN_Z - 0.24;
  rig.box(g, 1.05, 0.08, 0.72, basalt, 0, 0, LECTERN_Z - 0.06);
  const prof = [[foot, 0.08], [foot, backY(foot)], [heel, backY(heel)], [heel, 0.08]];
  const shape = new THREE.Shape();
  prof.forEach(([z, y], i) => (i ? shape.lineTo(-z, y) : shape.moveTo(-z, y)));
  const colGeo = new THREE.ExtrudeGeometry(shape, { depth: 0.5, bevelEnabled: false });
  colGeo.rotateY(Math.PI / 2);
  colGeo.translate(-0.25, 0, 0);
  g.add(new THREE.Mesh(colGeo, basalt));
  rig.bar(g, [-0.525, 0.081, LECTERN_Z + 0.301], [0.525, 0.081, LECTERN_Z + 0.301], 0.006, hair);  // where plinth meets floor light
  rig.box(desk, 1.42, 0.05, 1.0, basaltTop, 0, -0.05, 0);
  rig.box(desk, 1.42, 0.11, 0.05, basaltTop, 0, -0.05, 0.5);                                         // the ledge the book stands on
  rig.bar(desk, [-0.71, -0.052, 0.526], [0.71, -0.052, 0.526], 0.006, hair);                         // hairline under the ledge

  // The grimoire: two boards, two page blocks rising a little from the spine, the pages as signs.
  const cover = rig.stone(day ? palette.ui.inkDim : palette.ui.bgElev, { rough: 0.55 });
  const block = rig.stone(day ? palette.ui.bgElev : palette.stone.trim, { rough: 0.95 });
  const sideOf = (s) => {
    const half = new THREE.Group();
    half.rotation.z = s * 0.06;  // outer edge a little higher: the page curl, flattened
    desk.add(half);
    rig.box(half, PAGE_W + 0.03, 0.016, PAGE_D + 0.05, cover, s * (PAGE_W / 2 + 0.012), 0, 0);
    rig.box(half, PAGE_W, 0.03, PAGE_D, block, s * (PAGE_W / 2 + 0.008), 0.016, 0);
    return half;
  };
  const L = sideOf(-1);
  const R = sideOf(1);
  const PPM = rig.resFor(PAGE_NEAR, { fov: cams.close.fov });           // the pages' canvas pixels a metre
  const glowPage = day ? 0.25 : 0.85;                                            // the pages' self light
  // The left page lies in its own frame too (x across, y up, z out of it), for its headline slip.
  const lleaf = new THREE.Group();
  lleaf.position.set(-(PAGE_W / 2 + 0.008), 0.0465, 0);
  lleaf.rotation.x = -Math.PI / 2;
  L.add(lleaf);
  rig.sign(lleaf, PAGE_W - 0.004, PAGE_D - 0.004, leftPage(ctx), { ppm: PPM, emissive: glowPage });
  {
    // Walk mode's page (headline, rule, paragraph) as a slip over the text block of both layouts,
    // hidden while the document camera is on this station, where the page beside the frame carries
    // the headline; the engine toggles it, so walk mode still reads it.
    const lw = Math.max(2, Math.round((PAGE_W - 0.004) * PPM));                  // the page canvas, as rig.sign sizes it
    const lh = Math.max(2, Math.round((PAGE_D - 0.004) * PPM));
    const lay = leftLayout(ctx, lw, lh);
    const doc = docLayout(ctx, lw, lh);
    const lm = (PAGE_W - 0.004) / lw;                                             // metres a page pixel
    const x0 = Math.round(lay.pad - lay.u);
    const x1 = Math.round(lw - lay.pad + lay.u);
    const y0 = Math.round(Math.min(25 * lay.u - 13 * lay.v, doc.rule - lay.u));
    const y1 = Math.round(Math.min(lh - 6 * lay.u, Math.max(doc.end, lay.end) + lay.u));
    const docHidden = new THREE.Group();
    docHidden.userData.docHide = true;
    lleaf.add(docHidden);
    rig.sign(docHidden, (x1 - x0) * lm, (y1 - y0) * lm, walkSlip(ctx, lay, x0, y0, lw, lh), {
      ppm: PPM, x: ((x0 + x1) / 2 / lw - 0.5) * (PAGE_W - 0.004), y: (0.5 - (y0 + y1) / 2 / lh) * (PAGE_D - 0.004), z: 0.0006, emissive: glowPage,
    });
  }
  // The right page lies in its own frame (x across the page, y up it, z out of it) so its fact
  // rows can sit on it as slips, each able to lift and slide as the row does on the site.
  const leaf = new THREE.Group();
  leaf.position.set(PAGE_W / 2 + 0.008, 0.0465, 0);
  leaf.rotation.x = -Math.PI / 2;
  R.add(leaf);
  const pw = PAGE_W - 0.004;
  const pd = PAGE_D - 0.004;
  const pxW = Math.max(2, Math.round(pw * PPM));                                 // the page canvas, as rig.sign sizes it
  const pxH = Math.max(2, Math.round(pd * PPM));
  const m = pw / pxW;                                                            // metres a page pixel
  rig.sign(leaf, pw, pd, rightPage(ctx), { ppm: PPM, emissive: glowPage });
  const dashMat = rig.lit(role.sapphire, day ? 1 : 1.2);
  const LIFT = { z: 0.006, slide: 2.6, glow: day ? 0.42 : 1.45, rest: 0.0006 };  // a lifted row: off the page (m), along it (u), its self light
  const slips = factRows(ctx, pxW).map((r) => {
    const x0 = r.pad - 0.4 * r.u;
    const x1 = pxW - r.pad + 0.4 * r.u;
    const y0 = r.top + 0.6 * r.u;                                                // clear of the rule above and the one below
    const y1 = r.top + r.h - 0.4 * r.u;
    const cx = ((x0 + x1) / 2 / pxW - 0.5) * pw;
    const cy = (0.5 - (y0 + y1) / 2 / pxH) * pd;
    const slip = rig.sign(leaf, (x1 - x0) * m, (y1 - y0) * m, factSlip(ctx, r, x0, y0), { ppm: PPM, x: cx, y: cy, z: LIFT.rest, emissive: glowPage });
    // The site's dash: a short sapphire rule at the row's left that draws out as the row slides.
    const dash = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0.5, 0, 0), dashMat);
    dash.position.set((r.pad / pxW - 0.5) * pw, (0.5 - (r.top + 6.9 * r.u) / pxH) * pd, LIFT.rest + 0.0002);
    dash.scale.set(1e-4, 0.3 * r.u * m, 1);
    dash.visible = false;
    leaf.add(dash);
    return { slip, dash, x: cx, dashW: 1.6 * r.u * m, slide: LIFT.slide * r.u * m, now: 0 };
  });
  const show = (s, k) => {
    s.slip.position.x = s.x + s.slide * k;
    s.slip.position.z = LIFT.rest + (LIFT.z - LIFT.rest) * k;
    s.slip.material.emissiveIntensity = glowPage + (LIFT.glow - glowPage) * k;
    s.dash.visible = k > 0.001;
    s.dash.scale.x = Math.max(1e-4, s.dashW * k);
    s.dash.position.z = s.slip.position.z + 0.0002;
    s.now = k;
  };
  let at = -1;
  let stop = null;
  const update = (state, instant = false) => {
    const next = factOf(state, slips.length);
    if (next === at) return;
    at = next;
    const from = slips.map((s) => s.now);
    const to = slips.map((s, i) => (i === next ? 1 : 0));
    stop?.();
    const step = (t) => slips.forEach((s, i) => show(s, from[i] + (to[i] - from[i]) * t));
    stop = instant ? (step(1), null) : ease(ctx, EASE_MS, step);
  };
  g.userData.update = (state) => update(state);
  update(ctx.state, true);
  const spine = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, PAGE_D + 0.05, 16, 1, false, Math.PI / 2, Math.PI), cover);
  spine.rotation.x = Math.PI / 2;
  spine.position.set(0, 0.004, 0);
  desk.add(spine);

  // The ledge on the back wall and the dachshunds, as many as the About copy names.
  rig.box(g, 2.6, 0.06, 0.3, basaltTop, 0, SHELF_Y - 0.06, BACK + 0.15);
  rig.bar(g, [-1.3, SHELF_Y - 0.062, BACK + 0.301], [1.3, SHELF_Y - 0.062, BACK + 0.301], 0.005, rig.lit(day ? palette.light.hairColor : role.violet, day ? 1 : 0.3));
  const ceramic = rig.stone(day ? palette.ui.inkDim : palette.stone.trim, { rough: 0.5 });
  const base = rig.stone(palette.stone.seam, { rough: 0.6 });
  for (const [x, yaw] of DOGS[String(ctx.content.about.dachshunds).toLowerCase()] ?? []) {
    const dog = dachshund(THREE, rig, ceramic, base);
    dog.position.set(x, SHELF_Y, BACK + 0.15);
    dog.rotation.y = yaw;
    dog.scale.setScalar(1.05);
    g.add(dog);
  }

  // The Izzet seal inlaid in the bay floor round the lectern: a sapphire hairline and corner arms.
  const inlay = rig.lit(role.sapphire, day ? 0.9 : 0.6);
  const sx = 1.05;
  const sz = 0.95;
  const y = 0.003;
  const z0 = LECTERN_Z;
  rig.bar(g, [-sx, y, z0 - sz], [sx, y, z0 - sz], 0.006, inlay);
  rig.bar(g, [-sx, y, z0 + sz], [sx, y, z0 + sz], 0.006, inlay);
  rig.bar(g, [-sx, y, z0 - sz], [-sx, y, z0 + sz], 0.006, inlay);
  rig.bar(g, [sx, y, z0 - sz], [sx, y, z0 + sz], 0.006, inlay);
  for (const [cx, cz, ax, az] of [[-sx, z0 - sz, 1, 1], [sx, z0 - sz, -1, 1], [-sx, z0 + sz, 1, -1], [sx, z0 + sz, -1, -1]]) {
    rig.bar(g, [cx + ax * 0.06, y, cz + az * 0.06], [cx + ax * 0.26, y, cz + az * 0.06], 0.014, inlay);
    rig.bar(g, [cx + ax * 0.06, y, cz + az * 0.06], [cx + ax * 0.06, y, cz + az * 0.26], 0.014, inlay);
  }

  // The breathing aura behind the lectern (still here): sapphire at the heart, a violet outer band.
  rig.glow(g, role.violet, 4.2, 0, 1.3, BACK + 0.25, day ? 0.06 : 0.16);
  rig.glow(g, role.sapphire, 2.4, 0, 1.45, BACK + 0.3, day ? 0.05 : 0.18);
  return g;
}
