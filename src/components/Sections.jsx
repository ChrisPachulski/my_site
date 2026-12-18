import { Fragment, useState, useEffect, useLayoutEffect, useRef, useSyncExternalStore } from 'react';
import { flushSync } from 'react-dom';
import { POSTS } from '../lib/blog.js';
import usePrefersReducedMotion from './featured/usePrefersReducedMotion.js';
import ResearchLoopCard from './featured/ResearchLoopCard.jsx';
import CoinFlipCard from './featured/CoinFlipCard.jsx';
import EmeraldExchangeCard from './featured/EmeraldExchangeCard.jsx';
import AutoloopCard from './featured/AutoloopCard.jsx';
import cardLinkProps from './featured/cardLink.js';
import MagicShowcaseCard from './MagicShowcaseCard.jsx';
import {
  PROJECTS, CATEGORIES, PORTFOLIO, EXPERIENCE, EDUCATION, RESUME, FEATURED_SLUGS, WRITING, CONTACT,
} from '../content/site.js';
import { topics, firstTag, slugify } from '../lib/topics.js';
import useGlide from '../lib/useGlide.js';
import { grower } from '../lib/growFrom.js';
import { capture, fold, play, haltScroll, scrollGlide } from '../lib/flip.js';
import { filterPosts } from '../lib/findPosts.js';
import PostSearch from './PostSearch.jsx';
import './find.css';
import { emit, hover, isLive, notLive, watchLive } from '../world/bridge.js';
import './topic-filter.css';
import { ChapterHead } from './Chapter.jsx';
import './wayfinding.css';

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

// Where a row is put when the page brings it to the reader: just under the fixed nav.
const NAV_CLEAR = 96;

export function Projects() {
  const [cat, setCat] = useState('all');
  const [expanded, setExpanded] = useState(null);
  const filtered = PROJECTS.filter(CATEGORIES.find(c => c.id === cat).filter);
  const tabsRef = useRef(null);
  const wrapRef = useRef(null);
  const listRef = useRef(null);
  const flipRef = useRef(null);
  const glide = useGlide(cat);
  // The list moves after each change (lib/flip.js): rows glide, a case study unrolls from its row
  // and rolls back up into it, and the row or tab that was pressed stays under the pointer.
  // `then` is what the change owes the visitor once it lands: focus on a row, or a row opened low
  // on the screen brought up under the nav so its case study is seen opening.
  const then = useRef(null);                                           // { row, focus, reveal }
  const rowAt = (i) => listRef.current?.querySelectorAll(':scope > .project-row')[i] ?? null;
  const openPanel = () => listRef.current?.querySelector(':scope > .project-detail[data-flip]') ?? null;
  const say = (i) => emit('projects', { open: i === null ? null : slugify(filtered[i].title) });
  useLayoutEffect(() => {
    play(flipRef.current);
    flipRef.current = null;
    const t = then.current;
    then.current = null;
    const row = t && rowAt(t.row);
    if (!row) return;
    if (t.focus) row.focus({ preventScroll: true });
    if (t.reveal && row.getBoundingClientRect().bottom > window.innerHeight - 180) {
      scrollGlide(row.getBoundingClientRect().top - NAV_CLEAR);
    }
  }, [cat, expanded]);

  // A row opens or closes its case study; a second press during the move turns it from where it is.
  const toggle = (i, e) => {
    const opening = expanded !== i;
    halt();
    const at = capture(listRef.current, { keep: e.currentTarget });
    fold(at, openPanel());
    flipRef.current = at;
    then.current = opening ? { row: i, reveal: true } : null;
    setExpanded(opening ? i : null);
    say(opening ? i : null);
  };
  // The foot of an open case study, where a reader of a long one has ended up. Close brings the row
  // back under the nav before the panel rolls up into it; Next opens the next case study at the
  // top of the screen. Either way focus goes to the row.
  // A glide still bringing an earlier row up (a press made while it runs) stops where it is, so the
  // next move starts from the page as the visitor sees it.
  const halt = haltScroll;
  const closeFromFoot = (i) => {
    const row = rowAt(i);
    if (!row) return;
    halt();
    const by = row.getBoundingClientRect().top - NAV_CLEAR;
    if (by < 0) window.scrollBy({ top: by, behavior: 'instant' });
    const at = capture(listRef.current, { keep: row });
    fold(at, openPanel());
    flipRef.current = at;
    then.current = { row: i, focus: true };
    setExpanded(null);
    say(null);
  };
  const openNext = (i) => {
    halt();
    flipRef.current = capture(listRef.current, { keep: rowAt(i), to: NAV_CLEAR, cut: true });
    then.current = { row: i, focus: true };
    setExpanded(i);
    say(i);
  };

  const selectTab = (id, { focus = false, from = null } = {}) => {
    // A click moves the list; arrow keys step through the tabs, and each step lands at once.
    if (from && (id !== cat || expanded !== null)) {
      const at = capture(listRef.current, { keep: from });
      if (id === cat) fold(at, listRef.current?.querySelector(':scope > .project-detail[data-flip]'));
      flipRef.current = at;
    }
    then.current = null;
    setCat(id);
    setExpanded(null);
    emit('projects', { category: id, open: null });
    if (focus && tabsRef.current) {
      const btn = tabsRef.current.querySelector(`#tab-${id}`);
      if (btn) btn.focus();
    }
  };

  const onTabKeyDown = (e) => {
    const idx = CATEGORIES.findIndex(c => c.id === cat);
    let next = null;
    if (e.key === 'ArrowRight') next = (idx + 1) % CATEGORIES.length;
    else if (e.key === 'ArrowLeft') next = (idx - 1 + CATEGORIES.length) % CATEGORIES.length;
    else if (e.key === 'Home') next = 0;
    else if (e.key === 'End') next = CATEGORIES.length - 1;
    else return;
    e.preventDefault();
    selectTab(CATEGORIES[next].id, { focus: true });
  };
  useEffect(() => {
    const el = tabsRef.current;
    const wrap = wrapRef.current;
    if (!el || !wrap) return;
    const update = () => {
      const overflows = el.scrollWidth - el.clientWidth > 1;
      const atStart = el.scrollLeft <= 1;
      const atEnd = el.scrollLeft + el.clientWidth >= el.scrollWidth - 1;
      const flags = [];
      if (overflows && !atStart) flags.push('start');
      if (overflows && !atEnd) flags.push('end');
      wrap.setAttribute('data-overflow', flags.join(' '));
    };
    update();
    el.addEventListener('scroll', update, { passive: true });
    const ro = 'ResizeObserver' in window ? new ResizeObserver(update) : null;
    if (ro) ro.observe(el);
    window.addEventListener('resize', update);
    return () => {
      el.removeEventListener('scroll', update);
      window.removeEventListener('resize', update);
      if (ro) ro.disconnect();
    };
  }, []);
  return (
    <section id="portfolio">
      <div className="wrap">
        <ChapterHead id="portfolio" comment={'// ' + PORTFOLIO.label}>
          {PORTFOLIO.headline.before}<em>{PORTFOLIO.headline.pivot}</em>
        </ChapterHead>
        <div className="about-grid" style={{ marginBottom: 40 }}>
          <div>
            <p className="dim reveal section-lede" data-delay="1">
              {PORTFOLIO.lede}
            </p>
          </div>
          <div className="reveal" data-delay="2">
            <div className="projects-tabs-wrap" ref={wrapRef}>
              <div
                className="projects-tabs"
                role="tablist"
                aria-label="Filter projects by category"
                aria-orientation="horizontal"
                ref={tabsRef}
              >
                <span ref={glide} className="glide" aria-hidden="true" />
                {CATEGORIES.map(c => {
                  const count = PROJECTS.filter(c.filter).length;
                  const selected = cat === c.id;
                  return (
                    <button
                      key={c.id}
                      id={`tab-${c.id}`}
                      role="tab"
                      type="button"
                      aria-selected={selected}
                      aria-controls="projects-panel"
                      tabIndex={selected ? 0 : -1}
                      className={selected ? 'active' : ''}
                      onClick={(e) => selectTab(c.id, { from: e.currentTarget })}
                      onKeyDown={onTabKeyDown}
                    >
                      {c.label} <span className="count">({count})</span>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
        <div
          ref={listRef}
          id="projects-panel"
          role="tabpanel"
          aria-labelledby={`tab-${cat}`}
          className="project-list case-grid reveal"
          data-delay="2"
          data-open={expanded !== null || undefined}
        >
          {filtered.map((p, i) => {
            const isOpen = expanded === i;
            const detailId = `project-${i}-detail`;
            const slug = slugify(p.title);
            const next = filtered[i + 1];
            // The first card leads across the grid's width, and so does the last when it would stand alone.
            const wide = i === 0 || (i === filtered.length - 1 && i % 2 === 1);
            const onKeyDown = (e) => {
              if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(i, e); }
            };
            return (
              <Fragment key={p.title}>
                {/* A case file: its picture, what it is, and its first numbers on the face; the whole card
                    opens the case study under its row. Its name is the title; the rest describes it. */}
                <div
                  data-flip={`r:${slug}`}
                  className={`project-row${wide ? ' wide' : ''}${isOpen ? ' expanded' : ''}`}
                  role="button"
                  tabIndex={0}
                  aria-expanded={isOpen}
                  aria-controls={detailId}
                  aria-labelledby={`${detailId}-t`}
                  aria-describedby={`${detailId}-d`}
                  onClick={(e) => toggle(i, e)}
                  onKeyDown={onKeyDown}
                  {...hover('projects', 'hover', slug)}
                >
                  <div className="pcover" aria-hidden="true">
                    {p.cover && <img src={p.cover} alt="" loading="lazy" decoding="async" width="960" height="600" />}
                    <span className="pidx">{String(i+1).padStart(2, '0')}</span>
                  </div>
                  <div className="pbody">
                    <div className="tag">{p.tag}</div>
                    <div className="ptitle" id={`${detailId}-t`}>{p.title}</div>
                    <div id={`${detailId}-d`} className="pabout">
                      <p className="pdesc">{p.desc}</p>
                      <dl className="pnums">
                        {p.metrics.slice(0, wide ? 3 : 2).map((m) => (
                          <div key={m.k}><dt>{m.k}</dt><dd>{m.v}</dd></div>
                        ))}
                      </dl>
                    </div>
                    <div className="pmeta" aria-hidden="true">
                      <span>{isOpen ? 'Close the case study' : 'Open the case study'}</span>
                      {p.shots?.length > 0 && <span className="pshots">{p.shots.length} pictures</span>}
                      <span className="pchevron">›</span>
                    </div>
                  </div>
                </div>
                {isOpen && (
                  <div
                    data-flip={`d:${slug}`}
                    data-unroll={`r:${slug}`}
                    id={detailId}
                    className="project-detail"
                    role="region"
                    aria-label={`${p.title}: details`}
                  >
                    <div className="block">
                      <h4>Challenge</h4><p>{p.challenge}</p>
                      <h4>Approach</h4><p>{p.solution}</p>
                      {p.parts?.map((part) => (
                        <p key={part.k} className="part"><strong>{part.k}.</strong> {part.v}</p>
                      ))}
                      <h4>Stack</h4>
                      <div className="stack">{p.stack.map(s => <span key={s}>{s}</span>)}</div>
                      {(p.href || p.links) && (
                        <div style={{ marginTop: 20, display: 'flex', flexWrap: 'wrap', gap: 12 }}>
                          {p.href && <a href={p.href} target="_blank" rel="noopener noreferrer" className="btn mono">Visit ↗</a>}
                          {p.links?.map((l) => (/^https?:/.test(l.href)
                            ? <a key={l.href} href={l.href} target="_blank" rel="noopener noreferrer" className="btn mono">{l.label} ↗</a>
                            : <a key={l.href} href={l.href} className="btn mono">{l.label} →</a>
                          ))}
                        </div>
                      )}
                    </div>
                    <div className="block">
                      <h4>By the numbers</h4>
                      <div className="metrics" data-long={p.metrics.some((m) => m.v.length > 6) || undefined}>
                        {p.metrics.map(m => (
                          <div key={m.k}><div className="v">{m.v}</div><div className="k">{m.k}</div></div>
                        ))}
                      </div>
                    </div>
                    {p.shots?.length > 0 && <Shots shots={p.shots} title={p.title} />}
                    <div className="project-foot">
                      <button type="button" className="btn mono project-foot-close" aria-controls={detailId} onClick={() => closeFromFoot(i)}>
                        Close <span className="arrow" aria-hidden="true">↑</span>
                      </button>
                      {next && (
                        <button type="button" className="project-foot-next" onClick={() => openNext(i + 1)}>
                          <span className="project-foot-label">Next case study</span>
                          <span className="project-foot-title"><span className="project-foot-n">{String(i + 2).padStart(2, '0')}.</span> {next.title}</span>
                          <span className="project-foot-arrow" aria-hidden="true">→</span>
                        </button>
                      )}
                    </div>
                  </div>
                )}
              </Fragment>
            );
          })}
        </div>
      </div>
    </section>
  );
}

/* A project's proof: thumbnails that open one at a time in a modal dialog (arrows step, Esc
   closes). The dialog grows out of the thumbnail and shrinks back into the one for the image it
   ended on. Images scale to fit their frame; nothing is cropped. */
function Shots({ shots, title }) {
  const [at, setAt] = useState(null);
  const boxRef = useRef(null);
  const listRef = useRef(null);
  const growRef = useRef(null);
  const thumbAt = (i) => listRef.current?.querySelectorAll('.shot')[i] ?? null;
  useLayoutEffect(() => {
    const d = boxRef.current;
    if (at === null || d.open) return;
    growRef.current ??= grower(d);
    d.showModal();
    // The thumbnail has loaded this very file, so it is normally ready at once; a slow one gets a
    // moment out of sight, and then the dialog fades in instead of growing.
    const img = d.querySelector('figure img');
    const thumb = thumbAt(at)?.querySelector('img');
    if (img.complete) { growRef.current.open(thumb); return; }
    d.style.visibility = 'hidden';
    Promise.race([img.decode().catch(() => {}), new Promise((go) => setTimeout(go, 150))]).then(() => {
      d.style.visibility = '';
      if (d.open) growRef.current.open(thumb);
    });
  }, [at]);
  const close = () => {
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
            {i === lead.n && <li className="shot-break" role="presentation" />}
            <li
              className={isLead ? 'lead' : undefined}
              style={isLead
                ? { flex: `${a} 1 0`, maxWidth: `calc(${a / lead.sum} * min(100%, ${lead.sum} * var(--shot-lead-h)))` }
                : { flex: `${a} 1 calc(${a} * var(--shot-row-h))` }}
            >
              <button type="button" className="shot" style={{ aspectRatio: `${x.w || 16} / ${x.h || 10}` }} onClick={() => setAt(i)} aria-label={`Open image ${i + 1} of ${shots.length}: ${x.alt}`}>
                <img src={x.src} alt="" width={x.w} height={x.h} loading={isLead ? 'eager' : 'lazy'} decoding="async" />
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

/* Individual commit card — watches for itself coming into view for the reveal. */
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
          <div className="reveal" data-delay="2">
            <ResumeToggle mode={mode} setMode={setMode} />
            <a href="/cv/Chris_Pachulski_Resume.pdf" className="btn mono" download>Download CV (PDF) ↓</a>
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
  'the-model-was-a-coin-flip':      CoinFlipCard,
  'built-for-the-remote':           EmeraldExchangeCard,
};
// The featured slugs are data (FEATURED_SLUGS, which the room reads too); this map only pairs each
// with its card. Fail the build, not the page, if the two lists drift apart.
if (Object.keys(FEATURED).join() !== FEATURED_SLUGS.join()) {
  throw new Error('Sections: FEATURED cards (' + Object.keys(FEATURED).join(', ') + ') do not match FEATURED_SLUGS (' + FEATURED_SLUGS.join(', ') + ') in src/content/site.js');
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
  if (!filtering) return tiles ? `the other ${n} of ${POSTS.length} posts` : plural(n, 'post');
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
              <span className="yc-n">{n}</span>
              <span className="yc-bar" style={{ '--all': all / MOST, '--n': n / MOST }} aria-hidden="true"><span /></span>
              <span className="yc-y">{y}</span>
            </>
          );
          return (
            <li key={y} data-empty={all === 0 || undefined}>
              {n > 0
                ? <a href={`#writing-${y}`} aria-label={`${y}: ${plural(n, 'post')}`} onClick={(e) => onYear(e, y)}>{bar}</a>
                : <span aria-label={`${y}: no posts`}>{bar}</span>}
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
        <ChapterHead id="writing" comment={`// ${POSTS.length} posts`}>
          {WRITING.headline.before}<em>{WRITING.headline.pivot}</em>
        </ChapterHead>
        <div style={{ maxWidth: 720, marginBottom: 40 }}>
          <p className="dim reveal section-lede wide" data-delay="1">
            {WRITING.lede}
          </p>
        </div>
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

/* The address copies in one press, for a visitor whose mail app is not the one mailto opens. The
   icon turns into a tick (two icons in one cell, crossfading through a blur), the button gives one
   ring, and a status line says so; it turns back after a moment. Script only: the server render has
   no button, so without JavaScript the row is the plain link it was. */
function CopyAddress({ address }) {
  const hydrated = useSyncExternalStore(noop, () => true, () => false);
  const [state, setState] = useState('idle');                          // idle | copied | failed
  const timer = useRef(0);
  useEffect(() => () => clearTimeout(timer.current), []);
  if (!hydrated) return null;
  const copy = async () => {
    let ok = false;
    try { await navigator.clipboard.writeText(address); ok = true; } catch { ok = false; }
    clearTimeout(timer.current);
    setState(ok ? 'copied' : 'failed');
    timer.current = setTimeout(() => setState('idle'), ok ? 1800 : 3200);
  };
  return (
    <>
      <button type="button" className="fact-copy" data-state={state} onClick={copy}
        aria-label={state === 'copied' ? 'Address copied' : `Copy ${address}`}>
        <span className="fact-copy-icons" aria-hidden="true">
          <svg className="i-copy" viewBox="0 0 16 16"><rect x="5.5" y="5.5" width="8" height="8" /><path d="M10.5 3.5v-1h-8v8h1" /></svg>
          <svg className="i-done" viewBox="0 0 16 16"><path d="M3 8.5 6.5 12 13 4.5" /></svg>
        </span>
        <span className="fact-copy-label" aria-hidden="true">{state === 'copied' ? 'Copied' : 'Copy'}</span>
      </button>
      <span className="theme-switch-sr" role="status">
        {state === 'copied' ? 'Address copied' : state === 'failed' ? 'Copy did not work here; the address is the link beside it.' : ''}
      </span>
    </>
  );
}

export function Contact() {
  const [sent, setSent] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const [form, setForm] = useState({ name:'', email:'', msg:'' });
  const formRef = useRef(null);
  const sentRef = useRef(null);
  // The button that had focus is gone once the message is sent: the confirmation takes it.
  useEffect(() => { if (sent) sentRef.current?.focus({ preventScroll: true }); }, [sent]);
  // The room's letter on the writing table follows the form as it is typed (stations/contact.js);
  // the words go nowhere but the bridge, and with no room the bridge only keeps them.
  useEffect(() => { emit('contact', { name: form.name, email: form.email, msg: form.msg }); }, [form]);
  const submit = async (e) => {
    e.preventDefault();
    if (sending || !(form.name && form.email && form.msg)) return;
    setSending(true);
    setError('');
    try {
      const res = await fetch('https://formspree.io/f/xldjwezk', {
        method: 'POST',
        headers: { 'Accept': 'application/json', 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: form.name, email: form.email, message: form.msg }),
      });
      if (res.ok) {
        const f = formRef.current;                                     // null when the visitor has left the page meanwhile
        if (f) f.style.minHeight = f.offsetHeight + 'px';              // the page below keeps its place
        setSent(true);
        emit('contact', { sent: true });
      }
      else setError(CONTACT.errors.failed);
    } catch {
      setError(CONTACT.errors.network);
    } finally {
      setSending(false);
    }
  };
  return (
    <section className="contact" id="contact">
      <div className="wrap">
        <div className="contact-grid">
          <div>
            <ChapterHead id="contact">{CONTACT.headline.before}<em>{CONTACT.headline.pivot}</em></ChapterHead>
            <p className="dim reveal contact-lede" data-delay="1">
              {CONTACT.lede}
            </p>
            <div className="fact-list reveal" data-delay="2" style={{ marginTop: 0 }}>
              {CONTACT.facts.map(f => (
                <div className="fact" key={f.k}>
                  <span>{f.k}</span>
                  {f.href.startsWith('mailto:')
                    ? <a href={f.href}>{f.v}</a>
                    : <a href={f.href} target="_blank" rel="noopener noreferrer">{f.v}</a>}
                  {f.href.startsWith('mailto:') && <CopyAddress address={f.href.slice(7).split('?')[0]} />}
                </div>
              ))}
            </div>
          </div>
          {/* Signature card — sits between the text block and the form. */}
          <div className="contact-card-slot">
            <MagicShowcaseCard compact />
          </div>
          <form
            ref={formRef}
            className="contact-form reveal"
            data-delay="2"
            onSubmit={submit}
            onFocus={() => emit('contact', { focus: true })}
            onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) emit('contact', { focus: false }); }}
          >
            {!sent ? (
              <>
                <div style={{ display:'grid', gap: 4 }}>
                  <label htmlFor="contact-name">{CONTACT.form.name.label}</label>
                  <input
                    id="contact-name"
                    name="name"
                    autoComplete="name"
                    value={form.name}
                    onChange={e=>setForm({...form, name:e.target.value})}
                    placeholder={CONTACT.form.name.placeholder}
                    required
                  />
                </div>
                <div style={{ display:'grid', gap: 4 }}>
                  <label htmlFor="contact-email">{CONTACT.form.email.label}</label>
                  <input
                    id="contact-email"
                    name="email"
                    type="email"
                    autoComplete="email"
                    value={form.email}
                    onChange={e=>setForm({...form, email:e.target.value})}
                    placeholder={CONTACT.form.email.placeholder}
                    required
                  />
                </div>
                <div style={{ display:'grid', gap: 4 }}>
                  <label htmlFor="contact-message">{CONTACT.form.message.label}</label>
                  <textarea
                    id="contact-message"
                    name="message"
                    autoComplete="off"
                    value={form.msg}
                    onChange={e=>setForm({...form, msg:e.target.value})}
                    placeholder={CONTACT.form.message.placeholder}
                    required
                  />
                </div>
                {/* One button throughout: its fill folds into the bar and back (effects.css). */}
                <button className="btn btn-primary btn-send mono" type="submit" aria-disabled={sending}>
                  <span className="send-fill" aria-hidden="true" />
                  <span className="send-run" aria-hidden="true" />
                  <span className="send-label">{CONTACT.form.send + ' '}<span className="arrow" aria-hidden="true">→</span></span>
                </button>
                {sending && <div className="theme-switch-sr" role="progressbar" aria-label={CONTACT.form.sending} />}
                <div className="contact-error" role="status" aria-live="polite" aria-atomic="true">
                  {error}
                </div>
              </>
            ) : (
              <div className="contact-sent" ref={sentRef} tabIndex={-1} role="status">
                <div className="sent-mark" aria-hidden="true">
                  <svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="21" pathLength="1" /><path d="M15 24.5 21.5 31 33.5 18" pathLength="1" /></svg>
                </div>
                <div className="contact-success-title">{CONTACT.sent.title}</div>
                <div className="dim">{CONTACT.sent.body}</div>
              </div>
            )}
          </form>
        </div>
        <footer className="footer">
          <div>{CONTACT.footer}</div>
        </footer>
      </div>
    </section>
  );
}
