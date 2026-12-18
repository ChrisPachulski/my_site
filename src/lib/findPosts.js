// Finding a post by its words: the writing list's search and the 404's suggestions share one
// reading of a query. A post's words are its title, its tags and its address. A query word finds a
// post word that starts with it (so "pyth" finds Python), or one of five letters or more that it
// starts with ("starforged" finds Starforge), or, from five letters on, a word one typo away that
// is no shorter ("emrald" finds Emerald; "codex" does not find "code").
const STOP = new Set(['a', 'an', 'and', 'the', 'of', 'to', 'in', 'on', 'for', 'with', 'how', 'my', 'is', 'it', 'at', 'by', 'vs']);

export const words = (s) => (s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').match(/[a-z0-9]+/g) ?? [])
  .filter((w) => !STOP.has(w));

// One edit (insert, delete or substitute) at most between a and b.
function oneEdit(a, b) {
  if (Math.abs(a.length - b.length) > 1) return false;
  let i = 0;
  while (i < a.length && a[i] === b[i]) i++;
  if (a.length === b.length) return a.slice(i + 1) === b.slice(i + 1);
  return a.length > b.length ? a.slice(i + 1) === b.slice(i) : a.slice(i) === b.slice(i + 1);
}

// 3 for the same word, 2 for one that starts the other, 1 for a near miss, 0 for none.
function fit(q, w) {
  if (q === w) return 3;
  if (w.startsWith(q) || (w.length >= 5 && q.startsWith(w))) return 2;
  if (q.length >= 5 && w.length >= q.length && oneEdit(q, w)) return 1;
  return 0;
}

const cache = new WeakMap();
const postWords = (p) => {
  if (!cache.has(p)) cache.set(p, [...new Set(words(`${p.title} ${p.cats} ${p.slug.replace(/-/g, ' ')}`))]);
  return cache.get(p);
};
const best = (q, p) => Math.max(0, ...postWords(p).map((w) => fit(q, w)));

// The posts every query word finds, in their own order (newest first). An empty query keeps all.
export function filterPosts(posts, query) {
  const qs = words(query);
  return qs.length ? posts.filter((p) => qs.every((q) => best(q, p) > 0)) : posts;
}

// The posts any query word finds, closest first; ties keep the list's order.
export function rankPosts(posts, query) {
  const qs = words(query);
  return posts
    .map((p, i) => ({ p, i, score: qs.reduce((n, q) => n + best(q, p), 0) }))
    .filter((x) => x.score > 0)
    .sort((a, b) => b.score - a.score || a.i - b.i)
    .map((x) => x.p);
}
