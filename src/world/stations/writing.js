// Station writing: Writing, "the broadside", in the NW bay.
//
// The page beside this station lists every post as tiles and rows: title, tags, date, read time.
// The room shows what the list cannot: the inside of one post. A single broadside, a tall printed
// sheet, hangs from a brass rod on the back wall under a picture lamp, set like the front page of a
// paper: the post's tags and date, its title with the catalog's pivot word, its opening paragraphs
// with a drop cap, and its own section headings as an "In this post" index. At rest it is the
// newest post (or the newest in the topic chosen on the page); pointing at a post on the page
// sets that post once the pointer settles, printed down the sheet from its top. Every word comes from the post's markdown
// (src/content/blog/*.md, through src/lib/blog.js, one chunk a post) and the catalog.
//
// Contract: id, build(ctx) returning a promise of a THREE.Group in local coordinates (its
// userData.update(state) takes { hover, topic }), cams (walk, close, doc), notes, hero (this
// station's own lights). The bay mouth is z = 0, the back wall z = -3.5, the bay 5 wide and 4.2
// high; the visitor stands at +z.

import { topics } from '../../lib/topics.js';
import { loadPostBody } from '../../lib/blog.js';

export const id = 'writing';

// ---- layout ----

const BACK = -3.5;
// The sheet, metres: 2.3 wide and 2.9 tall (the room side beside the page is taller than wide),
// hung 0.22 m off the wall, its foot bowing out BOW toward the visitor as paper hangs.
const SHEET = { w: 2.3, h: 2.9, y: 0.56, z: BACK + 0.22, bow: 0.06 };
const ROD = { y: SHEET.y + SHEET.h + 0.05, r: 0.022, over: 0.2 };
const LAMP = { y: ROD.y + 0.24, w: 1.5 };
// Type on the sheet, metres. At 1728 x 1117 the document camera's fit puts the sheet's 2.3 m at
// about 540 px, 235 px a metre: the body at 0.072 m is 17 px and nothing is under 0.064 m (15 px).
const TYPE = { meta: 0.064, title: 0.25, hook: 0.1, body: 0.072, lead: 1.4, head: 0.078, foot: 0.064 };
// The sheet's canvas pixels a metre: the close camera stands about 2.9 m from it.
const RES = 600;

export const cams = {
  walk: { pos: [0, 1.7, 2.2], look: [0, 2.0, -3], fov: 58 },
  close: { pos: [0, 2.0, -0.5], look: [0, 2.0, -3.3], fov: 56 },
  // Document mode: from just right of the bay's axis, outside the mouth, so the sheet reads nearly
  // square on, as a page does, with the lamp and the rod's depth still showing.
  doc: { pos: [0.8, 1.95, 1.3], look: [0, 1.9, -3.3], fov: 54, side: 'right' },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()): the
// sheet from its bowed foot to the lamp over the rod it hangs from. A box in this station's frame.
export const subject = { min: [-1.2, SHEET.y - 0.02, BACK + 0.12], max: [1.2, LAMP.y + 0.08, SHEET.z + SHEET.bow + 0.02] };

export const notes = {
  see: 'One tall printed sheet hanging from a brass rod on the back wall of the north-west bay, under a brass picture lamp: a post set as a front page, with its tags and date, its title, its opening paragraphs under a drop cap and its own section headings as an index.',
  input: 'At rest the sheet is the newest post, or the newest in the topic chosen on the page. Pointing at a post on the page (a tile or an archive row) sets that post on the sheet once the pointer settles, printed down the sheet from the top; leaving the list returns it to rest. Nothing moves by itself. In walk mode a click opens the Writing panel.',
  modelled: 'Code-built: the bowed sheet, the rod with its finials and wall brackets, four clips, the lamp\'s hood on its arm. The sheet\'s face is a canvas texture, drawn again for each post.',
  content: 'catalog.js (title split at its colon, pivot, tags, date, read time, stamp) and the post\'s own markdown: its opening paragraphs, skipping pictures, captions, code, quotes and lists, and its level-two headings.',
  fallback: 'The Writing section unchanged; the still frame shows the sheet with the newest post.',
};

// Hero light: the picture lamp's warm wash down the sheet and a violet key from the mouth.
export const hero = [
  { kind: 'spot', role: 'reading', pos: [0, LAMP.y - 0.08, SHEET.z + 0.55], target: [0, SHEET.y + 0.9, BACK], intensity: 34, angle: 0.8, penumbra: 0.75, distance: 6 },
  { kind: 'spot', role: 'violet', pos: [0.6, 3.9, 0.8], target: [0, 1.9, BACK], intensity: 30, angle: 0.55, penumbra: 0.9, distance: 11 },
];

// ---- reading a post ----

// Title and hook: the words before and after the title's first colon (Magic: The Gathering is a
// name, not a break). No colon, no hook.
function split(title) {
  const guarded = title.replace('Magic: The Gathering', 'Magic\u0000 The Gathering');
  const i = guarded.indexOf(': ');
  const back = (s) => s.replace('\u0000', ':');
  return i > 0 ? { short: back(guarded.slice(0, i)), hook: back(guarded.slice(i + 2)) } : { short: title, hook: null };
}

// Markdown inline marks off: pictures go, links keep their words, emphasis and code keep theirs.
function plain(s) {
  return s
    .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/<[^>]+>/g, '')
    .replace(/\*\*([^*]+)\*\*/g, '$1')
    .replace(/(^|[^\w*])\*([^*\n]+)\*(?!\w)/g, '$1$2')
    .replace(/(^|[^\w])_([^_\n]+)_(?!\w)/g, '$1$2')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/\\([_*[\]()#])/g, '$1')
    .replace(/\s+/g, ' ')
    .trim();
}

// The post's prose paragraphs, in order, and its level-two headings. Headings of other levels,
// pictures, captions (a paragraph that is one italic line), code, quotes, lists, tables and rules
// are not prose and are skipped.
export function readPost(body) {
  const paras = [];
  const heads = [];
  let cur = [];
  let code = false;
  const flush = () => {
    if (cur.length) {
      const raw = cur.join(' ');
      const caption = /^\*[^*].*\*$/.test(raw) || /^_[^_].*_$/.test(raw);
      const text = plain(raw);
      if (!caption && text.length > 40) paras.push(text);
    }
    cur = [];
  };
  for (const line of String(body ?? '').split('\n')) {
    const t = line.trim();
    if (/^(```|~~~)/.test(t)) { flush(); code = !code; continue; }
    if (code) continue;
    if (!t) { flush(); continue; }
    if (/^##\s/.test(t)) { flush(); heads.push(plain(t.replace(/^##\s+/, '')).replace(/:$/, '')); continue; }
    if (/^(#|!\[|>|\||[-*+]\s|\d+[.)]\s|<|\*\*\*|---|___)/.test(t)) { flush(); continue; }
    cur.push(t);
  }
  flush();
  return { paras, heads: heads.filter(Boolean) };
}

// ---- canvas helpers ----

function label(rig, g, string, x, y, px, color, o = {}) {
  return rig.text(g, string.toUpperCase(), x, y, { font: rig.font('mono', px, { weight: o.weight ?? 500 }), color, track: (px * (o.track ?? 0.08)).toFixed(1) + 'px', align: o.align });
}

// The site's .card-stamp, as the covers printed it: mono 700 caps in a rounded double ring,
// turned -8 degrees, in the stamp's red. f is the font px; centred on (cx, cy).
function stamp(rig, g, string, cx, cy, f, red) {
  const k = f / 9;
  g.font = rig.font('mono', f, { weight: 700 });
  g.letterSpacing = (f * 0.14).toFixed(2) + 'px';
  const tw = g.measureText(string.toUpperCase()).width;
  const w = tw + 2 * 8 * k + 2 * 2 * k;
  const h = f + 2 * 3 * k + 2 * 2 * k;
  g.save();
  g.globalAlpha = 0.92;
  g.translate(cx, cy);
  g.rotate((-8 * Math.PI) / 180);
  const rr = (x, y, ww, hh, r) => { g.beginPath(); g.roundRect(x, y, ww, hh, r); };
  g.strokeStyle = red;
  g.lineWidth = 2 * k;
  rr(-w / 2 + k, -h / 2 + k, w - 2 * k, h - 2 * k, 5 * k);
  g.stroke();
  g.globalAlpha = 0.46;
  g.lineWidth = k;
  rr(-w / 2 + 2.5 * k, -h / 2 + 2.5 * k, w - 5 * k, h - 5 * k, 3.5 * k);
  g.stroke();
  g.globalAlpha = 0.92;
  g.fillStyle = red;
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillText(string.toUpperCase(), 0, f * 0.06);
  g.restore();
  g.letterSpacing = '0px';
  g.textAlign = 'left';
  g.textBaseline = 'alphabetic';
  return w;
}

// Words laid out in lines of maxW, each in its own font; rows of { word, x, font, pivot }.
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

// Lines of a paragraph at the given font, the last one cut to fit with an ellipsis when maxLines
// stops it short.
function lines(g, text, maxW, maxLines) {
  const all = [];
  let line = '';
  for (const word of text.split(' ')) {
    const trial = line ? line + ' ' + word : word;
    if (line && g.measureText(trial).width > maxW) { all.push(line); line = word; } else line = trial;
  }
  if (line) all.push(line);
  if (all.length <= maxLines) return all;
  const out = all.slice(0, maxLines);
  let last = out[maxLines - 1];
  while (last.includes(' ') && g.measureText(last + ' …').width > maxW) last = last.slice(0, last.lastIndexOf(' '));
  out[maxLines - 1] = last.replace(/[,;:.]$/, '') + ' …';
  return out;
}

// The ink for each register: at night the sheet is the site's dark card stock with light ink and
// the violet printed paler, so it reads as ink rather than lamp; by day cream paper, dark ink.
function inks(rig, p, day) {
  const ui = p.ui;
  if (day) return { ground: ui.bgCard, ink: ui.ink, dim: ui.inkDim, mute: ui.inkMute, rule: ui.lineBright, accent: p.role.violet, stamp: p.role.stamp };
  return { ground: ui.bgCard, ink: ui.ink, dim: rig.mix(ui.inkDim, ui.ink, 0.25), mute: ui.inkMute, rule: ui.lineBright, accent: rig.mix(p.role.violet, ui.ink, 0.3), stamp: rig.mix(p.role.stamp, ui.bg, 0.45) };
}

// ---- the sheet's face ----

function sheetFace(ctx, post, read) {
  const { rig, palette: p } = ctx;
  const day = ctx.mode === 'day';
  const k = inks(rig, p, day);
  return (g, w, h) => {
    const u = w / SHEET.w;                                  // pixels a metre
    const m = 0.15 * u;
    const inner = w - 2 * m;
    g.fillStyle = k.ground;
    g.fillRect(0, 0, w, h);
    // The paper's edge: a hairline just inside it.
    g.strokeStyle = k.rule;
    g.lineWidth = 0.004 * u;
    g.strokeRect(0.03 * u, 0.03 * u, w - 0.06 * u, h - 0.06 * u);

    // Masthead: date and read time left, tags right, over a double rule.
    let y = m + 0.03 * u;
    const metaPx = Math.round(TYPE.meta * u);
    const left = post.date + '  ·  ' + post.read + ' read';
    const lw = label(rig, g, left, m, y, metaPx, k.mute);
    // The tags at the masthead's size: as many as fit, from the first.
    const tags = post.cats.split('·').map((t) => t.trim());
    const room = inner - lw - 0.1 * u;
    const wide = (s) => { g.font = rig.font('mono', metaPx, { weight: 500 }); g.letterSpacing = (metaPx * 0.08).toFixed(1) + 'px'; const v = g.measureText(s.toUpperCase()).width; g.letterSpacing = '0px'; return v; };
    let n = tags.length;
    while (n > 1 && wide(tags.slice(0, n).join(' · ')) > room) n -= 1;
    label(rig, g, tags.slice(0, n).join(' · '), w - m, y, metaPx, k.accent, { align: 'right' });
    y += 0.05 * u;
    g.fillStyle = k.ink;
    g.fillRect(m, y, inner, 0.006 * u);
    g.fillRect(m, y + 0.016 * u, inner, 0.002 * u);
    y += 0.03 * u;

    // The title, short part large with the pivot italic; the hook under it in serif italic.
    const { short, hook } = split(post.title);
    const clean = (s) => s.replace(/[^\p{L}\p{N}'-]/gu, '');
    let used = false;
    const tWords = short.split(' ').map((word) => {
      const pivot = !used && post.pivot && clean(word) === clean(post.pivot);
      if (pivot) used = true;
      return { word, pivot };
    });
    let tpx = Math.round(TYPE.title * u);
    let rows;
    for (; tpx > Math.round(0.14 * u); tpx -= 2) {
      rows = richRows(g, tWords, inner, (x) => rig.font('serif', tpx, { italic: x.pivot }));
      if (rows.length <= 2) break;
    }
    for (const row of rows) {
      y += tpx * 0.98;
      for (const r of row) rig.text(g, r.word, m + r.x, y, { font: r.font, color: r.pivot ? k.accent : k.ink });
    }
    if (hook) {
      const hpx = Math.round(TYPE.hook * u);
      g.font = rig.font('serif', hpx, { italic: true });
      const hl = lines(g, hook, inner, 2);
      y += hpx * 0.35;
      for (const line of hl) { y += hpx * 1.12; rig.text(g, line, m, y, { font: rig.font('serif', hpx, { italic: true }), color: k.dim }); }
    }
    if (post.stamp) stamp(rig, g, post.stamp, w - m - 0.32 * u, m + 0.24 * u, Math.round(0.055 * u), k.stamp);
    y += 0.07 * u;
    g.fillStyle = k.rule;
    g.fillRect(m, y, inner, 0.003 * u);
    y += 0.05 * u;

    // The index at the foot, when the post has two headings or more: up to six, two columns.
    const heads = read.heads.slice(0, 6);
    const headPx = Math.round(TYPE.head * u);
    const footPx = Math.round(TYPE.foot * u);
    const footY = h - m + 0.02 * u;
    const perCol = Math.ceil(heads.length / 2);
    const indexH = heads.length >= 2 ? 0.1 * u + perCol * headPx * 1.5 + 0.06 * u : 0;
    const bodyEnd = footY - footPx * 1.8 - indexH - 0.06 * u;

    // The opening, a drop cap three lines deep in the accent, the rest in Inter Tight.
    const bpx = Math.round(TYPE.body * u);
    const lead = bpx * TYPE.lead;
    let ly = y + bpx;
    const capLines = 3;
    const capPx = Math.round((lead * (capLines - 1) + bpx * 0.72) / 0.7);   // its cap height (0.7 em) from the first line's to the third's baseline
    let first = true;
    for (const para of read.paras) {
      if (ly > bodyEnd) break;
      const room = Math.max(1, Math.floor((bodyEnd - ly) / lead) + 1);
      let text = para;
      let capW = 0;
      if (first) {
        const ch = text[0];
        g.font = rig.font('serif', capPx);
        capW = g.measureText(ch).width + 0.03 * u;
        rig.text(g, ch, m, ly + lead * (capLines - 1), { font: rig.font('serif', capPx), color: k.accent });
        text = text.slice(1);
      }
      g.font = rig.font('sans', bpx);
      // The lines beside the drop cap are narrower; lay them out first, then the rest full width.
      let out = [];
      if (first) {
        const narrow = lines(g, text, inner - capW, 999);
        const beside = narrow.slice(0, Math.min(capLines, room));
        const rest = narrow.slice(beside.length).join(' ');
        out = beside.map((l) => ({ l, x: m + capW }));
        if (rest && room > beside.length) out.push(...lines(g, rest, inner, room - beside.length).map((l) => ({ l, x: m })));
        else if (rest) out[out.length - 1].l = lines(g, beside[beside.length - 1] + ' ' + rest, inner - capW, 1)[0];
      } else {
        out = lines(g, text, inner, room).map((l) => ({ l, x: m }));
      }
      for (const { l, x } of out) {
        rig.text(g, l, x, ly, { font: rig.font('sans', bpx), color: first ? k.ink : k.dim });
        ly += lead;
      }
      ly += bpx * 0.55;
      first = false;
    }

    // The index: "In this post", the headings numbered in two columns.
    if (heads.length >= 2) {
      let iy = footY - footPx * 1.8 - indexH + 0.05 * u;
      g.fillStyle = k.rule;
      g.fillRect(m, iy, inner, 0.003 * u);
      iy += 0.075 * u;
      label(rig, g, 'In this post', m, iy, footPx, k.accent, { weight: 600 });
      const colW = (inner - 0.08 * u) / 2;
      heads.forEach((head, i) => {
        const col = Math.floor(i / perCol);
        const row = i % perCol;
        const x = m + col * (colW + 0.08 * u);
        const hy = iy + headPx * 1.5 * (row + 1);
        const num = String(i + 1).padStart(2, '0');
        const nw = label(rig, g, num, x, hy, footPx, k.mute);
        g.font = rig.font('serif', headPx);
        const fit = lines(g, head, colW - nw - 0.04 * u, 1)[0];
        rig.text(g, fit, x + nw + 0.04 * u, hy, { font: rig.font('serif', headPx), color: k.ink });
      });
    }

    // The foot: the post's address, and where it sits in the catalog.
    g.fillStyle = k.ink;
    g.fillRect(m, footY - footPx * 1.25, inner, 0.002 * u);
    label(rig, g, '/writing/' + post.slug, m, footY, footPx, k.mute, { track: 0.02 });
  };
}

// The sheet's mesh: a plane bowed forward toward its foot, as a sheet hung from its top edge.
function bowed(THREE) {
  const geo = new THREE.PlaneGeometry(SHEET.w, SHEET.h, 16, 24);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i += 1) {
    const x = pos.getX(i);
    const v = 0.5 - pos.getY(i) / SHEET.h;                   // 0 at the top edge, 1 at the foot
    const across = Math.cos((x / SHEET.w) * Math.PI) * 0.012; // a faint belly across its width
    pos.setZ(i, SHEET.bow * v * v + across * v);
  }
  geo.computeVertexNormals();
  return geo;
}

// One tween at a time: through the engine's helper (ctx.tween(ms, step), step(k) with k eased to
// 1, returning a cancel); without one the state lands at once.
function runner(ctx) {
  let cancel = null;
  return (ms, step) => {
    if (cancel) cancel();
    cancel = null;
    if (typeof ctx.tween !== 'function') { step(1); return; }
    const c = ctx.tween(ms, step);
    cancel = typeof c === 'function' ? c : null;
  };
}

const WIPE_MS = 380;                // the new post printed down the sheet, top to bottom (mask-reveal)
const FEATHER = 0.07;               // the wipe's soft edge, a share of the sheet's height

// The sheet's light and its change of post, in its material: the picture lamp's falloff, full
// under the hood and down to LAMP_FOOT at the sheet's foot, a little less toward its sides; and on
// the front face a wipe, the uniform wipe = (w, newOnFront): the line w of the way down, with the
// new post above it, so a change prints down the sheet instead of showing both posts at once.
const LAMP_FOOT = 0.5;
function sheetLight(material, front) {
  const u = { sheetWipe: { value: [1, 1] } };
  material.customProgramCacheKey = () => 'sheet' + (front ? '-front' : '');
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform vec2 sheetWipe;')
      .replace('#include <map_fragment>', `#include <map_fragment>
float lampK=mix(${LAMP_FOOT},1.,pow(vMapUv.y,.7))*(1.-.88*(vMapUv.x-.5)*(vMapUv.x-.5));diffuseColor.rgb*=mix(.82,1.,lampK);${front ? `
float shW=sheetWipe.x*${1 + FEATHER},shS=smoothstep(shW-${FEATHER},shW,1.-vMapUv.y);diffuseColor.a*=sheetWipe.y>.5?1.-shS:shS;` : ''}`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance*=lampK;');
  };
  return u.sheetWipe;
}
const SETTLE = { hover: 140, rest: 420 };  // how long the pointer must stay before the sheet follows

// ---- build ----

export async function build(ctx) {
  const { THREE, rig, palette: p, mode, content } = ctx;
  const g = new THREE.Group();
  const day = mode === 'day';
  const { posts } = content.writing;
  const TOPICS = topics(posts);
  const bySlug = new Map(posts.map((post) => [post.slug, post]));

  // Brass: by night less of a mirror, so the violet room it reflects does not turn it pink.
  const brass = new THREE.MeshStandardMaterial({ color: rig.color(day ? 'oklch(0.66 0.09 78)' : 'oklch(0.70 0.08 78)'), metalness: day ? 0.85 : 0.55, roughness: day ? 0.34 : 0.42, envMapIntensity: day ? 1.0 : 0.8 });
  const clipMat = new THREE.MeshStandardMaterial({ color: rig.color(day ? p.ui.inkDim : p.stone.seam), metalness: 0.4, roughness: 0.5 });
  const hair = rig.lit(p.role.violet, day ? 0.9 : 0.5);

  // The sheet: two faces on the same bowed plane, the front one fading over the back one when the
  // post changes. Each is a canvas the size the close camera needs.
  const geo = bowed(THREE);
  const cw = Math.round(SHEET.w * RES);
  const ch = Math.round(SHEET.h * RES);
  const glowK = day ? 0.1 : 0.62;
  const face = (draw, front) => {
    const map = rig.canvasTex(cw, ch, draw);
    const material = new THREE.MeshStandardMaterial({ map, roughness: 0.92, metalness: 0, emissive: new THREE.Color(1, 1, 1), emissiveMap: map, emissiveIntensity: glowK, transparent: front, opacity: 1, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: front ? -2 : -1 });
    const wipe = sheetLight(material, front);
    let gone = false;
    map.addEventListener('dispose', () => { gone = true; });
    const mesh = new THREE.Mesh(geo, material);
    mesh.position.set(0, SHEET.y + SHEET.h / 2, SHEET.z + (front ? 0.002 : 0));
    g.add(mesh);
    return { mesh, map, wipe, live: () => !gone };
  };

  // What the sheet shows at rest: the newest post, or the newest in the chosen topic.
  const restOf = (topic) => (topic ? TOPICS.find((t) => t.id === topic)?.posts[0] : null) ?? posts[0];
  const first = restOf(ctx.state?.writing?.topic ?? ctx.state?.topic ?? null);
  const firstRead = readPost(await loadPostBody(first).catch(() => ''));
  const back = face(sheetFace(ctx, first, firstRead), false);
  const front = face(sheetFace(ctx, first, firstRead), true);
  front.mesh.visible = false;
  front.wipe.value = [1, 0];

  // A soft shadow on the wall behind it, from the lamp above.
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(SHEET.w + 0.5, SHEET.h + 0.4), new THREE.MeshBasicMaterial({
    map: rig.canvasTex(128, 160, (c, w, h) => rig.blurred(c, 10, (s) => { s.fillStyle = 'rgba(0,0,0,1)'; s.fillRect(22, 22, w - 44, h - 40); })),
    transparent: true, opacity: day ? 0.22 : 0.5, depthWrite: false, color: rig.color('#000000'),
  }));
  shadow.position.set(0.02, SHEET.y + SHEET.h / 2 - 0.1, BACK + 0.004);
  g.add(shadow);

  // The rod, its finials and two wall brackets; four clips over the sheet's top edge.
  const rodLen = SHEET.w + 2 * ROD.over;
  const rod = new THREE.Mesh(new THREE.CylinderGeometry(ROD.r, ROD.r, rodLen, 20), brass);
  rod.rotation.z = Math.PI / 2;
  rod.position.set(0, ROD.y, SHEET.z);
  g.add(rod);
  for (const s of [-1, 1]) {
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.045, 20, 14), brass);
    knob.position.set(s * (rodLen / 2 + 0.03), ROD.y, SHEET.z);
    g.add(knob);
    rig.bar(g, [s * (SHEET.w / 2 + 0.1), ROD.y, SHEET.z], [s * (SHEET.w / 2 + 0.1), ROD.y, BACK], 0.018, brass);
    rig.box(g, 0.09, 0.14, 0.02, brass, s * (SHEET.w / 2 + 0.1), ROD.y - 0.07, BACK + 0.01);
  }
  for (const x of [-0.95, -0.32, 0.32, 0.95]) {
    rig.box(g, 0.07, 0.09, 0.03, clipMat, x, ROD.y - 0.075, SHEET.z + 0.012);
  }

  // The picture lamp: a brass hood on an arm from the wall, its lit underside warm.
  const hood = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, LAMP.w, 24, 1, true, Math.PI, Math.PI), brass);
  hood.material = brass;
  hood.rotation.z = Math.PI / 2;
  hood.position.set(0, LAMP.y, SHEET.z + 0.3);
  g.add(hood);
  const strip = rig.lit(p.role.reading, day ? 0.6 : 1.1);
  rig.bar(g, [-LAMP.w / 2 + 0.04, LAMP.y - 0.03, SHEET.z + 0.3], [LAMP.w / 2 - 0.04, LAMP.y - 0.03, SHEET.z + 0.3], 0.016, strip);
  for (const s of [-1, 1]) rig.bar(g, [s * 0.45, LAMP.y + 0.02, SHEET.z + 0.3], [s * 0.45, LAMP.y + 0.12, BACK], 0.014, brass);
  rig.box(g, 1.0, 0.06, 0.03, brass, 0, LAMP.y + 0.09, BACK + 0.015);

  // A violet hairline along the wall's foot, and the lamp's warm bloom on the wall over the sheet.
  rig.bar(g, [-2.4, 0.004, BACK + 0.02], [2.4, 0.004, BACK + 0.02], 0.006, hair);
  rig.glow(g, p.role.reading, 3.2, 0, LAMP.y - 0.4, BACK + 0.05, day ? 0.04 : 0.1);
  rig.glow(g, p.role.violet, 4.6, 0, 1.2, BACK + 0.05, day ? 0.03 : 0.1);

  // ---- input ----
  // The sheet shows one post at a time; which one follows { hover, topic } after a short settle,
  // and changes by a crossfade: the new face is drawn on the hidden one, then the front fades to it.
  const run = runner(ctx);
  let shown = first.slug;
  let showsFront = false;              // which face carries the post on screen
  let want = shown;
  let timer = 0;
  const draw = async (slug) => {
    const post = bySlug.get(slug);
    if (!post) return;
    const read = readPost(await loadPostBody(post).catch(() => ''));
    if (slug !== want || slug === shown || !front.live() || !back.live()) return;
    shown = slug;
    const into = showsFront ? back : front;
    rig.redraw(into.map, sheetFace(ctx, post, read));
    // The new post prints down the sheet over the old: onto the front face above the line, or the
    // front face wiped off from the top to show the back. A wipe cut short by the next lands first.
    const onFront = showsFront ? 0 : 1;
    showsFront = !showsFront;
    front.mesh.visible = true;
    run(WIPE_MS, (t) => {
      const w = Math.min(1, Math.max(0, t));
      front.wipe.value = [w, onFront];
      front.mesh.visible = onFront === 1 || w < 1;
    });
  };
  const update = (state) => {
    const st = state?.writing ?? state ?? {};
    const next = (st.hover && bySlug.has(st.hover) ? st.hover : null) ?? restOf(st.topic ?? null).slug;
    if (next === want) return;
    want = next;
    clearTimeout(timer);
    if (want === shown) return;
    timer = setTimeout(() => { draw(want); }, st.hover ? SETTLE.hover : SETTLE.rest);
  };
  g.userData.update = update;
  g.userData.stopUpdates = () => {
    clearTimeout(timer);
    want = null; // Invalidate a pending Markdown import.
  };
  return g;
}
