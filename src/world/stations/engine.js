// Station engine: MTGBAN, "the spread", in the NE bay (cryo blue, the data layer).
// The page beside this station carries MTGBAN's pipeline, its three numbers and the story; the
// room shows what the engine was for instead: the one worked example of arbitrage from the
// owner's own post (src/content/blog/Arbitrage-in-Magic-The-Gathering-Primer.md), "a card might
// be listed for $20 on TCGplayer yet sell for €30 (approximately $36) on MKM", as a steel balance.
// One price card stands in each pan: the buy side light and high on the left, the sell side heavy
// and low on the right, the needle over the column leaning toward it. A stone dais under it carries
// the post's own definition of arbitrage, cut into its front.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates, cams (at least walk and
// close), notes { see, input, modelled, content, fallback }. ctx = { THREE, rig, palette, mode,
// content, state, tween, landings, anchor, asset, texture, shell }. The group carries
// userData.update(state): the step of the page's pipeline the visitor points at weighs the beam
// (see weigh() below); nothing moves it by itself. Optional:
// hero (replaces this station's default hero lights in lights.js HERO). Bay frame: origin at the
// centre of the mouth on the floor, the bay runs back to z = -3.5, 5 wide, 4.2 high; the visitor
// stands at +z.

export const id = 'engine';

// What the room prints, word for word from the primer (2021). Nothing here comes from FEATURE in
// src/content/site.js: those words are on the page beside the room.
const SPREAD = {
  buy: { side: 'Buy', price: '$20', market: 'TCGplayer', where: 'United States' },
  sell: { side: 'Sell', price: '€30', about: 'about $36', market: 'MKM', where: 'Europe' },
  quote: 'Arbitrage involves taking advantage of price discrepancies for identical items across different marketplaces.',
  source: 'Arbitrage in Magic: The Gathering, a Primer · 2021',
};

// The balance, in metres. CZ: its centre line across the bay. The beam pivots at PY and dips TILT
// (radians) toward the sell side; each pan hangs ROD under a stirrup that hangs HOOK under the
// beam's end.
const CZ = -1.95;
const DAIS = { w: 3.0, h: 0.6, d: 1.1 };
const PY = 3.25;
const BEAM = 1.15;                // half its length, pivot to hook
const TILT = 0.13;
const HOOK = 0.12;
const ROD = 1.8;
const PAN = { r: 0.52, rod: 0.47 };
const CARD = { w: 0.72, h: 1.0, t: 0.022 };
// The cards, the dais and the needle's scale are read from the doc camera at its fit; at 1728 x
// 1117 the subject's 3.9 m of height take about 870 px, so 0.085 m of type is 19 px. Nothing is set
// smaller.
const MIN_TYPE = 0.085;
// The faces' pixels a metre: the close camera stands about 1.9 m from the cards.
const NEAR = 1.9;

export const cams = {
  walk: { pos: [0, 1.7, 4.4], look: [0, 1.9, -2.0], fov: 54 },
  close: { pos: [0, 1.9, 0.9], look: [0, 2.0, CZ], fov: 62 },
  // Document mode: from a little left of the bay's axis, outside the mouth and near eye height, so
  // the balance stands square in the room side with the pans' depth just showing.
  doc: { pos: [-0.9, 2.0, 3.2], look: [0, 1.75, CZ], fov: 42, side: 'left' },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()): the
// balance from the dais's foot to the needle's tip, pan rim to pan rim. Two boxes in this station's
// frame: the dais at its full depth, and over it the balance itself, which is thin from the front
// (its pans' rims are edge on), so the depth of the dais does not shrink it.
export const subject = [
  { min: [-1.68, 0, CZ - 0.58], max: [1.68, DAIS.h, CZ + 0.58] },
  { min: [-1.68, DAIS.h, CZ - 0.3], max: [1.68, 3.86, CZ + 0.3] },
];

export const notes = {
  see: 'A steel balance on a stone dais in the cryo-lit north-east bay. The left pan holds a price card reading Buy, $20, TCGplayer, United States; the right pan, lower, holds Sell, €30, about $36, MKM, Europe. The needle over the column leans to the sell side. The dais front carries the primer\'s definition of arbitrage and the post it comes from.',
  input: 'The pipeline step pointed at on the page tips the beam: near level at the first, the example\'s tilt at the last and at rest, one small overshoot. A click in walk mode opens the MTGBAN panel.',
  modelled: 'Code-built: the turned column and pans (lathed profiles), the tapered beam, the stirrups and rods, the needle and its scale, the dais. The price cards and the dais inscription are canvas textures.',
  content: 'src/content/blog/Arbitrage-in-Magic-The-Gathering-Primer.md: the $20 TCGplayer and €30 (approximately $36) MKM example, TCGplayer in the US and MKM in Europe, and its first definition of arbitrage. Nothing from FEATURE in site.js, which the page shows.',
  fallback: 'The MTGBAN section stays exactly as the site has it; the still frame shows the balance at rest, as it always is.',
};

// The station's own light: a cryo key from above the mouth onto the beam and pans, a softer cryo
// fill on the cards' faces from the visitor's side, and a violet fill on the dais's inscription.
export const hero = [
  { kind: 'spot', role: 'cryo', pos: [0, 4.05, 0.5], target: [0, 2.0, CZ], intensity: 46, angle: 0.72, penumbra: 0.85, distance: 14 },
  { kind: 'point', role: 'cryo', pos: [0, 2.2, CZ + 1.6], intensity: 3.2, distance: 4.5 },
  { kind: 'point', role: 'violet', pos: [0, 1.1, CZ + DAIS.d / 2 + 0.9], intensity: 1.6, distance: 3.2 },
];

// ---- faces ----

// A price card: which side of the trade, the price large, the market and where it is. o.about is
// the sell side's conversion, set under the price in cryo.
function priceFace(ctx, o) {
  const { rig, palette } = ctx;
  const ui = palette.ui;
  const day = ctx.mode === 'day';
  return (g, w, h) => {
    const u = w / CARD.w;                                     // canvas pixels a metre
    const ground = day ? ui.bgCard : ui.bgElev;
    g.fillStyle = ground;
    g.fillRect(0, 0, w, h);
    // A hairline frame with a cryo bracket at each corner, as the site's cards are sealed.
    const m = 0.035 * u;
    g.strokeStyle = ui.lineBright;
    g.lineWidth = 0.004 * u;
    g.strokeRect(m, m, w - 2 * m, h - 2 * m);
    g.strokeStyle = palette.role.cryo;
    g.lineWidth = 0.008 * u;
    const arm = 0.07 * u;
    for (const [cx, cy, sx, sy] of [[m, m, 1, 1], [w - m, m, -1, 1], [m, h - m, 1, -1], [w - m, h - m, -1, -1]]) {
      g.beginPath();
      g.moveTo(cx + sx * arm, cy);
      g.lineTo(cx, cy);
      g.lineTo(cx, cy + sy * arm);
      g.stroke();
    }
    const pad = 0.075 * u;
    const inner = w - 2 * pad;
    // Which side, in mono caps.
    const sidePx = Math.round(MIN_TYPE * u);
    rig.text(g, o.side.toUpperCase(), pad, pad + sidePx * 0.95, { font: rig.font('mono', sidePx, { weight: 600 }), color: palette.role.cryo, track: (sidePx * 0.16).toFixed(1) + 'px' });
    // The price, as large as the card's width takes.
    const role = day ? 'serif' : 'display';
    const pricePx = rig.fitPx(g, o.price, inner, Math.round(0.3 * u), role);
    const priceY = o.about ? 0.5 * u : 0.56 * u;
    rig.text(g, o.price, pad, priceY, { font: rig.font(role, pricePx), color: ui.ink });
    if (o.about) rig.text(g, o.about, pad, priceY + 0.12 * u, { font: rig.font('mono', Math.round(0.092 * u), { weight: 500 }), color: palette.role.cryo });
    // The market and where it trades, under a rule.
    const ruleY = h - 0.31 * u;
    g.fillStyle = ui.lineBright;
    g.fillRect(pad, ruleY, inner, 0.004 * u);
    const mPx = rig.fitPx(g, o.market, inner, Math.round(0.13 * u), 'serif');
    rig.text(g, o.market, pad, ruleY + 0.14 * u, { font: rig.font('serif', mPx), color: ui.ink });
    rig.text(g, o.where, pad, ruleY + 0.245 * u, { font: rig.font('sans', Math.round(MIN_TYPE * u)), color: ui.inkDim });
  };
}

// The dais's front: the definition in serif italic, the post it comes from in mono under a short
// cryo rule. Cut, not lit: a dark groove under each line and a lip of light over it.
function daisFace(ctx) {
  const { rig, palette } = ctx;
  const ui = palette.ui;
  const day = ctx.mode === 'day';
  return (g, w, h) => {
    const u = h / DAIS.h;
    const ground = day ? palette.stone.trim : palette.stone.seam;
    g.fillStyle = ground;
    g.fillRect(0, 0, w, h);
    const cut = (s, x, y, f, color, o = {}) => {
      const d = Math.max(1, Math.round(0.003 * u));
      rig.text(g, s, x + d, y + d, { font: f, color: rig.mix(ground, '#05040a', 0.55), align: o.align, track: o.track });
      rig.text(g, s, x - d * 0.5, y - d * 0.5, { font: f, color: rig.alpha(day ? '#ffffff' : '#e8ecff', day ? 0.5 : 0.12), align: o.align, track: o.track });
      rig.text(g, s, x, y, { font: f, color, align: o.align, track: o.track });
    };
    const pad = 0.2 * u;
    const qPx = Math.round(0.105 * u);
    g.font = rig.font('serif', qPx, { italic: true });
    const lines = rig.wrap(g, SPREAD.quote, w - 2 * pad);
    const lh = qPx * 1.18;
    const top = 0.17 * u;
    lines.forEach((line, i) => cut(line, w / 2, top + i * lh, rig.font('serif', qPx, { italic: true }), day ? ui.ink : rig.mix(ui.inkDim, ui.ink, 0.55), { align: 'center' }));
    const sy = top + (lines.length - 1) * lh + 0.13 * u;
    g.fillStyle = palette.role.cryo;
    g.fillRect(w / 2 - 0.12 * u, sy - 0.05 * u, 0.24 * u, Math.max(1, 0.006 * u));
    const sPx = Math.round(MIN_TYPE * u * 0.9);
    cut(SPREAD.source.toUpperCase(), w / 2, sy + sPx * 0.95, rig.font('mono', sPx, { weight: 500 }), day ? ui.inkDim : ui.inkMute, { align: 'center', track: (sPx * 0.08).toFixed(1) + 'px' });
  };
}

// ---- geometry ----

// A turned profile ([[r, y], ...] from the foot up) as a lathe, 48 round.
const lathe = (THREE, prof, seg = 48) => new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), seg);

// The beam: a lozenge in elevation, deep at the pivot and tapering to each end, extruded thin.
function beamGeo(THREE) {
  const s = new THREE.Shape();
  const L = BEAM + 0.05;
  s.moveTo(-L, -0.018);
  s.lineTo(-0.16, -0.05);
  s.quadraticCurveTo(0, -0.075, 0.16, -0.05);
  s.lineTo(L, -0.018);
  s.lineTo(L, 0.018);
  s.lineTo(0.16, 0.05);
  s.quadraticCurveTo(0, 0.075, -0.16, 0.05);
  s.lineTo(-L, 0.018);
  s.closePath();
  const geo = new THREE.ExtrudeGeometry(s, { depth: 0.05, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelSegments: 2 });
  geo.translate(0, 0, -0.025);
  return geo;
}

// ---- the weighing ----

// update(state) for the beam: the pipeline's step i of n (state.step, or the whole snapshot's
// engine.step) sets where the beam comes to rest, from almost level at the first price to the
// example's TILT at the last; no step is TILT. The beam gets there in SWING_MS on a damped swing
// with one overshoot of about a tenth, ending still; a new step starts from wherever it is.
const SWING_MS = 620;
function weigh(ctx, n, now, pose) {
  const tween = typeof ctx.tween === 'function' ? ctx.tween : (ms, step) => step(1);
  let want = null;
  let stop = null;
  return (state) => {
    const own = state && typeof state.engine === 'object' && state.engine !== null ? state.engine : state;
    const step = Number.isInteger(own?.step) && own.step >= 0 && own.step < n ? own.step : -1;
    const to = step < 0 ? TILT : TILT * (0.15 + (0.85 * step) / Math.max(1, n - 1));
    if (to === want) return;
    want = to;
    const from = now();
    stop?.();
    // The tween's k is eased (1 - (1 - x)^3); the swing runs on its own clock x.
    const r = tween(SWING_MS, (k) => {
      const x = 1 - Math.cbrt(1 - k);
      pose(to + (from - to) * Math.cos(1.5 * Math.PI * x) * (1 - x) * (1 - x));
    });
    stop = typeof r === 'function' ? r : null;
  };
}

// ---- build ----

export function build(ctx) {
  const { THREE, rig, palette, mode } = ctx;
  const day = mode === 'day';
  const role = palette.role;
  const ui = palette.ui;
  const g = new THREE.Group();
  const ppm = rig.resFor(NEAR, { fov: cams.close.fov });

  // By night the cryo key on polished steel clipped the beam to a white blade: a satin finish and a
  // darker steel spread the highlight along it, so the beam reads as machined metal.
  const steel = new THREE.MeshStandardMaterial({ color: rig.color(day ? 'oklch(0.62 0.012 270)' : 'oklch(0.70 0.012 270)'), metalness: 0.88, roughness: day ? 0.3 : 0.42, envMapIntensity: day ? 1.1 : 1.3 });
  // The beam takes the key straight on from above: by night a rougher, darker finish than the
  // column's, so it shows its taper and bevel instead of clipping to a white blade.
  const beamSteel = day ? null : new THREE.MeshStandardMaterial({ color: rig.color('oklch(0.58 0.012 270)'), metalness: 0.8, roughness: 0.56, envMapIntensity: 1.1 });
  const dark = new THREE.MeshStandardMaterial({ color: rig.color(day ? ui.inkDim : palette.stone.seam), metalness: 0.6, roughness: 0.4, envMapIntensity: 1.2 });
  const stoneMat = rig.stone(day ? palette.stone.trim : palette.stone.seam, { rough: 0.7, halo: { color: role.violet, strength: palette.light.halo * 1.2, height: 0.4 } });
  const stoneTop = rig.stone(day ? palette.stone.trim : palette.stone.trim, { rough: 0.62 });
  const slab = rig.stone(day ? ui.bgElev : ui.bgCard, { rough: 0.6 });

  // The dais: a stepped stone block, the inscription on its front, a cryo hairline at its foot.
  rig.box(g, DAIS.w + 0.16, 0.08, DAIS.d + 0.14, stoneMat, 0, 0, CZ);
  rig.box(g, DAIS.w, DAIS.h - 0.08, DAIS.d, stoneTop, 0, 0.08, CZ);
  const front = CZ + DAIS.d / 2;
  rig.sign(g, DAIS.w - 0.04, DAIS.h - 0.12, daisFace(ctx), { ppm: Math.min(ppm, 420), x: 0, y: 0.08 + (DAIS.h - 0.08) / 2, z: front + 0.002, emissive: day ? 0.12 : 0.5 });
  rig.bar(g, [-(DAIS.w + 0.16) / 2, 0.004, front + 0.071], [(DAIS.w + 0.16) / 2, 0.004, front + 0.071], 0.006, rig.lit(role.cryo, day ? 0.8 : 0.55));

  // The column: a turned steel standard from the dais to the pivot, a fork at its head.
  const sy = (PY - 0.1 - DAIS.h) / 2.24;                     // the profile drawn 2.24 tall, stretched to the pivot
  const col = new THREE.Mesh(lathe(THREE, [
    [0.0, 0], [0.24, 0], [0.24, 0.035], [0.2, 0.05], [0.13, 0.09], [0.1, 0.13], [0.065, 0.2],
    [0.05, 1.0], [0.075, 1.04], [0.075, 1.08], [0.05, 1.12], [0.045, 2.05], [0.07, 2.1], [0.07, 2.16], [0.055, 2.2], [0.0, 2.24],
  ].map(([r, y]) => [r, y * sy])), steel);
  col.position.set(0, DAIS.h, CZ);
  g.add(col);
  const headY = DAIS.h + 2.22 * sy;
  for (const s of [-1, 1]) rig.box(g, 0.03, PY - headY + 0.05, 0.03, steel, 0, headY, CZ + s * 0.05);
  rig.box(g, 0.03, 0.03, 0.14, steel, 0, headY - 0.02, CZ);

  // The beam, its needle and the hooks at its ends: one group turned about the pivot.
  const arm = new THREE.Group();
  arm.position.set(0, PY, CZ);
  arm.rotation.z = -TILT;                                      // the right (sell) side down
  g.add(arm);
  arm.add(new THREE.Mesh(beamGeo(THREE), beamSteel ?? steel));
  const pivot = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, 0.14, 20), dark);
  pivot.rotation.x = Math.PI / 2;
  arm.add(pivot);
  const needle = new THREE.Mesh(new THREE.ConeGeometry(0.014, 0.46, 12), steel);
  needle.position.y = 0.06 + 0.23;
  arm.add(needle);
  for (const s of [-1, 1]) {
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.04, 20, 14), steel);
    knob.position.x = s * (BEAM + 0.05);
    arm.add(knob);
  }
  // The scale the needle reads against: an arc on the fork's head with ticks, the middle one long.
  const R = 0.5;
  const scale = new THREE.Group();
  scale.position.set(0, PY, CZ - 0.06);
  g.add(scale);
  const arcMat = rig.lit(role.cryo, day ? 0.85 : 0.7);
  const arc = new THREE.Mesh(new THREE.RingGeometry(R - 0.006, R + 0.006, 48, 1, Math.PI / 2 - 0.42, 0.84), arcMat);
  scale.add(arc);
  for (let i = -4; i <= 4; i += 1) {
    const a = Math.PI / 2 + i * 0.1;
    const len = i === 0 ? 0.08 : 0.04;
    rig.bar(scale, [Math.cos(a) * R, Math.sin(a) * R, 0], [Math.cos(a) * (R + len), Math.sin(a) * (R + len), 0], 0.006, arcMat);
  }

  // A pan on its stirrup from each end of the beam, hanging plumb whatever the beam's angle, and
  // the price card standing in it.
  const panGeo = lathe(THREE, [[0.0, 0], [0.32, 0.0], [0.46, 0.035], [PAN.r, 0.075], [PAN.r + 0.012, 0.085], [PAN.r - 0.01, 0.085], [0.45, 0.05], [0.3, 0.018], [0.0, 0.018]]);
  const sides = [[-1, SPREAD.buy], [1, SPREAD.sell]];
  const hangs = [];
  for (const [s, card] of sides) {
    const hang = new THREE.Group();
    hangs.push([s, hang]);
    g.add(hang);
    const hook = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.008, 8, 20), dark);
    hook.position.y = -0.02;
    hang.add(hook);
    rig.bar(hang, [0, -0.05, 0], [0, -HOOK, 0], 0.012, dark);
    rig.bar(hang, [-PAN.rod - 0.012, -HOOK, 0], [PAN.rod + 0.012, -HOOK, 0], 0.016, steel);
    for (const r of [-1, 1]) rig.bar(hang, [r * PAN.rod, -HOOK, 0], [r * PAN.rod, -HOOK - ROD + 0.06, 0], 0.01, steel);
    const panY = -HOOK - ROD;
    const pan = new THREE.Mesh(panGeo, steel);
    pan.position.y = panY;
    hang.add(pan);
    // The card leans back a touch in its pan.
    const c = new THREE.Group();
    c.position.set(0, panY + 0.03, 0.02);
    c.rotation.x = -0.05;
    hang.add(c);
    rig.box(c, CARD.w, CARD.h, CARD.t, slab, 0, 0, 0);
    rig.sign(c, CARD.w - 0.01, CARD.h - 0.01, priceFace(ctx, card), { ppm, y: CARD.h / 2, z: CARD.t / 2 + 0.002, emissive: day ? 0.22 : 0.8 });
  }

  // Atmosphere on the back wall behind the balance: a cryo bloom high, the bay's violet low.
  rig.glow(g, role.cryo, 5.2, 0, 3.0, -3.3, day ? 0.05 : 0.18);
  rig.glow(g, role.violet, 4.4, 0, 0.9, -3.3, day ? 0.04 : 0.12);

  // The beam at angle a (radians, the sell side down): the pans hang plumb from its ends.
  let angle = TILT;
  const pose = (a) => {
    angle = a;
    arm.rotation.z = -a;
    for (const [s, hang] of hangs) hang.position.set(s * BEAM * Math.cos(a), PY - s * BEAM * Math.sin(a), CZ);
  };
  pose(TILT);
  g.userData.update = weigh(ctx, ctx.content.engine?.nodes?.length ?? 5, () => angle, pose);
  g.userData.update(ctx.state?.engine ?? ctx.state);
  return g;
}
