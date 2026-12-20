# Measuring the homepage

Start from a fresh production build. Run from the repository root.

```sh
npm run build
node scripts/check-budgets.mjs
node scripts/measure-browser.mjs
```

The second command parses the generated homepage and sums each unique local script, module preload and stylesheet once, after gzip compression. The script includes the deferred favicon. Inline code is part of HTML and counts toward browser transfer. The budget uses decimal bytes.

| Check | Limit |
| --- | ---: |
| Homepage JS | 200,000 bytes |
| Homepage CSS | 50,000 bytes |
| Cold mobile first-party transfer | 750,000 bytes |
| Mobile requests for Three.js, the engine and GLB models | 0 |

The browser command uses the installed Playwright Chromium. If using a custom executable, set `CHROMIUM_PATH`. It serves the build on a temporary loopback port, gzip-compresses text and SVG, and leaves images and precompressed models alone. Each sample opens a fresh browser context with no scrolling or input. Mobile uses a 390 × 844 touch viewport at 2× density. Desktop uses 1440 × 900 at 1×. The command reports Resource Timing transfer sizes, including the document, through three seconds after load. Fonts ship with the build and count toward transfer. External requests are blocked to isolate the first-party budget. Entries still in flight at sampling time can be absent. The room check separately counts requests as they start.

Inspect the reported largest resources first when a budget fails. Compare desktop room mode and model requests before comparing byte counts between runs. A browser limited to a still image does not measure live rendering. The script fails on missing timing data, failed local responses, browser exceptions, extra mobile 3D requests or excessive mobile transfer. Timing varies with hardware and process load, so LCP and CLS here are diagnostics.

## Lighthouse release checks

Run `node scripts/measure-browser.mjs --serve` in another terminal to serve the homepage and its assets on loopback with the same compression. Use an installed Lighthouse CLI with Chrome or set `CHROME_PATH` to a compatible Chrome executable. Run the following pair three times. This check allows external requests. Verify the reports loaded the expected content and did not have failed requests. Stop the server with Ctrl+C afterward.

```sh
lighthouse http://127.0.0.1:49281/ --only-categories=performance --chrome-flags="--headless" --output=json --output-path=/tmp/site-mobile.json
lighthouse http://127.0.0.1:49281/ --only-categories=performance --chrome-flags="--headless" --preset=desktop --output=json --output-path=/tmp/site-desktop.json
```

Record each score before repeating, since each invocation replaces that report. Target a median performance score of at least 95 for each profile. Compare the same Lighthouse and Chromium versions, throttling preset, build and hardware. Inspect the desktop network log for the Three.js chunk and models before calling a sample a live-room run.

## Production checks

The local server does not reproduce Netlify caching, network latency, all GPUs or actual visitor interactions. Separately check real-user p75 LCP ≤ 2.5 s, CLS ≤ 0.1 and INP ≤ 200 ms when field data is available. Record missing field data as unknown. On representative hardware, exercise fresh loads, room entry and exit, backgrounding, route changes and a lost WebGL context. Compare frame activity and retained contexts after returning to the starting state.

## Local checkpoint, 19 December 2026

Home entry `index-DwYmm_6i.js`, Chrome headless shell 161 on macOS, Lighthouse 13.9.1. Six Lighthouse performance reports each had 19 successful HTTP responses and no run warnings. All six were conventional page presentations with zero Three.js or model requests.

| Lighthouse profile | Performance scores | Median LCP | Median CLS |
| --- | --- | ---: | ---: |
| Mobile | 100, 100, 100 | 1,053 ms | 0 |
| Desktop | 100, 100, 100 | 283 ms | 0 |

The static gzip check measured 173,166 bytes across five scripts and 32,931 bytes of CSS. Separate unthrottled Playwright samples measured 635,094 bytes on mobile with the room still and 1,513,367 bytes on desktop with the live room. The mobile session made zero 3D requests. Four 1200-pixel Herdr previews brought the live desktop sample down from 2,698,566 bytes. The gallery retains the originals for inspection. Field interaction latency and live GPU frame rates remain unmeasured.

## Live workshop

Start the production preview on port 4173 and run `node scripts/check-room.mjs http://127.0.0.1:4173/` in another terminal. This optional check requires Chromium with WebGL2 and a fine pointer. It enters and leaves twice, checks the canvas count, then deliberately loses the test page’s WebGL context. After four seconds without recovery the page should reclaim the room’s column. A browser that cannot run the live room cannot pass this test.
