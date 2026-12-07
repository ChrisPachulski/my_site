import { Fragment, useState, useEffect, useRef, useSyncExternalStore } from 'react';
import usePrefersReducedMotion from './featured/usePrefersReducedMotion.js';
import { ABOUT, SKILLS, FEATURE } from '../content/site.js';
import { emit, hover, isLive, notLive, watchLive } from '../world/bridge.js';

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
        <div className="section-label reveal"><span className="num">01</span> / about</div>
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
              <h2 className="reveal izzet-split">
                <span className="izzet-text-left">{ABOUT.headline.before}</span>
                <em>{ABOUT.headline.pivot}</em>
                <span className="izzet-text-right">
                  {ABOUT.headline.after.split('\n').flatMap((line, i) => (i ? [<br key={i} />, line] : [line]))}
                </span>
              </h2>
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

export function Skills() {
  const rows = SKILLS.rows;
  const [tableRef, inView] = useInView(0.2);
  const [cardRef, cardInView] = useInView(0.15);
  const live = useSyncExternalStore(watchLive, isLive, notLive);
  return (
    <section id="skills">
      <div className="wrap">
        <div className="section-label reveal">
          <span className="num">02</span> <span style={{ whiteSpace: 'nowrap' }}>/ skills &nbsp;</span> <span className="mute">{'// ' + SKILLS.label}</span>
        </div>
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
              <h2 className="reveal izzet-split section-headline">
                <span className="izzet-text-left">{SKILLS.headline.before}</span>
                <em>{SKILLS.headline.pivot}</em>
                <span className="izzet-text-right">{SKILLS.headline.after}</span>
              </h2>
              <p className="dim reveal section-lede tight" data-delay="1">
                {SKILLS.lede}
              </p>
            </div>
            <div className="skills-table reveal" data-delay="2" id="skills-table" ref={tableRef}>
              <div className="skills-head">
                <div>#</div><div>Tool</div><div className="use-col">Where I use it</div><div>Years</div><div className="bar-col">Depth / 100</div>
              </div>
              {rows.map((r, i) => (
                <div className={`skill-row${inView ? ' in-view' : ''}`} key={r.name} tabIndex={live ? 0 : undefined} {...hover('skills', 'row', i)}>
                  <div className="idx">{String(i+1).padStart(2,'0')}</div>
                  <div className="name">{r.name} {r.daily && <span className="accent" title="Daily driver">●</span>}</div>
                  <div className="use">{r.use}</div>
                  <div className="yrs">{r.yrs}</div>
                  <div className="skill-bar" role="meter" aria-label={`${r.name} depth`} aria-valuemin={0} aria-valuemax={100} aria-valuenow={r.depth}>
                    <div className="skill-bar-fill" style={{ '--depth': inView ? r.depth / 100 : 0, transitionDelay: `${i * 90}ms` }}/>
                  </div>
                </div>
              ))}
            </div>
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
        <div className="feature reveal">
          <div className="feature-grid">
            <div>
              <span className="tag">{FEATURE.tag}</span>
              <h3>{FEATURE.headline.before}<em>{FEATURE.headline.pivot}</em>{FEATURE.headline.after}</h3>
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
