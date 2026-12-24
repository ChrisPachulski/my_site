// The room's bronze: the gallery's and the stair's rails, the lattice in the blind windows, the door's casing
// and the ring at the oculus, as the Pantheon's own doors and ring are. It reflects the room's own environment.
//
// Cast metal goes dark where it is closed in and is rubbed bright where hands and cloths reach it. The parts' vertex shade says
// where (world-models/room/_carve.py): red is how open a spot is, and green the same less how much of an arris it is; what is run
// from a profile has the two alike. A face that looks up, a rail's top above all, is worn too. The blotches are stone.webp's.
import { THREE, color, STONE_MAPS } from './rig.js';
import { fine, patched } from './mould.js';

// The night has less light to lose: its closed spots are left lighter.
const surface = (GRIME) => `
float bzOpen = 1.0; float bzGrime = 0.0; float bzWorn = 0.0; float bzFine = 0.0;
{
  vec3 up = inverseTransformDirection(normalize(vNormal), viewMatrix) * (gl_FrontFacing ? 1.0 : -1.0);
  vec2 u = vec2(vBz.x + 0.7 * vBz.z, vBz.y + 0.5 * vBz.z - 0.3 * vBz.x);
  bzOpen = min(vColor.r, 1.0);
  float arris = clamp(2.0 * (1.0 - vColor.g / max(vColor.r, 0.01)), 0.0, 1.0);
  float wide = texture2D(sbMaps, u * 0.9).a + texture2D(sbMaps, u * 3.1 + 0.4).a - 1.0;
  bzFine = texture2D(sbMaps, u * 5.3).b - 0.5;
  bzGrime = smoothstep(0.10, 0.80, 1.35 * (1.0 - bzOpen) + 0.55 * wide + 0.30 * bzFine - 0.35 * arris + ${GRIME});
  bzWorn = clamp(arris * (0.85 + 1.4 * bzFine + 1.2 * wide) + smoothstep(0.45, 0.95, up.y) * (0.46 + 0.9 * wide), 0.0, 1.0) * (1.0 - 0.5 * bzGrime);
  vec3 tone = diffuseColor.rgb * max(vColor.rgb, 1.0);
  vec3 c = tone * (0.95 + 0.45 * wide + 0.22 * bzFine);
  c = mix(c, tone * vec3(0.24, 0.25, 0.24) + vec3(0.004, 0.009, 0.006), 0.88 * bzGrime);
  diffuseColor.rgb = max(mix(c, mix(tone * 2.0, vec3(0.50, 0.34, 0.15), 0.6), 0.90 * bzWorn), 0.0) * mix(1.0, bzOpen, 0.6);
}`;

export const bronze = (mode) => {
  const material = new THREE.MeshStandardMaterial({
    color: color(mode === 'day' ? '#6f5535' : '#8c6c34'),
    metalness: 0.8,
    roughness: 0.4,
    envMapIntensity: mode === 'day' ? 2.1 : 2.4,
    side: THREE.DoubleSide,
    vertexColors: true,
  });
  // A lamp's own glint on a turned post is held down: at night it made one baluster white beside its brown neighbours.
  const glint = mode === 'day' ? '2.5' : '0.55';
  return patched(fine(material), 'bronze' + mode, (shader) => {
    shader.uniforms.sbMaps = STONE_MAPS;
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vBz;').replace('#include <project_vertex>', '#include <project_vertex>\nvBz = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    const swap = {
      common: '#include <common>\nvarying vec3 vBz; uniform sampler2D sbMaps;',
      color_fragment: surface(mode === 'day' ? '0.10' : '-0.06'),
      roughnessmap_fragment: 'float roughnessFactor = clamp(0.36 + 0.36 * bzGrime - 0.14 * bzWorn + 0.20 * bzFine, 0.2, 1.0);',
      metalnessmap_fragment: 'float metalnessFactor = metalness * (1.0 - 0.6 * bzGrime);',
      lights_fragment_end: '#include <lights_fragment_end>\n{ vec3 s = reflectedLight.directSpecular; reflectedLight.directSpecular = s / (1.0 + max(s.r, max(s.g, s.b)) / ' + glint + '); }',
      aomap_fragment: 'reflectedLight.indirectDiffuse *= bzOpen; reflectedLight.indirectSpecular *= bzOpen * bzOpen;',
    };
    for (const [chunk, text] of Object.entries(swap)) {
      const find = '#include <' + chunk + '>';
      if (!shader.fragmentShader.includes(find)) throw new Error('bronze.js: three no longer has ' + chunk);
      shader.fragmentShader = shader.fragmentShader.replace(find, () => text);
    }
  });
};
