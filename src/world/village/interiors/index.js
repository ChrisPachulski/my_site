// The insides, as the town keeps them (../index.js): which door a visitor is near, its leaves, and the way in once what is behind them has come. What an inside
// is itself (inside.js and what it imports, and its .room file) is fetched when a visitor is within plan.js's near of its door, and not before.
//
//   const rooms = makeInteriors(ctx, { mode, state, ground, maps, leaves })   one register's. state outlives it: what has been worked. leaves: the shut
//                             doors as the town's file has them, { 'door-<id>-0': object }
//   rooms.hang(pile, paintOf, which)   the shut leaves, among what stands still: from afar a door costs no draw of its own. which: the district whose file has
//                             just come (plan.js district), or 'town' for the forecourt; a room of a district that never comes stays shut
//   rooms.hung(home, things, which, material)    once that is built: home, its meshes; material: what its walls are drawn with, lit as that district is;
//                             things: the register's, which a room adds its own to
//   rooms.place({ eye, camera })   what a frame draws of them -> { inside: the plan of the one the eye is in, or null; shows: whether any of its openings is in
//                             the view, so that anything outdoors can be seen; planes: what shows by its door or a window, when nothing is seen but by those (sight.js) }
//   rooms.update(t, dt, v)      v: the visitor
//   rooms.walled(from, point)   whether a building with an inside is between the two
//   rooms.verb, press, sign, has   of a thing of an inside; nothing for any other
//   rooms.here(x, z)            the plan of the inside a spot is in, or null
//   rooms.ready(at)             resolves when the inside a spot is in, if it is in one, stands
import { GROUND } from '../plan.js';
import { KIND, makeBundle } from '../bundle.js';
import { INTERIORS, toDoor, walled, within } from './plan.js';
import { CATALOG } from '../../../lib/catalog.js';

const SWING = 1.15;                                                   // seconds a leaf takes
const WIDE = (170 * Math.PI) / 180;                                    // and how far it goes: flat against the wall inside, near enough
// The ground under a room, and a leaf's hinge: the upright at the wall's inner face and the jamb it hangs from, and which way about it is into the room.
const floorOf = (plan) => GROUND + (plan.floor ?? 0);
const hingeOf = ({ door }, k) => { const s = door.mid + (k ? 1 : -1) * (door.w / 2); const deep = door.inner - 0.05 * (door.out[0] || door.out[1]); return door.out[0] ? [deep, 0, s] : [s, 0, deep]; };
const inward = ({ door }, k) => (door.out[0] ? -door.out[0] : door.out[1]) * (k ? -1 : 1);
const PASS = 0.45;                                                    // open this far, a visitor walks through
const CLOSE = 15;                                                     // from this far off it is shut again behind them
// Whoever comes straight at a door at a jog or a run finds it open: when STRAIGHT of their pace or more is toward it, its leaves start OPEN_IN seconds and a
// step before they are there, and its files are asked for FETCH_IN seconds before, both within bounds. Who passes along the piazza is not coming;
// the street is so narrow that whoever runs down it is, at each of its doors in turn, and those open sooner for them too.
const STRAIGHT = 0.7;
const OPEN_IN = 0.6;
const OPEN_FAR = 14.5;                                                // under CLOSE, or it would shut on them again
const FETCH_IN = 1.6;
const FETCH_FAR = 24;
const SURE = 0.2;                                                     // fetched only once that has been so for as many seconds on end: who slides round the fountain comes at the houses beside it for a moment
const PACES = [9, 40];                                                // the m/s it counts at: over a walk, and no faster than anybody walks, for whoever is, was set down there
const [STILL, REST, ROUND] = [400, 100, 90];                          // pause(): still for so long (ms), how long between two, and how far from the houses
const [FIRST, SELDOM] = [15000, 4000];                                // and where nothing covers the town: not in their first so many out there, and so long between two
const SEEN = 34;                                                      // from further off the room behind an open door is not drawn

const wideOf = ({ wide }, k) => (wide ? (wide[k] * Math.PI) / 180 : WIDE);
const NONE = Array.from({ length: 8 }, () => [0, 0]);                  // a chunk's levels when none of it is drawn (sight.js)

const inOf = ({ district = 'town' }) => district;

export function makeInteriors(given, { mode, state, ground, maps, leaves }) {
  const { THREE } = given;
  // One after another, whichever house asks: two at once are one stop of the page, twice as long.
  let turn = Promise.resolve();
  const ctx = { ...given, prime: given.prime && ((root) => (turn = turn.catch(() => {}).then(() => given.prime(root)))) };
  let gone = false;
  let things = null;
  const signs = new Map();
  const facing = new THREE.Vector3();
  let [still, busy, rested, came] = [null, false, 0, Infinity];                       // pause()
  let was = null;                                                     // where the visitor was the frame before
  const all = INTERIORS.map((plan) => ({ plan, state: (state[plan.id] ??= { open: 0 }), it: null, job: null, home: null, material: null, leaves: [], shut: [], was: 'far' }));      // home: what its building stands among, once that is there

  // Its leaves on their own, once it is about to open: each turns about the inner corner of its jamb.
  async function free(r, paintOf) {
    for (const k of [0, 1]) {
      const top = leaves['door-' + r.plan.id + '-' + k];
      if (!top) continue;
      const b = makeBundle(ctx);
      const iron = paintOf({ userData: { paint: 'stone-iron' } });
      top.traverse((o) => { if (o.isMesh) { const p = paintOf(o); b.add(o, o.matrixWorld, o.userData.paint === 'stone-bronze' ? { ...p, finish: iron.finish } : p); } });
      const mesh = await b.build();
      if (!mesh) continue;
      mesh.material = r.material;
      mesh.name = 'door-' + r.plan.id + '-' + k;
      Object.assign(mesh.userData, { group: 'town', sort: 'wall', soft: false, lent: null });
      for (const c of mesh.userData.chunks) c.sides = null;              // which sides face away goes by how it stood shut
      for (const c of mesh.userData.chunks) for (const i of [0, 2]) { c.box.min.setComponent(i, c.box.min.getComponent(i) - 1.8); c.box.max.setComponent(i, c.box.max.getComponent(i) + 1.8); }
      mesh.shades = 0;
      mesh.matrixAutoUpdate = false;
      mesh.userData.own = r.it?.leaf(top, k, wideOf(r.plan.door, k) * inward(r.plan, k), hingeOf(r.plan, k)) ?? null;      // the same leaf in the room's own light, for whoever is inside
      if (mesh.userData.own) r.it.group.add(mesh.userData.own);
      r.leaves.push({ mesh, at: hingeOf(r.plan, k), s: inward(r.plan, k), wide: wideOf(r.plan.door, k) });
    }
  }
  function swing(r) {
    const k = r.state.open;
    for (const l of r.leaves) {
      l.mesh.matrix.makeRotationY(l.wide * k * k * (3 - 2 * k) * l.s).setPosition(0, 0, 0);
      const at = new THREE.Vector3(...l.at);
      const turned = at.clone().applyMatrix4(l.mesh.matrix);
      l.mesh.matrix.setPosition(at.sub(turned));
      l.mesh.matrixWorldNeedsUpdate = true;
      if (l.mesh.userData.own) { l.mesh.userData.own.matrix.copy(l.mesh.matrix); l.mesh.userData.own.matrixWorldNeedsUpdate = true; }
    }
    ground.rooms[r.plan.id].open = k > PASS;
  }
  // Its files, then the room built, then the door may open. A fetch that fails leaves it shut, and is tried again when the visitor comes back.
  let paint = null;
  function begin(r) {
    r.job ??= (async () => {
      const [{ openRoom }, two] = await Promise.all([import('./inside.js'), maps]);
      const it = await openRoom(ctx, { plan: r.plan, mode, maps: two, state: r.state });
      if (gone) return it.dispose();
      r.it = it;
      it.group.visible = false;
      await free(r, paint);
      if (gone) return it.dispose();
      const lot = new THREE.Group();                                   // all that the first frame of it will show, made ready before any of it is
      lot.add(it.group, ...r.leaves.map((l) => l.mesh));
      await ctx.prime?.(lot);
      if (gone) return it.dispose();
      for (const { mesh } of r.leaves) r.home.add(mesh);
      for (const c of r.shut) c.levels = NONE;
      r.home.parent.add(it.group);
      things.push(...r.plan.things.map((t) => ({ ...t, foot: floorOf(r.plan), room: r.plan.id })));
      r.ready = true;
      swing(r);
    })().catch((e) => {
      console.warn('world: the inside of ' + r.plan.id + ' did not come', e);
      r.job = null;
      r.failed = performance.now();
    });
    return r.job;
  }
  // Which openings of a room are in the view, its door with the room its leaves take up beside it.
  const corner = [0, 1, 2, 3].map(() => new THREE.Vector3());
  const clip = new THREE.Vector4();
  const four = [];
  const seenBy = [];
  const through = { past: -Infinity, every: (is) => seenBy.some((sides) => sides.every(is)) };      // as sight.js asks planes: whether something shows by any of them
  const [e0, e1] = [new THREE.Vector3(), new THREE.Vector3()];
  const lens = new THREE.Matrix4();
  function quad(plan, [a, b, y0, y1]) {
    const { door } = plan;
    [[a, y0], [b, y0], [b, y1], [a, y1]].forEach(([s, y], i) => (door.out[0] ? corner[i].set(door.front, y + floorOf(plan), s) : corner[i].set(s, y + floorOf(plan), door.front)));
  }
  function inView(camera) {
    lens.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    const at = corner.map((c) => clip.set(c.x, c.y, c.z, 1).applyMatrix4(lens).toArray());
    return ![0, 1].some((k) => at.every((p) => p[k] > p[3]) || at.every((p) => p[k] < -p[3])) && at.some((p) => p[3] > 0);
  }
  function openings(plan, eye, camera) {
    const { door, windows } = plan;
    const some = [[door.mid - door.w / 2, door.mid + door.w / 2, 0, door.h], ...windows].filter((w) => { quad(plan, w); return inView(camera); });
    if (!some.length) return { shows: false, planes: null };
    if (Math.abs(door.out[0] ? eye.x - door.front : eye.z - door.front) < 1.6) return { shows: true, planes: null };
    seenBy.length = 0;
    for (const w of some) {                                            // each opening that shows, as four planes from the eye
      const sides = (four[seenBy.length] ??= corner.map(() => new THREE.Vector3()));
      quad(plan, w);
      corner.forEach((c, i) => sides[i].crossVectors(e0.subVectors(c, eye), e1.subVectors(corner[(i + 1) % 4], eye)).normalize());
      e0.set(0, 0, 0);
      for (const c of corner) e0.addScaledVector(c, 0.25);
      if (sides[0].dot(e0.sub(eye)) < 0) for (const p of sides) p.negate();
      seenBy.push(sides);
    }
    return { shows: true, planes: through };
  }
  const near = (x, z) => all.map((r) => [toDoor(r.plan, x, z), r]).filter(([d]) => d < ROUND).sort(([a], [b]) => a - b).map(([, r]) => r);
  // One part of a house's own shader, if it may still be when it is linked.
  async function part(r, light, may) {
    try {
      const [{ codeOf }, two] = await Promise.all([import('./inside.js'), maps]);
      r.code ??= await codeOf(ctx, { plan: r.plan, mode, maps: two });
      if (gone) r.code.gone();
      else if (may()) await r.code.now(light);
    } catch (e) {
      r.refused = true;
      console.warn('world: no shader ahead for ' + r.plan.id, e);
    }
  }
  const own = (id) => all.find((r) => r.ready && r.plan.things.some((t) => t.id === id));
  const heres = (x, z) => all.find((r) => within(r.plan, x, z, 0.6))?.plan ?? null;

  return {
    hang(pile, paintOf, which = 'town') {
      paint = paintOf;
      for (const r of all) if (inOf(r.plan) === which) for (const k of [0, 1]) leaves['door-' + r.plan.id + '-' + k]?.traverse((o) => { if (o.isMesh) pile.add(o, o.matrixWorld, paintOf(o), { kind: KIND.away, who: (r.who ??= { door: r.plan.id }) }); });
    },
    hung(home, list, which, material) {
      things = list;
      for (const r of all) if (inOf(r.plan) === which) Object.assign(r, { home, material });
      for (const m of home.children) for (const c of m.userData.chunks ?? []) {
        const r = c.who?.door && all.find((q) => q.plan.id === c.who.door);
        if (!r) continue;
        c.who = null;
        c.kind = KIND.all;
        c.door = r.plan.door;
        r.shut.push(c);
      }
    },
    place({ eye, camera }) {
      const inside = heres(eye.x, eye.z);
      if (inside) camera.near = Math.min(camera.near, 0.06);
      const seen = inside ? openings(inside, eye, camera) : { shows: true, planes: null };
      // Another house is drawn through the one's own door or window, as the town is, and not at all with none of them in view: its flames and its dust, which no frustum leaves out, were.
      for (const r of all) if (r.ready) r.it.group.visible = r.plan === inside || (seen.shows && r.state.open > 0.002 && toDoor(r.plan, eye.x, eye.z) < SEEN && (eye.x - r.plan.door.front) * r.plan.door.out[0] + (eye.z - r.plan.door.front) * r.plan.door.out[1] > -0.8);
      for (const r of all) for (const { mesh } of r.leaves) {
        const mine = r.plan === inside && mesh.userData.own;
        for (const c of mesh.userData.chunks) c.levels = mine ? NONE : (c.kept ??= c.levels);
        if (mesh.userData.own) mesh.userData.own.visible = !!mine;
      }
      return { inside, ...seen };
    },
    // Each frame of a walk, from when the town begins to come in. The page stops for the moment the card takes over a shader, so the houses' own are made where that is not felt, a part at a time: while something lies over the town (covered: a
    // panel, a dialog, a match), as many as fit, the nearest house first; and while the visitor stands and looks at one thing, but seldom, not in their first moments out there, and for the two houses they face alone. Never while they walk or turn.
    pause(camera, covered) {
      const now = performance.now();
      if (!still || still.at.distanceTo(camera.position) > 0.03 || still.way.angleTo(camera.quaternion) > 0.01) still = { at: camera.position.clone(), way: camera.quaternion.clone(), from: now };
      if (busy || now - still.from < STILL || now - rested < (covered ? REST : SELDOM) || (!covered && !(now - came > FIRST))) return;
      const { x, z } = camera.position;
      camera.getWorldDirection(facing);
      let some = near(x, z);
      if (!covered) some = some.filter(({ plan: { door } }) => { const [dx, dz] = door.out[0] ? [door.front - x, door.mid - z] : [door.mid - x, door.front - z]; return dx * facing.x + dz * facing.z > 0.7 * Math.hypot(dx, dz); }).slice(0, 2);
      const next = some.find((r) => !r.job && !r.refused && !(r.code && !r.code.left(!covered)));
      if (!next) return;
      busy = true;
      part(next, !covered, () => performance.now() - still.from >= STILL).finally(() => { busy = false; rested = performance.now(); });
    },
    // The same behind the still picture of a switch of the register (engine.js), which stays until the other one is there: for so many milliseconds more, the houses nearest to where they stand.
    async behind({ x, z }, ms) {
      const end = performance.now() + ms;
      for (const r of near(x, z)) while (!gone && !r.job && !r.refused && !(r.code && !r.code.left())) {
        if (performance.now() > end) return;
        await part(r, false, () => true);
      }
    },
    update(t, dt, v) {
      if (!v.out) { was = null; came = Infinity; return; }
      if (came === Infinity) came = performance.now();
      const pace = was && dt > 0 ? Math.hypot(v.x - was.x, v.z - was.z) / dt : 0;
      was = { x: v.x, z: v.z };
      for (const r of all) {
        const inside = within(r.plan, v.x, v.z, 0.6);
        const far = inside ? 0 : toDoor(r.plan, v.x, v.z);
        r.toward = pace > PACES[0] && pace < PACES[1] && r.far !== undefined && (r.far - far) / dt > STRAIGHT * pace ? (r.toward ?? 0) + dt : 0;
        const coming = r.toward > 0 ? pace : 0;
        r.far = far;
        if (far < Math.max(r.plan.near, r.toward > SURE ? Math.min(FETCH_FAR, coming * FETCH_IN) : 0) && r.home && !r.job && !(performance.now() - (r.failed ?? -1e9) < 4000)) begin(r);
        if (!r.ready) continue;
        const want = inside || far < (r.state.open > 0 ? CLOSE : Math.max(r.plan.door.open, coming && Math.min(OPEN_FAR, coming * OPEN_IN + 0.6))) ? 1 : 0;
        if (want !== r.state.open) {
          r.state.open = Math.min(1, Math.max(0, r.state.open + ((want - r.state.open > 0 ? 1 : -1) * Math.max(dt, 0.008)) / SWING));
          swing(r);
        }
        if (r.it.group.visible) r.it.update(t, dt, v);
      }
    },
    walled: (a, b) => all.some((r) => walled(r.plan, r.state.open > PASS, [a.x, a.y - floorOf(r.plan), a.z], [b.x, b.y - floorOf(r.plan), b.z])),
    // What F does there: 'read', or the thing's own word for being worked (plan.js verb), as the HUD has it: work-strike.
    verb(id) {
      const r = own(id);
      const verb = r?.it.verb(id);
      const word = r?.plan.things.find((t) => t.id === id).verb;
      return verb === 'work' && word ? 'work-' + word : verb;
    },
    press: (id) => own(id)?.it.press(id),
    // What the sign over one says: what it will do, or the title of the post it opens.
    sign(id) {
      const r = own(id);
      if (!r) return null;
      const title = r.it.says(id);
      if (title && !signs.has(title)) signs.set(title, { slug: id, title });      // the same one every time: a new one is drawn anew (../index.js)
      return title ? signs.get(title) : CATALOG.find((p) => p.slug === r.plan.things.find((t) => t.id === id).post) ?? null;
    },
    has: (id) => !!own(id),
    here: heres,
    ready: ({ x, z }) => Promise.all(all.filter((r) => r.home && within(r.plan, x, z, 0.6)).map(begin)),
    // the shader all of them share, before anybody is near one: called once the town's own are made
    ahead: () => Promise.all([import('./inside.js'), maps]).then(([{ ahead }, two]) => ahead(ctx, { plan: INTERIORS[0], mode, maps: two })).catch((e) => console.warn('world: no inside made ready', e)),
    probe: () => Object.fromEntries(all.map((r) => [r.plan.id, { state: r.ready ? (r.state.open >= 1 ? 'open' : r.state.open > 0 ? 'opening' : 'shut') : r.job ? 'coming' : 'far', open: r.state.open, far: r.far ?? null, triangles: r.it?.triangles ?? 0, shown: !!r.it?.group.visible }])),
    dispose() {
      gone = true;
      for (const r of all) { r.it?.dispose(); r.code?.gone(); }
    },
  };
}
