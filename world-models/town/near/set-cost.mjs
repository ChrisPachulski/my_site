// Puts what somebody costs to draw into their person.json and their finished .near file, which need not be packed again for it:
//   node world-models/town/near/set-cost.mjs WHO SAID.json [SAID.json ...] [BUILT.near]      SAID.json: what shoot-cost.mjs wrote (SAY=SAID.json) on the deathstar; of several the largest at each distance: near
// the limit the doubt counts against them. Numbers by hand are not taken: it refuses what does not say how many of the hairs were drawn, or says others than the page draws there, another file than the one that is
// there, and another card.
// BUILT.near: the file that was timed, if it is not installed yet: then only person.json is written, with its sum ("timed"), and install.sh (seal.mjs) does the rest.
import { readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';
import { MEASURED } from '../../../src/world/village/one.js';
import { CARD, drawnWith, sum } from './seal.mjs';
const [who, ...files] = process.argv.slice(2);
const built = files.at(-1)?.endsWith('.near') ? files.pop() : null;
const fail = (why) => { console.error(why); process.exit(1); };
if (!who || !files.length || !files.every((f) => f.endsWith('.json'))) fail('set-cost.mjs WHO SAID.json [SAID.json ...] [BUILT.near]: SAID.json is written by shoot-cost.mjs (SAY=SAID.json), and no numbers by hand');
const person = new URL(`people/${who}/person.json`, import.meta.url);
const near = new URL(`../../../public/world/near/${who}.near`, import.meta.url);
const timed = sum(readFileSync(built ?? near));
const all = files.map((f) => ({ f, ...JSON.parse(readFileSync(f)) }));
for (const { f, ...it } of all) {
  if (it.who !== who) fail(f + ': it is ' + it.who + ' who was timed');
  if (JSON.stringify(it.at) !== JSON.stringify(MEASURED) || !(it.cost?.length === 3 && it.cost.every((c) => c > 0 && c < 9))) fail(f + ': not three numbers, at ' + MEASURED.join(', ') + ' m');
  if (!it.hair) fail(f + ': it does not say how many of the hairs were drawn');
  if (!(it.wide?.length === 3 && it.wide.every((w) => w <= 10))) fail(f + ': not timed by turns, or its quickest quarter is over 10 % wide: ' + it.wide);
  if (!(it.fills?.[0] * Math.max(1, (it.far?.[0] ?? 0.6) / 0.6) ** 2 >= 0.10)) fail(f + ': they fill ' + it.fills?.[0] + ' of the picture at the nearest: under 0.10 the clock did not look at them');
  if (!(it.sides?.length === 3 && it.sides.every((s, i) => s?.length === 8 && [...s].sort((p, q) => q - p).slice(0, 2).includes(it.fills[i])))) fail(f + ': not timed from their dearest side: of eight sides the one where they fill most of the picture, or the next');
  if (!(it.far?.length === 3 && it.far.every((m, i) => m >= MEASURED[i]))) fail(f + ': it does not say how near a visitor can stand');
  if (!drawnWith(it.hair)) fail(f + ': timed with ' + it.hair.join(', ') + ' of the hairs, which is not what the page draws from there');
  if (it.near !== timed) fail(f + ': another file was timed than ' + (built ?? 'is installed'));
  if (!CARD.test(it.card)) fail(f + ': not timed on the deathstar: ' + it.card);
}
const cost = MEASURED.map((_, i) => +Math.max(...all.map((it) => it.cost[i])).toFixed(3));
const costHair = all[0].hair;
const costSpot = Boolean(all[0].spot);      // timed with the shade of dyed wool asked at every spot (one.js, SPOT)
if (all.some((it) => Boolean(it.spot) !== costSpot)) fail('some were timed with the shade asked at every spot and some at the corners: of one form only');
const said = (q) => JSON.stringify(q).replaceAll(',', ', ');
const text = readFileSync(person, 'utf8').replace(/,?\s*"cost(Hair)?": \[[^\]]*\]/g, '').replace(/,?\s*"costSpot": \w+/, '').replace(/,?\s*"timed": "[^"]*"/, '').replace(/\s*\}\s*$/, () => ',\n  "cost": ' + said(cost) + ',\n  "costHair": ' + said(costHair) + (costSpot ? ',\n  "costSpot": true' : '') + (built ? ',\n  "timed": "' + timed + '"' : '') + '\n}\n');
JSON.parse(text);
writeFileSync(person, text);
if (built) { console.log(who, cost.join(' / '), 'ms, of', timed.slice(0, 8)); process.exit(0); }
const raw = gunzipSync(readFileSync(near));
const long = raw.readUInt32LE(0);
const { costFrom, costSpot: old, ...was } = JSON.parse(raw.subarray(4, 4 + long));      // measured of this very file now
const doc = JSON.stringify({ ...was, cost, costHair, ...(costSpot && { costSpot }) });
const head = Buffer.from(doc + ' '.repeat((4 - (Buffer.byteLength(doc) % 4)) % 4));
const size = Buffer.alloc(4);
size.writeUInt32LE(head.length);
writeFileSync(near, gzipSync(Buffer.concat([size, head, raw.subarray(4 + long)]), { level: 9 }));
console.log(who, cost.join(' / '), 'ms');
