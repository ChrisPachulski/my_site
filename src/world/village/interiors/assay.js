// The assay room: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/assay.py what they look like).
//
//   wheel     the touchstone goes round and the ten lamps about it are lit one after another; if one does not hold, all of them go out together. The first
//             time the seventh fails, the next all ten hold
//   cup       behind the far screen the cup is poured again by somebody who has not seen the first; then the screen's blind goes up on the two of them
//   ledger    its pages go over to the last, where a seal is still to be set. From then on it opens the post
//   furnace   its door goes up on the muffle, and the heat comes out into the room; again, and it comes down
import { halos, shaft, sparks, steam } from './air.js';
import { pictures } from './pictures.js';

const DRUM = [-30.95, 70.85];
const MID = 71.62;
// As smithy.js has them. The three: what falls on the cup (the high window; after hours the lamp over it), the lamps and the furnace, and the door.
export const LOOK = {
  day: {
    tint: [['#fff0d2', 1], ['#ff9a4c', 1], ['#d3e2f8', 1]], gain: [3.3, 3.0, 2.0], leaf: 0.34, deeper: 0.5, pictures: pictures(true, { house: 'assay', medal: DRUM }),
    sources: [{ at: [-34.0, 3.07, 70.85], size: 0.5, tint: ['#fff0d2', 1] }, { at: [-33.42, 1.06, 68.85], size: 0.18, tint: ['#ff9a4c', 1] }, { at: [-27.2, 2.0, MID], size: 1.5, tint: ['#d3e2f8', 1] }, { at: [-28.75, 1.90, 74.0], size: 0.06, tint: ['#ffb060', 1], strength: 0.10 }, { at: [-29.55, 2.0, 67.6], size: 0.06, tint: ['#ffb060', 1], strength: 0.10 }],
    ambient: ['#a89e8a', 0.13], fire: [-33.42, 1.05, 68.4, 0], outside: ['#e6ebf0', 1.4], louvre: [-34.0, 3.07, 70.85, 5], lid: 3.7, trodden: DRUM, dado: ['#2a3a44', 1], band: ['#3a1d18', 1], tub: [-99, -99], extra: ['#ffa850'], shown: 1,
  },
  night: {
    tint: [['#ffc684', 1], ['#ff8a40', 1], ['#8a86e8', 1]], gain: [2.8, 2.8, 1.5], leaf: 0.26, pictures: pictures(false, { house: 'assay', medal: DRUM }),
    sources: [{ at: [-30.95, 2.30, 70.85], size: 0.16, tint: ['#ffc684', 1] }, { at: [-33.42, 1.06, 68.85], size: 0.18, tint: ['#ff8a40', 1] }, { at: [-27.2, 2.0, MID], size: 1.5, tint: ['#8a86e8', 1] }, { at: [-28.75, 1.90, 74.0], size: 0.06, tint: ['#ff9a4a', 1], strength: 0.14 }, { at: [-29.55, 2.0, 67.6], size: 0.06, tint: ['#ff9a4a', 1], strength: 0.14 }],
    ambient: ['#6a5a90', 0.085], fire: [-33.42, 1.05, 68.4, 0], outside: ['#5a56a8', 0.9], louvre: [-30.95, 2.30, 70.85, 2.5], lid: 3.7, trodden: DRUM, dado: ['#2a2440', 1], band: ['#c08a3e', 1], tub: [-99, -99], extra: ['#ffa040'], shown: 1,
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b
const TEN = 10;
const EACH = 0.42;                                                    // seconds from one lamp to the next
const FAILS = 7;                                                      // which does not hold, every other time

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const { THREE } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const up3 = ([x, y, z]) => new THREE.Vector3(x, y + G, z);
  const smoke = steam(ctx, 24, { size: 0.16, life: 2.2, tint: day ? [0.80, 0.80, 0.82] : [0.62, 0.56, 0.86], strength: 0.09 });
  const glint = sparks(ctx, 60, { size: 0.011, life: 1.0, fall: 1.0, tint: [1, 0.66, 0.24] });
  const beam = day ? shaft(ctx, { corner: [-34.08, 2.74 + G, 70.37], u: [0, 0.68, 0], v: [0, 0, 0.96], way: [0.848, -0.530, 0], long: 4.7, tint: [1.0, 0.93, 0.78], strength: 0.55 })
    : shaft(ctx, { corner: [-27.1, 0.02 + G, 70.12], u: [0, 3.1, 0], v: [0, 0, 3.0], way: [-0.62, -0.64, 0.45], long: 4, tint: [0.42, 0.40, 0.95], strength: 0.05 });
  const pour = new THREE.Mesh(new THREE.CylinderGeometry(0.0085, 0.0032, 1, 9, 6, true).translate(0, 0.5, 0), new THREE.MeshBasicMaterial({ color: ctx.rig.color('#ffb04a', 1.5) }));
  pour.visible = false;
  pour.renderOrder = -10.8;
  const flames = Array.from({ length: TEN }, (_, k) => parts['flame' + k]);
  const round = halos(ctx, flames.map((m) => m.position.clone().add(new THREE.Vector3(0, 0.02, -0.045))), { size: 0.23, strength: day ? 1.7 : 2.0 });
  const air = [smoke, glint, beam, round];
  group.add(...air.map((a) => a.mesh), pour);

  const { wheel, crucible, poured, blind, page, hatch } = parts;
  const homeHatch = hatch.position.clone();
  const done = (state.done ??= {});
  state.runs ??= 0;                                                    // how often the wheel has been turned
  state.furnace ??= false;
  state.shown ??= false;
  const [at, mouth, heat] = [up3(spots.wheel), up3(spots.mouth), up3(spots.heat)];
  const before = heat.clone().add(new THREE.Vector3(0, 0.30, 0.55));      // its light stands off from the mouth, or the stone at it burns out
  const [foot, rim] = spots.fill;
  const over = new THREE.Vector3(...spots.hinge);                       // what the page turns about
  const tipAxis = new THREE.Vector3(-1, 0, 0);
  const lip = new THREE.Vector3();
  const to = new THREE.Vector3();
  const now = { wheel: -99, cup: -99, page: -99, hatch: -99, lit: state.runs > 0 && state.runs % 2 === 0 ? TEN : 0, spin: 0, last: '', open: state.furnace ? 1 : 0 };
  let clock = 0;

  function turn(t, dt) {
    const live = now.wheel > 0;
    const fails = state.runs % 2 === 1;
    const n = live ? Math.floor(t / EACH) : -1;
    let lit = state.runs === 0 || (fails && (!live || n >= FAILS)) ? 0 : live ? Math.min(TEN, n) : TEN;
    if (live && fails && n === FAILS - 1) lit = FAILS - 1 + (Math.sin(t * 40) > 0 ? 1 : 0);      // it gutters
    if (live && fails && n >= FAILS && !now.out) { now.out = true; smoke.burst([at.x, at.y + 0.2, at.z - 0.2], [0, 0.35, 0.1], 0.5); }
    if (live && !fails && n >= TEN && !now.all) { now.all = true; glint.burst([at.x, at.y, at.z - 0.1], [0, 0.4, 0.5], 1.5); }
    now.spin += ((live && t < EACH * (fails ? FAILS : TEN) ? 1 : 0) - now.spin) * Math.min(1, dt * 2.4);
    wheel.rotation.z -= now.spin * dt * 1.9;
    now.lit = lit;
    round.uniforms.uLit.value = lit;
    flames.forEach((m, k) => {
      m.visible = k < lit;
      m.scale.set(1, 1 + 0.12 * Math.sin(clock * 9 + k * 2.1), 1);
    });
  }
  function again(t) {
    const live = now.cup > 0 && t < 7;
    const filled = state.shown ? (live ? span(t, 0.9, 2.9) : 1) : 0;
    poured.visible = filled > 0.01 && (!parts.mould || !live || t > 3.4);
    if (parts.mould) parts.mould.visible = !poured.visible;
    if (parts.mould && live && t > 3.4 && !now.set) { now.set = true; smoke.burst([mouth.x, mouth.y - 0.15, mouth.z], [0, 0.3, 0], 0.7); }
    uniforms.uCards.value.y = filled < 1 ? foot + (rim - foot) * filled : 0;
    const tip = live ? span(t, 0.1, 0.9) - span(t, 3.0, 3.8) : 0;
    crucible.quaternion.setFromAxisAngle(tipAxis, 1.12 * tip);
    pour.visible = live && t > 0.85 && t < 3.0;
    if (pour.visible) {
      lip.set(0, 0.038, -0.100).applyQuaternion(crucible.quaternion).add(crucible.position);
      to.copy(lip).sub(mouth);
      pour.position.copy(mouth);
      pour.scale.set(1 + 0.2 * Math.sin(t * 31), to.length(), 1);
      pour.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), to.normalize());
      if (t - (now.drop ?? -9) > 0.6 || t < (now.drop ?? -9)) { now.drop = t; glint.burst([mouth.x, mouth.y, mouth.z], [0, 0.8, 0], 0.5); }
    }
    const up = state.shown ? (live ? span(t, 3.9, 5.4) : 1) : live ? 1 - span(t, 0, 1.2) : 0;
    blind.scale.y = 1 - 0.955 * up;
    return live ? span(t, 0.9, 1.4) * (1 - span(t, 2.8, 5.5)) : 0;
  }
  function leaf(t) {
    const live = now.page > 0 && t < 3.0;
    const many = 3;
    const s = live ? Math.min(many - 1e-6, (t / 2.8) * many) : 0;
    const k = done['assay-ledger'] ? (live ? ease(s - Math.floor(s)) : 1) : 0;
    page.quaternion.setFromAxisAngle(over, Math.PI * 0.985 * k);
  }
  function door(dt) {
    now.open += ((state.furnace ? 1 : 0) - now.open) * Math.min(1, dt * 3.4);
    hatch.position.copy(homeHatch);
    hatch.position.y += 0.30 * now.open;
    return now.open;
  }

  const it = (id) => plan.things.find((q) => q.id === id);
  return {
    verb: (id) => (done[id] && it(id).post ? 'read' : 'work'),
    says(id) {
      if (done[id] && it(id).post) return null;
      if (id === 'assay-wheel' && now.wheel > 0 && clock - now.wheel < EACH * (state.runs % 2 ? FAILS : TEN)) return 'It turns: ten lamps, all or none';
      if (id === 'assay-wheel' && state.runs) return state.runs % 2 ? 'The seventh did not hold, so all are out: turn it again' : 'All ten at once: it may go to a reviewer';
      if (id === 'assay-cup' && now.cup > 0 && clock - now.cup < 5.4) return 'It is poured by one who has not seen the first: the blind goes up after';
      if (id === 'assay-cup' && state.shown) return 'The blind is up, compare the two: or pour once more';
      if (id === 'assay-furnace' && state.furnace) return 'Shut the furnace';
      return it(id).work[mode];
    },
    press(id) {
      const t = clock;
      if (done[id] && it(id).post) return it(id).post;
      if (id === 'assay-wheel' && (now.wheel < 0 || t - now.wheel > EACH * TEN + 0.6)) { state.runs += 1; Object.assign(now, { wheel: t, out: false, all: false }); }
      if (id === 'assay-cup' && (now.cup < 0 || t - now.cup > 5.6)) { state.shown = true; now.cup = t; now.set = false; }
      if (id === 'assay-ledger') now.page = t;
      if (id === 'assay-furnace') { state.furnace = !state.furnace; if (state.furnace) glint.burst([heat.x, heat.y, heat.z], [0, 0.7, 0.9], 0.8); }
      now.last = id;
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;
      for (const o of air) o.uniforms.uTime.value = time;
      glow.x = day ? 1 + 0.02 * Math.sin(time * 0.4) : 1 + 0.035 * Math.sin(time * 8.3) * Math.sin(time * 3.1 + 1) + 0.02 * Math.sin(time * 15.7);
      turn(t - now.wheel, dt);
      const hot = again(t - now.cup);
      leaf(t - now.page);
      const open = door(dt);
      glow.y = 1 + 0.06 * Math.sin(time * 6.7 + 2) * Math.sin(time * 2.3) + 0.25 * open;
      // One light goes to whichever of them wants it most.
      const flick = 1 + 0.08 * Math.sin(time * 13) * Math.sin(time * 5.1);
      const wants = [[at, (now.lit / TEN) * 0.95], [mouth, hot * 0.30], [before, open * 0.42]].sort((p, q) => q[1] - p[1])[0];
      uniforms.uExtra.value.set(wants[0].x, wants[0].y, wants[0].z, wants[1] * flick);
      uniforms.uHot.value = 0.38 + 0.24 * open;
    },
  };
}
