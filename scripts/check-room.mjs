// Optional release smoke test. Requires a browser eligible for the live room.
import { chromium, expect } from '@playwright/test';
import process from 'node:process';

// The flags the other checks use: without them a headless Chromium has no graphics card the room will take, and the walk button never shows.
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader'] });
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  const html = page.locator('html');
  const enter = page.locator('.walk-enter');
  await page.goto(process.argv[2] ?? 'http://localhost:4173/', { waitUntil: 'domcontentloaded' });
  await expect(enter).toBeVisible({ timeout: 60000 });
  await expect(html).toHaveAttribute('data-world', 'live');
  for (let i = 0; i < 2; i++) {
    await enter.press('Enter');
    await expect(page.locator('.walk-exit')).toBeVisible({ timeout: 30000 });
    // Escape first releases mouse look (with or without pointer lock), then leaves walk mode.
    if (await html.getAttribute('data-walk-look') === 'mouse') {
      await page.keyboard.press('Escape');
      await expect(html).toHaveAttribute('data-walk-look', 'free');
    }
    await page.waitForTimeout(400);
    await page.keyboard.press('Escape');
    await expect(html).not.toHaveAttribute('data-walk', 'on', { timeout: 20000 });
    await expect(page).not.toHaveURL(/#walk$/);
    await expect(page.locator('.world-stage canvas')).toHaveCount(2);
    console.log('Entered and exited the workshop', i + 1);
  }
  await page.locator('.world-stage canvas').first().evaluate(c =>
    c.getContext('webgl2').getExtension('WEBGL_lose_context').loseContext());
  await expect(page.locator('.world-stage')).toHaveCount(0, { timeout: 20000 });
  await expect(html).not.toHaveAttribute('data-world-split');
  await expect(page.locator('.hero-actions')).toBeVisible();
  expect(errors).toEqual([]);
  console.log('Persistent loss of WebGL returned the visitor to the page');
} finally {
  await browser.close();
}
