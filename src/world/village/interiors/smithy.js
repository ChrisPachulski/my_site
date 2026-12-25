// The smithy: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/smithy.py what they look like).
//
//   bellows   (after hours the forge drake)  the fire leaps, the whole room with it, and sparks go up the flue
//   anvil     the hammer lifts and strikes the bar three times; it goes from red to near white and flattens
//   mould     the crucible tips and pours; the bronze cools and the mould opens on the copy. From then on it opens the post
//   balance   the copy is set in the empty pan; the beam swings and comes to rest level. From then on it opens the post
import { flames, shaft, sparks, steam } from './air.js';

// tint: the colour and strength of the fire, of the sun through the louvre (after hours the lamps), and of the sky through door and windows.
// gain: how much of the baked light each is shown at. sources: those three again as spots, and small lamps after them, for highlights.
export const LOOK = {
  day: {
    tint: [['#ff8a3c', 1], ['#fff0d8', 1], ['#c4d8f4', 1]], gain: [2.4, 1.6, 1.5],
    sources: [{ at: [34.9, 1.35, 44], size: 0.5, tint: ['#ff8a3c', 1] }, { at: [32.9, 7.0, 46.9], size: 0.7, tint: ['#fff0d8', 1] }, { at: [27.0, 2.3, 44], size: 1.7, tint: ['#c4d8f4', 1] }],
    ambient: ['#a08c78', 0.05], fire: [35.2, 1.35, 44, 1.35], outside: ['#dfe6ee', 1.5], louvre: [32.6, 6.4, 46.3, 5], dado: ['#7c2f20', 1], band: ['#3a1d18', 1], tub: [33.0, 46.3], shown: 1,
  },
  night: {
    tint: [['#ff7a30', 1], ['#ffb868', 1], ['#8a86e8', 1]], gain: [2.6, 1.6, 1.4],
    sources: [{ at: [34.9, 1.35, 44], size: 0.5, tint: ['#ff7a30', 1] }, { at: [31.3, 3.0, 47.6], size: 0.12, tint: ['#ffb868', 1] }, { at: [27.0, 2.3, 44], size: 1.7, tint: ['#8a86e8', 1] }],
    ambient: ['#6a5a90', 0.05], fire: [35.2, 1.35, 44, 1.35], outside: ['#5a56a8', 0.9], louvre: [32.6, 6.4, 46.3, 0.6], dado: ['#3c2440', 1], band: ['#c08a3e', 1], tub: [33.0, 46.3], shown: 1,
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };

export function makeSmithy(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const fire = flames(ctx, [[35.3, 1.02 + G, 43.75, 0.42, 1.15, 0.1], [35.45, 1.0 + G, 44.2, 0.5, 1.35, 0.37], [35.1, 1.0 + G, 44.05, 0.36, 0.85, 0.61], [35.35, 1.0 + G, 44.55, 0.32, 0.8, 0.83], [35.3, 1.0 + G, 43.4, 0.3, 0.7, 0.29]]);
  const up = sparks(ctx, 46, { size: 0.016, life: 1.9, drift: true, fall: 0 });
  up.uniforms.uAt.value.set(35.3, 1.15 + G, 44);
  up.uniforms.uWay.value.set(0, 1.15, 0);
  up.uniforms.uSpread.value = 0.45;
  const hit = sparks(ctx, 90, { size: 0.013, life: 0.7 });
  group.add(fire.mesh, up.mesh, hit.mesh);
  const beam = day ? shaft(ctx, { corner: [31.9, 6.35 + G, 45.65], u: [1.4, 0, 0], v: [0, -0.67, 1.3], way: [-0.167, -0.872, -0.46], long: 6.2, tint: [1.0, 0.9, 0.72], strength: 0.11 })
    : shaft(ctx, { corner: [27.1, 0.02 + G, 42.4], u: [0, 3.4, 0], v: [0, 0, 3.2], way: [0.62, -0.64, -0.45], long: 5, tint: [0.42, 0.40, 0.95], strength: 0.05 });
  group.add(beam.mesh);
  const now = { flare: 0, blow: -99, pump: -99 };
  const done = (state.done ??= {});
  void parts; void spots; void steam; void plan;
  return {
    verb: (id) => (done[id] && plan.things.find((t) => t.id === id).post ? 'read' : 'select'),
    says: (id) => (done[id] ? null : plan.things.find((t) => t.id === id).work[mode]),
    press(id) {
      const t = uniforms.uTime.value;
      const it = plan.things.find((q) => q.id === id);
      if (done[id] && it.post) return it.post;
      if (id === 'smithy-bellows') now.pump = t;
      if (id === 'smithy-anvil') now.blow = t;
      if (it.post) done[id] = true;
      return null;
    },
    update(t, dt) {
      const time = uniforms.uTime.value;
      for (const o of [fire, up, hit, beam]) o.uniforms.uTime.value = time;
      const p = time - now.pump;
      const want = p > 0 && p < 3.2 ? 0.6 + 0.6 * ease(Math.sin(p * 3.9) * 0.5 + 0.5) : 0;
      now.flare += (want - now.flare) * Math.min(1, dt * (want > now.flare ? 5 : 1.4));
      const flick = 1 + 0.07 * Math.sin(time * 9.1) * Math.sin(time * 3.7 + 1) + 0.05 * Math.sin(time * 17.3 + Math.sin(time * 5));
      glow.x = flick * (1 + 1.35 * now.flare);
      fire.uniforms.uUp.value = (1 + 0.55 * now.flare) * (0.96 + 0.08 * Math.sin(time * 6));
      up.uniforms.uUp.value = 0.5 + 1.2 * now.flare;
      return true;
    },
  };
}
