import { useLayoutEffect, useRef, useState } from 'react';
import { POSTS } from '../lib/blog.js';
import { articlePath } from '../lib/router.js';
import { rankPosts, words } from '../lib/findPosts.js';
import { capture, play } from '../lib/flip.js';
import MagicShowcaseCard from './MagicShowcaseCard.jsx';
import PostSearch from './PostSearch.jsx';
import './find.css';

// The address that missed is the best clue to what the visitor wanted: its words open the search,
// and the posts closest to them are the suggestions. With no words that find anything (or no
// script, as the prerendered page has) the suggestions are the three newest posts.
const SHOW = 5;

export default function NotFound({ onNavigate, slug = '' }) {
  const [fromAddress] = useState(() => {
    try { return words(decodeURIComponent(slug)).join(' '); }
    catch { return ''; }
  });
  const [query, setQuery] = useState(fromAddress);
  const ranked = query.trim() ? rankPosts(POSTS, query) : [];
  const found = ranked.length > 0;
  const rows = found ? ranked.slice(0, SHOW) : POSTS.slice(0, 3);
  // The suggestions move as the words change (lib/flip.js), the field staying where it is.
  const listRef = useRef(null);
  const findRef = useRef(null);
  const flipRef = useRef(null);
  const onQuery = (q) => {
    flipRef.current = capture(listRef.current, { keep: findRef.current, key: (el) => el.getAttribute('href'), leap: 0.4 });
    setQuery(q);
  };
  useLayoutEffect(() => { play(flipRef.current); flipRef.current = null; }, [query]);
  const handle = (e, path) => {
    if (!onNavigate || e.metaKey || e.ctrlKey || e.shiftKey || e.button > 0) return;
    e.preventDefault();
    onNavigate(path);
  };
  return (
    <article className="article-doc article-doc--notfound" tabIndex={-1}>
      <header className="article-head">
        <a
          href="/#writing"
          className="article-back mono"
          onClick={(e) => handle(e, '/#writing')}
        >
          <span className="back-arrow" aria-hidden="true">←</span> writing
        </a>
        <div className="article-eyebrow mono">404</div>
        <h1 className="article-title">
          No such <em>page.</em>
        </h1>
        <p className="article-lede dim">
          Either it moved, the slug got rewritten, or it never existed in the first place.
          {found ? ' These come closest to the words in the address.' : ' Try one of these instead.'}
        </p>
      </header>
      {/* Showcase card — empty-outline magic card stands in for the missing
          "field note". Auto-plays the full foil-sweep + flip + gem-pulse
          sequence once when scrolled into view; click to replay. */}
      <div style={{ display: 'flex', justifyContent: 'center', margin: '8px 0 32px' }}>
        <MagicShowcaseCard />
      </div>
      <div className="notfound-find" ref={findRef}>
        <PostSearch fixed query={query} onQuery={onQuery} count={ranked.length} total={POSTS.length} label="Search the writing" />
        <p className="notfound-says mono" aria-hidden="true">
          {!found ? (query.trim() ? 'no match · the newest three' : 'the newest three')
            : query === fromAddress ? 'closest to the address' : 'closest first'}
        </p>
      </div>
      <div className="notfound-suggest" ref={listRef}>
        {rows.map(p => (
          <a
            key={p.slug}
            href={articlePath(p.slug)}
            className="notfound-row"
            onClick={(e) => handle(e, articlePath(p.slug))}
          >
            <span className="notfound-meta mono">{p.date} · {p.read}</span>
            <span className="notfound-title">{p.title}</span>
            <span className="notfound-arrow" aria-hidden="true">→</span>
          </a>
        ))}
      </div>
    </article>
  );
}
