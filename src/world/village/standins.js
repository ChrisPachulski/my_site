// What stands where a village model did not load (or is not built yet): a plain thing of its size,
// in the same frame, with the same node and material names, so nothing downstream knows the
// difference (the room's rule: a model that fails is null, not an error).
import { COLUMNS, DRUM, GROUND, PIAZZA, PLACES, STEPS, STYLOBATE, TRACE } from './plan.js';

export function standin(THREE, name) {
  const root = new THREE.Group();
  const put = (parent, mat, w, h, d, x = 0, y = 0, z = 0) => {        // a box standing on y
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d));
    m.userData.paint = mat;
    m.position.set(x, y + h / 2, z);
    parent.add(m);
    return m;
  };
  const node = (label, parent = root, x = 0, y = 0, z = 0) => {
    const g = new THREE.Group();
    g.name = label;
    g.position.set(x, y, z);
    parent.add(g);
    return g;
  };
  const place = PLACES.find((p) => p.model === name);
  if (name === 'pantheon') {
    const s = node('shell');
    put(s, 'stone-floor', STYLOBATE.x[1] * 2, -GROUND, STYLOBATE.z[1] - STYLOBATE.z[0], 0, GROUND, (STYLOBATE.z[0] + STYLOBATE.z[1]) / 2);
    for (let i = 0; i < 2; i += 1) put(s, 'stone-floor', STEPS.x[1] * 2, 0.15 * (2 - i), STEPS.tread, 0, GROUND, STEPS.z[0] + STEPS.tread * (i + 0.5));
    for (const [x, z] of COLUMNS.at) put(s, 'stone-trim', COLUMNS.r * 1.8, COLUMNS.h, COLUMNS.r * 1.8, x, 0, z);
    for (const side of [-1, 1]) put(s, 'stone-wall', 8.3, DRUM.top, 6.2, side * 7.35, 0, 18.9);
    put(s, 'stone-wall', 23, 4.4, 15.7, 0, 9.2, 23.9);
  } else if (name === 'piazza') {
    const s = node('shell');
    put(s, 'paint-dirt', 122, 0.2, 186, -3, GROUND - 0.25, 59);
    put(s, 'stone-floor', PIAZZA.x[1] * 2, 0.2, PIAZZA.z[1] - PIAZZA.z[0], 0, GROUND - 0.2, (PIAZZA.z[0] + PIAZZA.z[1]) / 2);
    for (const run of [...TRACE.main, ...TRACE.branches.map((b) => b.run)]) {
      const [[ax, az], [bx, bz]] = run;
      put(s, 'paint-inlay', Math.abs(bx - ax) + 0.24, 0.02, Math.abs(bz - az) + 0.24, (ax + bx) / 2, GROUND - 0.008, (az + bz) / 2);
    }
  } else if (place) {
    const [w, d] = place.size;
    put(node('shell'), 'stone-wall', w, 4, d);
    const day = node('day');
    put(day, 'paint-stucco', w, 3, d, 0, 4);
    put(day, 'paint-tile', w + 1, 0.6, d + 1, 0, 7);
    const night = node('night');
    put(night, 'paint-plaster', w, 3, d, 0, 4);
    put(night, 'paint-slate', w + 1, 1.6, d + 1, 0, 7);
    for (let x = -w / 2 + 2; x < w / 2; x += 3) put(night, 'glow-window', 1, 1.2, 0.1, x, 5, d / 2);
    put(node('lantern-0', night), 'glow-lantern', 0.3, 0.4, 0.3, 0, 3, d / 2 + 0.6);
  } else if (name === 'cypress' || name === 'pine' || name === 'olive') {
    put(root, 'paint-trunk', 0.06, 0.5, 0.06);
    put(root, 'paint-' + name, 0.28, 0.75, 0.28, 0, 0.25);
  } else if (name === 'biped') {
    const pelvis = node('pelvis', root, 0, 0.88);
    put(pelvis, 'paint-cloth', 0.32, 0.2, 0.24, 0, -0.1);
    for (const [side, x] of [['L', 1], ['R', -1]]) {
      const leg = node('leg' + side, pelvis, 0.09 * x, -0.02);
      put(leg, 'paint-skin', 0.13, 0.42, 0.13, 0, -0.42);
      put(node('shin' + side, leg, 0, -0.39), 'paint-skin', 0.1, 0.46, 0.12, 0, -0.46, 0.02);
    }
    put(node('robe', pelvis, 0, 0.05), 'paint-cloth', 0.44, 0.84, 0.34, 0, -0.84);
    put(node('tunic', pelvis, 0, 0.05), 'paint-cloth', 0.42, 0.42, 0.32, 0, -0.42);
    const torso = node('torso', pelvis, 0, 0.1);
    put(torso, 'paint-cloth', 0.38, 0.48, 0.24);
    for (const [side, x] of [['L', 1], ['R', -1]]) {
      const arm = node('arm' + side, torso, 0.24 * x, 0.38);
      put(arm, 'paint-cloth', 0.11, 0.28, 0.12, 0, -0.27);
      const fore = node('forearm' + side, arm, 0, -0.27);
      put(fore, 'paint-skin', 0.08, 0.32, 0.08, 0, -0.32);
      node('grip' + side, fore, 0, -0.3);
    }
    put(node('drape', torso), 'paint-drape', 0.12, 0.5, 0.28, 0.12, 0);
    node('neck', torso, 0, 0.47);
  } else if (name.startsWith('head-')) {
    const head = node('head');
    put(head, name === 'head-human' ? 'paint-skin' : 'paint-fur', 0.2, 0.24, 0.22);
    if (name !== 'head-human') put(head, 'paint-fur2', 0.1, 0.09, 0.12, 0, 0.04, 0.16);
  } else if (name === 'dog' || name === 'wyrmling') {
    const [coat, under] = name === 'dog' ? ['paint-fur', 'paint-fur2'] : ['paint-scale', 'paint-belly'];
    const body = node('body', root, 0, 0.42);
    put(body, coat, 0.2, 0.22, 0.6, 0, -0.08);
    const neck = name === 'dog' ? body : node('neck', body, 0, 0.1, 0.28);
    const head = name === 'dog' ? node('head', body, 0, 0.12, 0.3) : node('head', neck, 0, 0.2, 0.1);
    put(head, coat, 0.16, 0.16, 0.2);
    put(head, under, 0.08, 0.07, 0.12, 0, 0, 0.14);
    put(node('tail', body, 0, 0.08, -0.3), coat, 0.05, 0.05, 0.3, 0, 0, -0.14);
    for (const [label, x, z] of [['legFL', 1, 1], ['legFR', -1, 1], ['legBL', 1, -1], ['legBR', -1, -1]]) put(node(label, body, 0.08 * x, -0.04, 0.22 * z), coat, 0.06, 0.38, 0.06, 0, -0.38);
    if (name === 'wyrmling') for (const [label, x] of [['wingL', 1], ['wingR', -1]]) put(node(label, body, 0.1 * x, 0.12), 'paint-wing', 0.4, 0.02, 0.3, 0.2 * x, 0.05);
  } else if (name === 'tavern-table' || name === 'counting-table') {
    const s = node('shell');
    const across = name === 'tavern-table';
    put(s, 'paint-wood', across ? 1.6 : 1.9, 0.08, across ? 1 : 0.9, 0, 0.7);
    put(s, 'paint-wood', 0.3, 0.7, 0.3);
    if (across) for (const x of [-1, 1]) put(s, 'paint-wood', 0.36, 0.45, 0.36, x);
  } else if (name === 'anvil') {
    put(root, 'paint-wood', 0.5, 0.6, 0.5);
    put(root, 'paint-iron', 0.72, 0.24, 0.3, 0, 0.6);
  } else if (name === 'furnace') {
    const s = node('shell');
    put(s, 'stone-wall', 2.2, 2.4, 1.6);
    put(node('ember-0', s), 'glow-ember', 1.2, 0.7, 0.1, 0, 0.9, 0.8);
  } else if (name === 'hammer') {
    put(root, 'paint-wood', 0.04, 0.4, 0.04, 0, -0.1);
    put(root, 'paint-iron', 0.1, 0.1, 0.2, 0, 0.28);
  } else if (name === 'stall') {
    const s = node('shell');
    put(s, 'paint-wood', 2.2, 0.8, 0.9);
    for (const x of [-1.2, 1.2]) for (const z of [-0.8, 0.8]) put(s, 'paint-wood', 0.07, 2.2, 0.07, x, 0, z);
    put(s, 'paint-awningViolet', 2.7, 0.08, 1.9, 0, 2.2);
    put(node('lantern-0', node('night')), 'glow-lantern', 0.2, 0.25, 0.2, 0, 1.8);
  } else if (name === 'amphora') {
    put(root, 'paint-clay', 0.4, 0.95, 0.4);
  } else if (name === 'cart') {
    put(root, 'paint-wood', 1.6, 0.9, 3, 0, 0.5);
  } else if (name === 'backdrop') {
    put(root, 'stone-massing', 2, 9, 180, 58, GROUND, 59);
    put(root, 'stone-massing', 122, 7, 2, -3, GROUND, 152);
  }
  return root;
}
