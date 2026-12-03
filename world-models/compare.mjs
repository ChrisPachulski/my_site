// Side-by-side proof for a modelled prop: a station's cameras rendered in the real engine, night and
// day, with its stand-ins (code-built) on the left and its models on the right.
//
//   node world-models/compare.mjs <station> [cam ...] [--out DIR]
//
// Cameras default to walk and close; DIR defaults to world-models/evidence. Each pair is written as
// <station>-<cam>-<mode>.png, and the draw calls and triangles of both halves are printed. The
// code-built half is the same room with every request for a model refused, so it shows exactly what a
// visitor sees when the models do not load. It starts the site's dev server and headless Chromium
// as scripts/render-world-stills.mjs does; Playwright comes from the project, else PLAYWRIGHT_DIR,
// else the global npm root. Nothing in src/ is changed: the station camera is handed to the engine
// as an extra named pose by the dev server, in memory.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createServer } from 'vite';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const outAt = args.indexOf('--out');
const OUT = outAt >= 0 ? path.resolve(args[outAt + 1]) : path.join(ROOT, 'world-models', 'evidence');
const [station, ...given] = args.filter((a, i) => !a.startsWith('--') && !(outAt >= 0 && i === outAt + 1));
const CAMS = given.length ? given : ['walk', 'close'];
const MODES = ['night', 'day'];
const FONT_SHEETS = [
  'https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600&family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600&display=swap',
  'https://fonts.googleapis.com/css2?family=Orbitron:wght@600&display=swap',
];
if (!station) {
  console.log('usage: node world-models/compare.mjs <station> [cam ...] [--out DIR]');
  process.exit(1);
}

// The dev server's in-memory changes: the pose named 'compare' (set by the page before the engine
// loads) joins the engine's POSES, and until rig.js has loadModel of its own, a plain GLTFLoader one
// stands in for it with the same contract (cached, null when the file does not load).
const RIG_HAS_LOADER = /export (async )?function loadModel/.test(readFileSync(path.join(ROOT, 'src/world/rig.js'), 'utf8'));
const inject = {
  name: 'world-models-compare',
  enforce: 'post',
  transform(code, id) {
    if (id.endsWith('/src/world/engine.js')) {
      if (!code.includes('const POSES = {')) throw new Error('FAILED: engine.js has no "const POSES = {" to add the station pose to');
      return code.replace('const POSES = {', 'const POSES = { ...(globalThis.__comparePose ?? {}),');
    }
    if (id.endsWith('/src/world/rig.js') && !RIG_HAS_LOADER) {
      return code + `
import { GLTFLoader as CompareGLTF } from 'three/addons/loaders/GLTFLoader.js';
const compareModels = {};
export function loadModel(name) {
  compareModels[name] ??= new CompareGLTF().loadAsync(import.meta.env.BASE_URL + 'world/models/' + name + '.glb').then((g) => g.scene, () => null);
  return compareModels[name].then((s) => (s ? s.clone(true) : null));
}
`;
    }
    return null;
  },
};

async function playwright() {
  try {
    return await import('playwright');
  } catch {
    const dir = process.env.PLAYWRIGHT_DIR || path.join(execFileSync('npm', ['root', '-g'], { encoding: 'utf8' }).trim(), 'playwright');
    const entry = path.join(dir, 'index.mjs');
    if (!existsSync(entry)) throw new Error('FAILED: no playwright package in ' + dir + '; set PLAYWRIGHT_DIR');
    return import(pathToFileURL(entry).href);
  }
}

async function launch(chromium) {
  const flags = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
  try {
    return await chromium.launch({ headless: true, args: flags });
  } catch {
    return chromium.launch({ headless: true, channel: 'chromium', args: flags });
  }
}

// One frame of the room at a station camera, as a PNG data URL, with the renderer's counts.
async function shot(browser, origin, mode, cam, models) {
  const page = await browser.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('console', (m) => {
    const refused = !models && m.text().startsWith('Failed to load resource');  // the models this half refuses
    if (m.type() === 'error' && !refused) errors.push(m.text());
  });
  page.on('pageerror', (e) => errors.push(e.message));
  if (!models) await page.route('**/world/models/*.glb', (route) => route.fulfill({ status: 404, body: '' }));
  await page.goto(origin + '/robots.txt');
  const result = await page.evaluate(async ({ station, cam, mode, sheets }) => {
    for (const href of sheets) {
      const link = document.createElement('link');
      link.rel = 'stylesheet';
      link.href = href;
      document.head.appendChild(link);
      await new Promise((done) => { link.onload = done; link.onerror = done; });
    }
    document.body.innerHTML = '';
    document.body.style.margin = '0';
    const host = document.createElement('div');
    host.style.cssText = 'position:fixed;inset:0;';
    document.body.appendChild(host);
    const { THREE } = await import('/src/world/rig.js');
    const { anchors, frame } = await import('/src/world/shell.js');
    const { STATIONS } = await import('/src/world/stations/index.js');
    const c = STATIONS[station]?.cams?.[cam];
    if (!c) return { error: 'no camera ' + station + '.' + cam };
    const m = frame(anchors('rotunda')[station]);
    const world = (p) => new THREE.Vector3(...p).applyMatrix4(m).toArray();
    globalThis.__comparePose = { compare: { pos: world(c.pos), look: world(c.look), fov: c.fov } };
    const { createEngine } = await import('/src/world/engine.js');
    const engine = await createEngine(host, { mode: c.mode ?? mode });
    engine.inspect().renderer.shadowMap.needsUpdate = true;
    engine.setPose('compare');
    await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
    engine.render();
    const stats = engine.stats();
    const url = engine.canvas.toDataURL('image/png');
    engine.dispose();
    return { url, calls: stats.calls, triangles: stats.triangles };
  }, { station, cam, mode, sheets: FONT_SHEETS });
  await page.close();
  return { ...result, errors };
}

// The pair as one PNG, labelled, at the size of one frame.
async function pair(browser, left, right, title) {
  const page = await browser.newPage({ viewport: { width: 400, height: 300 } });
  const url = await page.evaluate(async ({ left, right, title }) => {
    const load = (src) => new Promise((done) => { const img = new Image(); img.onload = () => done(img); img.src = src; });
    const [a, b] = await Promise.all([load(left), load(right)]);
    const canvas = document.createElement('canvas');
    canvas.width = a.width;
    canvas.height = a.height / 2 + 40;
    const c = canvas.getContext('2d');
    c.fillStyle = '#000';
    c.fillRect(0, 0, canvas.width, canvas.height);
    c.drawImage(a, 0, 40, a.width / 2, a.height / 2);
    c.drawImage(b, a.width / 2, 40, a.width / 2, a.height / 2);
    c.fillStyle = '#ccc';
    c.font = '18px monospace';
    c.fillText(title + '   code-built', 12, 26);
    c.fillText('modelled', a.width / 2 + 12, 26);
    return canvas.toDataURL('image/png');
  }, { left, right, title });
  await page.close();
  return url;
}

const server = await createServer({
  root: ROOT,
  logLevel: 'error',
  plugins: [inject],
  optimizeDeps: { include: ['three', 'three/addons/loaders/GLTFLoader.js'] },
  server: { port: 0, strictPort: false },
});
await server.listen();
const origin = server.resolvedUrls.local[0].replace(/\/$/, '');
const { chromium } = await playwright();
const browser = await launch(chromium);
mkdirSync(OUT, { recursive: true });
let failed = 0;
try {
  if (!RIG_HAS_LOADER) console.log('WARNING: rig.js has no loadModel yet; a GLTFLoader stand-in is used for this run');
  for (const cam of CAMS) {
    for (const mode of MODES) {
      const [code, model] = [await shot(browser, origin, mode, cam, false), await shot(browser, origin, mode, cam, true)];
      const bad = code.error || model.error;
      if (bad) {
        console.log('FAILED: ' + bad);
        failed += 1;
        continue;
      }
      const name = station + '-' + cam + '-' + mode;
      const url = await pair(browser, code.url, model.url, name);
      writeFileSync(path.join(OUT, name + '.png'), Buffer.from(url.split(',')[1], 'base64'));
      console.log(name + ': code-built ' + code.calls + ' calls ' + code.triangles + ' tris; modelled ' + model.calls + ' calls ' + model.triangles + ' tris');
      for (const e of [...code.errors, ...model.errors]) {
        console.log('FAILED: ' + name + ': ' + e);
        failed += 1;
      }
    }
  }
} finally {
  await browser.close();
  await server.close();
}
console.log('wrote ' + path.relative(ROOT, OUT));
process.exit(failed ? 1 : 0);
