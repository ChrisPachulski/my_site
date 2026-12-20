// The pantheon's order: the room's architecture drawn as crisp stepped planes, after the
// Pantheon in Rome but with no curve in any profile, no moulding and no ornament. buildShell()
// calls these; each piece is built in world space into an accumulator (one mesh, one draw call
// per material) with ambient occlusion baked into vertex colours, so recesses read by day where
// the sun does not reach.
//
//   Acc                      triangle accumulator: quad(), tri(), mesh(material)
//   DOME                     the coffered dome's layout: rings, cells, steps
//   cofferedDome(acc)        five rings of 32 stepped coffers and the plain bands between
//   domeSection()            the dome's inner profile through a coffer column, [r, y] pairs
//   collar(acc)              the stepped oculus collar
//   arcBlock(acc, ...)       an annular stone block against the wall: cornice, plinths, frames
//   boxIn(acc, m, ...)       a box in a local frame (portal pilasters, lintels, reveals)
//   friezeTexture(...)       the inscription band, one 45 degree segment
//   LINTELS                  the bay labels, from the site's own section labels
import { THREE, bearing, canvasTex, font } from './rig.js';

const RAD = Math.PI / 180;
export const at = (b, r, y) => { const [x, z] = bearing(b); return [x * r, y, z * r]; };

export class Acc {
  constructor() { this.pos = []; this.col = []; }
  tri(a, b, c, ka = 1, kb = ka, kc = ka) {
    this.pos.push(...a, ...b, ...c);
    this.col.push(ka, ka, ka, kb, kb, kb, kc, kc, kc);
  }
  quad(a, b, c, d, k = [1, 1, 1, 1]) {
    this.tri(a, b, c, k[0], k[1], k[2]);
    this.tri(a, c, d, k[0], k[2], k[3]);
  }
  get triangles() { return this.pos.length / 9; }
  mesh(material, name) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3));
    geo.computeVertexNormals();                        // non-indexed: one flat normal per face
    const mesh = new THREE.Mesh(geo, material);
    mesh.name = name;
    return mesh;
  }
}

// ---- the dome ----

// The dome's inner face is a quarter ellipse from the springing (r 13, y 10) to the oculus
// (r 3.2, y 17). Arc length s runs up it from the springing.
const R = 13;
const SPRING = 10;
const OCULUS = { r: 3.2, y: 17 };
const B_AXIS = (OCULUS.y - SPRING) / Math.sqrt(1 - (OCULUS.r / R) ** 2);
const N_TAB = 4000;
const TAB = [];
{
  let s = 0;
  for (let i = 0; i <= N_TAB; i += 1) {
    const r = R - ((R - OCULUS.r) * i) / N_TAB;
    const y = SPRING + B_AXIS * Math.sqrt(Math.max(0, 1 - (r / R) ** 2));
    if (i > 0) s += Math.hypot(r - TAB[i - 1].r, y - TAB[i - 1].y);
    TAB.push({ r, y, s });
  }
}
export const domeY = (r) => SPRING + B_AXIS * Math.sqrt(Math.max(0, 1 - (r / R) ** 2));
function atS(q) {
  let lo = 0;
  let hi = N_TAB;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (TAB[m].s < q) lo = m; else hi = m; }
  const a = TAB[lo];
  const b = TAB[hi];
  const t = (q - a.s) / (b.s - a.s || 1);
  return { r: a.r + (b.r - a.r) * t, y: a.y + (b.y - a.y) * t };
}
const sAtY = (y) => TAB.find((t) => t.y >= y).s;
const sAtR = (r) => TAB.find((t) => t.r <= r).s;
// The inward normal of the profile at s, as (dr, dy): toward the axis and down.
function inward(s) {
  const { r, y } = atS(s);
  const nr = r / (R * R);
  const ny = (y - SPRING) / (B_AXIS * B_AXIS);
  const l = Math.hypot(nr, ny);
  return [-nr / l, -ny / l];
}
const surf = (s, b) => { const { r, y } = atS(s); return at(b, r, y); };

// Five rings of 32 coffers (four to a bay, on the room's eight-fold plan), each ring as tall as
// its coffers are wide times K, so they shrink toward the oculus as the Pantheon's do; a plain
// band at the springing (behind the cornice) and a wider plain band below the collar.
export const DOME = (() => {
  const s0 = sAtY(10.75);
  const collarR = 4.4;
  const sTop = sAtR(collarR) - 1.25;
  const rows = (k) => {
    const out = [];
    let a = s0;
    for (let i = 0; i < 5; i += 1) {
      let h = 1;
      for (let it = 0; it < 24; it += 1) h = (k * 2 * Math.PI * atS(a + h / 2).r) / 32;
      out.push([a, a + h]);
      a += h;
    }
    return out;
  };
  let lo = 0.3;
  let hi = 2;
  for (let it = 0; it < 50; it += 1) { const k = (lo + hi) / 2; if (rows(k)[4][1] > sTop) hi = k; else lo = k; }
  return { per: 32, rows: rows((lo + hi) / 2), k: (lo + hi) / 2, collarR, sCollar: sAtR(collarR), steps: 4 };
})();

// One coffer's layout in its cell's (u, v) square, v up the dome: the field margins (the ribs
// and bands between coffers), then each step's inset. The insets are larger at the foot than at
// the head, as the Pantheon shifts its steps so they read square from the floor.
const FIELD = { u: 0.09, vb: 0.085, vt: 0.075 };
const STEP = { u: 0.062, vb: 0.07, vt: 0.04, depth: 0.045 };
function cofferRects() {
  const out = [];
  for (let j = 0; j < DOME.steps; j += 1) out.push([FIELD.u + STEP.u * j, 1 - FIELD.u - STEP.u * j, FIELD.vb + STEP.vb * j, 1 - FIELD.vt - STEP.vt * j]);
  return out;
}

export function cofferedDome(acc) {
  const d = 360 / DOME.per;
  const rects = cofferRects();
  for (const [sa, sb] of DOME.rows) {
    const sm = (sa + sb) / 2;
    const [ir, iy] = inward(sm);
    const w = (2 * Math.PI * atS(sm).r) / DOME.per;
    const dd = STEP.depth * w;
    for (let k = 0; k < DOME.per; k += 1) {
      const bA = k * d - d / 2;
      const bB = bA + d;
      const bm = k * d;
      const c00 = surf(sa, bA);
      const c10 = surf(sa, bB);
      const c01 = surf(sb, bA);
      const c11 = surf(sb, bB);
      const [nx, nz] = bearing(bm);
      const n = [nx * -ir, -iy, nz * -ir];               // outward: the coffer's depth runs this way
      const P = (u, v, depth) => {
        const p = [0, 1, 2].map((i) => (c00[i] * (1 - u) + c10[i] * u) * (1 - v) + (c01[i] * (1 - u) + c11[i] * u) * v);
        return [p[0] + n[0] * depth, p[1] + n[1] * depth, p[2] + n[2] * depth];
      };
      // A rectangle's four corners, counter-clockwise from its foot left.
      const corners = ([u0, u1, v0, v1], depth) => [P(u0, v0, depth), P(u1, v0, depth), P(u1, v1, depth), P(u0, v1, depth)];
      const ring = (outer, inner, ko, ki) => {
        for (let e = 0; e < 4; e += 1) {
          const f = (e + 1) % 4;
          acc.quad(outer[e], outer[f], inner[f], inner[e], [ko, ko, ki, ki]);
        }
      };
      // The field round the coffer, flush with the dome's face.
      ring(corners([0, 1, 0, 1], 0), corners(rects[0], 0), 1, 1);
      for (let j = 0; j < rects.length; j += 1) {
        const top = 1 - 0.08 * j;
        const foot = 1 - 0.08 * (j + 1);
        // The riser: this step's rectangle carried one step deeper; its deep edge is a concave
        // corner and darker.
        ring(corners(rects[j], j * dd), corners(rects[j], (j + 1) * dd), top, foot * 0.78);
        if (j + 1 < rects.length) ring(corners(rects[j], (j + 1) * dd), corners(rects[j + 1], (j + 1) * dd), foot * 0.8, foot);
      }
      const last = corners(rects[rects.length - 1], rects.length * dd);
      const kp = (1 - 0.08 * rects.length) * 0.86;
      acc.quad(last[0], last[1], last[2], last[3], [kp, kp, kp, kp]);
    }
  }
  // The plain bands: from the springing to the first ring, from the last ring to the collar.
  const band = (s0, s1, rows) => {
    for (let i = 0; i < rows; i += 1) {
      const a = s0 + ((s1 - s0) * i) / rows;
      const b = s0 + ((s1 - s0) * (i + 1)) / rows;
      for (let k = 0; k < DOME.per; k += 1) {
        const bA = k * d - d / 2;
        acc.quad(surf(a, bA), surf(a, bA + d), surf(b, bA + d), surf(b, bA));
      }
    }
  };
  band(0, DOME.rows[0][0], 4);
  band(DOME.rows[4][1], DOME.sCollar, 6);
}

// The dome's inner profile cut through a coffer column (bearing 0), as [r, y] from the
// springing to the collar: the stepped coffers in section, for the section board's poche.
export function domeSection() {
  const out = [];
  const rects = cofferRects();
  const push = (s, depth) => { const { r, y } = atS(s); const [ir, iy] = inward(s); out.push([r - ir * depth, y - iy * depth]); };
  push(0, 0);
  for (const [sa, sb] of DOME.rows) {
    const w = (2 * Math.PI * atS((sa + sb) / 2).r) / DOME.per;
    const dd = STEP.depth * w;
    const sv = (v) => sa + (sb - sa) * v;
    push(sa, 0);
    for (let j = 0; j < rects.length; j += 1) { push(sv(rects[j][2]), j * dd); push(sv(rects[j][2]), (j + 1) * dd); }
    for (let j = rects.length - 1; j >= 0; j -= 1) { push(sv(rects[j][3]), (j + 1) * dd); push(sv(rects[j][3]), j * dd); }
    push(sb, 0);
  }
  push(DOME.sCollar, 0);
  return out;
}

// The dome's outer face for the section's poche: the smooth profile offset outward by a thickness
// running from tFoot at the springing to tTop at the collar, as [r, y] from the collar down.
export function domeOuter(tFoot, tTop, rEnd) {
  const out = [];
  const sEnd = sAtR(rEnd);
  for (let i = 0; i <= 64; i += 1) {
    const s = (sEnd * i) / 64;
    const f = s / sEnd;
    const t = tFoot + (tTop - tFoot) * f;
    const { r, y } = atS(s);
    const [ir, iy] = inward(s);
    out.push([r - ir * t, y - iy * t]);
  }
  return out.reverse();
}

// The oculus collar: a ring stepped down twice below the dome's face, the throat open to the sky.
export const COLLAR = { r: [3.2, 3.75, 4.4], y: [16.35, 16.55], top: 17.6 };
export function collar(acc) {
  const seg = 128;
  const [r0, r1, r2] = COLLAR.r;
  const [ya, yb] = COLLAR.y;
  const y2 = domeY(r2);
  for (let i = 0; i < seg; i += 1) {
    const b0 = (i / seg) * 360;
    const b1 = ((i + 1) / seg) * 360;
    // Outer step: its face from the dome down to yb, its soffit in to r1.
    acc.quad(at(b0, r2, y2), at(b1, r2, y2), at(b1, r2, yb), at(b0, r2, yb), [0.8, 0.8, 1, 1]);
    acc.quad(at(b0, r2, yb), at(b1, r2, yb), at(b1, r1, yb), at(b0, r1, yb), [1, 1, 0.9, 0.9]);
    // Inner step: its face down to ya, its soffit in to the throat.
    acc.quad(at(b0, r1, yb), at(b1, r1, yb), at(b1, r1, ya), at(b0, r1, ya), [0.85, 0.85, 1, 1]);
    acc.quad(at(b0, r1, ya), at(b1, r1, ya), at(b1, r0, ya), at(b0, r0, ya));
    // The throat, up to the roof.
    acc.quad(at(b0, r0, ya), at(b1, r0, ya), at(b1, r0, COLLAR.top), at(b0, r0, COLLAR.top), [1, 1, 0.8, 0.8]);
    acc.quad(at(b0, r0, COLLAR.top), at(b1, r0, COLLAR.top), at(b1, r2 + 0.6, COLLAR.top), at(b0, r2 + 0.6, COLLAR.top));
  }
}

// ---- blocks ----

// An annular block against the wall: inner face at r0, the wall at r1, bearings b0..b1, heights
// y0..y1. faces: any of 'inner', 'top', 'bottom', 'ends', 'outer'. The corner it makes with the
// wall is darker.
export function arcBlock(acc, r0, r1, b0, b1, y0, y1, faces = 'inner top bottom ends') {
  const n = Math.max(1, Math.ceil((b1 - b0) / 1.5));
  const has = (f) => faces.includes(f);
  for (let i = 0; i < n; i += 1) {
    const a = b0 + ((b1 - b0) * i) / n;
    const b = b0 + ((b1 - b0) * (i + 1)) / n;
    if (has('inner')) acc.quad(at(a, r0, y0), at(b, r0, y0), at(b, r0, y1), at(a, r0, y1), [0.88, 0.88, 1, 1]);
    if (has('outer')) acc.quad(at(b, r1, y0), at(a, r1, y0), at(a, r1, y1), at(b, r1, y1), [0.8, 0.8, 0.9, 0.9]);
    if (has('top')) acc.quad(at(a, r0, y1), at(b, r0, y1), at(b, r1, y1), at(a, r1, y1), [1, 1, 0.82, 0.82]);
    if (has('bottom')) acc.quad(at(a, r1, y0), at(b, r1, y0), at(b, r0, y0), at(a, r0, y0), [0.7, 0.7, 0.85, 0.85]);
  }
  if (has('ends')) {
    acc.quad(at(b0, r1, y0), at(b0, r0, y0), at(b0, r0, y1), at(b0, r1, y1), [0.8, 0.9, 0.95, 0.85]);
    acc.quad(at(b1, r0, y0), at(b1, r1, y0), at(b1, r1, y1), at(b1, r0, y1), [0.9, 0.8, 0.85, 0.95]);
  }
}

// A box in a local frame m (Matrix4): x0..x1, y0..y1, z0..z1, +z toward the room. skip lists
// faces not to draw ('back', 'bottom', ...). Its back face is against the wall: the corners
// there are darker, and so is the foot.
const V = new THREE.Vector3();
export function boxIn(acc, m, x0, x1, y0, y1, z0, z1, skip = 'back') {
  const p = (x, y, z) => V.set(x, y, z).applyMatrix4(m).toArray();
  const k = (y, z) => (z === z0 ? 0.8 : 1) * (y === y0 ? 0.9 : 1);
  const face = (name, pts) => { if (!skip.includes(name)) acc.quad(...pts.map((q) => p(...q)), pts.map((q) => k(q[1], q[2]))); };
  face('front', [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]]);
  face('back', [[x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]]);
  face('top', [[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]]);
  face('bottom', [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]]);
  face('left', [[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]]);
  face('right', [[x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]]);
}

// A sharp wedge bracket under the gallery at bearing b: a right triangle in the radial plane,
// its back against the wall, its top under the slab, thickness t along the wall.
export function wedge(acc, b, rIn, yTop, drop, t) {
  const [tx, tz] = [Math.cos(b * RAD), Math.sin(b * RAD)];
  const p = (r, y, o) => { const q = at(b, r, y); return [q[0] + tx * o, q[1], q[2] + tz * o]; };
  for (const o of [-t / 2, t / 2]) acc.tri(p(R, yTop, o), p(rIn, yTop, o), p(R, yTop - drop, o), 0.95, 1, 0.75);
  acc.quad(p(rIn, yTop, -t / 2), p(rIn, yTop, t / 2), p(R, yTop - drop, t / 2), p(R, yTop - drop, -t / 2), [1, 1, 0.75, 0.75]);
}

// ---- inscriptions ----

// The site's own section labels (src/components: AboutSkills.jsx, Sections.jsx), cut on each
// bay's lintel. The engine's section is the featured case study and has no number; the
// education bay belongs to the Resume section.
export const LINTELS = {
  about: '01 / ABOUT',
  skills: '02 / SKILLS',
  projects: '03 / CASE STUDIES',
  engine: 'FEATURED',
  education: '04 / RESUME',
  writing: '05 / WRITING',
  contact: '06 / CONTACT',
};

// Letters cut into stone: a light lip along each letter's lower edge, the cut itself darker.
export function cutText(g, text, x, y, px, ink, lip, o = {}) {
  g.font = font('mono', px, { weight: o.weight ?? 500 });
  g.textAlign = o.align ?? 'center';
  g.textBaseline = 'middle';
  if ('letterSpacing' in g) g.letterSpacing = Math.round(px * (o.track ?? 0.16)) + 'px';
  const maxWidth = o.maxWidth ?? g.canvas.width;
  g.fillStyle = lip;
  g.fillText(text, x, y + Math.max(1, px * 0.035), maxWidth);
  g.fillStyle = ink;
  g.fillText(text, x, y, maxWidth);
}

// One 45 degree segment of the frieze band (length metres by height metres): the stone ground,
// the inscription centred on it, a quiet point at each end where segments meet.
export function friezeTexture(text, length, height, ground, ink, lip) {
  const ppm = 400;
  return canvasTex(Math.round(length * ppm), Math.round(height * ppm), (g, w, h) => {
    g.fillStyle = ground;
    g.fillRect(0, 0, w, h);
    cutText(g, text, w / 2, h / 2, Math.round(h * 0.52), ink, lip, { track: 0.22, maxWidth: w - h });
    for (const x of [0, w]) { g.fillStyle = ink; g.fillRect(x - h * 0.04, h / 2 - h * 0.04, h * 0.08, h * 0.08); }
  });
}

// A band of the wall's face at radius r with u running with the bearing, seen from the room.
export function bandGeometry(r, b0, b1, y0, y1, seg = 48) {
  const pos = [];
  const uv = [];
  const nor = [];
  const idx = [];
  for (let i = 0; i <= seg; i += 1) {
    const b = b0 + ((b1 - b0) * i) / seg;
    const [x, z] = bearing(b);
    for (const [y, v] of [[y0, 0], [y1, 1]]) { pos.push(x * r, y, z * r); uv.push(i / seg, v); nor.push(-x, 0, -z); }
    if (i < seg) { const a = i * 2; idx.push(a, a + 2, a + 3, a, a + 3, a + 1); }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setIndex(idx);
  return geo;
}
