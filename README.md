<h1 align="center">chrispachulski.com</h1>

<p align="center">
  <em>Nobody reads the whole page. You get about ninety seconds — so the top of it had better be evidence.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/React-19-111111?style=flat-square" alt="React 19">
  <img src="https://img.shields.io/badge/Vite-8-111111?style=flat-square" alt="Vite 8">
  <img src="https://img.shields.io/badge/build-prerendered%20SSR-111111?style=flat-square" alt="Prerendered SSR">
  <img src="https://img.shields.io/badge/deploy-Netlify-111111?style=flat-square" alt="Deployed on Netlify">
  <img src="https://img.shields.io/badge/UI%20framework-none-111111?style=flat-square" alt="No UI framework">
</p>

<p align="center">
  <strong>Two registers &middot; one card &middot; sixty posts</strong><br>
  <sub>An Agent Systems &amp; Data Platforms portfolio, staged as a grimoire and a git log.</sub>
</p>

---

**Pipelines and agents that have to prove it.** Chris has worked exclusively through AI agents since December 2025. The portfolio shows what he asked them to do, what they found and how he decided whether to trust a result.

The three links under the hero take different routes into that story. Evergreen shows how a Codex audit caught a leak in the benchmark. Weekly review follows a number from the warehouse to a slide deck. Herdr World shows how Chris finds sessions waiting for a decision.

A separate feature covers the earlier MTGBAN business. The Magic card, git-log résumé and walkable workshop give the site its own voice.

![After hours with the wizard card and three featured stories](.github/screenshot-hero.png)

[Verification record](docs/portfolio-verification.md) · [Performance](PERFORMANCE.md) · [Writing audit](docs/writing-audit.md)

## Quick start

Use Node 22.12+ for local development. Run from the repository root.

```sh
npm ci
npm run dev
```

Open the URL printed by Vite. For a production check, install the browsers once per Playwright version and run the verification suite.

```sh
npx playwright install --only-shell chromium firefox webkit
ALL_BROWSERS=1 npm run verify
```

| Command | Scope |
|---|---|
| `npm test` | Node tests |
| `npm run lint` | ESLint |
| `npm run build` | Source checks, server and client bundles, published HTML and social cards, output checks and asset budgets |
| `npm run preview` | Serve the existing build locally |
| `npm run test:e2e` | Exercise the build in Chromium by default, adding Firefox and WebKit under CI or with `ALL_BROWSERS=1` |
| `npm run measure` | Sample the local mobile and desktop page in Chromium |
| `npm run verify` | Combined lint, tests, build, browser suite and measurements |

Stop any standalone preview on port 4173 before the browser tests. The suite starts its own server. Local preview cannot confirm Netlify redirects, contact delivery or field performance.

## How it works

React renders the homepage and work pages during the build. Every project has a permanent `/work/<id>/` address even when opened inline. The writing archive lives at `/#writing`, with individual Markdown articles published at `/writing/<slug>/`. The build also produces a sitemap and error pages.

The three documents that govern the rest are worth reading before changing anything visual:

| Doc | What it owns |
|---|---|
| [`DESIGN.md`](DESIGN.md) | The visual system — palette, type scale, motion rules, the Do/Don't list |
| [`PRODUCT.md`](PRODUCT.md) | Who the site is for, and the anti-references it refuses to become |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Rendering, publishing recipes, checks and failure recovery |

## The room

Behind the page stands a 3D room, a rotunda drawn in plain three.js. It has a station for each
section, the git log as a helical gallery climbing the wall, and the card at its centre under an
open oculus. The page's own controls drive it: turn the card, open a project, switch the resume
to Education, pick a writing topic, and the room answers. The Office hours / After hours switch
turns it from night to day. An opt-in walk mode lets you walk the room in first person and open
a station's section as a panel docked over the room.

The page is still the product. The room loads separately on eligible devices. A narrow screen, coarse pointer or reduced-motion preference can get a still instead. Forced colors or unavailable WebGL leave just the page. See [room eligibility](src/world/eligibility.js).

How it is put together, and how to add a station, re-render the stills or check the budgets:
[`src/world/README.md`](src/world/README.md). The props modelled in Blender:
[`world-models/README.md`](world-models/README.md).
