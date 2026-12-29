// pacing(rest, fair, least): awaited wherever a piece of work may be left; rest() is how it gives way, least the milliseconds it always has.
// How long a piece of work beside the page's frames may run before it gives them their turn.
//
// SLICE_MS by itself starved the work where frames are dear: one that waits for the card a tenth of a second comes at every turn given, and the town was built at a
// tenth of the thread, twenty seconds with a visitor looking round before its door. So who works while somebody waits for it (fair) may work as long as the turn
// it gave took, up to MOST_MS: never a stop that is felt, and never less than a fair share.
const SLICE_MS = 10;
const MOST_MS = 40;
export function pacing(rest, fair = () => true, least = SLICE_MS) {
  let since = performance.now();
  let may = least;
  return async () => {
    const at = performance.now();
    if (at - since < may) return;
    await rest();
    since = performance.now();
    may = fair() ? Math.min(MOST_MS, Math.max(least, since - at)) : least;
  };
}

// Work that yields wherever it may be left for a while: with pace() awaited there, and at one go.
export async function sliced(work, pace) {
  let step = work.next();
  while (!step.done) {
    await pace();
    step = work.next();
  }
  return step.value;
}
export function whole(work) {
  let step = work.next();
  while (!step.done) step = work.next();
  return step.value;
}
