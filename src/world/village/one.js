import { PAIRS } from './pairs.js';

// Whoever has a body of their own (near.js) is drawn from it at every distance and from the first picture on, as a light one reduced out of it or whole; the town's plain figure of them is never drawn by day. So there is one change,
// light to whole, and it goes by what can be seen and by nothing else: how many metres the light one is off the whole one (offBy(), out of its file) against how many metres a dot of the screen is where they stand. Under a quarter
// of a dot nobody can see which of them it is, and only there, or out of view, is the one put in the place of the other: in one frame, all of it at once. (meshoptimizer's rule, and stricter by four.)
//
// The whole one is dear. TIME is what all in one view may take together, and what one alone may (seal.mjs, shoot-cost.mjs); MOST, how many are ready and drawn whole at once: whoever the visitor is soonest at. Who has no place, or
// whose files came late, stays light until nobody looks.
export const [TIME, MOST] = [1.2, 3];                            // milliseconds; people
export const QUARTER = 0.25;                                     // of a dot
const [AHEAD, BEHIND] = [1.4, 1.65];                             // the whole one comes in so much before the light one could be told from it, and goes again so much after: a sixth of the way between, or they would take turns at the edge. At 1.1 that was two metres, three pictures at a run, and whoever missed them stayed light to arm's length
const ASIDE = 0.25;                                              // radians beyond the view's edge that are still in view: a head turns fast
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

// Metres to a dot of the picture on somebody so far off, the nearest of them: tall, how many dots the picture is high; lens, how wide it looks from top to bottom, radians.
export const dotAt = (far, lens, tall) => (Math.max(0.05, far - 0.35) * 2 * Math.tan(lens / 2)) / tall;
// How far the light one is off the whole one, by both it is asked: error, its outline, metres at worst; look, its sun and shade and colour: half a dot, in metres, where the two pictures can first not be told apart (check-seamless.mjs, which measures it), so half of it is held against the quarter. The worse of
// them counts, and where either is not known it is never taken for the whole one in view.
export const offBy = (error, look) => (error >= 0 && look >= 0 ? Math.max(error, look / 2) : Infinity);
// whole: which they are now; here: whether they have a place; seen: whether they are in the view; off: offBy(). Gives which they are to be.
export function nextBody({ whole, here, seen, off, dot }) {
  if (seen && off > QUARTER * dot) return whole;
  return here && off > (QUARTER * dot) / (whole ? BEHIND : AHEAD);
}
// Somebody whose files were not there when the town was first seen does not pop up before anybody's eyes: they come in only while nobody looks. Gives, each time it is asked, whether they are drawn.
export function entrance() {
  let [missed, came] = [false, false];
  return (there, seen) => {
    if (!there) { [missed, came] = [missed || seen, false]; return false; }
    came ||= !missed || !seen;
    return came;
  };
}
// Which way the visitor goes and how fast, out of where they are from one frame to the next: { x, z } in metres a second. Whoever asks in the same frame gets the same.
export function heading() {
  let [was, at] = [null, 0];
  const going = { x: 0, z: 0 };
  return (x, z, t) => {
    if (was && t === at) return going;
    const [dt, far] = [t - at, was ? Math.hypot(x - was.x, z - was.z) : 0];
    if (!was || dt > 1 || far > 5) [going.x, going.z] = [0, 0];      // put somewhere else, and not walked there
    else { const k = 1 - Math.exp(-dt / 0.15); going.x += ((x - was.x) / dt - going.x) * k; going.z += ((z - was.z) / dt - going.z) * k; }
    [was, at] = [{ x, z }, t];
    return going;
  };
}
// In how many seconds somebody so far to the east and south of the visitor is wanted: when they are passed, and a second more for every metre beside the way over two. So who stands straight ahead goes before who is nearer but to the side. Of one
// who stands still, or strolls, the nearest are first.
export function soonest(x, z, going) {
  const fast = Math.hypot(going.x, going.z);
  const still = Math.hypot(x, z) / 1.5;
  if (fast < 1.5) return still;
  const t = Math.max(0, (x * going.x + z * going.z) / fast ** 2);
  return Math.min(still, t + Math.max(0, Math.hypot(x - going.x * t, z - going.z * t) - 2));
}
// From how many metres on the whole one has to be there, to be put in the place of the light one unseen: off, offBy(); lens, tall: as in dotAt(). And in how many seconds the visitor comes as near as that, if they go on as they do: who is as near already goes before all others, the nearest first.
export const needed = (off, lens, tall) => 0.35 + (AHEAD * off * tall) / (QUARTER * 2 * Math.tan(lens / 2));
export function wanted(x, z, going, from) {
  const far = Math.hypot(x, z);
  if (far < from) return far / 1000;
  const fast = Math.hypot(going.x, going.z);
  const still = (1.5 * (far - from)) / Math.max(4, fast);             // they may turn round
  const along = fast > 1.5 ? (x * going.x + z * going.z) / fast : 0;
  const beside = far ** 2 - along ** 2;
  return 0.1 + (along > 0 && beside < from ** 2 ? Math.min(still, Math.max(0, along - Math.sqrt(from ** 2 - beside)) / fast) : still);
}

// What the dearest view takes, as wide as half to each side, of all ways the visitor may look from where they are. list: { id, ms, far, turn }, turn: which way each is, radians.
export function dearest(list, half, pairs = PAIRS) {
  if (half >= Math.PI || list.length < 2) return total(list, pairs);
  return Math.max(0, ...list.map((edge) => total(list.filter((q) => { const off = wrap(q.turn - edge.turn); return off >= -1e-9 && off <= 2 * half + 2 * Math.atan2(0.3, Math.min(q.far, edge.far)); }), pairs)));
}
export const inSight = (q) => Math.abs(wrap(q.turn - q.look)) - Math.atan2(0.3, q.far) < q.half + ASIDE;

// Who has a place to be drawn whole. Whoever could be seen to change keeps theirs, whoever else comes.
const STAYS = 0.7;                                               // who has a place counts as so much sooner: two as far off as each other do not take turns
// sure: so many, those the visitor is soonest at, have a place whatever they take: nobody stays light at arm's length because others, farther off, hold the places.
export function company({ time = TIME, most = MOST, pairs = PAIRS, sure = 1 } = {}) {
  const all = new Map();                                         // who -> what they last said
  const held = new Set();
  const cost = (set) => { const list = [...set].map((one) => ({ id: one.id, ms: all.get(one).cost, far: all.get(one).far, turn: all.get(one).turn })); return list.length ? dearest(list, all.get([...set][0]).half, pairs) : 0; };
  const mate = (one) => { const id = pairs.find(({ who }) => who.includes(one.id))?.who.find((w) => w !== one.id); return id && [...all.keys()].find((q) => q.id === id); };
  return {
    // who: anything with wake(), called when their place was given or taken while another asked; id: their name, for pairs.js. now: null when they cannot be whole now, or { soon, far, cost, turn, half, fixed }: seconds until the visitor is
    // there; metres; milliseconds; which way they are from the visitor and half the view's width, in radians; and whether they are whole and would be seen to change. Gives whether they have a place.
    // One who would only just fit beside the others is not let in. Two who were timed together (pairs.js) have a place both or neither, where both can be shown.
    asks(who, now) {
      if (now) all.set(who, now); else all.delete(who);
      const was = new Set(held);
      const keeps = (one) => held.has(one) && all.get(one).fixed;
      const order = [...all.keys()].map((one) => [one, keeps(one) ? -1 : all.get(one).soon * (held.has(one) ? STAYS : 1)]).sort((p, q) => p[1] - q[1]);
      const next = new Set();
      for (const [one] of order) {
        if (next.has(one)) continue;
        if (keeps(one)) { next.add(one); continue; }             // they stay as they are, whatever that takes
        const other = mate(one);
        const both = other && !next.has(other) ? [one, other] : [one];
        for (const some of both.length > 1 ? [both, [one]] : [both]) {
          if (next.size + some.length > most) continue;
          if (next.size + some.length <= sure || cost([...next, ...some]) <= time * (some.every((q) => held.has(q)) ? 1 : 0.95)) { for (const q of some) next.add(q); break; }
        }
      }
      held.clear();
      for (const one of next) held.add(one);
      for (const one of new Set([...was, ...next])) if (one !== who && was.has(one) !== next.has(one)) one.wake();
      return held.has(who);
    },
  };
}

// What somebody costs at so many metres, in milliseconds, between the distances it was measured at (shoot-cost.mjs); as dear as the dearest may be where nobody has measured.
export const MEASURED = [0.6, 0.9, 2.2];
// Farther off than that, as a share of what they cost at the last of those: nobody is small on the screen and dear. at: metres. An upper bound and not a mean: the dearest of three people (the old man, the
// toga bearer, the flower seller) in four runs of shoot-far.mjs on an M-series Mac, 2 January 2027; their middle is 0.66, 0.67 and 0.61. Where provisional stands here instead, nothing lands (near-sealed.test.mjs).
export const AFAR = { at: [2.2, 10, 20, 30], share: [1, 0.73, 0.72, 0.69] };
export function costs(table, far) {
  if (!table) return TIME;
  if (far <= MEASURED[0]) return table[0];
  for (let i = 1; i < table.length; i += 1) if (far < MEASURED[i]) return table[i - 1] + ((table[i] - table[i - 1]) * Math.log(far / MEASURED[i - 1])) / Math.log(MEASURED[i] / MEASURED[i - 1]);
  const { at, share } = AFAR;
  const k = at.findIndex((d) => far < d);
  if (k < 0) return table.at(-1) * share.at(-1);
  return table.at(-1) * (k ? share[k - 1] + ((share[k] - share[k - 1]) * Math.log(far / at[k - 1])) / Math.log(at[k] / at[k - 1]) : 1);
}

// The shade of dyed wool is asked at every spot since 1 Jan 2027 (near.js, nfDyed()), and at the corners before: whoever was timed with the old form costs this much more now, in milliseconds, the dearest of those
// who were timed with both (the dealer, the old man and the young player). Whoever was timed with the new one is marked (costSpot; spot in pairs.js) and gets nothing added, nor does who keeps the old form (shadeAt: 'corners'). adds in pairs.js: how many of the two have it added, both if it is not said.
export const SPOT = 0.047;
export const asDrawn = ({ cost, costSpot, shadeAt }) => (cost && !costSpot && shadeAt !== 'corners' ? cost.map((ms) => ms + SPOT) : cost);

// How many of their single hairs are drawn at so many metres: past a metre and a half fewer, and each a little thicker. What somebody costs is timed with these (shoot-cost.mjs), and a cost that does not
// say so is refused (seal.mjs).
export const hairShare = (far) => Math.min(1, Math.max(0.22, (1.5 / Math.max(far, 0.1)) ** 1.5));

// What all of them cost together, each { id, ms, far }. Two who were timed together (pairs.js) cost what was measured then, at the last place no farther off than the nearer of them is,
// and never more than their sum or less than either alone; whoever is beside them adds their own.
export function total(list, pairs = PAIRS) {
  let sum = list.reduce((n, q) => n + q.ms, 0);
  for (const { who, at, cost, spot, adds = 2 } of pairs) {
    const [a, b] = who.map((id) => list.find((q) => q.id === id));
    if (a && b) sum -= Math.max(0, a.ms + b.ms - Math.max(a.ms, b.ms, cost[Math.max(0, at.findLastIndex((d) => d <= Math.min(a.far, b.far)))] + (spot ? 0 : adds * SPOT)));
  }
  return sum;
}

// Whether somebody's whole body is to be made, or goes on being made: they may have it, it is not here, and it is early enough for them or begun already. Who was given up (lost, of fetching()) holds no
// place meanwhile: two of them beside the visitor once kept both, and nobody else was begun.
export const toMake = ({ mayHave, whole, lost, coming, early }) => mayHave && !whole && !lost && (coming || early);

// And only so many have their files here, those the visitor is soonest at: the pictures of one are fifty megabytes on the card.
export function stock(many = MOST) {
  const all = new Map();
  return {
    // soon: seconds until the visitor is there, or Infinity; has: whether their files are here or coming; fixed: whether they are drawn from them now and would be seen to change. Gives whether they may have them.
    asks(who, soon, has = false, fixed = false) {
      if (soon === Infinity) { all.delete(who); return false; }
      all.set(who, fixed ? -1 : soon * (has ? STAYS : 1));
      let before = 0;
      for (const [other, s] of all) if (other !== who && s < all.get(who)) before += 1;
      return fixed || before < many;
    },
  };
}

// Somebody is fetched, and again if that comes to nothing: once a visit was spent beside a plain figure because one load had failed. load(signal, arrived) gives a promise, and says arrived() once all files are in: one
// whose files hang is given up after PATIENCE seconds, twice as long each time, for a slow line is no fault; what is made of them afterwards has MAKING seconds, for a slow machine is no
// fault either, and where that runs out it is made again AGAIN times at most. Then they are given up (lost): the plain figure stays for REST seconds, and after that there is one more try, and one after each
// further rest, for a machine may have been busy and a line comes back; once it was for good. signal: that try is over, and
// whatever it is at must end, or it works on beside the next one. ask(): they are wanted now; drop(): no longer. done(what) is called once they are there, warn(error) for each
// try that failed, wake() when it is time to ask again, and spare(what) gets what came after all for a try already given up.
export const PATIENCE = 30;
export const [MAKING, AGAIN] = [120, 2];
export const REST = 120;
export const PAUSES = [4, 12, 30];      // seconds before the second try, the third and the last
export function fetching(load, { done, warn, wake, spare = () => {}, patience = PATIENCE, pauses = PAUSES, making = MAKING, again = AGAIN, rest = REST, later = (f, s) => setTimeout(f, s * 1000), never = clearTimeout }) {
  let [now, had, tries, timer, hung] = [null, false, 0, 0, 0];
  const over = () => { never(timer); now?.abort(); now = null; };
  return {
    ask() {
      if (now || had || timer || tries > pauses.length) return;
      const mine = new AbortController();
      const failed = (e) => {
        if (now !== mine) return;
        over();
        timer = 0;
        warn(e);
        timer = tries < pauses.length ? later(() => { timer = 0; wake(); }, pauses[tries]) : later(() => { [timer, tries, hung] = [0, pauses.length, again]; wake(); }, rest);
        tries += 1;
      };
      const arrived = () => {
        if (now !== mine) return;
        never(timer);
        timer = later(() => {
          hung += 1;
          if (hung > again) tries = pauses.length + 1;
          failed(new Error('not made in ' + making + ' s'));
        }, making);
      };
      now = mine;
      timer = later(() => failed(new Error('nothing came in ' + patience * 2 ** tries + ' s')), patience * 2 ** tries);
      load(mine.signal, arrived).then((what) => {
        if (now !== mine) { spare(what); return; }
        never(timer);
        [now, had, timer] = [null, true, 0];
        done(what);
      }).catch(failed);
    },
    get lost() { return tries > pauses.length; },
    drop() { over(); [had, tries, timer, hung] = [false, 0, 0, 0]; },
  };
}

// What all of them share is made once, whoever asks first, and given to all. make(signal, ...what it needs) gives a promise. Should it fail, or not be there after patience seconds, twice as long each time and MAKING at most, all
// who wait are told so, signal ends the work, and whoever asks next begins it again: kept after it hung, it would hold up everybody for good. of: what it is made for; for another it is made anew.
export function together(make, { patience = PATIENCE, later = (f, s) => setTimeout(f, s * 1000), never = clearTimeout } = {}) {
  let [now, tries] = [null, 0];
  return (of, ...needs) => {
    if (now?.of === of) return now.ready;
    const stop = new AbortController();
    const mine = now = { of };
    const long = Math.min(MAKING, patience * 2 ** tries);
    mine.ready = new Promise((done, failed) => {
      let clock = 0;
      const over = (e) => {
        never(clock);
        if (stop.signal.aborted) return;
        if (now === mine) [now, tries] = [null, tries + 1];
        failed(e);
        stop.abort();
      };
      clock = later(() => over(new Error('what all share was not made in ' + long + ' s')), long);
      make(stop.signal, ...needs).then((what) => { never(clock); if (now === mine) tries = 0; done(what); }, over);
    });
    return mine.ready;
  };
}

// How far an arm has risen toward the end of what it does, for the cloth that follows it: 0 to 1.1. One that never moves has gone no part of the way: by dividing by nothing here
// all of somebody's clothes once went undrawn.
export const risen = (now, most) => (most > 0.02 ? Math.min(1.1, now / most) : 0);
