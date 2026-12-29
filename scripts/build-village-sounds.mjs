// The town's sounds (src/world/village/sound.js), made for the site from raw takes: each cut to the lengths SOUNDS gives, cleared of what is under and over the thing
// itself, made as loud as all the others, its loop closed, and written as mono AAC, which every browser that has the walk plays.
//
//   node scripts/build-village-sounds.mjs --from <folder of takes> [name ...]   makes them (<name>-1.wav each; the takes are not in the repository)
//   node scripts/build-village-sounds.mjs --check                               looks at the files as they are, and makes nothing
//
// It needs ffmpeg on the PATH (FFMPEG names another). For each it prints what was done and what came out, measured on the file as a browser would decode it:
//   raised   how much louder than the take it was made
//   loud     LUFS (ITU-R BS.1770), a loop's as a whole, a single one's at its loudest 0.4 s; peak in dBFS
//   hiss     between 5 and 14 kHz in its quietest tenth, dBFS: what raising a quiet take lifts with it. Water, leaves and insects are that by nature
//   seam     a loop's: how far the level in the 50 ms over the seam is from the 50 ms windows round it, dB, and its step there over the largest step of the loop
// Exit 1 when a file is missing or too long, a level is off, a seam shows or a register is over its size.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, statSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { LAP, SOUNDS } from '../src/world/village/sound.js';

const OUT = fileURLToPath(new URL('../public/world/village/sound/', import.meta.url));
const FFMPEG = process.env.FFMPEG || 'ffmpeg';
const RATE = 48000;
const BITS = '56k';
const LOUD = -23;                                                      // LUFS, all of them
const PEAK = -3;                                                       // dBFS, before the encoder, which goes a little over
export const MOST = 900_000;                                           // bytes a register

// from: where in the take it starts, seconds. cuts: where each part starts, in the order of SOUNDS' parts. band: what is kept, Hz. lap: how long a loop's end and
// its start lie over each other.
const TAKES = {
  fountain: { from: 0, lap: 0.9, band: [150, 15000] },
  market: { from: 0.1, lap: 1.4, band: [110, 7000] },                  // a murmur from over there has no top, and there the take has only its own noise
  pines: { from: 0.7, lap: 3.2, band: [90, 14000] },                   // its gusts are unlike each other: a long lap, or one is cut off where it comes round
  cicadas: { from: 0.1, lap: 0.8, band: [1200, 12000] },
  oven: { from: 0.1, lap: 0.8, band: [220, 14000] },                   // under that it is a rumble that drowns the crackle
  pigeons: { from: 0.1, band: [150, 12000] },
  awning: { from: 0.1, band: [90, 9000] },
  smith: { onsets: 6, band: [150, 14000] },                            // each blow found by its start
  donkey: { from: 0, band: [100, 14000] },
  door: { from: 0.4, band: [80, 9000], tail: 0.4 },
  crickets: { from: 0.1, lap: 1.0, band: [3000, 11000] },              // all under it is hum
  tavern: { from: 0.1, lap: 1.2, band: [90, 4500] },                   // muffled, as asked for: over that is noise alone
  torch: { from: 0.1, lap: 0.8, band: [220, 14000] },
  dragon: { take: 'dragon-sleep', cuts: [0.5, 3.75, 9.0], even: true, band: [45, 6000] },
  wings: { from: 0, band: [45, 7000], tail: 0.6 },
  hatchling: { from: 0, band: [150, 14000] },
  owl: { from: 0, band: [180, 3000] },
};

const db = (x) => 20 * Math.log10(Math.max(x, 1e-9));
const gain = (d) => 10 ** (d / 20);
function ffmpeg(args, input) {
  const { status, stdout, stderr, error } = spawnSync(FFMPEG, ['-hide_banner', '-loglevel', 'error', '-y', ...args], { input, maxBuffer: 1 << 28 });
  if (error || status) throw new Error('ffmpeg: ' + (error?.message ?? stderr.toString().slice(0, 400)));
  return stdout;
}
const floats = (buf) => new Float32Array(buf.buffer.slice(buf.byteOffset, buf.byteOffset + (buf.length & ~3)));
const read = (file, filters = []) => floats(ffmpeg(['-i', file, '-af', ['aformat=channel_layouts=mono', ...filters].join(','), '-ar', String(RATE), '-f', 'f32le', '-']));
const passed = (x, filters) => floats(ffmpeg(['-f', 'f32le', '-ar', String(RATE), '-ac', '1', '-i', '-', '-af', filters.join(','), '-f', 'f32le', '-'], Buffer.from(x.buffer, x.byteOffset, x.byteLength)));

// ---- measures ----

// BS.1770's two filters at 48 kHz: the head's rise, and the low cut.
const K = [[1.53512485958697, -2.69169618940638, 1.19839281085285, -1.69065929318241, 0.73248077421585], [1, -2, 1, -1.99004745483398, 0.99007225036621]];
function weighed(x) {
  let y = Float64Array.from(x);
  for (const [b0, b1, b2, a1, a2] of K) {
    let [x1, x2, y1, y2] = [0, 0, 0, 0];
    y = y.map((v) => { const o = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; [x2, x1, y2, y1] = [x1, v, y1, o]; return o; });
  }
  return y;
}
const power = (x, from = 0, to = x.length) => { let s = 0; for (let i = from; i < to; i += 1) s += x[i] * x[i]; return s / Math.max(1, to - from); };
const windows = (x, secs, step = secs) => { const [n, by] = [Math.round(secs * RATE), Math.round(step * RATE)]; const out = []; for (let i = 0; i + n <= x.length; i += by) out.push(power(x, i, i + n)); return out; };
const lufs = (p) => -0.691 + 10 * Math.log10(Math.max(p, 1e-12));
const loudness = (x, loop) => { const y = weighed(x); return lufs(loop ? power(y) : Math.max(...windows(y, Math.min(0.4, x.length / RATE), 0.1))); };
const peak = (x) => x.reduce((m, v) => Math.max(m, Math.abs(v)), 0);
const hiss = (x) => { const all = windows(passed(x, ['highpass=f=5000:p=2', 'highpass=f=5000:p=2', 'lowpass=f=14000:p=2']), 0.1).sort((a, b) => a - b); return 10 * Math.log10(Math.max(all[Math.floor(all.length / 10)] ?? 0, 1e-12)); };
function seam(x, loop) {                                               // x: the file as decoded. The loop as it is played, twice
  const [a, n] = [Math.round((LAP / 2) * RATE), Math.round(loop * RATE)];
  const y = new Float32Array(2 * n);
  for (let i = 0; i < 2 * n; i += 1) y[i] = x[a + (i % n)];
  const w = Math.round(0.05 * RATE);
  const at = (i) => 10 * Math.log10(Math.max(power(y, i - w / 2, i + w / 2), 1e-12));
  const round = [-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6].map((k) => at(n + k * w));
  const off = Math.max(0, at(n) - Math.max(...round), Math.min(...round) - at(n));
  let most = 0;
  for (let i = 1; i < n; i += 1) most = Math.max(most, Math.abs(y[i] - y[i - 1]));
  return { off, step: Math.abs(y[n] - y[n - 1]) / most };
}

// ---- making ----

const slice = (x, from, long) => { const a = Math.round(from * RATE); const out = new Float32Array(Math.round(long * RATE)); out.set(x.subarray(a, a + out.length)); return out; };
function faded(x, secsIn, secsOut) {
  const [a, b] = [Math.round(secsIn * RATE), Math.round(secsOut * RATE)];
  for (let i = 0; i < a; i += 1) x[i] *= i / a;
  for (let i = 0; i < b; i += 1) x[x.length - 1 - i] *= 0.5 - 0.5 * Math.cos((Math.PI * i) / b);
  return x;
}
// The end laid over the start, each as strong as it takes for the two together to be as loud as either.
function closed(x, from, loop, lap) {
  const out = slice(x, from, loop);
  const after = slice(x, from + loop, lap);
  for (let i = 0; i < after.length; i += 1) { const t = ((i + 0.5) / after.length) * (Math.PI / 2); out[i] = out[i] * Math.sin(t) + after[i] * Math.cos(t); }
  return out;
}
// Peaks held under a line: the gain it takes at each, held 4 ms to either side and eased. round: a loop's end is its start's neighbour.
function held(x, most, round) {
  const [n, w] = [x.length, Math.round(0.004 * RATE)];
  if (peak(x) <= most) return x;
  const need = new Float32Array(n).fill(1);
  const index = (i) => (round ? (i + n) % n : Math.min(n - 1, Math.max(0, i)));
  for (let i = 0; i < n; i += 1) if (Math.abs(x[i]) > most) { const g = most / Math.abs(x[i]); for (let k = -w; k <= w; k += 1) { const j = index(i + k); need[j] = Math.min(need[j], g); } }
  let sum = 0;
  for (let k = -w; k <= w; k += 1) sum += need[index(k)];
  return x.map((v, i) => { const g = sum / (2 * w + 1); sum += need[index(i + w + 1)] - need[index(i - w)]; return v * g; });
}
function starts(x, many) {                                             // where a blow begins: 5 ms far louder than the 60 ms before them
  const e = windows(x, 0.005);
  const out = [];
  for (let i = 12; i < e.length && out.length < many; i += 1) if (e[i] > 0.002 && e[i] > 30 * (e.slice(i - 12, i).reduce((a, b) => a + b) / 12)) { out.push(i * 0.005 - 0.015); i += 160; }
  return out;
}
function make(name, folder) {
  const { loop, long, parts } = SOUNDS[name];
  const how = TAKES[name];
  const raw = read(path.join(folder, (how.take ?? name) + '-1.wav'), ['highpass=f=' + how.band[0] + ':p=2', 'highpass=f=' + how.band[0] + ':p=2', 'lowpass=f=' + how.band[1] + ':p=2', 'lowpass=f=' + how.band[1] + ':p=2']);
  let x;
  if (loop) {
    if (raw.length < (how.from + loop + how.lap) * RATE - 1) throw new Error(name + ': the take is too short');
    x = closed(raw, how.from, loop, how.lap);
  } else if (parts) {
    x = new Float32Array(Math.round(long * RATE));
    const at = how.onsets ? starts(raw, how.onsets) : how.cuts;
    if (at.length !== parts.length) throw new Error(name + ': ' + at.length + ' parts found, ' + parts.length + ' wanted');
    const cut = parts.map(([a, b], k) => faded(slice(raw, at[k], b - a), how.onsets ? 0.004 : 0.15, how.onsets ? 0.25 : 0.4));
    const loud = cut.map((c) => loudness(c));
    const more = loud.map((l) => (how.even ? gain(Math.max(...loud) - l) : 1));
    parts.forEach(([a], k) => x.set(cut[k].map((v) => v * more[k]), Math.round(a * RATE)));
  } else x = faded(slice(raw, how.from, long), 0.004, how.tail ?? 0.25);
  const before = loudness(x, loop);
  let up = LOUD - before;
  let y;
  for (let k = 0; k < 4; k += 1) {                                    // what the peaks lose is given back
    y = held(x.map((v) => v * gain(up)), gain(PEAK), !!loop);
    up += LOUD - loudness(y, loop);
  }
  if (loop) {
    const [n, lap] = [y.length, Math.round(LAP * RATE)];
    y = Float32Array.from({ length: n + 2 * lap }, (_, i) => y[(i - lap + n) % n]);
  }
  ffmpeg(['-f', 'f32le', '-ar', String(RATE), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-c:a', 'aac', '-b:a', BITS, '-movflags', '+faststart', path.join(OUT, name + '.m4a')], Buffer.from(y.buffer));
  return up;
}

// ---- and looking ----

let failed = 0;
const args = process.argv.slice(2);
const at = args.indexOf('--from');
const folder = at < 0 ? null : args[at + 1];
const names = args.filter((a, i) => !a.startsWith('--') && (at < 0 || i !== at + 1));
for (const n of names) if (!SOUNDS[n]) { console.log('FAILED: no sound ' + n); process.exit(1); }
if (!folder && !args.includes('--check')) { console.log('usage: build-village-sounds.mjs --from <folder> [name ...] | --check'); process.exit(2); }
mkdirSync(OUT, { recursive: true });
const sizes = { day: 0, night: 0 };
let looked = 0;
for (const [name, { loop, long, modes }] of Object.entries(SOUNDS)) {
  const file = path.join(OUT, name + '.m4a');
  const up = folder && (!names.length || names.includes(name)) ? make(name, folder) : null;
  if (!existsSync(file)) { failed += 1; console.log('  FAILED  ' + name + ': not there'); continue; }
  looked += 1;
  const x = read(file);
  const bytes = statSync(file).size;
  for (const m of modes) sizes[m] += bytes;
  const want = loop ? loop + 2 * LAP : long;
  const loud = loudness(loop ? slice(x, LAP, loop) : x, loop);
  const wrong = [];
  if (x.length / RATE < want - 0.01 || x.length / RATE > want + 0.1) wrong.push('it lasts ' + (x.length / RATE).toFixed(2) + ' s and not ' + want.toFixed(2));
  if (Math.abs(loud - LOUD) > 1) wrong.push('its level is off');
  if (db(peak(x)) > -0.5) wrong.push('it peaks too high');
  const s = loop ? seam(x, loop) : null;
  if (s && (s.off > 1.5 || s.step > 1)) wrong.push('its seam shows');
  console.log((wrong.length ? '  FAILED  ' : '  ok      ') + name.padEnd(10) + (up === null ? '' : ' raised ' + up.toFixed(1).padStart(5)) + '  loud ' + loud.toFixed(1) + '  peak ' + db(peak(x)).toFixed(1) + '  hiss ' + hiss(x).toFixed(0)
    + (s ? '  seam ' + s.off.toFixed(1) + ' dB, step ' + s.step.toFixed(2) : '') + '  ' + (bytes / 1000).toFixed(0) + ' kB' + (wrong.length ? '  ' + wrong.join(', ') : ''));
  if (wrong.length) failed += 1;
}
for (const [mode, bytes] of Object.entries(sizes)) {
  const ok = bytes > 0 && bytes <= MOST;
  if (!ok) failed += 1;
  console.log((ok ? '  ok      ' : '  FAILED  ') + mode + ': ' + bytes + ' bytes of ' + MOST);
}
console.log(looked + ' files looked at, ' + failed + ' failed');
process.exitCode = failed ? 1 : 0;
