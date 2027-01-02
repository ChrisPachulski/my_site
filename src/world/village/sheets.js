// How large somebody's four pictures have to be on the card, from how far off they are seen: a picture larger than the screen can show is memory for nothing, 21 megabytes each at 2048. Numbers only, so that they can be tested without a card;
// near.js does what they say. A smaller picture is the very levels the card had made of the whole one, without the finest. From how far off nobody can tell the two apart is reckoned for each person, picture and size by world-models/town/near/sizes.mjs
// and stands in their light file: sheets: { cloth, 'cloth-n', skin, 'skin-n' }, each { full, from }: how wide the file itself is (the cloth's relief is 1024), and the smallest dot of the screen, in metres on the body, from which a half, a quarter and an eighth of that will
// do. Who has no numbers keeps them whole.
export const FULL = 2048;
export const LEAST = 256;
export const LEAST_CLOTH = 512;                                       // near.js, CLOTH asks for the level of 512 by its number, for what shade a wool has
export const PICTURES = ['cloth', 'cloth-n', 'skin', 'skin-n'];

// The side a picture needs where a dot of the screen is so many metres on the nearest of the body. sheet: { full, from }.
export function sideFor({ full = FULL, from } = {}, dot, least = LEAST) {
  let side = full;
  for (let k = 0; k < (from?.length ?? 0) && side > least && dot >= from[k]; k += 1) side /= 2;
  return side;
}
// What a picture takes on the card, in bytes, with all its smaller levels.
export const bytes = (side, tall = 1) => Math.round((side * side * tall * 4 * 4) / 3);

// What one picture should do next. has: its side now; sheet: its numbers; dot, later: metres to a dot of the screen now, and where the visitor can be in a few seconds (never larger than now); seen: whether they can be seen to change.
//   ask   the side it should have by then; load: it has to be fetched from its file, for it is larger than has; cut: it may go down to this side at once, out of what is on the card
// Down only by two steps at once, or whoever walks to and fro at the edge of one would have it made again each time.
export function next({ has, sheet, dot, later, least = LEAST }) {
  const ask = Math.max(sideFor(sheet, dot, least), sideFor(sheet, later, least));
  return { ask, load: ask > has, cut: has >= 4 * ask ? 2 * ask : 0 };
}
// Whether a larger picture that has come may be put in: while none of the levels it adds is looked at yet, or nobody looks.
export const mayGrow = ({ has, sheet, dot, least = LEAST, seen }) => !seen || sideFor(sheet, dot, least) <= has;

// A larger picture that came too late for that is put in all the same, with its finest levels shut, so that it looks as the smaller one did; they are opened so many levels a second while somebody looks, and at once when nobody does.
// closed: how many are shut; gone: seconds since the last picture, a long pause counting as a tenth. Until 2 January 2027 it waited for the visitor to look away: who was walked up to half a minute after the door stood at arm's length with the face of afar.
export const SHARPENS = 1;
export const opening = (closed, gone, seen) => (seen ? Math.max(0, closed - SHARPENS * Math.min(0.1, Math.max(0, gone))) : 0);

// How near the visitor comes to somebody who stands so far to the east and south of them, if they go on as they do for so many seconds.
export function nearest(x, z, going, seconds) {
  const fast = going.x ** 2 + going.z ** 2;
  const t = fast < 0.01 ? 0 : Math.min(seconds, Math.max(0, (x * going.x + z * going.z) / fast));
  return Math.hypot(x - going.x * t, z - going.z * t);
}

// Who may have how much of the card. limit: bytes for all whole bodies together. asks(who, { soon, least, most, fixed }) gives the bytes they may take now, 0 for none: soon, seconds until they are wanted; least, what they cannot be whole without;
// most, what they would like; fixed, that they are whole and would be seen to change; holds, what they have now. First the least of everybody, the soonest first and whoever is fixed before them, until BODIES of it are used; the rest is always there for the large pictures of who stands before the visitor, for not everybody will fit for ever. Whoever finds
// no room stays light, and that is who is wanted last. Once whoever was passed by took large pictures and threw out the ones the visitor was walking up to, who take seconds to be there again (2 January 2027). What is left goes to larger pictures, and there whoever the visitor
// is soonest beside goes first (there, one.js soonest()): by soon, which says when they must be whole and is small for all who are near already, those who are passed to the side took it from the one who was walked up to, and he stood before the visitor with the pictures of afar (2 January 2027).
const BODIES = 3 / 4;                                                 // of 250 megabytes the eighteen and their smallest pictures take 183: with two thirds two of them had no room, and went to and fro with others all the time (2 January 2027)
export function purse(limit) {
  const all = new Map();
  return {
    asks(who, now) {
      if (!now) { all.delete(who); return 0; }
      all.set(who, now);
      const most = typeof limit === 'function' ? limit() : limit;
      const order = [...all].sort(([, p], [, q]) => p.soon - q.soon);
      let used = order.reduce((n, [, q]) => n + (q.fixed ? q.least : 0), 0);
      let full = false;                                               // and nobody later goes before somebody sooner because they are smaller
      const kept = order.filter(([, q]) => { if (q.fixed) return true; full ||= used + q.least > BODIES * most; if (full) return false; used += q.least; return true; });
      let left = most - used;
      for (const [one, q] of kept.sort(([, p], [, q]) => (p.there ?? p.soon) - (q.there ?? q.soon))) {
        const more = Math.max(0, Math.min(q.most - q.least, left));
        if (one === who) return q.least + more;
        left -= more;
      }
      return 0;
    },
    // Whether they hold more than that together as it is: who was walked away from keeps a picture larger than they now need, until somebody has to give way.
    over: () => [...all.values()].reduce((n, q) => n + (q.holds ?? 0), 0) > (typeof limit === 'function' ? limit() : limit),
  };
}
// The sides that fit into so many bytes: the largest gives way first. sides: what they would like; least: what each needs at the least.
export function fitting(sides, least, room) {
  const out = [...sides];
  while (out.reduce((n, side) => n + bytes(side), 0) > room) {
    const i = out.reduce((best, side, k) => (side > least[k] && (best < 0 || side > out[best]) ? k : best), -1);
    if (i < 0) break;
    out[i] /= 2;
  }
  return out;
}
