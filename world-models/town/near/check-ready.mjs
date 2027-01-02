// Is whoever a visitor walks up to whole before anybody could tell? DEV=<dev server> node world-models/town/near/check-ready.mjs [WHO ...]
//   COLD=1   instead: a fresh page for each, and from the door straight to them, before anything of theirs is ready; else one page, one after another as a visitor goes about, with whoever is ready still ready (GONE=1: let go of before each)      ROOM=400   megabytes on the card for all whole ones, in the place of near.js's own
//            Whoever is run straight at from the door is there in one to three seconds, and a body takes three to be made ready: that they stay light as long as they are looked at is then the answer expected, and only a change in view is a fault
//   PACES=9,18,30   metres a second (walk.js: a walk, a jog, a run)      LINE=10   megabits a second, from before the door opens; nothing: as fast as it goes      SCENES=1   also the two films in which somebody stayed light      SAY=<file.json>
//   LONG=100   say what ran in every frame of more milliseconds than that      ROOM=0.000001   nobody made ready: what the same walks cost without
// In real time, so nothing else may draw on that machine (DS_QUIET=1 ds.sh). Each of them is walked up to on their longest free line, from out of reach of their files' unpacking. Said for each: how far off they were asked for, ready and drawn whole, and the distance by which they had to be:
// nearer than that the change would be seen, so who is late stays light as long as somebody looks at them (one.js, nextBody). Exit 1: somebody was late; 2: nobody was walked up to.
import { writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const { DEV, LINE, SCENES, SAY, COLD, GONE, ROOM, LONG } = process.env;
const PACES = (process.env.PACES ?? '9,18,30').split(',').map(Number).filter(Boolean);      // PACES=0: the scenes alone
const asked = process.argv.slice(2);
const SEES = { width: 1920, height: 1080 };
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
const all = [];
let [late, wrong, stayed, purse] = [0, 0, 0, 0];                                           // wrong: what the page said went wrong, which is never a pass
const spent = { busy: [], calm: [] };
try {
  const begun = async () => {
  const page = await browser.newPage({ viewport: SEES });
  page.setDefaultTimeout(240000);
  page.on('pageerror', (e) => console.log('PAGE', e.message));
  page.on('console', (m) => { if (/^world:|THREE/.test(m.text())) { wrong += 1; console.log('SAID ' + m.text().slice(0, 300)); } });
  await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
  await page.goto(DEV, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]', { timeout: 120000 });
  if (LINE) { const cdp = await page.context().newCDPSession(page); await cdp.send('Network.enable'); await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 40, downloadThroughput: (LINE * 1e6) / 8, uploadThroughput: 1e6 }); }
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built && window.__near?.().length);
  const opened = Date.now();
  await page.evaluate(() => {
    const debug = window.__walk.debug();
    window.__stand = (x, z, yaw, pitch = 0) => debug.run({ from: { x, z, level: 'town', stair: false, pitch }, yaw, held: [], dt: 0, frames: 0 });
    window.__frame = () => { window.__world.wake(); return new Promise((go) => requestAnimationFrame(go)); };
    window.__who = (id) => window.__near().find((q) => q.id === id);
    // path(s): where at so many seconds: [x, z, yaw], or nothing once it is over
    window.__walked = async (id, path) => {
      const limit = window.__near.room || 400e6;
      const t0 = performance.now();
      const rows = [];
      let last = t0;
      const slow = window.__slow ??= (() => { const list = []; try { new PerformanceObserver((got) => { for (const e of got.getEntries()) list.push(e); }).observe({ type: 'long-animation-frame' }); } catch { /* an older browser: then nothing is said of why */ } return list; })();
      slow.length = 0;
      window.__why = () => slow.map((e) => ({ at: Math.round(e.startTime - t0), ms: Math.round(e.duration), scripts: e.scripts.filter((s) => s.duration > 4).sort((p, q) => q.duration - p.duration).slice(0, 4).map((s) => Math.round(s.duration) + ' ' + (s.sourceFunctionName || s.invoker || '?').slice(0, 40) + ' ' + s.sourceURL.split('/').pop().split('?')[0] + ':' + s.sourceCharPosition) }));
      for (;;) {
        const t = (performance.now() - t0) / 1000;
        const at = path(t);
        if (!at) return rows;
        window.__stand(...at);
        await window.__frame();
        const q = window.__who(id);
        const now = performance.now();
        const list = window.__near();
        // more on the card than the purse has: who holds larger sheets than they are to have, and whether they are looked at, for then none is cut
        const held = list.reduce((n, p) => n + p.bytes, 0);
        const size = (s) => (s * s * 16) / 3;
        const over = held > limit ? { t, over: held - limit, who: list.filter((p) => p.ready && p.sides && p.goal).map((p) => ({ id: p.id, far: p.far, looked: p.seen && p.body === 'whole', more: p.sides.reduce((n, s, i) => n + Math.max(0, size(s) - size(p.goal[i])), 0), sides: p.sides.join(), goal: p.goal.join() })).filter((p) => p.more > 0) } : null;
        rows.push({ over, ms: now - last, busy: list.some((p) => p.coming), bytes: list.reduce((n, p) => n + p.bytes, 0), wholes: list.filter((p) => p.body === 'whole').length, t, far: q.far, seen: q.seen, body: q.body, coming: q.coming, ready: q.ready, may: q.may, held: q.held, packed: q.packed, stage: q.stage, goal: q.goal?.join(), need: q.off / 0.25 / (q.dot / Math.max(0.05, q.far - 0.35)) + 0.35, all: window.__group?.map((who) => { const p = window.__who(who); return { t, ms: now - last, far: p.far, seen: p.seen, body: p.body, coming: p.coming, ready: p.ready, may: p.may, held: p.held, packed: p.packed, stage: p.stage, bytes: p.bytes, wholes: 0, need: p.off / 0.25 / (p.dot / Math.max(0.05, p.far - 0.35)) + 0.35 }; }) });
        last = now;
      }
    };
    window.__line = (id) => {
      const f = window.__village.probe().figures.find((q) => q.id === id);
      let best = [0, 0];
      for (let deg = 0; deg < 360; deg += 5) { const a = (deg * Math.PI) / 180; let d = 1.8; while (d < 89 && debug.room('town', f.x + Math.sin(a) * d, f.z + Math.cos(a) * d) >= debug.CLEAR) d += 0.5; if (d > best[0]) best = [d, a]; }
      return { x: f.x, z: f.z, far: best[0], side: best[1] };
    };
  });
  return [page, opened]; };
  let [page, opened] = await begun();
  if (ROOM) await page.evaluate((mb) => { window.__near.room = mb * 1e6; }, Number(ROOM));
  const people = (await page.evaluate(() => window.__near().map((q) => q.id))).filter((id) => !asked.length || asked.includes(id));
  // the longest frames, and the usual one, while somebody is made ready and while nobody is; the first two are the jump to the start
  const ms = spent;
  // The purse may be over by what those hold who are looked at, and by nothing else for longer than it takes to cut it: a sheet a frame, four each.
  const LAG = 8;
  const overs = (name, rows) => {
    const runs = [];
    for (const [i, r] of rows.entries()) if (r.over) { if (runs.length && runs.at(-1).end === i - 1) { runs.at(-1).end = i; runs.at(-1).rows.push(r.over); } else runs.push({ end: i, rows: [r.over] }); }
    for (const { rows: list } of runs) {
      const unseen = list.filter((o) => o.who.filter((p) => p.looked).reduce((n, p) => n + p.more, 0) < o.over).length;
      const worst = list.reduce((a, b) => (b.over > a.over ? b : a));
      const bad = unseen > LAG;
      if (bad) purse += 1;
      console.log((bad ? 'OVER ' : '     ') + name + ', ' + list[0].t.toFixed(2) + ' s: the purse is over in ' + list.length + ' frames, by ' + (worst.over / 1e6).toFixed(1) + ' MB at most, in ' + unseen + ' of them by more than is looked at; then: ' + (worst.who.map((p) => p.id + ' ' + p.far.toFixed(0) + ' m ' + (p.looked ? 'looked at' : 'NOT looked at') + ' ' + p.sides + ' for ' + p.goal).join('; ') || 'nobody has more than they are to have'));
    }
  };
  const frames = (rows) => { for (const r of rows.slice(2)) ms[r.busy ? 'busy' : 'calm'].push(r.ms); return { longest: Math.max(0, ...rows.slice(2).map((r) => r.ms)), most: Math.max(...rows.map((r) => r.bytes)), wholes: Math.max(...rows.map((r) => r.wholes)) }; };
  const told = (rows) => { const first = (is) => rows.find(is); const whole = first((r) => r.body === 'whole'); const need = Math.max(...rows.map((r) => r.need).filter(Number.isFinite)); return { need, from: rows[0].far, asked: first((r) => r.coming || r.ready)?.far ?? null, ready: first((r) => r.ready)?.far ?? null, whole: whole?.far ?? null, waited: first((r) => r.ready) && first((r) => r.coming || r.ready) ? first((r) => r.ready).t - first((r) => r.coming || r.ready).t : null, end: rows.at(-1), took: null, changed: rows.find((r, i) => i && r.body !== rows[i - 1].body && r.seen && rows[i - 1].seen && r.far < r.need - 0.3)?.far ?? null, ...frames(rows) }; };
  const say = (name, id, got) => { const light = got.end.body !== 'whole'; if (light) stayed += 1; const bad = got.changed !== null || (light && !COLD); if (bad) late += 1; all.push({ name, id, ...got }); const m = (v) => (v === null ? 'never' : v.toFixed(1) + ' m'); console.log((got.changed !== null ? 'SEEN to change at ' + got.changed.toFixed(1) + ' m: ' : bad ? 'LATE ' : light ? 'ok, stayed light: ' : 'ok   ') + name + ' ' + id + ': from ' + m(got.from) + '; asked for at ' + m(got.asked) + ', ready at ' + m(got.ready) + (got.waited === null ? '' : ' (' + got.waited.toFixed(1) + ' s)') + ', whole at ' + m(got.whole) + '; had to be by ' + m(got.need) + '; at the end ' + got.end.body + ' at ' + got.end.far.toFixed(1) + ' m, stage ' + got.end.stage + ', may ' + got.end.may + ', place ' + got.end.held + ', packed ' + got.end.packed + '; longest frame ' + got.longest.toFixed(0) + ' ms, at most ' + got.wholes + ' whole and ' + (got.most / 1e6).toFixed(0) + ' MB' + (got.took ? ', took ' + JSON.stringify(got.took) : '')); };
  if (COLD) {
    for (const v of PACES) for (const id of people) {
      if (all.length) { await page.close(); [page, opened] = await begun(); if (ROOM) await page.evaluate((mb) => { window.__near.room = mb * 1e6; }, Number(ROOM)); }
      const rows = await page.evaluate(async ([who, pace]) => { const f = window.__village.probe().figures.find((q) => q.id === who); const [x0, z0] = [0, 17]; const d = Math.hypot(f.x - x0, f.z - z0); const yaw = Math.atan2(x0 - f.x, z0 - f.z); return window.__walked(who, (s) => { const k = Math.min(1 - 1.8 / d, (pace * s) / d); return s > (d - 1.8) / pace + 0.3 ? null : [x0 + (f.x - x0) * k, z0 + (f.z - z0) * k, yaw]; }); }, [id, v]);
      say('from the door, ' + v + ' m/s', id, told(rows));
    }
  } else {
  const rest = async () => { await page.evaluate(() => window.__village.settled()); };
  const all_ = page.waitForFunction(() => window.__near().every((q) => q.packed === 'here'), null, { polling: 200 }).then(() => (Date.now() - opened) / 1000);
  all_.then((s) => console.log('packed files of all ' + s.toFixed(1) + ' s after the door' + (LINE ? ', on ' + LINE + ' Mbit' : '')), () => {});
  // the first half minute, in which everybody is made ready: to and fro on the way in, with the town in view
  if (PACES.length) {
    const rows = await page.evaluate((who) => window.__walked(who, (t) => (t > 30 ? null : [Math.sin(t / 3) * 2, 17 + 4 * Math.sin(t / 4), Math.PI + Math.sin(t / 2)])), people[0]);
    const got = frames(rows);
    overs('the first 30 s', rows);
    console.log('the first 30 s after the door: longest frame ' + got.longest.toFixed(0) + ' ms, ' + rows.slice(2).filter((r) => r.ms > 60).length + ' of ' + rows.length + ' over 60; ready at the end ' + (await page.evaluate(() => window.__near().filter((q) => q.ready).length)) + ', ' + (got.most / 1e6).toFixed(0) + ' MB');
    // in two parts: until the town stands, and after it
    const by = (from, to) => { const list = rows.slice(2).filter((r) => r.t >= from && r.t < to).map((r) => r.ms).sort((p, q) => p - q); return list.length + ' frames, the middle one ' + (list[list.length >> 1] ?? 0).toFixed(1) + ' ms, one in ten over ' + (list[Math.floor(0.9 * list.length)] ?? 0).toFixed(1) + ', ' + list.filter((ms) => ms > 60).length + ' over 60'; };
    console.log('     before second 14: ' + by(0, 14) + '; after it: ' + by(14, 99) + '; bodies being made in ' + rows.filter((r) => r.t < 14 && r.busy).length + ' frames before, in ' + rows.filter((r) => r.t >= 14 && r.busy).length + ' after; drawn whole at once at most ' + Math.max(...rows.filter((r) => r.t < 14).map((r) => r.wholes)) + ' before, ' + Math.max(0, ...rows.filter((r) => r.t >= 14).map((r) => r.wholes)) + ' after');
    for (const q of (await page.evaluate(() => window.__why())).filter((e) => e.ms > (Number(LONG) || 100))) console.log('     ' + (q.at / 1000).toFixed(2) + ' s: a frame of ' + q.ms + ' ms: ' + (q.scripts.join('; ') || 'no script, so the card'));
  }
  await rest();
  await all_;
  for (const v of PACES) for (const id of people) {
    const rows = await page.evaluate(async ([who, pace, go]) => {
      const { x, z, far, side } = window.__line(who);
      // away until they are let go of again, then at once to the far end of the line
      const gone = [[0, 150], [45, -25], [-50, 60], [50, 60]].sort((p, q) => Math.hypot(q[0] - x, q[1] - z) - Math.hypot(p[0] - x, p[1] - z))[0];
      for (let i = 0; i < 400 && (i < 5 || (go && (window.__who(who).ready || window.__who(who).coming))); i += 1) { window.__stand(gone[0], gone[1], 0); await window.__frame(); }
      const kept = window.__who(who).ready;
      const out = await window.__walked(who, (t) => { const d = Math.max(1.8, far - pace * t); return t > (far - 1.8) / pace + 0.3 ? null : [x + Math.sin(side) * d, z + Math.cos(side) * d, side]; });
      out[0].kept = kept;
      return out;
    }, [id, v, !!GONE]);
    const got = told(rows);
    overs(v + ' m/s ' + id, rows);
    for (const q of (await page.evaluate(() => window.__why())).filter((e) => e.ms > (Number(LONG) || 100))) console.log('     ' + v + ' m/s ' + id + ', ' + (q.at / 1000).toFixed(2) + ' s: a frame of ' + q.ms + ' ms: ' + (q.scripts.join('; ') || 'no script, so the card'));
    got.took = await page.evaluate((who) => window.__near.took?.[who] ?? null, id);
    if (rows[0].kept) got.kept = true;
    say(v + ' m/s' + (got.kept ? ' (was whole still)' : ''), id, got);
  }
  }
  // the three at the table together, on foot from the door: at once on a fresh page, where staying light is to be expected of whoever is not ready, and after half a minute about the door
  if (SCENES) for (const wait of [0, 30]) {                            // the long one last: what follows is played on its page, where everybody has had time to come
    await page.close();
    [page, opened] = await begun();
    if (ROOM) await page.evaluate((mb) => { window.__near.room = mb * 1e6; }, Number(ROOM));
    const three = ['player-a', 'player-b', 'watcher'];
    const rows = await page.evaluate(([ids, s]) => {
      window.__group = ids;
      const [x0, z0, x1, z1] = [0, 17, -21.6, 45.2];                  // two metres before the table
      const long = Math.hypot(x1 - x0, z1 - z0);
      const yaw = Math.atan2(x0 - x1, z0 - z1);
      return window.__walked(ids[2], (t) => { const k = Math.min(1, Math.max(0, (t - s) * 9) / long); return t > s + long / 9 + 0.3 ? null : [x0 + (x1 - x0) * k, z0 + (z1 - z0) * k, yaw]; });
    }, [three, wait]);
    await page.evaluate(() => { window.__group = null; });
    for (const [i, id] of three.entries()) {
      const mine = rows.map((r) => r.all[i]);
      const got = told(mine);
      if (wait) say('the table, from the door after ' + wait + ' s', id, got);
      else console.log((got.changed === null ? 'ok   ' : 'SEEN to change ') + 'the table, straight from the door ' + id + ': from ' + got.from.toFixed(1) + ' m, asked for at ' + (got.asked?.toFixed(1) ?? 'never') + ', ready at ' + (got.ready?.toFixed(1) ?? 'never') + ', had to be by ' + got.need.toFixed(1) + ', at the end ' + got.end.body + ' at ' + got.end.far.toFixed(1) + ' m');
      if (!wait && got.changed !== null) late += 1;
    }
  }
  if (SCENES) {
    const turn = (marks, x, z) => '(t) => { const m = ' + JSON.stringify(marks) + '; if (t > m.at(-1)[0]) return null; const k = Math.max(1, m.findIndex((q) => q[0] > t)); const [a, b] = [m[k - 1], m[k]]; let u = Math.min(1, (t - a[0]) / (b[0] - a[0])); u = u * u * (3 - 2 * u); return [' + x + ', ' + z + ', Math.PI + (a[1] + (b[1] - a[1]) * u) * Math.PI / 180]; }';
    const scenes = [
      ['c-turn, just come', ['talk-a', 'talk-b', 'knot-a'], turn([[0, 1], [0.5, 1], [1, -84], [2.2, -84], [2.7, 1], [3.6, 1]], 3.9, 43.5)],
      ['c-turn, after 8 s there', ['talk-a', 'talk-b', 'knot-a'], turn([[0, 1], [8, 1], [8.5, -84], [9.7, -84], [10.2, 1], [11, 1]], 3.9, 43.5)],
      ['d-table', ['player-a', 'player-b', 'watcher'], '(t) => { if (t > 34 / 9 + 0.5) return null; const z = Math.max(36, 70 - 9 * t); return [-19.5, z, Math.atan2(-19.5 + 23.2, z - 47.4)]; }'],
    ];
    for (const [name, who, path] of scenes) for (const id of who) {
      const rows = await page.evaluate(async ([q, p]) => { for (let i = 0; i < 400 && (i < 5 || window.__who(q).ready); i += 1) { window.__stand(0, 150, 0); await window.__frame(); } return window.__walked(q, (0, eval)(p)); }, [id, path]);
      say(name, id, told(rows));
      let was = ''; for (const r of rows) { const now = [r.seen ? 'seen' : 'unseen', r.body, r.coming ? 'coming' : '', r.ready ? 'ready' : '', r.stage, 'may ' + r.may, 'place ' + r.held].join(' '); if (now !== was) console.log('       ' + r.t.toFixed(2) + ' s ' + r.far.toFixed(1) + ' m: ' + now); was = now; }
    }
  }
} finally { await browser.close(); if (SAY) writeFileSync(SAY, JSON.stringify(all)); }
for (const [k, list] of Object.entries(spent)) if (list.length) { list.sort((p, q) => p - q); console.log('frames while ' + (k === 'busy' ? 'somebody is made ready' : 'nobody is') + ': ' + list.length + ', the middle one ' + list[list.length >> 1].toFixed(1) + ' ms, one in a hundred over ' + list[Math.floor(0.99 * list.length)].toFixed(1) + ', one in a thousand over ' + list[Math.floor(0.999 * list.length)].toFixed(1) + ', the longest ' + list.at(-1).toFixed(1)); }
if (purse) { console.log('FAILED check-ready: the purse was over in ' + purse + ' places by more than what is looked at'); process.exit(1); }
if (wrong) { console.log('FAILED check-ready: the page said ' + wrong + ' times that something went wrong'); process.exit(1); }
// Where other programs draw at the same time a frame takes several of its own, and it is the machine that is late (2 January 2027: six seconds on the card in the place of one)
const usual = (spent.calm.length > 100 ? spent.calm : spent.busy)[(spent.calm.length > 100 ? spent.calm : spent.busy).length >> 1] ?? Infinity;
// whoever is whole in time even so is so all the more where nothing else draws
if (all.length && late && usual > 40) { console.log('NOT RUN check-ready: the usual frame took ' + usual.toFixed(0) + ' ms, so this machine is busy with something else; alone (DS_QUIET=1) it says something. ' + late + ' of ' + all.length + ' were late'); process.exit(2); }
console.log((!all.length ? 'NOT RUN' : late ? 'FAILED' : 'PASSED') + ' check-ready' + (LINE ? ', ' + LINE + ' Mbit' : '') + ': ' + all.length + ' walks, ' + late + (COLD ? ' in which they were seen to change, ' + stayed + ' in which they stayed light, as is to be expected' : ' in which they were not whole at the end, or were seen to change'));
process.exit(!all.length ? 2 : late ? 1 : 0);
