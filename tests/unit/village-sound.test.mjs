import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { FOUNTAIN, GROUND } from '../../src/world/village/plan.js';
import { INTERIORS } from '../../src/world/village/interiors/plan.js';
import { HEARD, LAP, SOUNDS, dulled, heard, makeBlows, makeSound, spotsOf, through, tone } from '../../src/world/village/sound.js';

const DIR = new URL('../../public/world/village/sound/', import.meta.url);
const near = (a, b, by, what) => assert.ok(Math.abs(a - b) <= by, what + ': ' + a + ', not ' + b);
// How long an .m4a says it lasts: its 'mvhd' box, version 0.
function lasts(buf) {
  const at = buf.indexOf('mvhd') + 4;
  return buf.readUInt32BE(at + 16) / buf.readUInt32BE(at + 12);
}

test('every sound has its file, as long as the site takes it for, nothing else lies there, and a register is 900 kB or less', () => {
  assert.deepEqual(readdirSync(DIR).filter((f) => !f.startsWith('.')).sort(), Object.keys(SOUNDS).map((n) => n + '.m4a').sort());
  for (const [name, { loop, long, parts, stretch }] of Object.entries(SOUNDS)) {
    near(lasts(readFileSync(new URL(name + '.m4a', DIR))), loop ? loop + 2 * LAP : long, 0.08, name);
    for (const [a, b] of parts ?? []) assert.ok(a >= 0 && a < b && b <= long, name + ' has a part past its end');
    if (stretch) assert.ok(stretch[0] < stretch[1] && stretch[1] <= long, name);
  }
  for (const mode of ['day', 'night']) {
    const size = Object.keys(SOUNDS).filter((n) => SOUNDS[n].modes.includes(mode)).reduce((sum, n) => sum + statSync(new URL(n + '.m4a', DIR)).size, 0);
    assert.ok(size > 0 && size <= 900_000, mode + ' is ' + size);
  }
});

test('each is steady or comes now and then, and has a place in the register it is heard in', () => {
  assert.deepEqual(Object.keys(HEARD).sort(), Object.keys(SOUNDS).sort());
  const LIVE = ['pigeons', 'hatchling', 'donkey', 'wings', 'door'];               // where these are is asked of the town
  for (const mode of ['day', 'night']) for (const [name, spots] of Object.entries(spotsOf(mode))) {
    const h = HEARD[name];
    assert.ok(SOUNDS[name].modes.includes(mode));
    if (h.most) assert.ok(SOUNDS[name].loop, name + ' is steady and has no loop');
    if (h.every) assert.ok(h.every[0] < h.every[1], name + ' keeps time');
    assert.ok(h.near < h.reach && h.level > 0 && h.level <= 1, name);
    if (LIVE.includes(name)) continue;
    assert.ok(spots.length, mode + ': ' + name + ' is nowhere');
    for (const { at } of spots) assert.ok(at.length === 3 && at.every(Number.isFinite), name);
  }
  assert.deepEqual(spotsOf('day').fountain[0].at, [FOUNTAIN.at[0], GROUND + 1.2, FOUNTAIN.at[1]]);
});

test('a sound grows as one walks to it, is gone at its reach, and moves over as one turns', () => {
  const at = spotsOf('day').fountain[0].at;
  const from = (d, yaw) => heard(at, HEARD.fountain, { x: at[0], y: at[1], z: at[2] + d, yaw });      // south of it; yaw 0 looks north
  const levels = [47.9, 40, 30, 20, 10, 5].map((d) => from(d, 0).level);
  for (let i = 1; i < levels.length; i += 1) assert.ok(levels[i] > levels[i - 1], levels.join(' '));
  assert.equal(from(HEARD.fountain.reach, 0).level, 0);
  near(from(20, 0).pan, 0, 1e-9, 'ahead');
  assert.ok(from(20, Math.PI / 2).pan > 0.8, 'the visitor looks west: it is on their right');
  assert.ok(from(20, -Math.PI / 2).pan < -0.8, 'and east: on their left');
  assert.ok(Math.abs(from(0.5, Math.PI / 2).pan) < 0.1, 'beside it, it is on neither side');
});

test('a wall between dulls and lowers it, a shut door more than an open one', () => {
  assert.equal(dulled(null, null, 0), 0);
  assert.equal(dulled('tavern', 'tavern', 0), 0);
  const [shut, open, room] = [dulled('bakery', null, 0), dulled('bakery', null, 1), dulled('rotunda', null, 0)];
  assert.ok(shut > open && open > 0 && room > 0);
  assert.ok(dulled(null, 'tavern', 1) > 0);
  assert.ok(tone(shut) < tone(open) && tone(open) < tone(0) && through(shut) < through(open) && through(0) === 1);
});

test('the smith, the one thing that rings, is low, seldom and near', () => {
  assert.ok(HEARD.smith.level <= 0.2 && HEARD.smith.reach <= 20 && HEARD.smith.every[0] >= 20);
});

test('each blow the smith is seen to strike is told, at 60 frames a second and at 15', () => {
  const smooth = (x) => x * x * (3 - 2 * x);
  const arm = (t) => { const beat = (t / 1.9) % 1; return 1 - (beat < 0.5 ? smooth(beat / 0.5) : beat < 0.62 ? 1 : beat < 0.7 ? 1 - ((beat - 0.62) / 0.08) ** 2 : 0); };      // figures.js, 'strike'
  for (const rate of [60, 30, 15]) {
    const blows = makeBlows();
    const hits = [];
    for (let i = 0; i < 19 * rate; i += 1) { const t = i / rate; if (blows([arm(t) * 2, 0.02 * Math.sin(t * 1.5), 1], 1 / rate)) hits.push(t); }
    assert.equal(hits.length, 10, rate + ': ' + hits);
    for (const t of hits) assert.ok(((t / 1.9) % 1) >= 0.69 && ((t / 1.9) % 1) < 0.7 + 2.1 / rate / 1.9, rate + ': ' + t);
  }
});

// ---- the whole of it, on a browser made of nothing ----

function stage({ missing = [], refuse = false, random } = {}) {
  const [attrs, on, asked, made] = [new Map(), {}, [], []];
  const param = (value) => ({ value, setTargetAtTime(v) { this.value = v; }, setValueAtTime(v) { this.value = v; }, linearRampToValueAtTime(v) { this.value = v; }, cancelScheduledValues() {} });
  const node = (more) => ({ connect: (to) => to, disconnect() {}, ...more });
  class AudioContext {
    constructor() { if (refuse) throw new Error('no'); this.t = performance.now(); this.state = 'running'; this.destination = node({}); made.push(this); }
    get currentTime() { return (performance.now() - this.t) / 1000; }
    createGain() { return node({ gain: param(1) }); }
    createBiquadFilter() { return node({ frequency: param(350) }); }
    createStereoPanner() { return node({ pan: param(0) }); }
    createDynamicsCompressor() { return node({ threshold: param(0), knee: param(0), ratio: param(0) }); }
    createBufferSource() { return node({ playbackRate: param(1), start() {}, stop() {} }); }
    async decodeAudioData(data) { return { duration: data.long }; }
    async resume() { this.state = 'running'; }
    async suspend() { this.state = 'suspended'; }
  }
  const kept = Object.fromEntries(['document', 'window', 'fetch', 'AudioContext'].map((k) => [k, Object.getOwnPropertyDescriptor(globalThis, k)]));
  const listen = { addEventListener: (type, fn) => { (on[type] ??= new Set()).add(fn); }, removeEventListener: (type, fn) => on[type]?.delete(fn) };
  const put = (k, value) => Object.defineProperty(globalThis, k, { value, configurable: true, writable: true });
  put('document', { ...listen, visibilityState: 'visible', documentElement: { getAttribute: (k) => attrs.get(k) ?? null } });
  put('window', listen);
  put('AudioContext', AudioContext);
  put('fetch', async (url) => { const name = url.split('/').pop().replace('.m4a', ''); asked.push(name); return { ok: !missing.includes(name), status: 404, arrayBuffer: async () => ({ long: SOUNDS[name].long ?? SOUNDS[name].loop + 2 * LAP }) }; });
  const scene = {};                                                    // what is found in it, by name
  const engine = { mode: 'day', sleeps: false, inspect() { return { mode: this.mode, scene: { getObjectByName: (name) => scene[name] ?? null } }; }, asleep() { return this.sleeps; } };
  const here = { figures: [], indoors: { here: () => null, probe: () => Object.fromEntries(INTERIORS.map((r) => [r.id, { open: 0 }])) } };
  const send = (type) => { for (const fn of on[type] ?? []) fn({}); };
  return {
    engine, scene, here, asked, made, send, sound: makeSound(engine, { random }),
    press(now) { if (now) attrs.set('data-walk-sound', 'on'); else attrs.delete('data-walk-sound'); send('walk:sound'); },
    hide(now) { document.visibilityState = now ? 'hidden' : 'visible'; send('visibilitychange'); },
    restore() { for (const [k, d] of Object.entries(kept)) if (d) Object.defineProperty(globalThis, k, d); else delete globalThis[k]; },
  };
}
const wait = (ms) => new Promise((go) => setTimeout(go, ms));
const AT = { x: 4, y: 1.2, z: 60, yaw: 0, out: true };
const ofMode = (mode) => Object.keys(SOUNDS).filter((n) => SOUNDS[n].modes.includes(mode)).sort();

test('nothing is fetched or made before the press; then the register\'s own files, a crossfade into the other\'s, and silence when it should be', async (t) => {
  const s = stage();
  t.after(() => { s.sound.stop(); s.restore(); });
  s.sound.start();
  s.sound.update(AT, s.here);
  await wait(260);
  assert.deepEqual([s.asked.length, s.made.length], [0, 0]);
  s.press(true);
  s.sound.update(AT, s.here);
  await wait(260);
  s.sound.update(AT, s.here);
  assert.equal(s.made.length, 1);
  assert.deepEqual([...s.asked].sort(), ofMode('day'));
  const steady = () => s.sound.probe().voices.filter((v) => SOUNDS[v.name].loop && !v.over);
  assert.ok(steady().some((v) => v.name === 'fountain'), JSON.stringify(s.sound.probe()));
  assert.ok(steady().filter((v) => v.name === 'market').length <= HEARD.market.most);
  for (const at of ['engine', 'tab', 'walk', 'press']) {              // each way for it to go quiet, and back
    const turn = { engine: (q) => { s.engine.sleeps = q; }, tab: s.hide, walk: (q) => (q ? s.sound.stop() : s.sound.start()), press: (q) => s.press(!q) }[at];
    turn(true);
    await wait(850);
    assert.deepEqual([s.sound.probe().up, s.sound.probe().context, s.sound.probe().master], [false, 'suspended', 0], at);
    turn(false);
    await wait(260);
    assert.deepEqual([s.sound.probe().up, s.sound.probe().context], [true, 'running'], at);
  }
  assert.equal(s.made.length, 1, 'one context for all of it');
  const before = s.asked.length;
  s.engine.mode = 'night';
  s.sound.update(AT, s.here);
  await wait(260);
  s.sound.update(AT, s.here);
  assert.deepEqual(s.asked.slice(before).sort(), ofMode('night').filter((n) => !SOUNDS[n].modes.includes('day')));
  assert.ok(steady().length && steady().every((v) => v.mode === 'night'));
});

const heardNow = (s, name) => s.sound.probe().voices.filter((v) => v.name === name && !v.over).length;
// The frames of a town, so many ms apart, for so long: each(seconds since the first) before every one of them.
const frames = (s, ms, secs, each) => new Promise((done) => {
  const t0 = performance.now();
  const timer = setInterval(() => { const t = (performance.now() - t0) / 1000; each(t); s.sound.update(AT, s.here); if (t > secs) { clearInterval(timer); done(); } }, ms);
});

test('a dragon that breathes slowly is heard as it breathes out and not before; one that holds still, now and then', async (t) => {
  const s = stage();
  t.after(() => { s.sound.stop(); s.restore(); });
  s.engine.mode = 'night';
  const breath = { value: 0 };
  s.scene.dragon = { material: { uniforms: { dgBreath: breath, dgNose: { value: [{ x: 3, y: 30, z: 32 }] } } } };
  s.press(true);
  s.sound.start();
  let early = 0;
  await frames(s, 200, 6, (q) => { breath.value = Math.min(1, q / 6); early = Math.max(early, heardNow(s, 'dragon')); });
  assert.equal(early, 0, 'it was heard while it breathed in');
  breath.value = 1;
  s.sound.update(AT, s.here);
  breath.value = 0.96;
  s.sound.update(AT, s.here);
  assert.equal(heardNow(s, 'dragon'), 1, 'and not as it breathed out');
  s.engine.mode = 'day';                                              // and the same again, with its chest still
  await frames(s, 100, 0.3, () => {});
  s.engine.mode = 'night';
  let still = 0;
  await frames(s, 200, 6, (q) => { if (q > 3) still = Math.max(still, heardNow(s, 'dragon')); });
  assert.equal(still, 1);
});

test('the smith at work is not heard between his blows, however many go unseen; one whose arm is still, now and then', async (t) => {
  const s = stage({ random: () => 0 });                                // the first is due at once, near enough
  t.after(() => { s.sound.stop(); s.restore(); });
  const smith = { id: 'smith', turns: new Float32Array(16), actor: { pose: 'strike', day: { figure: 'caster' }, night: { figure: 'badger-smith' } }, mesh: { position: { x: AT.x + 2, y: 0, z: AT.z } } };
  s.here.figures.push(smith);
  s.press(true);
  s.sound.start();
  let heard_ = 0;
  await frames(s, 100, 6, (q) => { smith.turns[0] = 0.01 * Math.sin(q); heard_ = Math.max(heard_, heardNow(s, 'smith')); });
  assert.equal(heard_, 0, 'he was heard with no blow');
  await frames(s, 100, 6, () => { heard_ = Math.max(heard_, heardNow(s, 'smith')); });
  assert.equal(heard_, 1);
});

test('a donkey and a hatchling answer a hand, at once and once; the wings are heard only while the drake is aloft, and go with it', async (t) => {
  const s = stage();
  t.after(() => { s.sound.stop(); s.restore(); });
  const beast = (figure, day) => { const f = { times: 0, id: figure, actor: { pose: 'stand', day: { kind: 'roman', figure: day ? figure : 'none' }, night: { kind: 'folk', figure: day ? 'beetle' : figure } }, mesh: { position: { x: AT.x + 2, y: 0, z: AT.z } }, gave: () => f.times }; return f; };
  const [donkey, hatch] = [beast('donkey', true), beast('hatch-stretch', false)];
  s.here.figures.push(donkey, hatch);
  s.press(true);
  s.sound.start();
  for (const [mode, name, f] of [['day', 'donkey', donkey], ['night', 'hatchling', hatch]]) {
    s.engine.mode = mode;
    await frames(s, 60, 0.4, () => {});
    assert.equal(heardNow(s, name), 0, name);
    f.times = 1;
    s.sound.update(AT, s.here);
    s.sound.update(AT, s.here);
    assert.equal(heardNow(s, name), 1, name);
  }
  assert.equal(heardNow(s, 'donkey'), 0, 'the beetle has the donkey\'s voice');
  const drake = { visible: false, matrixWorld: { elements: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, AT.x - 20, 20, AT.z, 1] } };
  s.scene['drake-aloft'] = drake;
  let grounded = 0;
  await frames(s, 100, 5.6, () => { grounded += heardNow(s, 'wings'); });
  assert.equal(grounded, 0);
  drake.visible = true;
  await frames(s, 100, 3, () => {});
  const wings = () => s.sound.probe().voices.find((v) => v.name === 'wings');
  assert.ok(wings()?.pan < -0.4, 'it is not on the left');
  drake.matrixWorld.elements[12] = AT.x + 20;
  await frames(s, 100, 0.2, () => {});
  assert.ok(wings()?.pan > 0.4, 'it did not go over to the right');
  drake.visible = false;
  await frames(s, 100, 0.2, () => {});
  assert.equal(heardNow(s, 'wings'), 0, 'they beat on after it came down');
});

test('a file that is missing is one sound less, and a browser that refuses is a silent town', async (t) => {
  const s = stage({ missing: ['fountain'] });
  t.after(s.restore);
  s.press(true);
  s.sound.start();
  s.sound.update(AT, s.here);
  await wait(260);
  s.sound.update(AT, s.here);
  const names = s.sound.probe().voices.map((v) => v.name);
  assert.ok(names.includes('market') && !names.includes('fountain'), names.join(' '));
  s.sound.stop();
  s.restore();
  const no = stage({ refuse: true });
  no.press(true);
  no.sound.start();
  no.sound.update(AT, no.here);
  await wait(260);
  assert.deepEqual([no.asked.length, no.sound.probe().voices.length], [0, 0]);
  no.sound.stop();
  no.restore();
});
