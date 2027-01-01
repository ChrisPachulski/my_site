// A model as it is sent: gzipped, by whichever block length makes the least of it. zlib's own closes a block too seldom for these: what follows one another here are
// columns of bytes, each kind another, and a shorter block has a table of its own sooner. The same numbers come out of it, and any browser opens it.
// vite.config.js sends what this makes, and build-village-models.mjs weighs it.
import { gzipSync } from 'node:zlib';

export const packed = (bytes) => [5, 6, 7, 8].map((memLevel) => gzipSync(bytes, { level: 9, memLevel })).reduce((a, b) => (b.length < a.length ? b : a));
