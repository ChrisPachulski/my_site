// The room's bronze: the gallery's and the stair's rails, the lattice in the blind windows, the door's casing
// and the ring at the oculus, as the Pantheon's own doors and ring are. Dark and warm, worn brighter where
// hands and weather reach it (the parts' vertex shade); it reflects the room's own environment.
import { THREE, color } from './rig.js';
import { fine } from './mould.js';

export const bronze = (mode) => fine(new THREE.MeshStandardMaterial({
  color: color(mode === 'day' ? '#6f5535' : '#8c6a35'),
  metalness: 0.7,
  roughness: 0.4,
  envMapIntensity: 1.5,
  side: THREE.DoubleSide,
  vertexColors: true,
}));
