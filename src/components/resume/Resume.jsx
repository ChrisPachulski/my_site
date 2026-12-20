import { Fragment, useState, useEffect, useRef, useSyncExternalStore } from 'react';
import usePrefersReducedMotion from '../featured/usePrefersReducedMotion.js';
import { EXPERIENCE, EDUCATION, RESUME } from '../../content/site.js';
import useGlide from '../../lib/useGlide.js';
import { emit, hover, isLive, notLive, watchLive } from '../../world/bridge.js';
import { ChapterHead } from '../Chapter.jsx';

function useInView(threshold = 0.2) {
  const reduced = usePrefersReducedMotion();
  const ref = useRef(null);
  const [intersected, setIntersected] = useState(false);
  useEffect(() => {
    if (reduced) return;
    const el = ref.current;
    if (!el) return;
    const io = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) { setIntersected(true); io.disconnect(); }
    }, { threshold });
    io.observe(el);
    return () => io.disconnect();
  }, [threshold, reduced]);
  return [ref, reduced || intersected];
}

/* Individual commit card, watches for itself coming into view for the reveal. */
function Commit({ c, side, delayOffset, live }) {
  const reduced = usePrefersReducedMotion();
  const [ref, inView] = useInView(0.25);
  const revealStyle = reduced ? undefined : {
    opacity: inView ? 1 : 0,
    transform: inView ? 'none' : `translateX(${side === 'left' ? -24 : 24}px) translateY(12px)`,
    transition: `opacity 0.7s cubic-bezier(.2,.7,.2,1) ${delayOffset}s, transform 0.7s cubic-bezier(.2,.7,.2,1) ${delayOffset}s`,
  };
  return (
    <div
      ref={ref}
      className={`commit side-${side}${c.current ? ' current' : ''}`}
      style={revealStyle}
      tabIndex={live ? 0 : undefined}
      {...hover('resume', 'commit', c.hash)}
    >
      <div className="hash">commit {c.hash}{c.current && <span className="accent"> · (HEAD)</span>}</div>
      <div className="role">{c.role}</div>
      <div className="company">{c.company}</div>
      <div className="when">{c.time}</div>
      {c.bullets.length > 0 && (
        <ul>
          {c.bullets.map((b, j) => (
            <li key={j}>
              {b.t.split(/(\*\*[^*]+\*\*|\b\d+[×%+]|\$[\d.]+M)/g).map((part, k) => {
                if (/^\$[\d.]+M|\d+[×%+]/.test(part)) return <strong key={k} style={{color:'var(--accent)'}}>{part}</strong>;
                return part;
              })}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

const RESUME_MODES = [
  { id: 'experience', label: 'Experience' },
  { id: 'education',  label: 'Education' },
];

function ResumeToggle({ mode, setMode }) {
  const refs = useRef([]);
  const glide = useGlide(mode);
  const onKeyDown = (e) => {
    const i = RESUME_MODES.findIndex(m => m.id === mode);
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
      e.preventDefault();
      const next = RESUME_MODES[(i + 1) % RESUME_MODES.length];
      setMode(next.id);
      refs.current[(i + 1) % RESUME_MODES.length]?.focus();
    } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
      e.preventDefault();
      const prev = RESUME_MODES[(i - 1 + RESUME_MODES.length) % RESUME_MODES.length];
      setMode(prev.id);
      refs.current[(i - 1 + RESUME_MODES.length) % RESUME_MODES.length]?.focus();
    } else if (e.key === 'Home') {
      e.preventDefault();
      setMode(RESUME_MODES[0].id);
      refs.current[0]?.focus();
    } else if (e.key === 'End') {
      e.preventDefault();
      setMode(RESUME_MODES[RESUME_MODES.length - 1].id);
      refs.current[RESUME_MODES.length - 1]?.focus();
    }
  };
  return (
    <div className="resume-toggle" role="radiogroup" aria-label="Resume timeline view">
      <span ref={glide} className="glide" aria-hidden="true" />
      {RESUME_MODES.map((m, i) => {
        const checked = mode === m.id;
        return (
          <button
            key={m.id}
            type="button"
            role="radio"
            aria-checked={checked}
            tabIndex={checked ? 0 : -1}
            ref={el => { refs.current[i] = el; }}
            className={checked ? 'active' : ''}
            onClick={() => setMode(m.id)}
            onKeyDown={onKeyDown}
          >
            {m.label}
          </button>
        );
      })}
    </div>
  );
}

export function Resume() {
  const [mode, setView] = useState('experience');
  const setMode = (view) => { setView(view); emit('resume', { view, commit: null }); };
  const live = useSyncExternalStore(watchLive, isLive, notLive);
  const list = mode === 'experience' ? EXPERIENCE : EDUCATION;
  const [gitlogRef, gitlogInView] = useInView(0.12);
  return (
    <section id="resume" className="flow">
      <div className="wrap">
        <ChapterHead id="resume" comment={'// ' + RESUME.label}>
          {RESUME.headline.before}<em>{RESUME.headline.pivot}</em>{RESUME.headline.after}
        </ChapterHead>
        <div className="about-grid" style={{ marginBottom: 40 }}>
          <div>
            <p className="dim reveal section-lede" data-delay="1">
              {RESUME.lede}
            </p>
          </div>
          <div className="resume-controls reveal" data-delay="2">
            <ResumeToggle mode={mode} setMode={setMode} />
            <a href="/cv/Chris_Pachulski_Agent_Systems.pdf" className="btn mono" download>Download CV (PDF) ↓</a>
          </div>
        </div>
        <div ref={gitlogRef} className={`gitlog serpentine${gitlogInView ? ' in-view' : ''}`}>
          {list.map((c, i) => {
            const side = i % 2 === 0 ? 'left' : 'right';
            return (
              <Fragment key={c.hash}>
                <Commit c={c} side={side} delayOffset={0} live={live} />
                {i < list.length - 1 && (
                  <svg className="git-connector" viewBox="0 0 100 180" preserveAspectRatio="none" aria-hidden="true" style={{ '--i': i }}>
                    {(() => {
                      const d = side === 'left'
                        ? "M 40 0 C 40 90, 98 130, 98 80 L 98 25 C 98 -25, 82 -50, 70 -70"
                        : "M 60 0 C 60 90, 2 130, 2 80 L 2 25 C 2 -25, 18 -50, 30 -70";
                      return (<>
                        <path d={d} />
                        <path d={d} className="glow-path glow-outer" pathLength="1000" />
                        <path d={d} className="glow-path glow-mid"   pathLength="1000" />
                        <path d={d} className="glow-path glow-core"  pathLength="1000" />
                      </>);
                    })()}
                  </svg>
                )}
              </Fragment>
            );
          })}
        </div>
      </div>
    </section>
  );
}
