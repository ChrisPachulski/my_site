// What walk mode costs, on any url that serves the site (a dev server, a build's preview, the live page): how long the walk takes to
// start and what holds the page's thread meanwhile, and what it draws while nobody touches it and while a visitor walks.
//
//   node scripts/measure-walk.mjs [url] [--mode day|night] [--runs n] [--start] [--size 1440x900] [--scale 1] [--json file]
//                                 [--profile dir] [--shots dir] [--headed] [--sleep] [--without text] [--swap text=file] [--cold]
//
// --cold: as on a first visit, with no shader compiled before (salt(), below). A start measured without it is a second visit's.
//
// url: http://localhost:4173/ unless given. A second url (--other url) is measured in turn with the first, run by run, so a machine that slows
// down slows both. --start leaves out all but the start. --profile saves a CPU profile of each part, for the shares of what holds the thread
// (they hold on a loaded machine; its seconds do not), and prints the first of them: read it on a dev server, where functions keep their names.
//
// Each run is a browser of its own with an empty cache. It opens #walk and prints:
//   walking      seconds from the navigation to walk mode being on (the first frame after html[data-walk]), to the forecourt
//                standing outside its door, and to the last of the town's districts (the marks walk:town and walk:districts)
//   long tasks   on the page's thread after its first paint, until the walk's first ten seconds are over: how many over 200 ms, the longest, all
//   at each stand, over ten seconds with no key and the mouse still: frames drawn a second, the share of the time the page's thread
//                was busy, and the processor time of the page's process and the graphics process, as shares of one core
//                with --sleep, once more after more than a minute without a touch, and after the touch that ends it
//   walking      the same over a fixed path by keys on the piazza, with the time between frames: the middle one, the slowest in twenty, the worst
//   heap         after a collection, and what a second at rest allocates
// with the machine's load average beside it. The stands are reached as a visitor reaches them (the mouse dragged, W held), so a build, which
// has no hooks, is measured by the same path: 'room', before the card; 'door', turned round to the south door; 'piazza', out in front of
// the fountain; 'back', turned round there to the Workshop.
//
// A frame is a turn of requestAnimationFrame in which something was drawn. The browser is headless: sixty frames a second at most and one
// device pixel to the CSS pixel, unless --scale 2; a visitor's own screen may ask for twice the frames and four times the pixels. --headed opens a
// window on this machine's screen instead and takes its own size, ratio and refresh rate; leave the mouse alone while it runs.
import { chromium } from '@playwright/test';
import { mkdirSync, writeFileSync } from 'node:fs';
import { loadavg } from 'node:os';
import path from 'node:path';
import process from 'node:process';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const URLS = [args[0] && !args[0].startsWith('--') ? args[0] : 'http://localhost:4173/', flag('other')].filter(Boolean);
const MODES = flag('mode') ? [flag('mode')] : ['day', 'night'];
const RUNS = Number(flag('runs', 1));
const SCREEN = args.includes('--headed');                             // a window on this machine's own screen: its size, its pixel ratio and its refresh rate, not --size and --scale
let [WIDE, HIGH] = flag('size', '1440x900').split('x').map(Number);
const START = args.includes('--start');
const without = flag('without');                                     // --without text: what the page asks for with this in its name is not served, to see what it costs
const swap = flag('swap')?.split('=');                               // --swap text=file: it is served from this file instead, to see what a change to it would save
const profiles = flag('profile');
const REST = 10;                                                     // seconds at each stand
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const DRAG = 0.0022;                                                 // walk.js LOOK: radians a pixel
// The path: keys and how long each is held, ms. Turns, strides and steps aside that end about where they began.
const PATH = [[['KeyE'], 1300], [['KeyW'], 900], [['KeyS'], 900], [['KeyW', 'KeyE'], 1300], [['KeyD'], 800], [['KeyA'], 800], [['KeyQ'], 1300], [['KeyS'], 700], [['KeyW'], 700]];

// In the page, before anything of its own: what is drawn, and when.
function watch() {
  const m = (window.__cost = { frames: [], tasks: [], on: null, town: null, districts: null, paint: null });
  let at = -1;
  const drew = () => {
    const t = document.timeline.currentTime;
    if (t === at) return;
    at = t;
    m.frames.push(performance.now());
  };
  const wrap = (of, name) => {
    const was = of?.[name];
    if (was) of[name] = function (...a) { drew(); return was.apply(this, a); };
  };
  const gl = window.WebGL2RenderingContext?.prototype;
  for (const name of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) wrap(gl, name);
  new PerformanceObserver((list) => { for (const e of list.getEntries()) m.tasks.push([e.startTime, e.duration]); }).observe({ type: 'longtask', buffered: true });
  new PerformanceObserver((list) => { for (const e of list.getEntries()) if (e.name === 'first-contentful-paint') m.paint = e.startTime; }).observe({ type: 'paint', buffered: true });
  new PerformanceObserver((list) => { for (const e of list.getEntries()) if (e.name.startsWith('walk:')) m[e.name.slice(5)] ??= e.startTime; }).observe({ type: 'mark', buffered: true });
  new MutationObserver(() => { if (document.documentElement.getAttribute('data-walk') === 'on') m.on ??= performance.now(); }).observe(document, { attributes: true, subtree: true, attributeFilter: ['data-walk'] });
}

// Every shader made one the system has never seen: macOS keeps what it compiled of each for the next run of the same browser, an empty profile
// or not, so without this the second run of this script is of a visitor who has been here before. What is added draws nothing.
function salt(n) {
  const { shaderSource: was, createShader: make } = WebGL2RenderingContext.prototype;
  const kinds = new WeakMap();
  WebGL2RenderingContext.prototype.createShader = function (kind) {
    const shader = make.call(this, kind);
    if (shader) kinds.set(shader, kind);
    return shader;
  };
  WebGL2RenderingContext.prototype.shaderSource = function (shader, text) {
    const frag = kinds.get(shader) === this.FRAGMENT_SHADER;
    const to = frag ? /out (?:highp |mediump )?vec4 (\w+)/.exec(text)?.[1] : 'gl_Position';
    if (to && text.includes('void main()')) text = text.replace('void main()', 'void salted()') + '\nvoid main() { salted(); ' + to + '.x += ' + (frag ? 'step(gl_FragCoord.x, -' + n + '.0)' : 'float(gl_VertexID == -' + n + ')') + '; }\n';
    return was.call(this, shader, text);
  };
}

// What holds the thread in a profile: each function's own time as a share of the time it was not idle.
function shares(profile, n = 14) {
  const own = new Map();
  const by = new Map(profile.nodes.map((x) => [x.id, x]));
  let busy = 0;
  profile.samples.forEach((id, i) => {
    const { functionName: name, url, lineNumber } = by.get(id).callFrame;
    if (name === '(idle)') return;
    const ms = Math.max(0, profile.timeDeltas[i]) / 1000;
    busy += ms;
    const key = (name || '(unnamed)') + (url ? ' ' + path.basename(url.split('?')[0]) + ':' + (lineNumber + 1) : '');
    own.set(key, (own.get(key) ?? 0) + ms);
  });
  return { busy, rows: [...own].sort((a, b) => b[1] - a[1]).slice(0, n).map(([key, ms]) => ((100 * ms) / busy).toFixed(1).padStart(6) + ' %  ' + key) };
}

const f1 = (v) => (v === null || v === undefined ? '-' : v.toFixed(1));
const pc = (v) => Math.round(v * 100) + ' %';
const mid = (list, k = 0.5) => (list.length ? [...list].sort((a, b) => a - b)[Math.min(list.length - 1, Math.floor(list.length * k))] : 0);

async function run(url, mode, name) {
  const browser = await chromium.launch({ headless: !SCREEN, args: SCREEN ? [...GPU, '--start-maximized'] : GPU, executablePath: process.env.CHROMIUM_PATH || undefined });
  const row = { url, mode, load: loadavg()[0], stands: {} };
  try {
    const page = await browser.newPage(SCREEN ? { viewport: null } : { viewport: { width: WIDE, height: HIGH }, deviceScaleFactor: Number(flag('scale', 1)) });
    page.setDefaultTimeout(240000);                                  // a busy machine is slow, not broken
    const errors = [];
    page.on('pageerror', (e) => errors.push(e.message));
    page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text()); });
    if (args.includes('--cold')) await page.addInitScript(salt, Math.floor(Math.random() * 1e9) + 1e6);
    if (without) await page.route((u) => u.href.includes(without), (r) => r.abort());
    if (swap) await page.route((u) => u.href.includes(swap[0]), (r) => r.fulfill({ path: swap[1] }));
    await page.addInitScript(watch);
    await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
    const cdp = await page.context().newCDPSession(page);
    const all = await browser.newBrowserCDPSession();
    await cdp.send('Performance.enable');
    if (profiles) {
      await cdp.send('Profiler.enable');
      await cdp.send('Profiler.setSamplingInterval', { interval: 500 });
    }
    const begin = async () => { if (profiles) await cdp.send('Profiler.start'); };
    const end = async (part) => {
      if (!profiles) return;
      const { profile } = await cdp.send('Profiler.stop');
      mkdirSync(profiles, { recursive: true });
      writeFileSync(path.join(profiles, [name, mode, part].join('-') + '.cpuprofile'), JSON.stringify(profile));
      const { busy, rows } = shares(profile);
      console.log('  held by, ' + part + ' (' + Math.round(busy) + ' ms of its own)\n' + rows.join('\n'));
    };
    const reading = async () => {
      const got = Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map((m) => [m.name, m.value]));
      const { processInfo } = await all.send('SystemInfo.getProcessInfo');
      const cpu = (type) => processInfo.filter((p) => p.type === type).reduce((n, p) => n + p.cpuTime, 0);
      return { t: got.Timestamp, busy: got.TaskDuration, script: got.ScriptDuration, page: cpu('renderer'), gpu: cpu('GPU'), frames: await page.evaluate(() => window.__cost.frames.length) };
    };
    const between = async (part, work) => {
      await begin();
      const a = await reading();
      await work();
      const b = await reading();
      const s = b.t - a.t;
      const at = await page.evaluate((n) => window.__cost.frames.slice(n), a.frames);
      await end(part);
      const gaps = at.slice(1).map((v, i) => v - at[i]);
      return { fps: (b.frames - a.frames) / s, busy: (b.busy - a.busy) / s, page: (b.page - a.page) / s, gpu: (b.gpu - a.gpu) / s, gap: mid(gaps), slow: mid(gaps, 0.95), worst: Math.max(0, ...gaps), frames: b.frames - a.frames };
    };

    await begin();
    await page.goto(new URL('#walk', url).href, { waitUntil: 'commit' });
    await page.waitForFunction(() => window.__cost.town !== null);
    await page.waitForTimeout(10000);
    const { on, town, tasks, paint, frames } = await page.evaluate(() => window.__cost);
    const walk = frames.find((t) => t > on);
    row.screen = await page.evaluate(async () => {
      const at = [];
      for (let i = 0; i < 60; i += 1) at.push(await new Promise((go) => requestAnimationFrame(go)));
      return { wide: innerWidth, high: innerHeight, ratio: devicePixelRatio, turn: at.slice(1).map((t, i) => t - at[i]).sort((a, b) => a - b)[20] };
    });
    if (SCREEN) [WIDE, HIGH] = [row.screen.wide, row.screen.high];
    await end('start');
    const late = tasks.filter(([t, ms]) => t + ms > paint).map(([, ms]) => ms);
    Object.assign(row, { walk: walk / 1000, town: town / 1000, paint: paint / 1000, over: late.filter((ms) => ms > 200).length, longest: Math.max(0, ...late), held: late.reduce((n, ms) => n + ms, 0) / 1000 });

    if (!START) {
      // Half a turn: a mouse nobody has captured turns the view by its travel over the room. It is lifted between strokes.
      const lift = () => page.evaluate(() => document.querySelector('.world-stage canvas').dispatchEvent(new PointerEvent('pointerleave')));
      const turn = async () => {
        const px = Math.PI / DRAG / 3;
        for (let i = 0; i < 3; i += 1) {
          await lift();
          await page.mouse.move(WIDE / 2 - px / 2, HIGH * 0.55);
          await page.mouse.move(WIDE / 2 + px / 2, HIGH * 0.55, { steps: 6 });
          await page.waitForTimeout(100);
        }
        await lift();
      };
      const keys = async (codes, ms) => {
        for (const c of codes) await page.keyboard.down(c);
        await page.waitForTimeout(ms);
        for (const c of codes) await page.keyboard.up(c);
      };
      const rest = async (at) => {
        await page.waitForTimeout(3000);                              // the companion has caught up, the card has turned
        if (flag('shots')) await page.screenshot({ path: path.join(flag('shots'), [name, mode, at].join('-') + '.png') });
        row.stands[at] = await between(at, () => page.waitForTimeout(REST * 1000));
      };
      await page.waitForFunction(() => window.__cost.districts !== null);
      row.districts = (await page.evaluate(() => window.__cost.districts)) / 1000;
      await page.waitForTimeout(5000);
      await rest('room');
      await turn();
      await rest('door');
      await keys(['KeyW'], 2300);
      await rest('piazza');
      await turn();
      await rest('back');
      if (args.includes('--sleep')) {                                  // nobody there for more than a minute (engine.js SLEEP_S), then a hand on the mouse
        await page.waitForTimeout(65000);
        row.stands.asleep = await between('asleep', () => page.waitForTimeout(REST * 1000));
        await page.mouse.move(WIDE / 2 + 3, HIGH / 2);
        row.stands.woken = await between('woken', () => page.waitForTimeout(REST * 1000));
      }
      row.walked = await between('walked', async () => { for (const [codes, ms] of PATH) await keys(codes, ms); });
      row.at = await page.evaluate(() => { const s = window.__walk?.state(); return s ? [s.x, s.z].map((v) => Math.round(v * 10) / 10) : null; });
      await cdp.send('HeapProfiler.enable');
      await cdp.send('HeapProfiler.collectGarbage');
      const heap = async () => (await cdp.send('Runtime.getHeapUsage')).usedSize / 1e6;
      row.heap = await heap();
      const sums = [];
      let was = row.heap;
      for (let i = 0; i < 20; i += 1) {                                // what is allocated between two collections: the rises alone
        await page.waitForTimeout(250);
        const now = await heap();
        if (now > was) sums.push(now - was);
        was = now;
      }
      row.fresh = sums.reduce((n, v) => n + v, 0) / 5;
    }
    row.errors = errors;
  } finally {
    await browser.close();
  }
  console.log(name + ', ' + mode + ' (load ' + f1(row.load) + '): walking after ' + f1(row.walk) + ' s, the forecourt after ' + f1(row.town) + ' s' + (row.districts ? ', the districts after ' + f1(row.districts) + ' s' : '') + '; first paint ' + f1(row.paint) + ' s, then ' + row.over + ' tasks over 200 ms, the longest ' + Math.round(row.longest) + ' ms, ' + f1(row.held) + ' s in long tasks; ' + row.screen.wide + ' x ' + row.screen.high + ' at ' + row.screen.ratio + ' pixels, a turn of the screen ' + f1(row.screen.turn) + ' ms');
  for (const [at, s] of Object.entries(row.stands)) console.log('  at rest, ' + at.padEnd(7) + f1(s.fps).padStart(5) + ' frames/s, thread ' + pc(s.busy).padStart(5) + ', page process ' + pc(s.page).padStart(5) + ', graphics process ' + pc(s.gpu).padStart(5));
  if (row.walked) console.log('  walked         ' + f1(row.walked.fps).padStart(5) + ' frames/s, thread ' + pc(row.walked.busy).padStart(5) + ', page process ' + pc(row.walked.page).padStart(5) + ', graphics process ' + pc(row.walked.gpu).padStart(5) + '; between frames ' + f1(row.walked.gap) + ' ms, one in twenty over ' + f1(row.walked.slow) + ', the worst ' + Math.round(row.walked.worst) + (row.at ? '; ended at ' + row.at.join(', ') : '') + '\n  heap ' + f1(row.heap) + ' MB, ' + f1(row.fresh) + ' MB a second at rest');
  if (row.errors.length) console.log('  console: ' + row.errors.slice(0, 4).join(' | ').slice(0, 600));
  return row;
}

const rows = [];
for (let i = 0; i < RUNS; i += 1) for (const mode of MODES) for (const [k, url] of URLS.entries()) rows.push(await run(url, mode, URLS.length > 1 ? (k ? 'other' : 'first') + ' ' + (i + 1) : 'run ' + (i + 1)));
if (flag('json')) writeFileSync(flag('json'), JSON.stringify(rows, null, 1));
