// Vite embeds this same media query in the first-paint probe. Keep the width
// aligned with the split layout in world.css. WebGL2 is checked separately.
export const LIVE_MEDIA = 'screen and (min-width: 1040px) and (pointer: fine) and (prefers-reduced-motion: no-preference) and (forced-colors: none)';
export const FORCED_MEDIA = '(forced-colors: active)';

export function roomMode(gl, live, forced) {
  if (forced || gl === 'none') return 'none';
  return live && gl === 'fast' ? 'live' : 'still';
}
