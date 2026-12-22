// The cast: plan.js's slots, each with its register's occupant. A figure comes from its register's file
// (fig-<name>, world-models/town/export_site.py) in its clothes, every vertex in the bind frame of the one
// bone it is rigid to, with its bones and the pose it holds. Here it is gathered into one mesh, numbered by
// bone, and moved by turning the bones: one draw call a figure. The bones are plain Object3Ds nobody
// draws; their matrices are the material's vlParts.
//
// A pose is { bone: [rx, ry, rz] } in degrees, about the bone's own head, x first, then y, then z.
import { gather, painter } from './batch.js';
import { PARTS, villageMaterial } from './material.js';
import { height } from './ground.js';

const TURN = 1.15;                                                    // how far a head turns to a visitor, radians
const NOTICE = 6;                                                     // and from how near
const RAD = Math.PI / 180;
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const smooth = (x) => x * x * (3 - 2 * x);

// The poses a beast moves between (cast.py: Q_SIT, Q_STAND, D_ALERT, wing_pose()). waits: the one it keeps
// until it is first called.
const wings = (fold, lift, sweep = 0) => Object.fromEntries([['R', -1], ['L', 1]].flatMap(([side, s]) => [
  ['wing.' + side, [0, s * (-sweep - 50 * fold), s * (lift + 30 * fold)]],
  ['wing-fore.' + side, [0, s * 110 * fold, s * -30 * fold]],
  ['wing-hand.' + side, [0, s * -150 * fold, s * 10 * fold]],
]));
const BEAST = {
  dog: {
    stand: { tail: [-20, 0, 0] },
    sit: { 'hind.L': [-70, 0, 0], 'hind-low.L': [110, 0, 0], 'hind.R': [-70, 0, 0], 'hind-low.R': [110, 0, 0], body: [-32, 0, 0], neck: [20, 0, 0], head: [16, 0, 0], 'fore.L': [30, 0, 0], 'fore.R': [30, 0, 0], tail: [40, 0, 0] },
    run: { tail: [-40, 0, 0], neck: [8, 0, 0] },
    neck: ['neck'], tail: ['tail'], stride: 7.2, down: -0.13, waits: 'sit',
  },
  wyrmling: {
    stand: { ...wings(0.45, 22), neck0: [-14, 0, 0], neck1: [-10, 0, 0], head: [18, 0, 0], tail1: [-8, -16, 0], tail2: [-10, -20, 0], tail3: [-8, -20, 0] },
    sit: { ...wings(0.95, -2), body: [-20, 0, 0], 'hind.L': [-40, 0, 0], 'hind-low.L': [64, 0, 0], 'hind.R': [-40, 0, 0], 'hind-low.R': [64, 0, 0], 'fore.L': [20, 0, 0], 'fore.R': [20, 0, 0], neck0: [6, 0, 0], neck2: [12, 0, 0], head: [20, 0, 0], tail0: [18, 0, 0], tail1: [6, 30, 0], tail2: [0, 34, 0], tail3: [0, 34, 0] },
    run: { ...wings(0.35, 34), neck0: [12, 0, 0], neck1: [6, 0, 0], head: [4, 0, 0], tail1: [-8, 0, 0], tail2: [-4, 0, 0] },
    neck: ['neck0', 'neck2'], tail: ['tail0', 'tail1', 'tail2', 'tail3'], stride: 9, down: -0.05, waits: 'stand',
  },
};
// The hammer's face on the anvil's, solved for the bronze-caster's reach.
const HAMMER_DOWN = { spine: [13, 14, 0], chest: [0, 0, 0], 'upperarm.R': [-27, 1, 9], 'forearm.R': [-57, 25, 0], 'hand.R': [-14, 0, 0] };

// source: the figure's node in its file (index.js), or a stand-in's.
export function makeFigure(ctx, actor, uniforms, source) {
  const { THREE, mode } = ctx;
  const who = actor[mode];
  const { bones, pose: held, lift = 0 } = source.userData;
  if (bones.length > PARTS) throw new Error('village: ' + who.figure + ' has ' + bones.length + ' bones, the material turns ' + PARTS);

  const paint = painter(ctx);
  const mass = gather(ctx);
  source.updateMatrixWorld(true);
  source.traverse((o) => { if (o.isMesh) mass.add(o, o.matrixWorld, paint(o.userData.paint)); });
  const turns = new Float32Array(PARTS * 16);
  const geometry = mass.build({ parts: true });
  const mesh = new THREE.Mesh(geometry, villageMaterial(ctx, mode, uniforms, { parts: turns }));
  mesh.name = 'actor-' + actor.id;

  const root = new THREE.Group();
  const rest = new Map();
  const joints = bones.map(([name, parent, head]) => {
    const o = new THREE.Object3D();
    const from = parent < 0 ? [0, 0, 0] : bones[parent][2];
    o.position.set(head[0] - from[0], head[1] - from[1], head[2] - from[2]);
    rest.set(name, { o, y: o.position.y, base: held[name] ?? [0, 0, 0] });
    return { o, parent, back: new THREE.Matrix4().makeTranslation(-head[0], -head[1], -head[2]) };
  });
  for (const { o, parent } of joints) (parent < 0 ? root : joints[parent].o).add(o);
  const trunk = bones.find(([, parent]) => parent < 0)[0];
  const skin = new THREE.Matrix4();
  function settle() {
    root.updateMatrixWorld(true);
    joints.forEach(({ o, back }, i) => skin.multiplyMatrices(o.matrixWorld, back).toArray(turns, i * 16));
  }

  const [x, z] = actor.at;
  const yaw = Math.atan2(actor.faces[0] - x, actor.faces[1] - z);
  mesh.position.set(x, height(z), z);
  mesh.rotation.y = yaw;
  const euler = new THREE.Euler();
  // A bone at a pose's angles (degrees), and over them a turn of its own (radians).
  const turn = (name, base = null, dx = 0, dy = 0, dz = 0) => {
    const r = rest.get(name);
    if (!r) return;
    const b = base ?? r.base;
    r.o.quaternion.setFromEuler(euler.set(b[0] * RAD + dx, b[1] * RAD + dy, b[2] * RAD + dz, 'ZYX'));
  };
  const raise = (y) => { const r = rest.get(trunk); r.o.position.y = r.y + y; };
  const between = (a, b, k) => [0, 1, 2].map((i) => (a?.[i] ?? 0) + ((b?.[i] ?? 0) - (a?.[i] ?? 0)) * k);
  const phase = (x * 7.3 + z * 3.1) % 6.283;
  const look = { yaw: 0, pitch: 0, on: 0 };

  // How tall it stands in its pose, and how high its head is.
  for (const name of rest.keys()) turn(name);
  raise(lift);
  settle();
  const { position, vlPart } = geometry.attributes;
  const v = new THREE.Vector3();
  let top = 0;
  for (let i = 0; i < position.count; i += 1) top = Math.max(top, v.fromBufferAttribute(position, i).applyMatrix4(skin.fromArray(turns, vlPart.getX(i) * 16)).y);
  const headY = v.setFromMatrixPosition(rest.get('head')?.o.matrixWorld ?? root.matrixWorld).y;
  const beastly = who.kind === 'dog' || who.kind === 'wyrmling';
  const box = { h: top, r: beastly ? 0.24 : actor.pose === 'sit' ? 0.31 : 0.27 };
  geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, top * 0.5, 0), top * 0.5 + 0.9);

  // The head toward the visitor (eye { x, y, z }), or back to what the figure does.
  function regard(eye, facing, up, dt, reach) {
    let ty = 0;
    let tp = 0;
    let on = 0;
    if (eye) {
      const dx = eye.x - mesh.position.x;
      const dz = eye.z - mesh.position.z;
      const d = Math.hypot(dx, dz);
      const to = wrap(Math.atan2(dx, dz) - facing);
      if (d < reach && Math.abs(to) < 2.3) {
        ty = clamp(to, -TURN, TURN);
        tp = clamp(-Math.atan2(eye.y - (mesh.position.y + up), d), -0.6, 0.5);
        on = 1;
      }
    }
    const k = 1 - Math.exp(-dt / 0.22);
    look.yaw += (ty - look.yaw) * k;
    look.pitch += (tp - look.pitch) * k;
    look.on += (on - look.on) * k;
  }

  function people(t, dt, eye) {
    const s = t + phase;
    const breath = Math.sin(s * 1.5);
    const sway = Math.sin(s * 0.43);
    regard(eye, yaw, headY, dt, NOTICE);
    const p = (name) => rest.get(name)?.base ?? [0, 0, 0];
    let spine = p('spine');
    let chest = p('chest');
    let armR = p('upperarm.R');
    let foreR = p('forearm.R');
    let armL = p('upperarm.L');
    let foreL = p('forearm.L');
    if (actor.pose === 'strike') {
      const beat = (s / 1.9) % 1;                                    // up slowly, a held breath, down fast, a rest on the iron
      const down = 1 - (beat < 0.5 ? smooth(beat / 0.5) : beat < 0.62 ? 1 : beat < 0.7 ? 1 - ((beat - 0.62) / 0.08) ** 2 : 0);
      spine = between(spine, HAMMER_DOWN.spine, down);
      chest = between(chest, HAMMER_DOWN.chest, down);
      armR = between(armR, HAMMER_DOWN['upperarm.R'], down);
      foreR = between(foreR, HAMMER_DOWN['forearm.R'], down);
      turn('hand.R', between(p('hand.R'), HAMMER_DOWN['hand.R'], down));
    } else if (actor.pose === 'sit') {
      const move = smooth(clamp(Math.sin(s * 0.6) * 3 - 2, 0, 1));    // a counter put down, a coin moved
      armR = between(armR, [-50, 8, -4], move);
      foreR = between(foreR, [-24, 0, 0], move);
    } else if (actor.pose === 'point') {
      const jab = smooth(clamp(Math.sin(s * 0.9) * 4 - 3, 0, 1));
      armR = between(armR, [-88, 8, -16], jab);
      foreR = between(foreR, [-2, 0, 0], jab);
      spine = between(spine, [4, -8, 0], jab);
    } else if (actor.pose === 'hold') {                              // the bellows: both arms, and the back with them
      const pull = 0.5 - 0.5 * Math.cos(s * 2.1);
      armR = between(armR, [-62, 0, -6], pull);
      armL = between(armL, [-62, 0, 6], pull);
      foreR = between(foreR, [-44, 0, 0], pull);
      foreL = between(foreL, [-44, 0, 0], pull);
      spine = between(spine, [9, 0, 0], pull);
    }
    raise(lift);
    turn('spine', spine, 0, 0.03 * sway, 0.01 * sway);
    turn('chest', chest, 0.014 * breath, 0.16 * look.yaw, 0);
    turn('neck', null, 0, 0.2 * look.yaw, 0);
    // Looking up from the work: the pose's own tilt of the head and the back is given back.
    const h = p('head');
    turn('head', [h[0] * (1 - look.on), h[1] * (1 - look.on), h[2]], (look.pitch - spine[0] * RAD) * look.on + 0.015 * breath, look.yaw * 0.62 + 0.07 * sway, 0.03 * Math.sin(s * 0.31));
    turn('upperarm.R', armR, -0.02 * breath);
    turn('upperarm.L', armL, 0.02 * breath);
    turn('forearm.R', foreR);
    turn('forearm.L', foreL);
    turn('tail', null, 0, 0.2 * Math.sin(s * 1.1), 0);
    turn('tail2', null, 0, 0.28 * Math.sin(s * 1.1 - 0.7), 0);
  }

  // The companion, as companion.js has it: { x, z, yaw, speed, gait, mode, look }.
  const kin = BEAST[who.kind];
  let sat = null;
  let fast = 0;
  function beast(t, dt, eye, at) {
    const s = t + phase;
    const ease = 1 - Math.exp(-dt / 0.14);
    const moving = at.speed > 0.05;
    const down = !moving && (at.mode === 'sit' || (at.mode === 'home' && kin.waits === 'sit')) ? 1 : 0;
    sat = sat === null ? down : sat + (down - sat) * ease;
    fast += ((moving ? clamp(0.25 + at.speed / 8, 0, 1) : 0) - fast) * ease;
    const step = at.gait * (at.speed > 5 ? kin.stride * 0.62 : kin.stride);
    const swing = moving ? 0.3 + 0.4 * clamp(at.speed / 6, 0, 1) : 0;
    mesh.position.set(at.x, height(at.z) + (moving ? Math.abs(Math.sin(step)) * 0.03 * (1 + fast) : 0), at.z);
    mesh.rotation.y = at.yaw;
    regard(at.look ? eye : null, at.yaw, headY, dt, 9);
    raise(kin.down * sat);
    const p = (name) => between(between(kin.stand[name], kin.run[name], fast), kin.sit[name], sat);
    turn('body', p('body'), 0.04 * fast * Math.sin(step * 2));
    for (const [end, side, way] of [['fore', 'L', 1], ['hind', 'R', 1], ['fore', 'R', -1], ['hind', 'L', -1]]) {
      turn(end + '.' + side, p(end + '.' + side), swing * way * Math.sin(step));
      turn(end + '-low.' + side, p(end + '-low.' + side), swing * 0.9 * Math.max(0, Math.cos(step) * way) * (end === 'fore' ? 1 : -0.6));
    }
    const wag = at.look ? 1 : 0.35;
    kin.tail.forEach((name, i) => turn(name, p(name), 0, wag * (0.36 / kin.tail.length ** 0.4) * Math.sin(s * (at.look && who.kind === 'dog' ? 9 : 2.2) - i * 0.6), 0));
    const share = 0.55 / kin.neck.length;
    for (const name of ['neck0', 'neck1', 'neck2', 'neck3', 'neck']) turn(name, p(name), kin.neck.includes(name) ? look.pitch * share * 0.8 + 0.02 * Math.sin(s * 1.3) : 0, kin.neck.includes(name) ? look.yaw * share : 0);
    turn('head', p('head'), look.pitch * 0.5, look.yaw * 0.45, 0.07 * Math.sin(s * 0.5));
    turn('jaw', [at.look ? 5 : 0, 0, 0], at.look ? 0.05 * (1 + Math.sin(s * 3)) : 0);
    const beat = fast * 0.42 * Math.sin(step * 1.2) + 0.035 * Math.sin(s * 1.4);
    turn('wing.L', p('wing.L'), 0, 0, beat);
    turn('wing.R', p('wing.R'), 0, 0, -beat);
    for (const name of ['wing-fore.L', 'wing-fore.R', 'wing-hand.L', 'wing-hand.R']) turn(name, p(name));
  }

  function update(t, dt, eye, at = null) {
    if (at) beast(t, dt, eye, at);
    else people(t, dt, eye);
    settle();
  }
  return { id: actor.id, actor, mesh, box, update, dispose: () => root.clear() };
}
