// A jump to a home section keeps aiming at it while the page above it is still laying out: coming
// from an article or the 404, the game's tile (its own chunk) lands above the sections a few frames
// after the jump starts and pushes them down, and a smooth scroll does not follow its target. The
// aim is held until the visitor scrolls, presses or types, or for 1.5 s.
let stopLanding = () => {};
export function landOn(id, { behavior = 'auto' } = {}) {
  stopLanding();
  const el = document.getElementById(id);
  if (!el) return;
  el.scrollIntoView({ block: 'start', behavior });                                 // smooth by CSS scroll-behavior, which honours reduced motion
  const main = document.getElementById('main-content');
  if (!main || !('ResizeObserver' in window)) return;
  const docTop = () => el.getBoundingClientRect().top + window.scrollY;
  let aim = docTop();
  const ro = new ResizeObserver(() => {
    const now = docTop();
    if (Math.abs(now - aim) < 1) return;
    aim = now;
    el.scrollIntoView({ block: 'start', behavior });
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
