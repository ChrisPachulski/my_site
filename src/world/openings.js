// The slits' glass and the soft shade, and the setting down of what world-models/room/openings.mjs built (openings.glb): the windows, the
// door's passage, what hangs under the gallery. A chunk of its own, fetched with the carving. It imports nothing: order.js hands it
// what it draws with, so no part of the room's own chunk is split off for it.
//
//   default(tools)   { place, paints }
//   place(scene)     what is in the file, as order.js's carve() lists it: [the shell's group, the material's key, a geometry, turns, off the path]
//   paints(mode)     the two materials that are only here: glass and shade
const GAIN = 1.6;                                                    // openings.mjs took it out of the shade

// ---- the glass ----

// A day's country outside, met along the line of sight: sky and cloud, two ranges of hills, a line of trees 60 m off that
// slides over them as the visitor walks, and the grass between; at night only the dark of it, under the sky's own
// aurora. The panes stand each a little out of true. The colours are the town's as the door shows them, and the
// screen's own, as sky.js's are (no tone mapping).
const GLASS = `
varying vec3 vAt; varying vec3 vPane; uniform float night;
float h2(vec2 p) { vec3 a = fract(p.xyx * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float n2(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + 1.0), f.x), f.y); }
float f2(vec2 p) { return 0.55 * n2(p) + 0.29 * n2(p * 2.1 + 3.7) + 0.16 * n2(p * 4.3 + 9.1); }
void main() {
  vec2 cell = vec2(step(0.0, vPane.x), floor(vPane.y / vPane.z));
  vec2 in01 = vec2(fract(vPane.x / 0.138 + 1.0), fract(vPane.y / vPane.z));
  vec2 lean = vec2(h2(cell + 3.0), h2(cell + 17.0)) - 0.5;
  vec3 eye = normalize(vAt - cameraPosition);
  vec3 d = normalize(eye + 0.022 * vec3(lean.x * -eye.z, lean.y, lean.x * eye.x) + 0.006 * (n2(vPane.xy * vec2(23.0, 9.0)) - 0.5));
  float flat_ = max(length(d.xz), 1e-3);
  float az = atan(d.x, -d.z) * 6.0; float up = d.y / flat_;
  float px = fwidth(up) + 1e-4;
  ${'' /* The sky: deeper overhead, cloud in long banks. */}
  vec2 q = vec2(az * 0.9, up * 5.0 / (0.35 + up));
  float cloud = smoothstep(0.44, 0.72, f2(q * vec2(0.8, 1.3) + 4.0)) * smoothstep(0.02, 0.22, up);
  vec3 sky = mix(vec3(0.60, 0.74, 0.88), vec3(0.22, 0.42, 0.72), smoothstep(0.0, 1.1, up));
  vec3 c = mix(sky, mix(vec3(0.66, 0.72, 0.80), vec3(0.93, 0.93, 0.91), f2(q * 2.3 + 1.0)), 0.88 * cloud);
  float dark = 0.0;
  float far = 0.105 + 0.10 * f2(vec2(az * 1.5, 1.0)) + 0.016 * n2(vec2(az * 14.0, 2.0));
  float k = smoothstep(far + px, far - px, up);
  c = mix(c, mix(vec3(0.34, 0.47, 0.64), vec3(0.24, 0.37, 0.54), f2(vec2(az * 9.0, up * 40.0 + az * 6.0))), k); dark = max(dark, k * 0.75);
  float hill = 0.035 + 0.085 * f2(vec2(az * 0.9 + 7.0, 5.0));
  k = smoothstep(hill + px, hill - px, up);
  c = mix(c, mix(vec3(0.16, 0.22, 0.10), vec3(0.36, 0.38, 0.19), f2(vec2(az * 26.0, up * 150.0))), k); dark = max(dark, k * 0.9);
  ${'' /* The trees: where the line of sight is 60 m from the room's middle. */}
  float b = dot(vAt.xz, d.xz) / (flat_ * flat_);
  float s = -b + sqrt(max(b * b - (dot(vAt.xz, vAt.xz) - 3600.0) / (flat_ * flat_), 0.0));
  vec3 t = vAt + d * s;
  float round_ = atan(t.x, -t.z) * 60.0;
  float tree = 0.0; float lit = 0.0;
  for (int i = 0; i < 2; i++) {
    float wide = i == 0 ? 6.5 : 4.3;
    float id = floor(round_ / wide); float x = (fract(round_ / wide) - 0.5) * wide;
    float r = h2(vec2(id, float(i) + 2.0)); x -= (h2(vec2(id, 9.0)) - 0.5) * wide * 0.35;
    float tall = 3.0 + 8.0 * h2(vec2(id, float(i) + 5.0));
    float y = (t.y + 0.8) / tall;
    float ragged = 0.42 * (f2(vec2(round_, t.y) * 2.6) - 0.5) + 0.16 * (n2(vec2(round_, t.y) * 17.0) - 0.5);
    float half_ = r > 0.45 ? 0.13 * tall * pow(max(0.0, 1.0 - y), 0.55) * smoothstep(-0.05, 0.18, y)        ${'' /* a cypress */}
      : 0.36 * tall * sqrt(max(0.0, 1.0 - pow((y - 0.78) / 0.22, 2.0))) + 0.022 * tall * step(y, 0.62);         ${'' /* a stone pine */}
    float w = fwidth(round_) + 0.02;
    float on = r < 0.12 ? 0.0 : smoothstep(half_ + w, half_ - w, abs(x) + ragged * step(0.05, half_)) * step(y, 1.0);
    lit = mix(lit, clamp(0.42 + x / (0.4 * tall) + ragged * 2.4 + 0.5 * (y - 0.6), 0.0, 1.0), on); tree = max(tree, on);
  }
  ${'' /* The grass, out to the trees and on past them. */}
  float down = d.y < -1e-3 ? (-0.8 - vAt.y) / d.y : 1e4;
  vec2 g = vAt.xz + d.xz * down;
  k = smoothstep(px, -px, up + 0.004);
  vec3 lawn = mix(vec3(0.27, 0.32, 0.14), vec3(0.47, 0.45, 0.25), f2(g * 0.22)) * (0.8 + 0.4 * mix(0.5, f2(g * vec2(1.9, 2.3)), exp(-down / 30.0)));
  c = mix(c, mix(lawn, vec3(0.45, 0.48, 0.34), smoothstep(20.0, 160.0, down)), k); dark = max(dark, k * 0.92);
  c = mix(c, mix(vec3(0.05, 0.085, 0.045), vec3(0.20, 0.25, 0.11), lit), tree * step(down, 1e5) * (down < s ? 0.0 : 1.0)); dark = max(dark, tree * 0.95);
  ${'' /* Old glass: dust in the corners of a pane, a pale sheen aslant. */}
  vec2 e = min(in01, 1.0 - in01) * vec2(0.138, vPane.z);
  float dust = exp(-min(e.x, e.y) / 0.010);
  float sheen = pow(1.0 - abs(dot(eye.xz, normalize(vAt.xz))), 3.0);
  k = fract(in01.x * 0.33 + in01.y * 0.8 + 3.0 * h2(cell + 5.0) + dot(eye, vec3(2, 1, 2)));
  sheen += 0.32 * smoothstep(0.35, 0.5, k) * smoothstep(0.75, 0.55, k) * h2(cell + 60.0);
  c = mix(c, vec3(0.70, 0.67, 0.60), 0.30 * dust + 0.35 * sheen + 0.04 * h2(cell + 40.0));
  gl_FragColor = mix(vec4(c, 1.0), vec4(vec3(0.030, 0.022, 0.065) + vec3(0.05, 0.045, 0.09) * (0.5 * dust + sheen), min(1.0, dark + 0.30 * dust + 0.35 * sheen)), night);
  #include <colorspace_fragment>
}`;

export default ({ THREE, color, canvasTex, Stone, climb }) => ({
  // A mesh's name says where it belongs and the turns it is set at.
  place(scene) {
    const turns = { once: [[0, 0]], piers: [0, 1, 2, 3, 4, 5, 6, 7].map((i) => [45 * i, 0]), all: climb(7), climb: climb(6), later: climb(6).slice(1) };
    // The passage's floor is the room's own paving (paving.js), in place of the slabs the model has: the threshold, 60 mm up between
    // the pilasters' feet, and the way on out to the porch.
    const floor = new Stone();
    const [z0, z1, z2] = [12.207, 15.7575, 19.0];
    const level = (w, a, b, y) => floor.face([[-w, y, a], [w, y, a], [w, y, b], [-w, y, b]], Array(4).fill([0, 1, 0]));
    const riser = (z, s) => floor.face([[-2.5, 0, z], [2.5, 0, z], [2.5, 0.06, z], [-2.5, 0.06, z]], Array(4).fill([0, 0.8, 0.6 * s]));      // lit as the top is, nearly
    level(2.5, z0, z1, 0.06);
    level(2.36, z1, z2, 0.002);
    riser(z0, -1);
    riser(z1, 1);
    return scene.children.filter((o) => !/-sill/.test(o.name)).map((o) => {
      const [group, key, set] = o.name.split('-');
      const drawn = key === 'shade' || key === 'glass';
      const s = new Stone();
      o.updateMatrix();
      s.part(o.geometry, o.matrix, drawn ? 1 : GAIN);
      const geo = s.geometry();
      if (drawn) geo.setAttribute('uv', new THREE.Float32BufferAttribute(s.col.filter((_, i) => i % 3 < 2), 2));
      return [group, key, geo, turns[set], true];
    }).concat([['door', 'sill', floor.geometry(), turns.once, true]]);
  },
  paints(mode) {
    const dayTime = mode === 'day';
    // The shade under the furniture is drawn by the same kind of material (stations/_made.js contact): no program is added.
    const map = canvasTex(64, 64, (g, w, h) => {
      const px = g.createImageData(w, h);
      const soft = (v) => Math.min(1, 1.4 * Math.sin(Math.PI * v) ** 2);
      for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) px.data[(y * w + x) * 4 + 3] = 255 * soft((x + 0.5) / w) * soft((y + 0.5) / h);
      g.putImageData(px, 0, 0);
    }, { mips: false });
    return {
      glass: new THREE.ShaderMaterial({
        uniforms: { night: { value: dayTime ? 0 : 1 } },
        vertexShader: 'varying vec3 vAt; varying vec3 vPane; void main() { vec4 w = modelMatrix * vec4(position, 1.0); vAt = w.xyz; vPane = vec3((uv.x - 0.5) * 0.304, uv.y * 7.944 + 0.001, 0.3972); gl_Position = projectionMatrix * viewMatrix * w; }',
        fragmentShader: GLASS,
        transparent: true,
        depthWrite: false,
        side: THREE.DoubleSide,
      }),
      shade: new THREE.MeshBasicMaterial({ map, color: color(dayTime ? '#2a1d0e' : '#000000'), transparent: true, opacity: dayTime ? 0.62 : 0.5, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }),
    };
  },
});
