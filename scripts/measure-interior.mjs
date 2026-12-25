// What the walk in through the door of an inside (src/world/village/interiors/) holds up: against a running dev server, in a headless browser whose
// shaders the system has never seen (as on a first visit), a visitor comes from beyond the inside's near by keys, and every frame until two
// seconds after they are in is timed.
//
//   node scripts/measure-interior.mjs [--url http://localhost:5261/] [--id smithy] [--mode day|night] [--runs 1] [--warm]
//
// Prints, a run: how long after the first request its door begins to open, the longest wait between two frames from the first request for the inside on, how many were over 50 ms and over 100 ms and what they
// come to, and the page's longest task. A frame's wait on a loaded machine is longer: the load average is beside it. --warm: shaders as they are kept.
import { chromium } from '@playwright/test';
import { loadavg } from 'node:os';
import process from 'node:process';
import { INTERIORS } from '../src/world/village/interiors/plan.js';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const url = flag('url', 'http://localhost:5261/');
const plan = INTERIORS.find((r) => r.id === flag('id', 'smithy'));
const MODES = flag('mode') ? [flag('mode')] : ['day', 'night'];
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];

// measure-walk.mjs salt(): every shader made one the system has never compiled.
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
const put = ({ at, look }) => {
  const [dx, dz] = [look[0] - at[0], look[1] - at[1]];
  window.__walk.debug().run({ from: { x: at[0], z: at[1], level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
};

const { door } = plan;
const side = door.out[0] ? 0 : 1;
const spot = (out) => { const p = [0, 0]; p[side] = door.front + door.out[side] * out; p[1 - side] = door.mid; return p; };
const way = [...(plan.way ?? [spot(plan.near + 3)]), spot(-2.2)];
for (let run = 0; run < Number(flag('runs', 1)); run += 1) for (const mode of MODES) {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: GPU });
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
    if (!args.includes('--warm')) await page.addInitScript(salt, Math.floor(Math.random() * 1e9) + 1e6);
    await page.addInitScript(([theme, id]) => {
      localStorage.setItem('display-mode', theme);
      const m = (window.__in = { frames: [], tasks: [] });
      const next = (t) => { m.frames.push(t); if (!m.open && window.__village?.probe().interiors?.[id]?.open > 0) m.open = t; requestAnimationFrame(next); };
      requestAnimationFrame(next);
      new PerformanceObserver((list) => { for (const e of list.getEntries()) m.tasks.push([e.startTime, e.duration]); }).observe({ entryTypes: ['longtask'] });
    }, [mode === 'day' ? 'office-hours' : 'after-hours', plan.id]);
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('html[data-world="live"]', { timeout: 240000 });
    await page.locator('.walk-enter').click();
    await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 240000 });
    await page.evaluate(() => window.__village.settled());
    await page.evaluate(put, { at: way[0], look: way[1] });
    await page.waitForTimeout(4000);
    let began = null;
    page.on('request', (r) => { if (/inside\.js|\/inside-|\.room/.test(r.url())) began ??= page.evaluate(() => performance.now()); });
    const from = await page.evaluate(() => performance.now());
    for (let i = 1; i < way.length; i += 1) {
      const [x, z] = way[i];
      await page.evaluate(([a, b]) => { const s = window.__walk.state(); const at = [s.x ?? s.at?.x ?? s.pos?.x, s.z ?? s.at?.z ?? s.pos?.z]; const [dx, dz] = [a - at[0], b - at[1]]; window.__walk.debug().run({ from: { x: at[0], z: at[1], level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 }); }, [x, z]);
      await page.keyboard.down('KeyW');
      await page.waitForFunction(([a, b]) => { const s = window.__walk.state(); const p = [s.x ?? s.at?.x ?? s.pos?.x, s.z ?? s.at?.z ?? s.pos?.z]; const d = Math.hypot(p[0] - a, p[1] - b); const was = window.__last ?? Infinity; window.__last = d; return d < 0.9 || (d < 2 && d > was); }, [x, z], { timeout: 60000 }).catch(() => {});
      await page.keyboard.up('KeyW');
      await page.evaluate(() => { window.__last = undefined; });
    }
    await page.waitForFunction((id) => window.__village.probe().interiors[id].open === 1, plan.id, { timeout: 60000 }).catch(() => {});
    await page.waitForTimeout(2000);
    const since = (await began) ?? from;
    const got = await page.evaluate((s) => ({ frames: window.__in.frames.filter((t) => t >= s), tasks: window.__in.tasks.filter(([t]) => t >= s - 50).map(([, d]) => d), state: window.__village.probe().interiors, open: window.__in.open }), since);
    const gaps = got.frames.slice(1).map((t, i) => t - got.frames[i]);
    const over = (n) => gaps.filter((g) => g > n);
    console.log([mode + ' ' + plan.id, got.state[plan.id].state, 'its door opens after ' + ((got.open - since) / 1000).toFixed(1) + ' s', 'longest wait ' + Math.max(...gaps).toFixed(0) + ' ms', over(50).length + ' over 50 ms', over(100).length + ' over 100 ms, ' + over(100).reduce((a, b) => a + b, 0).toFixed(0) + ' ms of them', 'longest task ' + Math.max(0, ...got.tasks).toFixed(0) + ' ms', 'load ' + loadavg()[0].toFixed(0)].join('; '));
  } finally {
    await browser.close();
  }
}
