// What on a walk through the town holds the page up the first time and never again: against a running dev server, in a headless browser whose shaders the
// system has never seen (as on a first visit), a visitor is taken along the town's ways twice over, and every frame is timed.
//
//   node scripts/measure-first-use.mjs [--url http://localhost:5261/] [--mode day|night] [--runs 1] [--ms 40] [--speed 5] [--way "x,z x,z ..."] [--pause "x,z:s x,z:s ..."]
//
// Prints, a run: each wait between two frames that is over --ms on the first round, where the visitor was, and what was new to the card in the half second before it: a program made (link) or first
// drawn with (draw), and how many kilobytes of pictures and shapes were sent; then how long the longest wait was at those places on the second round. What is as long again was no first use.
// --pause: points of the way at which the visitor stands still for so many seconds on the first round, and the longest waits in each: what is made ready while somebody stands is made ready there.
// Before that, the waits while the town was still coming in, from the press of the walk button on: what is made ready ahead is made ready there.
import { chromium } from '@playwright/test';
import { loadavg } from 'node:os';
import process from 'node:process';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const url = flag('url', 'http://localhost:5261/');
const OVER = Number(flag('ms', 40));
const SPEED = Number(flag('speed', 5));
const MODES = flag('mode') ? [flag('mode')] : ['day', 'night'];
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
// Down the porch and the piazza, by each side of the fountain, along the branches of the line in the ground (plan.js TRACE), down the street and back.
const WAY = flag('way') ? flag('way').split(' ').map((p) => p.split(',').map(Number)) : [[0, 20], [0, 48.4], [-22, 48.4], [-22, 60], [-7, 62.4], [22, 62.4], [22, 43.6], [7, 43.6], [7, 34.6], [36, 34.6], [36, 22.4], [36, 34.6], [-36, 34.6], [-36, 19], [-36, 34.6], [-8, 36], [-8, 75.6], [-16, 75.6], [0, 77], [0, 150], [0, 62]];

const PAUSE = (flag('pause') ?? '').split(' ').filter(Boolean).map((p) => { const [at, s] = p.split(':'); return [at.split(',').map(Number), Number(s)]; });

// Before the page is opened. Every shader is made one the system has never compiled (measure-walk.mjs salt()); and what is new to the card is written down with its time.
function watch(n) {
  const gl = WebGL2RenderingContext.prototype;
  const { shaderSource, createShader, linkProgram, useProgram, getExtension } = gl;
  const kinds = new WeakMap();
  const seen = (window.__first = { news: [], sent: [], frames: [] });
  gl.createShader = function (kind) { const s = createShader.call(this, kind); if (s) kinds.set(s, kind); return s; };
  gl.shaderSource = function (shader, text) {
    const frag = kinds.get(shader) === this.FRAGMENT_SHADER;
    const to = frag ? /out (?:highp |mediump )?vec4 (\w+)/.exec(text)?.[1] : 'gl_Position';
    if (to && text.includes('void main()')) text = text.replace('void main()', 'void salted()') + '\nvoid main() { salted(); ' + to + '.x += ' + (frag ? 'step(gl_FragCoord.x, -' + n + '.0)' : 'float(gl_VertexID == -' + n + ')') + '; }\n';
    return shaderSource.call(this, shader, text);
  };
  seen.busy = [];
  new PerformanceObserver((list) => { for (const e of list.getEntries()) seen.busy.push([e.startTime, e.duration]); }).observe({ entryTypes: ['longtask'] });      // the page's own work, as against the card's
  let before = performance.now();
  const tick = () => { const now = performance.now(); seen.frames.push([now, now - before]); before = now; requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
  let current = null;
  const drawn = new WeakSet();
  gl.linkProgram = function (p) { seen.news.push([performance.now(), 'link', p]); return linkProgram.call(this, p); };
  gl.useProgram = function (p) { current = p; return useProgram.call(this, p); };
  const draws = (on, names) => { for (const name of names) { const was = on[name]; if (was) on[name] = function (...a) { if (current && !drawn.has(current)) { drawn.add(current); seen.news.push([performance.now(), 'draw', current]); } return was.apply(this, a); }; } };
  draws(gl, ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']);
  const done = new WeakSet();
  gl.getExtension = function (name) { const e = getExtension.call(this, name); if (e && /multi_draw/i.test(name) && !done.has(e)) { done.add(e); draws(e, ['multiDrawElementsWEBGL', 'multiDrawArraysWEBGL', 'multiDrawElementsInstancedWEBGL']); } return e; };
  for (const name of ['texImage2D', 'texSubImage2D', 'compressedTexSubImage2D', 'texSubImage3D', 'bufferData', 'bufferSubData']) {
    const was = gl[name];
    gl[name] = function (...a) {
      const from = performance.now();
      was.apply(this, a);
      const what = a.find((v) => v && typeof v === 'object');
      const size = what ? what.byteLength ?? (what.width ?? 0) * (what.height ?? 0) * 4 : 0;
      if (size > 50000) seen.sent.push([from, name + (what.width ? ' ' + what.width + 'x' + what.height + ' ' + what.constructor.name : ''), Math.round(size / 1024), performance.now() - from]);
    };
  }
}

// Along the way at a steady pace; the frames, and what was new, as [s from the start, ...].
async function walk([way, speed, pauses = []]) {
  const seen = window.__first;
  const { renderer, scene } = window.__world.inspect();
  const named = new Map();
  const codeOf = (program) => {                                        // how long what it draws with is, and how that begins
    const gl = renderer.getContext();
    const text = (gl.getAttachedShaders(program) ?? []).map((s) => gl.getShaderSource(s) ?? '').sort((a, b) => b.length - a.length)[0] ?? '';
    return text.length + ' letters: ' + (text.split('#define saturate').at(-1).match(/(?:uniform|varying) [^;]*;/g) ?? []).filter((u) => !/isOrtho|viewMatrix|cameraPosition/.test(u)).slice(0, 4).join(' ');
  };
  const name = (program) => {
    if (named.has(program)) return named.get(program);
    const made = renderer.info.programs.find((p) => p.program === program);
    const by = new Set();
    if (made) scene.traverse((o) => { for (const m of [o.material].flat()) if (m && [...(renderer.properties.get(m).programs?.values() ?? [])].includes(made)) { let p = o; while (p && !p.name) p = p.parent; by.add((m.name || m.type) + ' of ' + (p?.name || '?') + (o.isBatchedMesh ? ' (batch)' : o.isInstancedMesh ? ' (many)' : '') + ' ' + JSON.stringify(m.defines ?? {}).slice(0, 160)); } });
    const text = made ? made.id + ' ' + made.name + ': ' + ([...by].slice(0, 3).join('; ') || 'nothing in the scene, ' + codeOf(program)) : 'not three\'s';
    named.set(program, text);
    return text;
  };
  const legs = way.slice(1).map((p, i) => ({ a: way[i], b: p, l: Math.hypot(p[0] - way[i][0], p[1] - way[i][1]) }));
  const whole = legs.reduce((s, l) => s + l.l, 0);
  const from = performance.now();
  const frames = [];
  let last = from;
  let stood = 0;                                                       // ms of it standing
  let until = 0;
  const left = way.map((p, i) => ({ at: way.slice(1, i + 1).reduce((s, q, k) => s + Math.hypot(q[0] - way[k][0], q[1] - way[k][1]), 0), s: pauses.find(([q]) => q[0] === p[0] && q[1] === p[1])?.[1] })).filter((p) => p.s);
  const stands = [];
  let heard = seen.news.length;
  const news = [];
  const put = (gone) => {
    let left = gone;
    const leg = legs.find((l) => (left <= l.l ? true : (left -= l.l, false))) ?? legs.at(-1);
    const k = Math.min(1, left / leg.l);
    const [dx, dz] = [leg.b[0] - leg.a[0], leg.b[1] - leg.a[1]];
    const at = [leg.a[0] + dx * k, leg.a[1] + dz * k];
    window.__walk.debug().run({ from: { x: at[0], z: at[1], level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
    return at;
  };
  let at = put(0);
  await new Promise((done) => {
    const step = () => {
      const now = performance.now();
      if (until) {
        stands.at(-1).push(now - last);
        stood += now - last;
        last = now;
        if (now >= until) until = 0;
        return requestAnimationFrame(step);
      }
      const gone = ((now - from - stood) / 1000) * speed;
      if (left.length && gone >= left[0].at) { until = now + left.shift().s * 1000; stands.push([]); }
      frames.push([now, now - last, Math.round(gone * 10) / 10, at.map((v) => Math.round(v * 10) / 10)]);
      last = now;
      for (; heard < seen.news.length; heard += 1) { const [when, what, p] = seen.news[heard]; news.push([when, what + ' ' + name(p)]); }
      if (gone > whole) return done();
      at = put(gone);
      return requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
  return { frames, news, busy: seen.busy.filter(([t]) => t >= from), stands: stands.map((s) => [s.length, ...s.sort((a, b) => b - a).slice(0, 8).map(Math.round)]), sent: seen.sent.filter(([when]) => when >= from) };
}

for (let run = 0; run < Number(flag('runs', 1)); run += 1) for (const mode of MODES) {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: GPU });
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
    page.on('pageerror', (e) => console.log('page error: ' + e.message));
    await page.addInitScript(watch, Math.floor(Math.random() * 1e9) + 1e6);
    await page.addInitScript((theme) => localStorage.setItem('display-mode', theme), mode === 'day' ? 'office-hours' : 'after-hours');
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('html[data-world="live"]', { timeout: 240000 });
    const pressed = await page.evaluate(() => performance.now());
    await page.locator('.walk-enter').click();
    await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 240000 });
    await page.evaluate(() => window.__village.settled());
    const coming = (await page.evaluate((from) => window.__first.frames.filter(([t]) => t > from).map((f) => f[1]), pressed)).sort((a, b) => b - a);
    console.log(mode + ', coming in: ' + coming.length + ' frames, ' + coming.filter((v) => v > OVER).length + ' over ' + OVER + ' ms, the longest ' + coming.slice(0, 5).map((v) => v.toFixed(0)).join(', '));
    const [one, two] = [await page.evaluate(walk, [WAY, SPEED, PAUSE]), await page.evaluate(walk, [WAY, SPEED])];
    const usual = one.frames.map((f) => f[1]).sort((a, b) => a - b)[one.frames.length >> 1];
    const long = one.frames.slice(1).filter(([, ms]) => ms > OVER);
    console.log(mode + ', run ' + (run + 1) + ', load ' + loadavg()[0].toFixed(1) + ': ' + one.frames.length + ' frames, usually ' + usual.toFixed(0) + ' ms; ' + long.length + ' over ' + OVER + ' ms, longest ' + Math.max(...one.frames.slice(1).map((f) => f[1])).toFixed(0) + '; second round ' + two.frames.slice(1).filter(([, ms]) => ms > OVER).length + ', longest ' + Math.max(...two.frames.slice(1).map((f) => f[1])).toFixed(0));
    one.stands.forEach(([n, ...most], i) => console.log('  standing ' + (i + 1) + ': ' + n + ' frames, the longest ' + most.join(', ')));
    for (const [when, ms, gone, at] of long) {
      const again = Math.max(0, ...two.frames.slice(1).filter((f) => Math.abs(f[2] - gone) < 2).map((f) => f[1]));
      const near = (list) => list.filter(([t]) => t > when - ms - 500 && t <= when);
      const sent = near(one.sent);
      console.log('  ' + ms.toFixed(0) + ' ms at ' + gone + ' m (' + at + '), again ' + again.toFixed(0) + (sent.length ? '; sent ' + sent.reduce((s, e) => s + e[2], 0) + ' kB in ' + sent.reduce((s, e) => s + e[3], 0).toFixed(0) + ' ms' : ''));
      const busy = one.busy.filter(([t, d]) => t < when && t + d > when - ms);
      if (busy.length) console.log('      the page itself at work: ' + busy.map(([t, d]) => d.toFixed(0) + ' ms, ' + (when - t).toFixed(0) + ' ms before').join('; '));
      const large = sent.filter((e) => e[2] > 1500);
      if (large.length) console.log('      large: ' + large.map((e) => (e[2] / 1024).toFixed(0) + ' MB ' + e[1] + ' ' + (when - e[0]).toFixed(0) + ' ms before').join(', '));
      for (const [t, what] of near(one.news)) console.log('      ' + (when - t).toFixed(0) + ' ms before: ' + what);
    }
    const quiet = one.news.filter(([t]) => !long.some(([when, ms]) => t > when - ms - 500 && t <= when));
    if (quiet.length) console.log('  new, and no long frame after it: ' + quiet.map(([, what]) => what).join(' | '));
  } finally { await browser.close(); }
}
