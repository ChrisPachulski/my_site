# Portfolio verification · 19 December 2026

This record covers the uncommitted changes against 82e040e and the local production build. It does not establish live deployment behavior. Node 26.5.1 and npm 11.17.0 ran locally on macOS. Netlify and GitHub Actions are configured for Node 22. The CI job has not run on GitHub.

## Reproduction

After installing dependencies and the browsers as described in the [README](../README.md), run `ALL_BROWSERS=1 npm run verify`. Run `npm run test:e2e -- --repeat-each=10 --workers=4` for the Chromium stability check. The release-only live room and Lighthouse procedures are in [PERFORMANCE.md](../PERFORMANCE.md).

| Check | Local observation |
| --- | --- |
| Dependency installation | A separate temporary copy passed npm ci and verification before reconciliation. The reconciled build used the installed dependencies. |
| Unit and publishing tests | 16 passed, including deliberately absent sources, images, claims, duplicate IDs and broken output |
| Build | 12 work pages, 60 listed and two unlisted articles, homepage and two error pages. 75 social previews generated |
| Link check | 3,528 internal references in 77 HTML files, including repeated references. External destinations excluded |
| Browser suite | 47 passed, comprising 15 journeys in each of Chromium, Firefox and WebKit plus two Chromium axe scans. Four duplicate scans skipped by design |
| Stability | 17 Chromium tests run ten times, 170 passed before the final timeline label adjustment. The full cross-browser suite passed again afterward. |
| Accessibility | No serious or critical axe findings on the homepage in either theme. The earlier 24 individual region scans predate the latest layout changes |
| Layout | Checked the [1709 × 970 desktop](../.github/screenshot-hero.png) with and without a live workshop, the [career graph](../.github/screenshot-career.png) and the [390 × 844 phone](../.github/screenshot-mobile.png). At 1709 px the introduction is 20 px or larger. The 320 px homepage check also passed. |
| Live room | Two keyboard entries and exits. Escape releases mouse look before exiting. Canvas count stayed at two. Simulated persistent context loss released the split column and left the primary actions available |
| CV | Two pages rendered with local fonts. Compared with the original PDF, inspected both page previews and checked separate placement of employment and venture text |
| Content | [Individual editorial decisions](writing-audit.md) for 60 posts, with 12 shared claims in the [register](../src/content/claims.js). Existing screenshots, posts and author reports establish the source of the copy |

## Reconciliation with 82e040e

The original tracked image files remain unchanged. Tests cover the Herdr image paths and dimensions, the desktop handbook demo, the Recask cover and retired first-run image, the Emerald samples and the career graph. Arizona Beverages returns to the employment timeline. The former venture stays in a separate feature and on the second CV page. The overlap bracket shows the duration without repeating the contract dates.

The two-page résumé uses the original PDF as its factual baseline. Reviewed the introduction, job history, selected projects, venture, education and writing, and tools using chris-style and Humanizer. Checked the generated page text against the separation requirements. The site copy check leaves literal code examples untouched.

## Interpretation and outstanding checks

Chris described the preceding 12 months as exclusively agentic. The copy dates that change to December 2025. The portfolio credits the Codex audit for discovering the benchmark leak. The Wizards story labels its illustrative reconciliation as hypothetical. MTGBAN revenue and subscriber counts are co-founder reports. The checks cannot independently establish employment history, private business results, or the accuracy of every underlying experiment. The writing triage covered metadata, openings, structure and follow-ups. Original articles retain their historical voices.

The contact browser test intercepts submissions. Delivery, HTTP status codes on Netlify, public social previews, field interaction latency, VoiceOver and long-running GPU memory behavior still need separate checks. A narrow viewport is not a manual zoom test. Automated scans alone cannot certify accessibility.

## Reader exercise

No reader study was conducted. Give each participant 90 seconds with the site. Include hiring leads, prospective clients and technical peers. Avoid coaching participants on the desired answers. Close the site and record what they recall in their own words.

1. What does Chris do?
2. What did Chris direct personally, and which work did the agents do?
3. Which accomplishment can you recall and what supported it?
4. What distinguishes his approach?
5. What problem would you bring him?
6. How would you get in touch?

The proposed threshold is five answers out of six including a supported accomplishment, achieved by at least 80% of readers. Record sample size and results by audience before drawing a conclusion.
