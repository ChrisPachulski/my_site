import { useEffect, useId, useLayoutEffect, useRef, useState } from 'react';

/* Searching the writing (lib/findPosts.js has the rule). At rest it is one quiet line, "Search 59
   posts"; a click unrolls the field out of its own magnifier (find.css), and the input has focus
   at once. Escape clears it and rolls it back up; a field with words in it stays open when focus
   leaves. The 404 page shows it open from the start (fixed). The count rolls digit by digit to the
   number of posts that match, and a status line tells a screen reader the same once typing pauses. */

// One clipped column of 0-9 per digit, moved in whole line heights; the real number is the
// caller's to give assistive tech.
export function Odometer({ value }) {
  const digits = String(value).split('');
  return (
    <span className="odo" aria-hidden="true">
      {digits.map((d, i) => {
        const place = digits.length - i;                                     // the ones column leads
        return (
          <span key={place} className="odo-col" style={{ '--d': d, '--place': place }}>
            <span className="odo-strip">{'0123456789'.split('').map((n) => <span key={n}>{n}</span>)}</span>
          </span>
        );
      })}
    </span>
  );
}

const Glass = () => (
  <svg className="post-search-glass" viewBox="0 0 16 16" aria-hidden="true">
    <circle cx="7" cy="7" r="4.6" /><path d="M10.4 10.4 14 14" />
  </svg>
);

export default function PostSearch({ query, onQuery, count, total, scope = null, fixed = false, hidden = false, label = 'Search posts' }) {
  const [opened, setOpened] = useState(false);
  const open = fixed || opened || query !== '';
  const inputRef = useRef(null);
  const toggleRef = useRef(null);
  const focusNext = useRef(null);                                           // 'input' or 'toggle', after the class lands
  const id = useId();
  // What the status line last said, and for which count: it says nothing while the list shows another
  // number, so a reader who reaches it mid-change never hears a stale count.
  const [said, setSaid] = useState({ count: -1, text: '' });

  useLayoutEffect(() => {
    const to = focusNext.current;
    focusNext.current = null;
    if (to === 'input') inputRef.current?.focus({ preventScroll: true });
    else if (to === 'toggle') toggleRef.current?.focus({ preventScroll: true });
  }, [open]);

  useEffect(() => {
    if (!query) return undefined;
    const t = setTimeout(() => setSaid({ count, text: count === 1 ? '1 post matches' : `${count} posts match` }), 450);
    return () => clearTimeout(t);
  }, [query, count]);

  const unroll = () => {
    focusNext.current = 'input';
    if (open) inputRef.current?.focus({ preventScroll: true });
    else setOpened(true);
  };
  const rollUp = () => {
    onQuery('');
    if (fixed) { inputRef.current?.focus({ preventScroll: true }); return; }
    focusNext.current = 'toggle';
    setOpened(false);
  };
  const what = scope ? `Search ${scope} posts` : 'Search by title, tag or year';

  return (
    <div className={`post-search${open ? ' open' : ''}${fixed ? ' fixed' : ''}`} hidden={hidden} role="search" aria-label={label}>
      {!fixed && (
        <button
          ref={toggleRef}
          type="button"
          className="post-search-toggle"
          aria-expanded={open}
          aria-controls={id}
          tabIndex={open ? -1 : 0}
          onClick={unroll}
        >
          <Glass />
          <span className="post-search-hint">{what}</span>
        </button>
      )}
      <div className="post-search-field" id={id}>
        <Glass />
        <input
          ref={inputRef}
          type="search"
          inputMode="search"
          enterKeyHint="search"
          autoComplete="off"
          spellCheck="false"
          aria-label={what}
          placeholder={scope ? `${scope} posts, by title or tag` : 'Title, tag or year'}
          value={query}
          tabIndex={open ? 0 : -1}
          onChange={(e) => onQuery(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); rollUp(); } }}
          onBlur={(e) => { if (!fixed && !query && !e.currentTarget.closest('.post-search').contains(e.relatedTarget)) setOpened(false); }}
        />
        <span className="post-search-count" aria-hidden="true">
          <Odometer value={count} /><span className="post-search-of">/{total}</span>
        </span>
        {(!fixed || query) && (
          <button type="button" className="post-search-close" tabIndex={open ? 0 : -1} aria-label={fixed ? 'Clear search' : 'Close search'} onClick={rollUp}>
            <span aria-hidden="true">×</span>
          </button>
        )}
      </div>
      <div className="theme-switch-sr" role="status" aria-live="polite">{query && said.count === count ? said.text : ''}</div>
    </div>
  );
}
