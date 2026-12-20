import { useEffect, useState, useRef } from 'react';
import ThemeSwitch from '../components/ThemeSwitch.jsx';

const NAV = [
  { id: 'home',      label: 'Home',    num: '~' },
  { id: 'about',     label: 'About',   num: '01' },
  { id: 'skills',    label: 'Skills',  num: '02' },
  { id: 'portfolio', label: 'Work',    num: '03' },
  { id: 'resume',    label: 'Resume',  num: '04' },
  { id: 'writing',   label: 'Writing', num: '05' },
];

// Where the bar has no room for the section links (styles.css hides them under 62.5em), they sit
// behind one labelled button instead, in a list that grows out of the button's corner
// (effects.css). A disclosure, not a menu widget: the links stay links. Escape, a click outside,
// focus leaving it, or a choice closes it.
function SectionMenu({ active, onPick }) {
  const [open, setOpen] = useState(false);
  const wrapRef = useRef(null);
  const btnRef = useRef(null);
  const listRef = useRef(null);
  const byKey = useRef(false);
  useEffect(() => {
    if (!open) return;
    if (byKey.current) listRef.current?.querySelector('a')?.focus();
    const onDown = (e) => { if (!wrapRef.current?.contains(e.target)) setOpen(false); };
    const onKey = (e) => {
      if (e.key !== 'Escape') return;
      setOpen(false);
      btnRef.current?.focus();
    };
    document.addEventListener('pointerdown', onDown);
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('pointerdown', onDown);
      document.removeEventListener('keydown', onKey);
    };
  }, [open]);
  return (
    <div
      className="nav-menu-wrap"
      ref={wrapRef}
      onBlur={(e) => { if (open && e.relatedTarget && !e.currentTarget.contains(e.relatedTarget)) setOpen(false); }}
    >
      <button
        ref={btnRef}
        type="button"
        className="nav-menu-btn"
        aria-expanded={open}
        aria-controls="nav-menu"
        onClick={(e) => { byKey.current = e.detail === 0; setOpen((o) => !o); }}
      >
        Menu <span className="nav-menu-caret" aria-hidden="true">▾</span>
      </button>
      <ul className="nav-menu" id="nav-menu" ref={listRef} data-open={open || undefined} aria-label="Sections">
        {NAV.map((n) => (
          <li key={n.id}>
            <a
              href={`/#${n.id}`}
              aria-current={active === n.id ? 'location' : undefined}
              tabIndex={open ? undefined : -1}
              onClick={(e) => { setOpen(false); onPick(e, `#${n.id}`); }}
            >
              <span className="num" aria-hidden="true">{n.num}</span>
              <span>{n.label}</span>
            </a>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default function Nav({ active, onHome, mode, onModeChange }) {
  const [scrolled, setScrolled] = useState(false);
  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 12);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);
  const handleNav = (e, hash) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button > 0) return;
    e.preventDefault();
    onHome(hash);
  };
  return (
    <nav className={`nav${scrolled ? ' scrolled' : ''}`}>
      <a className="skip-link" href="#main-content">Skip to content</a>
      <a href="/" className="brand" onClick={(e) => handleNav(e, '#home')}>
        <span className="dot"/>
        <span>chris<span className="accent">@</span>home</span>
      </a>
      <div className="nav-links">
        {NAV.map((n) => (
          <a
            key={n.id}
            href={`/#${n.id}`}
            className={active === n.id ? 'active' : ''}
            onClick={(e) => handleNav(e, `#${n.id}`)}
          >
            <span>{n.label}</span>
          </a>
        ))}
        {/* After the bar's own links, so the walk HUD's first .nav match is still the bar's link. */}
        <SectionMenu active={active} onPick={handleNav} />
        <ThemeSwitch mode={mode} onChange={onModeChange} />
        <a href="/#contact" className="cta" onClick={(e) => handleNav(e, '#contact')}>Contact</a>
      </div>
    </nav>
  );
}
