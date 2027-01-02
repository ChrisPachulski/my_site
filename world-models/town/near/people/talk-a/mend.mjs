// The colour of his light head. Seen from twenty to forty metres it was six of 255 paler in red, eleven in green and twelve in blue than the whole one's, and at 32 m, where he becomes whole, his head turned darker and more orange (blind test, 2 Jan 2027).
// His white hair and beard, painted on the skin, let too little of the skin between them through, and the flat locks over them were paler than his single hairs are together from there. hd-out/seam/head-tone.mjs measured it: now within one at 32 m.
// It is right from twenty metres on, where he is light as a rule. Nearer the whole one's hair is thicker and paler, and the light one too dark by nine at three metres (the old one was seven too pale). So check-close.mjs, which looks from 0.6 m, takes the tone of his
// hair, chin and mouth from 6 m, and for him alone: until the page has a factor for light hair by distance (near.js), which ends this exception. See ../../mend.mjs
const PAINT = 0.35;      // how much the hair painted on his skin covers at most; 0.92 for everybody
const LOCKS = 0.67;      // how pale a flat lock is, against 1
const BROAD = 0.6;       // and how broad
export const what = 'colour of the head';
export const words = [
  ['const k = 0.92 * (1 - Math.exp(-m));', `const k = ${PAINT} * (1 - Math.exp(-m));`],
  ['table[k].hue = Number(Math.min(1.9, Math.max(0.02, (', `table[k].hue = Number(Math.min(1.9, Math.max(0.02, ${LOCKS} * (`],
  ['Math.max(90, Math.round(broad))', `Math.max(40, Math.round(${BROAD} * broad))`],
];
export const take = ['body', 'skin'];
