// Verify the files visitors actually receive, including no-JS text and social previews.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import process from 'node:process';
import { parse } from 'parse5';
import { ROOT, content, nonempty } from './check-content.mjs';
import { verifyFeature } from './portfolio-integrity.mjs';

const SITE = 'https://chrispachulski.com';

function* elements(node) {
  if (node.tagName) yield node;
  for (const child of node.childNodes ?? []) yield* elements(child);
}
function text(node) {
  return node?.value ?? (node?.childNodes ?? []).map(text).join('').trim();
}

export function checkDist(dist = join(ROOT, 'dist'), { listed, unlisted, projects, stories } = content, production = false) {
  const feature = production ? verifyFeature(dist, projects) : null;
  const reviewed = feature ? [feature.title, feature.challenge, ...feature.images.flatMap(i => [i.alt, i.caption])] : [];
  const pages = [
    { path: '/' },
    ...listed.map(p => ({ path: '/writing/' + p.slug + '/', card: p.slug })),
    ...unlisted.map(p => ({ path: '/writing/' + p.slug + '/', card: p.slug, hidden: true })),
    ...[...projects, ...stories].map(p => ({
      path: '/work/' + p.id + '/', card: 'work-' + p.id, detail: p.challenge ?? p.body,
    })),
    { path: '/404.html', hidden: true, missing: true },
    { path: '/writing/_not-found/', hidden: true, missing: true },
  ];
  const errors = [];
  const links = [];
  const ids = new Map();
  for (const page of pages) {
    const { path, hidden, missing, card } = page;
    const fail = message => errors.push(path + ': ' + message);
    const file = join(dist, path, path.endsWith('/') ? 'index.html' : '');
    if (!nonempty(file)) {
      fail('missing HTML');
      continue;
    }
    const meta = new Map();
    const canonicals = [];
    const anchors = new Set();
    ids.set(path, anchors);
    let title, root, article;
    for (const el of elements(parse(readFileSync(file, 'utf8')))) {
      const attrs = Object.fromEntries(el.attrs.map(a => [a.name, a.value]));
      // Check actual text and metadata, not scripts, CSS or quoted source code.
      const copy = [attrs.alt, attrs.title, attrs['aria-label'], attrs.content];
      if (!['code', 'pre', 'script', 'style'].includes(el.tagName)) {
        copy.push(...el.childNodes.filter(node => node.nodeName === '#text').map(node => node.value));
      }
      if (copy.some(value => value?.includes('\u2014'))) fail('em dash in published copy');
      if (copy.some(value => /\bCiv(?:ilization)?\s+(VII|7)\b/i.test(value ?? '')
          && !reviewed.some(line => value.includes(line)))) fail('unapproved title in public copy');
      if (attrs.id) anchors.add(attrs.id);
      if (attrs.id === 'root') {
        root = text(el);
        if (path === '/' && attrs['data-hydrate'] !== 'home') fail('missing hydration marker');
      }
      if (attrs.class?.split(/\s+/).includes('article-content')) article = text(el);
      if (el.tagName === 'title' && el.parentNode?.tagName === 'head') title = text(el);
      if (el.tagName === 'meta') meta.set(attrs.name || attrs.property, attrs.content);
      if (el.tagName === 'link' && attrs.rel === 'canonical') canonicals.push(attrs.href);
      for (const value of [attrs.href, attrs.src, attrs.poster]) {
        if (value) links.push([path, value]);
      }
    }
    if (!root || (!missing && path.startsWith('/writing/') && !article)) fail('empty prerendered content');
    if (path.startsWith('/work/') && (!page.detail || !root?.includes(page.detail))) {
      fail('missing case study in server-rendered content');
    }
    if (!title || !meta.get('description')?.trim()) fail('missing title or description');
    if (/\bnoindex\b/i.test(meta.get('robots')) !== Boolean(hidden)) fail('incorrect robots directive');
    if (missing ? canonicals.length : canonicals.length !== 1 || canonicals[0] !== SITE + path) fail('incorrect canonical');
    const image = meta.get('og:image');
    if (!image || image !== meta.get('twitter:image') || (card && image !== SITE + '/og/' + card + '.png')) {
      fail('missing or mismatched social card');
    } else links.push([path, image]);
  }
  let checked = 0;
  for (const [from, href] of links) {
    const url = new URL(href, SITE + from);
    if (url.origin !== SITE) continue;
    checked++;
    const path = decodeURIComponent(url.pathname);
    const route = path.endsWith('/') ? path : path + '/';
    if (!nonempty(join(dist, path)) && !nonempty(join(dist, route, 'index.html'))) {
      errors.push(from + ': missing target ' + href);
    } else if (url.hash && ids.has(route) && !ids.get(route).has(decodeURIComponent(url.hash.slice(1)))) {
      errors.push(from + ': missing anchor ' + href);
    }
  }
  const sitemap = readFileSync(join(dist, 'sitemap.xml'), 'utf8');
  const expected = new Set(pages.filter(p => !p.hidden).map(p => SITE + p.path));
  for (const [, url] of sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)) {
    if (!expected.delete(url)) errors.push('unexpected or duplicate sitemap URL: ' + url);
  }
  for (const url of expected) errors.push('missing sitemap URL: ' + url);
  if (errors.length) throw new Error([...new Set(errors)].join('\n'));
  return pages.length + ' pages, ' + checked + ' internal references, sitemap and social previews';
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const production = process.env.NETLIFY === 'true' && process.env.CONTEXT === 'production';
  console.log('Checked build:', checkDist(join(ROOT, 'dist'), content, production));
}
