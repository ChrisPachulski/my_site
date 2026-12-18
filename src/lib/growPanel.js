// The reader grows out of the post tile that opened it and folds back into that tile when it
// closes, so the post the visitor picked is the thing that opens. The panel is never scaled (its
// text would stretch): it is moved onto the tile and clipped to the tile's size, then both are let
// go. Transform, clip-path and opacity only.
const EASE_IN = 'cubic-bezier(.2,.7,.2,1)';
const EASE_OUT = 'cubic-bezier(.4,0,.2,1)';
const OPEN = 420, CLOSE = 300;
const still = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// The tile a post was opened from, kept between the click and the reader's first frame.
let origin = null;
export function noteOrigin(slug, el) { origin = { slug, el, at: performance.now() }; }
// Read, not consumed: a development build mounts the reader twice and both must find the tile.
export function takeOrigin(slug) {
  const o = origin;
  return o && o.slug === slug && o.el?.isConnected && performance.now() - o.at < 1000 ? o.el : null;
}

// The panel as it must be drawn to sit on the tile: shifted, and cut to the tile's box from the
// part of the panel now at the top of the screen.
function onTile(panel, tile) {
  const p = panel.getBoundingClientRect(), t = tile.getBoundingClientRect();
  if (!t.width || !t.height || t.bottom < 0 || t.top > window.innerHeight) return null;
  const y = Math.max(0, -p.top);
  return {
    transform: `translate(${t.left - p.left}px, ${t.top - p.top - y}px)`,
    // Measured from the top and left: the article below can still be laying itself out.
    clipPath: `inset(${y}px calc(100% - ${t.width}px) calc(100% - ${y + t.height}px) 0px round 4px)`,
  };
}
// Open, the clip stands well clear of the panel so its ring and halo are not cut. Its bottom is
// the bottom of the screen, not of the article: a long article would otherwise spend the whole
// move clipping text no one can see, and the edge on screen would jump.
function full(panel) {
  const p = panel.getBoundingClientRect();
  const bottom = window.innerHeight - p.top + 120;
  return { transform: 'none', clipPath: `inset(-120px -120px calc(100% - ${bottom}px) -120px round 8px)` };
}

// The scrim behind the reader thins and loses its blur, rather than fading as a whole, so the
// panel (its child) keeps its own opacity while the page comes back around it.
function veil(backdrop, opening) {
  const on = { backgroundColor: getComputedStyle(backdrop).backgroundColor, backdropFilter: 'blur(10px)' };
  const off = { backgroundColor: 'transparent', backdropFilter: 'blur(0px)' };
  return opening ? [off, on] : [on, off];
}

export function grower(panel, backdrop) {
  let now = null;                                                      // { anims, closing }
  const cancel = () => { now?.anims.forEach((a) => a.cancel()); now = null; };
  return {
    // Returns false when it did not run (reduced motion, no tile, or the tile is off screen).
    open(tile) {
      cancel();
      if (still() || !tile) return false;
      panel.style.animation = 'none';                                  // the CSS rise is the fallback
      const small = onTile(panel, tile);
      if (!small) { panel.style.animation = ''; return false; }
      const opts = { duration: OPEN, easing: EASE_IN, fill: 'backwards' };
      backdrop.style.animation = 'none';
      now = {
        tile,
        anims: [
          panel.animate([small, full(panel)], opts),
          panel.animate([{ opacity: 0 }, { opacity: 1, offset: 0.3 }, { opacity: 1 }], opts),
          backdrop.animate(veil(backdrop, true), { duration: OPEN, easing: 'linear', fill: 'backwards' }),
        ],
      };
      return true;
    },
    // Folds back into the tile, then calls done. A close during the opening runs it backwards.
    close(done) {
      if (now?.closing) return;
      const tile = now?.tile;
      if (now && now.anims.every((a) => a.playState === 'running')) {
        now.closing = true;
        now.anims.forEach((a) => a.reverse());
      } else {
        cancel();
        const small = still() || !tile?.isConnected ? null : onTile(panel, tile);
        const opts = { duration: small ? CLOSE : 140, easing: small ? EASE_OUT : 'linear', fill: 'forwards' };
        now = {
          closing: true,
          anims: [
            small ? panel.animate([full(panel), small], opts) : panel.animate([{ opacity: 1 }, { opacity: 0 }], opts),
            small ? panel.animate([{ opacity: 1 }, { opacity: 1, offset: 0.5 }, { opacity: 0 }], opts) : null,
            backdrop.animate(veil(backdrop, false), { ...opts, easing: 'linear' }),
          ].filter(Boolean),
        };
      }
      const mine = now;
      const ms = mine.anims.reduce((m, a) => Math.max(m, a.effect.getComputedTiming().endTime ?? 0), 0);
      let fired = false;
      const finish = () => { if (fired || now !== mine) return; fired = true; done(); };
      Promise.all(mine.anims.map((a) => a.finished)).then(finish, () => {});
      setTimeout(finish, ms + 150);                                    // in case a finish never comes
    },
    cancel,
  };
}
