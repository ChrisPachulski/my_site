// Whether a page is of the folder it is taken to be of, for whoever compares two (time-village.mjs): on a machine where several lanes work, a port may be another's.
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import net from 'node:net';
import path from 'node:path';

// A port nobody has now.
export const freePort = () => new Promise((go, fail) => {
  const s = net.createServer().on('error', fail);
  s.listen(0, () => { const { port } = s.address(); s.close(() => go(port)); });
});

// What git calls a folder with these files in it (git rev-parse <commit>:<folder>), worked out from the files: there need be no repository.
export function treeOf(dir) {
  const sha = (kind, body) => createHash('sha1').update(kind + ' ' + body.length + '\0').update(body).digest();
  const rows = readdirSync(dir, { withFileTypes: true }).filter((e) => e.name !== '.DS_Store').map((e) => {
    const file = path.join(dir, e.name);
    if (e.isDirectory()) return { key: e.name + '/', name: e.name, mode: '40000', id: Buffer.from(treeOf(file), 'hex') };
    return { key: e.name, name: e.name, mode: statSync(file).mode & 0o100 ? '100755' : '100644', id: sha('blob', readFileSync(file)) };
  });
  rows.sort((a, b) => Buffer.compare(Buffer.from(a.key), Buffer.from(b.key)));
  return sha('tree', Buffer.concat(rows.flatMap((r) => [Buffer.from(r.mode + ' ' + r.name + '\0'), r.id]))).toString('hex');
}

// Throws unless the server a page came from sends the world's sources and the town's models as they lie in dir. Asked by the page itself: a name like localhost may
// be one server to the browser and another to node.
export async function ofFolder(page, dir) {
  const under = (d) => readdirSync(path.join(dir, d), { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? under(d + '/' + e.name) : [d + '/' + e.name]));
  const files = [...under('src/world').filter((f) => f.endsWith('.js')), ...under('public/world/village').filter((f) => f.endsWith('.glb'))];
  const sent = await page.evaluate((list) => Promise.all(list.map(async (f) => {
    const answer = await fetch(f.startsWith('public/') ? f.slice(6) : '/' + f + '?raw', { cache: 'no-store' });
    if (!answer.ok) return null;
    let bytes = await answer.arrayBuffer();
    if (!f.startsWith('public/')) {
      const text = /^export default (".*")/.exec(new TextDecoder().decode(bytes))?.[1];
      if (!text) return null;
      bytes = new TextEncoder().encode(JSON.parse(text.replaceAll('\t', '\\t')));      // the server leaves a tab in the string as it is, which JSON does not allow
    }
    return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)), (b) => b.toString(16).padStart(2, '0')).join('');
  })), files);
  const other = files.filter((f, i) => sent[i] !== createHash('sha256').update(readFileSync(path.join(dir, f))).digest('hex'));
  if (other.length || !files.length) throw new Error(page.url() + ' is not of ' + path.resolve(dir) + ': ' + other.length + ' of ' + files.length + ' files are others, first ' + other[0]);
  return files.length;
}
