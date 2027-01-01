// Walk mode (SPEC.md, "Phase 3: walk mode"): the controller. First person at eye height 1.6 m over
// the room the engine draws. W A S D or the arrow keys walk, Shift runs, the mouse looks, and the
// page's nav links glide the camera to a station along the floor, up the stair and landing to
// landing. Hover and click on a station's props do what its notes.input says, through the page's own
// controls and the bridge, so the page and the room stay two views of one state; F or a click at a
// station opens its section as the docked panel.
//
// The mouse and the pace are herdr-world's walker's (~/herdr-world/world/walker.js). The mouse is
// captured (pointer lock on the room's canvas) on entering by the page's control, on a click on the
// room and on the first step or turn from the keyboard, and every movement turns the view. While it
// is captured there is no cursor: hover, click and F work from the centre of the view, where a dot
// shows. Esc lets it go (the browser does that), and it is let go whenever the page needs the
// cursor: a panel, the table, a dialog, leaving, a lost focus. Where the browser will not capture it
// (a #walk load, which is no gesture), holding a button and dragging turns the view.
//
// The seam with the HUD (WalkHud.jsx) is written at the top of walk.css: attributes on <html> carry
// the state, 'walk:request' events the HUD's asks.
//
// World.jsx loads this chunk on the first request to enter (or a #walk URL), never with the page.
//
//   createWalk(engine)        a controller for a live engine (engine.js)
//   walk.request(action)      'enter' | 'exit' | 'close', as the HUD asks
//   walk.enter({ push, back })  walk mode on; push adds the #walk history entry; back: an entry before
//                             it exists (a forward navigation), so leaving goes back to it
//   walk.prepare()            the plan and the town made before the first entry, at the page's idle times
//   walk.state()              where the visitor is, for probes
//   walk.dispose()            walk mode off without touching history, every listener off
//
// Outside the south door is the village (src/world/village/, its own chunk, fetched on the first entry or by prepare()):
// a third level, 'town', whose clearance is computed from its plan (village/ground.js) and read here
// through the same room() as the grids. The floor's grid runs into the door's reveal, and on through it once the
// village stands, and the two hand the visitor over at DOOR_HAND, in the middle of it.
//
// Collision is by footprint, never by mesh at run time. On the first entry the room's triangles at
// body height are rasterized once, top down, into two 5 cm grids: the floor, and the path (the stair
// and the gallery, whose own height follows the helix, so its band climbs with it). Each grid becomes
// a distance field. The visitor is a circle that slides along whatever it meets; the path's grid
// holds only the treads and the slab, so its edge is the balustrade and nobody falls.
//
// The stair is walked on a lane, not in the field (SPEC.md, "Phase 7"): a span of radius at each
// bearing, read off the path's grid once, from the floor before the foot to the first landing. A
// visitor heading for the stair within 75 degrees of its line is caught by the lane's funnel, drawn
// to the treads and carried up at the stair's pace, the eye rising tread by tread; S backs down,
// and turning away at either end hands them back to the floor or the gallery. The floor and the
// gallery meet nowhere else.
//
// Q and E turn the view (SPEC.md, "Phase 8"), slowly at first and faster while held, as
// herdr-world's walker does. The eye's place goes to the card through the bridge on every move, so
// the card turns to face the visitor and grows with their distance (stations/card.js); its
// footprint is therefore a disc, not the slab as the room was built.
import { THREE, STATIONS, content, anchors, frame, ROOM, SLOTS, galleryY, galleryInner, turn } from './engine.js';
import { stairSoffit } from './shell.js';
import { emit, snapshot } from './bridge.js';
import { pacing, sliced, whole } from './pace.js';
import { slugify } from '../lib/topics.js';
import { OPEN_MODAL } from '../lib/openModal.js';

const EYE = 1.6;                                    // eye height over the floor or the tread underfoot
const RADIUS = 0.28;                                // the visitor's footprint
const BODY = [0.3, 1.85];                           // what collides: from over a step to over the head
// The pace is herdr-world's walker's, figure for figure (~/herdr-world/world/walker.js): 9, 18 and
// 30 m/s. Its eye is 2.3 m over the deck and this room's 1.6, so the floor passes faster on screen
// here; the owner asked for the figures themselves (SPEC.md, "Phase 11"). Times and turn rates
// are its own too.
const WALK = 9;                                     // m/s: reached from rest in WALK_UP
const JOG = 18;                                     // built to over JOG_UP while a move key stays held
const RUN = 30;                                     // while Shift is held
const WALK_UP = 0.15;                               // seconds from rest to walking pace
const JOG_UP = 1.6;                                 // seconds from walking pace to a jog
const SHIFT_UP = RUN / WALK_UP;                     // m/s2: up to RUN with Shift, and back down from it
const SWAY = 0.05;                                  // time constant of a change of move keys underway: a reversal has some weight, the mouse stays immediate
const BRAKE = 0.02;                                 // time constant for a released move key: a run stops in 0.6 m
const STUCK = 0.35;                                 // who covers less than this share of a stride is up against something: a jog or a run
const STUCK_EASE = 0.08;                            // is not kept up there but falls to WALK, with this time constant
const WIDEN = 8;                                    // degrees the lens opens at RUN, from nothing at WALK: by the way really covered
const WIDEN_EASE = 0.12;                            // its time constant
// Outdoors a stair, up or down, is taken at no more than CLIMB m/s of height, whatever the pace: at a run the wall's stair
// was over in half a second, and the eye, which trails the feet by LIFT_EASE, went through its steps. What counts is the steepest of the ground just
// before the visitor, FORE seconds before them and just behind; under STEEP (a kerb, a ramp) nobody is held.
const CLIMB = 3.5;
const STEEP = 0.3;
const FORE = 0.1;
const HOLD_EASE = [0.05, 0.15];                     // time constants: into the slower pace, and out of it
const LIFT_EASE = 0.09;                             // the time constant of the eye's coming level with the feet
const LIFT_MAX = 0.5;                               // and the furthest it is ever off, on a climb
const LOOK = 0.0022;                                // radians turned per pixel the mouse moves, captured or dragged
const PITCH_MAX = 1.2;
const TURN = Math.PI;                               // Q and E: radians a second at first
const FAST_TURN = (Math.PI * 5) / 3;                // and once held: a quarter turn takes 0.36 s
const TURN_UP = 0.3;                                // seconds from the one rate to the other
const GLIDE_MS = 700;                               // a glide by the nav or a click, eased out (quartic)
const CARD_KEEP = 0.7;                              // the card's footprint, a disc: the nearest stand is a metre from its upright
const DRAG_PX = 4;                                  // a press that moves less is a click
const FOV = 60;
const REACH = 3.5;                                  // a station this near (metres past its pad) is the one the visitor is at
const CLICK_REACH = 7;                              // F or a click acts on a station this near; further, it glides there
const ENTER_MS = 900;
const EXIT_MS = 700;
const DOOR_HALF = ROOM.door.w / 2;                  // the south door, once the village stands outside it
const SIGN = { z: 8.5, half: 3 };                    // how near the shut door the HUD says why it is shut, metres
const DOOR_HAND = 14.3;                             // z in its reveal where the floor's grid hands over to the town's ground (village/ground.js DOOR.hand)
const ROPE = 13.6;                                  // how far into the doorway one walks before the town stands: what shows through it is a still till then, whose picture reaches no wider than from here (doorway.js CELLS)
const DOOR_LEG = [0, 12];                           // where a route between the two passes, on the floor's side
const SEAT_MS = 700;
const SLICE_MS = 8;                                 // how long the plan's making holds the page's thread at a time
const PICK_STILL_MS = 700;                          // this long after the last step the card may still be turning to the eye, and what the centre is on is asked every frame;
const PICK_REST_MS = 250;                           // after it only this often: it is a ray through the whole room, and only what moves by itself can come under the centre
const FREED = 300;                                  // ms after the browser lets the mouse go in which an Escape was the one that did it
const CELL = 0.05;                                  // the footprint grids
const HALF = 16.8;                                  // their half extent: the bays' backs are at 16.26
const N = Math.ceil((2 * HALF) / CELL);
const CLEAR = RADIUS + CELL / 2;                    // distance fields run cell centre to cell centre
const RAD = Math.PI / 180;
const G = ROOM.gallery;
const STAIR = ROOM.stair;
const WALL = ROOM.radius - 0.03;
const MOUTH = Math.sqrt(ROOM.radius ** 2 - (ROOM.bay.w / 2) ** 2);
const MOUTH_Z = Math.sqrt(ROOM.radius ** 2 - (ROOM.door.w / 2) ** 2);   // where the door's reveal starts
const PATH = { from: STAIR.from - 7.5, to: 225 + 45 * 6 + G.landingHalf - 0.5, ring: 10.2 };  // bearings, and the radius past which a triangle can touch it
// The stair (SPEC.md, "Phase 7" and "Phase 11"). Its lowest steps pass the door's pilaster, which
// takes their wall side, and its top steps run over the education bay's lintel, so on it the
// visitor is not a circle sliding in a distance field: they walk a lane (see lane() in createWalk).
const TREAD = (STAIR.to - STAIR.from) / STAIR.steps;   // degrees of wall a tread takes
const RISE = G.first / STAIR.steps;                    // and what it climbs
const STAIR_PACE = 1.62 / WALK;                        // the stair's pace as a share of walking pace: 1.62 m/s whatever the walk, the flight in 3 s
const STAIR_CLEAR = 0.24;                              // the body on the stair, turned to climb, kept this far off its open edge: a hand's width off the rail
// The floor before the foot, in the path's grid as well, so the lane starts on it: from the wall to
// a metre inside the flight's open edge, room for the lane's funnel to open into.
const APRON = STAIR.edge - 1.0;
// A jump is herdr-world's (walker.js), JUMP m/s up against GRAVITY, but it comes down faster than it went up: 1.2 m, 0.64 s.
// Space pressed within EARLY seconds of the ground jumps again on landing; the eye dips DIP metres as the knees
// take the landing, DIP_AT seconds after it, and is level again within 0.3 s.
const JUMP = 7;
const GRAVITY = 20;
const FALL = 30;
const EARLY = 0.1;
const DIP = 0.04;
const DIP_AT = 0.055;
// The lane: its bearings (from the apron to landing 1) and the step between its rows; the funnels'
// slope at each end, metres aside per metre along; how far outside its span it still catches; and
// the cosine of the widest heading off its line that it catches (75 degrees); and the jog in its
// edge, from one row to the next, past which the visitor is drawn across before going on.
const LANE = { from: STAIR.from - 5.5, to: STAIR.to + 3.5, step: 0.25, cone: 1.0, reach: 0.12, heading: 0.26, jog: 0.15 };

// The page's sections and the station each one is; the stations whose state is another's.
const SECTION_STATION = { home: 'card', about: 'about', skills: 'skills', feature: 'engine', portfolio: 'projects', resume: 'resume', writing: 'writing', contact: 'contact' };
const STATE_OF = { education: 'resume' };
const HOVER_KEYS = { about: ['fact'], skills: ['row'], projects: ['hover'], resume: ['commit'], writing: ['hover', 'topic'] };
const PANELS = new Set(['table', 'about', 'skills', 'engine', 'projects', 'resume', 'education', 'writing', 'contact']);

const html = () => document.documentElement;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const smooth = (x) => x * x * (3 - 2 * x);
const angle = (a, b, t) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * t;   // a toward b the short way
const nextFrame = () => new Promise((done) => requestAnimationFrame(() => done()));

// ---- the room's plan ----

const bearingOf = (x, z) => { const b = Math.atan2(x, -z) / RAD; return b < 0 ? b + 360 : b; };
const unwrap = (b) => (b < 170 ? b + 360 : b);                          // the path's bearings run 189 to 506
const at = (u, r) => [Math.sin(u * RAD) * r, -Math.cos(u * RAD) * r];
function pathY(u) {
  if (u <= STAIR.from) return 0;
  if (u <= STAIR.to) return ((u - STAIR.from) / (STAIR.to - STAIR.from)) * G.first;
  return galleryY(u);
}
// What the feet stand on while walking: the treads one by one, each climbed across the middle of
// its going and eased, so the eye neither glides up a ramp nor jolts; then the gallery's own slab.
// (pathY above stays the ramp: the footprints' band and the glide follow it.)
function walkY(u) {
  if (u <= STAIR.from) return 0;
  if (u >= STAIR.to) return galleryY(u);
  const s = (u - STAIR.from) / TREAD;
  const k = Math.floor(s);
  return RISE * (k + smooth(clamp((s - k - 0.1) / 0.8, 0, 1)));
}
// The pace along the lane, as a share of the stride: the stride itself on the apron and the landing,
// the stair's own from a tread before the foot to a tread past the top. On the treads a jog or a run
// climbs no faster than a walk: STAIR_PACE of WALK.
function pace(u, speed) {
  const a = smooth(clamp((u - (STAIR.from - TREAD)) / (2 * TREAD), 0, 1));
  const b = smooth(clamp((STAIR.to + TREAD - u) / (2 * TREAD), 0, 1));
  return 1 + ((STAIR_PACE * WALK) / Math.max(speed, WALK) - 1) * Math.min(a, b);
}
// The path's room-side edge: the apron's before the foot; the flight's open edge (shell.js
// ROOM.stair.edge, the first landing's own); then the gallery's.
const pathInner = (u) => (u < STAIR.from ? APRON : u <= STAIR.to ? STAIR.edge : galleryInner(u));
const onPath = (x, z) => {
  const u = unwrap(bearingOf(x, z));
  const r = Math.hypot(x, z);
  return u >= PATH.from && u <= PATH.to && r >= pathInner(u) && r <= WALL;
};
const BAYS = SLOTS.filter((s) => s.station).map((s) => ({ station: s.station, o: [Math.sin(s.bearing * RAD), -Math.cos(s.bearing * RAD)], t: [Math.cos(s.bearing * RAD), Math.sin(s.bearing * RAD)] }));
function bayAt(x, z, from = -0.6) {
  for (const b of BAYS) {
    const d = x * b.o[0] + z * b.o[1] - MOUTH;
    if (d > from && d < ROOM.bay.d && Math.abs(x * b.t[0] + z * b.t[1]) < ROOM.bay.w / 2) return b;
  }
  return null;
}
const onFloor = (x, z) => Math.hypot(x, z) <= WALL || !!bayAt(x, z);
const inDoor = (x, z) => z > 0 && Math.abs(x) < DOOR_HALF;                // the floor's grid ends past the reveal

// ---- footprints ----

const cellOf = (v) => Math.floor((v + HALF) / CELL);
const centre = (i) => -HALF + (i + 0.5) * CELL;
const grid = () => ({ block: new Uint8Array(N * N), dist: null });
function mark(g, i, j) {
  if (i >= 0 && j >= 0 && i < N && j < N) g.block[j * N + i] = 1;
}
function line(g, ax, az, bx, bz) {
  const n = Math.ceil(Math.max(Math.abs(bx - ax), Math.abs(bz - az)) / (CELL * 0.5)) + 1;
  for (let s = 0; s <= n; s += 1) mark(g, cellOf(ax + ((bx - ax) * s) / n), cellOf(az + ((bz - az) * s) / n));
}
// A convex polygon's plan (flat x, z pairs): its edges, so a wall seen edge-on still blocks, and its inside.
function polygon(g, p) {
  const m = p.length / 2;
  let z0 = Infinity;
  let z1 = -Infinity;
  for (let k = 0; k < m; k += 1) {
    const k2 = (k + 1) % m;
    line(g, p[2 * k], p[2 * k + 1], p[2 * k2], p[2 * k2 + 1]);
    z0 = Math.min(z0, p[2 * k + 1]);
    z1 = Math.max(z1, p[2 * k + 1]);
  }
  if (m < 3) return;
  for (let j = Math.max(0, cellOf(z0)); j <= Math.min(N - 1, cellOf(z1)); j += 1) {
    const zc = centre(j);
    let x0 = Infinity;
    let x1 = -Infinity;
    for (let k = 0; k < m; k += 1) {
      const k2 = (k + 1) % m;
      const za = p[2 * k + 1];
      const zb = p[2 * k2 + 1];
      if (za === zb || (za - zc) * (zb - zc) > 0) continue;
      const x = p[2 * k] + ((p[2 * k2] - p[2 * k]) * (zc - za)) / (zb - za);
      x0 = Math.min(x0, x);
      x1 = Math.max(x1, x);
    }
    for (let i = Math.max(0, cellOf(x0)); i <= Math.min(N - 1, cellOf(x1)); i += 1) g.block[j * N + i] = 1;
  }
}
// A polygon of [x, y, z] points cut to one side of a level.
function cut(poly, y, above) {
  const out = [];
  for (let k = 0; k < poly.length; k += 1) {
    const a = poly[k];
    const b = poly[(k + 1) % poly.length];
    const ia = above ? a[1] >= y : a[1] <= y;
    const ib = above ? b[1] >= y : b[1] <= y;
    if (ia) out.push(a);
    if (ia !== ib) {
      const t = (y - a[1]) / (b[1] - a[1]);
      out.push([a[0] + (b[0] - a[0]) * t, y, a[2] + (b[2] - a[2]) * t]);
    }
  }
  return out;
}
function triangle(g, a, b, c, y0, y1) {
  const poly = cut(cut([a, b, c], y0, true), y1, false);
  if (!poly.length) return;
  const flat = [];
  for (const q of poly) flat.push(q[0], q[2]);
  polygon(g, flat);
}

// A triangle into the path's grid, cut to the band a body fills over the path where the triangle
// lies. The stair climbs 23 cm a degree, so a triangle that spans more of the climb than a hand's
// height is halved across its widest side first: cut whole to the band of its two ends, a lintel
// under the top treads blocked them, and a pilaster beside the foot blocked the treads over it.
function pathTriangle(g, a, b, c, depth) {
  const ua = unwrap(bearingOf(a[0], a[2]));
  const ub = unwrap(bearingOf(b[0], b[2]));
  const uc = unwrap(bearingOf(c[0], c[2]));
  const u0 = Math.min(ua, ub, uc);
  const u1 = Math.max(ua, ub, uc);
  if (u1 - u0 > 60 || u1 < PATH.from - 2 || u0 > PATH.to + 2) return 0;
  const lo = pathY(u0) + BODY[0];
  const hi = pathY(u1) + BODY[1];
  if (Math.min(a[1], b[1], c[1]) > hi || Math.max(a[1], b[1], c[1]) < lo) return 0;
  if (pathY(u1) - pathY(u0) > 0.1 && depth < 9) {
    const ab = Math.abs(ua - ub);
    const bc = Math.abs(ub - uc);
    const ca = Math.abs(uc - ua);
    const mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2];
    if (ab >= bc && ab >= ca) {
      const m = mid(a, b);
      return pathTriangle(g, a, m, c, depth + 1) + pathTriangle(g, m, b, c, depth + 1);
    }
    if (bc >= ca) {
      const m = mid(b, c);
      return pathTriangle(g, a, b, m, depth + 1) + pathTriangle(g, a, m, c, depth + 1);
    }
    const m = mid(c, a);
    return pathTriangle(g, a, b, m, depth + 1) + pathTriangle(g, m, b, c, depth + 1);
  }
  triangle(g, a, b, c, lo, hi);
  return 1;
}

// Light, glow and veils are not in the way.
const ghost = (m) => !m || m.visible === false || (m.transparent && (m.blending === THREE.AdditiveBlending || m.depthWrite === false || m.opacity < 0.3));

// Squared distance transform, one dimension (Felzenszwalb and Huttenlocher), in place of f into d.
function dt1(f, d, v, z) {
  const n = f.length;
  let k = 0;
  v[0] = 0;
  z[0] = -Infinity;
  z[1] = Infinity;
  for (let q = 1; q < n; q += 1) {
    let s;
    for (;;) {
      const p = v[k];
      s = (f[q] + q * q - f[p] - p * p) / (2 * q - 2 * p);
      if (s > z[k]) break;
      k -= 1;
    }
    k += 1;
    v[k] = q;
    z[k] = s;
    z[k + 1] = Infinity;
  }
  k = 0;
  for (let q = 0; q < n; q += 1) {
    while (z[k + 1] < q) k += 1;
    const p = v[k];
    d[q] = (q - p) * (q - p) + f[p];
  }
}
const field = (block) => whole(fielding(block));
function* fielding(block) {
  const f = new Float64Array(N * N);
  for (let k = 0; k < f.length; k += 1) f[k] = block[k] ? 0 : 1e20;
  const a = new Float64Array(N);
  const d = new Float64Array(N);
  const v = new Int32Array(N);
  const z = new Float64Array(N + 1);
  for (let i = 0; i < N; i += 1) {
    if (i % 32 === 31) yield;
    for (let j = 0; j < N; j += 1) a[j] = f[j * N + i];
    dt1(a, d, v, z);
    for (let j = 0; j < N; j += 1) f[j * N + i] = d[j];
  }
  for (let j = 0; j < N; j += 1) {
    if (j % 32 === 31) yield;
    for (let i = 0; i < N; i += 1) a[i] = f[j * N + i];
    dt1(a, d, v, z);
    for (let i = 0; i < N; i += 1) f[j * N + i] = d[i];
  }
  const out = new Float32Array(N * N);
  for (let k = 0; k < out.length; k += 1) out[k] = Math.sqrt(f[k]) * CELL;
  return out;
}

// Both grids from the room as it stands: every mesh that is not light or glow, its triangles cut to
// the band a body fills (on the path, the band at the triangle's own bearings).
// A generator, which rests between a few thousand triangles, so that who asks for them may give the page its turn (ready()).
function* footprints(scene) {
  const floor = grid();
  const path = grid();
  const m = new THREE.Matrix4();
  const inst = new THREE.Matrix4();
  const v = new THREE.Vector3();
  const box = new THREE.Box3();
  const top = G.first + G.rise * 6 + BODY[1];
  let tris = 0;
  scene.updateMatrixWorld(true);
  // The card turns to face whoever walks up to it, so its slab as built is nobody's wall: its
  // meshes are left out and a disc round its upright is blocked instead (below).
  const card = scene.getObjectByName('station-card') ?? null;
  const ofCard = (o) => {
    for (let p = o; p; p = p.parent) if (p === card) return true;
    return false;
  };
  const town = scene.getObjectByName('village') ?? null;           // its ground is its own (village/ground.js)
  const ofTown = (o) => {
    for (let p = town && o; p; p = p.parent) if (p === town) return true;
    return false;
  };
  const keep = card ? card.getWorldPosition(new THREE.Vector3()) : null;
  const all = [];
  scene.traverse((o) => { if (o.isMesh) all.push(o); });
  let done = 0;
  for (const o of all) {
    if (!o.geometry?.attributes?.position || ofTown(o)) continue;
    if (card && ofCard(o)) continue;
    if (o.visible === false && !o.userData.docHide) continue;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    if (mats.every(ghost)) continue;
    const geo = o.geometry;
    if (!geo.boundingBox) geo.computeBoundingBox();
    const pos = geo.attributes.position;
    const index = geo.index;
    const count = o.isInstancedMesh ? o.count : 1;
    const P = new Float32Array(pos.count * 3);
    for (let c = 0; c < count; c += 1) {
      m.copy(o.matrixWorld);
      if (o.isInstancedMesh) m.multiply(o.getMatrixAt(c, inst) ?? inst);
      box.copy(geo.boundingBox).applyMatrix4(m);
      if (box.max.y < BODY[0] || box.min.y > top) continue;
      if (box.max.x - box.min.x > 3 * HALF || box.max.z - box.min.z > 3 * HALF) continue;  // the sky
      const forFloor = box.min.y <= BODY[1];
      const far = Math.max(Math.hypot(box.min.x, box.min.z), Math.hypot(box.max.x, box.min.z), Math.hypot(box.min.x, box.max.z), Math.hypot(box.max.x, box.max.z));
      const forPath = far >= PATH.ring && !o.userData.offPath;       // the stair's balustrade: the lane's edge keeps visitors off it
      if (!forFloor && !forPath) continue;
      for (let i = 0; i < pos.count; i += 1) {
        v.fromBufferAttribute(pos, i).applyMatrix4(m);
        P[3 * i] = v.x;
        P[3 * i + 1] = v.y;
        P[3 * i + 2] = v.z;
      }
      const n = index ? index.count : pos.count;
      if ((done += pos.count) > 6000) {
        done = 0;
        yield;
      }
      for (let t = 0; t + 2 < n; t += 3) {
        if ((done += 3) > 6000) {
          done = 0;
          yield;
        }
        const ia = index ? index.getX(t) : t;
        const ib = index ? index.getX(t + 1) : t + 1;
        const ic = index ? index.getX(t + 2) : t + 2;
        const a = [P[3 * ia], P[3 * ia + 1], P[3 * ia + 2]];
        const b = [P[3 * ib], P[3 * ib + 1], P[3 * ib + 2]];
        const c2 = [P[3 * ic], P[3 * ic + 1], P[3 * ic + 2]];
        const y0 = Math.min(a[1], b[1], c2[1]);
        const y1 = Math.max(a[1], b[1], c2[1]);
        if (forFloor && y0 <= BODY[1] && y1 >= BODY[0]) {
          triangle(floor, a, b, c2, BODY[0], BODY[1]);
          tris += 1;
        }
        if (forPath) {
          const r = Math.min(Math.hypot(a[0], a[2]), Math.hypot(b[0], b[2]), Math.hypot(c2[0], c2[2]));
          if (r < PATH.ring) continue;
          tris += pathTriangle(path, a, b, c2, 0);
        }
      }
    }
  }
  floor.door = [];                                                   // the reveal's free cells past ROPE, shut until the village stands (opened())
  for (let j = 0; j < N; j += 1) {
    const z = centre(j);
    for (let i = 0; i < N; i += 1) {
      const x = centre(i);
      const way = !onFloor(x, z) && inDoor(x, z) && !floor.block[j * N + i];
      if (way && z > ROPE) floor.door.push(j * N + i);
      if ((!onFloor(x, z) && !(way && z <= ROPE)) || (keep && Math.hypot(x - keep.x, z - keep.z) < CARD_KEEP)) floor.block[j * N + i] = 1;
      if (!onPath(x, z)) path.block[j * N + i] = 1;
    }
  }
  yield;
  floor.shut = field(floor.block);
  yield;
  // And as it is with the door open, for when it opens: the carried light goes by it from the start, so nothing by the door brightens at once then.
  for (const k of floor.door) floor.block[k] = 0;
  floor.open = { dist: yield* fielding(floor.block) };
  for (const k of floor.door) floor.block[k] = 1;
  floor.dist = floor.shut;
  path.dist = field(path.block);
  return { floor, path, tris };
}

// The carried light's share at a clearance (engine.setView's view.lamp): full in the open, and
// falling with the square of the lamp's distance to the nearest wall inside LAMP_NEAR, so stone a
// step away is lit as stone in the open is, not washed flat (the lamp rides lanternBack, 0.9 m,
// behind the eye). The fill (walkFill) still lights it.
const LAMP_NEAR = 2.6;
const lampAt = (clear) => clamp(((clear + 0.9) / LAMP_NEAR) ** 2, 0.2, 1);

// Clearance at a point: metres from the cell centre to the nearest blocked cell's, bilinear.
function room(g, x, z) {
  if (g.clear) return g.clear(x, z);                                 // the town's ground, computed
  const fx = (x + HALF) / CELL - 0.5;
  const fz = (z + HALF) / CELL - 0.5;
  const i = Math.floor(fx);
  const j = Math.floor(fz);
  if (i < 0 || j < 0 || i >= N - 1 || j >= N - 1) return 0;
  const tx = fx - i;
  const tz = fz - j;
  const d = g.dist;
  const k = j * N + i;
  return (d[k] * (1 - tx) + d[k + 1] * tx) * (1 - tz) + (d[k + N] * (1 - tx) + d[k + N + 1] * tx) * tz;
}
function away(g, x, z, out) {
  out.x = room(g, x + CELL, z) - room(g, x - CELL, z);
  out.z = room(g, x, z + CELL) - room(g, x, z - CELL);
  const l = Math.hypot(out.x, out.z) || 1;
  out.x /= l;
  out.z /= l;
  return out;
}

// ---- the page's controls, which the props drive (one state, two views) ----

const $ = (s) => document.querySelector(s);
const chipId = (b) => {
  const label = b.textContent.replace(/\s*\(\d+\)\s*$/, '').trim();
  return label === 'All posts' ? null : label === 'Other topics' ? 'other' : slugify(label);
};
const pageTopic = () => new URLSearchParams(window.location.search).get('topic');
const page = {
  flip: () => $('#home .card-turn')?.click(),
  step: (i) => document.querySelectorAll('#feature .pipe-node')[i]?.click(),
  row: (id) => $('#portfolio .project-row[data-project-id="' + CSS.escape(id) + '"]'),
  async project(slug) {
    let row = page.row(slug);
    if (!row) {
      $('#tab-all')?.click();
      await nextFrame();
      row = page.row(slug);
    }
    if (row && row.getAttribute('aria-expanded') !== 'true') row.click();
  },
  chip: (id) => [...document.querySelectorAll('#writing .topic-filter button')].find((b) => chipId(b) === id),
  link: (slug) => $('#writing a[href^="/writing/' + CSS.escape(slug) + '"]'),
  async post(slug) {
    let a = page.link(slug);
    if (!a) {                                                         // hidden by a topic, or by words left in the search
      page.chip(null)?.click();
      $('#writing .post-search.open .post-search-close')?.click();
      await nextFrame();
      a = page.link(slug);
    }
    a?.click();
  },
  topic(id) {
    const b = page.chip(id);
    if (b && b.getAttribute('aria-pressed') !== 'true') b.click();
  },
  view(v) {
    const b = [...document.querySelectorAll('#resume .resume-toggle button')].find((x) => x.textContent.trim().toLowerCase() === v);
    if (b && b.getAttribute('aria-checked') !== 'true') b.click();
  },
};
// The element a station docks as its panel (the HUD's panelOf), or null.
function panelOf(station) {
  if (station === 'table') return $('.gm-root') ?? $('main > .gm-tile-wrap');
  const sel = { about: '#about', skills: '#skills', engine: '#feature', projects: '#portfolio', resume: '#resume', education: '#resume', writing: '#writing', contact: '#contact' }[station];
  return sel ? $(sel) : null;
}
// The section that holds the screen (the HUD's rule), as the station walk mode starts at.
function stationInView() {
  let current = null;
  for (const el of document.querySelectorAll('main > section')) {
    if (el.getBoundingClientRect().top - 80 <= 0 || !current) current = el;
    else break;
  }
  if (!current) return 'card';
  if (current.matches('.gm-tile-wrap')) return 'table';
  const id = SECTION_STATION[current.id] ?? 'card';
  return id === 'resume' && snapshot().resume?.view === 'education' ? 'education' : id;
}

export function createWalk(engine) {
  const canvas = engine.canvas;
  const A = anchors('rotunda');
  const exp = content.resume.experience;
  const landingHash = (i) => exp[exp.length - 1 - i]?.hash ?? null;   // landing 0 (SW) holds the oldest commit
  let plan = null;                                                    // { floor, path, nodes } once built
  const st = { x: 0, z: 10, level: 'floor', stair: false, yaw: 0, pitch: 0, eye: EYE, fov: FOV };  // stair: on the stair's lane
  const mo = { speed: 0, fwd: 0, side: 0, dx: 0, dz: 0, widen: 0, hold: 1, stuck: false };           // walking: m/s, the way by the keys and in the room (unit, and shorter while it turns about), the lens opened (degrees), the share of the pace a climb leaves (climbing()), whether the last stride met something (STUCK)
  const keys = new Set();
  let on = false;
  let exitBack = false;
  let ignorePop = false;
  let restoreScroll = null;
  let last = 0;
  let glide = null;
  let drag = null;
  let seated = null;
  let near = '';
  let hovered = null;
  let hoverKey = '';
  let pointer = null;
  let pickRaf = 0;
  let offDrive = null;
  let lift = 0;                                                       // the eye over where it should stand, easing out (a glide stopped on the stair)
  let hop = 0;                                                        // the feet over the ground, in a jump
  let vy = 0;                                                         // and how fast they rise
  let again = 0;                                                      // a Space pressed in the air: for how many seconds yet it counts
  let landed = Infinity;                                              // seconds since the last landing
  let look = 'free';                                                  // the mouse: 'mouse' (it looks, captured or not), 'free' (the visitor has the cursor)
  let handed = false;                                                 // the visitor asked for the cursor (Escape): no looking until a click or a step
  let lastAt = null;                                                  // where the mouse last was, not captured: its next movement is measured from here
  let freeing = false;                                                // the lock let go by this controller, not by the browser
  let letGo = -Infinity;                                              // when the browser last let it go by itself (Esc)
  let probe = null;                                                   // the feet after each sub-step, for the collision probe
  const n = { x: 0, z: 0 };
  const view = { pos: new THREE.Vector3(), quat: new THREE.Quaternion(), fov: FOV };
  const euler = new THREE.Euler(0, 0, 0, 'YXZ');
  const ray = new THREE.Raycaster();
  const ndc = new THREE.Vector2();

  // The village (village/index.js), once it stands outside the door; and whether it has been asked for.
  let town = null;
  let townJob = null;
  let hint = '';                                                      // the actor under the centre: its verb is asked again as it moves
  const heightOf = (level, x, z) => (level === 'path' ? pathY(unwrap(bearingOf(x, z))) : level === 'town' ? made.ground.height(x, z) : 0);
  const feet = () => (st.level === 'path' ? walkY(unwrap(bearingOf(st.x, st.z))) : st.level === 'town' ? made.ground.height(st.x, st.z) : 0);
  const gridOf = (level) => (level === 'path' ? plan.path : level === 'town' ? made.ground : plan.floor);
  // Fetched and built on the first entry, or before it (prepare()), and into any register built between two walks. The room is
  // walked meanwhile, and into the doorway (ROPE); without it (a chunk or a build that failed) there is no way on.
  let made = null;                                                    // the village once made; town only while it stands in the register on screen. Nobody is outdoors before it is made, and its ground and its names stay: they are asked of this
  function openTown(ahead = false) {
    if (town && engine.inspect().annex) {
      if (!ahead) town.again().then((built) => built && on && town.start(visitor));
      return;
    }
    if (townJob) {
      if (!ahead) engine.hurry();
      return;
    }
    if (town) {
      town = null;
      shutDoor();
    }
    const opts = { ahead };
    const job = made ? made.again(opts).then((built) => built && made) : import('./village/index.js').then(({ createVillage }) => createVillage(engine, opts));
    townJob = job.then((stands) => {
      if (!stands) throw new Error('the village was not built');
      made = stands;
      town = made;
      townJob = null;
      if (import.meta.env.DEV) window.__village = { ...made.probe(), probe: made.probe, ground: made.ground, aim: made.aim, verb: made.verb, press: made.press, stand: made.stand, settled: made.settled, clear: made.ground.clear };  // for scripts/check-village.mjs; not in the build
      if (plan) opened();
      doorSign();
      if (on) town.start(visitor);
      else engine.annex(null);
    }).catch((e) => {
      townJob = null;
      if (ahead && on) {
        openTown();                                                   // the register changed under it as the visitor came in
        return;
      }
      if (!ahead) console.warn('world: the village did not load', e);
      engine.annex(null);
      doorSign();
    });
  }
  // Before anybody walks (World.jsx, once the page is live): the plan and the town, at the page's idle times. now: they are reaching for the button.
  function prepare(now = false) {
    if (on) return;
    if (now) engine.hurry(false);
    ready().then(() => on || openTown(true), () => {});
  }
  // Before the door while it is shut, and facing it: why, for the HUD to say. 'waking' while the town is on its way, 'shut' when it did not come.
  function doorSign() {
    const shut = on && !town && st.level === 'floor' && st.z > SIGN.z && Math.abs(st.x) < SIGN.half && Math.cos(st.yaw) < -0.5;
    const next = !shut ? '' : townJob ? 'waking' : 'shut';
    if (next === (html().getAttribute('data-walk-door') ?? '')) return;
    if (next) html().setAttribute('data-walk-door', next);
    else html().removeAttribute('data-walk-door');
  }
  function shutDoor() {
    if (!plan) return;
    for (const k of plan.floor.door) plan.floor.block[k] = 1;
    plan.floor.dist = plan.floor.shut;
  }
  function opened() {
    for (const k of plan.floor.door) plan.floor.block[k] = 0;
    plan.floor.dist = plan.floor.open.dist;
  }
  const visitor = () => ({ x: view.pos.x, y: view.pos.y, z: view.pos.z, yaw: st.yaw, pitch: st.pitch, speed: glide ? RUN : mo.speed, out: st.level === 'town' });
  // Over the door's middle, from the one ground to the other.
  function cross() {
    if (!town || !inDoor(st.x, st.z)) return;
    if (st.level === 'floor' && st.z > DOOR_HAND) st.level = 'town';
    else if (st.level === 'town' && st.z <= DOOR_HAND) st.level = 'floor';
  }
  // The stair's lane: at each bearing from the apron before the foot to the first landing, the
  // span of radius a body can stand in. It is read off the path's grid, which holds the apron as
  // well: where the grid leaves STAIR_CLEAR to both sides on the stair (a metre of it at the foot,
  // beside the door's pilaster), and the floor's own CLEAR at the two ends, where the visitor is
  // handed on. Past either end of the stair the lane opens as a funnel, LANE.cone to each side.
  function lane() {
    const rows = Math.round((LANE.to - LANE.from) / LANE.step) + 1;
    const lo = new Float32Array(rows).fill(NaN);
    const hi = new Float32Array(rows).fill(NaN);
    const span = (i, ref) => {  // the free span at a row that is nearest ref
      const u = LANE.from + i * LANE.step;
      const need = u <= STAIR.from - 2 || u >= STAIR.to + 1 ? CLEAR : STAIR_CLEAR;
      let best = null;
      let bestD = Infinity;
      let a = null;
      let b = 0;
      const close = () => {
        if (a === null) return;
        const d = ref < a ? a - ref : ref > b ? ref - b : 0;
        if (d < bestD) {
          best = [a, b];
          bestD = d;
        }
        a = null;
      };
      for (let r = pathInner(u); r <= WALL + 1e-9; r += 0.01) {
        if (room(plan.path, ...at(u, r)) >= need) {
          if (a === null) a = r;
          b = r;
        } else close();
      }
      close();
      return best;
    };
    const mid = Math.round(((STAIR.from + STAIR.to) / 2 - LANE.from) / LANE.step);
    for (const dir of [1, -1]) {
      let ref = (STAIR.edge + WALL) / 2;
      for (let i = dir > 0 ? mid : mid - 1; i >= 0 && i < rows; i += dir) {
        const s = span(i, ref);
        if (!s) break;          // shut: the lane ends here
        lo[i] = s[0];
        hi[i] = s[1];
        ref = (s[0] + s[1]) / 2;
      }
    }
    const row = (u) => Math.round((u - LANE.from) / LANE.step);
    const funnel = (neck, dir) => {
      for (let i = neck + dir; i >= 0 && i < rows; i += dir) {
        const aside = LANE.cone * Math.abs(i - neck) * LANE.step * RAD * (STAIR.edge + WALL) / 2;
        lo[i] = Math.max(lo[i], lo[neck] - aside);
        hi[i] = Math.min(hi[i], hi[neck] + aside);
        if (!(lo[i] <= hi[i])) lo[i] = hi[i] = NaN;
      }
    };
    funnel(row(STAIR.from - 1), -1);
    funnel(row(STAIR.to + 0.5), 1);
    return { lo, hi, rows };
  }
  // The lane's span at a bearing, or null off it and where it is shut.
  function laneAt(u) {
    const L = plan.lane;
    const f = (u - LANE.from) / LANE.step;
    if (!(f >= 0 && f <= L.rows - 1)) return null;
    const i = Math.min(L.rows - 2, Math.floor(f));
    const t = f - i;
    const lo = L.lo[i] + (L.lo[i + 1] - L.lo[i]) * t;
    const hi = L.hi[i] + (L.hi[i + 1] - L.hi[i]) * t;
    return lo <= hi ? [lo, hi] : null;                               // NaN compares false: a shut row
  }

  // A glide stopped part way: the level under the eye, and a free spot on it.
  function halt() {
    if (!glide) return;
    const eye = glide.eyeY;
    const u = unwrap(bearingOf(st.x, st.z));
    st.level = town?.ground.outside(st.x, st.z) ? 'town' : u >= STAIR.from && onPath(st.x, st.z) && Math.abs(heightOf('path', st.x, st.z) - (eye - EYE)) < 0.5 ? 'path' : 'floor';
    const span = st.level === 'path' && u < STAIR.to + 0.5 ? laneAt(u) : null;
    st.stair = !!span;
    if (span) [st.x, st.z] = at(u, clamp(Math.hypot(st.x, st.z), span[0], span[1]));
    else [st.x, st.z] = snap(st.level, st.x, st.z, 0);
    st.fov = FOV;
    glide = null;
    lift = eye - (feet() + EYE);                                      // the glide rode the ramp; the eye eases onto the tread
    commit();
  }

  // The nearest free spot to a point on a level, within two metres.
  function snap(level, x, z, margin = 0.06) {
    const g = gridOf(level);
    if (room(g, x, z) >= CLEAR + margin) return [x, z];
    for (let r = CELL; r <= 2; r += CELL) {
      const k = Math.ceil((2 * Math.PI * r) / CELL);
      let best = null;
      for (let s = 0; s < k; s += 1) {
        const a = (2 * Math.PI * s) / k;
        const px = x + Math.cos(a) * r;
        const pz = z + Math.sin(a) * r;
        const d = room(g, px, pz);
        if (d >= CLEAR + margin && (!best || d > best[2])) best = [px, pz, d];
      }
      if (best) return [best[0], best[1]];
    }
    return [x, z];
  }
  const clearLine = (level, ax, az, bx, bz) => {
    const g = gridOf(level);
    const k = Math.ceil(Math.hypot(bx - ax, bz - az) / 0.1);
    for (let s = 0; s <= k; s += 1) if (room(g, ax + ((bx - ax) * s) / k, az + ((bz - az) * s) / k) < CLEAR) return false;
    return true;
  };

  // Where a station is stood at: its walk camera, on the floor at eye height (the landing above the
  // stair for the gallery when asked for it, landing i for the git log's commits).
  // On a landing, the visitor looks on up the helix and down into the room: the next commits ahead,
  // the floor and the stations below, the landing's own plaque at the left edge.
  function landing(i) {
    const u = 225 + 45 * i;
    // Back against the wall, looking up the gallery to the landings ahead (from HEAD, back down
    // them): their plaques read across the well, the dome over them. Turned well off the room so
    // the landing's own plaque, node and rail stay below the frame; facing them from a metre off,
    // the node's glow and the rail filled the view.
    const turn = i < 6 ? -55 : 50;                                     // degrees off facing the room; negative is up the helix
    const [x, z] = snap('path', ...at(u, WALL - RADIUS - 0.05));
    const [ox, oz] = at(u + turn, 1);
    return { x, z, level: 'path', yaw: Math.atan2(ox, oz), pitch: i < 6 ? 0.21 : 0.1, landing: i };   // from HEAD the plaques looked back on sit lower
  }
  function standAt(id, { gallery = false } = {}) {
    if (id === 'resume' && gallery) return landing(0);
    const cam = STATIONS[id].cams.walk;
    const f = frame(A[id]);
    const p = new THREE.Vector3(...cam.pos).applyMatrix4(f);
    const l = new THREE.Vector3(...cam.look).applyMatrix4(f);
    const [x, z] = snap('floor', p.x, p.z);
    const d = l.sub(new THREE.Vector3(x, EYE, z)).normalize();
    return { x, z, level: 'floor', yaw: Math.atan2(-d.x, -d.z), pitch: clamp(Math.asin(d.y), -PITCH_MAX, PITCH_MAX), ...(id === 'resume' && { fov: cam.fov }) };
  }

  // Where each station is, for the nearest one and for reach: a point and the pad round it.
  const FOCUS = {};
  for (const b of BAYS) FOCUS[b.station] = { x: b.o[0] * (MOUTH - 0.6), z: b.o[1] * (MOUTH - 0.6), pad: 0 };
  FOCUS.card = { x: 0, z: 0, pad: 3 };
  FOCUS.table = { x: A.table.pos[0], z: A.table.pos[2], pad: 1.3 };
  const stele = at(205, STAIR.edge - 0.91);                          // stations/resume.js
  FOCUS.resume = { x: stele[0], z: stele[1], pad: -1 };              // the stele: only close by, the gallery is the station
  const reachOf = (id) => {
    if (id === 'resume' && st.level === 'path') return 0;
    if (bayAt(st.x, st.z, -0.2)?.station === id) return 0;
    const f = FOCUS[id];
    return f ? Math.max(0, Math.hypot(st.x - f.x, st.z - f.z) - f.pad) : Infinity;
  };
  // The station the visitor is at: the gallery's, a bay's while in it, the oculus while looking up
  // at it; else the one last reached until another comes within REACH and nearer.
  function nearest() {
    if (seated) return 'table';
    if (st.level === 'town') return 'forecourt';
    if (st.level === 'path' && heightOf('path', st.x, st.z) > 0.6) return 'resume';
    const bay = bayAt(st.x, st.z, -0.2);
    if (bay) return bay.station;
    if (st.pitch > 0.9) return 'sky';
    const ids = Object.keys(FOCUS);
    let best = FOCUS[near] ? near : null;
    let bestD = best ? reachOf(best) : Infinity;
    for (const id of ids) {
      const d = reachOf(id);
      if (d <= REACH && d < bestD - 0.3) {
        best = id;
        bestD = d;
      }
    }
    return best ?? ids.reduce((a, b) => (reachOf(b) < reachOf(a) ? b : a));
  }
  let pinned = false;                                                 // arrived by glide: that station holds until the visitor moves
  let place = '';
  function track() {
    doorSign();
    // Outdoors, what the part of the town the visitor is in is called: the HUD shows it for the station's name.
    const here = st.level === 'town' ? made.placeAt(st.x, st.z, place) : '';
    if (here !== place) {
      place = here;
      if (place) html().setAttribute('data-walk-place', place);
      else html().removeAttribute('data-walk-place');
    }
    if (pinned) return;
    const id = nearest();
    if (id !== near) {
      near = id;
      if (on) html().setAttribute('data-walk-station', id);
    }
  }

  // ---- the plan: grids and the glide graph ----

  // Made once, before the first entry, in slices between the page's frames.
  let planning = null;
  let planned = false;
  let asked = null;                                                   // an entry that waits for it: enter()'s options
  function ready() {
    planning ??= sliced(build(), pacing(turn, () => on || !!asked, SLICE_MS)).catch((e) => {
      planning = null;
      throw e;
    });
    return planning;
  }
  function* build() {
    const { scene } = engine.inspect();
    if (!scene) throw new Error('walk: no room to walk in');
    const t0 = performance.now();
    const { floor, path, tris } = yield* footprints(scene);
    yield;
    plan = { floor, path, nodes: [], tris };
    plan.lane = lane();
    yield;
    const nodes = plan.nodes;
    const add = (x, z, level, u = null) => nodes.push({ x, z, level, u, edges: [] }) - 1;
    const link = (a, b) => {
      const d = Math.hypot(nodes[a].x - nodes[b].x, nodes[a].z - nodes[b].z) + Math.abs(heightOf(nodes[a].level, nodes[a].x, nodes[a].z) - heightOf(nodes[b].level, nodes[b].x, nodes[b].z));
      nodes[a].edges.push([b, d]);
      nodes[b].edges.push([a, d]);
    };
    // The floor: three rings and the bays' mouths, linked where nothing is between.
    const floorAt = (x, z) => {
      const [sx, sz] = snap('floor', x, z, 0.1);
      if (room(plan.floor, sx, sz) >= CLEAR + 0.05) add(sx, sz, 'floor');
    };
    for (const [r, every] of [[4.6, 30], [7.4, 20], [9.6, 15], [11.4, 15]]) for (let b = 0; b < 360; b += every) floorAt(...at(b, r));
    for (const b of BAYS) for (const d of [-1.2, 1.0]) floorAt(b.o[0] * (MOUTH + d), b.o[1] * (MOUTH + d));
    // Before the stair's foot: where the lane begins, and a stride back from it into the room.
    const mouth = laneAt(LANE.from + 1) ?? [WALL - 0.9, WALL - 0.9];
    floorAt(...at(LANE.from + 1, (mouth[0] + mouth[1]) / 2));
    floorAt(...at(LANE.from - 2.5, WALL - 1.3));
    const floors = nodes.length;
    for (let a = 0; a < floors; a += 1) {
      for (let b = a + 1; b < floors; b += 1) {
        if (Math.hypot(nodes[a].x - nodes[b].x, nodes[a].z - nodes[b].z) <= 7 && clearLine('floor', nodes[a].x, nodes[a].z, nodes[b].x, nodes[b].z)) link(a, b);
      }
    }
    // The path: the stair's foot to HEAD, a node every two degrees down its middle.
    let prev = -1;
    plan.foot = -1;
    for (let u = STAIR.from - 1.5; u <= PATH.to - 0.5; u += 2) {
      const span = u < STAIR.to + 0.5 ? laneAt(u) : null;                 // on the stair, down the lane's middle
      const [x, z] = span ? at(u, (span[0] + span[1]) / 2) : snap('path', ...at(u, (pathInner(u) + WALL) / 2 + 0.1), 0.02);
      const k = add(x, z, 'path', u);
      if (prev >= 0) link(prev, k);
      else plan.foot = k;
      prev = k;
    }
    // The foot of the stair joins the floor where a stride can step between them.
    const foot = nodes[plan.foot];
    let best = -1;
    let bestD = Infinity;
    for (let k = 0; k < floors; k += 1) {
      const d = Math.hypot(nodes[k].x - foot.x, nodes[k].z - foot.z);
      if (d < bestD && clearLine('floor', nodes[k].x, nodes[k].z, ...snap('floor', foot.x, foot.z))) {
        best = k;
        bestD = d;
      }
    }
    if (best >= 0) link(best, plan.foot);
    plan.ms = performance.now() - t0;
    planned = true;
  }

  // A route on the glide graph from where the visitor is to a stand, as eye points.
  function route(to, from = st) {
    if (from.level === 'town') {                                      // in by the door first
      const [x, z] = DOOR_LEG;
      const out = made.ground.path([from.x, from.z], [0, DOOR_HAND]) ?? [[from.x, from.z], [0, DOOR_HAND]];
      return [...out.map(([px, pz]) => new THREE.Vector3(px, heightOf('town', px, pz) + EYE, pz)), ...route(to, { x, z, level: 'floor' })];
    }
    const nodes = plan.nodes;
    const temp = [];
    const join = (p) => {
      const k = nodes.push({ x: p.x, z: p.z, level: p.level, u: p.level === 'path' ? unwrap(bearingOf(p.x, p.z)) : null, edges: [] }) - 1;
      temp.push(k);
      for (let o = 0; o < k; o += 1) {
        const q = nodes[o];
        if (q.level !== p.level) continue;
        let ok;
        if (p.level === 'path') ok = q.u !== null && Math.abs(q.u - nodes[k].u) <= 2.01;
        else ok = Math.hypot(q.x - p.x, q.z - p.z) <= 9 && clearLine('floor', p.x, p.z, q.x, q.z);
        if (!ok) continue;
        const d = Math.hypot(q.x - p.x, q.z - p.z);
        nodes[k].edges.push([o, d]);
        q.edges.push([k, d]);
      }
      return k;
    };
    const s = join(from);
    const g = join(to);
    const dist = new Map([[s, 0]]);
    const back = new Map();
    const open = new Set([s]);
    while (open.size) {
      let u = -1;
      let du = Infinity;
      for (const k of open) if (dist.get(k) < du) { u = k; du = dist.get(k); }
      open.delete(u);
      if (u === g) break;
      for (const [v, w] of nodes[u].edges) {
        const d = du + w;
        if (d < (dist.get(v) ?? Infinity)) {
          dist.set(v, d);
          back.set(v, u);
          open.add(v);
        }
      }
    }
    const chain = [];
    if (dist.has(g)) for (let k = g; k !== undefined; k = back.get(k)) chain.unshift(nodes[k]);
    else chain.push(nodes[s], nodes[g]);
    for (const k of temp.reverse()) {
      for (const q of nodes) q.edges = q.edges.filter(([v]) => v !== k);
      nodes.splice(k, 1);
    }
    return chain.map((q) => new THREE.Vector3(q.x, heightOf(q.level, q.x, q.z) + EYE, q.z));
  }

  // ---- the camera ----

  const dip = () => (landed < 0.4 ? DIP * (landed / DIP_AT) * Math.exp(1 - landed / DIP_AT) : 0);
  const grounded = () => { [hop, vy, again, landed] = [0, 0, 0, Infinity]; };      // no jump, nor anything left of one
  function aim() {
    view.pos.set(st.x, glide?.eyeY ?? (seated ? st.eye : feet() + EYE + lift + hop - dip()), st.z);
    euler.set(st.pitch, st.yaw, 0, 'YXZ');
    view.quat.setFromEuler(euler);
    view.fov = st.fov + mo.widen;
    view.out = st.level === 'town';
  }
  function commit() {
    aim();
    view.lamp = plan ? lampAt(room(st.level === 'floor' ? plan.floor.open : gridOf(st.level), st.x, st.z)) : 1;
    engine.setView(view);
    eyeTo();
  }
  // The card turns to the eye (stations/card.js, through the bridge, which passes on only a change:
  // a look round from one spot tells it nothing).
  // Outdoors it stands facing the door: turning it draws the room's shadow maps again with every step.
  const eyeTo = () => emit('card', { eye: st.level === 'town' ? { x: 0, y: EYE, z: DOOR_LEG[1] } : { x: view.pos.x, y: view.pos.y, z: view.pos.z } });

  // A glide along eye points, turning from the present view to the end's; feet land at the end.
  function glideAlong(points, end, ms = null) {
    const pts = [];
    for (const p of points) if (!pts.length || p.distanceTo(pts[pts.length - 1]) > 0.05) pts.push(p);
    if (pts.length < 2) pts.push(pts[0].clone());
    const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal');
    const len = curve.getLength();
    const samples = curve.getSpacedPoints(Math.max(2, Math.ceil(len / 0.1)));
    const dur = ms ?? GLIDE_MS;
    glide = { samples, len, t0: null, dur, from: { yaw: st.yaw, pitch: st.pitch, fov: st.fov + mo.widen }, end, eyeY: samples[0].y };
    mo.speed = 0;
    mo.widen = 0;
    engine.wake();
  }
  function stepGlide(now) {
    if (glide.t0 === null) glide.t0 = now;
    const u = clamp((now - glide.t0) / glide.dur, 0, 1);
    const e = 1 - (1 - u) ** 4;                                       // eased out, as herdr-world's glides are
    const S = glide.samples;
    const s = e * (S.length - 1);
    const i = Math.min(S.length - 2, Math.floor(s));
    const p = new THREE.Vector3().lerpVectors(S[i], S[i + 1], s - i);
    st.x = p.x;
    st.z = p.z;
    glide.eyeY = p.y;
    const { from, end } = glide;
    // The view turns straight from where it looked to the end's, on the same ease as the feet, as
    // herdr-world's glides do: steered along the route in 700 ms it whipped round every corner.
    st.yaw = angle(from.yaw, end.yaw, e);
    st.pitch = from.pitch + (end.pitch - from.pitch) * e;
    st.fov = from.fov + ((end.fov ?? FOV) - from.fov) * e;
    if (u >= 1) {
      st.x = end.x;
      st.z = end.z;
      st.level = end.level;
      st.stair = false;
      st.yaw = end.yaw;
      st.pitch = end.pitch;
      st.fov = end.fov ?? FOV;
      if (end.eye !== undefined) st.eye = end.eye;
      if (end.station && end.station !== near) {
        near = end.station;                                           // arrived: the station glided to, however far its stand is
        html().setAttribute('data-walk-station', near);
      }
      pinned = !!end.station;
      glide = null;
      after();
    }
  }
  function after() {
    track();
    if (aimed()) pointer = middle();                                  // the keys moved the view: what the centre is on now
    if (pointer) schedulePick();
  }

  function goTo(id) {
    if (!plan || !on) return;                                     // the driver runs only while walking: a glide begun outside would never end
    // Resume: from the floor, first to the station's walk view (the helix seen from below, as the
    // board has it); pressed again there, up the stair to the first landing; on the gallery, on to
    // the next landing.
    let to;
    if (id === 'resume' && st.level === 'path') {
      const u = unwrap(bearingOf(st.x, st.z));
      const here = clamp(Math.round((u - 225) / 45), 0, 6);
      const onIt = Math.abs(u - (225 + 45 * here)) < G.landingHalf;
      to = landing(onIt ? (here + 1) % 7 : here);
    } else to = standAt(id, { gallery: id === 'resume' && pinned && near === 'resume' });
    const far = st.level === 'town' ? GLIDE_MS + 12 * Math.hypot(st.x, st.z - DOOR_HAND) : null;   // the length of the piazza takes longer than the room, and the town longer than that
    glideAlong(route(to), { fov: FOV, ...to, station: id }, far);
  }

  // ---- walking ----

  // A stride, in steps of 8 cm at most, so a run's stride (35 cm in a 60 Hz frame, 2 m in the
  // longest frame tick allows) never steps over a wall, the card's disc, the parapet or a tread's
  // edge: each step starts clear by CLEAR and goes less than that. Returns how far the visitor went.
  function stride(dx, dz) {
    const k = Math.max(1, Math.ceil(Math.hypot(dx, dz) / 0.08));
    const x0 = st.x;
    const z0 = st.z;
    for (let s = 0; s < k; s += 1) {
      if (!st.stair) caught(dx / k, dz / k);
      if (st.stair && laneStep(dx / k, dz / k)) {
        probe?.push([st.x, st.z, st.level, st.stair]);
        continue;
      }
      if (st.stair) continue;  // the lane is shut ahead
      stepOnce(dx / k, dz / k);
      cross();
      probe?.push([st.x, st.z, st.level, st.stair]);
    }
    return [st.x - x0, st.z - z0];
  }
  // Onto the lane: from the apron heading up the stair, from the landing heading down it, within
  // LANE.heading of its line and LANE.reach of its span. The lane then draws the visitor in.
  function caught(dx, dz) {
    const u = unwrap(bearingOf(st.x, st.z));
    const low = st.level === 'floor' && u >= LANE.from && u < STAIR.from;
    const high = st.level === 'path' && u > STAIR.to && u <= LANE.to;
    if (!low && !high) return;
    const span = laneAt(u);
    const r = Math.hypot(st.x, st.z);
    if (!span) return;
    const off = Math.max(span[0] - r, r - span[1]);
    const along = dx * Math.cos(u * RAD) + dz * Math.sin(u * RAD);  // toward rising bearings: up the stair
    if (off <= LANE.reach && (low ? along : -along) >= LANE.heading * Math.hypot(dx, dz)) st.stair = true;
    // Nobody steps onto the treads off the lane.
    else if (high && off <= 3 * LANE.reach && unwrap(bearingOf(st.x + dx, st.z + dz)) <= STAIR.to) st.stair = true;
  }
  // A step on the lane: along it at the stair's pace (in full when the heading is within 60
  // degrees of it, so a stair that curves is climbed without steering), aside within its span.
  // On the apron and the landing the lane holds only a visitor heading for the stair; anyone else
  // is handed back to the floor or the gallery where they stand, if there is room to stand there.
  // Returns false when it lets go, or when the lane is shut ahead.
  function laneStep(dx, dz) {
    const u = unwrap(bearingOf(st.x, st.z));
    const r = Math.hypot(st.x, st.z);
    const d = Math.hypot(dx, dz);
    const cu = Math.cos(u * RAD);
    const su = Math.sin(u * RAD);
    const along = dx * cu + dz * su;
    const aside = dx * su - dz * cu;                                // outward, to the wall
    const low = u < STAIR.from;
    const high = u > STAIR.to;
    if ((low && along < LANE.heading * d) || (high && -along < LANE.heading * d)) {
      if (room(gridOf(low ? 'floor' : 'path'), st.x, st.z) >= CLEAR) {
        st.stair = false;
        st.level = low ? 'floor' : 'path';
        return false;
      }
    }
    // A step aside is not a step along.
    const go = Math.abs(along) < LANE.heading * d ? 0 : Math.sign(along) * Math.min(Math.abs(along) * 2, d);
    let u2 = u + (go * pace(u, mo.speed)) / (r * RAD);
    if (u2 < LANE.from || u2 > LANE.to) {                           // off its end: the lane's ends stand in the open
      st.stair = false;
      st.level = u2 < STAIR.from ? 'floor' : 'path';
      return false;
    }
    const span = laneAt(u2);
    if (!span) return false;
    let r2 = r + aside * 0.6;
    if (r < span[0] - LANE.jog || r > span[1] + LANE.jog) {         // a jog in the lane's edge (the door's pilaster beside the foot): across to it first, then on
      u2 = u;
      r2 = r < span[0] ? Math.min(span[0], r + d) : Math.max(span[1], r - d);
    } else if (r2 < span[0]) r2 = Math.min(span[0], Math.max(r2, r) + d);  // drawn in no faster than a stride
    else if (r2 > span[1]) r2 = Math.max(span[1], Math.min(r2, r) - d);
    [st.x, st.z] = at(u2, r2);
    st.level = u2 >= STAIR.from ? 'path' : 'floor';
    return true;
  }
  function stepOnce(dx, dz) {
    const g = gridOf(st.level);
    let x = st.x + dx;
    let z = st.z + dz;
    if (room(g, x, z) >= CLEAR) {
      st.x = x;
      st.z = z;
      return;
    }
    // Slide along what was met: drop the part of the stride that goes into it, then stand clear.
    away(g, x, z, n);
    const into = dx * n.x + dz * n.z;
    if (into < 0) {
      dx -= n.x * into;
      dz -= n.z * into;
    }
    x = st.x + dx;
    z = st.z + dz;
    let d = room(g, x, z);
    if (d < CLEAR) {
      away(g, x, z, n);
      x += n.x * (CLEAR - d);
      z += n.z * (CLEAR - d);
      d = room(g, x, z);
    }
    if (d >= CLEAR - 1e-3) {
      st.x = x;
      st.z = z;
    }
  }
  const held = (...codes) => codes.some((c) => keys.has(c));
  // Q turns the view left and E right (SPEC.md, "Phase 8"), at TURN rising to FAST_TURN over
  // TURN_UP while the key stays down; both or neither is no turn, and a change starts slow again.
  // The turn runs on the keys' own clock, from the press to the release as the events time them,
  // so a second held is the same turn however few frames were drawn in it (a step forward is
  // capped at 50 ms a frame for the collision's sake; a turn meets nothing).
  const spin = { way: 0, start: 0, at: 0, owed: false };             // which way, since when, turned up to when (ms); a turn not yet drawn
  const swept = (t) => TURN * t + (FAST_TURN - TURN) * (t < TURN_UP ? (t * t) / (2 * TURN_UP) : t - TURN_UP / 2);  // radians, t seconds into a held turn
  function spun(now) {
    if (!spin.way || now <= spin.at) return false;
    const to = Math.min(now, spin.at + 250);                          // a stalled tab is not a quarter second of turning
    st.yaw += spin.way * (swept((to - spin.start) / 1000) - swept((spin.at - spin.start) / 1000));
    spin.start += now - to;
    spin.at = now;
    return true;
  }
  function respin(now) {                                              // after a turn key went down or came up
    if (spun(now)) spin.owed = true;
    const way = (held('KeyQ') ? 1 : 0) - (held('KeyE') ? 1 : 0);
    if (way === spin.way) return;
    spin.way = way;
    spin.start = now;
    spin.at = now;
    engine.wake();
  }
  // The share of the stride a climb outdoors leaves the visitor (CLIMB), eased. Ground nobody can stand on is no climb: the walk on a wall one runs along the foot of.
  function climbing(dt) {
    if (st.level !== 'town') return (mo.hold = 1);
    const { height, still } = made.ground;
    const h = height(st.x, st.z);
    const unit = Math.hypot(mo.dx, mo.dz) || 1;
    let steep = 0;
    for (const l of [0.6, Math.max(1.2, mo.speed * FORE), -0.6]) {
      const x = st.x + (mo.dx / unit) * l;
      const z = st.z + (mo.dz / unit) * l;
      const slope = Math.abs((height(x, z) - h) / l);
      if (slope > steep && (slope <= STEEP || still(x, z) > 0)) steep = slope;
    }
    const share = steep > STEEP ? Math.min(1, CLIMB / (steep * Math.max(mo.speed, 1))) : 1;
    mo.hold = share + (mo.hold - share) * Math.exp(-dt / HOLD_EASE[share < mo.hold ? 0 : 1]);
    return mo.hold;
  }
  // A frame's walk, herdr-world's curve (walker.js update()): a move key brings the visitor from
  // rest to WALK in WALK_UP, then builds to JOG over JOG_UP while it stays held; Shift goes on up to
  // RUN; another key eases the way over (SWAY), before the view turns it, so the mouse never lags;
  // a release brakes (BRAKE), the last of the stride taken as it dies away. The lens opens with
  // the speed made good over WALK. Against something, and on the indoor stair, the pace is WALK's, so
  // nobody leaves either at a jog they never ran. Returns true while anything moved.
  function walkFor(dt) {
    const fwd = (held('KeyW', 'ArrowUp') ? 1 : 0) - (held('KeyS', 'ArrowDown') ? 1 : 0);
    const side = (held('KeyD', 'ArrowRight') ? 1 : 0) - (held('KeyA', 'ArrowLeft') ? 1 : 0);
    let go = 0;
    if (fwd || side) {
      const l = Math.hypot(fwd, side);
      const sway = mo.speed > 0 ? Math.exp(-dt / SWAY) : 0;           // from rest there is nothing to turn about
      mo.fwd = fwd / l + (mo.fwd - fwd / l) * sway;
      mo.side = side / l + (mo.side - side / l) * sway;
      const s = Math.sin(st.yaw);
      const c = Math.cos(st.yaw);
      mo.dx = -s * mo.fwd + c * mo.side;
      mo.dz = -c * mo.fwd - s * mo.side;
      if (mo.speed > WALK && (mo.stuck || st.stair)) mo.speed = WALK + (mo.speed - WALK) * Math.exp(-dt / STUCK_EASE);
      else if (held('ShiftLeft', 'ShiftRight')) mo.speed = Math.min(st.stair ? WALK : RUN, mo.speed + SHIFT_UP * dt);
      else if (mo.speed < WALK) mo.speed = Math.min(WALK, mo.speed + (WALK * dt) / WALK_UP);
      else if (mo.speed > JOG) mo.speed = Math.max(JOG, mo.speed - SHIFT_UP * dt);
      else if (!st.stair) mo.speed = Math.min(JOG, mo.speed + ((JOG - WALK) * dt) / JOG_UP);
      go = mo.speed * dt;
    } else if (mo.speed > 0) {
      const next = mo.speed * Math.exp(-dt / BRAKE);
      go = (mo.speed - next) * BRAKE;
      mo.speed = next < 0.01 ? 0 : next;
    }
    if (lift) lift = Math.abs(lift) < 0.003 ? 0 : lift * Math.exp(-dt / LIFT_EASE);
    let made = 0;                                                     // the speed this stride made good
    mo.stuck = false;
    if (go > 0) {
      go *= climbing(dt);
      const stood = st.level === 'town' ? feet() : null;
      const [mx, mz] = stride(mo.dx * go, mo.dz * go);
      const rose = stood !== null && st.level === 'town' ? feet() - stood : 0;
      if (Math.abs(rose) > 0.5 * Math.hypot(mx, mz)) lift = clamp(lift - rose, -LIFT_MAX, LIFT_MAX);        // up a kerb, a stair or a row of seats the eye is carried, not jerked
      if (mx || mz) pinned = false;
      const gone = Math.hypot(mx, mz);
      mo.stuck = gone < STUCK * go * Math.hypot(mo.dx, mo.dz);
      made = Math.min(mo.speed, gone / dt);
    }
    const was = mo.widen;
    const target = (WIDEN * Math.max(0, made - WALK)) / (RUN - WALK);
    const next = target + (mo.widen - target) * Math.exp(-dt / WIDEN_EASE);
    mo.widen = Math.abs(next - target) < 0.01 ? target : next;
    return go > 0 || mo.widen !== was || lift !== 0;
  }
  // A Space: off the ground, or, in the air, kept for the landing.
  function leap() {
    if (vy || hop) again = EARLY;
    else vy = JUMP;
  }
  // A frame of a jump: up against GRAVITY, down by FALL, cut at the top and at the landing so that it is exact for any
  // frame length, over whatever the feet stand on as they move. Under the stair the head stops short of its soffit.
  // True in the air, and while the eye dips after it.
  function fly(dt) {
    const dipped = landed < 0.4;
    if (dipped) landed += dt;
    if (!vy && !hop) return dipped;
    for (let left = dt; left > 0;) {
      if (vy > 0) {
        const t = Math.min(left, vy / GRAVITY);
        hop += vy * t - (GRAVITY * t * t) / 2;
        vy = t < left ? 0 : vy - GRAVITY * t;
        left -= t;
        again -= t;
        continue;
      }
      const down = (vy + Math.sqrt(vy * vy + 2 * FALL * hop)) / FALL;   // till the ground
      const t = Math.min(left, down);
      hop += vy * t - (FALL * t * t) / 2;
      vy -= FALL * t;
      left -= t;
      again -= t;
      if (t < down) break;
      hop = 0;
      vy = again > 0 ? JUMP : 0;
      again = 0;
      landed = left;
      if (!vy) break;
    }
    const u = unwrap(bearingOf(st.x, st.z));
    const under = st.level === 'floor' && u > STAIR.from && u < STAIR.to && Math.hypot(st.x, st.z) > STAIR.edge - RADIUS;
    const over = under ? Math.max(0, stairSoffit(u) - 0.2 - EYE) : Infinity;
    if (hop > over) {
      hop = over;
      vy = Math.min(vy, 0);
    }
    return true;
  }
  function tick(now) {
    if (!on || !plan) return false;
    const dt = last ? clamp((now - last) / 1000, 0, 0.1) : 1 / 60;    // a stalled tab is not a long stride
    last = now;
    if (glide) {
      grounded();
      stepGlide(now);
      spin.at = Math.max(spin.at, now);                               // a glide steers the view itself
      commit();
      if (aimKey) aimAt(null);
      return true;
    }
    spun(now);
    const turned = spin.way !== 0 || spin.owed;                       // held, or turned since the last frame: this frame is the turn's
    spin.owed = false;
    if (seated) {                                                     // at the table the view still turns
      if (turned) commit();
      else last = 0;
      return turned;
    }
    const moved = walkFor(dt);
    const flew = fly(dt);
    if (!moved && !turned && !flew) {
      last = 0;
      restedAt ||= now;
      if (Math.abs(now - restedAt) < PICK_STILL_MS || Math.abs(now - pickedAt) > PICK_REST_MS) {
        pickedAt = now;
        after();
      }
      return false;
    }
    restedAt = 0;
    commit();
    if (moved) track();
    else if (!town) doorSign();
    if (aimed() && now - pickedAt > 150) {                            // the keys carry the centre over the room: the dot answers as they do
      pickedAt = now;
      pointer = middle();
      schedulePick();
    }
    return true;
  }
  let pickedAt = 0;
  let restedAt = 0;                                                   // since when there has been no step, turn or jump

  // ---- what the pointer is over ----

  let targets = null;
  let targetsOf = null;
  function pickables() {
    const { scene, groups } = engine.inspect();
    if (!scene) return [];                                             // the graphics context is gone, and the room with it for now
    if (targetsOf === scene) return targets;
    const shell = scene.children.find((c) => c.children?.some((k) => k.name === 'wall') && c.children.some((k) => k.name === 'gallery'));
    const walls = shell ? shell.children.filter((k) => ['wall', 'bays', 'door', 'gallery', 'stair', 'order', 'rail'].includes(k.name)) : [];
    targets = [...Object.values(groups ?? {}), ...walls];
    targetsOf = scene;
    return targets;
  }
  const shown = (o) => {
    for (let p = o; p; p = p.parent) if (p.visible === false) return false;
    return true;
  };
  function pick(cx, cy) {
    const rect = canvas.getBoundingClientRect();
    ndc.set(((cx - rect.left) / rect.width) * 2 - 1, -((cy - rect.top) / rect.height) * 2 + 1);
    const { camera } = engine.inspect();
    ray.setFromCamera(ndc, camera);
    ray.far = 40;
    // The village's people first: they are in the way of anything behind them. From outside, the room is
    // only what the door shows.
    const met = town?.aim(ray.ray.origin, ray.ray.direction);
    if (met) return { station: 'forecourt', tag: { key: 'actor', value: met.id }, met, point: met.point, ndc: ndc.clone() };
    if (st.level === 'town' && !throughDoor(ray.ray)) return null;
    for (const h of ray.intersectObjects(pickables(), true)) {
      const mats = Array.isArray(h.object.material) ? h.object.material : [h.object.material];
      if (mats.every(ghost) || !shown(h.object)) continue;
      let tag = null;
      for (let o = h.object; o; o = o.parent) {
        if (!tag && o.userData?.hit) tag = o.userData.hit;
        if (o.name?.startsWith('station-')) return { station: o.name.slice(8), tag, point: h.point, ndc: ndc.clone() };
      }
      return null;                                                    // a wall: nothing behind it
    }
    return null;
  }
  function throughDoor({ origin: o, direction: d }) {
    if (d.z >= 0) return false;
    const s = (ROOM.door.d + MOUTH_Z - o.z) / d.z;
    return s < 0 || (Math.abs(o.x + d.x * s) < DOOR_HALF && o.y + d.y * s > 0 && o.y + d.y * s < ROOM.door.h);
  }
  function tilt(t) {
    // From the card's centre as it stands: in walk mode it grows about a point below it (stations/card.js).
    const { camera, groups } = engine.inspect();
    const c = new THREE.Vector3(0, groups?.card?.userData.centre?.() ?? 2.7, 0).project(camera);
    emit('card', { tilt: { x: clamp((t.ndc.x - c.x) / 0.2, -1, 1), y: clamp(-(t.ndc.y - c.y) / 0.3, -1, 1) } });
  }
  function leave(t) {
    if (!t) return;
    if (t.station === 'card') emit('card', { tilt: { x: 0, y: 0 } });
    const key = STATE_OF[t.station] ?? t.station;
    if (t.tag && HOVER_KEYS[t.station]?.includes(t.tag.key)) emit(key, { [t.tag.key]: t.tag.key === 'topic' ? pageTopic() : null });
  }
  function hover(t) {
    const key = t ? t.station + '|' + (t.tag ? t.tag.key + ':' + t.tag.value : '') : '';
    if (key !== hoverKey) {
      leave(hovered);
      hoverKey = key;
      if (t?.tag && HOVER_KEYS[t.station]?.includes(t.tag.key)) emit(STATE_OF[t.station] ?? t.station, { [t.tag.key]: t.tag.value });
    }
    hovered = t;
    if (t?.station === 'card') tilt(t);
    cursor(drag?.moved ? 'grabbing' : t && t.station !== 'sky' ? 'pointer' : '');
    aimAt(t);
  }
  // What the centre dot is on, for the HUD (walk.css, data-walk-aim): "<verb> <station>", the verb
  // what F or a click there would do (reach, act). Only while the mouse looks: a free cursor is its
  // own pointer. Written on change only.
  let aimKey = '';
  function aimAt(t) {
    let verb = '';
    hint = t?.station === 'forecourt' && on && aimed() && !glide ? t.met.id : '';
    town?.point(hint);
    if (hint) verb = town.verb(t.met);
    else if (t && t.station !== 'forecourt' && on && aimed() && !glide && t.station !== 'sky') {
      if (t.station !== near && reachOf(t.station) > CLICK_REACH) verb = 'go';
      else if (t.station === 'card') verb = 'flip';
      else if (t.station === 'table') verb = 'sit';
      else if (t.tag?.key === 'hover' && t.station === 'writing') verb = 'read';
      else if (t.tag?.key === 'hover' || t.tag?.key === 'step') verb = 'select';
      else verb = 'open';
    }
    const next = verb && verb + ' ' + t.station;
    if (next === aimKey) return;
    aimKey = next;
    if (next) html().setAttribute('data-walk-aim', next);
    else html().removeAttribute('data-walk-aim');
  }
  function cursor(c) {
    const next = follows() ? 'none' : c;                         // looking without the lock: the centre dot points, not the cursor
    if (canvas.style.cursor !== next) canvas.style.cursor = next;  // a style write invalidates the page's layout; only on change
  }
  function schedulePick() {
    if (pickRaf || !pointer || drag?.moved) return;
    pickRaf = requestAnimationFrame(() => {
      pickRaf = 0;
      if (on && pointer && !glide) hover(pick(pointer.x, pointer.y));
    });
  }

  // ---- stations: open, sit, act ----

  const panel = () => html().getAttribute('data-walk-panel');
  function open(id, commitHash = null) {
    if (!PANELS.has(id) || !panelOf(id)) return false;
    if (id === 'education') page.view('education');
    else if (id === 'resume') page.view('experience');
    keys.clear();
    free();
    html().setAttribute('data-walk-panel', id);
    if (commitHash) showCommit(commitHash);
    return true;
  }
  async function showCommit(hash) {
    await nextFrame();
    await nextFrame();
    const box = $('#resume');
    const el = [...document.querySelectorAll('#resume .commit')].find((c) => c.querySelector('.hash')?.textContent.includes(hash));
    if (!box || !el || panel() !== 'resume') return;
    box.scrollTop += el.getBoundingClientRect().top - box.getBoundingClientRect().top - (box.clientHeight - el.offsetHeight) / 2;
    if (el.tabIndex >= 0) el.focus({ preventScroll: true });
    else emit('resume', { commit: hash });
  }
  function sit() {
    if (seated || !panelOf('table')) return;
    const f = frame(A.table);
    const cam = STATIONS.table.cams.seat;
    const eye = new THREE.Vector3(...cam.pos).applyMatrix4(f);
    const look = new THREE.Vector3(...cam.look).applyMatrix4(f);
    const d = look.clone().sub(eye).normalize();
    const behind = new THREE.Vector3(cam.pos[0], 0, cam.pos[2] + 0.95).applyMatrix4(f);
    const [bx, bz] = snap('floor', behind.x, behind.z);
    seated = { back: { x: st.x, z: st.z, level: st.level, yaw: st.yaw, pitch: st.pitch } };
    free();
    const stand = { x: bx, z: bz, level: 'floor' };
    const pts = route(stand);
    pts.push(eye);
    glideAlong(pts, { x: eye.x, z: eye.z, level: 'floor', yaw: Math.atan2(-d.x, -d.z), pitch: Math.asin(d.y), fov: cam.fov ?? 55, eye: eye.y }, SEAT_MS);
    seated.stand = stand;
    html().setAttribute('data-walk-panel', 'table');
  }
  function stand() {
    if (!seated) return;
    const { stand: s, back } = seated;
    seated = null;
    st.eye = EYE;
    const from = new THREE.Vector3(st.x, glide?.eyeY ?? view.pos.y, st.z);
    glide = null;
    glideAlong([from, new THREE.Vector3(s.x, EYE, s.z)], { x: s.x, z: s.z, level: 'floor', yaw: back.yaw, pitch: Math.min(back.pitch, 0), fov: FOV }, SEAT_MS);
  }
  // Asked outdoors: the post its figure or thing offers, open as the room's own broadside opens one. The mouse is
  // let go for as long as it is open; shut, the visitor stands where they stood and the mouse looks again.
  async function ask(id) {
    const slug = town?.press(id);
    if (!slug) return;
    keys.clear();
    free();
    await page.post(slug);
    await nextFrame();
    await nextFrame();
    settle();
    const root = $(OPEN_MODAL)?.closest('.article-modal-backdrop')?.parentElement;
    if (!root) return;
    const shut = new MutationObserver(() => {
      if ($(OPEN_MODAL)) return;
      shut.disconnect();
      if (!on) return;
      settle();
      pointer = middle();
      schedulePick();
    });
    shut.observe(root, { childList: true });
  }
  function act(id, tag) {
    switch (id) {
      case 'forecourt':
        if (tag) ask(tag.value);
        else if (town?.following()) ask('companion');                 // nobody under the dot: the companion at heel is told to stay
        return;
      case 'card': page.flip(); return;
      case 'table': sit(); return;
      case 'sky': return;
      case 'engine': if (tag?.key === 'step') page.step(tag.value); else open('engine'); return;
      case 'projects': if (tag?.key === 'hover') page.project(tag.value); else open('projects'); return;
      case 'writing':
        if (tag?.key === 'hover') page.post(tag.value);
        else {
          if (tag?.key === 'topic') page.topic(tag.value);
          open('writing');
        }
        return;
      case 'resume': {
        const u = unwrap(bearingOf(st.x, st.z));
        open('resume', tag?.key === 'commit' ? tag.value : st.level === 'path' ? landingHash(clamp(Math.round((u - 225) / 45), 0, 6)) : null);
        return;
      }
      default: open(id);
    }
  }
  function close() {
    if (seated) stand();
    html().removeAttribute('data-walk-panel');
  }

  // ---- the mouse ----

  // Captured, the mouse turns the view; the page needs it free while a panel, the table's match or
  // a dialog is open (herdr-world's busy()).
  const captured = () => document.pointerLockElement === canvas;
  const busy = () => !!(panel() || seated || $(OPEN_MODAL) || html().getAttribute('data-match') === 'open');
  // The mouse looks whether or not the browser has given the lock (a #walk load, a panel closed by a
  // key, a window come back to: none is a gesture a lock can be taken on). Not captured, its travel
  // over the room turns the view all the same, the cursor hidden and the centre dot pointing; the
  // next click or step takes the lock. Only an Escape hands the cursor back.
  const follows = () => on && !captured() && !handed && !busy();
  const aimed = () => captured() || follows();
  const middle = () => {
    const r = canvas.getBoundingClientRect();
    return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
  };
  function settle() {
    look = aimed() ? 'mouse' : 'free';
    if (on) html().setAttribute('data-walk-look', look);
    aimAt(hovered);
    if (!captured()) cursor(hovered && hovered.station !== 'sky' ? 'pointer' : '');
  }
  // Only from a gesture (a #walk load is none: the browser would refuse), and not while busy.
  function grab() {
    if (!on || busy() || captured() || !canvas.requestPointerLock) return;
    if (navigator.userActivation && !navigator.userActivation.isActive) return;
    const refused = () => settle();                                    // refused: the mouse looks without the lock
    try {
      canvas.requestPointerLock()?.catch?.(refused);
    } catch {
      refused();
    }
  }
  function free() {
    if (!captured()) return;
    freeing = true;
    document.exitPointerLock();
  }
  // A click on the room or a step: the mouse looks again, captured if the browser allows.
  function retake() {
    handed = false;
    grab();
    settle();
  }
  function hand() {
    handed = true;
    lastAt = null;
    pointer = null;
    hover(null);
    settle();
  }
  function onLock() {
    if (captured()) {
      if (!on || busy()) {                                            // asked for before a panel opened
        free();
        return;
      }
      drag = null;
      handed = false;
      settle();
      pointer = middle();
      schedulePick();
      return;
    }
    if (!freeing) {
      letGo = performance.now();
      if (document.hasFocus()) handed = true;                         // Escape, taken by the browser; a lock lost with the window's focus is not a request
    }
    freeing = false;
    if (!on) return;
    lastAt = null;
    pointer = null;
    hover(null);
    settle();
  }
  function onLockError() {
    if (on) settle();
  }
  // Escape while captured, or the one the browser just let the mouse go on, frees the cursor and is
  // not "read as page" (WalkHud skips an Escape already handled).
  function onEscape(e) {
    if (e.key !== 'Escape' || !on) return;
    if (captured()) {
      e.preventDefault();
      handed = true;
      free();
    } else if (performance.now() - letGo <= FREED) e.preventDefault();
    else if (follows()) {
      e.preventDefault();
      hand();
    }
  }

  // ---- input ----

  const editable = (el) => !!el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName));
  const MOVE = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight']);
  const LOOKS = new Set(['KeyQ', 'KeyE']);
  const SHIFT = new Set(['ShiftLeft', 'ShiftRight']);
  // A click at what is under the cursor (or the centre, captured): act on it if near, else go to it.
  function reach(t) {
    if (t.station === 'forecourt') act('forecourt', t.tag);
    else if (t.station !== near && reachOf(t.station) > CLICK_REACH) goTo(t.station);
    else act(t.station, t.tag);
  }
  function onKeyDown(e) {
    // A Mac sends no release for a letter let go while Command is down: the walk would go on by itself. Whoever still holds one goes on with its next repeat.
    if (on && e.key === 'Meta') {
      for (const k of [...keys]) if (!SHIFT.has(k)) keys.delete(k);
      respin(e.timeStamp);
    }
    if (!on || e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || editable(e.target)) return;
    if (panel() || $(OPEN_MODAL)) return;
    if (SHIFT.has(e.code)) keys.add(e.code);
    else if (MOVE.has(e.code) || LOOKS.has(e.code)) {
      e.preventDefault();
      if (!seated) halt();
      if (!last && MOVE.has(e.code)) last = e.timeStamp;              // the stride starts at the press, not the next frame
      keys.add(e.code);
      if (LOOKS.has(e.code)) respin(e.timeStamp);
      if (!e.repeat) retake();
      engine.wake();
    } else if (e.code === 'Space') {
      // Space jumps while the mouse looks. With the cursor handed back it is the page's key (a
      // focused control's), and so is its release.
      if (!aimed()) return;
      e.preventDefault();
      jumped = true;
      if (e.repeat || seated || glide) return;
      leap();
      if (!last) last = e.timeStamp;
      engine.wake();
    } else if (e.code === 'KeyF' && !e.repeat) {
      e.preventDefault();
      const t = aimed() && !glide ? pick(middle().x, middle().y) : null;
      if (t) reach(t);                                                // the mouse looking: what the centre is on, as a click there
      else if (near === 'forecourt') act('forecourt', null);
      else if (pinned || near === 'card' || near === 'sky' || reachOf(near) <= CLICK_REACH) act(near, null);  // arrived, in reach, or the card (in sight from the whole floor)
      else goTo(near);
    }
  }
  let jumped = false;                                                 // a Space taken as a jump: its release is taken too
  function onKeyUp(e) {
    if (e.code === 'Space' && jumped) {
      jumped = false;
      e.preventDefault();
    }
    keys.delete(e.code);
    if (LOOKS.has(e.code)) respin(e.timeStamp);
  }
  const drop = () => {
    keys.clear();
    respin(performance.now());
    lastAt = null;
    free();
  };
  function onDown(e) {
    if (!on || e.button !== 0 || !e.isPrimary) return;
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, moved: false };
    if (!captured()) lastAt = { x: e.clientX, y: e.clientY };
    try {
      if (!captured()) canvas.setPointerCapture?.(e.pointerId);
    } catch {
      // A lock being taken or let go refuses a capture; the drag works without it.
    }
  }
  function onMove(e) {
    if (!on) return;
    if (aimed()) {                                                    // every movement looks; a glide steers the view itself
      let dx = e.movementX;
      let dy = e.movementY;
      if (!captured()) {                                              // not captured: the cursor's own travel
        dx = lastAt ? e.clientX - lastAt.x : 0;
        dy = lastAt ? e.clientY - lastAt.y : 0;
        lastAt = { x: e.clientX, y: e.clientY };
        if (drag && e.pointerId === drag.id) drag.far = (drag.far ?? 0) + Math.abs(dx) + Math.abs(dy);  // a held button that travels is a look, not a click
      }
      if (glide) return;
      st.yaw -= dx * LOOK;
      st.pitch = clamp(st.pitch - dy * LOOK, -PITCH_MAX, PITCH_MAX);
      if (st.pitch > 0.9) pinned = false;                             // looking up at the oculus
      commit();
      track();
      pointer = middle();
      schedulePick();
      return;
    }
    pointer = { x: e.clientX, y: e.clientY };
    if (drag && e.pointerId === drag.id) {
      if (!drag.moved && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) > DRAG_PX) {
        drag.moved = true;
        if (!seated) halt();
        hover(null);
        cursor('grabbing');
      }
      if (drag.moved) {
        st.yaw -= (e.clientX - drag.x) * LOOK;
        st.pitch = clamp(st.pitch - (e.clientY - drag.y) * LOOK, -PITCH_MAX, PITCH_MAX);
        if (st.pitch > 0.9) pinned = false;                           // looking up at the oculus
        if (!glide) commit();
        track();
      }
      drag.x = e.clientX;
      drag.y = e.clientY;
      return;
    }
    schedulePick();
  }
  function onUp(e) {
    if (!drag || e.pointerId !== drag.id) return;
    const was = drag;
    drag = null;
    if (was.moved) {
      cursor('');
      schedulePick();
      return;
    }
    if (was.far > DRAG_PX) {
      retake();
      return;
    }
    if (panel()) close();
    else if (!glide) {
      const spot = aimed() ? middle() : { x: e.clientX, y: e.clientY };
      const t = pick(spot.x, spot.y);
      if (t) reach(t);
    }
    retake();                                                         // a click on the room captures the mouse, unless it opened a panel
  }
  function onCancel() {
    drag = null;
  }
  function onLeave() {
    if (captured()) return;
    lastAt = null;
    pointer = null;
    if (!drag) hover(null);
  }
  function onNav(e) {
    if (!on) return;
    const a = e.target.closest?.('.nav a');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button > 0) return;
    const href = a.getAttribute('href') ?? '';
    const id = SECTION_STATION[href === '/' ? 'home' : href.startsWith('/#') ? href.slice(2) : ''];
    if (!id) return;
    e.preventDefault();
    e.stopPropagation();
    if (panel()) close();
    if (seated) return;                                               // standing up first
    goTo(id);
  }
  function onPop() {
    if (ignorePop) {
      ignorePop = false;
      unmanual();
      return;
    }
    if (!on && window.location.hash !== '#walk') asked = null;
    if (on && window.location.hash !== '#walk') {
      exit({ fromPop: true });
      unmanual();
    }
  }
  // Back on the page's entry: give it its own scroll restoration again, after this traversal's
  // (the browser restores scroll after popstate, by the mode the entry has then).
  function unmanual() {
    const mode = restoreScroll;
    restoreScroll = null;
    if (mode) setTimeout(() => { if (!on) history.scrollRestoration = mode; }, 0);
  }
  // The panel can go without the controller (the HUD closes the table's when the match is done). A
  // panel or the docked match opened by anyone lets the mouse go.
  const watch = new MutationObserver(() => {
    if (on && seated && !panel()) stand();
    if (on && busy()) free();
    if (on) settle();                                                 // a panel shut: the mouse looks again
  });
  watch.observe(html(), { attributes: true, attributeFilter: ['data-walk-panel', 'data-match'] });
  window.addEventListener('popstate', onPop);

  // The card casts the room's shadows (two spots by night, the sun by day), and the engine draws
  // shadow maps on build and on change only. A card turning to the eye is such a change: while it
  // turns, and while it eases home after a walk, the maps are drawn again with each frame, the last
  // of them with the card at rest. A register switched in mid-walk holds maps from before the walk,
  // so its first frame draws them too. Nothing is drawn again once the card stands still.
  const reshadow = () => {
    const { renderer } = engine.inspect();
    if (renderer) renderer.shadowMap.needsUpdate = true;
  };
  const offShadow = engine.drive(() => {
    if (engine.inspect().groups?.card?.userData.turning?.()) reshadow();
    return false;
  });
  // The engine holds the old picture for a visitor outdoors until the coming register has its town. If that one could not be built there is nothing
  // left to stand on: they are back in the room, before the shut door, which says so.
  function homeAgain() {
    glide = null;
    keys.clear();
    mo.speed = 0;
    lift = 0;
    grounded();
    Object.assign(st, { x: 0, z: SIGN.z + 0.5, level: 'floor', stair: false, yaw: Math.PI, pitch: 0 });
    commit();
  }
  const offMode = engine.on('mode', () => {
    if (!on) return;
    if (!engine.inspect().annex) {                                     // the room came up at once, its town still to be built: the door is shut until it stands
      if (st.level === 'town') homeAgain();
      if (town) {
        town.stop();
        town = null;
        shutDoor();
      }
      openTown();
      doorSign();
    }
    reshadow();
    engine.wake();
  });

  function listen(add) {
    const m = add ? 'addEventListener' : 'removeEventListener';
    window[m]('keydown', onKeyDown);
    window[m]('keyup', onKeyUp);
    window[m]('blur', drop);
    window[m]('click', onNav, true);
    window[m]('keydown', onEscape, true);
    document[m]('pointerlockchange', onLock);
    document[m]('pointerlockerror', onLockError);
    canvas[m]('pointerdown', onDown);
    canvas[m]('pointermove', onMove);
    canvas[m]('pointerup', onUp);
    canvas[m]('pointercancel', onCancel);
    canvas[m]('pointerleave', onLeave);
  }

  // ---- in and out ----

  function enter({ push = true, back = false } = {}) {
    if (on) return;
    if (!planned) {
      const first = !asked;
      asked = { push, back };
      if (first) ready().then(() => {
        const opts = asked;
        asked = null;
        if (opts) enter(opts);
      }, (e) => {
        asked = null;
        console.warn('world: walk mode did not start', e);
      });
      return;
    }
    const id = stationInView();
    const s = standAt(id);
    Object.assign(st, s, { stair: false, eye: EYE, fov: FOV });
    lift = 0;
    mo.speed = 0;
    mo.widen = 0;
    glide = null;
    seated = null;
    on = true;
    near = id;
    pinned = true;
    html().setAttribute('data-walk-station', id);
    html().setAttribute('data-walk', 'on');
    exitBack = push || back;
    if (push && window.location.hash !== '#walk') {
      // Scroll restoration is kept per history entry. Set to manual on the page's entry before the
      // push (which copies it to #walk's), so going back to it leaves the page where the HUD puts
      // it, the section of the station the visitor leaves from, instead of the scroll at entry.
      restoreScroll ??= history.scrollRestoration;
      history.scrollRestoration = 'manual';
      history.pushState(history.state, '', window.location.pathname + window.location.search + '#walk');
    }
    openTown();
    aim();
    engine.setView(view, ENTER_MS);                                    // eased in: a setView without ms first would cut to it
    eyeTo();
    listen(true);
    offDrive = engine.drive(tick);
    handed = false;
    lastAt = null;
    settle();
    grab();                                                           // entered by the page's control: a gesture
  }
  function exit({ fromPop = false, quiet = false } = {}) {
    asked = null;                                                     // left before it had begun
    if (!on) return;
    on = false;
    glide = null;
    seated = null;
    drag = null;
    keys.clear();
    mo.speed = 0;
    mo.widen = 0;
    grounded();
    free();
    freeing = false;
    handed = false;
    lastAt = null;
    spin.way = 0;
    spin.owed = false;
    leave(hovered);
    hovered = null;
    hoverKey = '';
    if (pickRaf) cancelAnimationFrame(pickRaf);
    pickRaf = 0;
    listen(false);
    offDrive?.();
    offDrive = null;
    town?.stop();
    engine.annex(null);                                               // registers built for the page go without the village
    canvas.style.cursor = '';
    aimKey = '';
    place = '';
    for (const a of ['data-walk-panel', 'data-walk', 'data-walk-station', 'data-walk-place', 'data-walk-door', 'data-walk-look', 'data-walk-aim']) html().removeAttribute(a);
    engine.setView(null, quiet || st.level === 'town' ? 0 : EXIT_MS);  // from outdoors a cut: the way back runs through the wall
    emit('card', { eye: null });                                       // the card back to its document pose
    if (fromPop || quiet || window.location.hash !== '#walk') return;
    if (exitBack) {
      ignorePop = true;
      history.back();
    } else history.replaceState(history.state, '', window.location.pathname + window.location.search);
  }

  return {
    request(action) {
      if (action === 'enter') enter();
      else if (action === 'exit') exit();
      else if (action === 'close') close();
    },
    enter,
    prepare,
    exit,
    goTo,
    state: () => ({ on, ...st, hop, eyeY: view.pos.y, fovSeen: view.fov, near, panel: panel(), seated: !!seated, gliding: !!glide, glideMs: glide?.dur ?? null, speed: mo.speed, look, captured: captured(), follows: follows(), hover: hovered?.station ?? null, moving: [...keys].some((k) => !SHIFT.has(k)) || mo.speed > 0, plan: plan && { tris: plan.tris, ms: Math.round(plan.ms), nodes: plan.nodes.length } }),
    debug: () => plan && {
      N, CELL, HALF, CLEAR, STAIR_CLEAR, WALK, JOG, RUN, JUMP, GRAVITY, FALL, STAIR: { ...STAIR }, APRON, floor: plan.floor, path: plan.path, nodes: plan.nodes, lane: { ...LANE, ...plan.lane }, scene: engine.inspect().scene,
      room: (level, x, z) => room(gridOf(level), x, z),
      span: laneAt,
      // The collision probe: from `from` (x, z, level, stair) facing `yaw`, `frames` frames of `dt` s
      // with the keys `held` (or what `held` says are, frame by frame), come up at `speed`; the feet after every sub-step,
      // and after each frame the speed, the feet, the eye's height and how far the lens is open.
      // The walker is left at rest where it ends. jumps: the frames before which Space is pressed.
      run({ from, yaw, held: codes, dt, frames, speed = 0, jumps = [] }) {
        if (from) Object.assign(st, from);
        if (from) lift = 0;
        if (jumps.length) grounded();
        if (yaw !== undefined) st.yaw = yaw;
        glide = null;
        keys.clear();
        const press = (list) => { for (const c of list) keys.add(c); };
        press(Array.isArray(codes) ? codes : codes(0));
        mo.speed = 0;
        walkFor(0);                                                   // already going that way
        mo.speed = speed;
        mo.hold = 1;
        probe = [[st.x, st.z, st.level, st.stair]];
        const speeds = [];
        const ends = [];
        const eyes = [];
        const lens = [];
        for (let k = 0; k < frames; k += 1) {
          if (!Array.isArray(codes)) {
            keys.clear();
            press(codes(k));
          }
          if (jumps.includes(k)) leap();
          walkFor(dt);
          if (jumps.length) fly(dt);
          aim();
          speeds.push(mo.speed);
          ends.push([st.x, st.z]);
          eyes.push(view.pos.y);
          lens.push(mo.widen);
        }
        const steps = probe;
        probe = null;
        keys.clear();
        mo.speed = 0;
        mo.widen = 0;
        if (jumps.length) grounded();
        commit();
        return { steps, speeds, ends, eyes, lens };
      },
    },
    dispose() {
      exit({ quiet: true });
      watch.disconnect();
      offShadow();
      offMode();
      window.removeEventListener('popstate', onPop);
    },
  };
}
