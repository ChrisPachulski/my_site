import { useEffect, useRef, useState } from 'react';
import usePrefersReducedMotion from './usePrefersReducedMotion.js';
import useOnScreen from './useOnScreen.js';
import cardLinkProps from './cardLink.js';
import './featured.css';

const NOW_PLAYING_ITEMS = [
  'S04E08 · Better Call Saul',
  'The Thing (1982)',
  'Cowboy Bebop · Session #22',
  'Blade Runner 2049',
  'Chef\'s Table · Vol. IX',
];

const CHIPS = ['4K', 'HDR', 'DOLBY', 'USENET'];

export default function AtHomeMediaCard({ a, onOpen }) {
  const reduced = usePrefersReducedMotion();
  const [hover, setHover] = useState(false);
  const [marqueeIdx, setMarqueeIdx] = useState(0);
  const [progress, setProgress] = useState(0.32);
  const cardRef = useRef(null);
  const onScreen = useOnScreen(cardRef);
  const paused = reduced || hover || !onScreen;

  useEffect(() => {
    if (paused) return;
    const id = setInterval(() => {
      setMarqueeIdx((i) => (i + 1) % NOW_PLAYING_ITEMS.length);
    }, 3400);
    return () => clearInterval(id);
  }, [paused]);

  useEffect(() => {
    if (paused) return;
    const id = setInterval(() => {
      setProgress((p) => {
        const next = p + 0.015;
        return next >= 0.95 ? 0.1 : next;
      });
    }, 600);
    return () => clearInterval(id);
  }, [paused]);

  return (
    <a
      ref={cardRef}
      className={`featured-tile featured at-home-media-card${hover ? ' is-hover' : ''}`}
      aria-label={`Read: ${a.title}`}
      {...cardLinkProps(a.slug, onOpen)}
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
      data-accent-override="amber"
    >
      <div className="flair-bg">
        <div className="vignette" />
      </div>

      <div className="play-overlay" aria-hidden="true">
        <svg viewBox="0 0 40 39" focusable="false">
          <path d="M2 2 L38 19.5 L2 37 Z" fill="currentColor" stroke="currentColor" strokeWidth="4" strokeLinejoin="round" />
        </svg>
      </div>

      <div className="badge">HOME THEATER · S01E11</div>
      <div className="cats">{a.cats}</div>
      <h3 className="amh-title" data-text={a.title}>{a.title}</h3>

      <div className="now-playing" aria-hidden="true">
        <span className="np-label">NOW PLAYING</span>
        <span className="np-current">{NOW_PLAYING_ITEMS[marqueeIdx]}</span>
      </div>

      <div className="progress-row" aria-hidden="true">
        <div className="progress-bar"><div className="progress-fill" style={{ transform: `scaleX(${progress})` }} /></div>
        <span className="timecode">
          {Math.floor(progress * 90)}:{String(Math.floor((progress * 90 * 60) % 60)).padStart(2, '0')}
        </span>
      </div>

      <div className="chips">
        {CHIPS.map(c => <span key={c} className="chip">{c}</span>)}
      </div>

      <div className="meta">
        <span>{a.date}</span>
        <span>·</span>
        <span>{a.read} read</span>
        <span style={{ marginLeft:'auto', color:'var(--accent)' }}>Play <svg className="play-mark" viewBox="0 0 10 10" aria-hidden="true" focusable="false"><path d="M1.5 1 L9 5 L1.5 9 Z" fill="currentColor" /></svg></span>
      </div>
    </a>
  );
}
