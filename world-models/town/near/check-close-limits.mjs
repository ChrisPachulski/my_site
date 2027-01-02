// For check-close.mjs.
// What the light one may be off, by part: a tenth or so over the furthest of the 27 that were looked at and found whole (b59f5735 and nine who are not in the town yet, 2 January 2027), and under what the torn ones had. A picture 256 dots wide holds no pores, no stitches and
// no single hair of a brow or a beard: there, and in how much of the hair is painted, they are wide. Where a fault was seen they are narrow: eyes, lids, cheeks, hands, straps, and hair where there should be none.
//   mean, dark, pale   of 255, the furthest of red, green and blue for the mean
//   fleck   how many times as flecked the light one is; that it is smoother is its smaller pictures, and right
//   much    how many times as many dots, either way
//   hair    how much more or less of the part is hair, of 1
//   stray   how much of the part, of 1, has none of it in the other body within ten dots, some six millimetres
//   over    of 1, how much of the light one's hair lies where the whole one has none near
//   layer   dots of cloth in a square of 40 that are of another piece of cloth than the whole one shows near there, and of another brightness: 513 at most in the sixteen, 710 and more where a slit was seen in the reader's mantle and the speaker's side
// The same file gives a little else each time, for an arm is somewhere else: two runs were taken together. A limit is moved only with the picture of the place beside it. Not told by any of them: the thin wedges of hair through knot-c's first veil, and a sleeve a little too dark (by patches of 5 cm it lay among the good ones).
export const LIMITS = {
  eyes: { mean: 17, dark: 33, pale: 29, fleck: 1.05, much: 1.2, stray: 0.05 },
  lids: { mean: 3.2, dark: 7.5, pale: 8.2, fleck: 1.15, much: 1.1, stray: 0.02 },
  cheeks: { mean: 1.5, dark: 4.5, pale: 4, fleck: 1.05, much: 1.05, stray: 0.02 },
  mouth: { mean: 22, dark: 16, pale: 19, fleck: 1.08, much: 1.05, hair: 0.25, stray: 0.02 },
  chin: { mean: 22, dark: 17.5, pale: 16.5, fleck: 1.1, much: 1.35, hair: 0.28, stray: 0.045 },
  brows: { mean: 29, dark: 21, pale: 35, fleck: 1.05, much: 1.1, hair: 0.28, stray: 0.02 },
  hand: { mean: 3.8, dark: 12, pale: 8, fleck: 1.1, much: 1.13, stray: 0.04 },
  wrist: { mean: 6.5, dark: 7.5, pale: 27, fleck: 1.2, much: 1.5, stray: 0.07 },
  band: { mean: 12, dark: 21, pale: 12, fleck: 1.15, much: 1.19, stray: 0.05 },
  foot: { mean: 5.5, dark: 9.5, pale: 11, fleck: 1.08, much: 1.13, stray: 0.02 },
  clothes: { mean: 5.5, dark: 28, pale: 50, fleck: 1.2, much: 1.12, stray: 0.02 },
  skin: { mean: 24, dark: 39, pale: 24, fleck: 1.3, much: 2.2, stray: 0.17 },
  straps: { mean: 7, dark: 7.5, pale: 10.2, fleck: 1.2, much: 1.22, stray: 0.018 },
  hair: { mean: 29, dark: 25, pale: 48, fleck: 1.75, much: 20, over: 0.08 },
  'hair left': { mean: 29, dark: 25, pale: 48, fleck: 1.75, much: 20, over: 0.42 },
  'hair right': { mean: 29, dark: 25, pale: 48, fleck: 1.75, much: 20, over: 0.25 },
  'hair chest': { mean: 29, dark: 25, pale: 48, fleck: 1.75, much: 20, over: 0.28 },
  'hair back': { mean: 29, dark: 25, pale: 48, fleck: 1.75, much: 20, over: 0.28 },
  view: { layer: 600 },
};
// Whose tone of hair, chin and mouth is not judged here, and only while their light file says it was mended so: it is said at every run. Their shape is, and so is all else of them.
// What that leaves out: on a weak machine, a slow line or just after the door he can stand light close by, and there his hair, chin and mouth are 25 to 45 of 255 too dark.
export const TONE_ELSEWHERE = {
  'talk-a': { mended: 'colour of the head', why: 'matched to the whole one at 32 m, where he changes, and measured by the colour of the head (1.3 of 255 off at 20 m, 0.7 at 33 and 2.3 at 40, 3 allowed; no check refuses by it yet), until the factor by distance is there' },
};
// Let in by name, with a fault that was seen and looked at: one view, one limit, and only that very file (the first sixteen of its sha256). With another file the name itself is refused, so that it goes when its reason does.
export const LET_IN = {
  'chat-b': { file: '8f91caa5e2d7dbe7', part: 'skin left', of: 'mean', most: 27.5, why: 'her hair is painted on the head there, and its edge at the temple is softer and a little lower than the strands of the whole one: looked at, no fault; until her next light body (team-lead, 2 January 2027)' },
  speaker: { file: '246c887637914a30', part: 'view left', of: 'layer', most: 800, why: 'a grey patch of 2 by 5 cm on his left shoulder, where the cloth beneath comes through the toga, seen within three metres by who meets him light; until his new body (team-lead, 2 January 2027)' },
};
export const limitOf = (part) => LIMITS[part] ?? LIMITS[part.split(' ')[0]];
export const leastOf = (part) => (/^band| (left|right|behind|chest|hips|back)$/.test(part) ? 1000 : 150);      // fewer dots than these say nothing: an ear's breadth of skin under a veil, a band behind a staff
export const wrongIn = (off) => Object.entries(off).flatMap(([part, by]) => Object.entries(by).filter(([k, v]) => !((v ?? Infinity) <= (limitOf(part)[k] ?? Infinity))).map(([k, v]) => part + ' ' + k + ' ' + (v ?? Infinity).toFixed(2)));
