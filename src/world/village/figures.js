// The cast (SPEC.md, "Engine", 7): plan.js's slots, each with its register's occupant. A figure is a
// model of rigid parts (world-models/village/cast/), dressed here (a robe or a tunic, a drape, a
// head, a tail, a hammer in the grip), gathered into one mesh with every vertex numbered by its part,
// and moved by turning the parts: one draw call a figure. Its joints are plain Object3Ds nobody
// draws; their matrices are the material's vlParts.
import { gather, painter } from './batch.js';
import { PARTS, villageMaterial } from './material.js';
import { PAINT } from './paint.js';
import { height } from './ground.js';

const SEAT = 0.45;                                                    // the stools' tops (tavern-table, the storyboard's)
const TURN = 1.15;                                                    // how far a head turns to a visitor, radians
const NOTICE = 6;                                                     // and from how near
const JOINTS = new Set(['pelvis', 'torso', 'neck', 'armL', 'armR', 'forearmL', 'forearmR', 'gripL', 'gripR', 'legL', 'legR', 'shinL', 'shinR', 'robe', 'tunic', 'drape', 'head', 'tail', 'hammer', 'body', 'wingL', 'wingR', 'legFL', 'legFR', 'legBL', 'legBR']);
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const smooth = (x) => x * x * (3 - 2 * x);

export const headOf = (who) => (who.kind === 'roman' ? 'head-human' : who.kind === 'folk' ? 'head-' + who.head : null);
export const modelsOf = (actor, mode) => {
  const who = actor[mode];
  const head = headOf(who);
  return head ? ['biped', head, ...(actor.holds ? [actor.holds] : [])] : [who.kind];
};

// The figure's colours by its models' own keys: folk have fur where a Roman has skin.
function colours(who, mode) {
  const c = { ...who.colors };
  const table = PAINT[mode];
  if (who.kind === 'folk') Object.assign(c, { skin: c.fur, shoe: '#2c2428' });
  if (who.kind === 'roman') c.shoe = '#5a3d28';
  for (const key of ['dark', 'horn']) c[key] ??= table[key][0];
  for (const key of Object.keys(c)) if (!c[key]) delete c[key];
  return c;
}

// model(name): a clone of a model's scene (index.js).
export function makeFigure(ctx, actor, uniforms, model) {
  const { THREE, mode } = ctx;
  const who = actor[mode];
  const biped = !!headOf(who);
  const root = new THREE.Group();
  const names = modelsOf(actor, mode);
  const body = model(names[0]);
  root.add(body);
  const find = (label, from = root) => from.getObjectByName(label) ?? null;
  const drop = (label) => find(label)?.removeFromParent();
  const sits = actor.pose === 'sit';
  if (biped) {
    if (sits || !who.long) drop('robe');
    if (sits || who.long) drop('tunic');
    if (!who.colors.drape) drop('drape');
    const head = model(names[1]);
    const tail = find('tail', head);
    find('neck')?.add(find('head', head) ?? head);
    if (tail) find('pelvis')?.add(tail);
    if (names[2]) {
      const tool = model(names[2]);
      tool.name = 'hammer';
      find('gripR')?.add(tool);
    }
  }
  root.updateMatrixWorld(true);

  // Each mesh into the frame of the joint it belongs to, numbered with it.
  const joints = [];
  const paint = painter({ ...ctx, own: colours(who, mode) });
  const mass = gather(ctx);
  const local = new THREE.Matrix4();
  root.traverse((o) => {
    if (!o.isMesh) return;
    let j = o;
    while (j.parent && j !== root && !JOINTS.has(j.name)) j = j.parent;
    let i = joints.indexOf(j);
    if (i < 0) i = joints.push(j) - 1;
    local.copy(j.matrixWorld).invert().multiply(o.matrixWorld);
    mass.add(o, local, paint(o.userData.paint), i);
  });
  if (joints.length > PARTS) throw new Error('village: ' + actor.id + ' has ' + joints.length + ' parts, the material turns ' + PARTS);
  const turns = new Float32Array(PARTS * 16);
  const geometry = mass.build({ parts: true });
  geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.8, 0), 1.7);
  const mesh = new THREE.Mesh(geometry, villageMaterial(ctx, mode, uniforms, { parts: turns }));
  mesh.name = 'actor-' + actor.id;

  const tall = (actor.scale ?? [1, 1])[mode === 'day' ? 0 : 1];
  const [x, z] = actor.at;
  mesh.position.set(x, height(z), z);
  mesh.scale.setScalar(tall);
  const yaw = Math.atan2(actor.faces[0] - x, actor.faces[1] - z);
  mesh.rotation.y = yaw;
  const rest = new Map();
  for (const label of JOINTS) {
    const o = find(label);
    if (o) rest.set(label, { o, q: o.quaternion.clone(), p: o.position.clone() });
  }
  const euler = new THREE.Euler();
  const q = new THREE.Quaternion();
  const turn = (label, rx = 0, ry = 0, rz = 0, order = 'YXZ') => {
    const r = rest.get(label);
    if (r) r.o.quaternion.copy(r.q).multiply(q.setFromEuler(euler.set(rx, ry, rz, order)));
  };
  const lift = (label, y) => {
    const r = rest.get(label);
    if (r) r.o.position.y = r.p.y + y;
  };
  const seat = sits && rest.has('pelvis') ? (SEAT + 0.1) / tall - rest.get('pelvis').p.y : 0;
  const phase = (x * 7.3 + z * 3.1) % 6.283;
  const look = { yaw: 0, pitch: 0 };
  const box = { h: (biped ? (sits ? 1.32 : 1.72) : 0.62) * tall, r: biped ? 0.27 * (sits ? 1.15 : 1) * Math.sqrt(tall) : 0.24 };

  // The head toward the visitor (eye { x, y, z }), or back to where the figure faces.
  function regard(eye, facing, headY, dt, reach) {
    let ty = 0;
    let tp = 0;
    if (eye) {
      const dx = eye.x - mesh.position.x;
      const dz = eye.z - mesh.position.z;
      const d = Math.hypot(dx, dz);
      const to = wrap(Math.atan2(dx, dz) - facing);
      if (d < reach && Math.abs(to) < 2.3) {
        ty = clamp(to, -TURN, TURN);
        tp = clamp(-Math.atan2(eye.y - (mesh.position.y + headY), d), -0.6, 0.5);
      }
    }
    const k = 1 - Math.exp(-dt / 0.22);
    look.yaw += (ty - look.yaw) * k;
    look.pitch += (tp - look.pitch) * k;
  }

  function people(t, dt, eye) {
    const s = t + phase;
    const breath = Math.sin(s * 1.5);
    const sway = Math.sin(s * 0.43);
    regard(eye, yaw, 1.55 * tall, dt, NOTICE);
    lift('pelvis', seat);
    turn('pelvis', 0, 0, 0);
    let lean = 0;
    let armR = [-0.06 - 0.02 * breath, 0, -0.07];
    let armL = [-0.05 + 0.02 * breath, 0, 0.07];
    let foreR = [-0.28, 0, 0];
    let foreL = [-0.24, 0, 0];
    if (sits) {
      for (const [side, out] of [['L', 1], ['R', -1]]) {
        turn('leg' + side, -1.48, 0.16 * out, 0);
        turn('shin' + side, 1.42);
      }
      lean = 0.1;
      armR = [-0.55 - 0.03 * breath, 0.05, -0.08];
      armL = [-0.6, -0.1, 0.08];
      foreR = [-0.95 - 0.16 * smooth(clamp(Math.sin(s * 0.6) * 3 - 2, 0, 1)), 0.25, 0];
      foreL = [-0.85, -0.3, 0];
    } else if (actor.pose === 'strike') {
      const beat = (s / 1.9) % 1;                                    // up slowly, a held breath, down fast, a rest on the iron
      const up = beat < 0.5 ? smooth(beat / 0.5) : beat < 0.62 ? 1 : beat < 0.7 ? 1 - ((beat - 0.62) / 0.08) ** 2 : 0;
      lean = 0.2 - 0.16 * up;
      armR = [-0.75 - 1.7 * up, 0, -0.12];
      foreR = [-0.55 - 0.65 * up, 0, 0];
      armL = [-0.55, -0.1, 0.12];
      foreL = [-0.8, -0.35, 0];
    } else if (actor.pose === 'hold') {
      armR = [-0.5 - 0.02 * breath, 0.1, -0.06];
      armL = [-0.5 - 0.02 * breath, -0.1, 0.06];
      foreR = [-0.95, 0.35, 0];
      foreL = [-0.95, -0.35, 0];
    } else if (actor.pose === 'point') {
      const jab = smooth(clamp(Math.sin(s * 0.9) * 4 - 3, 0, 1));
      lean = 0.05 + 0.04 * jab;
      armR = [-1.2 - 0.08 * jab, 0.12, -0.05];
      foreR = [-0.3 + 0.22 * jab, 0.1, 0];
      armL = [-0.2, 0, 0.12];
      foreL = [-1.0, -0.3, 0];
    }
    turn('torso', lean + 0.012 * breath, 0.05 * sway + 0.18 * look.yaw, 0.012 * sway);
    turn('neck', 0, 0, 0);
    turn('head', look.pitch - lean * 0.6 + 0.015 * breath, look.yaw * 0.82 + 0.08 * sway, 0.03 * Math.sin(s * 0.31));
    turn('armR', ...armR);
    turn('armL', ...armL);
    turn('forearmR', ...foreR);
    turn('forearmL', ...foreL);
    turn('tail', sits ? -0.25 : 0, 0.22 * Math.sin(s * 1.1) + 0.06 * Math.sin(s * 2.7), 0);
  }

  // The companion, as companion.js has it: { x, z, yaw, speed, gait, mode, look }.
  function beast(t, dt, eye, at) {
    const s = t + phase;
    const run = clamp(at.speed / 6, 0, 1);
    const sit = at.mode === 'sit' ? 1 : 0;
    beast.sit = (beast.sit ?? sit) + (sit - (beast.sit ?? sit)) * (1 - Math.exp(-dt / 0.12));
    const down = beast.sit;
    const stride = at.gait * (at.speed > 5 ? 5.2 : 9);
    const swing = at.speed > 0.05 ? 0.35 + 0.45 * run : 0;
    mesh.position.set(at.x, height(at.z) + (at.speed > 0.05 ? Math.abs(Math.sin(stride)) * 0.035 * (1 + run) : 0), at.z);
    mesh.rotation.y = at.yaw;
    regard(at.look ? eye : null, at.yaw, 0.6, dt, 9);
    lift('body', -0.11 * down);
    turn('body', -0.5 * down + 0.05 * run * Math.sin(stride * 2), 0, 0);
    turn('legFL', 0.5 * down + swing * Math.sin(stride));
    turn('legBR', -0.75 * down + swing * Math.sin(stride));
    turn('legFR', 0.5 * down - swing * Math.sin(stride));
    turn('legBL', -0.75 * down - swing * Math.sin(stride));
    const wag = at.look ? 1 : 0.35;
    turn('tail', 0.3 * down - 0.15 * run, wag * 0.42 * Math.sin(s * (at.look ? 9 : 2.2)), 0);
    if (rest.has('neck')) {
      turn('neck', look.pitch * 0.4 + 0.35 * down + 0.03 * Math.sin(s * 1.3), look.yaw * 0.5, 0);
      turn('head', look.pitch * 0.5 + 0.15 * down, look.yaw * 0.5, 0.06 * Math.sin(s * 0.5));
    } else turn('head', look.pitch * 0.8 + 0.45 * down, look.yaw * 0.9, 0.1 * Math.sin(s * 0.5));
    const beat = at.speed > 5 ? 0.5 * Math.sin(stride * 1.4) : 0.05 * Math.sin(s * 1.4);
    turn('wingL', 0, 0, 0.12 + beat);
    turn('wingR', 0, 0, -0.12 - beat);
  }

  function update(t, dt, eye, at = null) {
    if (at) beast(t, dt, eye, at);
    else people(t, dt, eye);
    root.updateMatrixWorld(true);
    joints.forEach((j, i) => j.matrixWorld.toArray(turns, i * 16));
  }
  return { id: actor.id, actor, mesh, box, update, dispose: () => root.clear() };
}
