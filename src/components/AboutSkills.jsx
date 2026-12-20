import { Fragment, useState, useEffect, useId, useRef, useSyncExternalStore } from 'react';
import usePrefersReducedMotion from './featured/usePrefersReducedMotion.js';
import { ABOUT, SKILLS, FEATURE } from '../content/site.js';
import { emit, hover, isLive, notLive, watchLive } from '../world/bridge.js';
import { ChapterHead } from './Chapter.jsx';
import { proofOf, countGrid, fieldBlocks, BLOCK, GLYPHS, MORE } from '../lib/skillProof.js';

/* Hook: adds .in-view to a ref'd element once it enters the viewport.
   Short-circuits to in-view immediately when the user prefers reduced motion,
   so we don't spin up an IntersectionObserver only to flip a class that the
   stylesheet then has to neutralize. */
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

export function About() {
  const [cardRef, inView] = useInView(0.15);
  const live = useSyncExternalStore(watchLive, isLive, notLive);
  return (
    <section className="about" id="about">
      <div className="wrap">
        <ChapterHead id="about">
          {ABOUT.headline.before}<em>{ABOUT.headline.pivot}</em>
          {ABOUT.headline.after.split('\n').flatMap((line, i) => (i ? [<br key={i} />, line] : [line]))}
        </ChapterHead>
        <div ref={cardRef} className={`izzet-card izzet-blue${inView ? ' in-view' : ''}`}>
          <svg className="izzet-seal" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
            <rect x="0.5" y="0.5" width="99" height="99" pathLength="1" vectorEffect="non-scaling-stroke" />
          </svg>
          <span className="izzet-corner tl" aria-hidden="true" />
          <span className="izzet-corner tr" aria-hidden="true" />
          <span className="izzet-corner bl" aria-hidden="true" />
          <span className="izzet-corner br" aria-hidden="true" />
          <div className="about-grid">
            <div>
              {ABOUT.paragraphs.map((p, i) => (
                <p className="reveal" data-delay={i + 1} key={i}>
                  {p}
                </p>
              ))}
            </div>
            <div className="reveal" data-delay="2">
              <div className="fact-list">
                {ABOUT.facts.map((f, i) => (
                  <div className="fact" key={f.k} tabIndex={live ? 0 : undefined} {...hover('about', 'fact', i)}><span>{f.k}</span><span>{f.v}</span></div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

// Skills: six skills, each drawn as its proof. A tile per skill carries its name, what it covers,
// and its proof figure with the unit, and under the figure the proof itself in marks, one mark per
// unit (src/lib/skillProof.js): fourteen packages, ten ticked criteria, five machines, a field of
// 2,100 bench pairs, marketplace marks, a release flag. Each tile's marks are its own
// kind at its own scale, so nothing reads as a score or a ranking. The marks are aria-hidden: the
// figure and unit are the text. Markup and marks render on the server, so with no script every
// mark is there; with script the marks count in once as the grid scrolls into view (none with
// reduced motion), and hover or focus lights a tile's marks in order.
// With the live room beside the page (data-world="live" in the split) the two divide the work and
// say each thing once: the page is a ledger of the words (each skill's name and what it covers,
// with a small map of where its proof stands), and the room's cabinet carries the proof (the
// figure, its unit and the marks, lit). The figure and unit stay in the page's text for assistive
// tech, out of sight; the room is aria-hidden. With no room the tiles carry everything.
const VW = 280;   // the marks' drawing width; each kind sets its own height

function CountMarks({ p }) {
  const { rows, cols } = countGrid(p.n, p.open);
  const CELL = Math.min(40, Math.floor(VW / cols));   // a glyph's cell: 40 up to seven a row
  const k = (CELL / 24) * 0.82;
  const pad = (CELL - 24 * k) / 2;
  const cells = Array.from({ length: p.n + (p.open ? 1 : 0) }, (_, i) => [(i % cols) * CELL + pad, Math.floor(i / cols) * CELL + pad, i]);
  return (
    <svg className="proof-marks" data-kind="count" viewBox={`0 0 ${VW} ${rows * CELL}`} aria-hidden="true" focusable="false">
      {cells.map(([x, y, i]) => (
        <g key={i} transform={`translate(${x} ${y}) scale(${k})`}>
          <g className={i < p.n ? 'm' : 'm more'} style={{ '--i': i }}>
            {i < p.n
              ? <path d={GLYPHS[p.glyph]} />
              : <><rect x="3.5" y="3.5" width="17" height="17" className="dash" /><path d={MORE} /></>}
          </g>
        </g>
      ))}
    </svg>
  );
}

function SpanMarks({ p }) {
  const H = 28, GAP = 5;
  const cells = p.n + (p.open ? 1 : 0);
  const w = (VW - GAP * (cells - 1) - (p.open ? 10 : 0)) / cells;
  return (
    <svg className="proof-marks" data-kind="span" viewBox={`0 0 ${VW} ${H}`} aria-hidden="true" focusable="false">
      {Array.from({ length: p.n }, (_, i) => (
        <rect key={i} className="m seg" style={{ '--i': i }} x={i * (w + GAP)} y="6" width={w} height="16" rx="1.5" />
      ))}
      {p.open && (
        <g className="m more" style={{ '--i': p.n }}>
          <path className="dash" d={`M${p.n * (w + GAP)} 14 H${VW - 3}`} />
          <path d={`M${VW - 11} 7 L${VW - 2} 14 L${VW - 11} 21`} />
        </g>
      )}
    </svg>
  );
}

// A field: blocks of a hundred marks, ten by ten, seven blocks a row. A pair is two dots side by
// side. Each full block is one rect filled with the mark pattern; the last block's part row too.
function FieldMarks({ p, id }) {
  const CW = 3.5, GAP = 5, B = BLOCK * CW;
  const f = fieldBlocks(p.n, 7);
  const W = f.cols * B + (f.cols - 1) * GAP, H = f.rows * B + (f.rows - 1) * GAP;
  const at = (b) => [(b % f.cols) * (B + GAP), Math.floor(b / f.cols) * (B + GAP)];
  const [lx, ly] = at(f.blocks - 1);
  return (
    <svg className="proof-marks" data-kind="field" viewBox={`0 0 ${W} ${H}`} style={{ maxWidth: W + 'px' }} aria-hidden="true" focusable="false">
      <defs>
        <pattern id={id} width={CW} height={CW} patternUnits="userSpaceOnUse">
          {p.glyph === 'pair'
            ? <><rect x="0.35" y="1.05" width="1.2" height="1.4" /><rect x="1.95" y="1.05" width="1.2" height="1.4" /></>
            : <rect x="0.85" y="0.85" width="1.8" height="1.8" />}
        </pattern>
      </defs>
      {Array.from({ length: f.blocks - 1 }, (_, b) => {
        const [x, y] = at(b);
        return <rect key={b} className="m blk" style={{ '--i': b }} x={x} y={y} width={B} height={B} fill={`url(#${id})`} />;
      })}
      <g className="m blk" style={{ '--i': f.blocks - 1 }}>
        {f.fullRows > 0 && <rect x={lx} y={ly} width={B} height={f.fullRows * CW} fill={`url(#${id})`} />}
        {f.part > 0 && <rect x={lx} y={ly + f.fullRows * CW} width={f.part * CW} height={CW} fill={`url(#${id})`} />}
        {p.open && <rect className="dash" x={lx - 0.5} y={ly - 0.5} width={B + 1} height={B + 1} />}
      </g>
    </svg>
  );
}

function ReleaseMarks() {
  const H = 56, Y = 44, X = 150;
  return (
    <svg className="proof-marks" data-kind="release" viewBox={`0 0 ${VW} ${H}`} aria-hidden="true" focusable="false">
      <path className="m dash" style={{ '--i': 0 }} d={`M2 ${Y} H${X - 12}`} />
      <g className="m" style={{ '--i': 1 }}>
        <circle className="ring" cx={X} cy={Y} r="9" />
        <circle className="node" cx={X} cy={Y} r="4.5" />
      </g>
      <path className="m" style={{ '--i': 2 }} d={`M${X + 12} ${Y} H${VW - 3} M${VW - 11} ${Y - 6} L${VW - 3} ${Y} L${VW - 11} ${Y + 6}`} />
      <g className="m flag" style={{ '--i': 3 }}>
        <path d={`M${X} ${Y - 9} V4`} />
        <path className="cloth" d={`M${X} 4 H${X + 46} L${X + 38} 14 L${X + 46} 24 H${X} Z`} />
      </g>
    </svg>
  );
}

function ProofMarks({ row, id }) {
  const p = proofOf(row);
  if (p.kind === 'count') return <CountMarks p={p} />;
  if (p.kind === 'span') return <SpanMarks p={p} />;
  if (p.kind === 'field') return <FieldMarks p={p} id={id} />;
  if (p.kind === 'release') return <ReleaseMarks />;
  return null;
}

// Where this skill's proof stands in the room's cabinet (two across, three high, in reading
// order): a small map with its cubby lit. Shown only while the live room stands beside the page,
// where the page carries the words and the cabinet the proof; it is the line between the two.
function Locator({ at, n }) {
  const cols = 2;
  const rowsN = Math.ceil(n / cols);
  return (
    <svg className="proof-loc" viewBox={`0 0 ${cols * 18 - 4} ${rowsN * 14 - 4}`} aria-hidden="true" focusable="false">
      {Array.from({ length: n }, (_, k) => (
        <rect key={k} className={k === at ? 'on' : undefined} x={(k % cols) * 18 + 0.5} y={Math.floor(k / cols) * 14 + 0.5} width="13" height="9" rx="1" />
      ))}
    </svg>
  );
}

export function Skills() {
  const rows = SKILLS.rows;
  const [cardRef, cardInView] = useInView(0.15);
  const [gridRef, gridInView] = useInView(0.25);
  const uid = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  return (
    <section id="skills">
      <div className="wrap">
        <ChapterHead id="skills" comment={'// ' + SKILLS.label}>
          {SKILLS.headline.before}<em>{SKILLS.headline.pivot}</em>{SKILLS.headline.after}
        </ChapterHead>
        <div ref={cardRef} className={`izzet-card izzet-red${cardInView ? ' in-view' : ''}`}>
          <svg className="izzet-seal" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
            <rect x="0.5" y="0.5" width="99" height="99" pathLength="1" vectorEffect="non-scaling-stroke" />
          </svg>
          <span className="izzet-corner tl" aria-hidden="true" />
          <span className="izzet-corner tr" aria-hidden="true" />
          <span className="izzet-corner bl" aria-hidden="true" />
          <span className="izzet-corner br" aria-hidden="true" />
          <div className="skills-grid">
            <div className="skills-intro">
              <p className="dim reveal section-lede tight" data-delay="1">
                {SKILLS.lede}
              </p>
            </div>
            <ol ref={gridRef} className={`proof-grid${gridInView ? ' counted' : ''}`} id="skills-table">
              {rows.map((r, i) => (
                <li className="proof-tile" key={r.name} data-kind={proofOf(r).kind} {...hover('skills', 'row', i)}>
                  <div className="proof-head">
                    <span className="idx">{String(i + 1).padStart(2, '0')}</span>
                    <h3 className="name"><a href={r.href}>{r.name} <span aria-hidden="true">→</span></a></h3>
                  </div>
                  <div className="proof"><span className="fig">{r.fig}</span> <span className="unit">{r.unit}</span></div>
                  <ProofMarks row={r} id={uid + '-f' + i} />
                  <div className="use">{r.use}</div>
                  <Locator at={i} n={rows.length} />
                </li>
              ))}
            </ol>
          </div>
        </div>
      </div>
    </section>
  );
}

export function Feature() {
  const [active, setActive] = useState(0);
  const reduced = usePrefersReducedMotion();
  const userTookOver = useRef(false);
  const pipeRef = useRef(null);
  const nodes = FEATURE.nodes;
  const total = nodes.length;
  const claim = (i) => { userTookOver.current = true; setActive(i); emit('engine', { step: i }); };
  // One demo cycle on viewport entry: advances every 1.6s through all steps,
  // then freezes on the last step. Hover/focus/tap takes over permanently.
  // Skipped under prefers-reduced-motion.
  useEffect(() => {
    if (reduced) return;
    const el = pipeRef.current;
    if (!el) return;
    let timer = 0;
    const io = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      io.disconnect();
      let step = 0;
      const tick = () => {
        if (userTookOver.current) return;
        step += 1;
        if (step >= total) return;
        setActive(step);
        timer = window.setTimeout(tick, 1600);
      };
      timer = window.setTimeout(tick, 1600);
    }, { threshold: 0.4 });
    io.observe(el);
    return () => { io.disconnect(); if (timer) window.clearTimeout(timer); };
  }, [reduced, total]);
  return (
    <section id="feature">
      <div className="wrap">
        <ChapterHead id="feature" as="h3" size="long">
          {FEATURE.headline.before}<em>{FEATURE.headline.pivot}</em>{FEATURE.headline.after}
        </ChapterHead>
        <div className="feature reveal">
          <div className="feature-grid">
            <div>
              {FEATURE.paragraphs.map((p, i) => (
                <p className="dim" key={i}>{p}</p>
              ))}
              <p className="feature-evidence">
                {FEATURE.stats.map((s, i) => (
                  <Fragment key={s.v}>
                    {i > 0 && <span aria-hidden="true">·</span>}
                    {i > 0 && ' '}
                    <strong>{s.v}</strong>
                    {' ' + s.k + (i < FEATURE.stats.length - 1 ? ' ' : '')}
                  </Fragment>
                ))}
              </p>
              <a className="hero-link mono" href="/work/mtgban/">Read the MTGBAN story →</a>
            </div>
            <div>
              <div
                className="pipe"
                role="group"
                aria-label="MTGBAN daily pipeline: tap, hover, or focus a step to advance"
                ref={pipeRef}
              >
                <div className="t-eyebrow" style={{ marginBottom: 4 }}>
                  {FEATURE.dag}
                </div>
                {nodes.map((n, i) => (
                  <Fragment key={i}>
                    <div
                      className={`pipe-node${active === i ? ' active' : ''}`}
                      role="button"
                      tabIndex={0}
                      aria-current={active === i ? 'step' : undefined}
                      onMouseEnter={() => claim(i)}
                      onFocus={() => claim(i)}
                      onClick={() => claim(i)}
                      onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); claim(i); } }}
                    >
                      <span className="glyph" aria-hidden="true">{n.glyph}</span>
                      <div>
                        <div className="nm">{n.nm}</div>
                        <div className="ss">{n.ss}</div>
                      </div>
                      <span className="pipe-status" data-active={active === i || undefined}>
                        {active > i ? '✓ ' + FEATURE.statuses.done : active === i ? '● ' + FEATURE.statuses.active : '○ ' + FEATURE.statuses.waiting}
                      </span>
                    </div>
                    {i < nodes.length - 1 && <div className="pipe-arrow">│</div>}
                  </Fragment>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
