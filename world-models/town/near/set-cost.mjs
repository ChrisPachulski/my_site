// Puts what somebody costs to draw into their person.json and their finished .near file, which need not be packed again for it:
//   node world-models/town/near/set-cost.mjs WHO 1.16 0.88 0.50      milliseconds at 0.6, 0.9 and 2.2 m, as shoot-cost.mjs gives them ("all")
import { readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';
const [who, ...said] = process.argv.slice(2);
const cost = said.map(Number);
if (cost.length !== 3 || !cost.every((c) => c > 0 && c < 9)) { console.error('set-cost.mjs WHO and three numbers'); process.exit(1); }
const person = new URL(`people/${who}/person.json`, import.meta.url);
const text = readFileSync(person, 'utf8').replace(/,?\s*"cost": \[[^\]]*\]/, '').replace(/\s*\}\s*$/, () => ',\n  "cost": ' + JSON.stringify(cost).replaceAll(',', ', ') + '\n}\n');
JSON.parse(text);
writeFileSync(person, text);
const near = new URL(`../../../public/world/near/${who}.near`, import.meta.url);
const raw = gunzipSync(readFileSync(near));
const long = raw.readUInt32LE(0);
const doc = JSON.stringify({ ...JSON.parse(raw.subarray(4, 4 + long)), cost });
const head = Buffer.from(doc + ' '.repeat((4 - (Buffer.byteLength(doc) % 4)) % 4));
const size = Buffer.alloc(4);
size.writeUInt32LE(head.length);
writeFileSync(near, gzipSync(Buffer.concat([size, head, raw.subarray(4 + long)]), { level: 9 }));
console.log(who, cost.join(' / '), 'ms');
