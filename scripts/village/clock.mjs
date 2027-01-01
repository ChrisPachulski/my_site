// How long a check waits. What a visitor sees goes by frames: a door's leaf, a step, a gliding view each go on by the time since the last frame, and by no more than a
// twentieth of a second however long that was. On a loaded machine that draws one frame a second, fifteen seconds of the clock are less than one of theirs, and a
// door that was shutting was called open (31 Dec 2026). So a check waits by the page's own time, the frames' added up with that same bound: on a machine
// that keeps up it is the clock's. The clock only ends a wait that nothing else would.
export const COMING = 600000;                                         // ms of the clock for a page to come up
const LONGEST = 240000;                                               // and for any other wait

// What went on in the page opened last, said when a check fails (told()): what it logged, a file that failed, was late or has not come, the card's context lost and given back, a long
// time without a frame, and every change of the register asked for, the one drawn, whether its town is there, and where the visitor is.
const LATE = 10000;                                                   // ms of the clock after which a file is late
const SAYS = '~told ';
let seen = [];
let coming = new Map();
let opened = 0;
const since = () => ((Date.now() - opened) / 1000).toFixed(1) + ' s: ';
const short = (u) => u.replace(/^https?:\/\/[^/]+/, '').split('?')[0];
export function told() {
  const lines = [...seen, ...[...coming].map(([r, at]) => since() + short(r.url()) + ' asked for ' + ((Date.now() - at) / 1000).toFixed(1) + ' s ago, not in')];
  seen = [];
  return lines.length > 60 ? [...lines.slice(0, 15), '... ' + (lines.length - 60) + ' more', ...lines.slice(-45)] : lines;
}
function watched(page) {
  [seen, coming, opened] = [[], new Map(), Date.now()];
  const files = coming;
  const say = (what) => { if (files === coming) seen.push(since() + what); };      // a page before it, on its way out, has nothing to say
  const over = (r, how) => { const at = files.get(r); files.delete(r); const took = Date.now() - at; if (how || took > LATE) say(short(r.url()) + ' ' + (how || 'came late') + ', after ' + (took / 1000).toFixed(1) + ' s'); };
  page.on('request', (r) => files.set(r, Date.now()));
  page.on('requestfinished', (r) => over(r, ''));
  page.on('requestfailed', (r) => over(r, 'FAILED, ' + r.failure()?.errorText));
  page.on('response', (r) => { if (r.status() >= 400) say(short(r.url()) + ' answered ' + r.status()); });
  page.on('pageerror', (e) => say('page error: ' + e.message.slice(0, 300)));
  page.on('crash', () => say('the page crashed'));
  page.on('console', (m) => { const t = m.text(); if (t.startsWith(SAYS)) say(t.slice(SAYS.length)); else if (m.type() === 'error' || /^world:|webgl|context/i.test(t)) say(m.type() + ': ' + t.slice(0, 300)); });
}

// Before the page is opened.
export async function clocked(page) {
  watched(page);
  page.setDefaultTimeout(LONGEST);
  page.setDefaultNavigationTimeout(COMING);
  await page.addInitScript((says) => {
    const say = (what) => console.debug(says + what);
    for (const k of ['webglcontextlost', 'webglcontextrestored']) window.addEventListener(k, () => say(k), true);
    let was = '';
    const state = () => {
      const { mode = null, annex = null } = window.__world?.inspect() ?? {};
      const s = window.__walk?.state();
      const now = 'asked for ' + localStorage.getItem('display-mode') + ', drawn ' + mode + ', its town ' + (annex ? 'there' : 'NOT THERE') + ', ' + (s?.on ? 'walking, ' + s.level : 'not walking') + ', page ' + (document.documentElement?.getAttribute('data-world') ?? 'not up');
      if (now !== was) say(now + (s?.on ? ' at ' + [s.x, s.z].map((v) => v?.toFixed(1)) : ''));
      was = now;
    };
    let last = null;
    window.__own = 0;
    const tick = (now) => {
      if (last !== null) window.__own += Math.min(50, Math.max(0, now - last));
      if (last !== null && now - last > 2000) say('no frame for ' + ((now - last) / 1000).toFixed(1) + ' s');
      last = now;
      state();
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
    window.__rest = (ms) => new Promise((done) => { const end = window.__own + ms; const look = () => (window.__own >= end ? done() : requestAnimationFrame(look)); look(); });
  }, SAYS);
  return page;
}
export const own = (page) => page.evaluate(() => window.__own);
// So much of the page's time let go by.
export const rest = async (page, ms) => { const end = (await own(page)) + ms; await page.waitForFunction((t) => window.__own >= t, end); };
// Whether fn(arg), asked in the page every frame, came true within so much of the page's time.
export async function until(page, fn, arg = null, ms = 30000) {
  const end = (await own(page)) + ms;
  const said = await page.waitForFunction('(() => ((' + fn + ')(' + JSON.stringify(arg) + ') ? 1 : window.__own >= ' + end + ' ? 2 : 0))()', undefined, { timeout: Math.max(LONGEST, ms) }).then((h) => h.jsonValue(), (e) => { if (e.name !== 'TimeoutError') throw e; return 2; });
  return said === 1;
}
