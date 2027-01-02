// What a run of time-village.mjs has shown at one stand, and whether the machine stayed the same under it. Apart from the script, so that tests/unit/verdict.test.mjs can hold it.

// Other programs on the machine: its load, one number before each page (os.loadavg()[0]). The first is from before the run's own work and does not count.
// Another machine is one whose load has at least doubled and gone over BUSY: on twenty cores 3 and 10 are both calm, and the run's own browser makes as much.
const BUSY = 12;
export function changed(loads) {
  const [low, high] = [Math.min(...loads.slice(1)), Math.max(...loads.slice(1))];
  return loads.length > 2 && high >= 2 * low && high > BUSY ? { low, high } : null;
}

// The middle one of a side's pages, and how far its middle half lies apart: one page that had company says nothing of the others.
export function side(pages) {
  const ms = [...pages].sort((a, b) => a - b);
  const cut = Math.floor(ms.length / 4);
  return { ms, middle: ms[ms.length >> 1], apart: ms.at(-1 - cut) - ms[cut] };
}

// base, here: milliseconds, one number a page. 'over' only where the difference is larger than what lies between pages of one side, 'ok' only where that is no more than the limit; else 'nothing'.
export function verdict(base, here, limit, pages = 5) {
  const [a, b] = [side(base), side(here)];
  const [more, clock] = [b.middle - a.middle, Math.max(a.apart, b.apart)];
  if (a.ms.length < pages || b.ms.length < pages) return { more, clock, word: 'nothing', why: 'only ' + a.ms.length + ' and ' + b.ms.length + ' of ' + pages + ' pages timed' };
  if (more > limit) return more > clock ? { more, clock, word: 'over' } : { more, clock, word: 'nothing', why: 'pages of one side lie further apart than that' };
  return clock <= limit ? { more, clock, word: 'ok' } : { more, clock, word: 'nothing', why: 'pages of one side lie further apart than the limit' };
}
