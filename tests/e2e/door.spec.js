import { test, expect } from '@playwright/test';
import process from 'node:process';

// The town outside the south door is walk mode's, built ahead of it once the page has settled (World.jsx), but not for a visitor
// who saves data: their page may ask for one small still a register.
test('the room asks for nothing of the village for a visitor who saves data', async ({ playwright, browserName, baseURL }) => {
  test.skip(browserName !== 'chromium', 'The room needs a graphics card, which only Chromium is given here.');
  test.setTimeout(120000);
  const browser = await playwright.chromium.launch({
    args: ['--ignore-gpu-blocklist', '--enable-gpu', ...(process.platform === 'darwin' ? ['--use-angle=metal'] : [])],
  });
  try {
    const page = await browser.newPage({ baseURL, viewport: { width: 1440, height: 900 }, reducedMotion: 'no-preference', serviceWorkers: 'block' });
    await page.route('**/*', route => route.request().url().startsWith(baseURL + '/') ? route.continue() : route.abort());
    const asked = [];
    page.on('request', r => asked.push(new URL(r.url()).pathname));
    const of = re => asked.filter(p => re.test(p));
    const fast = await page.evaluate(() => !!document.createElement('canvas').getContext('webgl2', { failIfMajorPerformanceCaveat: true }));
    test.skip(!fast, 'No graphics card: the page shows the still, and there is no room.');
    await page.addInitScript(() => Object.defineProperty(navigator, 'connection', { configurable: true, value: { saveData: true } }));
    await page.goto('/');
    await expect(page.locator('html')).toHaveAttribute('data-world', 'live', { timeout: 60000 });
    await expect.poll(() => of(/\/world\/door-/).length, { timeout: 20000 }).toBe(1);
    for (const id of ['resume', 'contact']) {
      await page.locator('.nav a[href="/#' + id + '"]').first().click();
      await page.waitForTimeout(1500);
    }
    await page.getByRole('radio', { name: 'Office hours' }).click();
    await expect.poll(() => of(/\/world\/door-/).length, { timeout: 30000 }).toBe(2);
    expect(of(/\/world\/door-/).sort()).toEqual(['/world/door-day.webp', '/world/door-night.webp']);
    // Its models, and its chunk and walk mode's (vite.config.js and the folder give them these names).
    expect(of(/\/models\/village-|\/world\/village\/|\/assets\/(village|walk)-/)).toEqual([]);
  } finally {
    await browser.close();
  }
});
