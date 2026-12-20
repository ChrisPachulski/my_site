import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { content, checkContent } from '../../scripts/check-content.mjs';
import { publishedCopy } from '../../src/lib/publishedCopy.js';
import { checkDist } from '../../scripts/check-dist.mjs';

test('catalog and work ids are unique across visibility and project type', () => {
  assert.throws(() => checkContent({ ...content, unlisted: [content.listed[0]] }), /duplicate article slug/);
  assert.throws(() => checkContent({ ...content, stories: [...content.stories, content.projects[0]] }), /duplicate work id/);
});

test('dangling source, image, claim and featured references stop publishing', () => {
  const listed = [{ ...content.listed[0], fileSlug: 'absent-markdown' }, ...content.listed.slice(1)];
  assert.throws(() => checkContent({ ...content, listed }), /missing or empty Markdown/);
  assert.throws(() => checkContent({ ...content, art: ['/does-not-exist.webp'] }), /missing image/);
  assert.throws(() => checkContent({ ...content, claims: { test: { source: 'absent.json' } } }), /missing source/);
  assert.throws(() => checkContent({ ...content, featured: [content.unlisted[0].slug] }), /invalid featured/);
});

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), 'publishing-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const origin = 'https://chrispachulski.com';
  function page(path, body, missing = false) {
    const head = missing ? '' : '<link rel="canonical" href="' + origin + path + '">';
    const hidden = path === '/' ? '' : '<meta name="robots" content="noindex">';
    const html = '<title>Page</title><meta name="description" content="Test">' +
      '<meta property="og:image" content="/photo.png"><meta name="twitter:image" content="/photo.png">' +
      head + hidden + '<div id="root" data-hydrate="home">' + body + '</div>';
    if (path.endsWith('/')) mkdirSync(join(dir, path), { recursive: true });
    writeFileSync(join(dir, path, path.endsWith('/') ? 'index.html' : ''), html);
  }
  page('/', '<a href="#here">Go</a><span id="here">Here</span>');
  page('/404.html', 'Missing', true);
  page('/writing/_not-found/', 'Missing', true);
  writeFileSync(join(dir, 'photo.png'), 'fixture');
  writeFileSync(join(dir, 'sitemap.xml'), '<urlset><url><loc>' + origin + '/</loc></url></urlset>');
  const verify = () => checkDist(dir, { listed: [], unlisted: [], projects: [], stories: [] });
  return { dir, page, verify };
}

test('checks generated content and links, including fragments', t => {
  const { page, verify } = fixture(t);
  assert.doesNotThrow(verify);
  page('/', '<a href="/absent">Link</a><a href="#gone">Anchor</a>');
  assert.throws(verify, /missing target \/absent[\s\S]*missing anchor #gone/);
  page('/', ' ');
  assert.throws(verify, /empty prerendered content/);
});

test('rejects a missing preview and accidentally listed 404', t => {
  const { dir, verify } = fixture(t);
  rmSync(join(dir, 'photo.png'));
  assert.throws(verify, /missing target \/photo.png/);
  writeFileSync(join(dir, 'sitemap.xml'), '<loc>https://chrispachulski.com/404.html</loc>');
  assert.throws(verify, /unexpected or duplicate sitemap URL/);
});

test('checks published prose and accessible names without changing code samples', t => {
  const { page, verify } = fixture(t);
  page('/', '<code>original \u2014 example</code>');
  assert.doesNotThrow(verify);
  page('/', '<p>Copy &mdash; more copy</p>');
  assert.throws(verify, /em dash/);
  page('/', '<button aria-label="Copy \u2014 more">Click</button>');
  assert.throws(verify, /em dash/);
});

test('display punctuation preserves code and visible line numbers', () => {
  const lines = ['An aside \u2014 yes.', '`a \u2014 b`', '~~~js', '// one \u2014 two', '~~~', '“Wait\u2014”'];
  assert.deepEqual(publishedCopy(lines.join('\n')).split('\n'), ['An aside - yes.', ...lines.slice(1, 5), '“Wait…”']);
});

test('production requires a reviewed portfolio manifest, local builds do not', t => {
  const { dir, verify } = fixture(t);
  const production = () => checkDist(dir, { listed: [], unlisted: [], projects: [], stories: [] }, true);
  assert.doesNotThrow(verify);
  assert.throws(production, /portfolio-feature\.json/);
  writeFileSync(join(dir, 'portfolio-feature.json'), '{}');
  assert.throws(production, /Unreviewed portfolio manifest/);
});
