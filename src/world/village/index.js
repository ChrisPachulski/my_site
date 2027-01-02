// The village: the forecourt outside the south door (SPEC.md, "the forecourt"), walk mode's alone.
// This file and everything it imports is a chunk of its own, fetched with its models the first time
// walk mode is entered (walk.js); the page without walk mode asks for none of it. Its door shows a still made from
// this (../doorway.js), which gives way once a register's village stands: after a change to what the door shows,
// run scripts/render-door-stills.mjs.
//
//   createVillage(engine, { ahead })  resolves a village once the register on screen has it built, or null
//   village.ground            where a visitor may stand out there (ground.js)
//   village.start(visitor)    walk mode is on: frames are driven from now; visitor() returns
//                             { x, y, z, yaw, pitch, speed, out }: the eye, its pace, and whether it is past the door
//   village.stop()            walk mode is off
//   village.aim(from, way)    the figure or thing a ray meets: { id, point, distance }, or null
//   village.verb(aimed)       what F would do there: 'ask' (a figure), 'read' (a thing), 'call', 'stay', or ''
//   village.press(id)         does it; an 'ask' or a 'read' returns the slug of the post that is to open (posts.js)
//   village.point(id)         what the centre is on (the sign with its post's title shows by it), or null
//   village.settled()         resolves once every district is in, for the register on screen
//
// Some of its buildings are walked into (interiors/): their doors are the town's, and what is behind one is fetched when a visitor comes near it.
//
// The town is the forecourt and the districts round it (districts/). Entering walk mode fetches and builds the forecourt alone, which
// has a plain stand-in for each of the others (its models' groups until-<id>, and the backdrop); they are fetched and built after
// it, in slices between frames, the nearest first, each taking its stand-in's place in one frame (land() in build). A register that is
// built while the visitor is outside waits for the district they stand in.
// The engine builds it into each register (engine.annex, engine.js furnish()), so a register switch
// carries it as it carries the room: build() is that. What must outlive a register, the companion
// and who has been met, is kept by createVillage.
//
// The room does not change for it. Nothing here casts into the room's shadow maps; its lights are the
// pool's, outdoors; the threshold's old apron is the one thing of the room's that is hidden. Seen from
// inside, the town is drawn in the doorway and nowhere else, through a blind: the drum round the
// room, less the door, laid into the depth buffer before the town and taken out again after it, so
// a slit window still shows the sky and a wall nobody can see through costs nothing.
import { BOUNDS, CAST, FOUNTAIN, GROUND, HIDES, KEEPER_VERB, PIAZZA, STEPS, THINGS, TRACE } from './plan.js';
import { DISTRICTS } from './districts/index.js';
import { placeSign, postOf, titled } from './posts.js';
import { LIGHT, TOWN } from './paint.js';
import { DOOR, FOLK, height, makeGround, outside } from './ground.js';
import { makeCompanion } from './companion.js';
import { unbury } from './buried.js';
import { divide, lays, painter, smoothed, unstepped } from './batch.js';
import { KIND, makeBundle } from './bundle.js';
import { BODIES, LAMP_ROOM, WELL_LIGHT, gridOver, lampCells, lampGrid, villageMaterial } from './material.js';
import { clouds, ranges } from './distance.js';
import { sortOf } from './finish.js';
import { skyClock } from '../aurora.js';
import { makeFigure, throng } from './figures.js';
import { makeFlyers } from './flyers.js';
import { districtStandin, standin } from './standins.js';
import { makeSight } from './sight.js';
import { OPEN_MODAL } from '../../lib/openModal.js';
import { makeInteriors } from './interiors/index.js';
import { makeSound } from './sound.js';
import { pacing, sliced } from '../pace.js';
import { INTERIORS, within as inRoom } from './interiors/plan.js';

const SLICE_MS = 7;                                                   // how long a district's building holds the thread at a time, where frames are quick
const REST_MS = 34;                                                   // frames while the visitor stands: at most 30 a second, the room's breath included
const ASK_REACH = 7;
const CALL_REACH = 30;
const HAND = 2.7;                                                      // metres from an eye to a beast that a hand on it can reach
const SHADOW = 2048;                                                  // a side of each district's shadow map
const FORECOURT = { id: 'town', bounds: { x: [-42, 42], z: [14, 97] }, high: 17, lamps: { x: [-32, 32], z: [14, 84] },      // what its map covers, and its grid of lamps
  // Whose lamps reach it, of its neighbours': the square, the beds beside the porch, and the back walls of the library and the shrine, each lit by the post that stands
  // behind it. It may show 56 in all and shows 56: the violet lamp of the odeon's stage, which touched the beds' last metre alone, gave its place to the second post.
  areas: [{ x: [-32, 32], z: [31, 84] }, { x: [-30, 30], z: [14, 31] }, { x: [-24, -9], z: [93.9, 94] }, { x: [11.3, 20.7], z: [95, 95.1] }] };
const MOON = new Float32Array([-0.62, 0.64, 0.45]);                   // toward it: the south-west, over the west row (the storyboard's)
// Light outdoors, per register (material.js): sun scales the room's sun (by night it is the moon's own), sky and earth are the fill, room
// how much of the room's own fill comes out here (its hemisphere light, its environment).
// shut: what is left of the fill where no sky is seen.
const OPEN = {
  day: { sun: ['#fff3e6', 1.0], sky: ['#b4cdf4', 1.12], earth: ['#d2c2a8', 0.9], room: [0, 0.1], shut: ['#c4ac92', 0.38] },
  night: { sun: ['#cfd0ea', 3.4], sky: ['#7c86c0', 3.1], earth: ['#74688a', 2.3], room: [0.12, 0.4], shut: ['#a094b0', 0.27] },
};
// What wet stone, water and glass show of the sky (finish.js MIRROR): by day the horizon and the zenith, after hours the
// aurora's three bands; and how strongly.
const AIRS = { day: [['#f3ead9', 1], ['#5f9bd6', 1], ['#ffffff', 1]], night: [['#b45cff', 0.7], ['#ff4fc0', 0.6], ['#2fe3e6', 0.7]] };
const SHINE = { day: 0.9, night: 2.4 };
const HALO = { lantern: 1.5, porch: 1.6, ember: 1.7, fountain: 2.6, seal: 5, far: 2 };    // metres across: the glow in the air round a light, by night
const AIR = { lantern: 0.26, porch: 0.24, ember: 0.18, fountain: 0.3, seal: 0.3, hearth: 0.08, far: 0.95 };   // its strength; a hearth's lies over its own lit walls and burnt them yellow
const SEAL = [0, 14.03, 31.1];     // the seal in the pediment, by hand from civic.py ('lit-seal', py0 + 1.65 and ez1 - 0.26, and a hand before it): move both. Its light hangs over the forecourt, and a glow there lay on the great dragon's foot
// What a lamp in the models' lists is out here (paint.js LIGHT); the rest of the list was for the boards.
const LAMP = { 'lit-lamp': 'lantern', 'lit-fire': 'ember', 'lit-ember': 'ember', 'lit-water': 'fountain', 'lit-seal': 'seal', 'lit-window': 'shop' };
// And in the other districts, where the garden's and the stage's own colours light the ground too.
const LAMP_MORE = { 'lit-cyan': 'cyan', 'lit-magenta': 'magenta', 'lit-violet': 'violet', 'lit-wisp': 'wisp' };
const ROAMS = ['vlShadow', 'vlShadowM', 'vlLampAt', 'vlLampOf', 'vlCell', 'vlGrid'];     // what of a district's uniforms a figure takes with it from one to the next
const LAMP_SKIP = /^(table-|wisps)/;                                 // a candle on a table, a wisp: they glow, and light nothing
const CASTS = new Set(['porch', 'drum', 'middle', 'west', 'east', 'south']);
const LEAST = 0.0085;                                                // of the room through its door, a thing's half size over its distance: under this it is not drawn, 16 pixels on a screen 1080 tall
const UNSEEN = 1 << 6;                                                // the layer of what the eye is not shown of the room, and its shadow maps are (mirror.js has the seventh)
const FAR = ['backdrop'];                                            // what is behind the houses, painted by paint-<key>
const COUNTRY = /^paint-(hill|grass)$/;                       // and what of that is past the wall: the rest stands in for the districts until they are here
const files = (mode) => ['town-shell', 'town-' + mode, ...FAR];      // a visitor in one register fetches nothing of the other's dressing
/* global __NEAR_PEOPLE__, __VILLAGE_MODELS__ */
const rawOf = (name) => 'world/village/' + name + '.glb';
// In a build only the models it found are fetched; in development any may turn up while the server runs.
const pathOf = (name) => __VILLAGE_MODELS__[name] ?? (import.meta.env.DEV ? rawOf(name) : null);

// The forecourt's models, asked for before there is a room to build it by: a page opened at #walk is going to want them (World.jsx).
export const fetchAhead = (rig, mode) => { for (const name of files(mode)) if (pathOf(name)) rig.loadGlb(pathOf(name), rawOf(name)); };

export async function createVillage(engine, opts) {
  const ground = makeGround();
  const pet = makeCompanion(ground);
  const world = { pet, ground, missing: [], line: null, at: null, rooms: {}, wake: () => engine.wake() };
  const sound = makeSound(engine);
  let visitor = null;
  let off = null;
  let offFrame = null;
  let timer = 0;
  let last = 0;

  const now = () => engine.inspect().annex?.village ?? null;
  const make = (ctx) => build(ctx, world);
  if (!(await engine.annex(make, opts))) return null;

  // Frames: the engine draws on input; out here the figures move, so while the visitor is outside, or
  // can see out of the door, a frame follows REST_MS after the last. None while the tab is hidden, or once the engine sleeps (engine.js SLEEP_S).
  const awake = () => visitor && document.visibilityState === 'visible' && now()?.seen && !engine.asleep();
  function tock() {
    clearTimeout(timer);
    timer = awake() ? setTimeout(() => { if (awake()) engine.wake(); }, REST_MS) : 0;
  }
  function tick(t) {
    const v = visitor?.();
    const here = now();
    if (!v || !here) return false;
    const dt = last ? Math.min(0.1, Math.max(0, (t - last) / 1000)) : 0;
    last = t;
    world.at = v;
    pet.update(dt, v);
    here.update((t - engine.slept()) / 1000, dt, v);
    sound.update(v, here);
    return false;
  }

  // ---- what the centre of the view is on ----

  const COLUMN = ground.solids.filter((s) => s.id === 'column');
  function screened(from, way, reach) {                               // a column between
    for (let s = 0.2; s < reach; s += 0.2) {
      const x = from.x + way.x * s;
      const z = from.z + way.z * s;
      if (COLUMN.some((c) => Math.abs(x - c.x) < 0.6 && Math.abs(z - c.z) < 0.6)) return true;
    }
    return false;
  }
  const throughDoor = (from, way) => {
    if (from.z >= DOOR.to || outside(from.x, from.z)) return true;
    if (way.z <= 0) return false;
    return [DOOR.from, DOOR.to].every((z) => {
      const s = Math.max(0, (z - from.z) / way.z);
      return Math.abs(from.x + way.x * s) < DOOR.half && from.y + way.y * s < DOOR.h && from.y + way.y * s > 0;
    });
  };
  // What of a figure can be aimed at: an upright of its box's width where it stands. A long beast has more: touch, [how far before its middle, half its width] each.
  const uprights = (f) => {
    const { x, y, z } = f.mesh.position;
    if (!Array.isArray(f.actor.touch) || !f.box.h) return [{ f, x, y, z, r: f.box.r }];
    const yaw = f.mesh.rotation.y;
    return f.actor.touch.map(([along, r]) => ({ f, x: x + Math.sin(yaw) * along, y, z: z + Math.cos(yaw) * along, r }));
  };
  function aim(from, way) {
    const here = now();
    if (!here || !throughDoor(from, way)) return null;
    const flat = way.x * way.x + way.z * way.z;
    if (flat < 1e-6) return null;
    let best = null;
    for (const { f, x, y, z, r } of here.figures.flatMap(uprights)) {
      const s = ((x - from.x) * way.x + (z - from.z) * way.z) / flat;
      if (s <= 0 || (best && s > best.distance)) continue;
      const call = f.actor.verb === 'call';
      if (s > (call ? CALL_REACH : ASK_REACH)) continue;
      const wide = call ? Math.max(0.42, s * 0.035) : r + 0.12;
      const at = from.y + way.y * s;
      if (Math.hypot(from.x + way.x * s - x, from.z + way.z * s - z) > wide || at < y - 0.1 || at > y + f.box.h + (call ? wide * 0.6 : 0.12)) continue;
      if (screened(from, way, s) || here.indoors.walled(from, { x, y: at, z })) continue;
      best = { id: f.id, distance: s, point: { x, y: at, z } };
    }
    for (const t of here.things) {
      const s = meet(from, way, t);
      if (s === null || (best && s > best.distance) || screened(from, way, s)) continue;
      const point = { x: from.x + way.x * s, y: from.y + way.y * s, z: from.z + way.z * s };
      if (!here.indoors.walled(from, point)) best = { id: t.id, distance: s, point };
    }
    return best;
  }
  // How far along the ray it enters a thing's box, or null: past its reach, beside it, or from inside it.
  function meet(from, way, t) {
    if (from.z < (t.past ?? 0)) return null;
    let near = 0;
    let far = t.reach ?? ASK_REACH;
    for (const [o, d, lo, hi] of [[from.x, way.x, t.at[0] - t.half[0], t.at[0] + t.half[0]], [from.y, way.y, t.foot + t.y[0], t.foot + t.y[1]], [from.z, way.z, t.at[1] - t.half[1], t.at[1] + t.half[1]]]) {
      if (Math.abs(d) < 1e-9) {
        if (o < lo || o > hi) return null;
        continue;
      }
      const [a, b] = d > 0 ? [(lo - o) / d, (hi - o) / d] : [(hi - o) / d, (lo - o) / d];
      near = Math.max(near, a);
      far = Math.min(far, b);
      if (near > far) return null;
    }
    return near > 0 ? near : null;
  }
  const everything = [...THINGS, ...DISTRICTS.flatMap((d) => d.things), ...INTERIORS.flatMap((r) => r.things)];
  const actor = (id) => FOLK.find((a) => a.id === id);
  const thing = (id) => everything.find((t) => t.id === id);
  const postAt = (id) => postOf(thing(id)?.kind ?? id);
  const indoors = () => now()?.indoors;

  return {
    ground, aim, placeAt,
    verb(aimed) {
      if (aimed && thing(aimed.id)) return indoors()?.verb(aimed.id) ?? 'read';
      const a = aimed && actor(aimed.id);
      if (a?.touch) return aimed.distance < HAND ? 'stroke' : '';
      if (!a || !KEEPER_VERB[a.verb]) return '';
      if (a.verb === 'call') return pet.at.mode === 'follow' || pet.at.mode === 'lead' ? 'stay' : 'call';
      return postOf(a.id) ? 'ask' : '';
    },
    press(id) {
      const a = actor(id);
      if (a?.verb === 'call') {
        pet.press();
        engine.wake();
        return null;
      }
      if (a?.touch) {                                                  // a hand on a beast
        const f = now()?.figures.find((q) => q.id === id);
        const v = visitor?.();
        if (f?.touch && v && uprights(f).some(({ x, z }) => Math.hypot(v.x - x, v.z - z) < HAND + 0.3)) f.touch();
        engine.wake();
        return null;
      }
      if (a?.keeper) pet.meet(a.keeper);
      if (indoors()?.has(id)) {
        engine.wake();
        return indoors().press(id);
      }
      return postAt(id)?.slug ?? null;
    },
    settled: () => now()?.settled() ?? Promise.resolve(),
    following: () => pet.at.mode === 'follow' || pet.at.mode === 'lead',
    point(id) {
      const asked = id && (postAt(id) || indoors()?.has(id)) ? id : null;
      if (asked === world.line) return;
      world.line = asked;
      engine.wake();
    },
    start(fn) {
      visitor = fn;
      last = 0;
      off = engine.drive(tick);
      offFrame = engine.on('frame', tock);
      document.addEventListener('visibilitychange', tock);
      sound.start();
      engine.wake();
    },
    stop() {
      sound.stop();
      visitor = null;
      world.at = null;
      world.line = null;
      off?.();
      offFrame?.();
      document.removeEventListener('visibilitychange', tock);
      clearTimeout(timer);
      timer = 0;
    },
    again: (more) => engine.annex(make, more),                                 // walk mode entered again: a register built meanwhile has none
    // For the scripts (window.__village, development only). stand(id): an open spot that something can be asked
    // from and what to look at, [x, z] and { x, y, z }, about 4.5 m off, or as near to that as there is.
    stand(id) {
      const here = now();
      const f = here.figures.find((q) => q.id === id);
      const t = here.things.find((q) => q.id === id);
      const look = f ? { x: f.mesh.position.x, y: f.mesh.position.y + f.box.h * 0.7, z: f.mesh.position.z } : { x: t.at[0], y: t.foot + (t.y[0] + t.y[1]) / 2, z: t.at[1] };
      let best = null;
      for (let d = 1.5; d <= (t?.reach ?? 7); d += 0.5) {
        for (let k = 0; k < 48; k += 1) {
          const x = look.x + Math.sin((Math.PI * k) / 24) * d;
          const z = look.z + Math.cos((Math.PI * k) / 24) * d;
          if (!outside(x, z) || ground.clear(x, z) < 0.45) continue;
          const from = { x, y: height(x, z) + 1.6, z };
          const l = Math.hypot(look.x - x, look.y - from.y, look.z - z);
          if (aim(from, { x: (look.x - x) / l, y: (look.y - from.y) / l, z: (look.z - z) / l })?.id !== id) continue;
          const off = Math.abs(d - (t?.off ?? 4.5)) + 0.1 * Math.hypot(x - FOUNTAIN.at[0], z - FOUNTAIN.at[1]);   // from the open side
          if (off >= (best?.off ?? Infinity)) continue;
          best = { at: [x, z], look, off };
        }
      }
      return best;
    },
    probe: () => {
      const here = now();
      return {
        mode: engine.inspect().mode, built: !!here, seen: !!here?.seen, awake: !!timer, missing: [...world.missing], line: world.line,
        companion: { ...pet.at, look: !!pet.at.look, met: [...pet.met] },
        things: here?.things.map((t) => ({ id: t.id, post: postAt(t.id)?.slug ?? null, at: t.at, y: [t.foot + t.y[0], t.foot + t.y[1]] })) ?? [],
        lights: here?.lights.map((l) => l.name) ?? [],
        landed: here?.landed() ?? [],
        waiting: here?.waiting() ?? {},                             // what stands for each district that is not in yet
        visible: here?.shown() ?? null,
        figures: here?.figures.map((f) => ({ id: f.id, keeper: f.actor.keeper, kind: f.actor[engine.inspect().mode].kind, x: f.mesh.position.x, y: f.mesh.position.y, z: f.mesh.position.z, h: f.box.h, gave: f.gave?.() ?? 0, tris: Math.min(f.mesh.geometry.index.count, f.mesh.geometry.drawRange.count) / 3 })) ?? [],
        still: here?.still ?? null,
        interiors: here?.indoors.probe() ?? {},
        sound: sound.probe(),
      };
    },
  };
}

// ---- one register of it ----

async function build(ctx, world) {
  const { THREE, rig, palette, mode, scene, sun, yieldEach, renderer } = ctx;
  const day = mode === 'day';
  const scenes = {};
  const drawnMaps = (world.maps ??= detailMaps(ctx));                    // the same for both registers
  const pace = async () => { if (yieldEach) await yieldEach(); };
  const beasts = day ? null : import('./dragon.js').catch(() => null);  // the dragons' code: a visitor by day never fetches it, and one it does not reach has a roof without a dragon
  const coming = Promise.all(files(mode).map(async (name) => {
    const path = pathOf(name);
    scenes[name] = path && (await rig.loadGlb(path, rawOf(name)));
    if (!scenes[name]) {
      if (!world.missing.includes(name)) world.missing.push(name);
      scenes[name] = standin(THREE, name, mode);
    } else if (name.startsWith('town-')) {
      unbury(scenes[name]);
      await unstepped(lineless(scenes[name]), pace);
    }
    scenes[name].updateMatrixWorld(true);
    await pace();
  }));

  // ---- everything that stands still ----

  const group = new THREE.Group();
  group.name = 'village';
  const paint = painter({ rig, palette, mode });
  const heaps = piles(ctx, (name) => !CASTS.has(name));
  const world3 = new THREE.Vector3();
  const paintOf = (o) => paint(o.userData.paint ?? o.material.name);
  const until = {};                                                   // what stands for each district until it is in: meshes, by its id
  const farOf = (o) => paint(String(o.userData.paint ?? o.material.name).replace(/^stone-(?!dark).*/, 'stone-tufa'));   // the wall and the aqueduct are the town's own stone
  const lights = [];
  const light = (kind, name, pos, seen = pos, list = lights) => {     // seen: where the thing that burns is, for its halo
    const l = LIGHT[kind];
    const candela = l.candela * (day ? l.day ?? 0 : 1);
    if (candela > 0) list.push({ name, kind, color: l.color, candela, distance: l.distance, pos: pos.clone(), seen: seen.clone(), w: 1 });      // w: the part of it the engine's pool is not carrying
  };
  // The lamps a model file lists, as lights. d: the district whose file it is, or null for the forecourt.
  function lampsOf(scene, d = null, list = lights) {
    for (const [at, key, watts, whose] of scene.userData.lamps ?? []) {
      const kind = whose === 'detail-porch' ? 'porch' : LAMP[key] ?? (d && LAMP_MORE[key]);
      if (!kind || LAMP_SKIP.test(whose)) continue;
      const seen = new THREE.Vector3(...at);
      const pos = seen.clone();
      if (whose === 'mensa') pos.add(world3.set(-1.3, 1.5, 0));         // over the hoard, not in the drake that lies on it
      if (kind === 'fountain') pos.y = WELL_LIGHT;                 // under the big bowl: at the water it lit half the pedestal
      if (kind === 'ember' && (whose === 'forge' || whose === 'oven')) pos.x -= 1.1;     // a hearth's light stands out of its mouth: at the coals it burnt the hearth's own walls white
      const before = list.length;
      light(kind, whose + '@' + at[0] + ',' + at[2], pos, seen, list);
      if (list.length === before) continue;
      if (kind === 'lantern') list[before].candela *= whose === 'mensa' ? 0.2 : Math.min(1.1, Math.max(0.35, watts / 130));
      list[before].candela *= d?.lamps[whose] ?? 1;
    }
  }
  function together(list) {
    for (let i = 0; i < list.length; i += 1) {
      if (list[i].kind !== 'lantern') continue;
      const near = list.filter((l) => l.kind === 'lantern' && l.pos.distanceTo(list[i].pos) < 4.2);
      if (near.length < 2) continue;
      const sum = near.reduce((n, l) => n + l.candela, 0);
      const pos = near.reduce((v, l) => v.addScaledVector(l.pos, l.candela / sum), new THREE.Vector3());
      const one = { ...list[i], pos, candela: Math.min(sum * 0.75, LIGHT.lantern.candela * 2) };
      const first = list.indexOf(near[0]);
      for (const l of near) list.splice(list.indexOf(l), 1);
      list.splice(first, 0, one);
    }
  }

  // ---- the register's light (material.js) ----

  const tint = ([css, k]) => rig.color(css, k);
  const table = randoms(ctx);
  const maps = await drawnMaps;
  const uniforms = {
    vlTable: { value: table.texture }, vlFine: { value: table.fine }, vlVeins: rig.FLOOR_MAPS, vlMapA: { value: maps[0] }, vlMapB: { value: maps[1] }, vlRoom: { value: new Float32Array(OPEN[mode].room) }, vlSky: { value: tint(OPEN[mode].sky) }, vlEarth: { value: tint(OPEN[mode].earth) },
    vlShut: { value: rig.color(...OPEN[mode].shut) },
    vlTime: { value: 0 }, vlLift: { value: 1 }, vlBrick: { value: rig.color(TOWN['stone-brick'][day ? 0 : 1]) }, vlBronze: { value: rig.color(TOWN['lit-line'][0]) }, vlClean: { value: rig.color(TOWN['stone-marble'][day ? 0 : 1]) }, vlStucco: { value: rig.color(TOWN['stone-drum'][day ? 0 : 1]) }, vlMoss: { value: rig.color(day ? '#7d7a52' : '#2b3a3c') },
    vlAir: { value: AIRS[mode].map(([css, k]) => { const c = rig.color(css, k); return new THREE.Vector4(c.r, c.g, c.b, SHINE[mode]); }) },
  };
  const toSun = day ? sun.clone().normalize() : new THREE.Vector3(...MOON).normalize();
  // A district as it stands in this register: its meshes, and the uniforms that are its own, its shadow map, its lamps and who is in it.
  function district(d, own) {
    const mine = {
      ...uniforms, vlSunDir: { value: toSun }, vlSun: { value: rig.color(...OPEN[mode].sun) }, vlTexel: { value: 1 / SHADOW }, vlShadow: { value: null }, vlShadowM: { value: new THREE.Matrix4() },
      vlGlintAt: { value: new Float32Array(LAMP_ROOM[mode].most * 4) }, vlGlintOf: { value: new Float32Array(LAMP_ROOM[mode].most * 4) }, vlLampAt: { value: new Float32Array(LAMP_ROOM[mode].most * 4) }, vlLampOf: { value: new Float32Array(LAMP_ROOM[mode].most * 4) }, vlCell: { value: lampCells({ THREE }) }, vlGrid: { value: new THREE.Vector4() },
      vlBody: { value: new Float32Array(BODIES * 4) }, vlBodyR: { value: new Float32Array(BODIES) },
    };
    const stood = new THREE.Group();
    stood.name = 'village-' + d.id;
    const smooth = ctx.renderer.getContextAttributes().antialias;
    const materials = Object.fromEntries(['wall', 'floor', 'land', 'stone', 'cards', 'soft'].map((sort) => [sort, villageMaterial(ctx, mode, mine, { sort, smooth })]));
    return { id: d.id, d, own, uniforms: mine, materials, stood, lit: [], figures: [], people: [], depth: null };
  }
  const home = district(FORECOURT, lights);
  // The card is the longest part of a first visit's wait: seconds, for programs it has never seen, with the page's thread at rest. So it is given the
  // town's at once, one small thing of each kind to draw, and works at them while the files come and the pieces are laid.
  const early = ctx.early ?? (() => {});
  const heralds = new THREE.Group();
  for (const [sort, material] of Object.entries(home.materials)) {
    const one = makeBundle(ctx, { cards: sort === 'cards' || sort === 'soft', whole: sort === 'soft' });
    one.add(new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1)), new THREE.Matrix4(), paint('stone-tufa'));
    heralds.add(Object.assign(await one.build(), { material }));
  }
  early(heralds);
  const cast = flatReady(ctx, heralds.children[0].geometry);
  const painted = Promise.all([ranges(ctx, table, toSun, pace), ...(day ? [clouds(ctx, table, toSun, pace)] : [])]);
  cast.catch(() => {});
  painted.catch(() => {});                                            // heard of where it is waited for

  await coming;

  const doors = {};                                                   // the leaves of the buildings that are walked into (interiors/index.js)
  let dragon = null;                                                  // after hours, on the Workshop's roof
  const dragons = await beasts;
  const flyers = makeFlyers(ctx, { day, sun, makeDrakes: dragons?.makeDrakes });                       // what is in the air, and what roosts
  early(flyers.group);
  for (const name of files(mode)) {
    for (const top of scenes[name].children) {
      if (top.name === 'sky' && !day && (!dragons || (dragon = await sliced(dragons.makeDragon(ctx, top), pace)))) continue;
      if (/^door-/.test(top.name)) doors[top.name] = top;
      if (/^(part|lay|fig|door)-/.test(top.name)) continue;
      if (!FAR.includes(name)) top.traverse((o) => { if (o.isMesh) heaps.pile('solid', top.name).add(o, o.matrixWorld, paintOf(o), { gone: o.userData.gone }); });
      else top.traverse((o) => {
        if (!o.isMesh) return;
        if (COUNTRY.test(o.userData.paint ?? o.material.name)) heaps.pile('solid', 'far').add(/hill$/.test(o.userData.paint ?? o.material.name) ? smoothed(ctx, o) : o, o.matrixWorld, farOf(o), { vast: true });
        else for (const [key, some] of divide(ctx, o, (x, z) => ((x > 4.6 && x < 17 && z > 117 && z < 136.6) || (x < -4.6 && x > -13.5 && z > 137 && z < 147.6) ? '' : districtOf(x, z)))) if (key) heaps.pile('solid', 'until-' + key).add(some, o.matrixWorld, farOf(o));     // where it has a house the garden is, and the dovecote: their own stand-ins do
      });
    }
    await pace();
  }
  if (dragon) early(dragon.group);
  for (const d of DISTRICTS) districtStandin(THREE, d, (box, at) => heaps.pile('solid', 'until-' + d.id).add(box, at, paint('stone-tufa')));
  wayLine(ctx, heaps.pile('solid', 'line'), paint, 'town');

  for (const name of files(mode)) lampsOf(scenes[name]);
  // Lanterns that hang together light together: each keeps its own halo, but every light is worked out for
  // every spot outdoors, and nine in one tree are one glow on the ground.
  const glows = lights.map((l) => ({ ...l }));
  together(lights);
  for (const b of TRACE.branches) light('node', 'node-' + b.to, world3.set(b.run[1][0], GROUND + 0.5, b.run[1][1]));

  // Each district is lit by its own lamps and by its neighbours' that reach it.
  function relight(all) {
    for (const s of all) {
      const at = s.d.lamps?.x ? s.d.lamps : s.d.bounds;
      const reaches = (l) => (s.d.areas ?? [at]).some(({ x, z }) => Math.hypot(Math.max(0, x[0] - l.pos.x, l.pos.x - x[1]), Math.max(0, z[0] - l.pos.z, l.pos.z - z[1])) < l.distance);
      // Its own come first; of its neighbours', the nearest, as many as there is room for. Only its own can be too many.
      const far = (l) => Math.min(...(s.d.areas ?? [at]).map(({ x, z }) => Math.hypot(Math.max(0, x[0] - l.pos.x, l.pos.x - x[1]), Math.max(0, z[0] - l.pos.z, l.pos.z - z[1])))) / l.distance;
      const near = all.filter((o) => o !== s).flatMap((o) => o.own.filter(reaches)).sort((a, b) => far(a) - far(b));
      if (s.own.length > LAMP_ROOM[mode].most) console.info('world: ' + s.id + ' has ' + s.own.length + ' lamps, more than it can show');
      s.lit = [...s.own, ...near].slice(0, LAMP_ROOM[mode].most);
      const grid = gridOver(at);
      s.uniforms.vlLampAt.value.fill(0);
      s.uniforms.vlLampOf.value.fill(0);
      s.lit.forEach((l, i) => {
        const c = rig.color(l.color, l.candela);
        s.uniforms.vlLampAt.value.set([l.pos.x, l.pos.y, l.pos.z, l.distance], i * 4);
        s.uniforms.vlLampOf.value.set([c.r, c.g, c.b, l.w], i * 4);
      });
      s.uniforms.vlGrid.value.set(grid.x, grid.z, grid.step, grid.deep);
      lampGrid(s.lit, grid, s.uniforms.vlCell.value);
    }
  }
  const stages = [home];                                             // the forecourt, and each district as it comes in
  relight(stages);
  const still = { triangles: 0, meshes: 0 };
  // A district's piles as meshes, into its group.
  async function stand(s, own, pace_) {
    for (const [key, bundle] of own.all) {
      const [sort, place, lent] = key.split('|');
      const mesh = await bundle.build(pace_);
      if (!mesh) continue;
      mesh.material = s.materials[sort];
      mesh.name = 'village-' + (s === home ? '' : s.id + '-') + place + (lent && '@' + lent) + '-' + sort;
      Object.assign(mesh.userData, { group: place, sort, soft: sort === 'soft', lent: lent || null });
      if (place.startsWith('until-')) (until[place.slice(6)] ??= []).push(mesh);
      s.stood.add(mesh);
      still.triangles += mesh.geometry.drawRange.count / 3;
      still.meshes += 1;
      await pace_();
    }
  }
  for (const name of files(mode)) {
    await lays(ctx, scenes[name], paint, heaps.pile, (g) => (/^until-|@/.test(g) ? g : ''), pace);
    await pace();
  }

  // ---- the cast ----

  const figures = [];
  async function people(s, cast, scene, own_) {
    for (const actor of cast) {
      const roams = actor.verb === 'call';                              // the companion and its friends go anywhere: lit as the district they are in is
      const own = roams ? { ...s.uniforms, ...Object.fromEntries(ROAMS.map((k) => [k, { value: s.uniforms[k].value }])) } : s.uniforms;
      const f = await makeFigure(ctx, actor, own, scene?.getObjectByName('fig-' + actor[mode].figure) ?? standin(THREE, 'town-' + mode, mode).getObjectByName('fig-' + actor[mode].figure), s === home ? pace : slice, s === home && !roams);
      f.mesh.renderOrder = -11;
      f.update(0, 0, null, roams ? world.pet.at : null);
      f.lit = roams ? own : null;
      figures.push(f);
      if (!roams) s.figures.push(f);
      s.people.push(f.mesh);
      const alone = roams && await throng(ctx, own, [f], pace);         // drawn by itself, for the light it has of its own, but as the others are: a program for one took the card a quarter of a second
      if (alone) s.people.push(Object.assign(alone, { name: 'village-roamer' }));
      if (alone) f.drawn = alone;
      if (!roams && f.box.h) for (const { geometry, paint: as, dyed } of f.likeness()) own_.pile('solid', 'cast').add({ geometry }, f.mesh.matrixWorld.clone().identity(), as, { kind: KIND.away, who: f, dyed });
      await pace();
    }
    const together = await throng(ctx, s.uniforms, s.figures, s === home ? pace : slice);
    if (together) s.people.push(together);
  }
  await people(home, CAST, scenes['town-' + mode], heaps);                // of coarse bodies, all but the companion: nobody is nearer than the square until the door is open
  early(Object.assign(new THREE.Group(), { children: [...home.people] }));      // lent, not moved
  const roamers = figures.filter((f) => f.lit);

  const indoors = makeInteriors(ctx, { mode, state: world.rooms, ground: world.ground, maps: drawnMaps, leaves: doors });
  indoors.hang(heaps.pile('solid', 'east'), paintOf);
  await stand(home, heaps, pace);
  await cast;
  await ctx.hush?.();                                                 // the shadows are one long draw for the card
  await shade(ctx, home, stages, pace);
  group.add(home.stood, ...home.people);
  if (dragon) group.add(dragon.group);
  group.add(flyers.group);

  // ---- the air round the lights, the blind, the sign ----

  const distance = await painted;
  group.add(...distance.map((d) => d.mesh), ...(day ? [] : [halos(ctx, [...glows, ...afar(ctx, scenes['town-night'])]), beam(ctx)]));
  const blinds = blind(ctx);
  group.add(...blinds);
  const board = postSign(ctx);
  group.add(board.mesh);
  const footed = (t) => { const own = { ...t, ...t[mode] }; return { ...own, foot: own.foot ?? height(...own.at) }; };
  const things = THINGS.map(footed);
  indoors.hung(home.stood, things, 'town', home.materials.wall);

  // The room's own things, for what the doorway shows of them from outside.
  const room = [];
  const sphere = new THREE.Box3();
  scene.updateMatrixWorld(true);
  for (const child of scene.children) {
    if (child.name === 'sky' || child.name === 'lights' || child === group) continue;
    child.traverse((o) => {
      if (!o.isMesh && !o.isSprite && !o.isPoints) return;
      const s = sphere.setFromObject(o);
      if (s.isEmpty()) return;
      if (s.max.x - s.min.x > 100) return;                              // the sky and its stars
      const more = child.name === 'station-card' ? 1.5 : 0.1;            // the card turns and leans
      room.push({ o, built: child.name === 'shell', box: s.clone().expandByScalar(more), r: s.getSize(world3).length() / 2 + more });
    });
  }
  scene.traverse((o) => { if (o.isLight && o.castShadow) o.shadow.camera.layers.mask |= UNSEEN; });      // three then asks this camera what casts, and not the eye's
  const apron = scene.getObjectByName('door-apron');

  // ---- the other districts, after it ----

  let gone = false;
  let fur = null;
  let landing = null;
  const landed = [];
  // Its own slices: what is built while the visitor walks gives every frame its turn.
  const slice = pacing(() => new Promise((go) => setTimeout(go, 0)), undefined, SLICE_MS);
  // The people on the square get their own bodies once the town stands (makeFigure(), rough), all in one step, each in the pose they are in.
  let filling = null;
  const filled = () => (filling ??= fill().catch((e) => console.warn('world: the people kept their coarse bodies', e)));
  async function fill() {
    const calm = () => (world.at ? slice() : pace());                  // at the page's idle times while nobody walks
    const own = new Map();
    for (const f of home.figures) {
      if (gone) return;
      if (f.fill) own.set(f, await f.fill(calm));
    }
    if (gone || !own.size) return;
    const mesh = await throng(ctx, home.uniforms, home.figures.map((f) => (own.has(f) ? Object.create(f, { geometry: { value: own.get(f).geometry } }) : f)), calm);
    if (gone) return;
    const was = group.getObjectByName('village-throng');
    for (const [f, body] of own) f.take(body);
    group.add(mesh);
    group.remove(was);
    was.geometry.dispose();
    was.material.dispose();
    world.wake();
  }
  async function land(d) {
    if (gone || landed.includes(d.id)) return;
    const parts = await Promise.all([d.id + '-shell', d.id + '-' + mode].map(async (name) => {
      const path = pathOf(name);
      const scene = path && (await rig.loadGlb(path, rawOf(name)));
      if (scene) {
        unbury(scene);
        await unstepped(lineless(scene), slice);
      }
      else if (!world.missing.includes(name)) world.missing.push(name);
      scene?.updateMatrixWorld(true);
      return scene;
    }));
    if (gone || !parts[0]) return;                                    // without its models what stands in for it stays
    const s = district(d, []);
    const own = piles(ctx, (name) => name === 'ground' || name === 'line');
    for (const scene of parts) {
      if (!scene) continue;
      lampsOf(scene, d, s.own);
      for (const top of scene.children) {
        if (/^door-/.test(top.name)) doors[top.name] = top;
        if (/^(part|lay|fig|door)-/.test(top.name) || flyers.take(top)) continue;
        top.traverse((o) => { if (o.isMesh) own.pile('solid', top.name).add(o, o.matrixWorld, paintOf(o), { gone: o.userData.gone }); });
      }
      await slice();
      await lays(ctx, scene, paint, own.pile, (g) => g, slice);
      await slice();
    }
    if (d.id === 'south') wayLine(ctx, own.pile('solid', 'line'), paint, 'south');
    indoors.hang(own.pile('solid', 'doors'), paintOf, d.id);           // the shut leaves of its buildings that are walked into
    const shine = s.own.map((l) => ({ ...l }));
    together(s.own);
    for (const [x, z] of d.nodes) light('node', 'node-' + d.id, world3.set(x, height(x, z) + 0.5, z), undefined, s.own);
    await people(s, d.cast, parts[1], own);
    await stand(s, own, slice);
    await slice();
    const all = [...stages, s];
    await shade(ctx, s, all, slice);
    if (gone) {
      s.depth?.dispose();
      return;
    }
    // What no other district had: drawn at once, each kind held the frame that first saw it.
    const halo = !day && shine.some((l) => HALO[l.kind]) ? [halos(ctx, shine)] : [];
    await ctx.prime?.(Object.assign(new THREE.Group(), { children: [...s.people, ...flyers.come, ...halo] }));      // lent, not moved
    if (gone) {
      s.depth?.dispose();
      return;
    }
    // In one task: it stands, and what stood for it is gone.
    flyers.enter();
    stages.push(s);
    relight(stages);
    group.add(s.stood, ...s.people);
    if (halo.length) group.add(...halo);
    for (const m of until[d.id] ?? []) m.userData.gone = true;
    for (const m of home.stood.children) if (m.userData.lent === d.id) m.material = s.materials[m.userData.sort];
    things.push(...d.things.map(footed));
    indoors.hung(s.stood, things, d.id, s.materials.wall);
    landed.push(d.id);
    world.wake();                                                     // nothing else may be drawing: the engine sleeps when nobody is there
  }
  const far = ({ bounds: { x, z } }) => (world.at ? Math.hypot(Math.max(0, x[0] - world.at.x, world.at.x - x[1]), Math.max(0, z[0] - world.at.z, world.at.z - z[1])) : z[0]);
  // The rest of the town, the nearest first; then every district's shadows again, now that its neighbours stand.
  let begun = false;                                                  // the shader all houses share is made, and their own may be
  const rest = () => (landing ??= (async () => {
    await filled();
    if (day && !fur) fur = await import('./fur.js').then(({ makeFur }) => makeFur(ctx, roamers.map((f) => ({ f, drawn: f.drawn })))).catch((e) => void console.warn('world: no fur', e));      // a trial
    world.wake();
    await indoors.ahead();
    begun = true;
    for (let left = [...DISTRICTS]; left.length; left = left.slice(1)) {
      left.sort((p, q) => far(p) - far(q));
      await land(left[0]);
    }
    for (const s of stages) {
      if (gone) return;
      await shade(ctx, s, stages, slice);
    }
    performance.mark('walk:districts');                                // for scripts/measure-walk.mjs
    await world.ground.ways(slice);                                    // the way round is worked out now, not at the first call for it
  })().catch((e) => console.warn('world: a district did not come', e)));

  const village = { figures, things, lights, still, indoors, seen: true, settled: rest, landed: () => [...landed], waiting: () => Object.fromEntries(DISTRICTS.map((d) => [d.id, (until[d.id] ?? []).filter((m) => !m.userData.gone).length])), shown: () => { let n = 0; let of = 0; for (const s of stages) for (const m of s.stood.children) { of += 1; if (m.visible) n += 1; } return [n, of]; }, update: (t, dt, v) => update(t, dt, v) };
  const less = window.matchMedia('(prefers-reduced-motion: reduce)');      // then all cloth hangs still
  const stageAt = (x, z) => stages.find((s) => s.id === districtOf(x, z)) ?? home;
  let masked = false;

  // Whom the shader gives a shadow in a district: of those in it, the BODIES nearest the visitor, each in a slot of their own. Who comes nearer than another by CLOSER takes
  // their slot once that one's shadow has shrunk away, and theirs grows; the soft one figures.js lays under everybody comes and goes against it (cede()).
  // Who has no soft one has a slot only if they are among the first.
  const FIRST = 10;
  const CLOSER = 1.2;
  const TURN = 0.45;                                                   // seconds a shadow takes to come or go
  const nobody_ = (f) => f.body?.h > 0;
  function nearest(s, dt, v) {
    const slots = (s.slots ??= Array(BODIES).fill(null));
    s.casts ??= [...roamers, ...s.figures.filter((f, i) => f.cedes || i < FIRST - roamers.length)].filter(nobody_);
    const held = new Set(slots.filter(Boolean).map((k) => k.who));
    const off = (f) => (v ? Math.hypot(f.mesh.position.x - v.x, f.mesh.position.z - v.z) - (held.has(f) ? CLOSER : 0) : 0);
    const want = new Set(s.casts.map((f) => [off(f), f]).sort((p, q) => p[0] - q[0]).slice(0, BODIES).map(([, f]) => f));
    slots.forEach((k, i) => {
      if (!k) return;
      k.much = Math.min(1, Math.max(0, k.much + (want.has(k.who) ? 1 : -1) * (Math.min(dt, 0.05) / TURN)));
      if (k.much === 0 && !want.has(k.who)) {
        k.who.cede?.(0);
        slots[i] = null;
      }
    });
    for (const who of want) {
      const free = slots.indexOf(null);
      if (free < 0) break;
      if (!held.has(who)) slots[free] = { who, much: dt ? 0 : 1 };
    }
    return slots;
  }

  // Who is met in a body of their own, close by (near.js; a trial): its code is asked for with the first of them a visitor comes to.
  const NEAR = new Set(__NEAR_PEOPLE__);      // public/world/near is the list (vite.config.js)
  const met = { list: null, asked: false, camera: null };
  function near(v) {
    if (!v) return;
    if (!met.asked && home.figures.some((f) => NEAR.has(f.id) && Math.hypot(f.mesh.position.x - v.x, f.mesh.position.z - v.z) < 16)) {
      met.asked = true;
      import('./near.js').then(({ makeNear }) => { if (gone) return; met.list = home.figures.filter((f) => NEAR.has(f.id)).map((f) => makeNear(ctx, f, home.uniforms, f.id, world.wake)); world.wake(); }).catch((e) => console.warn('world: nobody nearer', e));
    }
    for (const one of met.list ?? []) one.update(v, met.camera);
  }

  function update(t, dt, v) {
    uniforms.vlTime.value = t % 600;
    uniforms.vlLift.value = less.matches ? 0 : mode === 'day' ? 1 : 0.5;      // after hours the air is nearly still
    dragon?.update(t, dt, v);
    flyers.update(dt, v);
    indoors.update(t, dt, v);
    for (const f of figures) f.update(t, dt, v, f.lit ? world.pet.at : null);
    if (day) near(v);
    fur?.update(v);
    for (const f of roamers) {
      const s = stageAt(f.mesh.position.x, f.mesh.position.z);
      for (const k of ROAMS) f.lit[k].value = s.uniforms[k].value;
    }
    for (const s of stages) {
      s.uniforms.vlBody.value.fill(0);
      for (const [i, f] of nearest(s, dt, v).entries()) {
        if (!f) continue;
        const p = f.who.mesh.position;
        const much = f.much * f.much * (3 - 2 * f.much);
        s.uniforms.vlBody.value.set([p.x, height(p.x, p.z), p.z, f.who.body.h * much], i * 4);
        s.uniforms.vlBodyR.value[i] = f.who.body.r * much;
        f.who.cede?.(much);
      }
    }
    const f = figures.find((q) => q.id === world.line);
    const s = !f && things.find((q) => q.id === world.line);
    if (f || s) board.near(dt, figures.filter((q) => q.head && Math.hypot(q.mesh.position.x - v.x, q.mesh.position.z - v.z) < KEEPS_OFF + 0.6 && !indoors.walled({ x: v.x, y: height(v.x, v.z) + 1.6, z: v.z }, { x: q.mesh.position.x, y: q.mesh.position.y + q.head.at.y, z: q.mesh.position.z })));
    if (f) board.show({ x: f.mesh.position.x, z: f.mesh.position.z, top: f.mesh.position.y + f.box.h + 0.12, side: 0 }, postOf(f.id));
    else board.show(s ? { x: s.at[0], z: s.at[1], top: s.foot + (s.sign?.top ?? s.y[1]), side: s.sign?.side ?? 0 } : null, s && (indoors.sign(s.id) ?? postOf(s.kind ?? s.id)));
  }

  // The door from where the eye is, as four planes: what lies outside them is not seen through it.
  const corner = [[-1, 0], [1, 0], [1, 1], [-1, 1]].map(([x, y]) => new THREE.Vector3(x * DOOR.half, y * DOOR.h + (y ? 0.05 : -0.5), DOOR.to));
  const planes = Object.assign(corner.map(() => new THREE.Vector3()), { past: DOOR.to });      // and nothing north of it is seen through it
  const a = new THREE.Vector3();
  const b = new THREE.Vector3();
  function cone(eye) {
    corner.forEach((c, i) => {
      a.subVectors(c, eye);
      b.subVectors(corner[(i + 1) % 4], eye);
      planes[i].crossVectors(a, b).normalize();
    });
    a.set(0, DOOR.h / 2, DOOR.to).sub(eye);
    if (planes[0].dot(a) < 0) for (const p of planes) p.negate();
  }
  const size = new THREE.Vector2();
  const boxInCone = ({ min, max }, eye) => planes.every((p) => p.dot(a.set(p.x > 0 ? max.x : min.x, p.y > 0 ? max.y : min.y, p.z > 0 ? max.z : min.z).sub(eye)) > 0);
  const inCone = (c, r) => planes.every((p) => p.dot(a.copy(c)) > -r);
  const rel = new THREE.Vector3();
  function mask(eye, none) {                                          // null: the whole room again; none: nothing of it, from where its door does not show
    if (!eye && !masked) return;
    masked = !!eye;
    if (eye && !none) cone(eye);
    const far = eye ? Math.hypot(eye.x, eye.z - DOOR.to) : 0;
    const least = Math.min(1, Math.max(0, far - 6) / 12) * far * LEAST;    // from out on the piazza the small things in there are a few pixels, behind the columns
    for (const { o, box, r } of room) o.layers.mask = !eye || (!none && r > least && boxInCone(box, eye)) ? 1 : UNSEEN;
  }
  // Inside, with the door in the frame: the room's own walls and stairs that are not in it. three asks that of the ball round each, and most are long and thin.
  function trim() {
    masked = true;
    for (const { o, box, built } of room) o.layers.mask = built && !sight.inView(box) ? UNSEEN : 1;
  }
  // Whether any of the doorway is in the frame.
  const clip = corner.map(() => new THREE.Vector4());
  function doorInFrame(camera) {
    corner.forEach((c, i) => clip[i].set(c.x, c.y, c.z, 1).applyMatrix4(camera.matrixWorldInverse).applyMatrix4(camera.projectionMatrix));
    return !['x', 'y'].some((k) => clip.every((p) => p[k] > p.w) || clip.every((p) => p[k] < -p.w));
  }

  const sky = scene.getObjectByName('sky-dome')?.material.uniforms.open ?? null;
  const doorway = new THREE.Box3(new THREE.Vector3(-DOOR.half, 0, DOOR.to), new THREE.Vector3(DOOR.half, DOOR.h, DOOR.to + 0.1));
  const sight = makeSight(ctx, [...HIDES, ...DISTRICTS.flatMap((d) => d.hides)], mode);
  const hushed = [];
  const html = document.documentElement;
  const covered = () => html.hasAttribute('data-walk-panel') || html.getAttribute('data-match') === 'open' || !!document.querySelector(OPEN_MODAL);      // what lies over the town: as walk.js busy()
  function placeFrame({ eye, walking, camera, held, lampOf }) {
    met.camera = camera;
    const round = Math.hypot(eye.x, eye.z) > 15.5 && world.at?.out !== false;      // past the rotunda's wall, on any side of it; the back of a bay is as far out, and indoors
    const out = eye.z > DOOR.to - 0.3 || round;
    if (walking) rest();
    else filled();
    for (const o of hushed) o.visible = true;
    hushed.length = 0;
    if (walking && begun) indoors.pause(camera, covered());
    const { inside, shows, planes: through } = indoors.place({ eye, camera });
    if (walking && out && eye.z <= DOOR.to) camera.near = 0.12;         // engine.js NEAR_OUT, which it gives in front of the door alone
    apron.visible = !walking;
    if (sky) sky.value = walking ? Math.min(1, Math.max(0, (eye.z - DOOR.to) / 10, round ? (Math.hypot(eye.x, eye.z) - 15.5) / 6 : 0)) : 0;   // the sky opens as the visitor comes out through the porch
    const seen = walking && (out || doorInFrame(camera));
    group.visible = seen;
    village.seen = seen;
    // Nearest first, the leaves after everything solid, and the country beyond the walls last, though its box is round the visitor: what is hidden is then never shaded.
    const meshes = stages.flatMap((s) => s.stood.children);
    if (seen) {
      if (!out) cone(eye);
      if (shows) sight(meshes, eye, out ? through : planes, camera, renderer.getSize(size).y, !!inside);
      for (const f of figures) if (f.box.h) f.show(eye, out ? sight.behind(f.around(), eye) || (!!through && !through.every((p) => p.dot(rel.subVectors(f.mesh.position, eye)) > -2.4)) : !inCone(rel.subVectors(f.mesh.position, eye), 2.4));
      const drawn = meshes.filter((m) => m.visible && !m.userData.soft);
      for (const m of drawn) m.userData.near += { cards: 1e3, land: 2e3 }[m.userData.sort] ?? 0;
      drawn.sort((p, q) => p.userData.near - q.userData.near).forEach((m, i) => { m.renderOrder = -11 + (i / drawn.length) * 0.4; });
    }
    // Inside a building, with none of its openings in the view, nothing of the town is drawn.
    if (inside && !shows) for (const o of group.children) if (o.visible && o !== board.mesh && !/^inside-/.test(o.name)) { o.visible = false; hushed.push(o); }
    for (const m of blinds) m.visible = !out;
    // Outdoors the room is drawn only where the door shows it, whatever else the frame has to do: the backs of its bays stand out through the drum's wall.
    if (walking && seen && !out) trim();
    else mask(walking && (round || eye.z > DOOR.to + 0.4) ? eye : null, eye.z <= DOOR.to + 0.4 || (out && sight.behind(doorway, eye)));
    if (!seen) return;
    for (const l of lights) l.w = 1;
    for (const h of held) {
      const l = lampOf(h);
      if (l) l.w = 1 - h.level * h.level * (3 - 2 * h.level);          // the pool's own easing (engine.js fillPool)
    }
    for (const s of stages) s.lit.forEach((l, i) => { s.uniforms.vlLampOf.value[i * 4 + 3] = l.w; });
  }

  // A register built while the visitor is out there comes up with the ground they stand on.
  world.ground.dress(mode);
  if (world.at?.out) {
    const here = DISTRICTS.find((d) => d.id === districtOf(world.at.x, world.at.z));
    if (here) await land(here);
    await indoors.ready(world.at);
    if (ctx.held?.()) {
      await indoors.ahead();
      await indoors.behind(world.at, 600);
    }
  }

  return {
    group, village, lights,
    place: placeFrame,
    dispose() {
      gone = true;
      for (const one of met.list ?? []) one.dispose();
      indoors.dispose();
      for (const s of stages) {
        s.depth?.dispose();
        s.uniforms.vlCell.value.dispose();
      }
      for (const h of heralds.children) h.geometry.dispose();
      for (const d of distance) d.dispose();
      table.dispose();
      apron.visible = true;
      if (sky) sky.value = 0;
      for (const s of stages) for (const m of Object.values(s.materials)) m.dispose();
      for (const f of figures) f.dispose();
      dragon?.dispose();
      flyers.dispose();
    },
  };
}

// ---- the way line ----
//
// The commit graph from the room's floor (shell.js) to the ends of its branches (plan.js TRACE): bronze plates let into the stone, one width and
// one make from the door to the last node. Each is a piece that knows its place on itself (bundle.js, o.own), from which finish.js ('brass') cuts
// its joints, beads and screws, so a plate may lie any way round. The models' own strips and nodes are left out as they load.
function lineless(model) {
  const theirs = [];
  model.traverse((o) => { if (/^lit-(line|node)$/.test(o.userData.paint ?? o.material?.name)) theirs.push(o); });
  for (const o of theirs) o.removeFromParent();
  return model;
}
const FALL = 1.6;                                                     // metres the line takes to come down off the threshold
const RISE = 0.8;                                                     // and to come up onto the street's setts
const PROUD = 0.006;                                                  // how far it stands over whatever it is let into
const OVER = { door: 0.06 + PROUD, porch: PROUD, paving: GROUND + PROUD, road: GROUND + 0.05 + PROUD, kerb: GROUND + 0.16 + PROUD };
const HANDS = 91;                                                     // where the forecourt's part of the street hands over to the south's (export_site.py SOUTH)
const UNDER = [0.006, 0.0008];                                        // a plate that butts against another's side goes this far under its edge, this much lower: flush, the paving showed through in dots
const RINGS = 28;                                                     // plates in the fountain's ring (finish.js counts them too)
const MEETS = [0.004, 0.008];                                         // a casting where one branch leaves the main line, or two: this much longer each way than it is wide, by which finish.js tells them
function wayLine({ THREE }, pile, paint, part) {
  const [W, H, DEEP] = [TRACE.width, TRACE.width / 2, 0.05];
  // Five of it in turn: corners are only joined, from far off, within one paint (bundle.js), and two plates that meet are not to be.
  const coats = Array.from({ length: 5 }, () => ({ ...paint('lit-line') }));
  let n = 0;
  // What lies between cuts across a plate, each [its left edge, its right edge, which way is up there], and its two sides down to the foot: in a frame one
  // wide, one deep and one long. Its ends are against its neighbours'.
  const drawn = (cuts, foot) => {
    const [P, N, I] = [[], [], []];
    cuts.slice(1).forEach(([l1, r1, u1], i) => {
      const [l0, r0, u0] = cuts[i];
      const down = ([x, , z]) => [x, foot, z];
      for (const [p, m] of [[[l0, l1, r1, r0], [u0, u1, u1, u0]], [[down(l0), down(l1), l1, l0], Array(4).fill([-1, 0, 0])], [[r0, r1, down(r1), down(r0)], Array(4).fill([1, 0, 0])]]) {
        I.push(...[0, 1, 2, 0, 2, 3].map((k) => P.length / 3 + k));
        P.push(...p.flat());
        N.push(...m.flat());
      }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
    g.setIndex(I);
    return g;
  };
  const straight = drawn([-0.5, 0.5].map((z) => [[-0.5, 0, z], [0.5, 0, z], [0, 1, 0]]), -1);
  const vec = (p) => new THREE.Vector3(...p);
  const add = (geometry, across, up, along, at) => pile.add({ geometry }, new THREE.Matrix4().makeBasis(across.multiplyScalar(W), up.multiplyScalar(DEEP), along).setPosition(at), coats[(n += 1) % 5], { own: true });
  // One plate from a to b, the middle of its face; up: the way it looks.
  const plate = (a, b, up = [0, 1, 0]) => {
    const along = vec(b).sub(vec(a));
    const over = vec(up).addScaledVector(along, -vec(up).dot(along) / along.lengthSq()).normalize();
    add(straight, over.clone().cross(along).normalize(), over, along, vec(a).lerp(vec(b), 0.5));
  };
  const run = (a, b) => {
    const many = Math.ceil(vec(a).distanceTo(vec(b)) / TRACE.plate - 0.06) || 1;
    const at = (i) => a.map((v, k) => v + ((b[k] - v) * i) / many);
    for (let i = 0; i < many; i += 1) plate(at(i), at(i + 1));
  };
  // Down the main line from z to z: a casting where branches leave it, whose field runs on into theirs, and plates between.
  const main = (from, z1, y, branches) => {
    for (const z of [...new Set(branches.map((b) => b.run[0][1]))].filter((v) => v > from && v < z1).sort((p, q) => p - q)) {
      const to = branches.filter((b) => b.run[0][1] === z).map((b) => Math.sign(b.run[1][0]));
      const half = H + MEETS[to.length - 1];
      run([0, y, from], [0, y, z - half]);
      plate([0, y, z - to[0] * half], [0, y, z + to[0] * half]);
      from = z + half;
    }
    run([0, y, from], [0, y, z1]);
  };
  const roundel = new THREE.CylinderGeometry(TRACE.node, TRACE.node, DEEP, 48).translate(0, 0.002 - DEEP / 2, 0);      // a node, a hair over the plate that ends under it
  const node = (x, y, z) => pile.add({ geometry: roundel }, new THREE.Matrix4().setPosition(x, y, z), paint('lit-node'), { own: true });
  const SHORT = TRACE.node - 0.03;
  // From one level to another it is cast in a double curve: cut square, the line stopped at the edge and went on at the other height, which from the
  // room was a jog to one side and at the street a block's end, bright as glass.
  const cast = (a, b) => {                                            // from a to b, on the level at both ends
    const D = (b[1] - a[1]) / DEEP;
    const along = vec([b[0] - a[0], 0, b[2] - a[2]]);
    const curve = drawn(Array.from({ length: 13 }, (_, i) => {
      const t = i / 12;
      const y = D * t * t * (3 - 2 * t);
      return [[-0.5, y, t - 0.5], [0.5, y, t - 0.5], [0, 1, -D * 6 * t * (1 - t)]];
    }), Math.min(0, D) - 1);
    const [across, middle] = [vec([0, 1, 0]).cross(along).normalize(), vec([(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2])];
    // Up a kerb or a stepping stone it lies on a bed of the street's own stone, a hand wider than it is: alone, its sides were a black slot.
    if (Math.abs(D) > 2) pile.add({ geometry: curve }, new THREE.Matrix4().makeBasis(across.clone().multiplyScalar(W * 1.16), vec([0, DEEP, 0]), along.clone()).setPosition(middle.x, middle.y - 0.013, middle.z), paint('stone-basalt'), {});
    add(curve, across, vec([0, 1, 0]), along, middle);
  };
  const eased = (y0, y1, z0, z1) => cast([0, y0, z0], [0, y1, z1]);
  // Down the street from z to z, and at each crossing up on to the sill between its middle stones and down again.
  const street = (from, z1, branches) => {
    for (const z of TRACE.stones.z.filter((v) => v > from && v < z1)) {
      const [a, b] = [z - TRACE.stones.half, z + TRACE.stones.half];
      main(from, a - RISE, OVER.road, branches);
      eased(OVER.road, OVER.kerb, a - RISE, a);
      plate([0, OVER.kerb, a], [0, OVER.kerb, b]);
      eased(OVER.kerb, OVER.road, b, b + RISE);
      from = b + RISE;
    }
    main(from, z1, OVER.road, branches);
  };
  // Along a branch, from the main line's edge, with a cast corner where it turns, to under its node's rim.
  const branch = (points, y) => points.slice(1).forEach(([bx, bz], i) => {
    const [ax, az] = points[i];
    const next = points[i + 2];
    const [dx, dz] = [Math.sign(bx - ax), Math.sign(bz - az)];
    const [start, short] = [i ? H : H - UNDER[0], next ? H : SHORT];
    run([ax + dx * start, y, az + dz * start], [bx - dx * short, y, bz - dz * short]);
    if (!next) return node(bx, y, bz);
    const [ex, ez] = [Math.sign(bx - next[0]), Math.sign(bz - next[1])];
    const [x, z] = dz * ex - dx * ez > 0 ? [dx * H, dz * H] : [ex * H, ez * H];       // laid the way round that has the outside of the turn at its + and +, where finish.js has it
    plate([bx - x, y, bz - z], [bx + x, y, bz + z]);
  });

  if (part === 'town') {
    run([0, OVER.door, 12.24], [0, OVER.door, DOOR.to]);
    eased(OVER.door, OVER.porch, DOOR.to, DOOR.to + FALL);                // off the threshold, 60 mm
    run([0, OVER.porch, DOOR.to + FALL], [0, OVER.porch, STEPS.z[0] + PROUD]);
    for (let i = 0; i < STEPS.risers; i += 1) {
      const z = STEPS.z[0] + STEPS.tread * i + PROUD;
      const y = PROUD - STEPS.rise * (i + 1);
      plate([0, y + STEPS.rise, z], [0, y, z], [0, 0, 1]);
      if (i < STEPS.risers - 1) plate([0, y, z], [0, y, z + STEPS.tread]);
    }
    const [[[, from], [, ring]], [[, past]]] = TRACE.main;
    const { at, r } = TRACE.ring;
    const road = PIAZZA.z[1] - PROUD;
    const all = [...TRACE.branches, ...TRACE.more];
    main(from + PROUD, ring - H + UNDER[0], OVER.paving, all);
    main(past + H - UNDER[0], road - RISE, OVER.paving, all);
    eased(OVER.paving, OVER.road, road - RISE, road);                      // the street's setts begin a step up, 50 mm
    street(road, HANDS, []);
    // The ring's plates are bent: laid in a frame longer than any straight one, by which finish.js tells them. The main line meets the middle of one.
    const [each, long] = [(2 * Math.PI) / RINGS, 1.3];
    const cut = (a, w) => [((r + w) * Math.cos(a) - r) / W, 0, (-(r + w) * Math.sin(a)) / long];
    const bent = drawn([0.5, 0.3, 0.1, -0.1, -0.3, -0.5].map((a) => [cut(a * each, -H), cut(a * each, H), [0, 1, 0]]), -1);
    for (let i = 0; i < RINGS; i += 1) {
      const [x, z] = [Math.sin(i * each), Math.cos(i * each)];
      add(bent, vec([x, 0, z]), vec([0, 1, 0]), vec([-z * long, 0, x * long]), vec([at[0] + x * r, OVER.paving + UNDER[1], at[1] + z * r]));
    }
    for (const b of all) branch(b.run, OVER.paving - UNDER[1]);
  } else {
    const [, z1] = TRACE.main[1][1];
    street(HANDS, z1 - SHORT, TRACE.street);
    node(0, OVER.road, z1);
    // Down the road's camber (civic.py ground()), up the kerb's face, across the footway, and at the last one down onto the yard.
    const camber = (x) => OVER.road - UNDER[1] - 0.05 * (Math.max(0, x - 0.45) / 2.2) ** 2;
    const [kerb, walk] = [2.2 - PROUD, 4.3 + PROUD];
    for (const { run: [[, z], [to]] } of TRACE.street) {
      const s = Math.sign(to);
      const end = Math.abs(to) - SHORT;
      const at = (x, y) => [s * x, y, z];
      const foot = kerb - RISE;
      plate(at(H - UNDER[0], camber(H)), at(0.75, camber(0.75)));
      plate(at(0.75, camber(0.75)), at(foot, camber(foot)));
      cast(at(foot, camber(foot)), at(kerb, OVER.kerb));                // up onto the kerb in the curve it comes up onto the street in
      run(at(kerb, OVER.kerb), at(Math.min(end, walk), OVER.kerb));
      if (end > walk) {
        cast(at(walk, OVER.kerb), at(end, GROUND));                      // and down off the footway's end, to under its node's rim
      }
      node(to, end > walk ? GROUND : OVER.kerb, z);
    }
  }
}

// What a district's things are gathered into (bundle.js), one draw call each: by sort (finish.js, SORTS), and by what becomes of them
// later (until-<id> goes when that district comes; <group>@<id> is lit as that district is once it is in). Of the rest only the fountain
// (scripts/render-door-stills.mjs asks for it) and what is in the air (nothing to walk into) are kept apart. flat(name): whether a group is ground.
function piles(ctx, flat) {
  const all = new Map();
  const ways = new Map();
  return {
    all,
    pile(sort, group) {
      const way = sort + '|' + group;
      if (!ways.has(way)) {
        const [name, lent = ''] = group.split('@');
        const place = (name.startsWith('until-') && name !== 'until-town') || name === 'middle' ? name : /wisp|pigeon/.test(name) ? 'air' : 'town';
        const under = flat(name);
        const heap = (of) => {
          const key = of + '|' + place + '|' + lent;
          if (!all.has(key)) all.set(key, makeBundle(ctx, { cards: of === 'cards' || of === 'soft', whole: of === 'soft' }));
          return all.get(key);
        };
        ways.set(way, { add: (mesh, matrix, paint, o) => heap(sort === 'solid' ? sortOf(paint.finish) : sort).add(mesh, matrix, paint, { ...o, flat: under }), tree: (leaves, matrix, paint, laid, o) => heap(sort).tree(leaves, matrix, paint, laid, { ...o, flat: under }) });
      }
      return ways.get(way);
    },
  };
}

// The six detail maps (world-models/town/detail_maps.py): one grey strip in the file, three to a texture here, a channel each.
// Without the file every spot is the middle grey, and the surfaces are plainer.
async function detailMaps({ THREE }) {
  const N = 512;
  const pixels = document.createElement('canvas');
  pixels.width = N;
  pixels.height = N * 6;
  const g = pixels.getContext('2d', { willReadFrequently: true });
  g.fillStyle = '#808080';
  g.fillRect(0, 0, N, N * 6);
  try {
    const res = await fetch(new URL('./detail.webp', import.meta.url));
    if (!res.ok) throw new Error('detail.webp ' + res.status);
    g.drawImage(await createImageBitmap(await res.blob()), 0, 0);
  } catch (e) {
    console.info('world: the village goes without its detail maps', e);
  }
  const from = g.getImageData(0, 0, N, N * 6).data;
  return [0, 3].map((first) => {
    const c = document.createElement('canvas');
    c.width = c.height = N;
    const to = c.getContext('2d').createImageData(N, N);
    for (let i = 0; i < N * N; i += 1) {
      for (let k = 0; k < 3; k += 1) to.data[i * 4 + k] = from[(i + (first + k) * N * N) * 4];
      to.data[i * 4 + 3] = 255;
    }
    c.getContext('2d').putImageData(to, 0, 0);
    const t = new THREE.CanvasTexture(c);
    t.wrapS = t.wrapT = 1000;                                          // three's RepeatWrapping
    t.anisotropy = 8;
    return t;
  });
}

// Random numbers for the surfaces' noise (finish.js TABLED), drawn once. texture: a number a spot, 256 each way; the second channel is the first, shifted, and the card blends both.
// fine: the same field with its blend already in it, FINE spots to each of those, in half floats. A card blends in 256 steps between two spots and no finer: between these no step is as
// wide as a pixel, and a shader reads once and works nothing out.
const FINE = 4;                                                        // at 8, four times the memory, a frame cost 0.7 ms more
function randoms({ THREE, renderer }) {
  const scene = new THREE.Scene();
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
  m.frustumCulled = false;
  scene.add(m);
  const was = renderer.getRenderTarget();
  const drawn = (size, what, as) => {
    const target = new THREE.WebGLRenderTarget(size, size, { wrapS: 1000, wrapT: 1000, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, ...as });   // three's RepeatWrapping
    m.material = new THREE.ShaderMaterial({
      vertexShader: 'void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: `float h(vec2 p) { p = mod(p, 256.0); vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); } void main() { ${what} }`,
      depthTest: false, depthWrite: false, toneMapped: false,
    });
    renderer.setRenderTarget(target);
    renderer.render(scene, new THREE.OrthographicCamera());
    m.material.dispose();
    return target;
  };
  const table = drawn(256, 'vec2 p = floor(gl_FragCoord.xy); gl_FragColor = vec4(h(p), h(p + vec2(37.0, 17.0)), 0.0, 1.0);');
  const halves = ['EXT_color_buffer_float', 'EXT_color_buffer_half_float'].some((e) => renderer.extensions.has(e));      // without them, eight bits
  const fine = drawn(256 * FINE, `vec2 p = gl_FragCoord.xy / ${FINE}.0; vec2 i = floor(p); vec2 f = p - i; f *= f * (3.0 - 2.0 * f); gl_FragColor = vec4(mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + 1.0), f.x), f.y), 0.0, 0.0, 1.0);`, halves ? { type: THREE.HalfFloatType, format: 1028 } : {});      // three's RedFormat
  renderer.setRenderTarget(was);
  m.geometry.dispose();
  return { texture: table.texture, fine: fine.texture, dispose() { table.dispose(); fine.dispose(); } };
}

// What the part of the town a visitor stands in is called. On a district's own way over something (the wall's walk) it is that district's;
// was, the name they have now, holds until they are EDGE metres into the next.
const EDGE = 1.5;
const NAMES = { town: 'The forecourt', ...Object.fromEntries(DISTRICTS.map((d) => [d.id, d.name])) };
const within = (outline, x, z) => outline.reduce((odd, [ax, az], i) => { const [bx, bz] = outline[(i + 1) % outline.length]; return (az > z) !== (bz > z) && x < ax + ((bx - ax) * (z - az)) / (bz - az) ? !odd : odd; }, false);
function placeAt(x, z, was = '') {
  const nameAt = (px, pz) => INTERIORS.find((r) => inRoom(r, px, pz))?.name ?? NAMES[DISTRICTS.find((d) => d.ways.some((w) => within(w.outline, px, pz)))?.id ?? districtOf(px, pz)];
  const now = nameAt(x, z);
  return !was || now === was || [[EDGE, 0], [-EDGE, 0], [0, EDGE], [0, -EDGE]].every(([a, b]) => nameAt(x + a, z + b) !== was) ? now : was;
}

// Which district a spot is in (world-models/town/export_site.py region()): 'town' is the forecourt.
function districtOf(x, z) {
  if (Math.abs(x) < 27.5 && z > 13 && z < 91) return 'town';
  return x >= 27.5 ? 'east' : x <= -27.5 || z < 50 ? 'west' : 'south';
}

// The still geometry's depth from the sun, or the moon, over one district's ground: drawn when it is built, and again when its neighbours
// stand. all: the districts that may throw shade on it. A mesh at a time, so a visitor who is walking meanwhile keeps their frames.
let flat = null;                                                      // what it is drawn with: one for good, or its program is made and waited for at every call
// The shadow maps' one program, made off the thread while there is nothing to cast yet: at its first use it held the page for as long as the card was busy.
async function flatReady({ THREE, renderer }, geometry) {
  const scene = new THREE.Scene();
  scene.add(new THREE.Mesh(geometry, flat ??= new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })));
  const target = new THREE.WebGLRenderTarget(1, 1, { format: THREE.RedFormat });
  const was = renderer.getRenderTarget();
  renderer.setRenderTarget(target);
  const made = renderer.compileAsync(scene, new THREE.OrthographicCamera());
  renderer.setRenderTarget(was);
  await made;
  for (const p of renderer.properties.get(flat).programs?.values() ?? []) p.getUniforms();
  target.dispose();
}
async function shade({ THREE, renderer }, s, all, pace) {
  const { bounds: { x, z }, high } = s.d;
  const sun = s.uniforms.vlSunDir.value;
  const camera = new THREE.OrthographicCamera();
  const centre = new THREE.Vector3((x[0] + x[1]) / 2, 4, (z[0] + z[1]) / 2);
  camera.position.copy(centre).addScaledVector(sun, 160);
  camera.lookAt(centre);
  camera.updateMatrixWorld(true);
  const v = new THREE.Vector3();
  const lo = new THREE.Vector3(Infinity, Infinity, Infinity);
  const hi = new THREE.Vector3(-Infinity, -Infinity, -Infinity);
  for (const px of x) for (const y of [GROUND, high]) for (const pz of z) {
    v.set(px, y, pz).applyMatrix4(camera.matrixWorldInverse);
    lo.min(v);
    hi.max(v);
  }
  Object.assign(camera, { left: lo.x, right: hi.x, bottom: lo.y, top: hi.y, near: -hi.z - 40, far: -lo.z + 5 });
  camera.updateProjectionMatrix();
  const map = new THREE.DepthTexture(SHADOW, SHADOW, THREE.UnsignedIntType);
  map.compareFunction = 515;                                        // three's LessEqualCompare: the card compares (material.js vlShade)
  map.minFilter = map.magFilter = THREE.LinearFilter;
  const target = new THREE.WebGLRenderTarget(SHADOW, SHADOW, { format: THREE.RedFormat, depthTexture: map });
  const only = new THREE.Scene();
  only.overrideMaterial = flat ??= new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });
  const draw = (mesh, clear) => {
    const was = renderer.getRenderTarget();
    const auto = renderer.autoClear;
    const { parent, visible } = mesh ?? {};
    const range = { ...mesh?.geometry.drawRange };
    if (mesh) {
      mesh.visible = true;
      mesh.isBatchedMesh = false;                                     // whole, as any mesh, but for the ground
      mesh.geometry.setDrawRange(0, mesh.shades);
      only.children = [mesh];                                       // lent, not moved: its own group goes on drawing it between two of these
    }
    renderer.autoClear = false;
    renderer.setRenderTarget(target);
    if (clear) renderer.clear();
    if (mesh) renderer.render(only, camera);
    renderer.setRenderTarget(was);
    renderer.autoClear = auto;
    only.children = [];
    if (mesh) {
      mesh.visible = visible;
      mesh.isBatchedMesh = true;
      mesh.geometry.setDrawRange(range.start, range.count);
      mesh.parent = parent;
    }
  };
  draw(null, true);
  for (const mesh of all.flatMap((o) => o.stood.children)) {
    if (!mesh.shades || mesh.userData.soft || mesh.userData.gone) continue;
    draw(mesh, false);
    await pace();
  }
  const bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  s.depth?.dispose();
  s.depth = target;
  s.uniforms.vlShadow.value = map;
  s.uniforms.vlShadowM.value.copy(bias.multiply(camera.projectionMatrix).multiply(camera.matrixWorldInverse));
}

// The lights out in the country (detail.py hillside(), 'lit-far') are nothing else: they light no ground, and are in the same draw.
const afar = ({ THREE }, scene) => (scene.userData.lamps ?? []).filter(([, key]) => key === 'lit-far').map(([at, , wide], i) => {
  const seen = new THREE.Vector3(...at);
  return { kind: 'far', name: 'far-' + i, color: ['#ffae55', '#ff933c', '#ffc27a'][i % 3], pos: seen, seen, wide: wide / 10 };
});

// The glow in the air round each light: one mesh of quads turned to the eye. Not in the transparent
// list, whose things are drawn after the blind is taken out: these would then show in a slit window.
function halos({ THREE, rig }, lights) {
  const lit = lights.filter((l) => HALO[l.kind] && !l.name.startsWith('line-laundry'));      // a cord's bulbs have one light between them, and no lamp stands where it is
  const at = new Float32Array(lit.length * 12);
  const uv = new Float32Array(lit.length * 12);
  const color = new Float32Array(lit.length * 12);
  const index = [];
  lit.forEach((l, i) => {
    const c = rig.color(l.color, l.seen.equals(l.pos) ? AIR[l.kind] : AIR.hearth);
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([x, y], k) => {
      at.set(l.kind === 'seal' ? SEAL : l.seen.toArray(), (i * 4 + k) * 3);
      uv.set([x, y, (l.kind === 'ember' ? -HALO.ember : l.wide ?? HALO[l.kind]) / 2], (i * 4 + k) * 3);      // under nought: a fire's lies behind it, or its bowl, its logs and its own white foot are all one orange
      color.set([c.r, c.g, c.b], (i * 4 + k) * 3);
    });
    index.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3);
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(at, 3));
  g.setAttribute('corner', new THREE.BufferAttribute(uv, 3));
  g.setAttribute('tint', new THREE.BufferAttribute(color, 3));
  g.setIndex(index);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
    vertexShader: 'attribute vec3 corner; attribute vec3 tint; varying vec2 vAt; varying vec3 vTint; void main() { vAt = corner.xy; vTint = tint; vec4 p = viewMatrix * vec4(position, 1.0); p.xyz += vec3(corner.xy * abs(corner.z), 0.0) + normalize(p.xyz) * (corner.z < 0.0 ? 0.45 : -0.25); gl_Position = projectionMatrix * p; }',
    fragmentShader: 'varying vec2 vAt; varying vec3 vTint; void main() { float r = length(vAt); float a = pow(max(1.0 - r, 0.0), 2.4); gl_FragColor = vec4(vTint * a, 1.0);\n#include <colorspace_fragment>\n}',
    blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false,
  }));
  m.name = 'village-halos';
  m.renderOrder = -10.5;
  m.frustumCulled = false;
  return m;
}

// After hours the oculus sends its column up: a shaft of light, thickest at its middle, gone into the sky.
// Drawn with the halos, for their reason.
function beam({ THREE, rig }) {
  // Its sides are nowhere: it is brightest where the eye looks through its middle and gone before the shape it is drawn on ends.
  const from = 18.1;
  const tall = 130;
  const g = new THREE.CylinderGeometry(6.6, 5.0, tall, 40, 1, true);
  g.translate(0, from + tall / 2, 0);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
    uniforms: { tint: { value: rig.color('#cdbcff', 0.42) }, time: skyClock },
    vertexShader: 'varying float vUp; varying vec3 vN; varying vec3 vAt; varying vec3 vW; void main() { vUp = uv.y; vN = normalMatrix * normal; vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; vec4 p = viewMatrix * w; vAt = p.xyz; gl_Position = projectionMatrix * p; }',
    fragmentShader: `uniform vec3 tint; uniform float time; varying float vUp; varying vec3 vN; varying vec3 vAt; varying vec3 vW;
float hash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise(vec3 x) {
  vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void main() {
  float through = abs(dot(normalize(vN.xz), normalize(vAt.xz)));
  float off = 1.0 - through * through;                                 // from the middle, squared: 1 at the side
  float a = (exp(-3.6 * off) - 0.0273) * (1.0 - off * off) * smoothstep(1.0, 0.30, vUp) * (0.30 + 0.70 * smoothstep(0.02, 0.17, vUp));      // low where the dragon stands before it
  vec3 p = vW - vec3(0.0, 0.22 * time, 0.0);
  float dust = 0.55 * noise(p * vec3(0.55, 0.16, 0.55)) + 0.45 * noise(p * vec3(1.7, 0.6, 1.7) + 9.0);
  float mote = smoothstep(0.80, 0.97, noise(p * 4.2)) * (1.0 - smoothstep(0.10, 0.40, fwidth(vW.y)));
  gl_FragColor = vec4(tint * a * (0.76 + 0.44 * dust + 0.7 * mote), 1.0);
  #include <colorspace_fragment>
}`,
    blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false, side: THREE.FrontSide,
  }));
  m.name = 'village-beam';
  m.renderOrder = -10.6;
  return m;
}

// The blind: a drum round the room with the doorway cut out of it, drawn into depth alone before the
// town (order -12), and once more after it (-10) at the far plane, which gives the room a clean slate.
function blind({ THREE }) {
  const R = 15.5;                                                     // inside the drum's plinth and cornices, which start at 15.55
  const TOP = 34;
  const half = Math.asin((DOOR.half + 0.01) / R);
  const P = [];
  const wall = (b0, b1, y0, y1) => {                                  // b: radians from south
    const p = (b, y) => [Math.sin(b) * R, y, Math.cos(b) * R];
    P.push(...p(b0, y0), ...p(b1, y0), ...p(b1, y1), ...p(b0, y0), ...p(b1, y1), ...p(b0, y1));
  };
  const n = 40;
  for (let i = 0; i < n; i += 1) {
    const span = 2 * Math.PI - 2 * half;
    const [b0, b1] = [half + (span * i) / n, half + (span * (i + 1)) / n];
    wall(b0, b1, -3, TOP);
    P.push(0, TOP, 0, Math.sin(b0) * R, TOP, Math.cos(b0) * R, Math.sin(b1) * R, TOP, Math.cos(b1) * R);
  }
  for (let i = 0; i < 4; i += 1) wall(-half + (half * i) / 2, -half + (half * (i + 1)) / 2, DOOR.h, TOP);
  P.push(0, TOP, 0, Math.sin(-half) * R, TOP, Math.cos(half) * R, Math.sin(half) * R, TOP, Math.cos(half) * R);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3));
  const down = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide, fog: false }));
  const up = new THREE.Mesh(g, new THREE.ShaderMaterial({
    vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_Position.z = gl_Position.w; }',
    fragmentShader: 'void main() { gl_FragColor = vec4(0.0); }',
    colorWrite: false, depthFunc: THREE.AlwaysDepth, side: THREE.DoubleSide, fog: false,
  }));
  down.name = 'village-blind';
  up.name = 'village-blind-off';
  down.renderOrder = -12;
  up.renderOrder = -10;
  for (const m of [down, up]) m.frustumCulled = false;
  return [down, up];
}

// The sign of what the centre of the view is on: the title of the post it opens, set as the broadside in the room
// sets one (stations/writing.js), the words before its colon large, their pivot word in italics, the rest under them.
// It keeps one size on screen, whatever the distance, so it reads from wherever its thing can be asked; and it
// stands over the thing, or beside it, and whole inside the view, and on nobody's head who is near (posts.js placeSign()).
const KEEPS_OFF = 4;                                                  // metres; and some more, or a step at just that distance would send it to and fro
function postSign({ THREE, rig, palette }) {
  const W = 2.2;
  const H = 1.0;                                                      // the most a title takes: its card is as tall as its words, from the foot of this up
  const SPAN = 0.243;                                                 // its scale a metre away: 500 px across on a view 1079 tall
  let tall = H;
  const clean = (s) => s.replace(/[^\p{L}\p{N}'-]/gu, '');
  const face = (post) => (g, w, h) => {
    const u = w / W;
    const pad = 0.08 * u;
    const inner = w - pad * 2;
    g.clearRect(0, 0, w, h);
    const { short, hook } = titled(post);
    const big = Math.round(0.142 * u);
    const small = Math.round(0.09 * u);
    g.font = rig.font('serif', big);
    const head = rig.wrap(g, short, inner);
    g.font = rig.font('serif', small);
    const rest = hook ? rig.wrap(g, hook, inner) : [];
    const high = pad * 1.7 + head.length * big * 1.06 + (rest.length ? 0.03 * u + rest.length * small * 1.2 : 0);
    tall = high / u;
    let y = h - high;
    g.fillStyle = palette.ui.bgCard;
    g.fillRect(0, y, w, high);
    g.strokeStyle = palette.ui.accent;
    g.lineWidth = 0.008 * u;
    g.strokeRect(g.lineWidth / 2, y + g.lineWidth / 2, w - g.lineWidth, high - g.lineWidth);
    y += pad * 0.75;
    let turned = !post.pivot;
    for (const line of head) {
      y += big * 1.06;
      let x = pad;
      for (const word of line.split(' ')) {
        const italic = !turned && clean(word) === clean(post.pivot);
        turned ||= italic;
        const font = rig.font('serif', big, { italic });
        x += rig.text(g, word, x, y - big * 0.2, { font, color: italic ? palette.ui.accent : palette.ui.ink }) + big * 0.24;
      }
    }
    y += 0.03 * u;
    for (const line of rest) {
      y += small * 1.2;
      rig.text(g, line, pad, y - small * 0.25, { font: rig.font('serif', small), color: palette.ui.inkDim });
    }
  };
  const mesh = rig.sign(new THREE.Group(), W, H, (g, w, h) => g.clearRect(0, 0, w, h), { ppm: 460, glow: true, transparent: true });
  mesh.geometry.translate(0, H / 2, 0);                               // it stands on its foot
  mesh.material.depthTest = false;                                    // an awning or a string of lamps does not hang over the words
  mesh.name = 'village-sign';
  mesh.renderOrder = 20;
  mesh.visible = false;
  mesh.frustumCulled = false;                                         // it is placed after three has asked what is in the view
  let shown = null;
  const foot = new THREE.Vector3();
  let side = 0;
  // The heads near by: their figures, a list made with every step of the town. How it went round them the last time, where that was, and what it has still to go
  // since it changed its way: it glides there, and with the view and the thing it moves as one.
  let heads = [];
  const still = window.matchMedia('(prefers-reduced-motion: reduce)');
  const went = { way: null, x: 0, y: 0, by: 0 };
  const rest = [0, 0];
  const crown = new THREE.Vector3();
  const UP = new THREE.Vector3(0, 1, 0);
  const seen = (camera) => heads.flatMap(({ id, head, mesh: { position, rotation } }) => {
    crown.copy(head.at).applyAxisAngle(UP, rotation.y).add(position).applyMatrix4(camera.matrixWorldInverse);
    const d = -crown.z;
    return d > 0.3 ? [{ id, x: crown.x / d, y: crown.y / d, rx: head.rx / d, ry: head.ry / d, off: Math.hypot(crown.x, d) > KEEPS_OFF }] : [];
  });
  // Placed as it is drawn, by the camera it is drawn with: the lens widens with the screen's shape and at a run.
  mesh.onBeforeRender = (renderer, scene, camera) => {
    const p = mesh.position.copy(foot).applyMatrix4(camera.matrixWorldInverse);
    const far = Math.max(0.6, -p.z);
    const lens = camera.projectionMatrix.elements;
    const at = placeSign([p.x / far, p.y / far + 0.1 * SPAN], side / far, [W * SPAN, tall * SPAN], [1 / lens[0], 1 / lens[5]], seen(camera), went.way);
    if (went.way !== null && at.way !== went.way) { rest[0] += went.x - at.x; rest[1] += went.y - at.y; }
    const k = still.matches ? 0 : Math.exp(-went.by / 0.12);
    rest[0] *= k;
    rest[1] *= k;
    Object.assign(went, { way: at.way, x: at.x, y: at.y, by: 0 });
    at.x += rest[0];
    at.y += rest[1];
    p.set(at.x * far, at.y * far, -far).applyMatrix4(camera.matrixWorld);
    mesh.quaternion.copy(camera.quaternion);                          // square to the view, so a sign to one side does not lean
    mesh.scale.setScalar(SPAN * at.k * far);
    mesh.updateMatrixWorld(true);
    mesh.userData.tall = tall;                                        // for scripts/check-village.mjs
  };
  const anew = () => { went.way = null; rest.fill(0); };
  return {
    mesh,
    // Who is near, and that so much time has gone by.
    near(dt, who) {
      heads = who;
      went.by += dt;
    },
    // over: { x, z, top, side } of what is asked, and its post.
    show(over, post) {
      if (!mesh.visible) anew();
      mesh.visible = !!over;
      if (!over) return;
      if (post !== shown) {
        anew();
        shown = post;
        rig.redraw(mesh.material.map, face(post));
      }
      foot.set(over.x, over.top, over.z);
      side = over.side;
    },
  };
}
