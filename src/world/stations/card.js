// Station card: the hero, the site's Magic card at the centre of the room, 0.6 above the seal,
// facing south. A 3.0 x 4.2 x 0.07 slab at Magic proportions with the real face of
// MagicCardFace.jsx drawn on it, the ring-and-gem back of MagicShowcaseCard.jsx behind, the dual
// aura (sapphire to fire across 45 degrees, plus the violet ring) and the room's one cast shadow.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates, cams (at least walk and
// close), notes { see, input, modelled, content, fallback }. ctx = { THREE, rig, palette, mode,
// content, landings, anchor, asset, texture, shell }. The default hero lights in lights.js HERO
// (sapphire west, fire east, violet below) are kept.
import { drawFace, drawBack, loadArt, cardSlab } from './_cardface.js';
import { contact } from './_made.js';

export const id = 'card';

const W = 3.0;             // Magic proportions, 2.5 : 3.5
const H = 4.2;
const T = 0.07;
const LIFT = 0.6;          // above the seal
const MID = LIFT + H / 2;  // the card's centre height, 2.7
// Face and back are drawn at what the closest camera resolves (measured, 1440 x 900): the close
// camera shows the card 720 px tall, the doc camera 584 px; at the engine's pixel-ratio cap of 2
// that is 1440 device px, so 1512 px of canvas keeps one texel to a pixel with a little to spare.
const FACE_W = 1080;
const FACE_H = 1512;
const AURA_PPM = 36;       // the aura is a 10 px blur at this scale; finer adds nothing to see

export const cams = {
  walk: { pos: [0, 1.7, 10.5], look: [0, 2.75, 0], fov: 50 },
  close: { pos: [0, 2.7, 4.3], look: [0, 2.7, 0], fov: 58 },
  // Document mode: the hero copy sits over the left 58%, the card stands in the right half.
  // The card upright from just below eye height, a slight three-quarter from the west, turned so
  // it fills the right 42%; the left looks across dark floor to the distant gallery plaques.
  doc: { pos: [-2.26, 1.3, 6.2], look: [-2.47, 2.7, 0.21], fov: 50, side: 'right' },
  // The card after a click: turned to its back, seen from the close position.
  back: { pos: [0, 2.7, 4.3], look: [0, 2.7, 0], fov: 58 },
  // Office hours: the light register of the card, the same three framings by day.
  'close-day': { pos: [0, 2.7, 4.3], look: [0, 2.7, 0], fov: 58, mode: 'day' },
  'back-day': { pos: [0, 2.7, 4.3], look: [0, 2.7, 0], fov: 58, mode: 'day' },
  'doc-day': { pos: [-2.26, 1.3, 6.2], look: [-2.47, 2.7, 0.21], fov: 50, side: 'right', mode: 'day' },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// the card itself (world frame), its halo left out. A box in this station's frame.
export const subject = { min: [-1.5, 0.6, -0.05], max: [1.5, 4.8, 0.05] };

export const notes = {
  see: 'The site\'s Magic card as a 3 m slab standing on its edge 0.6 m above the summoning seal: the real face, lit sapphire from the west and fire from the east, in a breathing Izzet aura with a violet ring, and the only shadow in the room.',
  input: 'The card tilts toward the pointer (up to about 10 degrees, as the hero card does), a sheen crossing its face with the tilt; a click turns it over to the ring-and-gem back, and a second click turns it back. In walk mode it turns about its upright to face the visitor and its size follows their distance.',
  modelled: 'Code-built: the slab with eased, bevelled edges; the face, the back art and the aura are canvas textures drawn from the site components at run time.',
  content: 'MagicCardFace.jsx through content.json: Chris Pachulski, the 2 / U / R pips, hero-art.webp fitted whole (by day hero-art-light.webp, the daylight repaint, also fitted whole), Legendary Creature, Human Wizard, the three rules lines, the Niv-Mizzet flavour line and 2/3. The back is MagicShowcaseCard.jsx.',
  fallback: 'Small screens and reduced motion get this frame as a still with no tilt or breath; without WebGL the hero keeps its DOM card exactly as it ships.',
};

// Input (SPEC.md, the bridge): the engine calls group.userData.update(state) with the card's state
// as the page emits it, { flipped, tilt: { x, y } } with x and y in -1..1 (y down, as the pointer),
// on every change and once after the room is built. The card turns over on flipped and leans toward
// the pointer, up to 10 degrees about its upright axis and 6 about its width, the way the page's
// hero card does (Hero.jsx). Each move eases through ctx.tween(ms, step) from wherever the card is;
// the same state twice does not restart it. ctx.state.card at build shows the back at once.
const FLIP_MS = 320;
const TILT_MS = 180;
const TILT_Y = (10 * Math.PI) / 180;
const TILT_X = (6 * Math.PI) / 180;
// Walk mode (SPEC.md, "The card turns to the visitor"): the state carries eye { x, y, z }, the
// visitor's eye in the room, and null again on leaving. The card and its aura turn about the
// upright to face it, as herdr-world's signs do (upright.js faceEye), and their size follows its
// distance part of the way: (distance / GROW.seen) to the power GROW.power, so the card is its
// built size from the entry stand, larger from the gallery, smaller close up, and on screen it
// still grows as the visitor comes nearer. Close up it is held to GROW.fill of the height of
// walk mode's view (GROW.view, twice the tangent of half its 60 degree field), so it never
// swamps them; GROW.least and GROW.most bound it whatever the eye. It grows about its foot, LIFT
// over the seal, as their signs grow about theirs, until its centre would come down to a standing
// eye (LEVEL); smaller than that it stays before the visitor's face: its centre at LEVEL and
// SIGHT higher for each metre they stand off, which is half way between a level gaze and the
// gaze the entry stand leaves a visitor who walks straight in, so that under either the card
// stands clear of the nav above it and the key strip below. It eases in and out over EASE_MS
// and faces a walking eye as it moves (held on it for FACE_MS after each step, so its shadows are
// drawn again); an eye that has not moved changes nothing.
const GROW = { seen: 10.5, power: 0.5, fill: 0.75, view: 2 * Math.tan(Math.PI / 6), least: 0.2, most: 1.2 };
const LEVEL = 1.6;                                          // a standing eye (walk.js EYE)
const SIGHT = 0.065;                                        // metres up for each metre off: the entry stand's gaze climbs 0.11
const RISE = (SIGHT * H) / (GROW.fill * GROW.view);         // the same as metres up for each unit of size, while GROW.fill holds
const centreAt = (size) => Math.max(LEVEL + RISE * size, LIFT + (H / 2) * size);
const EASE_MS = 700;
const FACE_MS = 160;
// By day the card is a printed object lit by the sun, so the coloured hero lights (the sapphire
// and fire spots that wash it at night) give way to one warm paper-white key from the door side;
// the pair stays on the card itself, as pinlines and pips. At night this stays unset and the
// default HERO in lights.js is used. the engine reads hero after build(), so build sets it.
export let hero;
const DAY_HERO = (p) => [
  { kind: 'spot', role: p.ui.bg, pos: [0, 5.6, 6.4], target: [0, 2.7, 0], intensity: 300, angle: 0.42, penumbra: 0.8, distance: 24 },
];

export async function build(ctx) {
  const { THREE, rig, palette, mode, content } = ctx;
  const day = mode === 'day';
  hero = day ? DAY_HERO(palette) : undefined;
  const g = new THREE.Group();
  const art = await loadArt(ctx);

  const faceTex = rig.canvasTex(FACE_W, FACE_H, (c, w, h) => drawFace(c, w, h, { rig, content, art, palette }));
  const backTex = rig.canvasTex(FACE_W, FACE_H, (c, w, h) => drawBack(c, w, h, { rig, palette }));
  faceTex.anisotropy = 16;
  // By day the card is a printed object lit by the sun: full albedo, no emission, card stock at
  // its edge. At night it carries itself on emission, as the shipped card glows.
  const card = day
    ? cardSlab(THREE, rig, W, H, T, { faceTex, backTex, emissive: 0, albedo: 1, rough: 0.85, edge: palette.ui.bgElev, sheen: 'varnish', palette })
    : cardSlab(THREE, rig, W, H, T, { faceTex, backTex, emissive: 0.46, albedo: 0.4, rough: 0.75, sheen: 'foil', palette });
  // The tilt about the card's centre, and the turn inside it, so a tilt leans the same way
  // whichever side is showing.
  const lean = new THREE.Group();
  lean.position.y = MID;
  lean.add(card.group);
  card.body.castShadow = true;
  // What turns to the visitor in walk mode: the card and (below) its aura. At rest it is the
  // identity, so document mode's card stands exactly where it did.
  const stand = new THREE.Group();
  stand.name = 'card-stand';
  stand.add(lean);
  g.add(stand);
  const shade = contact(ctx, g, [[0, 0, W * 0.8, 0.34]], { y: 0.006, out: 0.8, k: day ? 0.75 : 0.5, soft: true });   // on the seal under it, turning as it turns
  const now = { turn: 0, x: 0, y: 0, face: 0, size: 1 };
  const running = {};
  const target = {};
  const go = (key, to, ms, apply) => {
    if (target[key] === to) return;                                   // the same state again: the move runs on
    target[key] = to;
    running[key]?.();
    const from = now[key];
    const step = (k) => { now[key] = k >= 1 ? to : from + (to - from) * k; apply(); };
    running[key] = ctx.tween ? ctx.tween(ms, step) : step(1);
  };
  const pose = () => {
    card.group.rotation.y = now.turn;
    lean.rotation.set(now.x, now.y, 0, 'YXZ');
    // The face's sheen rides the lean: across the card as it tilts, gone as it comes upright.
    const sx = now.y / TILT_Y;
    const sy = now.x / TILT_X;
    card.sheen?.(sx, sy, Math.min(1, Math.hypot(sx, sy)));
    stand.rotation.y = now.face;
    shade.rotation.z = now.face;
    stand.scale.setScalar(now.size);
    stand.position.y = centreAt(now.size) - MID * now.size;
  };
  const local = new THREE.Vector3();
  const centre = new THREE.Vector3(0, MID, 0);
  const aim = { face: 0, size: 1 };
  let eyed = null;                                                    // the eye last turned to; null in document mode
  let chase = null;                                                   // the move under way toward aim
  // One move at a time, and it ends on aim wherever aim has gone meanwhile. A walking eye moves
  // aim every frame: a move begun afresh for each would never get past its first instant.
  const follow = (ms, afresh, held = false) => {
    if (chase && !chase.done && !afresh) return;
    chase?.stop?.();
    const from = { face: now.face, size: now.size };
    const job = { done: false, stop: null, held };
    const step = (k) => {
      const t = held ? 1 : k;                                          // held on the eye: no easing toward it
      now.face = t >= 1 ? aim.face : from.face + (aim.face - from.face) * t;
      now.size = t >= 1 ? aim.size : from.size + (aim.size - from.size) * t;
      job.done = k >= 1;
      pose();
    };
    chase = job;
    job.stop = ctx.tween ? ctx.tween(ms, step) : step(1);
  };
  const track = (eye) => {
    if (!eye) {
      if (!eyed) return;
      eyed = null;
      now.face = Math.atan2(Math.sin(now.face), Math.cos(now.face));  // the same pose, so the way home is the short one
      aim.face = 0;
      aim.size = 1;
      follow(EASE_MS, true);
      return;
    }
    if (eyed && eyed.x === eye.x && eyed.y === eye.y && eyed.z === eye.z) return;
    const entering = !eyed;
    eyed = { x: eye.x, y: eye.y, z: eye.z };
    g.updateWorldMatrix(true, false);
    g.worldToLocal(local.set(eye.x, eye.y, eye.z));
    const yaw = Math.atan2(local.x, local.z);
    const last = entering ? now.face : aim.face;
    aim.face = last + Math.atan2(Math.sin(yaw - last), Math.cos(yaw - last));  // unwrapped: round the card is a turn, not a jump
    // The size that fills GROW.fill of the view's height from there, the eye's distance in plan.
    const held = (GROW.fill * GROW.view * Math.hypot(local.x, local.z)) / H;
    aim.size = Math.min(GROW.most, Math.max(GROW.least, Math.min((local.distanceTo(centre) / GROW.seen) ** GROW.power, held)));
    // A walking eye is faced at once: a move toward it trails by a frame's turn, which at walk.js's
    // pace is degrees. The short move that follows only holds the card on the eye, and keeps
    // turning() true so its shadows follow. An eased move under way (the entry's) is left to end.
    const onEye = !entering && (!chase || chase.done || chase.held);
    if (onEye) {
      now.face = aim.face;
      now.size = aim.size;
      pose();
    }
    follow(entering ? EASE_MS : FACE_MS, entering, onEye);
  };
  g.userData.grow = { ...GROW, height: H };
  g.userData.turning = () => !!chase && !chase.done;                  // still on its way to the eye, or home: its shadows are moving
  g.userData.centre = () => centreAt(now.size);                       // the card's centre height as it stands, for walk mode's tilt
  g.userData.update = (state) => {
    const s = state ?? {};
    if (s.flipped !== undefined) go('turn', s.flipped ? Math.PI : 0, FLIP_MS, pose);
    if (s.tilt) {
      const x = Math.max(-1, Math.min(1, s.tilt.x ?? 0));
      const y = Math.max(-1, Math.min(1, s.tilt.y ?? 0));
      go('y', x * TILT_Y, TILT_MS, pose);
      go('x', y * TILT_X, TILT_MS, pose);
    }
    if (s.eye !== undefined) track(s.eye);
  };
  g.userData.update({ flipped: !!(ctx.state?.card?.flipped ?? ctx.state?.card?.turned) });

  // The aura behind the card (.mtg-card::before and ::after): a rounded band 40 px past the
  // card, sapphire to fire across 45 degrees, blurred 40 px; and the violet ring, an ellipse
  // that rises just outside the card's edges. By day both pull in to a tight rim glow.
  const px = 420 / W;  // CSS px a metre on the card
  const M = 2.3;       // margin round the card, metres
  const AW = W + 2 * M;
  const AH = H + 2 * M;
  const aura = rig.sign(stand, AW, AH, (c, w, h) => {
    const k = w / AW;  // canvas px a metre
    const inset = (day ? 16 : 40) / px * k;
    const blur = (day ? 20 : 40) / px * k;
    const x0 = M * k - inset;
    const y0 = M * k - inset;
    const bw = W * k + 2 * inset;
    const bh = H * k + 2 * inset;
    rig.blurred(c, blur, (g) => {
      const lin = g.createLinearGradient(x0, y0 + bh, x0 + bw, y0);
      lin.addColorStop(0, rig.alpha(palette.role.sapphire, 0.95));
      lin.addColorStop(0.44, rig.alpha(palette.role.sapphire, 0.9));
      lin.addColorStop(0.56, rig.alpha(palette.role.fire, 0.9));
      lin.addColorStop(1, rig.alpha(palette.role.fire, 0.95));
      g.fillStyle = lin;
      g.beginPath();
      g.roundRect(x0, y0, bw, bh, 28 / px * k);
      g.fill();
    });
    // The ring (.mtg-card::after): radial bands at 52% and 62% of an ellipse round the band. By
    // day that is the whole ring, a rim glow; at night a blurred violet ellipse also stands just
    // outside the card's corners, so the ring reads from the door.
    const ring = 'oklch(0.70 0.14 300)';
    if (!day) {
      rig.blurred(c, 0.06 * k, (g) => {
        g.strokeStyle = rig.alpha(ring, 0.85);
        g.lineWidth = 0.07 * k;
        g.beginPath();
        g.ellipse(w / 2, h / 2, 2.3 * k, 2.52 * k, 0, 0, Math.PI * 2);
        g.stroke();
      });
    }
    rig.blurred(c, (day ? 14 : 18) / px * k, (g) => {
      g.save();
      g.translate(w / 2, h / 2);
      const rx = (bw / 2) * Math.SQRT2;
      const ry = (bh / 2) * Math.SQRT2;
      g.scale(1, ry / rx);
      const r = g.createRadialGradient(0, 0, 0, 0, 0, rx);
      r.addColorStop(0.42, rig.alpha(ring, 0));
      r.addColorStop(0.52, rig.alpha(ring, 0.9));
      r.addColorStop(0.62, rig.alpha(ring, 0.4));
      r.addColorStop(0.78, rig.alpha(ring, 0));
      g.fillStyle = r;
      g.fillRect(-rx, -rx, rx * 2, rx * 2);
      g.restore();
    });
  }, { ppm: AURA_PPM, glow: true, transparent: true, y: MID, z: -0.3 });
  aura.material.blending = THREE.AdditiveBlending;
  aura.material.opacity = day ? 0.45 : 0.62;
  aura.renderOrder = -1;

  return g;
}
