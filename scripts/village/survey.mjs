// The plan against what is drawn, run in the page (check-village.mjs): every spot of the walled town, CELL apart, is either stood on or refused. It reads the
// triangles of everything that stands still and asks, at each spot, what is there between a visitor's knees and their eyes, and what is under
// their feet.
//   through   spots a visitor can stand on with something solid in them (the plan has no footprint for it)
//   nothing   spots refused where nothing drawn is near (a wall nobody can see)
//   feet      spots stood on where the ground is drawn higher or lower than the plan says, by more than STEP
//   hole      spots stood on with no ground drawn at all. What looks down is not ground: the card draws it from below alone
// holes: only the last two are wanted (before the districts are in, what stands for them is plain), and of feet not the wall's walk, where the
// backdrop's wall has a crest 0.4 m over it until the west is in. Each a list of clusters, the largest first: { n, at: [x, z], what }. Self-contained: it is sent to the page as text.
export function survey({ bounds, soft, holes = false }) {
  const CELL = 0.25;
  const STEP = 0.26;                                                 // a riser is as much as 0.25
  const { ground } = window.__village;
  const { scene } = window.__world.inspect();
  const [x0, x1] = bounds.x;
  const [z0, z1] = bounds.z;
  const W = Math.ceil((x1 - x0) / CELL);
  const H = Math.ceil((z1 - z0) / CELL);
  const feet = new Float32Array(W * H);
  const still = new Float32Array(W * H);
  for (let j = 0; j < H; j += 1) for (let i = 0; i < W; i += 1) {
    const x = x0 + (i + 0.5) * CELL;
    const z = z0 + (j + 0.5) * CELL;
    feet[j * W + i] = ground.height(x, z);
    still[j * W + i] = ground.still(x, z);
  }
  const body = new Uint8Array(W * H);
  const top = new Float32Array(W * H).fill(-1e9);
  const from = new Uint16Array(W * H);
  const any = new Uint8Array(W * H);                                  // anything drawn over the open ground here, from a step up to a head, whatever the feet stand on
  const OPEN = ground.height(0, 45);
  const names = [''];
  const mark = (x, y, z, id, down) => {
    const i = Math.floor((x - x0) / CELL);
    const j = Math.floor((z - z0) / CELL);
    if (i < 0 || j < 0 || i >= W || j >= H) return;
    const k = j * W + i;
    const up = y - feet[k];
    if (up > 0.12 && up < 1.9 || y - OPEN > 0.12 && y - OPEN < 1.9) any[k] = 1;
    if (up > 0.45 && up < 1.7) { body[k] = 1; from[k] = id; } else if (!down && up <= 0.45 && up > -3 && y > top[k]) top[k] = y;
  };
  const put = (P, id) => {
    const lo = Math.min(P[1], P[4], P[7]);
    if (lo > 9) return;
    const down = (P[5] - P[2]) * (P[6] - P[0]) - (P[3] - P[0]) * (P[8] - P[2]) < -1e-7;
    const n = Math.max(1, Math.ceil(Math.max(Math.hypot(P[3] - P[0], P[4] - P[1], P[5] - P[2]), Math.hypot(P[6] - P[0], P[7] - P[1], P[8] - P[2]), Math.hypot(P[6] - P[3], P[7] - P[4], P[8] - P[5])) / (CELL * 0.6)));
    for (let a = 0; a <= n; a += 1) for (let b = 0; b <= n - a; b += 1) {
      const u = a / n;
      const v = b / n;
      mark(P[0] + (P[3] - P[0]) * u + (P[6] - P[0]) * v, P[1] + (P[4] - P[1]) * u + (P[7] - P[1]) * v, P[2] + (P[5] - P[2]) * u + (P[8] - P[2]) * v, id, down);
    }
  };
  let triangles = 0;
  scene.getObjectByName('village').traverse((o) => {
    if (!o.isMesh || o.userData.gone || !o.userData.group || o.userData.part === 'far' || o.userData.soft || o.material.name !== 'village' || o.userData.group === 'air') return;
    const { position } = o.geometry.attributes;
    const { index } = o.geometry;
    const id = names.push(o.name + (o.isInstancedMesh ? ' ' + o.parent.name + ' ' + o.userData.group : '')) - 1;
    const lit = o.isInstancedMesh ? null : o.geometry.attributes.vlAux;            // a lamp's glass, a wisp: nothing to walk into
    const P = new Float32Array(9);
    const m = o.isInstancedMesh ? o.instanceMatrix.array : [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
    for (let c = 0; c < m.length; c += 16) for (let t = 0; t < Math.min(index.count, o.geometry.drawRange.count); t += 3) {
      if (lit && lit.getY(index.getX(t)) >= 60) continue;
      for (let k = 0; k < 3; k += 1) {
        const q = index.getX(t + k);
        const [x, y, z] = [position.getX(q), position.getY(q), position.getZ(q)];
        for (let r = 0; r < 3; r += 1) P[k * 3 + r] = m[c + r] * x + m[c + 4 + r] * y + m[c + 8 + r] * z + m[c + 12 + r];
      }
      triangles += 1;
      put(P, id);
    }
  });
  const near = (k, r) => {                                            // anything drawn within r cells
    const i = k % W;
    const j = (k - i) / W;
    for (let b = Math.max(0, j - r); b <= Math.min(H - 1, j + r); b += 1) for (let a = Math.max(0, i - r); a <= Math.min(W - 1, i + r); a += 1) if (any[b * W + a]) return true;
    return false;
  };
  const feetAt = (x, z) => [[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) => ground.height(x + a * CELL * 0.7, z + b * CELL * 0.7));      // a step's edge may cross the spot
  const lists = { through: [], nothing: [], feet: [], hole: [] };
  let stood = 0;
  let refused = 0;
  for (let k = 0; k < W * H; k += 1) {
    const x = x0 + ((k % W) + 0.5) * CELL;
    const z = z0 + (Math.floor(k / W) + 0.5) * CELL;
    if (Math.hypot(x, z) < 15.9 || (Math.abs(x) < 2.6 && z > 0 && z < 19)) continue;           // the room and its door
    if (still[k] >= 0.305) {
      stood += 1;
      if (body[k]) lists.through.push([x, z, names[from[k]]]);
      else if (top[k] < -1e8) lists.hole.push([x, z, '']);
      else if (!(holes && feet[k] - OPEN > 3) && feetAt(x, z).every((y) => Math.abs(top[k] - y) > STEP)) lists.feet.push([x, z, (top[k] - feet[k]).toFixed(2)]);
    } else {
      refused += 1;
      if (!holes && still[k] > -0.6 && !near(k, 4)) lists.nothing.push([x, z, ground.which(x, z)]);
    }
  }
  const out = { triangles, stood, refused };
  for (const [name, list] of Object.entries(lists)) {
    const groups = [];
    for (const [x, z, what] of list) {
      if (soft?.some(([sx, sz, r]) => Math.hypot(x - sx, z - sz) < r)) continue;
      const g = groups.find((q) => Math.hypot(q.at[0] - x, q.at[1] - z) < 1.6);
      if (g) g.n += 1;
      else groups.push({ n: 1, at: [x, z], what });
    }
    out[name] = groups.sort((a, b) => b.n - a.n);
  }
  return out;
}
