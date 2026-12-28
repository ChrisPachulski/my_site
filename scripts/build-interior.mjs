// Builds a building's inside, for each register: headless Blender runs world-models/town/interiors/<id>.py (which models it, lights it and bakes the
// light), then pack.py writes public/world/village/interiors/<id>-<day|night>.room, the one file a visitor fetches. Prints its size and
// triangles against the budget and exits 1 when one is broken.
//
//   node scripts/build-interior.mjs smithy              both registers (about four minutes on an idle machine)
//   node scripts/build-interior.mjs smithy day          one
//   node scripts/build-interior.mjs smithy --quick      few samples and a small map: to look at shapes
//   node scripts/build-interior.mjs smithy --pack       packs what was baked last again
//   node scripts/build-interior.mjs --check             only the budgets, over what is built
//
// What Blender leaves between the two is kept in ROOM_WORK, or in the system's temporary folder. Blender comes from the BLENDER environment variable, else the platform's default install;
// Python 3 with numpy and Pillow from PYTHON, else python3.
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, readdirSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { gunzipSync } from 'node:zlib';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const FROM = path.join(ROOT, 'world-models', 'town', 'interiors');
const OUT = path.join(ROOT, 'public', 'world', 'village', 'interiors');
const WORK = process.env.ROOM_WORK || path.join(os.tmpdir(), 'interiors');
const BUDGET = { wire: 350 * 1024, triangles: 60000, map: 300 * 1000 };      // one inside, one register
// A room with a scanned portrait may be larger: a face takes its triangles and its bytes (interiors/scan.py).
const MORE = { domus: 68000, library: 68000, odeon: 68000, shrine: 68000, tavern: 68000, assay: 68000, 'counting-house': 68000, gatehouse: 68000, watch: 68000, customs: 68000, smithy: 68000, bakery: 68000, tenement: 68000, post: 68000, bellhall: 68000 };
const WIDE = { domus: 360 * 1024, library: 375 * 1024, odeon: 375 * 1024, shrine: 375 * 1024, tavern: 375 * 1024, assay: 375 * 1024, 'counting-house': 375 * 1024, gatehouse: 375 * 1024, watch: 375 * 1024, customs: 375 * 1024, smithy: 390 * 1024, bakery: 375 * 1024, tenement: 375 * 1024, post: 390 * 1024, bellhall: 375 * 1024 };
const args = process.argv.slice(2);
const [id, ...modes] = args.filter((a) => !a.startsWith('--'));
const blender = process.env.BLENDER || (process.platform === 'darwin' ? '/Applications/Blender.app/Contents/MacOS/Blender' : 'blender');

const run = (exe, list, env = {}) => new Promise((done) => {
  const child = spawn(exe, list, { cwd: ROOT, env: { ...process.env, ...env } });
  let text = '';
  for (const s of [child.stdout, child.stderr]) s.on('data', (d) => { text += d; });
  child.on('error', (e) => done([1, e.message]));
  child.on('close', (code) => done([code, text]));
});
let failed = 0;
if (id && !args.includes('--check')) {
  mkdirSync(OUT, { recursive: true });
  mkdirSync(WORK, { recursive: true });
  const both = modes.length ? modes : ['day', 'night'];
  if (!args.includes('--pack')) {
    for (const mode of both) {                                      // one after the other: they bake on the one card
      const [code, text] = await run(blender, ['--background', '--factory-startup', '--python-exit-code', '1', '--python-expr', 'import sys; sys.dont_write_bytecode = True', '--python', path.join(FROM, id + '.py'), '--', mode, WORK], args.includes('--quick') ? { ROOM_MAP: '512', ROOM_SAMPLES: '24', ROOM_EYES: '14' } : {});
      const lines = text.split('\n').filter(Boolean);
      if (code || !lines.some((l) => l.startsWith('WROTE '))) { failed += 1; console.log('FAILED: ' + id + ' ' + mode + ': Blender exited ' + code + '\n' + lines.slice(-14).map((l) => '  ' + l).join('\n')); } else console.log(lines.filter((l) => /^(ROOM|BAKED|WROTE|NOTE)/.test(l)).join('\n'));
    }
  }
  if (!failed) {
    const [code, text] = await run(process.env.PYTHON || 'python3', [path.join(FROM, 'pack.py'), WORK, OUT, ...both.map((m) => id + '-' + m)]);
    if (code) failed += 1;
    console.log(text.trim());
  }
}
for (const f of readdirSync(OUT).filter((n) => n.endsWith('.room')).sort()) {
  const packed = readFileSync(path.join(OUT, f));
  const raw = gunzipSync(packed);
  const head = JSON.parse(raw.subarray(8, 8 + raw.readUInt32LE(4)).toString('utf8'));
  const triangles = head.meshes.reduce((n, m) => n + m.indices, 0) / 3;
  const room = f.replace(/-(day|night)\.room$/, '');
  const most = MORE[room] ?? BUDGET.triangles;
  const wire = WIDE[room] ?? BUDGET.wire;
  console.log(f + ': ' + (packed.length / 1024).toFixed(0) + ' kB of ' + wire / 1024 + ', ' + triangles + ' triangles of ' + most + ', light map ' + (head.map[0] / 1000).toFixed(0) + ' kB of ' + BUDGET.map / 1000);
  if (packed.length > wire || triangles > most || head.map[0] > BUDGET.map) { failed += 1; console.log('FAILED: ' + f + ' is over its budget'); }
}
if (failed) process.exit(1);
