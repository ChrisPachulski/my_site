// The insides a visitor walks into (src/world/village/interiors/), driven in a headless browser against a running dev server, in both registers:
//
//   - the models' plan of a room and its paints are the site's (world-models/town/interiors/rooms.py, paints.py)
//   - nothing of an inside is fetched, and none of it is built, while the visitor is on the piazza further off than its plan's near
//   - by keys alone: from the piazza through the door, over the floor, and out again
//   - every open spot of its floor is flooded from the door at the walk's own clearance: at most 2 percent of it may be out of reach
//   - its walls and what stands in it stop a visitor who runs at them
//     (by the plan's way, where something stands before the door)
//   - every thing in it can be stood before and aimed at, says what it does, does it (something moves or lights), and opens its post if it has one
//   - nothing in it is asked through its walls, from in or out
//   - inside with no opening in the view, nothing of the town is drawn; through the door it is
//   - a jog straight at a door of the street finds it open and never stops, and a run through the piazza asks for nothing of the houses it passes
//   - its files are inside their budget, and the phone's page asks for none of this
//
//   node scripts/check-interior.mjs [--url http://localhost:5261/] [--mode day|night] [--id smithy | --jog]
//
// --jog: the jog at the doors alone.
//
// Prints a line a check, and exits 1 when one fails. CHROMIUM_PATH names the browser; without it Playwright's own is used.
import { chromium } from '@playwright/test';
import { readFileSync } from 'node:fs';
import process from 'node:process';
import { CATALOG } from '../src/lib/catalog.js';
import { PAINTS } from '../src/world/village/interiors/paints.js';
import { INTERIORS, toDoor } from '../src/world/village/interiors/plan.js';
import { COMING, clocked, rest, told, until } from './village/clock.mjs';

const args = process.argv.slice(2);
const flag = (name, or = null) => { const i = args.indexOf('--' + name); return i < 0 ? or : args[i + 1]; };
const url = flag('url', 'http://localhost:5261/');
const MODES = flag('mode') ? [flag('mode')] : ['day', 'night'];
const GPU = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--enable-unsafe-swiftshader', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const CLEAR = 0.305;                                                  // walk.js
const OUT_OF_REACH = 0.02;
let failed = 0;
let ran = 0;
function check(name, ok, detail = '') {
  ran += 1;
  if (!ok) failed += 1;
  console.log((ok ? 'ok    ' : 'FAILED ') + name + (detail === '' ? '' : ': ' + detail));
  if (!ok) for (const line of told()) console.log('          ' + line);
}
const of = (r) => (/interiors\/(?!index\.js|plan\.js)[^?]*|\.room/.test(r));

const PUT = ({ at, look, y = 1.6 }) => {
  const [dx, dz] = [look[0] - at[0], look[1] - at[1]];
  window.__walk.debug().run({ from: { x: at[0], z: at[1], level: 'town', stair: false, pitch: Math.atan2(y - 1.6, Math.hypot(dx, dz)) }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
};
const where = (page) => page.evaluate(() => { const s = window.__walk.state(); return [s.x ?? s.at?.x ?? s.pos?.x, s.z ?? s.at?.z ?? s.pos?.z]; });
// A key held until the visitor is somewhere, or so much of the page's time is up.
async function hold(page, key, there, ms = 6000) {
  await page.keyboard.down(key);
  const look = () => page.evaluate(() => { const s = window.__walk.state(); return { at: [s.x, s.z], own: window.__own }; });
  const [first, began] = [await look(), Date.now()];
  for (let now = first; now.own - first.own < ms && Date.now() - began < 240000 && !there(now.at); now = await look()) await page.waitForTimeout(16);
  await page.keyboard.up(key);
  await rest(page, 150);
  return where(page);
}

// W held along a leg from one place to the next, and let go in the frame that comes within 0.7 m of it or level with it. The page says when: asked from
// out here, an answer that comes a quarter of a second late finds a visitor three metres on, past the corner and driven into whatever stands behind it.
// Whether they got there; if not, something is in the way.
async function leg(page, from, to, ms = 25000) {
  await page.evaluate(({ from: [ax, az], to: [bx, bz] }) => {
    const l = Math.hypot(bx - ax, bz - az);
    window.__there = false;
    const look = () => {
      const { x, z } = window.__walk.state();
      window.__there = Math.hypot(bx - x, bz - z) < 0.7 || ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / l >= l;
      if (window.__there) window.dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyW', key: 'w' }));
      else window.__leg = requestAnimationFrame(look);
    };
    window.__leg = requestAnimationFrame(look);
  }, { from, to });
  await page.keyboard.down('KeyW');
  const there = await until(page, () => window.__there, null, ms);
  await page.keyboard.up('KeyW');
  await page.evaluate(() => cancelAnimationFrame(window.__leg));
  await rest(page, 150);
  return there;
}

// The two halves of each room agree: the models' plan and paints (Python) with the site's.
const FROM = new URL('../world-models/town/interiors/', import.meta.url);
const rooms = readFileSync(new URL('rooms.py', FROM), 'utf8');
for (const { id, room, door, windows } of INTERIORS) {
  const own = rooms.slice(rooms.indexOf("'" + id + "': {"));
  const nums = (key) => (new RegExp("'" + key + "': ([^\\n]*)").exec(own)?.[1] ?? '').match(/-?\d+(\.\d+)?/g)?.map(Number) ?? [];
  const same = JSON.stringify(nums('room').slice(0, 4)) === JSON.stringify([...room.x, ...room.z]) && ['front', 'inner', 'mid', 'w', 'spring'].every((k) => Number(new RegExp("'" + k + "': (-?[\\d.]+)").exec(own)?.[1]) === door[k]) && JSON.stringify(nums('windows')) === JSON.stringify(windows.flat());
  check(id + ': plan.js and rooms.py have the same room', same);
}
const names = [...readFileSync(new URL('paints.py', FROM), 'utf8').matchAll(/'([a-z-]+)': \(/g)].map((m) => m[1]);
check('paints.js and paints.py name the same paints in the same order', JSON.stringify(names) === JSON.stringify(Object.keys(PAINTS)), names.length + ' and ' + Object.keys(PAINTS).length);

// How far from a door its room's files are asked for (interiors/index.js): within the room's own near, and sooner for who comes at a jog or a run.
const doors = readFileSync(new URL('../src/world/village/interiors/index.js', import.meta.url), 'utf8');
const set = (name) => JSON.parse(new RegExp('^const ' + name + ' = ([^;]+);', 'm').exec(doors)[1]);
const [FETCH_IN, FETCH_FAR, PACES] = ['FETCH_IN', 'FETCH_FAR', 'PACES'].map(set);
const reach = (r, pace) => (pace > PACES[0] && pace < PACES[1] ? Math.max(r.near, Math.min(FETCH_FAR, pace * FETCH_IN)) : r.near);

// A page with the visitor in walk mode and the town standing round them. One that does not come up is tried once more, and then it is that building's failure, not the run's.
async function arrive(mode) {
  for (let tries = 0; ; tries += 1) {
    const page = await clocked(await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }));
    const asked = [];
    const errors = [];
    page.on('request', (r) => asked.push(r.url()));
    page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text().slice(0, 300)); });
    page.on('pageerror', (e) => errors.push(e.message));
    await page.addInitScript((theme) => localStorage.setItem('display-mode', theme), mode === 'day' ? 'office-hours' : 'after-hours');
    try {
      await page.goto(url, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('html[data-world="live"]', { timeout: COMING });
      await page.locator('.walk-enter').click();
      await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: COMING });
      await page.evaluate(() => window.__village.settled());
      return { page, asked, errors };
    } catch (e) {
      const said = e.message.split('\n')[0] + (errors.length ? '; logged: ' + errors.slice(0, 3).join(' | ') : '');
      if (tries) await page.close();
      if (tries) throw new Error('the page did not come up, twice: ' + said, { cause: e });
      await page.close();
      console.log('again  ' + mode + ': the page did not come up: ' + said);
      for (const line of told()) console.log('          ' + line);
    }
  }
}

const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined, args: GPU });
try {
  for (const mode of MODES) {
    const building = async (plan, say, { page, asked, errors }) => {
      await page.waitForFunction((id) => window.__village.probe().interiors[id], plan.id);      // none answers until the village is the one drawn
      const state = () => page.evaluate((id) => window.__village.probe().interiors[id], plan.id);
      const { door, room } = plan;
      const side = door.out[0] ? 0 : 1;                                // the axis one goes in along
      const spot = (out, along = door.mid) => { const p = [0, 0]; p[side] = door.front + (door.out[side] < 0 ? -1 : 1) * out; p[1 - side] = along; return p; };
      // As far off along the door's own line, or, where another house stands there, wherever that far off the ground is open.
      const beyond = [spot(plan.near + 1.5), ...[10, 20, 30, 40, 50, 60, 70, 80].flatMap((deg) => [-1, 1].map((s) => spot((plan.near + 1.5) * Math.cos((deg * Math.PI) / 180), door.mid + s * ((plan.near + 1.5) * Math.sin((deg * Math.PI) / 180) + door.w / 2))))];
      const at_ = await page.evaluate((spots) => Math.max(0, spots.findIndex((p) => window.__village.ground.still(...p) >= 0.4)), beyond);
      const far = beyond[at_];
      const deep = [(room.x[0] + room.x[1]) / 2, (room.z[0] + room.z[1]) / 2];

      // Where the visitor is on every frame from here on, and at what pace.
      await page.evaluate(() => {
        window.__been = [];
        let was = null;
        const look = (t) => {
          const { x, z } = window.__walk.state();
          if (!was || x !== was.x || z !== was.z) window.__been.push([x, z, was && t > was.t ? (Math.hypot(x - was.x, z - was.z) * 1000) / (t - was.t) : 0]);
          was = { x, z, t };
          requestAnimationFrame(look);
        };
        requestAnimationFrame(look);
      });

      // Nothing of it, from further off than near.
      await page.evaluate(PUT, { at: far, look: deep });
      await rest(page, 1500);
      const beside = INTERIORS.filter((r) => r.id !== plan.id && toDoor(r, ...far) < r.near);      // whose door this stand is near: what they share is then asked for on their account
      // Scripts may come before, the shared ones and a house's own: shaders are made of them while nobody moves (interiors/index.js pause()). But not its file, with its shapes and its light, and nothing is built.
      const early = asked.filter(of).filter((u) => !/\.js(\?|$)/.test(u)).filter((u) => !beside.length || u.includes('/' + plan.id));
      const was = await state();
      say('nothing of it is fetched or built ' + (plan.near + 1.5) + ' m from the door', early.length === 0 && was.state === 'far' && was.triangles === 0, early.join(' ') || was.state);
      say('its shut door stops a visitor', await page.evaluate(([x, z]) => window.__village.ground.still(x, z), spot(-1.5)) < 0);

      // In by keys: W from the piazza, the door opening as they come.
      await page.locator('canvas').first().hover({ force: true }).catch(() => {});
      const into = (at) => (at[side] - door.front) * -door.out[side];
      // Something may stand before the door: then by the places of the plan's way, turned toward the next at each.
      let short = '';                                                  // where on the way something stopped them
      const stops = (p) => page.evaluate(([x, z]) => window.__village.ground.which(x, z), p);
      for (const [i, to] of (plan.way ?? []).slice(1).entries()) {
        const from = i ? await where(page) : plan.way[0];
        await page.evaluate(PUT, { at: from, look: to });
        if (short || await leg(page, from, to)) continue;
        const p = await where(page);
        short = 'stopped on the way to ' + to.join(', ') + ' at ' + p.map((v) => v.toFixed(2)).join(', ') + ' by ' + await stops(p);
      }
      if (plan.way) await page.evaluate(PUT, { at: await where(page), look: spot(-3) });
      // From as far along the door's own line as nothing stands in it: the shrine's altar stands before its steps, and one goes round it.
      const clear = await page.evaluate(({ spots, enough }) => { let n = 0; while (n + 1 < spots.length && window.__village.ground.still(...spots[n + 1]) >= enough) n += 1; return n; }, { spots: Array.from({ length: Math.round((plan.near + 1.5) * 4) }, (_, i) => spot(1.5 + i / 4)), enough: 0.4 });
      if (!plan.way && (at_ || 1.5 + clear / 4 < plan.near)) await page.evaluate(PUT, { at: spot(1.5 + clear / 4 - 0.25), look: deep });
      // Up to the door, and in once it is open. On a loaded machine a visitor is there before the room is, and one who leans on shut leaves at a
      // slant slides along them to the jamb.
      await hold(page, 'KeyW', (p) => into(p) > -7, 25000);
      const late = await page.evaluate((id) => window.__village.probe().interiors[id].open < 0.5, plan.id);
      await until(page, (id) => window.__village.probe().interiors[id].open > 0.9, plan.id, 30000);
      let at = await hold(page, 'KeyW', (p) => into(p) > 1.6, 25000);
      say('W walks in through the door', into(at) > 1.0 && !short, 'stopped ' + into(at).toFixed(2) + ' m past the wall' + (into(at) > 1.0 ? '' : ' by ' + await stops(at)) + (late ? ', having waited for the door' : '') + (short && '; ' + short));
      // Another room's file may come too, if the way here came within reach of its door, as the smithy's does on the way to the next one along.
      const got = asked.filter(of).filter((u) => /\.room/.test(u)).map((u) => u.split('/').at(-1).split('?')[0]);
      const been = await page.evaluate(() => window.__been);
      const name = (r) => r.id + '-' + mode + '.room';
      const passed = INTERIORS.filter((r) => r.id !== plan.id && been.some(([x, z, pace]) => toDoor(r, x, z) < reach(r, pace))).map(name);
      const astray = got.filter((n) => n !== name(plan) && !passed.includes(n));      // the other register's among them
      say('its one file came once, only this register\'s, and another room\'s only if the way came within reach of its door', got.filter((n) => n === name(plan)).length === 1 && !astray.length && new Set(got).size === got.length, got.map((n) => { const r = INTERIORS.find((q) => name(q) === n); return n + (r && r !== plan ? ' (from ' + Math.min(...been.map(([x, z]) => toDoor(r, x, z))).toFixed(1) + ' m)' : ''); }).join(' ') + (astray.length ? ', NOT to be asked for: ' + astray.join(' ') : ''));
      const wide = await until(page, (id) => window.__village.probe().interiors[id].open === 1, plan.id, 6000);
      say('the door stands open while they are in', wide, String((await state()).open));

      // The floor: how much of what is open can be reached from the door.
      const flood = await page.evaluate(({ x, z, from, clear }) => {
        const g = window.__village.ground;
        const step = 0.1;
        const [nx, nz] = [Math.floor((x[1] - x[0]) / step), Math.floor((z[1] - z[0]) / step)];
        const open = new Uint8Array(nx * nz);
        for (let i = 0; i < nx; i += 1) for (let j = 0; j < nz; j += 1) open[j * nx + i] = g.still(x[0] + (i + 0.5) * step, z[0] + (j + 0.5) * step) >= clear ? 1 : 0;
        const cell = ([px, pz]) => [Math.min(nx - 1, Math.max(0, Math.floor((px - x[0]) / step))), Math.min(nz - 1, Math.max(0, Math.floor((pz - z[0]) / step)))];
        const todo = [cell(from)];
        const met = new Uint8Array(nx * nz);
        let reached = 0;
        while (todo.length) {
          const [i, j] = todo.pop();
          const k = j * nx + i;
          if (i < 0 || j < 0 || i >= nx || j >= nz || met[k] || !open[k]) continue;
          met[k] = 1;
          reached += 1;
          todo.push([i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]);
        }
        return { reached, open: open.reduce((a, b) => a + b, 0), all: nx * nz };
      }, { x: room.x, z: room.z, from: spot(-1.0), clear: CLEAR });
      say('at most 2 percent of the open floor is out of reach', flood.open > 0 && 1 - flood.reached / flood.open <= OUT_OF_REACH, flood.reached + ' of ' + flood.open + ' spots of 0.1 m reached (' + ((100 * flood.open) / flood.all).toFixed(0) + ' percent of the floor is open)');

      // Walls, and what stands there: run at each from the middle of the floor nearest to it.
      const held = await page.evaluate(({ room: { x, z }, out_ }) => {
        const g = window.__village.ground;
        const out = [];
        for (const [name, dx, dz] of [['north', 0, -1], ['south', 0, 1], ['east', 1, 0], ['west', -1, 0]]) for (const f of [0.2, 0.5, 0.8]) {
          const s = g.snap(x[0] + (x[1] - x[0]) * (dx ? 0.5 : f), z[0] + (z[1] - z[0]) * (dz ? 0.5 : f), 0.32);
          if (!s) continue;
          // Toward the door a run may go out by it, and it is where it leaves the room that counts, not where it ends in the piazza.
          const leaves = dx === out_[0] && dz === out_[1];
          let w = { x: s[0], z: s[1] };
          for (let k = 0; k < (leaves ? 30 : 1); k += 1) {
            window.__walk.debug().run({ from: { x: w.x, z: w.z, level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(-dx, -dz), held: ['KeyW', 'ShiftLeft'], dt: 1 / 60, frames: leaves ? 6 : 90 });
            w = window.__walk.state();
            if (w.x < x[0] || w.x > x[1] || w.z < z[0] || w.z > z[1]) break;
          }
          out.push([name, w.x ?? w.at?.x ?? w.pos?.x, w.z ?? w.at?.z ?? w.pos?.z, g.still(w.x ?? w.at?.x ?? w.pos?.x, w.z ?? w.at?.z ?? w.pos?.z)]);
        }
        return out;
      }, { room, out_: door.out });
      const through = held.filter(([, x, z, clear]) => clear < CLEAR - 0.03 || ((x < room.x[0] || x > room.x[1] || z < room.z[0] || z > room.z[1]) && !(Math.abs((side ? x : z) - door.mid) < door.w / 2)));
      say('its walls and what stands in it stop a run', held.length > 8 && !through.length, held.length + ' runs' + (through.length ? ', through: ' + JSON.stringify(through) : ''));

      // Everything in it answers.
      for (const t of plan.things.filter((q) => q.kind !== 'library-scroll')) {
        const stand = await page.evaluate((id) => window.__village.stand(id), t.id);
        if (!stand) { say(t.id + ' can be stood before', false); continue; }
        await page.evaluate(({ at: a, look }) => {
          const g = window.__village.ground;
          const [dx, dz] = [look.x - a[0], look.z - a[1]];
          window.__walk.debug().run({ from: { x: a[0], z: a[1], level: 'town', stair: false, pitch: Math.atan2(look.y - g.height(...a) - 1.6, Math.hypot(dx, dz)) }, yaw: Math.atan2(-dx, -dz), held: [], dt: 0, frames: 0 });
        }, stand);
        await until(page, (id) => window.__village.probe().line === id, t.id, 8000);      // the aim is read once a frame, and a busy machine's are long
        await rest(page, 500);
        // Where every part of this room is and what its shaders are told, but for the time and where what flies is.
        await page.evaluate((id) => {
          window.__read = () => {
            const { annex, scene } = window.__world.inspect();
            const all = [];
            const tell = (v) => { if (typeof v === 'number') all.push(v); else if (v?.toArray) all.push(...v.toArray()); else if (Array.isArray(v) || ArrayBuffer.isView(v)) for (const w of v) tell(w); };
            const met = new Set();
            scene.getObjectByName('inside-' + id).traverse((o) => {
              all.push(...o.position.toArray(), ...o.quaternion.toArray(), ...o.scale.toArray(), o.visible ? 1 : 0);
              if (o.isPoints || !o.material?.uniforms || met.has(o.material)) return;
              met.add(o.material);
              for (const [name, u] of Object.entries(o.material.uniforms)) if (name !== 'uTime' && !u.value?.isTexture) tell(u.value);
            });
            return { all, line: window.__village.probe().line, verb: annex.village.indoors.verb(window.__village.probe().line ?? '') };
          };
          // The farthest each of them gets from where it was, looked at on every frame for so much of the page's time; and the longest the page stood still meanwhile.
          window.__farthest = async (from, ms) => {
            const far = from.map(() => 0);
            let [last, still] = [performance.now(), 0];
            for (const end = window.__own + ms; window.__own < end;) {
              await new Promise((r) => { requestAnimationFrame(r); });
              window.__read().all.forEach((v, k) => { far[k] = Math.max(far[k], Math.abs(v - from[k])); });
              still = Math.max(still, performance.now() - last);
              last = performance.now();
            }
            return { far, still };
          };
        }, plan.id);
        const read = () => page.evaluate(() => window.__read());
        // What moves in it before the thing is worked (a flame, what was worked before) is not the thing's: three times as far as each went by itself is taken off.
        // A thing that comes back to where it began, as the shrine's lens does in 2.2 s, may do so while a loaded machine draws no frame at all: one that can be worked again is then.
        let [first, moved, still, presses] = [null, 0, 0, 0];
        do {
          const at = await read();
          first ??= at;
          const { far: own } = await page.evaluate((from) => window.__farthest(from, 1000), at.all);
          await page.evaluate(() => { const from = window.__read().all; window.__work = window.__farthest(from, 2100); });
          await page.keyboard.press('KeyF');
          const work = await page.evaluate(() => window.__work);
          moved = Math.max(...work.far.map((v, k) => v - 3 * own[k]));
          still = work.still / 1000;
          presses += 1;
        } while (moved <= 0.15 && still > 1 && presses < 4 && !t.post);
        say(t.id + ' is aimed at, and F works it', first.line === t.id && /^work(-[a-z]+)?$/.test(first.verb) && moved > 0.15, 'aimed ' + first.line + ', ' + first.verb + ', moved ' + moved.toFixed(2) + (presses > 1 ? ', worked ' + presses + ' times' : '') + (still > 1 ? ', no frame for ' + still.toFixed(1) + ' s' : ''));
        if (t.post) {
          await rest(page, 600);
          const then = await read();
          await page.keyboard.press('KeyF');
          const opened = await until(page, (slug) => window.location.pathname.includes(slug) || !!document.querySelector('.article-modal-backdrop'), t.post, 15000);
          const text = await page.evaluate(() => document.querySelector('.article-modal-backdrop')?.textContent.slice(0, 4000) ?? '');
          const flat = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
          say(t.id + ' then opens ' + t.post, then.verb === 'read' && opened && flat(text).includes(flat(CATALOG.find((p) => p.slug === t.post).title.split(':')[0])), then.verb + ', ' + (opened ? 'open' : 'nothing opened'));
          await page.keyboard.press('Escape');
          await rest(page, 900);
        }
      }

      // The library's shelves: every post of the catalogue has its scroll there, which can be stood before, aimed at, says that post's title and opens it.
      const shelved = plan.things.filter((q) => q.kind === 'library-scroll');
      if (shelved.length) {
        const found = await page.evaluate((list) => {
          const { indoors } = window.__world.inspect().annex.village;
          return list.filter(({ id, post }) => !window.__village.stand(id) || indoors.verb(id) !== 'read' || indoors.sign(id)?.slug !== post || indoors.press(id) !== post).map((q) => q.id);
        }, shelved.map(({ id, post }) => ({ id, post })));
        const lost = CATALOG.filter((p) => !shelved.some((t) => t.post === p.slug)).map((p) => p.slug);
        say('every post of the catalogue is a scroll on its shelves, under its own title', !found.length && !lost.length && shelved.length === CATALOG.length, shelved.length + ' scrolls, ' + CATALOG.length + ' posts' + (found.length + lost.length ? ', not: ' + [...found, ...lost].slice(0, 5).join(' ') : ''));
        for (const t of [shelved[0], shelved.at(-1)]) {               // and two of them by the key, from the first cupboard and the last
          const { at: a, look } = await page.evaluate((id) => window.__village.stand(id), t.id);
          await page.evaluate(PUT, { at: a, look: [look.x, look.z], y: look.y + 0.45 - (plan.floor ?? 0) });
          await until(page, (id) => window.__village.probe().line === id, t.id, 8000);
          await page.keyboard.press('KeyF');
          const opened = await until(page, (slug) => window.location.pathname.includes(slug) || !!document.querySelector('.article-modal-backdrop'), t.post, 15000);
          const text = await page.evaluate(() => document.querySelector('.article-modal-backdrop')?.textContent.slice(0, 4000) ?? '');
          const flat = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
          say(t.id + ' is aimed at, and F opens it', opened && flat(text).includes(flat(CATALOG.find((p) => p.slug === t.post).title.split(':')[0])), opened ? 'open' : 'nothing opened');
          await page.keyboard.press('Escape');
          await rest(page, 900);
        }
      }

      // Not through its walls.
      const across = await page.evaluate(({ from, to }) => {
        const l = Math.hypot(to[0] - from[0], to[1] - from[1]);
        const met = window.__village.aim({ x: from[0], y: -0.45 + 1.5, z: from[1] }, { x: (to[0] - from[0]) / l, y: -0.08, z: (to[1] - from[1]) / l });
        return met?.id ?? null;
      }, { from: [29.4, 47.6], to: [25.6, 48.6] });
      if (plan.id === 'smithy') say('the forge outside is not asked through the wall', across !== 'forge', String(across));

      // What is drawn: facing the far wall, and facing the door. Three frames after the wait, for on a loaded machine half a second can pass without one.
      const drawn = async (look) => { await page.evaluate(PUT, { at: spot(-3.2), look }); await rest(page, 500); await page.evaluate(async () => { for (let i = 0; i < 3; i += 1) await new Promise((r) => { requestAnimationFrame(r); }); }); return page.evaluate(() => { const v = window.__village.probe().visible; const others = Object.entries(window.__village.probe().interiors).filter(([id, r]) => r.shown && id !== window.__in).map(([id]) => id); return { town: v[0], others, ...window.__world.stats() }; }); };
      await page.evaluate((id) => { window.__in = id; }, plan.id);
      const inward = await drawn([spot(-9)[0] + 0.01, spot(-9)[1]]);
      const outward = await drawn(spot(8));
      // 48 calls: a mesh of a room is drawn in two parts where it has both the room's own kinds and those all rooms share (look.js split()). others: what is of the town.
      say('nothing of the town is drawn with the back to the door, and it is there through it', inward.calls < 48 && !inward.others.length && inward.triangles < 128000 && outward.triangles > inward.triangles, inward.calls + ' draw calls and ' + inward.triangles + ' triangles' + (inward.others.length ? ', and the insides of ' + inward.others.join(' ') : '') + '; ' + outward.calls + ' and ' + outward.triangles);

      // Out again by keys, backwards from inside.
      const open = await page.evaluate(([x, z]) => window.__village.ground.snap(x, z, 0.32), spot(-2.6));      // or as near to that as nothing stands
      await page.evaluate(PUT, { at: open, look: spot(0.5) });
      await rest(page, 300);
      at = await hold(page, 'KeyW', (p) => into(p) < -1.5, 8000);
      say('W walks out again', into(at) < -0.8, (-into(at)).toFixed(2) + ' m before the wall' + (into(at) < -0.8 ? '' : ', stopped by ' + await stops(at)));
      await page.evaluate(PUT, { at: spot(plan.near + 4), look: deep });
      const shut = await until(page, (id) => window.__village.probe().interiors[id].open === 0, plan.id, 15000);
      say('the door shuts behind them', shut, ((await state()).open * 100).toFixed(0) + ' percent open');
      say('nothing was logged as an error', !errors.length, errors.slice(0, 3).join(' | '));
    };
    for (const plan of INTERIORS.filter((r) => (flag('id') ? r.id === flag('id') : !args.includes('--jog')))) {
      const say = (name, ok, detail) => check(mode + ' ' + plan.id + ': ' + name, ok, detail);
      let visit = null;
      try {
        visit = await arrive(mode);
        await building(plan, say, visit);
      } catch (e) {
        say('it is checked to the end', false, e.message.split('\n')[0] + (visit?.errors.length ? '; logged: ' + visit.errors.slice(0, 3).join(' | ') : ''));
      }
      await visit?.page.close();
    }
  }
  // A jog that never stops for a door, by the walker's own frames and the doors' (sixty a second, however few this machine draws).
  if (!flag('id')) {
    const { page } = await arrive(MODES[0]);
    const straight = (from, to, keys, speed, id) => page.evaluate(({ from: a, to: b, keys: held, speed: pace, id: of_ }) => {
      const { indoors } = window.__world.inspect().annex.village;
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const way = [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
      let at = { x: a[0], z: a[1], level: 'town', stair: false, pitch: 0 };
      let speed_ = pace;
      let stopped = 0;
      let open = null;
      let gone = 0;
      for (let k = 0; k < 400 && gone < l; k += 1) {
        speed_ = window.__walk.debug().run({ from: at, yaw: Math.atan2(-way[0], -way[1]), held, speed: speed_, dt: 1 / 60, frames: 1 }).speeds[0];
        const { x, z } = window.__walk.state();
        const went = Math.hypot(x - at.x, z - at.z) * 60;
        at = { ...at, x, z };
        indoors.update(performance.now() / 1000, 1 / 60, { x, z, out: true });
        const r = indoors.probe()[of_];
        if (went < 2 && r?.far < 2) stopped += 1;                     // at the door, that is: a barrow on the way there may graze them
        if (r && open === null && r.far < 0.6) open = r.open;
        gone = (x - a[0]) * way[0] + (z - a[1]) * way[1];
      }
      return { stopped, open, there: gone >= l, asked: Object.entries(indoors.probe()).filter(([, r]) => r.state !== 'far').map(([k]) => k) };
    }, { from, to, keys, speed, id });
    await page.evaluate(PUT, { at: [0, 34], look: [0, 60] });
    await rest(page, 600);
    const { asked } = await straight([0, 36], [-1.5, 80], ['KeyW', 'ShiftLeft'], 30);
    const across = INTERIORS.filter((r) => asked.includes(r.id) && Math.abs(r.door.front) === 26.6).map((r) => r.id);
    check('a run down the middle of the piazza asks for none of the houses along it', across.length === 0, across.join(' ') || 'on the way: ' + (asked.join(' ') || 'none'));
    for (const [id, by, from, to] of [['domus', [-3.5, 110.5], [2.4, 92], [-5.2, 110.7]], ['tenement', [3.5, 110.3], [-2.4, 92], [5.2, 110.5]]]) {
      await page.evaluate(PUT, { at: by, look: to });
      const ready = await until(page, (k) => window.__village.probe().interiors[k].open === 1, id, 90000);
      await page.evaluate(PUT, { at: [0, 60], look: [0, 40] });
      const shut = await until(page, (k) => window.__village.probe().interiors[k].open === 0, id, 30000);
      const r = await straight(from, to, ['KeyW'], 18, id);
      check('a jog straight at the door of ' + id + ' finds it open and goes in without a stop', ready && shut && r.there && r.stopped === 0 && r.open > 0.5, r.stopped + ' frames stopped, ' + ((r.open ?? 0) * 100).toFixed(0) + ' percent open');
    }
    await page.close();
  }
  // A phone.
  const phone = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  const asked = [];
  phone.on('request', (r) => asked.push(r.url()));
  await clocked(phone);
  await phone.goto(url, { waitUntil: 'load' });
  await rest(phone, 4000);
  check('the phone\'s page asks for none of it', !asked.some((u) => /village\/|\.room/.test(u)), asked.filter((u) => /village\//.test(u)).slice(0, 3).join(' '));
} finally {
  await browser.close();
}
console.log(failed ? 'FAILED: ' + failed + ' of ' + ran + ' checks' : 'all ' + ran + ' checks pass');
if (failed) process.exitCode = 1;
