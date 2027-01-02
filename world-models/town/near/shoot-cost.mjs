// What somebody costs to draw, in milliseconds: DEV=<address> node world-models/town/near/shoot-cost.mjs WHO [LIKE FOLDER]
// WHO: one of public/world/near; with LIKE and FOLDER somebody who has no place there yet, in LIKE's place, as in shoot-turn.mjs. FOLDER: hd-out/WHO/near.
// WHO+OTHER: both of them together, as they stand in the town: from so many metres (AT) off the nearer of them, from all round each and looking at the one, the other and between them, and of all those places
// the dearest. SAY=FILE.json writes it down for seal.mjs pair, which puts it into src/world/village/pairs.js.
// One person alone is timed from their dearest side: at each distance the clock asks from eight sides how much of the picture they fill and stands where that is most, on each side no nearer than a visitor can. (Up to 1 Jan 2027 it always stood at 195 degrees:
// there the old man took 1.19 ms, and at his dearest side 1.48.) SIDES=all times each of the eight, one try each, writing each down as it is done: to look at, never for set-cost.mjs.
// SAY=FILE.json of one person alone is for set-cost.mjs, which takes nothing else: the three numbers, the sum of the file that was timed, the card, and how many of the single hairs were drawn from each distance.
// At each distance they have as many as the page gives them there (one.js, hairShare()); up to 1 Jan 2027 they had those of 2.2 m at every one, and every cost of before then is too low.
// Drawn in the town's own scene, with its sun and its surroundings, everything else out of sight; the same without him is taken off. (Drawn by himself he had no sun: a cheaper
// shader, and numbers a good deal too low, up to 31 Dec 2026 02:30.) Into a picture of 2880 x 2000, in 60 short blocks of 20 frames with them and 60 without, by turns. Other programs on the card can
// only add time: of each side the quickest quarter of its blocks is taken, and its mean. "wide" is how far apart the blocks of that quarter lie, in hundredths of a frame with them in it: over 10 nobody was
// left alone long enough; it is done again, four times at most, and then refused. What proves a run is somebody timed first, in the middle and last: three numbers within 3 in a hundred (up to 1 Jan 2027 it was the least of 24, whatever else was drawing).
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { TIME as DEAREST } from '../../../src/world/village/one.js';
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test');
const browser = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=metal', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
const errors = [];
if (process.env.SIDES) delete process.env.SAY;
const [who, like = who, folder] = process.argv.slice(2);
if (!who) { console.error('shoot-cost.mjs WHO [LIKE FOLDER], or WHO+OTHER: more than one person is in public/world/near'); process.exit(1); }
const names = like.split('+');
const WIDE = 10;
const FILLS = 0.10;      // of the picture, at the nearest (the fair child fills 0.129, and 0.049 when the clock looked over his head): who is not in the view costs nothing, and up to 1 Jan 2027 the clock looked over a child's head
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 2 });
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.text().startsWith('side ')) console.log(m.text()); });      // each side as it is done: a run that is cut short has said something
  await page.addInitScript(() => localStorage.setItem('display-mode', 'office-hours'));
  // TRY='[["from", "to"], ...]' puts other words into near.js on its way to the page, to see what they would save; SIZE=0.75 draws into a smaller picture; AT=0.6 only from there
  if (process.env.TRY) await page.route('**/src/world/village/near.js*', async (route) => {
    const res = await route.fetch();
    let body = await res.text();
    for (const [a, b] of JSON.parse(process.env.TRY)) { if (!body.includes(a)) throw new Error('not in near.js: ' + a); body = body.replaceAll(a, () => b); }
    await route.fulfill({ response: res, body });
  });
  {
    await page.route('**/src/world/village/index.js*', async (route) => {
      const res = await route.fetch();
      await route.fulfill({ response: res, body: (await res.text()).replace(/const NEAR = new Set\([^;]*\);/, () => 'const NEAR = new Set(' + JSON.stringify(names) + ');') });
    });
    if (folder) await page.route('**/world/near/' + like + '*', (route) => {
      const end = new URL(route.request().url()).pathname.split('/near/' + like)[1];
      const raw = folder + '/../sheets/' + end.slice(1).replace('.avif', '.png');
      return end.endsWith('.avif') ? route.fulfill({ body: readFileSync(raw), contentType: 'image/png' }) : route.fulfill({ body: readFileSync(folder + '/' + who + end), contentType: 'application/octet-stream' });
    });
  }
  await page.goto(process.env.DEV, { waitUntil: 'domcontentloaded' });
  for (let go = 0; ; go += 1) {
    try { await page.waitForSelector('html[data-world="live"]', { timeout: 200000 }); break; } catch (e) { if (go > 1) throw e; await page.reload({ waitUntil: 'domcontentloaded' }); }
  }
  await page.locator('.walk-enter').click();
  await page.waitForFunction(() => window.__village?.probe().built, null, { timeout: 180000 });
  await page.evaluate(() => window.__village.settled());
  await page.evaluate(([id, other]) => {
    const { renderer } = window.__world.inspect();
    const was = renderer.render.bind(renderer);
    renderer.render = (scene, camera) => {
      if (scene.isScene && !window.__sun) scene.traverse((o) => { if (o.isDirectionalLight) (window.__sun ??= []).push([o.visible, o.intensity, o.color.getHexString(), o.parent?.name, o.parent?.type]); });
      if (camera.isOrthographicCamera && scene.children?.[0]?.name === 'near-cloth') window.__cast = { scene, camera, children: [...scene.children], target: renderer.getRenderTarget() };
      return was(scene, camera);
    };
    const f = window.__village.probe().figures.find((q) => q.id === id);
    window.__him = f;
    const g = window.__village.probe().figures.find((q) => q.id === other) ?? f;
    // before the middle of them, square to the line between two
    const [mx, mz, l] = [(f.x + g.x) / 2, (f.z + g.z) / 2, Math.hypot(g.x - f.x, g.z - f.z)];
    const [nx, nz] = l ? [(g.z - f.z) / l, -(g.x - f.x) / l] : [0, -1];
    window.__pair = l ? { mx, mz, nx, nz } : null;
    window.__walk.debug().run({ from: { x: mx + nx * 2.2, z: mz + nz * 2.2, level: 'town', stair: false, pitch: 0 }, yaw: Math.atan2(nx, nz), held: [], dt: 0, frames: 0 });
  }, names);
  await page.waitForFunction((many) => { let n = 0; window.__world.inspect().scene.traverse((o) => { n += o.name === 'near-cloth' && o.parent.visible && o.material.uniforms.nfShown.value === 1 ? 1 : 0; }); return window.__cast && n === many; }, names.length, { timeout: 300000 });      // on a busy machine the fountain child took longer than a minute
  await page.waitForTimeout(2000);
  if (process.env.SIDES) console.log('the page stands after ' + Math.round(performance.now() / 1000) + ' s');
  const said = await page.evaluate(async ([size, at, WIDE, every, DEAREST]) => {
    const { renderer, camera, scene } = window.__world.inspect();
    const f = window.__him;
    const cast = window.__cast;
    const groups = [];
    scene.traverse((o) => { if (o.name === 'near-cloth' && o.parent.visible) groups.push(o.parent); });
    const group = window.__pair ? groups[0] : cast.children[0].parent;
    if (!window.__pair) groups.splice(0, 9, group);
    const own = groups.map((g) => [...g.children]);
    const RT = cast.target.constructor;
    const gl = renderer.getContext();
    const big = new RT(Math.round(2880 * size), Math.round(2000 * size));
    const px = new Uint8Array(4);
    const timed = (draw, target, n) => {
      const auto = renderer.autoClear;
      renderer.autoClear = true;
      const from = performance.now();
      for (let i = 0; i < n; i += 1) { renderer.setRenderTarget(target); draw(); }
      renderer.setRenderTarget(big);
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
      const took = performance.now() - from;
      renderer.setRenderTarget(null);
      renderer.autoClear = auto;
      return took;
    };
    const level = (all) => { const q = all.sort((a, b) => a - b).slice(0, Math.max(2, Math.floor(all.length / 4))); return { ms: q.reduce((a, b) => a + b, 0) / q.length, wide: q.at(-1) - q[0] }; };
    // what there is more to draw after put(true) than after put(false)
    const turns = (draw, target, put, blocks = 60, tries = 4) => {
      let best = null;
      for (let go = 0; go < tries && !(best?.wide <= WIDE); go += 1) {
        const took = [[], []];
        for (let i = 0; i < blocks; i += 1) for (const k of i % 2 ? [1, 0] : [0, 1]) { put(k === 0); timed(draw, target, 2); took[k].push(timed(draw, target, 20) / 20); }
        const [w, o] = took.map(level);
        const now = { ms: +(w.ms - o.ms).toFixed(3), wide: +((100 * Math.max(w.wide, o.wide)) / w.ms).toFixed(1), empty: +o.ms.toFixed(3), tries: go + 1 };
        if (!best || now.wide < best.wide) best = { ...now }; else best.tries = go + 1;
      }
      put(true);
      return best;
    };
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    const spot = group.children.find((m) => m.name === 'near-cloth').material.fragmentShader.includes('nfDyed(');      // the shade of dyed wool is asked at every spot (one.js, SPOT)
    const out = { card: gl.getParameter(info.UNMASKED_RENDERER_WEBGL), spot, triangles: group.children.map((m) => [m.name, m.geometry.index.count / 3]) };
    const children = [...group.children];
    // out of sight: all that is drawn but him. Lights stay.
    const hid = [];
    const hidden = () => { hid.length = 0; scene.traverse((o) => { if ((o.isMesh || o.isPoints || o.isLine || o.isSprite) && !own.flat().includes(o)) hid.push([o, o.layers.mask]); }); };
    hidden();
    out.shadow = turns(() => renderer.render(cast.scene, cast.camera), cast.target, (on) => { cast.scene.children = on ? cast.children : []; }).ms;
    cast.scene.children = [];
    const cam = camera.clone();
    cam.clearViewOffset();
    cam.fov = 50; cam.aspect = 1.44; cam.updateProjectionMatrix();
    const { hairShare } = await import('/src/world/village/one.js');      // the page's own
    // as many hairs as at so many metres, and back again
    const hairy = (g, far) => {
      const mesh = g.children.find((m) => m.name === 'near-hair'); if (!mesh) return () => {};
      const { flat, all } = mesh.geometry.userData; const { nfMore } = [mesh.material].flat()[0].uniforms; const was = [mesh.geometry.drawRange.count, nfMore.value];
      const part = hairShare(far);
      mesh.geometry.setDrawRange(0, flat + Math.floor(((all - flat) * part) / 36) * 36); nfMore.value = part ** -0.6;
      return () => { mesh.geometry.setDrawRange(0, was[0]); nfMore.value = was[1]; };
    };
    if (window.__pair) {
      const spots = groups.map((g) => g.getWorldPosition(camera.position.clone()));
      const cost = (p, times) => {
        cam.position.set(p.x, f.y + 1.6, p.z); cam.lookAt(p.lx, f.y + (p.d < 1 ? 1.3 : 1), p.lz); cam.updateMatrixWorld(true);
        for (const [o] of hid) o.layers.mask = 0;
        const back = groups.map((g, i) => hairy(g, Math.hypot(p.x - spots[i].x, p.z - spots[i].z)));
        const it = turns(() => renderer.render(scene, cam), big, (on) => groups.forEach((g, i) => { g.children = on ? own[i] : []; }), times, times < 60 ? 1 : 4);
        for (const b of back) b();
        for (const [o, mask] of hid) o.layers.mask = mask;
        return it;
      };
      out.apart = +Math.hypot(spots[0].x - spots[1].x, spots[0].z - spots[1].z).toFixed(2);
      out.pair = at.map((d) => {
        const all = [];
        spots.forEach((s, i) => { const q = spots[1 - i]; for (let k = 0; k < 12; k += 1) {
          const [x, z] = [s.x + Math.sin((k * Math.PI) / 6) * d, s.z + Math.cos((k * Math.PI) / 6) * d]; if (Math.hypot(x - q.x, z - q.z) < d - 0.001) continue;
          for (const t of [0, 0.5, 1]) all.push({ d, x, z, lx: s.x + (q.x - s.x) * t, lz: s.z + (q.z - s.z) * t, before: i, deg: k * 30, toward: t });
        } });
        for (const p of all) p.rough = cost(p, 8).ms;
        const few = all.sort((p, q) => q.rough - p.rough).slice(0, 5); for (const p of few) Object.assign(p, cost(p, 60));
        const { ms, wide, before, deg, toward } = few.sort((p, q) => q.ms - p.ms)[0];
        return { d, ms, wide, before, deg, toward, places: all.length };
      });
    }
    // how much of the picture they fill: what is another with them than without
    const filled = () => {
      const shot = (on) => {
        const auto = renderer.autoClear; renderer.autoClear = true; group.children = on ? own[0] : [];
        renderer.setRenderTarget(big); renderer.render(scene, cam);
        const all = new Uint8Array(big.width * big.height * 4); gl.readPixels(0, 0, big.width, big.height, gl.RGBA, gl.UNSIGNED_BYTE, all);
        renderer.setRenderTarget(null); renderer.autoClear = auto; return all;
      };
      const [w, o] = [shot(false), shot(true)]; let n = 0;
      for (let i = 0; i < w.length; i += 4) if (Math.abs(w[i] - o[i]) + Math.abs(w[i + 1] - o[i + 1]) + Math.abs(w[i + 2] - o[i + 2]) > 3) n += 1;
      return +((n * 4) / w.length).toFixed(3);
    };
    // how high their eyes are, in the pose they hold
    const eyes = (g) => {
      const mesh = g.children.find((m) => m.name === 'near-skin'); const e = mesh.matrixWorld.elements; const parts = mesh.material.uniforms.vlParts.value;
      const { position: p, nfWho: who, nfMuch: much, nfSort: sort } = mesh.geometry.attributes; let [sum, n] = [0, 0];
      const through = (m, o, v) => [0, 1, 2].map((r) => m[o + r] * v[0] + m[o + 4 + r] * v[1] + m[o + 8 + r] * v[2] + m[o + 12 + r]);
      for (let i = 0; i < p.count; i += 1) {
        if (Math.round(sort.getX(i)) !== 6) continue;
        let k = 0; for (let c = 1; c < 4; c += 1) if (much.getComponent(i, c) > much.getComponent(i, k)) k = c;
        sum += through(e, 0, through(parts, who.getComponent(i, k) * 16, [p.getX(i), p.getY(i), p.getZ(i)]))[1]; n += 1;
      }
      return n ? sum / n : f.y + 1.6;
    };
    // From which side: the clock stands where they fill most of the picture, of eight round them. SIDES=all: from each of the eight, and the dearest is theirs.
    const EIGHT = [0, 45, 90, 135, 180, 225, 270, 315];
    // Somebody alone is drawn as the page has them: the visitor goes to each distance and the page does with them what it does there, their hair, arms, clothes and eyes; then the clock.
    for (const d of window.__pair ? [] : at) {
      const a = 195 * Math.PI / 180;
      const hair = children.find((m) => m.name === 'near-hair');
      const { flat, all } = hair.geometry.userData; const { nfMore, nfTall, nfShown } = hair.material[0].uniforms;
      const part = () => (hair.geometry.drawRange.count - flat) / (all - flat);
      window.__walk.debug().run({ from: { x: f.x + Math.sin(a) * d, z: f.z + Math.cos(a) * d, level: 'town', stair: false, pitch: 0 }, yaw: a, held: [], dt: 0, frames: 0 });
      const since = performance.now(); let n = 0;
      while (n < 40) {
        await new Promise((r) => requestAnimationFrame(r));
        const right = group.visible && nfShown.value === 1 && Math.abs(part() - hairShare(d)) < 0.01 && Math.abs(nfMore.value - hairShare(d) ** -0.6) < 0.01 && children.every((m) => !m.userData.whole || m.material === m.userData.whole);
        n = right ? n + 1 : 0;
        if (performance.now() - since > 60000) throw new Error('from ' + d + ' m the page does not draw them whole with ' + hairShare(d).toFixed(3) + ' of their hairs, but shown ' + nfShown.value + ' with ' + part().toFixed(3));
      }
      hidden();
      const [share, tall] = [+part().toFixed(3), nfTall.value];
      nfTall.value = big.height;
      const high = Math.min(d < 1 ? 1.3 : 1, eyes(group) - f.y - (d < 1 ? 0.2 : 0.5));      // at a child, not over its head
      // no nearer than a visitor can stand on that side: where what is solid leaves their footprint room (walk.js, CLEAR), and nobody stands there within six metres: null
      const stands = (deg) => { const t = deg * Math.PI / 180; for (let k = Math.round(d * 100); k <= 600; k += 1) if (window.__village.ground.clear(f.x + (Math.sin(t) * k) / 100, f.z + (Math.cos(t) * k) / 100) >= 0.305) return k / 100; return null; };
      const from = ({ deg, far }) => { const t = deg * Math.PI / 180; cam.position.set(f.x + Math.sin(t) * far, f.y + 1.6, f.z + Math.cos(t) * far); cam.lookAt(f.x, f.y + high, f.z); cam.updateMatrixWorld(true); };
      for (const [o] of hid) o.layers.mask = 0;
      const seen = [];
      for (const g of groups) for (let o = g; o; o = o.parent) if (!o.visible) { seen.push(o); o.visible = true; }
      const mine = (drawn, tries) => turns(() => renderer.render(scene, cam), big, (on) => { group.children = on ? drawn : []; }, 60, tries);
      const sides = EIGHT.map((deg) => { const s = { deg, far: stands(deg), fills: 0 }; if (s.far) { from(s); s.fills = filled(); } return s; });
      if (!sides.some((s) => s.far)) throw new Error('nowhere within six metres of them can a visitor stand');
      if (every) for (const s of sides.filter((q) => q.far)) { from(s); const { ms, wide, tries } = mine(own[0], 1); Object.assign(s, { ms, wide, tries }); console.log('side ' + JSON.stringify({ d, ...s })); await new Promise((r) => setTimeout(r)); }
      const [fullest, next] = [...sides].sort((p, q) => q.fills - p.fills);
      let side = every ? sides.reduce((p, q) => ((q.ms ?? 0) > (p.ms ?? 0) ? q : p)) : fullest;
      from(side);
      let whole = every ? { ms: side.ms, wide: side.wide, tries: side.tries } : mine(own[0], 4);
      if (!every && next.far && Math.abs(whole.ms / DEAREST - 1) <= 0.05) {      // so near the limit the second fullest side is timed too, and the dearer of the two is theirs: the fullest was once 2 in a hundred cheaper than the dearest
        from(next);
        const more = mine(own[0], 4);
        next.ms = more.ms; fullest.ms = whole.ms;
        if (more.ms > whole.ms) [side, whole] = [next, { ...more, wide: Math.max(more.wide, whole.wide) }]; else { whole.wide = Math.max(more.wide, whole.wide); from(side); }
      }
      const row = { look: +high.toFixed(2), deg: side.deg, far: side.far, fills: side.fills, sides, hair: share, empty: whole.empty, all: whole.ms, wide: whole.wide, tries: whole.tries };
      if (!every) for (const m of children.filter((c) => !/first/.test(c.name))) row[m.name] = mine([...children.filter((c) => c.name === m.name.replace('near-', 'near-first-')), m], 1).ms;
      groups.forEach((g, i) => { g.children = own[i]; });
      for (const [o, mask] of hid) o.layers.mask = mask;
      for (const o of seen) o.visible = false;
      nfTall.value = tall;
      out[d] = row;
    }
    return out;
  }, [Number(process.env.SIZE ?? 1), process.env.AT ? process.env.AT.split(',').map(Number) : names.length > 1 ? [0.6, 0.75, 0.9, 1.2, 1.5, 2.2, 4] : [0.6, 0.9, 2.2], WIDE, process.env.SIDES === 'all', DEAREST]);
  console.log(JSON.stringify(said, null, 1));
  const wide = said.pair ? said.pair.map((p) => p.wide) : Object.values(said).filter((v) => v?.all !== undefined).map((v) => v.wide);
  const fills = said.pair ? null : Object.values(said).filter((v) => v?.all !== undefined).map((v) => v.fills);
  // from so much further off as a visitor must stay they fill so much less: nobody comes nearer to the child by the fountain than a metre and a half
  const near_ = fills && Object.values(said).find((v) => v?.all !== undefined).far;
  if (fills && !process.env.AT && !(fills[0] * (near_ / 0.6) ** 2 >= FILLS)) { console.log('REFUSED ' + like + ': they fill ' + fills[0] + ' of the picture at the nearest, under ' + FILLS + ': the clock does not look at them'); process.exitCode = 3; delete process.env.SAY; }
  if (wide.some((w) => !(w <= WIDE))) { console.log('REFUSED ' + like + ': the quickest quarter is ' + wide.join(', ') + ' % wide, over ' + WIDE + ': others were drawing on the card'); process.exitCode = 3; delete process.env.SAY; }
  if (said.pair && process.env.SAY) {
    const ms = said.pair.map((p) => p.ms);      // nearer is never cheaper: between two distances the page goes by the nearer
    writeFileSync(process.env.SAY, JSON.stringify({ who: names, near: names.map((n) => createHash('sha1').update(readFileSync(new URL('../../../public/world/near/' + n + '.near', import.meta.url))).digest('hex')), at: said.pair.map((p) => p.d), cost: ms.map((_, i) => Math.max(...ms.slice(i))), spot: said.spot, wide, card: said.card }) + '\n');
  }
  if (!said.pair && process.env.SAY) {
    const at = Object.keys(said).filter((k) => said[k].all !== undefined).map(Number).sort((p, q) => p - q);
    const file = folder ? folder + '/' + who + '.near' : new URL('../../../public/world/near/' + who + '.near', import.meta.url);
    writeFileSync(process.env.SAY, JSON.stringify({ who, near: createHash('sha1').update(readFileSync(file)).digest('hex'), at, cost: at.map((k) => said[k].all), hair: at.map((k) => said[k].hair), fills, sides: at.map((k) => said[k].sides.map((s) => s.fills)), deg: at.map((k) => said[k].deg), far: at.map((k) => said[k].far), wide, spot: said.spot, card: said.card }) + '\n');
  }
  if (errors.length) console.log('ERRORS', errors);
} finally { await browser.close(); }
