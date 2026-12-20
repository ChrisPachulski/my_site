// The career graph above the door shows paid roles and education over time.
// The Mozilla contract occupies its own lane during the Ad.Net role.
// The highlighted bracket is the length of the overlap, even when the
// annotation needs more vertical space than those months occupy.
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
import { graphLanes, overlaps, monthOf, lengthOf } from '../content.js';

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
  // the career graph over the door, a touch up and a touch from its left so the bars show their depth
  // off the slab. fit() aims and sets the lens to the subject.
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
// cool graze from its left, so the bars stand off the panel.
export const hero = [
  { kind: 'point', role: 'violet', at: 'head', pos: [0, 2.2, 0.4], intensity: 14, distance: 6 },
  { kind: 'spot', role: 'violet', at: 'landings', pos: [0, 2.6, 0.5], target: [0, 1.0, -0.6], intensity: 16, angle: 0.55, penumbra: 0.9, distance: 5 },
  { kind: 'point', role: 'violet', pos: [-3.68, 1.2, 8.39], intensity: 5, distance: 5 },
  { kind: 'spot', role: 'violet', pos: [0, 9.9, 6.2], target: [0, 7.0, 12.8], intensity: 90, angle: 0.62, penumbra: 0.95, distance: 15 },
  { kind: 'spot', role: 'cryo', pos: [5.2, 9.6, 9.6], target: [-1.6, 6.9, 12.6], intensity: 26, angle: 0.5, penumbra: 0.95, distance: 12 },
];

export const notes = {
  see: 'The timeline covers the degree years and employment from Arizona Beverages to the current role. A violet bracket tracks the Mozilla contract beside Ad.Net. Walk mode keeps one plaque per job on the helical gallery, with HEAD at the top.',
  input: 'The commit the page points at or focuses comes forward on the graph, lit, while the other bars step back (HEAD lit at rest), and lights its plaque on the gallery. Climb the stair or glide landing to landing with the nav; F or a click at a plaque opens that commit card. HEAD pulses only while the gallery or the Resume section is in view.',
  modelled: 'One plaque mount in Blender (world-models/resume-plaque.py) on all seven landings, a code-built slab standing in when it does not load; inscriptions are canvas textures. Nodes, pulse rings, the stele and the graph are code-built.',
  content: 'The graph: src/content/site.js EXPERIENCE (hash, company, dates as the page prints them) and EDUCATION (the degree\'s short form, school, year); the stretches at once and their spans and lengths are computed from EXPERIENCE\'s dates (content.js overlaps()). The gallery: EXPERIENCE hash, role, company and dates for all seven commits, with "· (HEAD)" on the current one as the site prints it; the current Resume heading and the label "git log --oneline --graph career" on the stele.',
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



// The career graph: every role a bar as long as the job lasted, on one time axis running up the
// panel (2017 at the foot, now at the head). HEAD's line is the widest column, its roles one above
// the other; the roles that ran beside it stand in columns of their own to its right, so wherever
// two or three bars stand side by side, two or three roles were held at once. Those stretches
// (content.js overlaps()) are what the panel lights: a wash across the face, a bracket down its
// right edge, and in the strip beside it how many at once, over what span and for how long. Each
// bar carries its company and dates once; years run down the left; the education entries are two
// dim lines in the years before the first day job. The commit the page points at lights its bar.
function buildGraph(ctx, parent) {
  const { THREE, rig, palette: p, mode, content } = ctx;
  const night = mode !== 'day';
  const g = new THREE.Group();
  g.name = 'career-graph';
  parent.add(g);
  // Static pieces gathered by material and drawn as one mesh each (merged, at the end).
  const buckets = new Map();
  const keep = (material, mesh) => {
    mesh.updateMatrix();
    if (!buckets.has(material)) buckets.set(material, []);
    buckets.get(material).push({ geo: mesh.geometry, m: mesh.matrix.clone() });
    return mesh;
  };
  const exp = content.resume.experience;
  const lanes = graphLanes(exp);
  const runs = overlaps(exp);
  const byHash = Object.fromEntries(exp.map((e) => [e.hash, e]));
  const head = exp.find((e) => e.current) ?? exp[0];
  const now = lanes.reduce((m, l) => Math.max(m, l.to), 0);

  const W = GRAPH.w;
  const V = GRAPH.y1 - GRAPH.y0;
  // The first degree can predate the earliest employer.
  const educationYears = (content.resume.education ?? []).map(e => Number(e.time)).filter(year => year > 0);
  const T0 = Math.floor(Math.min(...educationYears, ...lanes.map((l) => l.from))) - 0.04;
  const T1 = now + 0.06;
  const PV = 0.1;                                                     // clear stone at the head and foot
  const vOf = (t) => PV + ((t - T0) / (T1 - T0)) * (V - 2 * PV);
  const bOf = (u) => GRAPH.mid - GHALF + (u / W) * 2 * GHALF;
  const P = (u, v, r) => at(bOf(u), r, GRAPH.y0 + v);

  // Across the face, left to right: the years, HEAD's column, the side lanes' columns (the one that
  // starts first nearest), the strip that says how many at once, the bracket on the right edge.
  const M = 0.12;
  const YEARS = { x0: M, x1: 0.46 };
  const BRACKET = W - M - 0.03;
  const STRIP = { x0: W - M - 1.0, x1: BRACKET - 0.06 };
  const GAP = 0.05;
  const sideLanes = [...new Set(lanes.map((l) => l.lane))].filter((l) => l !== 0)
    .sort((a, b) => Math.min(...lanes.filter((l) => l.lane === a).map((l) => l.from)) - Math.min(...lanes.filter((l) => l.lane === b).map((l) => l.from)));
  // HEAD's column is wide enough for its dates on one line at the smallest type; the side lanes'
  // bars carry their words beside or above them, so their columns are narrow.
  const weights = [1.82, 0.52, 0.46].slice(0, 1 + sideLanes.length);
  const room = STRIP.x0 - GAP - (YEARS.x1 + 0.04) - GAP * sideLanes.length;
  const scale = room / weights.reduce((s, w) => s + w, 0);
  const cols = new Map();
  let x = YEARS.x1 + 0.04;
  [0, ...sideLanes].forEach((lane, i) => {
    cols.set(lane, { x0: x, x1: x + weights[i] * scale });
    x += weights[i] * scale + GAP;
  });

  // Materials, per register. By night the slab is the page's elevated ground and the bars its card
  // colour lit from their own faces; by day the slab is the room's own pale stone, as the page's
  // elevated ground is paper, and the bars are violet-tinted paper standing off it.
  const LOOK = night
    ? { ground: p.ui.bg, ink: p.ui.ink, dim: p.ui.inkDim, hair: 'rgba(139,149,196,0.12)', wash: 0.17, wash3: 0.3, shadow: 'rgba(0,0,0,0.7)', bar: rig.mix(p.role.violet, p.ui.bgCard, 0.88), barTop: rig.mix(p.role.violet, p.ui.bgCard, 0.8), edge: rig.mix(p.role.violet, '#e8ecff', 0.35), barInk: p.ui.ink, barDim: '#b3bbe0', side: '#221b40', rest: 0.4, lit: 1.8, dark: 0.4, ring: 2.0, bracket: 1.3, accent: p.role.violet, pole: p.role.violet }
    : { ground: p.ui.bgElev, ink: p.ui.ink, dim: p.ui.inkDim, hair: 'rgba(26,23,19,0.13)', wash: 0.1, wash3: 0.18, shadow: 'rgba(52,40,22,0.34)', bar: rig.mix(p.role.violet, p.ui.bgCard, 0.86), barTop: rig.mix(p.role.violet, p.ui.bgCard, 0.93), edge: p.role.violet, barInk: p.ui.ink, barDim: p.ui.inkDim, side: rig.mix(p.role.violet, p.ui.bg, 0.72), rest: 0.32, lit: 0.62, dark: 0.92, ring: 2.0, bracket: 1.1, accent: p.role.violet, pole: p.role.violet };
  const trim = rig.stone(night ? p.stone.seam : p.stone.trim, { rough: 0.85 });
  const res = Math.min(320, needRes(rig, cams, at(GRAPH.mid, GRAPH.r, (GRAPH.y0 + GRAPH.y1) / 2), [0, 0, -1]));

  // Type, in metres of face. Measured on a probe canvas at 1000 px a metre.
  const probe = document.createElement('canvas').getContext('2d');
  const KP = 1000;
  const FONT = {
    co: (px) => rig.font('serif', Math.round(px * KP)),
    date: (px) => rig.font('mono', Math.round(px * KP), { weight: 500 }),
    sans: (px, weight = 500) => rig.font('sans', Math.round(px * KP), { weight }),
  };
  const wOf = (s, f) => { probe.font = f; return probe.measureText(s).width / KP; };
  const wrapM = (s, f, width) => { probe.font = f; return rig.wrap(probe, s, width * KP); };
  // The smallest type is 0.135 m: about 13 CSS px at 1440 x 900, where the fit makes the panel
  // smallest on screen, and about 18 at 1709 x 970.
  const SIZE = { co: [0.22, 0.145], date: [0.145, 0.135], pad: 0.075, padV: 0.035, gap: 0.025 };

  // A role's label: the company in serif (two lines at most) over its dates in mono (split at "to"
  // where one line will not hold them), the largest that fits width x height; null when even the
  // smallest does not.
  const label = (c, width, height) => {
    const inner = width - 2 * SIZE.pad;
    // Dates on one line first; then, for a span inside one year, the short form ("Apr to Aug 2024");
    // then split at "to".
    const sameYear = c.time.match(/^([A-Z][a-z]{2}) (\d{4}) to ([A-Z][a-z]{2}) \2$/);
    const forms = [[c.time], ...(sameYear ? [[sameYear[1] + ' to ' + sameYear[3] + ' ' + sameYear[2]]] : []), c.time.split(/(?<=\sto)\s/)];
    for (const dateLines of forms) for (let s = 1; s >= 0; s -= 0.05) {
      const co = SIZE.co[1] + (SIZE.co[0] - SIZE.co[1]) * s;
      const dt = SIZE.date[1] + (SIZE.date[0] - SIZE.date[1]) * s;
      const coLines = wOf(c.company, FONT.co(co)) <= inner ? [c.company] : wrapM(c.company, FONT.co(co), inner);
      if (coLines.length > 2 || coLines.some((l) => wOf(l, FONT.co(co)) > inner)) continue;
      if (dateLines.some((l) => wOf(l, FONT.date(dt)) > inner)) continue;
      const h = coLines.length * co * 0.98 + SIZE.gap + dt * 0.95 + (dateLines.length - 1) * dt * 1.25;
      if (h + 2 * SIZE.padV <= height) return { co, dt, coLines, dateLines, h };
    }
    return null;
  };
  const paintLabel = (cx, k, L, x0, top, ink, dim) => {
    let y = top;
    for (const line of L.coLines) { y += L.co * 0.8; rig.text(cx, line, x0 * k, y * k, { font: rig.font('serif', Math.round(L.co * k)), color: ink }); y += L.co * 0.18; }
    y += SIZE.gap;
    for (const line of L.dateLines) { y += L.dt * 0.95; rig.text(cx, line, x0 * k, y * k, { font: rig.font('mono', Math.round(L.dt * k), { weight: 500 }), color: dim }); y += L.dt * 0.3; }
  };

  // The bars: each role from its start to its end, cut where the next on its line starts.
  const items = [];
  for (const l of lanes) {
    const c = byHash[l.hash];
    const next = lanes.filter((y) => y.lane === l.lane && y.from > l.from).sort((a, b) => a.from - b.from)[0];
    const end = Math.min(l.to, next ? next.from : Infinity);
    const col = cols.get(l.lane);
    const v0 = vOf(l.from) + 0.01;
    const v1 = Math.max(v0 + 0.06, vOf(end) - 0.01);
    const L = label(c, col.x1 - col.x0, v1 - v0);
    items.push({ c, l, col, v0, v1, L, k: 0 });
  }
  // A bar too narrow for its words carries them outside. Where HEAD's column is empty beside the
  // start of that bar, they sit beside it. Otherwise they stand above the bar on a staff that rises
  // from its top, from its column across to the bracket.
  const trunkCol = cols.get(0);
  const trunkBusy = (a, b) => items.some((y) => y.l.lane === 0 && y.v0 < b && y.v1 > a);
  const BIG = { co: 0.42, dt: 0.17, gap: 0.05 };
  for (const it of items.filter((y) => !y.L)) {
    const inner = trunkCol.x1 - trunkCol.x0 - 2 * SIZE.pad;
    const co = Math.min(BIG.co, (BIG.co * inner) / wOf(it.c.company, FONT.co(BIG.co)));
    const dt = Math.min(BIG.dt, (BIG.dt * inner) / wOf(it.c.time, FONT.date(BIG.dt)));
    const h = co * 0.78 + BIG.gap + dt * 0.95;
    if (it.l.lane !== 0 && trunkCol.x1 < it.col.x0 && !trunkBusy(it.v0, it.v0 + h + 0.25)) {
      it.beside = { co, dt, x1: trunkCol.x1 - SIZE.pad, base: it.v0 + 0.03, h };
      continue;
    }
    it.out = label(it.c, BRACKET - 0.06 - it.col.x0 - 0.03, 1.2);
    it.outBox = it.out && { x0: it.col.x0 + 0.03, v0: it.v1 + 0.02, v1: it.v1 + 0.02 + it.out.h + 2 * SIZE.padV };
  }

  // The stretches with more than one role: their union is one span ("2 at once"), and each stretch
  // of three or more is lit again inside it.
  // The span is drawn up to HEAD's first month and no further (its words still name the month the
  // last of the roles before HEAD ended), so no wash or bracket reaches into HEAD's bar.
  const headFrom = lanes.find((l) => l.hash === head.hash)?.from ?? Infinity;
  const span = runs.length ? { from: runs[0].from, to: runs[runs.length - 1].to } : null;
  if (span) span.drawTo = Math.min(span.to, headFrom);
  const peaks = [];
  for (const r of runs) {
    const last = peaks[peaks.length - 1];
    if (r.n < 3) continue;
    if (last && last.to === r.from && last.n === r.n) last.to = r.to;
    else peaks.push({ ...r });
  }

  // The strip's words, in metres: the span's block (a large "2", "at once", its months and its
  // length) in the longest part of the span the peaks' lines and any outside label leave free; each
  // peak's one line at its height.
  const S2 = { num: 0.5, unit: 0.17, date: 0.135, len: 0.145 };
  const stripW = STRIP.x1 - STRIP.x0;
  let block = null;
  if (span) {
    const n2 = Math.min(...runs.map((r) => r.n));
    const dates = monthOf(span.from) + ' to ' + monthOf(span.to, true);
    // A concurrent contract may already label exactly this span. In that
    // case the bracket adds only the count and duration.
    const alreadyLabeled = lanes.some(l => l.from === span.from && l.to === span.to);
    const dateLines = alreadyLabeled ? [] : wOf(dates, FONT.date(S2.date)) <= stripW ? [dates] : dates.split(/(?<=\sto)\s/);
    const len = lengthOf(span.to - span.from);
    if (wOf(len, FONT.sans(S2.len)) > stripW) S2.len = Math.max(0.135, (S2.len * stripW) / wOf(len, FONT.sans(S2.len)));
    const lenLines = wOf(len, FONT.sans(S2.len)) <= stripW ? [len] : wrapM(len, FONT.sans(S2.len), stripW);
    const h = S2.num * 0.78 + 0.07 + S2.unit + 0.08 + dateLines.length * S2.date * 1.3 + 0.03 + lenLines.length * S2.len * 1.25;
    const top = vOf(span.drawTo);
    const busy = [
      ...peaks.map((q) => [vOf(q.from) - 0.06, vOf(q.to) + 0.06]),
      ...items.filter((y) => y.outBox).map((y) => [y.outBox.v0 - 0.04, y.outBox.v1]),
    ].sort((a, b) => a[0] - b[0]);
    let best = null;
    let lo = vOf(span.from);
    for (const [b0, b1] of [...busy, [top, Infinity]]) {
      const hi = Math.min(b0, top);
      if (hi > lo && (!best || hi - lo > best[1] - best[0])) best = [lo, hi];
      lo = Math.max(lo, b1);
    }
    const mid = best ? (best[0] + best[1]) / 2 : (vOf(span.from) + top) / 2;
    // For a short overlap, keep the label below the contract's name.
    // Only the bracket and wash encode duration.
    const upper = best ? Math.min(best[1], mid + h / 2) : top;
    // Where the face has room, the block hangs under the span's foot instead, clear of the side
    // lane's bar and its words: set beside them, the large numeral ran into the bar's foot.
    const below = vOf(span.from) - 0.1;
    block = { n: n2, dateLines, lenLines, h, top: V - (below >= h + PV ? below : Math.max(h, upper)) };
  }

  // The slab's face: a hairline where each year starts and its numeral in its band; the span's wash
  // and its peaks' stronger wash; the education lines; the strip's words; any outside label.
  const years = [];
  for (let y = Math.ceil(T0); y <= Math.floor(now); y += 1) years.push(y);
  // The education entries, right of the side lanes at their years: the degree's short form over
  // the school, centred in the year and clear of the span's wash.
  const eduX = Math.max(...[...cols.values()].filter((col) => col !== trunkCol).map((col) => col.x0), trunkCol.x1) + 0.04;
  const EDU = { deg: 0.16, school: 0.14 };
  const edu = (content.resume.education ?? []).map((e) => {
    const yr = +(String(e.time).match(/\d{4}/) ?? [])[0];
    if (!yr) return null;
    const short = (e.role.match(/\(([^)]+)\)/) ?? [])[1] ?? e.role.split(',')[0].trim();
    const h = EDU.deg + 0.05 + EDU.school;
    const mid = Math.min(vOf(yr + 0.5), (span ? vOf(span.from) : Infinity) - h / 2 - 0.08);
    return { deg: short, school: e.company, top: V - (mid + h / 2) };
  }).filter(Boolean);
  const NUM = 0.135;
  const faceDraw = (cx, k) => {
    const Y = (v) => (V - v) * k;
    const violet = p.role.violet;
    if (span) {
      cx.fillStyle = rig.alpha(violet, LOOK.wash);
      cx.fillRect(YEARS.x0 * k, Y(vOf(span.drawTo)), (BRACKET - YEARS.x0) * k, (vOf(span.drawTo) - vOf(span.from)) * k);
      for (const q of peaks) {
        cx.fillStyle = rig.alpha(violet, LOOK.wash3);
        cx.fillRect(YEARS.x0 * k, Y(vOf(q.to)), (BRACKET - YEARS.x0) * k, (vOf(q.to) - vOf(q.from)) * k);
      }
    }
    for (const y of years) {
      cx.fillStyle = LOOK.hair;
      cx.fillRect(YEARS.x0 * k, Y(vOf(y)), (BRACKET - YEARS.x0) * k, Math.max(2, 0.005 * k));
      rig.text(cx, String(y), YEARS.x1 * k - 0.02 * k, Y(vOf(y + 0.5)) + NUM * 0.36 * k, { font: rig.font('mono', Math.round(NUM * k), { weight: 500 }), color: LOOK.dim, align: 'right' });
    }
    const eduW = (BRACKET - 0.06 - eduX) * k;
    for (const e of edu) {
      const dpx = rig.fitPx(cx, e.deg, eduW, Math.round(EDU.deg * k), 'sans', { weight: 600 });
      const spx = rig.fitPx(cx, e.school, eduW, Math.round(EDU.school * k), 'sans', { weight: 500 });
      rig.text(cx, e.deg, eduX * k, (e.top + EDU.deg * 0.78) * k, { font: rig.font('sans', dpx, { weight: 600 }), color: LOOK.ink });
      rig.text(cx, e.school, eduX * k, (e.top + EDU.deg + 0.05 + EDU.school * 0.78) * k, { font: rig.font('sans', spx, { weight: 500 }), color: LOOK.dim });
    }
    for (const it of items.filter((y) => y.out)) {
      paintLabel(cx, k, it.out, it.outBox.x0 + SIZE.pad - 0.03, V - it.outBox.v1 + SIZE.padV, LOOK.ink, LOOK.dim);
      // The staff: from the bar's top up the label's left edge, so the words hang from their bar.
      cx.fillStyle = LOOK.pole;
      cx.fillRect((it.col.x0 + 0.004) * k, Y(it.outBox.v1 - 0.02), 0.02 * k, (it.outBox.v1 - 0.02 - it.v1) * k);
    }
    for (const it of items.filter((y) => y.beside)) {
      const b = it.beside;
      rig.text(cx, it.c.time, b.x1 * k, Y(b.base) - b.dt * 0.2 * k, { font: rig.font('mono', Math.round(b.dt * k), { weight: 500 }), color: LOOK.dim, align: 'right' });
      rig.text(cx, it.c.company, b.x1 * k, Y(b.base + b.dt * 0.95 + BIG.gap) - b.co * 0.02 * k, { font: rig.font('serif', Math.round(b.co * k)), color: LOOK.ink, align: 'right' });
    }
    // Each bar's shadow on the slab, a little below it, so the bars stand off the face.
    cx.save();
    cx.filter = 'blur(' + Math.round(0.035 * k) + 'px)';
    cx.fillStyle = LOOK.shadow;
    for (const it of items) cx.fillRect((it.col.x0 + 0.015) * k, Y(it.v1 - 0.03), (it.col.x1 - it.col.x0 - 0.01) * k, (it.v1 - it.v0) * k);
    cx.restore();
    if (block) {
      const x0 = STRIP.x0 * k;
      let y = block.top + S2.num * 0.78;
      // DESIGN.md keeps the display face to After hours; Office hours sets the numeral in the serif, larger so it carries.
      rig.text(cx, String(block.n), x0, y * k, { font: night ? rig.font('display', Math.round(S2.num * k), { weight: 600 }) : rig.font('serif', Math.round(S2.num * 1.3 * k)), color: LOOK.accent });
      y += 0.07 + S2.unit * 0.8;
      rig.text(cx, 'at once', x0, y * k, { font: rig.font('sans', Math.round(S2.unit * k), { weight: 600 }), color: LOOK.ink });
      y += 0.08 + S2.unit * 0.2;
      for (const line of block.dateLines) { y += S2.date * 1.0; rig.text(cx, line, x0, y * k, { font: rig.font('mono', Math.round(S2.date * k), { weight: 500 }), color: LOOK.dim }); y += S2.date * 0.3; }
      y += 0.03;
      for (const line of block.lenLines) { y += S2.len * 1.0; rig.text(cx, line, x0, y * k, { font: rig.font('sans', Math.round(S2.len * k), { weight: 500 }), color: LOOK.ink }); y += S2.len * 0.25; }
    }
    for (const q of peaks) {
      const f = 0.15;
      const yc = Y((vOf(q.from) + vOf(q.to)) / 2);
      // Set against the bracket's heavy stretch, away from the bars: it names the band, not a bar.
      rig.text(cx, q.n + ' at once', (BRACKET - 0.08) * k, yc + f * 0.36 * k, { font: rig.font('sans', Math.round(f * k), { weight: 600 }), color: LOOK.accent, align: 'right' });
    }
  };
  const faceMat = inscribed(ctx, W, V, res, faceDraw, { ground: LOOK.ground, emissive: 0.7, wash: 0.02 });
  if (!night) {
    // By day the slab is out of the sun: its words light themselves a little, as the bars do.
    faceMat.roughness = 0.7;
    faceMat.emissiveMap = faceMat.map;
    faceMat.emissiveIntensity = 0.22;
  }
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

  // The bracket down the right edge: a lit line the length of the span with a tick at each end
  // turned toward the bars, and a heavier one along each peak.
  if (span) {
    const lit = rig.lit(p.role.violet, LOOK.bracket);
    const rr = GRAPH.r - 0.03;
    keep(lit, new THREE.Mesh(arcSlab(THREE, rr - 0.012, GRAPH.r, bOf(BRACKET - 0.014), bOf(BRACKET + 0.014), GRAPH.y0 + vOf(span.from), GRAPH.y0 + vOf(span.drawTo), 1), lit));
    for (const t of [span.from, span.drawTo]) keep(lit, new THREE.Mesh(arcSlab(THREE, rr - 0.012, GRAPH.r, bOf(BRACKET - 0.14), bOf(BRACKET + 0.014), GRAPH.y0 + vOf(t) - 0.012, GRAPH.y0 + vOf(t) + 0.012, 2), lit));
    for (const q of peaks) keep(lit, new THREE.Mesh(arcSlab(THREE, rr - 0.03, GRAPH.r, bOf(BRACKET - 0.03), bOf(BRACKET + 0.03), GRAPH.y0 + vOf(q.from), GRAPH.y0 + vOf(q.to), 1), lit));
  }

  // The bars: a block proud of the face, its sides in the bar's own tone, its face a canvas with its
  // label (or bare, the label above it), a violet ring round it that lights with it.
  const faceRes = Math.min(480, res * 1.5);
  const sideMat = new THREE.MeshStandardMaterial({ color: rig.color(LOOK.side), roughness: 0.6, metalness: night ? 0.2 : 0, envMapIntensity: 0.8 });
  const R0 = GRAPH.r - 0.075;
  for (const it of items) {
    const { c, col, v0, v1 } = it;
    const w = col.x1 - col.x0;
    const h = v1 - v0;
    const ba = bOf(col.x0);
    const bb = bOf(col.x1);
    // Each bar is a block of its own (sides, face, ring), so the one the page points at can come
    // forward off the slab, along the room's radius through its middle.
    const bar = new THREE.Group();
    const bm = ((ba + bb) / 2) * RAD;
    it.out3 = [-Math.sin(bm), 0, Math.cos(bm)];
    it.bar = bar;
    g.add(bar);
    bar.add(new THREE.Mesh(arcSlab(THREE, R0 + 0.002, GRAPH.r - 0.002, ba, bb, GRAPH.y0 + v0, GRAPH.y0 + v1), sideMat));
    const mat = new THREE.MeshStandardMaterial({ roughness: 0.78, metalness: 0, polygonOffset: true, polygonOffsetFactor: -2 });
    mat.map = rig.canvasTex(Math.max(8, Math.round(w * faceRes)), Math.max(8, Math.round(h * faceRes)), (cx, cw, ch) => {
      const grad = cx.createLinearGradient(0, 0, 0, ch);
      grad.addColorStop(0, LOOK.barTop);
      grad.addColorStop(Math.min(1, 0.6 / h), LOOK.bar);
      cx.fillStyle = grad;
      cx.fillRect(0, 0, cw, ch);
      cx.fillStyle = LOOK.edge;
      cx.fillRect(0, 0, cw, Math.max(2, Math.round(0.008 * faceRes)));
      if (it.L) paintLabel(cx, faceRes, it.L, SIZE.pad, SIZE.padV, LOOK.barInk, LOOK.barDim);
    });
    mat.emissive = new THREE.Color(1, 1, 1);
    if (night) rig.inkGlow(mat, { ground: LOOK.bar, hi: 0.9, wash: 0.45 });
    else mat.emissiveMap = mat.map;
    mat.emissiveIntensity = LOOK.rest;
    const face = new THREE.Mesh(arcFace(THREE, R0, ba, bb, GRAPH.y0 + v0, GRAPH.y0 + v1, 'in', Math.max(2, Math.ceil((bb - ba) / 1.2))), mat);
    face.userData.hit = { key: 'commit', value: c.hash };
    bar.add(face);
    const ringMat = rig.lit(p.role.violet, 0);
    const e = night ? 0.016 : 0.022;
    const rr = [R0 - 0.004, R0 + 0.01];
    const ring = [
      arcSlab(THREE, rr[0], rr[1], ba, bb, GRAPH.y0 + v1 - e, GRAPH.y0 + v1 + e, 2),
      arcSlab(THREE, rr[0], rr[1], ba, bb, GRAPH.y0 + v0 - e, GRAPH.y0 + v0 + e, 2),
      arcSlab(THREE, rr[0], rr[1], ba - e / GRAPH.r / RAD, ba + e / GRAPH.r / RAD, GRAPH.y0 + v0, GRAPH.y0 + v1, 1),
      arcSlab(THREE, rr[0], rr[1], bb - e / GRAPH.r / RAD, bb + e / GRAPH.r / RAD, GRAPH.y0 + v0, GRAPH.y0 + v1, 1),
    ].map((geo) => ({ geo }));
    bar.add(new THREE.Mesh(merged(THREE, ring), ringMat));
    Object.assign(it, { mat, ringMat, k: c.hash === head.hash ? 1 : 0, d: 0 });
  }

  for (const [material, parts] of buckets) g.add(new THREE.Mesh(merged(THREE, parts), material));

  // Lit by the page: the commit it points at, else HEAD. Staged while the page points at one
  // (stage-the-focus): that bar comes forward off the slab, FORWARD metres, and the rest step back
  // into the stone, their light and colour down by RECEDE. HEAD lit at rest stays on the face.
  const FORWARD = 0.09;
  const RECEDE = 0.6;
  const tint = rig.color(night ? '#ffffff' : rig.mix(p.role.violet, '#ffffff', 0.15));
  const white = new THREE.Color(1, 1, 1);
  const apply = (it) => {
    const dim = 1 - RECEDE * it.d;
    it.mat.emissiveIntensity = (LOOK.rest + (LOOK.lit - LOOK.rest) * it.k) * dim;
    it.mat.color.setScalar((LOOK.dark + (1 - LOOK.dark) * it.k) * (1 - 0.6 * RECEDE * it.d));
    if (!night) it.mat.color.lerp(tint, 0.85 * it.k);
    it.mat.emissive.copy(white).lerp(tint, it.k);
    it.ringMat.color.copy(rig.color(p.role.violet, LOOK.ring * it.k));
    it.bar.position.set(...it.out3.map((v) => v * FORWARD * it.f));
  };
  items.forEach((it) => { it.f = 0; apply(it); });
  const tween = ctx.tween ?? ((ms, step) => step(1));
  return {
    update(state) {
      const pointed = byHash[state?.commit] && state?.view !== 'education' ? state.commit : null;
      const want = pointed ?? head.hash;
      for (const it of items) {
        const to = { k: it.c.hash === want ? 1 : 0, f: it.c.hash === pointed ? 1 : 0, d: pointed && it.c.hash !== pointed ? 1 : 0 };
        const was = it.to ?? { k: it.k, f: it.f, d: it.d };
        if (to.k === was.k && to.f === was.f && to.d === was.d) continue;
        // From wherever the bar is now, so a pointer crossing the log turns each move round mid-way.
        const from = { k: it.k, f: it.f, d: it.d };
        it.to = to;
        it.stop?.();
        it.stop = tween(260, (t) => {
          for (const key of ['k', 'f', 'd']) it[key] = from[key] + (to[key] - from[key]) * t;
          apply(it);
        });
      }
    },
  };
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
    front.userData.docHideAlso = ['card'];                    // from the hero's pose they stand behind the card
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
