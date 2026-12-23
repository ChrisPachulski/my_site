// The east's stands and checks: index.mjs beside this says what each entry is.
export const STANDS = {
  odeon: { at: [52.6, 18.9], look: [39.5, 12.4], y: 2.2 },            // 11, one row further in: its camera hung over the back wall
  'odeon-stage': { at: [41, 14], look: [52, 14], y: 1.4 },
  aqueduct: { at: [47, 88], look: [57, 40], y: 6 },
  'behind-the-forges': { at: [43, 96], look: [36, 50], y: 4 },
  'to-the-odeon': { at: [30, 34.6], look: [47, 14], y: 3 },
};
export const WALKS = [
  { name: 'out by the north-east corner and to the top of the odeon', from: [20, 34.6], by: [[34, 34.6], [36, 25], [44.3, 21.8], [44.4, 14], [55.9, 14.4]], high: 2.1 },
  { name: 'up on to the stage', from: [44.6, 14], by: [[44.4, 8.5], [41, 8.5], [41, 14]], high: 1.18 },
  { name: 'along the aqueduct to the south wall', from: [50, 30], by: [[52, 60], [47, 110], [40, 146]] },
];
export const STOPS = [
  { name: 'the low wall under an arch', from: [50, 62], to: [80, 62.1], held: (s) => s.x < 57 },
  { name: "the odeon's outer wall, from its top row", from: [53, 14], to: [70, 14], held: (s) => s.x < 55.4 },
  { name: "the stage's edge", from: [40.5, 14], to: [50, 14], held: (s) => s.x < 42 },
];
