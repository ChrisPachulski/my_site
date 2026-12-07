// Station skills: Skills, "the bench", in the E bay (izzet fire, violet at its base).
// A long monolithic bench carries six tall glass vessels in the table's order, each filled with
// glowing liquid to its depth value against one common scale panel behind them, each with a mono
// label plate (name, years, depth; daily drivers carry the violet dot). The headline sign
// "Here's where I can help." hangs on the back wall with "where" as the pivot.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates, cams (at least walk and
// close), notes { see, input, modelled, content, fallback }. ctx = { THREE, rig, palette, mode,
// content, state, tween, landings, anchor, asset, texture, shell }. The group carries
// userData.update(state): state is { row } (a row index, or null), or the bridge's whole snapshot
// with this station's under state.skills. Optional: hero (replaces this station's
// default hero lights in lights.js HERO). Bay frame: origin at the centre of the mouth on the
// floor, the bay runs back to z = -3.5, 5 wide, 4.2 high; the visitor stands at +z.

export const id = 'skills';

const BACK = -3.5;                                   // the bay's back wall
const BENCH = { w: 4.4, h: 0.78, d: 0.8, z: -2.0 };  // the bench slab
const Y0 = BENCH.h + 0.05;                           // the vessels' inner floor: depth 0
const FULL = 1.2;                                    // metres from depth 0 to depth 100
const VR = 0.12;                                     // vessel radius
const VZ = -2.1;                                     // vessel axis
const PITCH = 0.68;                                  // vessel spacing
const SCALE_Z = -2.37;                               // front face of the scale panel
const PANEL = { x0: -2.2, x1: 2.2, y0: BENCH.h, y1: Y0 + FULL + 0.2 };
const LIFT = 0.04;                                   // how far a pointed label plate rises off its support
const EASE_MS = 260;                                 // the lift, inside the spec's 180 to 320 ms
// How far each sign is from its closest camera, the close camera (its fov is cams.close.fov): the
// signs are drawn at rig.resFor that distance, no denser.
const NEAR = { scale: 3.24, label: 2.64, wall: 4.5 };
const levelY = (depth) => Y0 + (depth / 100) * FULL;
const PLATE_W = 0.56;                                // a label plate's width
const SCALE_X = 1.98;                                // the scale's hairlines run to +-SCALE_X, labelled past it
// The vessels the bench holds: the outermost stays 8 cm inside the scale's labelled ends. Closing
// the vessels up for more would crowd the label plates, so a seventh fails npm run build
// (scripts/check-world-content.mjs) instead.
export const MAX_ROWS = 1 + Math.floor((2 * (SCALE_X - 0.08 - VR)) / PITCH);
const vesselX = (i, n) => (i - (n - 1) / 2) * PITCH;

export const cams = {
  walk: { pos: [0, 1.7, 4.6], look: [0, 1.6, -2.1], fov: 50 },
  close: { pos: [0, 1.72, 0.75], look: [0, 1.3, -2.1], fov: 50 },
  doc: { pos: [-3, 1.7, 9], look: [-3.169, 0.49, 4.151], fov: 36, side: 'right' },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// the bench and its six vessels, up to just over the scale panel's top (2.23 m). The headline on
// the wall above is hidden in this view (docHide below), so the box stops under it and the bench
// fills the frame instead of standing under an empty wall. A box in this station's frame.
export const subject = { min: [-2.21, 0, -3.49], max: [2.21, 2.4, -1.6] };

export const notes = {
  see: 'Six tall glass vessels on a dark bench in the fire-lit east bay, each filled with glowing violet-to-fire liquid to its depth and read against one scale panel behind them; the headline "Here\'s where I can help." on the back wall.',
  input: 'Pointing at a vessel lifts its label plate and brightens its level line on the scale; a click or F opens the Skills table, which carries the same six rows.',
  modelled: 'The bench slab, six thin-walled glass vessels with stone bases, the liquid columns, the scale panel and the six sloped label plates in Blender; liquid as an emissive gradient, the scale, labels and headline as canvas.',
  content: 'AboutSkills.jsx Skills, in table order: SQL 8y 95, Python 7y 92 (both daily drivers), R 7y 85, BigQuery 5y 90, Looker 5y 82, Docker 5y 75; the h2 with "where" as the pivot and the // SELECT * FROM tools ORDER BY depth DESC; label.',
  fallback: 'The Skills section stays exactly as the site has it; the still frame shows the six vessels at their levels.',
};

// The station's own light: a fire key from above the mouth onto the bench, a low violet wash under
// the bench (the base the Izzet pair stands on), and the fire spill across the mouth that flanks
// the card from the door.
export const hero = [
  { kind: 'spot', role: 'fire', pos: [0, 4.0, 0.3], target: [0, 1.2, BENCH.z], intensity: 26, angle: 0.62, penumbra: 0.9, distance: 12 },
  { kind: 'point', role: 'violet', pos: [0, 0.08, BENCH.z + 0.5], intensity: 0.35, distance: 1.6 },
  { kind: 'point', role: 'fire', pos: [0, 2.9, 0.4], intensity: 9, distance: 7 },
];

// ---- canvas faces ----

// The scale panel: depth 0 to 100 as hairlines across the whole bench, labelled at both ends, finer
// ticks from 70 up where the six levels sit. Each vessel's own level line is a mesh of its own
// (build), so it can brighten without redrawing the panel.
function scaleFace(ctx) {
  const { rig, palette } = ctx;
  const ui = palette.ui;
  const W = PANEL.x1 - PANEL.x0;
  const H = PANEL.y1 - PANEL.y0;
  return (g, w, h) => {
    const k = w / W;
    const py = (y) => (PANEL.y1 - y) * k;
    const px = (x) => (x - PANEL.x0) * k;
    g.fillStyle = ctx.mode === 'day' ? ui.bgElev : ui.bgCard;
    g.fillRect(0, 0, w, h);
    const left = px(-SCALE_X);
    const right = px(SCALE_X);
    for (let v = 0; v <= 100; v += 5) {
      const y = py(levelY(v));
      const major = v % 10 === 0;
      if (major) {
        g.fillStyle = v === 100 || v === 0 ? ui.lineBright : rig.alpha(ui.lineBright, 0.75);
        g.fillRect(left, y - 1, right - left, 2);
      } else if (v >= 70) {
        g.fillStyle = ui.lineBright;
        g.fillRect(left - 0.02 * k, y - 1, 0.06 * k, 2);
        g.fillRect(right - 0.04 * k, y - 1, 0.06 * k, 2);
      }
      if (major && (v >= 50 || v === 0)) {
        const f = { font: rig.font('mono', 0.045 * k, { weight: 500 }), color: ui.inkMute, base: 'middle' };
        rig.text(g, String(v), left - 0.035 * k, y, { ...f, align: 'right' });
        rig.text(g, String(v), right + 0.035 * k, y, f);
      }
    }
    rig.text(g, 'depth', left, py(levelY(100)) - 0.05 * k, { font: rig.font('mono', 0.04 * k, { weight: 500 }), color: ui.inkMute, track: (0.004 * k).toFixed(1) + 'px' });
  };
}

// One label plate, as a row of the site's skills table: the name with its daily-driver dot, the
// years, and the depth as a number (colour is never the only signal).
function labelFace(ctx, r) {
  const { rig, palette } = ctx;
  const ui = palette.ui;
  return (g, w, h) => {
    const u = h / 100;
    g.fillStyle = ctx.mode === 'day' ? ui.bgElev : ui.bgCard;
    g.fillRect(0, 0, w, h);
    g.fillStyle = ui.lineBright;
    g.fillRect(0, 0, w, 1.2 * u);
    const pad = 9 * u;
    g.font = rig.font('mono', 60 * u, { weight: 600 });
    const room = w - 2 * pad - g.measureText(String(r.depth)).width - 8 * u - (r.daily ? 18 * u : 0);  // the name's width, clear of the number and the daily dot
    const px = rig.fitPx(g, r.name, room, 34 * u, 'mono', { weight: 600 });
    const nw = rig.text(g, r.name, pad, 46 * u, { font: rig.font('mono', px, { weight: 600 }), color: ui.ink });
    if (r.daily) {
      g.fillStyle = ui.accent;
      g.beginPath();
      g.arc(pad + nw + 12 * u, 34 * u, 6 * u, 0, Math.PI * 2);
      g.fill();
    }
    rig.text(g, r.yrs, pad, 82 * u, { font: rig.font('mono', 24 * u), color: ui.inkDim });
    rig.text(g, String(r.depth), w - pad, 80 * u, { font: rig.font('mono', 60 * u, { weight: 600 }), color: ui.ink, align: 'right' });
  };
}

// The liquid's side: violet at the foot rising into fire, the top edge brightest (the bar's
// leading edge on the site).
function liquidFace(palette) {
  return (g, w, h) => {
    const lin = g.createLinearGradient(0, h, 0, 0);
    lin.addColorStop(0, palette.role.violet);
    lin.addColorStop(0.55, palette.role.fire);
    lin.addColorStop(1, palette.role.fire);
    g.fillStyle = lin;
    g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(255, 236, 226, 0.55)';
    g.fillRect(0, 0, w, Math.max(2, h * 0.012));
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
  const rows = content.skills.rows;
  const g = new THREE.Group();
  const PPM = Object.fromEntries(Object.entries(NEAR).map(([k, d]) => [k, rig.resFor(d, { fov: cams.close.fov })]));

  const basalt = rig.stone(palette.stone.seam, { rough: 0.7, halo: { color: role.violet, strength: palette.light.halo * 1.2, height: 0.4 } });
  const basaltTop = rig.stone(palette.stone.seam, { rough: 0.6 });
  const hair = rig.lit(day ? palette.light.hairColor : role.violet, day ? 1 : 0.5);

  // Modelled (world-models/skills-bench.py, skills-vessel.py), each with its code-built stand-in for when it does
  // not load. The glass, the liquid and the label plates stay code-built either way.
  const [benchLoaded, vesselLoaded] = await models(rig, ['skills-bench', 'skills-vessel']);
  const paint = painter({
    'stone-seam': () => rig.stone(palette.stone.seam, { rough: 0.62, halo: { color: role.violet, strength: palette.light.halo * 1.2, height: 0.4 }, ao: true }),
    'stone-trim': () => rig.stone(palette.stone.trim, { rough: 0.42, env: 1.4, ao: true }),
    'lit-violet': () => rig.lit(day ? palette.light.hairColor : role.violet, day ? 1 : 0.5),
  });
  const benchModel = rows.length === 6 ? paint(benchLoaded) : null;   // its panels and plate rests are cut for six vessels
  const vesselModel = paint(vesselLoaded);

  // The bench: a slab on a recessed toe, a violet hairline where the toe meets the floor's light;
  // the scale panel standing at the back of it; the rests the label plates lie on.
  if (benchModel) {
    benchModel.position.z = BENCH.z;
    g.add(benchModel);
  } else {
    rig.box(g, BENCH.w - 0.2, 0.12, BENCH.d - 0.16, basalt, 0, 0, BENCH.z);
    rig.box(g, BENCH.w, BENCH.h - 0.12, BENCH.d, basaltTop, 0, 0.12, BENCH.z);
    rig.bar(g, [-BENCH.w / 2, 0.118, BENCH.z + BENCH.d / 2 + 0.001], [BENCH.w / 2, 0.118, BENCH.z + BENCH.d / 2 + 0.001], 0.006, hair);
    rig.box(g, PANEL.x1 - PANEL.x0, PANEL.y1 - PANEL.y0, 0.04, basaltTop, 0, PANEL.y0, SCALE_Z - 0.02);
  }
  rig.sign(g, PANEL.x1 - PANEL.x0, PANEL.y1 - PANEL.y0, scaleFace(ctx), { ppm: PPM.scale, x: 0, y: (PANEL.y0 + PANEL.y1) / 2, z: SCALE_Z + 0.0015, emissive: day ? 0.2 : 0.7 });

  // The vessels.
  const glass = new THREE.MeshStandardMaterial({ color: rig.color(day ? ui.bg : ui.ink), transparent: true, opacity: day ? 0.1 : 0.1, roughness: 0.06, metalness: 0, envMapIntensity: 2.2, depthWrite: false, side: THREE.DoubleSide });
  const rim = rig.lit(day ? ui.lineBright : ui.inkDim, day ? 1 : 0.55);
  const puck = rig.stone(palette.stone.seam, { rough: 0.5 });
  const liquidTex = rig.canvasTex(8, 256, liquidFace(palette));
  const k = day ? 0.95 : 0.55;                                            // liquid strength: glows by night, holds colour by day
  const liquidSide = new THREE.MeshBasicMaterial({ map: liquidTex, color: new THREE.Color(k, k, k), toneMapped: false });
  const liquidTop = rig.lit(role.fire, day ? 0.95 : 0.8);
  const fire = rig.color(role.fire);
  const LEVEL = { rest: day ? 0.85 : 0.6, lit: day ? 1.25 : 1.5, h: 0.007, grow: 1.7 };  // level line strength, height, and its growth when lit
  const PLATE = { rest: day ? 0.22 : 0.8, lit: day ? 0.36 : 1.05 };                      // label face self light
  const vessels = rows.map((r, i) => {
    const x = vesselX(i, rows.length);
    if (vesselModel) {
      const stone = vesselModel.clone();
      stone.position.set(x, BENCH.h, VZ);
      g.add(stone);
    } else {
      rig.cyl(g, VR + 0.035, VR + 0.045, 0.05, puck, x, BENCH.h, VZ, 40);
    }
    const h = (r.depth / 100) * FULL;
    const liquid = rig.cyl(g, VR - 0.012, VR - 0.012, h, [liquidSide, liquidTop, liquidTop], x, Y0, VZ, 40);
    liquid.renderOrder = 1;
    const tube = rig.cyl(g, VR, VR, FULL + 0.1, glass, x, Y0 - 0.005, VZ, 48);
    tube.renderOrder = 3;
    if (!vesselModel) {
      for (const y of [Y0 - 0.002, Y0 + FULL + 0.095]) {
        const ring = new THREE.Mesh(new THREE.TorusGeometry(VR, 0.0035, 6, 64), rim);
        ring.rotation.x = Math.PI / 2;
        ring.position.set(x, y, VZ);
        g.add(ring);
      }
    }
    // The label plate: sloped toward the visitor on a small stone wedge at the bench's front.
    const lg = new THREE.Group();
    lg.position.set(x, BENCH.h + 0.08, BENCH.z + 0.25);
    lg.rotation.x = 0.62;
    g.add(lg);
    if (!benchModel) rig.box(g, 0.5, 0.075, 0.06, basaltTop, x, BENCH.h, BENCH.z + 0.18);  // the wedge's back support (the model has a sloped rest)
    rig.box(lg, 0.58, 0.016, 0.22, basaltTop, 0, -0.016, 0);
    const label = rig.sign(lg, PLATE_W, 0.2, labelFace(ctx, r), { ppm: PPM.label, y: 0.0012, rx: -Math.PI / 2, emissive: PLATE.rest });
    // The vessel's level line on the scale, either side of its glass.
    const line = new THREE.Mesh(new THREE.PlaneGeometry(0.52, LEVEL.h), rig.lit(role.fire, LEVEL.rest));
    line.position.set(x, levelY(r.depth), SCALE_Z + 0.003);
    g.add(line);
    return { lg, rest: lg.position.clone(), label, line, now: 0 };
  });

  // A pointed row: its plate rises along its own normal (up and toward the visitor) and its face
  // brightens; its level line brightens and thickens. Every other row eases back to rest.
  const normal = new THREE.Vector3(0, Math.cos(0.62), Math.sin(0.62));
  const show = (v, k) => {
    v.lg.position.copy(v.rest).addScaledVector(normal, LIFT * k);
    v.label.material.emissiveIntensity = PLATE.rest + (PLATE.lit - PLATE.rest) * k;
    v.line.material.color.copy(fire).multiplyScalar(LEVEL.rest + (LEVEL.lit - LEVEL.rest) * k);
    v.line.scale.y = 1 + (LEVEL.grow - 1) * k;
    v.now = k;
  };
  let at = -1;
  let stop = null;
  const update = (state, instant = false) => {
    const next = rowOf(state, rows.length);
    if (next === at) return;
    at = next;
    const from = vessels.map((v) => v.now);
    const to = vessels.map((v, i) => (i === next ? 1 : 0));
    stop?.();
    const step = (t) => vessels.forEach((v, i) => show(v, from[i] + (to[i] - from[i]) * t));
    stop = instant ? (step(1), null) : ease(ctx, EASE_MS, step);
  };
  g.userData.update = (state) => update(state);
  update(ctx.state, true);

  // The headline on the back wall, and the section's mono label above it. Flat signs, no frame.
  // Hidden while the document camera is on this station, where the page beside the frame carries
  // the same words; the engine toggles them, so walk mode still reads them.
  const head = content.skills.headline;
  const docHidden = new THREE.Group();
  docHidden.userData.docHide = true;
  g.add(docHidden);
  rig.sign(docHidden, 4.4, 0.6, (c, w, h) => {
    rig.pivotLine(c, head, w / 2, h * 0.74, { px: Math.round(h * 0.7), align: 'center', ink: ui.ink, pivot: ui.accent });
  }, { ppm: PPM.wall, glow: true, y: 3.22, z: BACK + 0.012 });
  rig.sign(docHidden, 4.4, 0.12, (c, w, h) => {
    rig.text(c, '// ' + content.skills.label, w / 2, h * 0.72, { font: rig.font('mono', Math.round(h * 0.6), { weight: 500 }), color: ui.inkMute, align: 'center', track: (h * 0.05).toFixed(1) + 'px' });
  }, { ppm: PPM.wall, glow: true, y: 3.68, z: BACK + 0.012 });

  // The breathing aura behind the vessels (still here): fire at the heart, a violet outer band.
  rig.glow(g, role.violet, 5.2, 0, 1.4, BACK + 0.3, day ? 0.05 : 0.14);
  rig.glow(g, role.fire, 2.8, 0, 1.6, BACK + 0.35, day ? 0.04 : 0.12);
  return g;
}
