// The order's second stone: the veined marble in its panels and discs, as the Pantheon's walls are faced in
// coloured slabs between white mouldings. rig.js's stone with veins drawn through it in world space and a
// polish: no texture, one program.
import { stone, color } from './rig.js';
import { fine } from './mould.js';

// Veins run one way through the block and break: a drawn-out noise bent by a slower one, its middle values
// drawn as lines whose width and strength come and go.
const HEAD = `
uniform vec3 mbVein;
uniform float mbDepth;
float mbHash( vec3 p ) { p = fract( p * vec3( 0.1031, 0.1030, 0.0973 ) ); p += dot( p, p.yxz + 33.33 ); return fract( ( p.x + p.y ) * p.z ); }
float mbNoise( vec3 x ) {
  vec3 i = floor( x ); vec3 f = fract( x ); f = f * f * ( 3.0 - 2.0 * f );
  return mix( mix( mix( mbHash( i ), mbHash( i + vec3( 1, 0, 0 ) ), f.x ), mix( mbHash( i + vec3( 0, 1, 0 ) ), mbHash( i + vec3( 1, 1, 0 ) ), f.x ), f.y ),
    mix( mix( mbHash( i + vec3( 0, 0, 1 ) ), mbHash( i + vec3( 1, 0, 1 ) ), f.x ), mix( mbHash( i + vec3( 0, 1, 1 ) ), mbHash( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z );
}
`;
const VEINS = `
{
  float h = vSbWorld.x + vSbWorld.z;
  vec3 mq = vec3( h * 0.75 + vSbWorld.y * 1.05, vSbWorld.y * 0.42 - h * 0.34, ( vSbWorld.x - vSbWorld.z ) * 0.5 );
  float slow = mbNoise( mq * 1.1 );
  vec3 bent = mq + 0.55 * vec3( slow, mbNoise( mq * 2.3 + 5.0 ), 0.0 ) + 0.10 * mbNoise( mq * 9.0 );
  float cloud = 0.6 * mbNoise( bent * 1.6 + 3.0 ) + 0.4 * mbNoise( bent * 4.3 );
  float px = length( fwidth( vSbWorld ) );
  float broad = 1.0 - smoothstep( 0.0, 0.03 + 0.16 * slow, abs( mbNoise( bent * vec3( 2.6, 1.0, 1.4 ) ) - 0.5 ) );
  float thin = 1.0 - smoothstep( 0.0, 0.035 + px * 2.0, abs( mbNoise( bent * vec3( 6.5, 2.2, 3.0 ) + 19.0 ) - 0.5 ) );
  thin *= smoothstep( 0.42, 0.68, mbNoise( mq * 2.7 + 31.0 ) ) * ( 1.0 - smoothstep( 0.012, 0.05, px ) );
  float v = clamp( broad * smoothstep( 0.25, 0.75, cloud ) * 0.8 + thin * 0.55, 0.0, 1.0 );
  diffuseColor.rgb = mix( diffuseColor.rgb * ( 0.84 + 0.32 * cloud ), mbVein * vColor.rgb, v * mbDepth );
}
`;

// ground, vein: CSS colours; depth: how far a vein goes to its colour; the rest as rig.js's stone.
export function marble(ground, vein, depth, o) {
  const material = fine(stone(ground, { finish: 'marble', ...o, ao: true }));
  const [build, key] = [material.onBeforeCompile, material.customProgramCacheKey() + '-marble'];
  const u = { mbVein: { value: color(vein) }, mbDepth: { value: depth } };
  material.onBeforeCompile = (shader, renderer) => {
    build.call(material, shader, renderer);
    Object.assign(shader.uniforms, u);
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', HEAD + 'void main() {')
      .replace('#include <roughnessmap_fragment>', VEINS + '#include <roughnessmap_fragment>');
  };
  material.customProgramCacheKey = () => key;
  return material;
}
