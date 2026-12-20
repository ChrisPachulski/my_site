import { useState, useEffect, useRef } from 'react';

export function useSectionTracking(onHomePage) {
  const [active, setActive] = useState('home');
  // When a nav link is clicked, we set `active` directly and remember the
  // id + an expiry time. While the lock is live, the IntersectionObserver
  // below won't overwrite `active` — keeps the highlight on the clicked
  // section instead of flickering through every section the smooth-scroll
  // passes over.
  const navClickRef = useRef({ id: null, until: 0 });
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

  return { active, setActive, navClickRef };
}
