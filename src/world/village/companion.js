// The companion's mind (SPEC.md, "Engine", 8): where the dachshund, or the wyrmling, is and what it is
// doing. The same animal in both registers, so this outlives any one of them; figures.js draws it.
// By Office hours it has two friends (plan.js, friend), who go where it goes: it answers, they keep it company. Till it is called the three
// lie together by the steps, and only its head turns to who comes up; the wyrmling is on its feet there, and turns all of itself.
// No three and no DOM: the unit tests walk it.
//
//   makeCompanion(ground)   { at, update, press, meet, met }
//   at                      { x, z, yaw, speed, turn, mode, look, rest, friends }: turn, over nought while it turns where it stands; mode 'home' (not called yet),
//                           'follow', 'lead' (to a keeper not yet met) or 'sit' (told to stay)
//   at.friends              [{ x, z, yaw, speed, look, rest, sniff }]: rest 'sit', 'lie' or null (on its feet),
//                           sniff 0 to 1: how far its nose is to the ground
//   update(dt, visitor)     visitor { x, z, speed, out }: out false while they are in the room
//   press()                 F at it: follow, or, following, sit and stay
//   meet(project)           a keeper's case study has been opened; the companion leads there no more
import { CAST } from './plan.js';
import { actorAt, KEEPERS } from './ground.js';

export const FOLLOW = { back: 1.7, side: 1.05, r: 0.27, rest: 2, by: 1, stop: 2, start: 0.55, top: 34, lead: 62 };        // rest, by: they have stood so many seconds, and it by them, before it leads; lead: a keeper further than this from the visitor is nowhere to lead them to: across the piazza is 60
export const CALLED = { apart: 0.5, stand: 0.5, clear: 0.6, trot: 1.1, near: 2.6 };      // they get up one after another, so far apart in seconds, and stand so long before a step; the first one so many metres clear of who lies against it; to somebody who stands they come at a trot, m/s, from so near
export const FRIEND = { r: 0.22, near: 0.72, far: 1.05, apart: 0.62, shy: 0.75, crumb: 0.2, body: 0.38, aside: 0.7 };   // near, far: how close to it they settle; apart: from each other; shy: from the visitor; body: no nearer to another dog, or it steps aside, so many m/s
const PORCH = [1.1, 17.4];                                            // where it waits while the visitor is in the room
const SQUARE = { near: 0.12, off: 1.3, by: 4, feet: 0.4 };             // before it sits, and wherever it has come to them, it turns to who called: to within near, again when they stand off past off (radians), by so many a second, on feet that go as at so many m/s
const turnTo = (a, b, k) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;

// Something that walks: at { x, z, yaw, speed } taken to a goal round what is between, r of it clear of everything.
function walker(ground, at, r) {
  let route = null;                                                   // { to, points } round what is between
  let moving = false;
  let square = false;                                                 // it looks at who called

  // Toward a goal that itself moves at pace: it keeps that pace and closes the gap on top of it. By
  // the gap alone it ran as far behind as the visitor was fast.
  function go(goal, top, dt, pace = 0, start = FOLLOW.start) {
    const left = Math.hypot(goal.x - at.x, goal.z - at.z);
    if (!moving && left < start) {
      at.speed = 0;
      return true;
    }
    moving = left > 0.12 || pace > 0.5;
    if (!moving) {
      at.speed = 0;
      return true;
    }
    [square, at.turn] = [false, 0];
    // Straight there when nothing is between, else round by the ground's lattice.
    let next = goal;
    if (!ground.line(at.x, at.z, goal.x, goal.z, r - 0.02)) {
      if (!route || Math.hypot(route.to.x - goal.x, route.to.z - goal.z) > 1.2) {
        const points = ground.path([at.x, at.z], [goal.x, goal.z], r - 0.01);
        route = points && { to: { x: goal.x, z: goal.z }, points: points.slice(1) };
      }
      if (route) {
        while (route.points.length > 1 && Math.hypot(route.points[0][0] - at.x, route.points[0][1] - at.z) < 0.25) route.points.shift();
        next = { x: route.points[0][0], z: route.points[0][1] };
      }
    } else route = null;
    const want = Math.min(top, Math.max(0.7, pace + left * 2.6));
    at.speed += (want - at.speed) * (1 - Math.exp(-dt / 0.12));
    const dx = next.x - at.x;
    const dz = next.z - at.z;
    const d = Math.hypot(dx, dz) || 1;
    const run = Math.min(at.speed * dt, next === goal ? left : Math.max(d, 0.05));
    const n = Math.max(1, Math.ceil(run / 0.08));
    const from = [at.x, at.z];
    for (let i = 0; i < n; i += 1) if (!ground.step(at, (dx / d) * (run / n), (dz / d) * (run / n), r - 0.02)) break;
    const gone = Math.hypot(at.x - from[0], at.z - from[1]);
    if (gone > 1e-4) at.yaw = turnTo(at.yaw, Math.atan2(at.x - from[0], at.z - from[1]), 1 - Math.exp(-dt / 0.09));
    return false;
  }
  const face = (x, z, dt) => { at.yaw = turnTo(at.yaw, Math.atan2(x - at.x, z - at.z), 1 - Math.exp(-dt / 0.18)); };
  // On its feet till it looks at (x, z): true then, and it may sit.
  const toward = (x, z, dt) => {
    const off = Math.atan2(Math.sin(Math.atan2(x - at.x, z - at.z) - at.yaw), Math.cos(Math.atan2(x - at.x, z - at.z) - at.yaw));
    square = Math.abs(off) < (square ? SQUARE.off : SQUARE.near);
    if (!square) at.yaw += Math.sign(off) * Math.min(Math.abs(off), SQUARE.by * dt);
    at.turn = square ? 0 : SQUARE.feet;
    return square;
  };
  return { go, face, toward, halt: () => { at.speed = at.turn = 0; moving = false; }, forget: () => { route = null; } };
}

// One of the two that go along. It runs in the first one's tracks, a little to one side where there is room, and
// where that one stops it finds a place of its own by it: clear of the visitor, of the other friend and of what is solid.
function makeFriend(ground, actor, i) {
  const turn = i * 2 * CALLED.apart;                                  // the one with its chin on the first one's back is up before it, the one asleep against it after it
  const at = { x: actor.at[0], z: actor.at[1], yaw: Math.atan2(actor.faces[0] - actor.at[0], actor.faces[1] - actor.at[1]), speed: 0, turn: 0, look: null, rest: 'lie', sniff: 0 };
  const { go, toward, halt } = walker(ground, at, FRIEND.r);
  let place = null;                                                   // where it settles
  let calm = 0;                                                       // how long it has been there
  let abed = true;                                                    // not called yet
  let faced = false;                                                  // it looks at who called
  let nose = 0;
  const side = i ? 1 : -1;
  const free = (x, z) => ground.still(x, z) >= FRIEND.r + 0.06;
  function settle(lead, v, taken) {
    let best = null;
    for (const far of [FRIEND.near, FRIEND.far]) {
      for (let k = 0; k < 16; k += 1) {
        const a = lead.yaw + (Math.PI * k) / 8;
        const x = lead.x + Math.sin(a) * far;
        const z = lead.z + Math.cos(a) * far;
        if (!free(x, z) || !ground.line(lead.x, lead.z, x, z, FRIEND.r)) continue;
        if (Math.hypot(x - v.x, z - v.z) < FRIEND.shy + 0.25 || taken.some((o) => Math.hypot(x - o.x, z - o.z) < FRIEND.apart)) continue;
        const cost = Math.hypot(x - at.x, z - at.z) + (Math.cos(a - lead.yaw) > 0.8 ? 0.8 : 0);          // not in between the two
        if (!best || cost < best.cost) best = { x, z, cost };
      }
    }
    return best ?? { x: at.x, z: at.z, cost: 0 };
  }
  // Out of another's way: two that ran for the same spot went through each other.
  function aside(dt, others) {
    for (const o of others) {
      const [dx, dz] = [at.x - o.x, at.z - o.z];
      const d = Math.hypot(dx, dz);
      if (d >= FRIEND.body || d < 1e-6) continue;
      const by = Math.min(FRIEND.body - d, FRIEND.aside * dt) / d;
      ground.step(at, dx * by, dz * by, FRIEND.r - 0.02);
      at.speed = Math.max(at.speed, FRIEND.aside);
    }
  }
  function update(dt, lead, trail, v, pace, taken, since, others, first) {
    const near = Math.hypot(v.x - at.x, v.z - at.z);
    if (abed && since >= turn) [abed, calm] = [false, 0];
    at.look = near < 6 && !abed ? v : null;                             // a chin on somebody's back stays there
    if (abed || since < turn + CALLED.stand) halt();
    else if (first) halt();
    else if (lead.speed > 0.05) {                                       // in its tracks, beside them where that is open
      place = null;
      const crumb = trail[Math.min(trail.length - 1, Math.round((0.75 + 0.5 * i) / FRIEND.crumb))] ?? lead;
      const x = crumb.x + Math.cos(lead.yaw) * 0.34 * side;
      const z = crumb.z - Math.sin(lead.yaw) * 0.34 * side;
      go(free(x, z) && ground.line(crumb.x, crumb.z, x, z, FRIEND.r) ? { x, z } : crumb, FOLLOW.top, dt, Math.max(pace, lead.speed * 0.8));
    } else {
      const shoved = near < FRIEND.shy && v.speed > 0.05;
      if (!place || shoved || Math.hypot(place.x - lead.x, place.z - lead.z) > FRIEND.far + 0.5) place = settle(lead, v, taken);
      const far = Math.hypot(place.x - at.x, place.z - at.z);
      if (go(place, far < CALLED.near ? CALLED.trot : 6, dt, 0, 0.15) && calm > 0.3) faced = toward(v.x, v.z, dt);
    }
    if (!abed) aside(dt, others.filter((o) => o.rest !== 'lie'));
    calm = at.speed > 0.05 ? 0 : calm + dt;
    if (!calm) faced = false;
    if (!abed) at.rest = !faced ? null : calm > (i ? 6 : 4) ? (i || lead.mode !== 'sit' ? 'sit' : 'lie') : calm > 1.2 && !i ? 'sit' : null;
    // On its feet and nobody by: a nose to the paving now and then.
    nose += dt;
    const want = !at.rest && calm > 0.6 && Math.sin(nose * 0.55 + i) > 0.1 && near > 2 ? 1 : 0;
    at.sniff += (want - at.sniff) * (1 - Math.exp(-dt / 0.35));
  }
  // The spots the other keeps clear of: the one it has picked, also while it still runs there, and the one it stands on.
  return { at, update, taken: () => [place, at.speed > 0.05 ? null : at].filter(Boolean) };
}

export function makeCompanion(ground) {
  const home = actorAt('companion');
  const at = { x: home.at[0], z: home.at[1], yaw: Math.atan2(home.faces[0] - home.at[0], home.faces[1] - home.at[1]), speed: 0, turn: 0, mode: 'home', look: null, rest: null };
  const { go, face, toward, halt, forget } = walker(ground, at, FOLLOW.r);
  const friends = CAST.filter((a) => a.friend !== undefined).sort((a, b) => a.friend - b.friend).map((a, i) => makeFriend(ground, a, i));
  at.friends = friends.map((f) => f.at);
  const trail = [];                                                   // where it has been, the latest first
  const met = new Set();
  let still = 0;                                                      // how long the visitor has stood
  let there = 0;                                                      // how long it has been by them
  let way = null;                                                     // the way they last went, a unit vector
  let was = null;
  let stand = null;                                                   // before the keeper it leads to
  let since = -1;                                                     // how long ago the three were called from where they lay; less than nothing: not yet
  let ahead = null;                                                   // the first steps, away from who lies against it

  // A stand FOLLOW.stop from a keeper, in the open, the nearest to where it sets out from.
  function standBy({ actor }) {
    let best = null;
    for (let k = 0; k < 24; k += 1) {
      const a = (Math.PI * k) / 12;
      const x = actor.at[0] + Math.sin(a) * FOLLOW.stop;
      const z = actor.at[1] + Math.cos(a) * FOLLOW.stop;
      if (ground.still(x, z) < FOLLOW.r + 0.1) continue;
      const d = Math.hypot(x - at.x, z - at.z);
      if (!best || d < best.d) best = { x, z, d };
    }
    return best;
  }
  function nextKeeper(v) {
    return KEEPERS.filter((k) => !met.has(k.project))
      .map((k) => ({ k, d: Math.hypot(k.actor.at[0] - v.x, k.actor.at[1] - v.z) }))
      .filter(({ d }) => d < FOLLOW.lead)
      .sort((a, b) => a.d - b.d)[0]?.k ?? null;
  }
  // Where it wants to be beside the visitor: behind and to one side, else the other, else anywhere near.
  function heel(v) {
    const [hx, hz] = way ?? [Math.sin(at.yaw), Math.cos(at.yaw)];
    let first = null;
    for (const s of [1, -1]) {
      const x = v.x - hx * FOLLOW.back + hz * FOLLOW.side * s;
      const z = v.z - hz * FOLLOW.back - hx * FOLLOW.side * s;
      if (ground.still(x, z) < FOLLOW.r + 0.05 || !ground.line(v.x, v.z, x, z, 0.1)) continue;
      const d = Math.hypot(x - at.x, z - at.z);
      if (!first || d < first.d - 0.6) first = { x, z, d };
    }
    return first ?? { x: at.x + (v.x - at.x) * 0.5, z: at.z + (v.z - at.z) * 0.5, near: true };
  }

  function update(dt, v) {
    const stepX = was ? v.x - was.x : 0;
    const stepZ = was ? v.z - was.z : 0;
    const gone = Math.hypot(stepX, stepZ);
    if (gone > 0.02) way = [stepX / gone, stepZ / gone];
    was = { x: v.x, z: v.z };
    still = gone > 0.004 || v.speed > 0.1 ? 0 : still + dt;
    const near = Math.hypot(v.x - at.x, v.z - at.z);
    at.look = near < 7 || at.mode === 'lead' ? v : null;
    if (at.mode !== 'home') since = since < 0 ? 0 : since + dt;
    if (at.mode !== 'follow' || !v.out) ahead = null;                   // told to stay at once: nobody waits for steps it will not take
    const abed = ground.mode !== 'night' && since < CALLED.apart;
    at.rest = abed ? 'lie' : null;
    if (ground.mode !== 'night' && since < CALLED.apart + CALLED.stand) halt();
    else if (ahead && at.mode === 'follow' && v.out) {
      if (go(ahead, Math.max(CALLED.trot, near * 1.6), dt, 0, 0.15) || since > 3) ahead = null;
    } else if (at.mode === 'home' || at.mode === 'sit') {
      halt();
      if (at.mode === 'sit' && near > 0.3) toward(v.x, v.z, dt);
      if (near < 6 && near > 0.8 && at.mode === 'home' && !at.rest) face(v.x, v.z, dt * 0.35);
    } else if (!v.out) {
      at.mode = 'follow';
      if (go({ x: PORCH[0], z: PORCH[1] }, 9, dt)) toward(0, 0, dt);
    } else {
      if (at.mode === 'lead' && still === 0) at.mode = 'follow';
      if (at.mode === 'follow' && still >= FOLLOW.rest && (there >= FOLLOW.by || still >= 2 * FOLLOW.rest)) {
        const keeper = nextKeeper(v);
        stand = keeper && standBy(keeper);
        if (stand) at.mode = 'lead';
      }
      if (at.mode === 'lead') {
        if (go(stand, 3.4, dt)) toward(v.x, v.z, dt);
      } else {
        const goal = heel(v);
        const pace = still === 0 && dt > 0 ? Math.min(gone / dt, FOLLOW.top) : 0;   // as they went, not as they meant to: against a wall it is nothing
        const top = still > 0 && near < CALLED.near + FOLLOW.back ? CALLED.trot : Math.max(4.5, pace * 1.35, near * 1.6);
        const by = go(goal, Math.min(FOLLOW.top, top), dt, pace);
        there = by ? there + dt : 0;
        if (by && near > 0.5) toward(v.x, v.z, dt);
        else if (by) at.turn = 0;
      }
    }
    // It blocks the visitor's way only at rest, and never where they already stand.
    const solid = at.speed === 0 && near > 0.75;
    Object.assign(ground.companion, { x: at.x, z: at.z, r: solid ? 0.26 : 0 });
    if (!trail.length || Math.hypot(trail[0].x - at.x, trail[0].z - at.z) >= FRIEND.crumb) {
      trail.unshift({ x: at.x, z: at.z });
      trail.length = Math.min(trail.length, 12);
    }
    const run = dt > 0 ? Math.min(gone / dt, FOLLOW.top) : 0;
    friends.forEach((f, i) => f.update(dt, at, trail, v, run, friends[1 - i]?.taken() ?? [], since, [at, ...friends.filter((o) => o !== f).map((o) => o.at)], !!ahead && since > CALLED.apart));
    return at.speed > 0;
  }
  return {
    at, met, update,
    press() {
      if (at.mode === 'home' && ground.mode !== 'night') {
        const [x, z] = [at.x + Math.sin(at.yaw) * CALLED.clear, at.z + Math.cos(at.yaw) * CALLED.clear];
        ahead = ground.still(x, z) >= FOLLOW.r && ground.line(at.x, at.z, x, z, FOLLOW.r - 0.02) ? { x, z } : null;
      }
      at.mode = at.mode === 'follow' || at.mode === 'lead' ? 'sit' : 'follow';
      still = 0;
      forget();
      return at.mode;
    },
    meet: (project) => met.add(project),
  };
}
