import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { parseAst } from 'vite';
import { bareShaders } from '../../scripts/bare-shaders.mjs';

const bare = (code) => bareShaders(code, parseAst) ?? code;

test('a shader loses its comments and nothing else', () => {
  assert.equal(bare('const f = `float a = 1.0;   // one\n  // a line of its own\n  float b = a /* half */ * 0.5;\n`; // stays'), 'const f = `float a = 1.0;\n  float b = a   * 0.5;\n`; // stays');
});

test('a comment that runs into a value or to the end of its string stays', () => {
  for (const code of ['const f = `float a; // ${x} and on\nfloat b;`;', 'const f = `float a; // the end`;', 'const f = `float a; /* ${x} */ float b;`;']) assert.equal(bare(code), code);
  assert.equal(bare('const f = `float a; // ${x} on\nfloat b; // gone\n`;'), 'const f = `float a; // ${x} on\nfloat b;\n`;');
});

test('a string that is no shader is left alone, and so is one inside a value', () => {
  const code = 'const u = `https://${host}/a // b\n`;';
  assert.equal(bare(code), code);
  assert.equal(bare('const f = `float a; ${on ? `vec3 c; // in\n` : \'\'} float b;`;'), 'const f = `float a; ${on ? `vec3 c;\n` : \'\'} float b;`;');
});

test('a place kept for code put in later is still there in a build: every one that the insides of the houses fill', () => {
  const code = readFileSync(new URL('../../src/world/village/interiors/look.js', import.meta.url), 'utf8');
  const places = [...code.matchAll(/replace\('(\/\* [A-Z]+ \*\/)'/g)].map((m) => m[1]);
  assert.ok(places.length >= 5);
  for (const place of places) assert.equal(bare(code).split(place).length - 1, 2, place);      // in the shader, and where it is filled
});
