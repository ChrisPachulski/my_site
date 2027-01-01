// Builds what stands outside the south door: runs headless Blender over
//   world-models/town/export_site.py            town-shell.glb, town-day.glb and town-night.glb, the forecourt, one process a file;
//                                               and <id>-shell, -day and -night.glb, one process each other district (districts/<id>.py)
//   world-models/village/arch/backdrop.py       backdrop.glb: the wall, the hills, the aqueduct
// into public/world/village/, then checks each .glb: no Draco, no textures or UVs, the baked shade (COLOR_0)
// on every primitive, material names the village can paint, every figure the plan names, no ground that faces down, and the budgets.
//
//   node scripts/build-village-models.mjs                  everything (about five minutes on an idle machine)
//   node scripts/build-village-models.mjs day south        only these: shell, day and night are the forecourt's, south, east and west a district's three
//   node scripts/build-village-models.mjs --check          only the checks, over what is built
//
// A file built again has no list of the faces nobody can see (bury-village-faces.mjs), and one whose faces it hid loses its own: they are drawn whole till that is run, before a landing.
//
// Entering walk mode fetches the forecourt; the other districts follow it. So there is a limit on that first entry, one on each district, and one
// on the whole town, a register each.
//
// Blender comes from the BLENDER environment variable, else the platform's default install.
// Exits 1 with a FAILED: line when Blender or its Python fails, a file it was run for is not written, a check fails or a budget is broken.
import { execFileSync, spawn } from 'node:child_process';
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { CAST } from '../src/world/village/plan.js';
import { TOWN } from '../src/world/village/paint.js';
import { DISTRICTS } from '../src/world/village/districts/index.js';
import { unstep } from '../src/world/village/batch.js';
import { terse } from '../src/world/terse.js';
import { changed, goes, print, withList } from './village/buried.mjs';
import { packed } from './village/packed.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'public', 'world', 'village');
const TOWN_PY = path.join(ROOT, 'world-models', 'town', 'export_site.py');
const FILES = {
  shell: ['town-shell', [TOWN_PY, '--', '--layers', 'shell', '--out', OUT]],
  day: ['town-day', [TOWN_PY, '--', '--layers', 'day', '--out', OUT]],
  night: ['town-night', [TOWN_PY, '--', '--layers', 'night', '--out', OUT]],
  backdrop: ['backdrop', [path.join(ROOT, 'world-models', 'village', 'arch', 'backdrop.py'), '--', '--out', path.join(OUT, 'backdrop.glb')]],
  ...Object.fromEntries(DISTRICTS.map(({ id }) => [id, [id + '-shell', [TOWN_PY, '--', '--district', id, '--out', OUT], [id + '-day', id + '-night']]])),
};
const NAMES = Object.values(FILES).flatMap(([name, , more = []]) => [name, ...more]);
// What a visitor fetches is the wire, a file's shorter copy (src/world/terse.js) gzipped: the shell, a register's dressing and the backdrop. drawn counts a laid
// piece every time it is laid, in one register.
// The numbers fell on 2026-12-28, when what is weighed changed: it was the .glb gzipped and is now the shorter copy gzipped, which is what is sent, and the same
// first entry went from 2969 kB to 2621 by day. The limits came down with it, so that what was won is a visitor's and not the next pieces': a lane that needs more asks.
const BUDGET = {
  wire: { day: 2700 * 1024, night: 2660 * 1024 }, maps: 300 * 1000, drawn: 1430000,                    // the first entry. wire: gzipped bytes a visitor fetches for one register, the detail maps among them: what it was before the town was opened and two fifths of the forecourt's own files more, for what stands there to be made from arm's reach
  districts: { south: { wire: 1320 * 1024, drawn: 1080000 }, east: { wire: 1080 * 1024, drawn: 735000 }, west: { wire: 1030 * 1024, drawn: 1125000 } },      // a register's. Each district's drawn is mostly small things laid many times (leaves, grass, tiles, wattle, seats): cheap to fetch, but a visitor's machine writes each of them out (batch.js lays()) and keeps it. A frame draws a part of them (bundle.js)
  town: { wire: 6200 * 1024 },
};
const MAPS = path.join(ROOT, 'src', 'world', 'village', 'detail.webp');   // world-models/town/detail_maps.py makes it
const GROUND = /^(ground|until-.*)$/;                                      // the shells' groups that are the ground (export_site.py)
const PAINTED = /^(stone|lit|paint|glow)-[a-z][a-zA-Z0-9-]*$/;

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
  const other = (json.extensionsUsed ?? []).filter((e) => e !== 'KHR_mesh_quantization');
  if (other.length) problems.push('extensions ' + other.join(', ') + ' (only quantized attributes, no Draco)');
  if ((json.images ?? []).length || (json.textures ?? []).length) problems.push('it carries textures (text and images stay on the canvas)');
  const town = path.basename(file) !== 'backdrop.glb';
  const part = {};
  let drawn = 0;
  for (const node of json.nodes ?? []) {
    if (node.mesh === undefined) continue;
    let tris = 0;
    for (const p of json.meshes[node.mesh].primitives) {
      const a = p.attributes;
      if (a.COLOR_0 === undefined) problems.push(node.name + ': a primitive has no baked shade (COLOR_0)');
      if (a.TEXCOORD_0 !== undefined) problems.push(node.name + ': a primitive has UVs (none are used)');
      if (p.mode === 0) {
        if (!part[node.extras.part]) problems.push(node.name + ' lays ' + node.extras.part + ', which is not in the file');
        else drawn += part[node.extras.part] * json.accessors[a.POSITION].count;
      } else tris += (p.indices !== undefined ? json.accessors[p.indices].count : json.accessors[a.POSITION].count) / 3;
    }
    if (node.name.startsWith('part-')) part[node.name.slice(5)] = tris;
    else drawn += tris;
  }
  for (const m of json.materials ?? []) if (town ? !TOWN[m.name] : !PAINTED.test(m.name)) problems.push('material ' + JSON.stringify(m.name) + ' has no paint (paint.js)');
  return { drawn, problems, names: (json.nodes ?? []).map((n) => n.name), wire: packed(terse(new Uint8Array(buf).buffer) ?? buf).length };      // as vite.config.js sends it
}

// The ground of a shell that faces down: the site draws a face from its front alone, so a sheet of it turned over is a hole with the ground still in the file. Every face of
// the ground's meshes that looks down (a block's underside does) has to have one that looks up over its middle. What is laid piece by piece is not looked at.
async function faceDown(file) {
  const buf = readFileSync(file);
  const { scene } = await new GLTFLoader().parseAsync(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length), '');
  unstep(scene);
  scene.updateMatrixWorld(true);
  const [up, down] = [[], []];
  for (const top of scene.children) if (GROUND.test(top.name)) top.traverse((o) => {
    if (!o.isMesh) return;
    const { index, attributes: { position } } = o.geometry;
    for (let i = 0; i < index.count; i += 3) {
      const [a, b, c] = [0, 1, 2].map((k) => new THREE.Vector3().fromBufferAttribute(position, index.getX(i + k)).applyMatrix4(o.matrixWorld));
      const area = ((b.z - a.z) * (c.x - a.x) - (b.x - a.x) * (c.z - a.z)) / 2;
      if (Math.abs(area) > 1e-4) (area > 0 ? up : down).push({ a, b, c, area: Math.abs(area) });
    }
  });
  const over = (t, x, y, z) => {
    const side = (p, q) => (q.z - p.z) * (x - p.x) - (q.x - p.x) * (z - p.z);
    return Math.max(t.a.y, t.b.y, t.c.y) > y - 0.002 && side(t.a, t.b) >= -1e-6 && side(t.b, t.c) >= -1e-6 && side(t.c, t.a) >= -1e-6;
  };
  const bare = down.filter(({ a, b, c }) => !up.some((t) => over(t, (a.x + b.x + c.x) / 3, (a.y + b.y + c.y) / 3, (a.z + b.z + c.z) / 3)));
  return { looked: up.length + down.length, bare };
}

const args = process.argv.slice(2);
const wanted = args.filter((a) => !a.startsWith('--'));
for (const w of wanted) if (!FILES[w]) { console.log('FAILED: no file ' + w + ' (' + Object.keys(FILES).join(', ') + ')'); process.exit(1); }
const run = args.includes('--check') ? [] : wanted.length ? wanted : Object.keys(FILES);
const exe = blender();
let failed = 0;
mkdirSync(OUT, { recursive: true });
if (run.length) console.log('blender ' + exe + ' (' + os.platform() + ')');

await Promise.all(run.map((key) => new Promise((done) => {
  const started = Date.now();
  // Blender's Python ignores PYTHONDONTWRITEBYTECODE, so the switch is set in it before the script runs:
  // importing the kits would otherwise leave __pycache__ beside them.
  // Blender ends well however its Python ends, and what an earlier run wrote is still there: it is told to say so (--python-exit-code), and every file
  // the run was for has to have been written by it.
  const child = spawn(exe, ['--background', '--factory-startup', '--python-exit-code', '1', '--python-expr', 'import sys; sys.dont_write_bytecode = True', '--python', ...FILES[key][1]], { cwd: ROOT });
  let text = '';
  child.stdout.on('data', (d) => { text += d; });
  child.stderr.on('data', (d) => { text += d; });
  child.on('error', (e) => { text += '\n' + e.message; });
  child.on('close', (code) => {
    const lines = text.split('\n');
    const wrote = lines.filter((l) => l.startsWith('WROTE ')).join('\n');
    const missed = [FILES[key][0], ...(FILES[key][2] ?? [])].filter((name) => !lines.some((l) => l.startsWith('WROTE ') && l.includes(name + '.glb')));
    if (code !== 0 || missed.length) {
      failed += 1;
      console.log('FAILED: ' + key + ': Blender exited ' + code + (missed.length ? ' and did not write ' + missed.join(', ') : '') + '\n' + lines.filter(Boolean).slice(-12).map((l) => '  ' + l).join('\n'));
    } else console.log(wrote + ' (' + ((Date.now() - started) / 1000).toFixed(0) + ' s)');
    done();
  });
})));

// The lists of faces nobody can see: each is only of the files that hid them as they were.
const TOWN_NAMES = NAMES.filter((name) => name !== 'backdrop' && existsSync(path.join(OUT, name + '.glb')));
const prints = Object.fromEntries(TOWN_NAMES.map((name) => [name, print(readFileSync(path.join(OUT, name + '.glb')))]));
const drawnWhole = [];
for (const name of TOWN_NAMES) {
  const file = path.join(OUT, name + '.glb');
  const bytes = readFileSync(file);
  const other = changed(bytes, prints);
  if (other?.length && run.length) writeFileSync(file, withList(bytes));
  else if (other?.length) { failed += 1; console.log('FAILED: ' + name + ' leaves out faces that ' + other.join(', ') + ' hid as it was, and may have holes now: node scripts/bury-village-faces.mjs'); }
  if (!other || (other.length && run.length)) drawnWhole.push(name);
}
if (drawnWhole.length) console.log('drawn whole, with the faces nobody can see: ' + drawnWhole.join(', ') + ' (before a landing: node scripts/bury-village-faces.mjs)');

// Every built file, whether or not it was rebuilt now.
const got = {};
for (const name of NAMES) {
  const key = name.replace(/^town-/, '');
  const file = path.join(OUT, name + '.glb');
  if (!existsSync(file)) { failed += 1; console.log('FAILED: ' + name + '.glb is not built'); continue; }
  got[key] = inspect(file);
  const less = name === 'backdrop' ? 0 : goes(readFileSync(file));
  console.log(name + ': ' + got[key].drawn + ' triangles' + (less ? ', ' + less + ' of them where nobody can see them and not drawn, ' : ' drawn, ') + (statSync(file).size / 1024).toFixed(0) + ' kB, ' + (got[key].wire / 1024).toFixed(0) + ' kB gzipped');
  for (const p of got[key].problems) { failed += 1; console.log('FAILED: ' + name + ': ' + p); }
  if (/-shell$/.test(name)) {
    const { looked, bare } = await faceDown(file);
    const at = bare[0] && [bare[0].a.x, bare[0].a.z].map((v) => v.toFixed(1)).join(', ');
    console.log(name + ': its ground is ' + looked + ' faces, ' + bare.length + ' of them face down');
    if (bare.length || !looked) { failed += 1; console.log('FAILED: ' + name + (looked ? ': ' + bare.reduce((n, t) => n + t.area, 0).toFixed(0) + ' square metres of its ground face down and are not drawn, first at ' + at : ' has no ground')); }
  }
}
for (const { name: f } of readdirSync(OUT, { withFileTypes: true }).filter((e) => !e.isDirectory())) if (!NAMES.some((name) => name + '.glb' === f)) { failed += 1; console.log('FAILED: ' + f + ' is nobody\'s: a visitor would never fetch it, and a build would still ship it'); }
const maps = existsSync(MAPS) ? gzipSync(readFileSync(MAPS), { level: 9 }).length : Infinity;
console.log('detail maps: ' + (maps / 1024).toFixed(0) + ' kB gzipped of ' + (BUDGET.maps / 1024).toFixed(0));
if (maps > BUDGET.maps) { failed += 1; console.log('FAILED: the detail maps are missing or over their bytes'); }
if (Object.keys(got).length === NAMES.length) {
  for (const mode of ['day', 'night']) {
    for (const a of CAST) if (!got[mode].names.includes('fig-' + a[mode].figure)) { failed += 1; console.log('FAILED: town-' + mode + ' has no fig-' + a[mode].figure + ' for ' + a.id); }
    const drawn = got.shell.drawn + got[mode].drawn + got.backdrop.drawn;
    const wire = got.shell.wire + got[mode].wire + got.backdrop.wire + maps;
    console.log(mode + ', the first entry: ' + drawn + ' triangles of ' + BUDGET.drawn + ', a visitor fetches ' + (wire / 1024).toFixed(0) + ' kB of ' + (BUDGET.wire[mode] / 1024).toFixed(0));
    if (wire > BUDGET.wire[mode]) { failed += 1; console.log('FAILED: ' + mode + ' is over its bytes'); }
    if (drawn > BUDGET.drawn) { failed += 1; console.log('FAILED: ' + mode + ' is over its triangles'); }
    const whole = { drawn, wire };
    for (const { id, cast } of DISTRICTS) {
      const most = BUDGET.districts[id];
      for (const a of cast) if (!got[id + '-' + mode].names.includes('fig-' + a[mode].figure)) { failed += 1; console.log('FAILED: ' + id + '-' + mode + ' has no fig-' + a[mode].figure + ' for ' + a.id); }
      const own = { drawn: got[id + '-shell'].drawn + got[id + '-' + mode].drawn, wire: got[id + '-shell'].wire + got[id + '-' + mode].wire };
      console.log(mode + ', ' + id + ': ' + own.drawn + ' triangles of ' + (most?.drawn ?? 'no limit') + ', ' + (own.wire / 1024).toFixed(0) + ' kB of ' + (most ? (most.wire / 1024).toFixed(0) : 'no limit'));
      if (!most || own.wire > most.wire || own.drawn > most.drawn) { failed += 1; console.log('FAILED: ' + id + ' is over its limits ' + mode + (most ? '' : ', having none (BUDGET.districts)')); }
      whole.drawn += own.drawn;
      whole.wire += own.wire;
    }
    console.log(mode + ', the whole town: ' + whole.drawn + ' triangles, ' + (whole.wire / 1024).toFixed(0) + ' kB of ' + (BUDGET.town.wire / 1024).toFixed(0));
    if (whole.wire > BUDGET.town.wire) { failed += 1; console.log('FAILED: the whole town is over its bytes by ' + mode); }
  }
  const all = Object.values(got).reduce((n, g) => n + g.wire, maps);
  console.log('both registers: ' + (all / 1024).toFixed(0) + ' kB gzipped');
}
// Everybody put together as the page does it: one who throws leaves the visitor without a town, and nothing above sees that.
try { execFileSync(process.execPath, ['--test', '--test-reporter=tap', path.join(ROOT, 'tests', 'unit', 'village-people.test.mjs')], { encoding: 'utf8', stdio: 'pipe' }); console.log('everybody can be put together, coarse and whole, by both registers'); } catch (e) { failed += 1; console.log('FAILED: somebody cannot be put together, and the page would have no town\n' + (e.stdout ?? e.message).split('\n').filter((l) => /^ *not ok|^ *[+] +["']/.test(l)).join('\n')); }
if (failed) process.exit(1);
