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

// The flames of small lamps, all in one draw: a drop of light on each wick, pale in its heart, blue at its foot, and a little glow round it.
// at: [x, y, z, x, y, z ...], where each stands, over the room's floor; ground: that floor.
export function wicks({ THREE }, at, ground, high = 0.078) {
  const n = at.length / 3;
  const feet = Float32Array.from(at, (v, i) => (i % 3 === 1 ? v + ground : v));
  const seeds = Float32Array.from({ length: n }, (_, i) => (i * 0.618) % 1);
  const g = many(THREE, { position: [[-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3], index: [0, 1, 2, 0, 2, 3] }, n, [['aFoot', feet, 3], ['aSeed', seeds, 1]]);
  const uniforms = { uTime: { value: 0 }, uHigh: { value: high } };
  const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
    uniforms, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: 'attribute vec3 aFoot; attribute float aSeed; uniform float uHigh; varying vec2 vS; varying float vSeed; void main() { vec4 w = modelMatrix * vec4(aFoot, 1.0); vec2 to = normalize(cameraPosition.xz - w.xz); w.xz += (vec2(to.y, -to.x) * position.x + to * 0.02) * uHigh * vec2(1.5); w.y += (position.y * 1.5 + 0.5) * uHigh; vS = vec2(position.x * 1.5, position.y * 1.5 + 0.5); vSeed = aSeed; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform float uTime; varying vec2 vS; varying float vSeed;
void main() {
  float t = uTime * 5.0 + vSeed * 40.0; float y = vS.y / (0.94 + 0.07 * sin(t * 1.3) + 0.04 * sin(t * 3.1));
  float x = vS.x + 0.055 * y * y * (sin(t * 0.8 - y * 2.5) + 0.5 * sin(t * 2.3 - y * 5.0));
  float k = clamp(y, 0.0, 1.0); float wide = 0.175 * pow(k, 0.55) * pow(1.0 - k, 0.75) * 1.9; float inside = 1.0 - abs(x) / max(wide, 1e-3);
  float body = smoothstep(0.0, 0.45, inside) * step(0.0, y) * step(y, 1.0); float heart = smoothstep(0.25, 0.95, inside) * smoothstep(0.10, 0.34, y) * smoothstep(0.95, 0.45, y);
  float glow = exp(-dot(vec2(x, (y - 0.45) * 0.8), vec2(x, (y - 0.45) * 0.8)) * 5.5) - 0.035;
  vec3 c = mix(vec3(1.0, 0.36, 0.06), vec3(1.0, 0.80, 0.42), heart) * body * (0.55 + 1.15 * heart); c = mix(c, vec3(0.10, 0.16, 0.60) * body, smoothstep(0.24, 0.03, y) * 0.8);
  c += vec3(1.0, 0.42, 0.12) * max(glow, 0.0) * 0.20 * smoothstep(1.5, 0.9, length(vec2(vS.x, vS.y - 0.5)));
  gl_FragColor = vec4(c, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`,
  }));
  mesh.name = 'wicks';
  mesh.frustumCulled = false;
  mesh.renderOrder = 6;
  return { mesh, uniforms };
}
