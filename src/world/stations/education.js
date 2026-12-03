// Station education: Resume, Education view, in the SW bay at the foot of the stair, under the
// first landing of the helix. Five plain stone plaques on the bay's back wall, one per entry,
// in the site's order (most recent first), each printed as the site's Commit card prints it.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates (bay mouth centre on the
// floor, the bay running back to z = -3.5, the visitor at +z), cams, notes. ctx = { THREE, rig,
// palette, mode, content, landings, anchor, asset, texture, shell, tween }. The group's
// userData.update(state) takes the bridge's resume state: in the Education view the page's
// commit cards carry these entries' hashes, and the one pointed at or focused lights its plaque.
// Nothing here moves; the Education view moving the document camera is the engine's.

import { lightUp, needRes } from './resume.js';

export const id = 'education';

export const cams = {
  // A step inside the bay's mouth, square on to the back wall: near enough that walk mode's
  // first view of the five plaques can be read (from the main line they were five grey tiles).
  walk: { pos: [0, 1.7, -0.2], look: [0, 1.55, -3.5], fov: 60 },
  // Square on to the back wall: all five plaques readable.
  close: { pos: [0, 1.62, 0.8], look: [0, 1.6, -3.5], fov: 38 },
  // Document mode (the Resume section on its Education view): from the floor out on the bay's
  // right, the five plaques in the left half of the frame, the right half left open for the
  // page's resume column.
  doc: { pos: [1.7, 1.6, 5.75], look: [2.75, 1.6, 0], fov: 50, side: 'left' },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// the five plaques on the back wall. A box in this station's frame.
export const subject = { min: [-2.36, 0.97, -3.51], max: [2.36, 2.12, -3.4] };

export const notes = {
  see: 'Five quiet stone plaques on the back wall of the SW bay, under the first commit of the helix: two Google certificates, the R track, the MBA and the BS, each with its hash, title, school, year and note.',
  input: 'Click or F in the bay opens the Resume section on its Education view; nothing here moves.',
  modelled: 'One mount in Blender (world-models/edu-plaque.py), placed five times: a back panel let into the wall, a two-step frame round a recessed slab, a stepped sill with the violet hairline. Faces are canvas textures; a plain slab stands in when the model does not load.',
  content: 'Sections.jsx EDUCATION, all five entries: "commit <hash>", title, school, year and the one-line note where the site has one.',
  fallback: 'The Resume section unchanged, on its Education view.',
};

const PW = 0.84;                                          // plaque width, metres
const PH = 0.92;                                          // plaque height
const PD = 0.035;                                         // plaque depth, proud of the wall
const PY = 1.12;                                          // plaque foot above the floor
const STEP = 0.95;                                        // centre to centre
const FACE_Z = 0.046;                                     // the modelled slab's front (0.045) plus 1 mm

function plaqueFace(ctx, e) {
  const { rig, palette: p } = ctx;
  return (g, k) => {
    const pad = 0.075 * k;
    const width = PW * k - 2 * pad;
    const dim = p.ui.inkDim;
    rig.text(g, 'commit ' + e.hash, pad, 0.13 * k, { font: rig.font('mono', Math.round(0.04 * k), { weight: 500 }), color: dim, track: Math.round(0.003 * k) + 'px' });
    g.font = rig.font('serif', Math.round(0.085 * k));
    const lines = rig.wrap(g, e.role, width);
    let y = 0.26 * k;
    for (const line of lines) {
      rig.text(g, line, pad, y, { font: rig.font('serif', Math.round(0.085 * k)), color: p.ui.ink });
      y += 0.092 * k;
    }
    y += 0.035 * k;
    rig.text(g, e.company, pad, y, { font: rig.font('sans', Math.round(0.046 * k), { weight: 500 }), color: dim });
    y += 0.07 * k;
    rig.text(g, e.time, pad, y, { font: rig.font('mono', Math.round(0.042 * k), { weight: 500 }), color: dim, track: Math.round(0.003 * k) + 'px' });
    y += 0.11 * k;
    for (const b of e.bullets) {
      g.font = rig.font('sans', Math.round(0.042 * k));
      for (const line of rig.wrap(g, b.t, width)) {
        rig.text(g, line, pad, y, { font: rig.font('sans', Math.round(0.042 * k)), color: dim });
        y += 0.058 * k;
      }
    }
  };
}

export async function build(ctx) {
  const { THREE, rig, palette: p, mode, content } = ctx;
  const night = mode !== 'day';
  const g = new THREE.Group();
  const list = content.resume.education;
  const slab = rig.stone(p.stone.trim, { rough: 0.9 });
  // world-models/edu-plaque.py: back panel, two-step frame, recessed slab, stepped sill; null when
  // it does not load, and a plain slab stands in.
  const model = await rig.loadModel('edu-plaque', { palette: p, rough: { trim: 0.9, seam: 0.9 }, strength: night ? 0.7 : 0.5 });
  // The canvas face: 1 mm before the modelled slab, or before the stand-in's.
  const faceZ = model ? -3.5 + FACE_Z : -3.5 + PD + 0.001;
  const plaques = [];                                     // { hash, face, k }, for update()
  list.forEach((e, i) => {
    const x = (i - (list.length - 1) / 2) * STEP;
    if (model) {
      const m = model.clone(true);                        // a copy each: the loaded one stays a clean template
      m.position.set(x, 0, -3.5);
      g.add(m);
    } else {
      rig.box(g, PW, PH, PD, slab, x, PY, -3.5 + PD / 2);
    }
    // One canvas at what the plaque's closest camera needs; by night its letters light themselves
    // from it (rig.inkGlow), the stone ground dark.
    const res = needRes(rig, cams, [x, PY + PH / 2, faceZ], [0, 0, 1]);
    const draw = plaqueFace(ctx, e);
    const map = rig.canvasTex(Math.round(PW * res), Math.round(PH * res), (c, W, H) => { c.fillStyle = p.stone.trim; c.fillRect(0, 0, W, H); draw(c, res); });
    const face = new THREE.Mesh(new THREE.PlaneGeometry(PW, PH), new THREE.MeshStandardMaterial({ map, roughness: 0.9, metalness: 0, emissive: new THREE.Color(1, 1, 1), emissiveIntensity: night ? 0.55 : 0, polygonOffset: true, polygonOffsetFactor: -1 }));
    if (night) rig.inkGlow(face.material, { ground: p.stone.trim, hi: 0.8 });  // the dim ink a little under the full, thin strokes still lit
    face.position.set(x, PY + PH / 2, faceZ);
    g.add(face);
    if (!night) face.material.emissive = rig.color(p.role.violet);   // by day the lit plaque takes a violet wash
    plaques.push({ hash: e.hash, face: face.material, k: 0 });
  });
  g.userData.update = lightUp(ctx, plaques, night ? [0.55, 1.6] : [0, 0.2]);
  return g;
}
