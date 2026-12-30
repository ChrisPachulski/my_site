// What the town sounds like (walk mode's alone), once a visitor asks for it by the HUD's button (WalkHud.jsx), and never before: until then nothing here
// fetches a file or makes an AudioContext. Off again, or with walk mode over, the tab hidden or the page asleep, it fades and the context is suspended.
//
//   makeSound(engine)      index.js makes one, for as long as the town is there
//   sound.start(), stop()  walk mode is on, is off
//   sound.update(v, here)  each frame: the visitor ({ x, y, z, yaw, out }) and the village of the register on screen
//   sound.probe()          for the checks
//
// The seam with the HUD: data-walk-sound="on" on <html> while it is asked for, and a 'walk:sound' event on window as that changes, sent from inside
// the press, since a browser starts sound only from one.
//
// Nothing struck that rings on is heard anywhere in the town, but for the smith's hammer, low and seldom: the owner's rule.
//
// SOUNDS is what is in public/world/village/sound/, which scripts/build-village-sounds.mjs makes by the lengths given here. Every file comes out equally loud
// there; how loud each is in the town is said in HEARD. spotsOf() has where they are, out of the plans; what moves is asked of the live thing each time
// (the dragon's nostrils, the smith's arm, the pigeons, the wyrmling, the donkey, the drake aloft, the doors); one that is not there is not heard, and a beast that is stroked answers. A sound gets quieter by its distance and is gone at its reach, and lies to the side the
// visitor has it on. One of them missing, or a browser that will not play, is silence and nothing else.
import { FOUNTAIN, GROUND, PROPS, THINGS } from './plan.js';
import { DISTRICTS } from './districts/index.js';
import { INTERIORS } from './interiors/plan.js';

const BOTH = ['day', 'night'];
export const LAP = 0.2;                                                // a loop's file begins this long before the loop does, and ends as long after it: so its seam is whole wherever a decoder starts it
// loop: how long it goes before it comes round. long: a file played once. parts: from where to where in the file, one of them at a time. stretch: how much of it is
// heard at once, from anywhere in it.
export const SOUNDS = {
  fountain: { modes: BOTH, loop: 11 },
  market: { modes: ['day'], loop: 13 },
  pines: { modes: ['day'], loop: 10 },
  cicadas: { modes: ['day'], loop: 11 },
  oven: { modes: ['day'], loop: 11 },
  pigeons: { modes: ['day'], long: 9.8, stretch: [3, 5.5] },
  awning: { modes: ['day'], long: 11, stretch: [2.5, 5] },
  smith: { modes: ['day'], long: 6.6, parts: Array.from({ length: 6 }, (_, k) => [1.1 * k, 1.1 * k + 1.05]) },
  donkey: { modes: ['day'], long: 3.9 },
  door: { modes: BOTH, long: 3.4 },
  crickets: { modes: ['night'], loop: 12 },
  tavern: { modes: ['night'], loop: 12 },
  torch: { modes: ['night'], loop: 10 },
  dragon: { modes: ['night'], long: 12, parts: [[0, 3.4], [3.6, 7.2], [7.4, 11.9]] },
  wings: { modes: ['night'], long: 6.9 },
  hatchling: { modes: ['night'], long: 3.9 },
  owl: { modes: ['night'], long: 5.9 },
};
// level: how loud within near metres of it; reach: where it is gone. most: of a sound with many places, how many are heard at once, the nearest. every: seconds from
// one to the next, from and to, for those that come now and then.
export const HEARD = {
  fountain: { level: 0.75, near: 4, reach: 48, most: 1 },
  market: { level: 0.5, near: 5, reach: 42, most: 3 },
  pines: { level: 0.4, near: 5, reach: 38, most: 2 },
  cicadas: { level: 0.16, near: 7, reach: 42, most: 2 },
  oven: { level: 0.5, near: 2.5, reach: 20, most: 2 },
  crickets: { level: 0.2, near: 5, reach: 34, most: 2 },
  tavern: { level: 0.7, near: 4, reach: 30, most: 1 },
  torch: { level: 0.5, near: 2, reach: 16, most: 2 },
  donkey: { level: 0.45, near: 4, reach: 40, every: [35, 90] },
  pigeons: { level: 0.5, near: 4, reach: 34, every: [9, 24] },
  awning: { level: 0.4, near: 3, reach: 24, every: [7, 18] },
  smith: { level: 0.2, near: 3, reach: 18, every: [25, 60] },              // low, seldom, and by the smithy alone: it rings. Then at a blow he is seen to strike
  door: { level: 0.6, near: 3.5, reach: 30 },
  dragon: { level: 0.7, near: 16, reach: 95, every: [6.6, 8.6] },          // where it is not seen to breathe; else it is heard as it breathes out
  wings: { level: 0.6, near: 16, reach: 110, every: [7.5, 11] },           // for as long as the drake is aloft
  hatchling: { level: 0.4, near: 3, reach: 26, every: [18, 46] },
  owl: { level: 0.5, near: 14, reach: 85, every: [26, 70] },
};
const FILE = (name) => (import.meta.env?.BASE_URL ?? '/') + 'world/village/sound/' + name + '.m4a';
const MASTER = 0.9;
const OVER = 2.5;                                                      // seconds one register's sounds take to give way to the other's
const BACK = 1.2;                                                      // and all of it to come up, after a silence
const AWAY = 0.35;                                                     // and to go
const TICK = 200;                                                      // ms between looks at what is due, whatever the frames do
const ALOFT = 'drake-aloft';                                           // where the young dragon is that goes round over the town now and then (dragon.js), by its name in the scene: visible while it flies

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const smooth = (x) => { const t = clamp(x, 0, 1); return t * t * (3 - 2 * t); };
const between = ([a, b], r) => a + (b - a) * r();

// Where a register's sounds are: { fountain: [{ at: [x, y, z], room }], ... }. room: the inside a sound is in (interiors/plan.js).
export function spotsOf(mode) {
  const solids = [...PROPS, ...DISTRICTS.flatMap((d) => d.solids)].filter((s) => s.at && (s.only ?? mode) === mode);
  const all = (ids, up) => solids.filter((s) => ids.includes(s.id)).map((s) => ({ at: [s.at[0], GROUND + up, s.at[1]] }));
  const tavern = INTERIORS.find((r) => r.id === 'tavern');
  const roof = THINGS.find((t) => t.id === 'sky').night;
  const every = {
    fountain: [{ at: [FOUNTAIN.at[0], GROUND + 1.2, FOUNTAIN.at[1]] }],
    market: all(['stall'], 1.4), pines: all(['pine'], 7), cicadas: all(['olive', 'old-olive', 'pine', 'cypress'], 4), oven: all(['oven', 'forge'], 1),
    pigeons: all(['dovecote'], 6), awning: all(['awning-pole'], 2.6), smith: all(['anvil'], 1),    crickets: all(['bush', 'bed', 'laurel', 'olive', 'old-olive'], 0.2), torch: all(['brazier', 'fire-basket', 'forge', 'oven'], 1.2),
    owl: all(['cypress', 'pine'], 8),
    tavern: [{ at: [(tavern.room.x[0] + tavern.room.x[1]) / 2, GROUND + 1.2, tavern.door.mid], room: 'tavern' }],
    dragon: [{ at: [roof.at[0], roof.y[1] - 3, roof.at[1]] }],
  };
  return Object.fromEntries(Object.keys(SOUNDS).filter((name) => SOUNDS[name].modes.includes(mode)).map((name) => [name, every[name] ?? []]));
}

// How a spot is heard from where the visitor is: how loud, 0 to 1, and how far to the left (-1) or the right of them. What is right by them is on neither side.
export function heard([x, y, z], { near, reach }, v) {
  const [dx, dy, dz] = [x - v.x, y - v.y, z - v.z];
  const far = Math.hypot(dx, dy, dz);
  const side = (dx * Math.cos(v.yaw) - dz * Math.sin(v.yaw)) / Math.max(far, 0.01);
  const ahead = (-dx * Math.sin(v.yaw) - dz * Math.cos(v.yaw)) / Math.max(far, 0.01);
  return { far, level: (near / Math.max(near, far)) * smooth((reach - far) / (reach * 0.4)) * (0.92 + 0.08 * ahead), pan: 0.85 * side * smooth(far / near) };
}

// How much of a wall is between: 0 none, 1 all of it. inside: the id of the room the visitor is in, 'rotunda', or null out of doors; room: the one the sound is in; open: how far the
// door between stands open.
export function dulled(inside, room, open) {
  if ((inside ?? null) === (room ?? null)) return 0;
  if (inside === 'rotunda') return 0.7;                                // its door is always open
  return 0.9 - 0.45 * open;
}
export const tone = (dull) => 18000 * (420 / 18000) ** dull;           // Hz over which it is cut
export const through = (dull) => 1 - 0.7 * dull;

// When an arm that is watched comes down: its bones move faster and faster and stop at once. now: every number of its bones.
export function makeBlows() {
  let was = null;
  let fast = 0;
  let top = 0;
  return (now, dt) => {
    if (!was || was.length !== now.length) { was = Float32Array.from(now); return false; }
    if (!(dt > 0)) return false;
    let moved = 0;
    for (let i = 0; i < now.length; i += 1) { moved += Math.abs(now[i] - was[i]); was[i] = now[i]; }
    const speed = moved / dt;
    top = Math.max(speed, top * Math.exp(-dt / 6));
    const hit = fast > 0.5 * top && speed < 0.3 * fast && top > 0.5;
    fast = speed;
    return hit;
  };
}

export function makeSound(engine, { random = Math.random } = {}) {
  const Context = globalThis.AudioContext ?? globalThis.webkitAudioContext;
  const html = document.documentElement;
  const wanted = () => html.getAttribute('data-walk-sound') === 'on';
  let walking = false;
  let ctx = null;
  let master = null;
  let refused = !Context;
  let up = false;                                                      // whether it is to be heard now
  let timer = 0;
  let sleep = 0;
  let mode = null;
  let spots = {};
  let v = null;
  let here = null;
  let seen = 0;
  let mixed = 0;
  const files = new Map();                                            // name -> its buffer, null while it is on its way or if it did not come
  const voices = new Set();
  const due = {};
  const last = {};                                                    // the part each played last
  let was = {};                                                       // what was seen of the live things: the dragon's breath, the doors
  let blows = makeBlows();
  const stroked = new WeakMap();                                      // a beast -> how often it had been stroked when last looked at
  let worked = -99;                                                   // when the smith's arm was last seen to move
  let stirred = -99;                                                  // when the dragon's chest was last seen to move

  // ---- the context, made at the first press and not before ----

  const quiet = () => !walking || !wanted() || document.visibilityState !== 'visible' || engine.asleep();
  function open() {
    if (ctx || refused) return;
    if (navigator.userActivation && !navigator.userActivation.hasBeenActive) return;      // nobody has touched the page yet: touched() comes back here
    try {
      ctx = new Context();
      master = ctx.createGain();
      master.gain.value = 0;
      const guard = ctx.createDynamicsCompressor();                    // many at once, close by: held under full scale
      guard.threshold.value = -9;
      guard.knee.value = 6;
      guard.ratio.value = 8;
      master.connect(guard).connect(ctx.destination);
    } catch (e) {
      console.info('world: the town stays silent', e);
      refused = true;
      ctx = null;
    }
  }
  const resume = () => { if (ctx.state !== 'running') Promise.resolve(ctx.resume()).catch(() => {}); };
  // To as it should be: up, or away and then the context stopped.
  function settle() {
    const now = !quiet();
    if (now) open();
    if (!ctx || now === up) return;
    up = now;
    clearTimeout(sleep);
    if (up) resume();
    const g = master.gain;
    g.cancelScheduledValues(ctx.currentTime);
    g.setTargetAtTime(up ? MASTER : 0, ctx.currentTime, (up ? BACK : AWAY) / 3);
    if (!up) sleep = setTimeout(() => { if (!up) Promise.resolve(ctx.suspend()).catch(() => {}); }, AWAY * 1000 + 150);
  }
  function touched() {                                                 // a browser that would not start by itself does at a key or a press
    settle();
    if (ctx && up) resume();
  }

  // ---- its files ----

  function fetchAll(names) {
    for (const name of [...files.keys()]) if (!names.includes(name)) files.delete(name);
    for (const name of names) {
      if (files.has(name)) continue;
      files.set(name, null);
      fetch(FILE(name)).then((res) => { if (!res.ok) throw new Error(name + ' ' + res.status); return res.arrayBuffer(); })
        .then((data) => ctx.decodeAudioData(data)).then((buffer) => { if (files.has(name)) files.set(name, buffer); })
        .catch((e) => console.info('world: the town goes without a sound', e));
    }
  }

  // ---- what is heard ----

  // at(): where it is now. key: which of a sound's places it is, for a steady one.
  function play(name, at, { key = null, room = null, part = null, rate = 1, fade = 0.02 } = {}) {
    const buffer = files.get(name);
    if (!buffer) return null;
    const { loop } = SOUNDS[name];
    const src = ctx.createBufferSource();
    const cut = ctx.createBiquadFilter();
    const gain = ctx.createGain();
    const pan = ctx.createStereoPanner();
    const env = ctx.createGain();
    src.buffer = buffer;
    src.playbackRate.value = rate;
    cut.type = 'lowpass';
    src.connect(cut).connect(gain).connect(pan).connect(env).connect(master);
    const t = ctx.currentTime;
    const voice = { name, key, at, room, mode, src, cut, gain, pan, env, over: false };
    env.gain.setValueAtTime(0, t);
    env.gain.linearRampToValueAtTime(1, t + fade);
    const [from, to] = part ?? [0, buffer.duration];
    const long = loop ? null : (to - from) / rate;
    if (loop) {
      src.loop = true;
      src.loopStart = LAP / 2;
      src.loopEnd = LAP / 2 + loop;
      src.start(t, LAP / 2 + random() * loop);
    } else src.start(t, from);
    if (long) {
      const out = Math.min(long / 3, Math.max(fade, 0.08));
      env.gain.setValueAtTime(1, t + long - out);
      env.gain.linearRampToValueAtTime(0, t + long);
      src.stop(t + long + 0.05);
    }
    src.onended = () => { voices.delete(voice); env.disconnect(); };
    voices.add(voice);
    set(voice, 0);
    return voice;
  }
  function release(voice, secs) {
    if (voice.over) return;
    voice.over = true;
    const g = voice.env.gain;
    const t = ctx.currentTime;
    if (g.cancelAndHoldAtTime) g.cancelAndHoldAtTime(t);
    else { const now = g.value; g.cancelScheduledValues(t); g.setValueAtTime(now, t); }
    g.linearRampToValueAtTime(0, t + secs);
    voice.src.stop(t + secs + 0.05);
  }
  const inside = () => (v.out ? here.indoors.here(v.x, v.z)?.id ?? null : 'rotunda');
  const doorOf = (id) => (id ? was.doors?.[id] ?? 0 : 0);
  function set(voice, ease = 0.07) {
    const h = HEARD[voice.name];
    const { level, pan } = heard(voice.at(), h, v);
    const dull = voice.name === 'door' && inside() !== 'rotunda' ? 0 : dulled(inside(), voice.room, Math.max(doorOf(voice.room), doorOf(inside())));
    const t = ctx.currentTime;
    for (const [param, value] of [[voice.gain.gain, h.level * level * through(dull)], [voice.pan.pan, pan], [voice.cut.frequency, tone(dull)]]) {
      if (ease) param.setTargetAtTime(value, t, ease);
      else param.setValueAtTime(value, t);                            // a new one starts there, and does not slide to it
    }
  }
  const playing = (name) => [...voices].some((k) => k.name === name && !k.over);
  const inReach = (name, at) => heard(at, HEARD[name], v).far < HEARD[name].reach;

  // The steady ones: at each sound's nearest places, as many as it has at most. One that is walked away from goes, and the next comes, both softly.
  function steady(name) {
    const { most, reach } = HEARD[name];
    const near = spots[name].map((s, key) => [heard(s.at, HEARD[name], v).far, key]).filter(([far]) => far < reach).sort((a, b) => a[0] - b[0]);
    const want = near.slice(0, most).map(([, key]) => key);
    const mine = [...voices].filter((k) => k.name === name && !k.over);
    const keep = new Set(near.slice(0, most + 1).map(([, key]) => key));      // one more than it has, so that two as far off do not take turns
    for (const k of mine) if (!keep.has(k.key)) release(k, 1.2);
    let room = most - mine.filter((k) => keep.has(k.key)).length;
    for (const key of want) if (room > 0 && !mine.some((k) => k.key === key)) {
      const { at, room: its } = spots[name][key];                       // kept by the voice: it fades on when the register's spots are gone
      if (play(name, () => at, { key, room: its, fade: OVER, rate: most > 1 ? 0.95 + 0.1 * random() : 1 })) room -= 1;      // each at a pace of its own: two never come round together
    }
  }
  const xyz = ({ x, y, z }, more = 0) => [x, y + more, z];
  // Where the ones that come now and then are at this moment.
  function places(name) {
    if (name === 'pigeons') return [...here.figures.filter((f) => f.actor.pose === 'flock' && f.geometry).map((f) => { const c = f.geometry.boundingSphere.center; const p = f.mesh.position; return [p.x + c.x, p.y + c.y, p.z + c.z]; }), ...spots.pigeons.map((s) => s.at)];
    if (name === 'hatchling') return here.figures.filter((f) => f.actor.night.kind === 'wyrmling' || /^hatch/.test(f.actor.night.figure)).map((f) => xyz(f.mesh.position, 0.3));
    if (name === 'smith') { const f = here.figures.find((q) => q.id === 'smith'); return f ? [xyz(f.mesh.position, 1)] : spots.smith.map((s) => s.at); }
    if (name === 'donkey') return here.figures.filter((f) => f.actor.day.figure === 'donkey').map((f) => xyz(f.mesh.position, 1.2));
    if (name === 'wings') return aloft() ? [aloft()] : [];
    if (name === 'dragon') { const nose = live('dragon')?.material?.uniforms.dgNose?.value; return nose ? [xyz(nose[0])] : spots.dragon.map((s) => s.at); }
    return spots[name].map((s) => s.at);
  }
  const aloft = () => { const o = live(ALOFT); return o?.visible ? o.matrixWorld.elements.slice(12, 15) : null; };
  const live = (name) => engine.inspect().scene?.getObjectByName(name) ?? null;
  // One of them, if any of its places is in reach. from: the places to choose from. -> whether it was
  function once(name, from_ = places(name)) {
    if (!files.get(name) || playing(name)) return false;
    const s = SOUNDS[name];
    const rate = 0.97 + 0.06 * random();
    const near = from_.filter((p) => inReach(name, p));
    if (!near.length) return false;
    let at = near[Math.floor(random() * near.length)];
    if (name === 'wings') return !!play(name, () => { at = aloft() ?? at; return at; }, { rate, fade: 0.6 });      // it goes with the drake
    let part = null;
    if (s.parts) {
      const k = (last[name] === undefined ? Math.floor(random() * s.parts.length) : (last[name] + 1 + Math.floor(random() * (s.parts.length - 1))) % s.parts.length);
      last[name] = k;
      part = s.parts[k];
    } else if (s.stretch) {
      const long = between(s.stretch, random);
      const from = random() * (s.long - long);
      part = [from, from + long];
    }
    return !!play(name, () => at, { part, rate, fade: s.stretch ? 0.5 : 0.012 });
  }
  function nowAndThen() {
    const t = ctx.currentTime;
    for (const name of Object.keys(spots)) {
      const { every } = HEARD[name];
      if (!every) continue;
      due[name] ??= t + between([0.15, 0.7], random) * every[0];
      if (name === 'smith' && t - worked < 4) continue;                // he is at work: his next blow is it, though slow frames let some go by (watch())
      if (name === 'dragon' && t - stirred < 4) continue;              // it breathes, however slowly the frames come: heard as it does (watch())
      if (t < due[name] || !files.get(name)) continue;
      due[name] = once(name) ? t + between(every, random) : t + 1.5;    // nobody near it: asked again soon
    }
  }
  // What the town is seen to do: a blow, a breath out, a beast that answers a hand; and the doors, with how far each stands open.
  function watch(dt) {
    const t = ctx.currentTime;
    for (const f of here.figures) {
      const times = f.gave?.() ?? 0;                                  // figures.js: how often it has been stroked
      const name = f.actor[mode].figure === 'donkey' ? 'donkey' : mode === 'night' && /^hatch/.test(f.actor.night.figure) ? 'hatchling' : null;
      if (name && times > (stroked.get(f) ?? 0)) once(name, [xyz(f.mesh.position, name === 'donkey' ? 1.2 : 0.3)]);
      if (times) stroked.set(f, times);
    }
    if (mode === 'day') {
      const turns = here.figures.find((f) => f.id === 'smith')?.turns;
      const pose = turns?.reduce((sum, n) => sum + n, 0);
      if (was.pose !== undefined && pose !== was.pose) worked = t;
      was.pose = pose;
      if (turns && blows(turns, dt) && t >= due.smith && once('smith')) due.smith = t + between(HEARD.smith.every, random);
    } else {
      const u = live('dragon')?.material?.uniforms;
      const breath = u?.dgBreath?.value ?? 0;
      if (was.breath !== undefined && breath !== was.breath) stirred = t;
      if (was.breath > 0.97 && breath < was.breath && !was.out) { was.out = true; once('dragon'); }
      if (breath < 0.5) was.out = false;
      was.breath = breath;
    }
  }
  function hinges() {
    const now = here.indoors.probe();
    const doors = Object.fromEntries(INTERIORS.map((r) => [r.id, now[r.id]?.open ?? 0]));
    for (const r of INTERIORS) if (was.doors && doors[r.id] > 0 && !was.doors[r.id]) {
      const { door } = r;
      const at = door.out[0] ? [door.front, GROUND + 1.5, door.mid] : [door.mid, GROUND + 1.5, door.front];
      if (inReach('door', at) && !playing('door')) play('door', () => at, { room: r.id, rate: 0.95 + 0.1 * random() });
    }
    was.doors = doors;
  }

  function register(next) {
    for (const k of voices) release(k, OVER);
    mode = next;
    spots = spotsOf(mode);
    for (const name of Object.keys(due)) delete due[name];
    was = {};
    blows = makeBlows();
    worked = stirred = -99;
    fetchAll(Object.keys(spots));
  }
  function mix() {
    if (!ctx || !up || !v) return;
    const now = engine.inspect().mode;
    if (now !== mode) register(now);
    hinges();
    for (const name of Object.keys(spots)) if (HEARD[name].most) steady(name);
    nowAndThen();
    for (const k of voices) if (k.name === 'wings' && !aloft()) release(k, 0.6);      // it has come down
    for (const k of voices) set(k);
    mixed = performance.now();
  }
  function look() {
    settle();
    if (performance.now() - mixed > TICK * 0.8) mix();
  }

  const TOUCH = ['keydown', 'pointerdown', 'click'];
  // Its timer and its ear for the first key run only while it is asked for.
  function arm() {
    clearInterval(timer);
    const on = walking && wanted() && !refused;
    if (on) timer = setInterval(look, TICK);
    for (const type of TOUCH) window[on ? 'addEventListener' : 'removeEventListener'](type, touched, true);
    settle();
  }
  window.addEventListener('walk:sound', arm);
  document.addEventListener('visibilitychange', settle);
  return {
    start() { walking = true; arm(); },
    stop() { walking = false; arm(); },
    update(visitor, village) {
      v = visitor;
      here = village;
      if (!ctx || !up) return;
      const t = performance.now();
      const dt = Math.min(0.2, (t - seen) / 1000);
      seen = t;
      if (engine.inspect().mode === mode) watch(dt);
      if (t - mixed > 60) mix();
    },
    probe: () => ({
      wanted: wanted(), up, context: ctx?.state ?? null, mode, files: Object.fromEntries([...files].map(([name, b]) => [name, b ? +b.duration.toFixed(2) : null])),
      voices: [...voices].map((k) => ({ name: k.name, key: k.key, mode: k.mode, over: k.over, level: k.gain.gain.value * k.env.gain.value, pan: k.pan.pan.value, cut: k.cut.frequency.value })), master: master?.gain.value ?? 0,
    }),
  };
}
