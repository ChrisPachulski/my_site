// Cold local browser samples. Only deterministic transfer and request checks
// block CI. Timing is diagnostic because CI workers and GPUs vary.
import { chromium } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { extname } from 'node:path';
import { gzipSync } from 'node:zlib';

const root = new URL('../dist/', import.meta.url);
const mime = {
  '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css',
  '.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png',
  '.svg': 'image/svg+xml', '.woff2': 'font/woff2',
};
const server = createServer((req, res) => {
  try {
    const path = new URL(req.url, 'http://localhost').pathname;
    const file = new URL(path === '/' ? 'index.html' : '.' + path, root);
    if (!file.href.startsWith(root.href)) throw new Error('Outside dist');
    let body = readFileSync(file);
    const type = mime[extname(file.pathname)] ?? 'application/octet-stream';
    if (type.startsWith('text/') || type === 'image/svg+xml') {
      body = gzipSync(body);
      res.setHeader('Content-Encoding', 'gzip');
    }
    res.writeHead(200, { 'Content-Type': type, 'Content-Length': body.length });
    res.end(body);
  } catch {
    res.writeHead(404).end();
  }
});

async function sample(browser, mobile) {
  const page = await browser.newPage({
    viewport: mobile ? { width: 390, height: 844 } : { width: 1440, height: 900 },
    isMobile: mobile, hasTouch: mobile, deviceScaleFactor: mobile ? 2 : 1,
  });
  const base = 'http://127.0.0.1:' + server.address().port + '/';
  const errors = [];
  const requests = [];
  page.on('pageerror', err => errors.push(err.message));
  page.on('response', r => { if (!r.ok()) errors.push(r.status() + ' ' + r.url()); });
  await page.route('**/*', route => {
    if (!route.request().url().startsWith(base)) return route.abort();
    requests.push(new URL(route.request().url()).pathname);
    return route.continue();
  });
  await page.addInitScript(() => {
    performance.setResourceTimingBufferSize(1000);
    window.sample = { lcpMs: 0, cls: 0 };
    new PerformanceObserver(list => {
      for (const e of list.getEntries()) window.sample.lcpMs = e.startTime;
    }).observe({ type: 'largest-contentful-paint', buffered: true });
    let start = 0, last = 0, sum = 0;
    new PerformanceObserver(list => {
      for (const e of list.getEntries()) {
        if (e.hadRecentInput) continue;
        if (e.startTime - last >= 1000 || e.startTime - start >= 5000) {
          start = e.startTime;
          sum = 0;
        }
        sum += e.value;
        last = e.startTime;
        window.sample.cls = Math.max(window.sample.cls, sum);
      }
    }).observe({ type: 'layout-shift', buffered: true });
  });
  await page.goto(base);
  await page.waitForTimeout(3000);
  const metrics = await page.evaluate(() => {
    const entries = ['navigation', 'resource'].flatMap(k => performance.getEntriesByType(k))
      .filter(e => new URL(e.name).origin === location.origin);
    return {
      ...window.sample, room: document.documentElement.dataset.world || 'none',
      bytes: entries.reduce((n, e) => n + e.transferSize, 0),
      largest: entries.sort((a,b) => b.transferSize - a.transferSize).slice(0, 5)
        .map(e => [new URL(e.name).pathname, e.transferSize]),
    };
  });
  const roomRequests = requests.filter(p => /\/three-|\/engine-|\.glb(\.gz)?$/i.test(p));
  console.log(mobile ? 'Mobile' : 'Desktop', { ...metrics, roomRequests: roomRequests.length });
  if (!metrics.lcpMs || !metrics.bytes) errors.push('Incomplete browser sample');
  if (mobile && metrics.bytes > 750_000) errors.push('Mobile exceeds 750000 bytes');
  if (mobile && roomRequests.length) errors.push('Mobile fetched 3D resources');
  if (errors.length) {
    console.error(errors);
    process.exitCode = 1;
  }
  await page.close();
}

if (process.argv.includes('--serve')) {
  server.listen(49281, '127.0.0.1', () => console.log('Homepage audit server at http://127.0.0.1:49281/'));
} else {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  try {
    await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
    await sample(browser, true);
    await sample(browser, false);
  } finally {
    await browser.close();
    server.close();
  }
}
