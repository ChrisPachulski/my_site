// A dialog that grows out of the thumbnail that opened it and shrinks back into one: the picture is
// the same element throughout, so the eye never loses it. Transform, opacity and clip-path only.
// Both ends are measured with no transform on, and a close during the opening runs it backwards
// from where it is.
const EASE = 'cubic-bezier(.2,.7,.2,1)';
const OPEN = 340, CLOSE = 240, FADE = 120;
const still = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// The dialog as it must look to sit exactly on the thumbnail's picture: scaled, and clipped to the
// image so no caption or border shows. Null when there is nothing to measure.
function onThumb(dialog, thumb) {
  const img = dialog.querySelector('figure img');
  if (!img?.naturalWidth || !thumb) return null;
  const d = dialog.getBoundingClientRect(), i = img.getBoundingClientRect(), f = thumb.getBoundingClientRect();
  if (!f.width || !i.width) return null;
  const s = Math.min(f.width / img.naturalWidth, f.height / img.naturalHeight);  // object-fit: contain
  const w = img.naturalWidth * s, h = img.naturalHeight * s;
  const k = w / i.width;
  const x = f.left + (f.width - w) / 2 - d.left - k * (i.left - d.left);
  const y = f.top + (f.height - h) / 2 - d.top - k * (i.top - d.top);
  return {
    transform: `translate(${x}px, ${y}px) scale(${k})`,
    clipPath: `inset(${i.top - d.top}px ${d.right - i.right}px ${d.bottom - i.bottom}px ${i.left - d.left}px)`,
  };
}

function run(dialog, thumb, opening) {
  const small = still() ? null : onThumb(dialog, thumb);
  const full = { transform: 'none', clipPath: 'inset(0px 0px 0px 0px)' };
  const ms = !small ? FADE : opening ? OPEN : CLOSE;
  const opts = { duration: ms, easing: small ? EASE : 'linear', fill: 'both' };
  const order = (a, b) => (opening ? [a, b] : [b, a]);
  const anims = [
    dialog.animate(small ? order(small, full) : order({ opacity: 0 }, { opacity: 1 }), opts),
    dialog.animate(order({ opacity: 0 }, { opacity: 1 }), { ...opts, pseudoElement: '::backdrop' }),
  ];
  if (small) {
    thumb.style.visibility = 'hidden';                                 // one picture, not two
    for (const el of dialog.querySelectorAll('figcaption, .shot-nav')) anims.push(el.animate(order({ opacity: 0 }, { opacity: 1 }), opts));
  }
  return { anims, thumb, ms };
}

// Commit on the animation's end, or just after it should have ended if that event never comes.
const settled = ({ anims, ms }) => Promise.race([
  Promise.all(anims.map((a) => a.finished)).catch(() => {}),
  new Promise((go) => setTimeout(go, ms + 150)),
]);

export function grower(dialog) {
  let now = null;                                                      // { anims, thumb, ms, closing }
  const clear = () => {
    if (!now) return;
    now.anims.forEach((a) => a.cancel());
    if (now.thumb) now.thumb.style.visibility = '';
    now = null;
  };
  return {
    open(thumb) {
      clear();
      const mine = now = run(dialog, thumb, true);
      settled(mine).then(() => { if (now === mine && !mine.closing) clear(); });
    },
    close(thumb) {
      if (now?.closing) return;
      if (now && now.thumb === thumb) now.anims.forEach((a) => a.reverse());  // still opening: back the way it came
      else { clear(); now = run(dialog, thumb, false); }
      const mine = now;
      mine.closing = true;
      settled(mine).then(() => { if (now === mine) dialog.close(); });  // its close event clears the rest
    },
    clear,
  };
}
