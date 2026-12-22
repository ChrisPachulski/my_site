import { Fragment, useState, useLayoutEffect, useRef } from 'react';
import { grower } from '../../lib/growFrom.js';

/* A project's proof: thumbnails that open one at a time in a modal dialog (arrows step, Esc
   closes). The dialog grows out of the thumbnail and shrinks back into the one for the image it
   ended on. Images scale to fit their frame; nothing is cropped. */
export default function ScreenshotGallery({ shots, title }) {
  const [at, setAt] = useState(null);
  const boxRef = useRef(null);
  const listRef = useRef(null);
  const growRef = useRef(null);
  const closingRef = useRef(false);
  const thumbAt = (i) => listRef.current?.querySelectorAll('.shot')[i] ?? null;
  useLayoutEffect(() => {
    const d = boxRef.current;
    if (at === null || d.open) return;
    growRef.current ??= grower(d);
    closingRef.current = false;
    d.showModal();
    // The thumbnail has loaded this very file, so it is normally ready at once; a slow one gets a
    // moment out of sight, and then the dialog fades in instead of growing.
    const img = d.querySelector('figure img');
    const thumb = thumbAt(at)?.querySelector('img');
    if (img.complete) { growRef.current.open(thumb); return; }
    // Preserve the focused control while the image decodes so arrow keys work immediately.
    d.style.opacity = '0';
    Promise.race([img.decode().catch(() => {}), new Promise((go) => setTimeout(go, 150))]).then(() => {
      d.style.opacity = '';
      if (d.open && !closingRef.current) growRef.current.open(thumb);    // opening now would call off a close under way
    });
  }, [at]);
  const close = () => {
    closingRef.current = true;
    const thumb = thumbAt(at);
    if (!thumb || !growRef.current) { boxRef.current.close(); return; }
    thumb.scrollIntoView({ block: 'nearest', behavior: 'instant' });   // after stepping it can be off screen
    growRef.current.close(thumb.querySelector('img'));
  };
  const onClosed = () => {
    growRef.current?.clear();
    thumbAt(at)?.focus({ preventScroll: true });                       // the image it ended on, not the one it began with
    setAt(null);
  };
  const step = (n) => setAt((i) => (i + n + shots.length) % shots.length);
  const onKeyDown = (e) => {
    if (e.key === 'ArrowRight') { e.preventDefault(); e.stopPropagation(); step(1); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); e.stopPropagation(); step(-1); }
  };
  const s = at === null ? null : shots[at];
  // Lead row: the first image; when it is a portrait (a phone screen), the portraits that follow it
  // join it side by side, up to three.
  const lead = { n: 0, sum: 0 };
  for (const x of shots) {
    const a = (x.w && x.h) ? x.w / x.h : 1.6;
    if (lead.n === 3 || (lead.n && (a >= 0.9 || lead.sum >= 1.3))) break;
    lead.sum += a; lead.n += 1;
  }
  return (
    <div className="block shots">
      <h4>Proof <span className="count">({shots.length})</span></h4>
      {/* Justified rows: each image keeps its own shape (flex-grow and basis both scale with its
          aspect ratio, so a row shares one height) and nothing is cropped or letterboxed. The lead
          row is the first image, or the first few portrait ones side by side, shown large with
          captions; the rest are a gallery whose captions live in the dialog. */}
      <ul className="shot-grid" ref={listRef}>
        {shots.map((x, i) => {
          const a = (x.w && x.h) ? x.w / x.h : 1.6;
          const isLead = i < lead.n;
          return (
            <Fragment key={x.src}>
            {i === lead.n && <li className="shot-break" aria-hidden="true" />}
            <li
              className={isLead ? 'lead' : undefined}
              style={isLead
                ? { flex: `${a} 1 0`, maxWidth: `calc(${a / lead.sum} * min(100%, ${lead.sum} * var(--shot-lead-h)))` }
                : { flex: `${a} 1 calc(${a} * var(--shot-row-h))` }}
            >
              <button type="button" className="shot" style={{ aspectRatio: `${x.w || 16} / ${x.h || 10}` }} onClick={() => setAt(i)} aria-label={`Open image ${i + 1} of ${shots.length}: ${x.alt}`}>
                <img src={x.src} srcSet={x.preview ? `${x.preview} 1200w, ${x.src} ${x.w}w` : undefined}
                  sizes={x.preview ? (isLead ? '(max-width: 850px) 90vw, 800px' : '300px') : undefined} alt="" width={x.w} height={x.h} loading={isLead ? 'eager' : 'lazy'} decoding="async" />
              </button>
              {isLead && <p className="shot-cap">{x.caption}</p>}
            </li>
            </Fragment>
          );
        })}
        <li className="shot-fill" aria-hidden="true" />
      </ul>
      <dialog
        ref={boxRef}
        className="shot-box"
        aria-modal="true"
        aria-label={`${title}: images`}
        onClose={onClosed}
        onCancel={(e) => { e.preventDefault(); close(); }}
        onKeyDown={onKeyDown}
        onClick={(e) => { if (e.target === boxRef.current) close(); }}
      >
        {s && (
          <figure>
            <img src={s.src} alt={s.alt} />
            <figcaption><span className="shot-n">{at + 1} / {shots.length}</span>{s.caption}</figcaption>
          </figure>
        )}
        <div className="shot-nav">
          <button type="button" onClick={() => step(-1)} aria-label="Previous image">‹</button>
          <button type="button" onClick={() => step(1)} aria-label="Next image">›</button>
          <button type="button" onClick={close} aria-label="Close">×</button>
        </div>
      </dialog>
    </div>
  );
}
