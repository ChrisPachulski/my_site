// The mode switch on a page without the live room: the new register spreads from the switch as a
// growing circle (a view transition). While the live room is up this stays out of the way: the
// room crossfades on the page's own colour transition (World.jsx, onMode), and the two have to
// stay on one clock. Returns false when it did not run, and then changed nothing.
const MS = 560;
const EASE = 'cubic-bezier(0.3, 0, 0.2, 1)';

export default function modeWipe(origin, change) {
  const html = document.documentElement;
  if (!document.startViewTransition || !origin || document.visibilityState !== 'visible'
    || html.getAttribute('data-world') === 'live'
    || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return false;
  const b = origin.getBoundingClientRect();
  const x = b.left + b.width / 2, y = b.top + b.height / 2;
  const r = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));
  html.classList.add('mode-wiping');
  const t = document.startViewTransition(change);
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
