// The smithy: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/smithy.py what they look like).
//
//   bellows   (after hours the forge drake)  the fire leaps, the whole room with it, and sparks go up the flue
//   anvil     the hammer lifts and strikes the bar three times; it goes from red to near white and flattens
//   mould     the crucible tips and pours; the bronze cools and the mould opens on the copy. From then on it opens the post
//   balance   the copy is set in the empty pan; the beam swings and comes to rest level. From then on it opens the post
import { flames, shaft, sparks, steam } from './air.js';
import { paper } from './many.js';
import { KIND } from './paints.js';
import { letIn, MADE, photographed } from './sets.js';

const f4 = (v) => v.toFixed(4);
// Two things here are real and old (world-models/town/SOURCES.md). By the casting place, on an iron-bound post, a museum's scan of Herakles at rest (smithy.py portrait(), scan.py SCANS), his
// surface laid out round his axis with his bowed head held upright, as the tavern's god has it. And in the wall past the hearth a painted vessel from a villa at Boscoreale.
const NAPE = 'smoothstep(0.690, 0.665, up_) * max(smoothstep(-1.70, -1.85, turn_), smoothstep(1.75, 1.95, turn_))';
const BUST = (day) => ({
  scan: 'herakles-farnese', size: 1280, high: 0.72, gaze: (218 * Math.PI) / 180, bow: (28 * Math.PI) / 180, down: -0.0181, ahead: -0.1816, flat: NAPE,
  loose: '1.0 - max(smoothstep(0.640, 0.665, up_) * smoothstep(0.850, 0.825, up_) * smoothstep(-1.30, -1.15, turn_) * smoothstep(0.62, 0.42, turn_), ' + NAPE + ')',
  bare: 'smoothstep(-0.014, 0.010, up_ - (turn_ < -0.60 ? mix(0.665, 0.400, smoothstep(-1.80, -1.35, turn_)) : mix(0.400, 0.660, smoothstep(-0.45, 1.25, turn_))))',      // how far down the hair of his head and his beard come, all round
  near: [[0.014, 0.026], [0.008, 0.017]], tint: [[0.93, 0.86, 0.75], [1.36, 1.46, 1.30]], light: [[1, 1, 1], [1.10, 1, 0.70]],
  own: `L3.x = mix(L3.x, ${day ? '0.42' : '0.60'} * (0.30 + 0.70 * smoothstep(-0.35, 0.95, dot(n0, normalize(vec3(35.2, 1.45, 44.0) - p)))), 0.80 * (1.0 - bare_) * uPhotos);`,      // on his smooth breast the baked firelight lies in the shape of its few triangles
});
const VASE = { z: 46.94, y: 1.505, w: 1.07, h: 1.176 };                // its middle, its foot, its size on the wall
const LET = (day) => letIn({
  w: `vec2(p.z - ${f4(VASE.z - VASE.w / 2)}, p.y - ${f4(VASE.y)})`, big: [VASE.w, VASE.h], ragged: [0.018, 0.005], gap: [0.007, 0.012], bed: 'vec3(0.42, 0.31, 0.20) * (0.42 + 0.44 * noise(s * 90.0))',
  tone: day ? 'pow(old_, vec3(1.22)) * vec3(1.26, 1.22, 1.16)' : 'pow(old_, vec3(1.18)) * vec3(0.78, 0.76, 1.20)',
});
const real = (day) => photographed({
  wood: [
    { paints: ['oak', 'oakdark'], ...MADE.hewn },
  ],
  stone: [
    { paints: ['marble'] },
  ],
  day, painting: 'peristyle-vessel', scans: [BUST(day)],
  laid: `  if (kind == ${KIND.plaster} && p.y < 3.6) {                          // over the bin the coal has blackened the wall, in the corner most
    float bin_ = an.z > 0.6 && p.z > HI.z - 0.05 ? smoothstep(33.55, 34.75, p.x) : an.x > 0.6 && p.x > HI.x - 0.05 ? smoothstep(47.45, 48.90, p.z) : 0.0;
    if (bin_ > 0.0) { float rise_ = p.y + 1.1 * (fbm(vec2(s.x * 1.7, s.y * 0.8) + 31.0) - 0.45); float dust_ = bin_ * (0.45 * smoothstep(2.90, 1.55, rise_) + 0.75 * smoothstep(1.95, 1.15, rise_)); dust_ *= 0.70 + 0.60 * smoothstep(0.30, 0.65, fbm(s * 6.0 + 2.0));      // thick over the heap, thin above
      col = mix(col, vec3(0.040, 0.034, 0.031) * (0.8 + 0.5 * grime), clamp(0.90 * dust_, 0.0, 0.92)); rough = mix(rough, 0.97, dust_); }
  }
  if (uPhotos > 0.5 && kind == ${KIND.plaster} && p.x > HI.x - 0.05 && an.x > 0.6 && p.y > 1.27 && p.y < ${f4(VASE.y + VASE.h + 0.36)} && abs(p.z - ${f4(VASE.z)}) < ${f4(VASE.w / 2 + 0.36)}) {      // the old wall let into this one
    ${LET(day).edge}
    float hand_ = 0.0035 * (noise(s * 11.0) - 0.5); float worn_ = smoothstep(0.50, 0.85, fbm(s * 5.0 + 3.0) + 0.5 * (ga.r + gb.g));
    vec3 t = vPaint.rgb * (0.86 + 0.24 * grime) * (1.0 + 0.55 * ga.g + 0.35 * gb.b); t *= 1.0 - 0.28 * smoothstep(0.45, 0.75, fbm(vec2(s.x * 6.0, s.y * 0.55) + 21.0));
    float gone_ = smoothstep(0.590, 0.602, fbm(s * 0.62 + 11.0)); t = mix(col, t, gone_); float new_ = gone_ * smoothstep(1.300, 1.308, p.y) * smoothstep(-0.300, -0.285, out_ + 0.09 * (fbm(s * 4.0 + 17.0) - 0.45));      // plastered over where the wall had come off beside it
    vec3 red_ = ${day ? 'DADO' : 'vec3(0.150, 0.030, 0.034)'}; t = mix(t, red_ * (0.80 + 0.45 * grime), 0.92 * (1.0 - 0.60 * worn_) * smoothstep(px, -px, abs(out_ + 0.042 + hand_) - 0.026)); t = mix(t, red_ * 0.55, 0.8 * (1.0 - 0.7 * worn_) * smoothstep(0.0030 + px, 0.0018, abs(out_ + 0.078 + hand_)));
    ${LET(day).lies}
    L3.x *= mix(1.0, ${day ? '0.62' : '0.42'}, kept_); float own_ = max(new_, kept_); col = mix(col, t, max(own_, step(-0.095, out_))); h = mix(h, h_, own_); rough = mix(rough, 0.94, own_); deep = mix(deep, 1.0, own_);      // the fire is a step away: it would turn all of it one orange
  }
`,
});

// tint: the colour and strength of the fire, of the sun through the louvre (after hours the lamps), and of the sky through door and windows.
// gain: how much of the baked light each is shown at. sources: those three again as spots, and small lamps after them, for highlights.
export const LOOK = {
  day: {
    tint: [['#ff8a3c', 1], ['#fff0d8', 1], ['#c4d8f4', 1]], gain: [2.4, 1.9, 2.0],
    sources: [{ at: [34.9, 1.35, 44], size: 0.5, tint: ['#ff8a3c', 1] }, { at: [32.9, 7.0, 46.9], size: 0.7, tint: ['#fff0d8', 1] }, { at: [27.0, 2.3, 44], size: 1.7, tint: ['#c4d8f4', 1] }],
    ambient: ['#a08c78', 0.075], fire: [35.2, 1.35, 44, 1.35], outside: ['#dfe6ee', 1.5], louvre: [32.6, 6.4, 46.3, 5], dado: ['#7c2f20', 1], band: ['#3a1d18', 1], tub: [33.0, 46.3], shown: 1, photos: real(true),
  },
  night: {
    tint: [['#ff7a30', 1], ['#ffb868', 1], ['#8a86e8', 1]], gain: [2.6, 3.4, 1.7],
    sources: [{ at: [34.9, 1.35, 44], size: 0.5, tint: ['#ff7a30', 1] }, { at: [31.35, 3.1, 47.35], size: 0.14, tint: ['#ffb868', 1] }, { at: [27.0, 2.3, 44], size: 1.7, tint: ['#8a86e8', 1] }, { at: [29.55, 2.94, 40.9], size: 0.14, tint: ['#ffb868', 1], strength: 0.25 }],
    ambient: ['#6a5a90', 0.085], fire: [35.2, 1.35, 44, 1.35], outside: ['#5a56a8', 0.9], louvre: [32.6, 6.4, 46.3, 0.6], dado: ['#3c2440', 1], band: ['#c08a3e', 1], tub: [33.0, 46.3], shown: 1, photos: real(false),
  },
};
const ease = (x) => { const k = Math.min(1, Math.max(0, x)); return k * k * (3 - 2 * k); };
const span = (t, a, b) => ease((t - a) / (b - a));                    // 0 before a, 1 after b
const REST = 0.52;                                                    // how hot the bar lies there

export function make(ctx, { plan, mode, set, parts, uniforms, group, spots, state }) {
  set.photos.grained(parts);
  const { THREE } = ctx;
  const day = mode === 'day';
  const G = set.ground;
  const glow = uniforms.uGlow.value;
  const up3 = ([x, y, z]) => [x, y + G, z];
  const fire = flames(ctx, [[35.3, 1.02 + G, 43.75, 0.42, 1.15, 0.1], [35.45, 1.0 + G, 44.2, 0.5, 1.35, 0.37], [35.1, 1.0 + G, 44.05, 0.36, 0.85, 0.61], [35.35, 1.0 + G, 44.55, 0.32, 0.8, 0.83], [35.3, 1.0 + G, 43.4, 0.3, 0.7, 0.29]]);
  const up = sparks(ctx, 46, { size: 0.016, life: 1.9, drift: true, fall: 0 });
  up.uniforms.uAt.value.set(35.3, 1.15 + G, 44);
  up.uniforms.uWay.value.set(0, 1.15, 0);
  up.uniforms.uSpread.value = 0.45;
  const hit = sparks(ctx, 90, { size: 0.013, life: 0.7 });
  const splash = sparks(ctx, 60, { size: 0.010, life: 0.55 });
  const vapour = steam(ctx, 26, { size: 0.34, life: 3.2, tint: day ? [0.85, 0.86, 0.88] : [0.62, 0.56, 0.86], strength: 0.075 });
  const breath = sparks(ctx, 150, { size: 0.17, life: 0.42, fall: -1.2, tint: [1, 0.36, 0.07] });
  const beam = day ? shaft(ctx, { corner: [31.9, 6.35 + G, 45.65], u: [1.4, 0, 0], v: [0, -0.67, 1.3], way: [-0.167, -0.872, -0.46], long: 6.2, tint: [1.0, 0.9, 0.72], strength: 0.13 })
    : shaft(ctx, { corner: [27.1, 0.02 + G, 42.4], u: [0, 3.4, 0], v: [0, 0, 3.2], way: [0.62, -0.64, -0.45], long: 5, tint: [0.42, 0.40, 0.95], strength: 0.06 });
  // The bronze as it is poured: a thread from the crucible's lip to the mould's mouth.
  const [sx, sy, sz] = up3(spots.sprue);
  const pour = new THREE.Mesh(new THREE.CylinderGeometry(0.0075, 0.011, 1, 8, 1, true).translate(0, 0.5, 0), new THREE.MeshBasicMaterial({ color: ctx.rig.color('#ffb04a', 1.5) }));
  pour.visible = false;
  pour.renderOrder = -10.8;
  const air = [fire, up, hit, splash, vapour, breath, beam];
  group.add(...air.map((a) => a.mesh), pour);

  // What a museum's label says: cut into the slip of marble on his post and painted, and painted on the wall under the painting.
  const label = (where, right, w, h, ink, lines) => group.add(paper(ctx, up3(where), right, [0, 1, 0], w, h, (g, W, H) => { g.textAlign = 'center'; g.fillStyle = ink; for (const [text, px, y, o] of lines) { g.font = ctx.rig.font('serif', H * px, o); g.fillText(text, W / 2, H * y); } }, 1800));
  label(spots.name, [-1, 0, 0], 0.24, 0.115, day ? '#5a1a14' : '#4a1420', [['HERAKLES', 0.42, 0.50, { weight: 600 }], ['of the Farnese type', 0.25, 0.84, { italic: true }]]);
  label(spots.vase, [0, 0, 1], 0.62, 0.080, day ? '#4a160e' : '#2a0e1e', [['A PAINTED VASE', 0.46, 0.40, { weight: 600 }], ['from a villa at Boscoreale', 0.42, 0.88, { italic: true }]]);

  // ---- what moves ----

  const { hammer, bar, bellows, skin, pole, head, jaw, crucible, lid, 'pan-a': panA, 'pan-b': panB, weighed } = parts;
  const beamBar = parts.beam;
  if (head && jaw) {                                                  // the jaw goes with the head
    jaw.position.sub(head.position);
    head.add(jaw);
  }
  const home = new Map(Object.values(parts).map((m) => [m, m.position.clone()]));
  const strike = up3(spots.strike);
  const across = new THREE.Vector3(...spots.across);
  const reach = new THREE.Vector3(...strike).sub(hammer.position);
  if (across.clone().cross(reach).y < 0) across.negate();              // the way round that lifts the hammer's head
  const pan = new THREE.Vector3(...up3(spots.pan));
  const arm = panB.position.z - beamBar.position.z;
  const now = { flare: 0, blow: -99, pump: -99, pour: -99, weigh: -99, blows: 0, heat: REST };
  const done = (state.done ??= {});
  let clock = 0;                                                      // the engine's, less what it slept

  function weigh(t, time) {                                            // level once the copy lies in the other pan; till then the original has it down
    const put = done['smithy-balance'] ? (now.weigh > 0 ? span(t, 0.1, 1.5) : 1) : 0;
    const s = t - 1.5;
    const tilt = put < 1 || now.weigh < 0 ? -0.17 * (1 - (put >= 1 ? 1 : 0)) : -0.17 * Math.exp(-s * 0.95) * Math.cos(s * 3.1);
    const a = tilt + (put >= 1 ? 0.004 : 0.006) * Math.sin(time * 0.9);
    beamBar.rotation.x = a;
    for (const [m, k] of [[panA, -1], [panB, 1]]) {
      m.position.copy(home.get(m));
      m.position.y = beamBar.position.y - Math.sin(a) * arm * k;
      m.position.z = beamBar.position.z + Math.cos(a) * arm * k;
      m.rotation.x = 0.05 * Math.sin(time * 1.3 + k) * Math.abs(tilt) * 6;
    }
    const from = home.get(weighed);
    weighed.position.lerpVectors(from, pan, put);
    weighed.position.y += Math.sin(Math.PI * put) * 0.42 + (put > 0.98 ? panB.position.y - home.get(panB).y : 0);
    weighed.rotation.y = -0.8 * put;
  }
  function cast(t) {
    const made = done['smithy-mould'];
    const live = now.pour > 0;
    const tip = live ? span(t, 0.2, 1.3) - span(t, 3.7, 4.8) : 0;
    crucible.rotation.z = 1.02 * tip;
    const running = live && t > 1.15 && t < 3.85;
    pour.visible = running;
    if (running) {                                                    // the lip is where the crucible's turn has brought it
      const c = Math.cos(crucible.rotation.z);
      const s = Math.sin(crucible.rotation.z);
      const [lx, ly] = [crucible.position.x - 0.172 * c - 0.078 * s, crucible.position.y - 0.172 * s + 0.078 * c];
      pour.position.set(sx, sy - 0.05, sz);
      const to = new THREE.Vector3(lx - sx, ly - sy + 0.05, 0);
      pour.scale.set(1 + 0.2 * Math.sin(t * 31), to.length(), 1);
      pour.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), to.normalize());
      if (t - (now.drop ?? -9) > 0.5 || t < (now.drop ?? -9)) { now.drop = t; splash.burst([sx, sy, sz], [0, 1.1, 0], 0.7); }
    }
    lid.rotation.y = -2.1 * (made ? (live ? span(t, 5.2, 6.8) : 1) : 0);
    const hot = live ? Math.max(span(t, 1.2, 1.8) * (1 - span(t, 3.6, 5.2)) * 0.8, span(t, 5.2, 5.8) * Math.exp(-Math.max(0, t - 6.2) * 0.45) * 0.55) : 0;
    uniforms.uExtra.value.set(sx - 0.16, sy + (t < 5 ? 0.12 : -0.35), sz - 0.06, hot * (1 + 0.12 * Math.sin(t * 23)));
    if (live && t > 4.4 && !now.steamed) { now.steamed = true; vapour.burst([sx, sy - 0.1, sz], [0, 0.5, 0], 0.12); }
  }
  function blows(t) {
    let k = 0;
    if (now.blow > 0 && t < 3.2) {
      const n = Math.floor(t / 0.95);
      const s = (t - n * 0.95) / 0.95;
      if (n < 3) k = s < 0.62 ? ease(s / 0.62) : Math.max(0, 1 - ((s - 0.62) / 0.13) ** 2);
      const struck = n + (s > 0.75 ? 1 : 0);
      if (struck > now.blows && struck <= 3) {
        now.blows = struck;
        now.heat = 1.15;
        hit.burst(strike, [0, 1.9, 0], 2.3);
      }
    }
    hammer.quaternion.setFromAxisAngle(across, 1.05 * k);
    now.heat += (REST - now.heat) * 0.006;
    bar.scale.set(1 + 0.05 * now.blows, 1 - 0.10 * now.blows, 1 + 0.12 * now.blows);
    uniforms.uHot.value = now.heat;
  }
  function blow(t, dt, time) {                                        // the bellows, or the drake
    const on = now.pump > 0 && t < 3.3;
    if (day) {
      const k = on ? 0.5 - 0.5 * Math.cos((t / 3.3) * Math.PI * 6) : 0;
      bellows.rotation.x = -0.20 * k;
      skin.scale.y = 1 - 0.66 * k;
      pole.rotation.x = 0.13 * k;
      return on ? 0.35 + 0.75 * k : 0;
    }
    const rear = on ? span(t, 0.0, 0.7) * (1 - span(t, 0.8, 1.05)) : 0;
    const out = on ? span(t, 0.85, 1.1) * (1 - span(t, 2.7, 3.2)) : 0;
    head.rotation.x = -0.30 * rear + 0.10 * out + 0.018 * Math.sin(time * 1.15);
    head.rotation.y = 0.05 * Math.sin(time * 0.37) * (1 - out);
    jaw.rotation.x = 0.10 + 0.05 * Math.sin(time * 1.15) + 0.42 * out + 0.1 * rear;
    if (out > 0.2 && (t - (now.puff ?? -9) > 0.16 || t < (now.puff ?? -9))) {
      now.puff = t;
      breath.burst(up3(spots.mouth), [0.1, -0.75, 3.1], 0.55);
    }
    return out * (0.9 + 0.2 * Math.sin(time * 21));
  }

  return {
    verb: (id) => (done[id] && plan.things.find((t) => t.id === id).post ? 'read' : 'work'),
    says: (id) => (done[id] && plan.things.find((t) => t.id === id).post ? null : plan.things.find((t) => t.id === id).work[mode]),
    press(id) {
      const t = clock;
      const it = plan.things.find((q) => q.id === id);
      if (done[id] && it.post) return it.post;
      if (id === 'smithy-bellows') now.pump = t;
      if (id === 'smithy-anvil') Object.assign(now, { blow: t, blows: 0 });
      if (id === 'smithy-mould') now.pour = t;
      if (id === 'smithy-balance') now.weigh = t;
      done[id] = true;
      return null;
    },
    update(t, dt) {
      clock = t;
      const time = uniforms.uTime.value;                               // the shaders', which starts again every ten minutes: nothing is timed by it
      for (const o of air) o.uniforms.uTime.value = time;
      const want = blow(t - now.pump, dt, time);
      now.flare += (want - now.flare) * Math.min(1, dt * (want > now.flare ? 6 : 1.3));
      const flick = 1 + 0.07 * Math.sin(time * 9.1) * Math.sin(time * 3.7 + 1) + 0.05 * Math.sin(time * 17.3 + Math.sin(time * 5));
      glow.x = flick * (1 + 1.15 * now.flare);
      if (!day) glow.y = 1 + 0.03 * Math.sin(time * 7.3) + 0.02 * Math.sin(time * 13.1);
      fire.uniforms.uUp.value = (1 + 0.55 * now.flare) * (0.96 + 0.08 * Math.sin(time * 6));
      up.uniforms.uUp.value = 0.5 + 1.2 * now.flare;
      blows(t - now.blow);
      cast(t - now.pour);
      weigh(t - now.weigh, time);
    },
  };
}