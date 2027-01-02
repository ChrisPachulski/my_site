import { PAIRS } from './pairs.js';

// Few people are drawn as they are at arm's reach (near.js): it is dear. Of those in view, whoever stands nearest the middle of it has the first place, and the next two one each as
// long as all of them together stay under the time there is: three who sit at one table are seen together, from as far off as each of them costs little. Nobody outside the view has one. Whoever has a place keeps it until another is nearer the middle by a good step, a little
// outside the view too and for LAG seconds after: a turn of the head flips nobody.
// TIME is the one limit there is: what two or three may take together, and what one alone may (seal.mjs, shoot-cost.mjs). Whoever is drawn alone is drawn whatever they cost.
export const [TIME, MOST, STEP, LAG] = [1.2, 3, 0.12, 0.5];      // milliseconds; people; radians; seconds

export function closest({ time = TIME, most = MOST, step = STEP, lag = LAG, pairs = PAIRS } = {}) {
  const all = new Map();                                       // who -> where they were when last they asked
  let held = new Set();
  const drawn = new Map();                                     // who -> what they cost, while anything of them is drawn: for a moment after their place is gone too
  const soon = (one, q) => ({ id: one.id, ms: q.cost, far: q.near ?? q.far });
  const here = (one, q) => ({ id: one.id, ms: q.real ?? q.cost, far: q.far });
  const sum = (list) => total(list, pairs);
  const mate = (one, others) => { const id = pairs.find(({ who }) => who.includes(one.id))?.who.find((w) => w !== one.id); return id && [...others].find((q) => q.id === id); };
  return {
    // who: anything with wake(), called when their place was given or taken while another asked, or time alone will take it; id: their name, for pairs.js. now: null when they cannot be shown, or
    // { off, half, far, cost }: radians from the middle of the view to the nearest of them, half the view's width, metres, milliseconds. at: seconds. much: how far they are drawn now, 0 to 1.
    // now.real: what they cost where they stand, if cost is what they soon will, and now.near how far off they will be then. Gives whether they have a place. One who comes waits until whoever goes has
    // faded, if all of them together would take longer than there is. And where those who are drawn take longer after all, for a visitor was set down elsewhere or the frames are few, whoever is going
    // is gone at once, the furthest first: who.cut() must leave nothing of them in this very frame. Two who were measured together (pairs.js) have a place both or neither, once both can be shown.
    asks(who, now, at, much = 0) {
      if (much > 0) {
        const was = drawn.get(who) ?? { soon: { id: who.id, ms: time, far: 0 }, here: { id: who.id, ms: time, far: 0 } };
        drawn.set(who, now ? { soon: soon(who, now), here: here(who, now), far: now.far } : { ...was, far: Infinity });
      } else drawn.delete(who);
      if (!now) all.delete(who);
      else {
        const seen = now.off < now.half + (held.has(who) ? 0.50 : 0.25) ? at : all.get(who)?.seen ?? -Infinity;
        all.set(who, { ...now, seen, out: seen !== at });
      }
      const rank = ([one, q]) => q.off + 0.02 * q.far + (q.out ? 9 : 0) - (held.has(one) ? step : 0);
      const may = (one) => { const q = all.get(one); return !q.out || (held.has(one) && at - q.seen < lag); };
      const met = new Set();
      const units = [];                                                // who has a place together, whoever is first of them
      for (const [one] of [...all].sort((p, q) => rank(p) - rank(q))) {
        if (met.has(one)) continue;
        const other = mate(one, all.keys());
        const both = other && sum([one, other].map((q) => soon(q, all.get(q)))) <= time ? [one, other] : [one];
        for (const q of both) met.add(q);
        if (both.some(may)) units.push(both);
      }
      const next = new Set();
      const given = [];
      for (const both of units) {
        if (next.size === most) break;
        // the first has a place whatever they cost; one who would only just fit is not let in, or they would come and go at every step
        if (next.size && (next.size + both.length > most || sum([...next, ...both].map((q) => soon(q, all.get(q)))) > time * (both.every((q) => held.has(q)) ? 1 : 0.95))) continue;
        for (const q of both) next.add(q);
        given.push(both);
      }
      const last = held;
      const there = [...drawn].filter(([one]) => !next.has(one)).map(([, q]) => q.soon);      // they are going
      for (const one of next) if (last.has(one)) there.push(soon(one, all.get(one)));
      for (const both of given) {
        const come = both.filter((q) => !last.has(q));
        const theirs = come.map((q) => soon(q, all.get(q)));
        if (there.length && sum([...there, ...theirs]) > time) for (const q of come) next.delete(q);      // one still fading who would come back goes on fading
        come.forEach((q, i) => { if (next.has(q) || drawn.has(q)) there.push(theirs[i]); });
      }
      held = next;
      const shown = new Map([...new Set([...drawn.keys(), ...next])].map((one) => [one, drawn.get(one)?.here ?? here(one, all.get(one))]));
      const going = [...drawn].filter(([q]) => !next.has(q)).sort(([, p], [, q]) => q.far - p.far).map(([q]) => q);
      for (const one of going) {
        if (sum([...shown.values()]) <= time) break;
        for (const q of [one, mate(one, going)]) if (q && shown.delete(q)) { drawn.delete(q); q.cut?.(); }
      }
      for (const one of new Set([...last, ...next])) if (one !== who && last.has(one) !== next.has(one)) one.wake();
      // from this frame on they are drawn: who asks after them in it must count them, or takes their place while they still come
      if (held.has(who) && !drawn.has(who)) { const q = all.get(who); drawn.set(who, { soon: soon(who, q), here: here(who, q), far: q.far }); }
      if (held.has(who) && all.get(who).out) who.wake();
      return held.has(who);
    },
  };
}

// What somebody costs at so many metres, in milliseconds, between the three distances it was measured at (shoot-cost.mjs); as dear as the dearest may be where nobody has measured.
export const MEASURED = [0.6, 0.9, 2.2];
export function costs(table, far) {
  if (!table) return TIME;
  if (far <= MEASURED[0]) return table[0];
  for (let i = 1; i < 3; i += 1) if (far < MEASURED[i]) return table[i - 1] + ((table[i] - table[i - 1]) * Math.log(far / MEASURED[i - 1])) / Math.log(MEASURED[i] / MEASURED[i - 1]);
  return table[2];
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

// One who comes or goes does it over FADE seconds, dot by dot over the plain figure, for it is in full view. at: seconds, any clock. show(here, at) gives how much of them is drawn,
// 0 to 1; busy while that is changing.
export const FADE = 0.3;
export function comesAndGoes(long = FADE) {
  let [much, last] = [0, null];
  return {
    get busy() { return last !== null; },
    drop() { [much, last] = [0, null]; },                               // let go of while they stood there: who is fetched again comes anew
    show(here, at) {
      const to = here ? 1 : 0;
      if (much === to) { last = null; return much; }
      const step = last === null ? 0 : Math.min(0.1, Math.max(0, at - last)) / long;      // a frame that took long is not a jump
      last = at;
      much = here ? Math.min(1, much + step) : Math.max(0, much - step);
      if (much === to) last = null;
      return much;
    },
  };
}
