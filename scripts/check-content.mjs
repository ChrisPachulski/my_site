// Validate the sources independently of the room's layout limits.
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import process from 'node:process';
import { CATALOG, UNLISTED } from '../src/lib/catalog.js';
import { PROJECTS, FEATURED_SLUGS } from '../src/content/site.js';
import { CLAIMS } from '../src/content/claims.js';
import { CARD } from '../src/content/card.js';
import { FLAGSHIPS } from '../src/content/flagships.js';
import { paths } from '../src/content/reading.js';

export const ROOT = fileURLToPath(new URL('../', import.meta.url));
export const content = {
  listed: CATALOG, unlisted: UNLISTED, projects: PROJECTS, stories: FLAGSHIPS,
  featured: FEATURED_SLUGS, claims: CLAIMS, art: [CARD.art, CARD.artLight], paths,
};

export function nonempty(file) {
  const info = statSync(file, { throwIfNoEntry: false });
  return info?.isFile() && info.size > 0;
}

export function checkContent({ listed, unlisted, projects, stories, featured, claims, art, paths }, root = ROOT) {
  const errors = [];
  function fields(name, record, keys) {
    for (const k of keys) {
      if (typeof record[k] !== 'string' || !record[k].trim()) errors.push(name + ': missing ' + k);
    }
  }
  function unique(values, type) {
    const seen = new Set();
    for (const value of values) {
      if (seen.has(value)) errors.push('duplicate ' + type + ': ' + value);
      seen.add(value);
    }
  }
  function asset(url) {
    if (!url?.startsWith('/') || !nonempty(join(root, 'public', url))) errors.push('missing image: ' + url);
  }

  const posts = [...listed, ...unlisted];
  const work = [...projects, ...stories];
  unique(posts.map(p => p.slug), 'article slug');
  unique(posts.map(p => p.fileSlug), 'Markdown entry');
  unique(work.map(p => p.id), 'work id');
  unique(featured, 'featured article');
  for (const slug of featured) {
    if (!listed.some(p => p.slug === slug)) errors.push('invalid featured article: ' + slug);
  }
  for (const [topic, first, , next] of paths) {
    for (const slug of [first, next]) {
      if (!listed.some(p => p.slug === slug)) errors.push(topic + ': invalid reading recommendation ' + slug);
    }
  }
  for (const p of posts) {
    fields(p.slug, p, ['slug', 'title', 'fileSlug', 'date', 'read']);
    if (!/^[a-z0-9-]+$/.test(p.slug)) errors.push('invalid article slug: ' + p.slug);
    const file = join(root, 'src/content/blog', p.fileSlug + '.md');
    if (!nonempty(file) || !readFileSync(file, 'utf8').replace(/^---\r?\n[\s\S]*?\r?\n---(?:\r?\n|$)/, '').trim()) {
      errors.push('missing or empty Markdown: ' + file);
    }
  }
  for (const p of work) {
    fields(p.id, p, ['id', 'title', 'desc']);
    if (!/^[a-z0-9-]+$/.test(p.id)) errors.push('invalid work id: ' + p.id);
  }
  art.forEach(asset);
  for (const p of projects) {
    fields(p.id, p, ['challenge', 'ownership', 'decision', 'solution', 'result', 'limitations']);
    asset(p.cover);
    asset(p.cover?.replace(/\.webp$/, '-card.webp'));
    if (!p.shots?.length) errors.push(p.id + ': missing evidence');
    for (const shot of p.shots ?? []) {
      fields(p.id, shot, ['alt', 'caption']);
      asset(shot.src);
      if (shot.preview) asset(shot.preview);
    }
    for (const { href } of p.links ?? []) {
      if (href.startsWith('/writing/') && !listed.some(post => href.replace(/\/$/, '') === '/writing/' + post.slug)) {
        errors.push(p.id + ': broken article link ' + href);
      }
    }
  }
  for (const [key, claim] of Object.entries(claims)) {
    fields(key, claim, ['value', 'unit', 'period', 'href', 'source']);
    if (!work.some(p => claim.href === '/work/' + p.id + '/')) errors.push(key + ': unknown evidence destination');
    if (claim.source && claim.source !== 'author-reported' && !nonempty(join(root, claim.source))) {
      errors.push(key + ': missing source ' + claim.source);
    }
  }
  // Private capture notes are local-only. Validate them when available.
  const dir = join(root, 'proof-manifests');
  const manifests = statSync(dir, { throwIfNoEntry: false }) ? readdirSync(dir) : [];
  for (const name of manifests.filter(f => f.endsWith('.json'))) {
    const rows = JSON.parse(readFileSync(join(dir, name), 'utf8'));
    if (!Array.isArray(rows) || !rows.length) errors.push(name + ': invalid evidence manifest');
    else rows.forEach((row, i) => fields(name + ' row ' + (i + 1), row, ['file', 'source', 'proves']));
  }
  if (errors.length) throw new Error(errors.join('\n'));
  return posts.length + ' articles, ' + work.length + ' work pages, ' + Object.keys(claims).length + ' registered claims';
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  console.log('Checked sources:', checkContent(content));
}
