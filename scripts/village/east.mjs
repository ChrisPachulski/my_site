// The east's stands and checks: index.mjs beside this says what each entry is.
export const STANDS = {
  odeon: { at: [52.6, 18.9], look: [39.5, 12.4], y: 2.2 },            // 11, one row further in: its camera hung over the back wall
  'odeon-stage': { at: [41, 14], look: [52, 14], y: 1.4 },
  aqueduct: { at: [47, 88], look: [57, 40], y: 6 },
  'behind-the-forges': { at: [43, 96], look: [36, 50], y: 4 },
  'to-the-odeon': { at: [30, 34.6], look: [47, 14], y: 3 },
  tank: { at: [44.2, 61.6], look: [53, 66], y: 2.3 },
  clock: { at: [38.6, 34.2], look: [42.6, 30.2], y: 1.3 },
  'odeon-back': { at: [31.6, 21.4], look: [38, 12], y: 2.6 },
  yards: { at: [47.2, 71], look: [39.4, 52], y: 1.4 },
  masons: { at: [48.4, 88.6], look: [55, 79.4], y: 3.4 },
};
export const WALKS = [
  { name: 'out by the north-east corner and to the top of the odeon', from: [20, 34.6], by: [[34, 34.6], [36, 25], [44.3, 21.8], [44.4, 14], [55.9, 14.4]], high: 2.1 },
  { name: 'up on to the stage', from: [44.6, 14], by: [[44.4, 8.5], [41, 8.5], [41, 14]], high: 1.18 },
  { name: 'along the trough under the four lions', from: [46, 52], by: [[49.6, 60], [51.1, 63.4], [51.1, 67.6]] },
  { name: 'round the two clocks', from: [38, 35], by: [[40, 31], [41.2, 28.4], [43.4, 28.4], [44.5, 31.4]] },
  { name: "behind the odeon to the players' store", from: [31, 22], by: [[33.4, 14], [34.6, 10.4]] },
  { name: 'past the garden, under the washing and by the masons', from: [44.6, 49.6], by: [[46.8, 54], [46.8, 62.4], [43, 65], [42.9, 79], [51, 80.8]] },
  { name: 'along the aqueduct to the south wall', from: [50, 30], by: [[52, 60], [47, 110], [40, 146]] },
];
export const STOPS = [
  { name: 'the low wall under an arch', from: [50, 62], to: [80, 62.1], held: (s) => s.x < 57 },
  { name: "the odeon's outer wall, from its top row", from: [53, 14], to: [70, 14], held: (s) => s.x < 55.4 },
  { name: 'the trough', from: [48, 64], to: [56, 64], held: (s) => s.x < 51.8 },
  { name: 'the scaffold', from: [50, 81.6], to: [57, 81.6], held: (s) => s.x < 54.8 },
  { name: "the players' store", from: [32, 10.4], to: [37, 10.4], held: (s) => s.x < 35.5 },
  { name: "the stage's edge", from: [40.5, 14], to: [50, 14], held: (s) => s.x < 42 },
];
