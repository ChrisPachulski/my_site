// What more than one inside draws for itself: a shape many times over, and something written on a flat piece.
// One shape n times over, each copy's own numbers on all its corners.
export function many(THREE, { index, ...shape }, n, own) {
  const corners = shape.position[0].length / 3;
  const g = new THREE.BufferGeometry();
  for (const [name, [list, size]] of Object.entries(shape)) {
    const out = new Float32Array(n * list.length);
    for (let i = 0; i < n; i += 1) out.set(list, i * list.length);
    g.setAttribute(name, new THREE.BufferAttribute(out, size));
  }
  for (const [name, list, size] of own) {
    const out = new Float32Array(n * corners * size);
    for (let i = 0; i < n; i += 1) for (let k = 0; k < corners; k += 1) for (let c = 0; c < size; c += 1) out[(i * corners + k) * size + c] = list[i * size + c];
    g.setAttribute(name, new THREE.BufferAttribute(out, size));
  }
  const all = new Uint32Array(n * index.length);
  for (let i = 0; i < n; i += 1) for (let k = 0; k < index.length; k += 1) all[i * index.length + k] = index[k] + i * corners;
  g.setIndex(new THREE.BufferAttribute(all, 1));
  return g;
}

// Ink on paper: a canvas drawn once, laid over a flat piece of the room that has the room's own light on it. at: its middle; u, v: the ways right and up.
export function paper({ THREE, rig }, at, u, v, w, h, draw, px = 900) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: rig.canvasTex(w * px, h * px, draw), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
  const [x, y] = [new THREE.Vector3(...u), new THREE.Vector3(...v)];
  m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, x.clone().cross(y)));
  m.position.set(...at);
  m.renderOrder = 2;
  return m;
}
