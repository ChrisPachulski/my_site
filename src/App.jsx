import { useState, useEffect, useRef, lazy, Suspense, useSyncExternalStore } from 'react';
import Nav from './app/Navigation.jsx';
import ArticleModal from './app/ArticleModal.jsx';
import { useDisplayMode } from './app/useDisplayMode.js';
import { useRouteMetadata } from './app/useRouteMetadata.js';
import { useSectionTracking } from './app/useSectionTracking.js';
import { landOn } from './lib/landOn.js';
import { PROJECTS } from './content/site.js';
import { FLAGSHIPS } from './content/flagships.js';
import FlagshipStory from './components/work/FlagshipStory.jsx';
import Hero from './components/Hero.jsx';
import { About, Skills, Feature } from './components/AboutSkills.jsx';
import { Projects, Resume, Writing, Contact } from './components/Sections.jsx';
import Article from './components/Article.jsx';
import NotFound from './components/NotFound.jsx';
import { useRoute, articlePath } from './lib/router.js';
import { getPost } from './lib/blog.js';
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

// Hydration-aware flag: false on the server and during hydration, true once the client has it.
const noop = () => () => {};

function HomeContent({ projectId, navigate, active, onHome, onArticleOpen, gmDone, onGmComplete, mode, onModeChange, hydrated }) {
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
        <Projects projectId={projectId} onNavigate={navigate} />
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


export default function App({ initialPath = '/' }) {
  const { route, flowMode, navigate, back, backgroundId } = useRoute(initialPath);
  const story = route.name === 'work' && FLAGSHIPS.find(item => item.id === route.slug);
  const project = route.name === 'work' && PROJECTS.find(item => item.id === route.slug);
  const onHomePage = route.name === 'home' || !!project || (route.name === 'article' && flowMode === 'modal');
  const { active, setActive, navClickRef } = useSectionTracking(onHomePage);
  useRouteMetadata(route, story || project || null);
  const [gmDone, setGmDone] = useState(false);
  // GhostMatch is client-only: keep its lazy Suspense out of the SSR pass. The server snapshot
  // (false) is what hydration renders; React re-renders with true right after.
  const hydrated = useSyncExternalStore(noop, () => true, () => false);
  const { mode, handleModeChange } = useDisplayMode(hydrated);
  const [World, setWorld] = useState(null);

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
    if (!hash || window.history.state?.flowMode) return;
    const el = document.getElementById(hash.slice(1));
    if (el) el.scrollIntoView({ behavior: 'instant', block: 'start' });
  }, [route.name]);

  const handleArticleOpen = (slug) => {
    navigate(articlePath(slug), { flowMode: 'modal', backgroundId: project?.id });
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
      projectId={project?.id ?? backgroundId}
      navigate={navigate}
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
  if (story) {
    page = <>
      <Nav active="portfolio" onHome={handleHomeNav} mode={mode} onModeChange={handleModeChange} />
      <main id="main-content" tabIndex={-1} className="article-shell">
        <FlagshipStory story={story} />
      </main>
      <Contact />
    </>;
  } else if (route.name === 'missing' || (route.name === 'work' && !project)) {
    page = <NotFoundPage slug={route.slug} navigate={handleHomeNav} mode={mode} onModeChange={handleModeChange} />;
  } else if (route.name === 'article') {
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
