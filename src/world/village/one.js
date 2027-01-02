import { PAIRS } from './pairs.js';

// Whoever has a body of their own (near.js) is drawn from it at every distance: as one of the town's figures reduced out of it (figures.js), as a light one, or whole. Which of them goes by what can be seen and by nothing else: how many metres each is off the
// whole one at worst (its error, in the file of the light one) against how many metres a dot of the screen is where they stand. Under half a dot nobody can see which of them it is, and only there, or out of view, is the one put
// in the place of the other: in one frame, all of it at once. (meshoptimizer's rule, and stricter by half.)
//
// The whole one is dear. TIME is what all in one view may take together, and what one alone may (seal.mjs, shoot-cost.mjs); MOST, how many are ready and drawn whole at once: whoever the visitor is soonest at. Who has no place, or
// whose files came late, stays light until nobody looks.
export const [TIME, MOST] = [1.2, 3];                            // milliseconds; people
export const HALF = 0.5;                                         // of a dot
const [AHEAD, BEHIND] = [1.1, 1.3];                              // the whole one comes in so much before the light one could be told from it, and goes again so much after: a sixth of the way between, or they would take turns at the edge
const ASIDE = 0.25;                                              // radians beyond the view's edge that are still in view: a head turns fast
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

// Metres to a dot of the picture on somebody so far off, the nearest of them: tall, how many dots the picture is high; lens, how wide it looks from top to bottom, radians.
export const dotAt = (far, lens, tall) => (Math.max(0.05, far - 0.35) * 2 * Math.tan(lens / 2)) / tall;
// Which of their bodies they are to be, from the least to the most: FAR, SLIGHT, WHOLE. now: which they are; errors: of each how many metres it is off the whole one at worst, Infinity where nobody can say; has: whether each is there;
// here: whether they have a place to be whole; seen: whether they are in the view. The least that will do, or the best there is; and no step in view that could be seen, whichever way.
export const [FAR, SLIGHT, WHOLE] = [0, 1, 2];
// How far off the whole one a body is, by both it is asked: error, its outline, metres at worst; look, its sun and shade and colour: half a dot, in metres, from where on nobody can tell the two pictures apart. The worse of them counts, and a
// body of which either is not known is never taken for the whole one in view.
export const offBy = (error, look) => (error >= 0 && look >= 0 ? Math.max(error, look) : Infinity);
export function nextBody({ now, errors, has, here, seen, dot }) {
  const may = (k) => has[k] && (k !== WHOLE || here);
  const will = (k) => errors[k] <= (HALF * dot) / (k < now ? BEHIND : AHEAD);
  const to = [FAR, SLIGHT, WHOLE].find((k) => may(k) && will(k)) ?? [WHOLE, SLIGHT, FAR].find(may);
  return !seen || Math.max(errors[now], errors[to]) <= HALF * dot ? to : now;
}
// In how many seconds the visitor is there, at the pace they come nearer now; one who stands still or goes away is taken to come at a stroll, so that then the nearest are first.
export function arrival() {
  let [far, at, speed] = [null, 0, 0];
  return (now, t) => {
    if (far !== null && t > at) speed += (Math.max(0, (far - now) / (t - at)) - speed) * (1 - Math.exp((at - t) / 0.15));
    [far, at] = [now, t];
    return now / Math.max(1.5, speed);
  };
}

// What the dearest view takes, as wide as half to each side, of all ways the visitor may look from where they are. list: { id, ms, far, turn }, turn: which way each is, radians.
export function dearest(list, half, pairs = PAIRS) {
  if (half >= Math.PI || list.length < 2) return total(list, pairs);
  return Math.max(0, ...list.map((edge) => total(list.filter((q) => { const off = wrap(q.turn - edge.turn); return off >= -1e-9 && off <= 2 * half + 2 * Math.atan2(0.3, Math.min(q.far, edge.far)); }), pairs)));
}
export const inSight = (q) => Math.abs(wrap(q.turn - q.look)) - Math.atan2(0.3, q.far) < q.half + ASIDE;

// Who has a place to be drawn whole. Whoever could be seen to change keeps theirs, whoever else comes.
const STAYS = 0.7;                                               // who has a place counts as so much sooner: two as far off as each other do not take turns
export function company({ time = TIME, most = MOST, pairs = PAIRS } = {}) {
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
          if (next.size + some.length === 1 || cost([...next, ...some]) <= time * (some.every((q) => held.has(q)) ? 1 : 0.95)) { for (const q of some) next.add(q); break; }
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
