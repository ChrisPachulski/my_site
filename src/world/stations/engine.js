// Station engine: MTGBAN, "the engine", in the NE bay (cryo blue, the data layer).
// The five-stage pipeline as one preserved machine under glass: a dark plinth, a vitrine, five
// stage housings in order on a common conduit, each with its glyph, name, sub-label, status and a
// status lamp. Etched plates on the plinth carry the frozen numbers and the dag line. Nothing runs
// by itself: at rest every lamp is cold; the lamps step only when the visitor steps them.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates, cams (at least walk and
// close), notes { see, input, modelled, content, fallback }. ctx = { THREE, rig, palette, mode,
// content, state, tween, landings, anchor, asset, texture, shell }. The group carries
// userData.update(state): state is { step } (a stage index, or null at rest), or the bridge's whole
// snapshot with this station's under state.engine. Optional: hero (replaces this station's
// default hero lights in lights.js HERO). Bay frame: origin at the centre of the mouth on the
// floor, the bay runs back to z = -3.5, 5 wide, 4.2 high; the visitor stands at +z.

export const id = 'engine';

const PLINTH = { w: 4.6, h: 0.8, d: 1.3, z: -2.05 };  // the plinth the case stands on
const CASE = { w: 4.4, h: 1.0, d: 0.95, z: -2.22 };   // the vitrine on top
const STAGE = { w: 0.7, h: 0.44, d: 0.52, pitch: 0.83, z: -2.27 };
const BED = 0.05;                                     // the bed the stages stand on
const STAT_PITCH = 1.42;                              // the number plates' spacing; each is 1.28 wide
// What the plinth and the case hold: npm run build fails past these (scripts/check-world-content.mjs).
export const LIMITS = {
  stages: 1 + Math.floor((CASE.w - 0.12 - STAGE.w) / STAGE.pitch),  // five, on the case's bed
  stats: Math.floor((PLINTH.w + STAT_PITCH - 1.28) / STAT_PITCH),     // three, across the plinth's front
};
const FRONT = PLINTH.z + PLINTH.d / 2;                // the plinth's front face
// Each sign's closest camera and how far it comes: the step camera to 1.59 m of the middle stage's
// face, the one it frames; the close camera to 2.23 m of the number plates and 2.05 m of the dag
// plate. The signs are drawn at rig.resFor that distance and fov, no denser.
const NEAR = { face: [1.59, 'step'], stat: [2.23, 'close'], dag: [2.05, 'close'] };
const EASE_MS = 240;                                  // a step's change of lamps, inside the spec's 180 to 320 ms

export const cams = {
  walk: { pos: [0, 1.7, 4.4], look: [0, 1.15, -2.1], fov: 50 },
  close: { pos: [0, 1.78, 0.4], look: [0, 1.0, -2.15], fov: 54 },
  step: { pos: [0.95, 1.5, -0.95], look: [0, 1.12, -2.25], fov: 36 },
  doc: { pos: [2.5, 2.2, 8.5], look: [2.991, 0.49, 3.827], fov: 42, side: 'left' },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// the pipeline plinth and the five stage cases on it. A box in this station's frame.
export const subject = { min: [-2.3, 0, -2.7], max: [2.3, 1.81, -1.38] };

export const notes = {
  see: 'The MTGBAN pipeline as a machine preserved under glass in the cryo-lit north-east bay: five stage housings left to right on one conduit, each with its name, sub-label and a cold status lamp, and etched plates for the frozen numbers.',
  input: 'The visitor steps the machine one stage at a time (click a stage, or the arrow keys): that lamp lights and reads run, the ones before it read ok, the rest stay queued. It never steps by itself.',
  modelled: 'The plinth, the dag plate standing at 60 degrees on its front edge, the vitrine with its edge frame, the five stage housings with sloped faces, the conduit and the five lamps in Blender; the stage faces and the etched plates as canvas.',
  content: 'AboutSkills.jsx Feature: scrape.tcgplayer, scrape.cardkingdom, bigquery.stage, forecast.prophet, notify.subscribers with their sub-labels and the ok / run / queued statuses; $1.2M ARR, 500+ paying subs, 24/7 from 2017 to 2025; dag: mtgban_daily_pricing · 03:00 UTC.',
  fallback: 'The Feature section stays exactly as the site has it; the still frame shows the machine at rest with every lamp cold.',
};

// The station's own light: a cryo key from above the mouth onto the case, a small cryo lamp inside
// the vitrine as a museum case is lit, and a low violet wash at the plinth's foot.
export const hero = [
  { kind: 'spot', role: 'cryo', pos: [0, 4.0, 0.2], target: [0, 1.0, CASE.z], intensity: 22, angle: 0.62, penumbra: 0.9, distance: 12 },
  { kind: 'point', role: 'cryo', pos: [0, PLINTH.h + CASE.h - 0.12, CASE.z + 0.2], intensity: 0.7, distance: 2.6 },
  { kind: 'point', role: 'violet', pos: [0, 0.08, FRONT + 0.5], intensity: 0.35, distance: 1.6 },
];

// The stage the state steps to, or -1 at rest. Anything that is not a stage index is rest.
function stepOf(state, n) {
  const own = state && typeof state[id] === 'object' && state[id] !== null ? state[id] : state;
  const v = own?.step;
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

// Each stage's status as the site words it: before the active stage ok, the active one run, the
// rest queued. At rest no stage is active and all read queued.
function status(i, active, s) {
  if (active < 0 || i > active) return { mark: '○', word: s.waiting, state: 'waiting' };
  if (i === active) return { mark: '●', word: s.active, state: 'active' };
  return { mark: '✓', word: s.done, state: 'done' };
}

// ---- canvas faces ----

// Etched text: a dark groove under, a light lip over, the fill between. Reads as cut, not lit.
function etch(rig, g, s, x, y, o, ground) {
  const d = Math.max(1, Math.round(parseFloat(o.font.match(/(\d+(?:\.\d+)?)px/)[1]) * 0.03));
  rig.text(g, s, x + d, y + d, { ...o, color: rig.mix(ground, '#07060d', 0.6) });
  rig.text(g, s, x - d * 0.6, y - d * 0.6, { ...o, color: rig.alpha('#e8ecff', 0.18) });
  rig.text(g, s, x, y, o);
}

function stageFace(ctx, node, st, longest) {
  const { rig, palette } = ctx;
  const ui = palette.ui;
  return (g, w, h) => {
    const u = w / 100;
    const ground = ctx.mode === 'day' ? ui.bgElev : ui.bgCard;
    g.fillStyle = ground;
    g.fillRect(0, 0, w, h);
    g.strokeStyle = st.state === 'active' ? ui.accent : ui.lineBright;
    g.lineWidth = st.state === 'active' ? 0.7 * u : 0.3 * u;
    g.strokeRect(1.5 * u, 1.5 * u, w - 3 * u, h - 3 * u);
    if (st.state === 'active') { g.fillStyle = ui.accent; g.fillRect(1.5 * u, 1.5 * u, 1.6 * u, h - 3 * u); }
    const pad = 7 * u;
    const px = rig.fitPx(g, longest, w - 2 * pad, 9.5 * u, 'mono', { weight: 500 });
    rig.text(g, node.glyph, pad, 15 * u, { font: rig.font('mono', 9 * u), color: ui.accent });
    rig.text(g, node.nm, pad, 32 * u, { font: rig.font('mono', px, { weight: 500 }), color: ui.ink });
    rig.text(g, node.ss, pad, 43 * u, { font: rig.font('mono', rig.fitPx(g, node.ss, w - 2 * pad, px * 0.72, 'mono')), color: ui.inkMute });
    const live = st.state === 'active';
    rig.text(g, st.mark + ' ' + st.word, w - pad, 58 * u, { font: rig.font('mono', px * 0.72, { weight: live ? 600 : 400 }), color: live ? ui.accent : ui.inkMute, align: 'right' });
  };
}

function statFace(ctx, stat) {
  const { rig, palette, mode } = ctx;
  const ui = palette.ui;
  return (g, w, h) => {
    const u = h / 100;
    const ground = mode === 'day' ? ui.bgElev : ui.bgElev;
    g.fillStyle = ground;
    g.fillRect(0, 0, w, h);
    g.strokeStyle = ui.lineBright;
    g.lineWidth = 1.2 * u;
    g.strokeRect(3 * u, 3 * u, w - 6 * u, h - 6 * u);
    const role = mode === 'day' ? 'serif' : 'display';
    const valueFont = rig.font(role, rig.fitPx(g, stat.v, w - 16 * u, mode === 'day' ? 50 * u : 40 * u, role));
    const keyPx = rig.fitPx(g, stat.k.toUpperCase(), w - 16 * u, 12 * u, 'mono', { weight: 500, track: (1.2 * u).toFixed(1) + 'px' });
    etch(rig, g, stat.v, w / 2, 56 * u, { font: valueFont, color: mode === 'day' ? palette.role.cryo : rig.mix(ui.inkDim, palette.role.cryo, 0.45), align: 'center' }, ground);
    etch(rig, g, stat.k.toUpperCase(), w / 2, 84 * u, { font: rig.font('mono', keyPx, { weight: 500 }), color: ui.inkDim, align: 'center', track: (1.2 * u).toFixed(1) + 'px' }, ground);
  };
}

function dagFace(ctx) {
  const { rig, palette, content } = ctx;
  const ui = palette.ui;
  return (g, w, h) => {
    const u = h / 100;
    const ground = ui.bgElev;
    g.fillStyle = ground;
    g.fillRect(0, 0, w, h);
    const px = rig.fitPx(g, content.engine.dag, w - 20 * u, 40 * u, 'mono', { weight: 500, track: (2 * u).toFixed(1) + 'px' });
    etch(rig, g, content.engine.dag, w / 2, 64 * u, { font: rig.font('mono', px, { weight: 500 }), color: ui.inkDim, align: 'center', track: (2 * u).toFixed(1) + 'px' }, ground);
  };
}

// ---- geometry ----

// A stage housing: a block whose front top is cut to a slope for its face, extruded across x.
// Profile in (z, y) from the front foot round to the back foot; returns the slope's mid and angle.
function housing(THREE, mat) {
  const { w, h, d } = STAGE;
  const f = d / 2;
  const lip = 0.15;    // height of the straight front below the slope
  const back = -0.06;  // where the slope meets the flat top
  const prof = [[f, 0], [f, lip], [back, h], [-f, h], [-f, 0]];
  const shape = new THREE.Shape();
  prof.forEach(([z, y], i) => (i ? shape.lineTo(-z, y) : shape.moveTo(-z, y)));
  const geo = new THREE.ExtrudeGeometry(shape, { depth: w, bevelEnabled: false });
  geo.rotateY(Math.PI / 2);
  geo.translate(-w / 2, 0, 0);
  const mesh = new THREE.Mesh(geo, mat);
  const dz = back - f;
  const dy = h - lip;
  return { mesh, mid: [(f + back) / 2, (lip + h) / 2], len: Math.hypot(dz, dy), tilt: Math.atan2(-dz, dy) };
}

// ---- models ----
// A model's materials repainted by name for this register (world-models/README.md): paints maps a
// material name to a function that makes its material; each is made once and shared by every copy.
// A model with a material this station has no paint for comes back null, with a warning, and its
// stand-in is built in its place, as when it does not load.
function painter(paints) {
  const made = {};
  return (model) => {
    if (!model) return null;
    const meshes = [];
    model.traverse((o) => o.isMesh && meshes.push(o));
    const missing = meshes.map((o) => (o.userData.paint ??= o.material.name)).find((n) => !paints[n]);  // the model's own name, kept if painted again
    if (missing) {
      console.warn('world/stations/' + id + '.js: no paint for model material ' + missing + '; the stand-in is built');
      return null;
    }
    for (const o of meshes) {
      made[o.userData.paint] ??= paints[o.userData.paint]();
      o.material = made[o.userData.paint];
      o.castShadow = false;
      o.receiveShadow = true;
    }
    return model;
  };
}

// The station's modelled props by name, each null when it does not load (its stand-in is used).
async function models(rig, names) {
  if (typeof rig.loadModel !== 'function') return names.map(() => null);
  return Promise.all(names.map((n) => Promise.resolve().then(() => rig.loadModel(n)).catch(() => null)));
}

// ---- build ----

export async function build(ctx) {
  const { THREE, rig, palette, mode, content } = ctx;
  const day = mode === 'day';
  const role = palette.role;
  const ui = palette.ui;
  const nodes = content.engine.nodes;
  const g = new THREE.Group();
  const PPM = Object.fromEntries(Object.entries(NEAR).map(([k, [d, cam]]) => [k, rig.resFor(d, { fov: cams[cam].fov })]));

  const basalt = rig.stone(palette.stone.seam, { rough: 0.7, halo: { color: role.violet, strength: palette.light.halo * 1.2, height: 0.4 } });
  const basaltTop = rig.stone(palette.stone.seam, { rough: 0.6 });
  const metal = rig.stone(day ? palette.stone.trim : palette.stone.trim, { rough: 0.42, env: 1.4 });
  const hair = rig.lit(day ? palette.light.hairColor : role.violet, day ? 1 : 0.5);

  // Modelled (world-models/engine-plinth.py, engine-stage.py), each with its
  // code-built stand-in for when it does not load. The plates' words, the stage faces, the lamps'
  // lenses and halos, the sleeves and the glass stay code-built either way (update() moves them).
  const [plinthLoaded, stageLoaded] = await models(rig, ['engine-plinth', 'engine-stage']);
  const paint = painter({
    'stone-seam': () => rig.stone(palette.stone.seam, { rough: 0.62, halo: { color: role.violet, strength: palette.light.halo * 1.2, height: 0.4 }, ao: true }),
    'stone-trim': () => rig.stone(palette.stone.trim, { rough: 0.42, env: 1.4, ao: true }),
    'lit-violet': () => rig.lit(day ? palette.light.hairColor : role.violet, day ? 1 : 0.5),
  });
  const plinthModel = content.engine.stats.length === 3 && nodes.length === 5 ? paint(plinthLoaded) : null;  // framed for three plates, its conduit for five stages
  const stageModel = paint(stageLoaded);

  // The plinth, on a recessed toe; a violet hairline where it meets the floor's light. The model
  // also carries the plates' frames, the dag plate's rest, the bed and the conduit.
  if (plinthModel) {
    plinthModel.position.z = PLINTH.z;
    g.add(plinthModel);
  } else {
    rig.box(g, PLINTH.w - 0.2, 0.1, PLINTH.d - 0.16, basalt, 0, 0, PLINTH.z);
    rig.box(g, PLINTH.w, PLINTH.h - 0.1, PLINTH.d, basaltTop, 0, 0.1, PLINTH.z);
    rig.bar(g, [-PLINTH.w / 2, 0.098, FRONT + 0.001], [PLINTH.w / 2, 0.098, FRONT + 0.001], 0.006, hair);
  }

  // The etched plates on the plinth's front: the three frozen numbers.
  const stats = content.engine.stats;
  stats.forEach((s, i) => {
    rig.sign(g, 1.28, 0.42, statFace(ctx, s), { ppm: PPM.stat, x: (i - (stats.length - 1) / 2) * STAT_PITCH, y: 0.46, z: FRONT + 0.002, emissive: day ? 0.15 : 0.28 });
  });

  // The dag line, etched on a plate standing at the plinth's front edge, tilted up 60 degrees
  // toward the walker (reading surfaces face the walker), on a thin stone back.
  const dag = new THREE.Group();
  dag.position.set(0, PLINTH.h, FRONT - 0.05);
  dag.rotation.x = -Math.PI / 6;                       // 60 degrees from horizontal
  g.add(dag);
  if (!plinthModel) rig.box(dag, 3.4, 0.22, 0.03, basaltTop, 0, 0, -0.015);  // its face under the sign
  rig.sign(dag, 3.3, 0.2, dagFace(ctx), { ppm: PPM.dag, y: 0.11, z: 0.0015, emissive: day ? 0.15 : 0.5 });

  // The bed and the conduit the stages share.
  const bedZ = STAGE.z;
  const conduitY = PLINTH.h + BED + 0.11;
  if (!plinthModel) {
    rig.box(g, CASE.w - 0.12, BED, CASE.d - 0.12, basaltTop, 0, PLINTH.h, CASE.z);
    const conduit = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, STAGE.pitch * (nodes.length - 1) + 0.5, 20), metal);
    conduit.rotation.z = Math.PI / 2;
    conduit.position.set(0, conduitY, bedZ - 0.08);
    g.add(conduit);
  }

  // The five stages, in order, left to right as the visitor faces them, built at rest; update()
  // moves them. Each keeps what a step changes: its face, its lamp's lit lens and halo, and the
  // sleeve on the conduit to its right.
  const longest = nodes.reduce((a, n) => (n.nm.length > a.length ? n.nm : a), '');
  const statuses = content.engine.statuses;
  const lensOn = { active: day ? 1 : 1.4, done: day ? 0.55 : 0.32 };  // the lit lens's strength by status
  const haloOn = day ? 0.3 : 0.55;                                    // the active lamp's halo
  const cryo = rig.color(role.cryo);
  const stages = nodes.map((node, i) => {
    const x = (i - (nodes.length - 1) / 2) * STAGE.pitch;
    const st = status(i, -1, statuses);
    const hs = housing(THREE, basaltTop);
    if (stageModel) {
      const stage = stageModel.clone();
      stage.position.set(x, PLINTH.h + BED, bedZ);
      g.add(stage);
    } else {
      hs.mesh.position.set(x, PLINTH.h + BED, bedZ);
      g.add(hs.mesh);
    }
    const face = rig.sign(g, STAGE.w - 0.04, hs.len - 0.03, stageFace(ctx, node, st, longest), { ppm: PPM.face, emissive: day ? 0.2 : 0.75 });
    face.position.set(x, PLINTH.h + BED + hs.mid[1], bedZ + hs.mid[0]);
    face.position.addScaledVector(new THREE.Vector3(0, Math.sin(hs.tilt), Math.cos(hs.tilt)), 0.0015);
    face.rotation.x = -hs.tilt;
    // The status lamp on the flat top behind the face: a stone collar, a cold glass lens, and over
    // it a lit lens that fades in when the stage has run or runs.
    const lampY = PLINTH.h + BED + STAGE.h;
    const lampZ = bedZ - STAGE.d / 2 + 0.12;
    if (!stageModel) rig.cyl(g, 0.055, 0.06, 0.025, metal, x, lampY, lampZ, 28);
    const cold = new THREE.MeshStandardMaterial({ color: rig.color(day ? ui.inkDim : ui.lineBright), roughness: 0.15, metalness: 0, envMapIntensity: 1.6 });
    const dome = (r) => new THREE.SphereGeometry(r, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2);
    const lens = new THREE.Mesh(dome(0.042), cold);
    lens.position.set(x, lampY + 0.025, lampZ);
    g.add(lens);
    const lit = new THREE.Mesh(dome(0.0425), rig.lit(role.cryo, 1, { opacity: 0 }));
    lit.position.copy(lens.position);
    lit.visible = false;
    g.add(lit);
    const halo = rig.glow(g, role.cryo, 0.5, x, lampY + 0.06, lampZ, 0);
    halo.visible = false;
    // Where data has passed (the conduit between finished stages) a cryo sleeve holds a quiet
    // light; it grows from this stage toward the next, so a step reads left to right.
    let sleeve = null;
    if (i < nodes.length - 1) {
      const len = STAGE.pitch - STAGE.w - 0.02;
      const geo = new THREE.CylinderGeometry(0.034, 0.034, len, 20);
      geo.translate(0, -len / 2, 0);                                  // its left end at the origin once turned
      sleeve = new THREE.Mesh(geo, rig.lit(role.cryo, day ? 0.6 : 0.45));
      sleeve.rotation.z = Math.PI / 2;
      sleeve.position.set(x + STAGE.w / 2 + 0.01, conduitY, bedZ - 0.08);
      sleeve.scale.y = 1e-4;
      sleeve.visible = false;
      g.add(sleeve);
    }
    return { node, face, lit, halo, sleeve, state: st.state, now: { lens: 0, glow: 0, fill: 0 } };
  });

  // What each stage shows at a step: the lens's strength (0 cold), the halo's opacity and how
  // far its sleeve is filled.
  const target = (i, at) => {
    const st = status(i, at, statuses);
    return { st, lens: lensOn[st.state] ?? 0, glow: st.state === 'active' ? haloOn : 0, fill: at > i ? 1 : 0 };
  };
  const show = (s, v) => {
    s.lit.visible = v.lens > 0.001;
    s.lit.material.opacity = Math.min(1, v.lens / lensOn.done);
    s.lit.material.color.copy(cryo).multiplyScalar(Math.max(v.lens, lensOn.done));
    s.halo.visible = v.glow > 0.001;
    s.halo.material.opacity = v.glow;
    if (s.sleeve) {
      s.sleeve.visible = v.fill > 0.001;
      s.sleeve.scale.y = Math.max(1e-4, v.fill);
    }
    s.now = v;
  };
  // A face is redrawn only when its stage's status changes; the words change at the step's start.
  const redraw = (s, st) => {
    if (s.state === st.state) return;
    s.state = st.state;
    rig.redraw(s.face.material.map, stageFace(ctx, s.node, st, longest));  // its canvas was given back on upload
  };
  let at = -1;
  let stop = null;
  const update = (state, instant = false) => {
    const next = stepOf(state, nodes.length);
    if (next === at) return;
    at = next;
    const from = stages.map((s) => ({ ...s.now }));
    const to = stages.map((s, i) => target(i, next));
    stages.forEach((s, i) => redraw(s, to[i].st));
    stop?.();
    const step = (t) => stages.forEach((s, i) => show(s, {
      lens: from[i].lens + (to[i].lens - from[i].lens) * t,
      glow: from[i].glow + (to[i].glow - from[i].glow) * t,
      fill: from[i].fill + (to[i].fill - from[i].fill) * t,
    }));
    stop = instant ? (step(1), null) : ease(ctx, EASE_MS, step);
  };
  g.userData.update = (state) => update(state);
  update(ctx.state, true);

  // The vitrine: thin glass with a hairline frame on its edges, a quiet cryo line on the top front.
  const glass = new THREE.MeshStandardMaterial({ color: rig.color(day ? ui.bg : ui.ink), transparent: true, opacity: day ? 0.08 : 0.06, roughness: 0.05, metalness: 0, envMapIntensity: 2.0, depthWrite: false, side: THREE.DoubleSide });
  const pane = rig.box(g, CASE.w, CASE.h, CASE.d, glass, 0, PLINTH.h, CASE.z);
  pane.renderOrder = 3;
  const edge = rig.lit(day ? ui.lineBright : ui.lineBright, day ? 1 : 0.9);
  const x0 = -CASE.w / 2, x1 = CASE.w / 2, y0 = PLINTH.h, y1 = PLINTH.h + CASE.h, z0 = CASE.z - CASE.d / 2, z1 = CASE.z + CASE.d / 2;
  const t = 0.012;
  for (const [a, b] of [
    [[x0, y1, z1], [x1, y1, z1]], [[x0, y1, z0], [x1, y1, z0]], [[x0, y0 + t, z1], [x1, y0 + t, z1]], [[x0, y0 + t, z0], [x1, y0 + t, z0]],
    [[x0, y1, z0], [x0, y1, z1]], [[x1, y1, z0], [x1, y1, z1]], [[x0, y0, z0], [x0, y0, z1]], [[x1, y0, z0], [x1, y0, z1]],
    [[x0, y0, z1], [x0, y1, z1]], [[x1, y0, z1], [x1, y1, z1]], [[x0, y0, z0], [x0, y1, z0]], [[x1, y0, z0], [x1, y1, z0]],
  ]) rig.bar(g, a, b, t, edge);
  rig.bar(g, [x0 + 0.05, y1 - 0.02, z1 - 0.03], [x1 - 0.05, y1 - 0.02, z1 - 0.03], 0.008, rig.lit(role.cryo, day ? 0.7 : 0.5));
  return g;
}
