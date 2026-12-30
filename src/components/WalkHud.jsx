import { useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { createPortal } from 'react-dom';
import { OPEN_MODAL } from '../lib/openModal.js';
import '../world/walk.css';

// Walk mode's page side (SPEC.md, "Phase 3: walk mode"): the "Walk the workshop" entry control,
// rendered where Hero puts it, and the HUD, portalled to the top of <body>. The seam with the
// controller (src/world/walk.js) is written at the top of src/world/walk.css: attributes on
// <html> carry the state, a 'walk:request' window event carries the HUD's requests.

// Each station: its number and section as the page labels them, its name in the room (DESIGN.md,
// "The Room"), and the page element it lands on when the visitor reads as page from there.
const STATIONS = {
  card:      { num: '',   sec: 'hero',       name: 'The card',           at: 'the card',           land: '#home' },
  table:     { num: '',   sec: 'ghostmatch', name: 'The duelling table', at: 'the duelling table', land: 'main > .gm-tile-wrap' },
  about:     { num: '01', sec: 'about',      name: 'The study',          at: 'the study',          land: '#about' },
  skills:    { num: '02', sec: 'skills',     name: 'The proof cabinet',  at: 'the proof cabinet',  land: '#skills' },
  engine:    { num: '',   sec: 'featured',   name: 'The spread',         at: 'the spread',         land: '#feature' },
  projects:  { num: '03', sec: 'projects',   name: 'The exhibit',        at: 'the exhibit',        land: '#portfolio' },
  resume:    { num: '04', sec: 'resume',     name: 'The git log',        at: 'the git log',        land: '#resume' },
  education: { num: '04', sec: 'resume',     name: 'The education bay',  at: 'the education bay',  land: '#resume' },
  writing:   { num: '05', sec: 'writing',    name: 'The broadside',      at: 'the broadside',      land: '#writing' },
  contact:   { num: '06', sec: 'contact',    name: 'The signature card', at: 'the signature card', land: '#contact' },
  sky:       { num: '',   sec: 'sky',        name: 'The oculus',         at: 'the oculus',         land: '#home' },
  forecourt: { num: '',   sec: 'forecourt',  name: 'The forecourt',      at: 'the forecourt',      land: '#home' },
};

// What F (or a click) does where the centre dot is (walk.js writes data-walk-aim "<verb> <station>"). A thing that is worked
// brings a word of its own: work-strike (src/world/village/interiors/plan.js, verb); without one it reads Work.
const wordOf = (verb) => AIM[verb] ?? (/^work-[a-z]+$/.test(verb) ? verb[5].toUpperCase() + verb.slice(6) : '');
const AIM = { work: 'Work', open: 'open', go: 'walk to', flip: 'flip', sit: 'sit at', read: 'read this post', select: 'select this', ask: 'Ask', call: 'Call', stay: 'Stay', stroke: 'Stroke' };
const AIM_AT = new Set(['open', 'go', 'flip', 'sit']);                // the verbs that name the station
// The keys that walk: the first of them folds the key strip to its short form (H brings it back).
const MOVE_KEYS = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight']);

// The nav link that stands for each station, marked current while walking.
const NAV_OF = { card: 'home', table: 'home', sky: 'home', forecourt: 'home', about: 'about', skills: 'skills', engine: 'portfolio', projects: 'portfolio', resume: 'resume', education: 'resume', writing: 'writing', contact: 'contact' };

// data-walk-place: outdoors, what the part of the town the visitor is in is called (src/world/village/districts/), shown for the forecourt's name.
const ATTRS = ['data-walk', 'data-walk-station', 'data-walk-panel', 'data-world', 'data-walk-look', 'data-walk-aim', 'data-walk-place', 'data-walk-door'];
// data-walk-door: before the south door while it is shut, why.
const DOOR = {
  waking: 'The town outside is still waking. The way out opens when it is ready.',
  shut: 'The town did not load, so the way out stays shut.',
};
const NAV_H = 80;

// The town's sound (src/world/village/sound.js): off until it is asked for, and remembered on this device. data-walk-sound says so on <html>, and the
// event, sent from inside the press, is what a browser lets a sound start from. A browser that cannot play any has no button.
const SOUND_KEY = 'town-sound';
const CAN_SOUND = typeof window !== 'undefined' && !!(window.AudioContext ?? window.webkitAudioContext);
const soundKept = () => { try { return CAN_SOUND && localStorage.getItem(SOUND_KEY) === 'on'; } catch { return false; } };
function tellSound(on) {
  if (on) html().setAttribute('data-walk-sound', 'on');
  else html().removeAttribute('data-walk-sound');
  window.dispatchEvent(new CustomEvent('walk:sound'));
}

const html = () => document.documentElement;
const readAttrs = () => ATTRS.map((a) => html().getAttribute(a) ?? '').join('|');
const noAttrs = () => '|||||||';
function watchAttrs(fn) {
  const mo = new MutationObserver(fn);
  mo.observe(html(), { attributes: true, attributeFilter: ATTRS });
  return () => mo.disconnect();
}

// The section that holds the screen: the last whose top has passed under the nav.
function sectionInView() {
  let current = null;
  for (const el of document.querySelectorAll('main > section')) {
    if (el.getBoundingClientRect().top - NAV_H <= 0 || !current) current = el;
    else break;
  }
  return current;
}

const stationOf = (el) => Object.keys(STATIONS).find((id) => el && el.matches(STATIONS[id].land)) ?? 'card';

// The element a station opens as its panel; the table's is the match once it is being played.
function panelOf(station) {
  if (station === 'table') return document.querySelector('.gm-root') ?? document.querySelector('main > .gm-tile-wrap');
  if (!STATIONS[station] || station === 'card' || station === 'sky') return null;
  return document.querySelector(STATIONS[station].land);
}

// Ask the controller; with nobody to prevent the event, write the attributes directly.
function request(action) {
  const asked = new CustomEvent('walk:request', { cancelable: true, detail: { action } });
  if (!window.dispatchEvent(asked)) return;
  const h = html();
  if (action === 'enter') {
    h.setAttribute('data-walk-station', stationOf(sectionInView()));
    h.setAttribute('data-walk', 'on');
  } else if (action === 'exit') {
    ['data-walk-panel', 'data-walk', 'data-walk-station'].forEach((a) => h.removeAttribute(a));
  } else if (action === 'close') {
    h.removeAttribute('data-walk-panel');
  }
}

const shown = (el) => !!el && el.isConnected && (el.checkVisibility?.({ visibilityProperty: true }) ?? true);

// Focus an element that is not focusable by itself for as long as it holds focus.
function focusOnce(el) {
  if (!el.hasAttribute('tabindex')) {
    el.setAttribute('tabindex', '-1');
    el.addEventListener('blur', () => el.removeAttribute('tabindex'), { once: true });
  }
  el.focus({ preventScroll: true });
}

const stop = (e) => e.stopPropagation();

export default function WalkHud() {
  const attrs = useSyncExternalStore(watchAttrs, readAttrs, noAttrs);
  const [walk, station, panel, world, look, aim, place, door] = attrs.split('|');
  const on = walk === 'on';
  const [aimVerb, aimAt] = aim.split(' ');
  const aimed = look === 'mouse' && wordOf(aimVerb) && STATIONS[aimAt] ? wordOf(aimVerb) + (AIM_AT.has(aimVerb) ? ' ' + STATIONS[aimAt].at : '') : '';
  // The key strip in full until the visitor walks, then folded to H and Esc; H unfolds it again,
  // until the next step.
  const [brief, setBrief] = useState(false);
  const [sound, setSound] = useState(soundKept);
  const heard = useRef(sound);
  const toggleSound = () => {
    const next = heard.current = !heard.current;
    setSound(next);
    tellSound(next);
    try { localStorage.setItem(SOUND_KEY, next ? 'on' : 'off'); } catch { /* not kept, then */ }
  };
  useEffect(() => { if (heard.current) tellSound(true); }, []);
  const meta = STATIONS[station] ?? null;
  const open = on && panel ? STATIONS[panel] ?? null : null;

  const [host] = useState(() => {
    const el = document.createElement('div');
    el.className = 'walk-host';
    return el;
  });
  const hudRef = useRef(null);
  const lastFocus = useRef(null);
  const lastStation = useRef('');
  const entry = useRef(null);
  const docked = useRef({ station: '', el: null, added: false, back: null });

  useEffect(() => {
    document.body.prepend(host);
    return () => host.remove();
  }, [host]);

  useEffect(() => {
    if (station) lastStation.current = station;
  }, [station]);

  // Where focus was on the page before walking: the entry control hides with its section as
  // walk mode starts, which drops its focus before the effect below can read it.
  useEffect(() => {
    const onFocus = (e) => { if (!html().hasAttribute('data-walk')) lastFocus.current = e.target; };
    document.addEventListener('focusin', onFocus);
    return () => document.removeEventListener('focusin', onFocus);
  }, []);

  // The docked panel: focus moves in when it opens and back to where it came from when it
  // closes. Runs before the walk effect below, so an exit with a panel open restores the page.
  useEffect(() => {
    const cur = docked.current;
    const next = on ? panel : '';
    if (next === cur.station) return undefined;
    if (cur.el && cur.added) cur.el.removeAttribute('tabindex');
    if (!next) {
      docked.current = { station: '', el: null, added: false, back: null };
      if (on) (shown(cur.back) && cur.back !== document.body ? cur.back : hudRef.current)?.focus({ preventScroll: true });
      return undefined;
    }
    const el = panelOf(next);
    if (!el) {
      docked.current = { station: '', el: null, added: false, back: cur.back };
      request('close');
      return undefined;
    }
    const added = !el.hasAttribute('tabindex');
    if (added) el.setAttribute('tabindex', '-1');
    const from = document.activeElement !== document.body ? document.activeElement : null;  // a #walk load can open a panel with nothing focused
    docked.current = { station: next, el, added, back: cur.back ?? from };
    el.focus({ preventScroll: true });
    return undefined;
  }, [on, panel]);

  // Everything on the page but the docked panel is out of reach while walking: inert, so neither
  // Tab nor a screen reader lands on a faded section. Released before the effects below run.
  useEffect(() => {
    if (!on) return undefined;
    const keep = panel ? panelOf(panel) : null;
    const held = [...document.querySelectorAll('main > section')].filter((el) => el !== keep && !el.inert);
    held.forEach((el) => { el.inert = true; });
    return () => held.forEach((el) => { el.inert = false; });
  }, [on, panel]);

  // The table's panel goes when its match is finished (the page drops GhostMatch): close it.
  useEffect(() => {
    if (!on || panel !== 'table') return undefined;
    const main = document.getElementById('main-content');
    if (!main) return undefined;
    const mo = new MutationObserver(() => {
      const el = panelOf('table');
      if (!el) request('close');
      else docked.current.el = el;
    });
    mo.observe(main, { childList: true });
    return () => mo.disconnect();
  }, [on, panel]);

  // Entering keeps where the page was; leaving puts it back, or lands at the nearest station.
  useEffect(() => {
    if (on && !entry.current) {
      const focus = document.activeElement && document.activeElement !== document.body ? document.activeElement : lastFocus.current;
      entry.current = { x: window.scrollX, y: window.scrollY, focus, el: sectionInView() };
      hudRef.current?.focus({ preventScroll: true });
      return;
    }
    if (on || !entry.current) return;
    const from = entry.current;
    entry.current = null;
    const land = STATIONS[lastStation.current] ? document.querySelector(STATIONS[lastStation.current].land) : null;
    if (!land || land === from.el) {
      window.scrollTo({ left: from.x, top: from.y, behavior: 'instant' });
      if (shown(from.focus) && from.focus !== document.body) from.focus.focus({ preventScroll: true });
      else document.activeElement?.blur?.();
    } else {
      land.scrollIntoView({ block: 'start', behavior: 'instant' });
      focusOnce(land);
    }
  }, [on]);

  // The nav marks the station as the current place, in place of the scroll position's section.
  useEffect(() => {
    if (!on || !NAV_OF[station]) return undefined;
    const link = document.querySelector(`.nav a[href="/#${NAV_OF[station]}"]`);
    if (!link) return undefined;
    link.setAttribute('aria-current', 'location');
    return () => link.removeAttribute('aria-current');
  }, [on, station]);

  // Escape: the panel first, then the page. A modal dialog over the room keeps its own Escape, and
  // with the mouse captured Escape only lets it go (the controller marks that one handled).
  useEffect(() => {
    if (!on) return undefined;
    const onKey = (e) => {
      if (e.key !== 'Escape' || e.defaultPrevented || document.querySelector(OPEN_MODAL)) return;
      e.preventDefault();
      request(html().hasAttribute('data-walk-panel') ? 'close' : 'exit');
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [on]);

  // The key strip folds on the first step and H toggles it, unless a panel or a field has the keys.
  useEffect(() => {
    if (!on) return undefined;
    const onKey = (e) => {
      if (e.ctrlKey || e.metaKey || e.altKey || html().hasAttribute('data-walk-panel') || e.target.closest?.('input, textarea, select, [contenteditable]')) return;
      if (MOVE_KEYS.has(e.code)) setBrief(true);
      else if (e.code === 'KeyH' && !e.repeat) setBrief((b) => !b);
      else if (e.code === 'KeyM' && !e.repeat && CAN_SOUND) toggleSound();
    };
    window.addEventListener('keydown', onKey);
    return () => {
      window.removeEventListener('keydown', onKey);
      setBrief(false);                                                // the next walk starts with the strip in full
    };
  }, [on]);

  // The room went away while walking (a lost context, a preference change): back to the page.
  useEffect(() => {
    if (on && world !== 'live') request('exit');
  }, [on, world]);

  const hud = on && (
    <>
      <div className="walk-shade" aria-hidden="true" />
      <div
        ref={hudRef}
        className="walk-hud"
        role="region"
        aria-label="Walking the workshop"
        tabIndex={-1}
        onClick={stop}
        onPointerMove={stop}
        onPointerDown={stop}
      >
        <button type="button" className="btn mono walk-exit" onClick={() => request('exit')}>
          Read as page <span className="arrow" aria-hidden="true">&rarr;</span>
        </button>
        {open && (
          <div className="walk-panel-bar">
            <span className="walk-panel-where">
              {open.num && <span className="num">{open.num}</span>}{open.num ? ' ' : ''}/ {open.sec}, opened at {open.at}
            </span>
            <button type="button" className="walk-panel-close" onClick={() => request('close')}>
              <kbd>Esc</kbd> back to the room
            </button>
          </div>
        )}
        {meta && (
          <div className="walk-station" aria-live="polite">
            <div className="section-label">
              {meta.num && <span className="num">{meta.num}</span>}
              <span>/ {meta.sec}</span>
            </div>
            <div className="walk-station-name">{(station === 'forecourt' && place) || meta.name}</div>
          </div>
        )}
        {CAN_SOUND && (
          <button type="button" className="walk-sound" aria-pressed={sound} aria-keyshortcuts="M" aria-label="Town sound" onClick={toggleSound}>
            <kbd>M</kbd> Town sound <span className="walk-sound-is">{sound ? 'on' : 'off'}</span>
          </button>
        )}
        {brief ? (
          <p className="walk-keys">
            <button type="button" className="walk-keys-more" aria-expanded="false" onClick={() => setBrief(false)}><kbd>H</kbd> all keys</button>
            <span className="sep" aria-hidden="true">/</span><kbd>Esc</kbd> {open ? 'back to the room' : look === 'mouse' ? 'frees the cursor' : 'read as page'}
          </p>
        ) : (
        <p className="walk-keys">
          <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> walk
          <span className="sep" aria-hidden="true">/</span><kbd>Shift</kbd> run
          <span className="sep" aria-hidden="true">/</span><kbd>Space</kbd> jump
          <span className="sep" aria-hidden="true">/</span><kbd>Q</kbd><kbd>E</kbd> turn
          <span className="sep" aria-hidden="true">/</span>{look === 'mouse' ? 'mouse looks' : 'click to look'}
          <span className="sep" aria-hidden="true">/</span><kbd>F</kbd> open
          <span className="sep" aria-hidden="true">/</span><kbd>Esc</kbd> {open ? 'back to the room' : look === 'mouse' ? 'frees the cursor' : 'read as page'}
        </p>
        )}
        <p className="walk-door" role="status">{!open && DOOR[door]}</p>
        <div className="walk-reticle" aria-hidden="true" />
        {aimed && !open && <p className="walk-aim" aria-hidden="true"><kbd>F</kbd> {aimed}</p>}
      </div>
    </>
  );

  return (
    <>
      <button type="button" className="hero-link mono walk-enter" onClick={() => request('enter')}>
        <span className="hero-link-label">Walk the workshop</span><span className="arrow" aria-hidden="true">&rarr;</span>
      </button>
      {createPortal(hud, host)}
    </>
  );
}
