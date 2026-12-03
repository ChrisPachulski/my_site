// Station writing: Writing, "the reading room", in the NW bay.
//
// Redesigned on the owner's direction (2026-12-01): no spines. The back wall carries eight large
// face-out covers on two lit ledges: the four newest posts on top, the four featured posts below.
// Each cover says what the post is: its topic tags, its short title with the catalog's pivot word,
// the rest of the title as the hook, date and read time. The side walls hold the rest of the
// archive in index boxes, two stacked on a stone plinth against each side wall: one box per first
// tag that leads five or more of those posts and one box for the rest, each printing the tag,
// count, year span and three newest titles.
// Under the headline a bar strip counts posts per year. Everything is drawn from content.json.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates (its userData.update(state)
// takes the page's input, see "input state" below), cams (walk, close, box, doc), notes, hero (this
// station's own lights). The bay mouth is z = 0, the back wall z = -3.5,
// the bay 5 wide and 4.2 high; the visitor stands at +z.

import { topics } from '../../lib/topics.js';
import { LIMITS } from '../content.js';

export const id = 'writing';

// ---- layout ----

const COVER = { w: 1.15, h: 0.84, t: 0.025, lean: 0.07, gap: 0.05, res: 660 };  // face-out covers, four to a ledge across the wall; res: px a metre the close camera needs at 2x
const LEDGE = { d: 0.17, t: 0.06, low: 0.62, high: 1.64 };                      // ledge tops
const BACK = -3.5;
const PANEL = { w: 4.92, h: 4.12, d: 0.06 };                                    // the dark field behind the covers
const STRIP = { w: 3.6, h: 0.4, y: 2.78 };                                      // posts per year
const HEAD = { w: 4.7, h: 0.6, y: 3.42 };                                       // the headline
const BOX = { w: 1.0, h: 0.62, d: 0.42, turn: (40 * Math.PI) / 180 };           // index boxes, turned from the mouth toward the centre
const STACK = { x: 1.95, z: -0.6, plinth: 0.6, slab: 0.05 };                    // two boxes stacked on a plinth, one stack per side wall

export const cams = {
  walk: { pos: [0, 1.7, 2.2], look: [0, 2.0, -3], fov: 58 },
  // Both ledges edge to edge and the year strip above them.
  close: { pos: [0, 1.7, -0.39], look: [0, 1.7, -3.4], fov: 50 },
  // The upper box on the right wall (one of its titles is stamped), the covers out of frame.
  box: { pos: [0.47, 1.6, 0.428], look: [1.815, 1.58, -0.439], fov: 26 },
  // Document mode: from the left of the mouth, looking straight in, so the bay lands in the right
  // of the frame and the slit windows stay out of it. The page beside it carries the section's own
  // headline and its full post list, so the headline sign and the left stack of boxes (which from
  // here stands in front of the lower covers and cuts their titles) are hidden for this view.
  doc: { pos: [-2.5, 1.6, 3], look: [-2.875, 1.75, -3.5], fov: 54, side: 'right', hide: ['headline', 'stack-left'] },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// the two ledges of covers (below the hidden headline) and the stand at the front. A box in this station's frame.
export const subject = { min: [-2.46, 0, -3.5], max: [2.5, 2.48, -0.09] };

export const notes = {
  see: 'The reading room: eight large face-out covers on two lit ledges (the four newest posts above, the four featured below), each with its tags, title, hook and date; the rest of the archive in four labelled index boxes stacked two to a side wall; a posts-per-year strip under the headline.',
  input: 'Pointing at a cover lifts it and lights its hook, a click opens the post; pointing at a box slides it out and fans its titles, a click opens Writing filtered to that topic. The topic filter is new behaviour: the site has none today and the build would add it.',
  modelled: 'The ledges, the two box plinths, one cover slab and one index box in Blender, reused; cover faces, box fronts, the year strip and the headline as canvas textures from catalog.js.',
  content: 'catalog.js in order: the four newest and the four featured posts (Sections.jsx FEATURED) as covers, title split at its colon into title and hook, the catalog pivot word, tags, date, read time and stamp; every other post counted into a box by its first tag.',
  fallback: 'The Writing section unchanged, the grid of tiles; the still frame shows the covers and the boxes.',
};

// Hero light: one violet spot on each ledge, a softer one on each stack of boxes, and the warm
// reading light at low level under the top ledge.
export const hero = [
  { kind: 'spot', role: 'violet', pos: [0, 4.05, 0.6], target: [0, LEDGE.high + 0.42, -3.4], intensity: 50, angle: 0.85, penumbra: 0.5, distance: 11 },
  { kind: 'spot', role: 'violet', pos: [0, 3.6, 1.2], target: [0, LEDGE.low + 0.42, -3.4], intensity: 50, angle: 0.8, penumbra: 0.5, distance: 11 },
  { kind: 'spot', role: 'violet', pos: [0.4, 3.9, 0.6], target: [-STACK.x, 1.25, STACK.z], intensity: 26, angle: 0.5, penumbra: 0.95, distance: 8 },
  { kind: 'spot', role: 'violet', pos: [-0.4, 3.9, 0.6], target: [STACK.x, 1.25, STACK.z], intensity: 26, angle: 0.5, penumbra: 0.95, distance: 8 },
  { kind: 'point', role: 'reading', pos: [0, LEDGE.high - 0.2, -2.9], intensity: 1.2, distance: 3 },
];

// ---- reading the catalog ----

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const yearOf = (p) => Number(p.date.match(/\d{4}/)[0]);
const when = (p) => yearOf(p) * 12 + Math.max(0, MONTHS.indexOf(p.date.slice(0, 3)));
const firstTag = (p) => p.cats.split('·')[0].trim();

// Title and hook: the words before and after the title's first colon (Magic: The Gathering is a
// name, not a break). No colon, no hook: the catalog has no other summary.
function split(title) {
  const guarded = title.replace('Magic: The Gathering', 'Magic\u0000 The Gathering');
  const i = guarded.indexOf(': ');
  const back = (s) => s.replace('\u0000', ':');
  return i > 0 ? { short: back(guarded.slice(0, i)), hook: back(guarded.slice(i + 2)) } : { short: title, hook: null };
}

// The ledges: the four newest posts not featured, and the four featured.
function ledges(posts, featured) {
  const feat = featured.map((slug) => posts.find((p) => p.slug === slug)).filter(Boolean);
  const newest = posts.filter((p) => !featured.includes(p.slug)).slice(0, LIMITS.writingLedge);
  return { top: newest, bottom: feat };
}

// The boxes: every other post, by first tag; a tag leading five or more gets its own box, the
// rest share one whose label names them, most posts first. BOXES at most (two stacks of two).
const BOXES = 4;
function boxes(posts, onLedge) {
  const rest = posts.filter((p) => !onLedge.includes(p));
  const by = new Map();
  for (const p of rest) by.set(firstTag(p), [...(by.get(firstTag(p)) ?? []), p]);
  const big = [...by].filter(([, list]) => list.length >= 5).sort((a, b) => b[1].length - a[1].length);
  const small = [...by].filter(([, list]) => list.length < 5).sort((a, b) => b[1].length - a[1].length);
  // The two stacks hold four boxes: past that, the smaller own topics fold into the shared box.
  const own = small.length || big.length > BOXES ? BOXES - 1 : BOXES;
  const shared = [...big.slice(own), ...small];
  const out = big.slice(0, own).map(([tag, list]) => ({ tags: [tag], list }));
  if (shared.length) out.push({ tags: shared.map(([tag]) => tag), list: shared.flatMap(([, list]) => list), rest: true });
  for (const b of out) {
    const years = b.list.map(yearOf);
    b.span = [Math.min(...years), Math.max(...years)];
    b.newest = [...b.list].sort((a, c) => when(c) - when(a)).slice(0, 3);
  }
  if (out.reduce((a, b) => a + b.list.length, 0) !== rest.length) throw new Error('writing: boxes do not hold every post off the ledges');
  return out;
}

// ---- canvas helpers (local to this station) ----

function label(rig, g, string, x, y, px, color, o = {}) {
  return rig.text(g, string.toUpperCase(), x, y, { font: rig.font('mono', px, { weight: o.weight ?? 500 }), color, track: (px * (o.track ?? 0.08)).toFixed(1) + 'px', align: o.align, base: o.base });
}

// The site's .card-stamp: mono 700 uppercase tracked 0.14em, padding 3px 8px, a 2px border with a
// 5px radius and a 1px inset ring at half strength, rotated -8deg, opacity 0.92. f is the font px;
// every other measure scales from the site's 9px. Centred on (cx, cy).
function stampSize(rig, g, string, f) {
  const k = f / 9;
  g.font = rig.font('mono', f, { weight: 700 });
  g.letterSpacing = (f * 0.14).toFixed(2) + 'px';
  const tw = g.measureText(string.toUpperCase()).width;
  g.letterSpacing = '0px';
  return { w: tw + 2 * 8 * k + 2 * 2 * k, h: f + 2 * 3 * k + 2 * 2 * k };
}

function stamp(rig, g, string, cx, cy, f, red) {
  const k = f / 9;
  const { w, h } = stampSize(rig, g, string, f);
  g.save();
  g.globalAlpha = 0.92;
  g.translate(cx, cy);
  g.rotate((-8 * Math.PI) / 180);
  g.font = rig.font('mono', f, { weight: 700 });
  g.letterSpacing = (f * 0.14).toFixed(2) + 'px';
  const rr = (x, y, ww, hh, r) => { g.beginPath(); g.roundRect(x, y, ww, hh, r); };
  g.strokeStyle = red;
  g.lineWidth = 2 * k;
  rr(-w / 2 + k, -h / 2 + k, w - 2 * k, h - 2 * k, 5 * k);
  g.stroke();
  g.globalAlpha = 0.92 * 0.5;
  g.lineWidth = 1 * k;
  rr(-w / 2 + 2.5 * k, -h / 2 + 2.5 * k, w - 5 * k, h - 5 * k, 3.5 * k);
  g.stroke();
  g.globalAlpha = 0.92;
  g.fillStyle = red;
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillText(string.toUpperCase(), 0, f * 0.06);
  g.letterSpacing = '0px';
  g.restore();
  return w;
}


// Lay words out in lines of maxW, each word in its own font; returns rows of { word, x, font, pivot }.
function richRows(g, words, maxW, fontFor) {
  const rows = [[]];
  let x = 0;
  for (const w of words) {
    g.font = fontFor(w);
    const ww = g.measureText(w.word).width;
    const sp = g.measureText(' ').width;
    if (x > 0 && x + sp + ww > maxW) { rows.push([]); x = 0; }
    const at = x > 0 ? x + sp : 0;
    rows[rows.length - 1].push({ ...w, x: at, font: fontFor(w) });
    x = at + ww;
  }
  return rows;
}

// Words of a string, the first word equal to the pivot marked (exactly one pivot per cover).
function words(string, pivot, state) {
  const clean = (s) => s.replace(/[^\p{L}\p{N}'-]/gu, '');
  return string.split(' ').map((word) => {
    const hit = !state.used && pivot && clean(word) === clean(pivot);
    if (hit) state.used = true;
    return { word, pivot: hit };
  });
}

// A printed face: lit like the stone it is drawn on, with a faint self light that carries the ink,
// taken from the face's own map (one canvas a sign). At night the violet is printed as a pale
// violet, mixed toward the ink, so tags and pivot words read evenly across the ledge, and the stamp
// red is printed toward the ground so it reads as red ink, not a lamp.
function nightInk(rig, p) {
  const pale = (c) => rig.mix(c, p.ui.ink, 0.3);
  const red = rig.mix(p.role.stamp, p.ui.bg, 0.55);
  return { ...p, ui: { ...p.ui, accent: pale(p.ui.accent) }, role: { ...p.role, violet: pale(p.role.violet), stamp: red } };
}

function printSign(ctx, parent, w, h, face, o = {}) {
  const { THREE, rig, palette: p } = ctx;
  // ppm is the face's layout scale (its type sizes are in those pixels); res is the pixel density
  // the canvas is drawn at, what the sign's closest camera needs, the layout scaled to it.
  const ppm = o.ppm ?? 200;
  const res = Math.min(ppm, o.res ?? ppm);
  const cw = Math.max(2, Math.round(w * res));
  const ch = Math.max(2, Math.round(h * res));
  const k = res / ppm;
  const at = (draw) => (g, pw, ph) => {
    g.scale(k, k);
    draw(g, pw / k, ph / k);
  };
  const night = ctx.mode === 'night';
  const map = rig.canvasTex(cw, ch, at(face(night ? nightInk(rig, p) : p)));
  // The face lights itself from its own map: no second canvas.
  const glowMap = o.emissive ? map : null;
  const material = new THREE.MeshStandardMaterial({ map, roughness: 0.9, metalness: 0, transparent: !!o.transparent, emissive: new THREE.Color(1, 1, 1), emissiveMap: glowMap, emissiveIntensity: o.emissive ?? 0, polygonOffset: true, polygonOffsetFactor: -2 });
  if (!glowMap) material.emissive.setRGB(0, 0, 0);
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material);
  mesh.position.set(o.x ?? 0, o.y ?? 0, o.z ?? 0);
  parent.add(mesh);
  return mesh;
}


// ---- faces ----

// Where a cover's title and hook lines fall: the largest title size (two lines at most) that leaves
// room for the hook. Shared by the cover and its lit-hook overlay, so the two print in register.
function coverLayout(rig, g, post, w, h) {
  const m = 72;
  const inner = w - 2 * m;
  const { short, hook } = split(post.title);
  const state = { used: false };
  const tWords = words(short, post.pivot, state);
  const hWords = hook ? words(hook, post.pivot, state) : [];
  const metaY = h - m;
  const top = m + 70;
  let tpx = 108;
  let hpx = 46;
  let tRows;
  let hRows;
  for (; tpx >= 54; tpx -= 2) {
    hpx = Math.max(34, Math.round(tpx * 0.5));
    tRows = richRows(g, tWords, inner, (x) => rig.font('serif', tpx, { italic: x.pivot }));
    hRows = richRows(g, hWords, inner, (x) => (x.pivot ? rig.font('serif', Math.round(hpx * 1.15), { italic: true }) : rig.font('sans', hpx)));
    const need = tRows.length * tpx * 1.04 + (hRows.length ? 36 + hRows.length * hpx * 1.36 : 0);
    if (tRows.length <= 2 && need <= metaY - 64 - top) break;
  }
  const out = { title: [], hook: [], ruleY: 0, hpx };
  let y = top;
  for (const row of tRows) {
    y += tpx;
    out.title.push({ row, y });
    y += tpx * 0.04;
  }
  if (hRows.length) {
    y += 30;
    out.ruleY = y - 6;
    y += 6;
    for (const row of hRows) {
      y += hpx * 1.36;
      out.hook.push({ row, y });
    }
  }
  return out;
}

// The band of a cover (top and bottom, in its 1000 px a metre layout) that the hook and its rule
// take, from the same layout the cover is drawn with.
function hookBand(rig, post) {
  const g = document.createElement('canvas').getContext('2d');
  const L = coverLayout(rig, g, post, COVER.w * 1000, COVER.h * 1000);
  return [Math.floor(L.ruleY - 12), Math.ceil(L.hook[L.hook.length - 1].y + L.hpx * 0.45)];
}

// The lit hook: the hook's lines alone, in full ink, and its short rule in violet, on a clear
// sheet laid over the cover; hover fades it in.
function hookFace(rig, p, post) {
  return (g, w, h) => {
    const L = coverLayout(rig, g, post, w, h);
    const m = 72;
    g.fillStyle = p.role.violet;
    g.fillRect(m, L.ruleY, 90, 3);
    for (const line of L.hook) for (const r of line.row) rig.text(g, r.word, m + r.x, line.y, { font: r.font, color: r.pivot ? p.role.violet : p.ui.ink });
  };
}

// A fanned index card: one of a box's titles, its date and the stamp where the catalog has one.
function fanFace(rig, p, post) {
  return (g, w, h) => {
    const ui = p.ui;
    g.fillStyle = ui.bgCard;
    g.fillRect(0, 0, w, h);
    g.strokeStyle = ui.lineBright;
    g.lineWidth = 2;
    g.strokeRect(1, 1, w - 2, h - 2);
    const m = 22;
    const inner = w - 2 * m;
    label(rig, g, post.date, m, m + 16, 18, ui.inkMute);
    if (post.stamp) stamp(rig, g, post.stamp, w - m - stampSize(rig, g, post.stamp, 14).w / 2, m + 10, 14, p.role.stamp);
    const short = split(post.title).short;
    let px = 40;
    let lines;
    for (; px >= 22; px -= 1) {
      g.font = rig.font('serif', px);
      lines = rig.wrap(g, short, inner);
      if (lines.length <= 3) break;
    }
    lines.slice(0, 3).forEach((line, i) => rig.text(g, line, m, m + 40 + px * 1.02 * (i + 1), { font: rig.font('serif', px), color: ui.ink }));
  };
}

// A cover: tags (mono, violet), the FEATURED chip, the short title large in serif with the pivot
// italic in violet, the hook in Inter Tight, date and read time in mono, the stamp as ink.
function coverFace(rig, p, post, isFeatured) {
  return (g, w, h) => {
    const ui = p.ui;
    g.fillStyle = ui.bgElev;
    g.fillRect(0, 0, w, h);
    g.strokeStyle = ui.lineBright;
    g.lineWidth = 2;
    g.strokeRect(1, 1, w - 2, h - 2);
    const m = 72;
    const inner = w - 2 * m;
    // Tags, and the chip on the right for a featured post.
    let chipW = 0;
    if (isFeatured) {
      const cpx = 26;
      g.font = rig.font('mono', cpx, { weight: 500 });
      g.letterSpacing = (cpx * 0.08).toFixed(1) + 'px';
      const tw = g.measureText('FEATURED').width;
      g.letterSpacing = '0px';
      chipW = tw + 40;
      g.fillStyle = p.ui.accentSoft;
      g.fillRect(w - m - chipW, m - 6, chipW, cpx + 22);
      label(rig, g, 'Featured', w - m - chipW / 2, m + cpx + 1, cpx, p.role.violet, { align: 'center' });
    }
    const tpx = rig.fitPx(g, post.cats.toUpperCase(), inner - chipW - 30, 34, 'mono', { weight: 500, track: '2.7px' });
    label(rig, g, post.cats, m, m + 28, tpx, p.role.violet);
    // Title and hook, one pivot between them.
    const L = coverLayout(rig, g, post, w, h);
    for (const line of L.title) for (const r of line.row) rig.text(g, r.word, m + r.x, line.y, { font: r.font, color: r.pivot ? p.role.violet : ui.ink });
    if (L.hook.length) {
      g.fillStyle = ui.line;
      g.fillRect(m, L.ruleY, 90, 2);
      for (const line of L.hook) for (const r of line.row) rig.text(g, r.word, m + r.x, line.y, { font: r.font, color: r.pivot ? p.role.violet : ui.inkDim });
    }
    const metaY = h - m;
    g.fillStyle = ui.line;
    g.fillRect(m, metaY - 46, inner, 2);
    label(rig, g, post.date + '  ·  ' + post.read + ' read', m, metaY, 30, ui.inkMute);
    if (post.stamp) {
      // Stamp font px: about 4 cm of cover.
      const sf = 40;
      const sw = stampSize(rig, g, post.stamp, sf).w;
      stamp(rig, g, post.stamp, w - m - sw / 2 - 8, metaY - 18, sf, p.role.stamp);
    }
  };
}

// An index box front: the tag (or the tags it gathers) in serif, count and year span in mono, the
// three newest titles with their dates and the stamp mark.
function boxFace(rig, p, box) {
  return (g, w, h) => {
    const ui = p.ui;
    g.fillStyle = ui.bgCard;
    g.fillRect(0, 0, w, h);
    g.strokeStyle = ui.lineBright;
    g.lineWidth = 2;
    g.strokeRect(1, 1, w - 2, h - 2);
    const m = 52;
    const inner = w - 2 * m;
    const name = box.tags.join(' · ');
    let y = m;
    if (box.tags.length === 1) {
      const px = rig.fitPx(g, name, inner, 130, 'serif');
      y += px * 0.82;
      rig.text(g, name, m, y, { font: rig.font('serif', px), color: ui.ink });
    } else {
      // The shared box names every tag it gathers, in two lines at most: past that, the last tags
      // give way to a count ("+ 3 more").
      const named = (n) => box.tags.slice(0, n).join(' · ') + (n < box.tags.length ? ' + ' + (box.tags.length - n) + ' more' : '');
      let px = 52;
      let lines;
      for (let n = box.tags.length; n >= 1; n -= 1) {
        for (px = 52; px >= 30; px -= 1) { g.font = rig.font('serif', px); lines = rig.wrap(g, named(n), inner); if (lines.length <= 2) break; }
        if (lines.length <= 2) break;
      }
      for (const line of lines.slice(0, 2)) { y += px * 1.02; rig.text(g, line, m, y, { font: rig.font('serif', px), color: ui.ink }); }
    }
    y += 50;
    const span = box.span[0] === box.span[1] ? String(box.span[0]) : box.span[0] + '–' + box.span[1];
    const wc = label(rig, g, box.list.length + ' posts', m, y, 30, p.role.violet, { weight: 600 });
    label(rig, g, '  ·  ' + span, m + wc, y, 30, ui.inkMute);
    y += 26;
    g.fillStyle = ui.line;
    g.fillRect(m, y, inner, 2);
    label(rig, g, 'Newest', m, y + 44, 22, ui.inkMute);
    y += 50;
    const rowH = (h - m - y) / 3;
    box.newest.forEach((post, i) => {
      const ry = y + rowH * i + rowH * 0.62;
      const dateW = 160;
      // Stamp font px in a list row.
      const sf = 26;
      const stampW = post.stamp ? stampSize(rig, g, post.stamp, sf).w + 30 : 0;
      const tpx = rig.fitPx(g, split(post.title).short, inner - dateW - stampW - 20, 40, 'serif');
      rig.text(g, split(post.title).short, m, ry, { font: rig.font('serif', tpx), color: ui.ink });
      if (post.stamp) stamp(rig, g, post.stamp, w - m - dateW - stampW / 2, ry - 12, sf, p.role.stamp);
      label(rig, g, post.date, w - m, ry, 22, ui.inkMute, { align: 'right' });
    });
  };
}

// Posts per year: bars on hairlines, the count over each, the year under, the total at the end.
// With focus ({ name, posts }, a topic chosen on the page) the full bars stay as faint ghosts and
// the topic's own bars, counts, total and span are printed over them.
function stripFace(rig, p, mode, posts, focus = null) {
  return (g, w, h) => {
    const ui = p.ui;
    // At night a solid violet bar under the violet spot reads as a lamp; there the bars are
    // plain ink, so they read as print.
    const barInk = mode === 'night' ? ui.inkDim : p.role.violet;
    const ys = posts.map(yearOf);
    const y0 = Math.min(...ys);
    const y1 = Math.max(...ys);
    const counts = [];
    for (let y = y0; y <= y1; y += 1) counts.push([y, ys.filter((v) => v === y).length]);
    const max = Math.max(...counts.map(([, c]) => c));
    const chartW = w * 0.74;
    const slot = chartW / counts.length;
    const base = h - 46;
    const top = 40;
    g.fillStyle = ui.lineBright;
    g.fillRect(0, base, chartW, 2);
    const height = (c) => (c ? Math.max(4, ((base - top - 4) * c) / max) : 0);
    const fys = focus ? focus.posts.map(yearOf) : null;
    counts.forEach(([year, all], i) => {
      const x = i * slot + slot * 0.2;
      const bw = slot * 0.6;
      const c = focus ? fys.filter((v) => v === year).length : all;
      const bh = height(c);
      if (focus && all) {
        g.fillStyle = ui.lineBright;
        g.fillRect(x, base - height(all), bw, height(all));
      }
      g.fillStyle = barInk;
      if (bh) g.fillRect(x, base - bh, bw, bh);
      label(rig, g, String(c), x + bw / 2, base - Math.max(bh, focus ? height(all) : 0) - 10, 22, c ? ui.ink : ui.inkMute, { align: 'center' });
      label(rig, g, String(year), x + bw / 2, h - 10, 22, ui.inkMute, { align: 'center', track: 0.02 });
    });
    const tx = chartW + w * 0.05;
    const night = mode === 'night';
    const role = night ? 'display' : 'serif';
    const tpx = night ? 76 : 96;
    const shown = focus ? focus.posts : posts;
    const sy = shown.map(yearOf);
    const span = Math.min(...sy) === Math.max(...sy) ? String(sy[0]) : Math.min(...sy) + '–' + Math.max(...sy);
    rig.text(g, String(shown.length), tx, base - 30, { font: rig.font(role, tpx), color: ui.ink });
    label(rig, g, (focus ? focus.name : 'posts') + ', ' + span, tx, h - 10, 22, focus ? p.role.violet : ui.inkMute);
  };
}

// ---- input state (Phase 2) ----
//
// The page emits { hover, topic } for this station (SPEC, Phase 2, the bridge table); the engine
// calls group.userData.update(state) on change. hover (a post slug) lifts that cover and lights
// its hook; topic slides that box out of its stack and fans its titles. A topic is matched to a
// box by its tag in kebab case ('claude-code'), by the tag itself, or for the shared box by
// 'other' or 'rest' or any one of the tags it gathers.

const LIFT = { y: 0.03, z: 0.05 };                                                      // a hovered cover rises off its ledge
const DRAW = 0.28;                                                                      // how far a box slides out, metres
const FAN = { w: 0.34, h: 0.24, n: 5, spread: 0.2, turn: 0.16, rise: 0.25, res: 870 };  // fanned index cards
const VEIL = 0.62;                                                                      // a dimmed cover's veil, at full strength
const MS = { cover: 200, box: 300 };                                                    // tween lengths (SPEC: 180 to 320 ms)

const kebab = (s) => String(s).toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
const lerp = (a, b, t) => a + (b - a) * t;

function boxFor(B, topic) {
  if (topic === null || topic === undefined || topic === '') return -1;
  const t = kebab(topic);
  const own = B.findIndex((b) => !b.rest && (b.tags[0] === topic || kebab(b.tags[0]) === t));
  if (own >= 0) return own;
  return B.findIndex((b) => b.rest && (t === 'other' || t === 'rest' || b.tags.some((tag) => tag === topic || kebab(tag) === t)));
}

// One tween at a time per station: through the engine's helper (ctx.tween, or opts.tween from a
// harness; opts.tween null lands at once), called as tween(ms, step) with step(k) for k rising to 1,
// already eased, and returning a cancel function; without one the state lands at once.
function runner(ctx) {
  let cancel = null;
  return (ms, step, opts) => {
    if (cancel) cancel();
    cancel = null;
    const tween = opts && 'tween' in opts ? opts.tween : ctx.tween;
    if (typeof tween !== 'function') {
      step(1);
      return;
    }
    const c = tween(ms, step);
    cancel = typeof c === 'function' ? c : null;
  };
}


// ---- build ----

export function build(ctx) {
  const { THREE, rig, palette: p, mode, content } = ctx;
  const g = new THREE.Group();
  const day = mode === 'day';
  const { posts, featured, headline } = content.writing;
  const glowK = day ? 0.08 : 0.34;                        // ink self light per mode
  const TOPICS = topics(posts);                           // the page filter's topics (src/lib/topics.js)

  const panelMat = rig.stone(p.stone.seam, { rough: 0.9 });
  const stoneMat = rig.stone(p.stone.trim, { rough: 0.88 });
  const coverMat = rig.stone(p.ui.bgElev, { rough: 0.85 });
  const boxMat = rig.stone(p.ui.bgCard, { rough: 0.85 });
  const hair = rig.lit(p.role.violet, day ? 0.9 : 0.45);

  // The dark field on the back wall that the covers, the strip and the headline sit on.
  rig.box(g, PANEL.w, PANEL.h, PANEL.d, panelMat, 0, 0, BACK + PANEL.d / 2 + 0.002);
  const face = BACK + PANEL.d + 0.002;

  // Two ledges of four covers each.
  const L = ledges(posts, featured);
  const covers = [];
  const rowW = LIMITS.writingLedge * COVER.w + (LIMITS.writingLedge - 1) * COVER.gap;
  // The ledges, the stands and the boxes stay code-built: their models (world-models/_reading-ledge.py,
  // _archive-stack.py, _archive-box.py) lost the side-by-side at the close and box cameras
  // (world-models/evidence/writing-*.png).
  for (const [y, list, isFeat] of [[LEDGE.high, L.top, false], [LEDGE.low, L.bottom, true]]) {
    rig.box(g, rowW + 0.16, LEDGE.t, LEDGE.d, stoneMat, 0, y - LEDGE.t, face + LEDGE.d / 2);
    rig.bar(g, [-rowW / 2 - 0.07, y + 0.003, face + LEDGE.d - 0.004], [rowW / 2 + 0.07, y + 0.003, face + LEDGE.d - 0.004], 0.006, hair);
    list.forEach((post, i) => {
      const c = new THREE.Group();
      c.position.set(-rowW / 2 + COVER.w / 2 + i * (COVER.w + COVER.gap), y, face + 0.09);
      c.rotation.x = -COVER.lean;
      rig.box(c, COVER.w, COVER.h, COVER.t, coverMat, 0, 0, 0);
      printSign(ctx, c, COVER.w, COVER.h, (pp) => coverFace(rig, pp, post, isFeat), { ppm: 1000, res: COVER.res, y: COVER.h / 2, z: COVER.t / 2 + 0.002, emissive: glowK });
      // The lit hook covers only the band of the cover its lines and rule sit in.
      const band = split(post.title).hook ? hookBand(rig, post) : null;
      const hook = band ? printSign(ctx, c, COVER.w, (band[1] - band[0]) / 1000, (pp) => (g) => {
        g.translate(0, -band[0]);
        hookFace(rig, pp, post)(g, COVER.w * 1000, COVER.h * 1000);
      }, { ppm: 1000, res: COVER.res, y: COVER.h - (band[0] + band[1]) / 2000, z: COVER.t / 2 + 0.004, transparent: true, emissive: glowK * 1.6 }) : null;
      if (hook) {
        hook.material.opacity = 0;
        hook.visible = false;
      }
      // Dimmed while the page's topic filter shows another topic: a veil of the ground colour.
      const veil = new THREE.Mesh(new THREE.PlaneGeometry(COVER.w, COVER.h), new THREE.MeshBasicMaterial({ color: rig.color(p.ui.bg), transparent: true, opacity: 0, depthWrite: false }));
      veil.position.set(0, COVER.h / 2, COVER.t / 2 + 0.006);
      veil.visible = false;
      c.add(veil);
      g.add(c);
      covers.push({ post, group: c, hook, veil, topic: TOPICS.find((t) => t.posts.includes(post))?.id, rest: c.position.clone() });
    });
  }
  // The reading light: a warm strip under the top ledge, low and dim.
  rig.bar(g, [-rowW / 2, LEDGE.high - LEDGE.t - 0.008, face + LEDGE.d - 0.04], [rowW / 2, LEDGE.high - LEDGE.t - 0.008, face + LEDGE.d - 0.04], 0.012, rig.lit(p.role.reading, day ? 0.5 : 0.8));

  // The posts-per-year strip and the headline above it.
  const strip = printSign(ctx, g, STRIP.w, STRIP.h, (pp) => stripFace(rig, pp, mode, posts), { ppm: 500, y: STRIP.y, z: face + 0.003, transparent: true, emissive: glowK });
  // A chosen topic's strip, drawn the first time it is chosen; it replaces the full one. The two
  // most recently chosen are kept, the others dropped.
  const focusStrips = new Map();
  const focusStrip = (i) => {
    if (focusStrips.has(i)) {
      const kept = focusStrips.get(i);
      focusStrips.delete(i);
      focusStrips.set(i, kept);
    } else {
      const t = TOPICS[i];
      const focus = { name: t.id === 'other' ? 'Other topics' : t.tags[0], posts: t.posts };
      const m = printSign(ctx, g, STRIP.w, STRIP.h, (pp) => stripFace(rig, pp, mode, posts, focus), { ppm: 500, y: STRIP.y, z: face + 0.0045, transparent: true, emissive: glowK });
      m.material.opacity = 0;
      m.visible = false;
      focusStrips.set(i, m);
      for (const [j, old] of focusStrips) {
        if (focusStrips.size <= 2 || j === i || now.s[j] > 0.001) continue;
        g.remove(old);
        old.geometry.dispose();
        old.material.map?.dispose();
        old.material.emissiveMap?.dispose();
        old.material.dispose();
        focusStrips.delete(j);
      }
    }
    return focusStrips.get(i);
  };
  // Hidden while the document camera is on this station, where the page carries the same words;
  // the engine toggles it, so the other stations' doc frames (and walk mode) still see it.
  const docHidden = new THREE.Group();
  docHidden.userData.docHide = true;
  g.add(docHidden);
  {
    printSign(ctx, docHidden, HEAD.w, HEAD.h, (pp) => (c, w, h) => {
      const px = rig.fitPx(c, headline.text, w * 0.9, 130, 'serif');
      rig.pivotLine(c, headline, w / 2, h * 0.6, { px, align: 'center', ink: pp.ui.ink, pivot: pp.role.violet });
      label(rig, c, '05 / writing  // ' + posts.length + ' posts', w / 2, h * 0.95, Math.round(px * 0.27), pp.ui.inkMute, { align: 'center' });
    }, { ppm: 260, y: HEAD.y, z: face + 0.003, transparent: true, emissive: day ? 0.08 : 0.3 });
  }

  // The archive: one stack per side wall, a stone plinth, a box, a stone slab, a box, turned
  // toward the visitor. Largest boxes on the left wall, upper first.
  const B = boxes(posts, [...L.top, ...L.bottom]);
  // The left stack stands in front of the lower covers from the doc camera, so it goes with the headline.
  for (const s of [-1, 1]) {
    const stack = new THREE.Group();
    stack.position.set(s * STACK.x, 0, STACK.z);
    stack.rotation.y = -s * BOX.turn;
    rig.box(stack, BOX.w + 0.04, STACK.plinth, BOX.d + 0.04, stoneMat, 0, 0, 0);
    rig.box(stack, BOX.w + 0.04, STACK.slab, BOX.d + 0.04, stoneMat, 0, STACK.plinth + BOX.h, 0);
    (s < 0 ? docHidden : g).add(stack);
  }
  const drawers = B.map((box, i) => {
    // Left wall first, then right; the upper box of each stack first.
    const s = i < 2 ? -1 : 1;
    const upper = i % 2 === 0;
    const b = new THREE.Group();
    b.position.set(s * STACK.x, STACK.plinth + (upper ? BOX.h + STACK.slab : 0), STACK.z);
    b.rotation.y = -s * BOX.turn;
    rig.box(b, BOX.w, BOX.h, BOX.d, boxMat, 0, 0, 0);
    printSign(ctx, b, BOX.w, BOX.h, (pp) => boxFace(rig, pp, box), { ppm: 1000, y: BOX.h / 2, z: BOX.d / 2 + 0.002, emissive: glowK });
    // Its index cards, newest at the front right: stood inside the box, out of sight, until the
    // box slides out and they rise into a fan above its open top.
    const shown = [...box.list].sort((a, c) => when(c) - when(a)).slice(0, FAN.n).reverse();
    const fan = shown.map((post, j) => {
      const mid = (shown.length - 1) / 2;
      const f = new THREE.Group();
      const z = BOX.d / 2 - 0.1 + j * 0.012;
      const inside = { x: (j - mid) * FAN.spread * 0.3, y: BOX.h - FAN.h - 0.02, z, rz: 0, rx: 0 };
      // Above the upper box the fan stands nearly upright; out of the lower box it leans well back,
      // face up to a standing visitor, so it covers less of the box above.
      const out = { x: (j - mid) * FAN.spread, y: BOX.h - FAN.h + (upper ? FAN.rise : FAN.rise * 0.8), z, rz: -(j - mid) * FAN.turn, rx: upper ? -0.2 : -0.9 };
      printSign(ctx, f, FAN.w, FAN.h, (pp) => fanFace(rig, pp, post), { ppm: 1000, res: FAN.res, y: FAN.h / 2, z: 0, emissive: glowK });
      f.visible = false;
      b.add(f);
      return { group: f, inside, out };
    });
    (s < 0 ? docHidden : g).add(b);
    return { box, group: b, fan, rest: b.position.clone(), normal: new THREE.Vector3(Math.sin(b.rotation.y), 0, Math.cos(b.rotation.y)) };
  });

  // The state, as numbers the tween moves: per cover h (lift and lit hook) and d (dimmed for another
  // topic), per box o (slid out and fanned), per topic s (its strip shown in place of the full one).
  // The topic answers in every view: the boxes on the side walls, and on the back wall (what the
  // document camera frames) the year strip and the covers.
  const now = { h: covers.map(() => 0), d: covers.map(() => 0), o: drawers.map(() => 0), s: TOPICS.map(() => 0) };
  const pose = () => {
    strip.material.opacity = 1 - Math.max(0, ...now.s);
    for (const [i, m] of focusStrips) {
      m.material.opacity = now.s[i];
      m.visible = now.s[i] > 0.001;
    }
    covers.forEach((c, i) => {
      c.veil.material.opacity = VEIL * now.d[i];
      c.veil.visible = now.d[i] > 0.001;
      const h = now.h[i];
      c.group.position.set(c.rest.x, c.rest.y + LIFT.y * h, c.rest.z + LIFT.z * h);
      if (c.hook) {
        c.hook.material.opacity = h;
        c.hook.visible = h > 0.001;
      }
    });
    drawers.forEach((d, i) => {
      const o = now.o[i];
      d.group.position.copy(d.rest).addScaledVector(d.normal, DRAW * o);
      // The cards rise once the box is most of the way out, so the lower box's clear the slab.
      const f = Math.min(1, Math.max(0, (o - 0.35) / 0.65));
      for (const card of d.fan) {
        card.group.visible = f > 0.001;
        card.group.position.set(lerp(card.inside.x, card.out.x, f), lerp(card.inside.y, card.out.y, f), card.inside.z);
        card.group.rotation.set(lerp(card.inside.rx, card.out.rx, f), 0, lerp(card.inside.rz, card.out.rz, f));
      }
    });
  };
  const run = runner(ctx);
  // The same state twice must not restart a move (the engine's contract): a target already set is skipped.
  let target = null;
  const update = (state, opts) => {
    const st = state?.writing ?? state ?? {};
    const open = boxFor(B, st.topic);
    const chosen = st.topic ? TOPICS.findIndex((t) => t.id === st.topic || t.id === kebab(st.topic)) : -1;
    const to = {
      h: covers.map((c) => (c.post.slug === st.hover ? 1 : 0)),
      d: covers.map((c) => (chosen >= 0 && c.topic !== TOPICS[chosen].id ? 1 : 0)),
      o: drawers.map((_, i) => (i === open ? 1 : 0)),
      s: TOPICS.map((_, i) => (i === chosen ? 1 : 0)),
    };
    const key = JSON.stringify(to);
    if (key === target) return;
    target = key;
    const from = Object.fromEntries(Object.entries(now).map(([name, v]) => [name, [...v]]));
    const slides = to.o.some((v, i) => v !== from.o[i]) || to.s.some((v, i) => v !== from.s[i]);
    // The chosen topic's strip is drawn before the tween starts, not inside one of its frames.
    if (chosen >= 0) focusStrip(chosen);
    run(slides ? MS.box : MS.cover, (k) => {
      const e = Math.min(1, Math.max(0, k));
      for (const name of Object.keys(now)) now[name] = from[name].map((v, i) => lerp(v, to[name][i], e));
      pose();
    }, opts);
  };
  update(ctx.state, { tween: null });
  g.userData.update = update;

  return g;
}
