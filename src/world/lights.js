// The room's light, per mode: a violet-tinted base (hemisphere plus an environment baked from a
// procedural room of light, no HDRI), the oculus, and one hero light per station in the colour its
// role owns (the spec's hero-light table). Only the card's sapphire and fire lights, and the sun
// by day, cast shadows, and only the card is set to cast them.
//
//   HERO                      the default hero lights, in each station's local frame
//   buildLights(ctx, overrides)  { group, list } for ctx = { THREE, palette, mode, anchors }
//   makeEnvironment(renderer, palette)  a PMREM texture for scene.environment
//
// A station module may export hero (same shape as one HERO entry) to replace its default.
import { THREE, color } from './rig.js';
import { frame, ROOM } from './shell.js';
import { SUN, sunHit } from './sky.js';

// Each light: kind 'spot' | 'point', role (a palette.role key), pos and target in the station's
// local frame, intensity (candela at night; day scales by palette.light.hero), and for spots
// angle and penumbra; day scales it again by day. shadow marks the card's two side lights.
const bay = (role, extra = []) => [
  { kind: 'spot', role, pos: [0, 4.05, -0.3], target: [0, 0.4, -2.3], intensity: 45, angle: 0.78, penumbra: 0.9, distance: 14 },
  { kind: 'point', role, pos: [0, 0.6, -2.6], intensity: 4, distance: 5 },
  ...extra,
];
export const HERO = {
  card: [
    { kind: 'spot', role: 'sapphire', pos: [-6.6, 4.6, 3.6], target: [0, 2.7, 0], intensity: 420, angle: 0.44, penumbra: 0.7, distance: 24, shadow: true },
    { kind: 'spot', role: 'fire', pos: [6.6, 4.6, 3.6], target: [0, 2.7, 0], intensity: 420, angle: 0.44, penumbra: 0.7, distance: 24, shadow: true },
    // The violet fill from in front of and above the card: low on the floor it threw a hot specular
    // puddle across the seal.
    { kind: 'point', role: 'violet', pos: [0, 3.4, 2.4], intensity: 4, distance: 7 },
  ],
  table: [{ kind: 'spot', role: 'violet', pos: [0, 6.5, 0.4], target: [0, 0.75, 0], intensity: 120, angle: 0.36, penumbra: 0.85, distance: 14 }],
  // The Izzet pair: the west and east bays also spill their colour out across their mouths, so
  // they flank the card from the door.
  about: bay('sapphire', [{ kind: 'point', role: 'sapphire', pos: [0, 1.8, -0.6], intensity: 16, distance: 7 }]),
  skills: bay('fire', [{ kind: 'point', role: 'fire', pos: [0, 1.8, -0.6], intensity: 16, distance: 7 }]),
  engine: bay('cryo'),
  projects: bay('violet'),
  writing: bay('violet', [{ kind: 'point', role: 'reading', pos: [0.9, 1.9, -1.2], intensity: 2.2, distance: 4 }]),
  contact: bay('violet'),
  education: bay('violet'),
  resume: [
    { kind: 'point', role: 'violet', at: 'head', pos: [0, 2.2, 0.4], intensity: 14, distance: 6 },
    { kind: 'spot', role: 'violet', at: 'landings', pos: [0, 2.6, 0.5], target: [0, 1.0, -0.6], intensity: 16, angle: 0.55, penumbra: 0.9, distance: 5 },
    { kind: 'point', role: 'violet', pos: [-3.68, 1.2, 8.39], intensity: 5, distance: 5 },  // 0.8 m before the stele's face (stations/resume.js)
  ],
  sky: [],
};
// What the lit things in a bay give its own stone, whichever hero lights the station brings: a point light before its back
// wall, in the colour of what is lit there. Candela after hours; by day next to nothing, the bays being lit already.
const SHINE = { about: ['sapphire', 14], skills: ['fire', 22], engine: ['cryo', 30], projects: ['#e8a08c', 10], writing: ['reading', 16], contact: ['violet', 26], education: ['violet', 12] };
const shine = (id) => (SHINE[id] ? [{ kind: 'point', role: SHINE[id][0], pos: [0, 1.9, -1.9], intensity: SHINE[id][1], distance: 7.5, day: 0.1 }] : []);

// By day a hero light is sunlight tinted by its role: the role's colour this far toward warm white,
// so the paper stone takes a hint of the station's colour, not a wash of it.
const DAY_WARM = ['#fff3e0', 0.65];

export function buildLights(ctx, overrides = {}) {
  const p = ctx.palette;
  const L = p.light;
  const day = ctx.mode === 'day';
  const group = new THREE.Group();
  group.name = 'lights';
  const list = [];

  const hemi = new THREE.HemisphereLight(color(p.light.hemiSky), color(p.light.hemiGround), L.hemi);
  group.add(hemi);
  // The walker's own light: dark until walk mode, when the engine carries it at the eye and brings
  // the fill up (palette.light walkFill, lantern), so the room's stone reads from wherever one stands.
  const lantern = new THREE.PointLight(color(L.lanternColor), 0, L.lanternReach, 2);
  lantern.name = 'walk-lantern';
  group.add(lantern);

  // The sky's own light, in both registers: it falls from the oculus on everything that can see it, and what stands in its
  // way (the gallery, a cornice, a lintel, a table) shades what is under it. It is most of what models the room.
  const S = L.sky;
  const sky = new THREE.SpotLight(color(S.color), S.strength, S.reach, S.angle, 0.16, 2);
  sky.position.set(0, ROOM.oculus.y - 0.7, 0);
  sky.target.position.set(0, 0, 0);
  sky.castShadow = true;
  sky.shadow.mapSize.set(2048, 2048);                                // 25 mm a texel on the wall, so a moulding throws its own shade
  sky.shadow.camera.near = 1.5;
  sky.shadow.bias = -0.0008;
  sky.shadow.normalBias = 0.035;
  sky.shadow.radius = S.soft;                                        // its map is drawn once, with the room built (mirror.js shadeSky)
  sky.name = 'sky-light';
  group.add(sky, sky.target);
  list.push({ station: 'sky', light: sky });

  // The oculus: by night a cool violet pool from the aurora on the seal and the card; by day the
  // sun, a narrow beam whose cone is the oculus itself, casting the card's shadow.
  const OC = ROOM.oculus;
  if (day) {
    // The sun: a directional light over the whole room, its shadow camera wrapping the rotunda,
    // so the dome and walls shut it out everywhere but the oculus, the slits and the door. The
    // disc it throws moves with the hour (sky.js setHour).
    const sun = new THREE.DirectionalLight(color('#fff0d6'), L.sun);
    const centre = new THREE.Vector3(0, 8.5, 0);
    sun.position.copy(centre).addScaledVector(SUN, 45);
    sun.target.position.copy(centre);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    Object.assign(sun.shadow.camera, { left: -17, right: 17, top: 17, bottom: -17, near: 20, far: 72 });
    sun.shadow.camera.updateProjectionMatrix();
    sun.shadow.bias = -0.0006;
    sun.shadow.normalBias = 0.06;
    group.add(sun, sun.target);
    list.push({ station: 'sky', light: sun });
    // The town takes the sun's own strength from this light, so what the pool in here has over it comes from a beam of its own: a
    // cone from far up the sun's way that passes the oculus and falls whole on the paving.
    const land = sunHit(SUN).point;
    const far = 240;                                                 // so far that it hardly spreads on its way down
    const eye = new THREE.Vector3(0, OC.y, 0);
    const run = far + eye.distanceTo(land);
    const beam = new THREE.SpotLight(color('#fff0d6'), L.beam * run * run, 0, Math.atan((OC.radius * 0.96 * SUN.y) / far), 0.1, 2);
    beam.position.copy(eye).addScaledVector(SUN, far);
    beam.target.position.copy(land);
    beam.name = 'sun-beam';
    group.add(beam, beam.target);
    list.push({ station: 'sky', light: beam });
    // The bounce: a warm point light a little off where the disc lands, toward the room's centre,
    // standing in for the light the sunlit stone throws back into the room.
    const hit = sunHit(SUN);
    const back = new THREE.Vector3(-hit.point.x, 9 - hit.point.y, -hit.point.z).normalize();
    const bounce = new THREE.PointLight(color('#ffe3bf'), L.bounce, 24, 2);
    bounce.position.copy(hit.point).addScaledVector(back, 4.2);          // high enough to leave no hot spot on the paving
    bounce.name = 'sun-bounce-' + hit.on;
    group.add(bounce);
    list.push({ station: 'sky', light: bounce });
  } else {
    const pool = new THREE.SpotLight(color(p.role.violet).lerp(color(p.role.cryo), 0.25), 900 * L.oculus, 40, Math.atan(OC.radius / 12) * 1.25, 0.8, 2);
    pool.position.set(0, OC.y + 6, 0);
    pool.target.position.set(0, 0, 0.6);
    group.add(pool, pool.target);
    list.push({ station: 'sky', light: pool });
  }

  for (const [id, given] of Object.entries({ ...HERO, ...overrides })) {
    const anchor = ctx.anchors[id];
    if (!anchor) continue;
    const m = frame(anchor);
    // at: 'landings' stands for one light on each landing, in that landing's frame (+z into the room).
    const lights = [...given, ...shine(id)].flatMap((h) => (h.at === 'landings' ? ctx.anchors.landings.map((l) => ({ ...h, at: l })) : [h]));
    for (const h of lights) {
      let local = new THREE.Vector3(...h.pos);
      let at = h.target ? new THREE.Vector3(...h.target) : null;
      let world = m;
      if (h.at === 'head') {
        const head = ctx.anchors.landings[ctx.anchors.landings.length - 1];
        world = frame({ pos: head.pos, yaw: head.yaw });
      } else if (h.at && typeof h.at === 'object') {
        world = frame({ pos: h.at.pos, yaw: h.at.yaw });
      }
      local = local.applyMatrix4(world);
      if (at) at = at.applyMatrix4(world);
      const c = color(p.role[h.role] ?? h.role);
      if (day) c.lerp(color(DAY_WARM[0]), DAY_WARM[1]);
      const k = day ? L.hero * (h.day ?? 1) : 1;
      let light;
      if (h.kind === 'spot') {
        light = new THREE.SpotLight(c, h.intensity * k, h.distance ?? 0, h.angle ?? 0.6, h.penumbra ?? 0.8, 2);
        light.target.position.copy(at ?? local.clone().add(new THREE.Vector3(0, -1, 0)));
        group.add(light.target);
      } else {
        light = new THREE.PointLight(c, h.intensity * k, h.distance ?? 0, 2);
      }
      light.position.copy(local);
      if (h.shadow) {
        light.castShadow = true;
        light.shadow.mapSize.set(1024, 1024);
        light.shadow.bias = -0.0005;
        light.shadow.normalBias = 0.02;
        light.shadow.radius = 4;
      }
      light.name = 'hero-' + id + '-' + h.role + (h.at?.index !== undefined ? '-landing' + (h.at.index + 1) : '');
      group.add(light);
      list.push({ station: id, light });
    }
  }
  return { group, list, hemi, lantern };
}

// The light the room's surfaces reflect: a dark violet room with the slot glowing round its foot,
// the oculus bright overhead and the slits as tall pale strips; by day a paper room under a bright
// eye. Prefiltered, so rough stone takes a soft wash and the polished floor a sheen.
export function makeEnvironment(renderer, p, mode) {
  const room = new THREE.Scene();
  const day = mode === 'day';
  room.background = color(day ? p.stone.wall : p.ui.bgElev, day ? 0.9 : 1);
  const litMat = (css, k) => new THREE.MeshBasicMaterial({ color: color(css, k), side: THREE.DoubleSide });
  const hoop = (r, y, tube, css, k) => {
    const mesh = new THREE.Mesh(new THREE.TorusGeometry(r, tube, 8, 96), litMat(css, k));
    mesh.rotation.x = Math.PI / 2;
    mesh.position.y = y;
    room.add(mesh);
  };
  const disc = (r, y, css, k) => {
    const mesh = new THREE.Mesh(new THREE.CircleGeometry(r, 64), litMat(css, k));
    mesh.rotation.x = Math.PI / 2;
    mesh.position.y = y;
    room.add(mesh);
  };
  if (day) {
    // A sunlit room with contrast enough for metal to read as metal: the bright oculus, the sun's
    // disc on the floor, pale upper walls, a shaded dome and the bays as darker mouths.
    disc(3.2, 17, '#fffaf0', 16);
    hoop(8.5, 13.5, 2.2, '#cfc3aa', 0.55);
    hoop(12.9, 6.6, 1.6, '#f6efe0', 1.5);
    hoop(13, 0.4, 0.4, '#ebe5d6', 1.2);
    disc(13, -0.05, '#d8ceb6', 0.9);
    const hit = sunHit(SUN).point;
    const sun = new THREE.Mesh(new THREE.CircleGeometry(3.0, 48), litMat('#fff0d6', 5));
    sun.rotation.x = -Math.PI / 2;
    sun.position.set(hit.x, 0.02, hit.z);
    room.add(sun);
    for (let i = 0; i < 8; i += 1) {
      const b = i * 45 * Math.PI / 180;
      const mouth = new THREE.Mesh(new THREE.PlaneGeometry(5, 4.2), litMat('#7a7062', 0.55));
      mouth.position.set(Math.sin(b) * 12.9, 2.1, -Math.cos(b) * 12.9);
      mouth.lookAt(0, 2.1, 0);
      room.add(mouth);
    }
  } else {
    disc(3.2, 17, p.role.violet, 1.6);
    hoop(12.9, 0.05, 0.12, p.role.violet, 3.0);
    hoop(12.9, 0.7, 0.6, p.role.violet, 0.25);
    hoop(11.3, 4.6, 0.05, p.role.violet, 0.8);
    hoop(5.5, 0.2, 0.6, p.role.violet, 0.10);
  }
  for (let i = 0; i < 8; i += 1) {
    const b = (i * 45 + 22.5) * Math.PI / 180;
    const slit = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 8.5), litMat(day ? '#f4efe4' : p.ui.lineBright, day ? 3 : 1.2));
    slit.position.set(Math.sin(b) * 13, 5.2, -Math.cos(b) * 13);
    slit.lookAt(0, 5.2, 0);
    room.add(slit);
  }
  const pmrem = new THREE.PMREMGenerator(renderer);
  const target = pmrem.fromScene(room, 0.02, 0.1, 100, day ? { position: new THREE.Vector3(0, 1.7, 0) } : {});   // by day from eye height, so the floor reads as floor
  pmrem.dispose();
  room.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } });
  target.texture.userData.target = target;                                   // so the engine can free the whole target
  return target.texture;
}
