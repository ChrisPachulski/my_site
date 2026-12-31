// Only one person at a time is drawn as they are at arm's reach (near.js): it is dear. The nearest of them has the place, and keeps it until another is nearer by a good
// step, or two who stand together would change places at every breath of the visitor's.
export const STEP = 0.6;      // metres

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
