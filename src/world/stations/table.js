// Station table: GhostMatch, the playable match, a low duelling table at (3.4, 0, 6.4), right of
// the door-to-card line. A monolithic stone table with a line-art playmat, the two decks, a game
// in progress laid out from ghostmatch/cards.js, the life totals 20 / 20 in Orbitron and two
// stone seats, the near one pulled out toward the door. It is the match's board (SPEC.md, Phase
// 4): group.userData.update(state) takes the bridge's table state, which GhostMatch emits from its
// own state (ghostmatch/table-state.js), and lays the cards out as the DOM game has them.
//
// Contract: id, build(ctx) returning a THREE.Group in local coordinates, cams (at least walk and
// close), notes { see, input, modelled, content, fallback }. ctx = { THREE, rig, palette, mode,
// content, landings, anchor, asset, texture, shell }. The default violet hero spot in lights.js
// HERO is kept. Local frame: +z toward the door (the visitor's seat), -z toward the card.
import { drawBack, pip, GM_PIPS } from './_cardface.js';

export const id = 'table';

const TOP = 0.68;           // table surface height
const TW = 1.9;             // table top, x
const TD = 1.15;            // table top, z
const MW = 1.74;            // playmat
const MD = 1.0;
const DECK_X = 0.68;        // both libraries, right end of each half
const DECK_Z = 0.3;
const CW = 0.12;            // a card on the table: 5 : 7, 1.9 x real
const CH = 0.168;
const FACE_W = 320;         // a card's face and back in canvas px: a hand card at the close camera
const FACE_H = 448;         // is 147 x 209 px at 1440 x 900, 294 x 418 device px at pixel ratio 2
const ROW_X = -0.44;        // the first card of a lands row; a creature row starts one step in
const STEP = 0.17;          // card to card along a row
const LANDS_Z = 0.27;       // each half's rows, out from the centre line
const CREATURES_Z = 0.1;
const STACK_X = 0.3;        // the stack's first card, on the centre line
const HAND_X = -0.12;       // the visitor's hand, standing on the near rim
const HAND_Z = 0.545;
const FLAT = -Math.PI / 2;  // a card lying on the mat
const STAND = -0.75;        // a card in a hand, leaning back from upright
const CARD_MS = 260;        // a card's move
const FLIP_MS = 320;        // a move that turns a card over
const LIFE_MS = 320;        // a life total counting down

// The staged position the storyboard approved, as a table state: your three lands (the Droplet
// tapped) and the Toolkit, their two lands (the Spreadsheet tapped) and Scope Creep, Counterflux
// on the stack, both lives at the game's opening total.
const STAGED = (t) => ({
  phase: 'staged',
  turn: null,
  life: { you: t.you.life, opp: t.opp.life },
  hand: [],
  board: {
    you: { lands: [{ id: 'staged-1', card: 'pacific-ocean' }, { id: 'staged-2', card: 'do-droplet', tapped: true }, { id: 'staged-3', card: 'snowflake' }], creatures: [{ id: 'staged-4', card: 'toolkit' }] },
    opp: { lands: [{ id: 'staged-5', card: 'another-meeting' }, { id: 'staged-6', card: 'legacy-spreadsheet', tapped: true }], creatures: [{ id: 'staged-7', card: 'scope-creep' }], hand: 0 },
  },
  stack: [{ id: 'staged-8', card: 'counterflux', by: 'you' }],
  last: null,
});

export const cams = {
  walk: { pos: [1.7, 1.7, 2.7], look: [-0.15, 0.5, -0.1], fov: 50 },
  close: { pos: [-0.2, 1.24, 0.98], look: [-0.22, 0.68, -0.02], fov: 54 },
  // The table in front, the card beyond it across the room: the invitation and the hero together.
  beyond: { pos: [1.35, 1.6, 2.3], look: [-1.5, 1.35, -3.4], fov: 54 },
  // The match open on the page (SPEC.md, Phase 4): the whole board from behind the visitor's seat,
  // the table in the left half, the game's panel over the right.
  doc: { pos: [-0.4, 1.9, 2.3], look: [1.15, 0.55, -0.1], fov: 56, side: 'left' },
  // Walk mode, seated in the near chair: the board from the sitter's eyes.
  seat: { pos: [0.14, 1.16, 1.0], look: [0, 0.62, 0], fov: 55 },
};

// What the document camera fits to the room side of the screen (SPEC Phase 8, engine.js fit()):
// the table and its two chairs. A box in this station's frame.
export const subject = { min: [-0.95, 0, -1.07], max: [0.95, 0.88, 1.33] };

export const notes = {
  see: 'A low stone table beside the main line with a game laid out on a line-art playmat: Izzet · Data-Driven against Orzhov · Bureaucracy, lands and a creature on each side, both decks, both lives at 20, and the near seat pulled out toward the visitor.',
  input: 'Walk up and sit (click the empty seat or press F): the camera settles into the seat and the 30-second GhostMatch opens as its DOM panel over the table.',
  modelled: 'In Blender: the table top and its plinth, the two seats, the two deck stacks. The playmat, the card faces and the life totals are canvas textures drawn from ghostmatch/cards.js at run time.',
  content: 'ghostmatch/cards.js and match-script.js through content.json: Chris (Izzet · Data-Driven) against The Deadlines (Orzhov · Bureaucracy), life 20 each, cards Pacific Data Ocean, Digital Ocean Droplet, Snowflake Warehouse, R & Python Toolkit, Another Meeting, Legacy Spreadsheet, Scope Creep and Counterflux.',
  fallback: 'The still frame shows the table set; the match itself stays the DOM GhostMatch in every case.',
};

// The GhostMatch frame colours (ghostmatch.css), by a card's colours.
const FRAME = {
  U: 'oklch(0.68 0.16 245)',
  R: 'oklch(0.66 0.19 30)',
  W: 'oklch(0.85 0.05 85)',
  B: 'oklch(0.28 0.06 300)',
};
const GM_INK = '#f2ebdd';
const GM_DIM = '#a8a096';
const GM_PAPER = 'oklch(0.18 0.01 250)';

// One GhostMatch card face, drawn on a 5 : 7 canvas: frame rim in the card's colours, name and
// cost, an art panel in the frame colour, the type line, rules text with ~ for the short name,
// power / toughness. By day (palette.mode 'day') the light register of the hero card instead.
function drawGameCard(g, w, h, rig, c, palette) {
  if (palette?.mode === 'day') return drawGameCardDay(g, w, h, rig, c, palette);
  const s = w / 250;
  const u = (v) => v * s;
  const cols = (c.colors ?? []).map((k) => FRAME[k] ?? GM_DIM);
  const rim = g.createLinearGradient(0, 0, w, h);
  cols.forEach((col, i) => rim.addColorStop(cols.length === 1 ? 0 : i / (cols.length - 1), col));
  if (cols.length === 1) rim.addColorStop(1, cols[0]);
  g.beginPath();
  g.roundRect(0, 0, w, h, u(10));
  g.fillStyle = rim;
  g.fill();
  g.beginPath();
  g.roundRect(u(7), u(7), w - u(14), h - u(14), u(6));
  g.fillStyle = GM_PAPER;
  g.fill();
  const x = u(16);
  const iw = w - u(32);
  // Name and cost.
  const cost = c.cost ?? [];
  const d = u(19);
  const costW = cost.length * (d + u(3));
  const namePx = rig.fitPx(g, c.name, iw - costW - u(6), Math.round(u(26)), 'serif');
  rig.text(g, c.name, x, u(36), { font: rig.font('serif', namePx), color: GM_INK });
  cost.forEach((m, i) => pip(g, rig, m, x + iw - d / 2 - (cost.length - 1 - i) * (d + u(3)), u(29), d, GM_PIPS));
  // Art panel: the frame colour as a quiet gradient, a crest for a legendary.
  const at = u(48);
  const ah = u(120);
  const art = g.createLinearGradient(x, at, x + iw, at + ah);
  art.addColorStop(0, rig.alpha(cols[0], 0.55));
  art.addColorStop(1, rig.alpha(cols[cols.length - 1], 0.18));
  g.fillStyle = art;
  g.fillRect(x, at, iw, ah);
  g.strokeStyle = rig.alpha(GM_INK, 0.18);
  g.lineWidth = u(1.5);
  g.strokeRect(x, at, iw, ah);
  if (c.legendary) rig.text(g, '\u25C6', x + iw / 2, at + ah / 2, { font: rig.font('sans', Math.round(u(28))), color: rig.alpha(GM_INK, 0.6), align: 'center', base: 'middle' });
  // Type line.
  const typePx = rig.fitPx(g, c.type, iw, Math.round(u(12)), 'mono', { weight: 500 });
  rig.text(g, c.type, x, at + ah + u(20), { font: rig.font('mono', typePx, { weight: 500 }), color: GM_DIM });
  // Rules or flavour.
  const body = c.text ? c.text.replaceAll('~', c.name.split(' ')[0]) : c.flavor;
  const bodyPx = Math.round(u(c.text ? 13 : 12.5));
  const f = rig.font('sans', bodyPx, { italic: !c.text });
  g.font = f;
  let y = at + ah + u(44);
  for (const line of rig.wrap(g, body, iw).slice(0, 4)) {
    rig.text(g, line, x, y, { font: f, color: c.text ? GM_INK : GM_DIM });
    y += bodyPx * 1.3;
  }
  if (c.power != null) {
    const pt = c.power + '/' + c.toughness;
    rig.text(g, pt, x + iw, h - u(20), { font: rig.font('serif', Math.round(u(22))), color: GM_INK, align: 'right' });
  }
}

// The day GhostMatch card, printed like the day hero card and the DOM match's day card: a
// warm-white card-stock border with an ink keyline, the card's colours as a tinted frame and a
// pinline, paper panels for the name, type and text with dark ink, and the art panel in the frame
// colours. Every colour but the card's own frame colours comes from the day palette; nothing
// glows. The tint and the art are strong enough to tell the cards apart at the doc camera, where
// a card is some 60 px across.
function drawGameCardDay(g, w, h, rig, c, p) {
  const ui = p.ui;
  const s = w / 250;
  const u = (v) => v * s;
  const cols = (c.colors ?? []).map((k) => FRAME[k] ?? ui.inkDim);
  const sweep = (a, alpha) => {
    const grad = g.createLinearGradient(0, 0, w, h);
    cols.forEach((col, i) => grad.addColorStop(cols.length === 1 ? 0 : i / (cols.length - 1), a ? rig.alpha(col, alpha) : col));
    if (cols.length === 1) grad.addColorStop(1, a ? rig.alpha(cols[0], alpha) : cols[0]);
    return grad;
  };
  g.beginPath();
  g.roundRect(0, 0, w, h, u(10));
  g.fillStyle = ui.bg;
  g.fill();
  g.lineWidth = u(2);
  g.strokeStyle = rig.alpha(ui.ink, 0.45);
  g.stroke();
  // The frame: paper tinted with the card's colours, inside a full-colour pinline.
  g.beginPath();
  g.roundRect(u(9), u(9), w - u(18), h - u(18), u(5));
  g.fillStyle = ui.bgElev;
  g.fill();
  g.fillStyle = sweep(true, 0.7);
  g.fill();
  g.lineWidth = u(3);
  g.strokeStyle = sweep(false);
  g.stroke();
  const x = u(16);
  const iw = w - u(32);
  const panel = (top, height) => {
    g.fillStyle = ui.bg;
    g.fillRect(x - u(3), top, iw + u(6), height);
    g.lineWidth = u(1);
    g.strokeStyle = rig.alpha(ui.ink, 0.3);
    g.strokeRect(x - u(3), top, iw + u(6), height);
  };
  // Name and cost.
  const cost = c.cost ?? [];
  const d = u(19);
  const costW = cost.length * (d + u(3));
  panel(u(16), u(28));
  const namePx = rig.fitPx(g, c.name, iw - costW - u(6), Math.round(u(26)), 'serif');
  rig.text(g, c.name, x, u(36), { font: rig.font('serif', namePx), color: ui.ink });
  cost.forEach((m, i) => pip(g, rig, m, x + iw - d / 2 - (cost.length - 1 - i) * (d + u(3)), u(29), d, GM_PIPS));
  // Art panel: the frame colours at near full strength on paper, a crest for a legendary.
  const at = u(48);
  const ah = u(120);
  const art = g.createLinearGradient(x, at, x + iw, at + ah);
  art.addColorStop(0, rig.alpha(cols[0], 0.9));
  art.addColorStop(1, rig.alpha(cols[cols.length - 1], 0.55));
  g.fillStyle = ui.bg;
  g.fillRect(x, at, iw, ah);
  g.fillStyle = art;
  g.fillRect(x, at, iw, ah);
  g.strokeStyle = ui.ink;
  g.lineWidth = u(1.2);
  g.strokeRect(x, at, iw, ah);
  if (c.legendary) rig.text(g, '\u25C6', x + iw / 2, at + ah / 2, { font: rig.font('sans', Math.round(u(28))), color: ui.bg, align: 'center', base: 'middle' });
  // Type line.
  panel(at + ah + u(5), u(21));
  const typePx = rig.fitPx(g, c.type, iw, Math.round(u(12)), 'mono', { weight: 500 });
  rig.text(g, c.type, x, at + ah + u(20), { font: rig.font('mono', typePx, { weight: 500 }), color: ui.inkDim });
  // Rules or flavour.
  panel(at + ah + u(30), h - at - ah - u(44));
  const body = c.text ? c.text.replaceAll('~', c.name.split(' ')[0]) : c.flavor;
  const bodyPx = Math.round(u(c.text ? 13 : 12.5));
  const f = rig.font('sans', bodyPx, { italic: !c.text });
  g.font = f;
  let y = at + ah + u(44);
  for (const line of rig.wrap(g, body, iw).slice(0, 4)) {
    rig.text(g, line, x, y, { font: f, color: c.text ? ui.ink : ui.inkDim });
    y += bodyPx * 1.3;
  }
  if (c.power != null) {
    const pt = c.power + '/' + c.toughness;
    rig.text(g, pt, x + iw, h - u(20), { font: rig.font('serif', Math.round(u(22))), color: ui.ink, align: 'right' });
  }
}

// The countered stamp over a card face, as ghostmatch's Card draws it: a ring with a cross through
// it and COUNTERED under it, in the stamp red, turned a little.
function drawCountered(g, w, h, rig, palette) {
  const s = w / 250;
  g.save();
  g.translate(w / 2, h * 0.42);
  g.rotate(-0.2);
  g.strokeStyle = palette.role.stamp;
  g.fillStyle = palette.role.stamp;
  g.lineCap = 'round';
  g.lineWidth = 6 * s;
  g.beginPath();
  g.arc(0, 0, 58 * s, 0, Math.PI * 2);
  g.stroke();
  g.lineWidth = 9 * s;
  g.beginPath();
  g.moveTo(-34 * s, -34 * s); g.lineTo(34 * s, 34 * s);
  g.moveTo(34 * s, -34 * s); g.lineTo(-34 * s, 34 * s);
  g.stroke();
  rig.text(g, 'COUNTERED', 0, 86 * s, { font: rig.font('mono', Math.round(22 * s), { weight: 600 }), color: palette.role.stamp, align: 'center', base: 'middle', track: (2 * s) + 'px' });
  g.restore();
}

// A model's materials repainted by name for this register (world-models/README.md): stone-<key>
// takes palette.stone[key] with the baked occlusion, lit-<key> the self-lit palette.role[key].
// One material per name, shared by every copy of the model.
function painter(rig, palette, rough, strength) {
  const made = {};
  return (model) => {
    model.traverse((o) => {
      if (!o.isMesh) return;
      o.userData.paint ??= o.material.name;                           // the model's own name, kept if painted again
      const name = o.userData.paint;
      if (!made[name]) {
        const [kind, key] = name.split('-');
        made[name] = kind === 'lit'
          ? rig.lit(palette.role[key], strength)
          : rig.stone(palette.stone[key], { rough: rough[key] ?? 0.85, ao: true });
      }
      o.material = made[name];
      o.castShadow = false;
      o.receiveShadow = true;
    });
    return model;
  };
}

// The modelled table and seats, or null for either that does not load (the stand-ins are used).
async function models(rig) {
  if (typeof rig.loadModel !== 'function') return [null, null];
  try {
    return await Promise.all([rig.loadModel('table'), rig.loadModel('chair')]);
  } catch {
    return [null, null];
  }
}

export async function build(ctx) {
  const { THREE, rig, palette, mode, content } = ctx;
  const day = mode === 'day';
  const ui = palette.ui;
  const t = content.table;
  const byId = Object.fromEntries(t.cards.map((c) => [c.id, c]));
  const g = new THREE.Group();
  const [tableModel, chairModel] = await models(rig);
  const paint = painter(rig, palette, { trim: 0.8, seam: 0.9 }, day ? 0.5 : 0.7);

  // The table. Modelled (world-models/table.py): a stone top with the playmat in a recess whose
  // floor is the playing surface (TOP), a shadow-line reveal under the top with the violet
  // hairline in it, and a joined trestle base. Its stand-in: a thick top on a narrower plinth,
  // both sharp-edged stone, the violet hairline round the top's lip.
  if (tableModel) {
    g.add(paint(tableModel));
  } else {
    const stoneTop = rig.stone(palette.stone.trim, { rough: 0.8 });
    const stoneBase = rig.stone(palette.stone.seam, { rough: 0.9 });
    rig.box(g, 1.1, TOP - 0.08, 0.56, stoneBase, 0, 0, 0);
    rig.box(g, TW, 0.08, TD, stoneTop, 0, TOP - 0.08, 0);
    const lip = rig.lit(palette.role.violet, day ? 0.5 : 0.7);
    const y0 = TOP - 0.004;
    const hx = TW / 2 + 0.002;
    const hz = TD / 2 + 0.002;
    rig.bar(g, [-hx, y0, hz], [hx, y0, hz], 0.006, lip);
    rig.bar(g, [-hx, y0, -hz], [hx, y0, -hz], 0.006, lip);
    rig.bar(g, [-hx, y0, -hz], [-hx, y0, hz], 0.006, lip);
    rig.bar(g, [hx, y0, -hz], [hx, y0, hz], 0.006, lip);
  }

  // The playmat: line art on the table's dark ground. Each half has its ribbon at the outer edge
  // (name and life in Orbitron on the left, the deck name in the centre, the deck's zone on the
  // right) and a lands row and a creatures row; the stack sits on the centre line. Everything
  // reads from the visitor's seat, as the DOM match reads for its player. During a match the mat
  // is drawn again as the lives change and the turn passes: the phase banner's words on the centre
  // line, and a violet mark before the name of the player whose turn it is.
  const ppm = 1000;
  const view = { life: { you: t.you.life, opp: t.opp.life }, turn: null };
  const drawMat = (c, w, h) => {
    const mx = (v) => (v + MW / 2) * ppm;  // mat metres (x right, z toward the visitor) to px
    const mz = (v) => (v + MD / 2) * ppm;
    c.fillStyle = day ? ui.bgElev : ui.bgCard;
    c.fillRect(0, 0, w, h);
    c.strokeStyle = rig.alpha(palette.role.violet, day ? 0.7 : 0.65);
    c.lineWidth = 3;
    c.strokeRect(18, 18, w - 36, h - 36);
    c.lineWidth = 1.6;
    c.strokeStyle = rig.alpha(palette.role.violet, 0.45);
    c.beginPath();
    c.moveTo(18, h / 2); c.lineTo(w / 2 - 70, h / 2);
    c.moveTo(w / 2 + 70, h / 2); c.lineTo(w - 18, h / 2);
    c.stroke();
    // The seal on the centre line: the rectangle motif inside a ring.
    c.beginPath();
    c.arc(w / 2, h / 2, 62, 0, Math.PI * 2);
    c.stroke();
    c.strokeRect(w / 2 - 30, h / 2 - 42, 60, 84);
    // Zones, quiet hairlines.
    c.strokeStyle = rig.alpha(ui.lineBright, day ? 1 : 0.9);
    c.lineWidth = 1.5;
    c.setLineDash([10, 8]);
    for (const side of [1, -1]) c.strokeRect(mx(DECK_X) - (CW / 2 + 0.014) * ppm, mz(side * DECK_Z) - (CH / 2 + 0.014) * ppm, (CW + 0.028) * ppm, (CH + 0.028) * ppm);
    c.setLineDash([]);
    // Ribbons: name over life on the left of each half, the deck name centred at the edge. By day
    // the labels take the full ink: the dim ink washes out on the lit paper at the doc camera.
    const ink = ui.ink;
    const label = day ? ui.ink : ui.inkDim;
    const ribbon = (side, key, who, numeral) => {
      const zEdge = side * 0.44;
      if (view.turn?.player === key) {
        c.fillStyle = palette.role.violet;
        c.beginPath();
        const cx = mx(-0.815);
        const cy = mz(side * 0.3);
        c.moveTo(cx, cy - 9); c.lineTo(cx + 7, cy); c.lineTo(cx, cy + 9); c.lineTo(cx - 7, cy);
        c.fill();
      }
      rig.text(c, who.name, mx(-0.8), mz(side * 0.3), { font: rig.font('mono', 26, { weight: 500 }), color: label, track: '1.5px', base: 'middle' });
      rig.text(c, String(Math.round(view.life[key])), mx(-0.8), mz(side * 0.38), { font: rig.font('display', 84), color: numeral, base: 'middle' });
      rig.text(c, who.deck, mx(0), mz(zEdge), { font: rig.font('mono', 28, { weight: 500 }), color: label, align: 'center', base: 'middle', track: '2px' });
    };
    ribbon(1, 'you', t.you, palette.role.violet);
    ribbon(-1, 'opp', t.opp, ink);
    if (view.turn?.label) rig.text(c, view.turn.label, mx(-0.8), mz(-0.035), { font: rig.font('mono', 26, { weight: 500 }), color: label, track: '1.5px', base: 'middle' });
  };
  const mat = rig.sign(g, MW, MD, drawMat, { ppm, rx: -Math.PI / 2, y: TOP + 0.0015, emissive: day ? 0.15 : 0.55 });
  mat.receiveShadow = true;
  const matTex = mat.material.map;
  const redrawMat = () => {
    rig.redraw(matTex, drawMat);
  };

  // The cards. Every card on the table is one of the game's: before a match the staged position
  // the storyboard approved, during it the bridge's table state as GhostMatch emits it (SPEC.md,
  // Phase 4), after it the final position until the game is reset. Each card is a plane with the
  // GhostMatch face on its front and the site's card back behind, so it can lie face up, stand in
  // the hand face down and turn over. A card that arrives comes off its owner's deck; one that
  // leaves goes back onto it. Each move eases over CARD_MS through ctx.tween.
  const faces = new Map();
  const faceTex = (cardId, countered) => {
    const key = cardId + (countered ? ':countered' : '');
    if (!faces.has(key)) {
      const card = byId[cardId];
      if (!card) throw new Error('table: no card ' + cardId + ' in content.json');
      faces.set(key, rig.canvasTex(FACE_W, FACE_H, (c, w, h) => {
        drawGameCard(c, w, h, rig, card, palette);
        if (countered) drawCountered(c, w, h, rig, palette);
      }));
    }
    return faces.get(key);
  };
  const faceMats = new Map();
  const faceMat = (cardId, countered) => {
    const key = cardId + (countered ? ':countered' : '');
    if (!faceMats.has(key)) {
      const map = faceTex(cardId, countered);
      faceMats.set(key, new THREE.MeshStandardMaterial({ map, roughness: 0.7, emissive: new THREE.Color(1, 1, 1), emissiveMap: map, emissiveIntensity: day ? 0 : 0.55, polygonOffset: true, polygonOffsetFactor: -4 }));
    }
    return faceMats.get(key);
  };

  // The decks: stacks of the site's card back in their dashed zones, each on its player's ribbon
  // at the right, as the DOM match puts the library.
  const backTex = rig.canvasTex(FACE_W, FACE_H, (c, w, h) => drawBack(c, w, h, { rig, palette }));
  const backMat = new THREE.MeshStandardMaterial({ map: backTex, roughness: 0.6, emissive: new THREE.Color(1, 1, 1), emissiveMap: backTex, emissiveIntensity: day ? 0.2 : 0.45, polygonOffset: true, polygonOffsetFactor: -4 });
  const deckSide = new THREE.MeshStandardMaterial({ color: rig.color(day ? palette.ui.bgElev : '#1a1815'), roughness: 0.85 });  // by day, card stock
  // By day the sun casts the room's shadows and the table stands in them: the mat and the deck
  // sides receive them, so the cards and deck tops do too, or they show sunlit, near white, on a
  // shaded mat.
  for (const [x, z] of [[DECK_X, DECK_Z], [DECK_X, -DECK_Z]]) {
    rig.box(g, CW, 0.03, CH, deckSide, x, TOP, z);
    const top = new THREE.Mesh(new THREE.PlaneGeometry(CW, CH), new THREE.MeshStandardMaterial({ map: backTex, roughness: 0.6, emissive: new THREE.Color(1, 1, 1), emissiveMap: backTex, emissiveIntensity: day ? 0.2 : 0.45 }));
    top.rotation.set(-Math.PI / 2, 0, 0);
    top.position.set(x, TOP + 0.0305, z);
    top.receiveShadow = day;
    g.add(top);
  }

  const plane = new THREE.PlaneGeometry(CW, CH);
  const rimPlane = new THREE.PlaneGeometry(CW + 0.014, CH + 0.014);
  const rimMat = rig.lit(palette.role.violet, day ? 0.8 : 1.1);
  const base = tableModel ? TOP + 0.006 : TOP;                         // where a standing card's foot rests: the rim
  const cards = new Map();
  const ax = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 1, 0), z: new THREE.Vector3(0, 0, 1) };
  const quat = (yaw, tilt, flip, tap) => new THREE.Quaternion().setFromAxisAngle(ax.y, yaw)
    .multiply(new THREE.Quaternion().setFromAxisAngle(ax.x, tilt))
    .multiply(new THREE.Quaternion().setFromAxisAngle(ax.y, flip))
    .multiply(new THREE.Quaternion().setFromAxisAngle(ax.z, tap));
  // A pose (layout below) as a position and an orientation: a lying card's centre is its spot on
  // the mat; a standing card's foot is on the rim and its centre half a card up its tilt.
  const place = (p) => {
    const q = quat(p.yaw, p.tilt, p.flip, p.tap);
    const at = new THREE.Vector3(p.x, TOP + 0.0035 + p.y, p.z);
    if (p.stand) at.set(p.x, base + 0.001, p.z).add(new THREE.Vector3(0, CH / 2, 0).applyQuaternion(quat(p.yaw, p.tilt, 0, 0)));
    return { at, q };
  };
  const deckPose = (owner) => ({ x: DECK_X, y: 0.028, z: (owner === 'opp' ? -1 : 1) * DECK_Z, yaw: 0, tilt: FLAT, flip: Math.PI, tap: 0 });
  const move = (entry, to, ms, done) => {
    entry.stop?.();
    const from = { at: entry.group.position.clone(), q: entry.group.quaternion.clone() };
    const goal = place(to);
    const arc = from.at.distanceTo(goal.at) > 0.05 ? 0.04 : 0;          // a card that travels lifts clear of the others
    const step = (k) => {
      entry.group.position.lerpVectors(from.at, goal.at, k);
      entry.group.position.y += arc * Math.sin(Math.PI * k);
      entry.group.quaternion.slerpQuaternions(from.q, goal.q, k);
      if (k === 1) done?.();
    };
    entry.stop = ctx.tween ? ctx.tween(ms, step) : step(1);
  };
  const make = (id, p) => {
    const group = new THREE.Group();
    const face = new THREE.Mesh(plane, p.card ? faceMat(p.card, p.countered) : backMat);
    const back = new THREE.Mesh(plane, backMat);
    back.rotation.y = Math.PI;
    const rim = new THREE.Mesh(rimPlane, rimMat);
    rim.position.z = -0.0008;
    rim.visible = false;
    face.receiveShadow = day;
    back.receiveShadow = day;
    group.add(face, back, rim);
    const start = place(deckPose(p.owner));
    group.position.copy(start.at);
    group.quaternion.copy(start.q);
    g.add(group);
    const entry = { group, face, rim, key: null, look: null, owner: p.owner };
    cards.set(id, entry);
    return entry;
  };

  // Where each card of a table state lies. Rows run from the left edge of each half as the staged
  // position has them; the stack runs along the centre line from where the staged Counterflux
  // lies; the visitor's hand stands on the near rim, fanned, and the opponent's on the far rim
  // with its backs to the visitor.
  const layout = (s) => {
    const out = new Map();
    const lie = (c, owner, x, z, o = {}) => out.set(c.id, { card: c.card, countered: !!c.countered, owner, x, y: o.y ?? 0, z, yaw: 0, tilt: FLAT, flip: 0, tap: c.tapped ? -Math.PI / 2 : (o.tap ?? 0) });
    for (const [owner, side] of [['you', 1], ['opp', -1]]) {
      const b = s.board?.[owner] ?? {};
      (b.lands ?? []).forEach((c, i) => lie(c, owner, ROW_X + i * STEP, side * LANDS_Z));
      (b.creatures ?? []).forEach((c, i) => lie(c, owner, ROW_X + (i + 1) * STEP, side * CREATURES_Z));
    }
    (s.stack ?? []).forEach((c, i) => lie(c, c.by, STACK_X + i * 0.075, (i % 2 ? -1 : 1) * 0.012, { y: i * 0.0015, tap: (i % 2 ? -1 : 1) * 0.08 }));
    const hand = s.hand ?? [];
    hand.forEach((c, i) => {
      const o = i - (hand.length - 1) / 2;
      out.set(c.id, { card: c.card, countered: false, owner: 'you', stand: true, x: HAND_X + o * 0.13, y: 0, z: HAND_Z, yaw: -o * 0.05, tilt: STAND, flip: c.up === false ? Math.PI : 0, tap: 0 });
    });
    const theirs = s.board?.opp?.hand ?? 0;
    for (let i = 0; i < theirs; i++) {
      const o = i - (theirs - 1) / 2;
      out.set('opp-hand-' + i, { card: null, countered: false, owner: 'opp', stand: true, x: -HAND_X - o * 0.13, y: 0, z: -HAND_Z, yaw: Math.PI - o * 0.05, tilt: STAND, flip: 0, tap: 0 });
    }
    return out;
  };

  // A table state onto the table: cards that arrive, move, turn over or leave, the last play's
  // violet rim, the lives and the turn on the mat. The same state twice moves nothing.
  const lives = { you: t.you.life, opp: t.opp.life };
  let lifeStop = null;
  let turnKey = null;
  const show = (s) => {
    const next = layout(s);
    for (const [id, p] of next) {
      const entry = cards.get(id) ?? make(id, p);
      const key = JSON.stringify([p.x, p.y, p.z, p.yaw, p.tilt, p.flip, p.tap, p.stand]);
      const look = (p.card ?? '') + (p.countered ? ':countered' : '');
      if (look !== entry.look) {
        entry.face.material = p.card ? faceMat(p.card, p.countered) : backMat;
        entry.look = look;
      }
      entry.group.visible = true;
      entry.rim.visible = id === s.last;
      if (key !== entry.key) {
        entry.key = key;
        move(entry, p, p.flip !== 0 || entry.flipped ? FLIP_MS : CARD_MS);
        entry.flipped = p.flip !== 0;
      }
    }
    for (const [id, entry] of cards) {
      if (next.has(id) || entry.key === 'gone') continue;
      entry.key = 'gone';
      entry.rim.visible = false;
      move(entry, deckPose(entry.owner), CARD_MS, () => { entry.group.visible = false; });
    }
    const life = s.life ?? { you: t.you.life, opp: t.opp.life };
    const turn = s.turn?.label ? s.turn : null;
    const tk = JSON.stringify(turn);
    const lifeChanged = life.you !== lives.you || life.opp !== lives.opp;
    if (lifeChanged) {
      lives.you = life.you;
      lives.opp = life.opp;
      lifeStop?.();
      const from = { ...view.life };
      const step = (k) => {
        view.life = { you: from.you + (life.you - from.you) * k, opp: from.opp + (life.opp - from.opp) * k };
        redrawMat();
      };
      lifeStop = ctx.tween ? ctx.tween(LIFE_MS, step) : step(1);
    }
    if (tk !== turnKey) {
      turnKey = tk;
      view.turn = turn;
      if (!lifeChanged) redrawMat();
    }
    g.userData.shown = s;                                             // for the probes: the state the table last took
  };
  const staged = STAGED(t);
  g.userData.update = (s) => show(s?.phase && s.phase !== 'staged' ? s : staged);
  g.userData.update(ctx.state?.table);

  // Two seats, yours pulled out toward the door and turned a little, the invitation; theirs
  // tucked in. Modelled (world-models/chair.py): a stone chair, its sitter facing the table. Its
  // stand-in: a stone slab on a narrower foot, a violet hairline under the seat's lip.
  const seatTop = rig.stone(palette.stone.trim, { rough: 0.85 });
  const seatFoot = rig.stone(palette.stone.seam, { rough: 0.9 });
  const seatAt = (x, z, yaw) => {
    if (chairModel) {
      const chair = paint(chairModel.clone());
      chair.position.set(x, 0, z);
      chair.rotation.y = yaw + Math.PI;                               // the model's sitter faces +z; the stand-in's yaws face the other way
      g.add(chair);
      return;
    }
    const s = new THREE.Group();
    rig.box(s, 0.34, 0.36, 0.26, seatFoot, 0, 0, 0);
    rig.box(s, 0.52, 0.07, 0.4, seatTop, 0, 0.36, 0);
    rig.bar(s, [-0.26, 0.358, 0.2], [0.26, 0.358, 0.2], 0.005, rig.lit(palette.role.violet, day ? 0.4 : 0.6));
    s.position.set(x, 0, z);
    s.rotation.y = yaw;
    g.add(s);
  };
  seatAt(0.14, 1.08, 0.2);
  seatAt(0, -0.86, Math.PI);
  return g;
}
