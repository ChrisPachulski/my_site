// Builds public/world/models/openings.glb: what stands in the room's openings and hangs under its gallery, past what src/world/order.js
// runs itself. The bronze windows in the slits and their reveals, the door's reveal and the passage past it out to the town's porch, the
// gallery's bed mould and dark band, the soft shade where a thing meets what it is set on. It is drawn with the room's own tools
// (src/world/mould.js, shell.js), which it loads through Vite, so nothing of it is code the page has to fetch.
//
//   node scripts/build-world-models.mjs room/openings      [--out FILE]
//
// One mesh a node, named <the shell's group>-<the material's key>-<the turns it is set at> (src/world/openings.js reads the names). Places are
// in 16 bits over the mesh's own box, normals in 8. The shade is in 8 with GAIN taken out of it, since a tint may be over 1; a shade
// or glass mesh has its place on the picture there instead (u, v).
import { writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const flag = process.argv.indexOf('--out');
const OUT = flag > 0 ? process.argv[flag + 1] : path.join(ROOT, 'public', 'world', 'models', 'openings.glb');
const GAIN = 1.6;

const server = await createServer({ root: ROOT, logLevel: 'error', appType: 'custom', server: { middlewareMode: true, hmr: false, ws: false, watch: null }, optimizeDeps: { noDiscovery: true, include: [] } });
const [{ THREE }, { at }, mould, { ROOM, galleryY, stairSoffit }, { SUN }] = await Promise.all(['rig', 'pantheon', 'mould', 'shell', 'sky'].map((name) => server.ssrLoadModule('/src/world/' + name + '.js')));
const { Stone, around, block, course, disc, drum, fill, frame, plane, profile, ring, rod, scaled } = mould;

const RAD = Math.PI / 180;
const R = ROOM.radius;
const eight = [0, 1, 2, 3, 4, 5, 6, 7];
const SETS = { piers: eight.map((i) => [45 * i, 0]) };
const PLAIN = [1, 1, 1];
const GREY = [0.76, 0.74, 0.79];                                       // as order.js has these two
const ROSE = [0.93, 0.85, 0.8];
const PORPHYRY = [0.6, 0.45, 0.42];
const PALE = [1.44, 1.48, 1.58];                                      // the passage floor's stones, over what the shade takes
const DEEP = [0.72, 0.62, 0.58];

// The profiles (mould.js: out, up or in, steps of 5 mm).
const STOP = profile('-4 0 l5 0 l5 3 h2 6 l0 7 l-8 7');              // the stone the window is set against
const SASH = profile('-3 0 l3 0 l3 3 h1 5 l-3 5');
const BEDMOULD = profile('0 -26 l2 -26 l2 -22 h7 -15 l8 -15 l8 -11 v15 -4 l15 0 l0 0');     // under the slab, along the wall
const RAIL = profile('0 0 l5 0 l5 2 l8 5 l5 8 l2 10 l2 14 l0 16');      // round a panel of the door's leaf
const JAMB = profile('0 0 l0 62 l3 62 l3 66 h6 70 l6 72 l0 72');
const STRIPE = profile('0 0 l3 0 l3 3 h0 6');
const SOFFIT = profile('0 0 l8 0 l8 9 l6 9 l6 13 h1 21 l1 26');         // the rails of the panels under the gallery: 40 mm down from the slab
const STUD = profile('0 0 l5 5');
const PEDESTAL = profile('24 0 l24 19 l22 20 b2 24 v19 27 h16 32 l16 66 l17 67 h22 73 l23 74 l23 80 l20 84 l-20 84');              // these three as order.js has them
const PLINTH = profile('24 0 l24 19 l22 20 b2 24 v19 27 l0 27');
const PANEL = profile('0 0 l4 0 l4 3 h7 7 v4 11 l3 11 l3 13 h1 16 l1 18');
const CASING = profile('80 0 l80 8 h74 14 l74 16 l52 16 v47 24 l-4 24');

const made = new Map();
const make = (...name) => { const key = name.join('-'); if (!made.has(key)) made.set(key, new Stone()); return made.get(key); };
const m4 = (x, y, z, yaw = 0) => new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z);
const stand = (b, r, y, z = 0) => m4(...at(b, r, y), -b * RAD).multiply(m4(0, 0, z));

// A quad that shows part of a picture: whole (u and v 0 to 1) a blot of shade, half of it (v 0.5 to 0) a fall from an edge.
const veil = (acc, p, uv) => { for (const i of [0, 1, 2, 0, 2, 3]) { acc.pos.push(...p[i]); acc.nor.push(0, 1, 0); acc.col.push(...uv[i], 0); } };
const blot = (acc, S, x0, x1, y0, y1, z) => veil(acc, [S.p(x0, y0, z), S.p(x1, y0, z), S.p(x1, y1, z), S.p(x0, y1, z)], [[0, 0], [1, 0], [1, 1], [0, 1]]);

// A surface in the lee of the sun: its normals less what of them looks to it. The passage lies past the edge of the sun's
// shadow map (lights.js), where nothing is in shade, though the town's porch stands over it.
const lee = (S) => ({ ...S, n: (...a) => {
  const n = S.n(...a);
  const k = Math.max(0, n[0] * SUN.x + n[1] * SUN.y + n[2] * SUN.z);
  const v = n.map((c, i) => c - k * SUN.getComponent(i));
  const l = Math.hypot(...v);
  return v.map((c) => c / l);
} });

// The slits' reveals: deep, so the wall reads thick, their sill falling to the room. A flange at the back of each side keeps the
// light from coming round it.
{
  const reveal = new Stone();
  const { w, y0, y1, depth: d } = ROOM.slit;
  const [s, f] = [w / 2, 0.4];
  const rows = [y0, y0 + 0.1, y0 + 0.4, y0 + 1.2, y1 - 0.6, y1];
  const near = [0.5, 0.62, 0.86, 1, 0.92, 0.6];                     // up a side: dark at the sill and under the head
  const cols = [[-0.02, 1], [-0.2, 0.86], [-0.4, 0.5], [-0.41, 0.9], [-d, 0.8]];   // and in from the face to the window; past it the day's own light
  for (const e of [-1, 1]) {
    for (let i = 0; i < 5; i += 1) for (let j = 0; j < 4; j += 1) {
      const [[za, ka], [zb, kb]] = [cols[j], cols[j + 1]];
      const q = [[e * s, rows[i], za], [e * s, rows[i], zb], [e * s, rows[i + 1], zb], [e * s, rows[i + 1], za]];
      const k = [near[i] * ka, near[i] * kb, near[i + 1] * kb, near[i + 1] * ka];
      reveal.quad(...(e < 0 ? q : q.reverse()), e < 0 ? k : k.reverse());
    }
    reveal.quad([e * s, y0 - f, -d], [e * (s + f), y0 - f, -d], [e * (s + f), y1 + f, -d], [e * s, y1 + f, -d]);
  }
  reveal.quad([-s, y0, -0.02], [s, y0, -0.02], [s, y0 + 0.1, -0.4], [-s, y0 + 0.1, -0.4], [1, 1, 0.6, 0.6]);
  reveal.quad([-s, y0 + 0.1, -0.4], [s, y0 + 0.1, -0.4], [s, y0 + 0.02, -d], [-s, y0 + 0.02, -d]);
  reveal.quad([-s, y1, -d], [s, y1, -d], [s, y1, -0.02], [-s, y1, -0.02], [0.8, 0.8, 0.6, 0.6]);
  for (const [a, b] of [[y0 - f, y0 + 0.02], [y1, y1 + f]]) reveal.quad([-s, a, -d], [s, a, -d], [s, b, -d], [-s, b, -d]);
  make('slits', 'reveal', 'piers').part(reveal.geometry(), stand(22.5, R, 0));
}
// A slit's window: a stone stop in the reveal, a bronze frame against it, one upright bar and a cross bar every
// 0.405 m, each fourth a heavy one let into the stone; the panes behind.
{
  const piers = SETS.piers;
  const { w, y0, y1 } = ROOM.slit;
  const [hw, foot, head] = [w / 2, y0 + 0.1, y1];
  const deep = -0.4;
  const stop = make('slits', 'stone', 'piers');
  const metal = make('slits', 'bronze', 'piers');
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
  const glass = make('slits', 'glass', 'once');                         // the pane's two corners in its shade's red and green
  for (const [b] of piers) {
    const S = plane(stand(22.5 + b, R, 0, deep - 0.02));
    veil(glass, [[-gw, g0], [gw, g0], [gw, g1], [-gw, g1]].map(([x, y]) => S.p(x, y, 0)), [[0, 0], [1, 0], [1, 1], [0, 1]]);
  }
}

// The stair's foot: a plate where the bronze handrail goes into the newel, and a block for the string to stand on.
{
  const T = ROOM.stair;
  const newel = T.from - 0.62;                                       // as order.js has it, and the rail's height there
  const m = stand(newel, T.edge + 0.06, 0).multiply(m4(0.095, 0, 0, Math.PI / 2));
  const y = (-0.12 / (T.to - T.from) + 1 / T.steps) * ROOM.gallery.first + 0.885;
  const metal = make('rail', 'bronze', 'once');
  block(metal, plane(m), -0.058, 0.058, y - 0.105, y + 0.105, 0, 0.026);              // proud of the newel's panel
  for (const a of [-0.044, 0.044]) for (const b of [-0.088, 0.088]) disc(metal, plane(m), profile('0 0 l1 2'), a, y + b, 0.01, 0.026, null, 6);
  course(make('stair', 'stone', 'once'), drum(T.from, T.edge), scaled(PEDESTAL, 0.34, 0.35), -0.02, 0.44, 0, 0, -0.02);
}

// Under the gallery. A bed mould along the wall beneath the slab and a band of darker marble below it, broken by the slits,
// that the consoles stand out from; coloured fields in the slab's panels; the shade of the slab on the wall.
{
  const G = ROOM.gallery;
  const c0 = 225;
  const under = (b) => galleryY(b) - G.thick;
  const dark = make('gallery', 'shade', 'once');
  const span = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n);
  const fall = (bs, y, h, r) => bs.slice(1).forEach((b, i) => {
    const a = bs[i];
    veil(dark, [at(a, r, y(a)), at(b, r, y(b)), at(b, r, y(b) - h), at(a, r, y(a) - h)], [[0.5, 0.5], [0.5, 0.5], [0.5, 0], [0.5, 0]]);
  });
  const mould = make('gallery', 'stone', 'climb');
  // The slab's panels: three under a landing, five under the ramp after it.
  const M = 11.9 * RAD;
  const slab = { step: 0.65, p: (x, y, z) => at(x / M, y, under(x / M) - z), n: (x, y, u, v, w) => around(x / M, u, -w, -v) };
  for (const [a, b, r] of [[-9.4, -3.4, 11.02], [-3, 3, 11.02], [3.4, 9.4, 11.02], [12, 14.9, 11.62], [15.9, 18.5, 11.62], [19.5, 25.5, 11.62], [26.5, 29.1, 11.62], [30.1, 33, 11.62]]) {
    const set = b < 11 ? 'all' : 'climb';
    const panel = make('gallery', 'inset', set);
    frame(make('gallery', 'stone', set), slab, SOFFIT, (c0 + a) * M, (c0 + b) * M, r, 12.8);
    panel.tint = b < 11 ? GREY : ROSE;
    fill(panel, slab, (c0 + a) * M + 0.13, (c0 + b) * M - 0.13, r + 0.13, 12.67, 0.004, 0.95, 0.5);
  }
  const field = make('gallery', 'inset', 'later');
  const edge = make('gallery', 'stone', 'later');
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
    blot(dark, drum(b), -0.2, 0.2, y - 0.62, y + 0.2, 0.014);
    const S = { p: (x, r, z) => at(b + x / (r * RAD), r, under(b + x / (r * RAD)) - z) };
    blot(dark, S, -0.19, 0.19, 11.6, 13.7, 0.004);
  }
}

// The string course's frieze is a dark stone, let in: one band round the room between the bays' labels.
{
  const dark = make('order', 'inset', 'once');
  dark.tint = PORPHYRY;
  const q = R * RAD;
  const [end, slit] = [Math.asin(3.08 / R) / RAD + 0.3, (ROOM.slit.w / 2 + 0.2) / q + 0.2];
  for (const [t] of SETS.piers) for (const [a, b] of [[end - 22.5, -slit], [slit, 22.5 - end]]) fill(dark, drum(22.5 + t), a * q, b * q, 4.34, 4.47, 0.0145, 0.9, 0.7);
}

// The stair: each console's shade on the string, and its tread's end, which laps the string by as much as the console stands out.
{
  const T = ROOM.stair;
  const arc = (T.to - T.from) / T.steps;
  const rise = ROOM.gallery.first / T.steps;
  const dark = make('stair', 'shade', 'once');
  const flight = make('stair', 'stone', 'once');
  for (let k = 0; k < T.steps; k += 1) {
    const b = T.from + k * arc;
    const lap = (r, h) => [at(b, r, (k + 1) * rise + h), at(b + arc, r, (k + 1) * rise + h)];
    flight.quad(...lap(T.edge - 0.032, 0), ...lap(T.edge + 0.002, 0).reverse());
    flight.quad(...lap(T.edge - 0.032, -0.06), ...lap(T.edge + 0.002, -0.06).reverse(), [0.6, 0.6, 0.3, 0.3]);
  }
  for (let k = 2; k < T.steps; k += 1) {
    const S = drum(T.from + k * arc, T.edge);
    const y = (k + 1) * rise - 0.06;
    if (y - 0.17 > stairSoffit(T.from + k * arc)) blot(dark, S, -0.05, 0.19, y - 0.165, y + 0.06, 0.002);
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
  const stone = make('door', 'stone', 'once');
  const metal = make('door', 'bronze', 'once');
  const inset = make('door', 'inset', 'once');
  const [slab, letIn] = [make('door', 'sill', 'once'), make('door', 'sillInset', 'once')];
  // The reveal inside it: panels under roundels, a skirting, and at its far end a casing of marble round one of bronze, its foot
  // under the slab.
  const m = m4(0, 0, z0 - d, Math.PI);
  for (const [s, q] of [[-1, m4(-w / 2, 0, 0, Math.PI / 2)], [1, m4(w / 2, 0, 0, -Math.PI / 2)]]) {
    const W = plane(m.clone().multiply(q));
    const X = (a, b) => (s < 0 ? [a, b] : [-b, -a]);
    fill(stone, W, ...X(-0.298, d), 0, h, 0, 0.78, 0.9);
    course(stone, W, scaled(PEDESTAL, 0.32), ...X(0.077, d - 0.395), 0, 0, 0);
    course(stone, W, scaled(PLINTH, 0.32), ...X(-0.28, 0.077), 0, 0, 0, { ends: [s] });                   // its base goes on to the pilaster's
    for (const [a, b] of [[0.42, 1.42], [1.56, 2.56]]) {
      const [x0, x1] = X(a, b);
      frame(stone, W, PANEL, x0, x1, 0.64, 2.5);
      fill(inset, W, x0 + 0.088, x1 - 0.088, 0.728, 2.412, 0.006, 0.9);
      frame(stone, W, PANEL, x0, x1, 2.64, h - 0.16);
      inset.tint = GREY;
      disc(stone, W, PANEL, (x0 + x1) / 2, (2.64 + h - 0.16) / 2, 0.4, 0.006, inset, 20);
      inset.tint = PLAIN;
    }
  }
  const end = plane(m.clone().multiply(m4(0, 0, -d)));
  frame(stone, end, CASING, -w / 2, w / 2, -0.3, h);
  frame(metal, end, scaled(CASING, 0.4, 1.35), -w / 2, w / 2, -0.3, h);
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
        if (y1 > 3.4) disc(metal, S, RAIL, (x0 + x1) / 2, (y0 + y1) / 2, 0.19, 0.034, metal, 16);
        else frame(metal, S, STRIPE, x0 + 0.15, x1 - 0.15, y0 + 0.15, y1 - 0.15, 0.034);
      }
    }
    for (const y of [0.12, 1.7, 3.28, 4.06]) for (const x of [c0 - 0.08, c0 + 0.27, mid - 0.33, mid, mid + 0.33, c1 - 0.27, c1 + 0.08]) disc(metal, S, STUD, x, y, 0.03, 0.03, null, 6);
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
  const F = lee(plane(new THREE.Matrix4().makeRotationX(-Math.PI / 2).setPosition(0, 0, z0)));
  // A floor's face looks up with a normal that looks down: out of the sun, and its stone still laid flat (rig.js goes by how
  // upright a normal is).
  const down = [-0.12, -0.92, -0.37];
  const pave = (acc, tint, x0, x1, y0, y1, z, k = 1) => {
    acc.tint = tint;
    const c = [[x0, y0], [x0, y1], [x1, y1], [x1, y0]].map(([x, y]) => [x, z, z0 + y]);
    for (const t of [[c[0], c[1], c[2]], [c[0], c[2], c[3]]]) acc.tri(...t, k, k, k, [down, down, down]);
    acc.tint = [1, 1, 1];
  };
  pave(slab, PALE, -X, X, -0.01, L - 0.02, 0.002);
  for (const s of [-1, 1]) for (const [p, q] of [[0.14, 1.52], [1.66, 3.04]]) {
    const [x0, x1] = s < 0 ? [-2.2, -0.36] : [0.36, 2.2];
    pave(letIn, DEEP, x0, x1, p, q, 0.004);
    pave(letIn, PALE, x0 + 0.12, x1 - 0.12, p + 0.12, q - 0.12, 0.006);
  }
  // The threshold, inside: the room's own slab, 60 mm up, between the pilasters' feet, inlaid in the same way.
  const lip = (z, turn) => plane(new THREE.Matrix4().makeRotationY(turn).setPosition(0, 0, z));
  pave(slab, PALE, -w / 2, w / 2, -d - 0.55, 0, 0.06);
  slab.tint = PALE;
  block(slab, lee(lip(z0, 0)), -w / 2, w / 2, 0, 0.06, -0.02, 0, '');
  block(slab, lee(lip(z0 - d - 0.55, Math.PI)), -w / 2, w / 2, 0, 0.06, -0.3, 0, 'ends');
  for (const [p, q] of [[-1.62, -0.3], [-2.86, -1.76]]) for (const s of [-1, 1]) {
    const [x0, x1] = s < 0 ? [-2.26, -0.4] : [0.4, 2.26];
    pave(letIn, DEEP, x0, x1, p, q, 0.063);
    pave(letIn, PALE, x0 + 0.1, x1 - 0.1, p + 0.1, q - 0.1, 0.065);
  }
}
await server.close();

// ---- the file ----

const chunks = [];
let length = 0;
const views = [];
const accessors = [];
const view = (bytes, target, byteStride) => {
  const pad = (4 - (bytes.length % 4)) % 4;
  views.push({ buffer: 0, byteOffset: length, byteLength: bytes.length, target, ...(byteStride ? { byteStride } : {}) });
  chunks.push(bytes, Buffer.alloc(pad));
  length += bytes.length + pad;
  return views.length - 1;
};
const meshes = [];
const nodes = [];
let triangles = 0;
for (const [name, s] of made) {
  const n = s.pos.length / 3;
  const raw = /-(shade|glass)-/.test(name);
  const lo = [0, 1, 2].map((k) => s.pos.reduce((a, v, i) => (i % 3 === k ? Math.min(a, v) : a), Infinity));
  const hi = [0, 1, 2].map((k) => s.pos.reduce((a, v, i) => (i % 3 === k ? Math.max(a, v) : a), -Infinity));
  const mid = lo.map((v, k) => (v + hi[k]) / 2);
  const size = Math.max(...lo.map((v, k) => hi[k] - v)) / 2 / 32767;
  const seen = new Map();
  const corners = [];
  const index = [];
  for (let i = 0; i < n; i += 1) {
    const c = Buffer.alloc(16);
    const l = Math.hypot(...s.nor.slice(i * 3, i * 3 + 3)) || 1;
    for (let k = 0; k < 3; k += 1) {
      c.writeInt16LE(Math.round((s.pos[i * 3 + k] - mid[k]) / size), k * 2);
      c.writeInt8(Math.round((s.nor[i * 3 + k] / l) * 127), 8 + k);
      c.writeUInt8(Math.min(255, Math.round((s.col[i * 3 + k] / (raw ? 1 : GAIN)) * 255)), 12 + k);
    }
    c.writeUInt8(255, 15);
    const key = c.toString('latin1');
    if (!seen.has(key)) { seen.set(key, corners.length); corners.push(c); }
    index.push(seen.get(key));
  }
  if (corners.length > 65535) throw new Error('FAILED: ' + name + ' has ' + corners.length + ' corners');
  triangles += n / 3;
  const [places, normals, shades] = [[0, 8], [8, 12], [12, 16]].map(([a, b]) => view(Buffer.concat(corners.map((c) => c.subarray(a, b))), 34962, b - a));      // apart: they gzip a third smaller
  const ix = Buffer.alloc(index.length * 2);
  index.forEach((v, i) => ix.writeUInt16LE(v, i * 2));
  const first = accessors.length;
  const bound = (f) => [0, 1, 2].map((k) => corners.reduce((a, c) => f(a, c.readInt16LE(k * 2)), f === Math.min ? Infinity : -Infinity));
  accessors.push(
    { bufferView: places, componentType: 5122, count: corners.length, type: 'VEC3', min: bound(Math.min), max: bound(Math.max) },
    { bufferView: normals, componentType: 5120, normalized: true, count: corners.length, type: 'VEC3' },
    { bufferView: shades, componentType: 5121, normalized: true, count: corners.length, type: 'VEC4' },
    { bufferView: view(ix, 34963), componentType: 5123, count: index.length, type: 'SCALAR' },
  );
  meshes.push({ name, primitives: [{ attributes: { POSITION: first, NORMAL: first + 1, COLOR_0: first + 2 }, indices: first + 3, material: 0 }] });
  nodes.push({ name, mesh: meshes.length - 1, translation: mid, scale: [size, size, size] });
  console.log('PART ' + name + ' ' + n / 3);
}
const doc = Buffer.from(JSON.stringify({
  asset: { version: '2.0', generator: 'world-models/room/openings.mjs' }, extensionsUsed: ['KHR_mesh_quantization'], extensionsRequired: ['KHR_mesh_quantization'],
  scene: 0, scenes: [{ nodes: nodes.map((_, i) => i) }], nodes, meshes, materials: [{ name: 'stone-trim', doubleSided: true }], accessors, bufferViews: views, buffers: [{ byteLength: length }],
}));
const text = Buffer.concat([doc, Buffer.alloc((4 - (doc.length % 4)) % 4, 32)]);
const head = Buffer.alloc(20);
[0x46546c67, 2, 28 + text.length + length, text.length, 0x4e4f534a].forEach((v, i) => head.writeUInt32LE(v, i * 4));
const tail = Buffer.alloc(8);
tail.writeUInt32LE(length, 0);
tail.writeUInt32LE(0x004e4942, 4);
writeFileSync(OUT, Buffer.concat([head, text, tail, ...chunks]));
console.log('WROTE openings.glb ' + (28 + text.length + length) + ' (' + triangles + ' triangles)');
process.exit(0);
