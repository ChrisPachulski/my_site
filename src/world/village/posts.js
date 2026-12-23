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
  library: 'the-canon-was-the-scaffolding',                           // 298 works on the shelves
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
// Returns the foot's middle, and what the card shrinks to in a view narrower than it is.
const EDGE = 0.04;                                                    // clear of the frame's sides
const HEAD = 0.459;                                                   // its head at most this far over the middle, clear of the page's nav; its foot no further under it, clear of the HUD
export function placeSign(at, side, size, half) {
  const k = Math.min(1, (half[0] - EDGE) / (size[0] / 2));
  const x = Math.max(0, half[0] - EDGE - (size[0] * k) / 2);
  const y = Math.min(HEAD, half[1] - EDGE);
  return { x: Math.min(x, Math.max(-x, at[0] + side)), y: Math.max(-y, Math.min(at[1], y - size[1] * k)), k };
}
