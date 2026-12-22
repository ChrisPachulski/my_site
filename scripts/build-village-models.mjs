// Builds the village's models (SPEC.md, "Models"): runs headless Blender over every
// world-models/village/arch/<name>.py and world-models/village/cast/<name>.py (files starting with
// an underscore are kits, not models) and writes public/world/village/<name>.glb, then checks each
// .glb: no Draco, no textures or UVs, the baked occlusion (COLOR_0) on every primitive, material
// names the village can paint (stone-<key>, lit-<key>, paint-<key>, glow-<key>), and the budgets.
//
//   node scripts/build-village-models.mjs                  every model
//   node scripts/build-village-models.mjs fountain dog     only these
//   node scripts/build-village-models.mjs --preview DIR    and Workbench previews of each into DIR
//
// Blender comes from the BLENDER environment variable, else the platform's default install.
// Exits 1 with a FAILED: line when Blender fails, a check fails or a budget is broken.
import { spawnSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SRC = path.join(ROOT, 'world-models', 'village');
const DIRS = ['arch', 'cast'];
const OUT = path.join(ROOT, 'public', 'world', 'village');
// The forecourt's budget (SPEC.md, "Budgets"). The total was 2.6 MB as a proposal; the first build
// measured 64,623 triangles and 4,001 kB raw (888 kB gzipped, which is what a visitor fetches): a
// flat-shaded triangle with its baked shade costs about 62 bytes, so 80,000 triangles need 4.9 MB.
const BUDGET = { propBytes: 420 * 1024, propTris: 14000, allBytes: 4.9 * 1024 * 1024, allTris: 80000 };
const NAMES = /^(stone|lit|paint|glow)-[a-z][a-zA-Z0-9]*$/;

function blender() {
  if (process.env.BLENDER) return process.env.BLENDER;
  if (process.platform === 'darwin') return '/Applications/Blender.app/Contents/MacOS/Blender';
  if (process.platform === 'win32') {
    const base = path.join(process.env.ProgramFiles || 'C:\\Program Files', 'Blender Foundation');
    const found = existsSync(base) ? readdirSync(base).filter((d) => d.startsWith('Blender')).sort().reverse() : [];
    if (found.length) return path.join(base, found[0], 'blender.exe');
  }
  return 'blender';                                                     // on the PATH (Linux)
}

// The glTF's JSON chunk and what it declares, for the checks.
function inspect(file) {
  const buf = readFileSync(file);
  if (buf.readUInt32LE(0) !== 0x46546c67) throw new Error('not a binary glTF');
  const json = JSON.parse(buf.subarray(20, 20 + buf.readUInt32LE(12)).toString('utf8'));
  const problems = [];
  if ((json.extensionsUsed ?? []).length) problems.push('extensions ' + json.extensionsUsed.join(', ') + ' (no Draco, no extensions)');
  if ((json.images ?? []).length || (json.textures ?? []).length) problems.push('it carries textures (text and images stay on the canvas)');
  let tris = 0;
  for (const mesh of json.meshes ?? []) {
    for (const p of mesh.primitives) {
      const a = p.attributes;
      if (a.COLOR_0 === undefined) problems.push(mesh.name + ': a primitive has no baked shade (COLOR_0)');
      if (a.TEXCOORD_0 !== undefined) problems.push(mesh.name + ': a primitive has UVs (none are used)');
      const count = p.indices !== undefined ? json.accessors[p.indices].count : json.accessors[a.POSITION].count;
      tris += count / 3;
    }
  }
  for (const m of json.materials ?? []) if (!NAMES.test(m.name)) problems.push('material ' + JSON.stringify(m.name) + ' is not stone-, lit-, paint- or glow-<key>');
  return { tris, problems, materials: (json.materials ?? []).map((m) => m.name) };
}

const args = process.argv.slice(2);
const previewAt = args.indexOf('--preview');
const preview = previewAt >= 0 ? path.resolve(args[previewAt + 1] ?? '') : null;
const wanted = args.filter((a, i) => !a.startsWith('--') && !(previewAt >= 0 && i === previewAt + 1));
const where = {};
for (const d of DIRS) {
  if (!existsSync(path.join(SRC, d))) continue;
  for (const f of readdirSync(path.join(SRC, d))) {
    if (!f.endsWith('.py') || f.startsWith('_')) continue;
    if (where[f.slice(0, -3)]) { console.log('FAILED: ' + f + ' is in both arch and cast'); process.exit(1); }
    where[f.slice(0, -3)] = d;
  }
}
const props = Object.keys(where).sort();
for (const w of wanted) if (!props.includes(w)) { console.log('FAILED: no world-models/village/{arch,cast}/' + w + '.py'); process.exit(1); }
const run = wanted.length ? wanted : props;
const exe = blender();
console.log('blender ' + exe + ' (' + os.platform() + ')');

let failed = 0;
for (const prop of run) {
  const started = Date.now();
  const out = path.join(OUT, prop + '.glb');
  // Blender's Python ignores PYTHONDONTWRITEBYTECODE, so the switch is set in it before the prop
  // runs: importing kit.py would otherwise leave world-models/__pycache__ behind.
  const cmd = ['--background', '--factory-startup', '--python-expr', 'import sys; sys.dont_write_bytecode = True', '--python', path.join(SRC, where[prop], prop + '.py'), '--', '--out', out, ...(preview ? ['--preview', preview] : [])];
  const r = spawnSync(exe, cmd, { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  const text = (r.stdout ?? '') + (r.stderr ?? '');
  const lines = text.split('\n');
  for (const l of lines) if (/^(FAILED|WARNING|Traceback|Error)/.test(l) || /Error:/.test(l)) console.log('  ' + prop + ': ' + l);
  if (r.error || r.status !== 0 || !lines.some((l) => l.startsWith('WROTE '))) {
    failed += 1;
    console.log('FAILED: ' + prop + ': Blender exited ' + (r.error?.message ?? r.status));
    if (!lines.some((l) => l.startsWith('FAILED'))) console.log(lines.filter(Boolean).slice(-12).map((l) => '  ' + l).join('\n'));
    continue;
  }
  const got = inspect(out);
  const bytes = statSync(out).size;
  console.log(prop + ': ' + got.tris + ' triangles, ' + (bytes / 1024).toFixed(1) + ' kB, materials ' + got.materials.join(' ') + ' (' + ((Date.now() - started) / 1000).toFixed(1) + ' s)');
  for (const p of got.problems) { failed += 1; console.log('FAILED: ' + prop + ': ' + p); }
  if (got.tris > BUDGET.propTris) { failed += 1; console.log('FAILED: ' + prop + ': ' + got.tris + ' triangles, over ' + BUDGET.propTris); }
  if (bytes > BUDGET.propBytes) { failed += 1; console.log('FAILED: ' + prop + ': ' + bytes + ' bytes, over ' + BUDGET.propBytes); }
}

// Nothing but the GLBs (and previews, when asked): a compiled kit in the source folder is a fault.
for (const d of ['', ...DIRS]) {
  const stray = path.join(SRC, d, '__pycache__');
  if (existsSync(stray)) { failed += 1; console.log('FAILED: ' + path.relative(ROOT, stray) + ' was written; Blender compiled a kit'); }
}

// Every built prop together, whether or not it was rebuilt now.
let allBytes = 0;
let allTris = 0;
const built = existsSync(OUT) ? readdirSync(OUT).filter((f) => f.endsWith('.glb')) : [];
for (const f of built) {
  allBytes += statSync(path.join(OUT, f)).size;
  allTris += inspect(path.join(OUT, f)).tris;
}
console.log('all village models: ' + built.length + ' files, ' + allTris + ' triangles of ' + BUDGET.allTris + ', ' + (allBytes / 1024).toFixed(1) + ' kB of ' + (BUDGET.allBytes / 1024) + ' kB');
if (allTris > BUDGET.allTris || allBytes > BUDGET.allBytes) { failed += 1; console.log('FAILED: all village models over budget'); }
if (failed) process.exit(1);
