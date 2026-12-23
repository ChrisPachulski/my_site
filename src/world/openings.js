// What stands in the room's openings and hangs under its gallery, past the mouldings order.js runs: the bronze windows
// in the slits with their glass and what is seen through it, the door's passage out to the town's porch, the gallery's
// underside, and the soft shade where a thing meets what it is set on. A chunk of its own, fetched with the carving.
//
//   openings()       what is made, as order.js's carve() lists it: [the shell's group, the material's key, a geometry, turns, off the path]
//   paints(mode)     the two materials that are only here: glass and shade
import { THREE, color, canvasTex } from './rig.js';
import { at } from './pantheon.js';
import { Stone, around, block, course, disc, drum, fill, frame, plane, profile, ring, rod, scaled } from './mould.js';
import { SUN } from './sky.js';
import { ROOM, galleryY, stairSoffit } from './shell.js';

const RAD = Math.PI / 180;
const R = ROOM.radius;
const eight = [0, 1, 2, 3, 4, 5, 6, 7];

// The profiles (mould.js: out, up or in, steps of 5 mm).
const STOP = profile('-4 0 l5 0 l5 3 h2 6 l0 7 l-8 7');              // the stone the window is set against
const SASH = profile('-3 0 l3 0 l3 3 h1 5 l-3 5');
const BEDMOULD = profile('0 -26 l2 -26 l2 -22 h7 -15 l8 -15 l8 -11 v15 -4 l15 0 l0 0');     // under the slab, along the wall
const RAIL = profile('0 0 l5 0 l5 2 h8 5 v5 8 l2 10 l2 14 l0 16');      // round a panel of the door's leaf
const JAMB = profile('0 0 l0 62 l3 62 l3 66 h6 70 l6 72 l0 72');
const STRIPE = profile('0 0 l3 0 l3 3 h0 6');
const STUD = profile('0 0 h4 3 v5 6');

// ---- the glass ----

// A day's country outside, met along the line of sight: sky and cloud, two ranges of hills, a line of trees 60 m off that
// slides over them as the visitor walks, and the grass between; at night only the dark of it, under the sky's own
// aurora. The panes stand each a little out of true. The colours are the town's as the door shows them, and the
// screen's own, as sky.js's are (no tone mapping).
const GLASS = `
varying vec3 vAt; varying vec3 vPane; uniform float night;
float h2(vec2 p) { vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float n2(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + 1.0), f.x), f.y); }
float f2(vec2 p) { return 0.55 * n2(p) + 0.29 * n2(p * 2.1 + 3.7) + 0.16 * n2(p * 4.3 + 9.1); }
void main() {
  vec2 cell = vec2(step(0.0, vPane.x), floor(vPane.y / vPane.z));
  vec2 in01 = vec2(fract(vPane.x / 0.138 + 1.0), fract(vPane.y / vPane.z));
  vec2 lean = vec2(h2(cell + 3.0), h2(cell + 17.0)) - 0.5;
  vec3 eye = normalize(vAt - cameraPosition);
  vec3 d = normalize(eye + 0.022 * vec3(lean.x * -eye.z, lean.y, lean.x * eye.x) + 0.006 * (n2(vPane.xy * vec2(23.0, 9.0)) - 0.5));
  float flat_ = max(length(d.xz), 1e-3);
  float az = atan(d.x, -d.z) * 6.0; float up = d.y / flat_;
  float px = fwidth(up) + 1e-4;
  // The sky: deeper overhead, cloud in long banks.
  vec2 q = vec2(az * 0.9, up * 5.0 / (0.35 + up));
  float cloud = smoothstep(0.44, 0.72, f2(q * vec2(0.8, 1.3) + 4.0)) * smoothstep(0.02, 0.22, up);
  vec3 sky = mix(vec3(0.60, 0.74, 0.88), vec3(0.22, 0.42, 0.72), smoothstep(0.0, 1.1, up));
  vec3 c = mix(sky, mix(vec3(0.66, 0.72, 0.80), vec3(0.93, 0.93, 0.91), f2(q * 2.3 + 1.0)), 0.88 * cloud);
  float dark = 0.0;
  float far = 0.105 + 0.10 * f2(vec2(az * 1.5, 1.0)) + 0.016 * n2(vec2(az * 14.0, 2.0));
  float k = smoothstep(far + px, far - px, up);
  c = mix(c, mix(vec3(0.34, 0.47, 0.64), vec3(0.24, 0.37, 0.54), f2(vec2(az * 9.0, up * 40.0 + az * 6.0))), k); dark = max(dark, k * 0.75);
  float hill = 0.035 + 0.085 * f2(vec2(az * 0.9 + 7.0, 5.0));
  k = smoothstep(hill + px, hill - px, up);
  c = mix(c, mix(vec3(0.16, 0.22, 0.10), vec3(0.36, 0.38, 0.19), f2(vec2(az * 26.0, up * 150.0))), k); dark = max(dark, k * 0.9);
  // The trees: where the line of sight is 60 m from the room's middle.
  float b = dot(vAt.xz, d.xz) / (flat_ * flat_);
  float s = -b + sqrt(max(b * b - (dot(vAt.xz, vAt.xz) - 3600.0) / (flat_ * flat_), 0.0));
  vec3 t = vAt + d * s;
  float round_ = atan(t.x, -t.z) * 60.0;
  float tree = 0.0; float lit = 0.0;
  for (int i = 0; i < 2; i++) {
    float wide = i == 0 ? 6.5 : 4.3;
    float id = floor(round_ / wide); float x = (fract(round_ / wide) - 0.5) * wide;
    float r = h2(vec2(id, float(i) + 2.0)); x -= (h2(vec2(id, 9.0)) - 0.5) * wide * 0.35;
    float tall = 3.0 + 8.0 * h2(vec2(id, float(i) + 5.0));
    float y = (t.y + 0.8) / tall;
    float ragged = 0.42 * (f2(vec2(round_, t.y) * 2.6) - 0.5) + 0.16 * (n2(vec2(round_, t.y) * 17.0) - 0.5);
    float half_ = r > 0.45 ? 0.13 * tall * pow(max(0.0, 1.0 - y), 0.55) * smoothstep(-0.05, 0.18, y)          // a cypress
      : 0.36 * tall * sqrt(max(0.0, 1.0 - pow((y - 0.78) / 0.22, 2.0))) + 0.022 * tall * step(y, 0.62);         // a stone pine
    float w = fwidth(round_) + 0.02;
    float on = r < 0.12 ? 0.0 : smoothstep(half_ + w, half_ - w, abs(x) + ragged * step(0.05, half_)) * step(y, 1.0);
    lit = mix(lit, clamp(0.42 + x / (0.4 * tall) + ragged * 2.4 + 0.5 * (y - 0.6), 0.0, 1.0), on); tree = max(tree, on);
  }
  // The grass, out to the trees and on past them.
  float down = d.y < -1e-3 ? (-0.8 - vAt.y) / d.y : 1e4;
  vec2 g = vAt.xz + d.xz * down;
  k = smoothstep(px, -px, up + 0.004);
  vec3 lawn = mix(vec3(0.27, 0.32, 0.14), vec3(0.47, 0.45, 0.25), f2(g * 0.22)) * (0.8 + 0.4 * mix(0.5, f2(g * vec2(1.9, 2.3)), exp(-down / 30.0)));
  c = mix(c, mix(lawn, vec3(0.45, 0.48, 0.34), smoothstep(20.0, 160.0, down)), k); dark = max(dark, k * 0.92);
  c = mix(c, mix(vec3(0.05, 0.085, 0.045), vec3(0.20, 0.25, 0.11), lit), tree * step(down, 1e5) * (down < s ? 0.0 : 1.0)); dark = max(dark, tree * 0.95);
  // Old glass: dust in the corners of a pane, a pale sheen aslant.
  vec2 e = min(in01, 1.0 - in01) * vec2(0.138, vPane.z);
  float dust = exp(-min(e.x, e.y) / 0.010);
  float sheen = pow(1.0 - abs(dot(eye, vec3(bearingOf().x, 0.0, bearingOf().y))), 3.0);
  c = mix(c, vec3(0.70, 0.67, 0.60), 0.30 * dust + 0.35 * sheen + 0.04 * h2(cell + 40.0));
  gl_FragColor = mix(vec4(c, 1.0), vec4(vec3(0.030, 0.022, 0.065) + vec3(0.05, 0.045, 0.09) * (0.5 * dust + sheen), min(1.0, dark + 0.30 * dust + 0.35 * sheen)), night);
  #include <colorspace_fragment>
}`;

export function paints(mode) {
  const dayTime = mode === 'day';
  // The shade under the furniture is drawn by the same kind of material (stations/_made.js contact): no program is added.
  const map = canvasTex(64, 64, (g, w, h) => {
    const px = g.createImageData(w, h);
    const soft = (v) => { const t = Math.min(1, (v < 0.5 ? v : 1 - v) * 2.6); return t * t * (3 - 2 * t); };
    for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) px.data[(y * w + x) * 4 + 3] = 255 * soft((x + 0.5) / w) * soft((y + 0.5) / h);
    g.putImageData(px, 0, 0);
  }, { mips: false });
  return {
    glass: new THREE.ShaderMaterial({
      uniforms: { night: { value: dayTime ? 0 : 1 } },
      vertexShader: 'attribute vec3 pane; varying vec3 vAt; varying vec3 vPane; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vAt = w.xyz; vPane = pane; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: GLASS.replaceAll('bearingOf()', 'normalize(vAt.xz)'),
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
      toneMapped: false,
      fog: false,
    }),
    shade: new THREE.MeshBasicMaterial({ map, color: color(dayTime ? '#2a1d0e' : '#000000'), transparent: true, opacity: dayTime ? 0.62 : 0.5, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }),
  };
}

// A surface in the lee of the sun: its normals less what of them looks to it. The passage lies past the edge of the sun's
// shadow map (lights.js), where nothing is in shade, though the town's porch stands over it. A floor's keep enough of their
// height that the stone is still laid flat on it (rig.js: over 0.7).
const FLAT = 0.83;
const lee = (S, share = 1) => ({ ...S, n: (...a) => {
  const n = S.n(...a);
  const k = share * Math.max(0, n[0] * SUN.x + n[1] * SUN.y + n[2] * SUN.z);
  const v = n.map((c, i) => c - k * SUN.getComponent(i));
  const l = Math.hypot(...v);
  return v.map((c) => c / l);
} });

// Quads that each show a part of the shade's soft picture: whole (u and v 0 to 1) a blot, half of it (v 0.5 to 0) a fall from an edge.
class Veil {
  constructor() { this.pos = []; this.uv = []; }
  get triangles() { return this.pos.length / 9; }
  quad(p, t) { for (const i of [0, 1, 2, 0, 2, 3]) { this.pos.push(...p[i]); this.uv.push(...t[i]); } }
  // On a surface (mould.js), x0..x1 by y0..y1, z off it.
  blot(S, x0, x1, y0, y1, z = 0.003) { this.quad([S.p(x0, y0, z), S.p(x1, y0, z), S.p(x1, y1, z), S.p(x0, y1, z)], [[0, 0], [1, 0], [1, 1], [0, 1]]); }
  geometry() {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    return geo;
  }
}

export function openings() {
  const made = [];
  const once = [[0, 0]];
  const make = (group, key, turns = once, s = new Stone()) => { made.push([group, key, s, turns, true]); return s; };
  const stand = (b, r, y, z = 0) => new THREE.Matrix4().makeRotationY(-b * RAD).setPosition(...at(b, r, y)).multiply(new THREE.Matrix4().makeTranslation(0, 0, z));

  // A slit's window: a stone stop in the reveal, a bronze frame against it, one upright bar and a cross bar every
  // 0.405 m, each fourth a heavy one let into the stone; the panes behind.
  {
    const piers = eight.map((i) => [45 * i, 0]);
    const { w, y0, y1 } = ROOM.slit;
    const [hw, foot, head] = [w / 2, y0 + 0.1, y1];
    const deep = -0.4;
    const stop = make('slits', 'stone', piers);
    const metal = make('slits', 'bronze', piers);
    const P = plane(stand(22.5, R, 0, deep));
    frame(stop, P, STOP, -hw, hw, foot, head);
    const [gw, g0, g1] = [hw - 0.028, foot + 0.028, head - 0.028];
    frame(metal, P, SASH, -gw - 0.008, gw + 0.008, g0 - 0.008, g1 + 0.008, -0.012);
    const side = P.n(0, 0, 1, 0, 0);
    rod(metal, P.p(0, g0, -0.012), P.p(0, g1, -0.012), 0.014, 0.022, side);
    const pitch = (g1 - g0) / 20;
    for (let k = 1; k < 20; k += 1) {
      const y = g0 + k * pitch;
      const heavy = k % 4 === 0;
      rod(metal, P.p(-gw, y, heavy ? -0.002 : -0.014), P.p(gw, y, heavy ? -0.002 : -0.014), heavy ? 0.026 : 0.012, heavy ? 0.024 : 0.018, [0, 1, 0]);
    }
    const pos = [];
    const pane = [];
    for (const [b] of piers) {
      const S = plane(stand(22.5 + b, R, 0, deep - 0.02));
      for (const [x, y] of [[-gw, g0], [gw, g0], [gw, g1], [-gw, g0], [gw, g1], [-gw, g1]]) { pos.push(...S.p(x, y, 0)); pane.push(x, y - g0 + 0.001, pitch); }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('pane', new THREE.Float32BufferAttribute(pane, 3));
    make('slits', 'glass', once, { triangles: 16, geometry: () => geo });
  }

  // Under the gallery. A bed mould along the wall beneath the slab and a band of darker marble below it, broken by the slits,
  // that the consoles stand out from; coloured fields in the slab's panels; the shade of the slab on the wall.
  {
    const G = ROOM.gallery;
    const c0 = 225;
    const under = (b) => galleryY(b) - G.thick;
    const veil = make('gallery', 'shade', once, new Veil());
    const span = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n);
    const fall = (bs, y, h, r) => bs.slice(1).forEach((b, i) => {
      const a = bs[i];
      veil.quad([at(a, r, y(a)), at(b, r, y(b)), at(b, r, y(b) - h), at(a, r, y(a) - h)], [[0.5, 0.5], [0.5, 0.5], [0.5, 0], [0.5, 0]]);
    });
    const climb = eight.slice(0, 6).map((i) => [45 * i, G.rise * i]);
    const mould = make('gallery', 'stone', climb);
    const field = make('gallery', 'inset', climb.slice(1));
    const edge = make('gallery', 'stone', climb.slice(1));
    field.tint = [0.72, 0.62, 0.58];
    const q = R * RAD;                                               // metres of wall to a degree
    const F = { p: (x, y, z) => at(x / q, R - z, under(x / q) + y), n: (x, y, u, v, k) => around(x / q, u, v, k), step: 0.42 };
    for (const [a, b] of [[13.4, 20.3], [24.7, 31.6]]) {                // from the attic's pier to the slit's case
      ring(mould, BEDMOULD, R, under, span(c0 + a, c0 + b, 4));
      const [x0, x1] = [(c0 + a) * q, (c0 + b) * q];
      frame(edge, F, STRIPE, x0, x1, -0.55, -0.12);
      fill(field, F, x0 + 0.03, x1 - 0.03, -0.52, -0.13, 0.006, 0.95, 0.55);
    }
    for (let i = 0; i < 7; i += 1) {
      const m = c0 + 45 * i;
      fall(span(m - 11, m + 11, 11), under, 0.62, R - 0.012);
      if (i < 6) for (const [a, b] of [[11, 20.3], [24.7, 34]]) fall(span(m + a, m + b, 5), (q) => under(q) - 0.1, 0.62, R - 0.012);
    }
    // Round each console, on the wall behind it and on the slab over it.
    for (let i = 0; i < 6; i += 1) for (const off of [15.5, 19, 26, 29.5]) {
      const b = c0 + 45 * i + off;
      const y = under(b);
      veil.blot(drum(b), -0.2, 0.2, y - 0.62, y + 0.2, 0.014);
      const S = { p: (x, r, z) => at(b + x / (r * RAD), r, under(b + x / (r * RAD)) - z) };
      veil.blot(S, -0.19, 0.19, 11.6, 13.7, 0.004);
    }
  }

  // The stair: each console's shade on the string.
  {
    const T = ROOM.stair;
    const arc = (T.to - T.from) / T.steps;
    const rise = ROOM.gallery.first / T.steps;
    const veil = make('stair', 'shade', once, new Veil());
    for (let k = 2; k < T.steps; k += 1) {
      const S = drum(T.from + k * arc, T.edge);
      const y = (k + 1) * rise - 0.06;
      if (y - 0.17 > stairSoffit(T.from + k * arc)) veil.blot(S, -0.05, 0.19, y - 0.165, y + 0.06, 0.002);
    }
  }

  // The door's passage, from the room's casing out to the porch: the room's own pale stone carried on as a jamb at either end,
  // and between them a pair of bronze leaves folded back, each two panels and a frieze in moulded rails with bosses at their
  // crossings; a soffit over them and a floor of the room's marbles. It stands in front of the town's own passage
  // (village/), clear of where a visitor walks (plan.js PASSAGE).
  {
    const { w, h, d } = ROOM.door;
    const z0 = Math.sqrt(R * R - (w / 2) ** 2) + d;                    // 15.76
    const z1 = 19.02;
    const X = 2.36;
    const stone = make('door', 'stone');
    const metal = make('door', 'bronze');
    const inset = make('door', 'inset');
    metal.tint = [1.5, 1.42, 1.3];                                   // rubbed by more hands than the rails
    const L = z1 - z0;
    const [a, b] = [0.42, L - 0.5];                                    // where the leaf lies
    for (const s of [-1, 1]) {
      const m = new THREE.Matrix4().makeRotationY(-s * Math.PI / 2).setPosition(s * X, 0, z0);
      const S = lee(plane(m));                                        // x runs to the porch on the east side, back from it on the west
      const E = (u, v) => (s > 0 ? [u, v] : [-v, -u]);
      for (const [u, v] of [[0, a], [b, L]]) {
        block(stone, S, ...E(u, v), 0, h, -0.3, 0.03, 'ends');
        frame(stone, S, STRIPE, ...E(u + 0.07, v - 0.07), 0.56, h - 0.24, 0.03);
        course(stone, S, scaled(JAMB, 1.2), ...E(u, v), 0, 0.03, -0.02, { step: 0 });
      }
      const [u0, u1] = E(a, b);
      fill(metal, S, u0, u1, 0, h, -0.03, 0.42);
      block(metal, S, u0 + 0.03, u1 - 0.03, 0.03, h - 0.05, -0.03, 0.03, 'ends top');
      const [c0, c1] = [u0 + 0.16, u1 - 0.16];
      const mid = (c0 + c1) / 2;
      for (const [x0, x1] of [[c0, mid - 0.06], [mid + 0.06, c1]]) {
        for (const [y0, y1] of [[0.2, 1.62], [1.78, 3.2], [3.36, 3.98]]) {
          frame(metal, S, RAIL, x0, x1, y0, y1, 0.03);
          fill(metal, S, x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, 0.034, 0.62, 0.72);
          if (y1 > 3.4) disc(metal, S, RAIL, (x0 + x1) / 2, (y0 + y1) / 2, 0.19, 0.034, metal, 20);
          else frame(metal, S, STRIPE, x0 + 0.15, x1 - 0.15, y0 + 0.15, y1 - 0.15, 0.034);
        }
      }
      for (const y of [0.12, 1.7, 3.28, 4.06]) for (const x of [c0 - 0.08, c0 + 0.27, mid - 0.33, mid, mid + 0.33, c1 - 0.27, c1 + 0.08]) disc(metal, S, STUD, x, y, 0.03, 0.03, null, 8);
    }
    // Overhead: three marble panels in stone, on the room's coffers' line.
    const C = lee(plane(new THREE.Matrix4().makeRotationX(Math.PI / 2).setPosition(0, h - 0.02, z0)));
    fill(stone, C, -w / 2 - 0.05, w / 2 + 0.05, 0.02, L, 0, 0.95);       // past the jambs, or a thread of sun comes down between
    for (let i = 0; i < 3; i += 1) {
      const [x0, x1] = [-X + 0.16 + i * 1.48, -X + 1.6 + i * 1.48];
      for (const [y0, y1] of [[0.18, 1.52], [1.66, 3.0]]) {
        frame(stone, C, RAIL, x0, x1, y0, y1);
        inset.tint = [1, 0.9, 0.84];
        fill(inset, C, x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, 0.004, 0.95);
      }
    }
    // Underfoot: a pale border round two dark slabs, either side of the line that runs out of the door.
    const F = lee(plane(new THREE.Matrix4().makeRotationX(-Math.PI / 2).setPosition(0, 0, z0)), FLAT);
    const pave = (acc, tint, x0, x1, y0, y1, z, k = 0.92) => { acc.tint = tint; fill(acc, F, x0, x1, -y1, -y0, z, k); };
    pave(stone, [0.8, 0.79, 0.78], -X, X, -0.01, L - 0.02, 0.002);
    for (const s of [-1, 1]) for (const [p, q] of [[0.14, 1.52], [1.66, 3.04]]) {
      const [x0, x1] = s < 0 ? [-2.2, -0.36] : [0.36, 2.2];
      pave(inset, [0.5, 0.45, 0.43], x0, x1, p, q, 0.004);
      pave(inset, [0.78, 0.74, 0.72], x0 + 0.12, x1 - 0.12, p + 0.12, q - 0.12, 0.006);
    }
    // The threshold, inside: the room's own slab, 60 mm up, inlaid in the same way.
    const D = lee(plane(new THREE.Matrix4().setPosition(0, 0, z0)), FLAT);
    block(stone, D, -w / 2 - 0.25, w / 2 + 0.25, 0, 0.06, -d - 0.55, 0, 'top');
    block(stone, lee(plane(new THREE.Matrix4().makeRotationY(Math.PI).setPosition(0, 0, z0 - d - 0.55))), -w / 2 - 0.25, w / 2 + 0.25, 0, 0.06, -0.3, 0, 'ends');
    for (const [p, q] of [[-0.34, -0.02], [-1.68, -0.62], [-2.86, -1.8]]) for (const s of [-1, 1]) {
      const [x0, x1] = s < 0 ? [-2.26, -0.4] : [0.4, 2.26];
      pave(inset, [0.5, 0.45, 0.43], x0, x1, p, q, 0.063);
      pave(inset, [1, 1, 1], x0 + 0.1, x1 - 0.1, p + 0.1, q - 0.1, 0.065);
    }
  }

  return made.filter(([, , s]) => s.triangles).map(([group, key, s, turns, off]) => [group, key, s.geometry(), turns, off]);
}
