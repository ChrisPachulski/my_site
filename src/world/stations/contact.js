// Station contact: Contact, in the SE bay beside the door. The owner's card, large, lit and centred:
// it is the whole station, lit the way the hero card is (sapphire from its left, fire from its
// right, the dual aura behind it), over a violet ring on the floor that answers the page's form.
// No words: the page beside it carries every word of the section, and the room repeats none.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates, cams (at least walk and
// close), notes { see, input, modelled, content, fallback }. ctx = { THREE, rig, palette, mode,
// content, state, tween, landings, anchor, asset, texture, shell }. hero replaces this station's
// default hero lights. Local frame: the bay mouth's centre on the floor, the back wall at z = -3.5,
// the side walls at x = -2.5 and 2.5, the head at 4.2, the visitor at +z, x to the visitor's right.
import { drawFace, drawBack, loadArt, cardSlab } from './_cardface.js';

export const id = 'contact';

// Input (README, the bridge): the engine calls group.userData.update(state) with the contact state
// as the page emits it, { focus, sent, name, email, msg }, on every change and once after the room
// is built. The words themselves are never drawn: only how much has been typed counts.
//  - focus: the card comes a little toward the visitor;
//  - typing: the ring and the card's aura warm as the message grows;
//  - sent: the card turns once, showing its back, and settles, and one violet ring leaves the
//    pedestal's rim and fades as it spreads.
// Each eases through ctx.tween(ms, step); the same state twice does not restart it.
const LEAN_MS = 320;
const WARM_MS = 280;
const TURN_MS = 1400;
const PULSE_MS = 650;

// The card, at Magic proportions, and the way it faces: a slight three-quarter to the document
// camera (whose bearing round the bay's axis is A_CAM), as the hero card stands to its own.
const A_CAM = 0.27;
const YAW = A_CAM - 0.2;
const CARD = { w: 2.0, h: 2.8, t: 0.047, x: 0.32, y: 2.12, z: -0.9 };
const FACE_W = 1080;
const FACE_H = 1512;
const AURA_PPM = 54;

// A point given in the card's own frame (x to its left edge's right, z out of its face), in the
// station's frame.
const off = (x, y, z) => [CARD.x + x * Math.cos(YAW) + z * Math.sin(YAW), CARD.y + y, CARD.z - x * Math.sin(YAW) + z * Math.cos(YAW)];
const AT = [CARD.x, CARD.y, CARD.z];

export const cams = {
  walk: { pos: [0.2, 1.7, 4.4], look: AT, fov: 50 },
  close: { pos: [0.9, 2.0, 1.6], look: AT, fov: 50 },
  // Document mode: from the bay's mouth, a little under the card's centre; the page beside it
  // carries the words.
  doc: { pos: [1.5, 1.5, 3.4], look: AT, fov: 45, side: 'left' },
};

// What the document camera fits to the room side of the screen (engine.js fit()): the card, and
// nothing else (its aura left out, as the hero's is). The engine fits it beside the page's fade.
export const subject = [
  { min: [CARD.x - CARD.w / 2, CARD.y - CARD.h / 2, CARD.z - 0.05], max: [CARD.x + CARD.w / 2, CARD.y + CARD.h / 2, CARD.z + 0.05] },
];

// The hero card's lights (lights.js HERO.card), brought to this card's size and place: sapphire
// from its left and fire from its right. By day they are scaled far down (palette.light.hero) and
// build() adds the card's own paper-white key, which this list cannot carry per mode.
export const hero = [
  { kind: 'spot', role: 'sapphire', pos: off(-2.6, 1.0, 2.6), target: off(0, 0.4, 0), intensity: 80, angle: 0.29, penumbra: 0.8, distance: 5.6 },
  { kind: 'spot', role: 'fire', pos: off(2.6, 1.0, 2.6), target: off(0, 0.4, 0), intensity: 80, angle: 0.29, penumbra: 0.8, distance: 5.6 },
  { kind: 'point', role: 'violet', pos: [CARD.x, 0.3, CARD.z + 0.9], intensity: 1, distance: 3 },
];
const DAY_KEY = 73;                                       // candela: brings the art to the hero card's daylight level

export const notes = {
  see: 'The owner\'s card, large and centred in the bay, lit sapphire from one side and fire from the other in its Izzet aura, on a stone pedestal ringed in violet. Nothing else.',
  input: 'Focusing the page\'s contact form brings the card a little toward the visitor; typing warms the ring and the aura as the message grows; sending turns the card once, back and round to its face, and a ring pulses out from the pedestal. What is typed is never drawn.',
  modelled: 'In code: the card is the site\'s card slab with the hero card\'s aura behind it; the pedestal and ring are drums and a torus.',
  content: 'The card face and back from _cardface.js (MagicCardFace.jsx, MagicShowcaseCard.jsx).',
  fallback: 'The form stays the DOM form in every case; small screens and reduced motion see the room\'s still, and without WebGL the section is unchanged.',
};

export async function build(ctx) {
  const { THREE, rig, palette, mode, content } = ctx;
  const day = mode === 'day';
  const violet = palette.role.violet;
  const g = new THREE.Group();

  // The card stands on a turned stone pedestal, its foot in a slot: a drum from the floor, a cap
  // just under the card's edge, and the violet ring inlaid round the cap's rim, the ring that
  // answers the form. Without it the card hung in the air over a ring on the floor.
  const PED = { r: 0.72, top: CARD.y - CARD.h / 2 - 0.025 };
  const halo = { color: violet, strength: palette.light.halo * 1.2, height: 0.4 };
  const drum = rig.stone(day ? palette.stone.trim : palette.stone.seam, { rough: 0.7, halo });
  const capMat = rig.stone(palette.stone.trim, { rough: 0.9 });
  rig.cyl(g, PED.r + 0.1, PED.r + 0.1, 0.05, drum, CARD.x, 0, CARD.z, 48);
  rig.cyl(g, PED.r - 0.12, PED.r - 0.06, PED.top - 0.11, drum, CARD.x, 0.05, CARD.z, 48);
  rig.cyl(g, PED.r, PED.r - 0.02, 0.06, capMat, CARD.x, PED.top - 0.06, CARD.z, 48);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(PED.r + 0.004, 0.009, 8, 96), rig.lit(violet, day ? 0.8 : 0.4));
  ring.rotation.x = -Math.PI / 2;
  ring.position.set(CARD.x, PED.top - 0.012, CARD.z);
  g.add(ring);
  // Sending: one ring leaves the rim and fades as it spreads (pulse-to-confirm), hidden otherwise.
  const pulse = new THREE.Mesh(new THREE.TorusGeometry(PED.r + 0.004, 0.012, 8, 96), rig.lit(violet, day ? 1.2 : 1.6, { opacity: 0, additive: !day }));
  pulse.rotation.x = -Math.PI / 2;
  pulse.position.copy(ring.position);
  pulse.visible = false;
  g.add(pulse);

  // The card: by day a printed object under the key, at night carried on its own emission, as the
  // hero card is.
  const art = await loadArt(ctx);
  const faceTex = rig.canvasTex(FACE_W, FACE_H, (c, w, h) => drawFace(c, w, h, { rig, content, art, palette }));
  const backTex = rig.canvasTex(FACE_W, FACE_H, (c, w, h) => drawBack(c, w, h, { rig, palette }));
  faceTex.anisotropy = 16;
  const card = day
    ? cardSlab(THREE, rig, CARD.w, CARD.h, CARD.t, { faceTex, backTex, emissive: 0, albedo: 1, rough: 0.85, edge: palette.ui.bgElev })
    : cardSlab(THREE, rig, CARD.w, CARD.h, CARD.t, { faceTex, backTex, emissive: 0.46, albedo: 0.4, rough: 0.75 });
  if (day) {
    const key = new THREE.SpotLight(rig.color(palette.ui.bg), DAY_KEY, 14, 0.4, 0.8, 2);
    key.position.set(...off(0, 1.9, 4.3));
    key.target.position.set(...AT);
    g.add(key, key.target);
  }
  const stand = new THREE.Group();
  stand.rotation.y = YAW;
  stand.add(card.group);
  g.add(stand);
  // The slot the card's foot stands in, turning with the card.
  rig.box(card.group, CARD.w * 0.56, 0.07, 0.15, rig.stone(day ? palette.ui.inkDim : palette.stone.trim, { rough: 0.4 }), 0, -CARD.h / 2 - 0.025, 0);

  // The aura behind the card, the hero card's (card.js): a band past the card's edge, sapphire to
  // fire across 45 degrees, blurred; and the violet ring just outside its corners. By day both pull
  // in to a tight rim glow.
  const px = 420 / CARD.w;  // CSS px a metre on the card
  const M = 1.55;           // margin round the card, metres
  const AW = CARD.w + 2 * M;
  const AH = CARD.h + 2 * M;
  const aura = rig.sign(stand, AW, AH, (c, w, h) => {
    const k = w / AW;
    const inset = (day ? 16 : 40) / px * k;
    const blur = (day ? 20 : 40) / px * k;
    const x0 = M * k - inset;
    const y0 = M * k - inset;
    const bw = CARD.w * k + 2 * inset;
    const bh = CARD.h * k + 2 * inset;
    rig.blurred(c, blur, (b) => {
      const lin = b.createLinearGradient(x0, y0 + bh, x0 + bw, y0);
      lin.addColorStop(0, rig.alpha(palette.role.sapphire, 0.95));
      lin.addColorStop(0.44, rig.alpha(palette.role.sapphire, 0.9));
      lin.addColorStop(0.56, rig.alpha(palette.role.fire, 0.9));
      lin.addColorStop(1, rig.alpha(palette.role.fire, 0.95));
      b.fillStyle = lin;
      b.beginPath();
      b.roundRect(x0, y0, bw, bh, 28 / px * k);
      b.fill();
    });
    const halo = 'oklch(0.70 0.14 300)';
    if (!day) {
      rig.blurred(c, 0.04 * k, (b) => {
        b.strokeStyle = rig.alpha(halo, 0.85);
        b.lineWidth = 0.047 * k;
        b.beginPath();
        b.ellipse(w / 2, h / 2, 1.53 * k, 1.68 * k, 0, 0, Math.PI * 2);
        b.stroke();
      });
    }
    rig.blurred(c, (day ? 14 : 18) / px * k, (b) => {
      b.save();
      b.translate(w / 2, h / 2);
      const rx = (bw / 2) * Math.SQRT2;
      const ry = (bh / 2) * Math.SQRT2;
      b.scale(1, ry / rx);
      const r = b.createRadialGradient(0, 0, 0, 0, 0, rx);
      r.addColorStop(0.42, rig.alpha(halo, 0));
      r.addColorStop(0.52, rig.alpha(halo, 0.9));
      r.addColorStop(0.62, rig.alpha(halo, 0.4));
      r.addColorStop(0.78, rig.alpha(halo, 0));
      b.fillStyle = r;
      b.fillRect(-rx, -rx, rx * 2, rx * 2);
      b.restore();
    });
  }, { ppm: AURA_PPM, glow: true, transparent: true, y: 0, z: -0.2 });
  aura.material.blending = THREE.AdditiveBlending;
  aura.renderOrder = -1;
  const AURA = day ? 0 : 0.4;                                        // by day the bay's near wall turns the aura into a smudge: none at rest

  const now = { lean: 0, fill: 0, turn: 0 };
  const place = () => {
    const out = 0.16 * now.lean;
    stand.position.set(CARD.x + out * Math.sin(YAW), CARD.y, CARD.z + out * Math.cos(YAW));
    card.group.rotation.set(-0.03, now.turn * Math.PI * 2, 0.015);
    aura.material.opacity = AURA + (day ? 0.12 : 0.25) * now.fill;
    ring.material.color.copy(rig.color(violet, (day ? 0.8 : 0.4) * (1 + 1.2 * now.fill)));
  };
  place();

  const running = {};
  const target = {};
  const go = (key, to, ms) => {
    if (target[key] === to) return;                                   // the same state again: the move runs on
    target[key] = to;
    running[key]?.();
    const from = now[key];
    const step = (k) => { now[key] = from + (to - from) * k; place(); };
    running[key] = ctx.tween && ms ? ctx.tween(ms, step) : step(1);
  };
  let focused = false;
  let gone = false;
  const draft = { name: '', email: '', msg: '' };
  g.userData.update = (state) => {
    const s = state ?? {};
    for (const key of ['name', 'email', 'msg']) if (s[key] !== undefined) draft[key] = String(s[key]);
    if (s.focus !== undefined) focused = !!s.focus;
    const total = draft.name.length + draft.email.length + draft.msg.length;
    go('lean', focused || total > 0 ? 1 : 0, LEAN_MS);
    go('fill', Math.min(1, draft.msg.trim().length / 220), WARM_MS);
    if (s.sent && !gone) {
      gone = true;
      go('turn', 1, TURN_MS);
      pulse.visible = true;
      const step = (k) => {
        pulse.scale.setScalar(1 + 1.4 * k);
        pulse.material.opacity = 1 - k;
        if (k >= 1) pulse.visible = false;
      };
      if (ctx.tween) ctx.tween(PULSE_MS, step); else step(1);
    }
  };
  return g;
}
