import { useEffect, useRef, useState } from 'react';
import { LIVE_MEDIA, FORCED_MEDIA, roomMode } from '../world/eligibility.js';
import { subscribe, snapshot } from '../world/bridge.js';

// The room behind the page. Client-only: App mounts this lazily after hydration, so the server
// render and the first client render never contain it. It decides what this visitor gets and
// marks <html data-world> for the page's world.css:
//
//   live   WebGL2 without a major performance caveat, a viewport at least 1040 px wide, a fine
//          pointer and no reduced-motion preference: the real-time room, its chunks fetched now
//   still  small or coarse-pointer screens, reduced motion, or WebGL2 only in software: one
//          prerendered frame of the room, set as --world-still for world.css to draw
//   (none) no WebGL2, or forced colours: data-world stays absent and the page is today's page
//
// Anything that fails (the chunk, the context, a shader, a frame, a station's update) clears
// data-world and unmounts the canvas, so the page falls back to today's page. The page's controls
// drive the stations through the bridge (src/world/bridge.js, in the main bundle): the engine
// starts from its snapshot and hears every change after. Walk mode (src/world/walk.js) is its own
// chunk, fetched on the first request to enter, a #walk URL, or once the page is live; while it is on the rail is ignored
// (docking a section changes the page's height), and it is picked up again when walk mode ends.

const NAV_H = 80;                                                   // the page's scroll-padding-top: a section has arrived when its top is under the nav
const AHEAD_MS = 1200;                                              // the town outside the door is built ahead of a walk as soon as the page is live, and this long after a switch of the register
const LEAD = 0.7;                                                   // the camera leaves for the next station over the last 70% of a viewport before it arrives
const FADE_IN_MS = 700;
const SPLIT = 'data-world-split';                                   // the split layout (world.css); index.html's head sets it before the first paint when the room is likely
const HANDOVER = 'data-world-handover';                             // the moment the page's contact card fades out for the room's (world.css); only after the head's guess
const SETTLE_MS = 160;                                              // a scroll this recent is still moving (a nav click's smooth scroll): the switch waits for it
const JUMP_HOLD_MS = 2500;                                          // a jump's own scroll is ignored by the rail at most this long
const SWITCH = '.theme-switch';                                     // the register switch (ThemeSwitch.jsx)
const WALK_IN = '.walk-enter';                                      // the button that starts a walk (WalkHud.jsx)
const REACH = ['pointerover', 'pointermove', 'pointerout', 'pointerdown', 'touchstart', 'focusin', 'keydown'];
const REACH_GAP_MS = 500;                                           // a pointer moving over the switch tells the engine at most this often
const SECTION_IDS = ['home', 'about', 'skills', 'feature', 'portfolio', 'resume', 'writing', 'contact'];
const STILL = (mode, orientation) => `url("${import.meta.env.BASE_URL}world/room-${mode}-${orientation}.webp")`;

const modeOf = () => (document.documentElement.getAttribute('data-theme') === 'light' ? 'day' : 'night');

function webgl2() {
  try {
    const fast = document.createElement('canvas').getContext('webgl2', { failIfMajorPerformanceCaveat: true });
    if (fast) {
      fast.getExtension('WEBGL_lose_context')?.loseContext();
      return 'fast';
    }
    const slow = document.createElement('canvas').getContext('webgl2');
    if (slow) {
      slow.getExtension('WEBGL_lose_context')?.loseContext();
      return 'slow';
    }
  } catch {
    // no WebGL2 at all
  }
  return 'none';
}

// The document camera's place on its rail: a whole number while a section holds the screen, and
// the fraction between two stations while the next section rises into view. Native scroll only.
function railAt() {
  const y = window.scrollY;
  const vh = window.innerHeight;
  const max = Math.max(0, document.documentElement.scrollHeight - vh);
  const tops = SECTION_IDS.map((id) => {
    const el = document.getElementById(id);
    return el ? el.getBoundingClientRect().top + y : null;
  });
  let t = 0;
  let floor = 0;
  for (let i = 1; i < tops.length; i += 1) {
    const top = tops[i] ?? tops[i - 1] ?? 0;
    const end = Math.min(top - NAV_H, max);
    const start = Math.max(floor, end - LEAD * vh);
    if (y >= end) {
      t = i;
      floor = end;
      continue;
    }
    if (y > start && end > start) t = i - 1 + (y - start) / (end - start);
    break;
  }
  return t;
}

// The visitor's place on the page, taken before the switch to (or from) the split layout and
// given back in the same task, before the page paints: the live layout is half as tall again, so
// a bare scroll offset would land in another section. A section the page was sent to comes to
// rest under the nav: the URL's hash, or, after a scroll nobody made by hand (a nav link, the
// Contact button from an article, the browser's jump to a hash), the first section whose top is
// on screen; such a scroll often stops short, because the page grew while it ran (fonts, the
// reveals). At the very top the page stays at the top. After a scroll by hand, or one this module
// did not see (a reload's restored offset), the element under the nav keeps its distance from the
// top. It runs again when the room comes up, which puts a hash target back under the nav.
let lastScroll = -Infinity;                                         // the last scroll event
let burstAt = -Infinity;                                            // when the scroll that ended there began
let handAt = -Infinity;                                             // the last input that scrolls by itself
const SCROLL_KEYS = new Set([' ', 'PageUp', 'PageDown', 'Home', 'End', 'ArrowUp', 'ArrowDown']);
const onAnyScroll = () => {
  const now = performance.now();
  if (now - lastScroll > SETTLE_MS) burstAt = now;
  lastScroll = now;
};
const onHand = (e) => {
  if (e.type === 'keydown' && !SCROLL_KEYS.has(e.key)) return;
  if (e.type === 'pointerdown' && e.target !== document.documentElement) return;   // the page's scrollbar, not a link
  handAt = performance.now();
};
const HAND_EVENTS = ['wheel', 'touchmove', 'keydown', 'pointerdown'];
// A link to one of the home page's sections (the nav's, the hero's buttons): its index, or -1.
// The room side of the screen per section (SPEC Phase 8), from the page as it is: the viewport less
// the nav and less the section's column (its .wrap), or less the scrim beside the column, solid
// and its fade (--world-solid + --world-fade, world.css), where that is wider; the match's is left of its dock, the nav faded
// while it is open. Fractions of the viewport (the stage is fixed, inset 0), y down. Null without
// the split layout, where the page covers the room. engine.setRegions fits each subject to these.
let solidAt = { vw: 0, px: 0 };
function regionsAt() {
  const html = document.documentElement;
  if (!html.hasAttribute(SPLIT)) return null;
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  if (solidAt.vw !== vw) {
    const probe = document.createElement('div');
    probe.style.cssText = 'position:fixed;left:0;top:0;width:calc(var(--world-solid,0px) + var(--world-fade,0px));height:1px;visibility:hidden;pointer-events:none';
    document.body.appendChild(probe);
    solidAt = { vw, px: probe.getBoundingClientRect().width };
    probe.remove();
  }
  const solid = solidAt.px;
  const nav = Math.max(0, document.querySelector('.nav')?.getBoundingClientRect().bottom ?? 0);
  const round = (v) => Math.round(v * 1e4) / 1e4;
  const region = (x0, x1, top) => (x1 - x0 < 40 ? null : { x0: round(x0 / vw), y0: round(top / vh), x1: round(x1 / vw), y1: 1 });
  const sections = SECTION_IDS.map((id) => {
    const wrap = document.getElementById(id)?.querySelector(':scope > .wrap');
    if (!wrap) return null;
    const r = wrap.getBoundingClientRect();
    return r.left + r.width / 2 < vw / 2 ? region(Math.max(r.right, solid), vw, nav) : region(0, Math.min(r.left, vw - solid), nav);
  });
  const dock = document.querySelector('.gm-root')?.getBoundingClientRect();
  return { sections, table: region(0, dock && dock.width > 0 ? dock.left : vw / 2, 0) };
}

function sectionOf(a) {
  const href = a.getAttribute('href') ?? '';
  const id = href === '/' ? 'home' : href.startsWith('/#') ? href.slice(2) : href.startsWith('#') ? href.slice(1) : '';
  return SECTION_IDS.indexOf(id);
}

function placeOf() {
  const line = NAV_H + 1;
  const vh = window.innerHeight;
  const y = window.scrollY;
  const sections = SECTION_IDS.map((id) => document.getElementById(id)).filter(Boolean);
  const onScreen = (s) => {
    const top = s.getBoundingClientRect().top;
    return top > -2 && top < vh - 120;
  };
  const hashId = window.location.hash.length > 1 ? decodeURIComponent(window.location.hash.slice(1)) : '';
  const hash = SECTION_IDS.includes(hashId) ? document.getElementById(hashId) : null;
  const sentByPage = burstAt > -Infinity && handAt < burstAt - 300;
  let sent = hash && onScreen(hash) ? hash : null;
  if (!sent && sentByPage) sent = sections.find(onScreen) ?? null;
  if (sent) return { el: sent, at: NAV_H };
  if (y < 1) return { top: true };
  const section = sections.find((s) => {
    const r = s.getBoundingClientRect();
    return r.top <= line && r.bottom > line;
  });
  if (!section) return { y };
  const wrap = section.querySelector('.wrap') ?? section;
  let el = document.elementFromPoint(wrap.getBoundingClientRect().left + 24, line);
  if (!el || el === section || !section.contains(el) || el.getBoundingClientRect().height > vh) el = null;
  if (el) return { el, at: el.getBoundingClientRect().top };
  const r = section.getBoundingClientRect();
  return { el: section, frac: (line - r.top) / Math.max(1, r.height) };
}

function keepPlace(place) {
  let top = null;
  if (place.top) top = 0;
  else if (place.el && place.frac != null) {
    const r = place.el.getBoundingClientRect();
    top = window.scrollY + r.top + place.frac * r.height - (NAV_H + 1);
  } else if (place.el) top = window.scrollY + place.el.getBoundingClientRect().top - place.at;
  else if (place.y != null) top = place.y;
  if (top != null && Math.abs(Math.max(0, top) - window.scrollY) >= 1) window.scrollTo({ top: Math.max(0, top), behavior: 'instant' });
}

export default function World() {
  const hostRef = useRef(null);
  const [kind, setKind] = useState(null);                             // null until decided after mount: matches the empty server render
  const [ready, setReady] = useState(false);

  // Capability, decided once WebGL is probed, and again when the viewport or a preference changes.
  useEffect(() => {
    const live = window.matchMedia(LIVE_MEDIA);
    const forced = window.matchMedia(FORCED_MEDIA);
    let gl;
    const update = () => {
      if (!forced.matches) gl ??= webgl2();
      setKind(roomMode(gl, live.matches, forced.matches));
    };
    update();
    live.addEventListener('change', update);
    forced.addEventListener('change', update);
    window.addEventListener('scroll', onAnyScroll, { passive: true });
    HAND_EVENTS.forEach((t) => window.addEventListener(t, onHand, { passive: true, capture: true }));
    return () => {
      live.removeEventListener('change', update);
      forced.removeEventListener('change', update);
      window.removeEventListener('scroll', onAnyScroll);
      HAND_EVENTS.forEach((t) => window.removeEventListener(t, onHand, true));
    };
  }, []);

  // data-world on <html>, and for the still its image by mode and orientation.
  useEffect(() => {
    const html = document.documentElement;
    if (kind === 'still') {
      const portrait = window.matchMedia('(orientation: portrait)');
      const set = () => {
        html.style.setProperty('--world-still', STILL(modeOf(), portrait.matches ? 'portrait' : 'landscape'));
        html.setAttribute('data-world', 'still');
      };
      set();
      const watch = new MutationObserver(set);
      watch.observe(html, { attributes: true, attributeFilter: ['data-theme'] });
      portrait.addEventListener('change', set);
      return () => {
        watch.disconnect();
        portrait.removeEventListener('change', set);
        html.removeAttribute('data-world');
        html.style.removeProperty('--world-still');
      };
    }
    if (kind === 'live' && (ready || html.hasAttribute(SPLIT))) {
      // The split layout, from the head's guess or, after a move here from another page, once the
      // room is up; each step waits for the page to be at rest and carries the visitor's place.
      // A scroll that began before this chunk loaded has no event here yet, so the page must
      // also hold still over two frames.
      let timer = 0;
      let frame = 0;
      let handover = 0;
      const go = () => {
        const quiet = performance.now() - lastScroll;
        if (quiet < SETTLE_MS) {
          timer = setTimeout(go, SETTLE_MS - quiet + 10);
          return;
        }
        timer = 0;
        const y0 = window.scrollY;
        frame = requestAnimationFrame(() => {
          frame = requestAnimationFrame(() => {
            frame = 0;
            if (window.scrollY !== y0 || performance.now() - lastScroll < SETTLE_MS) go();
            else apply();
          });
        });
      };
      const apply = () => {
        const place = placeOf();
        const guessed = html.getAttribute(SPLIT) === '';
        html.setAttribute(SPLIT, html.getAttribute(SPLIT) ?? 'late');   // "late": the split comes with the room, so the page's card is cut, not faded (world.css)
        if (ready) {
          if (guessed) {
            html.setAttribute(HANDOVER, '');
            handover = setTimeout(() => html.removeAttribute(HANDOVER), FADE_IN_MS + 300);
          }
          html.setAttribute('data-world', 'live');
        }
        keepPlace(place);
      };
      go();
      return () => {
        clearTimeout(timer);
        clearTimeout(handover);
        cancelAnimationFrame(frame);
        html.removeAttribute(HANDOVER);
        html.removeAttribute('data-world');
      };
    }
    return undefined;
  }, [kind, ready]);

  // Anything but the live room has today's layout: the head's guess goes, the place kept. Leaving
  // the home page drops it as well, with no place to keep.
  useEffect(() => {
    if (kind === null || kind === 'live') return;
    const html = document.documentElement;
    if (!html.hasAttribute(SPLIT)) return;
    const place = placeOf();
    html.removeAttribute(SPLIT);
    keepPlace(place);
  }, [kind]);
  useEffect(() => () => document.documentElement.removeAttribute(SPLIT), []);

  // The live room: its chunks are fetched only here.
  useEffect(() => {
    if (kind !== 'live') return undefined;
    const host = hostRef.current;
    const html = document.documentElement;
    let engine = null;
    let cancelled = false;
    let raf = 0;
    const offs = [];
    const giveUp = (e) => {
      if (cancelled) return;
      cancelled = true;
      console.warn('world: falling back to the page', e);
      engine?.dispose();
      engine = null;
      setReady(false);
      setKind('none');
    };
    // A jump (SPEC Phase 7): a click on a link to a section makes one move there (engine.jump), and
    // the page's smooth scroll toward it is not followed until it has come to rest, or the visitor
    // takes over, or JUMP_HOLD_MS has passed; then the rail follows the scroll again.
    let jumpAt = -Infinity;
    let jumpTimer = 0;
    const jumping = () => {
      const now = performance.now();
      if (handAt > jumpAt || now - jumpAt > JUMP_HOLD_MS) return false;
      return now - jumpAt < 400 || now - Math.max(lastScroll, jumpAt) < SETTLE_MS;  // a scroll that has not begun, or still runs
    };
    const follow = () => {
      raf = 0;
      if (html.getAttribute('data-walk') === 'on') return;
      if (jumping()) {
        jumpTimer ||= setTimeout(() => {
          jumpTimer = 0;
          onScroll();
        }, 100);
        return;
      }
      try {
        engine?.setRegions(regionsAt());                             // before the rail: the poses it moves between are fitted to these
        engine?.setRail(railAt());
      } catch (e) {
        giveUp(e);
      }
    };
    const onJump = (e) => {
      if (!engine || html.getAttribute('data-walk') === 'on') return;
      const a = e.target.closest?.('a[href]');
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button > 0) return;
      const i = sectionOf(a);
      if (i < 0) return;
      jumpAt = performance.now();
      try {
        engine.jump(i);
      } catch (err) {
        giveUp(err);
      }
      onScroll();
    };
    const onScroll = () => {
      if (!raf) raf = requestAnimationFrame(follow);
    };
    // The room's crossfade runs on the page's own colour transition (styles.css, html.mode-transitioning):
    // body's, on its clock, duration and easing. Read here, in the task that changed the theme, the
    // style flush starts it at once. With none (a switch made in another tab) the engine's own.
    const onMode = () => {
      const lead = document.body.getAnimations().find((a) => a.transitionProperty === 'color') ?? null;
      engine?.setMode(modeOf(), lead).catch(giveUp);
    };
    // Walk mode: the HUD's requests (walk.css, the seam), and #walk in the URL.
    let walk = null;
    let walkJob = null;
    const loadWalk = () => {
      walkJob ??= import('../world/walk.js').then(({ createWalk }) => {
        if (cancelled || !engine) return null;
        walk = createWalk(engine);
        if (import.meta.env.DEV) window.__walk = walk;                 // for the walk probes; not in the build
        return walk;
      });
      return walkJob.catch((e) => {
        console.warn('world: walk mode did not load', e);
        walkJob = null;
        return null;
      });
    };
    const onWalkRequest = (e) => {
      const action = e.detail?.action;
      if (!engine || (action !== 'enter' && !walk)) return;
      e.preventDefault();
      loadWalk().then((w) => {
        try {
          w?.request(action);
        } catch (err) {
          giveUp(err);
        }
      });
    };
    const walkFromUrl = (opts) => {
      if (window.location.hash !== '#walk' || html.getAttribute('data-walk') === 'on') return;
      loadWalk().then((w) => {
        try {
          w?.enter(opts);
        } catch (err) {
          giveUp(err);
        }
      });
    };
    const onPop = () => walkFromUrl({ push: false, back: true });
    // Opened at #walk, what walk mode asks for is fetched beside the room, not after it.
    if (window.location.hash === '#walk') {
      Promise.all([import('../world/engine.js'), import('../world/village/index.js'), import('../world/walk.js')])
        .then(([{ rig }, { fetchAhead }]) => cancelled || fetchAhead(rig, modeOf()))
        .catch(() => {});                                              // asked for again, and answered for, when walk mode is entered
    }
    import('../world/engine.js')
      .then(({ createEngine }) => (cancelled ? null : createEngine(host, { mode: modeOf(), state: snapshot() })))
      .then((e) => {
        if (!e) return;
        if (cancelled) {
          e.dispose();
          return;
        }
        engine = e;
        if (import.meta.env.DEV) window.__world = e;                     // for the rail probes (storyboard/qa-rail.mjs); not in the build
        offs.push(e.on('error', giveUp));
        // What the page emitted while the room was built, then every change as it comes.
        const toRoom = (station, state) => {
          try {
            engine?.setState(station, state);
          } catch (err) {
            giveUp(err);
          }
        };
        try {
          e.setSnapshot(snapshot());
        } catch (err) {
          giveUp(err);
          return;
        }
        offs.push(subscribe(toRoom));
        follow();
        window.addEventListener('scroll', onScroll, { passive: true });
        window.addEventListener('resize', onScroll);
        offs.push(() => window.removeEventListener('scroll', onScroll));
        offs.push(() => window.removeEventListener('resize', onScroll));
        // Section heights change after load (fonts, reveals, the resume and project tabs).
        const main = document.getElementById('main-content');
        if (main) {
          const ro = new ResizeObserver(onScroll);
          ro.observe(main);
          offs.push(() => ro.disconnect());
        }
        const watch = new MutationObserver(onMode);
        watch.observe(html, { attributes: true, attributeFilter: ['data-theme'] });
        offs.push(() => watch.disconnect());
        onMode();                                                      // a switch made while the room was built: nobody was listening then
        // Out of walk mode the rail takes over again, from wherever the HUD puts the page.
        const walked = new MutationObserver(() => {
          onScroll();
          setTimeout(onScroll, 500);                                  // again once the match's dock has settled into place
        });
        walked.observe(html, { attributes: true, attributeFilter: ['data-walk', 'data-match', SPLIT] });  // walk mode, the match's dock and the split all move the room side
        offs.push(() => walked.disconnect());
        window.addEventListener('click', onJump, true);
        offs.push(() => window.removeEventListener('click', onJump, true));
        window.addEventListener('walk:request', onWalkRequest);
        window.addEventListener('popstate', onPop);
        offs.push(() => window.removeEventListener('walk:request', onWalkRequest));
        offs.push(() => window.removeEventListener('popstate', onPop));
        offs.push(() => walk?.dispose());
        window.addEventListener('storage', onMode);
        offs.push(() => window.removeEventListener('storage', onMode));
        // Reaching for the register switch builds the other register ahead of the click
        // (engine.prepare): the pointer coming onto the switch, moving over it or leaving it, a
        // press or a touch, keyboard focus, a key. The engine keeps that register a short while
        // after the last of these. A click's own focus is not counted, so focus left on the switch
        // after a click holds nothing.
        let reachedAt = -Infinity;
        const onReach = (ev) => {
          const on = ev.target?.closest?.(SWITCH);
          if (ev.type === 'pointerout' ? !on || ev.relatedTarget?.closest?.(SWITCH) : !on) return;
          if (ev.type === 'focusin' && !ev.target.matches(':focus-visible')) return;
          const now = performance.now();
          if ((ev.type === 'pointermove' || ev.type === 'pointerover') && now - reachedAt < REACH_GAP_MS) return;
          reachedAt = now;
          engine?.prepare();
        };
        REACH.forEach((t) => document.addEventListener(t, onReach, { passive: true, capture: true }));
        offs.push(() => REACH.forEach((t) => document.removeEventListener(t, onReach, { capture: true })));
        // A switch the engine is ready for spreads over the page and the room as one wipe
        // (src/lib/modeWipe.js asks through this event).
        const onWipe = (ev) => {
          const d = ev.detail;
          if (!engine || !d) return;
          try {
            d.ok = d.act === 'swap' ? engine.swap(d.mode) : engine.ready(d.mode);
          } catch (err) {
            giveUp(err);
          }
        };
        window.addEventListener('world:wipe', onWipe);
        offs.push(() => window.removeEventListener('world:wipe', onWipe));
        setReady(true);
        // The town outside the door is built before anybody asks to walk: fetched and laid at the page's idle times, and what holds the card only
        // while nobody has touched the page for a while (engine.js, HANDS_OFF_MS). Again after a switch of the register. Not for who saves data.
        const link = navigator.connection;
        const spare = !link?.saveData && !/2g|3g/.test(link?.effectiveType ?? '') && !(navigator.deviceMemory < 4);
        let ahead = 0;
        const settle = (ms) => {
          clearTimeout(ahead);
          if (spare) ahead = setTimeout(getAhead, ms);
        };
        const getAhead = () => {
          if (html.getAttribute('data-walk') === 'on') return;
          if (document.visibilityState !== 'visible' || html.hasAttribute('data-match')) settle(1000);
          else loadWalk().then((w) => w?.prepare());
        };
        settle(0);
        // A hand on its way to the walk button hurries it: from then on the card waits for nothing. By its own move: the browser says 'pointerover' too
        // when the page scrolls the button under a pointer that rests, and who scrolls would have the whole town drawn under it at once.
        const onWalkReach = (ev) => {
          if (spare && ev.target?.closest?.(WALK_IN) && html.getAttribute('data-walk') !== 'on') loadWalk().then((w) => w?.prepare(true));
        };
        for (const t of ['pointermove', 'focusin', 'touchstart']) {
          document.addEventListener(t, onWalkReach, { passive: true });
          offs.push(() => document.removeEventListener(t, onWalkReach));
        }
        const turned = new MutationObserver(() => settle(AHEAD_MS));
        turned.observe(html, { attributes: true, attributeFilter: ['data-theme'] });
        offs.push(() => clearTimeout(ahead));
        offs.push(() => turned.disconnect());
        const walkFrame = requestAnimationFrame(() => walkFromUrl({ push: false }));
        offs.push(() => cancelAnimationFrame(walkFrame));
      })
      .catch(giveUp);
    return () => {
      cancelled = true;
      if (raf) cancelAnimationFrame(raf);
      clearTimeout(jumpTimer);
      offs.forEach((off) => off());
      engine?.dispose();
      engine = null;
      setReady(false);
    };
  }, [kind]);

  if (kind !== 'live') return null;
  return (
    <div
      ref={hostRef}
      className="world-stage"
      aria-hidden="true"
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: -1,
        pointerEvents: 'none',
        opacity: ready ? 1 : 0,
        transition: `opacity ${FADE_IN_MS}ms ease`,
      }}
    />
  );
}
