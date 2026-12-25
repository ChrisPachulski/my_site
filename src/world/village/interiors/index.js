// The insides, as the town keeps them (../index.js): which door a visitor is near, its leaves, and the way in once what is behind them has come. What an inside
// is itself (inside.js and what it imports, and its .room file) is fetched when a visitor is within plan.js's near of its door, and not before.
//
//   const rooms = makeInteriors(ctx, { mode, state, ground, maps, leaves })   one register's. state outlives it: what has been worked. leaves: the shut
//                             doors as the town's file has them, { 'door-<id>-0': object }
//   rooms.hang(pile, paintOf)   the shut leaves, among what stands still: from afar a door costs no draw of its own
//   rooms.hung(home, things)    once that is built; things: the register's, which a room adds its own to
//   rooms.place({ eye, camera })   what a frame draws of them -> { out: whether anything outdoors shows }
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
const PASS = 0.45;                                                    // open this far, a visitor walks through
const CLOSE = 13;                                                     // from this far off it is shut again behind them
const SEEN = 34;                                                      // from further off the room behind an open door is not drawn

export function makeInteriors(ctx, { mode, state, ground, maps, leaves, material }) {
  const { THREE } = ctx;
  let gone = false;
  let stood = null;
  let things = null;
  const signs = new Map();
  const all = INTERIORS.map((plan) => ({ plan, state: (state[plan.id] ??= { open: 0 }), it: null, job: null, leaves: [], shut: [], was: 'far' }));

  // Its leaves on their own, once it is about to open: each turns about the inner corner of its jamb.
  async function free(r, paintOf) {
    const { door } = r.plan;
    for (const k of [0, 1]) {
      const top = leaves['door-' + r.plan.id + '-' + k];
      if (!top) continue;
      const b = makeBundle(ctx);
      const iron = paintOf({ userData: { paint: 'stone-iron' } });
      top.traverse((o) => { if (o.isMesh) { const p = paintOf(o); b.add(o, o.matrixWorld, o.userData.paint === 'stone-bronze' ? { ...p, finish: iron.finish } : p); } });
      const mesh = await b.build();
      if (!mesh) continue;
      mesh.material = material;
      mesh.name = 'door-' + r.plan.id + '-' + k;
      Object.assign(mesh.userData, { group: 'town', sort: 'wall', soft: false, lent: null });
      for (const c of mesh.userData.chunks) for (const i of [0, 2]) { c.box.min.setComponent(i, c.box.min.getComponent(i) - 1.8); c.box.max.setComponent(i, c.box.max.getComponent(i) + 1.8); }
      mesh.shades = 0;
      mesh.matrixAutoUpdate = false;
      r.leaves.push({ mesh, z: door.mid + (k ? 1 : -1) * (door.w / 2), s: k ? -1 : 1 });
    }
  }
  function swing(r) {
    const k = r.state.open;
    const a = WIDE * k * k * (3 - 2 * k);
    for (const l of r.leaves) {
      l.mesh.matrix.makeRotationY(a * l.s).setPosition(0, 0, 0);
      const at = new THREE.Vector3(r.plan.door.inner + 0.05, 0, l.z);
      const turned = at.clone().applyMatrix4(l.mesh.matrix);
      l.mesh.matrix.setPosition(at.sub(turned));
      l.mesh.matrixWorldNeedsUpdate = true;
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
      await free(r, paint);
      if (gone) return it.dispose();
      for (const { mesh } of r.leaves) stood.add(mesh);
      for (const c of r.shut) c.levels = c.levels.map(() => [0, 0]);
      stood.parent.add(it.group);
      things.push(...r.plan.things.map((t) => ({ ...t, foot: GROUND, room: r.plan.id })));
      r.it = it;
      swing(r);
    })().catch((e) => {
      console.warn('world: the inside of ' + r.plan.id + ' did not come', e);
      r.job = null;
      r.failed = performance.now();
    });
    return r.job;
  }
  const own = (id) => all.find((r) => r.it && r.plan.things.some((t) => t.id === id));
  const heres = (x, z) => all.find((r) => within(r.plan, x, z, 0.6))?.plan ?? null;

  return {
    hang(pile, paintOf) {
      paint = paintOf;
      for (const r of all) for (const k of [0, 1]) leaves['door-' + r.plan.id + '-' + k]?.traverse((o) => { if (o.isMesh) pile.add(o, o.matrixWorld, paintOf(o), { kind: KIND.away, who: (r.who ??= { door: r.plan.id }) }); });
    },
    hung(home, list) {
      stood = home;
      things = list;
      for (const m of home.children) for (const c of m.userData.chunks ?? []) {
        const r = c.who?.door && all.find((q) => q.plan.id === c.who.door);
        if (!r) continue;
        c.who = null;
        c.kind = KIND.all;
        r.shut.push(c);
      }
    },
    place({ eye, camera }) {
      const inside = heres(eye.x, eye.z);
      if (inside) camera.near = Math.min(camera.near, 0.08);
      for (const r of all) if (r.it) r.it.group.visible = r.plan === inside || (r.state.open > 0.002 && toDoor(r.plan, eye.x, eye.z) < SEEN && (eye.x - r.plan.door.front) * r.plan.door.out[0] + (eye.z - r.plan.door.front) * r.plan.door.out[1] > -0.8);
      return inside;
    },
    update(t, dt, v) {
      if (!v.out) return;
      for (const r of all) {
        const inside = within(r.plan, v.x, v.z, 0.6);
        const far = inside ? 0 : toDoor(r.plan, v.x, v.z);
        r.far = far;
        if (far < r.plan.near && !r.job && !(performance.now() - (r.failed ?? -1e9) < 4000)) begin(r);
        if (!r.it) continue;
        const want = inside || far < (r.state.open > 0 ? CLOSE : r.plan.door.open) ? 1 : 0;
        if (want !== r.state.open) {
          r.state.open = Math.min(1, Math.max(0, r.state.open + ((want - r.state.open > 0 ? 1 : -1) * Math.max(dt, 0.008)) / SWING));
          swing(r);
        }
        if (r.it.group.visible) r.it.update(t, dt, v);
      }
    },
    walled: (a, b) => all.some((r) => walled(r.plan, r.state.open > PASS, [a.x, a.y - GROUND, a.z], [b.x, b.y - GROUND, b.z])),
    verb: (id) => own(id)?.it.verb(id),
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
    ready: ({ x, z }) => Promise.all(all.filter((r) => within(r.plan, x, z, 0.6)).map(begin)),
    probe: () => Object.fromEntries(all.map((r) => [r.plan.id, { state: r.it ? (r.state.open >= 1 ? 'open' : r.state.open > 0 ? 'opening' : 'shut') : r.job ? 'coming' : 'far', open: r.state.open, far: r.far ?? null, triangles: r.it?.triangles ?? 0, shown: !!r.it?.group.visible }])),
    dispose() {
      gone = true;
      for (const r of all) r.it?.dispose();
    },
  };
}
