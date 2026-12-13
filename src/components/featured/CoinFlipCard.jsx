import { useEffect, useRef, useState } from 'react';
import usePrefersReducedMotion from './usePrefersReducedMotion.js';
import cardLinkProps from './cardLink.js';
import './featured.css';

// The post's claim as the chart it was measured with: a judgment ROC for TV.
// x is the share of later-vetoed titles a model ranks above a cut, y the share
// of later-wanted ones. The old model's line wanders along the diagonal, where
// a coin flip sits (AUC 0.495 against 0.5); the red-dot model bows up to the
// corner (AUC 0.817, the post's June 15 cutoff). Both curves are built so the
// area under them is the number they are labelled with; the frame is wider than
// tall to fill the short wide tile, which leaves those areas as they are. Paths
// use pathLength=1 so the draw-in reveal expresses timing in unit fractions.
const X0 = 40;
const Y0 = 136;
const W = 180;
const H = 118;
const STEPS = 28;
const NEW_AUC = 0.817;

const px = (x) => (X0 + W * x).toFixed(1);
const py = (y) => (Y0 - H * y).toFixed(1);
// The diagonal's slope on screen, for the label that rides it.
const TILT = (-Math.atan2(H, W) * 180 / Math.PI).toFixed(1);
const line = (f) => 'M ' + Array.from({ length: STEPS + 1 }, (_, i) => {
  const x = i / STEPS;
  return `${px(x)} ${py(Math.min(1, Math.max(0, f(x))))}`;
}).join(' L ');

// 1 - (1 - x)^k has area k / (k + 1) under it.
const BOW = NEW_AUC / (1 - NEW_AUC);
const ranker = (x) => 1 - Math.pow(1 - x, BOW);
// The diagonal plus a wobble that integrates to zero, less a nudge of 0.005.
const fused = (x) => x + 0.035 * Math.sin(4 * Math.PI * x) - 0.00785 * Math.sin(Math.PI * x);

const RANKER_D = line(ranker);
const FUSED_D = line(fused);
const AREA_D = `${RANKER_D} L ${px(1)} ${py(0)} Z`;
const KNEE = [px(0.2), py(ranker(0.2))];

export default function CoinFlipCard({ a, onOpen }) {
  const reduced = usePrefersReducedMotion();
  const [hover, setHover] = useState(false);
  const [inView, setInView] = useState(false);
  const cardRef = useRef(null);
  // Reduced motion shows the drawn state at once, and keeps it (set during render, not in the effect).
  if (reduced && !inView) setInView(true);

  useEffect(() => {
    if (!cardRef.current) return;
    if (reduced) return;
    const io = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) { setInView(true); io.disconnect(); }
    }, { threshold: 0.35 });
    io.observe(cardRef.current);
    return () => io.disconnect();
  }, [reduced]);

  return (
    <a
      ref={cardRef}
      className={
        'featured-tile featured coin-flip-card'
        + (inView ? ' in-view' : '')
        + (hover ? ' is-hover' : '')
      }
      aria-label={`Read: ${a.title}`}
      {...cardLinkProps(a.slug, onOpen)}
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
    >
      <div className="flair-bg">
        <svg viewBox="0 0 240 160" preserveAspectRatio="xMidYMid meet" aria-hidden="true" className="roc-svg">
          {/* the frame: vetoes along the floor, wants up the wall */}
          <path d={`M ${px(0)} ${py(1)} L ${px(0)} ${py(0)} L ${px(1)} ${py(0)}`} className="roc-axis" />
          <text x={px(1)} y={Y0 + 12} textAnchor="end" className="roc-caption">vetoes</text>
          <text x={X0 - 8} y={py(1)} textAnchor="end" className="roc-caption" transform={`rotate(-90 ${X0 - 8} ${py(1)})`}>wants</text>

          {/* the area the new model earns */}
          <path d={AREA_D} className="roc-area" />

          {/* the old model: a coin flip, give or take */}
          <path d={FUSED_D} className="roc-fused" pathLength="1" />
          <g className="roc-fused-label" transform={`translate(${px(0.64)} ${py(0.555)}) rotate(${TILT})`}>
            <text x="0" y="0" textAnchor="middle">fused 0.495 · coin flip</text>
          </g>

          {/* the new model, trained on the red dots */}
          <path d={RANKER_D} className="roc-ranker" pathLength="1" />
          <circle cx={KNEE[0]} cy={KNEE[1]} r="6" className="roc-knee-ring" />
          <circle cx={KNEE[0]} cy={KNEE[1]} r="2.6" className="roc-knee" />
          <g className="roc-ranker-label">
            <text x={px(0.045)} y={py(0.975)} className="roc-ranker-name">ranker</text>
            <text x={px(0.045)} y={py(0.85)} className="roc-ranker-num">0.817</text>
          </g>
        </svg>
      </div>

      <div className="badge">{a.read?.toUpperCase()} · FIELD NOTE</div>
      <div className="cats">{a.cats}</div>
      <h3>{a.title}</h3>
      <div className="coinflip-marker" aria-hidden="true">
        <span className="coinflip-marker__bracket">[ 22.4% → 3.0% ]</span>
        <span className="coinflip-marker__label">RED-DOT RATE · ADD RATE FLAT</span>
      </div>
      <div className="meta">
        <span>{a.date}</span>
        <span>·</span>
        <span>{a.read} read</span>
        <span style={{ marginLeft: 'auto', color: 'var(--accent)' }}>Call it ›</span>
      </div>
    </a>
  );
}
