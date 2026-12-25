// Selective bloom on the finished frame (after herdr-world/world/glow.js): the frame is copied,
// only its bright and strongly coloured parts are kept (the violet slot, the seal, the card's
// aura, the trace), blurred over five sizes and added back. Grey stone, ink and paper never glow,
// however bright, because the colour test rejects them. The gate sits high, so only what is meant
// to burn (the slot, the seal, the aura, a pointed highlight) blooms and lit type and speculars
// stay crisp; the blur runs at half the frame's size, like its source.
import { THREE, UnrealBloomPass, FullScreenQuad } from './rig.js';

export function createGlow(renderer, { strength = 0.7, radius = 0.5, bright = [0.76, 1.0], colour = [0.35, 0.7] } = {}) {
  const size = new THREE.Vector2();
  let frame = null;
  const source = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType });
  const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), strength, radius, 0.02);
  const copy = new FullScreenQuad(new THREE.ShaderMaterial({
    uniforms: { tFrame: { value: null }, uBright: { value: new THREE.Vector2(...bright) }, uColour: { value: new THREE.Vector2(...colour) } },
    vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: [
      'uniform sampler2D tFrame; uniform vec2 uBright; uniform vec2 uColour; varying vec2 vUv;',
      'void main() {',
      '  vec3 c = texture2D(tFrame, vUv).rgb;',
      '  float top = max(c.r, max(c.g, c.b));',
      '  float colour = top > 0.0 ? (top - min(c.r, min(c.g, c.b))) / top : 0.0;',
      '  gl_FragColor = vec4(c * smoothstep(uBright.x, uBright.y, top) * smoothstep(uColour.x, uColour.y, colour), 1.0);',
      '}',
    ].join('\n'),
    depthTest: false,
    depthWrite: false,
  }));
  const add = new FullScreenQuad(new THREE.ShaderMaterial({
    uniforms: { tGlow: { value: null } },
    vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    // Laid over the frame as a screen is, and bent under a ceiling with its colour kept: near a great lit thing (inside the
    // card's aura) the five blurs together would else wash the picture out to white.
    fragmentShader: 'uniform sampler2D tGlow; varying vec2 vUv; void main() { vec3 c = texture2D(tGlow, vUv).rgb; float t = max(c.r, max(c.g, c.b)); if (t > 0.3) c *= (0.3 + 0.25 * (1.0 - exp((0.3 - t) / 0.25))) / t; gl_FragColor = vec4(c, 1.0); }',
    blending: 5,                                                     // three's CustomBlending, OneMinusDstColorFactor and OneFactor
    blendSrc: 209,
    blendDst: 201,
    transparent: true,
    depthTest: false,
    depthWrite: false,
  }));
  function fit() {
    renderer.getDrawingBufferSize(size);
    if (frame && frame.image.width === size.x && frame.image.height === size.y) return;
    frame?.dispose();
    frame = new THREE.FramebufferTexture(size.x, size.y);
    copy.material.uniforms.tFrame.value = frame;
    source.setSize(Math.max(1, Math.round(size.x / 2)), Math.max(1, Math.round(size.y / 2)));
    bloom.setSize(Math.max(1, Math.round(size.x / 2)), Math.max(1, Math.round(size.y / 2)));
  }
  return {
    dispose() {
      frame?.dispose();
      source.dispose();
      bloom.dispose();
      copy.material.dispose();
      copy.dispose();
      add.material.dispose();
      add.dispose();
    },
    // Its programs, ahead of the first frame (engine.js ask()): what draws to a picture, and what lays it on the screen.
    ask(one) {
      if (strength <= 0) return;
      const all = new THREE.Scene();
      const sheet = bloom._fsQuad._mesh.geometry;
      for (const m of [copy.material, bloom.materialHighPassFilter, ...bloom.separableBlurMaterials, bloom.compositeMaterial, bloom.blendMaterial]) all.add(new THREE.Mesh(sheet, m));
      one(all, false);
      one(new THREE.Scene().add(new THREE.Mesh(sheet, add.material)), true);
    },
    render() {
      if (strength <= 0) return;
      fit();
      const keep = renderer.autoClear;
      renderer.autoClear = false;
      renderer.setRenderTarget(null);
      renderer.copyFramebufferToTexture(frame);
      renderer.setRenderTarget(source);
      renderer.clear();
      copy.render(renderer);
      bloom.render(renderer, null, source, 0, false);
      add.material.uniforms.tGlow.value = bloom.renderTargetsHorizontal[0].texture;
      renderer.setRenderTarget(null);
      add.render(renderer);
      renderer.autoClear = keep;
    },
  };
}
