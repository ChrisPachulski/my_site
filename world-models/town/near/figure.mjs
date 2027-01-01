// Somebody's bones, pose and act as the town's files have them, and who they are (people/WHO/person.json), in one file for all the scripts here:
//   node world-models/town/near/figure.mjs ID [OUT.json] [WHO]
// ID as src/world/village/ calls them by day (talk-a, stroller, ...), by the plan's name or the figure's (player-b or player-d0); with no ID, who there is. WHO: ID, if it is not said.
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { DISTRICTS } from '../../../src/world/village/districts/index.js';
import { CAST } from '../../../src/world/village/plan.js';
const [id, out, who = id] = process.argv.slice(2);
const dir = new URL('../../../public/world/village/', import.meta.url);
const all = new Map();
for (const file of readdirSync(dir).filter((f) => f.endsWith('-day.glb'))) {
  const bytes = readFileSync(new URL(file, dir));
  const { nodes } = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
  for (const { name, extras } of nodes ?? []) if (/^fig-/.test(name ?? '') && extras?.bones) all.set(name.replace(/^fig-/, '').replace(/-d$/, ''), { file, ...extras });
}
if (!id) {
  for (const [name, { file, bones, like }] of all) {
    const at = Object.fromEntries(bones.map(([b, , p]) => [b, p]));
    console.log(name.padEnd(18), file.padEnd(16), 'head at', at.head[1].toFixed(2), 'shoulders', (2 * (at['upperarm.L']?.[0] ?? 0)).toFixed(2), 'body', like?.body ?? 'own');
  }
} else {
  const one = all.get(id) ?? all.get([...CAST, ...DISTRICTS.flatMap((d) => d.cast)].find((a) => a.id === id)?.day?.figure.replace(/-d$/, ''));      // a few are not called in the files as in the plan: player-b is player-d0
  if (!one) { console.error('nobody is called ' + id); process.exit(1); }
  const { pose, lift, at, yaw, act, like } = one;
  const person = JSON.parse(readFileSync(new URL(`people/${who}/person.json`, import.meta.url)));
  const bones = person.taller ? one.bones.map(([b, of, p]) => [b, of, p.map((v) => v * person.taller)]) : one.bones;      // only to try the tools on a size the town has nobody of
  const text = JSON.stringify({ who, bones, pose, lift, at, yaw, act: act ?? {}, like, person });
  if (out) writeFileSync(out, text); else console.log(text);
}
