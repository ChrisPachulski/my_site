// Is the light body of everybody near (public/world/near/<name>.light) the same person as their whole one from arm's length? DEV=<dev server> node world-models/town/near/check-close.mjs [WHO ...]      (nobody said: everybody)
// Both bodies are drawn in one stopped moment from 0.6 m: the face from in front, each hand and foot from where most of it is seen, and the head from both sides and behind, chest, hips and back. Every dot is told by the bone, the kind and the place on the body it is of, in each body by its own corners,
// and part by part (eyes, lids, brows, cheeks, mouth, chin, hair, hands, wrists, feet, straps and belts, the rest of their clothes, and skin that shows between those) their mean tone, their darkest and lightest, how flecked they are, how much of
// them there is, and how much lies where the other body has nothing of that part (holes, tears, hair through a veil, an arm through its sleeve) are laid beside one another. A part that the one has and the other has
// not fails, and so does one that is further off than check-close-limits.mjs allows. From afar eyes are a dot or two: every other check looks from there, and brown, empty ones went through them all.
// SHOTS=<folder>: whole and light side by side. LIGHTS=<folder>: light files from there and not from the town's. FAULT=eyes: with the fault of b4eb08a7 put back, which has to fail. SAY=<file.json>: all the numbers. MOMENT=<seconds>: another moment of what they do (5).
// Exit 1: somebody differs; 2: somebody could not be looked at, or nobody was.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { LET_IN, TONE_ELSEWHERE, leastOf, limitOf, wrongIn } from './check-close-limits.mjs';
import { opened } from './seal.mjs';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const { DEV, SHOTS, LIGHTS, FAULT, SAY, MOMENT } = process.env;
const all = readdirSync('public/world/near').filter((f) => f.endsWith('.light')).map((f) => f.slice(0, -6));
const people = process.argv.slice(2).length ? process.argv.slice(2).sort((p, q) => all.indexOf(p) - all.indexOf(q)) : all;      // in the order of the list, for the clock goes one way
const LEAST = 150;                                                     // dots of hair where there is none: fewer say nothing
const [W, H] = [1920, 1080];

function within(moment) {
  localStorage.setItem('display-mode', 'office-hours');
  window.__many = true;                                                // no limits: whoever is asked for is there whole
  const real = performance.now.bind(performance);
  const raf = window.requestAnimationFrame.bind(window);
  let [held, on] = [null, 0];
  const now = () => held ?? real() + on;                              // it never goes back: who was fetched after it had, never came
  performance.now = now;
  window.requestAnimationFrame = (fn) => raf((t) => fn(held ?? t));
  // always the same moment of what they do, or an eyelid lay in the sun in one run and in the shade of a brow in the next: ten minutes for each of them by their place in the list, whoever else is looked at, and so many seconds; two seconds to come to it. Counted from whenever it was, the third of eighteen was elsewhere than the same one alone
  window.__still = async (n = 1) => { if (held === null) { held = Math.max(now(), window.__nth * 6e5 + moment * 1000 - 2000); for (let i = 0; i < 60; i += 1) { held += 100 / 3; window.__world.wake(); await new Promise((go) => raf(go)); } } for (let i = 0; i < n; i += 1) { window.__world.wake(); await new Promise((go) => raf(go)); } };
  window.__free = () => { if (held !== null) on = held - real(); held = null; };
}

// In the page: everything about one of them. Gives back, for each body, the parts.
async function begin(who) {
  const { renderer, scene, camera } = window.__world.inspect();
  const { read } = await import('/src/world/village/near-shapes.js');
  const f = window.__village.probe().figures.find((q) => q.id === who);
  const doc = (await read(await (await fetch('/world/near/' + who + '.near')).arrayBuffer())).doc;
  const M4 = camera.matrixWorld.constructor;
  const V3 = camera.position.constructor;
  const rad = Math.PI / 180;
  const turn = (x, y, z) => new M4().makeRotationZ(z * rad).multiply(new M4().makeRotationY(y * rad)).multiply(new M4().makeRotationX(x * rad));
  const posed = [];
  for (const [name, up, at] of doc.bones) { const m = new M4().makeTranslation(...at).multiply(turn(...(doc.pose[name] ?? [0, 0, 0]))).multiply(new M4().makeTranslation(...at.map((v) => -v))); posed.push(up < 0 ? m : posed[up].clone().multiply(m)); }
  const names = doc.bones.map(([n]) => n);
  const head = names.indexOf('head');
  const unposed = posed[head].clone().invert();                        // out of the pose they were made in: upright, looking along z
  // Where a hand ends no corner can say: a light body's triangles are large there, and one of them reached up the forearm and was hand. So each corner is told as of the whole limb, and a dot is hand or foot where it lies beyond the joint.
  const LIMBS = ['head', 'hand.L', 'hand.R', 'foot.L', 'foot.R'];
  const before = { neck: 1, 'forearm.L': 2, 'forearm.R': 3, 'shin.L': 4, 'shin.R': 5 };
  const group = names.map((n) => before[n] ?? LIMBS.indexOf(n) + 1);
  const mine = { whole: {}, light: {} };
  scene.traverse((o) => {
    const [, body, sort] = /^(near|light|many)-(cloth|skin|hair)$/.exec(o.name) ?? [];
    if (!sort || !o.isMesh) return;
    if (body === 'many') { mine.light[sort] ??= o; return; }
    if (Math.hypot(o.matrixWorld.elements[12] - f.x, o.matrixWorld.elements[14] - f.z) < 0.3) mine[body === 'near' ? 'whole' : 'light'][sort] = o;
  });
  if (!mine.whole.skin || !mine.light.skin) return { error: 'a body of ' + who + ' is not in the town' };
  const row = window.__rows.indexOf(who);                              // which of the batch is theirs
  for (const body of ['whole', 'light']) for (const [sort, mesh] of Object.entries(mine[body])) {
    const { nfWho, nfMuch, nfSort, position } = mesh.geometry.attributes;
    const code = new Float32Array(position.count);
    for (let i = 0; i < code.length; i += 1) {
      let b = 0;
      if (nfMuch) for (let k = 1; k < 4; k += 1) if (nfMuch.array[i * 4 + k] > nfMuch.array[i * 4 + b]) b = k;
      code[i] = 10 * group[nfWho.array[i * 4 + b]] + (sort === 'cloth' ? (Math.round(nfSort.array[i * 2]) === 3 ? 5 : 4) : sort === 'hair' ? 3 : nfSort.array[i * 2] > 5.5 ? 2 : 1);
    }
    mesh.geometry.setAttribute('nfCode', new position.constructor(code, 1));
  }
  const joints = LIMBS.map((n) => { const i = names.indexOf(n); const up = doc.bones[i][1]; const at = new V3(...doc.bones[i][2]).applyMatrix4(posed[i]); return { bone: i, at, way: at.clone().sub(new V3(...doc.bones[up][2]).applyMatrix4(posed[up])).normalize() }; });
  const beyond = (g, p, short = -0.005) => { const { at, way } = joints[g - 1]; return (p.x - at.x) * way.x + (p.y - at.y) * way.y + (p.z - at.z) * way.z > -short; };
  // the whole one's eyes, and the middle of each hand and foot
  const mid = {};
  const { position, nfCode } = mine.whole.skin.geometry.attributes;
  const v = new V3();
  const eyes = [];
  for (let i = 0; i < position.count; i += 1) {
    const c = nfCode.array[i];
    v.fromBufferAttribute(position, i);
    if (c === 12) eyes.push(v.clone().applyMatrix4(unposed));
    if (c > 20 && beyond(Math.floor(c / 10), v)) { const m = mid[Math.floor(c / 10)] ??= { sum: new V3(), n: 0 }; m.sum.add(v); m.n += 1; }
  }
  if (!eyes.length) return { error: who + ' has no eyes that are marked' };
  const cx = eyes.reduce((s, p) => s + p.x, 0) / eyes.length;
  const [left, right] = [1, -1].map((s) => eyes.filter((p) => (p.x - cx) * s > 0).reduce((q, p, _, a) => q.addScaledVector(p, 1 / a.length), new V3()));
  const between = left.clone().add(right).multiplyScalar(0.5);
  const d = left.distanceTo(right);
  const stands = mine.whole.skin.matrixWorld;
  const turns = mine.whole.skin.material.uniforms.vlParts.value;
  const inTown = (bone, p) => p.applyMatrix4(new M4().fromArray(turns, bone * 16)).applyMatrix4(stands);
  const eyesAt = () => inTown(head, between.clone().applyMatrix4(posed[head]));
  const ahead = () => inTown(head, between.clone().add(new V3(0, 0, 1)).applyMatrix4(posed[head])).sub(eyesAt()).normalize();
  // the drawing of places: the same shaders with another end
  const VARY = ' varying vec3 nfPlace; flat varying float nfIs;';
  const placed = (m, what = 'nfPlace') => {
    const end = m.vertexShader.lastIndexOf('}');
    const is = m.defines.NF_MANY === undefined ? 'nfCode' : '(abs(nfOne - ' + row.toFixed(1) + ') < 0.5 ? nfCode : 0.0)';
    const hair = m.defines.NF_HAIR !== undefined;
    return new m.constructor({
      uniforms: m.uniforms, defines: { ...m.defines }, side: m.side, depthFunc: 3, depthWrite: true, transparent: false, blending: 0,
      vertexShader: 'attribute float nfCode;' + VARY + m.vertexShader.slice(0, end) + ' nfPlace = ' + (what === 'nfPlace' ? 'position' : 'vec3(nfAt, 0.0)') + '; nfIs = ' + is + '; }',
      fragmentShader: hair ? VARY + m.fragmentShader.replace('if (a < 0.04) discard;', 'if (a < 0.30) discard;').replace(/#include <tonemapping_fragment>[^}]*}/, 'gl_FragColor = vec4(nfPlace, nfIs); }') : VARY + ' void main() { gl_FragColor = vec4(nfPlace, nfIs); }',
    });
  };
  const places = new Map();
  const sheets = new Map();
  for (const body of ['whole', 'light']) for (const mesh of Object.values(mine[body])) for (const m of [mesh.material].flat()) if (!places.has(m)) { places.set(m, placed(m)); sheets.set(m, placed(m, 'sheet')); }
  let Target = null;
  const set = renderer.setRenderTarget.bind(renderer);
  renderer.setRenderTarget = (t, ...r) => { if (t && !Target) Target = t.constructor; return set(t, ...r); };
  await window.__still(2);
  renderer.setRenderTarget = set;
  if (!Target) { const q = Object.values(mine.light).map((m) => m.parent); return { error: 'nothing to draw into, ' + q.length }; }
  const [w, h] = [renderer.domElement.width, renderer.domElement.height];
  const target = new Target(w, h, { type: 1015, format: 1023, magFilter: 1003, minFilter: 1003 });
  const firsts = [];
  scene.traverse((o) => { if (/^near-first-/.test(o.name) && Math.hypot(o.matrixWorld.elements[12] - f.x, o.matrixWorld.elements[14] - f.z) < 0.3) firsts.push(o); });
  const draw = (body, from, to, place) => {
    const cam = camera.clone();
    cam.position.copy(from);
    cam.near = 0.05;
    cam.updateProjectionMatrix();
    cam.up.set(0, 1, 0);
    cam.lookAt(to);
    cam.updateMatrixWorld(true);
    cam.layers.set(9);
    const mine_ = [...Object.values(mine[body]), ...(body === 'whole' && !place ? firsts : [])];
    const kept = mine_.map((m) => m.material);
    for (const m of mine_) m.layers.enable(9);
    if (place) for (const m of mine_) { const other = place === 'sheet' ? sheets : places; m.material = Array.isArray(m.material) ? m.material.map((q) => other.get(q)) : other.get(m.material); }
    const was = [renderer.getRenderTarget(), renderer.autoClear, renderer.shadowMap.autoUpdate, scene.background];
    renderer.shadowMap.autoUpdate = false;
    renderer.autoClear = false;
    scene.background = null;
    renderer.setRenderTarget(target);
    const clear = renderer.getClearAlpha();
    const tint = renderer.getClearColor(camera.userData.tint ?? (camera.userData.tint = new (Object.getPrototypeOf(scene.getObjectByProperty('isDirectionalLight', true).color).constructor)()));
    const old = tint.clone();
    renderer.setClearColor(0x000000, 0);
    renderer.clear();
    renderer.render(scene, cam);
    renderer.setClearColor(old, clear);
    const px = new Float32Array(w * h * 4);
    renderer.readRenderTargetPixels(target, 0, 0, w, h, px);
    renderer.setRenderTarget(was[0]);
    [, renderer.autoClear, renderer.shadowMap.autoUpdate, scene.background] = was;
    mine_.forEach((m, i) => { m.material = kept[i]; m.layers.disable(9); });
    return px;
  };
  const eye = (q) => 255 * Math.min(1, Math.max(0, q)) ** (1 / 2.2);
  const u = new V3();
  // which part a dot is of: head by where it lies, counted in what lies between their eyes
  const partOf = (px, i, plain) => {
    const code = Math.round(px[i + 3]);
    const [g, kind] = [Math.floor(code / 10), code % 10];
    if (!code) return null;
    if (plain) return [null, 'skin', 'skin', 'hair', 'clothes', 'straps'][kind];      // from further round nothing is told by a bone: its border on the light body is as coarse as the triangles there
    u.set(px[i], px[i + 1], px[i + 2]);
    if (g > 1 && !beyond(g, u)) return g < 4 && beyond(g, u, 0.10) && kind !== 4 ? (kind === 5 ? 'band ' : 'wrist ') + (g === 2 ? 'L' : 'R') : null;      // a loaf on the palm hangs on the same bones as a sleeve: of cloth nothing is asked here
    if (g > 3) return g === 4 ? 'foot L' : 'foot R';
    if (kind > 3) return null;
    if (g > 1) return kind === 1 ? (g === 2 ? 'hand L' : 'hand R') : null;
    if (g !== 1) return null;
    if (kind === 2) return 'eyes';
    u.applyMatrix4(unposed).sub(between).multiplyScalar(1 / d);
    const side = Math.abs(u.x);
    if (u.y > 0.95) return kind === 3 ? 'hair' : null;
    if (u.z < -1.2) return null;
    if (Math.abs(side - 0.5) < 0.3 && Math.abs(u.y) < 0.2) return 'lids';
    if (Math.abs(side - 0.5) < 0.4 && u.y > 0.22 && u.y < 0.65) return 'brows';
    if (side < 0.5 && u.y < -0.85 && u.y > -1.35) return 'mouth';
    if (side < 0.9 && u.y <= -1.35 && u.y > -2.4) return 'chin';
    if (side > 0.35 && side < 1 && u.y < -0.25 && u.y > -0.85) return 'cheeks';
    return null;
  };
  const NAMES = [null];
  const told = (place, on, seen, as) => {
    const light = new Float32Array(w * h).fill(NaN);
    const kinds = new Uint8Array(w * h);
    const sheet = new Float32Array(w * h * 2);
    const tones = new Float32Array(w * h);
    for (let i = 0; i < w * h; i += 1) { const code = Math.round(place[i * 4 + 3]); if (code) { kinds[i] = code % 10; sheet[i * 2] = on[i * 4]; sheet[i * 2 + 1] = on[i * 4 + 1]; tones[i] = 0.3 * eye(seen[i * 4]) + 0.6 * eye(seen[i * 4 + 1]) + 0.1 * eye(seen[i * 4 + 2]); } }
    const label = new Uint8Array(w * h);                               // which part each dot is of, to lay beside the other body's
    const parts = {};
    for (let i = 0; i < w * h; i += 1) {
      const part = as(partOf(place, i * 4, as.plain));
      if (!part) continue;
      if (!NAMES.includes(part)) NAMES.push(part);
      label[i] = NAMES.indexOf(part);
      const c = [0, 1, 2].map((k) => eye(seen[i * 4 + k]));
      light[i] = 0.3 * c[0] + 0.6 * c[1] + 0.1 * c[2];
      const p = parts[part] ??= { n: 0, sum: [0, 0, 0], hair: 0, at: [] };
      p.n += 1;
      p.at.push(i);
      if (Math.round(place[i * 4 + 3]) % 10 === 3) p.hair += 1;
      for (let k = 0; k < 3; k += 1) p.sum[k] += c[k];
    }
    const out = {};
    for (const [name, p] of Object.entries(parts)) {
      const by = p.at.map((i) => light[i]).sort((a, b) => a - b);
      let [fleck, dots] = [0, 0];
      for (const i of p.at) { let [s, n] = [0, 0]; for (const [x, y] of [[4, 0], [-4, 0], [0, 4], [0, -4], [3, 3], [-3, 3], [3, -3], [-3, -3]]) { const q = light[i + x + y * w]; if (q >= 0) { s += q; n += 1; } } if (n > 5) { fleck += Math.abs(light[i] - s / n); dots += 1; } }
      out[name] = { n: p.n, mean: p.sum.map((s) => s / p.n), dark: by[Math.floor(0.05 * by.length)], pale: by[Math.floor(0.95 * by.length)], fleck: dots ? fleck / dots : 0, hair: p.hair / p.n };
    }
    return { out, label, kinds, sheet, tones };
  };
  // Cloth of the light body that is another piece of cloth than what the whole one shows there: its place on the sheet, which both share, is none that is seen within REACH dots on the whole one. So a fold from underneath is told that comes through the one over it,
  // which is cloth in both. Neither sign does alone: folds in good order differ as much in brightness as a slit does, and two folds of one cloth that have changed places are seen by nobody. So a dot counts only if neither its place on the sheet (within FAR) nor its
  // brightness is to be found near by. Gives the most such dots in any square of SQUARE, for each of three distances in brightness, of 255.
  const layers = (whole, light) => {
    const [REACH, SQUARE] = [18, 40];
    const FAR = 0.02;
    const near = [0];
    for (const r of [6, 12, 18]) for (let k = 0; k < 8; k += 1) near.push(Math.round(r * Math.cos(k * Math.PI / 4)) + w * Math.round(r * Math.sin(k * Math.PI / 4)));
    return [15, 25, 40].map((tone) => {
      const count = new Uint16Array(Math.ceil(w / SQUARE * 2 + 2) * Math.ceil(h / SQUARE * 2 + 2));
      const wide = Math.ceil(w / SQUARE * 2 + 2);
      let all = 0;
      for (let y = REACH; y < h - REACH; y += 1) for (let x = REACH; x < w - REACH; x += 1) {
        const i = y * w + x;
        if (light.kinds[i] < 4) continue;
        let [found, cloth] = [false, 0];
        for (const s of near) { const o = i + s; if (whole.kinds[o] < 4) continue; cloth += 1; if (Math.abs(whole.tones[o] - light.tones[i]) < tone || Math.hypot(whole.sheet[o * 2] - light.sheet[i * 2], whole.sheet[o * 2 + 1] - light.sheet[i * 2 + 1]) < FAR) { found = true; break; } }
        if (found || cloth < 20) continue;                            // at its edge against the sky there is less to be found
        all += 1;
        const [a, b] = [Math.floor(x / SQUARE * 2), Math.floor(y / SQUARE * 2)];
        for (const [p, q] of [[a, b], [a + 1, b], [a, b + 1], [a + 1, b + 1]]) count[q * wide + p] += 1;
      }
      let best = 0;
      for (let k = 1; k < count.length; k += 1) if (count[k] > count[best]) best = k;
      return { most: count[best], all, at: [(best % wide) * SQUARE / 2, h - Math.floor(best / wide) * SQUARE / 2] };
    });
  };
  // how much of each part, in either body, has nothing of that part in the other one near it
  const strays = (a, b) => {
    const around = [0];
    for (const r of [5, 10]) for (let k = 0; k < 8; k += 1) around.push(Math.round(r * Math.cos(k * Math.PI / 4)) + w * Math.round(r * Math.sin(k * Math.PI / 4)));
    const lost = {};
    const over = {};
    for (const [one, other] of [[a, b], [b, a]]) for (let i = 0; i < one.length; i += 1) {
      if (!one[i]) continue;
      const q = lost[NAMES[one[i]]] ??= [0, 0];
      q[1] += 1;
      if (!around.some((s) => other[i + s] === one[i])) { q[0] += 1; if (one === b) over[NAMES[one[i]]] = (over[NAMES[one[i]]] ?? 0) + 1; }
    }
    return Object.fromEntries(Object.entries(lost).map(([k, [n, sum]]) => [k, { stray: n / sum, ...(/^hair/.test(k) && { over: over[k] ?? 0 }) }]));
  };
  const show = (pair, name, S = 620, [mx, my] = [w / 2, h / 2]) => {
    const [x0, y0] = [Math.round(Math.min(w - S, Math.max(0, mx - S / 2))), Math.round(Math.min(h - S, Math.max(0, h - my - S / 2)))];
    const canvas = Object.assign(document.createElement('canvas'), { width: S * 2 + 10, height: S });
    const g = canvas.getContext('2d');
    pair.forEach((px, k) => { const im = g.createImageData(S, S); for (let y = 0; y < S; y += 1) for (let x = 0; x < S; x += 1) { const i = ((y0 + S - 1 - y) * w + x0 + x) * 4; const o = (y * S + x) * 4; for (let c = 0; c < 3; c += 1) im.data[o + c] = eye(px[i + c]); im.data[o + 3] = 255; } g.putImageData(im, k * (S + 10), 0); });
    return [name, canvas.toDataURL('image/png').split(',')[1]];
  };
  const be = async (body) => { window.__near.force[who] = body; await window.__still(6); return window.__near().find((q) => q.id === who).body; };
  window.__close = async (shots) => {
    const bodies = { whole: {}, light: {} };
    const pictures = [];
    if (await be('whole') !== 'whole') return { error: who + ' is not drawn whole' };
    const at = eyesAt();
    const look = ahead();
    const down = at.clone().add(new V3(0, -0.6 * d, 0));
    const views = [['face', down.clone().addScaledVector(look, 0.6), down, (p) => (p && !/hand|foot|wrist/.test(p) ? p : null)]];
    const face = new V3(look.x, 0, look.z).normalize();
    for (const [g, part] of [[2, 'hand L'], [3, 'hand R'], [4, 'foot L'], [5, 'foot R']]) {
      if (!mid[g]) continue;
      const to = inTown(joints[g - 1].bone, mid[g].sum.clone().multiplyScalar(1 / mid[g].n));
      let best = null;
      for (const deg of [0, 45, -45, 90, -90, 180]) for (const up of [0.15, 0.8]) {
        const way = face.clone().applyAxisAngle(new V3(0, 1, 0), deg * rad).setY(up).normalize();
        const from = to.clone().addScaledVector(way, 0.6);
        const px = draw('whole', from, to, true);
        let n = 0;
        for (let i = 0; i < px.length; i += 16) if (partOf(px, i) === part) n += 1;
        if (!best || n > best.n) best = { n, from };
      }
      views.push([part, best.from, to, (p) => (p === part || p === part.replace('hand', 'wrist') ? p : null)]);
    }
    for (const [name, deg] of [['left', 90], ['right', -90], ['behind', 180]]) {
      const to = at.clone().addScaledVector(face, -0.08);
      views.push([name, to.clone().addScaledVector(face.clone().applyAxisAngle(new V3(0, 1, 0), deg * rad).setY(0.35).normalize(), 0.6), to, Object.assign((p) => p && p + ' ' + name, { plain: true })]);
    }
    for (const [name, bone, way, far] of [['chest', 'chest', 1, 0.8], ['hips', 'pelvis', 1, 0.8], ['back', 'chest', -1, 0.75]]) {
      const i = names.indexOf(bone);
      const to = inTown(i, new V3(...doc.bones[i][2]).applyMatrix4(posed[i]));
      views.push([name, to.clone().addScaledVector(face, way * far), to, Object.assign((p) => p && p + ' ' + name, { plain: true })]);
    }
    const drawn = {};
    const labels = {};
    const looks = {};
    for (const body of ['whole', 'light']) {
      if (await be(body) !== body) return { error: who + ' is not drawn ' + body };
      for (const [name, from, to, as] of views) { const seen = draw(body, from, to, false); const { out, label, kinds, sheet, tones } = told(draw(body, from, to, true), draw(body, from, to, 'sheet'), seen, as); Object.assign(bodies[body], out); (labels[name] ??= []).push(label); (looks[name] ??= []).push({ kinds, sheet, tones }); if (shots) (drawn[name] ??= []).push(seen); }
    }
    if (shots) for (const [name, pair] of Object.entries(drawn)) pictures.push(show(pair, name.replace(' ', '-')));
    const spots = Object.fromEntries(Object.entries(looks).map(([name, [a, b]]) => [name, layers(a, b)]));
    if (shots) for (const [name, [, worst]] of Object.entries(spots).sort((p, q) => q[1][1].most - p[1][1].most).slice(0, 2)) if (worst.most > 30) pictures.push(show(drawn[name], 'worst-' + name.replace(' ', '-') + '-' + worst.most, 300, worst.at));
    target.dispose();
    return { ...bodies, stray: Object.assign({}, ...Object.values(labels).map(([a, b]) => strays(a, b))), spots, pictures };
  };
  return { ahead: ahead().toArray(), at: [f.x, f.z] };
}

const times = (a, b) => Math.max(a, b) / Math.max(1e-6, Math.min(a, b));
function gaps(whole, light, stray) {
  const out = {};
  for (const part of new Set([...Object.keys(whole), ...Object.keys(light)])) {
    const [a, b] = [whole[part], light[part]];
    if (Math.max(a?.n ?? 0, b?.n ?? 0) < leastOf(part)) continue;
    if (!a || !b) { out[part] = { much: Infinity }; continue; }
    out[part] = { much: times(a.n, b.n), mean: Math.max(...a.mean.map((v, i) => Math.abs(v - b.mean[i]))), dark: Math.abs(a.dark - b.dark), pale: Math.abs(a.pale - b.pale), fleck: (b.fleck + 1) / (a.fleck + 1), hair: Math.abs(a.hair - b.hair), stray: stray[part].stray, ...(stray[part].over > LEAST && { over: stray[part].over / b.n }) };
  }
  return out;
}

const fileOf = (who) => { const own = LIGHTS + '/' + who + '.light'; return readFileSync(LIGHTS && existsSync(own) ? own : 'public/world/near/' + who + '.light'); };
const markOf = (who) => opened(fileOf(who)).doc.mended;

const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
let [bad, blind, seen] = [0, 0, 0];
const numbers = {};
try {
  const page = await browser.newPage({ viewport: { width: W, height: H } });
  page.setDefaultTimeout(240000);
  page.on('pageerror', (e) => { console.log('PAGE', e.message); blind += 1; });
  page.on('console', (m) => { if (/^world:/.test(m.text())) blind += 1; if (/world:|WebGL|GL_|THREE/.test(m.text())) console.log(m.text().slice(0, 600)); });
  if (LIGHTS) await page.route(/\/world\/near\/[^/]+\.light/, (r) => { const file = LIGHTS + '/' + new URL(r.request().url()).pathname.split('/').pop(); return existsSync(file) ? r.fulfill({ body: readFileSync(file) }) : r.continue(); });
  if (FAULT === 'eyes') await page.route(/\/world\/village\/near\.js/, async (r) => { const res = await r.fetch(); const was = await res.text(); const now = was.replace('abs(nfOne - nfReads) < 0.5', 'true'); if (now === was) throw new Error('the fault could not be put back'); await r.fulfill({ response: res, body: now }); });
  await page.addInitScript(within, Number(MOMENT ?? 5));
  await page.addInitScript((ids) => { window.__rows = ids; }, all);      // as vite.config.js gives them to the page
  await page.goto(DEV, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]');
  await page.locator('.walk-enter').click();
  await page.waitForFunction((n) => window.__village?.probe().built && window.__near?.().filter((q) => q.light).length === n, all.length);
  await page.evaluate(() => window.__village.settled());
  for (const who of people) {
    try {
      await page.evaluate((n) => { window.__nth = n; }, all.indexOf(who) + 1);
      await page.evaluate((id) => { window.__free(); for (const q of window.__near()) window.__near.force[q.id] = q.id === id ? 'whole' : 'nobody'; window.__near.sides[id] = window.__near().find((q) => q.id === id).sheets.map((s) => s.full ?? 2048); }, who);      // a picture asked for larger than its file is is fetched for ever, and the next one never
      const stand = (way) => page.evaluate(([id, [dx, dz]]) => { const f = window.__village.probe().figures.find((q) => q.id === id); const s = 0.6 / Math.max(0.01, Math.hypot(dx, dz)); const [x, z] = [f.x + dx * s, f.z + dz * s]; window.__walk.debug().run({ from: { x, z, level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(x - f.x, z - f.z), held: [], dt: 0, frames: 0 }); }, [who, way]);
      await stand([0, 1]);
      await page.waitForFunction((id) => { window.__world.wake(); const q = window.__near().find((p) => p.id === id); return q.body === 'whole' && q.sides.every((side, i) => side >= Math.min(2048, q.sheets[i].full ?? 2048)); }, who, { polling: 100, timeout: 90000 }).catch(async () => { throw new Error('never whole with all of their pictures: ' + JSON.stringify(await page.evaluate((id) => window.__near().find((q) => q.id === id), who))); });
      const about = await page.evaluate(begin, who);
      if (about.error) throw new Error(about.error);
      await stand([about.ahead[0], about.ahead[2]]);
      const got = await page.evaluate((shots) => window.__close(shots), !!SHOTS);
      if (got.error) throw new Error(got.error);
      if (SHOTS) { mkdirSync(SHOTS, { recursive: true }); for (const [name, data] of got.pictures) writeFileSync(SHOTS + '/' + who + '-' + name + '.png', Buffer.from(data, 'base64')); }
      const off = gaps(got.whole, got.light, got.stray);
      const other = TONE_ELSEWHERE[who];
      if (other && markOf(who) === other.mended) {
        const parts = Object.keys(off).filter((part) => /^(hair|chin|mouth)/.test(part));
        for (const part of parts) for (const k of ['mean', 'dark', 'pale']) delete off[part][k];
        console.log('     ' + who + ': NOT JUDGED HERE, the tone of ' + parts.join(', ') + ': ' + other.why);
      }
      for (const [name, [, by]] of Object.entries(got.spots)) off['view ' + name] = { layer: by.most };
      numbers[who] = { whole: got.whole, light: got.light, off, spots: got.spots };
      if (!off.eyes || !off.mouth) throw new Error('no face was seen');
      seen += 1;
      const known = LET_IN[who];
      const same = known && createHash('sha256').update(fileOf(who)).digest('hex').startsWith(known.file);
      const wrong = wrongIn(off).filter((w) => !(same && w.startsWith(known.part + ' ' + known.of + ' ') && off[known.part][known.of] <= known.most));
      if (same) console.log('     ' + who + ': LET IN BY NAME, ' + known.part + ' ' + known.of + ' ' + off[known.part][known.of].toFixed(2) + ' of ' + known.most + ': ' + known.why);
      if (known && !same) wrong.push('let in by name for another file: take the name out of check-close-limits.mjs');
      if (wrong.length) bad += 1;
      console.log((wrong.length ? 'FAIL ' : 'ok   ') + who + ': ' + (wrong.length ? wrong.join(', ') : Object.keys(off).length + ' parts alike') + '; nearest to a limit: ' + Object.entries(off).flatMap(([part, by]) => Object.entries(by).map(([k, v]) => [(k === 'much' ? v - 1 : v) / ((limitOf(part)[k] ?? Infinity) - (k === 'much' ? 1 : 0)), part + ' ' + k + ' ' + v.toFixed(2)])).sort((p, q) => q[0] - p[0]).slice(0, 4).map(([share, what]) => what + ' (' + Math.round(100 * share) + ' %)').join(', '));
    } catch (e) { blind += 1; console.log('BLIND ' + who + ': ' + e.message.slice(0, 700)); }
    await page.evaluate((id) => { delete window.__near.sides[id]; window.__near.force[id] = 'nobody'; }, who);
  }
} finally { await browser.close(); if (SAY) writeFileSync(SAY, JSON.stringify(numbers)); }
console.log((bad ? 'FAILED' : blind || !seen ? 'NOT SEEN' : 'PASSED') + ' check-close: ' + seen + ' of ' + people.length + ' looked at, ' + bad + ' differ, ' + blind + ' could not be looked at');
process.exit(bad ? 1 : blind || !seen ? 2 : 0);
