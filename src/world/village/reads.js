// Somebody who reads: now and then they look up at a visitor who has come close, and their eyes go along the lines. figures.js asks the one, near.js the other.
const COMES = 2.5;                                                    // metres: nearer than this a visitor is looked up at,
const LEFT = 4;                                                       // and once more when they have been further off than this,
const AGAIN = [20, 32];                                               // or after so many seconds
const UP = 3.5;                                                       // how long a look lasts, seconds
// own: 0 to 1, theirs alone. (t seconds, how far off the visitor is) -> whether they look up now
export function glances(own = 0) {
  let [last, free] = [-Infinity, true];
  return (t, far) => {
    if (far > LEFT) free = true;
    if (far < COMES && (free || t - last > AGAIN[0] + (AGAIN[1] - AGAIN[0]) * own)) [last, free] = [t, false];
    return t - last < UP;
  };
}
const LINE = 2.5;                                                     // seconds along a line, and back to the next
const BACK = 0.15;
// Where the eyes look against the head, [down, aside (+ to their left)] in radians. book: { down, aside } in degrees, how far the lines lie under where the head points and half a line; up: 0 at the book, 1 at the visitor.
export function gaze(t, up, { down, aside }) {
  const s = ((t % (LINE + BACK)) + LINE + BACK) % (LINE + BACK);
  const along = s < LINE ? 1 - (2 * s) / LINE : -1 + (2 * (s - LINE)) / BACK;
  const k = ((1 - Math.min(1, Math.max(0, up))) * Math.PI) / 180;
  return [down * k, aside * along * k];
}
