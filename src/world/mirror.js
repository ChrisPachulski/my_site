// What the floor knows of the room that stands on it, worked out when a register is built and kept as two small pictures:
//
//   contactMap(renderer, scene)   how much of the room's broad light reaches each spot of the floor past what stands on it
//                                 or hangs low over it: the piers, the stair's foot, a table's legs and its top
//   shadeSky(renderer, scene)    the shadow map of the light from the oculus, drawn once
//   createMirror(...)             what a polished floor gives back: the room seen from the middle of its floor, and the card.
//                                 The floor's shader (paving.js) meets its mirrored ray with the drum, the bays or the dome
//                                 and looks up what is there, so nothing is drawn twice in a frame
//
// Neither is drawn again: what stands in the room does not move. The card does, and its picture is one the shader turns with it.
import { THREE, DOME, rig } from './engine.js';

const { FullScreenQuad } = rig;

// ---- the coffers' own shade ----

// The dome's shader (dome.js) works out what light a spot in a coffer gets, and for that it has to know where in its coffer the
// spot is: across it and up it (0 to 1 of its cell), how many steps deep, and how wide the cell is in metres (with ten for its ring). Each corner of the
// dome is given that here, in the order pantheon.js lays them down: the rib round a coffer, then a riser and a tread for each
// step, then the panel. The smaller coffers near the top are cut deeper on the way, or from the floor their steps close up.
const FIELD = { u: 0.09, foot: 0.085, head: 0.075 };                 // these two as pantheon.js has them
const STEP = { u: 0.062, foot: 0.07, head: 0.04 };
export const DEEPER = 0.175;                                          // of a step's depth, more for each ring up
export function shadeCoffers(mesh) {
  const pos = mesh.geometry.getAttribute('position');
  const col = mesh.geometry.getAttribute('color');
  const each = 24 * (2 * DOME.steps) + 6;                            // corners to a coffer
  const cell = new Float32Array(pos.count * 4);
  mesh.geometry.setAttribute('sbCell', new THREE.BufferAttribute(cell, 4));
  if (pos.count < each * DOME.per * DOME.rows.length) return;
  const rect = (j) => [FIELD.u + STEP.u * j, 1 - FIELD.u - STEP.u * j, FIELD.foot + STEP.foot * j, 1 - FIELD.head - STEP.head * j];
  const corners = ([u0, u1, v0, v1], deep) => [[u0, v0, deep], [u1, v0, deep], [u1, v1, deep], [u0, v1, deep]];
  const plan = [];                                                   // u, v and steps deep of a coffer's corners, in order
  const quad = (a, b, c, d) => plan.push(a, b, c, a, c, d);
  const ring = (o, i) => { for (let e = 0; e < 4; e += 1) { const f = (e + 1) % 4; quad(o[e], o[f], i[f], i[e]); } };
  ring(corners([0, 1, 0, 1], 0), corners(rect(0), 0));
  for (let j = 0; j < DOME.steps; j += 1) {
    ring(corners(rect(j), j), corners(rect(j), j + 1));
    if (j + 1 < DOME.steps) ring(corners(rect(j), j + 1), corners(rect(j + 1), j + 1));
  }
  quad(...corners(rect(DOME.steps - 1), DOME.steps));
  const [a, b, n] = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
  const at = (v, to) => to.fromBufferAttribute(pos, v);
  for (let c = 0; c < DOME.per * DOME.rows.length; c += 1) {
    const from = c * each;
    const row = Math.floor(c / DOME.per);
    const deeper = DEEPER * row;
    at(from, a);                                                     // the cell's foot, left and right: its width
    const wide = a.distanceTo(at(from + 1, b));
    // One step into the stone: from the first riser's near edge to its far one.
    n.copy(at(from + 24 + 2, b)).sub(at(from + 24 + 1, a));
    for (let i = 0; i < each; i += 1) {
      const [u, v, deep] = plan[i];
      cell.set([u, v, deep, wide + 10 * (row + 1)], (from + i) * 4);
      pos.setXYZ(from + i, pos.getX(from + i) + n.x * deep * deeper, pos.getY(from + i) + n.y * deep * deeper, pos.getZ(from + i) + n.z * deep * deeper);
      col.setXYZ(from + i, 1, 1, 1);
    }
  }
}

// ---- contact ----

export const GROUND = 34;                                            // metres of floor the map covers, about the room's middle: the bays too
const GROUND_PX = 1024;
const LOW = 1.5;                                                     // metres: what hangs higher shades nothing
const LAYER = 7;

const vert = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';

// What it is drawn with, apart, so that the engine can have it made ahead (engine.js ask()): tall over the things themselves, spread over a sheet.
export function contactPens() {
  const tall = new THREE.ShaderMaterial({
    vertexShader: [
      'varying float vH; varying float vSide;',
      'void main() {',
      '  vec4 w = vec4(position, 1.0); vec3 n = normal;',
      '  #ifdef USE_INSTANCING',
      '  w = instanceMatrix * w; n = mat3(instanceMatrix) * n;',
      '  #endif',
      '  w = modelMatrix * w; n = normalize(mat3(modelMatrix) * n); vH = w.y;',
      '  vSide = abs(n.y) < 0.7 ? 1.0 : 0.0;',
      '  vec2 at = w.xz - vSide * n.xz / max(length(n.xz), 0.01) * max(w.y, 0.0) * 1.3;',
      '  gl_Position = vec4(at / ' + (GROUND / 2).toFixed(1) + ', (w.y + 0.03) / ' + (LOW + 0.03).toFixed(2) + ' * 2.0 - 1.0, 1.0);',
      '}',
    ].join('\n'),
    fragmentShader: 'varying float vH; varying float vSide; void main() { if (vSide > 0.5 && vH > 0.14) discard; gl_FragColor = vec4(vec3(vSide > 0.5 ? 0.0 : clamp(vH / ' + LOW.toFixed(1) + ', 0.0, 1.0)), 1.0); }',
    side: THREE.DoubleSide,
    toneMapped: false,
  });
  // Two hundred spots about each one, near ones closer set: under a foot no light, beside it less, under a table top as much
  // less as the top hides of the room.
  const spread = new THREE.ShaderMaterial({
    uniforms: { tall: { value: null } },
    vertexShader: vert,
    fragmentShader: [
      'uniform sampler2D tall; varying vec2 vUv;',
      'void main() {',
      '  float stands = 0.0; float all = 0.0; float over = 0.0;',
      '  for (int i = 0; i < 200; i++) {',
      '    float k = (float(i) + 0.5) / 200.0; float r = 1.5 * pow(k, 1.5); float a = float(i) * 2.399963;',
      '    float h = texture2D(tall, vUv + vec2(cos(a), sin(a)) * r / ' + GROUND.toFixed(1) + ').r * ' + LOW.toFixed(1) + ';',
      '    float w = exp(-r / 0.17) + 0.22 * exp(-r / 0.6); all += w;',
      '    if (h < 0.10) stands += w;',
      '    else if (h < ' + (LOW - 0.01).toFixed(2) + ') { float s = h * h + r * r; over += h * h / (s * s) * 2.0 * r * 1.5 * 1.5 * sqrt(k) / 200.0; }',
      '  }',
      '  gl_FragColor = vec4(1.0 - clamp(4.2 * stands / all + 1.7 * over, 0.0, 0.95));',
      '}',
    ].join('\n'),
    depthTest: false,
    depthWrite: false,
    toneMapped: false,
  });
  return { tall, spread };
}

export function contactMap(renderer, scene, { tall, spread }) {
  scene.updateMatrixWorld(true);
  const box = new THREE.Box3();
  const shown = [];
  scene.traverse((o) => {
    if (!o.isMesh || o.userData.floor || o.material.name === 'paving' || o.userData.shade || o.material.transparent || o.material.isMeshBasicMaterial || o.material.isShaderMaterial || o.material.side === THREE.BackSide) return;
    o.geometry.boundingBox ?? o.geometry.computeBoundingBox();
    if (box.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld).min.y > LOW) return;
    o.layers.enable(LAYER);
    shown.push(o);
  });
  // The height of the lowest thing over each spot, seen from under the floor. An upright face has no width from there, so
  // it is leant back into its piece, away from the side it faces, and only its lowest hand's breadth is kept.
  const heights = new THREE.WebGLRenderTarget(GROUND_PX, GROUND_PX);
  const out = new THREE.WebGLRenderTarget(GROUND_PX, GROUND_PX, { format: THREE.RedFormat, depthBuffer: false });
  spread.uniforms.tall.value = heights.texture;
  const shade = new FullScreenQuad(spread);
  const camera = new THREE.OrthographicCamera(-90, 90, 90, -90, -90, 90);
  camera.layers.set(LAYER);
  const was = { target: renderer.getRenderTarget(), auto: renderer.autoClear, shadows: renderer.shadowMap.needsUpdate, over: scene.overrideMaterial, colour: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha() };
  renderer.shadowMap.needsUpdate = false;
  renderer.autoClear = false;
  renderer.setClearColor(0xffffff, 1);
  scene.overrideMaterial = tall;
  renderer.setRenderTarget(heights);
  renderer.clear();
  renderer.render(scene, camera);
  scene.overrideMaterial = was.over;
  renderer.setRenderTarget(out);
  shade.render(renderer);
  renderer.setRenderTarget(was.target);
  renderer.setClearColor(was.colour, was.alpha);
  renderer.autoClear = was.auto;
  renderer.shadowMap.needsUpdate = was.shadows;
  for (const o of shown) o.layers.disable(LAYER);
  heights.dispose();
  tall.dispose();
  spread.dispose();
  shade.dispose();
  return out;
}

// ---- the sky light's shade ----

// The light from the oculus (lights.js) has a map of its own, drawn once, here, with everything solid in the room in it. The
// sun's and the card's are drawn again whenever the card moves, so they keep to the few things that cast by them.
export function shadeSky(renderer, scene) {
  const sky = scene.getObjectByName('sky-light');
  if (!sky) return;
  const others = [];
  const was = new Map();
  scene.traverse((o) => {
    if (o.isLight && o.castShadow && o !== sky) others.push([o.shadow, o.shadow.autoUpdate]);
    if (!o.isMesh) return;
    was.set(o, o.castShadow);
    const m = o.material;
    o.castShadow = !!o.userData.shade || (!o.userData.floor && !m.transparent && !m.isMeshBasicMaterial && !m.isShaderMaterial);
  });
  for (let o = scene.getObjectByName('card-stand'); o && o !== scene; o = o.parent) o.traverse((x) => { if (x.isMesh) x.castShadow = was.get(x); });
  for (const [shadow] of others) shadow.autoUpdate = false;
  sky.shadow.autoUpdate = false;
  sky.shadow.needsUpdate = true;
  const pending = renderer.shadowMap.needsUpdate;
  const auto = renderer.autoClear;
  renderer.autoClear = false;
  renderer.shadowMap.needsUpdate = true;
  renderer.render(scene, new THREE.PerspectiveCamera(1, 1, 1e-4, 2e-4));      // sees nothing: only the map is drawn
  renderer.shadowMap.needsUpdate = pending;
  renderer.autoClear = auto;
  for (const [shadow, on] of others) shadow.autoUpdate = on;
  for (const [o, on] of was) o.castShadow = on;
}

// ---- the mirror ----

const [SIDE, UP] = [800, 512];                                       // px: a side's picture (half as high), and the one straight up
const EYE = 0.05;                                                    // metres over the floor: the room is seen from here, and only upward
const CARD_VIEW = { mid: 2.7, w: 2.4, h: 3.0, from: 9 };             // the card's picture: its centre's height, half the picture, how far back
const FACES = [[0, 0, -1], [1, 0, 0], [0, 0, 1], [-1, 0, 0]];        // north, east, south, west: the upper half of each; then straight up

// uniforms: the floor's (paving.js), which this fills in. hide: what is not the room's shell (the card, and what stands on
// the open floor, which would be thrown on the wall behind it). take() draws the pictures on the canvas itself, in the task of
// a frame that is then drawn over them, and copies them off it: drawn to a target of their own, three would compile every
// material of the room again for that target's colours.
export function createMirror(renderer, scene, uniforms, { stand, hide }) {
  let texture = null;
  const size = new THREE.Vector2();
  const camera = new THREE.PerspectiveCamera(90, 1, 0.05, 900);
  const c = new THREE.Vector3();
  // The card's aura is a sheet of light: to an eye inside it, or close by, it would be a pane across the picture.
  const aura = [];
  stand?.traverse((o) => { if (o.isMesh && o.material.blending === THREE.AdditiveBlending) aura.push(o.material); });
  const mirror = {
    done: false,
    take() {
      renderer.getDrawingBufferSize(size);
      const n = Math.min(SIDE, Math.floor(size.x), size.y * 2) & ~3;
      const up = Math.min(UP, n, Math.floor(size.y)) & ~1;
      if (n < 128) return;                                            // a canvas too small to draw them on: the floor goes without
      mirror.done = true;
      const [ch, cw] = [Math.floor(up * 0.7), Math.floor(up * 0.7 * CARD_VIEW.w / CARD_VIEW.h)];
      const gl = renderer.getContext();
      texture = new THREE.FramebufferTexture(2 * n, n + up);
      texture.generateMipmaps = true;
      texture.minFilter = 1008;                                      // three's LinearMipmapLinearFilter
      texture.magFilter = THREE.LinearFilter;
      renderer.initTexture(texture);
      const onTexture = (work) => { renderer.state.bindTexture(gl.TEXTURE_2D, renderer.properties.get(texture).__webglTexture); work(); renderer.state.unbindTexture(); };
      const k = 1 / renderer.getPixelRatio();
      const auto = renderer.autoClear;
      const colour = renderer.getClearColor(new THREE.Color());
      const alpha = renderer.getClearAlpha();
      const seen = new Map();
      const show = (o, on) => { if (!seen.has(o)) seen.set(o, o.visible); o.visible = on; };
      // Each is drawn in the canvas's own corner, so it can be as big as the canvas, and copied to its place.
      const view = (x, y, w, h) => {
        renderer.setRenderTarget(null);
        renderer.setViewport(0, 0, w * k, h * k);
        renderer.setScissor(0, 0, w * k, h * k);
        renderer.clear();
        renderer.render(scene, camera);
        onTexture(() => gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, x, y, 0, 0, w, h));
      };
      renderer.autoClear = false;
      renderer.setScissorTest(true);
      renderer.setClearColor(0x000000, 1);
      try {
        scene.traverse((o) => { if (o.userData.docHide) show(o, true); });      // a sign the page has taken over is put back when the camera leaves
        for (const o of hide) show(o, false);
        camera.position.set(0, EYE, 0);
        camera.setViewOffset(n, n, 0, 0, n, n / 2);
        FACES.forEach((f, i) => {
          camera.up.set(0, 1, 0);
          camera.lookAt(f[0], EYE, f[2]);
          view((i % 2) * n, (i >> 1) * (n / 2), n, n / 2);
        });
        camera.clearViewOffset();
        camera.up.set(0, 0, -1);
        camera.lookAt(0, 10, 0);
        view(0, n, up, up);
        if (stand) {
          for (const o of scene.children) show(o, false);
          for (let o = stand; o && o !== scene; o = o.parent) show(o, true);
          const lamps = scene.getObjectByName('lights');
          if (lamps) show(lamps, true);
          const turn = stand.rotation.y;
          const s = stand.scale.x;
          c.set(0, CARD_VIEW.mid, 0).applyMatrix4(stand.matrixWorld);
          camera.up.set(0, 1, 0);
          camera.position.set(c.x + Math.sin(turn) * CARD_VIEW.from * s, c.y, c.z + Math.cos(turn) * CARD_VIEW.from * s);
          camera.lookAt(c);
          camera.fov = Math.atan(CARD_VIEW.h / CARD_VIEW.from) * 360 / Math.PI;
          camera.aspect = CARD_VIEW.w / CARD_VIEW.h;
          camera.updateProjectionMatrix();
          view(up, n, cw, ch);
        }
        renderer.setViewport(0, 0, size.x * k, size.y * k);
        onTexture(() => gl.generateMipmap(gl.TEXTURE_2D));               // three makes a picture's smaller sizes only when it uploads one
        uniforms.pvSeen.value = texture;
        uniforms.pvSeenAt.value.set(n, 2 * n, n + up, 1);
        uniforms.pvUp.value = up;
        uniforms.pvCardAt.value.set(cw, ch, CARD_VIEW.w, CARD_VIEW.h);
      } finally {
        for (const [o, on] of seen) o.visible = on;
        renderer.setScissorTest(false);
        renderer.setViewport(0, 0, size.x * k, size.y * k);
        renderer.setClearColor(colour, alpha);
        renderer.autoClear = auto;
      }
    },
    // Before each frame: where the card stands and which way it is turned, and its aura fading before an eye that comes close.
    place(eye) {
      if (!stand) return;
      c.set(0, CARD_VIEW.mid, 0).applyMatrix4(stand.matrixWorld);
      uniforms.pvCard.value.set(c.x, c.y, c.z, stand.rotation.y);
      uniforms.pvCardSize.value = stand.scale.x;
      const k = Math.min(1, Math.max(0, (Math.hypot(eye.x - c.x, eye.z - c.z) - 1.4) / 2.4));
      for (const m of aura) m.color.setScalar(k * k * (3 - 2 * k));
    },
  };
  return mirror;
}
