import { test, expect } from '@playwright/test';
import { createRequire } from 'node:module';
import process from 'node:process';
import { OPEN_MODAL } from '../../src/lib/openModal.js';

const require = createRequire(import.meta.url);

// Block all external traffic including any contact form integration, even if its URL changes.
const localOnly = (page, baseURL) => page.route('**/*', route => route.request().url().startsWith(baseURL + '/')
  ? route.continue() : route.abort());

test.beforeEach(async ({ page, baseURL }) => {
  await localOnly(page, baseURL);
});

async function home(page) {
  await page.goto('/');
  // This search control appears only after hydration.
  await expect(page.getByRole('search', { name: 'Search the writing' })).toBeVisible();
}

async function heroActions(page) {
  await page.evaluate(() => document.fonts.ready.then(() => true));
  for (const hash of ['contact', 'portfolio']) {
    await expect(page.locator(`.hero-actions a[href="#${hash}"]`)).toBeInViewport({ ratio: 0.99 });
  }
}

test('homepage hydrates in place and keyboard skip reaches main', async ({ page, browserName }) => {
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.addInitScript(() => {
    document.addEventListener('readystatechange', () => {
      if (document.readyState === 'interactive') window.firstHeading = document.querySelector('h1');
    });
  });
  await home(page);
  await heroActions(page);
  expect(await page.evaluate(() => !!window.firstHeading && window.firstHeading === document.querySelector('h1'))).toBe(true);
  await page.keyboard.press(browserName === 'webkit' ? 'Alt+Tab' : 'Tab');
  await expect(page.getByRole('link', { name: 'Skip to content' })).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(page.locator('#main-content')).toBeFocused();
  expect(errors).toEqual([]);
});

test('office hours persists on reload', async ({ page }) => {
  await home(page);
  const theme = page.getByRole('radio', { name: 'Office hours' });
  await theme.click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
  await page.reload();
  await expect(theme).toBeChecked();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
});

test('WebGL and storage unavailable leaves a working portfolio', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.addInitScript(() => {
    const get = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (kind, ...args) {
      return kind.startsWith('webgl') ? null : get.call(this, kind, ...args);
    };
    Object.defineProperty(window, 'localStorage', { get() { throw new Error('Storage unavailable'); } });
  });
  await home(page);
  await expect(page.locator('html')).not.toHaveAttribute('data-world-split');
  await page.getByRole('radio', { name: 'Office hours' }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
});

test('phone layout loads without room assets, filters and restores a shared project', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  const models = [];
  page.on('request', req => { if (req.url().includes('.glb')) models.push(req.url()); });
  await home(page);
  await expect(page.locator('html')).not.toHaveAttribute('data-world-split');
  await heroActions(page);
  await page.getByRole('tab', { name: /For the house/ }).click();
  const row = page.locator('.project-row').filter({ hasText: /evergreen/i });
  await expect(row).toHaveCount(0);
  await page.getByRole('tab', { name: /All projects/ }).click();
  await row.click();
  await expect(page).toHaveURL(/\/work\/evergreen\/$/);
  await page.goBack();
  await expect(row).toHaveAttribute('aria-expanded', 'false');
  await page.goForward();
  await expect(row).toHaveAttribute('aria-expanded', 'true');
  await page.reload();
  await expect(row).toHaveAttribute('aria-expanded', 'true');
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390);
  expect(models).toEqual([]);
});

test('project gallery supports keyboard dismissal and focus restoration', async ({ page }) => {
  await home(page);
  const row = page.locator('.project-row').filter({ hasText: /evergreen/i });
  await row.press('Enter');
  const image = page.getByRole('button', { name: /Open image 1 of/ }).first();
  await image.focus();
  await image.press('Enter');
  const dialog = page.getByRole('dialog');
  await expect(dialog).toBeVisible();
  const media = dialog.locator('figure img').first();
  const src = await media.getAttribute('src');
  await page.keyboard.press('ArrowRight');
  await expect(media).not.toHaveAttribute('src', src);
  await page.keyboard.press('Escape');
  await expect(dialog).toBeHidden();
  await expect(page.getByRole('button', { name: /Open image 2 of/ }).first()).toBeFocused();
});

test('Escape pressed while a full-size image is still loading shuts the image dialog', async ({ page }) => {
  test.slow();                                                         // three times the limit, for a loaded machine
  // The dialog waits out of sight for its image, 150 ms at most. Nothing here races that wait: the
  // image never arrives, the page's clock stands still, and the image counts as decoded only once
  // Escape has begun the close. That late opening must not undo the close.
  await page.clock.install();
  await page.addInitScript(() => {
    HTMLImageElement.prototype.decode = () => new Promise(go => { window.decoded = go; });
    // Added while the event is on its way, so it runs after the dialog's own handler.
    document.addEventListener('cancel', e => e.target.addEventListener('cancel', () => window.decoded(), { once: true }), true);
  });
  await home(page);
  // Its thumbnails are previews, so no engine has the full-size file yet. Where the thumbnail is the
  // full-size file, WebKit has it complete at once and there is no wait.
  await page.locator('.project-row[data-project-id="herdr-world"]').press('Enter');
  const thumb = page.getByRole('button', { name: /Open image 1 of/ }).first();
  const full = await thumb.locator('img').getAttribute('src');
  let release;
  const held = new Promise(go => { release = go; });
  await page.route('**' + full, async route => { await held; await route.abort(); });
  const dialog = page.locator('dialog.shot-box');
  try {
    await page.clock.pauseAt(await page.evaluate(() => Date.now() + 3600000));
    await thumb.press('Enter');
    await expect(dialog).toHaveJSProperty('open', true);
    await expect(dialog).toHaveAttribute('style', /opacity: 0/);       // in the wait, and it stays there
    await page.keyboard.press('Escape');
    await expect(dialog).toBeHidden();
    await expect(thumb).toBeFocused();
  } finally {
    release();
  }
});

// The room's half of this, the keys themselves, is the next test, which needs a graphics card.
test('the open-modal selector passes over a shut image dialog and finds an open one', async ({ page }) => {
  await home(page);
  await page.locator('.project-row').filter({ hasText: /evergreen/i }).press('Enter');
  const dialog = page.locator('dialog.shot-box');
  const modal = page.locator(OPEN_MODAL);
  await expect(dialog).toBeAttached();
  await expect(dialog).toBeHidden();
  await expect(modal).toHaveCount(0);
  await page.getByRole('button', { name: /Open image 1 of/ }).first().click();
  await expect(dialog).toBeVisible();
  await expect(modal).toHaveCount(1);
  await expect(modal).toHaveClass('shot-box');
  await page.keyboard.press('Escape');
  await expect(dialog).toBeHidden();
  await expect(modal).toHaveCount(0);
});

test('in the room a shut image dialog leaves Escape and the walk keys working', async ({ playwright, browserName, baseURL }) => {
  test.skip(browserName !== 'chromium', 'The room needs a graphics card, which only Chromium is given here.');
  test.setTimeout(120000);
  // The room declines software WebGL, which is all the shared headless browser has.
  const browser = await playwright.chromium.launch({
    args: ['--ignore-gpu-blocklist', '--enable-gpu', ...(process.platform === 'darwin' ? ['--use-angle=metal'] : [])],
  });
  try {
    const page = await browser.newPage({ baseURL, viewport: { width: 1440, height: 900 }, reducedMotion: 'no-preference', serviceWorkers: 'block' });
    page.setDefaultTimeout(8000);
    await localOnly(page, baseURL);
    const fast = await page.evaluate(() => !!document.createElement('canvas').getContext('webgl2', { failIfMajorPerformanceCaveat: true }));
    test.skip(!fast, 'No graphics card: the page shows the still, and there is no room to walk.');
    await shutDialogKeys(page);
  } finally {
    await browser.close();
  }
});

async function shutDialogKeys(page) {
  await page.goto('/#walk');
  const html = page.locator('html');
  await expect(html).toHaveAttribute('data-walk', 'on', { timeout: 60000 });
  await page.locator('.nav a[href="/#portfolio"]').first().click();
  await expect(html).toHaveAttribute('data-walk-station', 'projects', { timeout: 20000 });
  await expect(async () => {
    await page.keyboard.press('f');
    await expect(html).toHaveAttribute('data-walk-panel', 'projects', { timeout: 1000 });
  }).toPass({ timeout: 20000 });
  await page.locator('#case-evergreen').click();
  const dialog = page.locator('dialog.shot-box');
  await expect(dialog).toBeAttached();
  await expect(dialog).toBeHidden();

  // Open, the dialog keeps Escape: the panel stays, and the keys stay the page's.
  // The controller takes a key it walks by (preventDefault); this listener runs after its own.
  await page.evaluate(() => window.addEventListener('keydown', e => { window.lastKey = [e.code, e.defaultPrevented]; }));
  const lastKey = () => page.evaluate(() => window.lastKey);
  await page.getByRole('button', { name: /Open image 1 of/ }).first().click();
  await expect(dialog).toBeVisible();
  await expect.poll(() => dialog.evaluate(d => d.style.opacity === '' && d.getAnimations({ subtree: true }).length === 0)).toBe(true);  // grown to full size
  await page.keyboard.press('s');
  expect(await lastKey()).toEqual(['KeyS', false]);
  await page.keyboard.press('Escape');
  await expect(dialog).toBeHidden();
  await expect(html).toHaveAttribute('data-walk-panel', 'projects');

  // Shut, it is still in the page and holds nothing: Escape closes the panel, then the keys walk.
  await page.keyboard.press('Escape');
  await expect(html).not.toHaveAttribute('data-walk-panel');
  await expect(dialog).toBeAttached();
  await expect(html).toHaveAttribute('data-walk-look', 'mouse');
  await page.keyboard.down('s');
  expect(await lastKey()).toEqual(['KeyS', true]);
  await expect(html).not.toHaveAttribute('data-walk-station', 'projects', { timeout: 20000 });
  await page.keyboard.up('s');
}

test('writing filters, empty results, clear and keyboard article dialog', async ({ page }) => {
  await home(page);
  const chips = page.getByRole('group', { name: 'Filter posts by topic' }).getByRole('button');
  await chips.nth(1).click();
  await expect(page).toHaveURL(/topic=/);
  await chips.first().click();
  await expect(page).not.toHaveURL(/topic=/);
  const search = page.getByRole('search', { name: 'Search the writing' });
  await search.locator('.post-search-toggle').click();
  await search.getByRole('searchbox').fill('xxNonExistentPost9988');
  await page.getByRole('button', { name: 'Clear the search' }).click();
  const post = page.locator('a.post-row:not([data-shut])').first();
  await post.focus();
  await post.press('Enter');
  await expect(page.getByRole('dialog')).toBeVisible();
  await expect(page).toHaveURL(/\/writing\/[^/]+\/$/);
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).toBeHidden();
  await expect(post).toBeFocused();
});

test('contact validates and recovers from a network failure with a mock provider', async ({ page }) => {
  let sends = 0;
  await page.route('https://formspree.io/**', route => {
    if (route.request().method() === 'OPTIONS') return route.fulfill({ headers: {
      'access-control-allow-origin': '*', 'access-control-allow-methods': 'POST', 'access-control-allow-headers': '*'
    } });
    return ++sends === 1 ? route.abort() : route.fulfill({
      headers: { 'access-control-allow-origin': '*' }, json: { ok: true },
    });
  });
  await home(page);
  const send = page.locator('#contact [type=submit]');
  await send.click();
  await expect(page.locator('#contact-name')).toBeFocused();
  expect(sends).toBe(0);
  await page.locator('#contact-name').fill('Test');
  await page.locator('#contact-email').fill('test@example.org');
  await page.locator('#contact-message').fill('Mocked contact');
  await send.click();
  await expect(page.locator('.contact-error')).not.toBeEmpty();
  await send.click();
  await expect(page.locator('.contact-sent')).toBeFocused();
  expect(sends).toBe(2);
});

for (const theme of ['dark', 'light']) {
  test('automated WCAG A/AA checks in ' + theme, async ({ page, browserName }) => {
    test.skip(browserName !== 'chromium', 'One engine for axe. Interaction tests run on all engines.');
    await home(page);
    if (theme === 'light') await page.getByRole('radio', { name: 'Office hours' }).click();
    await expect(page.locator('html')).toHaveAttribute('data-theme', theme);
    await page.addScriptTag({ path: require.resolve('axe-core/axe.min.js') });
    const issues = await page.evaluate(async () => {
      await Promise.all(document.getAnimations().filter(a => a instanceof CSSTransition).map(a => a.finished.catch(() => {})));
      const report = await window.axe.run(document, {
        runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] },
      });
      return report.violations.filter(v => ['serious','critical'].includes(v.impact))
        .map(v => ({ id: v.id, count: v.nodes.length,
          examples: v.nodes.map(n => [n.target, n.failureSummary]) }));
    });
    expect(issues).toEqual([]);
  });
}

test('direct article loads, and a missing slug provides a recovery path', async ({ page }) => {
  await page.goto('/writing/the-answer-key-was-in-the-id/');
  await expect(page.locator('.article-content')).toContainText('contaminated');
  await expect(page.getByRole('dialog')).toHaveCount(0);
  await page.goto('/writing/there-is-no-article-here/');
  await expect(page.getByRole('heading', { level: 1 })).toContainText('No such');
  await expect(page.getByRole('searchbox')).toBeVisible();
});

test.describe('prerendered pages', () => {
  test.use({ javaScriptEnabled: false });
  test('home, flagship and project have readable text without JavaScript', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('h1').first()).toContainText('prove it');
    await page.goto('/work/data-platform/');
    await expect(page.locator('main')).toContainText('Snowflake');
    await page.goto('/work/evergreen/');
    await expect(page.locator('main')).toContainText('0.65');
  });
});

test('keyboard selects both resume views', async ({ page }) => {
  await home(page);
  const work = page.getByRole('radio', { name: 'Experience', exact: true });
  const education = page.getByRole('radio', { name: 'Education', exact: true });
  await work.press('ArrowRight');
  await expect(education).toBeChecked();
  await expect(education).toBeFocused();
  await expect(page.locator('#resume')).toContainText('Hofstra');
  await education.press('Home');
  await expect(work).toBeChecked();
  await expect(page.locator('#resume .commit.current')).toContainText('Wizards');
});

test('failed room import releases preallocated space and keeps navigation usable', async ({ page }) => {
  await page.addInitScript(() => {
    document.addEventListener('readystatechange', () => {
      if (document.readyState === 'interactive') document.documentElement.setAttribute('data-world-split', '');
    });
  });
  const world = /\/assets\/World-[^/]+\.js$/;
  const request = page.waitForRequest(world);
  await page.route(world, route => route.abort());
  await home(page);
  await request;
  await expect(page.locator('html')).not.toHaveAttribute('data-world-split');
  await page.getByRole('link', { name: 'Contact', exact: true }).first().click();
  await expect(page.locator('#contact-name')).toBeInViewport();
});

test('project metadata follows history without changing the article author', async ({ page, baseURL }) => {
  await home(page);
  const canonical = page.locator('link[rel=canonical]');
  const initial = await canonical.getAttribute('href');
  await page.locator('#case-evergreen').click();
  await expect(canonical).toHaveAttribute('href', /\/work\/evergreen\/$/);
  await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', /work-evergreen\.png$/);
  await page.goBack();
  await expect(page).toHaveURL(baseURL + '/');
  await expect(canonical).toHaveAttribute('href', initial);
});

test('an unavailable Markdown chunk leaves the published article readable', async ({page}) => {
  const body = /\/assets\/The-Answer-Key-Was-in-the-ID-[^/]+\.js$/;
  const request = page.waitForRequest(body);
  await page.route(body, route => route.abort());
  await page.goto('/writing/the-answer-key-was-in-the-id/');
  await request;
  await expect(page.locator('article')).toContainText('contaminated');
});

test('narrow layout preserves all three evidence destinations', async ({page}) => {
  await page.setViewportSize({width: 320, height: 640});
  await home(page);
  await page.evaluate(() => document.fonts.ready.then(() => true));
  const proof = page.getByRole('navigation', {name:'Selected work'});
  for (const id of ['evergreen','data-platform','herdr-world']) {
    await expect(proof.locator(`[href="/work/${id}/"]`)).toBeVisible();
  }
  await expect(proof.locator('[href="/work/mtgban/"]')).toHaveCount(0);
  await expect(page.locator('#feature a[href="/work/mtgban/"]')).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
});

test('wide screens use the available width and separate employer and venture', async ({page}) => {
  await page.setViewportSize({width:1709, height:970});
  await home(page);
  await heroActions(page);
  const proof = page.getByRole('navigation', {name:'Selected work'});
  await expect(proof).not.toContainText(/mtgban/i);
  await expect(page.locator('#resume')).not.toContainText(/mtgban/i);
  await expect(page.locator('#feature')).not.toContainText(/scrape|Wizards of the Coast/i);
  await expect(page.locator('#resume')).toContainText('Arizona Beverages');
  const metrics = await page.evaluate(() => ({
    width: document.documentElement.scrollWidth,
    lede: parseFloat(getComputedStyle(document.querySelector('.hero-lede')).fontSize),
    paragraph: parseFloat(getComputedStyle(document.querySelector('.commit li')).fontSize),
    log: document.querySelector('.commit').offsetWidth / document.querySelector('.gitlog').offsetWidth,
  }));
  expect(metrics.width).toBe(1709);
  expect(metrics.lede).toBeGreaterThanOrEqual(19);
  expect(metrics.paragraph).toBeGreaterThanOrEqual(17);
  expect(metrics.log).toBeGreaterThan(.95);
});
