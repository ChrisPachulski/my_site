// What is in the air of an inside: flames, sparks, steam, light that shows in the dust. All of it is added to what is behind it and none of it is lit.
const TONED = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';
const soft = (THREE, m) => Object.assign(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, ...m }));

// Flames: cards that turn to the eye about their upright. list: [x, y, z, half width, height, number of its own].
export function flames({ THREE }, list) {
  const [P, C, I] = [[], [], []];
  list.forEach(([x, y, z, w, h, s], i) => {
    for (const [a, b] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { P.push(x, y, z); C.push(a * w, b * h, s, h); }
    I.push(...[0, 1, 2, 0, 2, 3].map((k) => i * 4 + k));
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('card', new THREE.Float32BufferAttribute(C, 4));
  g.setIndex(I);
  const uniforms = { uTime: { value: 0 }, uUp: { value: 1 }, uHeart: { value: new THREE.Vector3(1, 0.60, 0.22) }, uRim: { value: new THREE.Vector3(1, 0.15, 0.02) } };
  const m = new THREE.Mesh(g, soft(THREE, {
    uniforms,
    vertexShader: 'attribute vec4 card; uniform float uUp; varying vec3 vAt; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vec2 to = normalize(cameraPosition.xz - w.xz); w.xz += vec2(to.y, -to.x) * card.x; w.y += card.y * uUp; vAt = vec3(card.x / max(abs(card.x), 1e-4), card.y / card.w, card.z); gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform float uTime; uniform float uUp; uniform vec3 uHeart; uniform vec3 uRim; varying vec3 vAt;
float h(vec2 p) { vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float n(vec2 p) { vec2 i = floor(p); vec2 g = fract(p); g = g * g * (3.0 - 2.0 * g); return mix(mix(h(i), h(i + vec2(1, 0)), g.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), g.x), g.y); }
void main() {
  float y = vAt.y; float s = vAt.z * 17.0; float t = uTime * (1.5 + 0.5 * h(vec2(s, 1.0)));
  float x = vAt.x + (n(vec2(y * 2.2 - t * 1.4, s)) - 0.5) * 1.5 * y;
  float body = 1.0 - abs(x) / (0.80 * pow(1.0 - y, 0.62) * (0.35 + 0.65 * smoothstep(0.0, 0.22, y)) + 0.001);
  float f = body + 1.25 * (n(vec2(x * 2.6 + s, y * 3.0 - t * 2.3)) - 0.55) + 0.55 * (n(vec2(x * 6.0 + s, y * 7.0 - t * 4.2)) - 0.5) - 0.35 * y;
  float a = smoothstep(0.02, 0.55, f) * smoothstep(0.0, 0.06, y) * smoothstep(1.0, 0.75, y);
  gl_FragColor = vec4(mix(uRim, uHeart, smoothstep(0.25, 1.0, f)) * a * (0.8 + 1.3 * smoothstep(0.6, 1.35, f)) * 0.46 * min(uUp, 1.4), a);
  ${TONED}
}`,
  }));
  m.frustumCulled = false;
  m.renderOrder = 6;
  return { mesh: m, uniforms };
}

// Sparks: thrown from a spot, or drifting up from a fire. burst(at, way, spread) starts them again.
export function sparks({ THREE }, many, { size = 0.012, life = 0.8, drift = false, tint = [1, 0.55, 0.18], fall = 9.8 } = {}) {
  const g = new THREE.BufferGeometry();
  const rnd = new Float32Array(many * 4).map((_, i) => { const v = Math.sin(i * 127.1 + many) * 43758.5453; return v - Math.floor(v); });
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(many * 3), 3));
  g.setAttribute('rnd', new THREE.BufferAttribute(rnd, 4));
  const uniforms = { uTime: { value: 0 }, uFrom: { value: -99 }, uAt: { value: new THREE.Vector3() }, uWay: { value: new THREE.Vector3(0, 2, 0) }, uSpread: { value: 1.5 }, uUp: { value: 1 }, uPx: { value: 900 }, uTint: { value: new THREE.Vector3(...tint) } };
  const m = new THREE.Points(g, soft(THREE, {
    uniforms,
    vertexShader: `attribute vec4 rnd; uniform float uTime; uniform float uFrom; uniform vec3 uAt; uniform vec3 uWay; uniform float uSpread; uniform float uPx; uniform float uUp; varying float vA;
void main() {
  vec3 r = rnd.xyz * 2.0 - 1.0; float life = ${life.toFixed(2)} * (0.4 + rnd.w * 0.9);
  float t = ${drift ? 'mod(uTime + rnd.x * 37.0, life)' : 'uTime - uFrom - rnd.w * 0.05'}; float k = t / life;
  vec3 p = uAt + (uWay + r * uSpread) * t - vec3(0.0, ${(fall / 2).toFixed(2)} * t * t, 0.0);
  ${drift ? 'p = uAt + vec3(r.x * uSpread, 0.0, r.z * uSpread * 1.6) * (0.5 + 0.5 * k) + vec3(sin(t * 3.0 + rnd.y * 40.0) * 0.10 * k, 0.0, cos(t * 2.6 + rnd.z * 50.0) * 0.10 * k) + uWay * t;' : ''}
  vA = (t < 0.0 || k > 1.0) ? 0.0 : (1.0 - k) * uUp;
  vec4 e = viewMatrix * vec4(p, 1.0); gl_Position = vA > 0.0 ? projectionMatrix * e : vec4(0.0, 0.0, 9.0, 1.0); gl_PointSize = clamp(${size.toFixed(4)} * (0.5 + rnd.y) * uPx / max(-e.z, 0.1), 1.0, 40.0);
}`,
    fragmentShader: 'uniform vec3 uTint; varying float vA; void main() { float r = length(gl_PointCoord - 0.5) * 2.0; float a = pow(max(1.0 - r, 0.0), 1.6) * vA; gl_FragColor = vec4(mix(uTint, vec3(1.0, 0.9, 0.7), a * 0.7) * a * 2.4, a); ' + TONED + ' }',
  }));
  m.frustumCulled = false;
  m.renderOrder = 7;
  return { mesh: m, uniforms, burst(at, way, spread) { uniforms.uAt.value.set(...at); uniforms.uWay.value.set(...way); uniforms.uSpread.value = spread; uniforms.uFrom.value = uniforms.uTime.value; } };
}

// Steam, or smoke: soft balls that rise and widen.
export function steam({ THREE }, many, { size = 0.5, life = 2.6, tint = [0.8, 0.85, 0.9], strength = 0.10 } = {}) {
  const s = sparks({ THREE }, many, { size, life, fall: -0.25, tint });
  s.mesh.material.fragmentShader = 'uniform vec3 uTint; varying float vA; void main() { float r = length(gl_PointCoord - 0.5) * 2.0; float a = pow(max(1.0 - r, 0.0), 1.4) * vA * ' + strength.toFixed(3) + '; gl_FragColor = vec4(uTint * a, a); ' + TONED + ' }';
  s.mesh.material.vertexShader = s.mesh.material.vertexShader.replace('1.0, 40.0', '1.0, 420.0').replace('(1.0 - k) * uUp', 'smoothstep(0.0, 0.15, k) * (1.0 - k) * uUp').replace('uPx / max', '(0.4 + 1.6 * k) * uPx / max');
  return s;
}

// Light that shows in the dust: from an opening (a corner of it and its two sides) along the light's way, for as far as it goes.
export function shaft({ THREE }, { corner, u, v, way, long, tint, strength = 0.12 }) {
  const V = (a) => new THREE.Vector3(...a);
  const [o, a, b, d] = [V(corner), V(u), V(v), V(way).multiplyScalar(long)];
  const at = (i, j, k) => o.clone().addScaledVector(a, i).addScaledVector(b, j).addScaledVector(d, k).toArray();
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([0, 1].flatMap((k) => [0, 1].flatMap((j) => [0, 1].flatMap((i) => at(i, j, k)))), 3));
  const faces = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]].flatMap(([p, q, r, s]) => [p, q, r, p, r, s]);
  const turned = a.clone().cross(b).dot(d) > 0;
  g.setIndex(turned ? faces.reduce((all, _, i) => (i % 3 ? all : [...all, faces[i], faces[i + 2], faces[i + 1]]), []) : faces);
  const to = new THREE.Matrix4().makeBasis(a, b, d).setPosition(o).invert();
  const uniforms = { uTo: { value: to }, uTint: { value: V(tint) }, uUp: { value: strength }, uTime: { value: 0 } };
  const m = new THREE.Mesh(g, soft(THREE, {
    uniforms, side: THREE.FrontSide,
    vertexShader: 'varying vec3 vW; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: `uniform mat4 uTo; uniform vec3 uTint; uniform float uUp; uniform float uTime; varying vec3 vW;
float h(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n(vec3 x) { vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h(i), h(i + vec3(1, 0, 0)), f.x), mix(h(i + vec3(0, 1, 0)), h(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h(i + vec3(0, 0, 1)), h(i + vec3(1, 0, 1)), f.x), mix(h(i + vec3(0, 1, 1)), h(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void main() {
  vec3 way = normalize(vW - cameraPosition);
  vec3 o = (uTo * vec4(vW + way * 0.001, 1.0)).xyz; vec3 r = (uTo * vec4(way, 0.0)).xyz;
  vec3 t = max((vec3(0.0) - o) / r, (vec3(1.0) - o) / r); float far = min(t.x, min(t.y, t.z));
  float sum = 0.0;
  for (int i = 0; i < 6; i++) { float s = far * (float(i) + 0.5) / 6.0; vec3 q = o + r * s; vec3 w = vW + way * s; vec2 e = smoothstep(vec2(0.0), vec2(0.16), q.xy) * smoothstep(vec2(1.0), vec2(0.84), q.xy); sum += e.x * e.y * (0.35 + 1.3 * n(w * vec3(1.6, 0.9, 1.6) + vec3(uTime * 0.05, -uTime * 0.07, 0.0))) * mix(1.0, 0.35, q.z); }
  float a = sum / 6.0 * far * uUp;
  gl_FragColor = vec4(uTint * a, a);
  ${TONED}
}`,
  }));
  m.renderOrder = 5;
  return { mesh: m, uniforms };
}

// What small lamps on a wall throw on it: a soft round each, facing out along +z, a little behind its flame. As many of them show as uLit says.
export function halos({ THREE }, at, { size = 0.17, tint = [1, 0.50, 0.16], strength = 0.5 } = {}) {
  const [P, C, I] = [[], [], []];
  at.forEach((v, i) => {
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { P.push(v.x + a * size, v.y + b * size, v.z); C.push(a, b, i); }
    I.push(...[0, 1, 2, 0, 2, 3].map((k) => i * 4 + k));
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('card', new THREE.Float32BufferAttribute(C, 3));
  g.setIndex(I);
  const uniforms = { uTime: { value: 0 }, uLit: { value: 0 }, uTint: { value: new THREE.Vector3(...tint).multiplyScalar(strength) } };
  const m = new THREE.Mesh(g, soft(THREE, {
    uniforms,
    vertexShader: 'attribute vec3 card; uniform float uLit; uniform float uTime; varying vec2 vC; varying float vA; void main() { vC = card.xy; vA = step(card.z + 0.5, uLit) * (0.92 + 0.08 * sin(uTime * 9.0 + card.z * 2.1)); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform vec3 uTint; varying vec2 vC; varying float vA; void main() { float r = length(vC); float a = (0.55 * pow(max(1.0 - r, 0.0), 2.0) + 0.9 * pow(max(1.0 - r * 3.2, 0.0), 2.0)) * vA; gl_FragColor = vec4(uTint * a, a); ' + TONED + ' }',
  }));
  m.frustumCulled = false;
  m.renderOrder = 6;
  return { mesh: m, uniforms };
}
