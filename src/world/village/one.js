// Only one person at a time is drawn as they are at arm's reach (near.js): it is dear. The nearest of them has the place, and keeps it until another is nearer by a good
// step, or two who stand together would change places at every breath of the visitor's.
export const STEP = 0.4;      // metres

export function oneAtATime(step = STEP) {
  let held = null;
  return {
    // who: anything with leave(), called when another takes the place. far: metres off, or Infinity when they cannot be shown. Gives whether they have it now.
    asks(who, far) {
      if (far === Infinity) { if (held?.who === who) held = null; return false; }
      if (held?.who === who) held.far = far;
      else if (!held || far < held.far - step) {
        const last = held;
        held = { who, far };
        last?.who.leave();
      }
      return held.who === who;
    },
  };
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
