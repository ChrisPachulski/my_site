// The companion's mind (SPEC.md, "Engine", 8): where the dog, or the wyrmling, is and what it is
// doing. The same animal in both registers, so this outlives any one of them; figures.js draws it.
// No three and no DOM: the unit tests walk it.
//
//   makeCompanion(ground)   { at, update, press, meet, met }
//   at                      { x, z, yaw, speed, mode, gait, look }: mode 'home' (not called yet),
//                           'follow', 'lead' (to a keeper not yet met) or 'sit' (told to stay)
//   update(dt, visitor)     visitor { x, z, speed, out }: out false while they are in the room
//   press()                 F at it: follow, or, following, sit and stay
//   meet(project)           a keeper's case study has been opened; the companion leads there no more
import { actorAt, KEEPERS } from './ground.js';

export const FOLLOW = { back: 1.7, side: 1.05, r: 0.27, rest: 2, stop: 2, start: 0.55, top: 34 };
const PORCH = [1.1, 17.4];                                            // where it waits while the visitor is in the room
const turnTo = (a, b, k) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;

export function makeCompanion(ground) {
  const home = actorAt('companion');
  const at = { x: home.at[0], z: home.at[1], yaw: Math.atan2(home.faces[0] - home.at[0], home.faces[1] - home.at[1]), speed: 0, mode: 'home', gait: 0, look: null };
  const met = new Set();
  let still = 0;                                                      // how long the visitor has stood
  let way = null;                                                     // the way they last went, a unit vector
  let was = null;
  let route = null;                                                   // { to, points } round what is between
  let moving = false;
  let stand = null;                                                   // before the keeper it leads to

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

  // Toward a goal that itself moves at pace: it keeps that pace and closes the gap on top of it. By
  // the gap alone it ran as far behind as the visitor was fast.
  function go(goal, top, dt, pace = 0) {
    const left = Math.hypot(goal.x - at.x, goal.z - at.z);
    if (!moving && left < FOLLOW.start) {
      at.speed = 0;
      return true;
    }
    moving = left > 0.12 || pace > 0.5;
    if (!moving) {
      at.speed = 0;
      return true;
    }
    // Straight there when nothing is between, else round by the ground's lattice.
    let next = goal;
    if (!ground.line(at.x, at.z, goal.x, goal.z, FOLLOW.r - 0.02)) {
      if (!route || Math.hypot(route.to.x - goal.x, route.to.z - goal.z) > 1.2) {
        const points = ground.path([at.x, at.z], [goal.x, goal.z], FOLLOW.r - 0.01);
        route = points && { to: { x: goal.x, z: goal.z }, points: points.slice(1) };
      }
      if (route) {
        while (route.points.length > 1 && Math.hypot(route.points[0][0] - at.x, route.points[0][1] - at.z) < 0.25) route.points.shift();
        next = { x: route.points[0][0], z: route.points[0][1] };
      }
    } else route = null;
    const want = Math.min(top, Math.max(0.8, pace + left * 2.6));
    at.speed += (want - at.speed) * (1 - Math.exp(-dt / 0.12));
    const dx = next.x - at.x;
    const dz = next.z - at.z;
    const d = Math.hypot(dx, dz) || 1;
    const run = Math.min(at.speed * dt, next === goal ? left : Math.max(d, 0.05));
    const n = Math.max(1, Math.ceil(run / 0.08));
    const from = [at.x, at.z];
    for (let i = 0; i < n; i += 1) if (!ground.step(at, (dx / d) * (run / n), (dz / d) * (run / n), FOLLOW.r - 0.02)) break;
    const gone = Math.hypot(at.x - from[0], at.z - from[1]);
    at.gait += gone;
    if (gone > 1e-4) at.yaw = turnTo(at.yaw, Math.atan2(at.x - from[0], at.z - from[1]), 1 - Math.exp(-dt / 0.09));
    return false;
  }
  const face = (x, z, dt) => { at.yaw = turnTo(at.yaw, Math.atan2(x - at.x, z - at.z), 1 - Math.exp(-dt / 0.18)); };

  function update(dt, v) {
    const stepX = was ? v.x - was.x : 0;
    const stepZ = was ? v.z - was.z : 0;
    const gone = Math.hypot(stepX, stepZ);
    if (gone > 0.02) way = [stepX / gone, stepZ / gone];
    was = { x: v.x, z: v.z };
    still = gone > 0.004 || v.speed > 0.1 ? 0 : still + dt;
    const near = Math.hypot(v.x - at.x, v.z - at.z);
    at.look = near < 7 || at.mode === 'lead' ? v : null;
    if (at.mode === 'home' || at.mode === 'sit') {
      at.speed = 0;
      moving = false;
      if (near < 6 && near > 0.8 && at.mode === 'home') face(v.x, v.z, dt * 0.35);
    } else if (!v.out) {
      at.mode = 'follow';
      if (go({ x: PORCH[0], z: PORCH[1] }, 9, dt)) face(0, 0, dt);
    } else {
      if (at.mode === 'lead' && still === 0) at.mode = 'follow';
      if (at.mode === 'follow' && still >= FOLLOW.rest) {
        const keeper = nextKeeper(v);
        stand = keeper && standBy(keeper);
        if (stand) at.mode = 'lead';
      }
      if (at.mode === 'lead') {
        if (go(stand, 3.4, dt)) face(v.x, v.z, dt);
      } else {
        const goal = heel(v);
        const pace = still === 0 && dt > 0 ? Math.min(gone / dt, FOLLOW.top) : 0;   // as they went, not as they meant to: against a wall it is nothing
        const top = Math.max(4.5, pace * 1.35, near * 1.6);
        if (go(goal, Math.min(FOLLOW.top, top), dt, pace) && near > 0.5) face(v.x, v.z, dt);
      }
    }
    // It blocks the visitor's way only at rest, and never where they already stand.
    const solid = at.speed === 0 && near > 0.75;
    Object.assign(ground.companion, { x: at.x, z: at.z, r: solid ? 0.26 : 0 });
    return at.speed > 0;
  }
  return {
    at, met, update,
    press() {
      at.mode = at.mode === 'follow' || at.mode === 'lead' ? 'sit' : 'follow';
      still = 0;
      route = null;
      return at.mode;
    },
    meet: (project) => met.add(project),
  };
}
