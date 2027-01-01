// On every picture, small in its lower left corner: whose .near file it shows, the first eight of that file's sha1, and when it was taken, Pacific. A picture older than the build is seen for what it is:
//   shasum FILE.near | cut -c1-8      is the same eight, or it is a picture of another build
import { createHash } from 'node:crypto';

export const print = (bytes) => createHash('sha1').update(bytes).digest('hex').slice(0, 8);
export const now = () => new Date().toLocaleString('en-GB', { timeZone: 'America/Los_Angeles', day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit', second: '2-digit', timeZoneName: 'short' }).replace(/GMT-8$/, 'PST').replace(/GMT-7$/, 'PDT');
// What the page has been sent, by whose it is: taken off the answer itself, not off a file that may have changed since. Call it before the page is opened.
export function sent(page) {
  const files = new Map();
  page.on('response', (res) => {
    const who = /\/near\/([^/]+)\.near$/.exec(new URL(res.url()).pathname)?.[1];
    if (who && res.ok()) files.set(who, res.body().then(print, () => 'unread'));
  });
  return files;
}
// Puts the line there. files: sent()'s; who: whose picture it is, or else all that were sent; names: { the town's name: whose file stands in for it }; left, bottom: the picture's corner in the page.
export async function stamp(page, files, who, { left = 0, bottom = 0, names = {} } = {}) {
  const asked = who && files.has(who) ? [who] : who ? [] : [...files.keys()];
  const said = (await Promise.all(asked.map(async (id) => (names[id] ?? id) + '.near ' + (await files.get(id))))).join('  ') || (who ? who + ': no .near file' : 'no .near file');
  const text = said + '  ' + now();
  await page.evaluate(([words, x, y]) => {
    const at = document.getElementById('near-stamp') ?? document.body.appendChild(Object.assign(document.createElement('div'), { id: 'near-stamp' }));
    at.textContent = words;
    at.style.cssText = 'position:fixed;z-index:2147483647;pointer-events:none;font:10px/14px monospace;color:#fff;background:rgba(0,0,0,.6);padding:0 4px;white-space:pre;left:' + x + 'px;bottom:' + y + 'px';
  }, [text, left, bottom]);
  return text;
}
