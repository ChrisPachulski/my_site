// Station contact: Contact, "the mailbox", in the SE bay beside the door. The section's real words
// (the headline with its violet pivot, the lede, the three contact facts) fill the upper back wall,
// and under them one wide mail slot is the subject: the "same mailbox" made physical. The compact
// showcase card stands beside it on a plinth, and the bay's right wall carries a quiet framed panel
// where the DOM form docks in walk mode.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates, cams (at least walk and
// close), notes { see, input, modelled, content, fallback }. ctx = { THREE, rig, palette, mode,
// content, landings, anchor, asset, texture, shell }. hero replaces this station's default hero
// lights. Local frame: the bay mouth's centre on the floor, the back wall at z = -3.5, the side
// walls at x = -2.5 and 2.5, the visitor at +z, x to the visitor's right.
import { drawFace, drawBack, loadArt, cardSlab } from './_cardface.js';
import { LIMITS } from '../content.js';

export const id = 'contact';

// Input (SPEC.md, the bridge): the engine calls group.userData.update(state) with the contact state
// as the page emits it, { focus, sent }, on every change and once after the room is built. While the
// form has focus the dock's four corner brackets light violet; when a message is sent a letter drops
// in front of the slot and slides into its throat, then is gone. Each eases through
// ctx.tween(ms, step); the same state twice does not restart it.
const FOCUS_MS = 180;
const LETTER_MS = 320;

const BACK = -3.5;                                     // the bay's back wall
const SIDE = 2.5;                                      // the bay's right wall
const SIGN_X = -2.3;                                   // left edge of the words
const SLOT_X = -0.75;                                  // centre of the slot plate
const SLOT_Y = 1.05;                                   // centre height of the throat
const CARD_X = 1.6;                                    // the compact card
const CW = 0.96;                                       // compact card, 5 : 7
const CH = 1.344;
const FACE_W = 540;                                    // its face and back: the close camera shows the card
const FACE_H = 756;                                    // 365 px tall at 1440 x 900, 730 device px at pixel ratio 2

export const cams = {
  walk: { pos: [0.1, 1.7, 4.2], look: [-0.1, 1.75, -2.2], fov: 50 },
  close: { pos: [-0.65, 2.05, 0.5], look: [-0.65, 2.05, -3.5], fov: 50 },
  // Document mode: the page carries the words (its own headline sits beside this frame), so the
  // wall sign is left out and the slot and the standing card are the subject in the left 42%,
  // seen from back on the bay's right; the dark right wall and the dimmed dock sit behind the copy.
  doc: { pos: [2.2, 1.5, 5.0], look: [3.5, 1.1, -4.5], fov: 45, side: 'left' },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// the desk, the chair, the card on its stand and the showcase (the hidden wall sign left out). A box in this station's frame.
export const subject = { min: [-2.2, 0, -3.51], max: [2.5, 2.6, -1] };

export const hero = [
  { kind: 'spot', role: 'violet', pos: [-0.6, 4.05, -0.6], target: [-0.7, 1.9, BACK], intensity: 70, angle: 0.72, penumbra: 0.9, distance: 10 },
  { kind: 'point', role: 'violet', pos: [SLOT_X, 0.55, -2.9], intensity: 3, distance: 2.5 },
  { kind: 'point', role: 'violet', pos: [CARD_X - 0.3, 2.6, -2.0], intensity: 3, distance: 3.5 },
];

export const notes = {
  see: 'The bay beside the door is one mailbox: "Let\'s go." with go. as the violet pivot, the lede and the email, LinkedIn and GitHub lines across the back wall, and under them a wide lit mail slot with the email cut beneath it. The compact showcase card stands beside the slot; the right wall holds an empty framed panel where the form will dock.',
  input: 'Click the slot (or press F) and the real DOM contact form docks into the framed panel on the right wall, its brackets lighting violet; click the card and it flips to its ring-and-gem back.',
  modelled: 'In Blender: the slot plate with its recessed throat and lip, the card plinth with a slot for the card, the docking frame\'s four corner brackets. The words, both card faces and the form\'s hairline layout are canvas textures.',
  content: 'Sections.jsx Contact through content.json: the headline, the lede, pachun95@gmail.com, in/chris-pachulski, github.com/ChrisPachulski; the card is MagicCardFace.jsx with the MagicShowcaseCard.jsx back.',
  fallback: 'The form stays the DOM form in every case; small screens and reduced motion see this frame as a still, and without WebGL the section is unchanged.',
};


export async function build(ctx) {
  const { THREE, rig, palette, mode, content } = ctx;
  const day = mode === 'day';
  const ui = palette.ui;
  const k = content.contact;
  const g = new THREE.Group();
  const zWall = BACK + 0.004;

  // The words, cut into the back wall as one flat sign: headline, lede, then the facts with mono
  // keys, as the section sets them.
  const SW = 3.3;
  const SH = 1.85;
  // Hidden while the document camera is on this station, where the page carries the same words;
  // the engine toggles it, so the other stations' doc frames (and walk mode) still see it.
  const docHidden = new THREE.Group();
  docHidden.userData.docHide = true;
  g.add(docHidden);
  rig.sign(docHidden, SW, SH, (c, w) => {
    const p = w / SW;
    rig.pivotLine(c, k.headline, 0, 0.5 * p, { px: Math.round(0.64 * p), ink: ui.ink, pivot: palette.role.violet });
    const lp = 0.112 * p;
    const lf = rig.font('sans', Math.round(lp));
    c.font = lf;
    let y = 0.8 * p;
    for (const line of rig.wrap(c, k.lede, w * 0.98)) {
      rig.text(c, line, 0, y, { font: lf, color: ui.inkDim });
      y += lp * 1.45;
    }
    y += 0.1 * p;
    for (const f of k.facts) {
      c.fillStyle = rig.alpha(ui.lineBright, 1);
      c.fillRect(0, y - 0.115 * p, w * 0.82, Math.max(2, 0.004 * p));
      rig.text(c, f.k.toUpperCase(), 0, y, { font: rig.font('mono', Math.round(0.066 * p), { weight: 500 }), color: ui.inkMute, track: (0.08 * 0.066 * p) + 'px' });
      rig.text(c, f.v, 0.62 * p, y, { font: rig.font('mono', Math.round(LIMITS.contact.valueEm * p), { weight: 500 }), color: ui.ink });
      y += 0.17 * p;
    }
  }, { ppm: 500, transparent: true, x: SIGN_X + SW / 2, y: 2.05 + SH / 2, z: zWall, emissive: day ? 0 : 0.35 });

  // The slot, the subject: a wide stone plate proud of the wall, a lip over a dark throat, violet
  // light inside it (lit from underneath, as the site's panels are), the email cut under it.
  // Modelled (world-models/mailslot.py): the throat cut 6.5 cm into the plate under a hood, the
  // light lying on its floor. Its stand-in: boxes for the plate, the throat, the lip and the light.
  const [slotModel, standModel] = await Promise.all([
    rig.loadModel?.('mailslot', { palette, rough: { trim: 0.75, seam: 1 }, strength: day ? 0.7 : 1.2 }) ?? null,
    rig.loadModel?.('cardstand', { palette, rough: { trim: 0.85 }, strength: day ? 0.4 : 0.8 }) ?? null,
  ]);
  const settle = (model) => model.traverse((o) => { if (o.isMesh) o.receiveShadow = true; });
  if (slotModel) {
    // The throat's liner takes the stand-in's throat colour, not the seam stone, so the slot reads
    // as an opening by day as well as by night.
    const liner = rig.stone(day ? ui.inkDim : ui.bg, { rough: 1, ao: true });
    slotModel.traverse((o) => { if (o.userData.paint === 'stone-seam') o.material = liner; });
    settle(slotModel);
    slotModel.position.set(SLOT_X, 0, BACK);
    g.add(slotModel);
  } else {
    const PW = 2.9;
    const plate = rig.stone(palette.stone.trim, { rough: 0.75 });
    const throat = rig.stone(day ? ui.inkDim : ui.bg, { rough: 1 });
    rig.box(g, PW, 0.72, 0.1, plate, SLOT_X, SLOT_Y - 0.42, BACK + 0.05);
    rig.box(g, 2.3, 0.13, 0.04, throat, SLOT_X, SLOT_Y - 0.065, BACK + 0.09);
    rig.box(g, 2.4, 0.03, 0.06, plate, SLOT_X, SLOT_Y + 0.065, BACK + 0.12);
    rig.box(g, 2.24, 0.016, 0.02, rig.lit(palette.role.violet, day ? 0.7 : 1.2), SLOT_X, SLOT_Y - 0.06, BACK + 0.112);
  }
  // Its type, tracking and width are the build's own numbers (LIMITS.contact in content.js), so the
  // check that the email fits and the label it checks cannot drift apart.
  const L = LIMITS.contact;
  rig.sign(g, L.slotRoom, 0.16, (c, w, h) => {
    const p = w / L.slotRoom;
    rig.text(c, k.facts[0].v, w / 2, h / 2, { font: rig.font('mono', Math.round(L.slotEm * p), { weight: 500 }), color: ui.inkDim, align: 'center', base: 'middle', track: (L.slotTrack * p) + 'px' });
  }, { ppm: 500, transparent: true, x: SLOT_X, y: SLOT_Y - 0.25, z: BACK + 0.1015, emissive: day ? 0 : 0.3 });

  // The compact showcase card on a plinth beside the slot, turned a little toward the door.
  // Modelled (world-models/cardstand.py): a foot, a shaft and a ledge the card stands in, turned
  // with the card. Its stand-in: a block with a violet strip on top.
  if (standModel) {
    settle(standModel);
    standModel.position.set(CARD_X, 0, -2.85);
    standModel.rotation.y = -0.3;
    g.add(standModel);
  } else {
    const plinth = rig.stone(palette.stone.trim, { rough: 0.85 });
    rig.box(g, 0.5, 0.9, 0.42, plinth, CARD_X, 0, -2.85);
    rig.box(g, 0.56, 0.014, 0.08, rig.lit(palette.role.violet, day ? 0.4 : 0.8), CARD_X, 0.9, -2.85);
  }
  const art = await loadArt(ctx);
  const faceTex = rig.canvasTex(FACE_W, FACE_H, (c, w, h) => drawFace(c, w, h, { rig, content, art, palette }));
  const backTex = rig.canvasTex(FACE_W, FACE_H, (c, w, h) => drawBack(c, w, h, { rig, palette }));
  const card = day                                                       // by day a printed card, lit by the sun
    ? cardSlab(THREE, rig, CW, CH, 0.02, { faceTex, backTex, emissive: 0, albedo: 1, rough: 0.85, edge: palette.ui.bgElev })
    : cardSlab(THREE, rig, CW, CH, 0.02, { faceTex, backTex, emissive: 0.5, albedo: 0.5, rough: 0.7 });
  card.group.position.set(CARD_X, 0.914 + CH / 2, -2.85);
  card.group.rotation.y = -0.3;
  g.add(card.group);

  // The dock, on the bay's right wall: a dark panel framed by four corner brackets, the form's
  // fields and its button drawn in hairline where the DOM form will sit. Quiet at rest (the halo
  // earns the click, not idle): the brackets light violet only when the slot is clicked.
  const DW = 1.7;
  const DH = 2.0;
  rig.sign(g, DW, DH, (c, w, h) => {
    const p = w / DW;
    c.fillStyle = rig.alpha(day ? ui.bgElev : ui.bgCard, day ? 0.9 : 0.85);
    c.fillRect(0, 0, w, h);
    c.strokeStyle = rig.alpha(ui.lineBright, 1);
    c.lineWidth = 0.008 * p;
    const b = 0.16 * p;
    const m = 0.012 * p;
    c.beginPath();
    c.moveTo(m, m + b); c.lineTo(m, m); c.lineTo(m + b, m);
    c.moveTo(w - m - b, m); c.lineTo(w - m, m); c.lineTo(w - m, m + b);
    c.moveTo(w - m, h - m - b); c.lineTo(w - m, h - m); c.lineTo(w - m - b, h - m);
    c.moveTo(m + b, h - m); c.lineTo(m, h - m); c.lineTo(m, h - m - b);
    c.stroke();
    c.lineWidth = 0.004 * p;
    const x = 0.16 * p;
    const fw = w - 0.32 * p;
    [[0.24, 0.15], [0.56, 0.15], [0.88, 0.5]].forEach(([y, fh]) => {
      c.strokeRect(x, y * p, fw, fh * p);
      c.fillStyle = rig.alpha(ui.lineBright, 1);
      c.fillRect(x, (y - 0.07) * p, 0.18 * p, 0.014 * p);
    });
    c.strokeRect(x, 1.56 * p, 0.7 * p, 0.16 * p);
  }, { ppm: 360, x: SIDE - 0.004, y: 0.6 + DH / 2, z: -1.85, ry: -Math.PI / 2, emissive: day ? 0 : 0.2 });

  // The brackets lit, over the dock's own, shown only while the form has focus: four flat L
  // shapes in one geometry, in place of a second full-size canvas that held four strokes.
  const arm = 0.16;                                                    // each bracket's arm, metres
  const inset = 0.012;                                                 // from the dock's edge to the stroke's centre
  const half = (day ? 0.02 : 0.012) / 2;                               // half the stroke
  const corners = [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(([sx, sy]) => {
    const x0 = sx * (DW / 2 - inset);
    const y0 = sy * (DH / 2 - inset);
    const at = (a, b) => new THREE.Vector2(x0 - sx * a, y0 - sy * b);  // a, b: inward along x and y
    return new THREE.Shape([at(-half, -half), at(arm, -half), at(arm, half), at(half, half), at(half, arm), at(-half, arm)]);
  });
  const lit = new THREE.Mesh(new THREE.ShapeGeometry(corners), rig.lit(palette.role.violet, 1, { opacity: 0 }));
  lit.position.set(SIDE - 0.007, 0.6 + DH / 2, -1.85);
  lit.rotation.y = -Math.PI / 2;
  lit.visible = false;
  g.add(lit);

  // The letter: an envelope of card stock, its flap's fold a violet hairline, that comes down
  // tipped toward the visitor, lies flat at the throat and slides in edge first.
  const letter = new THREE.Group();
  letter.add(new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.006, 0.34), rig.stone(day ? ui.bgCard : ui.ink, { rough: 0.9 })));
  const fold = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.002, 0.008), rig.lit(palette.role.violet, day ? 0.7 : 1));
  fold.position.set(0, 0.004, 0.02);
  letter.add(fold);
  letter.visible = false;
  g.add(letter);
  const at = (t) => {
    const drop = Math.min(1, t / 0.5);
    const push = Math.max(0, (t - 0.5) / 0.5);
    letter.position.set(SLOT_X, SLOT_Y + 0.4 * (1 - drop) ** 2, BACK + 0.32 - 0.36 * push);
    letter.rotation.x = 0.9 * (1 - drop);
    letter.visible = t > 0 && t < 1;
  };

  const now = { focus: 0, letter: 0, sent: false };
  const running = {};
  const target = {};
  const go = (key, to, ms, apply) => {
    if (target[key] === to) return;                                   // the same state again: the move runs on
    target[key] = to;
    running[key]?.();
    const from = now[key];
    const step = (k) => { now[key] = from + (to - from) * k; apply(now[key]); };
    running[key] = ctx.tween ? ctx.tween(ms, step) : step(1);
  };
  const glow = (v) => {
    lit.material.opacity = v;
    lit.visible = v > 0.001;
  };
  g.userData.update = (state) => {
    const s = state ?? {};
    if (s.focus !== undefined) go('focus', s.focus ? 1 : 0, FOCUS_MS, glow);
    // The letter goes once, when sent turns true; the same state again (the whole snapshot is
    // passed on every change) does not post it twice.
    if (s.sent !== undefined && !!s.sent !== now.sent) {
      now.sent = !!s.sent;
      running.letter?.();
      now.letter = 0;
      delete target.letter;
      if (now.sent) go('letter', 1, LETTER_MS, at);
      else at(0);
    }
  };
  return g;
}
