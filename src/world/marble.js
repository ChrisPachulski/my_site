// The order's second stone: the veined marble in its panels and discs, as the Pantheon's walls are faced in
// coloured slabs between white mouldings. rig.js's stone with veins drawn through it in world space and a
// polish: no texture, one program.
import { stone, color } from './rig.js';

const VEINS = `
{
  vec3 mq = vec3( vSbWorld.x + 0.55 * vSbWorld.y, 0.42 * vSbWorld.y - 0.2 * vSbWorld.x, vSbWorld.z + 0.55 * vSbWorld.y ) * 1.35;
  float mw = sbNoise( mq * 1.3 ) + 0.5 * sbNoise( mq * 3.1 + 7.0 );
  float cloud = sbNoise( mq * 0.9 + mw * 1.4 );
  float broad = 1.0 - smoothstep( 0.0, 0.05 + 0.2 * cloud, abs( sbNoise( mq * 1.5 + mw * 1.3 ) - 0.5 ) );
  float fine = ( 1.0 - smoothstep( 0.0, 0.05, abs( sbNoise( mq * 5.6 + mw * 1.8 + 19.0 ) - 0.5 ) ) ) * smoothstep( 0.35, 0.7, sbNoise( mq * 2.3 + 31.0 ) );
  float far = 1.0 - smoothstep( 0.01, 0.05, length( fwidth( vSbWorld ) ) );
  float v = clamp( broad * ( 0.35 + 0.65 * cloud ) * 0.75 + fine * 0.4 * far, 0.0, 1.0 );
  diffuseColor.rgb = mix( diffuseColor.rgb * ( 0.88 + 0.24 * cloud ), mbVein * vColor.rgb, v * mbDepth );
}
`;

// ground, vein: CSS colours; depth: how far a vein goes to its colour; the rest as rig.js's stone.
export function marble(ground, vein, depth, o) {
  const material = stone(ground, { ...o, ao: true });
  const [build, key] = [material.onBeforeCompile, material.customProgramCacheKey];
  const u = { mbVein: { value: color(vein) }, mbDepth: { value: depth } };
  material.onBeforeCompile = (shader, renderer) => {
    build(shader, renderer);
    Object.assign(shader.uniforms, u);
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'uniform vec3 mbVein;\nuniform float mbDepth;\nvoid main() {')
      .replace('#include <roughnessmap_fragment>', VEINS + '#include <roughnessmap_fragment>');
  };
  material.customProgramCacheKey = () => key() + '-marble';
  return material;
}
