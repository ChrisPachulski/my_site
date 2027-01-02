// From how large a dot of the screen on somebody a smaller picture of theirs does for the whole one: node world-models/town/near/sizes.mjs [--write] WHO [WHO ...]      (FOLDER: where their files are, public/world/near if it is not said; needs magick and avifdec)
// The page draws each of the four pictures as small as the screen allows (src/world/village/sheets.js). How sparsely a piece is laid out does not tell what it needs: covered skin is laid out seven times sparser than a face and is of one tone, and any size will do for it.
// So for every face that can be seen it is reckoned where it lies on the picture what the card would show out of the whole one and out of the smaller one, at every distance, and said is the smallest dot, in metres, from which on the two are not
// told apart: no more than SAME of 255 off, over all but LOST of what can be seen of them. Written into their light file: sheets: { cloth: { full, from: [a half, a quarter, an eighth] }, ... }. Who has no numbers keeps their pictures whole.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import * as THREE from 'three';
import { lightFile, lightOne } from '../../../src/world/village/near-light.js';
import { read, shapes } from '../../../src/world/village/near-shapes.js';

const SAME = Number(process.env.SAME ?? 3);                            // about one part in a hundred of brightness. At 2 the sparse skin under a neckline, whose relief is off by 2.1 to 3.2, kept its picture at 1024 out to 250 m
const LOST = Number(process.env.LOST ?? 0.001);
const LOOKS = 4;                                                       // the card looks so many times along a spot that is long on the picture (near.js, anisotropy)
const SIDES = [1024, 512, 256];

const sub = (a, b) => a.map((v, i) => v - b[i]);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a) => { const l = Math.hypot(...a) || 1; return a.map((v) => v / l); };

// Each triangle of a picture, a spot at a time: put(x, y, the weights of its second and third corner).
function spots([a, b, c], wide, high, put) {
  const area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
  if (Math.abs(area) < 1e-9) return;
  for (let y = Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1]))); y <= Math.min(high - 1, Math.max(a[1], b[1], c[1])); y += 1) for (let x = Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0]))); x <= Math.min(wide - 1, Math.max(a[0], b[0], c[0])); x += 1) {
    const v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / area;
    const w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / area;
    if (v >= 0 && w >= 0 && v + w <= 1) put(x, y, v, w);
  }
}
// Which faces can be seen: from all round, and a little from above and below, as light.mjs asks it.
function seen(sets) {
  const keep = sets.map(({ F }) => new Uint8Array(F.length / 3));
  const SIZE = 1400;                                                   // finer than there, for no outline is made of it but a promise that nothing else is seen
  for (const up of [-0.35, 0.05, 0.45, 0.95]) for (let k = 0; k < 16; k += 1) {
    const turn = ((k + (up > 0.2 ? 0.5 : 0)) * Math.PI) / 8;
    const ahead = unit([-Math.sin(turn), -up, -Math.cos(turn)]);
    const right = unit(cross(ahead, [0, 1, 0]));
    const over = cross(right, ahead);
    const deep = new Float32Array(SIZE * SIZE).fill(1e9);
    const whose = new Int32Array(SIZE * SIZE).fill(-1);
    sets.forEach(({ P, F }, s) => {
      const at = Array.from({ length: P.length / 3 }, (_, i) => { const d = [P[i * 3], P[i * 3 + 1] - 0.95, P[i * 3 + 2]]; return [(dot(d, right) / 2.1 + 0.5) * SIZE, (0.5 - dot(d, over) / 2.1) * SIZE, dot(d, ahead)]; });
      for (let t = 0; t < F.length; t += 3) { const [a, b, c] = [at[F[t]], at[F[t + 1]], at[F[t + 2]]]; spots([a, b, c], SIZE, SIZE, (x, y, v, w) => { const z = a[2] + v * (b[2] - a[2]) + w * (c[2] - a[2]); const i = y * SIZE + x; if (z < deep[i]) { deep[i] = z; whose[i] = (t / 3) * sets.length + s; } }); }
    });
    for (const t of whose) if (t >= 0) keep[t % sets.length][Math.floor(t / sets.length)] = 1;
  }
  return keep;
}

// ---- pictures, as the card has them ----
const TO = Float32Array.from({ length: 256 }, (_, v) => (v <= 10.31475 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4));
const from = (v) => 255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055);
function levels(file, colour, dir) {
  execFileSync('avifdec', ['--no-strict', file, join(dir, 'a.png')], { stdio: 'ignore' });
  const [w, h] = execFileSync('magick', [join(dir, 'a.png'), '-format', '%w %h', 'info:']).toString().split(' ').map(Number);
  const raw = execFileSync('magick', [join(dir, 'a.png'), '-depth', '8', 'rgb:-'], { maxBuffer: 1 << 28 });
  const out = [{ w, h, px: Float32Array.from(raw, colour ? (v) => TO[v] : (v) => v) }];
  // halved in linear light where it is a colour, and every level kept in whole bytes, as on the card
  for (let k = 0; k < SIDES.length; k += 1) {
    const p = out.at(-1);
    const q = { w: p.w >> 1, h: p.h >> 1, px: new Float32Array((p.w >> 1) * (p.h >> 1) * 3) };
    for (let y = 0; y < q.h; y += 1) for (let x = 0; x < q.w; x += 1) for (let c = 0; c < 3; c += 1) {
      const i = (y * 2 * p.w + x * 2) * 3 + c;
      const v = (p.px[i] + p.px[i + 3] + p.px[i + p.w * 3] + p.px[i + p.w * 3 + 3]) / 4;
      q.px[(y * q.w + x) * 3 + c] = colour ? TO[Math.round(from(v))] : Math.round(v);
    }
    out.push(q);
  }
  return out;
}
// What a level shows at a spot, between its four nearest dots.
function shown({ w, h, px }, u, v, out) {
  const [x, y] = [Math.min(w - 1, Math.max(0, u * w - 0.5)), Math.min(h - 1, Math.max(0, v * h - 0.5))];
  const [x0, y0] = [Math.min(w - 2, Math.floor(x)), Math.min(h - 2, Math.floor(y))];
  const [a, b] = [x - x0, y - y0];
  const i = (y0 * w + x0) * 3;
  for (let c = 0; c < 3; c += 1) out[c] = (px[i + c] * (1 - a) + px[i + 3 + c] * a) * (1 - b) + (px[i + w * 3 + c] * (1 - a) + px[i + w * 3 + 3 + c] * a) * b;
}

// How wide each of the four pictures is, and the smallest dot for a half, a quarter and an eighth of it.
export async function sizes(folder, who) {
  const bytes = readFileSync(join(folder, who + '.near'));
  const made = shapes(THREE, await read(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length)));
  const sets = [made.cloth, made.skin].map((g) => ({ P: g.attributes.position.array, F: g.index.array, UV: g.attributes.nfAt.array }));
  const keep = seen(sets);
  const dir = mkdtempSync(join(tmpdir(), 'sizes-'));
  const said = {};
  try {
    for (const [s, name] of ['cloth', 'skin'].entries()) {
      const pair = ['', '-n'].map((k) => levels(join(folder, who + '-' + name + k + '.avif'), !k, dir));
      const { P, F, UV } = sets[s];
      const [{ w, h }] = pair[0];
      // for each picture and each smaller size: how much of what is seen could be told apart, by the dot up to which it could, in steps of a tenth of an octave
      const told = pair.map(() => SIDES.map(() => new Float64Array(400)));
      let all = 0;
      const [one, two, tone] = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
      for (let t = 0; t < F.length; t += 3) {
        if (!keep[s][t / 3]) continue;
        const three = [0, 1, 2].map((k) => F[t + k]);
        const [a, b, c] = three.map((i) => [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]]);
        const at = three.map((i) => [(UV[i * 2] / 65535) * w - 0.5, (UV[i * 2 + 1] / 65535) * h - 0.5]);
        const [e, f] = [sub(b, a), sub(c, a)];
        const long = Math.hypot(...e);
        const along = dot(e, f) / (long || 1);
        const over = Math.sqrt(Math.max(0, dot(f, f) - along * along));
        if (!(long > 1e-7 && over > 1e-7)) continue;
        const [ux, vx] = [0, 1].map((k) => (at[1][k] - at[0][k]) / long);
        const [uy, vy] = [(at[2][0] - at[0][0] - ux * along) / over, (at[2][1] - at[0][1] - vx * along) / over];
        const [square, turned] = [ux * ux + vx * vx + uy * uy + vy * vy, ux * vy - uy * vx];
        const root = Math.sqrt(Math.max(0, square * square - 4 * turned * turned));
        const dots = Math.max(Math.sqrt(Math.max(0, (square - root) / 2)), Math.sqrt((square + root) / 2) / LOOKS);
        const area = (long * over) / 2;
        all += area;
        const here = [];
        spots(at, w, h, (x, y) => here.push([x, y]));
        if (!here.length) here.push([(at[0][0] + at[1][0] + at[2][0]) / 3, (at[0][1] + at[1][1] + at[2][1]) / 3]);
        const much = area / here.length;
        for (const [x, y] of here) {
          const [u, v] = [(x + 0.5) / w, (y + 0.5) / h];
          shown(pair[0].at(-1), u, v, tone);
          const pale = from(0.3 * tone[0] + 0.55 * tone[1] + 0.15 * tone[2]);
          pair.forEach((list, k) => {
            for (let small = 1; small <= SIDES.length; small += 1) {
              shown(list[small], u, v, two);
              // the card shows level fine, where a dot of the screen is 2 ** fine to 2 ** (fine + 1) dots of the picture
              for (let fine = small - 1; fine >= 0; fine -= 1) {
                shown(list[fine], u, v, one);
                // a colour is seen as it is; a lean as the light it takes or gives, about its own share of it, and an eye of 2.2 on top
                const off = k ? (pale / 2.2) * (1.2 * Math.hypot(one[0] - two[0], one[1] - two[1]) / 127.5 + 0.5 * Math.abs(one[2] - two[2]) / 255) : Math.max(...[0, 1, 2].map((q) => Math.abs(from(one[q]) - from(two[q]))));
                if (off <= SAME) continue;
                const upto = 2 ** (fine + 1) / Math.max(dots, 1);
                told[k][small - 1][Math.min(399, Math.max(0, Math.ceil(Math.log2(upto / 1e-4) * 10)))] += much;
                break;
              }
            }
          });
        }
      }
      ['', '-n'].forEach((k, i) => {
        let before = 0;                                               // a smaller one never does from nearer than a larger one
        said[name + k] = { full: pair[i][0].w, from: told[i].map((by) => { let gone = 0; for (let step = 399; step >= 0; step -= 1) { gone += by[step]; if (gone > LOST * all) { before = Math.max(before, Number((1e-4 * 2 ** (step / 10)).toPrecision(3))); break; } } return before; }) };
      });
    }
  } finally { rmSync(dir, { recursive: true }); }
  return said;
}

if (import.meta.url === 'file://' + process.argv[1] || process.argv[1]?.endsWith('/sizes.mjs')) {
  const folder = process.env.FOLDER ?? 'public/world/near';
  const people = process.argv.slice(2).filter((a) => !a.startsWith('--'));
  if (!people.length) { console.error('sizes.mjs [--write] WHO [WHO ...]'); process.exit(2); }
  for (const who of people) {
    const sheets = await sizes(folder, who);
    // as metres at 1080 dots and the walk's lens of 60 degrees, to be read by people
    console.log(who + ': ' + Object.entries(sheets).map(([k, v]) => k + ' ' + v.from.map((dot_, i) => v.full / 2 ** (i + 1) + ' from ' + (dot_ / ((2 * Math.tan(Math.PI / 6)) / 1080)).toFixed(1) + ' m').join(', ')).join(' | '));
    if (!process.argv.includes('--write')) continue;
    const path = join(folder, who + '.light');
    const file = readFileSync(path);
    const one = lightOne(file.buffer.slice(file.byteOffset, file.byteOffset + file.length));
    const pieces = {};
    for (const [k, blob] of Object.entries(one.pieces)) pieces[k] = new Uint8Array(await blob.arrayBuffer());
    writeFileSync(path, lightFile({ ...one, sheets, pieces }));
  }
}
