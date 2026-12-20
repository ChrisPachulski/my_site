// The mode switch: the new register spreads from the switch as a growing circle (a view
// transition) over the page and, when it is up, the live room behind it, as one surface. The room
// can ride along only when the register it switches to is already built and warmed (World.jsx
// answers a 'world:wipe' window event for the engine; reaching for the switch builds it,
// engine.prepare()): the view
// transition's update callback must leave the room drawn in the new register, and the page's
// rendering is held while it runs, so nothing can be built in it. A switch that finds the room
// not ready returns false and the caller takes the old path: the page's colours ease and the room
// crossfades on their clock (World.jsx, onMode). So does a browser without view transitions, a
// hidden tab, and reduced motion, which useDisplayMode makes instant. Returns false when it did
// not run, and then changed nothing.
const MS = 560;
const EASE = 'cubic-bezier(0.3, 0, 0.2, 1)';

// Asks the live room (World.jsx listens; nobody does without it): 'ready', can it show mode's
// register at once; 'swap', show it now. A window event keeps the room's chunk out of this one's.
function room(act, mode) {
  const detail = { act, mode, ok: false };
  window.dispatchEvent(new CustomEvent('world:wipe', { detail }));
  return detail.ok;
}

export default function modeWipe(origin, change, next) {
  const html = document.documentElement;
  const live = html.getAttribute('data-world') === 'live';
  const mode = next === 'office-hours' ? 'day' : 'night';
  if (!document.startViewTransition || !origin || document.visibilityState !== 'visible'
    || window.matchMedia('(prefers-reduced-motion: reduce)').matches
    || (live && !room('ready', mode))) return false;
  const b = origin.getBoundingClientRect();
  const x = b.left + b.width / 2, y = b.top + b.height / 2;
  const r = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));
  html.classList.add('mode-wiping');
  const t = document.startViewTransition(() => {
    change();
    if (live) room('swap', mode);                                      // false only if the room went meanwhile: World.jsx's observer crossfades it
  });
  t.ready.then(() => {
    html.animate(
      { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${r}px at ${x}px ${y}px)`] },
      { duration: MS, easing: EASE, fill: 'both', pseudoElement: '::view-transition-new(root)' },
    );
  }).catch(() => {});                                                  // skipped (a second switch): the change itself still ran
  t.finished.finally(() => {
    if (current === t) { current = null; html.classList.remove('mode-wiping'); }
  });
  current = t;
  return true;
}
let current = null;
