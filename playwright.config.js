import { defineConfig } from '@playwright/test';
import process from 'node:process';

const baseURL = 'http://127.0.0.1:4173';
const browsers = process.env.CI || process.env.ALL_BROWSERS
  ? ['chromium', 'firefox', 'webkit'] : ['chromium'];

export default defineConfig({
  testDir: './tests/e2e',
  outputDir: 'test-results',
  forbidOnly: true,
  workers: 2,
  fullyParallel: true,
  use: {
    baseURL,
    reducedMotion: 'reduce',
    viewport: { width: 1440, height: 900 },
    trace: 'retain-on-failure',
    actionTimeout: 8000,
    serviceWorkers: 'block',
  },
  projects: browsers.map(browserName => ({ name: browserName, use: { browserName } })),
  webServer: {
    command: 'npm run preview -- --host 127.0.0.1 --port 4173 --strictPort',
    url: baseURL,
  },
});
