import test from 'node:test';
import assert from 'node:assert/strict';
import { articlePath, parsePath, workPath } from '../../src/lib/router.js';
import { CATALOG, UNLISTED } from '../../src/lib/catalog.js';
import { relatedPosts } from '../../src/lib/related.js';
import { topics } from '../../src/lib/topics.js';
import { paths } from '../../src/content/reading.js';
import { PROJECTS, SKILLS, HERO } from '../../src/content/site.js';
import { FLAGSHIPS } from '../../src/content/flagships.js';
import { proofOf } from '../../src/lib/skillProof.js';
const works = [...PROJECTS, ...FLAGSHIPS];

test('all destinations round trip independently of display titles', () => {
  for (const { id } of works) {
    assert.deepEqual(parsePath(workPath(id)), { name: 'work', slug: id });
    assert.deepEqual(parsePath(workPath(id).slice(0,-1)), parsePath(workPath(id)));
  }
  for (const {slug} of [...CATALOG, ...UNLISTED]) {
    assert.deepEqual(parsePath(articlePath(slug)), { name: 'article', slug });
  }
  for (const path of ['/bogus','/work/a/b','/writing/one/two']) assert.equal(parsePath(path).name, 'missing');
});
test('topics partition the public catalog once', () => {
  const rows = topics(CATALOG).flatMap(t => t.posts);
  assert.equal(rows.length, CATALOG.length);
  assert.deepEqual(new Set(rows), new Set(CATALOG));
});
test('reading recommendations stay public, distinct and separate from chronological links', () => {
  for (const [index,post] of CATALOG.entries()) {
    const recommended = relatedPosts(post);
    assert.equal(new Set(recommended).size, recommended.length);
    for (const other of recommended) {
      assert.ok(CATALOG.includes(other));
      assert.ok(Math.abs(CATALOG.indexOf(other)-index)>1);
    }
  }
  for (const [, first,, second] of paths) {
    assert.notEqual(first, second);
    for (const slug of [first, second]) assert.ok(CATALOG.some(post => post.slug === slug), slug);
  }
});
test('skills link to published evidence and figures retain their units', () => {
  for (const skill of SKILLS.rows) {
    assert.ok(works.some(p => workPath(p.id) === skill.href), skill.name);
    assert.notEqual(proofOf(skill).kind, 'none');
  }
  assert.deepEqual(proofOf({fig:'2.1K',unit:'pairs'}),{kind:'field',n:2100,open:false,glyph:'pair'});
  assert.deepEqual(proofOf({fig:'7+',unit:'years'}),{kind:'span',n:7,open:true});
});
test('hero identifies AI delegation within its editorial word budget', () => {
  const copy=HERO.lede.map(part => part.strong ?? part).join('');
  assert.match(copy, /AI agents/);
  assert.ok(copy.trim().split(/\s+/).length <= 65);
});
