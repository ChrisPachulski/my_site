// The forecourt's frames (SPEC.md, "Gates", G4), from where a visitor stands: walks into the live page in
// a headless browser against a running dev server, stands at each place below, and saves what the
// screen shows, in both registers and at both sizes. Prints each frame's draw calls and triangles
// (the scene pass) and what the village cost in textures and geometries. The frames are for a
// person to judge; nothing here passes or fails them.
//
//   node scripts/shoot-village.mjs <outdir> [--url http://127.0.0.1:5191/] [--only name,name] [--mode day|night]
//                                  [--size 2576x1079] [--hud] [--cast]
//
// --cast shoots the figures instead, each from 2 m and from 6 m, or --far 1.2,3 (1500x1000 unless --size says otherwise),
// --turn 40 stands that many degrees further round each (its other side, its back).
//
// CHROMIUM_PATH names the browser; without it Playwright's own is used.
import { chromium } from '@playwright/test';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { BOUNDS, CAST } from '../src/world/village/plan.js';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const out = path.resolve(args[0] && !args[0].startsWith('--') ? args[0] : 'village-frames');
const url = flag('url', 'http://127.0.0.1:5191/');
const only = flag('only')?.split(',') ?? null;
const EXE = process.env.CHROMIUM_PATH || undefined;            // undefined: the browser Playwright installed
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const people = args.includes('--cast');
const SIZES = (flag('size') ? [flag('size')] : people ? ['1500x1000'] : ['2576x1079', '1440x900']).map((s) => s.split('x').map(Number));
const MODES = flag('mode') ? [flag('mode')] : ['day', 'night'];

// A stand and what it looks at: [x, z] each, the look's height over the ground there.
const from = (at, look, y = 1.6) => ({ at, look, y });
const keeper = (project, at) => {
  const a = CAST.find((c) => c.keeper === project);
  return from(at, a.at, a.pose === 'sit' ? 0.75 : 1.15);
};
const pet = CAST.find((c) => c.id === 'companion');
// One of the cast, d metres off, a few degrees round from the way it faces: what it works at is then not before it.
const ROUND = { companion: 25, 'player-a': 38, 'player-b': -38, watcher: 60, smith: -35, apprentice: 40, banker: 30, client: -50 };
const LOOK = { sit: 0.78, wait: 0.24 };
const FAR = flag('far', '2,6').split(',').map(Number);
function portrait(a, d) {
  const round = a.id === 'companion' && d > 4 ? 150 : ROUND[a.id];     // six metres before it a column stands
  const turn = Math.atan2(a.faces[0] - a.at[0], a.faces[1] - a.at[1]) + ((round + Number(flag('turn', 0))) * Math.PI) / 180;
  const x = Math.min(BOUNDS.x[1], Math.max(BOUNDS.x[0], a.at[0] + Math.sin(turn) * d));
  return from([x, a.at[1] + Math.cos(turn) * d], a.at, LOOK[a.pose] ?? (d < 4 ? 1.0 : 0.9));
}
const SHOTS = people ? Object.fromEntries(CAST.filter((a) => a.friend === undefined).flatMap((a) => FAR.map((d) => [a.id + '-' + d + 'm', portrait(a, d)]))) : {
  'from-card': { ...from([0, 3.4], [0, 20], 1.6), level: 'floor' },
  threshold: from([0, 29.4], [0, 60], 2.6),
  steps: from([0, 31.3], [0, 60], 1.8),
  piazza: from([0, 40], [0, 80], 3),
  'look-back': from([-5.6, 63.6], [-0.6, 26], 9.4),                     // the storyboard's board 04
  dome: from([-20.6, 41.2], [-2.5, 13], 13.6),
  'west-row': from([-18.6, 68.2], [-27.5, 55], 2.4),
  'east-row': from([15.5, 49.5], [27, 45.5], 2.2),
  companion: from([-2.6, 37.2], pet.at, 0.45),
  'keeper-grandline': keeper('grandline', [-20.3, 45.2]),
  'keeper-recask': keeper('recask', [20.4, 46.4]),
  'keeper-mortgage-ops': keeper('mortgage-ops', [21.6, 60.6]),
};

mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ headless: true, executablePath: EXE, args: GPU });
let bad = 0;
try {
  for (const mode of MODES) {
    for (const [width, height] of SIZES) {
      const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
      const errors = [];
      page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text()); });
      page.on('pageerror', (e) => errors.push(e.message));
      await page.addInitScript((theme) => localStorage.setItem('display-mode', theme), mode === 'day' ? 'office-hours' : 'after-hours');
      await page.goto(url, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('html[data-world="live"]', { timeout: 180000 });
      const was = await page.evaluate(() => { const { renderer, mode: m } = window.__world.inspect(); return { mode: m, ...renderer.info.memory }; });
      if (was.mode !== mode) throw new Error('the room came up as ' + was.mode + ', not ' + mode);
      await page.locator('.walk-enter').click();
      await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
      await page.waitForTimeout(1500);
      if (!args.includes('--hud')) await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
      for (const [name, s] of Object.entries(SHOTS)) {
        if (only && !only.includes(name)) continue;
        await page.evaluate(({ at, look, y, level }) => {
          const ground = level === 'floor' ? 0 : window.__village.ground.height(at[1]);
          const target = (level === 'floor' ? 0 : window.__village.ground.height(look[1])) + y;
          const dx = look[0] - at[0];
          const dz = look[1] - at[1];
          window.__walk.debug().run({ from: { x: at[0], z: at[1], level: level ?? 'town', stair: false, pitch: Math.atan2(target - ground - 1.6, Math.hypot(dx, dz)) }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
        }, s);
        await page.waitForTimeout(1400);
        const seen = await page.evaluate(() => window.__world.stats());
        const file = name + '-' + mode + '-' + width + '.png';
        await page.screenshot({ path: path.join(out, file) });
        console.log(file.padEnd(40) + String(seen.calls).padStart(5) + ' draw calls ' + String(seen.triangles).padStart(8) + ' triangles');
      }
      const end = await page.evaluate(() => { const { renderer } = window.__world.inspect(); const p = window.__village.probe(); return { ...renderer.info.memory, programs: renderer.info.programs.length, missing: p.missing, still: p.still, lights: p.lights.length, figures: p.figures.reduce((n, f) => n + f.tris, 0) }; });
      console.log(mode + ' ' + width + ': textures ' + was.textures + ' -> ' + end.textures + ', geometries ' + was.geometries + ' -> ' + end.geometries + ', programs ' + end.programs + '; still ' + end.still.triangles + ' triangles in ' + end.still.meshes + ' meshes, figures ' + end.figures + ' triangles, ' + end.lights + ' lights; stand-ins: ' + (end.missing.join(' ') || 'none'));
      if (errors.length) {
        bad += 1;
        console.log('console: ' + errors.slice(0, 6).join(' | ').slice(0, 1500));
      }
      await page.close();
    }
  }
} finally {
  await browser.close();
}
console.log('frames in ' + out);
if (bad) process.exitCode = 1;
