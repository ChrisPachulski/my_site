import { useRef, useEffect, useLayoutEffect, useCallback } from 'react';
import { grower, takeOrigin } from '../lib/growPanel.js';
import Article from '../components/Article.jsx';

export default function ArticleModal({ post, onClose, navigate }) {
  const backdropRef = useRef(null);
  const dialogRef = useRef(null);
  const lastFocus = useRef(null);
  const growRef = useRef(null);
  // Escape, the close button and a click outside fold the reader back into its tile first
  // (lib/growPanel.js); the browser's Back closes it at once.
  const close = useCallback(() => {
    if (growRef.current) growRef.current.close(onClose);
    else onClose();
  }, [onClose]);

  // Before the first paint: the reader starts on the tile that opened it, when there is one.
  useLayoutEffect(() => {
    const g = grower(dialogRef.current, backdropRef.current);
    growRef.current = g;
    g.open(takeOrigin(post.slug));
    return () => { g.cancel(); growRef.current = null; };
  }, [post.slug]);

  useEffect(() => {
    lastFocus.current = document.activeElement;
    document.body.style.overflow = 'hidden';
    // aria-modal alone does not stop Tab: make the page behind the dialog
    // (its siblings in #root: nav and main) inert while it is open.
    const backdrop = backdropRef.current;
    const behind = [...backdrop.parentElement.children].filter((el) => el !== backdrop);
    behind.forEach((el) => { el.inert = true; });
    const onKey = (e) => { if (e.key === 'Escape') close(); };
    window.addEventListener('keydown', onKey);
    if (dialogRef.current) dialogRef.current.focus({ preventScroll: true });
    return () => {
      window.removeEventListener('keydown', onKey);
      document.body.style.overflow = '';
      behind.forEach((el) => { el.inert = false; });
      if (lastFocus.current && typeof lastFocus.current.focus === 'function') {
        lastFocus.current.focus({ preventScroll: true });
      }
    };
  }, [close]);

  return (
    <div
      ref={backdropRef}
      className="article-modal-backdrop"
      onClick={close}
      role="presentation"
    >
      <div
        className="article-modal-panel"
        ref={dialogRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby="article-title"
        tabIndex={-1}
        onClick={e => e.stopPropagation()}
      >
        <button
          className="article-modal-close"
          type="button"
          onClick={close}
          aria-label="Close article"
        >
          <span aria-hidden="true">×</span>
        </button>
        <Article post={post} mode="modal" onNavigate={navigate} />
      </div>
    </div>
  );
}
