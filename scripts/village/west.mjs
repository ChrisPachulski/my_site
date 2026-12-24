// The west's and the north's stands and checks: index.mjs beside this says what each entry is.
export const STANDS = {
  fold: { at: [-33.4, 25.2], look: [-46.5, 12.5], y: 0.9 },           // 10
  'fold-inside': { at: [-43, 17], look: [-49, 6], y: 1 },
  'rotunda-back': { at: [-17, -27], look: [0, 0], y: 9 },
  'rotunda-side': { at: [-28, 4], look: [0, 6], y: 8 },
  'wall-walk': { at: [-40, 151.7], look: [-6, 60], y: 2 },
  'wall-corner': { at: [-62.66, 146], look: [0, 40], y: 0 },
  'wall-north': { at: [-20, -33.7], look: [10, 60], y: 4 },
  'wall-stair': { at: [-26, 144], look: [-14, 151], y: 3 },
  'behind-the-taverns': { at: [-50, 96], look: [-38, 50], y: 4 },
  // What has been built since.
  yard: { at: [-1.6, -19.2], look: [-7.4, -27], y: 2.6 },
  'yard-board': { at: [6.4, -21.4], look: [9.6, -28], y: 1.9 },
  washing: { at: [-49.4, 56.2], look: [-43, 61.4], y: 1.5 },
  'hay-barn': { at: [-51.2, 0.4], look: [-56, -5.6], y: 1.6 },
  vines: { at: [-45.4, 97.6], look: [-52.4, 114], y: 1.6 },
  'tower-post': { at: [-46.2, 151.6], look: [-52, 149.9], y: 1.3 },
};
export const WALKS = [
  { name: 'out by the north-west corner and into the fold', from: [-20, 34.6], by: [[-34, 34.6], [-36, 24], [-36, 14.4], [-44, 14.4]] },
  { name: 'all the way round the rotunda', from: [20, 34.6], by: [[33, 34.6], [30, 10], [18, -14], [0, -24], [-18, -14], [-30, 10], [-33, 34.6], [-20, 34.6]] },
  { name: 'through the builders\' yard, between the crane, the lodge and the board', from: [-20.5, -20], by: [[-18, -24], [-13, -27.6], [-6, -28.4], [0.8, -28], [4.2, -30.4], [6.8, -24.6], [13, -24]] },
  { name: 'behind the taverns, past the washing, and in among the vines', from: [-47.4, 36], by: [[-48, 60], [-47.4, 66], [-43.6, 84], [-43.6, 113.8], [-46.15, 113.8]] },
  { name: 'along the wall and in at a tower\'s guard post', from: [-62.66, 120], by: [[-62.66, 84], [-60.9, 84]], high: 6.52 },
  { name: 'up on to the wall by the gate, along it, and down behind the rotunda', from: [-24, 146], by: [[-23.2, 150.35], [-12.3, 150.35], [-13.5, 151.66, 0.3], [-62.6, 151.6], [-62.6, -33.6], [16.5, -33.66], [17.5, -32.3], [4, -32.4]], high: 6.52 },
];
export const STOPS = [
  { name: 'the west wall', from: [-50, 60], to: [-90, 60], held: (s) => s.x > -62 },
  { name: "the wall walk's edge", from: [-40, 151.6], to: [-40, 100], held: (s) => s.z > 151 },
  { name: "the fold's fence", from: [-47, 30], to: [-47, 0], held: (s) => s.z > 22 },
  { name: "a guard post's boards", from: [-61.2, 84], to: [-40, 84], held: (s) => s.x < -59.5 },
  { name: 'the crane', from: [-14.5, -20], to: [-7.5, -23.8], held: (s) => s.x < -9.5 },
  { name: 'the sheets on the line', from: [-48.5, 61.6], to: [-38, 61.6], held: (s) => s.x < -45.2 },
  { name: "the vines' wall", from: [-43, 106], to: [-60, 106], held: (s) => s.x > -45.4 },
  { name: "the rotunda's back", from: [0, -28], to: [0, 0], held: (s) => s.z < -15.8 },
];
