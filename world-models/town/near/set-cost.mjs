// Puts what somebody costs to draw into their person.json and their finished .near file, which need not be packed again for it:
//   node world-models/town/near/set-cost.mjs WHO 1.16 0.88 0.50 [BUILT.near]      milliseconds at 0.6, 0.9 and 2.2 m, as shoot-cost.mjs gives them ("all")
// BUILT.near: the file that was timed, if it is not installed yet: then only person.json is written, with its sum ("timed"), and install.sh (seal.mjs) does the rest.
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';
const [who, ...said] = process.argv.slice(2);
const cost = said.slice(0, 3).map(Number);
const built = said[3];
if (cost.length !== 3 || !cost.every((c) => c > 0 && c < 9)) { console.error('set-cost.mjs WHO and three numbers'); process.exit(1); }
const person = new URL(`people/${who}/person.json`, import.meta.url);
const near = new URL(`../../../public/world/near/${who}.near`, import.meta.url);
const timed = createHash('sha1').update(readFileSync(built ?? near)).digest('hex');
const text = readFileSync(person, 'utf8').replace(/,?\s*"cost": \[[^\]]*\]/, '').replace(/,?\s*"timed": "[^"]*"/, '').replace(/\s*\}\s*$/, () => ',\n  "cost": ' + JSON.stringify(cost).replaceAll(',', ', ') + (built ? ',\n  "timed": "' + timed + '"' : '') + '\n}\n');
JSON.parse(text);
writeFileSync(person, text);
if (built) { console.log(who, cost.join(' / '), 'ms, of', timed.slice(0, 8)); process.exit(0); }
const raw = gunzipSync(readFileSync(near));
const long = raw.readUInt32LE(0);
const { costFrom, ...was } = JSON.parse(raw.subarray(4, 4 + long));      // measured of this very file now
const doc = JSON.stringify({ ...was, cost });
const head = Buffer.from(doc + ' '.repeat((4 - (Buffer.byteLength(doc) % 4)) % 4));
const size = Buffer.alloc(4);
size.writeUInt32LE(head.length);
writeFileSync(near, gzipSync(Buffer.concat([size, head, raw.subarray(4 + long)]), { level: 9 }));
console.log(who, cost.join(' / '), 'ms');
