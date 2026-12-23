// What crosses the oculus at each switch of the register: a flock by day, the dragon after hours, once.
// A chunk of its own, fetched when the visitor first reaches for the switch (engine.js).
//
//   fly(ctx)    ctx = { THREE, rig, renderer, camera, room, sun, tween, gone }; the crossing, over the room's own tween, so
//               frames are asked for only while it runs. Resolves a stop() that takes it away at once.
//
// The creatures are made here, a few hundred triangles, and bent on their vertices each frame. The document
// camera seldom sees the oculus itself, so what the room shows of them everywhere is their light: by day the flock
// is in the sun's shadow map (which any running tween redraws, engine.js), and its shadows run over the disc of
// sun on the floor; after hours the dragon dims the light that falls through the oculus, and its shadow
// goes over the seal.

const DAY_MS = 3600;
const NIGHT_MS = 5200;
const TAU = Math.PI * 2;

// A shape under construction: points with a paint, a part and how far they glow.
function shape() {
  const at = [];
  const paint = [];
  const index = [];
  const point = (p, c, thin = 0) => { at.push(...p); paint.push(c.r, c.g, c.b, thin); return at.length / 3 - 1; };
  // Rings of n points along a line of stations [z, x, y, across, up], closed at both ends.
  const tube = (stations, n, c, thin = 0) => {
    let last = null;
    for (const [z, x, y, rx, ry] of stations) {
      const ring = Array.from({ length: n }, (_, i) => point([x + Math.cos((i / n) * TAU) * rx, y + Math.sin((i / n) * TAU) * ry, z], typeof c === 'function' ? c(Math.sin((i / n) * TAU), z) : c, thin));
      if (last) for (let i = 0; i < n; i += 1) { const j = (i + 1) % n; index.push(last[i], ring[i], last[j], last[j], ring[i], ring[j]); }
      last = ring;
    }
  };
  // A rod between two points, tapering.
  const rod = (a, b, ra, rb, c) => {
    const n = 5;
    const d = a.map((v, i) => b[i] - v);
    const l = Math.hypot(...d);
    const up = Math.abs(d[1]) > 0.9 * l ? [1, 0, 0] : [0, 1, 0];
    const u = [d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2], d[0] * up[1] - d[1] * up[0]];
    const ul = Math.hypot(...u);
    const s = u.map((v) => v / ul);
    const t = [d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]].map((v) => v / l);
    const rings = [[a, ra], [b, rb]].map(([p, r]) => Array.from({ length: n }, (_, i) => { const k = (i / n) * TAU; return point(p.map((v, j) => v + (s[j] * Math.cos(k) + t[j] * Math.sin(k)) * r), c); }));
    for (let i = 0; i < n; i += 1) { const j = (i + 1) % n; index.push(rings[0][i], rings[1][i], rings[0][j], rings[0][j], rings[1][i], rings[1][j]); }
  };
  const face = (...ids) => { for (let i = 1; i < ids.length - 1; i += 1) index.push(ids[0], ids[i], ids[i + 1]); };
  return { at, paint, index, point, tube, rod, face };
}

// ---- a bird: 1 m across the wings at size 1, flying toward +z ----

function bird(color) {
  const s = shape();
  const body = color('#efece4');
  const back = color('#c9c7c4');
  const tip = color('#4a4a50');
  s.tube([[0.32, 0, 0, 0.006, 0.006], [0.26, 0, 0.004, 0.026, 0.028], [0.21, 0, 0.006, 0.04, 0.04], [0.1, 0, 0, 0.066, 0.062], [-0.02, 0, 0, 0.066, 0.06], [-0.14, 0, 0.004, 0.04, 0.036], [-0.22, 0, 0.006, 0.016, 0.012]], 7, (up) => (up > 0.3 ? back : body));
  const tail = [[-0.012, -0.17], [-0.07, -0.33], [-0.03, -0.35], [0.03, -0.35], [0.07, -0.33], [0.012, -0.17]].map(([x, z]) => s.point([x, 0.004, z], body, 0.6));
  s.face(...tail);
  for (const side of [-1, 1]) {
    // [out, leading edge, trailing edge]
    const ribs = [[0.03, 0.12, -0.06], [0.12, 0.155, -0.075], [0.21, 0.17, -0.06], [0.3, 0.135, -0.05], [0.4, 0.05, -0.075], [0.47, -0.03, -0.1], [0.5, -0.085, -0.115]];
    let last = null;
    for (const [x, front, rear] of ribs) {
      const c = x > 0.38 ? tip : body;
      const row = [front, (front + rear) / 2, rear].map((z, i) => s.point([side * x, 0.006, z], i === 0 && x < 0.3 ? back : c, i === 0 ? 0.1 : 0.7));
      if (last) for (let i = 0; i < 2; i += 1) s.face(last[i], row[i], row[i + 1], last[i + 1]);
      last = row;
    }
  }
  return s;
}

// ---- the dragon: 9 m across and 11 m from nose to tail at size 1, toward +z ----

const SIZE = 0.84;
const SHOULDER = 0.42;
const WRIST = 2.15;
function dragon(color) {
  const s = shape();
  const hide = color('#8a1f24');
  const belly = color('#c79632');
  const skin = color('#7c1a2a');
  const edgeSkin = color('#c8482c');
  const bone = color('#3a0d18');
  const horn = color('#d9c9a0');
  const coal = color('#ffb060', 1.5);
  const scales = (up, z) => (up < -0.8 ? belly.clone().multiplyScalar(z > 0.4 ? 1 : 0.8) : up < -0.4 ? belly.clone().lerp(hide, 0.6) : hide);
  s.tube([[3.35, 0, 0.1, 0.1, 0.09], [2.9, 0, 0.1, 0.13, 0.13], [2.4, 0, 0.05, 0.17, 0.17], [1.9, 0, 0, 0.23, 0.23], [1.45, 0, -0.03, 0.34, 0.34], [1.0, 0, -0.05, 0.48, 0.46], [0.5, 0, -0.06, 0.55, 0.52], [0, 0, -0.05, 0.52, 0.5], [-0.5, 0, -0.02, 0.45, 0.42], [-1.0, 0, 0, 0.38, 0.35],
    [-1.5, 0, 0, 0.29, 0.27], [-2.1, 0, 0, 0.22, 0.2], [-2.8, 0, 0, 0.16, 0.15], [-3.5, 0, 0, 0.115, 0.11], [-4.3, 0, 0, 0.08, 0.075], [-5.1, 0, 0, 0.05, 0.05], [-5.9, 0, 0, 0.025, 0.025]], 12, scales);
  // the blade at the tail's end
  s.face(...[[0, -5.7], [0.34, -6.15], [0.1, -6.2], [0, -6.75], [-0.1, -6.2], [-0.34, -6.15]].map(([x, z]) => s.point([x, 0, z], bone, 0.2)));
  // the head: brow, muzzle, jaw, two pairs of horns, a frill, the throat's fire
  s.tube([[3.2, 0, 0.1, 0.12, 0.12], [3.42, 0, 0.13, 0.25, 0.19], [3.62, 0, 0.14, 0.27, 0.18], [3.82, 0, 0.12, 0.18, 0.12], [4.12, 0, 0.09, 0.145, 0.09], [4.36, 0, 0.08, 0.13, 0.08], [4.44, 0, 0.07, 0.06, 0.04]], 8, hide);
  s.tube([[3.4, 0, -0.06, 0.17, 0.05], [3.7, 0, -0.1, 0.15, 0.05], [4.1, 0, -0.12, 0.1, 0.035], [4.3, 0, -0.1, 0.05, 0.02]], 6, belly);
  s.tube([[3.5, 0, 0.0, 0.06, 0.03], [3.8, 0, -0.02, 0.09, 0.04], [4.2, 0, -0.015, 0.06, 0.03]], 5, coal, 2);
  for (const m of [-1, 1]) {
    s.rod([m * 0.17, 0.22, 3.4], [m * 0.42, 0.42, 2.72], 0.065, 0.012, horn);
    s.rod([m * 0.24, 0.12, 3.42], [m * 0.52, 0.12, 3.02], 0.045, 0.01, horn);
    s.face(...[[0.22, 3.36], [0.44, 3.2], [0.36, 3.08], [0.42, 2.94], [0.18, 3.05]].map(([x, z]) => s.point([m * x, 0.08, z], skin, 0.8)));
    s.face(...[[0.2, 0.2, 3.72], [0.3, 0.16, 3.66], [0.24, 0.2, 3.58]].map((p) => s.point([m * p[0], p[1], p[2]], coal, 2)));
    // legs folded back, and their claws
    for (const [z, x, l, r] of [[0.95, 0.4, 0.75, 0.12], [-0.85, 0.34, 1.05, 0.15]]) {
      s.rod([m * x, -0.22, z], [m * (x + 0.24), -0.42, z - l * 0.55], r, r * 0.6, hide);
      s.rod([m * (x + 0.24), -0.42, z - l * 0.55], [m * (x + 0.12), -0.4, z - l], r * 0.6, r * 0.35, hide);
      for (const k of [-1, 0, 1]) s.rod([m * (x + 0.12), -0.4, z - l], [m * (x + 0.12) + k * 0.09, -0.42, z - l - 0.24], 0.035, 0.006, horn);
    }
    // the wing: arm, wrist, four fingers, and the skin between them, drawn in between their tips
    const arm = [m * SHOULDER, 0.18, 0.75];
    const elbow = [m * 1.25, 0.2, 0.25];
    const wrist = [m * WRIST, 0.2, 1.25];
    const tips = [[4.75, 0.1, 0.35], [4.1, 0.1, -1.15], [2.95, 0.1, -1.9], [1.7, 0.1, -1.85]].map(([x, y, z]) => [m * x, y, z]);
    const root = [m * 0.36, 0.06, -1.15];
    s.rod(arm, elbow, 0.13, 0.09, hide);
    s.rod(elbow, wrist, 0.09, 0.07, hide);
    s.rod(wrist, [m * (WRIST + 0.02), 0.2, 1.62], 0.05, 0.008, horn);
    for (const t of tips) {
      const mid = [wrist[0] + (t[0] - wrist[0]) * 0.5, 0.2, wrist[2] + (t[2] - wrist[2]) * 0.5 + 0.12];
      const low = ([x, y, z]) => [x, y - 0.1, z];                      // under the skin, where the room sees them
      s.rod(low(wrist), low(mid), 0.055, 0.042, bone);
      s.rod(low(mid), low(t), 0.042, 0.012, bone);
    }
    const edge = [...tips, root];
    const N = 5;
    const M = 4;
    const from = (k) => (k < 4 ? wrist : arm);
    const spoke = (k, f) => { const a = from(k); const b = edge[k]; const bow = k < 4 ? 0.12 * 4 * f * (1 - f) : 0; return [a[0] + (b[0] - a[0]) * f, 0.17, a[2] + (b[2] - a[2]) * f + bow]; };
    for (let k = 0; k < 4; k += 1) {
      let last = null;
      for (let i = 0; i <= N; i += 1) {
        const u = i / N;
        const row = [];
        for (let j = 0; j <= M; j += 1) {
          const f = j / M;
          const p = spoke(k, f);
          const q = k === 3 && j === 0 ? elbow : spoke(k + 1, f);
          const sag = 1 - 0.22 * 4 * u * (1 - u) * f;                 // the edge hangs in between two tips
          const a = from(k);
          const x = p[0] + (q[0] - p[0]) * u;
          const z = p[2] + (q[2] - p[2]) * u;
          const ax = a[0] + (from(k + 1)[0] - a[0]) * u;
          const az = a[2] + (from(k + 1)[2] - a[2]) * u;
          row.push(s.point([ax + (x - ax) * sag, 0.17 - 0.1 * f, az + (z - az) * sag], skin.clone().lerp(edgeSkin, f * f), 0.25 + 0.75 * f * (0.7 + 0.3 * Math.sin(u * Math.PI))));
        }
        if (last) for (let j = 0; j < M; j += 1) s.face(last[j], row[j], row[j + 1], last[j + 1]);
        last = row;
      }
    }
    // the skin before the arm, from the neck to the wrist
    s.face(...[[1.25, 0.25], [SHOULDER, 0.75], [SHOULDER, 1.4], [0.8, 1.02], [1.25, 0.88], [1.75, 1.0], [WRIST, 1.25]].map(([x, z]) => s.point([m * x, 0.18, z], skin, 1)));
  }
  return s;
}

// A wing's bend: the arm turns at the shoulder by a, the hand by b more at the wrist. Out is the distance from the middle.
function bend(out, y, shoulder, wrist, a, b, to) {
  if (out <= shoulder) { to[0] = out; to[1] = y; return; }
  const arm = Math.min(out, wrist) - shoulder;
  const hand = Math.max(0, out - wrist);
  to[0] = shoulder + arm * Math.cos(a) + hand * Math.cos(a + b) - y * Math.sin(a);
  to[1] = arm * Math.sin(a) + hand * Math.sin(a + b) + y * Math.cos(a);
}

const VERTEX = 'attribute vec4 paint; varying vec4 vPaint; varying vec3 vAt; void main() { vPaint = paint; vec4 w = modelMatrix * vec4(position, 1.0); vAt = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }';
// Flat shaded from what the card knows of the surface. below: the light the room and its floor throw up; sky: the sky's;
// through: what of the sky a thin part lets by (paint.a), toward aside in bands; rim: the sky round an edge.
const FRAGMENT = `uniform vec3 below; uniform vec3 sky; uniform vec3 through; uniform vec3 rim; uniform vec3 aside; varying vec4 vPaint; varying vec3 vAt;
void main() {
  vec3 n = normalize(cross(dFdx(vAt), dFdy(vAt)));
  vec3 e = normalize(cameraPosition - vAt);
  if (dot(n, e) < 0.0) n = -n;
  vec3 c = vPaint.rgb * (mix(below, sky, smoothstep(-0.7, 0.9, n.y)) + through * mix(vec3(1.0), aside, 0.5 + 0.5 * sin(vAt.x * 0.45 + vAt.z * 0.2)) * min(vPaint.a, 1.0) * max(-n.y, 0.0));
  c += rim * pow(1.0 - abs(dot(n, e)), 3.0) * (1.0 - min(vPaint.a, 1.0));
  if (vPaint.a > 1.5) c = vPaint.rgb;
  gl_FragColor = vec4(c, 1.0);
  #include <colorspace_fragment>
}`;

function creature({ THREE }, s, count, light) {
  const n = s.at.length / 3;
  const g = new THREE.BufferGeometry();
  const at = new THREE.BufferAttribute(new Float32Array(n * 3 * count), 3);
  at.setUsage(35048);                                                // three's DynamicDrawUsage, which rig.js does not hand on
  const paint = new Float32Array(n * 4 * count);
  const index = [];
  for (let k = 0; k < count; k += 1) {
    paint.set(s.paint, k * n * 4);
    for (const i of s.index) index.push(i + k * n);
  }
  g.setAttribute('position', at);
  g.setAttribute('paint', new THREE.BufferAttribute(paint, 4));
  g.setIndex(index);
  const uniforms = Object.fromEntries(Object.entries(light).map(([k, c]) => [k, { value: c }]));
  const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms, vertexShader: VERTEX, fragmentShader: FRAGMENT, side: THREE.DoubleSide, toneMapped: false, fog: false }));
  mesh.frustumCulled = false;
  return { mesh, at, n };
}

// ---- the crossings ----

// The flock: a loose skein, from the east over the oculus and away to the west, each at its own beat.
function flock(ctx) {
  const { THREE, rig, sun, room } = ctx;
  const s = bird(rig.color);
  const seats = [[0, 0, 0], [-1.25, 0.3, 0.95], [-1.45, -0.2, -0.9], [-2.6, 0.1, 1.75], [-2.7, 0.35, -1.6], [-3.9, -0.15, 0.35], [-4.3, 0.2, 2.3], [-5.1, 0, -1.2], [-6.3, 0.25, 0.9]];
  const { mesh, at, n } = creature(ctx, s, seats.length, { below: rig.color('#a9b0b8', 0.62), sky: rig.color('#ffffff', 0.95), through: rig.color('#fff1d8', 0.35), aside: rig.color('#ffffff'), rim: rig.color('#ffffff', 0.12) });
  mesh.castShadow = true;
  const way = new THREE.Vector3(-1, 0, -0.32).normalize();
  const side = new THREE.Vector3(-way.z, 0, way.x);
  // Over the oculus where the sun comes down through it, so their shadows run across its disc on the floor.
  const over = new THREE.Vector3(0, 19.2, 0).addScaledVector(sun, 2.2 / sun.y).setY(19.2);
  const shaft = room.scene.getObjectByName('shaft')?.material.uniforms.tint.value;
  const whole = shaft?.clone();
  const to = [0, 0];
  const p = new THREE.Vector3();
  return {
    parts: [mesh],
    ms: DAY_MS,
    step(k) {
      const t = (k * DAY_MS) / 1000;
      let through = 0;
      seats.forEach(([back, up, off], b) => {
        const beat = t * (13 + 1.7 * (b % 4)) + b * 2.4;
        const glide = 0.35 + 0.65 * Math.max(0, Math.sin(t * 2.1 + b * 1.3));    // a few beats, then the wings held
        const a = 0.12 + 0.62 * glide * Math.sin(beat);
        const w = -0.2 + 0.5 * glide * Math.sin(beat - 1.1);
        const size = 1.25 + 0.17 * ((b * 7) % 4);
        const turn = 0.16 * Math.sin(b * 2.7 + t * 0.9);               // each a little off the flock's way
        const [cos, sin] = [Math.cos(turn), Math.sin(turn)];
        p.copy(over).addScaledVector(way, -9.5 + 7.2 * t + back).addScaledVector(side, off + 0.25 * Math.sin(t * 1.7 + b));
        p.y += up + 0.18 * Math.sin(t * 2.3 + b * 2);
        through += Math.exp(-(((p.x - over.x) ** 2 + (p.z - over.z) ** 2) / 7));
        const roll = 0.34 * Math.sin(t * 1.4 + b * 1.7);
        for (let i = 0; i < n; i += 1) {
          const x = s.at[i * 3];
          const m = Math.sign(x) || 1;
          bend(Math.abs(x), s.at[i * 3 + 1], 0.03, 0.24, a + m * roll, w, to);
          const z = (s.at[i * 3 + 2] * cos - m * to[0] * sin) * size;
          const across = (m * to[0] * cos + s.at[i * 3 + 2] * sin) * size;
          at.setXYZ(b * n + i, p.x + way.x * z + side.x * across, p.y + (to[1] + m * to[0] * roll * 0.8) * size, p.z + way.z * z + side.z * across);
        }
      });
      at.needsUpdate = true;
      shaft?.copy(whole).multiplyScalar(1 - 0.06 * through);           // and the column of light they cross
    },
    end() { shaft?.copy(whole); },
  };
}

// The dragon, out of the south-east and over: slow beats, the head carried low.
function great(ctx) {
  const { THREE, rig, renderer, room } = ctx;
  const s = dragon(rig.color);
  const { mesh, at, n } = creature(ctx, s, 1, { below: rig.color('#b590c8', 0.8), sky: rig.color('#3a4fa0', 0.5), through: rig.color('#ff6a9a', 0.9), aside: rig.color('#5a4ad0'), rim: rig.color('#2fb4d6', 0.16) });
  const way = new THREE.Vector3(-0.55, 0, -1).normalize();
  const side = new THREE.Vector3(-way.z, 0, way.x);
  const p = new THREE.Vector3();
  const to = [0, 0];

  // Its shadow: the shape from above in a small picture, laid on the floor, blurred and only where the oculus's light falls.
  // (1008: three's LinearMipmapLinearFilter, which rig.js does not hand on.)
  const target = new THREE.WebGLRenderTarget(512, 512, { generateMipmaps: true, minFilter: 1008 });
  const above = new THREE.OrthographicCamera(-7.5, 7.5, 7.5, -7.5, 0, 40);
  const plain = new THREE.Scene();
  const dark = new THREE.Mesh(mesh.geometry, new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, toneMapped: false, fog: false }));
  dark.frustumCulled = false;
  plain.add(dark);
  const cast = new THREE.Mesh(new THREE.PlaneGeometry(22, 22), new THREE.ShaderMaterial({
    uniforms: { shape: { value: target.texture }, over: { value: new THREE.Vector2() } },
    vertexShader: 'varying vec2 vAt; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vAt = w.xz; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: 'uniform sampler2D shape; uniform vec2 over; varying vec2 vAt; void main() { vec2 q = (vAt - over) / 15.0 * vec2(1.0, -1.0) + 0.5; float a = 0.0; for (int i = 0; i < 8; i++) { float k = float(i) * 0.7854; a += textureLod(shape, q + vec2(cos(k), sin(k)) * 0.004, 0.5).r; } a *= 0.125 * (1.0 - smoothstep(7.0, 11.0, length(vAt))); if (abs(q.x - 0.5) > 0.48 || abs(q.y - 0.5) > 0.48) a = 0.0; gl_FragColor = vec4(0.012, 0.008, 0.03, 0.8 * a); }',
    transparent: true, depthWrite: false, toneMapped: false, fog: false,
  }));
  cast.rotation.x = -Math.PI / 2;
  cast.position.y = 0.012;
  cast.renderOrder = -1;
  // What falls through the oculus: the pool on the seal, and the column of light over it.
  const dims = [];
  room.scene.traverse((o) => {
    if (o.isSpotLight && o.position.y > 20) dims.push([(k) => { o.intensity = k; }, o.intensity]);
    if (o.name === 'shaft') { const c = o.material.uniforms.tint.value; const was = c.clone(); dims.push([(k) => c.copy(was).multiplyScalar(k), 1]); }
  });
  const lit = room.scene.environmentIntensity;                         // and the stone's share of the sky
  dims.push([(k) => { room.scene.environmentIntensity = lit * (0.4 + 0.6 * k); }, 1]);
  return {
    parts: [mesh, cast],
    ms: NIGHT_MS,
    step(k) {
      const t = (k * NIGHT_MS) / 1000;
      const beat = (t - 2.3) * 3.1 + Math.PI;                          // the wings are level as it is overhead
      const a = 0.14 + 0.46 * Math.sin(beat);
      const w = -0.12 + 0.42 * Math.sin(beat - 1.0);
      const far = -14 + 6.1 * t;                                      // the shoulders, along the way, from the oculus's middle
      p.set(0, 23.2 + 0.28 * Math.sin(beat - 1.7), 0).addScaledVector(way, far);
      const roll = 0.1 * Math.sin(t * 1.1 - 0.6);
      for (let i = 0; i < n; i += 1) {
        const x = s.at[i * 3];
        const z = s.at[i * 3 + 2];
        const m = Math.sign(x) || 1;
        bend(Math.abs(x), s.at[i * 3 + 1], SHOULDER, WRIST, a + m * roll, w, to);
        const tail = Math.max(0, -z - 0.6);
        const neck = Math.max(0, z - 1.2);
        const sway = 0.075 * tail * Math.sin(t * 2.4 + z * 0.75) + 0.05 * neck * neck * Math.sin(t * 0.9 - 0.5);
        const lift = 0.05 * tail * Math.sin(t * 3.1 + z * 0.6) - 0.018 * neck * neck;
        const across = m * to[0] + sway;
        at.setXYZ(i, p.x + (way.x * z + side.x * across) * SIZE, p.y + (to[1] + lift) * SIZE, p.z + (way.z * z + side.z * across) * SIZE);
      }
      at.needsUpdate = true;
      above.position.set(p.x, 40, p.z);
      above.up.set(0, 0, 1);
      above.lookAt(p.x, 0, p.z);
      const was = renderer.getRenderTarget();
      const shadows = renderer.shadowMap.needsUpdate;
      renderer.shadowMap.needsUpdate = false;
      renderer.setRenderTarget(target);
      const clear = renderer.getClearColor(new THREE.Color());
      renderer.setClearColor(0x000000, 1);
      renderer.clear();
      renderer.render(plain, above);
      renderer.setClearColor(clear);
      renderer.setRenderTarget(was);
      renderer.shadowMap.needsUpdate = shadows;
      cast.material.uniforms.over.value.set(p.x, p.z);
      const cover = Math.exp(-((far / 3.4) ** 2));
      for (const [set, whole] of dims) set(whole * (1 - 0.6 * cover));
    },
    end() {
      for (const [set, whole] of dims) set(whole);
      target.dispose();
      dark.material.dispose();
    },
  };
}

export async function fly(ctx) {
  const { THREE, renderer, camera, room, tween, gone } = ctx;
  const act = room.mode === 'day' ? flock(ctx) : great(ctx);
  const group = new THREE.Group();
  group.name = 'crossing';
  group.add(...act.parts);
  let over = false;
  let cancel = null;
  const stop = () => {
    if (over) return;
    over = true;
    cancel?.();
    act.end?.();
    group.removeFromParent();
    for (const m of act.parts) { m.geometry.dispose(); m.material.dispose(); }
  };
  await renderer.compileAsync(group, camera, room.scene);
  if (gone()) {
    stop();
    return stop;
  }
  act.step(0);
  room.scene.add(group);
  cancel = tween(act.ms, (k) => { if (k < 1) act.step(k); else stop(); }, (k) => k);
  return stop;
}
