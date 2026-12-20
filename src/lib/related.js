// "Keep reading" beside an article (Article.jsx) and on its prerendered page
// (scripts/prerender-writing.mjs): the posts nearest this one, leaving out the
// post itself and the older and newer posts its footer already links. Nearest
// means an editorial follow-up first, then most tags in common, then the same topic (topics.js), then the most
// title words in common, then the closest date.
import { paths } from '../content/reading.js';
import { CATALOG } from './catalog.js';
import { topics } from './topics.js';
import { words } from './findPosts.js';

const followUps = new Map([
  ...paths.map(([, first, , next]) => [first, next]),
  ['docs-said-yes-code-said-no', 'the-answer-key-was-in-the-id'],
  ['improve-while-i-sleep', 'the-gate-wins'],
]);

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const monthOf = (p) => {
  const [m, y] = String(p.date).split(/\s+/);
  return Number(y) * 12 + Math.max(0, MONTHS.indexOf(m));
};
const tagsOf = (p) => new Set(p.cats.split('·').map((t) => t.trim().toLowerCase()).filter(Boolean));
// Words too common in these titles to say two posts are alike.
const COMMON = new Set(['from', 'into', 'over', 'what', 'when', 'why', 'your', 'that', 'this', 'about', 'using', 'building', 'advanced', 'data', 'one', 'two', 'four', 'five']);
const titleWords = (p) => new Set(words(`${p.title} ${p.cats}`).filter((w) => w.length > 1 && !COMMON.has(w)));
const TOPIC_OF = new Map(topics(CATALOG).flatMap((tp) => tp.posts.map((p) => [p.slug, tp.id])));
const shared = (a, b) => [...a].filter((x) => b.has(x)).length;

// Four show on most windows; the fifth only where the window is tall enough (styles.css).
export const KEEP_READING = 5;

export function relatedPosts(post, n = KEEP_READING) {
  const i = CATALOG.findIndex((p) => p.slug === post.slug);
  const skip = new Set([post.slug]);
  if (i >= 0) {
    if (CATALOG[i + 1]) skip.add(CATALOG[i + 1].slug);
    if (i > 0) skip.add(CATALOG[i - 1].slug);
  }
  const tags = tagsOf(post);
  const title = titleWords(post);
  const topic = TOPIC_OF.get(post.slug);
  const when = monthOf(post);
  return CATALOG
    .filter((p) => !skip.has(p.slug))
    .map((p, order) => ({
      p,
      order,
      followUp: Number(followUps.get(post.slug) === p.slug),
      tags: shared(tags, tagsOf(p)),
      topic: topic && topic !== 'other' && TOPIC_OF.get(p.slug) === topic ? 1 : 0,
      title: shared(title, titleWords(p)),
      gap: Math.abs(monthOf(p) - when),
    }))
    .sort((a, b) => b.followUp - a.followUp || b.tags - a.tags || b.topic - a.topic || b.title - a.title || a.gap - b.gap || a.order - b.order)
    .slice(0, n)
    .map((x) => x.p);
}
