import { useEffect, useMemo, useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { getAdjacent, getCachedBody, loadPostBody } from '../lib/blog.js';
import { articlePath } from '../lib/router.js';
import { relatedPosts } from '../lib/related.js';
import Films from './Films.jsx';
import { MIN_SECTIONS, WORDS_PER_MINUTE, isTimed, minutesOf, sectionsOf } from '../lib/toc.js';

function stripLeadingH1(body) {
  return body.replace(/^[\s\n]*#\s+[^\n]+\n+/, '');
}

// Wide tables scroll inside their own box instead of being clipped by the
// page's overflow-x: clip. Scrollers get tabIndex so keyboard users in
// browsers that do not focus scroll containers on their own can still scroll.
// node={undefined} keeps react-markdown's hast node off the DOM element.
const MD_COMPONENTS = {
  table: (props) => (
    <div className="table-scroll" tabIndex={0}><table {...props} node={undefined} /></div>
  ),
  pre: (props) => <pre tabIndex={0} {...props} node={undefined} />,
  img: (props) => <img loading="lazy" decoding="async" {...props} node={undefined} />,
};

// The same components, plus an id on each h2 so the contents rail can link to it. The id comes
// from the line the heading sits on, which sectionsOf read from the same markdown.
function withSectionIds(sections) {
  if (!sections.length) return MD_COMPONENTS;
  const idAt = new Map(sections.map((s) => [s.line, s.id]));
  return {
    ...MD_COMPONENTS,
    h2: ({ node, ...props }) => <h2 id={idAt.get(node?.position?.start.line)} {...props} />,
  };
}

// Where a reader is: the last section whose heading has passed a line near the top of the
// window, and the minutes left from that line to the end (the rest of that section by how far
// the line is through it, then every section after it). Before the first heading nothing is
// marked and nothing is left to count.
function useCurrentSection(sections, enabled) {
  const [where, setWhere] = useState({ current: null, left: null });
  useEffect(() => {
    if (!enabled) return undefined;
    const heads = sections.map((s) => document.getElementById(s.id));
    const end = heads[0]?.closest('.article-content');
    let frame = 0;
    const measure = () => {
      frame = 0;
      const line = Math.min(window.innerHeight * 0.3, 280);
      let at = -1;
      for (let i = 0; i < heads.length; i += 1) {
        if (!heads[i]) continue;
        if (heads[i].getBoundingClientRect().top > line) break;
        at = i;
      }
      if (at < 0) {
        setWhere((w) => (w.current === null ? w : { current: null, left: null }));
        return;
      }
      const top = heads[at].getBoundingClientRect().top;
      const next = heads[at + 1] ?? null;
      const bottom = next ? next.getBoundingClientRect().top : end?.getBoundingClientRect().bottom ?? top;
      const through = bottom > top ? Math.min(1, (line - top) / (bottom - top)) : 1;
      const words = sections[at].words * (1 - through)
        + sections.slice(at + 1).reduce((n, s) => n + s.words, 0);
      const left = Math.round(words / WORDS_PER_MINUTE);
      const current = sections[at].id;
      setWhere((w) => (w.current === current && w.left === left ? w : { current, left }));
    };
    const schedule = () => { if (!frame) frame = requestAnimationFrame(measure); };
    measure();
    window.addEventListener('scroll', schedule, { passive: true });
    window.addEventListener('resize', schedule);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener('scroll', schedule);
      window.removeEventListener('resize', schedule);
    };
  }, [sections, enabled]);
  return where;
}

// The rail beside a long article: its sections, the one being read marked. In a post of ten
// minutes or more each section shows its length, and once a section is being read the rail
// says how long is left. Shown by CSS only where the window has room for it beside the text
// (styles.css, .article-toc).
function Contents({ sections, current, left, timed }) {
  const listRef = useRef(null);
  // A rail taller than the window scrolls on its own; keep the marked section in its view
  // without scrolling the page (scrollIntoView would move the window too).
  useEffect(() => {
    const list = listRef.current;
    const link = current && list?.querySelector('[aria-current]');
    if (!link || list.scrollHeight <= list.clientHeight) return;
    const top = link.offsetTop - list.offsetTop;
    if (top < list.scrollTop || top + link.offsetHeight > list.scrollTop + list.clientHeight) {
      list.scrollTop = top - list.clientHeight / 3;
    }
  }, [current]);
  return (
    <nav className="article-toc" aria-labelledby="article-toc-label">
      <div id="article-toc-label" className="article-toc-label mono">Contents</div>
      <ol ref={listRef} className="article-toc-list">
        {sections.map((s) => (
          <li key={s.id}>
            <a href={`#${s.id}`} aria-current={s.id === current ? 'location' : undefined}>
              <span className="article-toc-text">{s.text}</span>
              {timed && <span className="article-toc-min mono">{minutesOf(s.words)}</span>}
            </a>
          </li>
        ))}
      </ol>
      {timed && left !== null && (
        <p className="article-toc-left mono">{left < 1 ? 'Under a minute left' : `${left} min left`}</p>
      )}
    </nav>
  );
}

// Beside the text from 1040px (styles.css, .article-more): posts near this one that the
// footer's Older and Newer links do not already offer (src/lib/related.js). Five are listed;
// CSS shows the fifth only on a window tall enough to hold it.
function KeepReading({ posts, onNav }) {
  if (!posts.length) return null;
  return (
    <aside className="article-more" aria-labelledby="article-more-label">
      <div id="article-more-label" className="article-more-label mono">Keep reading</div>
      <ul className="article-more-list">
        {posts.map((p) => (
          <li key={p.slug}>
            <a href={articlePath(p.slug)} className="article-more-link" onClick={(e) => onNav(e, articlePath(p.slug))}>
              <span className="article-more-title">{p.title}</span>
              <span className="article-more-meta mono">{p.date} · {p.read}</span>
            </a>
          </li>
        ))}
      </ul>
    </aside>
  );
}

// Italic Pivot Rule (DESIGN.md): exactly one operative word per headline is
// italicized and tinted plasma-violet. Each post may declare its `pivot` in
// catalog.js; if absent, fall back to the last word (still one word, never two).
function ItalicTitle({ title, pivot }) {
  const trimmed = title.trim();
  if (pivot) {
    const idx = trimmed.indexOf(pivot);
    if (idx >= 0) {
      return (
        <>
          {trimmed.slice(0, idx)}
          <em>{pivot}</em>
          {trimmed.slice(idx + pivot.length)}
        </>
      );
    }
  }
  const match = trimmed.match(/^(.*\s)?(\S+?)(\W*)$/);
  if (!match) return trimmed;
  const [, lead = '', last, tail = ''] = match;
  return (
    <>
      {lead}<em>{last}</em>{tail}
    </>
  );
}

export default function Article({ post, mode = 'page', onNavigate }) {
  const articleRef = useRef(null);
  const adjacent = getAdjacent(post.slug);
  // null = loading, '' = missing. main.jsx preloads the first article's body,
  // so the first render shows it at once instead of a "Loading…" swap.
  const [body, setBody] = useState(() => getCachedBody(post));
  // A new post resets the body during render (the cached one, or null = loading) instead of
  // in the effect below, so the previous post's body is never committed under the new title.
  const [bodySlug, setBodySlug] = useState(post.slug);
  if (bodySlug !== post.slug) {
    setBodySlug(post.slug);
    setBody(getCachedBody(post));
  }

  useEffect(() => {
    let cancelled = false;
    loadPostBody(post).then((b) => {
      if (!cancelled) setBody(b);
    }, () => {
      if (!cancelled) setBody(false);
    });
    return () => {
      cancelled = true;
    };
  }, [post]);

  const markdown = body ? stripLeadingH1(body) : '';
  const sections = useMemo(() => (mode === 'page' ? sectionsOf(markdown) : []), [markdown, mode]);
  const components = useMemo(() => withSectionIds(sections), [sections]);
  const hasRail = sections.length >= MIN_SECTIONS;
  const timed = hasRail && isTimed(post);
  const { current, left } = useCurrentSection(sections, hasRail);
  const more = useMemo(() => (mode === 'page' ? relatedPosts(post) : []), [post, mode]);

  useEffect(() => {
    if (mode === 'page' && articleRef.current) {
      articleRef.current.focus({ preventScroll: true });
    }
  }, [post.slug, mode]);

  const handleNav = (e, path) => {
    if (!onNavigate || e.metaKey || e.ctrlKey || e.shiftKey || e.button > 0) return;
    e.preventDefault();
    onNavigate(path);
  };

  return (
    <article
      ref={articleRef}
      className={`article-doc article-doc--${mode}${hasRail ? ' has-toc' : ''}`}
      tabIndex={-1}
      aria-labelledby="article-title"
    >
      <header className="article-head">
        <a
          href="/#writing"
          className="article-back mono"
          onClick={(e) => handleNav(e, '/#writing')}
        >
          <span className="back-arrow" aria-hidden="true">←</span> writing
        </a>
        <div className="article-eyebrow mono">Field Notes</div>
        <h1 id="article-title" className="article-title">
          <ItalicTitle title={post.title} pivot={post.pivot} />
        </h1>
        <div className="article-meta">
          <span className="article-chip mono">{post.date}</span>
          <span className="article-chip mono">{post.read}</span>
          <span className="article-chip mono">{post.cats}</span>
        </div>
        <Films key={post.slug} slug={post.slug} />
      </header>

      {post.stamp && (
        <aside className="article-addendum" aria-label="Author's note">
          <span className="article-addendum-label mono">// {post.stamp}</span>
          <p>
            <strong>Written on paternity leave.</strong> New baby, strange hours, and, oddly,
            more time to build and write these up than usual. That's the stamp. Normal
            time-scarcity resumes shortly.
          </p>
        </aside>
      )}

      {hasRail && <Contents sections={sections} current={current} left={left} timed={timed} />}

      <div className="article-content" aria-busy={body === null || undefined}>
        {body === null ? (
          <p className="dim">Loading…</p>
        ) : body ? (
          <ReactMarkdown remarkPlugins={[remarkGfm]} components={components}>{markdown}</ReactMarkdown>
        ) : (
          <p role="alert">This article couldn’t load. <a href={articlePath(post.slug)}>Open the saved page</a></p>
        )}
      </div>

      <KeepReading posts={more} onNav={handleNav} />

      <footer className="article-foot">
        <a
          href="/#writing"
          className="article-foot-back mono"
          onClick={(e) => handleNav(e, '/#writing')}
        >
          <span aria-hidden="true">←</span> all field notes
        </a>
        <div className="article-adjacent">
          {adjacent.prev && (
            <a
              href={articlePath(adjacent.prev.slug)}
              className="article-adj"
              onClick={(e) => handleNav(e, articlePath(adjacent.prev.slug))}
            >
              <span className="article-adj-label mono">Older</span>
              <span className="article-adj-title">{adjacent.prev.title}</span>
            </a>
          )}
          {adjacent.next && (
            <a
              href={articlePath(adjacent.next.slug)}
              className="article-adj article-adj-next"
              onClick={(e) => handleNav(e, articlePath(adjacent.next.slug))}
            >
              <span className="article-adj-label mono">Newer</span>
              <span className="article-adj-title">{adjacent.next.title}</span>
            </a>
          )}
        </div>
      </footer>
    </article>
  );
}
