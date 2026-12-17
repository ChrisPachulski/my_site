import { Fragment, useState, useEffect, useLayoutEffect, useRef, useSyncExternalStore } from 'react';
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
import { emit, hover, isLive, notLive, watchLive } from '../world/bridge.js';
import './topic-filter.css';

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

export function Projects() {
  const [cat, setCat] = useState('all');
  const [expanded, setExpanded] = useState(null);
  const filtered = PROJECTS.filter(CATEGORIES.find(c => c.id === cat).filter);
  const tabsRef = useRef(null);
  const wrapRef = useRef(null);
  const glide = useGlide(cat);

  const selectTab = (id, { focus = false } = {}) => {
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
        <div className="section-label reveal"><span className="num">03</span> <span style={{ whiteSpace: 'nowrap' }}>/ case studies &nbsp;</span> <span className="mute">{'// ' + PORTFOLIO.label}</span></div>
        <div className="about-grid" style={{ marginBottom: 40 }}>
          <div>
            <h2 className="reveal section-headline">
              {PORTFOLIO.headline.before}<em>{PORTFOLIO.headline.pivot}</em>
            </h2>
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
                      onClick={() => selectTab(c.id)}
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
          id="projects-panel"
          role="tabpanel"
          aria-labelledby={`tab-${cat}`}
          className="project-list reveal"
          data-delay="2"
        >
          {filtered.map((p, i) => {
            const isOpen = expanded === i;
            const detailId = `project-${i}-detail`;
            const slug = slugify(p.title);
            const toggle = () => { setExpanded(isOpen ? null : i); emit('projects', { open: isOpen ? null : slug }); };
            const onKeyDown = (e) => {
              if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
            };
            return (
              <Fragment key={p.title}>
                <div
                  className={`project-row${isOpen ? ' expanded' : ''}`}
                  role="button"
                  tabIndex={0}
                  aria-expanded={isOpen}
                  aria-controls={detailId}
                  onClick={toggle}
                  onKeyDown={onKeyDown}
                  {...hover('projects', 'hover', slug)}
                >
                  <div className="pidx">{String(i+1).padStart(2, '0')}.</div>
                  <div>
                    <div className="ptitle">{p.title}</div>
                    <div className="pdesc">{p.desc}</div>
                  </div>
                  <div className="pmeta">
                    <span className="tag">{p.tag}</span>
                    <span className="pchevron" aria-hidden="true">›</span>
                  </div>
                </div>
                {isOpen && (
                  <div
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
        <div className="section-label reveal"><span className="num">04</span> <span style={{ whiteSpace: 'nowrap' }}>/ resume &nbsp;</span> <span className="mute">{'// ' + RESUME.label}</span></div>
        <div className="about-grid" style={{ marginBottom: 40 }}>
          <div>
            <h2 className="reveal section-headline tight">
              {RESUME.headline.before}<em>{RESUME.headline.pivot}</em>{RESUME.headline.after}
            </h2>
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


/* Article card with mouse-follow radial glow. Real anchor for crawlers + cmd-click. */
function ArticleCard({ a, onOpen }) {
  const ref = useRef(null);
  const onMove = (e) => {
    const el = ref.current; if (!el) return;
    const r = el.getBoundingClientRect();
    el.style.setProperty('--mx', `${((e.clientX - r.left) / r.width) * 100}%`);
    el.style.setProperty('--my', `${((e.clientY - r.top) / r.height) * 100}%`);
  };
  return (
    <a
      className="article"
      ref={ref}
      onMouseMove={onMove}
      {...cardLinkProps(a.slug, onOpen)}
    >
      {a.stamp && <div className="card-stamp" aria-hidden="true">{a.stamp}</div>}
      <div className="cats">{a.cats}</div>
      <h3>{a.title}</h3>
      <div className="meta">
        <span>{a.date}</span>
        <span>·</span>
        <span>{a.read} read</span>
        <span style={{ marginLeft:'auto', color:'var(--accent)' }}>Read ›</span>
      </div>
    </a>
  );
}

// Ordinary post rows the writing list shows before "Show all N posts".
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
const chooseTopic = (id) => {
  const url = new URL(window.location.href);
  if (id) url.searchParams.set('topic', id);
  else url.searchParams.delete('topic');
  window.history.replaceState(window.history.state, '', url);
  topicSubs.forEach((fn) => fn());
};
const noop = () => () => {};
const postOf = (e) => e.target.closest?.('a[href^="/writing/"]')?.getAttribute('href').split('/')[2] ?? null;

export function Writing({ onArticleOpen }) {
  const openInFlow = (slug) => {
    if (onArticleOpen) onArticleOpen(slug);
  };
  const topic = useSyncExternalStore(watchTopic, readTopic, noTopic);
  const hydrated = useSyncExternalStore(noop, () => true, () => false);
  useEffect(() => { emit('writing', { topic }); }, [topic]);
  const shown = topic ? POSTS.filter((p) => TOPIC_OF.get(p.slug) === topic) : POSTS;
  // The list shows its featured tiles and the first ROW_CAP ordinary rows until it is opened.
  // Every row stays in the markup: the CSS hides the rest only while script runs (styles.css,
  // .writing-grid:not([data-open])), so a reader without JavaScript and a crawler get all of them.
  const [open, setOpen] = useState(false);
  const gridRef = useRef(null);
  const glide = useGlide(topic);
  const focusAfterOpen = useRef(false);
  useEffect(() => {
    if (!open || !focusAfterOpen.current) return;
    focusAfterOpen.current = false;
    const rows = gridRef.current?.querySelectorAll(':scope > .article');
    rows?.[ROW_CAP]?.focus();
  }, [open]);
  const capped = !open && shown.filter((p) => !FEATURED[p.slug]).length > ROW_CAP;
  const chips = [{ id: null, label: 'All posts', n: POSTS.length }, ...TOPICS.map((tp) => ({ id: tp.id, label: tp.id === 'other' ? 'Other topics' : firstTag(tp.posts[0]), n: tp.posts.length }))];
  return (
    <section id="writing" className="flow">
      <div className="wrap">
        <div className="section-label reveal"><span className="num">05</span> <span style={{ whiteSpace: 'nowrap' }}>/ writing &nbsp;</span> <span className="mute">// {POSTS.length} posts</span></div>
        <div style={{ maxWidth: 720, marginBottom: 40 }}>
          <h2 className="reveal section-headline tight">
            {WRITING.headline.before}<em>{WRITING.headline.pivot}</em>
          </h2>
          <p className="dim reveal section-lede wide" data-delay="1">
            {WRITING.lede}
          </p>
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
              onClick={() => chooseTopic(ch.id)}
            >
              {ch.label} <span className="count">({ch.n})</span>
            </button>
          ))}
        </div>
        <div
          ref={gridRef}
          className="writing-grid reveal"
          data-delay="2"
          data-open={open ? '' : undefined}
          id="writing-posts"
          onMouseOver={(e) => emit('writing', { hover: postOf(e) })}
          onMouseLeave={() => emit('writing', { hover: null })}
          onFocus={(e) => emit('writing', { hover: postOf(e) })}
          onBlur={() => emit('writing', { hover: null })}
        >
          {shown.map(a => {
            const Card = FEATURED[a.slug] || ArticleCard;
            return <Card key={a.slug} a={a} onOpen={openInFlow} />;
          })}
        </div>
        {hydrated && capped && (
          <div className="writing-more">
            <button
              type="button"
              className="btn mono"
              aria-expanded={open}
              aria-controls="writing-posts"
              onClick={() => { focusAfterOpen.current = true; setOpen(true); }}
            >
              Show all {shown.length} posts <span aria-hidden="true">↓</span>
            </button>
          </div>
        )}
      </div>
    </section>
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
            <div className="section-label reveal" style={{marginBottom:24}}><span className="num">06</span>{' / ' + CONTACT.label}</div>
            <h2 className="reveal section-headline">{CONTACT.headline.before}<em>{CONTACT.headline.pivot}</em></h2>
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
