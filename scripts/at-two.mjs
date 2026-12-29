// Another check on a screen of two device pixels, where the resolution follows the frames (src/world/steady.js); the checks themselves ask for one.
//
//   [HOLD=2] node --import ./scripts/at-two.mjs scripts/check-village.mjs --url $DEV
//
// HOLD: held at that ratio (engine.hold) from the engine's first moment; without it the ratio follows the frames. At the end: how often it changed.
import { chromium } from '@playwright/test';
import process from 'node:process';

const launch = chromium.launch.bind(chromium);
const seen = { pages: 0, down: 0, up: 0 };
chromium.launch = async (options) => {
  const browser = await launch(options);
  const open = browser.newPage.bind(browser);
  browser.newPage = async (o) => {
    const page = await open({ ...o, deviceScaleFactor: 2 });
    seen.pages += 1;
    page.on('console', (m) => { if (m.text() === 'at-two: down') seen.down += 1; else if (m.text() === 'at-two: up') seen.up += 1; });
    await page.addInitScript((hold) => {
      let engine;
      Object.defineProperty(window, '__world', {
        configurable: true,
        get: () => engine,
        set: (e) => {
          engine = e;
          if (!e) return;
          if (hold) e.hold(hold);
          let was = e.ratio();
          e.on('frame', () => {
            const is = e.ratio();
            if (is !== was) console.log('at-two: ' + (is < was ? 'down' : 'up'));
            was = is;
          });
        },
      });
    }, Number(process.env.HOLD) || null);
    return page;
  };
  return browser;
};
process.on('exit', () => console.log('at two device pixels, ' + (process.env.HOLD ? 'held at ' + process.env.HOLD : 'following') + ': ' + seen.pages + ' pages, ' + seen.down + ' times down, ' + seen.up + ' up'));
