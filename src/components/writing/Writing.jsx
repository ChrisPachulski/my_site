import { Fragment, useState, useEffect, useLayoutEffect, useRef, useSyncExternalStore } from 'react';
import { flushSync } from 'react-dom';
import { POSTS } from '../../lib/blog.js';
import ResearchLoopCard from '../featured/ResearchLoopCard.jsx';
import EmeraldExchangeCard from '../featured/EmeraldExchangeCard.jsx';
import AutoloopCard from '../featured/AutoloopCard.jsx';
import cardLinkProps from '../featured/cardLink.js';
import { FEATURED_SLUGS, WRITING } from '../../content/site.js';
import { topics, firstTag } from '../../lib/topics.js';
import useGlide from '../../lib/useGlide.js';
import { capture, play } from '../../lib/flip.js';
import { filterPosts } from '../../lib/findPosts.js';
import PostSearch from '../PostSearch.jsx';
import { emit } from '../../world/bridge.js';
import { ChapterHead } from '../Chapter.jsx';
import ReadingPaths from '../ReadingPaths.jsx';
import EvergreenCard from '../featured/EvergreenCard.jsx';
import '../find.css';
import '../topic-filter.css';

/* One post in the archive: its month, title, tags and length on one line, a real link. */
function PostRow({ a, onOpen, shut }) {
  return (
    <a className="post-row" data-shut={shut || undefined} {...cardLinkProps(a.slug, onOpen)}>
      <span className="post-mon">{a.date.split(' ')[0]}</span>
      <div className="post-main">
        <h4 className="post-title">{a.title}</h4>
        <div className="post-cats">{a.cats}{a.stamp && <span className="post-stamp" aria-hidden="true">{a.stamp}</span>}</div>
      </div>
      <span className="post-read">{a.read}</span>
    </a>
  );
}

// The archive opens on its newest years, until they hold this many posts; the older years show
// their counts and open on a press (or from the year chart).
const ROW_CAP = 12;

const FEATURED = {
  'the-gate-wins':                  AutoloopCard,
  'autonomous-research-loop':       ResearchLoopCard,
  'the-answer-key-was-in-the-id':   EvergreenCard,
  'built-for-the-remote':           EmeraldExchangeCard,
};
// The featured slugs are data (FEATURED_SLUGS, which the room reads too); this map only pairs each
// with its card. Fail the build, not the page, if the two lists drift apart.
if (Object.keys(FEATURED).join() !== FEATURED_SLUGS.join()) {
  throw new Error('Writing: FEATURED cards (' + Object.keys(FEATURED).join(', ') + ') do not match FEATURED_SLUGS (' + FEATURED_SLUGS.join(', ') + ') in src/content/site.js');
}

// The topic filter (src/lib/topics.js, the reading room's rule). The URL's ?topic= is its state,
// so a filtered view can be linked; the server render and JavaScript-off show every post, and
// the filter itself appears only once the page has hydrated.
const TOPICS = topics(POSTS);
const TOPIC_OF = new Map(TOPICS.flatMap((tp) => tp.posts.map((p) => [p.slug, tp.id])));
const topicSubs = new Set();
const watchTopic = (fn) => {
  topicSubs.add(fn);
  window.addEventListener('popstate', fn);
  return () => { topicSubs.delete(fn); window.removeEventListener('popstate', fn); };
};
const readTopic = () => {
  const id = new URLSearchParams(window.location.search).get('topic');
  return TOPICS.some((tp) => tp.id === id) ? id : null;
};
const noTopic = () => null;
const chipLabel = (tp) => (tp.id === 'other' ? 'Other topics' : firstTag(tp.posts[0]));
const chooseTopic = (id) => {
  const url = new URL(window.location.href);
  if (id) url.searchParams.set('topic', id);
  else url.searchParams.delete('topic');
  window.history.replaceState(window.history.state, '', url);
  topicSubs.forEach((fn) => fn());
};
const noop = () => () => {};
const postOf = (e) => e.target.closest?.('a[href^="/writing/"]')?.getAttribute('href').split('/')[2] ?? null;

// The archive's years, newest first, with the empty ones between (the chart shows the gaps).
const yearOf = (p) => Number(p.date.slice(-4));
const YEARS = (() => {
  const ys = POSTS.map(yearOf);
  return Array.from({ length: Math.max(...ys) - Math.min(...ys) + 1 }, (_, i) => Math.max(...ys) - i);
})();
const PER_YEAR = new Map(YEARS.map((y) => [y, POSTS.filter((p) => yearOf(p) === y).length]));
const MOST = Math.max(...PER_YEAR.values());
const OPEN_YEARS = (() => {
  const open = new Set();
  let n = 0;
  for (const y of YEARS) {
    if (n >= ROW_CAP) break;
    open.add(y);
    n += POSTS.filter((p) => yearOf(p) === y && !FEATURED[p.slug]).length;
  }
  return open;
})();
const plural = (n, one) => `${n} ${one}${n === 1 ? '' : 's'}`;
// The archive's count line: the posts it lists, said as the rest when tiles lead above it.
const archiveLine = (n, tiles, filtering) => {
  if (!filtering) return tiles ? `${n} more posts` : plural(n, 'post');
  const m = n === 1 ? 'match' : 'matches';
  return tiles ? `${n} more ${m}` : `${n} ${m}`;
};

/* The archive's shape: one bar per year, 2017 on the left, its height the year's posts. The part
   the topic in view keeps is filled; the rest stays as an outline. A bar is a link to its year. */
function YearChart({ counts, onYear }) {
  const years = [...YEARS].reverse();
  return (
    <nav className="year-chart" aria-label="Posts by year">
      <ol>
        {years.map((y) => {
          const all = PER_YEAR.get(y);
          const n = counts.get(y) ?? 0;
          const bar = (
            <>
              <span className="yc-n">{n}<span className="theme-switch-sr">{n === 1 ? ' post in ' : ' posts in '}</span></span>
              <span className="yc-bar" style={{ '--all': all / MOST, '--n': n / MOST }} aria-hidden="true"><span /></span>
              <span className="yc-y"><span className="yc-century">{String(y).slice(0, -2)}</span>{String(y).slice(-2)}</span>
            </>
          );
          return (
            <li key={y} data-empty={all === 0 || undefined}>
              {n > 0
                ? <a href={`#writing-${y}`} onClick={(e) => onYear(e, y)}>{bar}</a>
                : <span>{bar}</span>}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}

export function Writing({ onArticleOpen }) {
  const openInFlow = (slug) => {
    if (onArticleOpen) onArticleOpen(slug);
  };
  const topic = useSyncExternalStore(watchTopic, readTopic, noTopic);
  const hydrated = useSyncExternalStore(noop, () => true, () => false);
  useEffect(() => { emit('writing', { topic }); }, [topic]);
  const inTopic = topic ? POSTS.filter((p) => TOPIC_OF.get(p.slug) === topic) : POSTS;
  // The search narrows the topic in view (lib/findPosts.js), featured tiles and archive alike; with
  // words in it every matching year opens.
  const [query, setQuery] = useState('');
  const shown = filterPosts(inTopic, query);
  // Years the visitor has opened. A topic or a search shows every year it matches. The rows of a
  // shut year stay in the markup and are hidden only while script runs (wayfinding.css), so a
  // reader without JavaScript and a crawler get every post.
  const [opened, setOpened] = useState(() => new Set());
  const filtering = topic !== null || query.trim() !== '';
  const isShut = (y) => !filtering && !OPEN_YEARS.has(y) && !opened.has(y);
  const featRef = useRef(null);
  const gridRef = useRef(null);
  const glide = useGlide(topic);
  // A topic, a search or a year moves the tiles and the archive (lib/flip.js): posts that stay
  // glide to their new places and the rest rise in, and the chip, field or year in use stays where
  // it is on screen. A keystroke during a move carries on from the frame it interrupts. Back and
  // forward (popstate) land at once.
  const flipRef = useRef(null);
  const searchRef = useRef(null);
  const postKey = (el) => el.getAttribute('href') ?? el.dataset.flip ?? null;
  const moveFrom = (keep) => {
    flipRef.current = [featRef.current, gridRef.current].map((root) => capture(root, { keep, key: postKey, leap: 0.4 }));
  };
  const pickTopic = (id, keep) => {
    if (topic === id) return;
    moveFrom(keep);
    chooseTopic(id);
  };
  const onQuery = (q) => {
    if (q === query) return;
    moveFrom(searchRef.current);
    setQuery(q);
  };
  useLayoutEffect(() => { flipRef.current?.forEach(play); flipRef.current = null; }, [topic, opened, query]);
  const toggleYear = (e, y) => {
    moveFrom(e.currentTarget);
    setOpened((s) => { const n = new Set(s); if (n.has(y)) n.delete(y); else n.add(y); return n; });
  };
  // A bar opens its year if it is shut, then the page goes to it (CSS scroll-behavior, so reduced
  // motion lands at once).
  const goYear = (e, y) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button > 0) return;
    e.preventDefault();
    if (isShut(y)) flushSync(() => setOpened((s) => new Set(s).add(y)));
    const head = document.getElementById(`writing-${y}`) ?? featRef.current;   // a year whose matches are all tiles
    head?.scrollIntoView({ block: 'start' });
    head?.querySelector('button')?.focus({ preventScroll: true });
  };
  // The featured tiles lead; the archive lists the rest, so no post is shown twice. The chart
  // counts every post in view, tiles included.
  const featured = shown.filter((p) => FEATURED[p.slug]);
  const archived = shown.filter((p) => !FEATURED[p.slug]);
  const counts = new Map(YEARS.map((y) => [y, shown.filter((p) => yearOf(p) === y).length]));
  const topicName = topic && topic !== 'other' ? chipLabel(TOPICS.find((tp) => tp.id === topic)) : null;
  const chips = [{ id: null, label: 'All posts', n: POSTS.length }, ...TOPICS.map((tp) => ({ id: tp.id, label: chipLabel(tp), n: tp.posts.length }))];
  const hoverProps = {
    onMouseOver: (e) => emit('writing', { hover: postOf(e) }),
    onMouseLeave: () => emit('writing', { hover: null }),
    onFocus: (e) => emit('writing', { hover: postOf(e) }),
    onBlur: () => emit('writing', { hover: null }),
  };
  return (
    <section id="writing" className="flow">
      <div className="wrap">
        <ChapterHead id="writing">
          {WRITING.headline.before}<em>{WRITING.headline.pivot}</em>
        </ChapterHead>
        <div style={{ maxWidth: 720, marginBottom: 40 }}>
          <p className="dim reveal section-lede wide" data-delay="1">
            {WRITING.lede}
          </p>
        </div>
        <ReadingPaths onOpen={openInFlow} />
        <div ref={searchRef}>
          <PostSearch
            hidden={!hydrated}
            query={query}
            onQuery={onQuery}
            count={shown.length}
            total={inTopic.length}
            scope={topicName}
            label="Search the writing"
          />
        </div>
        <div className="projects-tabs topic-filter" role="group" aria-label="Filter posts by topic" hidden={!hydrated}>
          <span ref={glide} className="glide" aria-hidden="true" />
          {chips.map((ch) => (
            <button
              key={ch.label}
              type="button"
              aria-pressed={topic === ch.id}
              aria-controls="writing-posts"
              className={topic === ch.id ? 'active' : ''}
              onClick={(e) => pickTopic(ch.id, e.currentTarget)}
            >
              {ch.label} <span className="count">({ch.n})</span>
            </button>
          ))}
        </div>
        {featured.length > 0 && (
          <div ref={featRef} className="writing-featured reveal" data-delay="1" {...hoverProps}>
            {featured.map((a) => {
              const Card = FEATURED[a.slug];
              return <Card key={a.slug} a={a} onOpen={openInFlow} />;
            })}
          </div>
        )}
        {shown.length === 0 && (
          <div className="writing-none">
            <p>No {topicName ? `${topicName} post` : 'post'} matches <q>{query.trim()}</q>.</p>
            <div className="writing-none-ways">
              {topic && filterPosts(POSTS, query).length > 0 && (
                <button type="button" className="btn mono" onClick={(e) => pickTopic(null, e.currentTarget)}>
                  Search all {POSTS.length} posts <span aria-hidden="true">→</span>
                </button>
              )}
              <button type="button" className="btn mono" onClick={() => onQuery('')}>Clear the search</button>
            </div>
          </div>
        )}
        <div className="archive reveal" data-delay="2" hidden={shown.length === 0}>
          <div className="archive-head">
            <h3 className="archive-title">The archive <span>{archiveLine(archived.length, featured.length, filtering)}, {YEARS.at(-1)} to {YEARS[0]}</span></h3>
            <YearChart counts={counts} onYear={goYear} />
          </div>
          <div ref={gridRef} className="writing-list" id="writing-posts" {...hoverProps}>
            {YEARS.map((y) => {
              const posts = archived.filter((p) => yearOf(p) === y);
              if (!posts.length) return null;
              const shut = isShut(y);
              const canShut = !filtering && !OPEN_YEARS.has(y);
              const head = (
                <>
                  <span className="ay-y">{y}</span>
                  <span className="ay-n">{plural(posts.length, 'post')}</span>
                </>
              );
              return (
                <Fragment key={y}>
                  <h3 className="archive-year" id={`writing-${y}`} data-flip={`y:${y}`} data-shut={shut || undefined}>
                    {hydrated && canShut
                      ? <button type="button" aria-expanded={!shut} onClick={(e) => toggleYear(e, y)}>{head}<span className="ay-act" aria-hidden="true">{shut ? 'Show' : 'Hide'}</span></button>
                      : head}
                  </h3>
                  {posts.map((a) => <PostRow key={a.slug} a={a} onOpen={openInFlow} shut={shut} />)}
                </Fragment>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
}
