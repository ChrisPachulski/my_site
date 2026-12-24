// Mouldings: a profile drawn as a line of points, and the ways to run it, along an arc of the wall, round a
// panel, along a course with its returns. Everything the room's order is cut from (order.js).
//
//   profile('o y l o y h o y')  in steps of 5 mm, o out from the face, y up it: where it starts, then moves. A move is
//                               l (straight), h or v (a quarter round that leaves flat or upright), or b (a
//                               bead: a half round), then the point it ends on; for b, how far it stands out
//                               and the y it ends on
//   Stone                       an accumulator of triangles with their own normals and shade (pantheon.js Acc)
//   plane(m), drum(c), along(S, ...), arch(S, ...), vault(A, r)   surfaces: x along, y up, z out of the face
//   ring, course, frame, block, fill, disc, rod   what is laid on them
//
// Each profile's shade is found once, by looking out from every point of it across the rest of the line: a
// corner under a corona comes out dark, a bead's crown bright.
import { THREE, bearing } from './rig.js';
import { Acc, at } from './pantheon.js';

const RAD = Math.PI / 180;
const R = 13;
const QUARTER = 2;                                                   // facets in a quarter round (their normals are smooth)

export function profile(text) {
  const [start, ...moves] = text.split(/ (?=[lhvb])/).map((s) => [s[0], ...s.replace(/[lhvb]/, '').split(' ').map((v) => v / 200)]);
  let [, o, y] = start;
  const segs = [];
  const line = (a, b) => {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const n = [(b[1] - a[1]) / l, (a[0] - b[0]) / l];
    segs.push([a, b, n, n]);
  };
  const quarter = (kind, a, b) => {
    const [dx, dy] = [b[0] - a[0], b[1] - a[1]];
    const turn = (s, c) => (kind === 'h' ? [dx * s, dy * c] : [dx * c, dy * s]);
    const p = (t) => { const [u, v] = turn(Math.sin(t), 1 - Math.cos(t)); return [a[0] + u, a[1] + v]; };
    const n = (t) => { const [u, v] = turn(Math.cos(t), Math.sin(t)); const l = Math.hypot(u, v) || 1; return [v / l, -u / l]; };
    for (let i = 0; i < QUARTER; i += 1) {
      const [t, w] = [(i / QUARTER) * Math.PI / 2, ((i + 1) / QUARTER) * Math.PI / 2];
      segs.push([p(t), p(w), n(t), n(w)]);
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
    for (let i = 0; i < 16; i += 1) {
      const t = ((i + 0.5) / 16 - 0.5) * Math.PI;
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
      sum += Math.cos(t) * (near / reach) ** 0.6;
    }
    return 0.12 + 0.88 * (sum / 10.2) ** 1.5;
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
export const fine = (material) => patched(material, 'fine', (shader) => {
  for (const stage of ['vertex', 'fragment']) {
    for (const c of ['color_pars_', 'normal_pars_']) shader[stage + 'Shader'] = shader[stage + 'Shader'].replace('#include <' + c + stage + '>', () => THREE.ShaderChunk[c + stage].replaceAll('varying', 'centroid varying'));
  }
  if (material.userData.uniforms && material.vertexColors && !('SB_SHADE' in material.defines)) shader.fragmentShader = shader.fragmentShader.replaceAll('vColor.rgb', 'fnShade').replace('#include <color_fragment>', SHADE).replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n' + FLATTER);
});
// The baked shade as pale stone wears it: light goes from face to face in a hollow, so it is never as dark as the share of the
// room it sees; and where a pixel takes in a whole moulding it is the moulding's middle tone, or every arris is a drawn line.
// (A tint as brown as the great cornice's dark bed is meant to be dark.)
const SHADE = `
vec3 fnShade = vColor.rgb; float fnFar;
{
  fnFar = smoothstep(0.004, 0.014, max(length(dFdx(vSbWorld)), length(dFdy(vSbWorld))));
  float k = max(fnShade.r, max(fnShade.g, fnShade.b));
  float to = k / (0.58 + 0.42 * min(k, 1.0));
  if (fnShade.r < 1.2 * fnShade.b) fnShade *= mix(to, max(to, 0.74), fnFar) / max(k, 1e-3);
}
diffuseColor.rgb *= fnShade;`;
// And from there its faces, thinner than a pixel, are lit nearly as the wall they stand on, for the same reason: what is laid on
// the drum and on a bay's walls turns to the wall's own way.
const FLATTER = `
if (sbLaid > 0.0 && fnFar > 0.0 && vSbWorld.y < 9.2) {
  vec3 q = vSbWorld; float r = length(q.xz); float yaw = floor(atan(q.x, -q.z) / 0.7853982 + 0.5) * 0.7853982;
  vec2 n = vec2(sin(yaw), -cos(yaw)); vec2 s = vec2(cos(yaw), sin(yaw)); float d = dot(q.xz, s);
  vec2 to = r < 13.02 ? -q.xz / r : abs(d) > 2.4 ? -sign(d) * s : -n;
  float on = r < 13.02 ? smoothstep(12.84, 12.88, r) : step(q.y, 4.1);
  normal = normalize(mix(normal, (viewMatrix * vec4(to.x, 0.0, to.y, 0.0)).xyz, 0.7 * fnFar * on));
}`;
// A material whose shader is changed once more, after what it does itself.
export function patched(material, name, change) {
  const build = material.onBeforeCompile;
  const key = material.customProgramCacheKey() + name;
  material.onBeforeCompile = (shader, renderer) => {
    build.call(material, shader, renderer);
    change(shader);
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
    const geo = other.geometry();
    for (const [b, lift] of turns) this.part(geo, new THREE.Matrix4().makeRotationY(-b * RAD).setPosition(0, lift, 0));
  }
  // A modelled part (a THREE geometry with normals and its baked shade) set down at m (turned, moved, scaled
  // evenly or nearly so: its normals are only turned).
  part(geo, m, gain = 1) {
    const { position: P, normal: N, color: C } = geo.attributes;
    const v = new THREE.Vector3();
    for (let q = 0; q < (geo.index ?? P).count; q += 1) {
      const i = geo.index ? geo.index.getX(q) : q;
      v.fromBufferAttribute(P, i).applyMatrix4(m);
      this.pos.push(v.x, v.y, v.z);
      v.fromBufferAttribute(N, i).transformDirection(m);
      this.nor.push(v.x, v.y, v.z);
      for (const k of [0, 1, 2]) this.col.push(C ? C.getComponent(i, k) * gain : 1);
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
// A direction on a face that looks to the room's axis, at a bearing: along it, up it, out of it.
export const around = (b, u, v, w) => { const [s, c] = bearing(b); return [-c * u - s * w, v, s * u - c * w]; };
// The drum's inner face, x metres of arc from bearing c (to the right as the room sees it), z off the wall.
export function drum(c, r = R) {
  return {
    step: 0.65,
    p: (x, y, z) => at(c + x / r / RAD, r - z, y),
    n: (x, y, a, b, k) => around(c + x / r / RAD, a, b, k),
  };
}
// A line drawn on a surface: path(t, u) is its point at t, u in from it, and into(t) which way in is.
export const along = (S, path, into) => ({
  p: (t, u, o) => S.p(...path(t, u), o),
  n: (t, _, a, v, w) => { const [dx, dy] = into(t); return S.n(...path(t, 0), dx * v - dy * a, dy * v + dx * a, w); },
});
// A circle about (cx, cy): t its angle from the top.
export const arch = (S, cx, cy, r) => along(S, (t, u) => [cx + Math.sin(t) * (r - u), cy + Math.cos(t) * (r - u)], (t) => [-Math.sin(t), -Math.cos(t)]);
// The barrel over such an arch, running back from it: x along its axis, y round the arc from its crown.
export const vault = (A, r) => ({ stepY: 0.42, p: (x, y, z) => A.p(y / r, z, -x), n: (x, y, a, b, k) => A.n(y / r, 0, b, k, -a) });

const cuts = (a, b, step) => {
  const n = step ? Math.max(1, Math.ceil(Math.abs(b - a) / step - 1e-6)) : 1;
  return Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n);
};

// ---- what is laid on them ----

// A profile round the drum, or a part of it: out from radius r, up from y (each a number or of the bearing).
export function ring(acc, segs, r, y, bs) {
  const f = (v, b) => (typeof v === 'function' ? v(b) : v);
  const S = { p: (b, u, o) => at(b, f(r, b) - o, f(y, b) + u), n: (b, _, u, v, w) => around(b, u, v, w) };
  course(acc, S, segs, 0, 0, 0, 0, 0, { ends: [], xs: bs });
}

// A profile along a surface from x0 to x1 standing on y, its face at z, returned to zb at both ends (ends:
// which of them, -1 and 1). cap(x, z) is a height nothing may pass (the stair over the education bay's lintel).
export function course(acc, S, segs, x0, x1, y, z, zb, { ends = [-1, 1], step = S.step, cap, xs = cuts(x0, x1, step) } = {}) {
  const n = xs.length - 1;
  const has = (e) => ends.includes(e);
  const out = (o) => Math.max(0, o);                                 // what lies behind the face is not returned
  const P = (x, h, d) => S.p(x, cap ? Math.min(h, cap(x, d)) : h, d);
  for (const [p, q, np, nq, kp, kq] of segs) {
    const K = [kp, kp, kq, kq];
    for (let i = 0; i < n; i += 1) {
      const X = (j, o) => xs[j] + (j === 0 && has(-1) ? -out(o) : j === n && has(1) ? out(o) : 0);
      const [a, b] = [xs[i], xs[i + 1]];
      acc.face([P(X(i, p[0]), y + p[1], z + p[0]), P(X(i + 1, p[0]), y + p[1], z + p[0]), P(X(i + 1, q[0]), y + q[1], z + q[0]), P(X(i, q[0]), y + q[1], z + q[0])],
        [S.n(a, y, 0, np[1], np[0]), S.n(b, y, 0, np[1], np[0]), S.n(b, y, 0, nq[1], nq[0]), S.n(a, y, 0, nq[1], nq[0])], K);
    }
    if (p[1] !== q[1] || out(p[0]) !== out(q[0])) for (const e of ends) {
      const x = e < 0 ? x0 : x1;
      const N = (v) => S.n(x, y, e * v[0], v[1], 0);
      acc.face([P(x + e * out(p[0]), y + p[1], zb), P(x + e * out(p[0]), y + p[1], z + p[0]), P(x + e * out(q[0]), y + q[1], z + q[0]), P(x + e * out(q[0]), y + q[1], zb)], [N(np), N(np), N(nq), N(nq)], [K[0] * 0.8, K[1], K[2], K[3] * 0.8]);
    }
  }
}

// A profile round a rectangle on a surface, mitred: o out of the face, y inward from the edge.
export function frame(acc, S, segs, x0, x1, y0, y1, z = 0) {
  const c = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
  const inn = [[1, 1], [-1, 1], [-1, -1], [1, -1]];
  c.forEach((a, i) => {
    const j = (i + 1) % 4;
    const to = (t, u) => [0, 1].map((k) => a[k] + inn[i][k] * u + (c[j][k] + inn[j][k] * u - a[k] - inn[i][k] * u) * t);
    const side = [[0, 1], [-1, 0], [0, -1], [1, 0]][i];
    const whole = acc.tint;
    acc.tint = whole.map((v) => v * [1, 0.95, 0.985, 0.965][i]);     // four lengths, mitred: no two of one tone
    course(acc, along(S, to, () => side), segs, 0, 1, 0, z, 0, { ends: [], step: i % 2 ? (S.stepY ?? 0) / (y1 - y0) : (S.step ?? 0) / (x1 - x0) });
    acc.tint = whole;
  });
}

// A flat field on a surface. A shade for its foot and its head.
const flat = (o0, y0, o1, y1, n, k0, k1 = k0) => [[o0, y0], [o1, y1], n, n, k0, k1];
export const fill = (acc, S, x0, x1, y0, y1, z, k0 = 1, k1 = k0) => course(acc, S, [flat(0, 0, 0, y1 - y0, [1, 0], k0, k1)], x0, x1, y0, z, 0, { ends: [] });

// A block standing on a surface: its front, its two ends, and its top and underside where asked.
export function block(acc, S, x0, x1, y0, y1, z0, z1, faces = 'ends bottom top') {
  const [h, d] = [y1 - y0, z0 - z1];
  const segs = [flat(0, 0, 0, h, [1, 0], 0.95, 1)];
  if (faces.includes('bottom')) segs.push(flat(d, 0, 0, 0, [0, -1], 0.5, 0.85));
  if (faces.includes('top')) segs.push(flat(0, h, d, h, [0, 1], 1, 0.75));
  course(acc, S, segs, x0, x1, y0, z1, z0, { ends: faces.includes('ends') ? [-1, 1] : [], step: 0 });
}

// A round moulding on a surface about (cx, cy), and the disc inside it: o out, y inward from radius r.
export function disc(acc, S, segs, cx, cy, r, z, field = null, n = 28) {
  const A = arch(S, cx, cy, r);
  const run = (on, line) => course(on, A, line, 0, Math.PI * 2, 0, z, 0, { ends: [], step: (Math.PI * 2) / n });
  run(acc, segs);
  const [o, u] = segs[segs.length - 1][1];
  if (field) run(field, [flat(o, u, o, r, [1, 0], 0.85, 1)]);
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
