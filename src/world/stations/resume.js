// Station resume: Resume, Experience view. The helical gallery is the git log: each of its seven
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

export const id = 'resume';

export const cams = {
  // From the floor beside the west bay, looking up north-east: landings 3 to 6 sweep round the
  // wall, the trace climbing node to node; the card stays out of frame, the oculus overhead.
  walk: { pos: [-8.5, 1.7, -3.0], look: [-2.46, 7.86, -8.07], fov: 72 },
  // From the floor under the SW landing: the first commit, the stair arriving at it.
  close: { pos: [-3.6, 1.7, 2.6], look: [-7.8, 5.5, 6.6], fov: 44 },
  // Standing on HEAD at the top of the helix, looking back down over the room.
  head: { pos: [7.40, 10.3, 9.82], look: [0, 4.5, -6.0], fov: 60 },
  // Document mode: from the floor west of the card, looking up across the room at HEAD's plaque on
  // the SE landing, within 10 degrees of face on, the card's edge clear by 1.4 m (SPEC Phase 8: the
  // section's copy says "Most recent at top, HEAD marked"). fit() sets the lens.
  doc: { pos: [-5, 1.6, -1.5], look: [7.64, 8.8, 7.64], fov: 62, side: 'left' },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// HEAD's commit (c0ffee1) on the SE landing: its plaque, node and pulse rings (world frame), as three
// boxes along the plaque's arc, so the fit sees the curve and not a box round its chord.
export const subject = [
  { min: [7.89, 7.88, 6.15], max: [8.95, 9.73, 7.33] },
  { min: [7.06, 7.88, 7.06], max: [8.19, 9.73, 8.19] },
  { min: [6.15, 7.88, 7.89], max: [7.33, 9.73, 8.95] },
];

export const notes = {
  see: 'The helical gallery reads as the git log: seven parapet plaques climb the wall from SW to SE, one commit each, oldest (a1f3e4c, MTGBAN) first; HEAD c0ffee1 at the top carries a violet node lit mid-pulse, and the chartreuse trace runs the rail between the nodes.',
  input: 'Climb the stair or glide landing to landing with the nav; F or a click at a plaque opens that commit card from the Resume section. HEAD pulses only while the visitor is on the gallery or the Resume section is in view.',
  modelled: 'One plaque mount in Blender (world-models/resume-plaque.py), placed on all seven landings: the curved stone body, a two-step frame round the room face, a coping under the rail and a stepped foot with the violet hairline. The inscriptions are canvas textures; the code-built slab stands in when the model does not load. Nodes, pulse rings and the stele stay code-built; the gallery, rail and trace stay the shell.',
  content: 'Sections.jsx EXPERIENCE: hash, role, company and dates for all seven commits, with "· (HEAD)" on the current one as the site prints it; the Resume h2 "Seven years of shipping." and the label "git log --oneline --graph career" on the stele.',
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
  g.userData.update = lightUp(ctx, plaques, night ? [1.25, 3.4] : [0, 0.2]);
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
