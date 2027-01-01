// A switch of the register by a visitor who walks, wherever they are: outdoors the coming register has its town from its first frame, all round the rotunda;
// in the room it does not wait for one. The town's chunk is held back a while, so that they click into the walk before it has come, as on a slow
// line. check-village.mjs runs it; --switch alone.
const LATE = 2500;                                                    // ms the chunk is held back
const OUT = { 'on the piazza': [6, 45], 'in the yard behind the rotunda': [-1.6, -19.2], 'by the hay barn': [-51.2, 0.4] };
const BETWEEN = [60, 700, 3000];                                      // ms from one switch to the next, one for each of those
const NAMES = { day: 'Office hours', night: 'After hours' };

// A visitor who has just come to where place says: [x, z] outdoors, 'room' or 'gallery'.
async function visit(browser, url, mode, place, without = null) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  page.setDefaultTimeout(120000);
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error' || /^world:/.test(m.text())) errors.push(m.text().replace(/\s+/g, ' ').slice(0, 160)); });
  await page.route('**/src/world/village/index.js*', async (r) => { await new Promise((go) => setTimeout(go, LATE)); await r.continue(); });
  if (without) await page.route(without, (r) => r.abort());
  await page.addInitScript((m) => localStorage.setItem('display-mode', m), mode === 'day' ? 'office-hours' : 'after-hours');
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('html[data-world="live"]');
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built && window.__walk?.state().on);
  await page.evaluate((to) => {
    const d = window.__walk.debug();
    const high = d.nodes.filter((n) => n.level === 'path').sort((a, b) => a.z - b.z)[0];
    const from = to === 'room' ? { x: 0, z: 4, level: 'floor' } : to === 'gallery' ? { x: high.x, z: high.z, level: 'path' } : { x: to[0], z: to[1], level: 'town' };
    d.run({ from: { ...from, stair: false, pitch: 0 }, yaw: 0, held: [], dt: 0, frames: 0 });
    window.__level = window.__walk.state().level;
    window.__bare = 0;                                                // frames outdoors in a register without a town
    window.__first = {};                                              // whether each register had its town on its first frame
    const look = () => {
      const { mode: m, annex } = window.__world.inspect();
      const s = window.__walk?.state();
      if (m && s?.on) {
        window.__first[m] ??= !!annex;
        if (s.level === 'town' && !annex) window.__bare += 1;
      }
      requestAnimationFrame(look);
    };
    look();
  }, place);
  // Pressed by script: while the page's wipe runs the browser gives a pointer's click to nobody.
  const turn = (m) => page.getByRole('radio', { name: NAMES[m] }).evaluate((b) => b.click());
  const state = () => page.evaluate(() => { const s = window.__walk?.state(); return { world: document.documentElement.dataset.world ?? 'the page', on: !!s?.on, stood: window.__level, level: s?.level, at: [s?.x, s?.z].map((v) => +v?.toFixed(1)), mode: window.__world?.inspect().mode, page: localStorage.getItem('display-mode'), town: !!window.__world?.inspect().annex, first: window.__first, bare: window.__bare }; });
  // The state once the register asked for last has been up, with its town, for two seconds.
  const settled = async (m) => {
    const from = Date.now();
    await page.evaluate(() => { window.__since = null; });
    await page.waitForFunction((want) => {
      if (!window.__walk?.state().on) return true;
      const { mode: now, annex } = window.__world.inspect();
      if (now !== want || !annex) window.__since = null;
      else window.__since ??= performance.now();
      return window.__since !== null && performance.now() - window.__since > 2000;
    }, m, { timeout: 120000 }).catch(() => {});                       // a loaded machine takes half a minute and more to build a town
    const seconds = Math.max(0, (Date.now() - from) / 1000 - 2).toFixed(1) + ' s';
    const s = await state();
    const ok = s.world === 'live' && s.on && s.level === s.stood && s.mode === m && s.page === (m === 'day' ? 'office-hours' : 'after-hours') && s.town && s.bare === 0 && !errors.length;
    return { ...s, ok, said: ok ? seconds : seconds + ' ' + JSON.stringify(s) + ' ' + errors.join(' | ').slice(0, 300) };
  };
  return { page, errors, turn, state, settled };
}

export async function switches(browser, { url, mode, check }) {
  const other = mode === 'day' ? 'night' : 'day';
  console.log(mode + ', switches');
  for (const [i, [where, at]] of Object.entries(OUT).entries()) {
    const one = await visit(browser, url, mode, at);
    await one.turn(other);
    const there = await one.settled(other);
    check(where + ', to ' + other + ' at once: they stay where they are, and its town is there', there.ok, there.said);
    await one.turn(mode);
    const back = await one.settled(mode);
    check('  and back', back.ok, back.said);
    await one.page.close();
    const two = await visit(browser, url, mode, at);
    await two.turn(other);
    await two.page.waitForTimeout(BETWEEN[i]);
    const loading = (await two.state()).mode === mode;
    await two.turn(mode);
    await two.page.waitForTimeout(BETWEEN[i]);
    await two.turn(other);
    const again = await two.settled(other);
    check('  back and there again, ' + BETWEEN[i] + ' ms between, while the first is still loading', loading && again.ok, again.said + (loading ? '' : ', the first was up already'));
    await two.page.close();
  }
  for (const [where, at] of [['in the room', 'room'], ['up on the gallery', 'gallery']]) {
    const { page, turn, settled } = await visit(browser, url, mode, at);
    await turn(other);
    const s = await settled(other);
    check(where + ' it does not wait for its town, which comes after', s.ok && s.first[other] === false, s.said + ' ' + JSON.stringify(s.first));
    await page.close();
  }
  for (const where of Object.keys(OUT).slice(0, 2)) {
    const { page, turn, state, errors } = await visit(browser, url, mode, OUT[where], '**/world/village/town-' + other + '.glb*');
    await turn(other);
    await page.waitForFunction((want) => window.__world?.inspect().mode === want || !window.__walk?.state().on, other, { timeout: 60000 }).catch(() => {});
    await page.waitForTimeout(6000);
    const s = await state();
    check(where + ', to a town that cannot be built: they are back in the room, still walking', s.world === 'live' && s.on && s.mode === other && s.level === 'floor' && s.bare === 0 && !errors.some((e) => /falling back/.test(e)) && errors.some((e) => /did not build/.test(e)), JSON.stringify(s) + ' ' + errors.join(' | ').slice(0, 200));
    await page.close();
  }
}
