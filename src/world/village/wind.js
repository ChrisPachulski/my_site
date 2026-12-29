// Cloth and the wind: which line a hanging thing is on (bundle.js writes it by the corner) and what moves it (material.js, in the vertex shader).
//
// One gust at a time comes down the street from the gate to the piazza and on to the Workshop, three metres a second, and what it meets it moves: the wash turns about its
// line, an awning fills between wall and rail, a stall's roof lifts, a banner swings off its wall with waves running down it. The shade, the shadows and the weave stay as they
// are when nothing blows, since those are baked or drawn by place. A visitor who asked for less motion has it all still (index.js, vlLift).
import { FINISH } from './finish.js';

const TO = [-0.25, -0.97];                                           // the way the wind goes, x and z: smoke goes much the same (material.js)

// Each line in the site's frame: its ends (x, z), their height, how deep it hangs, how much of the wind it gets; away, out: the way off the wall or the wood behind it, along x or as
// x and z, so that nothing on it swings the other way. The generators' own numbers: layout.py LINES, polish/walls.py WASHING (and polish/south/houses.py's own), polish/east/yards.py washing(), polish/west/backs.py drying(), backs_wall.py.
const line = (x0, z0, x1, z1, y0, sag, o = {}) => ({ x0, z0, x1, z1, y0: y0 - 0.45, sag, blown: 1, ...o });
export const LINES = [
  line(-4.77, 95.5, 4.77, 96.5, 6.6, 0.55), line(-4.78, 103.92, 4.78, 103.08, 7.1, 0.65), line(-4.79, 112.25, 4.79, 111.75, 6.6, 0.75), line(-4.8, 123.08, 4.8, 122.92, 7.1, 0.55), line(-4.8, 132.92, 4.8, 133.08, 6.6, 0.65),
  line(-4.07, 112.8, -4.07, 111.6, 5.98, 0.2, { away: 1, blown: 0.8 }), line(-4.07, 125.53, -4.07, 123.97, 5.98, 0.2, { away: 1, blown: 0.8 }), line(4.07, 103.88, 4.07, 105.43, 5.98, 0.2, { away: -1, blown: 0.8 }),
  line(-26.37, 64.35, -26.37, 60.38, 5.98, 0.2, { away: 1, blown: 0.8 }), line(-26.37, 45.85, -26.37, 41.88, 5.98, 0.2, { away: 1, blown: 0.8 }),
  line(26.37, 55.1, 26.37, 57.3, 5.98, 0.2, { away: -1, blown: 0.8 }), line(26.37, 73.3, 26.37, 75.63, 5.98, 0.2, { away: -1, blown: 0.8 }),
  line(41.6, 67.4, 41.6, 76.2, 3.34, 0.46, { prop: 0.56, blown: 0.7 }), line(44.2, 67.4, 44.2, 76.2, 3.34, 0.4, { blown: 0.7 }),
  ...[-45.25, -43.75].flatMap((x) => [line(x, 56.4, x, 60, 2, 0.16, { blown: 0.6 }), line(x, 60, x, 63.6, 2, 0.16, { blown: 0.6 })]),
  line(-38.82, 39.05, -38.82, 42.25, 2.16, 0.1, { away: -1, blown: 0.6 }),
  // The cloth on the builders' board (polish/west/yard_kit.py, 'y-canvas'): what of it lies on top is not under the line, and rests. The scaffold's hangs behind a brace, and is still.
  line(8.63, -26.77, 8.93, -26.77, 0.75, 0, { out: [0, 1], blown: 0.5 }),
].map((l) => {
  const long = Math.hypot(l.x1 - l.x0, l.z1 - l.z0);
  const [ax, az] = [(l.x1 - l.x0) / long, (l.z1 - l.z0) / long];
  const [ox, oz] = l.out ?? (l.away ? [l.away, 0] : TO);
  const side = Math.sign(-az * ox + ax * oz);                        // which of the two ways across it is downwind, or off what is behind it
  return { ...l, long, ax, az, dx: -az * side, dz: ax * side, turn: Math.atan2(ax * side, -az * side) };
});

// How far each corner of a cloth is from the nearest hem, in metres and at most FAR; size: how many metres its unit is. A hem is a side of a triangle that is no other
// triangle's, or one where the sheet turns over its own thin edge (tkit.thicken()). What is sewn on has hems of its own.
const FAR = 0.25;
const THIN = 0.014;
export function hems({ n, P: units, I }, size) {
  const P = units.map((v) => v * size);
  const at = new Map();
  const who = new Uint32Array(n);
  for (let i = 0; i < n; i += 1) {
    const key = Math.round(P[i * 3] * 1000) + ',' + Math.round(P[i * 3 + 1] * 1000) + ',' + Math.round(P[i * 3 + 2] * 1000);
    if (!at.has(key)) at.set(key, i);
    who[i] = at.get(key);
  }
  const less = (a, b) => [P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]];
  const sides = new Map();
  for (let i = 0; i < I.length; i += 3) {
    const t = [who[I[i]], who[I[i + 1]], who[I[i + 2]]];
    const [u, v] = [less(t[1], t[0]), less(t[2], t[0])];
    const way = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    const area = Math.hypot(...way);
    if (area < 1e-9) continue;
    const l = t.map((a, k) => Math.hypot(...less(a, t[(k + 1) % 3])));
    const strip = area / Math.max(...l) < THIN;
    for (let k = 0; k < 3; k += 1) {
      const [a, b] = [Math.min(t[k], t[(k + 1) % 3]), Math.max(t[k], t[(k + 1) % 3])];
      const key = a * n + b;
      const s = sides.get(key);
      if (!s) sides.set(key, { a, b, long: l[k], way: way.map((c) => c / area), strip, hem: true });
      else {                                                           // two triangles meet here: a hem if one is the thin edge and they stand square to each other
        s.hem = s.strip !== strip && l[k] > THIN && Math.abs(s.way[0] * way[0] + s.way[1] * way[1] + s.way[2] * way[2]) / area < 0.45;
      }
    }
  }
  const near = new Map();                                              // the hems by where they are and next to it, so that a corner asks only those about it
  const cell = (v) => Math.floor(v / FAR);
  for (const s of sides.values()) if (s.hem) {
    const u = less(s.b, s.a);
    const it = [P[s.a * 3], P[s.a * 3 + 1], P[s.a * 3 + 2], ...u, Math.max(1e-9, u[0] ** 2 + u[1] ** 2 + u[2] ** 2)];
    const p = [0, 1, 2].map((k) => cell(Math.min(P[s.a * 3 + k], P[s.b * 3 + k])) - 1);
    const q = [0, 1, 2].map((k) => cell(Math.max(P[s.a * 3 + k], P[s.b * 3 + k])) + 1);
    for (let x = p[0]; x <= q[0]; x += 1) for (let y = p[1]; y <= q[1]; y += 1) for (let z = p[2]; z <= q[2]; z += 1) {
      const key = x * 1e6 + y * 1e3 + z;
      if (!near.has(key)) near.set(key, []);
      near.get(key).push(it);
    }
  }
  const out = new Float32Array(n).fill(FAR);
  for (let i = 0; i < n; i += 1) {
    if (who[i] !== i) {
      out[i] = out[who[i]];
      continue;
    }
    const [px, py, pz] = [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]];
    let least = FAR * FAR;
    for (const [ax, ay, az, ux, uy, uz, uu] of near.get(cell(px) * 1e6 + cell(py) * 1e3 + cell(pz)) ?? []) {
      const [vx, vy, vz] = [px - ax, py - ay, pz - az];
      const t = Math.max(0, Math.min(1, (ux * vx + uy * vy + uz * vz) / uu));
      const d = (vx - t * ux) ** 2 + (vy - t * uy) ** 2 + (vz - t * uz) ** 2;
      if (d < least) least = d;
    }
    out[i] = Math.sqrt(least);
  }
  return out;
}

// A corner of hung cloth: [the way it swings, as an angle from x toward z; how far under its line it is, metres; how much of the wind it gets], or null.
export function hungAt(x, y, z) {
  let best = null;
  let near = 0.5;
  for (const l of LINES) {
    const [px, pz] = [x - l.x0, z - l.z0];
    const off = Math.abs(px * l.dx + pz * l.dz);
    const t = (px * l.ax + pz * l.az) / l.long;
    if (off > near || t < -0.06 || t > 1.06) continue;
    let sag = l.sag * 4 * t * (1 - t);
    if (l.prop) sag = Math.min(sag, 0.2 + 1.9 * Math.abs(t - l.prop));
    const below = l.y0 - sag - y;
    if (below < -0.3 || below > 2.4) continue;
    near = off;
    best = [l.turn, Math.max(0, below), l.blown];
  }
  return best;
}

const f = (v) => v.toFixed(2);
const STALLS = [[-15.4, 44.6], [-14.6, 65.4], [14.6, 66.4]];           // layout.py STALLS
// vlBlow(p, n): how far the wind has moved what rests at p, and n turned with it.
export const WIND = `
uniform float vlTime; uniform float vlLift;
float vlGust(vec2 p) {                                                  ${'' /* 0 to 1: a gust every fourteen seconds, no two as strong, and the air between them */}
  float along = dot(p, vec2(${f(-TO[0])}, ${f(-TO[1])}));
  float g = 0.5 + 0.5 * sin(0.450295 * vlTime + 0.1501 * along); float h = 0.5 + 0.5 * sin(0.178024 * vlTime + 0.0593 * along + 1.0);
  return 0.10 + 0.90 * g * g * g * (0.45 + 0.55 * h);
}
vec3 vlBlow(vec3 p, inout vec3 n) {
  vec3 to = vec3(0.0); bool cloth = abs(vlAux.z - ${FINISH.cloth}.0) < 0.5 || abs(vlAux.z - ${FINISH.sacking}.0) < 0.5; bool hung = abs(vlAux.z - ${FINISH.hung}.0) < 0.5;
  if (hung && vlOwn.w > 0.5) {
    vec3 off = vec3(cos(vlOwn.x * 0.001), 0.0, sin(vlOwn.x * 0.001)); float h = max(vlOwn.z * 0.001 - 0.03, 0.0); float much = vlOwn.w * 0.001 * vlLift;
    float along = dot(p.xz, vec2(-off.z, off.x)); float g = vlGust(p.xz);
    float a = much * (0.20 * g + (0.03 + 0.11 * g) * (0.65 * sin(2.6 * vlTime + 2.3 * along) + 0.35 * sin(3.9 * vlTime - 3.7 * along + 1.0)));      ${'' /* it turns about its line: how far, in radians */}
    float w = 7.0 * h + 4.0 * along - 6.5 * vlTime; float r = much * (0.004 + 0.020 * g) * min(2.0 * h, 1.0);      ${'' /* and waves run down it */}
    float lean = min(h, 0.8) * (0.034 * sin(3.3 * h + 2.6 * along) + 0.020 * sin(6.1 * h - 4.3 * along + 1.0));      ${'' /* and no fold falls straight: each wanders a little to its side, wind or none */}
    to = off * (h * a + r * sin(w)) + vec3(-off.z, 0.0, off.x) * lean; to.y = 0.5 * h * a * a;
    n += (a + 7.0 * r * cos(w)) * cross(cross(vec3(0.0, -1.0, 0.0), off), n);
  }
  float x = abs(p.x);
  if (p.y > 3.9 && p.y < 7.2 && x < 3.9 && p.z > 94.0 && p.z < 135.0) {      ${'' /* the street's lines themselves, with their pegs, and after hours their lamps */}
    float b = (1.0 - x * x / 15.21) * vlLift; float g = vlGust(p.xz);
    to += b * vec3(0.0, 0.018 * g * sin(2.3 * vlTime + p.z), -0.070 * g + 0.012 * g * sin(1.7 * vlTime + 2.0 * p.z));
  } else if (cloth && p.y > (x < 2.2 || x > 20.0 && x < 24.5 ? 1.9 : 2.3) && p.y < 3.85 && (x > 24.1 && x < 26.65 && p.z > 37.0 && p.z < 80.0 || x > 1.8 && x < 4.35 && p.z > 101.0 && p.z < 137.0)) {
    ${'' /* the shops' awnings (polish/fronts.py) and the street's: filled between wall and rail, a wave along them; what hangs from the rail swings */}
    float wall = x > 20.0 ? 26.6 : 4.3; float out_ = clamp((wall - x) / 2.24, 0.0, 1.0); float g = vlGust(p.xz) * vlLift; float full = sin(3.1416 * out_);
    float w = 3.4 * p.z + 4.6 * vlTime; to.y = full * (0.085 * g + (0.004 * vlLift + 0.014 * g) * sin(w));
    n.x += sign(p.x) * n.y * 0.12 * g * cos(3.1416 * out_); n.z -= n.y * 3.4 * full * (0.004 * vlLift + 0.014 * g) * cos(w);
    if (out_ > 0.985) { float h = clamp(2.49 - p.y, 0.0, 0.5); float a = 0.50 * g + 0.16 * (0.2 * vlLift + g) * sin(5.2 * vlTime + 4.0 * p.z); to.x -= sign(p.x) * h * a; n.y -= a * n.x * -sign(p.x) * step(0.001, h); }
  } else if (cloth && p.y > 1.75 && p.y < 3.6 && x > 12.0 && x < 18.0 && p.z > 42.0 && p.z < 69.0) {      ${'' /* the stalls' roofs lift off their frames and lie down again */}
    vec2 at = ${STALLS.slice(0, -1).map(([sx, sz]) => `distance(p.xz, vec2(${f(sx)}, ${f(sz)})) < 3.0 ? vec2(${f(sx)}, ${f(sz)}) : `).join('')}vec2(${STALLS.at(-1).map(f)});
    vec2 d = p.xz - at; float b = max(1.0 - dot(d, d) / 4.0, 0.0); float g = vlGust(p.xz) * vlLift; float w = 3.8 * (p.x + p.z) + 5.0 * vlTime;
    to.y = b * g * (0.045 + 0.016 * sin(w)); n.xz -= n.y * b * g * 0.055 * cos(w);
  } else if (p.z > 147.3 && p.z < 147.93 && x > 5.2 && x < 7.2 && p.y > 4.6 && p.y < 9.72) {      ${'' /* the gate's banners, and the gold on them (polish/south/gate.py) */}
    float h = 9.72 - p.y; float g = vlGust(p.xz) * vlLift; float a = 0.075 * g + 0.012 * vlLift * sin(1.1 * vlTime + p.x); float r = 0.0048 * h * (0.25 * vlLift + g);
    float w = 1.7 * h + 0.6 * p.x - 2.9 * vlTime; to.z = -h * a - r * (1.0 + sin(w)); to.y = 0.5 * h * a * a;
    n += (a + 1.7 * r * cos(w)) * vec3(0.0, -n.z, n.y);
  } else if (p.x > 38.4 && p.x < 39.05 && abs(p.z - 14.0) < 1.06 && p.y > 0.6 && p.y < 3.34 && (cloth || abs(vlAux.z - ${FINISH.bronze}.0) < 0.5)) {      ${'' /* the odeon's curtain (polish/east/scene.py), heavy: it fills between its rod and the cord that holds it back, and its skirt follows late */}
    float h = 3.34 - p.y; float g = vlGust(p.xz + vec2(0.0, 6.0)) * vlLift; float full = clamp(h / 1.42, 0.0, 1.0); float skirt = max(h - 1.42, 0.0);
    float a = 0.120 * g + 0.020 * vlLift * sin(0.8 * vlTime + 2.0 * p.z); float w = 1.9 * h + 1.5 * p.z - 1.3 * vlTime; float r = 0.024 * (0.2 * vlLift + g) * sin(3.1416 * full);
    to.x = 0.110 * g * sin(3.1416 * full) + r * sin(w) + skirt * a; n.y += n.x * (0.24 * g * cos(3.1416 * full) * step(h, 1.42) + 1.9 * r * cos(w) + a * step(1.42, h));
  }
  return to;
}`;
