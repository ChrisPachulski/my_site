// A film of somebody near doing what they do: DEV=<address> node world-models/town/near/shoot-film.mjs OUTFOLDER [id] [seconds]
import { createRequire } from 'node:module';
import { sent, stamp } from './stamp.mjs';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const [out, id = 'talk-a', long = '16'] = process.argv.slice(2);
const size = { width: 1280, height: 960 };
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
try {
  const context = await browser.newContext({ viewport: size, recordVideo: { dir: out, size } });
  const page = await context.newPage();
  const began = Date.now();
  const files = sent(page);
  await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]', { timeout: 120000 });
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
  await page.evaluate(() => window.__village.settled());
  await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
  const look = (d) => page.evaluate(([who, off]) => {
    const f = window.__village.probe().figures.find((q) => q.id === who);
    const a = (150 * Math.PI) / 180;
    window.__walk.debug().run({ from: { x: f.x + Math.sin(a) * 1.4, z: f.z + Math.cos(a) * 1.4, level: 'town', stair: false, pitch: 0 }, yaw: a, held: [], dt: 0, frames: 0 });
    const c = window.__world.inspect().camera.clone();
    c.clearViewOffset();
    c.position.set(f.x + Math.sin(a) * off, f.y + 1.55, f.z + Math.cos(a) * off);
    c.lookAt(f.x, f.y + 1.25, f.z);
    window.__world.setView({ pos: c.position.clone(), quat: c.quaternion.clone(), fov: 46 }, 0);
  }, [id, d]);
  await look(1.4);
  await page.waitForTimeout(9000);
  await look(1.4);
  await page.waitForTimeout(800);
  console.log('STAMP', await stamp(page, files, id));
  console.log('FROM', ((Date.now() - began) / 1000).toFixed(1));
  await page.waitForTimeout(Number(long) * 1000);
  await context.close();
  console.log('FILM', await page.video().path());
} finally { await browser.close(); }
