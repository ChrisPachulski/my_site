import { promises as fs } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { marked } from 'marked';
import { CATALOG, UNLISTED } from '../src/lib/catalog.js';
import { relatedPosts } from '../src/lib/related.js';
import { MIN_SECTIONS, isTimed, minutesOf, sectionsOf } from '../src/lib/toc.js';
import { renderOgCards, splitPivot } from './render-og.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname  = path.dirname(__filename);
const ROOT       = path.resolve(__dirname, '..');
const CONTENT    = path.join(ROOT, 'src', 'content', 'blog');

const SITE_URL = 'https://chrispachulski.com';

// Netlify serves each prerendered article at /writing/<slug>/ and 301s the
// slashless form, so every emitted URL uses the trailing slash.
const postPath = (slug) => `/writing/${slug}/`;

function escapeHtml(s = '') {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function escapeAttr(s = '') {
  return escapeHtml(s).replace(/\n/g, ' ');
}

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

function dateToISO(s) {
  // Fallback for posts without a frontmatter date: "Mar 2024" -> "2024-03-15"
  // (mid-month, since the catalog only knows the month).
  const months = { Jan:'01', Feb:'02', Mar:'03', Apr:'04', May:'05', Jun:'06', Jul:'07', Aug:'08', Sep:'09', Oct:'10', Nov:'11', Dec:'12' };
  const m = String(s).match(/^([A-Za-z]+)\s+(\d{4})$/);
  if (!m) return new Date().toISOString().slice(0, 10);
  return `${m[2]}-${months[m[1]] || '01'}-15`;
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
      </div>
    </header>${contentsHtml(sections, isTimed(post))}
    <div class="article-content">${bodyHtml}</div>${keepReadingHtml(post)}
    <footer class="article-foot">
      <a href="/#writing" class="article-foot-back mono"><span aria-hidden="true">←</span> all field notes</a>
      ${adjacent}
    </footer>
  </article>
</main>`;
}

function homePageHtml(posts) {
  // Static SEO body for the homepage. React's createRoot().render() replaces
  // #root children on mount, so users never see this — but Googlebot reads
  // it as the initial HTML response, which is what fixes "empty SPA shell"
  // indexing. Copy mirrors what the live React UI shows; no cloaking.
  const writingItems = posts.map(p =>
    `<li><a href="${postPath(p.slug)}">${escapeHtml(p.title)}</a> <span class="prerender-meta">${escapeHtml(p.date)} · ${escapeHtml(p.read)} · ${escapeHtml(p.cats)}</span></li>`
  ).join('\n        ');

  return `
<main class="prerender-home" data-prerender="home">
  <header class="prerender-hero">
    <p class="prerender-eyebrow">Agent Systems · Data Platforms</p>
    <h1>Chris Pachulski</h1>
    <p class="prerender-lede">
      I'm Chris Pachulski. Seven years building production data platforms across five
      industries, plus MTGBAN, the Magic: The Gathering arbitrage engine I co-founded.
      Now I build agent systems, eval benchmarks, and the verification gates they have
      to pass: a coding loop that can't merge its own PRs, a doc judge benchmarked on
      2,100 pairs, and a validator built to break every result before a person signs off.
      By day I'm a Senior Economic Analyst at Wizards of the Coast.
    </p>
    <p class="prerender-links">
      <a href="mailto:pachun95@gmail.com">pachun95@gmail.com</a> ·
      <a href="https://github.com/ChrisPachulski" rel="me">GitHub</a> ·
      <a href="https://www.linkedin.com/in/chris-pachulski/" rel="me">LinkedIn</a>
    </p>
  </header>
  <section id="portfolio-static">
    <h2>Case studies</h2>
    <p>A curated list of the work I'd show you over coffee. Agent orchestration,
    LLM eval benchmarks, binary translation, and software I built on my own time and still run.</p>
  </section>
  <section id="resume-static">
    <h2>Seven years of shipping</h2>
    <p>Data platforms, pipelines, and internal tooling across ad-tech, consumer, gaming,
    and CPG: Ad.Net, Mozilla, SPINS, Providencia, and Wizards of the Coast.
    Pipelines, warehouses, MCP servers, and tie-outs to the published numbers, in SQL, Python and R on Snowflake, Databricks and BigQuery.</p>
  </section>
  <section id="writing-static">
    <h2>Field notes from the warehouse</h2>
    <p>${posts.length} posts on agent systems, LLM evals, Python, SQL, R, and
    production data platforms.</p>
    <ul class="prerender-writing-list">
        ${writingItems}
    </ul>
  </section>
  <section id="contact-static">
    <h2>Let's go.</h2>
    <p>Hiring for Staff agent systems, AI tooling, or data platform work? Building agents
    into a data or engineering org and want the verification gates built first? I answer every
    genuine email at <a href="mailto:pachun95@gmail.com">pachun95@gmail.com</a>.</p>
  </section>
</main>`;
}

function notFoundHtml(featured) {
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
      <h1 class="article-title">No such <em>field note.</em></h1>
      <p class="article-lede dim">Either it moved, the slug got rewritten, or it never existed in the first place. Try one of these instead.</p>
    </header>
    <div class="notfound-suggest">${rows}</div>
  </article>
</main>`;
}

// Every content-bearing replacement below passes a function, not a string:
// String.replace expands `$&`, `$'` etc. in a replacement string, and escaped
// code like `$&#39;` would otherwise splice the matched tag into the page.
function injectMeta(template, meta) {
  // Replace head meta + title; rewrite/insert canonical, og:url, og:title,
  // og:description, og:image, og:type, twitter:title, twitter:description,
  // twitter:image. Inject Article JSON-LD before </head>.
  let html = template;

  html = html.replace(/<title>[\s\S]*?<\/title>/, () => `<title>${escapeHtml(meta.title)}</title>`);
  html = html.replace(/<meta\s+name="description"[^>]*>/i, () => `<meta name="description" content="${escapeAttr(meta.description)}" />`);
  if (meta.author) html = html.replace(/<meta\s+name="author"[^>]*>/i, () => `<meta name="author" content="${escapeAttr(meta.author)}" />`);

  const replaceOrInsert = (re, replacement) => {
    if (re.test(html)) {
      html = html.replace(re, () => replacement);
    } else {
      html = html.replace('</head>', () => `    ${replacement}\n  </head>`);
    }
  };

  // No url (the 404 page) drops canonical and og:url instead of pointing them
  // at the template's homepage values.
  const setOrDrop = (re, tag) => (meta.url ? replaceOrInsert(re, tag) : (html = html.replace(re, '')));

  setOrDrop(/<link\s+rel="canonical"[^>]*>/i, `<link rel="canonical" href="${escapeAttr(meta.url)}" />`);
  if (meta.noindex) replaceOrInsert(/<meta\s+name="robots"[^>]*>/i, `<meta name="robots" content="noindex" />`);
  replaceOrInsert(/<meta\s+property="og:type"[^>]*>/i,        `<meta property="og:type" content="article" />`);
  replaceOrInsert(/<meta\s+property="og:title"[^>]*>/i,       `<meta property="og:title" content="${escapeAttr(meta.title)}" />`);
  replaceOrInsert(/<meta\s+property="og:description"[^>]*>/i, `<meta property="og:description" content="${escapeAttr(meta.description)}" />`);
  setOrDrop(/<meta\s+property="og:url"[^>]*>/i,               `<meta property="og:url" content="${escapeAttr(meta.url)}" />`);
  replaceOrInsert(/<meta\s+property="og:image"[^>]*>/i,       `<meta property="og:image" content="${escapeAttr(meta.image)}" />`);
  replaceOrInsert(/<meta\s+property="og:image:width"[^>]*>/i, `<meta property="og:image:width" content="${meta.imageWidth ?? 1200}" />`);
  replaceOrInsert(/<meta\s+property="og:image:height"[^>]*>/i,`<meta property="og:image:height" content="${meta.imageHeight ?? 630}" />`);
  replaceOrInsert(/<meta\s+property="og:image:alt"[^>]*>/i,   `<meta property="og:image:alt" content="${escapeAttr(meta.title)}" />`);

  replaceOrInsert(/<meta\s+name="twitter:title"[^>]*>/i,       `<meta name="twitter:title" content="${escapeAttr(meta.title)}" />`);
  replaceOrInsert(/<meta\s+name="twitter:description"[^>]*>/i, `<meta name="twitter:description" content="${escapeAttr(meta.description)}" />`);
  replaceOrInsert(/<meta\s+name="twitter:image"[^>]*>/i,       `<meta name="twitter:image" content="${escapeAttr(meta.image)}" />`);

  if (meta.jsonLd) {
    // Replace existing Person JSON-LD with article JSON-LD.
    const ldRe = /<script\s+type="application\/ld\+json">[\s\S]*?<\/script>/;
    const articleLd = `<script type="application/ld+json">\n${JSON.stringify(meta.jsonLd, null, 2)}\n</script>`;
    if (ldRe.test(html)) html = html.replace(ldRe, () => articleLd);
    else html = html.replace('</head>', () => `    ${articleLd}\n  </head>`);
  }

  return html;
}

function injectRoot(template, innerHtml) {
  return template.replace(/<div\s+id="root"><\/div>/, () => `<div id="root">${innerHtml}</div>`);
}

function buildSitemap(slugs) {
  // No <lastmod>: nothing records when a post was last edited, and a made-up
  // date is worse than none.
  const urls = [
    `<url><loc>${SITE_URL}/</loc><changefreq>monthly</changefreq><priority>1.0</priority></url>`,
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
    let raw = '';
    try {
      raw = await fs.readFile(file, 'utf8');
    } catch (err) {
      console.warn(`[prerender] missing markdown for ${c.fileSlug}, skipping`);
      continue;
    }
    const { frontmatter, body } = parseFrontmatter(raw);
    const minutes = readMinutes(body);
    if (c.read !== `${minutes} min`) {
      console.warn(`[prerender] ${c.slug}: catalog read '${c.read}' but the body reads in ${minutes} min; update src/lib/catalog.js`);
    }
    out.push({
      ...c,
      excerpt: frontmatter.excerpt || deriveExcerpt(body),
      published: frontmatter.date?.match(/^\d{4}-\d{2}-\d{2}/)?.[0] || dateToISO(c.date),
      body,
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
      let template;
      try {
        template = await fs.readFile(indexPath, 'utf8');
      } catch (err) {
        console.error('[prerender] dist/index.html not found; skipping');
        return;
      }

      const posts = await loadPosts(CATALOG);
      const unlisted = (await loadPosts(UNLISTED)).map(p => ({ ...p, unlisted: true }));
      const pages = [...posts, ...unlisted];

      // OG cards first — written to dist/og/<slug>.png
      const ogDir = path.join(dist, 'og');
      await fs.mkdir(ogDir, { recursive: true });
      try {
        await renderOgCards(pages.map(p => ({ slug: p.slug, title: p.title, pivot: p.pivot, date: p.date, read: p.read, cats: p.cats })), ogDir);
        console.log(`[prerender] wrote ${pages.length} OG cards to dist/og/`);
      } catch (err) {
        console.warn(`[prerender] OG card generation failed: ${err.message}`);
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
          title: `${post.title} — ${author}`,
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
        title: 'No such field note — Chris Pachulski',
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

      // Sitemap
      await fs.writeFile(path.join(dist, 'sitemap.xml'), buildSitemap(posts));

      // Homepage: server-render the real React app into #root and tag it for
      // in-place hydration, so the browser adopts this markup instead of wiping
      // #root and re-animating the hero. Falls back to the static SEO body if
      // the SSR bundle is missing. Must run last — earlier steps use the
      // unmodified template captured above.
      let homeInner;
      let homeMode = 'hydrated';
      try {
        const ssrEntry = pathToFileURL(path.join(ROOT, 'dist-ssr', 'entry-server.js')).href;
        const { render } = await import(ssrEntry);
        homeInner = render();
      } catch (err) {
        console.warn(`[prerender] SSR bundle unavailable (${err.message}); home falls back to static body`);
        homeInner = homePageHtml(posts);
        homeMode = 'static';
      }
      const rootTag = homeMode === 'hydrated'
        ? `<div id="root" data-hydrate="home">${homeInner}</div>`
        : `<div id="root">${homeInner}</div>`;
      const homeHtml = template.replace(/<div\s+id="root"><\/div>/, () => rootTag);
      await fs.writeFile(indexPath, homeHtml);

      console.log(`[prerender] wrote ${posts.length} article pages + ${unlisted.length} unlisted + 404 + sitemap + home (${homeMode})`);
    },
  };
}
