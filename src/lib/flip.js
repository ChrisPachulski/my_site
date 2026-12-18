// A list that changes shape keeps the eye on its items: whatever stays glides from where it was to
// where it is now, a panel that opens unrolls from the top edge of its row while the rows under it
// make room, and a panel that closes rolls back up as they close the gap. Transform, opacity and
// clip-path only (DESIGN.md): the layout itself changes at once, and the motion is drawn over it.
//
//   const at = capture(list, { keep });   // before the change, in the event handler
//   ...setState...
//   play(at);                              // after it, in a layout effect
//
// Items are the list's children, keyed by data-flip="<key>" (or by capture's `key` option). A panel that unrolls also carries data-unroll="<key of its row>".
// capture() reads where everything is on screen right now, mid-flight included, so a second click
// or a keystroke during a move starts from the frame it interrupts. `keep` is the control the
// visitor pressed: play() scrolls so it stays under the pointer, or, given `to`, so it ends that
// many pixels from the top of the screen. `cut` is a jump to another place in the list (the next
// case study): nothing glides in from the old place, the page lands with `keep` at `to`, and the
// list plays as if the new panel had been shut there, so it unrolls and the rows under it ride its
// edge. Reduced motion skips every move.
// One clock for every item in a move, so a panel's edge and the row riding it stay together. A
// long move gets longer and starts gentler, so a tall panel still unrolls where it can be seen.
const EASE = 'cubic-bezier(.4,0,.2,1)';
const MS = 380;
const MS_MAX = 560;
const ENTER_MS = 260;
export const still = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// The page's own smooth scroll, for a move the list makes (a case study opened low comes up under
// the nav). Unlike the browser's, a later move stops it outright (haltScroll), so a press made
// while it runs starts from the page as the visitor sees it. A wheel, a touch, a key or any other
// scroll stops it too.
let glideRaf = 0;
const HAND = ['wheel', 'touchstart', 'keydown', 'pointerdown'];
export function haltScroll() {
  if (!glideRaf) return;
  cancelAnimationFrame(glideRaf);
  glideRaf = 0;
  HAND.forEach((t) => window.removeEventListener(t, haltScroll, true));
}
export function scrollGlide(by) {
  haltScroll();
  if (Math.abs(by) < 1) return;
  if (still()) { window.scrollBy({ top: by, behavior: 'instant' }); return; }
  const from = window.scrollY, t0 = performance.now(), dur = Math.min(MS_MAX + 140, MS + Math.abs(by) * 0.25);
  const ease = (x) => 1 - Math.pow(1 - x, 3);
  HAND.forEach((t) => window.addEventListener(t, haltScroll, { capture: true, passive: true }));
  let last = from;
  const step = (now) => {
    if (Math.abs(window.scrollY - last) > 2) { haltScroll(); return; }   // someone else moved the page
    const k = Math.min(1, (now - t0) / dur);
    window.scrollTo({ top: from + by * ease(k), behavior: 'instant' });
    last = window.scrollY;
    glideRaf = k < 1 ? requestAnimationFrame(step) : 0;
    if (!glideRaf) HAND.forEach((t) => window.removeEventListener(t, haltScroll, true));
  };
  glideRaf = requestAnimationFrame(step);
}
const running = new WeakMap();                                         // element -> its animations
const gone = new WeakMap();                                            // ghost -> its removal timer
let anchorTimer = 0;

function stop(el) {
  running.get(el)?.forEach((a) => a.cancel());
  running.delete(el);
}
let ms = MS;
function go(el, frames, opts) {
  const a = el.animate(frames, { duration: ms, easing: EASE, ...opts });
  running.set(el, [...(running.get(el) ?? []), a]);
  return a;
}
// The bottom inset of an element's clip-path as it is drawn now, in px (0 when unclipped).
function clipBottom(el) {
  const m = /^inset\(([^)]*)\)/.exec(getComputedStyle(el).clipPath);
  if (!m) return 0;
  const v = m[1].split(' round ')[0].trim().split(/\s+/).map(parseFloat);
  return Math.max(0, v.length >= 3 ? v[2] : v[0]) || 0;
}

const byData = (el) => el.dataset.flip ?? null;
const shown = (r) => r.width > 0 || r.height > 0;                      // display: none measures 0 x 0
function children(root, keyOf) {
  const out = [];
  for (const el of root.children) {
    if (el.dataset.ghost != null) continue;
    const key = keyOf(el);
    if (key != null) out.push([key, el]);
  }
  return out;
}

// `leap`: a fraction of the screen height. An item that would travel further than that fades in
// at its new place instead of flying across the list (the writing filter; the case studies, whose
// rows must ride a panel's edge however far it is, leave it unset).
export function capture(root, { keep = null, key: keyOf = byData, leap = Infinity, to = null, cut = false } = {}) {
  if (!root) return null;
  const items = new Map();
  for (const el of root.querySelectorAll(':scope > [data-ghost]')) {
    const r = el.getBoundingClientRect();
    items.set(el.dataset.ghost, { top: r.top, left: r.left, height: r.height, cut: clipBottom(el) });
  }
  for (const [key, el] of children(root, keyOf)) {
    const r = el.getBoundingClientRect();
    if (!shown(r)) continue;
    const cut = el.dataset.unroll != null ? clipBottom(el) : 0;
    // An item still rising in carries on from the opacity it has reached, rather than popping in.
    const fade = running.has(el) ? parseFloat(getComputedStyle(el).opacity) : 1;
    items.set(key, { top: r.top, left: r.left, height: r.height, cut, fade });   // a live panel wins over its ghost
  }
  const box = root.getBoundingClientRect();
  // The browser's own scroll anchoring would pick some item that is about to move or go; play()
  // keeps the pressed control in place instead, so the browser's is off until then.
  const html = document.documentElement;
  html.style.overflowAnchor = 'none';
  clearTimeout(anchorTimer);
  anchorTimer = setTimeout(() => { html.style.overflowAnchor = ''; }, 600);
  return {
    root, keyOf, leap, cut, height: box.height - clipBottom(root), keep, ghosts: [],
    items: cut ? new Map() : items,
    keepTop: to ?? keep?.getBoundingClientRect().top ?? null,
  };
}

// A panel about to leave the DOM stays on screen as an inert copy, so it can roll up after its
// row instead of vanishing. Call it in the handler, after capture(), before the state changes.
export function fold(at, panel) {
  if (!at || !panel || still()) return;
  const was = at.items.get(panel.dataset.flip);
  if (!was) return;                                                    // not on screen when captured
  const row = panel.dataset.unroll;
  const g = panel.cloneNode(true);
  g.removeAttribute('id');
  g.removeAttribute('data-flip');
  g.removeAttribute('data-unroll');
  g.dataset.ghost = panel.dataset.flip;
  g.dataset.row = row;
  g.setAttribute('aria-hidden', 'true');
  g.inert = true;
  for (const el of g.querySelectorAll('[id]')) el.removeAttribute('id');
  Object.assign(g.style, {
    position: 'absolute', left: panel.offsetLeft + 'px', width: panel.offsetWidth + 'px', margin: '0',
    top: (was.top - at.root.getBoundingClientRect().top - at.root.clientTop) + 'px', animation: 'none',
    clipPath: `inset(0 0 ${was.cut}px 0)`, pointerEvents: 'none', zIndex: '0',
  });
  at.ghosts.push(g);
}

export function play(at) {
  if (!at) return;
  const { root } = at;
  // The page under the pointer stays put: whatever the browser's own scroll anchoring chose.
  if (at.keep?.isConnected && at.keepTop != null) {
    stop(at.keep);                                                     // measured where it lands, not mid-move
    const by = at.keep.getBoundingClientRect().top - at.keepTop;
    if (Math.abs(by) >= 1) window.scrollBy({ top: by, behavior: 'instant' });
  }
  clearTimeout(anchorTimer);
  anchorTimer = setTimeout(() => { document.documentElement.style.overflowAnchor = ''; }, 100);
  // A panel still folding from an earlier click folds on from where it is, unless its row has
  // opened again, in which case the open panel carries on from the ghost's frame instead.
  for (const el of root.querySelectorAll(':scope > [data-ghost]')) {
    stop(el);
    if (children(root, at.keyOf).some(([k]) => k === el.dataset.ghost) || still() || at.cut) el.remove();
    else at.ghosts.push(el);
  }
  stop(root);
  root.style.minHeight = '';
  root.style.alignContent = '';
  const pairs = children(root, at.keyOf);
  pairs.forEach(([, el]) => stop(el));
  if (still()) return;

  const vh = window.innerHeight;
  const near = (top, h) => top + h > -vh && top < 2 * vh;
  const now = new Map(pairs.map(([k, el]) => [k, el.getBoundingClientRect()]));
  // A jump (cut) has no old frame to start from: the list starts as it would be with the new panel
  // still shut under its row, so the panel unrolls there and the rows below it ride its edge.
  if (at.cut) {
    const panel = pairs.find(([, el]) => el.dataset.unroll != null);
    const p = panel && now.get(panel[0]);
    for (const [k, r] of now) {
      if (panel && k === panel[0]) continue;
      const below = p && r.top >= p.bottom - 1;
      at.items.set(k, { top: below ? r.top - p.height : r.top, left: r.left, height: r.height, cut: 0, fade: 1 });
    }
    at.height = root.getBoundingClientRect().height - (p ? p.height : 0);
  }
  let far = 0;
  for (const [k, r] of now) { const w = at.items.get(k); if (w && Math.abs(w.top - r.top) <= at.leap * vh) far = Math.max(far, Math.abs(w.top - r.top)); }
  for (const g of at.ghosts) far = Math.max(far, at.items.get(g.dataset.ghost)?.height ?? 0);
  for (const [k, el] of pairs) if (el.dataset.unroll != null && !at.items.has(k)) far = Math.max(far, now.get(k).height);
  far = Math.min(far, vh);
  ms = Math.round(Math.min(MS_MAX, MS + Math.max(0, far - 300) * 0.3));
  const box = root.getBoundingClientRect();

  // The list's own edge follows its last item: held at the old height while the list shrinks,
  // clipped back to it while it grows, so rows never slide out from under its border.
  const newH = box.height;
  if (Math.abs(newH - at.height) >= 1) {
    if (newH < at.height) {
      root.style.minHeight = at.height + 'px';
      root.style.alignContent = 'start';
    }
    const tall = Math.max(newH, at.height);
    const round = getComputedStyle(root).borderRadius || '0px';
    const a = go(root, [
      { clipPath: `inset(0 0 ${tall - at.height}px 0 round ${round})` },
      { clipPath: `inset(0 0 ${tall - newH}px 0 round ${round})` },
    ], {});
    const release = () => { if (running.get(root)?.includes(a)) { root.style.minHeight = ''; root.style.alignContent = ''; } };
    a.finished.then(release).catch(() => {});
    setTimeout(release, ms * 3 + 1000);                                 // in case the finish never comes
  }

  // Items that only move, and those that come in (or leap) and wait for the movers to pass.
  const leaps = (was, r) => Math.abs(was.top - r.top) > at.leap * vh || Math.abs(was.left - r.left) > at.leap * window.innerWidth;
  // Only movers the visitor can see hold the newcomers back.
  const seen = (top, h) => top + h > 0 && top < vh;
  const movers = pairs.some(([k, el]) => {
    const w = at.items.get(k), r = now.get(k);
    return w && el.dataset.unroll == null && !leaps(w, r) && (seen(w.top, w.height) || seen(r.top, r.height))
      && (Math.abs(w.top - r.top) >= 1 || Math.abs(w.left - r.left) >= 1);
  });
  const wait = movers ? Math.round(ms * 0.45) : 0;
  let entering = 0;
  for (const [key, el] of pairs) {
    const r = now.get(key);
    if (!shown(r)) continue;
    let was = at.items.get(key);
    if (was && el.dataset.unroll == null && leaps(was, r)) was = null;
    if (el.dataset.unroll != null) {
      // A panel unrolls from its row's edge (or carries on from the frame of the one it replaces).
      const row = at.items.get(el.dataset.unroll);
      const rowNow = now.get(el.dataset.unroll);
      const dy = was ? was.top - r.top : row && rowNow ? row.top - rowNow.top : 0;
      const from = was ? was.cut : r.height;
      if (!near(r.top, r.height)) continue;
      go(el, [
        { transform: `translateY(${dy}px)`, clipPath: `inset(0 0 ${from}px 0)` },
        { transform: 'none', clipPath: 'inset(0 0 0px 0)' },
      ], { fill: 'backwards' });
      continue;
    }
    if (was && was.fade < 0.95 && was.fade > 0.05) {
      // Still rising in from an earlier change: it finishes from where it is.
      go(el, [{ opacity: was.fade, transform: `translate(${was.left - r.left}px, ${was.top - r.top}px)` }, { opacity: 1, transform: 'none' }],
        { duration: ENTER_MS, fill: 'backwards' });
      continue;
    }
    // One still waiting its turn from an earlier change has waited enough: it rises now, so a
    // visitor typing steadily still sees the matches come in.
    const waited = was && was.fade <= 0.05;
    if (waited) was = null;
    if (!was) {
      if (!near(r.top, r.height)) continue;
      // New items wait until the ones gliding past have mostly gone by.
      go(el, [{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }],
        { duration: ENTER_MS, delay: (waited ? 0 : wait) + Math.min(entering++, 8) * 28, fill: 'backwards' });
      continue;
    }
    const dx = was.left - r.left, dy = was.top - r.top;
    if (Math.abs(dx) < 1 && Math.abs(dy) < 1) continue;
    if (!near(r.top, r.height) && !near(was.top, was.height)) continue;
    go(el, [{ transform: `translate(${dx}px, ${dy}px)`, zIndex: 1 }, { transform: 'none', zIndex: 1 }], { fill: 'backwards' });
  }

  // Each folded panel rides its row and rolls up into it; it goes when it is done.
  for (const g of at.ghosts) {
    root.append(g);
    const key = g.dataset.ghost;
    const was = at.items.get(key);
    if (!was) { g.remove(); continue; }
    const rowWas = at.items.get(g.dataset.row);
    const rowNow = now.get(g.dataset.row);
    const gr = g.getBoundingClientRect();
    const y0 = was.top - gr.top;
    const y1 = y0 + (rowWas && rowNow ? rowNow.top - rowWas.top : 0);
    if (!rowNow || !near(gr.top + y0, was.height)) { g.remove(); continue; }
    const a = go(g, [
      { transform: `translateY(${y0}px)`, clipPath: `inset(0 0 ${was.cut}px 0)` },
      { transform: `translateY(${y1}px)`, clipPath: `inset(0 0 ${was.height}px 0)` },
    ], { fill: 'forwards' });
    a.finished.then(() => g.remove()).catch(() => {});
    clearTimeout(gone.get(g));
    gone.set(g, setTimeout(() => g.remove(), ms * 3 + 1000));          // in case the finish never comes
  }
}
