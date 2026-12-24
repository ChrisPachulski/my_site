// Station projects: Work, "the exhibit", in the N bay behind the card.
//
// The page beside it is the index: eight case-study cards with covers, numbers and text. The bay
// does the other job: it hangs the proof. The back wall is one exhibition of a single case study:
// the first SHOWN pictures its PROJECTS entry lists (shots, read at run time, so a changed image
// list hangs as it is) that are not the cover its card already shows, framed and lit like prints
// on a gallery wall, floor to head. The first hangs largest, the others in a row under it, at their
// own proportions. No words: the card beside it has them. The pictures change with the page: the case study open on the page, else the one
// the pointer is on (after a short hold), else the first of the category picked.
//
// Contract: id, build(ctx) resolving to a THREE.Group in local coordinates (its userData.update(state)
// takes the page's input, see "input state" below), cams (walk, close, doc), notes, hero, subject.
// The bay mouth is z = 0, the back wall z = -3.5, the bay 5 wide and 4.2 high; the visitor stands at +z.

import { LIMITS } from '../content.js';
import { dress, made, merged, moulded, pieces, prop } from './_made.js';

export const id = 'projects';

const WALL = -3.5;                                                   // the bay's back wall
// The hang: the pictures' area on the back wall, about as tall as it is wide, floor to head.
const HANG = { x0: -1.98, x1: 1.98, y0: 0.2, y1: 3.98 };
const SHOWN = 3;                                                     // pictures a hang shows: one large, two under it
// A frame: moulding width and depth, the mat inside it, the gutter between frames, the clear space
// under each frame and the lamp over it.
const FR = { mould: 0.05, depth: 0.065, mat: 0.03, gap: 0.12, plate: 0.02, lamp: 0.11 };
const BORDER = FR.mould + FR.mat;
const MIN_H = 0.42;                                                  // no picture hangs shorter than this

export const cams = {
  walk: { pos: [0, 1.7, 3.4], look: [0, 2.0, -3.4], fov: 52 },
  close: { pos: [0, 1.85, 0.4], look: [0, 1.95, -3.5], fov: 50 },
  // Document mode: from the right of the bay's mouth, about 30 degrees off the wall, so the hang
  // recedes from the first picture (hung right, nearest) to the last, the frames show their depth and
  // lamps, and the wall sits taller than wide on a screen whose room side is taller than wide. fit()
  // aims and sets the lens to the subject.
  doc: { pos: [1.35, 2.15, 1.1], look: [-0.25, 2.1, -3.5], fov: 54, side: 'right' },
};

// What the document camera fits (SPEC Phase 8): the hang on the back wall, its lamps over it.
export const subject = { min: [HANG.x0 - 0.03, HANG.y0 - 0.04, WALL], max: [HANG.x1 + 0.03, HANG.y1 + 0.1, WALL + 0.2] };

export const notes = {
  see: "An exhibition of one case study's pictures on the bay's back wall, floor to head: its first three screenshots that are not the card's cover, framed, matted and lit by brass picture lamps, the first largest over the other two. No words: the page beside it carries them.",
  input: 'The case study open on the page hangs; with none open, the one the pointer rests on, else the first of the category picked. The lamps answer a hover at once (up on the hung card, down on another). The lights go down on the old pictures and come up on the new ones.',
  modelled: 'A walnut moulding with a run of gilt beads and one of gilt leaves, mitred round each picture in code; in Blender (world-models/frame.py) the flowered squares on its mitres and the brass picture lamp on its swan necks. Pictures are the site images drawn into canvases at the size the camera needs.',
  content: "src/content/site.js PROJECTS: each project's shots (src) as listed at run time, compared at run time with its cover so the card's own picture is left out; its cover when it lists no others.",
  fallback: 'The Projects section unchanged; the still frame shows the bay with the first case study hung.',
};

// Hero light: a warm gallery wash on the hang from the bay's head, and a violet graze down the
// wall from the left so the frames throw their depth.
export const hero = [
  { kind: 'spot', role: 'reading', pos: [0, 4.05, -0.4], target: [0, 1.9, -3.5], intensity: 34, angle: 0.78, penumbra: 0.95, distance: 9 },
  { kind: 'spot', role: 'violet', pos: [-2.2, 3.9, -1.6], target: [0.8, 1.8, -3.5], intensity: 22, angle: 0.75, penumbra: 0.95, distance: 8 },
];

const MS = { down: 160, up: 300 };                                    // the lights going down and coming up (SPEC: 180 to 320 ms each)
const HOLD_MS = 260;                                                 // the pointer's rest on a card before its pictures hang
// The answer the hang gives at once, before the hold is up (doherty-threshold, under 80 ms): the
// lamps on the pictures hung come up a little when the pointer is on their own card, and dip when it
// is on another's, the room making ready; they go back when the pointer leaves.
const ACK = { ms: 70, back: 160, same: 1.16, other: 0.74 };
// A frame stands STANDOFF off the wall on its cleat, over a soft shadow the lamp throws down the wall.
const STANDOFF = 0.024;

function findProject(list, id) {
  return id ? list.findIndex((p) => p.id === id) : -1;
}

// ---- the layout ----
//
// Rows of frames at one picture height a row, each row as wide as the hang, in the shots' order;
// or the first picture down the left at the hang's full height and the rest in rows beside it.
// Every split of the list into rows is tried (at most LIMITS.hang.shots pictures, 2^(n-1) splits),
// and the one that covers the most wall wins, the first picture's area counted twice so it leads.
// A layout taller than the hang is scaled down whole and centred.
function rowsOf(aspects, W) {
  const out = [];
  const n = aspects.length;
  for (let mask = 0; mask < 1 << Math.max(0, n - 1); mask += 1) {
    const rows = [];
    let row = [0];
    for (let i = 1; i < n; i += 1) {
      if (mask & (1 << (i - 1))) { rows.push(row); row = [i]; } else row.push(i);
    }
    rows.push(row);
    out.push(rows.map((r) => {
      const sum = r.reduce((s, i) => s + aspects[i], 0);
      const h = (W - r.length * 2 * BORDER - (r.length - 1) * FR.gap) / sum;
      return { items: r, h };
    }));
  }
  return out;
}

// Rows placed top down in the area, centred; a set of rows taller than the area has its pictures
// scaled down (the borders, plates, gutters and lamps keep their size) until it fits.
function place(rows, x0, W, y1, H, offset = 0) {
  const fixed = rows.length * (2 * BORDER + FR.plate) + (rows.length - 1) * (FR.gap + FR.lamp);
  const pics = rows.reduce((s, r) => s + r.h, 0);
  const k = Math.max(0.05, Math.min(1, (H - fixed) / pics));
  const tall = pics * k + fixed;
  const placed = [];
  let y = y1 - (H - tall) / 2;
  for (const r of rows) {
    const h = r.h * k;
    const widths = r.items.map((i) => h * r.aspects[i] + 2 * BORDER);
    const rowW = widths.reduce((s, w) => s + w, 0) + (r.items.length - 1) * FR.gap;
    let x = x0 + (W - rowW) / 2;
    r.items.forEach((i, j) => {
      placed.push({ i: i + offset, x: x + widths[j] / 2, y: y - BORDER - h / 2, w: h * r.aspects[i], h });
      x += widths[j] + FR.gap;
    });
    y -= h + 2 * BORDER + FR.plate + FR.gap + FR.lamp;
  }
  return placed;
}

export function layout(aspects, area = HANG) {
  const W = area.x1 - area.x0;
  const H = area.y1 - area.y0;
  let best = null;
  const score = (placed) => {
    if (placed.some((p) => p.h < MIN_H * 0.7)) return -1;
    return placed.reduce((s, p) => s + p.w * p.h * (p.i === 0 ? 2 : 1) - (p.h < MIN_H ? 0.5 : 0), 0);
  };
  const consider = (placed) => {
    const s = score(placed);
    if (!best || s > best.s) best = { s, placed };
  };
  for (const rows of rowsOf(aspects, W)) {
    for (const r of rows) r.aspects = aspects;
    consider(place(rows, area.x0, W, area.y1, H));
  }
  // The first picture down the left, the rest in rows beside it.
  if (aspects.length > 1) {
    const h0 = H - 2 * BORDER - FR.plate;
    const w0 = h0 * aspects[0] + 2 * BORDER;
    const rest = aspects.slice(1);
    const W2 = W - w0 - FR.gap;
    if (W2 > 0.8) {
      for (const rows of rowsOf(rest, W2)) {
        for (const r of rows) r.aspects = rest;
        const right = place(rows, area.x0 + w0 + FR.gap, W2, area.y1, H, 1);
        const first = { i: 0, x: area.x0 + w0 / 2, y: area.y1 - BORDER - h0 / 2, w: h0 * aspects[0], h: h0 };
        consider([first, ...right]);
      }
    }
  }
  return best.placed.sort((a, b) => a.i - b.i);
}

// ---- drawing ----

// A frame's moulding as [out from its opening, up from its back] in metres: a walnut rail, and the gilt slip inside it.
// It laps all but SIGHT of the mat, and stands 16 mm past the frame's own size.
const SIGHT = 0.006;
// Out from the picture: a gilt slip, beads, a walnut hollow, gilt water leaves, and a walnut back edge. The third says whether a length is
// carved, and with what.
const RAILS = [
  [[[0, 0.020], [0, 0.028], [0.004, 0.034]], 'brass'],
  [[[0.004, 0.034], [0.006, 0.041], [0.010, 0.044], [0.014, 0.041], [0.016, 0.034]], 'carved', true],
  [[[0.016, 0.034], [0.019, 0.032], [0.028, 0.035], [0.037, 0.043], [0.043, 0.055], [0.046, 0.055]], 'walnut'],
  [[[0.046, 0.055], [0.049, 0.064], [0.056, 0.071], [0.065, 0.073], [0.072, 0.069]], 'carved', false],
  [[[0.072, 0.069], [0.074, 0.064], [0.082, 0.063], [0.088, 0.058], [0.091, 0.049], [0.093, 0.040], [0.100, 0.037], [0.100, 0]], 'walnut'],
];
// It is run round an opening w by h, mitred, a length a side with its own grain.
function moulding(THREE, w, h, cut, k_, kind, beads) {
  const profile = cut.map(([out, up]) => [out * k_, up * (0.6 + 0.4 * k_)]);
  const corner = (k, [out, up]) => [[1, -1, -1, 1][k % 4] * (w / 2 + out), [1, 1, -1, -1][k % 4] * (h / 2 + out), up];
  return [0, 1, 2, 3].map((k) => {
    const pos = profile.slice(1).flatMap((b, j) => {
      const [p, q, r, s] = [corner(k, profile[j]), corner(k, b), corner(k + 1, b), corner(k + 1, profile[j])];
      return [...p, ...q, ...r, ...p, ...r, ...s];
    });
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.computeVertexNormals();
    if (kind === 'carved') return moulded(THREE, geo, k % 2, beads, k_, profile.slice(1).flatMap((_, j) => [0, 1, 1, 0, 1, 0].map((q) => 1 - (j + q) / (profile.length - 1))));
    return dress(THREE, geo, kind, k % 2, kind === 'walnut' ? 0.45 : 0.3);
  });
}

// ---- the pictures ----

// An image's bitmap, loaded and decoded; its aspect is kept once known, the bitmap is not.
function loadImage(src) {
  return new Promise((resolve) => {
    const img = new Image();
    img.decoding = 'async';
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = src;
  });
}

// Whether two pictures are the same one: each cut to the first's shape, shrunk to 32 px across in
// grey, and compared; alike in pattern (correlation over 0.6) or near enough in every pixel.
function signature(img, aspect) {
  const W = 32;
  const H = Math.max(4, Math.round(W / aspect));
  const cv = document.createElement('canvas');
  cv.width = W;
  cv.height = H;
  const g = cv.getContext('2d', { willReadFrequently: true });
  const ia = img.naturalWidth / img.naturalHeight;
  let sw = img.naturalWidth;
  let sh = img.naturalHeight;
  if (ia > aspect) sw = sh * aspect; else sh = sw / aspect;
  g.drawImage(img, (img.naturalWidth - sw) / 2, (img.naturalHeight - sh) / 2, sw, sh, 0, 0, W, H);
  const d = g.getImageData(0, 0, W, H).data;
  const out = new Float32Array(W * H);
  for (let i = 0; i < out.length; i += 1) out[i] = (d[i * 4] + d[i * 4 + 1] + d[i * 4 + 2]) / 3;
  return out;
}
function sameAs(a, b) {
  const aspect = a.naturalWidth / a.naturalHeight;
  const x = signature(a, aspect);
  const y = signature(b, aspect);
  const n = x.length;
  const mx = x.reduce((s, v) => s + v, 0) / n;
  const my = y.reduce((s, v) => s + v, 0) / n;
  let sxy = 0, sxx = 0, syy = 0, diff = 0;
  for (let i = 0; i < n; i += 1) {
    sxy += (x[i] - mx) * (y[i] - my);
    sxx += (x[i] - mx) ** 2;
    syy += (y[i] - my) ** 2;
    diff += Math.abs(x[i] - y[i]);
  }
  return sxy / Math.sqrt(sxx * syy + 1e-9) > 0.6 || diff / n < 10;
}

// ---- build ----

export async function build(ctx) {
  const { THREE, rig, palette: p, mode, content } = ctx;
  const day = mode === 'day';
  const g = new THREE.Group();
  const { categories, list } = content.projects;
  if (list.length > LIMITS.hang.projects) throw new Error('projects: ' + list.length + ' projects; the exhibit numbers ' + LIMITS.hang.projects);

  // The pictures each case study hangs: the first SHOWN of its shots as listed, leaving out any
  // that is the cover the page's card already shows (the same picture under another name or crop);
  // its cover when it has no others.
  const pictures = async (project) => {
    const shots = (project.shots ?? []).filter((s) => s?.src).slice(0, LIMITS.hang.shots);
    const cover = project.cover ? await loadImage(ctx.asset(project.cover)) : null;
    const out = [];
    for (const s of shots) {
      if (out.length >= SHOWN) break;
      const preview = s.preview && await loadImage(ctx.asset(s.preview));
      const img = preview || await loadImage(ctx.asset(s.src));
      if (img && img.naturalWidth > 0 && !(cover && sameAs(cover, img))) out.push({ s, img });
    }
    if (!out.length && cover) out.push({ s: { src: project.cover, caption: '' }, img: cover });
    return out;
  };

  // Per register, the mat and the light the pictures give off.
  const LOOK = day
    ? { mat: '#fbf8f1', pic: 0.38, lip: 0.55, pool: 0 }
    : { mat: '#0b0a14', pic: 0.62, lip: 0.55, pool: 0.32 };
  const [skin, cast] = await Promise.all([made(ctx), prop(ctx, 'frame')]);      // world-models/frame.py: the squares on the mitres, the lamp
  const matMat = rig.stone(LOOK.mat, { rough: 0.95 });
  const lampLight = rig.lit(p.role.reading, day ? 0.9 : 1.6);

  // The pool each lamp throws on the wall over its picture (night): one soft gradient, shared.
  const POOL_UP = 0.16;                                                 // the share of it over the lamp
  const poolTex = day ? null : rig.canvasTex(128, 256, (c, w, h) => {
    // To nothing on every side: long under the lamp, a short spill over it.
    for (const [way, reach] of [[-1, POOL_UP], [1, 1 - POOL_UP]]) {
      c.save();
      c.translate(w / 2, h * POOL_UP);
      c.scale(w / 2, h * reach);
      const r = c.createRadialGradient(0, 0, 0, 0, 0, 1);
      r.addColorStop(0, 'rgba(255,255,255,0.9)');
      r.addColorStop(0.35, 'rgba(255,255,255,0.35)');
      r.addColorStop(1, 'rgba(255,255,255,0)');
      c.fillStyle = r;
      c.fillRect(-1, Math.min(0, way), 2, 1);
      c.restore();
    }
  });

  // The soft shadow under each frame, one blurred rectangle shared by every frame of every hang.
  const shadowMat = new THREE.MeshBasicMaterial({
    map: rig.canvasTex(128, 128, (c, w, h) => rig.blurred(c, 9, (s) => { s.fillStyle = '#000'; s.fillRect(20, 18, w - 40, h - 34); })),
    color: rig.color('#000000'), transparent: true, opacity: day ? 0.72 : 0.85, depthWrite: false,
  });

  // Pixels a metre the closest camera in front of the wall needs (rig.resFor at its distance).
  const need = (z) => Math.max(...Object.values(cams).map((c) => rig.resFor(Math.max(1, c.pos[2] - z), { fov: c.fov })));
  const RES = Math.min(900, need(WALL));

  let current = null;                                                // { index, group, mats: [{ m, base }], dispose }
  let token = 0;

  // One case study's hang, built once its pictures have loaded: frames, mats, pictures,
  // lamps and pools. Returns null when superseded.
  async function hang(index, my) {
    const ok = await pictures(list[index]);
    if (my !== token) return null;
    const group = new THREE.Group();
    const mats = [];
    const textures = [];
    const geos = [];
    const lit = (m, base, kind) => { mats.push({ m, base, kind }); return m; };
    // The pieces every frame of the hang shares a material with, gathered and drawn as one mesh each.
    const buckets = new Map();
    const scratch = new THREE.Object3D();
    const put = (material, geo, x, y, z, rx = 0) => {
      scratch.position.set(x, y, z);
      scratch.rotation.set(rx, 0, 0);
      scratch.updateMatrix();
      if (!buckets.has(material)) buckets.set(material, []);
      buckets.get(material).push({ geo, m: scratch.matrix.clone() });
    };
    const stamp = (part, m) => {
      if (!buckets.has(skin)) buckets.set(skin, []);
      buckets.get(skin).push(...pieces(part, m));
    };
    // One lip and one pool material for the hang: its lights go up and down together.
    const lipMat = lit(rig.lit(p.role.violet, LOOK.lip), LOOK.lip, 'color');
    lipMat.userData.css = p.role.violet;
    const poolMat = poolTex ? lit(new THREE.MeshBasicMaterial({ map: poolTex, color: rig.color(p.role.reading, LOOK.pool), transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending }), LOOK.pool, 'pool') : null;
    if (poolMat) poolMat.userData.css = p.role.reading;

    // Mirrored: the first picture hangs at the right, nearest the document camera.
    const spots = layout(ok.map((x) => x.img.naturalWidth / x.img.naturalHeight)).map((sp) => ({ ...sp, x: HANG.x0 + HANG.x1 - sp.x }));
    spots.forEach((sp) => {
      const { img } = ok[sp.i];
      const fw = sp.w + 2 * BORDER;
      const fh = sp.h + 2 * BORDER;
      const z0 = WALL + STANDOFF;
      // The shadow the frame throws on the wall, a little below it and wider than it.
      put(shadowMat, new THREE.PlaneGeometry((fw + (sp.w > 2 ? 0.26 : 0.16)) / 0.69, (fh + (sp.w > 2 ? 0.24 : 0.14)) / 0.73), sp.x + 0.012, sp.y - 0.05, WALL + STANDOFF / 2);
      // The moulding, and the slip inside it.
      const [ow, oh] = [sp.w + 2 * SIGHT, sp.h + 2 * SIGHT];
      const bold = sp.w > 2 ? 1.5 : 1.0;                              // a moulding as wide as its picture asks
      for (const [profile, kind, beads] of RAILS) for (const geo of moulding(THREE, ow, oh, profile, bold, kind, beads)) put(skin, geo, sp.x, sp.y, z0);
      for (let k = 0; cast && k < 4; k += 1) stamp(cast.corner, new THREE.Matrix4().makeRotationZ((k * Math.PI) / 2).multiply(new THREE.Matrix4().makeScale(bold, bold, 0.6 + 0.4 * bold)).setPosition(sp.x + (k % 3 ? -ow : ow) / 2, sp.y + (k > 1 ? -oh : oh) / 2, z0));
      // The mat, set back in the frame, and the picture on it.
      put(matMat, new THREE.PlaneGeometry(sp.w + 2 * FR.mat + 0.01, sp.h + 2 * FR.mat + 0.01), sp.x, sp.y, z0 + 0.018);
      const px = Math.max(64, Math.round(Math.min(1800, sp.w * RES)));
      const ph = Math.max(64, Math.round(px * sp.h / sp.w));
      const tex = rig.canvasTex(px, ph, (c, w, h) => {
        c.imageSmoothingQuality = 'high';
        c.drawImage(img, 0, 0, w, h);
      });
      tex.anisotropy = 16;                                           // the wall is seen at a slant
      textures.push(tex);
      const picMat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.55, metalness: 0, emissive: new THREE.Color(1, 1, 1), emissiveMap: tex, emissiveIntensity: LOOK.pic, polygonOffset: true, polygonOffsetFactor: -1 });
      const pgeo = new THREE.PlaneGeometry(sp.w, sp.h);
      geos.push(pgeo);
      const pic = new THREE.Mesh(pgeo, picMat);
      pic.position.set(sp.x, sp.y, z0 + 0.021);
      group.add(pic);
      lit(picMat, LOOK.pic, 'picture');
      // The lip: one violet line round the opening, the page's highlight, inside the mat.
      const lipW = 0.006;
      const lshape = new THREE.Shape();
      const a = sp.w / 2 + lipW;
      const b = sp.h / 2 + lipW;
      lshape.moveTo(-a, -b); lshape.lineTo(a, -b); lshape.lineTo(a, b); lshape.lineTo(-a, b); lshape.lineTo(-a, -b);
      const lh = new THREE.Shape();
      lh.moveTo(-sp.w / 2, -sp.h / 2); lh.lineTo(-sp.w / 2, sp.h / 2); lh.lineTo(sp.w / 2, sp.h / 2); lh.lineTo(sp.w / 2, -sp.h / 2); lh.lineTo(-sp.w / 2, -sp.h / 2);
      lshape.holes.push(lh);
      put(lipMat, new THREE.ShapeGeometry(lshape), sp.x, sp.y, z0 + 0.0205);
      // The lamp: a brass bar over the frame on a short arm, lit along its underside.
      const lampW = Math.min(fw * 0.62, 1.1);
      const ly = sp.y + sp.h / 2 + (sp.w > 2 ? 0.19 : 0.145);
      const lz = WALL + 0.19;
      const half = lampW / 2;
      put(lampLight, new THREE.PlaneGeometry(lampW * 0.94, 0.026), sp.x, ly + 0.002, lz, Math.PI / 2);
      if (cast) {
        const at = (x, y, z, sx = 1) => new THREE.Matrix4().makeScale(sx, 1, 1).setPosition(sp.x + x, y, z);
        stamp(cast.hood, at(0, ly, lz, lampW));
        for (const s of [-1, 1]) stamp(cast.cap, new THREE.Matrix4().makeRotationY(s < 0 ? Math.PI : 0).setPosition(sp.x + s * half, ly, lz));
        for (const x of lampW > 0.8 ? [-0.32 * lampW, 0.32 * lampW] : [0]) stamp(cast.arm, at(x, ly, WALL));
      }
      if (poolMat) {
        const ph2 = Math.min(fh * 0.9, 1.6);
        put(poolMat, new THREE.PlaneGeometry(Math.min(fw * 1.5, 3.2), ph2), sp.x, ly - ph2 * (0.5 - POOL_UP), WALL + 0.003);
      }
    });
    for (const [material, parts] of buckets) {
      const geo = merged(THREE, parts);
      geos.push(geo);
      group.add(new THREE.Mesh(geo, material));
    }
    group.traverse((o) => { if (o.isMesh) o.receiveShadow = day && !o.material.transparent; });
    const dispose = () => {
      for (const t of textures) t.dispose();
      for (const geo of geos) geo.dispose();
      group.traverse((o) => { if (o.isMesh && o.geometry && !geos.includes(o.geometry)) o.geometry.dispose(); });
      for (const { m } of mats) m.dispose();
    };
    return { index, group, mats, dispose };
  }

  // How lit a hang is, 0 (lights down) to 1.
  const level = (h, k) => {
    for (const { m, base, kind } of h.mats) {
      if (kind === 'picture') {
        m.emissiveIntensity = base * k;
        m.color.setScalar(0.25 + 0.75 * k);
      } else if (kind === 'emissive') {
        m.emissiveIntensity = base * k;
      } else if (kind === 'color' || kind === 'pool') {
        m.color.copy(rig.color(m.userData.css, base * k));
      }
    }
  };

  // ---- input state ----
  //
  // The page emits { category, hover, open } (README, the bridge table). open hangs that case
  // study; with none open, hover hangs the one the pointer rests on after HOLD_MS, and a category
  // picked with neither hangs the first case study of that category. The last one hung stays.
  let want = 0;
  let hoverTimer = null;
  const tween = (ms, step) => (typeof ctx.tween === 'function' ? ctx.tween(ms, step) : (step(1), () => {}));
  let stop = null;
  let leaving = [];
  let ackK = 1;
  let ackStop = null;
  const ack = (to, ms) => {
    if (!current || stop || to === ackK) return;
    ackStop?.();
    const from = ackK;
    ackStop = tween(ms, (k) => { ackK = from + (to - from) * k; level(current, ackK); });
  };

  // Any change under way lands now: the hangs leaving go, the one hung is up and lit.
  const settle = () => {
    stop?.();
    stop = null;
    ackStop?.();
    ackStop = null;
    ackK = 1;
    for (const h of leaving) { g.remove(h.group); h.dispose(); }
    leaving = [];
    if (current && !current.group.parent) g.add(current.group);
    if (current) level(current, 1);
  };

  async function show(index) {
    const my = ++token;
    if (current?.index === index) return;
    const next = await hang(index, my);
    if (!next) return;
    const dim = ackK;                                                  // the old hang leaves from where the pointer left it
    settle();
    const old = current;
    current = next;
    level(next, 0);
    const up = () => {
      g.add(next.group);
      stop = tween(MS.up, (k) => { level(next, k); if (k >= 1) stop = null; });
    };
    if (!old) { up(); return; }
    leaving.push(old);
    stop = tween(MS.down, (k) => {
      level(old, dim * (1 - k));
      if (k < 1) return;
      g.remove(old.group);
      old.dispose();
      leaving = leaving.filter((h) => h !== old);
      up();
    });
  }

  let lastKey = null;
  const update = (state) => {
    const st = state?.projects ?? state ?? {};
    const open = findProject(list, st.open);
    const hover = findProject(list, st.hover);
    const cat = categories.find((c) => c.id === st.category);
    const key = [open, hover, st.category ?? ''].join('|');
    if (key === lastKey) return;
    lastKey = key;
    clearTimeout(hoverTimer);
    if (open >= 0) want = open;
    else if (hover >= 0) {
      ack(current?.index === hover ? ACK.same : ACK.other, ACK.ms);
      hoverTimer = setTimeout(() => { if (want !== hover) { want = hover; show(want); } }, HOLD_MS);
      return;
    } else if (cat && list[want]?.category !== cat.id) want = Math.max(0, list.findIndex((pr) => pr.category === cat.id));
    ack(1, ACK.back);
    show(want);
  };

  // The first hang is built before the build resolves, so the register's first frame has it.
  {
    const st = ctx.state?.projects ?? {};
    const open = findProject(list, st.open);
    want = open >= 0 ? open : 0;
    lastKey = [open, -1, st.category ?? ''].join('|');
    const my = ++token;
    current = await hang(want, my);
    if (current) {
      g.add(current.group);
      level(current, 1);
    }
  }
  g.userData.update = update;
  g.userData.stopUpdates = () => {
    clearTimeout(hoverTimer);
    token += 1; // Discard any image load still in flight.
    settle(); // Put a mid-transition hang back on the scene for disposal.
  };
  return g;
}
