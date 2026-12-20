// First-paint assets Vite declares on the prerendered homepage. Dynamic
// imports and conditional room preloads are checked by measure-browser.mjs.
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { parse } from 'parse5';

const root = new URL('../dist/', import.meta.url);
const groups = { JS: new Set(), CSS: new Set() };
const limits = { JS: 200_000, CSS: 50_000 };

function collect(node) {
  if (node.tagName === 'script' || node.tagName === 'link') {
    const { src, href, rel } = Object.fromEntries(node.attrs.map(({ name, value }) => [name, value]));
    const url = new URL(src || href || '', 'http://local/');
    if (url.origin !== 'http://local') return;
    if (src || rel === 'modulepreload') groups.JS.add(url.pathname);
    if (rel === 'stylesheet') groups.CSS.add(url.pathname);
  }
  node.childNodes?.forEach(collect);
}

collect(parse(readFileSync(new URL('index.html', root), 'utf8')));
for (const [kind, urls] of Object.entries(groups)) {
  if (!urls.size) throw new Error('Missing homepage ' + kind);
  let size = 0;
  for (const url of urls) {
    const asset = readFileSync(new URL('.' + url, root));
    size += gzipSync(asset).length;
  }
  console.log(kind, urls.size, 'assets, gzip bytes', size, '/', limits[kind]);
  if (size > limits[kind]) process.exitCode = 1;
}
