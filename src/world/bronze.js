// The room's bronze: the gallery's and the stair's rails, the lattice in the blind windows, the door's casing
// and the ring at the oculus, as the Pantheon's own doors and ring are. Dark and warm, worn brighter where
// hands and weather reach it (the parts' vertex shade); it reflects the room's own environment.
import { THREE, color } from './rig.js';
import { fine } from './mould.js';

export function bronze(mode) {
  const day = mode === 'day';
  return fine(new THREE.MeshStandardMaterial({
    color: color(day ? '#6f5535' : '#8c6a35'),
    metalness: day ? 0.8 : 0.62,
    roughness: day ? 0.38 : 0.42,
    envMapIntensity: day ? 1.4 : 1.7,
    side: THREE.DoubleSide,
    vertexColors: true,
  }));
}
