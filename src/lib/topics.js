// Topics for the writing, one rule for the page's filter and the reading room's index boxes: a
// post's topic is the first tag in its `cats`; a tag that leads at least five posts is a topic of
// its own, most posts first, and every other post shares one last topic, id "other".
export const MIN_POSTS = 5;
export const firstTag = (post) => post.cats.split('·')[0].trim();
export const slugify = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

// [{ id, tags, posts }], in that order; every post in exactly one.
export function topics(posts) {
  const by = new Map();
  for (const p of posts) by.set(firstTag(p), [...(by.get(firstTag(p)) ?? []), p]);
  const groups = [...by].sort((a, b) => b[1].length - a[1].length);
  const own = groups.filter(([, list]) => list.length >= MIN_POSTS);
  const rest = groups.filter(([, list]) => list.length < MIN_POSTS);
  const out = own.map(([tag, list]) => ({ id: slugify(tag), tags: [tag], posts: list }));
  if (rest.length) out.push({ id: 'other', tags: rest.map(([tag]) => tag), posts: rest.flatMap(([, list]) => list) });
  return out;
}
