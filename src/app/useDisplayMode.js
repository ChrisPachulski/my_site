import { useCallback, useState, useRef, useEffect } from 'react';
import { flushSync } from 'react-dom';
import modeWipe from '../lib/modeWipe.js';

const ACCENT = 'violet';
const MODE_STORAGE_KEY = 'display-mode';
const TRANSITION_MS = 520;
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

function applyMode(mode) {
  const html = document.documentElement;
  if (mode === 'office-hours') {
    html.removeAttribute('data-vibe');
    html.setAttribute('data-theme', 'light');
  } else {
    html.setAttribute('data-vibe', 'cyberpunk');
    html.setAttribute('data-theme', 'dark');
  }
}

export function useDisplayMode(hydrated) {
  // null until the visitor (or another tab) picks a mode; until then the mode is the stored one,
  // read once hydrated, so the server and the first client render both say after-hours.
  const [chosenMode, setMode] = useState(null);
  const mode = chosenMode ?? (hydrated ? readStoredMode() : 'after-hours');
  const transitionTimerRef = useRef(0);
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
    // The new register spreads from the switch over the page and the live room together; where it
    // cannot (src/lib/modeWipe.js), the page's colours ease and the room crossfades on their clock.
    const to = document.querySelector(`.theme-switch-seg[data-mode="${next}"]`);
    if (modeWipe(to, () => { applyMode(next); flushSync(() => setMode(next)); }, next)) return;
    html.classList.add('mode-transitioning');
    applyMode(next);
    setMode(next);
    if (transitionTimerRef.current) window.clearTimeout(transitionTimerRef.current);
    transitionTimerRef.current = window.setTimeout(() => {
      html.classList.remove('mode-transitioning');
      transitionTimerRef.current = 0;
    }, TRANSITION_MS + 40);
  }, []);

  return { mode, handleModeChange };
}
