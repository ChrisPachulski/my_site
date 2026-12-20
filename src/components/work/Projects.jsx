import { workPath } from '../../lib/router.js';
import { Fragment, useState, useEffect, useLayoutEffect, useRef, useSyncExternalStore } from 'react';
import { PROJECTS, CATEGORIES, PORTFOLIO } from '../../content/site.js';
import useGlide from '../../lib/useGlide.js';
import { capture, fold, play, haltScroll, scrollGlide } from '../../lib/flip.js';
import { emit } from '../../world/bridge.js';
import { ChapterHead } from '../Chapter.jsx';
import { landOn } from '../../lib/landOn.js';
import ProjectRow from './ProjectRow.jsx';
import CaseStudy from './CaseStudy.jsx';
import './work.css';

// Where a row is put when the page brings it to the reader: just under the fixed nav.
const NAV_CLEAR = 96;

// In the room, #walk owns history. Opening a case file there should
// not overwrite the page URL or add a second Back step to exit the room.
function watchWalk(notify) {
  const observer = new MutationObserver(notify);
  observer.observe(document.documentElement, { attributes: true, attributeFilter: ['data-walk'] });
  return () => observer.disconnect();
}
const inWalk = () => document.documentElement.dataset.walk === 'on';

export function Projects({ projectId = null, onNavigate }) {
  const [filter, setCat] = useState('all');
  const [walkId, setWalkId] = useState(null);
  const walking = useSyncExternalStore(watchWalk, inWalk, () => false);
  const currentId = walking ? walkId : projectId;
  const selected = PROJECTS.find(p => p.id === currentId);
  // A Back or Forward entry can point outside the current tab.
  const cat = selected && selected.category !== filter ? 'all' : filter;
  const filtered = PROJECTS.filter(CATEGORIES.find(c => c.id === cat).filter);
  const expanded = selected ? filtered.indexOf(selected) : null;
  const setExpanded = (i) => {
    const id = i === null ? null : filtered[i].id;
    if (walking) setWalkId(id);
    else if (id !== projectId) onNavigate(id ? workPath(id) : '/#portfolio');
  };
  useEffect(() => {
    emit('projects', { category: cat, open: currentId });
  }, [cat, currentId]);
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
  useLayoutEffect(() => {
    play(flipRef.current);
    flipRef.current = null;
    const t = then.current;
    then.current = null;
    // Direct entry and history traversal have no FLIP animation to anchor
    // the project. Hold its position through late font and game layout.
    if (!t && currentId && !walking && !window.location.hash) {
      const row = rowAt(expanded);
      if (row) {
        row.focus({ preventScroll: true });
        // A history traversal restores its old scroll offset after popstate.
        // Align once that restoration has landed, before the next paint.
        const frame = requestAnimationFrame(() => landOn(row.id, { behavior: 'instant' }));
        return () => cancelAnimationFrame(frame);
      }
    }
    const row = t && rowAt(t.row);
    if (!row) return;
    if (t.focus) row.focus({ preventScroll: true });
    if (t.reveal && row.getBoundingClientRect().bottom > window.innerHeight - 180) {
      scrollGlide(row.getBoundingClientRect().top - NAV_CLEAR);
    }
  }, [cat, expanded, currentId, walking]);

  // A row opens or closes its case study; a second press during the move turns it from where it is.
  const toggle = (i, e) => {
    const opening = expanded !== i;
    halt();
    const at = capture(listRef.current, { keep: e.currentTarget });
    fold(at, openPanel());
    flipRef.current = at;
    then.current = opening ? { row: i, reveal: true } : null;
    setExpanded(opening ? i : null);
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
  };
  const openNext = (i) => {
    halt();
    flipRef.current = capture(listRef.current, { keep: rowAt(i), to: NAV_CLEAR, cut: true });
    then.current = { row: i, focus: true };
    setExpanded(i);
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
            const detailId = `project-${p.id}-detail`;
            const wide = i === 0 || (i === filtered.length - 1 && i % 2 === 1);
            return (
              <Fragment key={p.id}>
                <ProjectRow
                  project={p} index={i} wide={wide} isOpen={isOpen} detailId={detailId}
                  onToggle={(e) => toggle(i, e)}
                />
                {isOpen && (
                  <CaseStudy
                    project={p} index={i} next={filtered[i + 1]} detailId={detailId}
                    onClose={() => closeFromFoot(i)} onNext={() => openNext(i + 1)}
                  />
                )}
              </Fragment>
            );
          })}
        </div>
      </div>
    </section>
  );
}
