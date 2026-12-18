import { useEffect, useRef, useState, useSyncExternalStore } from 'react';
import MagicCardFace from './MagicCardFace.jsx';
import PageIndex from './PageIndex.jsx';
import { ROLE, HERO } from '../content/site.js';
import { emit, isLive, notLive, watchLive } from '../world/bridge.js';

// Walk mode's entry control and HUD (WalkHud.jsx) is fetched only once the room is live, by an
// effect in Hero into its state, not through lazy/Suspense: a Suspense boundary that showed its
// fallback holds its reveal for about 300 ms (React's throttle), even with the chunk preloaded. A
// failed request, the script or its stylesheet (Vite's CSS preload rejects the same promise),
// stores NoWalk and leaves the page as it is without the room's walk mode, as App.jsx does for World.

// Without the HUD there is no way back out of walk mode (no Read as page, no Escape, no walk.css),
// so a #walk link or Back into #walk is turned straight back into the page. It keeps the walk
// button's held place (WALK_SLOT, below), so the hero's text stays where it was laid out.
function NoWalk() {
  useEffect(() => {
    const html = document.documentElement;
    const out = () => {
      if (html.getAttribute('data-walk') !== 'on') return;
      const asked = new CustomEvent('walk:request', { cancelable: true, detail: { action: 'exit' } });
      if (window.dispatchEvent(asked)) ['data-walk-panel', 'data-walk', 'data-walk-station'].forEach((a) => html.removeAttribute(a));
    };
    out();
    const mo = new MutationObserver(out);
    mo.observe(html, { attributes: true, attributeFilter: ['data-walk'] });
    return () => mo.disconnect();
  }, []);
  return WALK_SLOT;
}

/* ───────── MTG Card with cursor-tracking tilt + glow follow ─────────
   The card content lives in MagicCardFace (shared with the contact
   section's MagicShowcaseCard). This wrapper just attaches the
   pointer-tilt interaction. */
function MagicCard() {
  const ref = useRef(null);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const mql = window.matchMedia('(prefers-reduced-motion: reduce)');
    const onMove = (e) => {
      const r = el.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width;
      const y = (e.clientY - r.top) / r.height;
      const rx = (0.5 - y) * 10;
      const ry = (x - 0.5) * 12;
      el.style.transform = `perspective(1100px) rotateX(${rx}deg) rotateY(${ry}deg) translateZ(0)`;
      el.style.setProperty('--mx', `${x * 100}%`);
      el.style.setProperty('--my', `${y * 100}%`);
      emit('card', { tilt: { x: x * 2 - 1, y: y * 2 - 1 } });
    };
    const onLeave = () => { el.style.transform = ''; emit('card', { tilt: { x: 0, y: 0 } }); };
    const attach = () => {
      el.addEventListener('mousemove', onMove);
      el.addEventListener('mouseleave', onLeave);
    };
    const detach = () => {
      el.removeEventListener('mousemove', onMove);
      el.removeEventListener('mouseleave', onLeave);
      el.style.transform = '';
    };
    const sync = () => { mql.matches ? detach() : attach(); };
    sync();
    mql.addEventListener('change', sync);
    return () => {
      mql.removeEventListener('change', sync);
      detach();
    };
  }, []);

  return <MagicCardFace ref={ref} />;
}

// Only the MTG card: the terminals are gone.
function HeroTerminal() {
  return <MagicCard />;
}

// The walk button's place, held from the first paint wherever the room is expected (world.css
// shows it only under data-world-split, and invisibly), until WalkHud's own button replaces it, so
// the hero's text does not move when the button arrives. The same element and classes give it the
// same box; disabled, inert and aria-hidden, it is never focused or announced.
const WALK_SLOT = (
  <button type="button" className="hero-link mono walk-slot" tabIndex={-1} disabled inert aria-hidden="true">
    <span className="hero-link-label">Walk the workshop</span><span className="arrow">&rarr;</span>
  </button>
);

// In the live room's split the page's own card is hidden (world.css) and the room's card stands
// to the right of the document column: the pointer over that side tilts it and a click turns it
// over. The keyboard turns it with a button that exists only while the room is live.
function Hero() {
  const live = useSyncExternalStore(watchLive, isLive, notLive);
  const [flipped, setFlipped] = useState(false);
  // WalkHud's component (or NoWalk), loaded the first time the room is live and kept from then on.
  const [Hud, setHud] = useState(null);
  useEffect(() => {
    if (!live || Hud) return;
    let on = true;
    import('./WalkHud.jsx').then((m) => m.default, () => NoWalk).then((C) => { if (on) setHud(() => C); });
    return () => { on = false; };
  }, [live, Hud]);
  const turn = () => { setFlipped(!flipped); emit('card', { flipped: !flipped }); };
  const station = (e) => {
    const wrap = e.currentTarget.querySelector('.wrap').getBoundingClientRect();
    const r = e.currentTarget.getBoundingClientRect();
    return e.clientX > wrap.right && { x: ((e.clientX - wrap.right) / (r.right - wrap.right)) * 2 - 1, y: ((e.clientY - r.top) / r.height) * 2 - 1 };
  };
  const onMove = (e) => emit('card', { tilt: station(e) || { x: 0, y: 0 } });
  const onLeave = () => emit('card', { tilt: { x: 0, y: 0 } });
  const onClick = (e) => { if (station(e)) turn(); };
  return (
    <section className="hero" id="home" {...(live && { onPointerMove: onMove, onPointerLeave: onLeave, onClick })}>
      <div className="hero-ignite" aria-hidden="true" />
      <div className="wrap">
        <div className="hero-grid">
          <div className="hero-copy">
            <h1 className="hero-headline hl">
              <span className="sub">{ROLE}</span>
              <span className="hl-line" style={{ '--d': '0.1s' }}>{HERO.headline[0].before}<span className="italic ignite" style={{ '--di': '0.4s' }}>{HERO.headline[0].pivot}</span></span>
              <span className="hl-line" style={{ '--d': '0.2s' }}>{HERO.headline[1].before}</span>
              <span className="hl-line" style={{ '--d': '0.3s' }}>{HERO.headline[2].before}<span className="italic ignite" style={{ '--di': '0.6s' }}>{HERO.headline[2].pivot}</span>{HERO.headline[2].after}</span>
            </h1>
            <p className="hero-lede hl-fade" style={{ '--d': '0.55s' }}>
              {HERO.lede.map((s, i) => (typeof s === 'string' ? s : <strong key={i}>{s.strong}</strong>))}
            </p>
            <div className="hero-cta hl-fade" style={{ '--d': '0.72s' }}>
              <div className="hero-actions">
                <a href="#contact" className="btn btn-primary mono">Let's talk <span className="arrow">→</span></a>
                <a href="#portfolio" className="btn mono">View case studies <span className="arrow">→</span></a>
                <a href="/cv/Chris_Pachulski_Resume.pdf" className="hero-link mono" download><span className="hero-link-label">Download CV</span><span className="arrow arrow-down" aria-hidden="true">↓</span></a>
                {live && Hud ? <Hud /> : WALK_SLOT}
              </div>
            </div>
            <PageIndex />
          </div>
          <div className="hl-card">
            <HeroTerminal />
            {live && <button type="button" className="card-turn" aria-pressed={flipped} onClick={turn}>Turn the card over</button>}
          </div>
        </div>
      </div>
    </section>
  );
}

export default Hero;
