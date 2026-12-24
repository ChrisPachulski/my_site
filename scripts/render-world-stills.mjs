// Renders the room's fallback stills: the frame small screens, coarse pointers and reduced motion
// see behind the page (World.jsx sets it as --world-still; world.css draws it under a scrim).
//
//   node scripts/render-world-stills.mjs
//
// Run by hand after the room changes, not in the Netlify build. It starts the site's dev server,
// opens it in headless Chromium with the GPU flags storyboard/capture.mjs uses on this machine,
// builds the room with src/world/engine.js on a bare page, frames it from the door (the
// establishing pose), and writes public/world/room-<night|day>-<landscape|portrait>.webp, each
// encoded by the browser and kept under MAX_BYTES by lowering the quality. Playwright comes from
// the project if installed, else from PLAYWRIGHT_DIR, else from the global npm root. CHROMIUM_PATH
// names a Chromium-family browser to launch instead of Playwright's own download, for a machine
// whose Playwright browsers are not the version the package wants.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, realpathSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createServer } from 'vite';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'public', 'world');
const MAX_BYTES = 250 * 1024;
// A phone is sent the portrait one, and its whole page may weigh 750,000 bytes (scripts/measure-browser.mjs): the richer
// room took the night's to 230 kB and the page over.
const PORTRAIT_BYTES = 200 * 1024;
const cap = (shot) => (shot.orientation === 'portrait' ? PORTRAIT_BYTES : MAX_BYTES);
const SHOTS = [
  { mode: 'night', orientation: 'landscape', width: 1600, height: 900 },
  { mode: 'night', orientation: 'portrait', width: 780, height: 1688 },
  { mode: 'day', orientation: 'landscape', width: 1600, height: 900 },
  { mode: 'day', orientation: 'portrait', width: 780, height: 1688 },
];
// Vite serves the same local font declarations used by the page.
const FONT_SHEETS = ['/src/styles/base.css?direct'];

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
  const args = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
  try {
    return await chromium.launch({ headless: true, args, executablePath: process.env.CHROMIUM_PATH || undefined });
  } catch (error) {
    console.log('headless shell would not start (' + String(error.message).split('\n')[0] + '); trying the full Chromium headless');
    return chromium.launch({ headless: true, channel: 'chromium', args });
  }
}

// A worktree may link node_modules from another checkout: the fonts' real files are allowed too.
const MODULES = path.join(ROOT, 'node_modules');
const allow = [ROOT, ...(existsSync(MODULES) ? [realpathSync(MODULES)] : [])];
const server = await createServer({ root: ROOT, logLevel: 'error', server: { port: 0, strictPort: false, fs: { allow } } });
await server.listen();
const origin = server.resolvedUrls.local[0].replace(/\/$/, '');
const { chromium } = await playwright();
const browser = await launch(chromium);
mkdirSync(OUT, { recursive: true });
let failed = 0;
try {
  for (const shot of SHOTS) {
    const page = await browser.newPage({ viewport: { width: shot.width, height: shot.height }, deviceScaleFactor: 1 });
    const errors = [];
    // The browser's own favicon request (once a session, on the first page) is not the room's.
    page.on('console', (m) => { if (m.type() === 'error' && !/\/favicon\.ico$/.test(m.location()?.url ?? '')) errors.push(m.text() + ' ' + (m.location()?.url ?? '')); });
    page.on('pageerror', (e) => errors.push(e.message));
    await page.goto(origin + '/robots.txt');                          // any page of the dev server's origin, so its modules import
    const result = await page.evaluate(async ({ mode, sheets, max }) => {
      for (const href of sheets) {
        const link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = href;
        document.head.appendChild(link);
        await new Promise((done, fail) => { link.onload = done; link.onerror = fail; });
      }
      document.body.innerHTML = '';
      document.body.style.margin = '0';
      const host = document.createElement('div');
      host.style.cssText = 'position:fixed;inset:0;';
      document.body.appendChild(host);
      await import('/@vite/client');                                 // dev's define globals (__WORLD_MODELS__) come with the client; this bare page does not load it
      const { createEngine } = await import('/src/world/engine.js');
      const engine = await createEngine(host, { mode });
      engine.setPose('establishing');
      await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
      // Encoded straight after a draw, while the drawing buffer still holds the frame.
      let quality = 0.86;
      let url = '';
      for (;;) {
        engine.render();
        url = engine.canvas.toDataURL('image/webp', quality);
        const bytes = Math.floor((url.length - url.indexOf(',') - 1) * 0.75);
        if (bytes <= max || quality <= 0.3) break;
        quality = Math.round((quality - 0.06) * 100) / 100;
      }
      engine.dispose();
      return { url, quality };
    }, { mode: shot.mode, sheets: FONT_SHEETS, max: cap(shot) });
    await page.close();
    if (errors.length) {
      failed += 1;
      console.log('FAILED: ' + shot.mode + ' ' + shot.orientation + ': ' + errors.join(' | '));
      continue;
    }
    if (!result.url.startsWith('data:image/webp')) throw new Error('FAILED: the browser did not encode WebP (' + result.url.slice(0, 30) + ')');
    const bytes = Buffer.from(result.url.slice(result.url.indexOf(',') + 1), 'base64');
    if (bytes.length > cap(shot)) {
      failed += 1;
      console.log('FAILED: ' + shot.mode + ' ' + shot.orientation + ' is ' + bytes.length + ' bytes at the lowest quality');
      continue;
    }
    const file = path.join(OUT, 'room-' + shot.mode + '-' + shot.orientation + '.webp');
    writeFileSync(file, bytes);
    console.log('wrote ' + path.relative(ROOT, file) + ' (' + shot.width + ' x ' + shot.height + ', ' + Math.round(bytes.length / 1024) + ' kB, quality ' + result.quality + ')');
  }
} finally {
  await browser.close();
  await server.close();
}
if (failed) process.exit(1);
