// Where each piece of anybody's skin lies on their sheet, so that all of one age can have one relief between them:
//   node world-models/town/near/layout.mjs ISLANDS.json...     writes layout.json beside this file
// ISLANDS.json is what skin.py leaves of each person: the pieces they show and those bare arms and legs would show, as [x0, y0, x1, y1, size] on MakeHuman's sheet.
// Every relief made before has to be made again after it.
import { readFileSync, writeFileSync } from 'node:fs';
const PX = 2048;
let rooms = process.argv.slice(2).flatMap((f) => JSON.parse(readFileSync(f)));
for (let went = true; went;) {                                 // pieces that lie over one another are one room
  went = false;
  for (let i = 0; i < rooms.length; i += 1) for (let j = i + 1; j < rooms.length; j += 1) {
    const [a, b] = [rooms[i], rooms[j]];
    const both = (k) => Math.min(a[k + 2], b[k + 2]) - Math.max(a[k], b[k]);
    const least = Math.min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]));
    if (both(0) <= 0 || both(1) <= 0 || both(0) * both(1) < 0.5 * least) continue;
    rooms[i] = [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3]), Math.max(a[4], b[4])];
    rooms.splice(j, 1);
    j -= 1;
    went = true;
  }
}
rooms = rooms.map(([a, b, c, d, size]) => ({ from: [a - 6, b - 6], to: [c + 6, d + 6], size }));
const laid = (k) => {
  const [out, shelf] = [[], { x: 2, y: 2, high: 0 }];
  const of = rooms.map((r) => ({ ...r, w: (r.to[0] - r.from[0]) * r.size * k + 4, h: (r.to[1] - r.from[1]) * r.size * k + 4 }));
  for (const r of of.sort((p, q) => Math.max(q.w, q.h) - Math.max(p.w, p.h))) {
    const turn = r.h > r.w && r.h > 0.5 * PX;
    const [w, h] = turn ? [r.h, r.w] : [r.w, r.h];
    if (shelf.x + w > PX - 2) Object.assign(shelf, { x: 2, y: shelf.y + shelf.high, high: 0 });
    if (shelf.x + w > PX - 2 || shelf.y + h > PX - 2 - (shelf.x + w > 0.9 * PX ? 0.1 * PX : 0)) return null;
    out.push({ from: r.from, to: r.to, at: [Math.ceil(shelf.x), Math.ceil(shelf.y)], turn, scale: Number((r.size * k).toFixed(4)) });
    shelf.x += w + 1;
    shelf.high = Math.max(shelf.high, h + 1);
  }
  return out;
};
let [k, out] = [1.6, null];
while (!(out = laid(k))) k *= 0.99;
writeFileSync(new URL('layout.json', import.meta.url), '[\n' + out.map((r) => JSON.stringify(r)).join(',\n') + '\n]\n');
console.log(out.length, 'rooms, the head at', k.toFixed(3));
