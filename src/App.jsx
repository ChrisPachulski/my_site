import { useState, useEffect, useLayoutEffect, useRef, lazy, Suspense, useCallback, useSyncExternalStore } from 'react';
import { flushSync } from 'react-dom';
import Hero from './components/Hero.jsx';
import { About, Skills, Feature } from './components/AboutSkills.jsx';
import { Projects, Resume, Writing, Contact } from './components/Sections.jsx';
import Article from './components/Article.jsx';
import NotFound from './components/NotFound.jsx';
import ThemeSwitch from './components/ThemeSwitch.jsx';
import { useRoute, articlePath } from './lib/router.js';
import { getPost } from './lib/blog.js';
import modeWipe from './lib/modeWipe.js';
import { grower, takeOrigin } from './lib/growPanel.js';
import './components/effects.css';

// Guarded like World's loader below: a failed script or stylesheet request drops the game's tile instead
// of blanking the page (master blanked it).
const GhostMatch = lazy(() => import('./components/ghostmatch/GhostMatch.jsx').catch(() => ({ default: () => null })));
// The room's component, loaded into App's state rather than through lazy/Suspense: a Suspense
// boundary that showed its fallback holds its reveal for about 300 ms (React's throttle), even
// with the chunk already fetched. A chunk that fails to load resolves null and leaves today's
// page: the room is decoration, never a dependency. The server build drops the import entirely,
// so no world chunk is emitted into dist-ssr.
const loadWorld = import.meta.env.SSR
  ? null
  : () => import('./components/World.jsx').then((m) => m.default, () => null);

// The head script's guess (vite.config.js) puts <html> in the room's split layout before the first
// paint; World.jsx takes it away when the room is not to be. When World's chunk itself fails to
// load, nothing would, and the page would sit in its column beside an empty half: so it is taken
// away here, keeping the visitor's place as World.jsx's placeOf does. The anchor is never a
// section's own top above the line: what reflows is inside the sections, not their tops.
const SPLIT_SECTIONS = ['home', 'about', 'skills', 'feature', 'portfolio', 'resume', 'writing', 'contact'];
function dropSplit() {
  const html = document.documentElement;
  if (!html.hasAttribute('data-world-split')) return;
  const LINE = 81, vh = window.innerHeight;                           // just under the 80 px nav
  const top = (el) => el.getBoundingClientRect().top;
  const hashId = decodeURIComponent(window.location.hash.slice(1));
  const hash = SPLIT_SECTIONS.includes(hashId) ? document.getElementById(hashId) : null;
  const section = SPLIT_SECTIONS.map((id) => document.getElementById(id))
    .find((s) => { const r = s?.getBoundingClientRect(); return r && r.top <= LINE && r.bottom > LINE; });
  let el = null, at = 0, frac = null;
  if (window.scrollY < 1) el = null;                                  // at the very top: nothing to keep
  else if (hash && top(hash) > -2 && top(hash) < vh - 120) el = hash;
  else if (section) {
    const hit = document.elementFromPoint((section.querySelector('.wrap') ?? section).getBoundingClientRect().left + 24, LINE);
    if (hit && hit !== section && section.contains(hit) && hit.getBoundingClientRect().height <= vh) el = hit;
    else { const r = section.getBoundingClientRect(); el = section; frac = (LINE - r.top) / Math.max(1, r.height); }
  }
  if (el) at = top(el);
  html.removeAttribute('data-world-split');
  if (!el) return;
  const r = el.getBoundingClientRect();                               // forces the new layout
  const by = frac == null ? r.top - at : r.top + frac * r.height - LINE;
  if (Math.abs(by) >= 1) window.scrollBy({ top: by, behavior: 'instant' });
}

const ACCENT = 'violet';
const MODE_STORAGE_KEY = 'display-mode';
const TRANSITION_MS = 520;
const HOME_TITLE = 'Chris Pachulski · Agent Systems & Data Platforms';
// Route-dependent head tags the build writes into each URL's own HTML file.
const HEAD_TAGS = 'meta[name="description"], meta[name="robots"], link[rel="canonical"], meta[property^="og:"], meta[name^="twitter:"], script[type="application/ld+json"]';

function readStoredMode() {
  if (typeof window === 'undefined') return 'after-hours';
  try {
    return window.localStorage.getItem(MODE_STORAGE_KEY) === 'office-hours'
      ? 'office-hours'
      : 'after-hours';
  } catch {
    return 'after-hours';
  }
}

function ensureOrbitronLoaded() {
  if (typeof document === 'undefined') return;
  if (document.getElementById('font-orbitron')) return;
  const link = document.createElement('link');
  link.id = 'font-orbitron';
  link.rel = 'stylesheet';
  link.href = 'https://fonts.googleapis.com/css2?family=Orbitron:wght@600&display=swap';
  document.head.appendChild(link);
}

function applyMode(mode) {
  const html = document.documentElement;
  if (mode === 'office-hours') {
    html.removeAttribute('data-vibe');
    html.setAttribute('data-theme', 'light');
  } else {
    html.setAttribute('data-vibe', 'cyberpunk');
    html.setAttribute('data-theme', 'dark');
    ensureOrbitronLoaded();
  }
}

// Hydration-aware flag: false on the server and during hydration, true once the client has it.
const noop = () => () => {};

// A jump to a home section keeps aiming at it while the page above it is still laying out: coming
// from an article or the 404, the game's tile (its own chunk) lands above the sections a few frames
// after the jump starts and pushes them down, and a smooth scroll does not follow its target. The
// aim is held until the visitor scrolls, presses or types, or for 1.5 s.
let stopLanding = () => {};
function landOn(id) {
  stopLanding();
  const el = document.getElementById(id);
  if (!el) return;
  el.scrollIntoView({ block: 'start' });                                 // smooth by CSS scroll-behavior, which honours reduced motion
  const main = document.getElementById('main-content');
  if (!main || !('ResizeObserver' in window)) return;
  const docTop = () => el.getBoundingClientRect().top + window.scrollY;
  let aim = docTop();
  const ro = new ResizeObserver(() => {
    const now = docTop();
    if (Math.abs(now - aim) < 1) return;
    aim = now;
    el.scrollIntoView({ block: 'start' });
  });
  ro.observe(main);
  const inputs = ['wheel', 'touchstart', 'keydown', 'pointerdown'];
  const stop = () => {
    ro.disconnect();
    clearTimeout(timer);
    inputs.forEach((t) => window.removeEventListener(t, stop, true));
    stopLanding = () => {};
  };
  inputs.forEach((t) => window.addEventListener(t, stop, { capture: true, passive: true }));
  const timer = setTimeout(stop, 1500);
  stopLanding = stop;
}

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

function Nav({ active, onHome, mode, onModeChange }) {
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

function HomeContent({ active, onHome, onArticleOpen, gmDone, onGmComplete, mode, onModeChange, hydrated }) {
  return (
    <>
      <Nav active={active} onHome={onHome} mode={mode} onModeChange={onModeChange} />
      <main id="main-content" tabIndex={-1}>
        <Hero />
        {hydrated && !gmDone && (
          <Suspense fallback={null}>
            <GhostMatch onComplete={onGmComplete} />
          </Suspense>
        )}
        <About />
        <Skills />
        <Feature />
        <Projects />
        <Resume />
        <Writing onArticleOpen={onArticleOpen} />
        <Contact />
      </main>
    </>
  );
}

function ArticlePage({ post, navigate, mode, onModeChange }) {
  return (
    <>
      <Nav
        active="writing"
        onHome={(hash) => navigate(`/${hash}`)}
        mode={mode}
        onModeChange={onModeChange}
      />
      <main id="main-content" tabIndex={-1} className="article-shell">
        <Article post={post} mode="page" onNavigate={navigate} />
      </main>
      <Contact />
    </>
  );
}

function NotFoundPage({ slug, navigate, mode, onModeChange }) {
  return (
    <>
      <Nav active="writing" onHome={(hash) => navigate(`/${hash}`)} mode={mode} onModeChange={onModeChange} />
      <main id="main-content" tabIndex={-1} className="article-shell">
        <NotFound onNavigate={navigate} slug={slug} />
      </main>
      <Contact />
    </>
  );
}

function ArticleModal({ post, onClose, navigate }) {
  const backdropRef = useRef(null);
  const dialogRef = useRef(null);
  const lastFocus = useRef(null);
  const growRef = useRef(null);
  // Escape, the close button and a click outside fold the reader back into its tile first
  // (lib/growPanel.js); the browser's Back closes it at once.
  const close = useCallback(() => {
    if (growRef.current) growRef.current.close(onClose);
    else onClose();
  }, [onClose]);

  // Before the first paint: the reader starts on the tile that opened it, when there is one.
  useLayoutEffect(() => {
    const g = grower(dialogRef.current, backdropRef.current);
    growRef.current = g;
    g.open(takeOrigin(post.slug));
    return () => { g.cancel(); growRef.current = null; };
  }, [post.slug]);

  useEffect(() => {
    lastFocus.current = document.activeElement;
    document.body.style.overflow = 'hidden';
    // aria-modal alone does not stop Tab: make the page behind the dialog
    // (its siblings in #root: nav and main) inert while it is open.
    const backdrop = backdropRef.current;
    const behind = [...backdrop.parentElement.children].filter((el) => el !== backdrop);
    behind.forEach((el) => { el.inert = true; });
    const onKey = (e) => { if (e.key === 'Escape') close(); };
    window.addEventListener('keydown', onKey);
    if (dialogRef.current) dialogRef.current.focus({ preventScroll: true });
    return () => {
      window.removeEventListener('keydown', onKey);
      document.body.style.overflow = '';
      behind.forEach((el) => { el.inert = false; });
      if (lastFocus.current && typeof lastFocus.current.focus === 'function') {
        lastFocus.current.focus({ preventScroll: true });
      }
    };
  }, [close]);

  return (
    <div
      ref={backdropRef}
      className="article-modal-backdrop"
      onClick={close}
      role="presentation"
    >
      <div
        className="article-modal-panel"
        ref={dialogRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby="article-title"
        tabIndex={-1}
        onClick={e => e.stopPropagation()}
      >
        <button
          className="article-modal-close"
          type="button"
          onClick={close}
          aria-label="Close article"
        >
          <span aria-hidden="true">×</span>
        </button>
        <Article post={post} mode="modal" onNavigate={navigate} />
      </div>
    </div>
  );
}

export default function App() {
  const { route, flowMode, navigate, back } = useRoute();
  const [active, setActive] = useState('home');
  const [gmDone, setGmDone] = useState(false);
  // GhostMatch is client-only: keep its lazy Suspense out of the SSR pass. The server snapshot
  // (false) is what hydration renders; React re-renders with true right after.
  const hydrated = useSyncExternalStore(noop, () => true, () => false);
  // null until the visitor (or another tab) picks a mode; until then the mode is the stored one,
  // read once hydrated, so the server and the first client render both say after-hours.
  const [chosenMode, setMode] = useState(null);
  const mode = chosenMode ?? (hydrated ? readStoredMode() : 'after-hours');
  const transitionTimerRef = useRef(0);
  // When a nav link is clicked, we set `active` directly and remember the
  // id + an expiry time. While the lock is live, the IntersectionObserver
  // below won't overwrite `active` — keeps the highlight on the clicked
  // section instead of flickering through every section the smooth-scroll
  // passes over.
  const navClickRef = useRef({ id: null, until: 0 });
  // World's component once its chunk has loaded (see loadWorld); kept after that.
  const [World, setWorld] = useState(null);

  useEffect(() => {
    document.documentElement.setAttribute('data-accent', ACCENT);
  }, []);
  // The real display-mode is reconciled after hydration through `mode` above. The pre-paint
  // inline script in index.html already applied data-theme/data-vibe, so this only syncs the
  // active ThemeSwitch segment while keeping the server and client first render identical so
  // hydration matches for office-hours visitors. Until then, CSS keyed on data-theme draws the
  // switch's selection (see the theme-switch rules in styles.css).

  // Cross-tab sync: a switch in another tab updates this one without
  // re-running the local choreography (the other tab already animated).
  useEffect(() => {
    const onStorage = (e) => {
      if (e.key !== MODE_STORAGE_KEY) return;
      const next = e.newValue === 'office-hours' ? 'office-hours' : 'after-hours';
      applyMode(next);
      setMode(next);
    };
    window.addEventListener('storage', onStorage);
    return () => window.removeEventListener('storage', onStorage);
  }, []);

  const handleModeChange = useCallback((next) => {
    if (next !== 'after-hours' && next !== 'office-hours') return;
    const html = document.documentElement;
    try { window.localStorage.setItem(MODE_STORAGE_KEY, next); } catch { /* ignore */ }
    // Without the live room the new register spreads from the switch; with it, the page's colours
    // ease and the room crossfades on their clock.
    const to = document.querySelector(`.theme-switch-seg[data-mode="${next}"]`);
    if (modeWipe(to, () => { applyMode(next); flushSync(() => setMode(next)); })) return;
    html.classList.add('mode-transitioning');
    applyMode(next);
    setMode(next);
    if (transitionTimerRef.current) window.clearTimeout(transitionTimerRef.current);
    transitionTimerRef.current = window.setTimeout(() => {
      html.classList.remove('mode-transitioning');
      transitionTimerRef.current = 0;
    }, TRANSITION_MS + 40);
  }, []);

  // Scroll reveals for every `.reveal` node on the current page. It lives here
  // rather than in Hero because article and 404 pages render Contact without a
  // Hero, and re-runs per route so freshly mounted nodes get observed too.
  useEffect(() => {
    const nodes = document.querySelectorAll('.reveal:not(.in-view)');
    if (!('IntersectionObserver' in window)) {
      nodes.forEach(n => n.classList.add('in-view'));
      return;
    }
    const io = new IntersectionObserver((entries) => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          e.target.classList.add('in-view');
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0, rootMargin: '0px 0px -40px 0px' });
    nodes.forEach(n => io.observe(n));
    return () => io.disconnect();
  }, [route.name, route.slug, flowMode]);

  const onHomePage = route.name === 'home' || (route.name === 'article' && flowMode === 'modal');

  useEffect(() => {
    if (!onHomePage) return;
    // MTGBAN (#feature) is featured work, so while it holds the screen the nav marks Work.
    const ids = ['home','about','skills','feature','portfolio','resume','writing','contact'];
    const NAV_OF = { feature: 'portfolio' };
    // Deterministic active-section detection from scroll position. The
    // IntersectionObserver this replaced used rootMargin '-72px 0px -100%
    // 0px' which resolves to a degenerate (negative-height) root rect and
    // missed intersection updates on short-distance smooth scrolls (e.g.
    // home → about), leaving the previous link highlighted.
    // The active section is the LAST whose top has crossed the trip-line
    // (80px below viewport top — just below the fixed nav).
    let raf = 0;
    const TRIP_LINE = 80;
    const compute = () => {
      raf = 0;
      const lock = navClickRef.current;
      if (lock.id && performance.now() < lock.until) return;
      let current = ids[0];
      for (const id of ids) {
        const el = document.getElementById(id);
        if (!el) continue;
        const rect = el.getBoundingClientRect();
        if (rect.top - TRIP_LINE <= 2) current = id;              // a section scrolled to its anchor sits at 80 px give or take a fraction
        else break;
      }
      // At the foot of the page the last section holds the screen, though on a tall window its
      // top never reaches the trip-line.
      const foot = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
      if (foot && document.getElementById('contact')) current = 'contact';
      setActive(NAV_OF[current] ?? current);
    };
    const onScroll = () => {
      if (raf) return;
      raf = requestAnimationFrame(compute);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    compute();
    return () => {
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onScroll);
      if (raf) cancelAnimationFrame(raf);
    };
  }, [onHomePage]);

  // The room's chunk is fetched only on the home page (or under an article opened over it), and
  // only on the client: an effect runs after hydration.
  useEffect(() => {
    if (!onHomePage || World || !loadWorld) return;
    let on = true;
    loadWorld().then((C) => {
      if (!C) dropSplit();
      else if (on) setWorld(() => C);
    });
    return () => { on = false; };
  }, [onHomePage, World]);

  // A section asked for from another page: the jump waits for the home page to be on screen.
  const jumpRef = useRef(null);
  useEffect(() => {
    if (route.name !== 'home') return;
    const id = jumpRef.current;
    jumpRef.current = null;
    if (id) { landOn(id); return; }
    const hash = window.location.hash;
    if (!hash) return;
    const el = document.querySelector(hash);
    if (el) el.scrollIntoView({ behavior: 'instant', block: 'start' });
  }, [route.name]);

  // Route-dependent head. Crawlers read each URL's own prerendered head; after
  // a client-side navigation the live document copies HEAD_TAGS (description,
  // canonical, robots, Open Graph, Twitter, JSON-LD) from the new URL's file,
  // so the build stays their one source. The title is set at once, so it never
  // waits on the fetch (and dev, which serves index.html everywhere, keeps it).
  const headUrl = useRef(null);
  useEffect(() => {
    const post = route.name === 'article' ? getPost(route.slug) : null;
    if (route.name !== 'article') document.title = HOME_TITLE;
    else document.title = post ? `${post.title} — ${post.author || 'Chris Pachulski'}` : 'Not Found — Chris Pachulski';
    // Trailing slash: the prerendered file is /writing/<slug>/index.html.
    const url = route.name === 'article' ? `${articlePath(route.slug)}/` : '/';
    if (headUrl.current === null) headUrl.current = url;  // first page: the served head already matches
    if (url === headUrl.current) return;
    const ctrl = new AbortController();
    fetch(url, { signal: ctrl.signal })
      .then((r) => (r.ok ? r.text() : Promise.reject(new Error(r.status))))
      .then((html) => {
        const next = new DOMParser().parseFromString(html, 'text/html').head;
        document.head.querySelectorAll(HEAD_TAGS).forEach((el) => el.remove());
        document.head.append(...next.querySelectorAll(HEAD_TAGS));
        headUrl.current = url;
      })
      .catch(() => {});  // offline or superseded: keep the old tags
    return () => ctrl.abort();
  }, [route.name, route.slug]);

  const handleArticleOpen = (slug) => {
    navigate(articlePath(slug), { flowMode: 'modal' });
  };

  const handleHomeNav = (to) => {
    // '/#id' (the article and 404 pages' nav) is the same in-page anchor as '#id'.
    const target = to.startsWith('/#') ? to.slice(1) : to;
    if (target.startsWith('#')) {
      // Click-driven anchor: set the active nav link IMMEDIATELY to the
      // clicked id. Without this, the IntersectionObserver below lags
      // behind during smooth-scroll and lands on the wrong section.
      const id = target.slice(1);
      if (id) {
        setActive(id);
        navClickRef.current = { id, until: performance.now() + 1100 };
      }
      if (route.name !== 'home') {
        jumpRef.current = id || null;
        navigate('/');
      } else if (id) {
        landOn(id);
      }
    } else {
      // A new page (Older/Newer, a 404 suggestion, or leaving the modal for
      // the full article) opens at its top, not at the old page's offset.
      navigate(target);
      window.scrollTo({ top: 0, behavior: 'instant' });
    }
  };

  // The room behind the home page (and behind an article opened over it): client-only, after
  // hydration, in its own chunk; outside the route branches so opening an article keeps it.
  const world = hydrated && onHomePage && World ? <World /> : null;

  // HomeContent keeps one slot (the second, after the room) on the home page and under the
  // article modal alike, so opening or closing a post never remounts the page (as on master,
  // where the modal's fragment was the top-level return).
  const home = (
    <HomeContent
      active={active}
      onHome={handleHomeNav}
      onArticleOpen={handleArticleOpen}
      gmDone={gmDone}
      onGmComplete={() => setGmDone(true)}
      mode={mode}
      onModeChange={handleModeChange}
      hydrated={hydrated}
    />
  );
  let page = home;
  let modal = null;
  if (route.name === 'article') {
    const post = getPost(route.slug);
    if (!post) {
      page = <NotFoundPage slug={route.slug} navigate={handleHomeNav} mode={mode} onModeChange={handleModeChange} />;
    } else if (flowMode === 'modal') {
      modal = <ArticleModal post={post} onClose={back} navigate={handleHomeNav} />;
    } else {
      page = <ArticlePage post={post} navigate={handleHomeNav} mode={mode} onModeChange={handleModeChange} />;
    }
  }

  return (
    <>
      {world}
      {page}
      {modal}
    </>
  );
}
