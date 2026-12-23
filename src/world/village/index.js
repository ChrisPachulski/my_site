// The village: the forecourt outside the south door (SPEC.md, "the forecourt"), walk mode's alone.
// This file and everything it imports is a chunk of its own, fetched with its models the first time
// walk mode is entered (walk.js); the page without walk mode asks for none of it. Its door shows a still made from
// this (../doorway.js), which gives way once a register's village stands: after a change to what the door shows,
// run scripts/render-door-stills.mjs.
//
//   createVillage(engine)     resolves a village once the register on screen has it built, or null
//   village.ground            where a visitor may stand out there (ground.js)
//   village.start(visitor)    walk mode is on: frames are driven from now; visitor() returns
//                             { x, y, z, yaw, pitch, speed, out }: the eye, its pace, and whether it is past the door
//   village.stop()            walk mode is off
//   village.aim(from, way)    the figure or thing a ray meets: { id, point, distance }, or null
//   village.verb(aimed)       what F would do there: 'ask' (a figure), 'read' (a thing), 'call', 'stay', or ''
//   village.press(id)         does it; an 'ask' or a 'read' returns the slug of the post that is to open (posts.js)
//   village.point(id)         what the centre is on (the sign with its post's title shows by it), or null
//
// The engine builds it into each register (engine.annex, engine.js furnish()), so a register switch
// carries it as it carries the room: build() is that. What must outlive a register, the companion
// and who has been met, is kept by createVillage.
//
// The room does not change for it. Nothing here casts into the room's shadow maps; its lights are the
// pool's, outdoors; the threshold's old apron is the one thing of the room's that is hidden. Seen from
// inside, the town is drawn in the doorway and nowhere else, through a blind: the drum round the
// room, less the door, laid into the depth buffer before the town and taken out again after it, so
// a slit window still shows the sky and a wall nobody can see through costs nothing.
import { CAST, FOUNTAIN, GROUND, KEEPER_VERB, STEPS, THINGS, TRACE } from './plan.js';
import { placeSign, postOf, titled } from './posts.js';
import { LIGHT, TOWN } from './paint.js';
import { DOOR, height, makeGround } from './ground.js';
import { makeCompanion } from './companion.js';
import { gather, lays, painter, unstep } from './batch.js';
import { BODIES, lampGrid, villageMaterial } from './material.js';
import { TABLED } from './finish.js';
import { makeFigure } from './figures.js';
import { standin } from './standins.js';

const REST_MS = 34;                                                   // frames while the visitor stands: at most 30 a second, the room's breath included
const ASK_REACH = 7;
const CALL_REACH = 30;
const SHADOW = { size: 2048, x: [-42, 42], y: [GROUND, 17], z: [14, 97] };
const MOON = new Float32Array([-0.62, 0.64, 0.45]);                   // toward it: the south-west, over the west row (the storyboard's)
// Light outdoors, per register (material.js): sun scales the room's sun (by night it is the moon's own), sky and earth are the fill, room
// how much of the room's own fill comes out here (its hemisphere light, its environment).
// shut: what is left of the fill where no sky is seen.
const OPEN = {
  day: { sun: ['#fff3e6', 1.0], sky: ['#b4cdf4', 1.12], earth: ['#d2c2a8', 0.9], room: [0, 0.1], shut: ['#c4ac92', 0.38] },
  night: { sun: ['#cfd0ea', 3.7], sky: ['#8086b0', 1.35], earth: ['#74687e', 0.95], room: [0.12, 0.4], shut: ['#a094b0', 0.30] },
};
// What wet stone, water and glass show of the sky (finish.js MIRROR): by day the horizon and the zenith, after hours the
// aurora's three bands; and how strongly.
const AIRS = { day: [['#f3ead9', 1], ['#5f9bd6', 1], ['#ffffff', 1]], night: [['#b45cff', 0.7], ['#ff4fc0', 0.6], ['#2fe3e6', 0.7]] };
const SHINE = { day: 0.9, night: 2.4 };
const HALO = { lantern: 1.5, porch: 1.6, ember: 2.2, fountain: 2.6, seal: 5 };    // metres across: the glow in the air round a light, by night
const AIR = { lantern: 0.26, porch: 0.24, ember: 0.34, fountain: 0.3, seal: 0.3, hearth: 0.08 };   // its strength; a hearth's lies over its own lit walls and burnt them yellow
// What a lamp in the models' lists is out here (paint.js LIGHT); the rest of the list was for the boards.
const LAMP = { 'lit-lamp': 'lantern', 'lit-fire': 'ember', 'lit-ember': 'ember', 'lit-water': 'fountain', 'lit-seal': 'seal', 'lit-window': 'shop' };
const LAMP_SKIP = /^(table-|wisps)/;                                 // a candle on a table, a wisp: they glow, and light nothing
const CASTS = new Set(['porch', 'middle', 'west', 'east', 'south']);
const FAR = ['backdrop'];                                            // what is behind the houses, painted by paint-<key>
const files = (mode) => ['town-shell', 'town-' + mode, ...FAR];      // a visitor in one register fetches nothing of the other's dressing
/* global __VILLAGE_MODELS__ */
const rawOf = (name) => 'world/village/' + name + '.glb';
// In a build only the models it found are fetched; in development any may turn up while the server runs.
const pathOf = (name) => __VILLAGE_MODELS__[name] ?? (import.meta.env.DEV ? rawOf(name) : null);

export async function createVillage(engine) {
  const ground = makeGround();
  const pet = makeCompanion(ground);
  const world = { pet, missing: [], line: null };
  let visitor = null;
  let off = null;
  let offFrame = null;
  let timer = 0;
  let last = 0;

  const now = () => engine.inspect().annex?.village ?? null;
  const make = (ctx) => build(ctx, world);
  if (!(await engine.annex(make))) return null;

  // Frames: the engine draws on input; out here the figures move, so while the visitor is outside, or
  // can see out of the door, a frame follows REST_MS after the last. None while the tab is hidden.
  const awake = () => visitor && document.visibilityState === 'visible' && now()?.seen;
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
    pet.update(dt, v);
    here.update(t / 1000, dt, v);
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
    if (from.z >= DOOR.to || way.z <= 0) return from.z >= DOOR.to;
    return [DOOR.from, DOOR.to].every((z) => {
      const s = Math.max(0, (z - from.z) / way.z);
      return Math.abs(from.x + way.x * s) < DOOR.half && from.y + way.y * s < DOOR.h && from.y + way.y * s > 0;
    });
  };
  function aim(from, way) {
    const here = now();
    if (!here || !throughDoor(from, way)) return null;
    const flat = way.x * way.x + way.z * way.z;
    if (flat < 1e-6) return null;
    let best = null;
    for (const f of here.figures) {
      const { x, y, z } = f.mesh.position;
      const s = ((x - from.x) * way.x + (z - from.z) * way.z) / flat;
      if (s <= 0 || (best && s > best.distance)) continue;
      const call = f.actor.verb === 'call';
      if (s > (call ? CALL_REACH : ASK_REACH)) continue;
      const wide = call ? Math.max(0.42, s * 0.035) : f.box.r + 0.12;
      const at = from.y + way.y * s;
      if (Math.hypot(from.x + way.x * s - x, from.z + way.z * s - z) > wide || at < y - 0.1 || at > y + f.box.h + (call ? wide * 0.6 : 0.12)) continue;
      if (screened(from, way, s)) continue;
      best = { id: f.id, distance: s, point: { x, y: at, z } };
    }
    for (const t of here.things) {
      const s = meet(from, way, t);
      if (s === null || (best && s > best.distance) || screened(from, way, s)) continue;
      best = { id: t.id, distance: s, point: { x: from.x + way.x * s, y: from.y + way.y * s, z: from.z + way.z * s } };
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
  const actor = (id) => CAST.find((a) => a.id === id);
  const thing = (id) => THINGS.find((t) => t.id === id);
  const postAt = (id) => postOf(thing(id)?.kind ?? id);

  return {
    ground, aim,
    verb(aimed) {
      if (aimed && thing(aimed.id)) return 'read';
      const a = aimed && actor(aimed.id);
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
      if (a?.keeper) pet.meet(a.keeper);
      return postAt(id)?.slug ?? null;
    },
    following: () => pet.at.mode === 'follow' || pet.at.mode === 'lead',
    point(id) {
      const asked = id && postAt(id) ? id : null;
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
      engine.wake();
    },
    stop() {
      visitor = null;
      world.line = null;
      off?.();
      offFrame?.();
      document.removeEventListener('visibilitychange', tock);
      clearTimeout(timer);
      timer = 0;
    },
    again: () => engine.annex(make),                                 // walk mode entered again: a register built meanwhile has none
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
          if (z < DOOR.to || ground.clear(x, z) < 0.45) continue;
          const from = { x, y: height(z) + 1.6, z };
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
        figures: here?.figures.map((f) => ({ id: f.id, keeper: f.actor.keeper, kind: f.actor[engine.inspect().mode].kind, x: f.mesh.position.x, y: f.mesh.position.y, z: f.mesh.position.z, h: f.box.h, tris: f.mesh.geometry.index.count / 3 })) ?? [],
        still: here?.still ?? null,
      };
    },
  };
}

// ---- one register of it ----

async function build(ctx, world) {
  const { THREE, rig, palette, mode, scene, sun, first, yieldEach } = ctx;
  const day = mode === 'day';
  const scenes = {};
  const drawnMaps = (world.maps ??= detailMaps(ctx));                    // the same for both registers
  await Promise.all(files(mode).map(async (name) => {
    const path = pathOf(name);
    scenes[name] = path && (await rig.loadGlb(path, rawOf(name)));
    if (!scenes[name]) {
      if (!world.missing.includes(name)) world.missing.push(name);
      scenes[name] = standin(THREE, name, mode);
    } else if (name.startsWith('town-')) unstep(scenes[name]);
    scenes[name].updateMatrixWorld(true);
  }));
  const pace = async () => { if (yieldEach) await yieldEach(); };

  // ---- everything that stands still ----

  const group = new THREE.Group();
  group.name = 'village';
  const paint = painter({ rig, palette, mode });
  const masses = {};
  const massOf = (name) => (masses[name] ??= gather(ctx));
  const world3 = new THREE.Vector3();
  const paintOf = (o) => paint(o.userData.paint ?? o.material.name);
  const farOf = (o) => paint(String(o.userData.paint ?? o.material.name).replace(/^stone-(?!dark).*/, 'stone-tufa'));   // the wall and the aqueduct are the town's own stone
  const lights = [];
  const light = (kind, name, pos, seen = pos) => {                    // seen: where the thing that burns is, for its halo
    const l = LIGHT[kind];
    const candela = l.candela * (day ? l.day ?? 0 : 1);
    if (candela > 0) lights.push({ name, kind, color: l.color, candela, distance: l.distance, pos: pos.clone(), seen: seen.clone() });
  };
  for (const name of files(mode)) {
    for (const top of scenes[name].children) {
      if (/^(part|lay|fig)-/.test(top.name)) continue;
      const mass = massOf(FAR.includes(name) ? 'far' : top.name);
      const of = FAR.includes(name) ? farOf : paintOf;
      top.traverse((o) => { if (o.isMesh) mass.add(o, o.matrixWorld, of(o)); });
    }
    await pace();
  }
  // The commit graph from the room's floor (shell.js) to the piazza: over the threshold's slab, through the
  // porch, and down the steps.
  const strip = (y0, y1, z0, z1) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(TRACE.width, y1 - y0, z1 - z0));
    m.position.set(0, (y0 + y1) / 2, (z0 + z1) / 2);
    m.updateMatrix();
    massOf('line').add(m, m.matrix, paint('lit-line'));
  };
  strip(0.054, 0.074, 12.24, DOOR.to);
  strip(-0.01, 0.012, DOOR.to, STEPS.z[0] + 0.012);
  for (let i = 0; i < STEPS.risers; i += 1) {
    const y = -STEPS.rise * i;
    const z = STEPS.z[0] + STEPS.tread * i;
    strip(y - STEPS.rise, y + 0.012, z, z + 0.012);
    if (i < STEPS.risers - 1) strip(y - STEPS.rise - 0.01, y - STEPS.rise + 0.012, z, z + STEPS.tread + 0.012);
  }

  for (const name of files(mode)) {
    for (const [at, key, watts, whose] of scenes[name].userData.lamps ?? []) {
      const kind = whose === 'detail-porch' ? 'porch' : LAMP[key];
      if (!kind || LAMP_SKIP.test(whose)) continue;
      const seen = new THREE.Vector3(...at);
      const pos = seen.clone();
      if (whose === 'mensa') pos.add(world3.set(-1.3, 1.5, 0));           // over the hoard, not in the drake that lies on it
      if (kind === 'fountain') pos.y = GROUND + 2.3;                   // under the big bowl: at the water it lit half the pedestal
      if (kind === 'ember' && (whose === 'forge' || whose === 'oven')) pos.x -= 1.1;     // a hearth's light stands out of its mouth: at the coals it burnt the hearth's own walls white
      light(kind, whose + '@' + at[0] + ',' + at[2], pos, seen);
      if (kind === 'lantern') lights[lights.length - 1].candela *= whose === 'mensa' ? 0.2 : Math.min(1.1, Math.max(0.35, watts / 130));
    }
  }
  // Lanterns that hang together light together: each keeps its own halo, but every light is worked out for
  // every spot outdoors, and nine in one tree are one glow on the ground.
  const glows = lights.map((l) => ({ ...l }));
  for (let i = 0; i < lights.length; i += 1) {
    if (lights[i].kind !== 'lantern') continue;
    const near = lights.filter((l) => l.kind === 'lantern' && l.pos.distanceTo(lights[i].pos) < 4.2);
    if (near.length < 2) continue;
    const sum = near.reduce((n, l) => n + l.candela, 0);
    const pos = near.reduce((v, l) => v.addScaledVector(l.pos, l.candela / sum), new THREE.Vector3());
    const one = { ...lights[i], pos, candela: Math.min(sum * 0.75, LIGHT.lantern.candela * 2) };
    const first = lights.indexOf(near[0]);
    for (const l of near) lights.splice(lights.indexOf(l), 1);
    lights.splice(first, 0, one);
  }
  for (const b of TRACE.branches) light('node', 'node-' + b.to, world3.set(b.run[1][0], GROUND + 0.5, b.run[1][1]));

  // ---- the register's light (material.js) ----

  const tint = ([css, k]) => rig.color(css, k);
  const table = randoms(ctx);
  const maps = await drawnMaps;
  const uniforms = {
    vlTable: { value: table.texture }, vlMapA: { value: maps[0] }, vlMapB: { value: maps[1] }, vlRoom: { value: new Float32Array(OPEN[mode].room) }, vlSky: { value: tint(OPEN[mode].sky) }, vlEarth: { value: tint(OPEN[mode].earth) },
    vlShut: { value: rig.color(...OPEN[mode].shut) }, vlBody: { value: new Float32Array(BODIES * 4) }, vlBodyR: { value: new Float32Array(BODIES) },
    vlTime: { value: 0 }, vlBrick: { value: rig.color(TOWN['stone-brick'][day ? 0 : 1]) }, vlClean: { value: rig.color(TOWN['stone-marble'][day ? 0 : 1]) }, vlStucco: { value: rig.color(TOWN['stone-drum'][day ? 0 : 1]) }, vlMoss: { value: rig.color(day ? '#7d7a52' : '#2b3a3c') },
    vlAir: { value: AIRS[mode].map(([css, k]) => { const c = rig.color(css, k); return new THREE.Vector4(c.r, c.g, c.b, SHINE[mode]); }) },
    vlLampAt: { value: new Float32Array(lights.length * 4) }, vlLampOf: { value: new Float32Array(lights.length * 4) }, vlCell: { value: lampGrid(lights) },
  };
  lights.forEach((l, i) => {
    const c = rig.color(l.color, l.candela);
    uniforms.vlLampAt.value.set([l.pos.x, l.pos.y, l.pos.z, l.distance], i * 4);
    uniforms.vlLampOf.value.set([c.r, c.g, c.b, 1], i * 4);
  });
  const material = villageMaterial(ctx, mode, uniforms);
  const smooth = ctx.renderer.getContextAttributes().antialias;
  const materials = { material, cut: villageMaterial(ctx, mode, uniforms, { cut: true, smooth }), sown: villageMaterial(ctx, mode, uniforms, { cut: true, sown: true, smooth }), soft: villageMaterial(ctx, mode, uniforms, { soft: true }) };
  const many = [];
  for (const name of files(mode)) {
    many.push(...lays(ctx, scenes[name], paint, materials, massOf));
    await pace();
  }
  let depth = null;
  const still = { triangles: 0, meshes: 0 };
  const stood = new THREE.Group();
  for (const [name, mass] of Object.entries(masses)) {
    const mesh = new THREE.Mesh(mass.build(), material);
    mesh.name = 'village-' + name;
    mesh.userData.flat = name === 'ground' || name === 'far';
    stood.add(mesh);
    still.triangles += mass.size();
    still.meshes += 1;
    await pace();
  }
  for (const mesh of many) {
    mesh.userData.flat = mesh.userData.group === 'ground';
    if (mesh.userData.soft) mesh.renderOrder = -10.4;                  // over the town and the clouds behind it, before the blind is taken out
    stood.add(mesh);
    still.triangles += (mesh.geometry.index.count / 3) * mesh.count;
    still.meshes += 1;
  }
  depth = shadeOnce(ctx, stood, uniforms, day ? sun : new THREE.Vector3(...MOON).normalize(), OPEN[mode].sun);
  group.add(stood);

  // ---- the cast ----

  const figures = [];
  for (const actor of CAST) {
    const f = makeFigure(ctx, actor, uniforms, scenes['town-' + mode].getObjectByName('fig-' + actor[mode].figure) ?? standin(THREE, 'town-' + mode, mode).getObjectByName('fig-' + actor[mode].figure));
    f.mesh.renderOrder = -11;
    f.update(0, 0, null, actor.verb === 'call' ? world.pet.at : null);
    figures.push(f);
    group.add(f.mesh);
    await pace();
  }

  // ---- the air round the lights, the blind, the sign ----

  group.add(...(day ? [clouds(ctx, sun, table)] : [halos(ctx, glows), beam(ctx)]));
  const blinds = blind(ctx);
  group.add(...blinds);
  const board = postSign(ctx);
  group.add(board.mesh);
  const things = THINGS.map((t) => ({ ...t, ...t[mode] })).map((t) => ({ ...t, foot: height(t.at[1]) }));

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
      const c = s.getCenter(new THREE.Vector3());
      room.push({ o, c, r: s.getSize(world3).length() / 2 + (child.name === 'station-card' ? 1.5 : 0.1) });
    });
  }
  const apron = scene.getObjectByName('door-apron');
  const village = { figures, things, lights, still, seen: true, update: (t, dt, v) => update(t, dt, v) };
  let masked = false;

  function update(t, dt, v) {
    uniforms.vlTime.value = t % 600;
    for (const [i, f] of figures.entries()) {
      f.update(t, dt, v, f.actor.verb === 'call' ? world.pet.at : null);
      const p = f.mesh.position;
      uniforms.vlBody.value.set([p.x, height(p.z), p.z, f.box.h], i * 4);
      uniforms.vlBodyR.value[i] = f.box.r;
    }
    const f = figures.find((q) => q.id === world.line);
    const s = !f && things.find((q) => q.id === world.line);
    if (f) board.show({ x: f.mesh.position.x, z: f.mesh.position.z, top: f.mesh.position.y + f.box.h + 0.12, side: 0 }, postOf(f.id));
    else board.show(s ? { x: s.at[0], z: s.at[1], top: s.foot + (s.sign?.top ?? s.y[1]), side: s.sign?.side ?? 0 } : null, s && postOf(s.kind ?? s.id));
  }

  // The door from where the eye is, as four planes: what lies outside them is not seen through it.
  const corner = [[-1, 0], [1, 0], [1, 1], [-1, 1]].map(([x, y]) => new THREE.Vector3(x * DOOR.half, y * DOOR.h + (y ? 0.05 : -0.5), DOOR.to));
  const planes = corner.map(() => new THREE.Vector3());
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
  const inCone = (c, r) => planes.every((p) => p.dot(a.copy(c)) > -r);
  const rel = new THREE.Vector3();
  function mask(eye) {                                                // null: the whole room again
    if (!eye && !masked) return;
    masked = !!eye;
    if (eye) cone(eye);
    for (const { o, c, r } of room) o.layers.mask = !eye || inCone(rel.subVectors(c, eye), r) ? 1 : 0;
  }
  // Whether any of the doorway is in the frame.
  const clip = corner.map(() => new THREE.Vector4());
  function doorInFrame(camera) {
    corner.forEach((c, i) => clip[i].set(c.x, c.y, c.z, 1).applyMatrix4(camera.matrixWorldInverse).applyMatrix4(camera.projectionMatrix));
    return !['x', 'y'].some((k) => clip.every((p) => p[k] > p.w) || clip.every((p) => p[k] < -p.w));
  }

  const sky = scene.getObjectByName('sky-dome')?.material.uniforms.open ?? null;
  function placeFrame({ eye, walking, shadows, camera, held }) {
    const out = eye.z > DOOR.to - 0.3;
    apron.visible = !walking;
    if (sky) sky.value = walking ? Math.min(1, Math.max(0, (eye.z - DOOR.to) / 10)) : 0;   // the sky opens as the visitor comes out through the porch
    const seen = walking && (out || doorInFrame(camera));
    group.visible = seen;
    village.seen = seen;
    // Nearest first, the ground under them last: what is hidden is then never shaded.
    for (const m of stood.children) m.userData.near = m.userData.flat ? 1e3 : eye.distanceTo((m.boundingSphere ?? m.geometry.boundingSphere).center) - (m.boundingSphere ?? m.geometry.boundingSphere).radius;
    stood.children.filter((m) => !m.userData.soft).sort((p, q) => p.userData.near - q.userData.near).forEach((m, i) => { m.renderOrder = -11 + i * 0.002; });
    for (const m of blinds) m.visible = !out;
    // Outdoors the room is drawn only where the door shows it, except on a frame that draws its shadow maps.
    mask(walking && !shadows && eye.z > DOOR.to + 0.4 ? eye : null);
    if (!seen) return;
    const w = uniforms.vlLampOf.value;
    lights.forEach((l, i) => { w[i * 4 + 3] = 1; });
    for (const h of held) {
      const i = h.i - first;
      if (i >= 0 && i < lights.length) w[i * 4 + 3] = 1 - h.level * h.level * (3 - 2 * h.level);  // the pool's own easing (engine.js fillPool)
    }
  }

  return {
    group, village, lights,
    place: placeFrame,
    dispose() {
      depth?.dispose();
      table.dispose();
      apron.visible = true;
      if (sky) sky.value = 0;
      for (const mesh of many) mesh.dispose();
      for (const m of Object.values(materials)) m.dispose();
      for (const f of figures) f.dispose();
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

// Random numbers for the surfaces' noise (finish.js TABLED), drawn once: the second channel is the first, shifted.
function randoms({ THREE, renderer }) {
  const target = new THREE.WebGLRenderTarget(256, 256, { wrapS: 1000, wrapT: 1000, depthBuffer: false });   // three's RepeatWrapping
  const scene = new THREE.Scene();
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    vertexShader: 'void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: 'float h(vec2 p) { p = mod(p, 256.0); vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); } void main() { vec2 p = floor(gl_FragCoord.xy); gl_FragColor = vec4(h(p), h(p + vec2(37.0, 17.0)), 0.0, 1.0); }',
    depthTest: false, depthWrite: false, toneMapped: false,
  }));
  m.frustumCulled = false;
  scene.add(m);
  const was = renderer.getRenderTarget();
  renderer.setRenderTarget(target);
  renderer.render(scene, new THREE.OrthographicCamera());
  renderer.setRenderTarget(was);
  m.geometry.dispose();
  m.material.dispose();
  return target;
}

// The still geometry's depth from the sun, or the moon, once.
function shadeOnce({ THREE, renderer, rig }, stood, uniforms, sun, [css, k]) {
  const { size } = SHADOW;
  const camera = new THREE.OrthographicCamera();
  const centre = new THREE.Vector3((SHADOW.x[0] + SHADOW.x[1]) / 2, 4, (SHADOW.z[0] + SHADOW.z[1]) / 2);
  camera.position.copy(centre).addScaledVector(sun, 120);
  camera.lookAt(centre);
  camera.updateMatrixWorld(true);
  const v = new THREE.Vector3();
  const lo = new THREE.Vector3(Infinity, Infinity, Infinity);
  const hi = new THREE.Vector3(-Infinity, -Infinity, -Infinity);
  for (const x of SHADOW.x) for (const y of SHADOW.y) for (const z of SHADOW.z) {
    v.set(x, y, z).applyMatrix4(camera.matrixWorldInverse);
    lo.min(v);
    hi.max(v);
  }
  Object.assign(camera, { left: lo.x, right: hi.x, bottom: lo.y, top: hi.y, near: -hi.z - 40, far: -lo.z + 5 });
  camera.updateProjectionMatrix();
  const map = new THREE.DepthTexture(size, size, THREE.UnsignedIntType);
  map.compareFunction = 515;                                        // three's LessEqualCompare: the card compares (material.js vlShade)
  map.minFilter = map.magFilter = THREE.LinearFilter;
  const target = new THREE.WebGLRenderTarget(size, size, { format: THREE.RedFormat, depthTexture: map });
  const only = new THREE.Scene();
  only.overrideMaterial = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });
  for (const m of stood.children) m.visible = !m.userData.soft && CASTS.has(m.userData.group ?? m.name.slice('village-'.length));
  only.add(stood);
  const was = renderer.getRenderTarget();
  renderer.setRenderTarget(target);
  renderer.clear();
  renderer.render(only, camera);
  renderer.setRenderTarget(was);
  for (const m of stood.children) m.visible = true;
  only.overrideMaterial.dispose();
  const bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  uniforms.vlShadow = { value: map };
  uniforms.vlShadowM = { value: bias.multiply(camera.projectionMatrix).multiply(camera.matrixWorldInverse) };
  uniforms.vlTexel = { value: 1 / size };
  uniforms.vlSunDir = { value: sun.clone() };
  uniforms.vlSun = { value: rig.color(css, k) };
  return target;
}

// The glow in the air round each light: one mesh of quads turned to the eye. Not in the transparent
// list, whose things are drawn after the blind is taken out: these would then show in a slit window.
function halos({ THREE, rig }, lights) {
  const lit = lights.filter((l) => HALO[l.kind]);
  const at = new Float32Array(lit.length * 12);
  const uv = new Float32Array(lit.length * 12);
  const color = new Float32Array(lit.length * 12);
  const index = [];
  lit.forEach((l, i) => {
    const c = rig.color(l.color, l.seen.equals(l.pos) ? AIR[l.kind] : AIR.hearth);
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([x, y], k) => {
      at.set(l.seen.toArray(), (i * 4 + k) * 3);
      uv.set([x, y, HALO[l.kind] / 2], (i * 4 + k) * 3);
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
    vertexShader: 'attribute vec3 corner; attribute vec3 tint; varying vec2 vAt; varying vec3 vTint; void main() { vAt = corner.xy; vTint = tint; vec4 p = viewMatrix * vec4(position, 1.0); p.xyz += vec3(corner.xy * corner.z, 0.0) - normalize(p.xyz) * 0.25; gl_Position = projectionMatrix * p; }',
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
  const from = 18.1;
  const tall = 130;
  const g = new THREE.CylinderGeometry(4.8, 3.05, tall, 40, 1, true);
  g.translate(0, from + tall / 2, 0);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({
    uniforms: { tint: { value: rig.color(TOWN['lit-beam'][1], 0.42) } },
    vertexShader: 'varying float vUp; varying vec3 vN; varying vec3 vAt; void main() { vUp = uv.y; vN = normalMatrix * normal; vec4 p = modelViewMatrix * vec4(position, 1.0); vAt = p.xyz; gl_Position = projectionMatrix * p; }',
    fragmentShader: 'uniform vec3 tint; varying float vUp; varying vec3 vN; varying vec3 vAt; void main() { float through = abs(dot(normalize(vN.xz), normalize(vAt.xz))); float a = pow(through, 1.6) * pow(1.0 - vUp, 2.2) * (0.75 + 0.25 * exp(-vUp * 40.0)); gl_FragColor = vec4(tint * a, 1.0);\n#include <colorspace_fragment>\n}',
    blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false, side: THREE.FrontSide,
  }));
  m.name = 'village-beam';
  m.renderOrder = -10.6;
  return m;
}

// By day, fair-weather cloud over the open country, thicker toward the hills. The sky itself is the room's (sky.js).
// Drawn after the town, so only what sky is left pays for it, and before the blind is taken out; with the halos'
// reason for staying out of the transparent list.
function clouds({ THREE }, sun, table) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(385, 48, 16, 0, Math.PI * 2, 0, Math.PI * 0.497), new THREE.ShaderMaterial({
    uniforms: { sun: { value: sun.clone().normalize() }, vlTable: { value: table.texture } },
    vertexShader: 'varying vec3 vAt; void main() { vAt = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform vec3 sun; varying vec3 vAt;${TABLED}
float puff(vec2 p) { float s = 0.0; float a = 0.5; for (int i = 0; i < 5; i++) { float n = vlN2(p); s += a * (i < 2 ? n : 0.25 + abs(2.0 * n - 1.0) * 0.72); p = mat2(0.8, 0.6, -0.6, 0.8) * p * 2.13 + 4.7; a *= 0.52; } return s; }      // heaps, not smears: past the first two the noise is folded
void main() {
  vec3 d = normalize(vAt);
  vec2 p = d.xz / (d.y + 0.13) * 1.55 + 2.6;
  vec2 w = p + 0.55 * (vec2(vlN2(p * 0.9), vlN2(p * 0.9 + 31.0)) - 0.5);
  float body = puff(w);
  float cover = 0.545 + 0.07 * vlN2(p * 0.45 + 9.0);
  float a = smoothstep(cover, cover + 0.12, body);
  float lit = clamp(0.62 + 3.2 * (body - puff(w + normalize(sun.xz) * 0.10)) - 0.5 * smoothstep(cover + 0.05, cover + 0.34, body), 0.0, 1.0);      // white at the edge toward the sun, grey where it is deep
  vec3 c = mix(vec3(0.60, 0.63, 0.69), vec3(0.97, 0.95, 0.91), lit);
  float near = pow(max(dot(normalize(d.xz + 1e-4), normalize(sun.xz)), 0.0), 3.0) * exp(-d.y * 5.0);
  vec3 air = mix(mix(vec3(0.34, 0.50, 0.68), vec3(0.66, 0.62, 0.54), 0.5 * near), vec3(0.055, 0.17, 0.42), pow(clamp(d.y * 1.25, 0.0, 1.0), 0.62));   // the room's sky goes grey toward the ground
  float veil = mix(0.94, 0.72, smoothstep(0.0, 0.6, d.y)); a *= 0.84 * smoothstep(0.02, 0.16, d.y);
  float both = 1.0 - (1.0 - a) * (1.0 - veil);
  gl_FragColor = vec4((c * a + air * veil * (1.0 - a)) / both, both);
  #include <colorspace_fragment>
  gl_FragColor.rgb += (fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(0.0671, 0.00584)))) - 0.5) / 160.0;      // so its blue does not go down in steps
}`,
    blending: 5, blendSrc: 204, blendDst: 205,                        // three's CustomBlending, SrcAlphaFactor and OneMinusSrcAlphaFactor, which rig.js does not hand on
    side: THREE.BackSide, depthWrite: false, toneMapped: false, fog: false,
  }));
  m.name = 'village-clouds';
  m.renderOrder = -10.6;
  m.frustumCulled = false;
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
// stands over the thing, or beside it, and whole inside the view (posts.js placeSign()).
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
  // Placed as it is drawn, by the camera it is drawn with: the lens widens with the screen's shape and at a run.
  mesh.onBeforeRender = (renderer, scene, camera) => {
    const p = mesh.position.copy(foot).applyMatrix4(camera.matrixWorldInverse);
    const far = Math.max(0.6, -p.z);
    const lens = camera.projectionMatrix.elements;
    const at = placeSign([p.x / far, p.y / far + 0.1 * SPAN], side / far, [W * SPAN, tall * SPAN], [1 / lens[0], 1 / lens[5]]);
    p.set(at.x * far, at.y * far, -far).applyMatrix4(camera.matrixWorld);
    mesh.quaternion.copy(camera.quaternion);                          // square to the view, so a sign to one side does not lean
    mesh.scale.setScalar(SPAN * at.k * far);
    mesh.updateMatrixWorld(true);
    mesh.userData.tall = tall;                                        // for scripts/check-village.mjs
  };
  return {
    mesh,
    // over: { x, z, top, side } of what is asked, and its post.
    show(over, post) {
      mesh.visible = !!over;
      if (!over) return;
      if (post !== shown) {
        shown = post;
        rig.redraw(mesh.material.map, face(post));
      }
      foot.set(over.x, over.top, over.z);
      side = over.side;
    },
  };
}
