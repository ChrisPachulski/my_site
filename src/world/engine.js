// The room's runtime: one WebGL renderer behind the page, the scene built for a mode, and a frame
// drawn only when something asks for one (scroll, pointer, resize, a mode change), apart from the
// halo breath, which runs at a low frame rate while the tab is visible, the canvas on screen and somebody there (SLEEP_S).
//
//   createEngine(host, { mode, hour })  appends its canvases to host; resolves after the first frame
//   engine.setMode(mode, follow)        crossfades to the other register; follow (an Animation: the page's own
//                                       colour transition) gives the clock, duration and easing, else FADE_EASE over
//                                       FADE_MS from the call
//   engine.prepare()                    the visitor is reaching for the register switch: the other register is built
//                                       now, between the page's frames, and kept until HOLD_MS after the last call
//   engine.ready(mode)                  true when mode's register is built and warmed, so swap() can show it at once
//   engine.swap(mode)                   shows a ready register in this task, drawn, with no crossfade: the page's own
//                                       wipe (src/lib/modeWipe.js) carries the room with it; false, and nothing
//                                       changed, when it is not ready
//   engine.setRail(t)                   the document camera: t from 0 (SECTIONS[0]) to SECTIONS.length - 1
//   engine.setSection(id, progress)     the same by section id: progress 0 to 1 toward the next section
//   engine.setPose(name)                a fixed world pose ('establishing') in place of the rail
//   engine.setState(station, state)     one station's page state, as the bridge (bridge.js) emits it
//   engine.setSnapshot(all)             every station's state at once (bridge.js snapshot())
//   engine.setInput(pointer)            the pointer in -1..1 on both axes (unused since walk mode reads its own)
//   engine.setView(view, ms)            walk mode's camera { pos, quat, fov, lamp, out } over the rail, eased in over ms; null
//                                       eases back to the rail over ms
//   engine.annex(make, { ahead })       what stands outside the door (src/world/village/, walk mode's alone): make(ctx)
//                                       builds it for a register, now for those in memory and with every one built after;
//                                       null: registers built from here on go without. ahead: for the register on
//                                       screen alone, at the page's idle times. See furnish()
//   engine.hurry()                      what is being built ahead is wanted now
//   engine.drive(fn)                    fn(now) runs before each frame is placed; while any returns true, frames
//                                       keep coming; returns an off()
//   engine.wake()                       asks for one frame
//   engine.asleep(), slept()            whether nobody has touched the page for SLEEP_S, and the milliseconds slept so far: what moves by itself
//                                       stops meanwhile and leaves them out of its clock
//   engine.resize()                     re-reads the host's size (a ResizeObserver also calls it)
//   engine.hold(ratio)                  draws at this many device pixels to a CSS pixel, however slow or quick the frames (steady.js), for pictures and
//                                       timings that are compared: the screen's own (2 at most), or a step under it; null lets it follow the frames again
//   engine.ratio()                      device pixels to a CSS pixel, as last drawn
//   engine.on(event, fn)                'frame' (stats), 'mode' (mode), 'error' (Error); returns an off()
//   engine.stats()                      draw calls and triangles of the last scene pass, frames drawn
//   engine.dispose()                    frees every GPU resource and removes the canvases
//
// Station input (SPEC.md, "The bridge"). The engine calls each station's group.userData.update(state)
// with one argument, that station's own bridge state (education takes resume's; table and sky take
// none; the table takes GhostMatch's table state, SPEC Phase 4): on every change, and with the whole current snapshot right after a register is built or
// switched in (mode switch, context restore). The same state twice must not restart a move.
// ctx.state at build is the whole snapshot, keyed by station.
//
// ctx.tween(ms, step) -> cancel. step(k) runs once per animation frame, before the frame is drawn,
// with k rising from 0 to 1 eased (ease-out cubic, 1 - (1 - t)^3); the last call is step(1) unless
// cancel() came first (then no further call, the value stays where it was). Frames are requested only
// while a tween runs. While a register is being built or its snapshot applied, and for ms <= 0, a
// tween lands at once: step(1) synchronously and a no-op cancel. Stations use 180 to 320 ms (SPEC).
import { MeshDepthMaterial } from 'three';
import * as rig from './rig.js';
import { THREE } from './rig.js';
import { palette } from './palette.js';
import { buildShell, anchors, frame, ROOM, SLOTS, galleryY, galleryInner } from './shell.js';
import { DOME } from './pantheon.js';
import { buildLights, makeEnvironment } from './lights.js';
import { createGlow } from './glow.js';
import { setHour, sunDir, DEFAULT_HOUR } from './sky.js';
import { register, soften } from './shade.js';
import { STATIONS, STATION_IDS } from './stations/index.js';
import { content } from './content.js';
import { pacing } from './pace.js';
import { OPEN_MODAL } from '../lib/openModal.js';
import { createSteady, createEasel, clock, dotsTo } from './steady.js';

// What walk mode (walk.js, its own chunk) reads of the room, re-exported so it shares this chunk's modules.
// So does the floor's (paving.js, mirror.js).
export { THREE, STATIONS, content, anchors, frame, ROOM, SLOTS, galleryY, galleryInner, rig, DOME };

// The page's sections in scroll order and the station whose doc camera is each one's pose.
export const SECTIONS = [
  { id: 'home', station: 'card' },
  { id: 'about', station: 'about' },
  { id: 'skills', station: 'skills' },
  { id: 'feature', station: 'engine' },
  { id: 'portfolio', station: 'projects' },
  { id: 'resume', station: 'resume' },
  { id: 'writing', station: 'writing' },
  { id: 'contact', station: 'contact' },
];

// World poses that are not a station's: the room from the door (the stills).
const POSES = {
  establishing: { pos: [0, 1.6, 12.0], look: [0, 7.0, 0], fov: 64 },
};

const BOARD_ASPECT = 16 / 9;                   // the boards' frame: the horizontal field kept at other aspects
const FADE_MS = 520;                           // the page's mode transition (App.jsx TRANSITION_MS), when none is given to follow
const FADE_EASE = 'cubic-bezier(0.16, 1, 0.3, 1)';  // and its easing (styles.css, mode transition choreography)
const BREATH = { period: 7000, fps: 10, depth: 0.12 };  // the halos' slow colour breath (storyboard SPEC: 7 s)
const HANDS_OFF_MS = 1200;                       // no hand on the page for this long, and the card may be held up for the town (furnish())
const REST_MS = 2000;                            // and this long, for each of the draws that hold it a quarter to half a second
const SLEEP_S = 60;                              // this long with no hand on the mouse or the keys, and what moves by itself stands still until the next touch; 0: it never does
const TOUCHES = ['pointermove', 'pointerdown', 'keydown', 'wheel', 'touchstart', 'scroll', 'focus'];
const MAX_PIXEL_RATIO = 2;
// The register not on screen: built ahead while the visitor reaches for the switch (prepare), and
// kept until HOLD_MS after they last did, so a switch finds it ready and a second one finds the
// first's room still there. Ten seconds covers a visitor who reads the switch, moves off it and
// comes back, or switches and switches back to compare; past that a switch is unlikely and the
// room (some hundreds of megabytes) goes. A build beside the page runs in slices (pace.js).
const HOLD_MS = 10000;
const LOST_MS = 1000;                            // a graphics context that is gone is heard of within this
// The light pool: three shades every fragment of every lit material with every light in the scene,
// and on this machine a frame at 36 lights costs four times one at 16. The stations' own lights
// (the hero lights of lights.js, none of them shadow casters) are therefore kept as data, and a
// fixed set of SPOT_SLOTS spots and POINT_SLOTS points carries, at each camera pose, the ones
// that reach the frame most. The count never changes, so no shader is ever rebuilt for it.
const NEAR = 0.05;                                                   // the camera's near plane, and outdoors, where a hundred metres of
const NEAR_OUT = 0.12;                                               // town share the depth buffer with an inlay 12 mm proud of its paving
const DOOR_FADE_S = 0.6;                                             // the door's still giving way to the town, seconds
const DOOR_WAIT_MS = 1500;                                           // a register built for a switch waits this long for its still
const SPOT_SLOTS = 8;
const POINT_SLOTS = 6;
// Gives the page its turn, while there is nothing of the room to draw yet. A timer lets everything else go first, a frame too, but five in a row are held
// back four milliseconds each, and a start in slices has some hundreds of them; scheduler.yield() is not held back, but goes before a frame that is due:
// with it the town came in at half the frames a second, so what is built while somebody looks on keeps to the timer.
const later = () => new Promise((go) => setTimeout(go, 0));
export const turn = () => (window.scheduler?.yield ? window.scheduler.yield() : later());
const easeOut = (t) => 1 - (1 - t) ** 3;                           // ctx.tween's curve
const VIEW_MS = 600;                                                 // the resume section's camera between its two views, and to and from the table
// The rail in time (SPEC Phase 7): the camera follows the scroll through a critically damped
// follow, so a wheel notch, a flick and a dragged scrollbar all read as one move, and stops
// drawing once it has settled. A jump (a nav link, a hash, the page moved further than JUMP_GAP
// sections at once) is one move from wherever the camera is, over JUMP_MS for its length.
const FOLLOW_S = 0.18;                                               // the follow's smoothing time, seconds (SmoothDamp)
const FOLLOW_MAX = 2.2;                                              // and its top speed, sections per second: a page raced further ahead is a jump
const CAM_MAX = { mps: 60, dps: 600 };                               // the camera's top speed on a move, metres and degrees a second (a long move follows slower)
const SETTLED = 2e-4;                                                // a rail this close to its target, and this slow, has arrived
const JUMP_GAP = 1.2;                                                // sections: a move this long in one step goes straight there
const JUMP_MS = { base: 620, perM: 60, perDeg: 2.2, min: 900, max: 1700 };
const LIGHT_FADE_MS = 200;                                           // a pool light going out, or coming in, in a slot (one after the other)
const MOVES = {                                                     // per move (from section index i to i + 1): options over OPEN
  1: { dir: -1 },                                                    // about (W) to skills (E): by the north, not past the door, the stair and the table
  2: { rIn: 3.4, back: 0, lift: 0.4, widen: 16 },                    // skills to feature: both cameras stand back already; a pan, the lens opened
  6: { dir: -1, rIn: 4.6, rOut: 6.5, lift: 1, widen: 14 },           // writing (NW) to contact (SE): by the north and east, nearer the axis
};
const EDU_MOVE = null;                                               // the resume section to the education bay
const TABLE_MOVE = null;                                             // the section in view to the table

// Unity's SmoothDamp: a critically damped spring toward target, stable for any frame time.
function damp(cur, target, vel, time, dt, max = Infinity) {
  const omega = 2 / time;
  const x = omega * dt;
  const e = 1 / (1 + x + 0.48 * x * x + 0.235 * x * x * x);
  const reach = max * time;
  const change = Math.max(-reach, Math.min(reach, cur - target));
  const temp = (vel + omega * change) * dt;
  let v = (vel - omega * temp) * e;
  let out = cur - change + (change + temp) * e;
  if ((target - cur > 0) === (out > target)) {                       // never past the target
    out = target;
    v = 0;
  }
  return [out, v];
}
// The bridge's station keys, where a station takes another's state (the rest take their own id).
const STATE_OF = { education: 'resume' };
const BRIDGED = new Set(['card', 'about', 'skills', 'engine', 'projects', 'resume', 'writing', 'contact', 'table']);
const keyOf = (id) => STATE_OF[id] ?? (BRIDGED.has(id) ? id : null);

// The site's faces as the stations draw them on canvas. A face that has not loaded falls back
// silently in canvas text, so each is loaded before a room is built.
const FACES = [
  '400 32px "Inter Tight"', '500 32px "Inter Tight"', '600 32px "Inter Tight"',
  '400 32px "Instrument Serif"', 'italic 400 32px "Instrument Serif"',
  '400 32px "JetBrains Mono"', '500 32px "JetBrains Mono"', '600 32px "JetBrains Mono"',
  '600 32px Orbitron',
];

async function loadFaces() {
  await Promise.all(FACES.map((f) => document.fonts.load(f).catch(() => [])));
}

// The floor's stone and what it shows of the room (paving.js, mirror.js): a chunk of its own, there before the first room is built.
let ground = null;
async function loadGround() {
  ground ??= await import('./paving.js');
}

const smooth = (x) => x * x * (3 - 2 * x);
const smoother = (x) => x * x * x * (x * (6 * x - 15) + 10);
const lerp = (a, b, t) => a + (b - a) * t;

// A pose as the camera takes it: position, orientation and the vertical field of view at 16:9.
function toPose({ pos, look, fov }, m = new THREE.Matrix4()) {
  const p = new THREE.Vector3(...pos).applyMatrix4(m);
  const l = new THREE.Vector3(...look).applyMatrix4(m);
  const q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(p, l, new THREE.Vector3(0, 1, 0)));
  return { pos: p, quat: q, fov: fov ?? 50, target: l };
}
const newPose = () => ({ pos: new THREE.Vector3(), quat: new THREE.Quaternion(), fov: 50, target: new THREE.Vector3(), w: 0, sx: 0, sy: 0 });
function copyPose(from, out = newPose()) {
  out.pos.copy(from.pos);
  out.quat.copy(from.quat);
  out.fov = from.fov;
  if (from.target) out.target.copy(from.target);
  else out.target.set(0, 0, -5).applyQuaternion(from.quat).add(from.pos);
  out.w = from.w ?? 0;
  out.sx = from.sx ?? 0;
  out.sy = from.sy ?? 0;
  return out;
}

// The rail's moves (SPEC Phase 7). Between two poses the camera draws back from the one it leaves
// into the open room, swings round the room's axis there and goes in to the other, its aim moving
// from the first one's subject to the second's: every frame between is a picture of the room. The
// path is a spline through four points in cylindrical coordinates (bearing, radius and height about
// the axis): the two ends and each end pulled back OPEN.back metres from its subject, kept inside
// the open ring (rIn to rOut) and lifted. A move's own options (MOVES) override OPEN's, and dir
// forces the way round (+1 clockwise seen from above, -1 the other).
const OPEN = { rIn: 5.5, rOut: 8.5, back: 4, lift: 0.8, yLo: 1.45, yHi: 3.4, knot: 0.3, widen: 8 };
const TURN_WIDE = (150 * Math.PI) / 180;
const TURN = (u, k) => smooth(Math.min(1, Math.max(0, (u - k / 2) / (1 - k))));  // the aim's share of the way, flat over each end's first half-knot
const wrap = (d) => d - 2 * Math.PI * Math.round(d / (2 * Math.PI));
const T = { f: new THREE.Vector3(), aim: new THREE.Vector3(), m: new THREE.Matrix4(), up: new THREE.Vector3(0, 1, 0), p: new THREE.Vector3() };
function pulled(pose, o, key) {
  const f = T.f.set(0, 0, -1).applyQuaternion(pose.quat);
  f.y = 0;
  if (f.lengthSq() < 1e-6) f.set(0, 0, -1);
  f.normalize();
  const x = pose.pos.x - f.x * o.back;
  const z = pose.pos.z - f.z * o.back;
  const r = Math.hypot(x, z);
  const y = Math.min(o.yHi, Math.max(o.yLo, pose.pos.y + o.lift));
  const inside = o.lock?.[key] ?? r < o.rIn;                         // a jump's moving end keeps the choice it started with
  if (o.lock) o.lock[key] = inside;
  if (inside) return { a: Math.atan2(pose.pos.x, pose.pos.z), r: o.rIn, y };  // drawn back past the open ring: out on its own bearing
  return { a: Math.atan2(x, z), r: Math.min(o.rOut, Math.max(o.rIn, r)), y };
}
// A cubic through four values at knots 0, k, 1 - k, 1 (Catmull-Rom tangents), at u.
function spline(p0, p1, p2, p3, k, u) {
  const t = [0, k, 1 - k, 1];
  const p = [p0, p1, p2, p3];
  const m = [(p1 - p0) / k, (p2 - p0) / (1 - k), (p3 - p1) / (1 - k), (p3 - p2) / k];
  const i = u < k ? 0 : u < 1 - k ? 1 : 2;
  const h = t[i + 1] - t[i];
  const s = (u - t[i]) / h;
  const s2 = s * s;
  const s3 = s2 * s;
  return (2 * s3 - 3 * s2 + 1) * p[i] + (s3 - 2 * s2 + s) * h * m[i] + (-2 * s3 + 3 * s2) * p[i + 1] + (s3 - s2) * h * m[i + 1];
}
// Headings and pitches of a line of sight (headings in the same sense as the bearing in plan()).
const heading = (from, to) => Math.atan2(to.x - from.x, to.z - from.z);
const pitch = (from, to) => Math.atan2(to.y - from.y, Math.hypot(to.x - from.x, to.z - from.z));
const P = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
// An angle as near as a whole turn allows to the one lock last held for key. A jump whose end
// moves with the page passes a lock from frame to frame, so its way round and its way of turning
// never flip; without a lock the angle is as given.
function near(lock, key, v) {
  if (!lock) return v;
  const r = lock[key] == null ? v : lock[key] + wrap(v - lock[key]);
  lock[key] = r;
  return r;
}
// A move's path: its four points, and the way round (forced by dir, else the shorter).
function plan(a, b, o) {
  const A = pulled(a, o, 'inA');
  const B = pulled(b, o, 'inB');
  const a0 = Math.atan2(a.pos.x, a.pos.z);
  const a1 = a0 + near(o.lock, 'a1', wrap(A.a - a0));
  let d = wrap(B.a - a1);
  if (o.dir > 0 && d < 0) d += 2 * Math.PI;
  if (o.dir < 0 && d > 0) d -= 2 * Math.PI;
  const a2 = a1 + near(o.lock, 'd', d);
  const a3 = a2 + near(o.lock, 'a3', wrap(Math.atan2(b.pos.x, b.pos.z) - a2));
  const r = [Math.hypot(a.pos.x, a.pos.z), A.r, B.r, Math.hypot(b.pos.x, b.pos.z)];
  const y = [a.pos.y, A.y, B.y, b.pos.y];
  const k = o.knot;
  return (u, v) => {
    const ang = spline(a0, a1, a2, a3, k, u);
    const rr = spline(r[0], r[1], r[2], r[3], k, u);
    return v.set(Math.sin(ang) * rr, spline(y[0], y[1], y[2], y[3], k, u), Math.cos(ang) * rr);
  };
}
function travel(a, b, u, opts, out) {
  if (u <= 0) return copyPose(a, out);
  if (u >= 1) return copyPose(b, out);
  const o = opts ? { ...OPEN, ...opts } : OPEN;
  const at = plan(a, b, o);
  const ta = a.target ?? new THREE.Vector3(0, 0, -5).applyQuaternion(a.quat).add(a.pos);
  const tb = b.target ?? new THREE.Vector3(0, 0, -5).applyQuaternion(b.quat).add(b.pos);
  // The way the aim turns, chosen at the middle of the move: the shorter, unless the two subjects
  // are more than TURN_WIDE apart as seen from there; then the way that looks where the camera goes.
  const m = at(0.5, P[0]);
  let mid = wrap(heading(m, tb) - heading(m, ta));
  if (Math.abs(mid) > TURN_WIDE) {
    const ahead = heading(at(0.48, P[1]), at(0.52, P[2]));
    const alt = mid - 2 * Math.PI * Math.sign(mid);
    const h0 = heading(m, ta);
    if (Math.abs(wrap(h0 + alt / 2 - ahead)) < Math.abs(wrap(h0 + mid / 2 - ahead))) mid = alt;
  }
  mid = near(o.lock, 'mid', mid);
  const pos = at(u, P[0]);
  const w = TURN(u, o.knot);
  const ha = heading(pos, ta);
  const turn = mid + near(o.lock, 'turn', wrap(heading(pos, tb) - ha - mid));
  const h = ha + turn * w;
  const pt = lerp(pitch(pos, ta), pitch(pos, tb), w);
  const dist = lerp(a.pos.distanceTo(ta), b.pos.distanceTo(tb), w);
  const fov = lerp(a.fov, b.fov, w) + o.widen * Math.sin(Math.PI * u) ** 2;
  out.pos.copy(pos);
  out.target.set(Math.sin(h) * Math.cos(pt), Math.sin(pt), Math.cos(h) * Math.cos(pt)).multiplyScalar(dist).add(pos);
  out.quat.setFromRotationMatrix(T.m.lookAt(out.pos, out.target, T.up));
  out.fov = fov;
  out.w = w;
  out.sx = lerp(a.sx ?? 0, b.sx ?? 0, w);                         // the lens shift (fit()) moves with the aim
  out.sy = lerp(a.sy ?? 0, b.sy ?? 0, w);
  return out;
}

// The document camera fitted to the screen as it is (SPEC Phase 8). From the doc pose's own place,
// the camera looks at the centre of the subject (the station's declared box, as world corners); the
// subject's extent in that view sets the focal length so it fills FIT.margin of the free region on
// its tighter axis, and a lens shift (sx, sy: the principal point's offset from the canvas centre,
// in half-canvases) puts its centre at the region's centre. region is { x0, y0, x1, y1 } in fractions
// of the canvas (w x h CSS px), y down. A subject behind the camera keeps the authored pose.
const FIT = { margin: 0.84, fovMin: 12, fovMax: 96, near: 0.2 };
const FT = { c: new THREE.Vector3(), d: new THREE.Vector3(), r: new THREE.Vector3(), u: new THREE.Vector3(), b: new THREE.Vector3(), m: new THREE.Matrix4() };
function fit(base, pts, region, w, h, out) {
  copyPose(base, out);
  FT.c.set(0, 0, 0);
  for (const p of pts) FT.c.add(p);
  FT.c.multiplyScalar(1 / pts.length);
  FT.m.lookAt(out.pos, FT.c, T.up);
  FT.m.extractBasis(FT.r, FT.u, FT.b);                              // right, up, and back (the eye from the subject)
  let x0 = Infinity;
  let x1 = -Infinity;
  let y0 = Infinity;
  let y1 = -Infinity;
  for (const p of pts) {
    FT.d.subVectors(p, out.pos);
    const z = -FT.d.dot(FT.b);
    if (z < FIT.near) return out;
    const tx = FT.d.dot(FT.r) / z;
    const ty = FT.d.dot(FT.u) / z;
    x0 = Math.min(x0, tx);
    x1 = Math.max(x1, tx);
    y0 = Math.min(y0, ty);
    y1 = Math.max(y1, ty);
  }
  const rw = (region.x1 - region.x0) * w;
  const rh = (region.y1 - region.y0) * h;
  let s = FIT.margin * Math.min(rw / (x1 - x0), rh / (y1 - y0));    // CSS px per unit of tangent
  const fov = Math.min(FIT.fovMax, Math.max(FIT.fovMin, (2 * Math.atan(h / 2 / s) * 180) / Math.PI));
  s = h / 2 / Math.tan((fov * Math.PI) / 360);
  const px = ((region.x0 + region.x1) / 2) * w - s * ((x0 + x1) / 2);
  const py = ((region.y0 + region.y1) / 2) * h + s * ((y0 + y1) / 2);
  out.quat.setFromRotationMatrix(FT.m);
  out.target.copy(FT.c);
  out.fov = fov;
  out.sx = (px - w / 2) / (w / 2);
  out.sy = (h / 2 - py) / (h / 2);
  return out;
}

// Between two poses the camera swings round the room's axis (radius, bearing and height eased
// separately) so its path stays in the open ring and never passes through the card.
function blend(a, b, t, out) {
  const ra = Math.hypot(a.pos.x, a.pos.z);
  const rb = Math.hypot(b.pos.x, b.pos.z);
  const aa = Math.atan2(a.pos.x, a.pos.z);
  let d = Math.atan2(b.pos.x, b.pos.z) - aa;
  if (d > Math.PI) d -= 2 * Math.PI;
  if (d < -Math.PI) d += 2 * Math.PI;
  const r = lerp(ra, rb, t);
  const ang = aa + d * t;
  out.pos.set(Math.sin(ang) * r, lerp(a.pos.y, b.pos.y, t), Math.cos(ang) * r);
  out.quat.slerpQuaternions(a.quat, b.quat, t);
  out.fov = lerp(a.fov, b.fov, t);
  out.sx = lerp(a.sx ?? 0, b.sx ?? 0, t);
  out.sy = lerp(a.sy ?? 0, b.sy ?? 0, t);
  return out;
}

// Every GPU resource a material holds: its own maps, any texture in its uniforms, and any in the
// uniforms a module hangs on userData for its onBeforeCompile (shell.js's floor mask). With keep,
// the material itself is not disposed but added to keep: bare, it still holds its shader programs.
function disposeMaterial(m, keep = null) {
  for (const v of Object.values(m)) if (v?.isTexture) v.dispose();
  for (const set of [m.uniforms, ...Object.values(m.userData ?? {})]) {
    if (set && typeof set === 'object') for (const u of Object.values(set)) if (u?.value?.isTexture) u.value.dispose();
  }
  if (keep) keep.add(m);
  else m.dispose();
}
function disposeRoom(room, keep = null) {
  room.freed = true;
  room.annex?.dispose();
  // Stop station timers and pending image swaps before freeing their textures.
  for (const g of Object.values(room.groups)) g.userData.stopUpdates?.();
  room.scene.traverse((o) => {
    o.geometry?.dispose();
    const mats = Array.isArray(o.material) ? o.material : o.material ? [o.material] : [];
    for (const m of mats) disposeMaterial(m, keep);
    if (o.isLight) o.dispose?.();
  });
  room.env.userData.target?.dispose();
  room.env.dispose();
  room.contact.dispose();
  room.glow.dispose();
}

// A station light as data: what a pool slot copies, and the region it lights for the scoring below
// (a point light's sphere of reach; a spot's reach centred halfway down its cone).
function describeLight(light) {
  const pos = light.getWorldPosition(new THREE.Vector3());
  const d = { kind: light.isSpotLight ? 'spot' : 'point', name: light.name, color: light.color.clone(), intensity: light.intensity, distance: light.distance, decay: light.decay, pos };
  if (d.kind === 'spot') {
    d.angle = light.angle;
    d.penumbra = light.penumbra;
    d.target = light.target.getWorldPosition(new THREE.Vector3());
    const dir = d.target.clone().sub(pos).normalize();
    d.reach = (light.distance || 20) / 2;
    d.centre = pos.clone().addScaledVector(dir, d.reach);
  } else {
    d.reach = light.distance || 20;
    d.centre = pos.clone();
  }
  return d;
}

// Walking, the lights of the side of the door the visitor stands on come first: the annex's outdoors, the
// room's inside. The other side's, seen only through the door, take the slots that are left.
const DOOR_Z = 15.3;                                                 // in the door's reveal (shell.js ROOM.door)
const TOWN_FROM = 9;                                                 // a visitor in the room and farther than this toward the south door may be through it by the time a switch is done
const OTHER_SIDE = 0.05;
const DUSK = 'brightness(0.34) sepia(1) hue-rotate(215deg) saturate(2.6)';   // the daylit picture held while the night comes up, so the lights go down with the click
const DUSK_MS = 420;
// The town's lamps that light the door's passage after hours, as village/index.js lights them (scripts/check-door.mjs holds the two to each other). They burn from
// the start of a walk, so the bronze leaves are lit the same before the town stands and after it; it then takes them over (furnish()).
export const PORCH = [['#cdb4ff', 160, 26, [0, 16.5, 34.5]], ['#ffa552', 48, 13, [-3.1, 5.3, 23.6]], ['#ffa552', 48, 13, [3.1, 5.3, 23.6]]];
const outside = (color, intensity, distance, pos, lamp = null) => ({ kind: 'point', name: 'outside', color: rig.color(color), intensity, distance, decay: 2, pos, reach: distance, centre: pos, out: true, lamp });
const walkScore = (d, pose) => lightScore(d, pose) * (pose.out === !!d.out ? 1 : OTHER_SIDE);

// How much of a light a pose sees: nothing when its region is wholly outside a generous cone round
// the view direction, else its intensity weighted by how much of the frame its region covers.
function lightScore(d, pose) {
  const to = d.centre.clone().sub(pose.pos);
  const dist = Math.max(0.5, to.length());
  const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(pose.quat);
  const off = Math.acos(Math.min(1, Math.max(-1, to.dot(fwd) / dist)));
  const halfView = ((pose.fov * Math.PI) / 360) * 2.1;                  // half the vertical field, widened for 16:9 and wider screens
  const radius = Math.asin(Math.min(1, d.reach / dist));
  if (dist > d.reach && off > halfView + radius) return 0;
  return d.intensity * Math.min(1, (d.reach / dist) ** 2);
}

// Registers are built one at a time. A build reads state the modules keep between awaits: setHour's
// hour for the sky and the lights, and each station's `hero`, which build() sets for its mode and
// this reads after build resolves. Two builds at once (a register built ahead while the other is
// still building, a quick switch back) let the last one to start set both, so a day register
// could come up with the night's hero lights.
let buildTurn = Promise.resolve();
function buildRoom(...args) {
  const job = buildTurn.then(() => buildRoomNow(...args));
  buildTurn = job.catch(() => {});
  return job;
}

// Programs asked for ahead of their first use. Drawn without that, each material has its program made and read back in one step, so the page's
// thread waits out every compile in turn; asked for together and left until the browser says they are done (KHR_parallel_shader_compile), they
// are made side by side, off the thread. A visitor's first visit, whose system has none of them yet, waits several seconds for them one by one.
const nobody = new THREE.PerspectiveCamera();
const SHOWN_BY = [THREE.BackSide, THREE.FrontSide, THREE.DoubleSide];  // three's own: which side of a face its shadow map is drawn with, by the side it is seen from
function ask(renderer, part, scene, target = null) {                   // target: a program that draws to a picture, not the screen, is another one
  const was = renderer.getRenderTarget();
  renderer.setRenderTarget(target);
  renderer.compile(part, nobody, scene);
  renderer.setRenderTarget(was);
}
// Until they are done; and each then read (its uniforms), before the first of them draws: a question put to the card after a draw waits for all it was
// given before it.
async function made(renderer, yieldEach) {
  const gl = renderer.getContext();
  const left = () => !gl.isContextLost() && !renderer.info.programs.every((p) => p.isReady());
  while (left()) await new Promise((go) => setTimeout(go, 8));
  for (const program of [...renderer.info.programs]) {
    if (gl.isContextLost()) return;
    if (renderer.info.programs.includes(program)) program.getUniforms();
    if (yieldEach) await yieldEach();
  }
}
// A program that is made is not all: the card's own code for it is made when something is first drawn with it, on the one thread that draws for the whole
// page, and a visit's first frame waited 6.5 s for all of them, the page's own pictures with it. So before that frame one thing is drawn with each, a dot
// of it, as soon as its program is there and while the others are still being made; the next waits until the card has done with it.
// root: what is to be drawn, of the scene or on its way into it. at(work): where the canvas is seen, when to run what draws the dots: just before a frame of
// the room's in the same task (inFrame()), which covers them.
// hush: awaited before each, one at a time while it says so (true): for what is made ahead, beside a page somebody reads. What holds the card longest (a material's
// userData.long) is then left for last, and rest() awaited before each of it, false once somebody waits; without that it is left undone. No program made ahead spares
// it: the browser says when one is linked (KHR_parallel_shader_compile), and the card makes its own code of it at the first draw.
async function primed(renderer, root, scene, yieldEach, at = (work) => work(), hush = null, rest = null) {
  const gl = renderer.getContext();
  const kinds = new Map();
  root.traverse((o) => {
    if ((!o.isMesh && !o.isPoints) || Array.isArray(o.material)) return;
    const programs = [...(renderer.properties.get(o.material).programs?.values() ?? [])];
    const { blending, transparent, colorWrite } = o.material;
    const shape = Object.entries(o.geometry.attributes).map(([name, a]) => name + a.itemSize + a.array.constructor.name + a.normalized);
    const key = [...programs.map((p) => p.id), blending, transparent, colorWrite, !!o.isInstancedMesh, !!o.isBatchedMesh, ...shape].join();
    if (programs.length && !kinds.has(key)) kinds.set(key, { o, programs });
  });
  const alone = Object.assign(new THREE.Scene(), { fog: scene.fog, environment: scene.environment, matrixWorldAutoUpdate: false });
  const left = [...kinds.values()];
  let round = 1;                                                       // how many before the card is waited for: one at a time where each takes it long, twice as many each time where it has had them before
  const lamps = [];
  scene.traverse((o) => { if (o.isLight) lamps.push(o); });
  const was = renderer.getScissorTest();
  const dot = (o) => {
    const { frustumCulled, visible, children, onBeforeRender } = o;
    const pending = renderer.shadowMap.needsUpdate;
    Object.assign(o, { frustumCulled: false, visible: true, children: [] });
    // What chooses its own runs by the eye (bundle.js, figures.js throng()) may find nothing to show nobody: then one triangle of it.
    if (o.isBatchedMesh) o.onBeforeRender = (...a) => {
      onBeforeRender.apply(o, a);
      if (o._multiDrawCount) return;
      o._multiDrawStarts[0] = 0;
      o._multiDrawCounts[0] = 3;
      o._multiDrawCount = 1;
    };
    alone.children = [...lamps, o];                                    // lent, not moved
    renderer.shadowMap.needsUpdate = false;
    renderer.setScissorTest(true);
    renderer.setScissor(0, 0, 1, 1);
    renderer.render(alone, nobody);
    renderer.setScissorTest(was);
    renderer.shadowMap.needsUpdate = pending;
    Object.assign(o, { frustumCulled, visible, children, onBeforeRender });
  };
  while (left.length && !gl.isContextLost()) {
    let beside = await hush?.();
    const last = beside && left.every(({ o }) => o.material.userData.long);
    if (last && !rest) break;
    if (last) beside = await rest();
    const most = beside ? 1 : round;
    if (!beside) left.sort((a, b) => !!a.o.material.userData.long - !!b.o.material.userData.long);      // the short first
    const some = [];
    for (let i = 0; i < left.length && some.length < most;) {
      const { long } = left[i].o.material.userData;
      if (!(long && ((beside && !last) || some.length)) && left[i].programs.every((p) => p.isReady())) some.push(...left.splice(i, 1));
      else i += 1;
      if (some.at(-1)?.o.material.userData.long) break;               // one that holds the card long goes alone: two at once are one stop of the page, twice as long
    }
    if (!some.length) {
      await new Promise((go) => setTimeout(go, 8));
      continue;
    }
    const swift = !beside && !!some[0].o.material.userData.long;          // somebody waits: the long ones one after another, a frame of the page's between, and the card waited for once, at the end
    for (const { programs } of swift ? [...some, ...left.filter(({ programs }) => programs.every((p) => p.isReady()))] : some) for (const p of programs) p.getUniforms();      // asked while the card is free: after a dot the question waits for it
    let from = 0;
    await at(() => {
      from = performance.now();
      for (const { o } of some) dot(o);
    });
    if (swift && left.some(({ o, programs }) => o.material.userData.long && programs.every((p) => p.isReady()))) {
      gl.flush();
      continue;
    }
    const fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
    gl.flush();
    for (let t = 0; fence && t < 2500 && !gl.isContextLost() && gl.getSyncParameter(fence, gl.SYNC_STATUS) !== gl.SIGNALED; t += 1) await new Promise((go) => setTimeout(go, 4));
    gl.deleteSync(fence);
    const each = (performance.now() - from) / some.length;
    round = each < 15 ? round * 2 : each > 50 ? 1 : round;
    if (yieldEach) await yieldEach();
  }
  alone.children = [];
}
// The shadow maps' programs, one for each kind of thing that casts: as the shadow pass draws it, with no fog and no air of the room's.
function askShades(renderer, scene, target) {
  const kinds = new Map();
  scene.traverse((o) => {
    if (!o.isMesh || Array.isArray(o.material) || o.material.transparent || o.material.isMeshBasicMaterial || o.material.isShaderMaterial) return;
    const { side, shadowSide, alphaTest, map } = o.material;
    const face = shadowSide ?? SHOWN_BY[side];
    const cut = alphaTest > 0 ? map : null;
    const key = [face, !!o.isInstancedMesh, !!cut, !!o.instanceColor].join();
    if (!kinds.has(key)) kinds.set(key, Object.assign(Object.create(o), { material: Object.assign(new MeshDepthMaterial(), { side: face, alphaTest, map: cut }), children: [] }));
  });
  const all = new THREE.Scene();
  all.children = [...kinds.values()];
  const { fog, environment } = scene;
  scene.fog = scene.environment = null;
  ask(renderer, all, scene, target);
  scene.fog = fog;
  scene.environment = environment;
  return () => { for (const o of all.children) o.material.dispose(); };
}

// One register of the room, built whole: shell, stations at their anchors, lights, environment,
// the document camera's poses and the materials that breathe.
async function buildRoomNow(renderer, mode, { hour, state, yieldEach, lightPool, tween, first = false }) {
  const p = palette(mode);
  setHour(mode === 'day' ? hour : DEFAULT_HOUR);                   // the sky and the lights read it while they build
  register(p);                                                       // the stone made from here on takes this register's soft light
  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(rig.color(p.post.fog), p.post.fogDensity);
  const env = makeEnvironment(renderer, p, mode);
  scene.environment = env;
  scene.environmentIntensity = p.post.env;
  if (yieldEach) await yieldEach();

  const A = anchors('rotunda');
  const pending = [];
  const base = import.meta.env.BASE_URL;
  const asset = (rel) => base + String(rel).replace(/^\/+/, '').replace(/^public\//, '');
  const texture = (url) => {
    const job = new THREE.TextureLoader().loadAsync(url).then((t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; });
    pending.push(job);
    return job;
  };
  const shell = buildShell({ THREE, rig, palette: p, mode, layout: 'rotunda', content, paving: ground.pavingMaterial });
  scene.add(shell.group);
  if (yieldEach) await yieldEach();

  const bronze = new Set();
  for (const part of [shell.parts.order, shell.parts.gallery]) part.traverse((o) => { if (o.isMesh && o.material.metalness > 0.5) bronze.add(o.material); });
  shell.parts.bays.traverse((o) => { if (o.isMesh && o.material.map && o.material.isMeshStandardMaterial) bronze.add(o.material); });   // and the labels cut in the lintels
  for (const m of bronze) soften(m, THREE.ShaderChunk.lights_fragment_begin);

  // ctx.tween: the engine's while the register is on screen and live, at once otherwise (building,
  // applying the snapshot, or not the register on screen).
  const gate = { live: false };
  const land = (step) => {
    step(1);
    return () => {};
  };
  const stationTween = (ms, step) => (gate.live && ms > 0 ? tween(ms, step) : land(step));
  const groups = {};
  const heroes = {};
  for (const id of STATION_IDS) {
    const mod = STATIONS[id];
    const anchor = A[id];
    const ctx = { THREE, rig, palette: p, mode, content, state, landings: A.landings, anchor, asset, texture, tween: stationTween, shell: { parts: shell.parts } };
    const group = await mod.build(ctx);
    if (!group?.isObject3D) throw new Error('world/stations/' + id + '.js build(ctx) returned no THREE.Group');
    group.name = 'station-' + id;
    group.applyMatrix4(frame(anchor));
    scene.add(group);
    groups[id] = group;
    if (mod.hero) heroes[id] = mod.hero;                               // read straight after build: card.js sets it per mode
    if (yieldEach) await yieldEach();
  }
  // By day every opaque station surface takes the sun's shadow (only the card casts one), and the
  // card's additive aura is not drawn: on paper stone it reads as a pink ring, not light.
  if (mode === 'day') {
    for (const group of Object.values(groups)) group.traverse((o) => { if (o.isMesh && !o.material.transparent) o.receiveShadow = true; });
    groups.card.traverse((o) => { if (o.isMesh && o.material.blending === THREE.AdditiveBlending) o.visible = false; });
  }
  const lights = buildLights({ THREE, palette: p, mode, anchors: A }, heroes);
  scene.add(lights.group);
  await Promise.all(pending);

  // The halos that breathe: the violet slot round the wall's foot and the card's aura (by night;
  // by day the aura is hidden and the slot alone breathes as a rim glow).
  const breath = [];
  const seen = new Set();
  shell.parts.slot.traverse((o) => {
    if (!o.isMesh || seen.has(o.material)) return;
    seen.add(o.material);
    breath.push({ material: o.material, color: o.material.color.clone() });
  });
  groups.card.traverse((o) => {
    if (!o.isMesh || !o.visible || o.material.blending !== THREE.AdditiveBlending || seen.has(o.material)) return;
    seen.add(o.material);
    breath.push({ material: o.material, opacity: o.material.opacity });
  });

  const poses = SECTIONS.map((s) => {
    const cams = STATIONS[s.station].cams;
    const cam = (mode === 'day' && cams['doc-day']) || cams.doc;
    if (!cam) throw new Error('world/stations/' + s.station + '.js has no doc camera for #' + s.id);
    return toPose(cam, frame(A[s.station]));
  });
  const named = Object.fromEntries(Object.entries(POSES).map(([k, v]) => [k, toPose(v)]));
  // The resume section's other view: the education bay, from its doc camera (close until it has one).
  const eduCams = STATIONS.education.cams;
  const eduPose = toPose((mode === 'day' && eduCams['doc-day']) || eduCams.doc || eduCams.close, frame(A.education));
  // The match open on the page (SPEC Phase 4): the table's doc camera, held over the rail.
  const tableCams = STATIONS.table.cams;
  const tablePose = toPose((mode === 'day' && tableCams['doc-day']) || tableCams.doc || tableCams.close, frame(A.table));
  // What each of those poses frames (SPEC Phase 8): the station's declared subject as eight world
  // corners, and the authored poses kept whole, since fit() rewrites poses, eduPose and tablePose
  // for the screen as it is.
  const corners = (id) => {
    const s = STATIONS[id].subject;                                  // a box, or several (props apart from each other)
    if (!s) return null;
    const m = frame(A[id]);
    const out = [];
    for (const b of [s].flat()) for (const x of [b.min[0], b.max[0]]) for (const y of [b.min[1], b.max[1]]) for (const z of [b.min[2], b.max[2]]) out.push(new THREE.Vector3(x, y, z).applyMatrix4(m));
    return out;
  };
  const subjects = { rail: SECTIONS.map((s) => corners(s.station)), edu: corners('education'), table: corners('table') };
  const docs = { rail: poses.map((q) => copyPose(q)), edu: copyPose(eduPose), table: copyPose(tablePose) };
  // What a station hides while the document camera is on it (its own words, which the page sets
  // beside the frame), keyed by that station's place on the rail.
  const docHide = [];
  for (const [id, group] of Object.entries(groups)) {
    const at = SECTIONS.findIndex((s) => s.station === id);
    // docHideAlso: other stations (by id) whose document pose also hides it, as the gallery's
    // plaques that stand behind the card from the hero's pose.
    group.traverse((o) => { if (o.userData.docHide) docHide.push({ at, also: (o.userData.docHideAlso ?? []).map((s) => SECTIONS.findIndex((x) => x.station === s)).filter((i) => i >= 0), object: o }); });
  }
  // The stations' lights become pool data (see SPOT_SLOTS); the sky's lights (the oculus pool,
  // the sun and its bounce) and the card's shadow casters stay as they are.
  let pool = null;
  if (lightPool) {
    scene.updateMatrixWorld(true);
    const lightsOf = lights.list.filter(({ station, light }) => station !== 'sky' && !light.castShadow && (light.isSpotLight || light.isPointLight)).map(({ light }) => light);
    const data = lightsOf.map(describeLight);
    for (const light of lightsOf) {
      if (light.isSpotLight) light.target.removeFromParent();
      light.removeFromParent();
      light.dispose();
    }
    const spots = Array.from({ length: SPOT_SLOTS }, () => new THREE.SpotLight(0xffffff, 0));
    const points = Array.from({ length: POINT_SLOTS }, () => new THREE.PointLight(0xffffff, 0));
    for (const s of spots) lights.group.add(s, s.target);
    for (const pt of points) lights.group.add(pt);
    if (mode === 'night') data.push(...PORCH.map(([color, candela, distance, at]) => outside(color, candela, distance, new THREE.Vector3(...at))));
    const scores = (pose) => data.map((d) => (d.out ? 0 : lightScore(d, pose)));
    pool = { data, spots, points, walkScores: (pose) => data.map((d) => walkScore(d, pose)), rail: poses.map(scores), named: Object.fromEntries(Object.entries(named).map(([k, v]) => [k, scores(v)])), edu: scores(eduPose), table: scores(tablePose), key: '' };
  }
  // What the floor shows of the room on it (mirror.js): what stands on it shades it, and its polish gives the room back.
  const floor = shell.parts.floorMesh.material.userData.floor;
  const coffers = shell.parts.dome.getObjectByName('coffers');
  if (coffers) ground.shadeCoffers(coffers);
  const glow = createGlow(renderer, { strength: p.post.bloom, radius: p.post.bloomRadius });
  // Everything it is drawn with, made before anything is.
  scene.updateMatrixWorld(true);
  for (const child of scene.children) {
    if (child.isLight || child === lights.group) continue;
    ask(renderer, child, scene);
    if (yieldEach) await yieldEach();
  }
  // The card alone with the room's lights, as mirror.js takes its picture: a light that stands in another station is then out, and it is a program less one light.
  const others = scene.children.filter((o) => o.visible && o !== groups.card && o !== lights.group);
  for (const o of others) o.visible = false;
  ask(renderer, groups.card, scene);
  for (const o of others) o.visible = true;
  const paper = new THREE.WebGLRenderTarget(1, 1);
  const done = askShades(renderer, scene, paper);
  glow.ask((part, screen) => ask(renderer, part, part, screen ? null : paper));
  const pens = ground.contactPens();
  const sheet = new THREE.PlaneGeometry(2, 2);
  const bare = Object.assign(new THREE.Scene(), { fog: scene.fog });   // its camera sees none of the lights
  ask(renderer, bare.add(new THREE.Mesh(sheet, pens.tall), new THREE.InstancedMesh(sheet, pens.tall, 1)), bare, paper);
  const quad = new rig.FullScreenQuad(pens.spread);
  ask(renderer, quad._mesh, quad._mesh, paper);
  if (first) await primed(renderer, scene, scene, yieldEach);          // nothing is on the canvas yet: a switch's register would be seen
  await made(renderer, yieldEach);
  paper.dispose();
  // The gallery, its rail and its plaques hang two metres off the wall: under a light as wide as the oculus what they throw on it
  // has no edge, and the soft grid has it (shade.js). In the shadow map, which knows a point of light, they would cut it out in black.
  const hung = [];
  const at = new THREE.Box3();
  for (const g of [shell.parts.gallery, shell.parts.rail, groups.resume]) g.traverse((o) => { if (o.isMesh && o.visible && (g === shell.parts.rail || at.setFromObject(o).min.y > 3)) hung.push(o); });   // and the stair's thin rails, which it could only speckle
  shell.parts.order.traverse((o) => { if (o.isMesh && o.userData.hung) hung.push(o); });   // its consoles and the signs' corbels, which the order carves and marks (order.js)
  for (const o of hung) o.visible = false;
  ground.shadeSky(renderer, scene);
  for (const o of hung) o.visible = true;
  done();
  const contact = ground.contactMap(renderer, scene, pens);
  floor.pvContact.value.dispose();                                    // the one white dot it began with (paving.js)
  floor.pvContact.value = contact.texture;
  const mirror = ground.createMirror(renderer, scene, floor, { stand: groups.card.getObjectByName('card-stand'), hide: [groups.card, groups.table] });
  return { contact, mirror, mode, palette: p, scene, env, glow, poses, named, eduPose, tablePose, subjects, docs, fitGen: -1, fitted: false, breath, docHide, pool, groups, gate, walkLight: { hemi: lights.hemi, lantern: lights.lantern } };
}

// Fill the pool's slots with the lights that score highest for these scores; empty slots go dark.
// A light that leaves the set fades out of its slot over LIGHT_FADE_MS and the one that takes the
// slot then fades in (instant: at once, as when a register comes up). Returns true while a fade runs.
function fillPool(pool, scores, dt = 0, instant = false) {
  let busy = false;
  const pick = (kind, slots, held) => {
    const ranked = pool.data.map((d, i) => [scores[i], i]).filter(([s, i]) => s > 0 && pool.data[i].kind === kind).sort((a, b) => b[0] - a[0]).slice(0, slots.length);
    const want = new Set(ranked.map(([, i]) => i));
    if (instant) {
      const list = [...want];
      held.forEach((h, k) => {
        h.i = list[k] ?? -1;
        h.level = h.i < 0 ? 0 : 1;
      });
    } else {
      const step = dt / (LIGHT_FADE_MS / 1000);
      for (const h of held) {
        if (h.i < 0) continue;
        if (want.has(h.i)) {
          h.level = Math.min(1, h.level + step);
          want.delete(h.i);
        } else {
          h.level = Math.max(0, h.level - step);
          if (h.level === 0) h.i = -1;
        }
      }
      for (const i of want) {
        const h = held.find((x) => x.i < 0);
        if (!h) {
          busy = true;                                                 // waits for a slot to fade out
          break;
        }
        h.i = i;
        h.level = 0;
      }
      if (held.some((h) => h.i >= 0 && h.level < 1)) busy = true;
    }
    slots.forEach((light, k) => {
      const h = held[k];
      const d = h.i >= 0 ? pool.data[h.i] : null;
      if (!d) {
        light.intensity = 0;
        return;
      }
      light.color.copy(d.color);
      light.intensity = d.intensity * smooth(h.level);
      light.distance = d.distance;
      light.decay = d.decay;
      light.position.copy(d.pos);
      if (kind === 'spot') {
        light.angle = d.angle;
        light.penumbra = d.penumbra;
        light.target.position.copy(d.target);
        light.target.updateMatrixWorld();
      }
      light.updateMatrixWorld();
    });
    return held.map((h) => h.i).join(',');
  };
  pool.held ??= { spot: pool.spots.map(() => ({ i: -1, level: 0 })), point: pool.points.map(() => ({ i: -1, level: 0 })) };
  pool.key = pick('spot', pool.spots, pool.held.spot) + '|' + pick('point', pool.points, pool.held.point);
  return busy;
}

export async function createEngine(host, { mode = 'night', hour = DEFAULT_HOUR, state: initial = {}, lightPool = true, antialias = (window.devicePixelRatio || 1) < 2 } = {}) {
  rig.warmModels(Object.keys(__WORLD_MODELS__));                                // every model at once, beside the fonts and the shell; the stations' loadModel calls share these loads
  const canvas = document.createElement('canvas');
  const fade = document.createElement('canvas');
  for (const c of [canvas, fade]) c.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block;';
  fade.style.opacity = '0';
  fade.style.pointerEvents = 'none';
  host.append(canvas, fade);

  const listeners = { frame: new Set(), mode: new Set(), error: new Set() };
  const emit = (event, value) => { for (const fn of listeners[event]) fn(value); };
  let failed = null;                                                 // the first failure; later ones are not reported
  const fail = (e) => {
    if (failed) return;
    failed = e instanceof Error ? e : new Error(String(e));
    emit('error', failed);
  };

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias, powerPreference: 'high-performance' });  // MSAA only below 2x: at 2x it costs more than it shows
  } catch (e) {
    canvas.remove();
    fade.remove();
    throw e;
  }
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;                     // r187 dropped PCFSoft and fell back to this for the boards too
  renderer.shadowMap.autoUpdate = false;                            // drawn on build and on change only
  renderer.debug.onShaderError = (gl, program, vs, fs) => {
    const log = [gl.getShaderInfoLog(vs), gl.getShaderInfoLog(fs), gl.getProgramInfoLog(program)].filter(Boolean).join('\n');
    const broken = () => fail(new Error('world: a shader did not compile: ' + log.slice(0, 400)));
    // A shader that is broken says where. One that says nothing was asked after when the graphics context was gone, which the page hears of a moment later:
    // that is no fault of the shader, and the room comes back (onRestored).
    if (log) broken();
    else contextWent().then((went) => went || broken());
  };

  const camera = new THREE.PerspectiveCamera(50, 1, NEAR, 1200);
  const pose = newPose();
  let rail = 0;                                                      // the rail as drawn
  let railTo = 0;                                                    // and where the page has it
  let railVel = 0;                                                   // the follow's speed, sections per second
  let railClock = 0;                                                 // the follow's last step
  let placed = false;                                                // the first setRail lands at once
  let direct = null;                                                 // a jump under way: { from, coast, lock, scores, near, start, ms, aim, aimVel }
  const coastPose = newPose();                                       // where a jump starts from when the follow was moving
  const shown = newPose();                                           // the rail's pose last drawn (before the table's hold and walk mode)
  let shownScores = null;
  let poolClock = 0;
  let poolInstant = true;
  let named = null;
  let regions = null;                                                // the room side of the screen per section (setRegions; SPEC Phase 8)
  let regionsKey = 'null';
  let fitGen = 0;                                                    // bumped when the regions or the canvas change; a room refits when behind
  let pointer = { x: 0, y: 0 };
  let room = null;
  const rooms = {};                                                  // built registers by mode: the current one, and the other only while a switch brings it up or prepare() holds it
  let wanted = mode;
  let lost = false;
  let recoveryTimer;
  let disposed = false;
  let frameReq = 0;
  let frames = 0;
  let last = { calls: 0, triangles: 0 };
  let breathTimer = 0;
  let onScreen = true;
  const state = structuredClone(initial);                            // every station's page state, as the bridge holds it
  const RESUME_AT = SECTIONS.findIndex((s) => s.id === 'resume');
  let view = state.resume?.view === 'education' ? 1 : 0;           // the resume section's camera: 0 its own doc pose, 1 the education bay
  let viewTo = view;
  let viewStop = null;
  let hold = state.table?.open === true ? 1 : 0;                   // the table's doc camera over the rail: 1 while the match is open on the page
  let holdTo = hold;
  let holdStop = null;
  const scratch = newPose();
  const scratchAt = [newPose(), newPose()];
  // Walk mode's camera (walk.js): free, eased over the rail by freeK from 0 (the rail) to 1 (free).
  let free = null;
  let freeK = 0;
  let freeTo = 0;
  let freeStop = null;
  let freeScores = null;                                             // the pool's scores for free, for the room they were taken in
  const drivers = new Set();

  // The tweens: advanced in draw(), before the frame is placed and rendered; a frame is requested
  // for as long as one runs.
  const tweens = new Set();
  function tween(ms, step, ease = easeOut) {
    if (disposed || !(ms > 0)) {
      step(1);
      return () => {};
    }
    const t = { start: performance.now(), ms, step, ease };
    tweens.add(t);
    request();
    return () => tweens.delete(t);
  }
  function advance(now) {
    if (!tweens.size) return false;
    for (const t of [...tweens]) {
      const k = Math.min(1, Math.max(0, (now - t.start) / t.ms));
      if (k >= 1) tweens.delete(t);
      t.step(t.ease(k));
    }
    return true;
  }

  // The host's size, read on resize only: reading it per frame forces a layout whenever the page
  // has changed since the last one (walk mode's cursor and HUD do, every few frames).
  let sized = { w: 1, h: 1 };
  const size = () => sized;

  // The resume section's view, eased over VIEW_MS on the rail's own curve (smooth in railPose).
  function follow(to) {
    if (to === viewTo) return;
    viewTo = to;
    viewStop?.();
    const from = view;
    viewStop = tween(VIEW_MS, (k) => { view = from + (to - from) * k; }, (t) => t);
  }

  // The table's hold: the document camera goes to the table while the match is open on the page and
  // back to the section in view when it closes, over VIEW_MS on the same curve.
  function seat(to) {
    if (to === holdTo) return;
    holdTo = to;
    holdStop?.();
    const from = hold;
    holdStop = tween(VIEW_MS, (k) => { hold = from + (to - from) * k; }, (t) => t);
  }

  // One station's state into a register's station(s); a station's throw is the engine's.
  function feed(r, key) {
    for (const [id, group] of Object.entries(r.groups)) {
      if (keyOf(id) !== key || typeof group.userData.update !== 'function' || state[key] === undefined) continue;
      group.userData.update(state[key]);
    }
  }
  // The whole snapshot into a register, at once (its tweens land): on build, switch-in and restore.
  function settle(r) {
    r.gate.live = false;
    for (const key of Object.keys(state)) feed(r, key);
    r.gate.live = true;
  }
  function applyRoom(r) {
    if (room && room !== r) room.gate.live = false;
    settle(r);
    sharp(topRatio());                                                 // the register that goes keeps its dots at their own size
    room = r;
    if (r.door) r.door.k = r.annex && freeTo ? 0 : 1;
    const p = r.palette;
    renderer.toneMappingExposure = p.post.exposure;
    renderer.setClearColor(rig.color(p.ui.bg));
    renderer.shadowMap.needsUpdate = !r.shadowsReady;                // a warmed register already holds its maps
    r.shadowsReady = true;
    poolInstant = true;                                                // its light pool starts filled, not faded in
  }

  // A section's pose on the rail: the resume section's moves toward the education bay with view.
  function railPose(i, out) {
    if (i !== RESUME_AT || view === 0) return room.poses[i];
    if (view === 1) return room.eduPose;
    return travel(room.poses[i], room.eduPose, smooth(view), EDU_MOVE, out);
  }
  // The rail's pose at t (out), and the light pool's scores there (eased as the aim turns).
  function railPoseAt(t, out) {
    const end = room.poses.length - 1;
    const c = Math.min(end, Math.max(0, t));
    const i = Math.min(end - 1, Math.floor(c));
    const f = c - i;
    const a = railPose(i, scratchAt[0]);
    if (f === 0) {
      copyPose(a, out);
      out.w = 0;
      return out;
    }
    return travel(a, railPose(i + 1, scratchAt[1]), smooth(f), MOVES[i], out);
  }
  function scoresAt(t, w) {
    const end = room.poses.length - 1;
    const c = Math.min(end, Math.max(0, t));
    const i = Math.min(end - 1, Math.floor(c));
    if (c - i === 0) return railScores(i);
    const a = railScores(i);
    const b = railScores(i + 1);
    return a.map((s, k) => s * (1 - w) + b[k] * w);
  }
  // A jump's length: by the distance the camera travels and the angle it turns.
  function jumpMs(from, to) {
    const deg = (from.quat.angleTo(to.quat) * 180) / Math.PI;
    const ms = JUMP_MS.base + JUMP_MS.perM * from.pos.distanceTo(to.pos) + JUMP_MS.perDeg * deg;
    return Math.min(JUMP_MS.max, Math.max(JUMP_MS.min, ms));
  }
  function jumpFrom(now = performance.now()) {
    const near = new Set();
    for (const h of room?.docHide ?? []) for (const a of [h.at, ...h.also]) if (Math.abs(rail - a) < 1) near.add(a);
    const from = copyPose(shown);
    const to = railPoseAt(railTo, newPose());
    // A jump that starts while the follow is moving starts from the follow coasting to a stop, so
    // the camera keeps its speed into the jump.
    const coast = !direct && railVel !== 0;
    direct = { from, coast, lock: {}, scores: shownScores?.slice() ?? null, near, start: now, ms: jumpMs(from, to), aim: railTo, aimVel: 0 };
  }
  // A move's top follow speed in sections a second: the rail's speed at which the fastest stretch
  // of the move's path (in metres or degrees per section) reaches CAM_MAX. Once per register.
  function moveCap(i) {
    room.caps ??= [];
    if (room.caps[i] == null) {
      const N = 96;
      const a = newPose();
      const b = newPose();
      let len = 0;
      let turn = 0;
      railPoseAt(i, a);
      for (let k = 1; k <= N; k += 1) {
        railPoseAt(i + k / N, b);
        len = Math.max(len, a.pos.distanceTo(b.pos) * N);
        turn = Math.max(turn, (a.quat.angleTo(b.quat) * 180 * N) / Math.PI);
        copyPose(b, a);
      }
      room.caps[i] = Math.min(FOLLOW_MAX, CAM_MAX.mps / Math.max(len, 1e-3), CAM_MAX.dps / Math.max(turn, 1e-3));
    }
    return room.caps[i];
  }
  // The rail in time: the follow (or the jump) one frame on. True while it is still moving.
  function stepRail(now) {
    const dt = Math.min(0.05, Math.max(0.001, (now - railClock) / 1000));
    railClock = now;
    if (direct) {                                                     // where it lands follows the page on the same follow
      [direct.aim, direct.aimVel] = damp(direct.aim, railTo, direct.aimVel, FOLLOW_S, dt, FOLLOW_MAX);
      if (direct.coast) {
        rail = Math.max(0, Math.min(room.poses.length - 1, rail + railVel * dt));
        railVel *= Math.exp(-dt / 0.2);
      }
      if (now - direct.start < direct.ms) return true;
      rail = direct.aim;
      railVel = direct.aimVel;
      direct = null;
      return rail !== railTo;
    }
    if (rail === railTo) return false;
    const end = room.poses.length - 1;
    const move = Math.max(0, Math.min(end - 1, railTo >= rail ? Math.floor(rail) : Math.ceil(rail) - 1));
    [rail, railVel] = damp(rail, railTo, railVel, FOLLOW_S, dt, moveCap(move));
    if (Math.abs(rail - railTo) < SETTLED && Math.abs(railVel) < SETTLED * 10) {
      rail = railTo;
      railVel = 0;
    }
    return rail !== railTo;
  }

  // A station's own words (docHide) go while the camera is on that station or moving to or from
  // it, and come back once it has left. Each change waits until the object is out of the frame (or
  // a few pixels small), so nothing appears or vanishes in view; at rest it is made in any case.
  const SPH = new THREE.Vector3();
  const cuts = { atRest: [] };                                       // development: docHide changes made in view, at rest
  function inView(h) {
    if (!h.sphere) {
      const box = new THREE.Box3().setFromObject(h.object);
      h.sphere = { c: box.getCenter(new THREE.Vector3()), r: box.getSize(new THREE.Vector3()).length() / 2 };
    }
    SPH.copy(h.sphere.c).applyMatrix4(camera.matrixWorldInverse);
    const depth = -SPH.z;
    if (depth < -h.sphere.r) return false;
    // From the projection itself, so the lens shift (fit()) counts: e[0], e[5] scale, e[8], e[9] shift.
    const e = camera.projectionMatrix.elements;
    const d = Math.max(depth, camera.near);
    const rx = (e[0] * h.sphere.r) / d;
    const ry = (e[5] * h.sphere.r) / d;
    if (ry * (sized.h / 2) < 3) return false;                          // a few pixels across: no visible change
    return Math.abs((e[0] * SPH.x) / d - e[8]) <= 1 + rx && Math.abs((e[5] * SPH.y) / d - e[9]) <= 1 + ry;
  }
  // Where the move under way ends: the next station in the direction of travel (or the rail's
  // target, if that is nearer).
  function railDest() {
    if (railTo > rail) return Math.min(railTo, Math.floor(rail) + 1);
    if (railTo < rail) return Math.max(railTo, Math.ceil(rail) - 1);
    return rail;
  }
  function hides(at) {
    if (direct) return direct.near.has(at) || Math.abs(railTo - at) < 1;
    return Math.abs(rail - at) < 1 && Math.abs(railDest() - at) < 1;  // a move away from a station shows its words on the way out
  }
  function railScores(i) {
    if (i !== RESUME_AT || view === 0) return room.pool.rail[i];
    const k = smooth(view);
    return room.pool.rail[i].map((s, n) => s * (1 - k) + room.pool.edu[n] * k);
  }

  // The camera from the rail (or a named pose), its vertical field widened when the viewport is
  // narrower than 16:9 so the horizontal framing stays the boards' own.
  // The document camera's poses for the screen as it is: each subject fitted to its section's free
  // region, or the authored pose where there is none (no split layout, or no subject).
  function refit(r) {
    const { w, h } = sized;
    const one = (base, pts, region, out) => (region && pts ? fit(base, pts, region, w, h, out) : copyPose(base, out));
    r.docs.rail.forEach((base, i) => one(base, r.subjects.rail[i], regions?.sections?.[i], r.poses[i]));
    one(r.docs.edu, r.subjects.edu, regions?.sections?.[RESUME_AT], r.eduPose);
    one(r.docs.table, r.subjects.table, regions?.table, r.tablePose);
    r.fitted = regions !== null;
    r.caps = [];
    r.fitGen = fitGen;
  }
  function place(now = performance.now(), moving = false) {
    if (!room) return false;
    if (room.fitGen !== fitGen) refit(room);
    const fk = free ? smooth(freeK) : 0;
    let scores = null;
    if (named) {
      const n = room.named[named];
      pose.pos.copy(n.pos);
      pose.quat.copy(n.quat);
      pose.fov = n.fov;
      scores = room.pool?.named[named];
    } else {
      if (direct) {
        const to = railPoseAt(direct.aim, scratch);
        const toScores = room.pool ? scoresAt(direct.aim, to.w) : null;
        const k = smoother(Math.min(1, (now - direct.start) / direct.ms));
        travel(direct.coast ? railPoseAt(rail, coastPose) : direct.from, to, k, { lock: direct.lock }, pose);
        if (room.pool) scores = direct.scores ? direct.scores.map((s, n) => s * (1 - pose.w) + toScores[n] * pose.w) : toScores;
      } else {
        railPoseAt(rail, pose);
        if (room.pool) scores = scoresAt(rail, pose.w);
      }
      copyPose(pose, shown);
      shownScores = scores;
      if (hold > 0) {
        travel(shown, room.tablePose, smooth(hold), TABLE_MOVE, pose);
        if (scores) scores = scores.map((s, n) => s * (1 - pose.w) + room.pool.table[n] * pose.w);
      }
    }
    if (fk > 0) {
      if (fk >= 1) {
        pose.pos.copy(free.pos);
        pose.quat.copy(free.quat);
        pose.fov = free.fov;
        pose.sx = 0;                                                     // walk mode's lens is centred: the fit's shift
        pose.sy = 0;                                                     // eases out with the hand-over (blend())
      } else blend(pose, free, fk, pose);
      if (room.pool) {
        if (freeScores?.room !== room) freeScores = { room, scores: room.pool.walkScores(free) };
        scores = fk >= 1 || !scores ? freeScores.scores : scores.map((s, n) => s * (1 - fk) + freeScores.scores[n] * fk);
      }
    }
    let busy = false;
    if (room.pool && scores) {
      busy = fillPool(room.pool, scores, Math.min(0.05, Math.max(0, (now - poolClock) / 1000)), poolInstant);
      poolInstant = false;
    }
    // The door's still (hang()): whole on the page, gone in walk mode once the town stands behind it.
    if (room.door) {
      const d = room.door;
      const step = Math.min(0.05, Math.max(0, (now - poolClock) / 1000)) / DOOR_FADE_S;
      const open = fk > 0 && !!room.annex;
      d.k = open ? Math.max(1 - fk, d.k - step) : room.annex ? 1 : Math.min(1, d.k + step);
      d.fade(smooth(d.k));
      if (d.k !== (open ? 0 : 1)) busy = true;
    }
    poolClock = now;
    camera.near = NEAR;
    if (room.annex && fk > 0 && pose.pos.z > DOOR_Z) camera.near = NEAR_OUT;
    const { w, h } = size();
    const aspect = w / h;
    camera.aspect = aspect;
    const wide = aspect >= 1 && aspect < BOARD_ASPECT
      ? (Math.atan(Math.tan((pose.fov * Math.PI) / 360) * (BOARD_ASPECT / aspect)) * 360) / Math.PI
      : pose.fov;
    // A fitted pose's field is already this screen's (fit()); walk mode and the stills keep the
    // boards' horizontal field, eased in with walk mode. The lens shift goes with the rail's pose.
    camera.fov = room.fitted && named === null ? pose.fov + (wide - pose.fov) * fk : wide;
    const sx = named === null ? pose.sx ?? 0 : 0;
    const sy = named === null ? pose.sy ?? 0 : 0;
    if (sx || sy) camera.setViewOffset(w, h, (-sx * w) / 2, (sy * h) / 2, w, h);
    else if (camera.view?.enabled) camera.clearViewOffset();
    camera.position.copy(pose.pos);
    camera.quaternion.copy(pose.quat);
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld(true);
    // The town chooses its pieces by the camera this frame is drawn with: asked before it was set, whoever turned quickly had a strip at the edge of the picture without paving, line or tree for a frame.
    if (room.annex) {
      room.annex.place({ eye: pose.pos, walking: fk > 0, camera, held: room.pool?.held.point ?? [], lampOf: (h) => room.pool.data[h.i]?.lamp });
      camera.updateProjectionMatrix();                               // it may have brought the near plane closer
    }
    // Walking, the room is lit to be walked: the fill comes up and the visitor carries a light, both
    // eased in and out with walk mode's hand-over. The document's room is as it was.
    const L = room.palette.light;
    room.walkLight.hemi.intensity = L.hemi * (1 + (L.walkFill - 1) * fk);
    room.walkLight.lantern.intensity = L.lantern * fk * (free?.lamp ?? 1);  // walk.js dims it by a near wall
    // It stands over the eye and a step behind it (lanternBack): held at the eye itself it burnt out
    // whatever stone the visitor stood against.
    const lamp = room.walkLight.lantern.position;
    camera.getWorldDirection(lamp);
    lamp.y = 0;
    lamp.normalize().multiplyScalar(-L.lanternBack).add(pose.pos);
    lamp.y += 0.35;
    const still = !moving && !busy && !tweens.size;
    // How far into the move under way the camera has turned, from where it set out (0) to where it
    // goes (1). A change waits for 0.35; one a long frame carried past the middle is made on the
    // next frame of the same move, and one still waiting when a move ends on the next move's first.
    const prog = direct || railDest() > rail ? pose.w : 1 - pose.w;
    const move = direct ? -1 : railTo >= rail ? Math.floor(rail) : Math.ceil(rail) - 1;
    for (const h of room.docHide) {
      const want = named !== null || h.at < 0 || (fk > 0 ? fk > 0.5 : !(hides(h.at) || h.also.some(hides)));
      if (h.object.visible === want) continue;
      // Out of the frame (or a few pixels small); else from a third of the way into the move, or on
      // the next move; at rest only if the camera never got that far.
      if (h.waitMove == null && moving) h.waitMove = move;
      const late = moving && (prog > 0.35 || (h.waitMove != null && h.waitMove !== move));
      if (fk > 0 || named !== null || still || !inView(h) || late) {     // walk mode and the stills keep the old cut
        h.waitMove = null;
        if (import.meta.env.DEV && fk === 0 && named === null && still && inView(h)) cuts.atRest.push(h.at + (want ? '+' : '-') + '@' + rail.toFixed(2));
        h.object.visible = want;
      } else busy = true;
    }
    return busy;
  }

  function draw(now = performance.now()) {
    frameReq = 0;
    if (lost || disposed || failed || !room) return;
    try {
      let driven = false;
      for (const d of drivers) if (d(now)) driven = true;
      if (advance(now) && room.mode === 'day') renderer.shadowMap.needsUpdate = true;  // the card casts the sun's one shadow and may be moving
      const moving = stepRail(now);
      if (place(now, moving) || moving) driven = true;
      if (held) {                                                      // the held picture is over all of it: the thread and the card are the coming register's
        for (const work of dots.splice(0)) work();
        if (tweens.size || driven) request();
        return;
      }
      const turned = sharpen(now);
      if (!room.mirror.done) room.mirror.take();
      room.mirror.place(camera.position);
      for (const work of dots.splice(0)) work();
      if (turned) cost.begin();
      const part = drawnAt / topRatio();
      if (part < 1) easel.share(part);
      renderer.render(room.scene, camera);
      last = { calls: renderer.info.render.calls, triangles: renderer.info.render.triangles };
      if (part < 1) easel.spread();
      room.glow.render();
      if (turned) {
        const drawn = drawnAt;
        cost.end((at, ms, script) => steady.took(at, ms, drawn, script));
      }
      frames += 1;
      emit('frame', last);
      if (tweens.size || driven || steady.owed) request();
    } catch (e) {
      fail(e);
    }
  }
  // The resolution follows the frames (steady.js), for who walks: the page's own room, the way in, the door and all that is still being built are drawn
  // whole. The canvas keeps its size: fewer pixels are drawn in its corner and laid over the whole (createEasel()). True: this frame is one of a move, and is timed.
  const steady = createSteady();
  const cost = clock(renderer.getContext());
  const easel = createEasel(renderer, { THREE, FullScreenQuad: rig.FullScreenQuad });
  let drawnAt = 0;                                                   // the ratio in use; 0: to be set
  const eye = { pos: new THREE.Vector3(), quat: new THREE.Quaternion(), fov: 0, at: 0 };
  let steadyRoom = null;
  function sharpen(now) {
    // The last of a stride dies away over a second, too slow to see: that is standing.
    const s = Math.max(1e-3, (now - eye.at) / 1000);
    const moved = eye.pos.distanceTo(camera.position) > 0.08 * s || eye.quat.angleTo(camera.quaternion) > 0.01 * s || Math.abs(eye.fov - camera.fov) > 2 * s;
    eye.at = now;
    eye.pos.copy(camera.position);
    eye.quat.copy(camera.quaternion);
    eye.fov = camera.fov;
    const door = !!room.annex && room.door?.k > 0;
    const free = steadyRoom === room && freeTo === 1 && freeK === 1 && named === null && !door && room.mirror.done && stood(room) && !furnishing.size && !Object.keys(building).length;
    if ((free || steady.held) && steady.steps > 1) easel.ask();
    steadyRoom = room;
    const html = document.documentElement;
    const reads = steady.steps > 1 && (html.hasAttribute('data-walk-panel') || html.getAttribute('data-match') === 'open' || !!document.querySelector(OPEN_MODAL));
    const ratio = steady.next(now, moved, free, reads);
    sharp(easel.ready ? ratio : topRatio());
    return moved && free && !reads && !steady.held;
  }
  // Whether the last of the town's districts is in: until then no frame is a measure.
  const stood = (r) => !r.annex || (r.whole ||= !Object.values(r.annex.village?.waiting?.() ?? {}).some((n) => n > 0));
  function sharp(ratio) {
    if (drawnAt === ratio) return;
    dotsTo(room?.scene, ratio / topRatio());
    drawnAt = ratio;
  }
  const topRatio = () => renderer.getPixelRatio();                     // the canvas's own, as resize() set it

  const request = () => {
    if (!frameReq && !disposed) frameReq = requestAnimationFrame(draw);
  };

  // Work that leaves its mark on the canvas, done in the room's next frame, before it is drawn. It had a frame of its own, and a visitor who looked round while the
  // town was built waited for twice as many. A page that is not seen has no frames: there it is done at once.
  const dots = [];
  const inFrame = (work) => new Promise((go, stop) => {
    const run = () => {
      try {
        go(work());
      } catch (e) {
        stop(e);
      }
    };
    if (document.visibilityState !== 'visible' || lost || disposed || !room) return void run();
    dots.push(run);
    setTimeout(() => {
      const i = dots.indexOf(run);
      if (i < 0) return;
      dots.splice(i, 1);
      run();
      draw();
    }, 1500);
    request();
  });

  function resize() {
    if (disposed) return;
    sized = { w: Math.max(1, host.clientWidth), h: Math.max(1, host.clientHeight) };
    const { w, h } = sized;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, MAX_PIXEL_RATIO));
    renderer.setSize(w, h, false);
    steady.screen(topRatio(), performance.now());
    drawnAt = 0;
    sharp(topRatio());
    fitGen += 1;
    request();
  }

  // The world sleeps. A tab nobody has touched for SLEEP_S draws nothing: the breath, the town's people and its water stop where they are, and go
  // on from there at the next touch, so nothing jumps. slept: the milliseconds slept so far, which what moves by the clock leaves out.
  let slept = 0;
  let sleptAt = 0;                                                     // since when, while it sleeps
  let sleepTimer = 0;
  let touchedAt = performance.now();
  function rest() {
    clearTimeout(sleepTimer);
    if (!SLEEP_S || disposed) return;
    const left = SLEEP_S * 1000 - (performance.now() - touchedAt);
    if (left > 0) {
      sleepTimer = setTimeout(rest, left + 20);
      return;
    }
    sleptAt = performance.now();
    breathing();
  }
  function touch() {
    touchedAt = performance.now();
    if (!sleptAt) return;
    slept += touchedAt - sleptAt;
    sleptAt = 0;
    rest();
    breathing();
    request();
  }
  for (const type of TOUCHES) window.addEventListener(type, touch, { passive: true, capture: true });
  rest();

  // The breath: colour only, a sine over BREATH.period, drawn at BREATH.fps while the tab is
  // visible, the canvas on screen and the world awake; nothing else in the room moves by itself.
  function breathe(now) {
    if (!room) return;
    const k = 1 + BREATH.depth * Math.sin((2 * Math.PI * now) / BREATH.period);
    for (const b of room.breath) {
      if (b.color) b.material.color.copy(b.color).multiplyScalar(k);
      else b.material.opacity = b.opacity * k;
    }
  }
  function breathing() {
    const should = !disposed && !lost && !failed && onScreen && !sleptAt && document.visibilityState === 'visible';
    if (should && !breathTimer) {
      breathTimer = setInterval(() => { breathe(performance.now() - slept); request(); }, 1000 / BREATH.fps);
    } else if (!should && breathTimer) {
      clearInterval(breathTimer);
      breathTimer = 0;
    }
  }

  const ro = new ResizeObserver(resize);
  ro.observe(host);
  const io = new IntersectionObserver((entries) => {
    onScreen = entries.some((e) => e.isIntersecting);
    breathing();
  });
  io.observe(canvas);
  document.addEventListener('visibilitychange', breathing);

  // Whether the graphics context is gone, or turns out to be within LOST_MS: until the page is told, all that is asked of it fails without a word.
  async function contextWent() {
    const gen = generation;
    const gl = renderer.getContext();
    if (!lost && !gl.isContextLost()) await new Promise((go) => setTimeout(go, LOST_MS));
    // Gone, and the page not told yet: whoever asks goes by what onLost() leaves, so they wait for it.
    while (!lost && !disposed && gen === generation && gl.isContextLost()) await new Promise((go) => setTimeout(go, 10));
    return lost || gen !== generation || renderer.getContext().isContextLost();
  }
  // Resolves with the room once it stands again after a loss, or with null when it will not.
  const waiting = new Set();
  const standsAgain = () => new Promise((go) => waiting.add(go));
  const stands = (r) => { for (const go of waiting) go(r); waiting.clear(); };
  listeners.error.add(() => stands(null));

  // Context loss: every room is freed at once, while the context is lost and its delete calls are
  // no-ops (freed after the restore, three would delete the old context's objects on the new
  // one). On restore three has rebuilt its own GL state, so the current register is built again
  // from scratch and drawn; a build that was under way when the context went is dropped.
  let generation = 0;
  const onLost = (e) => {
    e.preventDefault();
    lost = true;
    // Browsers can leave a lost context unrestored. Release the split column
    // and return keyboard focus to the page in that case.
    clearTimeout(recoveryTimer);
    recoveryTimer = setTimeout(() => {
      if (lost && !disposed) fail(new Error('WebGL context did not recover'));
    }, 4000);
    generation += 1;
    cost.stop(true);
    easel.drop();
    breathing();
    for (const r of Object.values(rooms)) disposeRoom(r);
    for (const m of Object.keys(rooms)) delete rooms[m];
    for (const m of Object.keys(building)) delete building[m];
    releaseKept();                                                     // the programs went with the context
    room = null;
  };
  const onRestored = () => {
    clearTimeout(recoveryTimer);
    lost = false;
    held = false;
    for (const a of fade.getAnimations()) a.cancel();                  // a switch cut off by the loss leaves no held frame over the room
    fading = null;
    fade.style.opacity = '0';
    roomFor(wanted, { town: true }).then((r) => {
      if (!r || disposed || lost) return;
      applyRoom(r);
      draw();
      breathing();
      hung(r);
      stands(r);
    }).catch(fail);
  };
  canvas.addEventListener('webglcontextlost', onLost);
  canvas.addEventListener('webglcontextrestored', onRestored);

  // How a build beside the page gives it the thread: once its slice (pace.js) has run, it waits for idle time
  // while it is built ahead (prepare), and for one turn of the event loop once a switch wants it.
  function pacer(urgent) {
    const pace = { urgent };
    const wanted = new Promise((go) => { pace.want = () => { pace.urgent = true; go(); }; });      // hurry(): whoever waits goes on at once
    pace.wait = (ms) => Promise.race([wanted, new Promise((go) => setTimeout(go, ms))]);
    pace.yield = pacing(() => (!room ? turn() : pace.urgent || !window.requestIdleCallback ? later() : new Promise((go) => window.requestIdleCallback(go, { timeout: 100 }))), () => pace.urgent);
    return pace;
  }

  // Build a register, once. One for a switch (warm) is also made ready for the screen (warm())
  // before it resolves, in slices between the page's frames: at idle times when built ahead
  // (ahead), at once when a switch wants it. A switch that finds it on the way hurries it. Resolves
  // null when the context was lost or the engine disposed while it built.
  // The annex: what stands outside the door, built by make (village/index.js) into a register for walk
  // mode alone, so the page without it carries none of it. make(ctx) resolves
  //   { group, lights, place({ eye, walking, camera, held, lampOf }), dispose() }      ctx.prime(root): resolves once root can be drawn without a wait; ctx.link(root): once its programs are linked, which holds nothing up; ctx.held(): a still picture covers the canvas, as at a switch of the register
  // ctx.early(root): the card begins on root's programs now, and make goes on. ctx.hush(): awaited before what holds the card
  // group joins the scene; lights ([{ name, color, candela, distance, pos }]) join the pool's points,
  // scored only while walking; place() runs with every placed frame, before it is drawn (held: the
  // pool's point slots, each { i, level }; lampOf(one): which of lights it carries); dispose() frees what the scene's
  // traversal does not reach. A register that is on screen gets it compiled and uploaded first.
  // Built ahead (annex(make, { ahead })): with the visitor still on the page, at its idle times; hurry() is for when they come.
  let annexOf = null;
  let aheadMake = null;                                               // annexOf stays null meanwhile, so that a switch of the page's register does not wait for a town
  const furnishing = new Set();                                       // the paces of the annexes on their way
  let keen = false;                                                   // hurry() was called for the one being built ahead, perhaps before it began
  let come = false;                                                   // and the visitor walks: a town whose chunk comes after them is theirs from the first, or a switch out there would bring a register without one
  function furnish(r, pace, ahead = null) {
    const make = ahead ?? annexOf;
    if (!make || r.annex) return Promise.resolve();
    const gen = generation;
    if (r.furnishing) return r.furnishing;
    if (pace) furnishing.add(pace);
    r.furnishing = (async () => {
      const gone = () => disposed || lost || gen !== generation || r.freed || (!!ahead && !freeTo && room !== r) || (!!freeTo && wanted !== r.mode && !nearTown());   // the last: a town for the register that is being left
      // For what the annex builds later, with a visitor out there: root's programs made off the thread and a dot drawn with each, before any of it is shown.
      const link = async (root) => { if (!gone()) await renderer.compileAsync(root, camera, r.scene); };      // the first half of that alone
      const prime = async (root) => {
        if (gone()) return;
        await renderer.compileAsync(root, camera, r.scene);
        const own = pacer(true);
        for (const program of gone() ? [] : [...renderer.info.programs]) {
          program.getUniforms();
          await own.yield();
          if (gone()) return;
        }
        if ((room === r && freeTo) || held) await primed(renderer, root, r.scene, own.yield, (work) => (room === r ? inFrame(work) : work()));
      };
      // On a first visit a dot can hold the card, and all that moves on the page with it, for half a second. Ahead of the walk each waits
      // until the visitor's hands are off the page; one who comes to walk, or reaches for the button, waits for none.
      // And not in the page's first moment, when the room fades in and draws what it has not drawn before.
      const since = performance.now();
      const careful = () => !gone() && !!ahead && !pace.urgent && !freeTo;
      const still = async (sure = true) => {
        while (careful()) {
          const left = HANDS_OFF_MS - (performance.now() - Math.max(sure ? touchedAt : 0, since));
          if (left <= 0) return true;
          await pace.wait(Math.min(left + 10, 200));
        }
        return false;
      };
      const shown = (work) => (room === r ? inFrame(work) : work());
      // What the annex knows it will draw before it has built it: its programs asked for at once and a dot drawn with each as it is done, one root after
      // another, while the build goes on.
      let begun = Promise.resolve();
      const early = (root) => {
        if (gone() || rooms[r.mode] !== r) return;
        const asked = ahead ? still(false).then(() => gone() || ask(renderer, root, r.scene)) : ask(renderer, root, r.scene);
        begun = begun.then(() => asked).then(() => (!gone() && room === r && (freeTo || ahead) ? primed(renderer, root, r.scene, pace?.yield, shown, still) : null)).catch(() => {});      // what fails here is asked for again below
      };
      // And once the card is done with what was asked of it before, whoever waits: what is handed to it meanwhile holds the page's thread until it is, all of it in one stop.
      const hush = async () => {
        await begun;
        return still();
      };
      if (gone()) return;
      const annex = await make({ early, THREE, rig, renderer, palette: r.palette, mode: r.mode, scene: r.scene, content, sun: sunDir(r.mode === 'day' ? hour : DEFAULT_HOUR), yieldEach: pace?.yield, hush, link, prime, held: () => held });
      await begun;
      if (rooms[r.mode] === r && !gone()) {
        for (const part of [...annex.group.children]) {
          ask(renderer, part, r.scene);
          await pace?.yield();
          if (gone()) break;
        }
        if (!gone()) await renderer.compileAsync(annex.group, camera, r.scene);
        for (const program of gone() ? [] : [...renderer.info.programs]) {
          program.getUniforms();
          await pace?.yield();
          if (gone()) break;
        }
        // The big ones, a second and a half of the card's between them, go one at a time, each after a rest of its own: nobody has touched the page for a
        // while, nor has the one before held it up. Who comes to walk sooner has what is left at once.
        const rest = async () => {
          const from = performance.now();
          while (careful()) {
            const left = REST_MS - (performance.now() - Math.max(touchedAt, from));
            if (left <= 0) return true;
            await pace.wait(Math.min(left + 10, 200));
          }
          return false;
        };
        if (!gone() && room === r && (freeTo || ahead)) await primed(renderer, annex.group, r.scene, pace?.yield, shown, still, rest);
      }
      if (gone()) {
        annex.dispose();
        return;
      }
      if (r.pool) {
        const more = [];
        for (const l of annex.lights) {
          const here = r.pool.data.find((d) => d.out && d.pos.distanceTo(l.pos) < 0.01);
          if (here) here.lamp = l;                                     // one of PORCH: it goes on burning
          else more.push(outside(l.color, l.candela, l.distance, l.pos, l));
        }
        r.pool.data.push(...more);
        for (const s of [...r.pool.rail, ...Object.values(r.pool.named), r.pool.edu, r.pool.table]) s.push(...more.map(() => 0));
      }
      r.annex = annex;
      r.scene.add(annex.group);
      performance.mark('walk:town');                                    // for scripts/measure-walk.mjs, which has no other way to know on a build
      freeScores = null;
      request();
    })().catch(async (e) => {
      if (disposed || gen !== generation || await contextWent()) return;
      console.warn('world: the village did not build', e);             // the room goes on without it, its door on the sky
      annexOf = null;
    }).finally(() => {
      r.furnishing = null;
      furnishing.delete(pace);
    });
    return r.furnishing;
  }

  // Something crosses the oculus once at each switch (flight.js, its own chunk): a flock, or the dragon. Never under
  // reduced motion.
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  let flight = null;
  let flights = 0;
  listeners.mode.add(async () => {
    const mine = ++flights;
    flight?.();
    flight = null;
    if (calm.matches) return;
    try {
      const { fly } = await import('./flight.js');
      const r = room;
      const gone = () => mine !== flights || r !== room || !r || disposed || lost;
      if (gone()) return;
      const stop = await fly({ THREE, rig, renderer, camera, room: r, sun: sunDir(hour), tween, gone });
      if (gone()) stop();
      else flight = stop;
    } catch (e) {
      console.warn('world: nothing flew', e);
    }
  });

  // What the south door shows until the town stands there (doorway.js, a chunk and one still a register,
  // fetched once the room is up): r.door, { k, fade }, k how much of it shows (place()). Without it the door is on the sky.
  async function hang(r) {
    const { openDoor } = await import('./doorway.js');
    const door = await openDoor({ THREE, renderer, camera, scene: r.scene, mode: r.mode, url: import.meta.env.BASE_URL + 'world/door-' + r.mode + '.webp', gone: () => r.freed || lost || disposed });
    if (!door) return;
    door.k = 0;
    r.door = door;
    request();
  }
  const hung = (r) => hang(r).catch((e) => console.warn('world: the door shows the sky', e));

  // A register for a switch waits for its town only where the visitor would miss it: outdoors, or on the way to the door. From anywhere else in the
  // room it is shown as soon as it is ready, and the town is built into it behind the shut door (walk.js, on 'mode').
  // Outdoors is what walk mode says it is (out): the town lies all round the rotunda, and the gallery is over the room.
  const nearTown = () => freeTo === 1 && !!free && (free.out || free.pos.z > TOWN_FROM);
  const building = {};
  function roomFor(m, { warm: ready = false, ahead = false, first = false, town = nearTown() } = {}) {
    if (town && rooms[m] && annexOf && !rooms[m].annex) return furnish(rooms[m], pacer(!ahead)).then(() => rooms[m] ?? null);
    if (rooms[m]) return Promise.resolve(rooms[m]);
    if (building[m]) {
      if (!ahead && building[m].pace) building[m].pace.urgent = true;
      return building[m].job;
    }
    const gen = generation;
    const pace = ready ? pacer(!ahead) : null;
    const job = (async () => {
      if (pace) await new Promise((go) => setTimeout(go, 0));           // not in the task that asked: a click's page paints first
      await Promise.all([loadFaces(), rig.loadStone(), rig.loadShade(), loadGround()]);
      const r = await buildRoom(renderer, m, { hour, state, yieldEach: pace?.yield, lightPool, tween, first });
      if (disposed || lost || gen !== generation) return null;          // dropped unfreed: its objects may belong to a lost context
      if (annexOf && (town || nearTown())) await furnish(r, pace);
      if (pace && !first) await Promise.race([hung(r), new Promise((go) => setTimeout(go, DOOR_WAIT_MS))]);
      if (disposed || lost || gen !== generation) return null;
      if (pace && !(await warm(r, pace, gen, first))) return null;
      rooms[m] = r;
      trim();                                                           // built ahead for a visitor who has since gone
      return rooms[m] ?? null;
    })().finally(() => { if (building[m]?.job === job) delete building[m]; });
    building[m] = { job, pace };
    return job;
  }

  // Every texture a register holds, uploaded now: the doc camera sees most of the room only as the
  // page scrolls, and a texture uploaded on first sight stalls that frame.
  function texturesOf(r) {
    const out = new Set();
    r.scene.traverse((o) => {
      const mats = Array.isArray(o.material) ? o.material : o.material ? [o.material] : [];
      for (const m of mats) for (const v of Object.values(m)) if (v?.isTexture) out.add(v);
    });
    return out;
  }
  // A register made ready before it is shown, so its first frame on screen compiles, links and
  // uploads nothing. Each step gives the page the thread (pace) between stations, programs and
  // textures:
  //   - its programs compiled for the screen, station by station (the lights' group with the rest);
  //   - each program's first use: its link status and uniforms read back, which waits for the GPU
  //     process to finish compiling it (the step that blocks; for programs kept from an earlier
  //     register of the same mode it is already done);
  //   - its textures uploaded;
  //   - one frame of it drawn to the screen for its shadow maps and its glow's programs, and the
  //     register on screen drawn over it in the same task, so that frame is never shown. Drawn to a
  //     render target instead, three would compile every material a second time, for a target's
  //     tone mapping and colour space, and leave the screen's programs to the switch.
  // False when the context went or the engine was disposed meanwhile.
  async function warm(r, pace, gen, first) {
    const gone = () => disposed || lost || gen !== generation;
    place();
    for (const child of r.scene.children) {
      if (child.getObjectByProperty('isLight', true)) continue;
      renderer.compile(child, camera, r.scene);
      await pace.yield();
      if (gone()) return false;
    }
    await renderer.compileAsync(r.scene, camera);
    if (gone()) return false;
    for (const program of [...renderer.info.programs]) {
      program.getUniforms();
      await pace.yield();
      if (gone()) return false;
    }
    for (const t of texturesOf(r)) {
      renderer.initTexture(t);
      await pace.yield();
      if (gone()) return false;
    }
    if (first) return true;                                            // nothing is on the screen yet: the page's first frame draws the rest
    const pending = renderer.shadowMap.needsUpdate;
    renderer.shadowMap.needsUpdate = true;
    sharp(topRatio());
    if (!r.mirror.done) r.mirror.take();
    renderer.render(r.scene, camera);
    r.glow.render();
    renderer.shadowMap.needsUpdate = pending;
    r.shadowsReady = true;
    draw();
    return !gone();
  }

  // Shader programs outlive the register that compiled them. three frees a program once the last
  // material using it is disposed, and a register built again would compile and link every one of
  // them anew: most of a switch's stall. So a freed register's materials are kept, undisposed and
  // without their textures, one set per mode, until a register of that mode is freed again (the
  // new set holds every program the old one did). Geometry, textures, shadow maps, the environment
  // and the glow's targets go as before; what stays is the programs, small beside them.
  const kept = { night: new Set(), day: new Set() };
  function release(r) {
    const keep = new Set();
    disposeRoom(r, keep);
    for (const m of kept[r.mode]) if (!keep.has(m)) m.dispose();
    kept[r.mode] = keep;
  }
  function releaseKept() {
    for (const set of Object.values(kept)) {
      for (const m of set) m.dispose();
      set.clear();
    }
  }
  // Only the register on screen, and one a switch is bringing up, stay in memory (each holds
  // hundreds of megabytes of textures), except while the visitor is likely to switch: until HOLD_MS
  // after they last reached for the switch (prepare), the other register stays too.
  let holdTimer = 0;
  function trim() {
    if (holdTimer || disposed || lost) return;
    for (const m of Object.keys(rooms)) {
      if (rooms[m] === room || m === wanted) continue;
      release(rooms[m]);
      delete rooms[m];
    }
  }

  // The crossfade: the outgoing frame, held on the fade canvas, goes from opacity 1 to 0 on the
  // clock of follow (the page's colour transition) with its duration and easing, so the room and the
  // text over it are at the same point of the switch on every frame. The fade canvas stays opaque
  // until the other register is drawn and follow's start is known (its first frame). Without follow,
  // FADE_EASE over FADE_MS from the call.
  let fading = null;
  let held = false;                                                    // the fade canvas is opaque: nothing under it is drawn
  let switchJob = null;                                                // the crossfade under way, for whoever waits for the register it brings (annex())
  let switching = null;                                                // the mode a setMode is bringing up
  async function setMode(next, follow = null) {
    if (next !== 'night' && next !== 'day') throw new Error('world: no mode ' + JSON.stringify(next));
    wanted = next;
    if (room?.mode === next) {
      if (switching) {                                                 // switched back before the other register came up
        held = false;
        draw();
        for (const a of fade.getAnimations()) a.cancel();
        fading = null;
        fade.style.opacity = '0';
        switching = null;
        trim();
      }
      return;
    }
    if (switching === next) return;                                    // the theme observer and the storage event both call
    switching = next;
    const job = crossfade(next, follow);
    switchJob = job;
    try {
      await job;
    } finally {
      if (switching === next) switching = null;
      if (switchJob === job) switchJob = null;
    }
  }
  async function crossfade(next, follow) {
    const start = document.timeline.currentTime;
    // The outgoing frame, held on the fade canvas while the other register comes up under it.
    if (room && !lost) {
      place();
      sharp(topRatio());
      renderer.render(room.scene, camera);
      room.glow.render();
      fade.width = canvas.width;
      fade.height = canvas.height;
      fade.getContext('2d').drawImage(canvas, 0, 0);
      for (const a of fade.getAnimations()) a.cancel();
      fading = null;
      fade.style.transition = 'none';
      fade.style.filter = 'none';
      fade.style.opacity = '1';
      held = true;
      if (next === 'night') {
        fade.getBoundingClientRect();                                  // from the picture as it was
        fade.style.transition = `filter ${DUSK_MS}ms ease-out`;
        fade.style.filter = DUSK;
      }
    }
    const r = await roomFor(next, { warm: true });
    while (r && !r.freed && annexOf && !r.annex && nearTown() && !disposed && !lost && wanted === next) await furnish(r, pacer(true));      // they went out while it was built
    // Drawn on the page's next frame, the first of its own transition, not in the task of the click.
    if (r && !disposed && !lost && wanted === next && document.visibilityState === 'visible') await new Promise((go) => requestAnimationFrame(go));
    if (!r || r.freed || disposed || lost || wanted !== next) {         // freed: switched away and back meanwhile, and a later switch brings the one that took its place
      if (!disposed && !lost) trim();
      if (lost) {
        held = false;
        for (const a of fade.getAnimations()) a.cancel();
        fading = null;
        fade.style.opacity = '0';
      }
      return;
    }
    held = false;
    applyRoom(r);
    draw();
    const timing = follow?.effect?.getTiming?.();
    const duration = typeof timing?.duration === 'number' ? timing.duration : FADE_MS;
    const easing = timing?.easing ?? FADE_EASE;
    for (const a of fade.getAnimations()) a.cancel();
    const anim = fade.animate([{ opacity: 1 }, { opacity: 0 }], { duration, easing, fill: 'forwards' });
    fading = anim;
    // A register built at the switch can come up after most of the page's transition has run: the
    // fade then starts late rather than skip to its end (at most a quarter is skipped).
    const notBefore = () => document.timeline.currentTime - duration / 4;
    if (!follow) anim.startTime = Math.max(start, notBefore());
    else {
      anim.pause();                                                    // opaque until follow's start is known
      await follow.ready.catch(() => null);                            // a CSS transition's start resolves on its first frame
      if (fading === anim) anim.startTime = Math.max(follow.startTime ?? -Infinity, notBefore());
    }
    anim.finished
      .then(() => {
        if (fading !== anim) return;
        fade.style.opacity = '0';
        anim.cancel();
        fading = null;
        fade.width = 1;                                                // its full-size bitmap is not needed until the next switch
        fade.height = 1;
        trim();                                                        // the outgoing register was only a picture on the fade canvas
      })
      .catch(() => {});
    emit('mode', next);
  }

  // The first register, then the first frame.
  try {
    resize();
    const r = await roomFor(mode, { warm: true, first: true }) ?? (lost && !failed ? await standsAgain() : null);
    if (failed) throw failed;
    if (!r) throw new Error('world: the context was lost while the room was built');
    applyRoom(r);
    // What the floor shows of the room, lit as the first frame lights it, and that frame, in a task each.
    place();
    r.mirror.take();
    await turn();
    if (disposed || lost) throw new Error('world: the context was lost before the first frame');
    draw();
    // A shader that failed while the room was built, or a first frame that threw, was caught by
    // fail() before anyone could listen: the engine is not to be.
    if (failed) throw failed;
    hung(r);
  } catch (e) {
    dispose();
    throw e;
  }
  breathing();

  function dispose() {
    if (disposed) return;
    disposed = true;
    clearTimeout(recoveryTimer);
    if (frameReq) cancelAnimationFrame(frameReq);
    if (breathTimer) clearInterval(breathTimer);
    clearTimeout(sleepTimer);
    cost.stop();
    easel.drop();
    for (const type of TOUCHES) window.removeEventListener(type, touch, { capture: true });
    fading?.cancel();
    tweens.clear();
    drivers.clear();
    ro.disconnect();
    io.disconnect();
    document.removeEventListener('visibilitychange', breathing);
    canvas.removeEventListener('webglcontextlost', onLost);
    canvas.removeEventListener('webglcontextrestored', onRestored);
    clearTimeout(holdTimer);
    for (const r of Object.values(rooms)) disposeRoom(r);
    releaseKept();
    renderer.dispose();
    canvas.remove();
    fade.remove();
    stands(null);
    for (const set of Object.values(listeners)) set.clear();
  }

  return {
    canvas,
    setMode,
    // The room side of the screen (SPEC Phase 8), measured by the page: { sections: [region | null,
    // ...] in SECTIONS order, table: region | null }, each { x0, y0, x1, y1 } in fractions of the
    // canvas, y down; null where the page has no split layout. The rail's poses are fitted to them.
    setRegions(next) {
      const key = JSON.stringify(next ?? null);
      if (key === regionsKey) return;
      regionsKey = key;
      regions = next ?? null;
      fitGen += 1;
      request();
    },
    // The visitor is reaching for the register switch (the pointer on it, a press, keyboard focus):
    // the other register is built now, at idle times, and kept until HOLD_MS after the last call.
    prepare() {
      if (disposed || lost || failed || !room) return;
      if (!calm.matches) import('./flight.js').catch(() => {});         // there by the switch
      clearTimeout(holdTimer);
      holdTimer = setTimeout(() => {
        holdTimer = 0;
        trim();
      }, HOLD_MS);
      roomFor(wanted === 'night' ? 'day' : 'night', { warm: true, ahead: true }).catch(fail);
    },
    // The register switch's wipe (modeWipe.js): a view transition snapshots the page with the room
    // in it, so the room must be in the new register, drawn, before its update callback returns.
    // Only a register prepare() has already built and warmed can be; any other switch crossfades.
    ready(next) {
      return !disposed && !lost && !failed && !!room && room.mode !== next && !!rooms[next] && (!annexOf || !!rooms[next].annex || !nearTown()) && switching === null;
    },
    swap(next) {
      if (!this.ready(next)) return false;
      wanted = next;
      for (const a of fade.getAnimations()) a.cancel();
      fading = null;
      fade.style.opacity = '0';
      applyRoom(rooms[next]);
      draw();
      emit('mode', next);
      trim();
      return true;
    },
    setRail(t) {
      named = null;
      if (!placed || freeTo === 1 || freeK > 0) {                        // the first place, and under walk mode's view: at once
        placed = true;
        rail = railTo = t;
        railVel = 0;
        direct = null;
        request();
        return;
      }
      if (t === railTo) return;
      const now = performance.now();
      const rest = !direct && rail === railTo;
      if (rest) railClock = now - 1000 / 60;                           // from rest: the first step is one frame long
      railTo = t;
      if (rest && Math.abs(t - rail) > JUMP_GAP && room) jumpFrom(now);  // a page moved this far at once, from rest, is a jump
      request();
    },
    // A jump the page asked for (a nav link, a hash): one move to section t, whatever the scroll
    // does on its way there; setRail then moves the destination with the page.
    jump(t) {
      named = null;
      if (!placed || freeTo === 1 || freeK > 0 || !room) return this.setRail(t);
      railTo = t;
      if (Math.abs(t - rail) < SETTLED && !direct) return;
      jumpFrom(performance.now());
      request();
    },
    setSection(id, progress = 0) {
      const i = SECTIONS.findIndex((s) => s.id === id);
      if (i < 0) throw new Error('world: no section ' + JSON.stringify(id));
      this.setRail(i + Math.min(1, Math.max(0, progress)));
    },
    setPose(name) {
      if (!POSES[name]) throw new Error('world: no pose ' + JSON.stringify(name));
      named = name;
      request();
    },
    setState(station, next) {
      state[station] = next ?? {};
      if (station === 'resume') follow(next?.view === 'education' ? 1 : 0);
      if (station === 'table') seat(next?.open === true ? 1 : 0);
      if (room && !lost) feed(room, station);
      request();
    },
    setSnapshot(all) {
      for (const [station, next] of Object.entries(all ?? {})) this.setState(station, next);
    },
    setView(next, ms = 0) {
      touch();
      if (next) {
        free ??= { pos: new THREE.Vector3(), quat: new THREE.Quaternion(), fov: 50 };
        free.pos.copy(next.pos);
        free.quat.copy(next.quat);
        free.fov = next.fov ?? free.fov;
        free.lamp = next.lamp ?? 1;
        free.out = next.out ?? next.pos.z > DOOR_Z;                     // a script that sets a view of its own does not say
        freeScores = null;
      }
      const to = next ? 1 : 0;
      if (to !== freeTo) {
        freeTo = to;
        freeStop?.();
        const from = freeK;
        freeStop = tween(ms, (k) => {
          freeK = from + (to - from) * k;
          if (freeK === 0 && to === 0) free = null;                    // only once handed back: the first step of an
        }, (t) => t);                                                    // entry is k = 0 too, and must keep the view
      }
      request();
    },
    async annex(make, { ahead = false } = {}) {
      aheadMake = ahead ? make : null;
      if (!make) keen = come = false;
      if (!ahead || come) annexOf = make;
      const ours = () => !disposed && (ahead ? aheadMake : annexOf) === make;
      // Asked for while the room is on its way back after a loss: there is nothing to build it into yet.
      if (make && !room && generation && (!(await standsAgain()) || !ours())) return !!room?.annex;
      let tried = null;
      for (;;) {
        const gen = generation;
        if (ahead && room) await furnish(room, pacer(keen), make);
        else if (!ahead && make) await Promise.all(Object.values(rooms).map((r) => furnish(r, pacer(true))));
        // A switch brings, or has brought, another register up without its town: that one's now.
        if (gen === generation && make && !ahead && switchJob) {
          await switchJob.catch(() => {});
          if (ours() && room && !room.annex) continue;
        } else if (gen === generation && make && !ahead && ours() && room && !room.annex && tried !== room) {
          tried = room;
          continue;
        }
        if (gen === generation || !make || room?.annex) return !!room?.annex;
        // The context went while it was built, and what there was of it: once the room stands again it is built anew.
        if (!room && !(await standsAgain())) return false;
        if (!ours()) return !!room?.annex;
      }
    },
    // The visitor has come while it was being built ahead; or, walks false, is reaching for the button.
    hurry(walks = true) {
      keen = true;
      if (walks) {
        come = true;
        annexOf ??= aheadMake;
      }
      for (const pace of furnishing) pace.want();
    },
    drive(fn) {
      drivers.add(fn);
      request();
      return () => drivers.delete(fn);
    },
    wake: () => request(),
    asleep: () => sleptAt > 0,
    slept: () => slept,
    setInput(next) {
      pointer = { x: next?.x ?? 0, y: next?.y ?? 0 };
      return pointer;
    },
    resize,
    hold(to) {
      steady.hold(to);
      request();
    },
    ratio: () => drawnAt,
    on(event, fn) {
      listeners[event].add(fn);
      if (event === 'error' && failed) queueMicrotask(() => listeners.error.has(fn) && fn(failed));  // a listener that comes late still hears it
      return () => listeners[event].delete(fn);
    },
    stats: () => ({ ...last, frames, mode: room?.mode ?? null }),
    inspect: () => ({ renderer, scene: room?.scene ?? null, camera, groups: room?.groups ?? null, mode: room?.mode ?? null, annex: room?.annex ?? null }),  // the stills script, probes and walk mode
    render: () => draw(),
    dispose,
    // The rail probes (storyboard/qa-rail.mjs): the camera's pose at any place on the rail, and the
    // rail's state. Development only; not in the build.
    ...(import.meta.env.DEV ? {
      probe: {
        poseAt: (t) => { const p = railPoseAt(t, newPose()); return { pos: p.pos.toArray(), quat: p.quat.toArray(), fov: p.fov, target: p.target.toArray(), w: p.w, sx: p.sx, sy: p.sy }; },
        // The lens as last drawn: the projection's off-axis terms (0 for a centred lens), the view
        // offset if one is set, the field, and how far walk mode has taken over (freeK).
        lens: () => ({ e8: camera.projectionMatrix.elements[8], e9: camera.projectionMatrix.elements[9], view: camera.view?.enabled ? [camera.view.offsetX, camera.view.offsetY] : null, fov: camera.fov, freeK }),
        // Each section's subject as world corners (SPEC Phase 8), then the education view's and the
        // table's; whether the poses are fitted, and the regions they were fitted to.
        subjects: () => ({ rail: room.subjects.rail.map((c) => c?.map((v) => v.toArray()) ?? null), edu: room.subjects.edu.map((v) => v.toArray()), table: room.subjects.table.map((v) => v.toArray()), fitted: room.fitted, regions }),
        state: () => ({ tweens: tweens.size, drivers: drivers.size, breath: !!breathTimer, cutsAtRest: cuts.atRest.length, cuts: cuts.atRest.slice(-8), rail, railTo, railVel, direct: direct ? { ms: direct.ms, k: (performance.now() - direct.start) / direct.ms } : null, hidden: room?.docHide.map((h) => ({ at: h.at, visible: h.object.visible })) ?? [], pool: room?.pool?.key ?? null, frames }),
        sections: SECTIONS.map((s) => s.id),
        // A jump's path from rail place i to rail place j, at u (the engine eases u in time); lock
        // carries the way round from one call to the next, as a jump does frame to frame.
        jumpPose: (i, j, u, lock = null) => {
          const p = travel(railPoseAt(i, newPose()), railPoseAt(j, newPose()), u, lock ? { lock } : null, newPose());
          return { pos: p.pos.toArray(), quat: p.quat.toArray(), fov: p.fov, target: p.target.toArray(), w: p.w };
        },
        // The two state-driven moves: the resume section to the education bay, a section to the table.
        poseOf: (kind, u, at = 0) => {
          const p = kind === 'edu' ? travel(room.poses[RESUME_AT], room.eduPose, smooth(u), EDU_MOVE, newPose()) : travel(room.poses[at], room.tablePose, smooth(u), TABLE_MOVE, newPose());
          return { pos: p.pos.toArray(), quat: p.quat.toArray(), fov: p.fov, target: p.target.toArray(), w: p.w };
        },
      },
    } : {}),
  };
}
