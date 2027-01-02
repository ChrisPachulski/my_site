import { PAIRS } from './pairs.js';

// A few people are drawn as they are at arm's reach (near.js): it is dear. The nearest have a place, as many as can be drawn within the time there is, whichever way the visitor turns: who stands behind them costs
// nothing until they look round, and then is there already. Whoever has a place keeps it while the visitor is about: changing somebody is what must not be seen, so nobody nearer than CLOSE loses it in full view, whoever
// else comes. Who is that near without one, because their files came late or there was no room, still gets it where there is room, and changes the more slowly (changing()). TIME is what all in one view may take together, and what one alone may (seal.mjs, shoot-cost.mjs). Whoever is drawn alone is drawn whatever they cost.
export const [TIME, MOST] = [1.2, 6];                            // milliseconds; people
export const CLOSE = 6;                                          // metres
const AHEAD = 1.5;                                               // who has a place counts as so much nearer: two as far off as each other do not take turns
const ASIDE = 0.25;                                              // radians beyond the view's edge that are still in view: a head turns fast
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

// What the dearest view takes, as wide as half to each side, of all ways the visitor may look from where they are. list: { id, ms, far, turn }, turn: which way each is, radians.
export function dearest(list, half, pairs = PAIRS) {
  if (half >= Math.PI || list.length < 2) return total(list, pairs);
  return Math.max(0, ...list.map((edge) => total(list.filter((q) => { const off = wrap(q.turn - edge.turn); return off >= -1e-9 && off <= 2 * half + 2 * Math.atan2(0.3, Math.min(q.far, edge.far)); }), pairs)));
}
export const inSight = (q) => Math.abs(wrap(q.turn - q.look)) - Math.atan2(0.3, q.far) < q.half + ASIDE;

export function company({ time = TIME, most = MOST, pairs = PAIRS } = {}) {
  const all = new Map();                                         // who -> what they last said
  const held = new Set();
  const drawn = new Map();                                       // who -> how much of them is
  const cost = (set) => { const list = [...set].map((one) => ({ id: one.id, ms: all.get(one).cost, far: all.get(one).far, turn: all.get(one).turn })); return list.length ? dearest(list, all.get([...set][0]).half, pairs) : 0; };
  const mate = (one) => { const id = pairs.find(({ who }) => who.includes(one.id))?.who.find((w) => w !== one.id); return id && [...all.keys()].find((q) => q.id === id); };
  return {
    // who: anything with wake(), called when their place was given or taken while another asked; id: their name, for pairs.js. now: null when they cannot be shown, or { far, cost, turn, look, half }: metres; milliseconds; which
    // way they are from the visitor, which way the visitor looks, and half the view's width, in radians. much: how far they are drawn now, 0 to 1. Gives whether they have a place.
    // One who would only just fit beside the others is not let in. Two who were timed together (pairs.js) have a place both or neither, where both can be shown.
    asks(who, now, much = 0) {
      if (now) all.set(who, now); else all.delete(who);
      if (much > 0) drawn.set(who, much); else drawn.delete(who);
      const was = new Set(held);
      const fixed = (one) => { const q = all.get(one); return q.far < CLOSE && inSight(q); };
      const order = [...all.keys()].map((one) => ({ one, far: all.get(one).far - (held.has(one) ? AHEAD : 0), keeps: held.has(one) && fixed(one) })).sort((p, q) => q.keeps - p.keeps || p.far - q.far);
      const next = new Set();
      for (const { one, keeps } of order) {
        if (next.has(one)) continue;
        if (keeps) { next.add(one); continue; }                  // they stay as they are, whatever that takes
        const other = mate(one);
        const both = other && !next.has(other) ? [one, other] : [one];
        for (const some of both.length > 1 ? [both, [one]] : [both]) {
          if (next.size + some.length > most) continue;
          if (next.size + some.length === 1 || cost([...next, ...some]) <= time * (some.every((q) => held.has(q)) ? 1 : 0.95)) { for (const q of some) next.add(q); break; }
        }
      }
      // Who comes waits until whoever has to go for it is gone, where all of them together would take too long.
      const there = new Set([...drawn.keys(), ...[...next].filter((one) => was.has(one))].filter((one) => all.has(one)));
      held.clear();
      for (const one of next) if (was.has(one) || there.has(one) || !there.size || cost([...there, one]) <= time) { held.add(one); there.add(one); }
      for (const one of new Set([...was, ...next])) if (one !== who && was.has(one) !== next.has(one)) one.wake();
      return held.has(who);
    },
  };
}

// What somebody costs at so many metres, in milliseconds, between the distances it was measured at (shoot-cost.mjs); as dear as the dearest may be where nobody has measured.
export const MEASURED = [0.6, 0.9, 2.2];
export function costs(table, far) {
  if (!table) return TIME;
  if (far <= MEASURED[0]) return table[0];
  for (let i = 1; i < table.length; i += 1) if (far < MEASURED[i]) return table[i - 1] + ((table[i] - table[i - 1]) * Math.log(far / MEASURED[i - 1])) / Math.log(MEASURED[i] / MEASURED[i - 1]);
  return table.at(-1);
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

// And only a few are kept ready: with everybody in the forum fetched at once a visitor would wait for people they never go up to.
export function amongFirst(many) {
  const all = new Map();
  return {
    // far: metres off, or Infinity. Gives whether fewer than many of the others are nearer.
    asks(who, far) {
      if (far === Infinity) { all.delete(who); return false; }
      all.set(who, far);
      let nearer = 0;
      for (const [other, d] of all) if (other !== who && d < far) nearer += 1;
      return nearer < many;
    },
  };
}

// Somebody is fetched, and again if that comes to nothing: once a visit was spent beside a plain figure because one load had failed. load(signal, arrived) gives a promise, and says arrived() once all files are in: one
// whose files hang is given up after PATIENCE seconds, twice as long each time, for a slow line is no fault; what is made of them afterwards has MAKING seconds, for a slow machine is no
// fault either, and where that runs out it is made again AGAIN times at most: then the plain figure stays. signal: that try is over, and
// whatever it is at must end, or it works on beside the next one. ask(): they are wanted now; drop(): no longer. done(what) is called once they are there, warn(error) for each
// try that failed, wake() when it is time to ask again, and spare(what) gets what came after all for a try already given up.
export const PATIENCE = 30;
export const [MAKING, AGAIN] = [120, 2];
export const PAUSES = [4, 12, 30];      // seconds before the second try, the third and the last
export function fetching(load, { done, warn, wake, spare = () => {}, patience = PATIENCE, pauses = PAUSES, making = MAKING, again = AGAIN, later = (f, s) => setTimeout(f, s * 1000), never = clearTimeout }) {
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
        if (tries < pauses.length) timer = later(() => { timer = 0; wake(); }, pauses[tries]);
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

// How the one takes the place of the other: 0, the plain figure; 1, they themselves. It goes by how far off they are, from BEGIN to DONE metres coming nearer and from KEEP to GONE going away, so it stands still while
// the visitor does; and never faster than LONG seconds for the whole of it, longer yet close by, where it is only seen at all because a file came late. Out of view there is nobody to see it and it is done at once.
// A visitor walks nine metres a second, and eighteen after a little (walk.js): what is to be over before they arrive begins far off.
export const [BEGIN, DONE, KEEP, GONE] = [26, 9, 14, 34];
export const LONG = [[6, 4], [Infinity, 1.6]];                   // nearer than so many metres, so many seconds
// Nobody is ever left half see-through: the first of it, up to WHOLE, runs to its end by time alone once it has begun, and so does the last of it going back. Only the growing beyond that stands still with the visitor.
export const WHOLE = 0.5;
const part = (x) => Math.min(1, Math.max(0, x));
export function changing() {
  let [much, last] = [0, null];
  return {
    get busy() { return last !== null; },
    drop() { [much, last] = [0, null]; },                        // let go of while they stood there: who is fetched again comes anew
    // here: whether they have a place; far: metres; seen: whether they are in the view; at: seconds, any clock; may: whether it may begin, the plain figure having their colours
    show(here, far, seen, at, may = true) {
      let to = 0;
      if (here && far < BEGIN && (may || much > 0 || !seen)) to = Math.max(WHOLE, part((BEGIN - far) / (BEGIN - DONE)), Math.min(much, part((GONE - far) / (GONE - KEEP))));
      else if (here && far < GONE) { to = Math.min(much, part((GONE - far) / (GONE - KEEP))); if (to < WHOLE) to = 0; }
      if (!seen) { much = here && far < BEGIN ? 1 : to; last = null; return much; }
      if (Math.abs(much - to) < 1e-6) { much = to; last = null; return much; }
      const step = last === null ? 0 : Math.min(0.1, Math.max(0, at - last)) / LONG.find(([near]) => far < near)[1];      // a frame that took long is not a jump
      last = at;
      much = much < to ? Math.min(to, much + step) : Math.max(to, much - step);
      return much;
    },
  };
}
// Before any of that the plain figure takes on their colours (near-lay.js, tints()), from TINGE[0] metres to TINGE[1], in TINGE[2] seconds or more, and gives them back the same way. It costs no place: whoever's files are there does it.
export const TINGE = [45, 28, 1.5];
export function tinging() {
  let [much, last] = [0, null];
  return {
    get busy() { return last !== null; },
    drop() { [much, last] = [0, null]; },
    // on: whether they themselves are to be seen at all, over it or in its place
    show(on, far, seen, at) {
      const to = on ? 1 : part((TINGE[0] - far) / (TINGE[0] - TINGE[1]));
      if (!seen || Math.abs(much - to) < 1e-6) { much = to; last = null; return much; }
      const step = last === null ? 0 : Math.min(0.1, Math.max(0, at - last)) / TINGE[2];
      last = at;
      much = much < to ? Math.min(to, much + step) : Math.max(to, much - step);
      return much;
    },
  };
}
// What of it happens when: they come in over the plain figure while they lie on it, hair and all; as soon as they hide it, it sinks to where they will stand, ahead of them, or it would show through a skirt narrower than its own. That
// far it goes by itself (WHOLE). Then they grow into their own shape, their hair with them; and last how their surface leans and its pores.
export const ease = (x) => { const k = part(x); return k * k * (3 - 2 * k); };
export const stages = (much) => ({ veil: ease(much / 0.3), sunk: ease((much - 0.3) / (WHOLE - 0.3)), grow: part((much - WHOLE) / 0.45), fine: ease((much - 0.7) / 0.3) });
