// Pictures of somebody near, in the page: DEV=<address> node world-models/town/near/shoot-near.mjs JOB.json
// JOB: {out, modes: ['day', 'night'], w, shots: [{name, id, d, deg, look, eye, fov, wait, them}]}: d metres off, deg round them, eye and look heights over their feet. them: deg is counted from
// where they face and look and eye from their own eyes, wherever they are bent. stand: 1.6: the eye so high over the ground instead. front: the visitor goes and stands before them, and they look up at
// him, before the picture is taken. comes: with front, he comes from five metres off, for one who reads looks up then and for three seconds only (reads.js). folders: { id: FOLDER }: that one as they were just made, FOLDER/near/ID.near and FOLDER/sheets, and not as they are installed.
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
import { mkdirSync, readFileSync } from 'node:fs';
import { sent, stamp } from './stamp.mjs';
const job = JSON.parse(readFileSync(process.argv[2]));
mkdirSync(job.out, { recursive: true });
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist','--enable-webgl','--use-angle=metal','--disable-background-timer-throttling','--disable-renderer-backgrounding'] });
try {
  for (const mode of job.modes ?? ['day']) {
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: job.dpr ?? 2 });
    const errors = [];
    const files = sent(page);
    for (const [id, folder] of Object.entries(job.folders ?? {})) {
      await page.route('**/world/near/' + id + '*', (route) => {
        const sheet = new URL(route.request().url()).pathname.split('/near/' + id + '-')[1];
        return route.fulfill(sheet ? { body: readFileSync(folder + '/sheets/' + sheet.replace('.avif', '.png')), contentType: 'image/png' } : { body: readFileSync(folder + '/near/' + id + '.near'), contentType: 'application/octet-stream' });
      });
    }
    page.on('console', (m) => { if (m.type() !== 'debug' && !/vite|preload|DevTools/.test(m.text())) errors.push(m.type() + ' ' + m.text().slice(0, 1200)); });
    page.on('pageerror', (e) => errors.push('PAGEERR ' + e.message));
    await page.addInitScript((t) => localStorage.setItem('display-mode', t), mode === 'day' ? 'office-hours' : 'after-hours');
    await page.goto(process.env.DEV + (job.query ?? ''), { waitUntil: 'domcontentloaded' });
    for (let go = 0; ; go += 1) {
      try { await page.waitForSelector('html[data-world="live"]', { timeout: 45000 }); break; } catch (e) {
        console.log('not live, try', go, errors.slice(0, 5).join(' | ').slice(0, 600));
        if (go > 3) throw e;
        await page.reload({ waitUntil: 'domcontentloaded' });
      }
    }
    await page.locator('.walk-enter').click();
    await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
    await page.evaluate(() => window.__village.settled());
    await page.waitForTimeout(1500);
    await page.addStyleTag({ content: '.nav, .walk-hud, .walk-shade { display: none !important; }' });
    for (const s of job.shots) {
      
      const said = await page.evaluate(async (s) => {
        const V = window.__village; const p = V.probe(); const f = p.figures.find((q) => q.id === s.id);
        const y0 = f ? f.y : V.ground.height(...(s.at));
        const [x, z] = f ? [f.x, f.z] : s.at;
        const c = window.__world.inspect().camera.clone(); c.clearViewOffset();
        const a = (s.deg * Math.PI) / 180;
        const ty = y0 + (s.look ?? 1.0); const ey = y0 + (s.eye ?? 1.6);
        // stands at the place first so that what loads by nearness does, then the camera alone
        window.__walk.debug().run({ from: { x: x + Math.sin(a) * Math.max(s.d, 0.8), z: z + Math.cos(a) * Math.max(s.d, 0.8), level: 'town', stair: false, pitch: 0 }, yaw: a, held: [], dt: 0, frames: 0 });
        window.__shotView = { x, z, a, ty, ey };
        return f ? { tris: f.tris, x, z } : { x, z };
      }, s);
      await page.waitForTimeout(s.wait ?? 2500);
      if (s.front) {
        for (const d of s.comes ? [5, s.d] : [s.d]) { await page.evaluate(([d]) => {
          const { x, z } = window.__shotView;
          const all = [];
          window.__world.inspect().scene.traverse((o) => { if (o.name === 'near-skin') all.push(o.matrixWorld.elements); });
          const e = all.sort((p, q) => Math.hypot(p[12] - x, p[14] - z) - Math.hypot(q[12] - x, q[14] - z))[0];
          if (!e) return;
          const a = Math.atan2(e[8], e[10]);
          window.__walk.debug().run({ from: { x: x + Math.sin(a) * d, z: z + Math.cos(a) * d, level: 'town', stair: false, pitch: 0 }, yaw: a, held: [], dt: 0, frames: 0 });
        }, [d]);
        await page.waitForTimeout(!s.comes ? 3000 : d === 5 ? 1200 : 900); }
      }
      const met = await page.evaluate((s) => {
        let { x, z, a, ty, ey } = window.__shotView;
        const all = [];
        window.__world.inspect().scene.traverse((o) => { if (o.name === 'near-skin' && o.parent.visible) all.push(o); });
        const far = (o) => Math.hypot(o.matrixWorld.elements[12] - x, o.matrixWorld.elements[14] - z);
        const mesh = all.sort((p, q) => far(p) - far(q))[0];
        const met = !!mesh && far(mesh) <= 0.5;
        if (s.them) {
          if (!met) { console.warn('nobody near at ' + s.id); return met; }
          const e = mesh.matrixWorld.elements;
          const { position: p, nfWho: who, nfMuch: much, nfSort: sort } = mesh.geometry.attributes;
          const parts = mesh.material.uniforms.vlParts.value;
          const through = (m, o, v) => [0, 1, 2].map((r) => m[o + r] * v[0] + m[o + 4 + r] * v[1] + m[o + 8 + r] * v[2] + m[o + 12 + r]);
          const mid = [0, 0, 0, 0];
          for (let i = 0; i < p.count; i += 1) {
            if (Math.round(sort.getX(i)) !== 6) continue;     // their eyes
            let k = 0;
            for (let c = 1; c < 4; c += 1) if (much.getComponent(i, c) > much.getComponent(i, k)) k = c;
            through(e, 0, through(parts, who.getComponent(i, k) * 16, [p.getX(i), p.getY(i), p.getZ(i)])).forEach((v, j) => { mid[j] += v; });
            mid[3] += 1;
          }
          a = Math.atan2(e[8], e[10]) + (s.deg * Math.PI) / 180;
          [x, z] = [mid[0] / mid[3], mid[2] / mid[3]];
          [ty, ey] = [mid[1] / mid[3] + (s.look ?? 0), s.stand ? window.__village.probe().figures.find((q) => q.id === s.id).y + s.stand : mid[1] / mid[3] + (s.eye ?? 0)];
        }
        const c = window.__world.inspect().camera.clone(); c.clearViewOffset();
        c.position.set(x + Math.sin(a) * s.d, ey, z + Math.cos(a) * s.d);
        c.lookAt(x + (s.dx ?? 0) * Math.cos(a), ty, z - (s.dx ?? 0) * Math.sin(a));
        window.__world.setView({ pos: c.position.clone(), quat: c.quaternion.clone(), fov: s.fov ?? 50 }, 0);
        return met;
      }, s);
      // One of folders is asked for as they were just made: a picture of the plain figure in their place was once taken for them.
      if (!met && job.folders?.[s.id]) throw new Error(s.name + ': the page shows the plain figure of ' + s.id + ', so no picture is taken. Who has no public/world/near/' + s.id + '.near when the server starts is never drawn near: put the file there and start it again.' + (errors.length ? ' The page said: ' + errors.slice(0, 3).join(' | ') : ''));
      await page.waitForTimeout(s.after ?? 700);
      const w = s.w ?? job.w ?? 900, h = s.h ?? job.h ?? 1000;
      said.stamp = await stamp(page, files, s.id, { left: (1440 - w) / 2, bottom: (1000 - h) / 2 });
      await page.screenshot({ path: job.out + '/' + s.name + '-' + mode + '.png', clip: { x: (1440 - w) / 2, y: (1000 - h) / 2, width: w, height: h } });
      if (job.eval) said.eval = await page.evaluate(job.eval);
      console.log(s.name, mode, JSON.stringify(said));
    }
    if (errors.length) console.log('CONSOLE', [...new Set(errors)].slice(0, 12).join('\n'));
    await page.close();
  }
} finally { await browser.close(); }
