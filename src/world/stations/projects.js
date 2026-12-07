// Station projects: Projects, "the vault", in the N bay behind the card.
//
// The back wall of the bay is one dark vault panel carrying four racks, one per category in the
// site's own order (Founded, IC work, Consulting, Open source), each with a mono label and its
// count. Thirteen project cards (0.5 x 0.7 slabs) stand on the racks in PROJECTS order, each
// face showing its index, real title and tag. The first project is pulled out of its rack (its
// slot is left as a violet outline) and lies enlarged on a stone lectern on the bay's centre
// line, far enough from both side walls that the floor's light slots stay out of its own view,
// carrying its challenge, approach and four metrics, as the site's expanded project row does.
//
// Contract: id, build(ctx) resolving to a THREE.Group in local coordinates (its userData.update(state)
// takes the page's input, see "input state" below), cams (walk, close, pulled, doc), notes, hero
// (this station's own lights). The bay mouth is z = 0, the back wall
// z = -3.5, the bay 5 wide and 4.2 high; the visitor stands at +z.

import { LIMITS } from '../content.js';

export const id = 'projects';

// The pulled card stands on the lectern at SLOPE from the horizontal, tilted up toward the bay
// mouth so a visitor walking past at eye height 1.7 reads it without looking down (SPEC: reading
// surfaces face the walker). Its top stops at TOP so that, seen from the mouth, it stays below the
// lower rack ledge behind it.
const SLOPE = (60 * Math.PI) / 180;
const TOP = 1.8;
// Enlarged 2x; z is the card's centre.
const PULL = { w: 1.0, h: 1.4, x: 0, z: -0.8 };
// Its foot, on the lectern's ledge.
PULL.front = TOP - PULL.h * Math.sin(SLOPE);
const PULL_C = [PULL.x, PULL.front + (PULL.h / 2) * Math.sin(SLOPE), PULL.z];
// A camera at eye height, d from the card's centre, in the plane through the bay's axis.
const atEye = (d, eye = 1.7) => [PULL.x, eye, +(PULL.z + Math.sqrt(d * d - (eye - PULL_C[1]) ** 2)).toFixed(3)];

export const cams = {
  walk: { pos: [0, 1.7, 3.4], look: [0, 2.1, -2.6], fov: 52 },
  close: { pos: [0, 2.75, -0.3], look: [0, 2.75, -3.4], fov: 46 },
  // A visitor's view of the standing card, at eye height, 1.6 m from its centre.
  pulled: { pos: atEye(1.6), look: PULL_C, fov: 50 },
  // Document mode: from the left of the mouth, so the vault and the standing card land in the
  // right of the frame and the slit windows stay out of it. The page beside it carries the
  // section's own headline, so the headline sign is hidden for this view.
  doc: { pos: [-1.75, 1.65, 3], look: [-2.875, 1.9, -3.5], fov: 58, side: 'right', hide: ['headline'] },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// the two racks on the back wall (below the hidden headline) and the lectern. A box in this station's frame.
export const subject = { min: [-2.35, 0, -3.5], max: [2.35, 3.58, -0.31] };

export const notes = {
  see: 'The vault: thirteen project cards standing in four racks by category on the back wall, each with its title and tag, and the first project pulled out and stood on a stone lectern, tilted up toward the visitor, with its challenge, approach and numbers.',
  input: 'Pointing at a card lifts it a few centimetres and lights its rack label; a click pulls it onto the lectern (the last one slides home), and F opens the full project row.',
  modelled: 'The vault panel with its four rack ledges, one card slab reused thirteen times, and the lectern wedge; card faces, rack labels and the open card are canvas textures drawn from the site data.',
  content: 'Sections.jsx PROJECTS and CATEGORIES: Founded (1), IC work (4), Consulting (1), Open source (7); each card its index, title and tag; the pulled card its challenge, approach and four metrics.',
  fallback: 'The Projects section unchanged, rows and expandable detail; the still frame shows the vault with the lectern card.',
};

// Hero light: a violet wash down the vault panel and a tighter violet spot on the lectern,
// replacing the default bay pair (whose low point light would sit behind the lectern).
export const hero = [
  { kind: 'spot', role: 'violet', pos: [0, 4.05, 0.2], target: [0, 2.3, -3.4], intensity: 80, angle: 0.72, penumbra: 0.95, distance: 12 },
  { kind: 'spot', role: 'violet', pos: [0, 3.9, 0.9], target: PULL_C, intensity: 12, angle: 0.36, penumbra: 0.9, distance: 9 },
];

// ---- layout ----

// The rack sizes come from LIMITS (src/world/content.js), which the build checks the data against.
const RACK = LIMITS.lecternRack;
const CARD = { w: RACK.card, h: 0.7, t: 0.03, lean: 0.1, res: 720 };  // rack cards, lean in radians; res: px a metre the close camera needs at 2x
const GAP = RACK.gap;                                                // between cards in a rack
const RACK_PAD = RACK.pad;                                           // ledge overhang past the cards
const PANEL = { w: RACK.lowTierWidth, h: 4.12, d: 0.08, z: -3.5 };   // the vault panel on the back wall
const LEDGE = { d: 0.26, h: 0.13 };                                  // rack ledge depth, lip height
const TIERS = { low: 1.98, high: 2.88 };                             // ledge tops, raised clear of the standing card
const BETWEEN = RACK.between;                                        // gap between racks on one tier

// ---- input state (Phase 2) ----
//
// The page emits { category, hover, open } for this station (SPEC, Phase 2, the bridge table); the
// engine calls group.userData.update(state) on change. category lights that rack; hover lifts that
// card a few centimetres and lights its rack label; open flies that card onto the lectern while the
// one there flies home. With open null the lectern keeps the first project, as storyboarded.
// Projects carry no slug in the site data, so a project's key is its title in kebab case; the
// title itself is accepted too.

const LIFT = { y: 0.04, z: 0.03 };    // a hovered card rises and leans out
const ARC = 1.3;                      // the flight's rise, clear of the lectern wedge
const MS = { fly: 320, light: 200 };  // tween lengths (SPEC: 180 to 320 ms)

const kebab = (s) => String(s).toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
const lerp = (a, b, t) => a + (b - a) * t;

function findProject(list, key) {
  if (key === null || key === undefined || key === '') return -1;
  const k = kebab(key);
  return list.findIndex((p) => p.title === key || kebab(p.title) === k);
}

// One tween at a time per station: through the engine's helper (ctx.tween, or opts.tween from a
// harness; opts.tween null lands at once), called as tween(ms, step) with step(k) for k rising to 1,
// already eased, and returning a cancel function; without one the state lands at once.
function runner(ctx) {
  let cancel = null;
  return (ms, step, opts) => {
    if (cancel) cancel();
    cancel = null;
    const tween = opts && 'tween' in opts ? opts.tween : ctx.tween;
    if (typeof tween !== 'function') {
      step(1);
      return;
    }
    const c = tween(ms, step);
    cancel = typeof c === 'function' ? c : null;
  };
}


// ---- models (world-models/) ----
//
// The station's props, modelled in Blender: the lectern (vault-lectern). Each is loaded once through
// rig.loadModel and repainted here by material name for this register (world-models/README.md);
// a model that does not load (or a runtime without loadModel) leaves its code-built stand-in.

async function models(rig, names) {
  if (typeof rig.loadModel !== 'function') return names.map(() => null);
  return Promise.all(names.map((name) => Promise.resolve().then(() => rig.loadModel(name)).catch(() => null)));
}

// One material per model material name, made on first use: stone-<key> is the stone (or, for the
// keys in surface, that site colour) with the baked occlusion, lit-<key> the self-lit role colour.
function painter(rig, p, o) {
  const made = {};
  return (name) => {
    if (!made[name]) {
      const [kind, key] = name.split('-');
      made[name] = kind === 'lit'
        ? rig.lit(p.role[key], o.strength)
        : rig.stone(o.surface?.[key] ?? p.stone[key], { rough: o.rough, ao: true });
    }
    return made[name];
  };
}

// A model's meshes repainted, as a copy to place.
function placed(model, paint) {
  const copy = model.clone();
  copy.traverse((m) => {
    if (!m.isMesh) return;
    m.userData.paint ??= m.material.name;
    m.material = paint(m.userData.paint);
  });
  return copy;
}

// ---- canvas helpers (local to this station) ----

// Wrap string in role at the largest px from start down to min that fits maxLines lines of maxW.
function fitWrap(rig, g, string, role, maxW, maxLines, start, min, o = {}) {
  for (let px = start; px >= min; px -= 1) {
    g.font = rig.font(role, px, o);
    const lines = rig.wrap(g, string, maxW);
    if (lines.length <= maxLines) return { px, lines };
  }
  g.font = rig.font(role, min, o);
  return { px: min, lines: rig.wrap(g, string, maxW) };
}

// Draw a mono label in the site's label form: uppercase, tracked 0.08em.
function label(rig, g, string, x, y, px, color, o = {}) {
  return rig.text(g, string.toUpperCase(), x, y, { font: rig.font('mono', px, { weight: o.weight ?? 500 }), color, track: (px * 0.08).toFixed(1) + 'px', align: o.align });
}

function hairline(g, x0, x1, y, color, w = 2) {
  g.fillStyle = color;
  g.fillRect(x0, y, x1 - x0, w);
}

// A printed face: lit like the stone it is drawn on, with a faint self light that carries only the
// ink. Accent marks (violet labels, pivot words, the stamp) are left out of the self light, so they
// read as print under the station's light and stay below the bloom's colour threshold.
function inkOnly(rig, p, k = 0.82) {
  const dim = (c) => rig.mix(c, p.ui.bg, k);
  return { ...p, ui: { ...p.ui, accent: dim(p.ui.accent) }, role: { ...p.role, violet: dim(p.role.violet), stamp: dim(p.role.stamp) } };
}

function printSign(ctx, parent, w, h, face, o = {}) {
  const { THREE, rig, palette: p } = ctx;
  // ppm is the face's layout scale (its type sizes are in those pixels); res is the pixel density
  // the canvas is drawn at, what the sign's closest camera needs, the layout scaled to it.
  const ppm = o.ppm ?? 200;
  const res = Math.min(ppm, o.res ?? ppm);
  const cw = Math.max(2, Math.round(w * res));
  const ch = Math.max(2, Math.round(h * res));
  const k = res / ppm;
  const at = (draw) => (g, pw, ph) => {
    g.scale(k, k);
    draw(g, pw / k, ph / k);
  };
  // At night the accents are printed a shade deeper, as ink under a strong light rather than lamps.
  const map = rig.canvasTex(cw, ch, at(face(ctx.mode === 'night' ? inkOnly(rig, p, 0.45) : p)));
  // The face lights itself from its own map: no second canvas.
  const glowMap = o.emissive ? map : null;
  const material = new THREE.MeshStandardMaterial({ map, roughness: 0.9, metalness: 0, transparent: !!o.transparent, emissive: new THREE.Color(1, 1, 1), emissiveMap: glowMap, emissiveIntensity: o.emissive ?? 0, polygonOffset: true, polygonOffsetFactor: -2 });
  if (!glowMap) material.emissive.setRGB(0, 0, 0);
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material);
  mesh.position.set(o.x ?? 0, o.y ?? 0, o.z ?? 0);
  parent.add(mesh);
  return mesh;
}

// ---- the faces ----

function rackCardFace(rig, p, project, index, rackLabel) {
  return (g, w, h) => {
    const ui = p.ui;
    g.fillStyle = ui.bgCard;
    g.fillRect(0, 0, w, h);
    const m = w * 0.085;
    label(rig, g, String(index + 1).padStart(2, '0') + '.', m, m + 22, 24, ui.inkMute);
    label(rig, g, rackLabel, w - m, m + 22, 17, p.role.violet, { align: 'right' });
    hairline(g, m, w - m, m + 44, ui.lineBright);
    const t = fitWrap(rig, g, project.title, 'serif', w - 2 * m, 4, 58, 34);
    t.lines.forEach((line, i) => rig.text(g, line, m, m + 50 + t.px * 1.12 + i * t.px * 1.06, { font: rig.font('serif', t.px), color: ui.ink }));
    const tag = fitWrap(rig, g, project.tag, 'mono', w - 2 * m, 2, 19, 14);
    const tagTop = h - m - (tag.lines.length - 1) * tag.px * 1.35;
    hairline(g, m, w - m, tagTop - tag.px - 18, ui.line);
    tag.lines.forEach((line, i) => rig.text(g, line, m, tagTop + i * tag.px * 1.35, { font: rig.font('mono', tag.px), color: ui.inkDim }));
  };
}

function pulledFace(rig, p, mode, project, index, rackLabel) {
  return (g, w, h) => {
    const ui = p.ui;
    g.fillStyle = ui.bgElev;
    g.fillRect(0, 0, w, h);
    const m = 70;
    const inner = w - 2 * m;
    let y = m + 30;
    label(rig, g, String(index + 1).padStart(2, '0') + '.', m, y, 30, ui.inkMute);
    label(rig, g, rackLabel, w - m, y, 26, p.role.violet, { align: 'right' });
    y += 26;
    hairline(g, m, w - m, y, ui.lineBright, 3);
    const title = fitWrap(rig, g, project.title, 'serif', inner, 2, 76, 52);
    y += 22;
    title.lines.forEach((line) => { y += title.px * 1.05; rig.text(g, line, m, y, { font: rig.font('serif', title.px), color: ui.ink }); });
    y += 44;
    label(rig, g, project.tag, m, y, 24, ui.inkDim);
    // Challenge and Approach share one body size, the largest that leaves room for the metrics.
    const metricsH = 400;
    const room = h - m - metricsH - (y + 40);
    let body = 34;
    let ch;
    let ap;
    for (; body >= 22; body -= 1) {
      g.font = rig.font('sans', body);
      ch = rig.wrap(g, project.challenge, inner);
      ap = rig.wrap(g, project.solution, inner);
      const need = 2 * (body * 2.6) + (ch.length + ap.length) * body * 1.42;
      if (need <= room) break;
    }
    const lead = body * 1.42;
    for (const [head, lines] of [['Challenge', ch], ['Approach', ap]]) {
      y += body * 2.1;
      label(rig, g, head, m, y, 22, ui.inkMute);
      y += body * 0.5;
      for (const line of lines) { y += lead; rig.text(g, line, m, y, { font: rig.font('sans', body), color: ui.inkDim }); }
    }
    // By the numbers: the site's 2 x 2 grid on hairlines, values in the accent.
    const top = h - m - metricsH + 40;
    label(rig, g, 'By the numbers', m, top, 22, ui.inkMute);
    const gx = m;
    const gy = top + 22;
    const cw = inner / 2;
    const chh = (h - m - gy) / 2;
    g.fillStyle = ui.line;
    g.fillRect(gx, gy, inner, 2 * chh);
    project.metrics.forEach((k, i) => {
      const cx = gx + (i % 2) * cw;
      const cy = gy + Math.floor(i / 2) * chh;
      g.fillStyle = ui.bg;
      g.fillRect(cx + 1.5, cy + 1.5, cw - 3, chh - 3);
      const night = mode === 'night';
      const vRole = night ? 'display' : 'serif';
      const vpx = rig.fitPx(g, k.v, cw - 60, night ? 56 : 72, vRole);
      rig.text(g, k.v, cx + 30, cy + 28 + vpx * 0.8, { font: rig.font(vRole, vpx), color: ui.accent });
      const kpx = rig.fitPx(g, k.k.toUpperCase(), cw - 60, 21, 'mono', { weight: 500, track: '1.7px' });
      label(rig, g, k.k, cx + 30, cy + chh - 30, kpx, ui.inkMute);
    });
  };
}

// A rack's label on the ledge front: the category in ink, its count in violet. lit prints the same
// words all in violet on a clear sheet, laid over the ink one when the rack is lit.
function rackLabelFace(rig, p, cat, lit = false) {
  return (g, w, h) => {
    if (!lit) {
      g.fillStyle = p.ui.bgElev;
      g.fillRect(0, 0, w, h);
    }
    const px = Math.round(h * 0.42);
    const x = Math.round(h * 0.32);
    const wl = label(rig, g, cat.label, x, h * 0.66, px, lit ? p.role.violet : p.ui.ink);
    rig.text(g, '(' + cat.count + ')', x + wl + px * 0.6, h * 0.66, { font: rig.font('mono', px, { weight: 500 }), color: p.role.violet });
  };
}

// ---- build ----

export async function build(ctx) {
  const { THREE, rig, palette: p, mode, content } = ctx;
  const g = new THREE.Group();
  const day = mode === 'day';
  const { categories, list } = content.projects;
  const [lecternModel] = await models(rig, ['vault-lectern']);
  const paint = painter(rig, p, { rough: 0.85, strength: day ? 0.6 : 0.9 });
  if (list.length !== categories.reduce((a, c) => a + c.count, 0)) throw new Error('projects: category counts do not add up to the project list');

  const panelMat = rig.stone(p.stone.seam, { rough: 0.9 });
  const ledgeMat = rig.stone(p.stone.trim, { rough: 0.85 });
  const cardMat = rig.stone(p.ui.bgCard, { rough: 0.8 });
  const lecternMat = rig.stone(p.stone.trim, { rough: 0.9 });
  const hair = rig.lit(p.role.violet, day ? 0.9 : 0.75);
  const ghost = rig.lit(p.role.violet, day ? 0.8 : 0.55);
  // Self light per mode, at rest and lit: rack labels, rack card faces, the rack's hairline, the
  // wash's peak opacity. By day the violet label carries no self light: on paper it would wash out.
  const LIT = day
    ? { label: [0.1, 0.34], card: [0.12, 0.24], hair: [0.9, 1.0], wash: 0.3 }
    : { label: [0.35, 0.8], card: [0.42, 0.62], hair: [0.75, 0.95], wash: 0.42 };

  // The vault panel: one flat dark slab on the back wall, its foot on the bay's light slot.
  rig.box(g, PANEL.w, PANEL.h, PANEL.d, panelMat, 0, 0, PANEL.z + PANEL.d / 2 + 0.002);
  const face = PANEL.z + PANEL.d + 0.002;

  // The four racks: Founded, IC work, Consulting on the lower tier, Open source above.
  const width = (n) => n * CARD.w + (n - 1) * GAP + 2 * RACK_PAD;
  const low = categories.filter((c) => c.id !== 'open');
  const high = categories.filter((c) => c.id === 'open');
  const racks = [];
  const lay = (cats, top) => {
    const total = cats.reduce((a, c) => a + width(c.count), 0) + BETWEEN * (cats.length - 1);
    let x = -total / 2;
    for (const c of cats) {
      racks.push({ cat: c, x0: x, top });
      x += width(c.count) + BETWEEN;
    }
  };
  lay(low, TIERS.low);
  lay(high, TIERS.high);

  // The wash: a blurred rounded block of white, tinted violet by the material; added light at night,
  // a thin violet glaze on the paper stone by day.
  const washTex = rig.canvasTex(256, 256, (c, cw, ch) => {
    rig.blurred(c, 22, (g) => {
      g.fillStyle = '#ffffff';
      g.beginPath();
      g.roundRect(cw * 0.16, ch * 0.16, cw * 0.68, ch * 0.68, 24);
      g.fill();
    });
  });
  const washMat = new THREE.MeshBasicMaterial({ map: washTex, color: rig.color(p.role.violet), transparent: true, opacity: 0, depthWrite: false, toneMapped: false, blending: day ? THREE.NormalBlending : THREE.AdditiveBlending });

  // Every card is built in its rack, the one on the lectern included: open moves cards between the
  // rack and the lectern, so each also has its slot's outline, shown while the card is out.
  const cards = [];
  for (const r of racks) {
    const w = width(r.cat.count);
    const cx = r.x0 + w / 2;
    // The rack's ledge: code-built stone. The modelled bay and end (world-models/vault-rack*.py) lost
    // the side-by-side at the close camera (world-models/evidence/projects-close-*.png).
    rig.box(g, w, LEDGE.h, LEDGE.d, ledgeMat, cx, r.top - LEDGE.h, face + LEDGE.d / 2);
    r.hair = hair.clone();
    rig.bar(g, [r.x0 + 0.01, r.top + 0.003, face + LEDGE.d - 0.004], [r.x0 + w - 0.01, r.top + 0.003, face + LEDGE.d - 0.004], 0.006, r.hair);
    r.label = printSign(ctx, g, w, LEDGE.h, (pp) => rackLabelFace(rig, pp, r.cat), { ppm: 700, x: cx, y: r.top - LEDGE.h / 2, z: face + LEDGE.d + 0.002, emissive: LIT.label[0] });
    // The rack's light: its label again in violet over the ink one, and a soft violet wash on the
    // panel behind its cards; both fade in when the rack is lit.
    r.lit = printSign(ctx, g, w, LEDGE.h, (pp) => rackLabelFace(rig, pp, r.cat, true), { ppm: 700, x: cx, y: r.top - LEDGE.h / 2, z: face + LEDGE.d + 0.004, transparent: true, emissive: day ? 0 : LIT.label[1] });
    r.lit.material.opacity = 0;
    r.lit.visible = false;
    r.wash = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.3, CARD.h + 0.4), washMat.clone());
    r.wash.position.set(cx, r.top + CARD.h / 2 + 0.02, face + 0.004);
    r.wash.visible = false;
    g.add(r.wash);
    const members = list.map((project, index) => ({ project, index })).filter((m) => m.project.category === r.cat.id);
    if (members.length !== r.cat.count) throw new Error('projects: rack ' + r.cat.id + ' holds ' + members.length + ', content says ' + r.cat.count);
    members.forEach(({ project, index }, k) => {
      const x = r.x0 + RACK_PAD + CARD.w / 2 + k * (CARD.w + GAP);
      const z = face + 0.11;
      // The slot's outline, drawn in violet light on the panel while its card is out.
      const slot = new THREE.Group();
      const y0 = r.top + 0.004;
      const y1 = r.top + CARD.h;
      const zz = face + 0.006;
      const hw = CARD.w / 2;
      rig.bar(slot, [x - hw, y0, zz], [x + hw, y0, zz], 0.008, ghost);
      rig.bar(slot, [x - hw, y1, zz], [x + hw, y1, zz], 0.008, ghost);
      rig.bar(slot, [x - hw, y0, zz], [x - hw, y1, zz], 0.008, ghost);
      rig.bar(slot, [x + hw, y0, zz], [x + hw, y1, zz], 0.008, ghost);
      slot.visible = false;
      g.add(slot);
      const c = new THREE.Group();
      c.position.set(x, r.top, z);
      c.rotation.x = -CARD.lean;
      rig.box(c, CARD.w, CARD.h, CARD.t, cardMat, 0, 0, 0);
      const cardFace = printSign(ctx, c, CARD.w, CARD.h, (pp) => rackCardFace(rig, pp, project, index, r.cat.label), { ppm: 800, res: CARD.res, y: CARD.h / 2, z: CARD.t / 2 + 0.002, emissive: LIT.card[0] });
      g.add(c);
      cards[index] = { group: c, face: cardFace, slot, rack: r, rest: { pos: c.position.clone(), rotX: c.rotation.x } };
    });
  }

  // The headline across the top of the vault, the section's own words with its pivot.
  // Hidden while the document camera is on this station, where the page carries the same words;
  // the engine toggles it, so the other stations' doc frames (and walk mode) still see it.
  const docHidden = new THREE.Group();
  docHidden.userData.docHide = true;
  g.add(docHidden);
  printSign(ctx, docHidden, 4.3, 0.56, (pp) => (c, w, h) => {
    const px = rig.fitPx(c, content.projects.headline.text, w * 0.96, 120, 'serif');
    rig.pivotLine(c, content.projects.headline, w / 2, h * 0.56, { px, align: 'center', ink: pp.ui.ink, pivot: pp.role.violet });
    label(rig, c, '// ' + content.projects.label, w / 2, h * 0.92, Math.round(px * 0.3), pp.ui.inkMute, { align: 'center' });
  }, { ppm: 260, x: 0, y: 3.87, z: face + 0.003, transparent: true, emissive: day ? 0.1 : 0.4 });

  // The lectern: a stone desk whose sloped top carries the pulled card at SLOPE, with a ledge at
  // the card's foot and a lip along the ledge's front edge for the card to rest against. Modelled
  // (vault-lectern: a tray in the slope, a recessed front panel, a foot with the violet hairline); its
  // stand-in a plain wedge, the lip, and the hairline on the floor.
  const depth = PULL.h * Math.cos(SLOPE);
  // The card's lower edge.
  const zFoot = PULL.z + depth / 2;
  // The ledge's front edge.
  const zFront = zFoot + 0.09;
  const zBack = PULL.z - depth / 2 + 0.05;
  const yLedge = PULL.front - 0.02;
  const yBack = yLedge + (zFoot - zBack) * Math.tan(SLOPE);
  const shape = new THREE.Shape();
  // The profile in (-z, y).
  shape.moveTo(-zFront, 0);
  shape.lineTo(-zFront, yLedge);
  shape.lineTo(-zFoot, yLedge);
  shape.lineTo(-zBack, yBack);
  shape.lineTo(-zBack, 0);
  shape.lineTo(-zFront, 0);
  const lw = 1.1;
  if (lecternModel) {
    const desk = placed(lecternModel, paint);
    desk.position.set(PULL.x, 0, PULL.z);
    g.add(desk);
  } else {
    const geo = new THREE.ExtrudeGeometry(shape, { depth: lw, bevelEnabled: false });
    // Turns the shape's x back onto -z, the extrusion onto +x.
    geo.rotateY(Math.PI / 2);
    geo.translate(PULL.x - lw / 2, 0, 0);
    const lectern = new THREE.Mesh(geo, lecternMat);
    lectern.receiveShadow = true;
    g.add(lectern);
    rig.box(g, lw, 0.06, 0.03, lecternMat, PULL.x, yLedge, zFront - 0.015);
    rig.bar(g, [PULL.x - lw / 2, 0.012, zFront + 0.02], [PULL.x + lw / 2, 0.012, zFront + 0.02], 0.02, rig.lit(p.role.violet, day ? 0.6 : 0.9));
  }

  // The card on the lectern, enlarged, with its full detail. Its face is drawn the first time that
  // project comes to the lectern and kept.
  const pc = new THREE.Group();
  pc.position.set(PULL.x, PULL.front, zFoot);
  pc.rotation.x = -(Math.PI / 2 - SLOPE);
  const pcBox = rig.box(pc, PULL.w, PULL.h, 0.04, cardMat, 0, 0, -0.02);
  const edge = rig.lit(p.role.violet, day ? 0.9 : 0.6);
  // The expanded row's violet edge.
  rig.bar(pc, [-PULL.w / 2, 0.001, 0.004], [-PULL.w / 2, PULL.h, 0.004], 0.008, edge);
  g.add(pc);
  // At most FACES are kept, the least recently shown dropped (never the one on the lectern).
  const FACES = 2;
  const faces = new Map();
  let shown = -1;
  const drop = (i, m) => {
    pc.remove(m);
    m.geometry.dispose();
    m.material.map?.dispose();
    m.material.emissiveMap?.dispose();
    m.material.dispose();
    faces.delete(i);
  };
  const lecternFace = (index) => {
    if (faces.has(index)) {
      const kept = faces.get(index);
      faces.delete(index);
      faces.set(index, kept);
    } else {
      const project = list[index];
      const rack = categories.find((c) => c.id === project.category).label;
      // ppm keeps the face canvas 1104 px wide whatever the card's size, so its type sizes hold.
      const m = printSign(ctx, pc, PULL.w, PULL.h, (pp) => pulledFace(rig, pp, mode, project, index, rack), { ppm: 1104 / PULL.w, y: PULL.h / 2, z: 0.003, emissive: day ? 0.1 : 0.5 });
      // A face drawn after the build takes the sun's shadow as the engine set it on the build's own.
      m.receiveShadow = pcBox.receiveShadow;
      faces.set(index, m);
      for (const [i, old] of faces) if (faces.size > FACES && i !== index && i !== shown) drop(i, old);
    }
    return faces.get(index);
  };

  // A rack card's pose on the lectern: scaled to the lectern card, its face on the lectern card's
  // face plane (the local z axis of a card turned by rotX is (0, -sin, cos)).
  const LECT = { rotX: -(Math.PI / 2 - SLOPE), scale: PULL.w / CARD.w };
  LECT.pos = new THREE.Vector3(PULL.x, PULL.front, zFoot).add(new THREE.Vector3(0, -Math.sin(LECT.rotX), Math.cos(LECT.rotX)).multiplyScalar(0.003 - (CARD.t / 2 + 0.002) * LECT.scale));

  // The state, as numbers the tween moves: per card u (0 in its rack, 1 on the lectern) and h (the
  // hover lift); per rack cat (lit by category) and tag (its label lit by category or hover).
  const n = list.length;
  const now = { u: new Array(n).fill(0), h: new Array(n).fill(0), cat: racks.map(() => 0), tag: racks.map(() => 0) };
  const pose = () => {
    let held = -1;
    cards.forEach((c, i) => {
      const u = now.u[i];
      const lift = now.h[i] * (1 - u);
      c.group.position.lerpVectors(c.rest.pos, LECT.pos, u);
      c.group.position.y += ARC * Math.sin(Math.PI * u) + LIFT.y * lift;
      c.group.position.z += LIFT.z * lift;
      c.group.rotation.x = lerp(c.rest.rotX, LECT.rotX, u);
      c.group.scale.setScalar(lerp(1, LECT.scale, u));
      c.group.visible = u < 0.999;
      c.slot.visible = u > 0.001;
      if (u >= 0.999) held = i;
    });
    racks.forEach((r, j) => {
      r.label.material.emissiveIntensity = lerp(LIT.label[0], LIT.label[1], now.tag[j]);
      r.lit.material.opacity = now.tag[j];
      r.lit.visible = now.tag[j] > 0.001;
      r.wash.material.opacity = LIT.wash * now.cat[j];
      r.wash.visible = now.cat[j] > 0.001;
      r.hair.color.copy(rig.color(p.role.violet, lerp(LIT.hair[0], LIT.hair[1], Math.max(now.cat[j], now.tag[j]))));
    });
    cards.forEach((c) => { c.face.material.emissiveIntensity = lerp(LIT.card[0], LIT.card[1], now.cat[racks.indexOf(c.rack)]); });
    // The lectern card shows only while a card has landed; in flight the wedge is bare.
    pc.visible = held >= 0;
    for (const [i, m] of faces) m.visible = i === held;
    if (held >= 0) lecternFace(held).visible = true;
    shown = held;
  };
  const run = runner(ctx);
  // The same state twice must not restart a move (the engine's contract): a target already set is skipped.
  let target = null;
  const update = (state, opts) => {
    const st = state?.projects ?? state ?? {};
    const open = findProject(list, st.open);
    const held = open >= 0 ? open : 0;
    const hover = findProject(list, st.hover);
    const to = {
      u: list.map((_, i) => (i === held ? 1 : 0)),
      h: list.map((_, i) => (i === hover ? 1 : 0)),
      cat: racks.map((r) => (r.cat.id === st.category ? 1 : 0)),
      tag: racks.map((r) => (r.cat.id === st.category || (hover >= 0 && list[hover].category === r.cat.id) ? 1 : 0)),
    };
    const key = JSON.stringify(to);
    if (key === target) return;
    target = key;
    const from = { u: [...now.u], h: [...now.h], cat: [...now.cat], tag: [...now.tag] };
    const flies = to.u.some((u, i) => u !== from.u[i]);
    // The landing card's face is drawn before the tween starts, not inside one of its frames.
    if (flies) lecternFace(held);
    run(flies ? MS.fly : MS.light, (k) => {
      const e = Math.min(1, Math.max(0, k));
      for (const name of Object.keys(now)) now[name] = from[name].map((v, i) => lerp(v, to[name][i], e));
      pose();
    }, opts);
  };
  update(ctx.state, { tween: null });
  g.userData.update = update;

  return g;
}
