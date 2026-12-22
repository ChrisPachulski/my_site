// The village: the forecourt outside the south door (SPEC.md, "the forecourt"), walk mode's alone.
// This file and everything it imports is a chunk of its own, fetched with its models the first time
// walk mode is entered (walk.js); the page without walk mode asks for none of it.
//
//   createVillage(engine)     resolves a village once the register on screen has it built, or null
//   village.ground            where a visitor may stand out there (ground.js)
//   village.start(visitor)    walk mode is on: frames are driven from now; visitor() returns
//                             { x, y, z, yaw, speed, out }: the eye, its pace, and whether it is past the door
//   village.stop()            walk mode is off
//   village.aim(from, way)    the actor a ray meets: { id, point, distance }, or null
//   village.verb(aimed)       what F would do there: 'ask', 'call', 'stay', or ''
//   village.press(id)         does it; an 'ask' returns the project whose case study is to open
//   village.point(id)         the actor the centre is on (its keeper's line shows over it), or null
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
import { CAST, GROUND, KEEPER_VERB, PLACES, PROPS, TRACE, TREES, FOUNTAIN } from './plan.js';
import { LIGHT } from './paint.js';
import { DOOR, height, makeGround } from './ground.js';
import { makeCompanion } from './companion.js';
import { gather, painter } from './batch.js';
import { BODIES, villageMaterial } from './material.js';
import { makeFigure, modelsOf } from './figures.js';
import { standin } from './standins.js';

const REST_MS = 34;                                                   // frames while the visitor stands: at most 30 a second, the room's breath included
const ASK_REACH = 7;
const CALL_REACH = 30;
const SHADOW = { size: 2048, x: [-42, 42], y: [GROUND, 17], z: [14, 97] };
const MOON = new Float32Array([-0.62, 0.64, 0.45]);                   // toward it: the south-west, over the west row (the storyboard's)
// Light outdoors, per register (material.js): sun scales the room's sun (by night it is the moon's own), sky and earth are the fill, room
// how much of the room's own fill comes out here (its hemisphere light, its environment).
const OPEN = {
  day: { sun: ['#fff0d8', 0.66], sky: ['#d9e3ee', 1.85], earth: ['#e8d0a8', 1.6], room: [0, 0.1] },
  night: { sun: ['#bcc6ff', 12], sky: ['#8b8fca', 5], earth: ['#7a6a92', 2.6], room: [0.4, 0.4] },
};
const MOUTH = { x: 0, y: 0.12, z: 0.6 };                               // a fire's light stands this far out of its hearth: at the coals it burnt the hearth's own walls white
const HALO = { lantern: 1.5, ember: 2.2, fountain: 2.6 };             // metres across: the glow in the air round a light, by night
const AIR = { lantern: 0.26, ember: 0.34, fountain: 0.34, hearth: 0.08 };   // its strength; a hearth's lies over its own lit walls and burnt them yellow
const GROUPS = {                                                      // what is drawn together: things that stand together
  pantheon: 'porch', piazza: 'ground', fountain: 'middle', backdrop: 'far', 'row-west': 'west',
  smithy: 'east', 'counting-house': 'east', bakery: 'east', library: 'south', shrine: 'south',
};
const groupAt = (model, x, z) => GROUPS[model] ?? (z < 33 ? 'porch' : z > 80 ? 'south' : x < 0 ? 'west' : 'east');
const CASTS = new Set(['porch', 'middle', 'west', 'east', 'south']);

const MODELS = [...new Set(['pantheon', 'piazza', 'backdrop', ...PLACES.map((p) => p.model), ...PROPS.map((p) => p.model), ...TREES.map((t) => t.model),
  ...CAST.flatMap((a) => ['day', 'night'].flatMap((m) => modelsOf(a, m)))])];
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
    return best;
  }
  const actor = (id) => CAST.find((a) => a.id === id);

  return {
    ground, aim,
    verb(aimed) {
      const a = aimed && actor(aimed.id);
      if (!a || !KEEPER_VERB[a.verb]) return '';
      if (a.verb === 'call') return pet.at.mode === 'follow' || pet.at.mode === 'lead' ? 'stay' : 'call';
      return a.keeper ? 'ask' : '';
    },
    press(id) {
      const a = actor(id);
      if (a.verb === 'call') {
        pet.press();
        engine.wake();
        return null;
      }
      if (a.keeper) pet.meet(a.keeper);
      return a.keeper;
    },
    following: () => pet.at.mode === 'follow' || pet.at.mode === 'lead',
    point(id) {
      const keeper = id && actor(id)?.keeper ? id : null;
      if (keeper === world.line) return;
      world.line = keeper;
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
    // For the scripts (window.__village, development only).
    probe: () => {
      const here = now();
      return {
        mode: engine.inspect().mode, built: !!here, seen: !!here?.seen, awake: !!timer, missing: [...world.missing], line: world.line,
        companion: { ...pet.at, look: !!pet.at.look, met: [...pet.met] },
        lights: here?.lights.map((l) => l.name) ?? [],
        figures: here?.figures.map((f) => ({ id: f.id, keeper: f.actor.keeper, kind: f.actor[engine.inspect().mode].kind, x: f.mesh.position.x, y: f.mesh.position.y, z: f.mesh.position.z, h: f.box.h, tris: f.mesh.geometry.index.count / 3 })) ?? [],
        still: here?.still ?? null,
      };
    },
  };
}

// ---- one register of it ----

async function build(ctx, world) {
  const { THREE, rig, palette, mode, scene, content, sun, first, yieldEach } = ctx;
  const day = mode === 'day';
  const scenes = {};
  await Promise.all(MODELS.map(async (name) => {
    const path = pathOf(name);
    scenes[name] = path && (await rig.loadGlb(path, rawOf(name)));
    if (!scenes[name]) {
      if (!world.missing.includes(name)) world.missing.push(name);
      scenes[name] = standin(THREE, name);
    }
  }));
  const pace = async () => { if (yieldEach) await yieldEach(); };

  // ---- everything that stands still ----

  const group = new THREE.Group();
  group.name = 'village';
  const paint = painter({ rig, palette, mode });
  const masses = {};
  const lights = [];
  const box = new THREE.Box3();
  const place = new THREE.Matrix4();
  const at = new THREE.Matrix4();
  const world3 = new THREE.Vector3();
  const light = (kind, name, pos, seen = pos) => {                    // seen: where the thing that burns is, for its halo
    const l = LIGHT[kind];
    const candela = l.candela * (day ? l.day ?? 0 : 1);
    if (candela > 0) lights.push({ name, kind, color: l.color, candela, distance: l.distance, pos: pos.clone(), seen: seen.clone() });
  };
  function stand(name, x, y, z, yaw, scale = 1, skip = null) {
    place.makeRotationY(yaw).scale(world3.setScalar(scale)).setPosition(x, y, z);
    const mass = (masses[groupAt(name, x, z)] ??= gather(ctx));
    const from = scenes[name];
    from.updateMatrixWorld(true);
    for (const top of from.children) {
      if ((top.name === 'day' || top.name === 'night') && top.name !== mode) continue;
      top.traverse((o) => {
        if (skip?.(o)) return;
        const lamp = /^(lantern|ember)-\d+/.exec(o.name);
        if (lamp) {
          const centre = box.setFromObject(o).getCenter(new THREE.Vector3());
          const from3 = centre.clone();
          if (lamp[1] === 'ember' && centre.y < 2.5) from3.add(MOUTH);  // a hearth, not a chimney's top
          light(lamp[1], name + ':' + o.name + '@' + x + ',' + z, from3.applyMatrix4(place), centre.applyMatrix4(place));
        }
        if (o.isMesh) mass.add(o, at.multiplyMatrices(place, o.matrixWorld), paint(o.userData.paint ?? o.material.name));
      });
    }
  }
  for (const name of ['pantheon', 'piazza', 'backdrop']) {
    stand(name, 0, 0, 0, 0);
    await pace();
  }
  for (const p of PLACES) {
    stand(p.model, p.at[0], GROUND, p.at[1], p.yaw);
    await pace();
  }
  for (const p of PROPS) stand(p.model, p.at[0], GROUND, p.at[1], p.yaw, 1, p.goods ? goodsOf(p.goods) : null);
  for (const t of TREES) stand(t.model, t.at[0], GROUND, t.at[1], (t.at[0] * 1.7 + t.at[1]) % 6.283, t.h);
  await pace();
  // The commit graph over the threshold's slab (shell.js), from the room's floor to the porch's inlay.
  const strip = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.02, DOOR.to - 12.24));
  strip.position.set(0, 0.064, (DOOR.to + 12.24) / 2);
  strip.updateMatrix();
  masses.ground.add(strip, strip.matrix, paint('paint-inlay'));

  light('fountain', 'fountain', world3.set(FOUNTAIN.at[0], GROUND + 3.9, FOUNTAIN.at[1]));
  for (const b of TRACE.branches) light('node', 'node-' + b.to, world3.set(b.run[1][0], GROUND + 0.5, b.run[1][1]));

  // ---- the register's light (material.js) ----

  const tint = ([css, k]) => rig.color(css, k);
  const uniforms = {
    vlRoom: { value: new Float32Array(OPEN[mode].room) }, vlSky: { value: tint(OPEN[mode].sky) }, vlEarth: { value: tint(OPEN[mode].earth) },
    vlBody: { value: new Float32Array(BODIES * 4) }, vlBodyR: { value: new Float32Array(BODIES) },
    vlLampAt: { value: new Float32Array(lights.length * 4) }, vlLampOf: { value: new Float32Array(lights.length * 4) },
  };
  lights.forEach((l, i) => {
    const c = rig.color(l.color, l.candela);
    uniforms.vlLampAt.value.set([l.pos.x, l.pos.y, l.pos.z, l.distance], i * 4);
    uniforms.vlLampOf.value.set([c.r, c.g, c.b, 1], i * 4);
  });
  const material = villageMaterial(ctx, mode, uniforms);
  let depth = null;
  const still = { triangles: 0, meshes: 0 };
  const stood = new THREE.Group();
  for (const [name, mass] of Object.entries(masses)) {
    const mesh = new THREE.Mesh(mass.build(), material);
    mesh.name = 'village-' + name;
    mesh.renderOrder = -11;
    stood.add(mesh);
    still.triangles += mass.size();
    still.meshes += 1;
    await pace();
  }
  depth = shadeOnce(ctx, stood, uniforms, day ? sun : new THREE.Vector3(...MOON).normalize(), OPEN[mode].sun);
  group.add(stood);

  // ---- the cast ----

  const clones = (name) => {
    const c = scenes[name].clone(true);
    c.traverse((o) => { if (o.isMesh) o.userData.paint ??= o.material.name; });
    return c;
  };
  const figures = [];
  for (const actor of CAST) {
    const f = makeFigure(ctx, actor, uniforms, clones);
    f.mesh.renderOrder = -11;
    f.update(0, 0, null, actor.verb === 'call' ? world.pet.at : null);
    figures.push(f);
    group.add(f.mesh);
    await pace();
  }

  // ---- the air round the lights, the blind, the keeper's line ----

  if (!day) group.add(halos(ctx, lights));
  const blinds = blind(ctx);
  group.add(...blinds);
  const line = keeperLine(ctx, content);
  group.add(line.mesh);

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
  const village = { figures, lights, still, seen: true, update: (t, dt, v) => update(t, dt, v) };
  let masked = false;

  function update(t, dt, v) {
    for (const [i, f] of figures.entries()) {
      f.update(t, dt, v, f.actor.verb === 'call' ? world.pet.at : null);
      const p = f.mesh.position;
      uniforms.vlBody.value.set([p.x, height(p.z), p.z, f.box.h], i * 4);
      uniforms.vlBodyR.value[i] = f.box.r;
    }
    const over = figures.find((f) => f.id === world.line) ?? null;
    line.show(over, v);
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
      apron.visible = true;
      if (sky) sky.value = 0;
      for (const f of figures) f.dispose();
    },
  };
}

// A stall carries every kind of goods it can; the plan says which this one sells (PROPS goods).
const goodsOf = (kind) => (o) => {
  const m = /^goods-([a-z]+)/.exec(o.name) ?? /^goods-([a-z]+)/.exec(o.parent?.name ?? '');
  return !!m && m[1] !== kind;
};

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
  const target = new THREE.WebGLRenderTarget(size, size, { format: THREE.RedFormat, depthTexture: map });
  const only = new THREE.Scene();
  only.overrideMaterial = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });
  for (const m of stood.children) m.visible = CASTS.has(m.name.slice('village-'.length));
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

// The blind: a drum round the room with the doorway cut out of it, drawn into depth alone before the
// town (order -12), and once more after it (-10) at the far plane, which gives the room a clean slate.
function blind({ THREE }) {
  const R = 15.72;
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

// What a keeper asks, over their head while the centre of the view is on them: their project's name
// and the question its own title puts (src/content/projects.js, the words after the dot).
function keeperLine({ THREE, rig, palette }, content) {
  const W = 1.9;
  const H = 0.5;
  const face = (project) => (g, w, h) => {
    const p = content.projects.list.find((x) => x.id === project);
    const [name, ask] = String(p?.title ?? '').split(/\s+·\s+/);
    g.clearRect(0, 0, w, h);
    g.fillStyle = palette.ui.bgCard;
    g.fillRect(0, 0, w, h);
    g.strokeStyle = palette.ui.accent;
    g.lineWidth = h * 0.012;
    g.strokeRect(g.lineWidth / 2, g.lineWidth / 2, w - g.lineWidth, h - g.lineWidth);
    const pad = w * 0.05;
    rig.text(g, name, pad, h * 0.32, { font: rig.font('mono', h * 0.15, { weight: 500 }), color: palette.ui.inkDim });
    if (ask) rig.text(g, ask, pad, h * 0.74, { font: rig.font('serif', rig.fitPx(g, ask, w - pad * 2, Math.round(h * 0.38), 'serif')), color: palette.ui.ink });
  };
  const mesh = rig.sign(new THREE.Group(), W, H, face(null), { ppm: 420, glow: true });
  mesh.name = 'village-line';
  mesh.renderOrder = 2;
  mesh.visible = false;
  let shown = null;
  return {
    mesh,
    show(f, eye) {
      mesh.visible = !!f;
      if (!f) return;
      if (f.actor.keeper !== shown) {
        shown = f.actor.keeper;
        rig.redraw(mesh.material.map, face(shown));
      }
      const p = f.mesh.position;
      mesh.position.set(p.x, p.y + f.box.h + 0.5, p.z);
      mesh.lookAt(eye.x, mesh.position.y + (eye.y - mesh.position.y) * 0.3, eye.z);
    },
  };
}
