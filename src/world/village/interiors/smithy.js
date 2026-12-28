// The smithy: how it is lit, and what its things do (plan.js has where they are, world-models/town/interiors/smithy.py what they look like).
//
//   bellows   (after hours the forge drake)  the fire leaps, the whole room with it, and sparks go up the flue
//   anvil     the hammer lifts and strikes the bar three times; it goes from red to near white and flattens
//   mould     the crucible tips and pours; the bronze cools and the mould opens on the copy. From then on it opens the post
//   balance   the copy is set in the empty pan; the beam swings and comes to rest level. From then on it opens the post
import { flames, shaft, sparks, steam } from './air.js';
import { paper } from './many.js';
import { KIND } from './paints.js';
import { photographed } from './sets.js';

const f4 = (v) => v.toFixed(4);
// Two things here are real and old (world-models/town/SOURCES.md). By the casting place, on an iron-bound post, a museum's scan of Herakles at rest (smithy.py portrait(), scan.py SCANS), his
// surface laid out round his axis with his bowed head held upright, as the tavern's god has it. And in the wall past the hearth a painted vessel from a villa at Boscoreale.
const BUST = { high: 0.72, gaze: (218 * Math.PI) / 180, bow: (28 * Math.PI) / 180, down: -0.0181, ahead: -0.1816 };
const VASE = { z: 46.94, y: 1.505, w: 1.07, h: 1.176 };                // its middle, its foot, its size on the wall
const [BS, BC, GS, GC] = [Math.sin(BUST.bow), Math.cos(BUST.bow), Math.sin(BUST.gaze), Math.cos(BUST.gaze)].map((v) => v.toFixed(6));
const real = (day) => photographed({
  lay: [], pictures: { uPainting: { file: 'peristyle-vessel/color.webp', srgb: true }, uBust: { file: 'herakles-farnese/relief.webp', round: true } },
  laid: `  if (kind == ${KIND.plaster} && p.y < 3.6) {                          // over the bin the coal has blackened the wall, in the corner most
    float bin_ = an.z > 0.6 && p.z > HI.z - 0.05 ? smoothstep(33.55, 34.75, p.x) : an.x > 0.6 && p.x > HI.x - 0.05 ? smoothstep(47.45, 48.90, p.z) : 0.0;
    if (bin_ > 0.0) { float rise_ = p.y + 1.1 * (fbm(vec2(s.x * 1.7, s.y * 0.8) + 31.0) - 0.45); float dust_ = bin_ * (0.45 * smoothstep(2.90, 1.55, rise_) + 0.75 * smoothstep(1.95, 1.15, rise_)); dust_ *= 0.70 + 0.60 * smoothstep(0.30, 0.65, fbm(s * 6.0 + 2.0));      // thick over the heap, thin above
      col = mix(col, vec3(0.040, 0.034, 0.031) * (0.8 + 0.5 * grime), clamp(0.90 * dust_, 0.0, 0.92)); rough = mix(rough, 0.97, dust_); }
  }
  if (uPhotos > 0.5 && kind == ${KIND.plaster} && p.x > HI.x - 0.05 && an.x > 0.6 && p.y > 1.27 && p.y < ${f4(VASE.y + VASE.h + 0.36)} && abs(p.z - ${f4(VASE.z)}) < ${f4(VASE.w / 2 + 0.36)}) {      // the old wall let into this one
    vec2 big = vec2(${f4(VASE.w)}, ${f4(VASE.h)}); vec2 w = vec2(p.z - ${f4(VASE.z - VASE.w / 2)}, p.y - ${f4(VASE.y)}); vec2 in2 = min(w, big - w); float out_ = min(in2.x, in2.y);
    float hand_ = 0.0035 * (noise(s * 11.0) - 0.5); float worn_ = smoothstep(0.50, 0.85, fbm(s * 5.0 + 3.0) + 0.5 * (ga.r + gb.g)); float e = out_ + 0.018 * (fbm(s * 7.0) - 0.42) + 0.005 * (noise(s * 53.0) - 0.5);
    vec3 t = vPaint.rgb * (0.86 + 0.24 * grime) * (1.0 + 0.55 * ga.g + 0.35 * gb.b); t *= 1.0 - 0.28 * smoothstep(0.45, 0.75, fbm(vec2(s.x * 6.0, s.y * 0.55) + 21.0));
    float gone_ = smoothstep(0.590, 0.602, fbm(s * 0.62 + 11.0)); t = mix(col, t, gone_); float new_ = gone_ * smoothstep(1.300, 1.308, p.y) * smoothstep(-0.300, -0.285, out_ + 0.09 * (fbm(s * 4.0 + 17.0) - 0.45));      // plastered over where the wall had come off beside it
    vec3 red_ = ${day ? 'DADO' : 'vec3(0.150, 0.030, 0.034)'}; t = mix(t, red_ * (0.80 + 0.45 * grime), 0.92 * (1.0 - 0.60 * worn_) * smoothstep(px, -px, abs(out_ + 0.042 + hand_) - 0.026)); t = mix(t, red_ * 0.55, 0.8 * (1.0 - 0.7 * worn_) * smoothstep(0.0030 + px, 0.0018, abs(out_ + 0.078 + hand_)));
    t = mix(t, vec3(0.42, 0.31, 0.20) * (0.42 + 0.44 * noise(s * 90.0)), smoothstep(-0.009 - px, -0.007, e - 0.006 * noise(s * 9.0 + 2.0)));
    vec3 old_ = texture2D(uPainting, w / big).rgb; float kept_ = smoothstep(-0.001 - px * 0.5, 0.001 + px * 0.5, e);
    old_ = ${day ? 'pow(old_, vec3(1.22)) * vec3(1.26, 1.22, 1.16)' : 'pow(old_, vec3(1.18)) * vec3(0.78, 0.76, 1.20)'}; L3.x *= mix(1.0, ${day ? '0.62' : '0.42'}, kept_);      // the fire is a step away: it would turn all of it one orange
    t = mix(t, old_, kept_); t *= 1.0 - 0.42 * smoothstep(0.010, 0.0, min(in2.x, big.y - w.y) + e - out_) * kept_;      // it lies a little deeper than the wall
    float own_ = max(new_, kept_); col = mix(col, t, max(own_, step(-0.095, out_))); h = mix(h, mix(0.0030 * ga.g + 0.0040 * smoothstep(-0.010, -0.002, e) * noise(s * 60.0), 0.0012 * dot(old_, vec3(0.33)) - 0.004, kept_), own_); rough = mix(rough, 0.94, own_); deep = mix(deep, 1.0, own_);
  }
  bool bust_ = kind == ${KIND.carved} && vPaint.a > 0.45; vec3 cast_ = n0; float true_ = 0.0;
  if (bust_) {                                                          // as tavern.js has it: a spot goes the way that holds his head upright before it is looked up, and the way found there comes back bowed
    vec2 g_ = vec2(${GS}, ${GC}); vec2 b_ = vec2(${BS}, ${BC}); vec3 ox = dFdx(vO); vec3 oy = dFdy(vO);
    vec3 o3 = vec3(vO.x * g_.y - vO.z * g_.x, vO.y, vO.x * g_.x + vO.z * g_.y); o3 = vec3(o3.x, o3.y * b_.y + o3.z * b_.x - (${f4(BUST.down)}), o3.z * b_.y - o3.y * b_.x - (${f4(BUST.ahead)}));
    ox = vec3(ox.x * g_.y - ox.z * g_.x, ox.y, ox.x * g_.x + ox.z * g_.y); ox = vec3(ox.x, ox.y * b_.y + ox.z * b_.x, ox.z * b_.y - ox.y * b_.x); oy = vec3(oy.x * g_.y - oy.z * g_.x, oy.y, oy.x * g_.x + oy.z * g_.y); oy = vec3(oy.x, oy.y * b_.y + oy.z * b_.x, oy.z * b_.y - oy.y * b_.x);
    float r2_ = max(dot(o3.xz, o3.xz), 1e-5); float turn_ = atan(o3.x, o3.z); float up_ = o3.y / ${f4(BUST.high)}; vec2 at_ = vec2(fract(0.5 + turn_ / 6.2831853), up_);
    vec2 gx = vec2((o3.z * ox.x - o3.x * ox.z) / r2_ / 6.2831853, ox.y / ${f4(BUST.high)}); vec2 gy = vec2((o3.z * oy.x - o3.x * oy.z) / r2_ / 6.2831853, oy.y / ${f4(BUST.high)});
    vec3 m_ = textureGrad(uBust, at_, gx, gy).rgb; vec2 l_ = m_.xy * 2.0 - 1.0; float o_ = sqrt(max(0.0, 1.0 - dot(l_, l_))); vec2 e_ = vec2(sin(turn_), cos(turn_));
    vec3 k_ = normalize(vec3(l_.x * e_.y + o_ * e_.x, l_.y, -l_.x * e_.x + o_ * e_.y)); k_ = vec3(k_.x, k_.y * b_.y - k_.z * b_.x, k_.y * b_.x + k_.z * b_.y); cast_ = vec3(k_.x * g_.y + k_.z * g_.x, k_.y, k_.z * g_.y - k_.x * g_.x);
    float skin_ = smoothstep(0.640, 0.665, up_) * smoothstep(0.850, 0.825, up_) * smoothstep(-1.30, -1.15, turn_) * smoothstep(0.62, 0.42, turn_); float nape_ = smoothstep(0.690, 0.665, up_) * max(smoothstep(-1.70, -1.85, turn_), smoothstep(1.75, 1.95, turn_));
    float beard_ = turn_ < -0.60 ? mix(0.665, 0.400, smoothstep(-1.80, -1.35, turn_)) : mix(0.400, 0.660, smoothstep(-0.45, 1.25, turn_));      // how far down the hair of his head and his beard come, all round
    float loose_ = 1.0 - max(skin_, nape_);                             // his hair and his beard, where the few triangles are farther from the scan than on his face
    float near_ = abs(m_.z * 0.16 - min(sqrt(r2_), 0.16)); float bare_ = smoothstep(beard_ - 0.014, beard_ + 0.010, up_);      // near_: what stands behind a lock does not wear the lock. Under the beard the corners' own way holds: neck, breast and shoulders are smooth
    true_ = smoothstep(0.10, 0.50, dot(cast_, n0)) * (1.0 - smoothstep(0.0080 + 0.0060 * skin_, 0.0170 + 0.0090 * skin_, near_)) * bare_ * uPhotos;
    vec3 fire_ = vec3(35.2, 1.45, 44.0) - p; L3.x = mix(L3.x, ${day ? '0.42' : '0.60'} * (0.30 + 0.70 * smoothstep(-0.35, 0.95, dot(n0, normalize(fire_)))), 0.80 * (1.0 - bare_) * uPhotos);      // on his smooth breast the baked firelight lies in the shape of its few triangles
    vec3 fine_ = normalize(mix(n0, cast_, true_)); vec2 form_ = smoothstep(vec2(0.24), vec2(0.88), 0.5 + 0.5 * vec2(dot(vec3(abs(n0.x), n0.y, abs(n0.z)), vec3(0.355, 0.865, 0.355)), dot(vec3(abs(fine_.x), fine_.y, abs(fine_.z)), vec3(0.355, 0.865, 0.355)))); col *= mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.y) / mix(vec3(0.34, 0.29, 0.31), vec3(1.16), form_.x);      // as sets.js has it
    // Hollow or ridge, from how the way it leans changes: what the chisel and the drill left between the locks, finer than the triangles are.
    float st_ = mix(0.0044, 0.0028, loose_); vec2 sx_ = gx * mix(2.2, 1.1, loose_); vec2 sy_ = gy * mix(2.2, 1.1, loose_);      // softer on his skin, or his lids crackle
    float bend_ = textureGrad(uBust, at_ + vec2(st_, 0.0), sx_, sy_).r - textureGrad(uBust, at_ - vec2(st_, 0.0), sx_, sy_).r + textureGrad(uBust, at_ + vec2(0.0, st_), sx_, sy_).g - textureGrad(uBust, at_ - vec2(0.0, st_), sx_, sy_).g;
    float cut_ = clamp(bend_ * 1.5, -0.62, 0.30) * bare_ * (1.0 - smoothstep(0.010, 0.022, near_)) * mix(0.42, 1.0, loose_); vec3 q = vO * 9.0; float vein_ = smoothstep(0.050, 0.0, abs(fbm(q.xy * 0.55 + q.z * 0.5 + 11.0) - 0.47));
    float tone2_ = mix(tone_, max(tone_, 0.52), nape_);
    vec3 own_ = mix(vec3(0.40, 0.35, 0.31), vec3(1.02), smoothstep(0.10, 0.62, mix(0.60, tone2_, (0.45 + 0.55 * loose_) * bare_))) * (1.0 + cut_) * (0.80 + 0.26 * fbm(q.xy * 3.1 + q.zx * 1.7)) * mix(vec3(1.0), vec3(0.78, 0.76, 0.77), 0.40 * vein_);
    own_ *= 1.0 + 0.10 * (fbm(vO.xy * 34.0 + vO.zz * 21.0) - 0.5) + 0.10 * (1.0 - smoothstep(0.0008, 0.003, px)) * (noise(vO.xy * 420.0 + vO.zz * 310.0) - 0.5); own_ *= mix(vec3(0.86, 0.70, 0.54), vec3(1.0), smoothstep(-0.30, 0.02, cut_) * smoothstep(0.15, 0.50, mix(0.60, tone2_, loose_ * bare_)));      // its grain, and what has stayed brown in the hollows
    ${day ? 'own_ *= vec3(0.93, 0.86, 0.75); ' : 'own_ *= vec3(1.36, 1.46, 1.30); coat = mix(coat, 0.08, uPhotos); L3.x *= 1.10; L3.z *= 0.70; '}col *= mix(vec3(1.0), own_, 0.95 * uPhotos); rough = mix(rough, ${day ? '0.42' : '0.56'}, 0.9 * uPhotos);
  }
`,
  turned: '  if (bust_) n = normalize(mix(n, cast_, true_));\n',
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
