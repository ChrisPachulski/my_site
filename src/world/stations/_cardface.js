// The site's card, drawn on a canvas: the face of src/components/MagicCardFace.jsx as the
// cyberpunk register of src/styles.css (.mtg-card) ships it, and the ring-and-gem back of
// src/components/MagicShowcaseCard.jsx (magic-showcase.css). At night the card keeps its pinned
// colours as shipped. By day (palette.mode 'day') it is drawn in its own light register, a printed
// white-bordered card: a warm-white card-stock border, light paper panels with dark ink, the
// sapphire and fire pair as thin pinlines and pips, the day violet for the accent, and nothing
// that glows; every day colour comes from the palette. Shared by the card station (the 3 m hero)
// and the contact station (the compact showcase card), and by the table for its deck backs.
//
//   drawFace(g, w, h, { rig, content, art, palette })   the face; art is a loaded image or null
//   drawBack(g, w, h, { rig, palette })                 the back
//   (palette is optional; without it, or at night, both draw the night card)
//   loadArt(ctx)                              the art, decoded: hero-art.webp from content.card.artPath,
//                                             by day public/hero-art-light.webp
//   roundedRect(THREE, w, h, r)               a THREE.Shape centred on the origin
//   facePlane(THREE, w, h, r, material)       a flat rounded card face, UVs over its bounds

// The pinned card palette (.mtg-card and its cyberpunk overrides), as shipped.
const C = {
  frameDeep: '#0d0b0a',
  frameSoft: '#1a1815',
  barA: 'oklch(0.22 0.04 260)',
  barB: 'oklch(0.14 0.03 260)',
  boxA: 'oklch(0.16 0.03 260)',
  boxB: 'oklch(0.11 0.02 260)',
  rim: 'oklch(0.82 0.21 195 / 0.55)',  // inner panel borders, the card's cryo band
  rimSoft: 'oklch(0.82 0.21 195 / 0.35)',
  border: 'oklch(0.70 0.26 300)',      // the card's 1px accent border
  name: 'oklch(0.70 0.14 300)',        // name and P/T
  nameGlow: 'oklch(0.70 0.14 300 / 0.4)',
  ptRim: 'oklch(0.70 0.14 300 / 0.55)',
  izzetU: 'oklch(0.72 0.22 250)',      // text gradient, blue to red
  izzetR: 'oklch(0.72 0.25 28)',
  artA: 'oklch(0.35 0.08 55)',         // .mtg-art fallback ground
  artB: 'oklch(0.18 0.04 30)',
  pipGen: ['#d8d0bc', '#1a1713'],
  pipU: ['#a9d0f5', '#1a3b5c'],
  pipR: ['#f0a39b', '#5c1a1a'],
};

const PIP_PATH = {
  U: 'M10 2.5 C 10 2.5, 4.5 8.5, 4.5 12.5 C 4.5 16, 7 18, 10 18 C 13 18, 15.5 16, 15.5 12.5 C 15.5 8.5, 10 2.5, 10 2.5 Z',
  R: 'M10 2.5 C 11 5, 13.5 6, 13.5 9 C 13.5 10.5, 12.8 11.5, 12 12 C 13.5 11, 15 10, 15.5 8 C 16.5 11, 16 14.5, 13.5 16.5 C 11.5 18, 8.5 18, 6.5 16.5 C 4 14.5, 3.5 11, 4.5 8 C 5 10, 6.5 11, 8 12 C 7.2 11.5, 6.5 10.5, 6.5 9 C 6.5 6, 9 5, 10 2.5 Z',
};

function rr(g, x, y, w, h, r) {
  g.beginPath();
  g.roundRect(x, y, w, h, r);
}

// One mana pip of diameter d centred at (cx, cy): a number, U (drop), R (flame), W or B (a dot),
// in the hero card's pip colours, or GhostMatch's (ghostmatch.css .gm-pip-*) when colours is GM.
export const GM_PIPS = { U: ['#c3d8ff', '#0e2a5c'], R: ['#ffb79a', '#5a1607'], W: ['#faf4df', '#4a3e22'], B: ['#c5b9c8', '#0e0811'], gen: ['#d9cfb4', '#1a1308'] };
const DOT = 'M10 3.5 A 6.5 6.5 0 1 1 9.99 3.5 Z';
export function pip(g, rig, sym, cx, cy, d, colours = null) {
  const set = colours ?? { U: C.pipU, R: C.pipR, gen: C.pipGen };
  const [bg, ink] = set[sym] ?? set.gen;
  g.beginPath();
  g.arc(cx, cy, d / 2, 0, Math.PI * 2);
  g.fillStyle = bg;
  g.fill();
  g.lineWidth = d * 0.05;
  g.strokeStyle = rig.alpha(C.frameDeep, 0.35);
  g.stroke();
  const path = PIP_PATH[sym] ?? (sym === 'W' || sym === 'B' ? DOT : null);
  if (path) {
    const k = (d * (sym === 'R' ? 0.6 : 0.55)) / 20;
    g.save();
    g.translate(cx - 10 * k, cy - 10 * k);
    g.scale(k, k);
    g.fillStyle = ink;
    g.fill(new Path2D(path));
    g.restore();
  } else {
    rig.text(g, sym, cx, cy + d * 0.04, { font: rig.font('mono', Math.round(d * 0.55), { weight: 600 }), color: ink, align: 'center', base: 'middle' });
  }
}

// A panel of the card frame: a horizontal or vertical gradient fill, a rim, a radius.
function panel(g, x, y, w, h, r, a, b, s, vertical = false) {
  rr(g, x, y, w, h, r);
  const grad = vertical ? g.createLinearGradient(0, y, 0, y + h) : g.createLinearGradient(x, 0, x + w, 0);
  grad.addColorStop(0, a);
  grad.addColorStop(1, b);
  g.fillStyle = grad;
  g.fill();
  g.lineWidth = 1.25 * s;
  g.strokeStyle = C.rim;
  g.stroke();
}

// The face, laid out on the CSS card (420 x 588 px, padding 14, gap 8) and scaled to the canvas.
export function drawFace(g, w, h, { rig, content, art, palette }) {
  if (palette?.mode === 'day') return drawFaceDay(g, w, h, { rig, content, art, p: palette });
  const card = content.card;
  const s = w / 420;
  const u = (v) => v * s;
  g.save();
  // Card ground and accent border, radius 14.
  rr(g, 0, 0, w, h, u(14));
  const ground = g.createLinearGradient(0, 0, w, h);
  ground.addColorStop(0, C.frameSoft);
  ground.addColorStop(1, C.frameDeep);
  g.fillStyle = ground;
  g.fill();
  g.lineWidth = u(3);
  g.strokeStyle = C.border;
  rr(g, u(1.5), u(1.5), w - u(3), h - u(3), u(13));
  g.stroke();

  const X = u(14);
  const IW = w - u(28);
  const izzet = (x0, x1) => {
    const grad = g.createLinearGradient(x0, 0, x1, 0);
    grad.addColorStop(0, C.izzetU);
    grad.addColorStop(1, C.izzetR);
    return grad;
  };

  // Title bar: name (serif, violet, its soft glow) and the 2 / U / R pips.
  let y = u(14);
  panel(g, X, y, IW, u(40), u(4), C.barA, C.barB, s);
  g.shadowColor = C.nameGlow;
  g.shadowBlur = u(10);
  rig.text(g, card.name, X + u(12), y + u(21), { font: rig.font('serif', Math.round(u(19)), { weight: 400 }), color: C.name, base: 'middle', track: (-0.01 * u(19)) + 'px' });
  g.shadowBlur = 0;
  const d = u(22);
  card.mana.forEach((m, i) => pip(g, rig, m, X + IW - u(12) - d / 2 - (card.mana.length - 1 - i) * (d + u(4)), y + u(20), d));

  // From the bottom up: the P/T box, the text box, the type bar; the art takes what is left.
  const bottom = h - u(14);
  const ptH = u(30);
  const tbBottom = bottom - ptH - u(8);
  const tbH = u(150);
  const tbTop = tbBottom - tbH;
  const typeH = u(30);
  const typeTop = tbTop - u(8) - typeH;
  const artTop = y + u(40) + u(8);
  const artH = typeTop - u(8) - artTop;

  // Art window: the image fitted whole (contain), never cropped; the .mtg-art ground shows round it.
  rr(g, X, artTop, IW, artH, u(4));
  const artGround = g.createLinearGradient(X, artTop, X + IW, artTop + artH);
  artGround.addColorStop(0, C.artA);
  artGround.addColorStop(1, C.artB);
  g.fillStyle = artGround;
  g.fill();
  if (art) {
    g.save();
    rr(g, X, artTop, IW, artH, u(4));
    g.clip();
    const k = Math.min(IW / art.width, artH / art.height);
    const aw = art.width * k;
    const ah = art.height * k;
    g.drawImage(art, X + (IW - aw) / 2, artTop + (artH - ah) / 2, aw, ah);
    g.restore();
  }
  rr(g, X, artTop, IW, artH, u(4));
  g.lineWidth = u(1.25);
  g.strokeStyle = C.rim;
  g.stroke();

  // Type bar: the type line in mono and the set symbol, both in the Izzet text gradient.
  panel(g, X, typeTop, IW, typeH, u(3), C.barA, C.barB, s);
  const typePx = Math.round(u(11.5));
  rig.text(g, card.type, X + u(12), typeTop + typeH / 2, { font: rig.font('mono', typePx, { weight: 500 }), color: izzet(X, X + IW), base: 'middle' });
  rig.text(g, '\u25C6', X + IW - u(12), typeTop + typeH / 2, { font: rig.font('sans', Math.round(u(13))), color: izzet(X, X + IW), align: 'right', base: 'middle' });

  // Text box: the first rule in mono caps, then the rules in Inter Tight, the flavour in italic
  // under a hairline. Every line in the same blue-to-red gradient.
  panel(g, X, tbTop, IW, tbH, u(4), C.boxA, C.boxB, s, true);
  const tx = X + u(14);
  const tw = IW - u(28);
  const fill = izzet(tx, tx + tw);
  let ty = tbTop + u(12);
  card.rules.forEach((rule, i) => {
    const first = i === 0;
    const px = Math.round(u(first ? 11.5 : 14));
    const f = rig.font(first ? 'mono' : 'sans', px, { weight: first ? 500 : 400 });
    g.font = f;
    const lines = rig.wrap(g, first ? rule.toUpperCase() : rule, tw);
    for (const line of lines) {
      rig.text(g, line, tx, ty, { font: f, color: fill, base: 'top', track: first ? (0.05 * px) + 'px' : '0px' });
      ty += px * 1.45;
    }
    ty += u(5);
  });
  ty += u(4);
  g.fillStyle = C.rimSoft;
  g.fillRect(tx, ty, tw, u(1.25));
  ty += u(8);
  const fpx = Math.round(u(13));
  const ff = rig.font('sans', fpx, { italic: true });
  g.font = ff;
  for (const line of rig.wrap(g, card.flavor, tw)) {
    rig.text(g, line, tx, ty, { font: ff, color: fill, base: 'top' });
    ty += fpx * 1.4;
  }

  // P/T box, right aligned.
  g.font = rig.font('serif', Math.round(u(19)));
  const ptW = g.measureText(card.pt).width + u(30);
  const px0 = X + IW - u(8) - ptW;
  rr(g, px0, bottom - ptH, ptW, ptH, u(3));
  const ptGround = g.createLinearGradient(px0, bottom - ptH, px0 + ptW, bottom);
  ptGround.addColorStop(0, C.barA);
  ptGround.addColorStop(1, C.barB);
  g.fillStyle = ptGround;
  g.fill();
  g.lineWidth = u(1.25);
  g.strokeStyle = C.ptRim;
  g.stroke();
  g.shadowColor = C.nameGlow;
  g.shadowBlur = u(10);
  rig.text(g, card.pt, px0 + ptW / 2, bottom - ptH / 2 + u(1), { font: rig.font('serif', Math.round(u(19))), color: C.name, align: 'center', base: 'middle' });
  g.restore();
}

// The back (.mscard-back on the 340 x 474 showcase card): a red-to-blue frame, two strips, the
// tick ring and the violet hexagonal gem with its glow, two corner brackets.
export function drawBack(g, w, h, { rig, palette }) {
  if (palette?.mode === 'day') return drawBackDay(g, w, h, { rig, p: palette });
  const s = w / 340;
  const u = (v) => v * s;
  const pale = (a) => rig.alpha('#e8ecff', a);  // the site's cool ink stands in for white
  g.save();
  rr(g, 0, 0, w, h, u(16));
  g.fillStyle = '#050308';
  g.fill();
  g.lineWidth = u(1.5);
  g.strokeStyle = 'oklch(0.82 0.21 195 / 0.45)';
  g.stroke();

  const fx = u(9);
  const fw = w - u(18);
  const fh = h - u(18);
  g.save();
  rr(g, fx, fx, fw, fh, u(9));
  g.clip();
  const lin = g.createLinearGradient(fx, fx, fx + fw, fx + fh);
  lin.addColorStop(0, '#5a160a');
  lin.addColorStop(0.5, '#07050d');
  lin.addColorStop(1, '#0c2444');
  g.fillStyle = lin;
  g.fillRect(fx, fx, fw, fh);
  const blob = (x, y, rx, ry, css, a, stop) => {
    g.save();
    g.translate(x, y);
    g.scale(1, ry / rx);
    const r = g.createRadialGradient(0, 0, 0, 0, 0, rx);
    r.addColorStop(0, rig.alpha(css, a));
    r.addColorStop(stop, rig.alpha(css, 0));
    g.fillStyle = r;
    g.fillRect(-rx, -rx, rx * 2, rx * 2);
    g.restore();
  };
  blob(fx, fx, fw * 0.8, fh * 0.6, 'oklch(0.68 0.25 28)', 0.5, 0.6);
  blob(fx + fw, fx + fh, fw * 0.8, fh * 0.6, 'oklch(0.70 0.22 250)', 0.55, 0.55);
  g.restore();
  rr(g, fx, fx, fw, fh, u(9));
  g.lineWidth = u(1);
  g.strokeStyle = pale(0.08);
  g.stroke();

  // Corner brackets, top left and bottom right.
  g.lineWidth = u(1.2);
  g.strokeStyle = pale(0.28);
  const b = u(28);
  const at = fx + u(14);
  g.beginPath();
  g.moveTo(at, at + b); g.lineTo(at, at); g.lineTo(at + b, at);
  g.moveTo(w - at, h - at - b); g.lineTo(w - at, h - at); g.lineTo(w - at - b, h - at);
  g.stroke();

  // Strips above and below the gem.
  const strip = (y) => {
    const sw = u(180);
    const grad = g.createLinearGradient(w / 2 - sw / 2, 0, w / 2 + sw / 2, 0);
    grad.addColorStop(0, pale(0));
    grad.addColorStop(0.5, pale(0.45));
    grad.addColorStop(1, pale(0));
    g.fillStyle = grad;
    g.fillRect(w / 2 - sw / 2, y, sw, u(1.2));
    const grad2 = g.createLinearGradient(w / 2 - sw / 4, 0, w / 2 + sw / 4, 0);
    grad2.addColorStop(0, pale(0));
    grad2.addColorStop(0.5, pale(0.22));
    grad2.addColorStop(1, pale(0));
    g.fillStyle = grad2;
    g.fillRect(w / 2 - sw / 4, y + u(4), sw / 2, u(1));
  };
  strip(fx + u(56));
  strip(h - fx - u(56) - u(5));

  // The centre: glow, tick ring (svg viewBox -50..50 over 220 px), the gem (110 px).
  const cx = w / 2;
  const cy = h / 2;
  const k = u(220) / 100;
  const glow = g.createRadialGradient(cx, cy, 0, cx, cy, u(220) * 0.62);
  glow.addColorStop(0, 'rgba(179, 133, 255, 0.34)');
  glow.addColorStop(0.32, 'rgba(120, 80, 220, 0.16)');
  glow.addColorStop(0.55, 'rgba(60, 30, 140, 0.07)');
  glow.addColorStop(1, 'rgba(60, 30, 140, 0)');
  g.fillStyle = glow;
  g.fillRect(cx - u(150), cy - u(150), u(300), u(300));
  g.save();
  g.translate(cx, cy);
  g.scale(k, k);
  g.lineWidth = 0.5;
  g.strokeStyle = pale(0.16);
  g.beginPath();
  for (let i = 0; i < 12; i += 1) {
    const a = (i * Math.PI) / 6;
    g.moveTo(Math.sin(a) * 46, -Math.cos(a) * 46);
    g.lineTo(Math.sin(a) * 32, -Math.cos(a) * 32);
  }
  g.stroke();
  g.lineWidth = 0.6;
  g.strokeStyle = pale(0.22);
  g.beginPath(); g.arc(0, 0, 46, 0, Math.PI * 2); g.stroke();
  g.strokeStyle = pale(0.32);
  g.beginPath(); g.arc(0, 0, 32, 0, Math.PI * 2); g.stroke();
  g.restore();

  const gk = u(110) / 100;
  const hex = (r) => [[0, -r], [r * 0.868, -r / 2], [r * 0.868, r / 2], [0, r], [-r * 0.868, r / 2], [-r * 0.868, -r / 2]];
  const poly = (pts) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); };
  g.save();
  g.translate(cx, cy);
  g.scale(gk, gk);
  g.shadowColor = 'oklch(0.70 0.14 300 / 0.95)';
  g.shadowBlur = 12 * gk;
  poly(hex(38));
  const gem = g.createRadialGradient(-33 + 66 * 0.4, -38 + 76 * 0.3, 0, -33 + 66 * 0.4, -38 + 76 * 0.3, 80 * 0.8);
  gem.addColorStop(0, '#e6d4ff');
  gem.addColorStop(0.35, '#a075f0');
  gem.addColorStop(0.7, '#5a2da8');
  gem.addColorStop(1, '#1c0e3a');
  g.fillStyle = gem;
  g.fill();
  g.shadowBlur = 0;
  const rim = g.createLinearGradient(0, -38, 0, 38);
  rim.addColorStop(0, pale(0.7));
  rim.addColorStop(1, pale(0.15));
  g.lineWidth = 1.2;
  g.lineJoin = 'round';
  g.strokeStyle = rim;
  g.stroke();
  g.lineWidth = 0.5;
  g.strokeStyle = pale(0.32);
  g.beginPath();
  for (const [x, y] of hex(38)) { g.moveTo(0, 0); g.lineTo(x, y); }
  g.stroke();
  poly(hex(14));
  g.lineWidth = 0.6;
  g.strokeStyle = pale(0.5);
  g.stroke();
  poly([[0, -38], [33, -19], [0, 0], [-33, -19]]);
  g.fillStyle = pale(0.1);
  g.fill();
  g.restore();
  g.restore();
}

// The day face: the same 420 x 588 card printed with a white border. The border is a printed
// card's (about 3 of its 63 mm, 20 px here); inside it a paper frame carries the title bar, the
// art, the type bar, the text box and the P/T box, each a lighter paper panel with an ink
// keyline. The sapphire and fire pair runs as one thin pinline round the frame and lives in the
// pips; the day violet marks the first rules line and the set symbol. No shadows, no glow.
function drawFaceDay(g, w, h, { rig, content, art, p }) {
  const card = content.card;
  const ui = p.ui;
  const s = w / 420;
  const u = (v) => v * s;
  const pair = (x0, y0, x1, y1) => {
    const grad = g.createLinearGradient(x0, y0, x1, y1);
    grad.addColorStop(0, p.role.sapphire);
    grad.addColorStop(1, p.role.fire);
    return grad;
  };
  const sheet = (x, y, pw, ph, r, line = 1) => {
    rr(g, x, y, pw, ph, r);
    const grad = g.createLinearGradient(x, y, x, y + ph);
    grad.addColorStop(0, ui.bg);
    grad.addColorStop(1, ui.bgElev);
    g.fillStyle = grad;
    g.fill();
    g.lineWidth = u(line);
    g.strokeStyle = ui.inkDim;
    g.stroke();
  };
  g.save();
  // Card stock: the warm-white border, the lightest paper tone.
  rr(g, 0, 0, w, h, u(14));
  g.fillStyle = ui.bg;
  g.fill();

  // The frame inside the border: a darker paper, the pair as a pinline round it.
  const FB = u(20);
  rr(g, FB, FB, w - 2 * FB, h - 2 * FB, u(6));
  const frame = g.createLinearGradient(0, FB, 0, h - FB);
  frame.addColorStop(0, p.stone.floor);
  frame.addColorStop(1, p.stone.inset);
  g.fillStyle = frame;
  g.fill();
  g.lineWidth = u(2.2);
  g.strokeStyle = pair(FB, h - FB, w - FB, FB);
  g.stroke();
  rr(g, FB + u(3.5), FB + u(3.5), w - 2 * FB - u(7), h - 2 * FB - u(7), u(4));
  g.lineWidth = u(0.8);
  g.strokeStyle = ui.inkDim;
  g.stroke();

  const X = FB + u(10);
  const IW = w - 2 * X;

  // Title bar: the name in serif ink and the 2 / U / R pips.
  let y = FB + u(10);
  const titleH = u(36);
  sheet(X, y, IW, titleH, u(4));
  rig.text(g, card.name, X + u(11), y + titleH / 2 + u(1), { font: rig.font('serif', Math.round(u(19)), { weight: 400 }), color: ui.ink, base: 'middle', track: (-0.01 * u(19)) + 'px' });
  const d = u(20);
  card.mana.forEach((m, i) => pip(g, rig, m, X + IW - u(10) - d / 2 - (card.mana.length - 1 - i) * (d + u(4)), y + titleH / 2, d));

  // From the bottom up: the text box (the P/T box sits on its lower edge, as on a printed
  // card), the type bar; the art takes what is left.
  const bottom = h - FB - u(12);
  const tbH = u(162);
  const tbTop = bottom - tbH;
  const typeH = u(28);
  const typeTop = tbTop - u(7) - typeH;
  const artTop = y + titleH + u(7);
  const artH = typeTop - u(7) - artTop;

  // Art window: the image fitted whole, never cropped, on a paper ground, an ink keyline round it.
  rr(g, X + u(4), artTop, IW - u(8), artH, u(2));
  g.fillStyle = ui.bgElev;
  g.fill();
  if (art) {
    g.save();
    rr(g, X + u(4), artTop, IW - u(8), artH, u(2));
    g.clip();
    const k = Math.min((IW - u(8)) / art.width, artH / art.height);
    const aw = art.width * k;
    const ah = art.height * k;
    g.drawImage(art, X + (IW - aw) / 2, artTop + (artH - ah) / 2, aw, ah);
    g.restore();
  }
  rr(g, X + u(4), artTop, IW - u(8), artH, u(2));
  g.lineWidth = u(1.2);
  g.strokeStyle = ui.ink;
  g.stroke();

  // Type bar: the type line in mono ink, the set symbol in the day violet.
  sheet(X, typeTop, IW, typeH, u(3));
  rig.text(g, card.type, X + u(11), typeTop + typeH / 2, { font: rig.font('mono', Math.round(u(11.5)), { weight: 500 }), color: ui.ink, base: 'middle' });
  rig.text(g, '\u25C6', X + IW - u(11), typeTop + typeH / 2, { font: rig.font('sans', Math.round(u(13))), color: p.role.violet, align: 'right', base: 'middle' });

  // Text box: the first rule in mono caps in violet, then the rules in Inter Tight ink, the
  // flavour in italic under a hairline.
  sheet(X + u(4), tbTop, IW - u(8), tbH, u(3));
  const tx = X + u(16);
  const tw = IW - u(32);
  let ty = tbTop + u(12);
  card.rules.forEach((rule, i) => {
    const first = i === 0;
    const px = Math.round(u(first ? 11.5 : 14));
    const f = rig.font(first ? 'mono' : 'sans', px, { weight: first ? 600 : 400 });
    g.font = f;
    for (const line of rig.wrap(g, first ? rule.toUpperCase() : rule, tw)) {
      rig.text(g, line, tx, ty, { font: f, color: first ? p.role.violet : ui.ink, base: 'top', track: first ? (0.05 * px) + 'px' : '0px' });
      ty += px * 1.45;
    }
    ty += u(5);
  });
  ty += u(3);
  g.fillStyle = ui.lineBright;
  g.fillRect(tx, ty, tw, u(1));
  ty += u(8);
  const fpx = Math.round(u(13));
  const ff = rig.font('sans', fpx, { italic: true });
  g.font = ff;
  for (const line of rig.wrap(g, card.flavor, tw - u(56))) {
    rig.text(g, line, tx, ty, { font: ff, color: ui.inkDim, base: 'top' });
    ty += fpx * 1.4;
  }

  // P/T box on the text box's lower right edge.
  g.font = rig.font('serif', Math.round(u(19)));
  const ptW = g.measureText(card.pt).width + u(28);
  const ptH = u(28);
  const px0 = X + IW - u(2) - ptW;
  const py0 = bottom - ptH * 0.55;
  sheet(px0, py0, ptW, ptH, u(3), 1.2);
  rr(g, px0 + u(2.5), py0 + u(2.5), ptW - u(5), ptH - u(5), u(2));
  g.lineWidth = u(0.9);
  g.strokeStyle = pair(px0, 0, px0 + ptW, 0);
  g.stroke();
  rig.text(g, card.pt, px0 + ptW / 2, py0 + ptH / 2 + u(1), { font: rig.font('serif', Math.round(u(19))), color: ui.ink, align: 'center', base: 'middle' });
  g.restore();
}

// The day back: the same ring and gem printed on card stock. A warm-white border, a paper field
// washed faintly with sapphire from one corner and fire from the other (ink on paper, not light),
// the pair as a pinline round the field, ink brackets, strips and tick ring, and the gem in the
// day violet with an ink rim. Nothing glows.
function drawBackDay(g, w, h, { rig, p }) {
  const ui = p.ui;
  const s = w / 340;
  const u = (v) => v * s;
  const ink = (a) => rig.alpha(ui.ink, a);
  g.save();
  rr(g, 0, 0, w, h, u(16));
  g.fillStyle = ui.bg;
  g.fill();

  const fx = u(16);
  const fw = w - 2 * fx;
  const fh = h - 2 * fx;
  g.save();
  rr(g, fx, fx, fw, fh, u(6));
  g.clip();
  const field = g.createLinearGradient(0, fx, 0, fx + fh);
  field.addColorStop(0, ui.bgElev);
  field.addColorStop(1, p.stone.floor);
  g.fillStyle = field;
  g.fillRect(fx, fx, fw, fh);
  const wash = (x, y, rx, ry, css, a, stop) => {
    g.save();
    g.translate(x, y);
    g.scale(1, ry / rx);
    const r = g.createRadialGradient(0, 0, 0, 0, 0, rx);
    r.addColorStop(0, rig.alpha(css, a));
    r.addColorStop(stop, rig.alpha(css, 0));
    g.fillStyle = r;
    g.fillRect(-rx, -rx, rx * 2, rx * 2);
    g.restore();
  };
  wash(fx, fx, fw * 0.9, fh * 0.6, p.role.fire, 0.22, 0.7);
  wash(fx + fw, fx + fh, fw * 0.9, fh * 0.6, p.role.sapphire, 0.24, 0.7);
  g.restore();
  rr(g, fx, fx, fw, fh, u(6));
  g.lineWidth = u(1.6);
  const pin = g.createLinearGradient(fx, fx, fx + fw, fx + fh);
  pin.addColorStop(0, p.role.fire);
  pin.addColorStop(1, p.role.sapphire);
  g.strokeStyle = pin;
  g.stroke();
  rr(g, fx + u(3), fx + u(3), fw - u(6), fh - u(6), u(4));
  g.lineWidth = u(0.6);
  g.strokeStyle = ink(0.45);
  g.stroke();

  // Corner brackets, top left and bottom right.
  g.lineWidth = u(1.2);
  g.strokeStyle = ink(0.6);
  const b = u(26);
  const at = fx + u(14);
  g.beginPath();
  g.moveTo(at, at + b); g.lineTo(at, at); g.lineTo(at + b, at);
  g.moveTo(w - at, h - at - b); g.lineTo(w - at, h - at); g.lineTo(w - at - b, h - at);
  g.stroke();

  // Strips above and below the gem.
  const strip = (y) => {
    const sw = u(180);
    const grad = g.createLinearGradient(w / 2 - sw / 2, 0, w / 2 + sw / 2, 0);
    grad.addColorStop(0, ink(0));
    grad.addColorStop(0.5, ink(0.7));
    grad.addColorStop(1, ink(0));
    g.fillStyle = grad;
    g.fillRect(w / 2 - sw / 2, y, sw, u(1.2));
    const grad2 = g.createLinearGradient(w / 2 - sw / 4, 0, w / 2 + sw / 4, 0);
    grad2.addColorStop(0, ink(0));
    grad2.addColorStop(0.5, ink(0.4));
    grad2.addColorStop(1, ink(0));
    g.fillStyle = grad2;
    g.fillRect(w / 2 - sw / 4, y + u(4), sw / 2, u(1));
  };
  strip(fx + u(50));
  strip(h - fx - u(50) - u(5));

  // The tick ring (svg viewBox -50..50 over 220 px) and the gem (110 px).
  const cx = w / 2;
  const cy = h / 2;
  const k = u(220) / 100;
  g.save();
  g.translate(cx, cy);
  g.scale(k, k);
  g.lineWidth = 0.6;
  g.strokeStyle = ink(0.45);
  g.beginPath();
  for (let i = 0; i < 12; i += 1) {
    const a = (i * Math.PI) / 6;
    g.moveTo(Math.sin(a) * 46, -Math.cos(a) * 46);
    g.lineTo(Math.sin(a) * 32, -Math.cos(a) * 32);
  }
  g.stroke();
  g.lineWidth = 0.7;
  g.strokeStyle = ink(0.55);
  g.beginPath(); g.arc(0, 0, 46, 0, Math.PI * 2); g.stroke();
  g.strokeStyle = ink(0.7);
  g.beginPath(); g.arc(0, 0, 32, 0, Math.PI * 2); g.stroke();
  g.restore();

  const gk = u(110) / 100;
  const hex = (r) => [[0, -r], [r * 0.868, -r / 2], [r * 0.868, r / 2], [0, r], [-r * 0.868, r / 2], [-r * 0.868, -r / 2]];
  const poly = (pts) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); };
  g.save();
  g.translate(cx, cy);
  g.scale(gk, gk);
  poly(hex(38));
  const gem = g.createLinearGradient(-30, -38, 30, 38);
  gem.addColorStop(0, rig.alpha(p.role.violet, 0.55));
  gem.addColorStop(0.5, p.role.violet);
  gem.addColorStop(1, rig.alpha(ui.ink, 0.92));
  g.fillStyle = ui.bg;
  g.fill();
  g.fillStyle = gem;
  g.fill();
  g.lineWidth = 1.3;
  g.lineJoin = 'round';
  g.strokeStyle = ui.ink;
  g.stroke();
  g.lineWidth = 0.5;
  g.strokeStyle = rig.alpha(ui.bg, 0.5);
  g.beginPath();
  for (const [x, y] of hex(38)) { g.moveTo(0, 0); g.lineTo(x, y); }
  g.stroke();
  poly(hex(14));
  g.lineWidth = 0.7;
  g.strokeStyle = rig.alpha(ui.bg, 0.75);
  g.stroke();
  poly([[0, -38], [33, -19], [0, 0], [-33, -19]]);
  g.fillStyle = rig.alpha(ui.bg, 0.22);
  g.fill();
  g.restore();
  g.restore();
}

// The art, decoded before the face is drawn. null if it cannot load (the art ground shows). By
// day the face takes the daylight repaint of the same wizard and composition; at night the
// shipped hero-art.webp from content.json.
const DAY_ART = 'public/hero-art-light.webp';
export async function loadArt(ctx) {
  const img = new Image();
  img.src = ctx.asset(ctx.mode === 'day' ? DAY_ART : ctx.content.card.artPath);
  try {
    await img.decode();
    return img;
  } catch {
    console.warn('card art did not load: ' + img.src);
    return null;
  }
}

export function roundedRect(THREE, w, h, r) {
  const s = new THREE.Shape();
  const x = -w / 2;
  const y = -h / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0, false);
  s.lineTo(x + w, y + h - r);
  s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2, false);
  s.lineTo(x + r, y + h);
  s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI, false);
  s.lineTo(x, y + r);
  s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5, false);
  return s;
}

// A flat rounded face in the xy plane, facing +z, with UVs spanning its bounds (0..1 both ways).
export function facePlane(THREE, w, h, r, material) {
  const geo = new THREE.ShapeGeometry(roundedRect(THREE, w, h, r), 6);
  const pos = geo.attributes.position;
  const uv = geo.attributes.uv;
  for (let i = 0; i < pos.count; i += 1) uv.setXY(i, pos.getX(i) / w + 0.5, pos.getY(i) / h + 0.5);
  uv.needsUpdate = true;
  return new THREE.Mesh(geo, material);
}

// The sheen a tilted card throws (o.sheen in cardSlab): a soft band across the face on the
// diagonal that the card's lean carries over it, the night card's foil running sapphire to fire
// across it, the day card's varnish a warm white. set(x, y, k): the lean, x and y in -1..1, and k
// the sheen's strength; at k 0 the shader skips it, so a card at rest pays nothing for it.
const SHEEN = { foil: 0.7, varnish: 0.32 };
function sheenOn(THREE, rig, material, kind, palette) {
  const foil = kind === 'foil';
  const u = {
    cardSheen: { value: new THREE.Vector3(0, 0, 0) },
    cardSheenA: { value: rig.color(foil ? (palette?.role.sapphire ?? C.izzetU) : '#fff6e6') },
    cardSheenB: { value: rig.color(foil ? (palette?.role.fire ?? C.izzetR) : '#fff6e6') },
    cardSheenGloss: { value: foil ? 0 : 1 },          // varnish shows on the dark ink and art, foil on the light
  };
  material.customProgramCacheKey = () => 'cardSheen';
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform vec3 cardSheen;\nuniform vec3 cardSheenA;\nuniform vec3 cardSheenB;\nuniform float cardSheenGloss;')
      // A band on the diagonal, moved by the lean, tinted along its length; foil catches on the
      // light of the face, varnish on the dark.
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
#ifdef USE_MAP
if(cardSheen.z>0.){vec2 p=vMapUv-.5;float d=dot(p,vec2(.82,.57))-cardSheen.x*.62+cardSheen.y*.4;float l=clamp(dot(diffuseColor.rgb,vec3(.3,.59,.11)),0.,1.);
totalEmissiveRadiance+=mix(cardSheenA,cardSheenB,clamp(.5+p.x*1.4+d*2.,0.,1.))*exp(-d*d/.014)*cardSheen.z*mix(.35+.65*min(l*2.,1.),1.-.75*l,cardSheenGloss);}
#endif`);
  };
  return (x, y, k) => u.cardSheen.value.set(x, y, k * SHEEN[kind]);
}

// A card slab: the rounded body (sides in the card's frame colour, its edges eased by a small
// bevel so they catch a line of light) with face and back planes just proud of it, inset by the
// bevel so it shows. Returns { group, body, face, back, sheen }. o: faceTex, backTex, emissive
// (0..1), rough, edge (CSS colour of the body), sheen ('foil' or 'varnish': the face's material
// then takes the tilt's sheen, and sheen is its set(x, y, k); otherwise sheen is null), palette.
export function cardSlab(THREE, rig, w, h, t, o = {}) {
  const r = w * (14 / 420);
  const b = Math.min(t * 0.28, w * 0.005);                          // the bevel, metres
  const group = new THREE.Group();
  const body = new THREE.Mesh(
    new THREE.ExtrudeGeometry(roundedRect(THREE, w - 2 * b, h - 2 * b, r - b), { depth: t - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 3, curveSegments: 6 }),
    new THREE.MeshStandardMaterial({ color: rig.color(o.edge ?? C.frameDeep), roughness: 0.45, metalness: 0 }),
  );
  body.position.z = -t / 2 + b;
  group.add(body);
  // The face answers light at o.albedo of its colours (the hero's coloured spots would otherwise
  // wash the art) and carries itself the rest of the way on o.emissive.
  const mat = (tex) => new THREE.MeshStandardMaterial({
    map: tex,
    color: new THREE.Color(o.albedo ?? 1, o.albedo ?? 1, o.albedo ?? 1),
    roughness: o.rough ?? 0.55,
    metalness: 0,
    emissive: new THREE.Color(1, 1, 1),
    emissiveMap: tex,
    emissiveIntensity: o.emissive ?? 0.5,
  });
  const fw = w - 1.6 * b;
  const fh = h - 1.6 * b;
  const face = facePlane(THREE, fw, fh, r - 0.8 * b, mat(o.faceTex));
  face.position.z = t / 2 + 0.0015;
  group.add(face);
  const sheen = o.sheen ? sheenOn(THREE, rig, face.material, o.sheen, o.palette) : null;
  let back = null;
  if (o.backTex) {
    back = facePlane(THREE, fw, fh, r - 0.8 * b, mat(o.backTex));
    back.rotation.y = Math.PI;
    back.position.z = -t / 2 - 0.0015;
    group.add(back);
  }
  return { group, body, face, back, sheen };
}
