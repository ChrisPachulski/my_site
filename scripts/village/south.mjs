// The south's stands and checks: index.mjs beside this says what each entry is. The first ones are the storyboard's boards
// (world-models/town/layout.py CAMERAS).
export const STANDS = {
  'south-side': { at: [1.4, 63], look: [0, 110], y: 3.4 },            // 08
  cardo: { at: [1, 98.5], look: [0, 140], y: 3.3 },                   // 09
  garden: { at: [1.9, 128.3], look: [16, 127.8], y: 1.45 },           // 12
  'library-shrine': { at: [-8.6, 69.6], look: [-17.6, 79.4], y: 2.9 },  // 16
  gate: { at: [1.2, 136.6], look: [-0.4, 152], y: 4.6 },              // 17
  follow: { at: [0.6, 89.2], look: [0.2, 130], y: 2.6 },              // 18
  'garden-inside': { at: [23.9, 126.0], look: [12, 129], y: 1.2 },
  dovecote: { at: [2.9, 137.6], look: [-9.6, 143], y: 5.4 },
  'street-back': { at: [0, 147], look: [0, 60], y: 6 },
  'street-mouth': { at: [-1.6, 78], look: [2, 100], y: 2.6 },
};
export const WALKS = [
  { name: 'from the door down the street to the gate, and back', from: [0, 14.6], by: [[0, 33], [8, 47], [8, 62], [0, 78], [0.2, 100], [0.2, 125], [0.3, 151.6], [0.2, 110], [0, 80], [8, 62], [8, 47], [0, 33], [0, 20]] },
  { name: 'into the garden and round its pool', from: [0.3, 128], by: [[8.4, 128], [13.2, 125.9], [18.2, 125.9], [18.2, 130.1], [13.2, 130.1], [8.4, 128]] },
];
export const STOPS = [
  { name: 'the portcullis', from: [0.6, 140], to: [0.6, 170], held: (s) => s.z > 151 && s.z < 152.2 },
  { name: 'a house on the street (the domus)', from: [0.6, 112], to: [-30, 112], held: (s) => s.x < -3 && s.x > -4.1 },
  { name: "the garden's pool", from: [9, 128], to: [30, 128], held: (s) => s.x < 14 },
];
