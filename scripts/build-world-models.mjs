// Builds the room's modelled props: runs headless Blender over every world-models/<prop>.py (the
// kit, kit.py, is not a prop), and node over a <prop>.mjs, and writes public/world/models/<prop>.glb, then checks each .glb
// against the spec: no Draco, no textures or UVs, the bake (COLOR_0, kit.py) on the made primitive
// and not all white, material names the room can paint (made, lit-<key>), and the budgets.
//
//   node scripts/build-world-models.mjs                  every prop
//   node scripts/build-world-models.mjs table chair      only these
//   node scripts/build-world-models.mjs --preview DIR    and Workbench previews of each into DIR
//
// Blender comes from the BLENDER environment variable, else the platform's default install.
// Exits 1 with a FAILED: line when Blender fails, a check fails or a budget is broken.
import { spawnSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SRC = path.join(ROOT, 'world-models');
const OUT = path.join(ROOT, 'public', 'world', 'models');
const BUDGET = { propBytes: 300 * 1024, propTris: 12000, allBytes: 2.5 * 1024 * 1024, allTris: 120000 };
const NAMES = /^(made|lit-[a-z][a-zA-Z0-9]*)$/;
const ROOM_NAMES = /^stone-[a-z][a-zA-Z0-9]*$/;                         // room/: the room paints its carved parts itself (order.js)
const EXTENSIONS = ['KHR_mesh_quantization'];                             // places in 16 bits: three reads them as they are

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

// The darkest value of a colour accessor's red (how open a spot is), 0 to 1.
function darkest(json, bin, index) {
  const a = json.accessors[index];
  const view = json.bufferViews[a.bufferView];
  const [size, read] = { 5121: [1, (at) => bin.readUInt8(at) / 255], 5123: [2, (at) => bin.readUInt16LE(at) / 65535], 5126: [4, (at) => bin.readFloatLE(at)] }[a.componentType];
  const step = view.byteStride ?? size * (a.type === 'VEC4' ? 4 : 3);
  const from = (view.byteOffset ?? 0) + (a.byteOffset ?? 0);
  let low = 1;
  for (let i = 0; i < a.count; i += 1) low = Math.min(low, read(from + i * step));
  return low;
}

// The glTF's JSON chunk and what it declares, for the checks. The shade: a made primitive must be darker
// than white somewhere; a lit-<key> one is drawn unlit (rig.lit) and carries none.
function inspect(file, room = false) {
  const buf = readFileSync(file);
  if (buf.readUInt32LE(0) !== 0x46546c67) throw new Error('not a binary glTF');
  const end = 20 + buf.readUInt32LE(12);
  const json = JSON.parse(buf.subarray(20, end).toString('utf8'));
  const bin = buf.subarray(end + 8);
  const problems = [];
  const odd = (json.extensionsUsed ?? []).filter((x) => !EXTENSIONS.includes(x));
  if (odd.length) problems.push('extensions ' + odd.join(', ') + ' (no Draco)');
  if ((json.images ?? []).length || (json.textures ?? []).length) problems.push('it carries textures (text and images stay on the canvas)');
  let tris = 0;
  for (const mesh of json.meshes ?? []) {
    const sides = 2 ** (mesh.name.split('_')[1] ?? '').length;            // a half or a quarter kept (kit.py, fold)
    for (const p of mesh.primitives) {
      const a = p.attributes;
      const material = json.materials?.[p.material]?.name ?? '';
      if (!material.startsWith('lit-')) {
        if (a.COLOR_0 === undefined) problems.push(mesh.name + ': a primitive has no baked shade (COLOR_0)');
        else if (darkest(json, bin, a.COLOR_0) > 0.995) problems.push(mesh.name + ': the baked shade of ' + material + ' is all white');
      }
      if (a.TEXCOORD_0 !== undefined) problems.push(mesh.name + ': a primitive has UVs (none are used)');
      const count = p.indices !== undefined ? json.accessors[p.indices].count : json.accessors[a.POSITION].count;
      tris += (count / 3) * sides;
    }
  }
  for (const m of json.materials ?? []) if (!(room ? ROOM_NAMES : NAMES).test(m.name)) problems.push('material ' + JSON.stringify(m.name) + (room ? ' is not stone-<key>' : ' is not made or lit-<key>'));
  return { tris, problems, materials: (json.materials ?? []).map((m) => m.name) };
}

const args = process.argv.slice(2);
const previewAt = args.indexOf('--preview');
const preview = previewAt >= 0 ? path.resolve(args[previewAt + 1] ?? '') : null;
const wanted = args.filter((a, i) => !a.startsWith('--') && !(previewAt >= 0 && i === previewAt + 1));
const inFolder = (dir) => (existsSync(path.join(SRC, dir)) ? readdirSync(path.join(SRC, dir)) : []).filter((f) => /\.(py|mjs)$/.test(f) && f !== 'kit.py' && !f.startsWith('_')).map((f) => path.posix.join(dir, f.replace(/\.\w+$/, ''))).sort();
const props = [...inFolder(''), ...inFolder('room')];                 // room/: the architecture's carved parts, several objects to a file
for (const w of wanted) if (!props.includes(w)) { console.log('FAILED: no world-models/' + w + '.py'); process.exit(1); }
const run = wanted.length ? wanted : props;
const exe = blender();
console.log('blender ' + exe + ' (' + os.platform() + ')');

let failed = 0;
for (const prop of run) {
  const started = Date.now();
  const out = path.join(OUT, path.basename(prop) + '.glb');
  // Blender's Python ignores PYTHONDONTWRITEBYTECODE, so the switch is set in it before the prop
  // runs: importing kit.py would otherwise leave world-models/__pycache__ behind.
  const cmd = ['--background', '--factory-startup', '--python-expr', 'import sys; sys.dont_write_bytecode = True', '--python', path.join(SRC, prop + '.py'), '--', '--out', out, ...(preview ? ['--preview', preview] : [])];
  const drawn = path.join(SRC, prop + '.mjs');                        // drawn with the room's own tools in node, not Blender
  const r = existsSync(drawn) ? spawnSync(process.execPath, [drawn, '--out', out], { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 }) : spawnSync(exe, cmd, { cwd: ROOT, encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  const text = (r.stdout ?? '') + (r.stderr ?? '');
  const lines = text.split('\n');
  for (const l of lines) if (/^(FAILED|WARNING|Traceback|Error)/.test(l) || /Error:/.test(l)) console.log('  ' + prop + ': ' + l);
  if (r.error || r.status !== 0 || !lines.some((l) => l.startsWith('WROTE '))) {
    failed += 1;
    console.log('FAILED: ' + prop + ': its generator exited ' + (r.error?.message ?? r.status));
    if (!lines.some((l) => l.startsWith('FAILED'))) console.log(lines.filter(Boolean).slice(-12).map((l) => '  ' + l).join('\n'));
    continue;
  }
  const got = inspect(out, prop.startsWith('room/'));
  const bytes = statSync(out).size;
  console.log(prop + ': ' + got.tris + ' triangles, ' + (bytes / 1024).toFixed(1) + ' kB, materials ' + got.materials.join(' ') + ' (' + ((Date.now() - started) / 1000).toFixed(1) + ' s)');
  for (const p of got.problems) { failed += 1; console.log('FAILED: ' + prop + ': ' + p); }
  if (got.tris > BUDGET.propTris) { failed += 1; console.log('FAILED: ' + prop + ': ' + got.tris + ' triangles, over ' + BUDGET.propTris); }
  if (bytes > BUDGET.propBytes) { failed += 1; console.log('FAILED: ' + prop + ': ' + bytes + ' bytes, over ' + BUDGET.propBytes); }
}

// Nothing but the GLBs (and previews, when asked): a compiled kit in the source folder is a fault.
const stray = path.join(SRC, '__pycache__');
if (existsSync(stray)) { failed += 1; console.log('FAILED: ' + path.relative(ROOT, stray) + ' was written; Blender compiled the kit'); }

// Every built prop together, whether or not it was rebuilt now.
let allBytes = 0;
let allTris = 0;
const built = existsSync(OUT) ? readdirSync(OUT).filter((f) => f.endsWith('.glb')) : [];
for (const f of built) {
  allBytes += statSync(path.join(OUT, f)).size;
  allTris += inspect(path.join(OUT, f)).tris;
}
console.log('all props: ' + built.length + ' files, ' + allTris + ' triangles of ' + BUDGET.allTris + ', ' + (allBytes / 1024).toFixed(1) + ' kB of ' + (BUDGET.allBytes / 1024) + ' kB');
if (allTris > BUDGET.allTris || allBytes > BUDGET.allBytes) { failed += 1; console.log('FAILED: all props over budget'); }
if (failed) process.exit(1);
