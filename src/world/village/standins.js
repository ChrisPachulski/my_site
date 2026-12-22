// What stands where one of the town's files did not load (or is not built yet): plain things of its size
// in its place, with the same node and material names, so nothing downstream knows the difference (the
// room's rule: a model that fails is null, not an error). The ground and what stops a visitor are plan.js's
// either way.
import { ANTAE, CAST, COLUMNS, DRUM, GROUND, PASSAGE, PIAZZA, PLACES, PROPS, STEPS, STYLOBATE, TRACE } from './plan.js';

const HIGH = { stall: 2.4, 'tavern-table': 0.76, forge: 3, bellows: 1, anvil: 0.84, trough: 0.5, 'counting-table': 0.86, strongbox: 0.56, oven: 2.2, loaves: 0.76, bench: 0.52, brazier: 1.34, amphora: 0.9, pot: 0.9 };
const MADE_OF = { stall: 'stone-timber', 'tavern-table': 'stone-timber', forge: 'stone-brick', anvil: 'stone-iron', trough: 'stone-travertine', oven: 'stone-tufa', bench: 'stone-travertine', brazier: 'stone-iron', amphora: 'stone-clay', pot: 'stone-clay' };

export function standin(THREE, name, mode) {
  const root = new THREE.Group();
  const put = (parent, mat, w, h, d, x = 0, y = 0, z = 0) => {        // a box standing on y
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d));
    m.userData.paint = mat;
    m.position.set(x, y + h / 2, z);
    parent.add(m);
    return m;
  };
  const node = (label) => {
    const g = new THREE.Group();
    g.name = label;
    root.add(g);
    return g;
  };
  const houses = PLACES.filter((p) => p.id !== 'fountain');
  const wide = (p) => (Math.abs(Math.sin(p.yaw)) > 0.5 ? [p.size[1], p.size[0]] : p.size);
  const side = (x, z) => (z > 78 ? 'south' : x < 0 ? 'west' : 'east');
  if (name === 'town-shell') {
    const porch = node('porch');
    put(porch, 'stone-marble', STYLOBATE.x[1] * 2, -GROUND, STYLOBATE.z[1] - PASSAGE.z[0], 0, GROUND, (PASSAGE.z[0] + STYLOBATE.z[1]) / 2);
    for (let i = 0; i < 2; i += 1) put(porch, 'stone-marble', STEPS.x[1] * 2, STEPS.rise * (2 - i), STEPS.tread, 0, GROUND, STEPS.z[0] + STEPS.tread * (i + 0.5));
    for (const [x, z] of COLUMNS.at) put(porch, 'stone-granite', COLUMNS.r * 1.8, COLUMNS.h, COLUMNS.r * 1.8, x, 0, z);
    for (const [x, z] of ANTAE.at) put(porch, 'stone-marble', ANTAE.half[0] * 2, COLUMNS.h, ANTAE.half[1] * 2, x, 0, z);
    for (const s of [-1, 1]) put(porch, 'stone-travertine', 8.9, DRUM.top, 3.2, s * 6.95, 0, 17.4);
    put(porch, 'stone-travertine', 23, 4.4, 12, 0, COLUMNS.h, 25);
    const ground = node('ground');
    put(ground, 'stone-earth', 122, 0.2, 186, -3, GROUND - 0.25, 59);
    put(ground, 'stone-paving', PIAZZA.x[1] * 2, 0.2, PIAZZA.z[1] - PIAZZA.z[0], 0, GROUND - 0.2, (PIAZZA.z[0] + PIAZZA.z[1]) / 2);
    const line = node('line');
    for (const [[ax, az], [bx, bz]] of [...TRACE.main, ...TRACE.branches.map((b) => b.run)]) put(line, 'lit-line', Math.abs(bx - ax) + TRACE.width, 0.02, Math.abs(bz - az) + TRACE.width, (ax + bx) / 2, GROUND - 0.006, (az + bz) / 2);
    const middle = node('middle');
    put(middle, 'stone-marble', 7, 1.1, 7, 0, GROUND, 55);
    put(middle, 'lit-water', 6, 0.02, 6, 0, GROUND + 1.1, 55);
    put(middle, 'stone-marble', 0.7, 4, 0.7, 0, GROUND, 55);
    for (const p of houses) put(root.getObjectByName(side(...p.at)) ?? node(side(...p.at)), 'stone-plaster', wide(p)[0], 4, wide(p)[1], p.at[0], GROUND, p.at[1]);
    for (const p of PROPS) put(root.getObjectByName(side(...p.at)) ?? node(side(...p.at)), MADE_OF[p.id] ?? 'stone-timber', p.half ? p.half[0] * 2 : p.r * 1.3, HIGH[p.id], p.half ? p.half[1] * 2 : p.r * 1.3, p.at[0], GROUND, p.at[1]);
  } else if (name.startsWith('town-')) {
    for (const p of houses) {
      const g = root.getObjectByName(side(...p.at)) ?? node(side(...p.at));
      const [w, d] = wide(p);
      put(g, mode === 'day' ? 'stone-plaster-ochre' : 'stone-infill', w, 3, d, p.at[0], GROUND + 4, p.at[1]);
      put(g, mode === 'day' ? 'stone-tile' : 'stone-slate', w + 1, mode === 'day' ? 0.6 : 1.6, d + 1, p.at[0], GROUND + 7, p.at[1]);
    }
    for (const actor of CAST) {
      const { kind, figure } = actor[mode];
      const f = node('fig-' + figure);
      if (kind === 'dog' || kind === 'wyrmling') {
        const coat = kind === 'dog' ? 'stone-fur-tan' : 'stone-scale-teal';
        put(f, coat, 0.2, 0.22, 0.6, 0, 0.34);
        put(f, coat, 0.16, 0.18, 0.24, 0, 0.6, 0.34);
        for (const [x, z] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) put(f, coat, 0.06, 0.36, 0.06, 0.08 * x, 0, 0.22 * z);
        f.userData = { bones: [['body', -1, [0, 0.4, 0]]], pose: {} };
      } else {
        const sits = actor.pose === 'sit';
        put(f, 'stone-cloth-brown', 0.42, sits ? 0.7 : 1.4, 0.3, 0, sits ? 0.45 : 0);
        put(f, 'stone-skin', 0.2, 0.24, 0.22, 0, sits ? 1.18 : 1.44);
        f.userData = { bones: [['pelvis', -1, [0, 0.98, 0]]], pose: {} };
      }
    }
    root.userData.lamps = mode === 'day' ? [] : [[[0, 0.85, 55], 'lit-water', 420, 'fountain'], ...houses.map((p) => [[p.at[0] - Math.sign(p.at[0]) * 6.6, 2.6, p.at[1]], 'lit-lamp', 150, p.id])];
  } else if (name === 'backdrop') {
    put(root, 'stone-massing', 2, 9, 180, 58, GROUND, 59);
    put(root, 'stone-massing', 122, 7, 2, -3, GROUND, 152);
  }
  return root;
}
