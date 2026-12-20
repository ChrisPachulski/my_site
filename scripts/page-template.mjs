export function escapeHtml(s = '') {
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

// Every content-bearing replacement below passes a function, not a string:
// String.replace expands `$&`, `$'` etc. in a replacement string, and escaped
// code like `$&#39;` would otherwise splice the matched tag into the page.
export function injectMeta(template, meta) {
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
  replaceOrInsert(/<meta\s+property="og:type"[^>]*>/i,        `<meta property="og:type" content="${meta.type ?? 'article'}" />`);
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

  // An omitted value keeps the homepage Person. Null explicitly removes it.
  const ldRe = /<script\s+type="application\/ld\+json">[\s\S]*?<\/script>/;
  if (meta.jsonLd === null) html = html.replace(ldRe, '');
  if (meta.jsonLd) {
    const articleLd = `<script type="application/ld+json">\n${JSON.stringify(meta.jsonLd, null, 2).replaceAll('<', '\\u003c')}\n</script>`;
    if (ldRe.test(html)) html = html.replace(ldRe, () => articleLd);
    else html = html.replace('</head>', () => `    ${articleLd}\n  </head>`);
  }

  return html;
}

export function injectRoot(template, innerHtml, home = false) {
  const root = /<div\s+id="root"><\/div>/;
  if (!root.test(template)) throw new Error('[prerender] missing empty #root in template');
  if (!innerHtml?.trim()) throw new Error('[prerender] empty render');
  return template.replace(root, () => `<div id="root"${home ? ' data-hydrate="home"' : ''}>${innerHtml}</div>`);
}
