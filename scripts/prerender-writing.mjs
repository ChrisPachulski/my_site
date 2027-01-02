import { promises as fs } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { marked } from 'marked';
import { publishedCopy } from '../src/lib/publishedCopy.js';
import { escapeHtml, injectMeta, injectRoot } from './page-template.mjs';
import { HERO, PROJECTS, ROLE } from '../src/content/site.js';
import { FLAGSHIPS } from '../src/content/flagships.js';
import { CATALOG, UNLISTED } from '../src/lib/catalog.js';
import { relatedPosts } from '../src/lib/related.js';
import { MIN_SECTIONS, isTimed, minutesOf, sectionsOf } from '../src/lib/toc.js';
import { filmsOf } from '../src/content/films.js';
import { renderOgCards, splitPivot } from './render-og.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname  = path.dirname(__filename);
const ROOT       = path.resolve(__dirname, '..');
const CONTENT    = path.join(ROOT, 'src', 'content', 'blog');

const SITE_URL = 'https://chrispachulski.com';

// Netlify serves each prerendered article at /writing/<slug>/ and 301s the
// slashless form, so every emitted URL uses the trailing slash.
const work = [...FLAGSHIPS, ...PROJECTS];
const workPath = (id) => `/work/${id}/`;
const postPath = (slug) => `/writing/${slug}/`;

function parseFrontmatter(raw) {
  const m = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
  if (!m) return { frontmatter: {}, body: raw };
  const fm = {};
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$/);
    if (!kv) continue;
    let v = kv[2].trim();
    if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) {
      v = v.slice(1, -1);
    }
    fm[kv[1]] = v;
  }
  return { frontmatter: fm, body: m[2] };
}

// Plain text of marked tokens: keeps literal characters (`snake_case`, `sh\*t`)
// that regex stripping mangled, and drops images and raw HTML.
function plainText(tokens = []) {
  let out = '';
  for (const t of tokens) {
    if (t.type === 'image' || t.type === 'html') continue;
    if (t.items) out += ` ${t.items.map(i => plainText(i.tokens)).join(' ')} `;
    else if (t.tokens) out += plainText(t.tokens);
    else out += t.text ?? '';
  }
  return out;
}

const PROSE_BLOCKS = new Set(['paragraph', 'blockquote', 'list']);

function deriveExcerpt(body) {
  if (!body) return '';
  const blocks = marked.lexer(body)
    .filter(t => PROSE_BLOCKS.has(t.type))
    .map(t => plainText([t]).replace(/\s+/g, ' ').trim());
  const flat = blocks.find(b => b.length > 80) || blocks.join(' ');
  if (flat.length <= 180) return flat;
  // Cut at the last word boundary, never mid-word.
  const cut = flat.slice(0, 180);
  return cut.slice(0, cut.lastIndexOf(' ')).replace(/[\s,;:.\-–—]+$/, '') + '…';
}

// Reading time at 230 wpm over every word of the body, code included, image
// syntax excluded. The catalog's `read` is checked against this at build.
export function readMinutes(body) {
  const words = body.replace(/!\[[^\]]*\]\([^)]*\)/g, ' ').split(/\s+/).filter(Boolean).length;
  return Math.max(1, Math.round(words / 230));
}

function italicTitle(title, pivot) {
  const [lead, em, tail] = splitPivot(title, pivot);
  return `${escapeHtml(lead)}${em ? `<em>${escapeHtml(em)}</em>` : ''}${escapeHtml(tail)}`;
}

// The contents rail Article.jsx draws beside a long post. Without JavaScript
// its links still jump; only the marking of the current section and the
// minutes left need JS.
function contentsHtml(sections, timed) {
  if (sections.length < MIN_SECTIONS) return '';
  const min = (s) => (timed ? `<span class="article-toc-min mono">${minutesOf(s.words)}</span>` : '');
  const items = sections.map(s => `<li><a href="#${s.id}"><span class="article-toc-text">${escapeHtml(s.text)}</span>${min(s)}</a></li>`).join('');
  return `
    <nav class="article-toc" aria-labelledby="article-toc-label">
      <div id="article-toc-label" class="article-toc-label mono">Contents</div>
      <ol class="article-toc-list">${items}</ol>
    </nav>`;
}

// Keep reading, as Article.jsx draws it beside the text.
function keepReadingHtml(post) {
  const posts = relatedPosts(post);
  if (!posts.length) return '';
  const items = posts.map(p => `<li><a href="${postPath(p.slug)}" class="article-more-link"><span class="article-more-title">${escapeHtml(p.title)}</span><span class="article-more-meta mono">${escapeHtml(p.date)} · ${escapeHtml(p.read)}</span></a></li>`).join('');
  return `
    <aside class="article-more" aria-labelledby="article-more-label">
      <div id="article-more-label" class="article-more-label mono">Keep reading</div>
      <ul class="article-more-list">${items}</ul>
    </aside>`;
}

// The films Films.jsx shows at the top. Without JavaScript the first has the browser's own controls and the rest are links.
function filmsHtml(post) {
  const [first, ...more] = filmsOf(post.slug);
  if (!first) return '';
  const row = more.map(f => `<li><a href="${f.src}" class="films-pick"><img src="${f.small}" alt="" width="480" height="270" loading="lazy" decoding="async"><span class="films-pick-title">${escapeHtml(f.title)}</span><span class="films-length mono">${f.length}</span></a></li>`).join('');
  return `
      <section class="films${more.length ? ' films--row' : ''}" aria-label="${more.length ? 'Films of herdr-world' : 'Film'}">
        <div class="films-player"><video src="${first.src}" poster="${first.still}" controls playsinline preload="none" aria-label="${escapeHtml(first.title)}, ${first.length}"></video></div>${row ? `
        <ol class="films-row">${row}</ol>` : ''}
      </section>`;
}

function articleHtml(post, bodyHtml, sections = []) {
  const i = CATALOG.findIndex(p => p.slug === post.slug);
  const prev = i < 0 ? null : CATALOG[i + 1];
  const next = i < 0 ? null : CATALOG[i - 1];
  const adjacent = `
    <div class="article-adjacent">
      ${prev ? `<a href="${postPath(prev.slug)}" class="article-adj"><span class="article-adj-label mono">Older</span><span class="article-adj-title">${escapeHtml(prev.title)}</span></a>` : ''}
      ${next ? `<a href="${postPath(next.slug)}" class="article-adj article-adj-next"><span class="article-adj-label mono">Newer</span><span class="article-adj-title">${escapeHtml(next.title)}</span></a>` : ''}
    </div>`;
  return `
<main class="article-shell" data-screen-label="Field Notes">
  <article class="article-doc article-doc--page${sections.length >= MIN_SECTIONS ? ' has-toc' : ''}">
    <header class="article-head">
      <a href="/#writing" class="article-back mono"><span class="back-arrow" aria-hidden="true">←</span> writing</a>
      <div class="article-eyebrow mono">Field Notes</div>
      <h1 id="article-title" class="article-title">${italicTitle(post.title, post.pivot)}</h1>
      <div class="article-meta">
        <span class="article-chip mono">${escapeHtml(post.date)}</span>
        <span class="article-chip mono">${escapeHtml(post.read)}</span>
        <span class="article-chip mono">${escapeHtml(post.cats)}</span>
      </div>${filmsHtml(post)}
    </header>${contentsHtml(sections, isTimed(post))}
    <div class="article-content">${bodyHtml}</div>${keepReadingHtml(post)}
    <footer class="article-foot">
      <a href="/#writing" class="article-foot-back mono"><span aria-hidden="true">←</span> all field notes</a>
      ${adjacent}
    </footer>
  </article>
</main>`;
}

function notFoundHtml(featured, writing = true) {
  const rows = featured.map(p => `
    <a href="${postPath(p.slug)}" class="notfound-row">
      <span class="notfound-meta mono">${escapeHtml(p.date)} · ${escapeHtml(p.read)}</span>
      <span class="notfound-title">${escapeHtml(p.title)}</span>
      <span class="notfound-arrow" aria-hidden="true">→</span>
    </a>`).join('');
  return `
<main class="article-shell" data-screen-label="Not Found">
  <article class="article-doc article-doc--page article-doc--notfound">
    <header class="article-head">
      <a href="/#writing" class="article-back mono"><span class="back-arrow" aria-hidden="true">←</span> writing</a>
      <div class="article-eyebrow mono">404</div>
      <h1 class="article-title">No such <em>${writing ? 'field note' : 'page'}.</em></h1>
      <p class="article-lede dim">Try one of these field notes or <a href="/">return home</a>.</p>
    </header>
    <div class="notfound-suggest">${rows}</div>
  </article>
</main>`;
}

function buildSitemap(slugs) {
  // No <lastmod>: nothing records when a post was last edited, and a made-up
  // date is worse than none.
  const urls = [
    `<url><loc>${SITE_URL}/</loc><changefreq>monthly</changefreq><priority>1.0</priority></url>`,
    ...work.map(w => `<url><loc>${SITE_URL}${workPath(w.id)}</loc></url>`),
    ...slugs.map(s =>
      `<url><loc>${SITE_URL}${postPath(s.slug)}</loc><changefreq>yearly</changefreq><priority>0.7</priority></url>`
    ),
  ];
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join('\n')}\n</urlset>\n`;
}

async function loadPosts(entries) {
  const out = [];
  for (const c of entries) {
    const file = path.join(CONTENT, `${c.fileSlug}.md`);
    const raw = await fs.readFile(file, 'utf8');
    const { frontmatter, body } = parseFrontmatter(raw);
    if (!body.trim()) throw new Error(`[prerender] empty markdown for ${c.fileSlug}`);
    const minutes = readMinutes(body);
    if (c.read !== `${minutes} min`) {
      throw new Error(`[prerender] ${c.slug}: catalog read '${c.read}' but the body reads in ${minutes} min; update src/lib/catalog.js`);
    }
    const published = frontmatter.date?.match(/^\d{4}-\d{2}-\d{2}/)?.[0];
    if (!published) throw new Error(`[prerender] missing publication date for ${c.fileSlug}`);
    out.push({
      ...c,
      excerpt: (frontmatter.excerpt || deriveExcerpt(body)).replaceAll('\u2014', '-'),
      published,
      body: publishedCopy(body),
    });
  }
  return out;
}

async function writeFileEnsured(filepath, contents) {
  await fs.mkdir(path.dirname(filepath), { recursive: true });
  await fs.writeFile(filepath, contents);
}

export function writingPrerender() {
  let isSsrBuild = false;
  return {
    name: 'writing-prerender',
    apply: 'build',
    configResolved(config) {
      // The SSR pass (`vite build --ssr`) only produces the server bundle that
      // this plugin consumes; it has no dist/index.html to prerender.
      isSsrBuild = !!config.build?.ssr;
    },
    async closeBundle() {
      if (isSsrBuild) return;
      const dist = path.resolve(ROOT, 'dist');
      const indexPath = path.join(dist, 'index.html');
      const template = await fs.readFile(indexPath, 'utf8');
      const ssrEntry = pathToFileURL(path.join(ROOT, 'dist-ssr', 'entry-server.js')).href;
      const { render, renderWork } = await import(ssrEntry);
      const posts = await loadPosts(CATALOG);
      const unlisted = (await loadPosts(UNLISTED)).map(p => ({ ...p, unlisted: true }));
      const pages = [...posts, ...unlisted];

      // OG cards first, written to dist/og/<slug>.png
      const ogDir = path.join(dist, 'og');
      await fs.mkdir(ogDir, { recursive: true });
      const headline = HERO.headline.map(line => (line.before + (line.pivot ?? '') + (line.after ?? '')).trim()).join(' ');
      const cards = [
        { slug: 'home', title: headline, pivot: 'agents', label: 'Chris Pachulski', cats: ROLE },
        ...pages,
        ...work.map(({ id, title }) => ({ slug: `work-${id}`, title, label: 'Case study', cats: ROLE })),
      ];
      if (new Set(cards.map(card => card.slug)).size !== cards.length) {
        throw new Error('[prerender] duplicate social card path');
      }
      await renderOgCards(cards, ogDir);

      for (const story of work) {
        const { id, title, desc: description } = story;
        const url = SITE_URL + workPath(id);
        const image = `${SITE_URL}/og/work-${id}.png`;
        const meta = {
          title: `${title} · Chris Pachulski`, description, url, image,
          jsonLd: {
            '@context': 'https://schema.org', '@type': 'CreativeWork',
            name: title, description, url, image,
            author: { '@type': 'Person', name: 'Chris Pachulski', url: SITE_URL },
          },
        };
        const html = injectRoot(injectMeta(template, meta), renderWork(id));
        await writeFileEnsured(path.join(dist, 'work', id, 'index.html'), html);
      }

      // Per-post HTML. Unlisted pages carry Article JSON-LD only when the
      // catalog names their author; otherwise it would credit Chris with text
      // he may not have written.
      for (const post of pages) {
        const author = post.author || 'Chris Pachulski';
        const url = `${SITE_URL}${postPath(post.slug)}`;
        const description = post.excerpt;
        const ogImage = `${SITE_URL}/og/${post.slug}.png`;

        const meta = {
          title: `${post.title} · ${author}`,
          author,
          description,
          url,
          image: ogImage,
          noindex: post.unlisted,
          jsonLd: post.unlisted && !post.author ? null : {
            '@context': 'https://schema.org',
            '@type': 'Article',
            headline: post.title,
            description,
            url,
            datePublished: post.published,
            image: ogImage,
            author: post.author
              ? { '@type': 'Person', name: post.author }
              : { '@type': 'Person', name: author, url: SITE_URL },
            ...(post.source && { isBasedOn: post.source }),
            publisher: {
              '@type': 'Person',
              name: 'Chris Pachulski',
              url: SITE_URL,
            },
            mainEntityOfPage: { '@type': 'WebPage', '@id': url },
          },
        };

        const bodySource = post.body.replace(/^[\s\n]*#\s+[^\n]+\n+/, '');
        // Same scroll wrapper and lazy images Article.jsx renders, so the
        // prerendered first paint matches the hydrated page.
        // Each h2 takes the id the contents rail links to. marked numbers its
        // h2s in the same order sectionsOf reads them; if the counts differ (a
        // setext heading, say), the page goes without ids and without the rail.
        let sections = sectionsOf(bodySource);
        let bodyHtml = marked.parse(bodySource, { mangle: false, headerIds: false });
        if ((bodyHtml.match(/<h2>/g) || []).length === sections.length) {
          let n = 0;
          bodyHtml = bodyHtml.replace(/<h2>/g, () => `<h2 id="${sections[n++].id}">`);
        } else {
          sections = [];
        }
        bodyHtml = bodyHtml
          .replace(/<table>/g, '<div class="table-scroll" tabindex="0"><table>')
          .replace(/<\/table>/g, '</table></div>')
          .replace(/<pre>/g, '<pre tabindex="0">')
          .replace(/<img /g, '<img loading="lazy" decoding="async" ');
        const inner = articleHtml(post, bodyHtml, sections);
        const html = injectRoot(injectMeta(template, meta), inner);
        await writeFileEnsured(path.join(dist, 'writing', post.slug, 'index.html'), html);
      }

      // 404 page
      const featured = posts.slice(0, 3);
      const nfMeta = {
        title: 'No such field note · Chris Pachulski',
        type: 'website',
        description: 'That writing slug does not match any published field note.',
        url: null,
        image: `${SITE_URL}/hero-portrait.jpg`,
        imageWidth: 336,
        imageHeight: 508,
        noindex: true,
        jsonLd: null,
      };
      const nfHtml = injectRoot(injectMeta(template, nfMeta), notFoundHtml(featured));
      await writeFileEnsured(path.join(dist, 'writing', '_not-found', 'index.html'), nfHtml);

      const missing = injectMeta(template, {
        ...nfMeta,
        title: 'Not Found · Chris Pachulski',
        description: 'That page could not be found. Browse the portfolio or read a field note.',
      });
      await fs.writeFile(path.join(dist, '404.html'), injectRoot(missing, notFoundHtml(featured, false)));

      // Sitemap
      await fs.writeFile(path.join(dist, 'sitemap.xml'), buildSitemap(posts));

      // Only home hydrates in place. The other entries keep their static
      // content visible while the client prepares the requested route.
      const home = template.replace('content="Chris Pachulski portfolio"', () => 'content="' + escapeHtml(headline) + '"');
      await fs.writeFile(indexPath, injectRoot(home, render(), true));
      console.log(`[prerender] wrote home, ${work.length} case studies, ${posts.length} articles, ${unlisted.length} unlisted, ${cards.length} cards, 404s and sitemap`);
    },
  };
}
