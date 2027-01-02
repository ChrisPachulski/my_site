// What a visitor out there comes across: which piece of writing each figure and thing opens. The forecourt's are here; another
// district's are in its own file (districts/).
// A key is a CAST id, or a THINGS id or kind (plan.js); a value is a post's slug (src/lib/catalog.js). Everything
// that can be asked has an entry, and every slug is in the catalogue (tests/unit/village.test.mjs).
// The sign shows the post's own title and nothing else. No DOM and no three: node reads this too.
import { CATALOG } from '../../lib/catalog.js';
import { DISTRICTS } from './districts/index.js';

export const POSTS = {
  // The tavern: a card game after hours, a board by day.
  'tavern-table': 'every-card-owned',                                 // Grandline is "a card table and a deck box"
  'player-a': 'every-card-owned',
  'player-b': 'the-model-was-a-coin-flip',                            // a player whose guess is no better than chance
  watcher: 'the-answer-key-was-in-the-id',                            // the one who stands where the hands show; a judge that could see the answer
  'spare-table': 'zed-run-data-insights',                             // the table for a wager: odds and placings of horses that are not there
  // The smithy: old work cast again in another metal.
  smith: 'a-rosetta-in-reverse',                                      // "the same program, finished in new instructions"
  apprentice: 'infeasible-was-the-ai-giving-up',                      // told it cannot be done, and to keep pumping
  forge: 'the-gate-wins',                                             // Starforge, named for a forge that runs itself
  // The counting house.
  banker: 'math-correctness-first-mortgage-ops',                      // every figure comes off the abacus, none out of a head
  client: 'genesys-salesforce-id-reconciliation',                     // points at two records that ought to agree
  hoard: 'mtg-arbitrage-primer',                                      // what buying low and selling high left in the box
  // The bakery.
  oven: 'improve-while-i-sleep',                                      // the work done while the town is in bed
  loaves: 'one-link-to-run-the-house',                                // keeping a household fed; cut in quarters, never halves
  // The library and the shrine.
  scrolls: 'opinionated-obsidian-wiki',                               // a rack where each piece has to earn its place
  lectern: 'unprovable-competence',                                   // the paper the canon was read for
  shrine: 'not-found-beats-a-guess',                                  // the shrine of the ancestors
  olive: 'memory-hygiene-for-ai-work',                                // pruning, "the same way gardens need it"
  // The piazza.
  fountain: 'emerald-exchange-becomes-the-player',                    // one source, streaming to the whole house
  'bench-west': 'built-for-the-remote',                               // two seats before the stream: the tour from the couch
  'bench-east': 'emerald-exchange-household',                         // and the evening on the couch it was built for
  'stall-cream': 'inventory-acquisition-google-sheets',               // buying for a booth at an event
  'stall-red': 'card-kingdom-api-analysis',                           // one seller's buying price against its selling price
  'stall-violet': 'journeys-end-buying-support',                      // what a shop should stock
  cart: 'half-a-rejection-is-a-month',                                // a load held up at the way through
  brazier: 'my-computers-talk-behind-my-back',                        // beacon fires, one corner to the next
  amphora: 'bigquery-cost-and-structure',                             // storage: how it is laid out, and what keeping it costs
  'shop-sign': 'four-terminals-four-sounds',                          // hammer, coin, loaf, jar: how to tell four doors apart
  cypress: 'docs-said-yes-code-said-no',                              // Evergreen
  fork: 'adding-a-brain-to-a-fork',                                   // where the commit line forks
  sky: 'every-workspace-is-a-spaceship',                              // what flies over the whole town and sees who needs whom
};

const ALL = Object.assign({}, POSTS, ...DISTRICTS.map((d) => d.posts));
const BY_SLUG = new Map(CATALOG.map((p) => [p.slug, p]));
export const postOf = (key) => BY_SLUG.get(ALL[key]) ?? null;

// A title as its sign sets it: the words before and after its first colon, as the broadside in the room does
// (stations/writing.js). Magic: The Gathering is a name, not a break.
export function titled(post) {
  const i = post.title.search(/(?<!Magic): /);
  return i > 0 ? { short: post.title.slice(0, i), hook: post.title.slice(i + 2) } : { short: post.title, hook: null };
}

// Where a sign stands in the view, all of it inside the frame wherever the thing is looked at from. Everything is
// as wide or as high as it looks a metre away. at: the sign's foot over its thing, [right, up] of the view's middle;
// side: how far right of that it would stand; size: the card's width and height; half: half the view's.
// heads: whose head is near, { id, x, y, rx, ry, off } each, the middle and half the size: it lies on none of them. off: a
// little too far to matter, so it may stay on that one but goes to no place where it would be. Where one is in its place it goes over that head, or beside it, or as the last thing under it, whichever is the shortest way.
// kept: the way it had the last time, which it keeps till that leads nowhere or another is much shorter.
// Returns the foot's middle, what the card shrinks to in a view narrower than it is, and the way.
const EDGE = 0.04;                                                    // clear of the frame's sides
const HEAD = 0.459;                                                   // its head at most this far over the middle, clear of the page's nav; its foot no further under it, clear of the HUD
const GAP = 0.045;                                                    // between it and a head, where it goes
const LEAST = 0.015;                                                  // and where it is: less than GAP, or it would go to and fro
const STAY = 0.15;                                                    // how much shorter another way has to be
const TIGHT = 0.5;                                                    // and how much longer one counts that only just fits into the view: a step on and it would not
const UNDER = 0.3;                                                    // how much longer one that leads down counts: it lies on a body there
export function placeSign(at, side, size, half, heads = [], kept = null) {
  const k = Math.min(1, (half[0] - EDGE) / (size[0] / 2));
  const [wide, tall] = [(size[0] * k) / 2, size[1] * k];
  const right = Math.max(0, half[0] - EDGE - wide);
  const top = Math.min(HEAD, half[1] - EDGE);
  const own = { x: Math.min(right, Math.max(-right, at[0] + side)), y: Math.max(-top, Math.min(at[1], top - tall)) };
  // How much of the heads is under a card there, each taken this much bigger all round: nought is clear.
  const covers = (x, y, gap, stays) => heads.reduce((sum, h) => {
    if (stays && h.off) return sum;
    const over = Math.min(x + wide, h.x + h.rx + gap) - Math.max(x - wide, h.x - h.rx - gap);
    const up = Math.min(y + tall, h.y + h.ry + gap) - Math.max(y, h.y - h.ry - gap);
    return over > 1e-6 && up > 1e-6 ? sum + over * up : sum;
  }, 0);
  if ((kept ?? 'own') === 'own' && !covers(own.x, own.y, LEAST, true)) return { ...own, k, way: 'own' };
  const xs = [['', own.x], ...heads.flatMap((h) => [[h.id + ' right', h.x + h.rx + GAP + wide], [h.id + ' left', h.x - h.rx - GAP - wide]])].filter(([, x]) => Math.abs(x) <= right);
  const ys = [['', own.y], ...heads.flatMap((h) => [[h.id + ' over', h.y + h.ry + GAP], [h.id + ' under', h.y - h.ry - GAP - tall]])].filter(([, y]) => y >= -top && y <= top - tall);
  let best = null;
  for (const [a, x] of xs) for (const [b, y] of ys) {
    const way = [a, b].filter(Boolean).join(', ') || 'own';
    const on = covers(x, y, way === kept ? LEAST : GAP, way === kept);
    const room = Math.min(a ? right - Math.abs(x) : 1, b ? Math.min(y + top, top - tall - y) : 1);
    const long = Math.abs(x - own.x) + Math.abs(y - own.y) + (y < own.y ? UNDER : 0) + (way === kept ? -STAY : room < GAP ? TIGHT : 0);
    if (!best || on < best.on - 1e-9 || (on < best.on + 1e-9 && long < best.long)) best = { x, y, way, on, long };
  }
  return { x: best.x, y: best.y, k, way: best.way };
}
