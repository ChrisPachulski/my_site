# Architecture

The browser, build scripts and room read the same plain JavaScript content. The public identity of a project is its `id`. Its headline can change without breaking an old link or a station in the room.

## Rendering and navigation

| Entry | Published HTML | Client behavior |
|---|---|---|
| `/` | `src/entry-server.jsx` renders the home tree | `src/main.jsx` hydrates `data-hydrate="home"` in place |
| `/work/<id>/` | `renderWork(id)` renders the open project or standalone story | React mounts with the route from the URL. The project list scrolls to the selected card |
| `/writing/<slug>/` | Article text, metadata and recommendations | The client loads the Markdown chunk before replacing the article. On a chunk failure the published article stays visible |
| Missing path | Generated writing or general error page | `NotFound.jsx` uses the address to suggest articles |

`src/lib/router.js` parses paths and listens for history traversal. The server passes an initial path. The browser reads the location and history state. Navigation pushes an entry by default and replaces it when requested. Article overlays use `flowMode` and keep the originating project in `backgroundId`. The projects component in `src/components/work/Projects.jsx` owns filtering and transitions. Walk mode keeps a separate selection while `#walk` owns the address.

`src/App.jsx` composes the routes. `src/app/` owns navigation, article overlays, section tracking, display mode and metadata. On navigation, `useRouteMetadata.js` updates the title and copies the new page’s published tags. Verify metadata against a production build. The Vite dev server can return the same template for multiple routes.

`src/styles.css` orders the base styles, feature sheets, themes and responsive overrides in `src/styles/`. Check both registers after changing the cascade. The optional room and Vite’s first-paint probe share the conditions in `src/world/eligibility.js`. The page must remain usable if the room fails to load. See the [room guide](src/world/README.md) for lifecycle and station details.

## Publishing an article

1. Add `src/content/blog/<fileSlug>.md` with frontmatter starting on the first line. Include the title and actual publication date in ISO format. Include a nonempty body.
2. Add a record to `CATALOG` in `src/lib/catalog.js`. Set `fileSlug` without the extension, a unique lowercase hyphenated `slug`, `cats` with the primary topic first, `title`, month and year in `date`, and `read` such as `4 min`. Optional fields include the italic `pivot`, author and original source. Preserve credit when republishing.
3. Order newest first. `getAdjacent` treats index + 1 as older and index − 1 as newer. Ends and unknown slugs yield null neighbors. For an intentionally unlisted page use `UNLISTED`. These pages are public by direct URL but excluded from the main list and sitemap and marked noindex.
4. For a featured change, edit `FEATURED_SLUGS` in `src/content/site.js` and the matching ordered map in `src/components/writing/Writing.jsx`. Recommendations live in `src/content/reading.js`. Record editorial changes in the [archive audit](docs/writing-audit.md).
5. Run `npm run verify`. A read-time mismatch reports the computed minutes. Update the catalog and rerun. Inspect the saved HTML with JavaScript off, the article reader with it on and the share image under `dist/og/`.

`src/lib/blog.js` copies each listed record into `POSTS`. `getPost` searches both collections by public slug then file slug, returning null on a miss. Only use public slugs in links. `loadPostBody` accepts a slug or record, returns an empty string for an unknown post, strips frontmatter and caches successful bodies. Missing modules and empty bodies reject. A failed request can be retried.

The browser and build use `src/lib/publishedCopy.js` for article punctuation. It preserves the original Markdown files and literal examples. The distribution check inspects the published prose, accessible names and metadata.

## Publishing work and evidence

- For personal projects use `src/content/projects.js`. Copy a record and assign a permanent lowercase hyphenated ID. Include title, tag, description (`desc`), category, stack, applicable links, metrics, challenge, ownership, decision, solution, result and limitations. Explain who directed the work, which tasks the agents performed and what the evidence establishes.
- Supply `cover` and its `-card.webp` variant in `public/img/projects/covers/`. Add real captures with `src`, dimensions, `alt` and `caption` under `shots`. Mark diagrams explicitly. Keep capture provenance in the local-only `proof-manifests/` directory. Registered claims must point to tracked sources or be marked author-reported.
- The current exhibit holds ten projects and up to nine shots per project. To add an eleventh, extend the station layout and check the physical fit before raising `LIMITS.hang` in `src/world/content.js`. Retain old public addresses. Standalone professional stories in `src/content/flagships.js` share the work URL space without taking a rack slot.
- Reuse `src/content/claims.js` for shared figures. Store a value, unit, period, destination and local source or `author-reported`. Check the source manually. A file can exist without substantiating the claim. Keep private employer data out of the repository.
- Run `npm run verify`. Check direct entry, refresh, Back, the gallery, the room and the corresponding `dist/og/work-<id>.png`.

## Keeping the CV and images current

The seven employment entries populate the job log and the first page of the CV. The co-founded venture has its own feature and a separate page-two entry. The two CV links use `public/cv/Chris_Pachulski_Agent_Systems.pdf`. Run `node scripts/render-resume.mjs` with Playwright Chromium after changes to experience, education, claims or contact details. The generator checks footer clearance. Inspect both pages and the public links before release. The original PDF and DOCX remain available for earlier links.

For large screenshots, the optional `preview` field identifies a 1200 px wide WebP derived from the same image. The first four Herdr previews were generated with `cwebp -resize 1200 0 -q 78 source.webp -o preview.webp`. Refresh both files together. The room uses the preview when available, the gallery uses responsive sources, and the dialog loads the full capture. Run `node scripts/render-world-stills.mjs` after changing the room or its inscriptions.

See [performance measurements and live-room checks](PERFORMANCE.md) for verification outside the default suite.

## Build, verification and recovery

`npm run build` checks content and room constraints, then generates the server bundle and client assets. The Vite plugin in `scripts/prerender-writing.mjs` reads the client template and imports the server bundle. `scripts/page-template.mjs` supplies shared HTML helpers. `scripts/render-og.mjs` writes 1200×630 PNGs using bundled fonts with system fonts disabled. Review long titles and unusual glyphs visually. Generated files belong in `dist/` and `dist-ssr/`.

`scripts/check-dist.mjs` checks published output, including internal references, previews and sitemap membership. `scripts/check-budgets.mjs` checks gzip sizes for homepage entry assets. `npm run measure` samples local browser requests, including mobile transfer and 3D eligibility. These checks cannot measure production visitor latency. Test keyboard traversal, dialog dismissal, focus restoration, 200% zoom, reduced motion and VoiceOver manually alongside browser automation.

`netlify.toml` defines the build and publish directory. `public/_redirects` routes section indexes to home anchors and requests 404 responses for missing files. Check actual response codes on a deployment preview, including a known article and project and unknown paths under both prefixes. Verify the direct email fallback without sending test messages to a real inbox.

If a build fails, work from the first failing check, correct the source and rerun the full verification command. Never publish a partially generated directory. For a live regression, identify the last verified deploy and record the failing URL and release. The release owner can restore the previous deploy, recheck those paths and validate a corrected preview before publishing again.

## Production portfolio media

Netlify runs `scripts/prepare-portfolio.mjs` before the production build. The live portfolio supplies the reviewed feature manifest and its two screenshots. The pinned digest in `scripts/portfolio-integrity.mjs` covers the manifest, which in turn pins both images. The distribution check verifies the images and their references in the prerendered case study. A failed check must leave the previous deployment in place. Keep the production-only content out of Git. Preview and local builds use the public project data.
