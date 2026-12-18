// Station resume: Resume, Experience view. The document camera looks at the career graph over the
// door: the page beside it is the log as a list (newest first, bullets); the graph is the same
// seven commits to scale in time, which a list cannot show. Each commit is a sleeve on a steel
// line, as long as the job lasted; HEAD's line runs along the middle from 2017 to now, and the
// commits that overlapped it run on lines beside it that fork off and merge back (MTGBAN below,
// eight years beside every day job; the Mozilla contract above, inside Ad.Net's last months). A
// node marks each commit's start; a tablet over it carries its hash, role, company and dates on a
// leader; the figures the page sets in the accent hang as tags; the education entries are marks
// on the year rule. The commit the page points at lights its sleeve, node, tablet and tags.
//
// Walk mode keeps the helix as the log on its own scale: each of its seven
// landings carries a parapet plaque inscribed with one commit (hash, role, company, dates), the
// oldest at SW, HEAD c0ffee1 at SE with its node lit and pulsing violet. The shell already runs
// the slab, the rail and its thin trace (palette role trace); this station adds the plaques, the commit
// nodes on the trace, a faint halo that lets the trace read from the floor, and the stele before
// the stair inscribed with the section's headline and "git log --oneline --graph career".
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates (the world's, for this
// station), cams, notes. ctx = { THREE, rig, palette, mode, content, landings, anchor, asset,
// texture, shell, tween }. The group's userData.update(state) takes the bridge's resume state
// ({ view, commit }): the commit the page points at or focuses lights its plaque and its node.
import { galleryY, galleryInner, ROOM } from '../shell.js';
import { graphLanes } from '../content.js';

export const id = 'resume';

export const cams = {
  // From the floor beside the west bay, looking up north-east: landings 3 to 6 sweep round the
  // wall, the trace climbing node to node; the card stays out of frame, the oculus overhead.
  walk: { pos: [-8.5, 1.7, -3.0], look: [-2.46, 7.86, -8.07], fov: 72 },
  // From the floor under the SW landing: the first commit, the stair arriving at it.
  close: { pos: [-3.6, 1.7, 2.6], look: [-7.8, 5.5, 6.6], fov: 44 },
  // Standing on HEAD at the top of the helix, looking back down over the room.
  head: { pos: [7.40, 10.3, 9.82], look: [0, 4.5, -6.0], fov: 60 },
  // Document mode: from over the card's south edge, a little east, looking across the room at
  // the career graph over the door, a touch up and a touch from its left so the lines, sleeves and
  // tablets show their depth. fit() aims and sets the lens to the subject.
  doc: { pos: [1.0, 6.7, 3.0], look: [0, 7.7, 12.0], fov: 50, side: 'left' },
};

// The career graph's panel: a curved slab on the wall over the door, its face GRAPH.r from the
// room's axis, centred on bearing 180, GRAPH.w metres along the arc, from y0 to y1 (clear of the
// door's stepped head below, under the architrave above).
export const GRAPH = { r: 12.0, back: 12.9, w: 4.6, y0: 4.95, y1: 10.45, mid: 180 };
const GHALF = (GRAPH.w / 2 / GRAPH.r) * (180 / Math.PI);

// What the document camera fits (SPEC Phase 8, engine.js fit()): the career graph's panel, as three
// boxes along its arc (world frame), so the fit sees the curve and not a box round its chord.
export const subject = [0, 1, 2].map((i) => {
  const rad = (b) => (b * Math.PI) / 180;
  const b0 = GRAPH.mid - GHALF + (2 * GHALF * i) / 3;
  const b1 = b0 + (2 * GHALF) / 3;
  const pts = [b0, b1].flatMap((b) => [GRAPH.r - 0.16, GRAPH.back].map((r) => [Math.sin(rad(b)) * r, -Math.cos(rad(b)) * r]));
  const xs = pts.map((q) => q[0]);
  const zs = pts.map((q) => q[1]);
  return { min: [Math.min(...xs), GRAPH.y0, Math.min(...zs)], max: [Math.max(...xs), GRAPH.y1, Math.max(...zs)] };
});

// Hero light: the gallery's lights as they were (lights.js HERO.resume: one over HEAD, one on each
// landing, one before the stele), and two on the graph: a violet wash from high over the room and a
// cool graze from its left, so the sleeves and tablets throw their depth onto the panel.
export const hero = [
  { kind: 'point', role: 'violet', at: 'head', pos: [0, 2.2, 0.4], intensity: 14, distance: 6 },
  { kind: 'spot', role: 'violet', at: 'landings', pos: [0, 2.6, 0.5], target: [0, 1.0, -0.6], intensity: 16, angle: 0.55, penumbra: 0.9, distance: 5 },
  { kind: 'point', role: 'violet', pos: [-3.68, 1.2, 8.39], intensity: 5, distance: 5 },
  { kind: 'spot', role: 'violet', pos: [0, 9.9, 6.2], target: [0, 7.0, 12.8], intensity: 90, angle: 0.62, penumbra: 0.95, distance: 15 },
  { kind: 'spot', role: 'cryo', pos: [5.2, 9.6, 9.6], target: [-1.6, 6.9, 12.6], intensity: 26, angle: 0.5, penumbra: 0.95, distance: 12 },
];

export const notes = {
  see: 'Over the door, the career graph: a block rising from the door\'s head through the cornice, time running up its face to scale from 2017 to now. Each commit is a lit sleeve on a steel line as long as the job lasted: HEAD\'s line from its first commit to the arrow at now, MTGBAN on a line of its own from 2017 to its end cap in 2025, never joining it, the Mozilla contract on a short line forking off it in 2024 to an end cap. A tablet by each start with the company and its years, a numeral in each year\'s band by the rule, the accent figures on plates beside their years. While the camera is on the graph, the frieze segments either side of the door step out (docHide). In walk mode the helical gallery reads as the git log: seven parapet plaques climb the wall from SW to SE, one commit each, oldest (a1f3e4c, MTGBAN) first; HEAD c0ffee1 at the top carries a violet node lit mid-pulse, and the chartreuse trace runs the rail between the nodes.',
  input: 'The commit the page points at or focuses lights its sleeve, node, tablet and tags on the graph (HEAD when none), and its plaque on the gallery. Climb the stair or glide landing to landing with the nav; F or a click at a plaque opens that commit card from the Resume section. HEAD pulses only while the visitor is on the gallery or the Resume section is in view.',
  modelled: 'One plaque mount in Blender (world-models/resume-plaque.py), placed on all seven landings: the curved stone body, a two-step frame round the room face, a coping under the rail and a stepped foot with the violet hairline. The inscriptions are canvas textures; the code-built slab stands in when the model does not load. Nodes, pulse rings and the stele stay code-built; the gallery, rail and trace stay the shell.',
  content: 'The graph: src/content/site.js EXPERIENCE (hash, role, company, dates read as years; the bullets\' k figures with the words round them) and EDUCATION (company, year). The gallery: EXPERIENCE hash, role, company and dates for all seven commits, with "· (HEAD)" on the current one as the site prints it; the Resume h2 "Seven years of shipping." and the label "git log --oneline --graph career" on the stele.',
  fallback: 'The Resume section unchanged; the still frame shows the helix with its plaques from the floor.',
};

const RAD = Math.PI / 180;
const at = (b, r, y) => [Math.sin(b * RAD) * r, y, -Math.cos(b * RAD) * r];

// A curved face on the circle r between bearings b0 and b1, heights y0 to y1, facing the room's
// centre ('in') or the wall ('out'); u runs left to right as seen from the side it faces.
function arcFace(THREE, r, b0, b1, y0, y1, facing, seg = 32) {
  const pos = [];
  const nor = [];
  const uv = [];
  const idx = [];
  const sign = facing === 'in' ? -1 : 1;
  for (let i = 0; i <= seg; i += 1) {
    const t = i / seg;
    const b = b0 + (b1 - b0) * t;
    for (const [y, v] of [[y0, 0], [y1, 1]]) {
      pos.push(...at(b, r, y));
      nor.push(sign * Math.sin(b * RAD), 0, -sign * Math.cos(b * RAD));
      uv.push(facing === 'in' ? t : 1 - t, v);
    }
  }
  for (let i = 0; i < seg; i += 1) {
    const bl = i * 2;
    const tl = bl + 1;
    const br = bl + 2;
    const tr = bl + 3;
    if (facing === 'in') idx.push(bl, br, tr, bl, tr, tl);
    else idx.push(bl, tr, br, bl, tl, tr);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  return geo;
}

// A flat ring strip between radii r0 and r1 at height y, bearings b0..b1 (the parapet's caps).
function arcCap(THREE, r0, r1, b0, b1, y, seg = 32) {
  const pos = [];
  const idx = [];
  for (let i = 0; i <= seg; i += 1) {
    const b = b0 + ((b1 - b0) * i) / seg;
    pos.push(...at(b, r0, y), ...at(b, r1, y));
  }
  for (let i = 0; i < seg; i += 1) idx.push(i * 2, i * 2 + 1, i * 2 + 3, i * 2, i * 2 + 3, i * 2 + 2);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

// Inscribed stone: one canvas, stone ground and ink letters, drawn at res pixels a metre (draw(g, k)
// paints in metres times k). By night the face lights itself from that canvas (rig.inkGlow): the
// letters glow where they leave the stone, o.wash lifts the whole face a little, and violet rises
// from the foot over about o.halo metres (alpha and height matched by eye to the canvas glow this
// replaced, whose alpha gradient fell off faster in linear light). No second canvas.
function inscribed(ctx, w, h, res, draw, o = {}) {
  const { THREE, rig, palette: p, mode } = ctx;
  const ground = o.ground ?? p.stone.trim;
  const map = rig.canvasTex(Math.round(w * res), Math.round(h * res), (g, W, H) => {
    g.fillStyle = ground;
    g.fillRect(0, 0, W, H);
    draw(g, res);
  });
  const night = mode !== 'day';
  const material = new THREE.MeshStandardMaterial({
    map,
    roughness: 0.88,
    metalness: 0,
    emissive: new THREE.Color(1, 1, 1),
    emissiveIntensity: night ? (o.emissive ?? 0.9) : 0,
    polygonOffset: true,
    polygonOffsetFactor: -1,
  });
  // hi 1.0: the dim ink (#8b95c4, 0.57 from the stone in linear RGB) lights at about 0.6 of the
  // full ink, as it did at 0.8 alpha on the old glow canvas.
  if (night) rig.inkGlow(material, { ground, hi: 1.0, wash: o.wash ?? 0, halo: o.halo ? { css: p.role.violet, alpha: 0.22, height: (0.75 * o.halo) / h } : undefined });
  return material;
}

// Pixels a metre a face needs: the most any of the cameras in front of it asks for at its distance
// (rig.resFor), the face's centre and normal in the cameras' frame.
export function needRes(rig, cams, centre, normal) {
  let res = 0;
  for (const cam of Object.values(cams)) {
    const d = cam.pos.map((v, i) => v - centre[i]);
    if (d[0] * normal[0] + d[1] * normal[1] + d[2] * normal[2] <= 0) continue;
    res = Math.max(res, rig.resFor(Math.hypot(...d), { fov: cam.fov }));
  }
  return res || 64;
}


// One commit as the site's Commit card prints it: "commit <hash>" (with " · (HEAD)" in the accent
// on the current one), the role in serif, the company, the dates; every size times o.scale. A role
// too long for one line at a size readable from the floor wraps to two; any line too wide for the
// plaque shrinks to fit, so nothing runs off its edge. The block is set in the face's open band,
// w x h metres less o.inset ([top, bottom], metres of the face the mount covers or hides from where
// the face is read): centred in it, or from its top when o.alignTop. A block whose ink (as measured,
// descenders included) is taller than the band is scaled down whole until it fits, so no line is
// cut by the canvas's edge or lost behind the frame. The returned draw keeps the ink's top and
// bottom (metres down the face) as draw.ink, for probes.
function drawCommit(ctx, c, w, h, o = {}) {
  const { rig, palette: p } = ctx;
  const draw = (g, k) => {
    const [inTop, inBottom] = (o.inset ?? [0, 0]).map((v) => v * k);
    const band = h * k - inTop - inBottom;
    const fits = (l) => l.bottom - l.top <= band;
    let lay = layout(g, k, o.scale ?? 1);
    if (!fits(lay)) {
      // The largest scale that fits, by halving: a smaller role can rewrap, and a smaller company
      // line can take the dates beside it, so the height does not fall in step with the scale.
      let lo = 0.3 * (o.scale ?? 1);
      let hi = o.scale ?? 1;
      for (let i = 0; i < 12; i += 1) {
        const mid = (lo + hi) / 2;
        if (fits(layout(g, k, mid))) lo = mid;
        else hi = mid;
      }
      lay = layout(g, k, lo);
    }
    const dy = (o.alignTop ? inTop : inTop + (band - (lay.bottom - lay.top)) / 2) - lay.top;
    lay.paint(dy);
    draw.ink = { top: (lay.top + dy) / k, bottom: (lay.bottom + dy) / k };
  };
  // The block at scale, its first baseline at the hash's cap height: its ink's top and bottom (px)
  // and paint(dy), which draws it dy lower.
  function layout(g, k, scale) {
    const m = (v) => v * scale * k;
    const pad = m(0.2);
    const width = w * k - 2 * pad;
    const dim = p.ui.inkDim;
    const track = Math.round(m(0.012)) + 'px';
    const head = ['commit ', c.hash, c.current ? ' · (HEAD)' : ''];
    const ink = (string, font, tr = '0px') => {
      g.font = font;
      g.letterSpacing = tr;
      const box = g.measureText(string);
      g.letterSpacing = '0px';
      return box;
    };
    let hashPx = Math.round(m(0.25));
    const headW = ink(head.join(''), rig.font('mono', hashPx, { weight: 600 }), track).width;
    if (headW > width) hashPx = Math.floor(hashPx * width / headW);
    const coPx = rig.fitPx(g, c.company, width, Math.round(m(0.21)), 'sans', { weight: 500 });
    const timePx = rig.fitPx(g, c.time, width, Math.round(m(0.19)), 'mono', { weight: 500, track });
    let rolePx = rig.fitPx(g, c.role, width, Math.round(m(0.46)), 'serif');
    let lines = [c.role];
    if (rolePx < m(0.36)) {
      rolePx = Math.round(m(0.38));
      g.font = rig.font('serif', rolePx);
      lines = rig.wrap(g, c.role, width);
      if (lines.length === 2) {
        // Two lines as even as the words allow, so no word is left alone on the second.
        const words = c.role.split(' ');
        let best = Infinity;
        for (let i = 1; i < words.length; i += 1) {
          const pair = [words.slice(0, i).join(' '), words.slice(i).join(' ')];
          const most = Math.max(...pair.map((line) => g.measureText(line).width));
          if (most <= width && most < best) {
            best = most;
            lines = pair;
          }
        }
      }
    }
    const gap = m(0.13);
    const hashFont = rig.font('mono', hashPx, { weight: 600 });
    const coFont = rig.font('sans', coPx, { weight: 500 });
    const timeFont = rig.font('mono', timePx, { weight: 500 });
    // Company and dates share one line when both fit at their own sizes, as the site's card sets them.
    const coW = ink(c.company + '    ', coFont).width;
    const inline = coW + ink(c.time, timeFont, track).width <= width;
    const yHash = hashPx * 0.75;
    const yRole = yHash + gap + rolePx * 0.75;
    const yCo = yRole + (lines.length - 1) * rolePx * 1.02 + gap + coPx * 0.75;
    const yTime = inline ? yCo : yCo + m(0.09) + timePx * 0.75;
    const top = yHash - ink(head.join(''), hashFont, track).actualBoundingBoxAscent;
    const bottom = yTime + Math.max(ink(c.time, timeFont, track).actualBoundingBoxDescent, inline ? ink(c.company, coFont).actualBoundingBoxDescent : 0);
    const paint = (dy) => {
      let x = pad;
      x += rig.text(g, head[0], x, yHash + dy, { font: rig.font('mono', hashPx, { weight: 500 }), color: dim, track });
      x += rig.text(g, head[1], x, yHash + dy, { font: hashFont, color: p.ui.ink, track });
      if (head[2]) rig.text(g, head[2], x, yHash + dy, { font: hashFont, color: p.role.violet, track });
      lines.forEach((line, i) => rig.text(g, line, pad, yRole + dy + i * rolePx * 1.02, { font: rig.font('serif', rolePx), color: p.ui.ink }));
      rig.text(g, c.company, pad, yCo + dy, { font: coFont, color: dim });
      rig.text(g, c.time, inline ? pad + coW : pad, yTime + dy, { font: timeFont, color: dim, track });
    };
    return { top, bottom, paint };
  }
  return draw;
}


// ---- the career graph ----

const STOP = new Set(['and', 'on', 'in', 'for', 'using', 'to', 'of', 'with', 'from', 'over', 'across', 'at', 'by', 'into']);

// A bullet's figure as a tag: { v, words }. v is the bullet's k as the page sets it in the accent;
// words are the bullet's own words round it: the words after the figure up to the first joining
// word (at most four); else the clause the figure stands in (the text after a colon).
export function tagOf(b) {
  if (!b?.k) return null;
  const t = b.t;
  const bare = b.k.replace(/^[+-]/, '');
  let at = t.indexOf(b.k);
  let len = b.k.length;
  if (at < 0) { at = t.indexOf(bare); len = bare.length; }
  const clause = () => (t.includes(':') ? t.slice(t.lastIndexOf(':') + 1) : t).trim();
  if (at >= 0) {
    let v = b.k;
    const glued = t.slice(at + len).match(/^[^\s,;.:]+/);
    if (glued) { v = t.slice(at, at + len) + glued[0]; len += glued[0].length; }
    const after = t.slice(at + len).trim().split(/\s+/).filter(Boolean);
    const words = [];
    for (const w of after) {
      if (STOP.has(w.toLowerCase().replace(/[^a-z]/g, '')) || words.length === 4) break;
      words.push(w.replace(/[,;.]$/, ''));
      if (/[,;.]$/.test(w)) break;
    }
    if (words.length) return { v, words: words.join(' ') };
    if (v !== b.k) return { v, words: '' };
  }
  return { v: b.k, words: clause() };
}

const smooth = (t) => t * t * (3 - 2 * t);

// Pieces that share a material drawn as one mesh: each piece's geometry moved by its matrix and
// appended (position, normal, uv). Fewer draw calls for the graph's steel, stone and hairlines.
function merged(THREE, parts) {
  const geos = parts.map(({ geo, m }) => {
    const gg = geo.index ? geo.toNonIndexed() : geo.clone();
    if (!gg.attributes.normal) gg.computeVertexNormals();
    if (m) gg.applyMatrix4(m);
    return gg;
  });
  const n = geos.reduce((s, gg) => s + gg.attributes.position.count, 0);
  const pos = new Float32Array(n * 3);
  const nor = new Float32Array(n * 3);
  const uv = new Float32Array(n * 2);
  let at = 0;
  for (const gg of geos) {
    pos.set(gg.attributes.position.array, at * 3);
    nor.set(gg.attributes.normal.array, at * 3);
    if (gg.attributes.uv) uv.set(gg.attributes.uv.array, at * 2);
    at += gg.attributes.position.count;
    gg.dispose();
  }
  for (const { geo } of parts) geo.dispose();
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  out.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  return out;
}



function buildGraph(ctx, parent) {
  const { THREE, rig, palette: p, mode, content } = ctx;
  const night = mode !== 'day';
  const g = new THREE.Group();
  g.name = 'career-graph';
  parent.add(g);
  // Static pieces gathered by material and drawn as one mesh each (merged, at the end).
  const buckets = new Map();
  const tmp = new THREE.Group();
  const keep = (material, mesh) => {
    mesh.updateMatrix();
    if (!buckets.has(material)) buckets.set(material, []);
    buckets.get(material).push({ geo: mesh.geometry, m: mesh.matrix.clone() });
    return mesh;
  };
  const exp = content.resume.experience;
  const lanes = graphLanes(exp);
  const byHash = Object.fromEntries(exp.map((e) => [e.hash, e]));
  const head = exp.find((e) => e.current) ?? exp[0];
  const now = lanes.reduce((m, l) => Math.max(m, l.to), 0);

  // The slab, read left to right: the commits' tablets, the lines (HEAD's, the ones that ran
  // beside it), the year rule with a numeral in each year's band, the figures. Time runs up it,
  // the oldest at the foot, now at the head, to scale.
  const W = GRAPH.w;
  const V = GRAPH.y1 - GRAPH.y0;
  const T0 = Math.floor(Math.min(...lanes.map((l) => l.from))) - 0.2;
  const T1 = now + 0.3;
  const vOf = (t) => 0.24 + ((t - T0) / (T1 - T0)) * (V - 0.56);
  const bOf = (u) => GRAPH.mid - GHALF + (u / W) * 2 * GHALF;
  const P = (u, v, r) => at(bOf(u), r, GRAPH.y0 + v);
  const COL = { x0: 0.16, x1: 1.74 };                                // the tablets' column
  const LANE_U = { 2: 1.86, 1: 2.0, 0: 2.15, '-1': 2.53, '-2': 2.62 };
  const laneU = (l) => LANE_U[l] ?? LANE_U[0];
  const RULE = 2.74;                                                  // the year rule, its numerals right of it
  const FIG = { x0: 3.2, x1: W - 0.15 };                             // the figures' column
  const R = { face: GRAPH.r, rail: GRAPH.r - 0.055, sleeve0: GRAPH.r - 0.095, sleeve1: GRAPH.r - 0.02, node: GRAPH.r - 0.08, tab: GRAPH.r - 0.12, lead: GRAPH.r - 0.04 };

  // Materials, per register. By day the slab is dark slate, the tablets paper, so the graph does
  // not wash into the sunlit stone round it.
  const LOOK = night
    ? { ground: p.ui.bgElev, faceInk: p.ui.inkDim, band: 'rgba(139,149,196,0.05)', hair: 'rgba(139,149,196,0.16)', steel: '#c4c0dc', steelRough: 0.28, sleeve: '#1b1530', sleeveRest: 0.3, sleeveLit: 2.4, tab: p.ui.bgCard, tabInk: p.ui.ink, tabDim: p.ui.inkDim, tabRest: 0.55, tabLit: 1.1, edgeRest: 0.3, edgeLit: 1.3 }
    : { ground: '#2c2638', faceInk: '#dcd6e8', band: 'rgba(233,228,242,0.05)', hair: 'rgba(233,228,242,0.2)', steel: '#e4dfee', steelRough: 0.3, sleeve: rig.mix(p.role.violet, '#2c2638', 0.2), sleeveRest: 0.55, sleeveLit: 1.6, tab: p.ui.bgCard, tabInk: p.ui.ink, tabDim: p.ui.inkDim, tabRest: 0.42, tabLit: 0.6, edgeRest: 0.7, edgeLit: 1.3 };
  const steel = new THREE.MeshStandardMaterial({ color: rig.color(LOOK.steel), roughness: LOOK.steelRough, metalness: night ? 1 : 0.6, envMapIntensity: night ? 1.3 : 0.6 });
  const trim = rig.stone(night ? p.stone.seam : p.stone.trim, { rough: 0.85 });
  const res = Math.min(320, needRes(rig, cams, at(GRAPH.mid, GRAPH.r, (GRAPH.y0 + GRAPH.y1) / 2), [0, 0, -1]));

  // The slab's face: a hairline where each year starts, every other year's band a shade lighter,
  // the year's numeral in its band by the rule.
  const years = [];
  for (let y = Math.ceil(T0); y < Math.ceil(T1); y += 1) years.push(y);
  const NUM = 0.15;
  const faceDraw = (c, k) => {
    const Y = (v) => (V - v) * k;
    for (const y of years) {
      const top = Math.min(V - 0.12, vOf(y + 1));
      if (y % 2 === 0) { c.fillStyle = LOOK.band; c.fillRect(0.12 * k, Y(top), (W - 0.24) * k, (top - vOf(y)) * k); }
      c.fillStyle = LOOK.hair;
      c.fillRect(0.12 * k, Y(vOf(y)), (W - 0.24) * k, Math.max(2, 0.006 * k));
      if (y <= Math.floor(now)) rig.text(c, String(y), (RULE + 0.09) * k, Y(vOf(y + 0.5)) + NUM * 0.36 * k, { font: rig.font('mono', Math.round(NUM * k), { weight: 500 }), color: LOOK.faceInk });
    }
    // Now: a violet hairline across the lines.
    c.fillStyle = p.role.violet;
    c.fillRect((COL.x1 + 0.04) * k, Y(vOf(now)), (RULE - COL.x1) * k, Math.max(2, 0.008 * k));
  };
  const faceMat = inscribed(ctx, W, V, res, faceDraw, { ground: LOOK.ground, emissive: 0.6, wash: 0.02 });
  if (!night) faceMat.roughness = 0.7;
  g.add(new THREE.Mesh(arcFace(THREE, GRAPH.r, bOf(0), bOf(W), GRAPH.y0, GRAPH.y1, 'in', 40), faceMat));
  // Its edges: caps top and bottom, ends, so it reads as a block standing out of the wall.
  keep(trim, new THREE.Mesh(arcCap(THREE, GRAPH.r, GRAPH.back, bOf(0), bOf(W), GRAPH.y1, 40), trim));
  const foot = new THREE.Mesh(arcCap(THREE, GRAPH.r, GRAPH.back, bOf(0), bOf(W), GRAPH.y0, 40), trim);
  foot.geometry.index.array.reverse();
  foot.geometry.computeVertexNormals();
  keep(trim, foot);
  for (const u of [0, W]) {
    const end = new THREE.Mesh(new THREE.PlaneGeometry(GRAPH.back - GRAPH.r, V), trim);
    end.position.set(...at(bOf(u), (GRAPH.r + GRAPH.back) / 2, GRAPH.y0 + V / 2));
    end.rotation.y = -bOf(u) * RAD + (u === 0 ? Math.PI / 2 : -Math.PI / 2);
    keep(trim, end);
  }
  // A frame proud of the face: a stone border with the violet hairline inset.
  const BW = 0.09;
  const border = (u0, u1, v0, v1) => keep(trim, new THREE.Mesh(arcSlab(THREE, GRAPH.r - 0.05, GRAPH.r, bOf(u0), bOf(u1), GRAPH.y0 + v0, GRAPH.y0 + v1), trim));
  border(0, W, V - BW, V);
  border(0, W, 0, BW);
  border(0, BW, BW, V - BW);
  border(W - BW, W, BW, V - BW);
  const hair = rig.lit(p.role.violet, night ? 0.55 : 0.9);
  const inset = BW + 0.03;
  for (const v of [inset, V - inset]) keep(hair, new THREE.Mesh(arcSlab(THREE, GRAPH.r - 0.004, GRAPH.r, bOf(inset), bOf(W - inset), GRAPH.y0 + v - 0.004, GRAPH.y0 + v + 0.004), hair));
  for (const u of [inset, W - inset]) keep(hair, rig.bar(tmp, P(u, inset, GRAPH.r - 0.003), P(u, V - inset, GRAPH.r - 0.003), 0.008, hair));

  // The year rule: a steel bar the height of the time, a tick where each year starts.
  keep(steel, rig.bar(tmp, P(RULE, vOf(T0 + 0.05), R.lead), P(RULE, vOf(T1 - 0.05), R.lead), 0.02, steel));
  for (const y of years) keep(steel, rig.bar(tmp, P(RULE - 0.07, vOf(y), R.lead), P(RULE + 0.05, vOf(y), R.lead), 0.012, steel));

  // The lines. HEAD's starts at its first commit and runs to the arrow at now. Every other line
  // forks off it where HEAD's was already running when its first commit started, else starts on its
  // own; it never merges back: it stops at its last commit's end under a cap of its own.
  const tube = (pts, r = 0.02) => {
    const curve = new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(...q)));
    return new THREE.Mesh(new THREE.TubeGeometry(curve, Math.max(24, pts.length * 3), r, 10), steel);
  };
  const up = (t0, t1, u, n = 24) => Array.from({ length: n + 1 }, (_, i) => P(u, vOf(t0 + ((t1 - t0) * i) / n), R.rail));
  const trunk = lanes.filter((l) => l.lane === 0);
  const trunkFrom = Math.min(...trunk.map((l) => l.from));
  keep(steel, tube(up(trunkFrom, now + 0.08, laneU(0), 48), 0.024));
  const arrow = new THREE.Mesh(new THREE.CylinderGeometry(0, 0.075, 0.2, 16), steel);
  arrow.position.set(...P(laneU(0), vOf(now + 0.08) + 0.08, R.rail));
  keep(steel, arrow);
  // A line's end: a steel knob on its own line and a ring round it, nothing reaching sideways, so
  // it reads as the line stopping, never as it turning into a neighbour.
  const cap = (u, v) => {
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.042, 16, 12), steel);
    knob.position.set(...P(u, v, R.rail));
    keep(steel, knob);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.068, 0.01, 8, 32), steel);
    ring.position.set(...P(u, v, R.rail));
    ring.lookAt(0, ring.position.y, 0);
    keep(steel, ring);
  };
  for (const lane of [...new Set(lanes.map((l) => l.lane))].filter((l) => l !== 0)) {
    const on = lanes.filter((l) => l.lane === lane);
    const a = Math.min(...on.map((l) => l.from));
    const b = Math.max(...on.map((l) => l.to));
    const lu = laneU(lane);
    const pts = [];
    const fork = a > trunkFrom + 0.2;
    if (fork) {
      const f = Math.min(0.45, (b - a) / 2, a - trunkFrom);
      for (let i = 0; i <= 16; i += 1) { const k = i / 16; pts.push(P(laneU(0) + (lu - laneU(0)) * smooth(k), vOf(a - f + f * k), R.rail)); }
    }
    pts.push(...up(a, b - 0.04 / ((V - 0.56) / (T1 - T0)), lu, Math.max(4, Math.round((b - a) * 6))).slice(fork ? 1 : 0));
    keep(steel, tube(pts));
    if (b < now - 0.05) cap(lu, vOf(b) - 0.04);                       // inside its last year's band
  }

  // The commits: a sleeve on its line as long as the job (cut short where the next on the line
  // starts), a node at its start, a tablet in the column on a leader, its figures by the rule.
  const items = [];
  const probe = document.createElement('canvas').getContext('2d');
  const KP = 1000;
  const wOf = (s, role, px, o) => { probe.font = rig.font(role, Math.round(px * KP), o); return probe.measureText(s).width / KP; };
  const yearsOf = (c) => {
    const ys = String(c.time ?? '').split(/\s+to\s+/i).map((s) => (/present/i.test(s) ? 'present' : (s.match(/\d{4}/) ?? [''])[0]));
    return ys[0] === ys[1] ? ys[0] : ys.join(' to ');
  };
  for (const l of lanes) {
    const c = byHash[l.hash];
    const next = lanes.filter((x) => x.lane === l.lane && x.from > l.from).sort((x, y) => x.from - y.from)[0];
    const end = Math.min(l.to, next ? next.from : Infinity);
    const u = laneU(l.lane);
    const v0 = vOf(l.from) + 0.012;
    const v1 = Math.max(v0 + 0.05, vOf(end) - 0.012);
    const half = (0.062 / GRAPH.r) * (180 / Math.PI);
    const sleeveMat = new THREE.MeshStandardMaterial({ color: rig.color(LOOK.sleeve), roughness: 0.35, metalness: 0.25, emissive: rig.color(p.role.violet), emissiveIntensity: LOOK.sleeveRest, envMapIntensity: 1.2 });
    const sleeve = new THREE.Mesh(arcSlab(THREE, R.sleeve0, R.sleeve1, bOf(u) - half, bOf(u) + half, GRAPH.y0 + v0, GRAPH.y0 + v1, 2), sleeveMat);
    sleeve.userData.hit = { key: 'commit', value: c.hash };
    g.add(sleeve);
    const nodeMat = rig.lit(p.role.violet, 1);
    const node = new THREE.Mesh(new THREE.SphereGeometry(c.current ? 0.1 : 0.075, 24, 16), nodeMat);
    node.position.set(...P(u, vOf(l.from), R.node));
    g.add(node);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(c.current ? 0.15 : 0.11, 0.011, 8, 48), steel);
    ring.position.copy(node.position);
    ring.lookAt(0, node.position.y, 0);
    keep(steel, ring);
    const halo = night ? rig.glow(g, p.role.violet, 0.5, ...node.position.toArray(), 0.35) : null;
    // The tablet: the company in serif (on two lines where one will not hold it), its years under
    // it; HEAD's larger. Role, hash and dates are the page's.
    const big = c.current ? 1.2 : 1;
    const S = { co: 0.19 * big, yr: 0.12, pad: 0.07, lead: 1.0 };
    const room = COL.x1 - COL.x0 - 2 * S.pad - 0.03;
    probe.font = rig.font('serif', Math.round(S.co * KP));
    const coLines = wOf(c.company, 'serif', S.co) <= room ? [c.company] : rig.wrap(probe, c.company, room * KP);
    const yrs = yearsOf(c);
    const tw = Math.min(COL.x1 - COL.x0, Math.max(...coLines.map((s) => wOf(s, 'serif', S.co)), wOf(yrs, 'mono', S.yr, { weight: 500 })) + 2 * S.pad + 0.03);
    const th = 2 * S.pad + coLines.length * S.co * S.lead + 0.06 + S.yr * 0.8;
    const tags = c.bullets.map(tagOf).filter(Boolean).slice(0, 3);
    items.push({ c, l, u, v: vOf(l.from), sleeveMat, nodeMat, halo, S, coLines, yrs, tags, tw, th, k: c.current ? 1 : 0 });
  }

  // Tablets down the column, each centred on its node's height where it can be; where two would
  // overlap they part evenly, and none leaves the panel.
  const placeAlong = (list, size, lo, hi, gap) => {
    list.sort((a, b) => a.want - b.want);
    for (const it of list) it.at = Math.min(hi - size(it) / 2, Math.max(lo + size(it) / 2, it.want));
    for (let pass = 0; pass < 80; pass += 1) {
      let moved = false;
      for (let i = 1; i < list.length; i += 1) {
        const a = list[i - 1];
        const b = list[i];
        const need = (size(a) + size(b)) / 2 + gap - (b.at - a.at);
        if (need > 1e-4) {
          a.at -= need / 2;
          b.at += need / 2;
          moved = true;
        }
      }
      for (const it of list) it.at = Math.min(hi - size(it) / 2, Math.max(lo + size(it) / 2, it.at));
      if (!moved) break;
    }
  };
  for (const it of items) it.want = it.v;
  placeAlong(items, (it) => it.th, BW + 0.08, V - BW - 0.08, 0.08);

  for (const it of items) {
    const { c } = it;
    const x1 = COL.x1;
    const uc = x1 - it.tw / 2;
    const tab = new THREE.Group();
    tab.position.set(...P(uc, it.at, R.tab));
    tab.rotation.y = -bOf(uc) * RAD;
    g.add(tab);
    tab.updateMatrix();
    const body = rig.box(tmp, it.tw, it.th, 0.04, trim, 0, -it.th / 2, -0.022);
    body.updateMatrix();
    if (!buckets.has(trim)) buckets.set(trim, []);
    buckets.get(trim).push({ geo: body.geometry, m: tab.matrix.clone().multiply(body.matrix) });
    const faceRes = Math.min(560, res * 1.7);
    const tmat = new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0, polygonOffset: true, polygonOffsetFactor: -2 });
    tmat.map = rig.canvasTex(Math.round(it.tw * faceRes), Math.round(it.th * faceRes), (cx, w, h) => tabletFace(rig, p, cx, w, h, faceRes, it, LOOK));
    tmat.emissive = new THREE.Color(1, 1, 1);
    if (night) rig.inkGlow(tmat, { ground: LOOK.tab, hi: 0.9, wash: 0.04 });
    else tmat.emissiveMap = tmat.map;
    tmat.emissiveIntensity = LOOK.tabRest;
    const tface = new THREE.Mesh(new THREE.PlaneGeometry(it.tw, it.th), tmat);
    tface.userData.hit = { key: 'commit', value: c.hash };
    tab.add(tface);
    // The violet edge down its right, toward its line, and a hairline round it that lights with it.
    const edgeMat = rig.lit(p.role.violet, LOOK.edgeRest);
    rig.bar(tab, [it.tw / 2 - 0.011, -it.th / 2 + 0.012, 0.004], [it.tw / 2 - 0.011, it.th / 2 - 0.012, 0.004], 0.022, edgeMat);
    const ringMat = rig.lit(p.role.violet, 0);
    const hw = it.tw / 2 + 0.014;
    const hh = it.th / 2 + 0.014;
    const ringParts = [[[-hw, -hh], [hw, -hh]], [[hw, -hh], [hw, hh]], [[hw, hh], [-hw, hh]], [[-hw, hh], [-hw, -hh]]].map(([a, b]) => { const m = rig.bar(tmp, [...a, 0.006], [...b, 0.006], 0.01, ringMat); m.updateMatrix(); return { geo: m.geometry, m: m.matrix.clone() }; });
    tab.add(new THREE.Mesh(merged(THREE, ringParts), ringMat));
    it.ringMat = ringMat;
    it.tabMat = tmat;
    it.edgeMat = edgeMat;
    // The leader: from the tablet's right edge across to an elbow, then to the node.
    const leadMat = rig.lit(p.role.violet, night ? 0.45 : 0.9);
    it.leadMat = leadMat;
    const elbow = COL.x1 + 0.04;
    const bent = Math.abs(it.at - it.v) > 0.01;
    keep(leadMat, rig.bar(tmp, P(x1, it.at, R.lead), P(elbow, it.at, R.lead), 0.012, leadMat));
    if (bent) keep(leadMat, rig.bar(tmp, P(elbow, it.at, R.lead), P(elbow + 0.06, it.v, R.lead), 0.012, leadMat));
    keep(leadMat, rig.bar(tmp, P(elbow + (bent ? 0.06 : 0), it.v, R.lead), P(it.u - (it.c.current ? 0.1 : 0.075), it.v, R.lead), 0.012, leadMat));
  }

  // The figures: the bullets' accent numbers with their own words, plates right of the rule at the
  // height of their commit's start, parted where they would overlap.
  const figs = [];
  const figW = FIG.x1 - FIG.x0;
  const FV = 0.2;
  const FWD = 0.105;
  for (const it of items) {
    for (const t of it.tags) {
      probe.font = rig.font('sans', Math.round(FWD * KP), { weight: 500 });
      const lines = t.words ? rig.wrap(probe, t.words, (figW - 0.14) * KP) : [];
      figs.push({ it, t, lines, h: 0.12 + FV + lines.length * FWD * 1.25, want: it.v + 0.05 });
    }
  }
  placeAlong(figs, (f) => f.h, BW + 0.08, V - BW - 0.08, 0.06);
  for (const f of figs) {
    const plate = new THREE.Group();
    const uc = (FIG.x0 + FIG.x1) / 2;
    plate.position.set(...P(uc, f.at, R.tab + 0.03));
    plate.rotation.y = -bOf(uc) * RAD;
    g.add(plate);
    plate.updateMatrix();
    const slab = rig.box(tmp, figW, f.h, 0.03, trim, 0, -f.h / 2, -0.017);
    slab.updateMatrix();
    buckets.get(trim).push({ geo: slab.geometry, m: plate.matrix.clone().multiply(slab.matrix) });
    const fr = Math.min(560, res * 1.8);
    const pm = new THREE.MeshStandardMaterial({ roughness: 0.85, polygonOffset: true, polygonOffsetFactor: -2 });
    pm.map = rig.canvasTex(Math.round(figW * fr), Math.round(f.h * fr), (cx, w, h) => {
      cx.fillStyle = LOOK.tab;
      cx.fillRect(0, 0, w, h);
      const k = fr;
      const vf = night ? 'display' : 'serif';
      const vpx = rig.fitPx(cx, f.t.v, w - 0.14 * k, Math.round(FV * k), vf);
      rig.text(cx, f.t.v, 0.07 * k, (0.05 + FV * 0.85) * k, { font: rig.font(vf, vpx), color: p.ui.accent });
      f.lines.forEach((line, i) => rig.text(cx, line, 0.07 * k, (0.05 + FV + 0.02 + FWD * 0.9 + i * FWD * 1.25) * k, { font: rig.font('sans', Math.round(FWD * k), { weight: 500 }), color: LOOK.tabDim }));
    });
    pm.emissive = new THREE.Color(1, 1, 1);
    if (night) rig.inkGlow(pm, { ground: LOOK.tab, hi: 0.9 });
    else pm.emissiveMap = pm.map;
    pm.emissiveIntensity = LOOK.tabRest;
    plate.add(new THREE.Mesh(new THREE.PlaneGeometry(figW, f.h), pm));
    (f.it.tagMats ??= []).push(pm);
    // A short leader from the rule to the plate, at the commit's height.
    keep(f.it.leadMat, rig.bar(tmp, P(RULE + 0.05, f.it.v, R.lead), P(FIG.x0, f.at, R.lead), 0.009, f.it.leadMat));
  }

  for (const [material, parts] of buckets) g.add(new THREE.Mesh(merged(THREE, parts), material));

  // Lit by the page: the commit it points at, else HEAD.
  const apply = (it) => {
    const k = it.k;
    it.sleeveMat.emissiveIntensity = LOOK.sleeveRest + (LOOK.sleeveLit - LOOK.sleeveRest) * k;
    it.nodeMat.color.copy(rig.color(p.role.violet, 0.55 + 0.75 * k));
    it.ringMat.color.copy(rig.color(p.role.violet, (night ? 1.5 : 1.2) * k));
    it.tabMat.emissiveIntensity = LOOK.tabRest + (LOOK.tabLit - LOOK.tabRest) * k;
    it.edgeMat.color.copy(rig.color(p.role.violet, LOOK.edgeRest + (LOOK.edgeLit - LOOK.edgeRest) * k));
    it.leadMat.color.copy(rig.color(p.role.violet, (night ? 0.45 : 0.9) + (night ? 0.9 : 0.4) * k));
    for (const m of it.tagMats ?? []) m.emissiveIntensity = LOOK.tabRest + (LOOK.tabLit - LOOK.tabRest) * k;
    if (it.halo) {
      it.halo.material.opacity = 0.12 + 0.4 * k;
      it.halo.scale.setScalar(0.35 + 0.35 * k);
    }
  };
  items.forEach(apply);
  const tween = ctx.tween ?? ((ms, step) => step(1));
  return {
    update(state) {
      const want = byHash[state?.commit] && state?.view !== 'education' ? state.commit : head.hash;
      for (const it of items) {
        const to = it.c.hash === want ? 1 : 0;
        if (to === (it.to ?? it.k)) continue;
        const from = it.k;
        it.to = to;
        it.stop?.();
        it.stop = tween(260, (t) => { it.k = from + (to - from) * t; apply(it); });
      }
    },
  };
}

// A tablet's face: the company in serif (one or two lines), its years in mono under it.
function tabletFace(rig, p, g, w, h, k, it, LOOK) {
  const { S, coLines, yrs } = it;
  g.fillStyle = LOOK.tab;
  g.fillRect(0, 0, w, h);
  const x = S.pad * k;
  const room = w - 2 * S.pad * k - 0.02 * k;
  let y = S.pad * k;
  for (const line of coLines) {
    y += S.co * S.lead * k;
    const px = rig.fitPx(g, line, room, Math.round(S.co * k), 'serif');
    rig.text(g, line, x, y - S.co * 0.2 * k, { font: rig.font('serif', px), color: LOOK.tabInk });
  }
  y += 0.06 * k + S.yr * 0.8 * k;
  rig.text(g, yrs, x, y, { font: rig.font('mono', Math.round(S.yr * k), { weight: 500 }), color: it.c.current ? p.role.violet : LOOK.tabDim });
}

function arcSlab(THREE, r0, r1, b0, b1, y0, y1, seg = 0, bevel = 0) {
  const n = seg || Math.max(2, Math.ceil(Math.abs(b1 - b0) / 1.2));
  const pos = [];
  const nor = [];
  const quad = (a, b, c, d, nrm) => { pos.push(...a, ...b, ...c, ...a, ...c, ...d); for (let i = 0; i < 6; i += 1) nor.push(...nrm); };
  const inward = (b) => [-Math.sin(b * RAD), 0, Math.cos(b * RAD)];
  for (let i = 0; i < n; i += 1) {
    const ba = b0 + ((b1 - b0) * i) / n;
    const bb = b0 + ((b1 - b0) * (i + 1)) / n;
    const bm = (ba + bb) / 2;
    // The room face (normal toward the axis), wound to face it.
    quad(at(ba, r0, y0), at(ba, r0, y1), at(bb, r0, y1), at(bb, r0, y0), inward(bm));
    quad(at(ba, r0, y1), at(ba, r1, y1), at(bb, r1, y1), at(bb, r0, y1), [0, 1, 0]);
    quad(at(ba, r1, y0), at(ba, r0, y0), at(bb, r0, y0), at(bb, r1, y0), [0, -1, 0]);
  }
  const side = (b, s) => {
    const t = [Math.cos(b * RAD) * s, 0, Math.sin(b * RAD) * s];
    const a0 = at(b, r0, y0);
    const a1 = at(b, r0, y1);
    const c0 = at(b, r1, y0);
    const c1 = at(b, r1, y1);
    if (s < 0) quad(c0, c1, a1, a0, t); else quad(a0, a1, c1, c0, t);
  };
  side(b0, -1);
  side(b1, 1);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  void bevel;
  return geo;
}

export async function build(ctx) {
  const { THREE, rig, palette: p, mode, content, landings } = ctx;
  const night = mode !== 'day';
  const g = new THREE.Group();
  const G = ROOM.gallery;
  const exp = content.resume.experience;
  // One commit a landing, HEAD on the top one; with fewer commits than landings the lowest stay bare.
  // More than the landings cannot fit: src/world/content.js fails the build on it (LIMITS.landings).
  if (exp.length > landings.length) throw new Error('resume: ' + exp.length + ' commits for ' + landings.length + ' landings');

  const stoneMat = rig.stone(p.stone.trim, { side: THREE.DoubleSide });
  const bareMat = rig.stone(p.stone.trim, { rough: 0.9 });
  const violet = p.role.violet;
  const plaques = [];                                     // { hash, face, node, base, halo, haloBase, k }, for update()
  // world-models/resume-plaque.py: the body, frame, coping and foot, drawn at bearing 0; null when
  // it does not load, and the code-built slab stands in. By night the foot's hairline is lit as
  // brightly as the commit nodes.
  const mount = await rig.loadModel('resume-plaque', { palette: p, rough: { trim: 0.9, seam: 0.9 }, strength: night ? 1.2 : 0.5 });

  // The parapet plaques: a curved stone slab on each landing's inner edge. Its room face is
  // proud of the gallery's edge and hangs well below the slab as a deep fascia, so the commit is
  // large enough to read from across the floor; its landing face stands on the slab.
  const half = 9.5;                                       // degrees each side of the landing's bearing
  const rf = G.landingInner - 0.05;                       // room face, just proud of the slab edge
  const rb = G.landingInner + 0.08;                       // landing face, the rail posts inside the slab
  const top = G.rail - 0.04;                              // under the rail tube
  const hang = 0.62;                                      // the room face's foot below the landing
  // What the mount (world-models/resume-plaque.py) hides of each face, as [head, foot] metres, the
  // commit set between. The room face: the frame's inner ring laps 0.061 m over its head and foot,
  // 3.5 cm proud, and the stepped foot stands 6 cm proud 4 mm over its foot. From the floor the foot
  // hides more the steeper the look: at tan 2.5 (68 degrees up, 2.8 m out from under a landing, the
  // steepest the floor reads a plaque from) 0.004 + 0.06 x 2.5 m; from across the well, looking down
  // at most tan 0.5, the ring hides 0.035 x 0.5 more of the head. Each keeps 3 cm of stone clear of
  // the ink. The landing face: the coping laps 4 mm over its head; the commit starts 7.9 cm down,
  // where it always has.
  const insetRoom = [0.061 + 0.035 * 0.5 + 0.03, 0.004 + 0.06 * 2.5 + 0.03];
  const insetLanding = [0.079, 0.04];
  for (const l of landings) {
    const c = exp[landings.length - 1 - l.index];         // counted down from HEAD on the top landing
    if (!c) continue;                                     // a bare landing below the oldest commit
    const unwrapped = l.bearing < 180 ? l.bearing + 360 : l.bearing;
    const b0 = unwrapped - half;
    const b1 = unwrapped + half;
    const wf = rf * 2 * half * RAD;
    const hf = top + hang;
    // Each face drawn at what its closest camera needs: the room face looks at the axis, the
    // landing face away from it.
    const fc = at(unwrapped, rf, l.y + (top - hang) / 2);
    const bc = at(unwrapped, rb, l.y + top / 2);
    const fres = needRes(rig, cams, fc, [-fc[0], 0, -fc[2]]);
    const bres = needRes(rig, cams, bc, [bc[0], 0, bc[2]]);
    const drawFront = drawCommit(ctx, c, wf, hf, { inset: insetRoom });
    const front = new THREE.Mesh(arcFace(THREE, rf, b0, b1, l.y - hang, l.y + top, 'in'), inscribed(ctx, wf, hf, fres, drawFront, { halo: 0.7, wash: 0.07, emissive: 1.25 }));
    const wb = rb * 2 * half * RAD;
    const drawBack = drawCommit(ctx, c, wb, top, { scale: 0.6, alignTop: true, inset: insetLanding });
    const back = new THREE.Mesh(arcFace(THREE, rb, b0, b1, l.y, l.y + top, 'out'), inscribed(ctx, wb, top, bres, drawBack, { emissive: 0.5 }));
    // For probes: each face's arc and where its ink lies, metres down from its top.
    front.name = 'plaque-room-' + c.hash;
    back.name = 'plaque-landing-' + c.hash;
    front.userData = { arc: { r: rf, b0, b1, y0: l.y - hang, y1: l.y + top, facing: 'in' }, ink: drawFront.ink };
    // While the document camera is on this section the page beside it carries these same words,
    // and from the graph's pose the lowest landings stand behind the page's column: the inscribed
    // face gives way to bare stone (README, docHide).
    front.userData.docHide = true;
    const bare = new THREE.Mesh(front.geometry, bareMat);
    bare.position.copy(front.position);
    bare.scale.setScalar(1.0004);
    g.add(bare);
    back.userData = { arc: { r: rb, b0, b1, y0: l.y, y1: l.y + top, facing: 'out' }, ink: drawBack.ink };
    g.add(front, back);
    if (mount) {
      const m = mount.clone(true);                        // a copy each: the loaded one stays a clean template
      m.position.y = l.y;
      m.rotation.y = -unwrapped * RAD;                    // bearing 0 (-z) turned to the landing's
      g.add(m);
    } else {
      g.add(new THREE.Mesh(arcCap(THREE, rf, rb, b0, b1, l.y + top), stoneMat));
      g.add(new THREE.Mesh(arcCap(THREE, rf, G.landingInner, b0, b1, l.y - hang), stoneMat));
      g.add(new THREE.Mesh(arcFace(THREE, G.landingInner, b0, b1, l.y - hang, l.y - G.thick, 'out'), stoneMat));
      for (const b of [b0, b1]) {
        const end = new THREE.Mesh(new THREE.PlaneGeometry(rb - rf, top + hang), stoneMat);
        end.position.set(...at(b, (rf + rb) / 2, l.y + (top - hang) / 2));
        end.rotation.y = -b * RAD + Math.PI / 2;
        g.add(end);
      }
    }

    // The commit node on the trace, over the plaque's centre.
    const head = l.index === landings.length - 1;
    const nodeAt = at(unwrapped, galleryInner(unwrapped) + 0.05, l.y + G.rail + 0.02);
    const node = new THREE.Mesh(new THREE.SphereGeometry(head ? 0.11 : 0.09, 24, 16), rig.lit(violet, head ? 1.4 : 1));
    node.position.set(...nodeAt);
    g.add(node);
    const halo = night ? rig.glow(g, violet, head ? 1.4 : 1.0, nodeAt[0], nodeAt[1], nodeAt[2], head ? 0.75 : 0.6) : null;
    if (!night) front.material.emissive = rig.color(violet);   // by day the lit plaque takes a violet wash
    plaques.push({ hash: c.hash, face: front.material, node: node.material, base: node.material.color.clone(), halo, haloBase: [halo?.material.opacity, halo?.scale.x], k: 0 });
    if (head) {
      // HEAD mid-pulse: two rings expanding from the node, facing the room.
      for (const [r, a] of [[0.24, 0.75], [0.4, 0.35]]) {
        const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.012, 8, 64), rig.lit(violet, 1, { opacity: a, additive: night }));
        ring.position.set(...nodeAt);
        ring.lookAt(0, nodeAt[1], 0);
        g.add(ring);
      }
    }
  }

  // The trace's halo: the shell's hairline (Cryo Blue by night), widened into a faint glow so it reads from
  // the floor as one line climbing the wall. Night only; by day the hairline is enough.
  if (night) {
    const b0 = 225 - G.landingHalf;
    const b1 = 225 + 45 * 6 + G.landingHalf;
    const path = [];
    for (let b = b0; b <= b1 + 1e-6; b += 0.5) path.push(new THREE.Vector3(...at(b, galleryInner(b) + 0.05, galleryY(b) + G.rail + 0.02)));
    g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(path), 1400, 0.018, 6), rig.lit(p.role.trace, 0.26, { additive: true })));
  }

  // The stele: one stone block before the flight on the room side, past its foot, its centre
  // 0.91 m inside the flight's open edge, its face toward the main line, the Resume h2 over the
  // section label, the violet slot at its foot.
  const S = ROOM.stair;
  const stele = new THREE.Group();
  stele.position.set(...at(S.from + 13, S.edge - 0.91, 0));
  stele.lookAt(0.6, 0, 3.0);
  const sw = 2.1;
  const sh = 0.95;
  const sd = 0.42;
  rig.box(stele, sw, sh, sd, rig.stone(p.stone.trim, { rough: 0.9 }), 0, 0, 0);
  stele.updateMatrixWorld(true);
  const sc = stele.localToWorld(new THREE.Vector3(0, sh / 2, sd / 2 + 0.002)).toArray();
  const sres = needRes(rig, cams, sc, [0.6 - stele.position.x, 0, 3.0 - stele.position.z]);  // it looks at (0.6, 0, 3.0)
  const face = new THREE.Mesh(new THREE.PlaneGeometry(sw - 0.04, sh - 0.04), inscribed(ctx, sw - 0.04, sh - 0.04, sres, (gg, k) => {
    const w = (sw - 0.04) * k;
    rig.pivotLine(gg, content.resume.headline, w / 2, 0.4 * k, { px: Math.round(0.2 * k), align: 'center', ink: p.ui.ink, pivot: violet });
    rig.text(gg, content.resume.label, w / 2, 0.67 * k, { font: rig.font('mono', Math.round(0.085 * k), { weight: 500 }), color: p.ui.inkDim, align: 'center', track: Math.round(0.006 * k) + 'px' });
  }, { halo: 0.25, emissive: 0.85 }));
  face.position.set(0, sh / 2, sd / 2 + 0.002);
  stele.add(face);
  rig.bar(stele, [-sw / 2, 0.015, sd / 2 + 0.03], [sw / 2, 0.015, sd / 2 + 0.03], 0.03, rig.lit(violet, p.light.slot));
  g.add(stele);
  const graph = buildGraph(ctx, g);
  // The frieze's two segments either side of the door run behind the page's heading in the
  // document frame. They move into this station (this station's frame is the world's) under one
  // group marked docHide, so the engine takes them out and puts them back as it does the stations'
  // own words, when they are out of frame or well into the move, never popping in view.
  const nearDoor = (ctx.shell?.parts?.frieze?.children ?? []).filter((m) => {
    if (!m.geometry) return false;
    m.geometry.computeBoundingBox();
    const c = m.geometry.boundingBox.getCenter(new THREE.Vector3());
    return Math.abs((((Math.atan2(c.x, -c.z) / RAD) % 360) + 360) % 360 - 180) < 30;
  });
  if (nearDoor.length) {
    const frieze = new THREE.Group();
    frieze.name = 'resume-frieze-over-door';
    frieze.userData.docHide = true;
    for (const m of nearDoor) frieze.add(m);
    g.add(frieze);
  }
  const plaqueUpdate = lightUp(ctx, plaques, night ? [1.25, 3.4] : [0, 0.2]);
  g.userData.update = (state) => {
    plaqueUpdate(state);
    graph.update(state);
  };
  g.userData.update(ctx.state?.resume ?? {});
  return g;
}

// update(state) for a set of plaques: the one whose hash is state.commit eases to lit, the rest
// back to rest, over 260 ms through the engine's tween (applied at once without one). The face's
// emission runs between face[0] and face[1]; a node brightens and its halo grows. Nothing moves.
export function lightUp(ctx, plaques, face) {
  const tween = ctx.tween ?? ((ms, step) => step(1));
  const apply = (q) => {
    q.face.emissiveIntensity = face[0] + (face[1] - face[0]) * q.k;
    q.node?.color.copy(q.base).multiplyScalar(1 + 1.5 * q.k);
    if (q.halo) {
      q.halo.material.opacity = Math.min(1, q.haloBase[0] * (1 + 0.6 * q.k));
      q.halo.scale.setScalar(q.haloBase[1] * (1 + 0.8 * q.k));
    }
  };
  return (state) => {
    for (const q of plaques) {
      const to = q.hash === state?.commit ? 1 : 0;
      if (to === (q.to ?? 0)) continue;
      const from = q.k;
      q.to = to;
      q.stop?.();
      q.stop = tween(260, (t) => { q.k = from + (to - from) * t; apply(q); });
    }
  };
}
