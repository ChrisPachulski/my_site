import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { CARDS } from '../../src/components/ghostmatch/cards.js';
import { EXPERIENCE, FEATURE, SKILLS } from '../../src/content/site.js';
import { overlaps, monthOf } from '../../src/world/content.js';
import { PROJECTS } from '../../src/content/projects.js';
import { CATALOG } from '../../src/lib/catalog.js';

function articleImages(slug) {
  const { fileSlug } = CATALOG.find(post => post.slug === slug);
  const markdown = readFileSync(new URL(`../../src/content/blog/${fileSlug}.md`, import.meta.url), 'utf8');
  return [...markdown.matchAll(/!\[.*?\]\((\/img\/[^)]+)\)/g)].map(match => match[1]);
}

test('Herdr keeps the full-resolution captures available independently of room previews', () => {
  const { shots } = PROJECTS.find(p => p.id === 'herdr-world');
  assert.ok(shots.length >= 9);
  for (const { src, w, h } of shots) {
    assert.match(src, /^\/img\/projects\/herdr-world\/ultra-/);
    assert.deepEqual([w, h], src.includes('-session-') ? [2240, 1260] : [2560, 1440], src);
  }
  const images = articleImages('every-workspace-is-a-spaceship');
  assert.ok(images.length >= 6);
  for (const image of images) assert.match(image, /^\/img\/herdr-world\/ultra-/);
});

test('the handbook case study and field note use desktop demo captures', () => {
  const { shots } = PROJECTS.find(p => p.id === 'raines-handbook');
  assert.ok(shots.length >= 6);
  for (const { src, w, h } of shots) {
    assert.match(src, /^\/img\/projects\/raines-handbook\/desktop-/);
    assert.ok(w > h, src);
  }
  const images = articleImages('one-link-to-run-the-house');
  assert.ok(images.length >= 5);
  for (const image of images) assert.match(image, /^\/img\/raines-handbook\/desktop-/);
});

test('Recask links the project cover and omits the retired first-run image', () => {
  const { cover, shots } = PROJECTS.find(p => p.id === 'recask');
  assert.equal(cover, '/img/projects/covers/recask.webp');
  for (const { src } of shots) assert.doesNotMatch(src, /01-hex-translated/);
});

test('the Apple TV tour retains setup and sidebar samples alongside live captures', () => {
  const images = articleImages('built-for-the-remote');
  for (const name of ['setup', 'sidebar', 'home-server', 'tv-library-server', 'movie-page-server', 'playback-server']) {
    assert.ok(images.includes(`/img/writing/built-for-the-remote/${name}.webp`), name);
  }
  const { shots } = PROJECTS.find(p => p.id === 'emerald-exchange');
  assert.ok(shots.filter(({ src }) => src.includes('-appletv-')).length >= 5);
});

test('employment and the venture have separate displays', () => {
  assert.doesNotMatch(JSON.stringify([EXPERIENCE, SKILLS]), /mtgban/i);
  assert.doesNotMatch(JSON.stringify([FEATURE, CARDS]), /Wizards of the Coast|scrape/i);
  assert.ok(EXPERIENCE.some(e => e.company === 'Arizona Beverages'));
  const spans = overlaps(EXPERIENCE);
  assert.deepEqual(spans.map(s => [monthOf(s.from), monthOf(s.to, true), s.n]), [['Apr 2024','Aug 2024',2]]);
});
