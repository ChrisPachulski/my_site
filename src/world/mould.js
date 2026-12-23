// Mouldings: a profile drawn as a line of points, and the ways to run it, along an arc of the wall, round a
// panel, along a course with its returns. Everything the room's order is cut from (order.js).
//
//   profile([o, y], ...moves)   o out from the face, y up it. A move is 'l' (straight), 'h' or 'v' (a quarter
//                               round that leaves flat or upright), or 'b' (a bead: a half round), then the
//                               point it ends on; for 'b', how far it stands out and the y it ends on
//   Stone                       an accumulator of triangles with their own normals and shade (pantheon.js Acc)
//   plane(m), drum(c), vault(m, ...)   surfaces: x along, y up, z out of the face
//   ring, course, frame, block, fill, flutes, disc   what is laid on them
//
// Each profile's shade is found once, by looking out from every point of it across the rest of the line: a
// corner under a corona comes out dark, a bead's crown bright.
import { THREE, bearing } from './rig.js';
import { Acc, at } from './pantheon.js';

const RAD = Math.PI / 180;
const R = 13;
const QUARTER = 2;                                                   // facets in a quarter round (their normals are smooth)

export function profile(start, ...moves) {
  let [o, y] = start;
  const segs = [];
  const line = (a, b) => {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const n = [(b[1] - a[1]) / l, (a[0] - b[0]) / l];
    segs.push([a, b, n, n]);
  };
  const quarter = (kind, a, b) => {
    const [dx, dy] = [b[0] - a[0], b[1] - a[1]];
    const p = (t) => (kind === 'h' ? [a[0] + dx * Math.sin(t), a[1] + dy * (1 - Math.cos(t))] : [a[0] + dx * (1 - Math.cos(t)), a[1] + dy * Math.sin(t)]);
    const n = (t) => {
      const d = kind === 'h' ? [dx * Math.cos(t), dy * Math.sin(t)] : [dx * Math.sin(t), dy * Math.cos(t)];
      const l = Math.hypot(...d) || 1;
      return [d[1] / l, -d[0] / l];
    };
    for (let i = 0; i < QUARTER; i += 1) {
      const [t0, t1] = [(i / QUARTER) * Math.PI / 2, ((i + 1) / QUARTER) * Math.PI / 2];
      segs.push([p(t0), p(t1), n(t0), n(t1)]);
    }
  };
  for (const [kind, x1, y1] of moves) {
    if (kind === 'b') {
      const mid = [o + x1, (y + y1) / 2];
      quarter('h', [o, y], mid);
      quarter('v', mid, [o, y1]);
      y = y1;
    } else {
      if (kind === 'l') line([o, y], [x1, y1]);
      else quarter(kind, [o, y], [x1, y1]);
      [o, y] = [x1, y1];
    }
  }
  return shade(segs);
}

// How open each end of each segment is, 0 to 1: rays over its own half of the plane that meet no other part.
function shade(segs) {
  const reach = 0.35;
  const open = (p, n) => {
    const a0 = Math.atan2(n[1], n[0]);
    const q = [p[0] + n[0] * 5e-4, p[1] + n[1] * 5e-4];
    let sum = 0;
    let all = 0;
    for (let i = 0; i < 16; i += 1) {
      const t = ((i + 0.5) / 16 - 0.5) * Math.PI;
      const w = Math.cos(t);
      const d = [Math.cos(a0 + t), Math.sin(a0 + t)];
      let near = reach;
      for (const [a, b] of segs) {
        const e = [b[0] - a[0], b[1] - a[1]];
        const det = d[0] * e[1] - d[1] * e[0];
        if (Math.abs(det) < 1e-12) continue;
        const f = [a[0] - q[0], a[1] - q[1]];
        const s = (f[0] * e[1] - f[1] * e[0]) / det;
        const u = (f[0] * d[1] - f[1] * d[0]) / det;
        if (s > 0 && s < near && u >= 0 && u <= 1) near = s;
      }
      sum += w * (near / reach) ** 0.6;
      all += w;
    }
    return 0.34 + 0.66 * (sum / all);
  };
  return segs.map(([a, b, na, nb]) => {
    const m = 0.12;                                                  // off the corner itself, along the segment
    const mixd = (t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    return [a, b, na, nb, open(mixd(m), na), open(mixd(1 - m), nb)];
  });
}

// The same line stretched: out by k, and up by h.
export const scaled = (segs, k, h = 1) => segs.map(([a, b, na, nb, ka, kb]) => {
  const n = (v) => { const l = Math.hypot(v[0] * h, v[1] * k) || 1; return [(v[0] * h) / l, (v[1] * k) / l]; };
  return [[a[0] * k, a[1] * h], [b[0] * k, b[1] * h], n(na), n(nb), ka, kb];
});

// A material for what is cut here. A moulding across the room is thinner than a pixel, and at such a triangle's
// edge the pixel's centre lies outside it: the shade and the normal, carried on past the corners, come out
// black or white, a row of dots along every line. Read at the part of the pixel that is covered, they do not.
export function fine(material) {
  const build = material.onBeforeCompile;
  const key = material.customProgramCacheKey() + '-fine';
  const chunks = ['color_pars_', 'normal_pars_'];
  material.onBeforeCompile = (shader, renderer) => {
    build.call(material, shader, renderer);
    for (const stage of ['vertex', 'fragment']) {
      for (const c of chunks) shader[stage + 'Shader'] = shader[stage + 'Shader'].replace('#include <' + c + stage + '>', () => THREE.ShaderChunk[c + stage].replaceAll('varying', 'centroid varying'));
    }
  };
  material.customProgramCacheKey = () => key;
  return material;
}

const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

export class Stone extends Acc {
  // A four-sided face with a normal and a shade at each corner, wound to face the way its normals do.
  face(p, n, k = [1, 1, 1, 1]) {
    const g = cross(add(p[2], mul(p[0], -1)), add(p[3], mul(p[1], -1)));
    const o = dot(g, n[0]) + dot(g, n[2]) < 0 ? [0, 3, 2, 1] : [0, 1, 2, 3];
    this.tri(p[o[0]], p[o[1]], p[o[2]], k[o[0]], k[o[1]], k[o[2]], [n[o[0]], n[o[1]], n[o[2]]]);
    this.tri(p[o[0]], p[o[2]], p[o[3]], k[o[0]], k[o[2]], k[o[3]], [n[o[0]], n[o[2]], n[o[3]]]);
  }
  // Another accumulator's faces, turned to each bearing and lifted.
  stamp(other, turns) {
    for (const [b, lift] of turns) {
      const [s, c] = [Math.sin(b * RAD), Math.cos(b * RAD)];
      for (const [from, to, up] of [[other.pos, this.pos, lift], [other.nor, this.nor, 0]]) {
        for (let i = 0; i < from.length; i += 3) to.push(c * from[i] - s * from[i + 2], from[i + 1] + up, s * from[i] + c * from[i + 2]);
      }
      for (const v of other.col) this.col.push(v);
    }
  }
  // A modelled part (a THREE geometry with normals and its baked shade) set down at m (turned, moved, scaled
  // evenly or nearly so: its normals are only turned).
  part(geo, m, gain = 1) {
    const { position: P, normal: N, color: C } = geo.attributes;
    const v = new THREE.Vector3();
    for (let i = 0; i < P.count; i += 1) {
      v.fromBufferAttribute(P, i).applyMatrix4(m);
      this.pos.push(v.x, v.y, v.z);
      v.fromBufferAttribute(N, i).transformDirection(m);
      this.nor.push(v.x, v.y, v.z);
      const c = Math.min(1, C.getX(i) * gain);
      this.col.push(c, c, c);
    }
  }
}

// ---- surfaces ----
// p(x, y, z) and n(x, nx, ny, nz) take a place and a direction on the surface to the room.

export function plane(m) {
  const v = new THREE.Vector3();
  return {
    flat: true,
    p: (x, y, z) => v.set(x, y, z).applyMatrix4(m).toArray(),
    n: (x, y, a, b, c) => v.set(a, b, c).transformDirection(m).toArray(),
  };
}
// The drum's inner face, x metres of arc from bearing c (to the right as the room sees it), z off the wall.
export function drum(c, r = R) {
  return {
    step: 0.65,
    p: (x, y, z) => at(c + x / r / RAD, r - z, y),
    n: (x, y, a, b, k) => { const [s, d] = bearing(c + x / r / RAD); return [-d * a - s * k, b, s * a - d * k]; },
  };
}
// A barrel over a local frame m: x along its axis (toward -z of m), y metres round the arc from its crown,
// z in from its face; rho its radius, top its crown's height.
export function vault(m, rho, top) {
  const base = plane(m);
  return {
    stepY: 0.42,
    p: (x, y, z) => { const a = y / rho; return base.p(Math.sin(a) * (rho - z), top - rho + Math.cos(a) * (rho - z), -x); },
    n: (x, y, a, b, k) => { const t = y / rho; return base.n(0, 0, Math.cos(t) * b - Math.sin(t) * k, -Math.sin(t) * b - Math.cos(t) * k, -a); },
  };
}

const cuts = (a, b, step) => {
  const n = step ? Math.max(1, Math.ceil(Math.abs(b - a) / step - 1e-6)) : 1;
  return Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n);
};

// ---- what is laid on them ----

// A profile round the drum, or a part of it: out from radius r, up from y (each a number or of the bearing).
export function ring(acc, segs, r, y, bs, k = 1) {
  const f = (v, b) => (typeof v === 'function' ? v(b) : v);
  for (let i = 0; i < bs.length - 1; i += 1) {
    const [a, b] = [bs[i], bs[i + 1]];
    const [[ax, az], [bx, bz]] = [bearing(a), bearing(b)];
    const [ra, rb, ya, yb] = [f(r, a), f(r, b), f(y, a), f(y, b)];
    for (const [p, q, np, nq, kp, kq] of segs) {
      const N = ([o, u]) => [[-ax * o, u, -az * o], [-bx * o, u, -bz * o]];
      const [n0, n1] = N(np);
      const [n3, n2] = N(nq);
      acc.face([at(a, ra - p[0], ya + p[1]), at(b, rb - p[0], yb + p[1]), at(b, rb - q[0], yb + q[1]), at(a, ra - q[0], ya + q[1])], [n0, n1, n2, n3], [kp * k, kp * k, kq * k, kq * k]);
    }
  }
}

// A profile along a surface from x0 to x1 standing on y, its face at z, returned to zb at both ends (ends:
// which of them, -1 and 1; miter: cut for a corner and not returned, where four courses make a post). cap(x, z)
// is a height nothing may pass (the stair over the education bay's lintel).
export function course(acc, S, segs, x0, x1, y, z, zb, { ends = [-1, 1], miter = false, step = S.step, cap, k = 1 } = {}) {
  const xs = cuts(x0, x1, step);
  const n = xs.length - 1;
  const has = (e) => miter || ends.includes(e);
  const P = (x, h, d) => S.p(x, cap ? Math.min(h, cap(x, d)) : h, d);
  for (const [p, q, np, nq, kp, kq] of segs) {
    const K = [kp * k, kp * k, kq * k, kq * k];
    for (let i = 0; i < n; i += 1) {
      const X = (j, o) => xs[j] + (j === 0 && has(-1) ? -o : j === n && has(1) ? o : 0);
      const [a, b] = [xs[i], xs[i + 1]];
      acc.face([P(X(i, p[0]), y + p[1], z + p[0]), P(X(i + 1, p[0]), y + p[1], z + p[0]), P(X(i + 1, q[0]), y + q[1], z + q[0]), P(X(i, q[0]), y + q[1], z + q[0])],
        [S.n(a, y, 0, np[1], np[0]), S.n(b, y, 0, np[1], np[0]), S.n(b, y, 0, nq[1], nq[0]), S.n(a, y, 0, nq[1], nq[0])], K);
    }
    for (const e of ends) {
      const x = e < 0 ? x0 : x1;
      const N = (v) => S.n(x, y, e * v[0], v[1], 0);
      acc.face([P(x + e * p[0], y + p[1], zb), P(x + e * p[0], y + p[1], z + p[0]), P(x + e * q[0], y + q[1], z + q[0]), P(x + e * q[0], y + q[1], zb)], [N(np), N(np), N(nq), N(nq)], [K[0] * 0.8, K[1], K[2], K[3] * 0.8]);
    }
  }
}

// A profile round a rectangle on a surface, mitred: o out of the face, y inward from the edge.
export function frame(acc, S, segs, x0, x1, y0, y1, z = 0, k = 1) {
  const sides = [[0, 1, x0, y0, x1, y0], [-1, 0, x1, y0, x1, y1], [0, -1, x1, y1, x0, y1], [1, 0, x0, y1, x0, y0]];
  const cx = (x0 + x1) / 2;
  const cy = (y0 + y1) / 2;
  for (const [dx, dy, ax, ay, bx, by] of sides) {
    const ts = cuts(0, 1, dx ? (S.stepY ?? 0) / (y1 - y0) : (S.step ?? 0) / (x1 - x0));
    for (const [p, q, np, nq, kp, kq] of segs) {
      const at2 = (t, u) => {
        const [sx0, sy0, sx1, sy1] = [Math.sign(cx - ax), Math.sign(cy - ay), Math.sign(cx - bx), Math.sign(cy - by)];
        const [px, py, qx, qy] = [ax + sx0 * u, ay + sy0 * u, bx + sx1 * u, by + sy1 * u];
        return [px + (qx - px) * t, py + (qy - py) * t];
      };
      for (let i = 0; i < ts.length - 1; i += 1) {
        const [c0, c1, c2, c3] = [at2(ts[i], p[1]), at2(ts[i + 1], p[1]), at2(ts[i + 1], q[1]), at2(ts[i], q[1])];
        const N = (c, v) => S.n(c[0], c[1], dx * v[1], dy * v[1], v[0]);
        acc.face([S.p(...c0, z + p[0]), S.p(...c1, z + p[0]), S.p(...c2, z + q[0]), S.p(...c3, z + q[0])], [N(c0, np), N(c1, np), N(c2, nq), N(c3, nq)], [kp * k, kp * k, kq * k, kq * k]);
      }
    }
  }
}

// A flat field on a surface. A shade for its foot and its head.
export function fill(acc, S, x0, x1, y0, y1, z, k0 = 1, k1 = k0) {
  const xs = cuts(x0, x1, S.step);
  const ys = cuts(y0, y1, S.stepY);
  const K = (y) => k0 + ((k1 - k0) * (y - y0)) / (y1 - y0);
  for (let i = 0; i < xs.length - 1; i += 1) {
    for (let j = 0; j < ys.length - 1; j += 1) {
      const c = [[xs[i], ys[j]], [xs[i + 1], ys[j]], [xs[i + 1], ys[j + 1]], [xs[i], ys[j + 1]]];
      acc.face(c.map(([x, y]) => S.p(x, y, z)), c.map(([x, y]) => S.n(x, y, 0, 0, 1)), c.map(([, y]) => K(y)));
    }
  }
}

// A block standing on a surface: its front, its two ends, and its top and underside where asked.
export function block(acc, S, x0, x1, y0, y1, z0, z1, faces = 'ends bottom top', k = 1) {
  const f = (pts, n, ks) => acc.face(pts.map((p) => S.p(...p)), pts.map((p) => S.n(p[0], p[1], ...n)), ks.map((v) => v * k));
  f([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], [0, 0, 1], [0.95, 0.95, 1, 1]);
  if (faces.includes('ends')) {
    f([[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], [-1, 0, 0], [0.6, 0.9, 0.95, 0.65]);
    f([[x1, y0, z0], [x1, y0, z1], [x1, y1, z1], [x1, y1, z0]], [1, 0, 0], [0.6, 0.9, 0.95, 0.65]);
  }
  if (faces.includes('bottom')) f([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], [0, -1, 0], [0.5, 0.5, 0.85, 0.85]);
  if (faces.includes('top')) f([[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]], [0, 1, 0], [0.75, 0.75, 1, 1]);
}

// A round moulding on a surface about (cx, cy), and the disc inside it: o out, y inward from radius r.
export function disc(acc, S, segs, cx, cy, r, z, field = null, n = 28) {
  const to = (a, q) => [cx + Math.sin(a) * q, cy + Math.cos(a) * q];
  for (let i = 0; i < n; i += 1) {
    const [a, b] = [(i / n) * Math.PI * 2, ((i + 1) / n) * Math.PI * 2];
    const N = (t, v) => S.n(...to(t, r), -Math.sin(t) * v[1], -Math.cos(t) * v[1], v[0]);
    for (const [p, q, np, nq, kp, kq] of segs) {
      acc.face([S.p(...to(a, r - p[1]), z + p[0]), S.p(...to(b, r - p[1]), z + p[0]), S.p(...to(b, r - q[1]), z + q[0]), S.p(...to(a, r - q[1]), z + q[0])], [N(a, np), N(b, np), N(b, nq), N(a, nq)], [kp, kp, kq, kq]);
    }
    if (field) {
      const last = segs[segs.length - 1][1];
      const e = r - last[1];
      const o = S.n(cx, cy, 0, 0, 1);
      const c = S.p(cx, cy, z + last[0]);
      field.tri(c, S.p(...to(b, e), z + last[0]), S.p(...to(a, e), z + last[0]), 1, 0.85, 0.85, [o, o, o]);
    }
  }
}

// A pilaster's face with its flutes: w wide about x = cx, y0 to y1, front at z; n flutes, each three times
// the fillet between them and closed at both ends in a half round. The lowest part is filled (cabled) to y2.
export function flutes(acc, S, cx, w, y0, y1, z, n = 7) {
  const e = w / (n * 4 + 1);
  const f = 3 * e;
  const M = 4;                                                       // facets across a flute
  const arc = Array.from({ length: M + 1 }, (_, i) => -Math.cos((i / M) * Math.PI));
  const lip = 0.035;
  const rows = [[0, 0], [0.12, 0.66], [0.5, 1]];                     // from its closed end: share of f/2 up, share of width and depth
  const [a, b] = [y0 + lip, y1 - lip];
  const ys = [...rows.map(([t, k]) => [a + t * f, k]), ...rows.map(([t, k]) => [b - t * f, k]).reverse()];
  const nz = S.n(cx, y0, 0, 0, 1);
  const flat = (x0, x1, h0, h1) => acc.face([S.p(x0, h0, z), S.p(x1, h0, z), S.p(x1, h1, z), S.p(x0, h1, z)], [nz, nz, nz, nz]);
  flat(cx - w / 2, cx + w / 2, y0, a);
  flat(cx - w / 2, cx + w / 2, b, y1);
  for (let i = 0; i <= n; i += 1) flat(cx - w / 2 + i * 4 * e, cx - w / 2 + i * 4 * e + e, a, b);
  for (let i = 0; i < n; i += 1) {
    const mid = cx - w / 2 + e + f / 2 + i * 4 * e;
    for (let j = 0; j < ys.length - 1; j += 1) {
      const [[h0, k0], [h1, k1]] = [ys[j], ys[j + 1]];
      for (const s of [-1, 1]) {                                     // the face left round a closing end
        if (k0 === k1) break;
        const g = [[mid + s * f / 2, h0], [mid + s * k0 * f / 2, h0], [mid + s * k1 * f / 2, h1], [mid + s * f / 2, h1]];
        acc.face(g.map(([x, y]) => S.p(x, y, z)), [nz, nz, nz, nz]);
      }
      for (let m = 0; m < M; m += 1) {
        const q = (c, h, k) => S.p(mid + c * k * f / 2, h, z - Math.sqrt(Math.max(0, 1 - c * c)) * k * f * 0.42);
        const N = (c) => S.n(mid, h0, -c, 0, Math.sqrt(Math.max(0.02, 1 - c * c)));
        const K = (c, k) => 1 - 0.42 * Math.sqrt(Math.max(0, 1 - c * c)) * k;
        const [c0, c1] = [arc[m], arc[m + 1]];
        acc.face([q(c0, h0, k0), q(c1, h0, k0), q(c1, h1, k1), q(c0, h1, k1)], [N(c0), N(c1), N(c1), N(c0)], [K(c0, k0), K(c1, k0), K(c1, k1), K(c0, k1)]);
      }
    }
  }
}

// A turned post: rings [radius, height] about a foot, five-sided and smooth.
export function turned(acc, foot, rings, sides = 5) {
  const [x, y, z] = foot;
  for (let j = 0; j < rings.length - 1; j += 1) {
    const [[r0, h0], [r1, h1]] = [rings[j], rings[j + 1]];
    const l = Math.hypot(h1 - h0, r1 - r0) || 1;
    for (let i = 0; i < sides; i += 1) {
      const c = [i, i + 1].map((k) => { const t = (k / sides) * Math.PI * 2; return [Math.cos(t), Math.sin(t)]; });
      const N = ([s, t]) => [(s * (h1 - h0)) / l, (r0 - r1) / l, (t * (h1 - h0)) / l];
      const P = ([s, t], r, h) => [x + s * r, y + h, z + t * r];
      acc.face([P(c[0], r0, h0), P(c[1], r0, h0), P(c[1], r1, h1), P(c[0], r1, h1)], [N(c[0]), N(c[1]), N(c[1]), N(c[0])]);
    }
  }
}

// A straight bar from a to b, w by h, side its width's direction.
export function rod(acc, a, b, w, h, side) {
  const d = add(b, mul(a, -1));
  const s = mul(side, 1 / Math.hypot(...side));
  const t = cross(s, d);
  const u = mul(t, 1 / Math.hypot(...t));
  const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => add(mul(s, (i * w) / 2), mul(u, (j * h) / 2)));
  for (let i = 0; i < 4; i += 1) {
    const [p, q] = [c[i], c[(i + 1) % 4]];
    const m = add(p, q);
    const n = mul(m, 1 / Math.hypot(...m));
    acc.face([add(a, p), add(a, q), add(b, q), add(b, p)], [n, n, n, n], [0.85, 0.85, 0.85, 0.85]);
  }
}
