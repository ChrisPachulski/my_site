import { useEffect, useLayoutEffect, useRef } from 'react';

// The gliding selection mark shared by the mode switch, the resume toggle and the filter tabs
// (effects.css, .glide). It writes the active button's box onto a <span class="glide"> inside the
// container as four insets; the CSS gives the edge that leads the move the shorter duration, so
// the mark stretches toward the new choice and its back edge catches up.
//
// It glides only for a pointer click inside the container. A key press, the first placement, a
// resize, a font load, a switch made in another tab and a move to another line all land at once.
// Until the first placement (the server render, or no script) the active button draws itself.
const useIsoLayoutEffect = typeof window === 'undefined' ? useEffect : useLayoutEffect;

// Puts the mark on the active button's box; returns that box (null while the row is hidden, as the
// topic filter is before hydration).
function place(mark, was, glide) {
  const box = mark.parentElement;
  const el = box.querySelector(':scope > .active');
  if (!el?.offsetWidth) return null;
  const at = { l: el.offsetLeft, t: el.offsetTop, w: el.offsetWidth, h: el.offsetHeight, W: box.scrollWidth, H: box.clientHeight };
  if (was && Object.keys(at).every((k) => at[k] === was[k])) return at;  // nothing moved: a glide under way is left alone
  const go = glide && was && was.t === at.t && was.l !== at.l;
  mark.dataset.go = !go ? '' : at.l > was.l ? 'right' : 'left';
  mark.style.width = at.W + 'px';
  mark.style.setProperty('--g-l', at.l + 'px');
  mark.style.setProperty('--g-r', at.W - at.l - at.w + 'px');
  mark.style.setProperty('--g-t', at.t + 'px');
  mark.style.setProperty('--g-b', at.H - at.t - at.h + 'px');
  box.dataset.glide = '';
  return at;
}

export default function useGlide(active) {
  const ref = useRef(null);                                            // the .glide span
  const last = useRef(null);
  const clicked = useRef(false);

  useEffect(() => {
    const box = ref.current?.parentElement;
    if (!box) return undefined;
    const onClick = (e) => { clicked.current = e.detail > 0; };        // a key's click has detail 0
    const onKey = () => { clicked.current = false; };
    box.addEventListener('click', onClick, true);
    box.addEventListener('keydown', onKey, true);
    return () => {
      box.removeEventListener('click', onClick, true);
      box.removeEventListener('keydown', onKey, true);
    };
  }, []);

  useIsoLayoutEffect(() => {
    const mark = ref.current;
    if (!mark) return undefined;
    last.current = place(mark, last.current, clicked.current);
    clicked.current = false;
    if (!('ResizeObserver' in window)) return undefined;
    const ro = new ResizeObserver(() => { last.current = place(mark, last.current, false); });
    ro.observe(mark.parentElement);
    for (const b of mark.parentElement.querySelectorAll(':scope > button')) ro.observe(b);
    return () => ro.disconnect();
  }, [active]);

  return ref;
}
