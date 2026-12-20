// The room's content: the site's own data (src/content, the post catalog, the duelling table's
// card book and opening state) adapted to the shape the stations consume, the shape of
// storyboard/content.json. Nothing here is typed in: every string and count comes from those
// modules, and checks that relate the data to itself and to the room throw one Error naming
// every problem before any station builds. No JSX in this module's graph, so plain node can
// import it:   node -e "import('./src/world/content.js').then((m) => console.log(m.content.counts))"
import {
  ABOUT, SKILLS, FEATURE, PROJECTS, CATEGORIES, PORTFOLIO, EXPERIENCE, EDUCATION, RESUME,
  FEATURED_SLUGS, WRITING, CONTACT,
} from '../content/site.js';
import { CARD } from '../content/card.js';
import { CATALOG } from '../lib/catalog.js';
import { CARDS } from '../components/ghostmatch/cards.js';
import { INITIAL_STATE, MULLIGAN_OPENING, SETUP_EVENTS, COUNTER_EVENTS, EXPIRE_EVENTS } from '../components/ghostmatch/match-script.js';
import { topics } from '../lib/topics.js';
// The stations whose capacities fall out of their own geometry export them (plain modules, no DOM).
import { FIT_MIN, DOG_WORDS, FACT_PAGE } from './stations/about.js';
import { MAX_ROWS, BOARD } from './stations/skills.js';
import { proofOf, PROOF } from '../lib/skillProof.js';

// A headline as the stations read it: line breaks become spaces, plus the whole line as text.
function headline({ before, pivot, after = '' }) {
  const flat = after.replace(/\s*\n\s*/g, ' ');
  return { before, pivot, after: flat, text: (before + pivot + flat).replace(/\s+/g, ' ').trim() };
}

const MONO_EM = 0.6;  // JetBrains Mono's advance, em (MONO below)

// What the room can hold. The stations draw to these and check() holds the data to them, so a
// content edit that would not fit fails `npm run build` (scripts/check-world-content.mjs) instead of
// dropping the room in every visitor's browser. Each names where the room fixes it.
export const LIMITS = {
  landings: 7,                      // the gallery's landings, one commit each (src/world/shell.js anchors(), galleryY)
  educationPlaques: 5,              // plaques 0.95 m apart on the education bay's 5 m back wall (stations/education.js)
  // The projects exhibit (stations/projects.js): one case study's pictures hung on the bay's back wall,
  // at most `shots` (the layout tries every split into rows, 2^(n-1) of them, and below about 0.4 m a
  // picture stops reading); the title band numbers the exhibit in `projects` squares.
  hang: { shots: 9, projects: 10 },
  // The career graph over the door (stations/resume.js): EXPERIENCE to scale in time, the line HEAD
  // is on and up to `lanes` more beside it for the commits that overlap it; each commit's dates read
  // "Mon YYYY to Mon YYYY", "YYYY to YYYY" or "... to present".
  graph: { lanes: 2 },
  cardType: { em: 12, room: 352 },  // the card's type line: mono 12 px in 352 px of the 420 px card (stations/_cardface.js)
  cardMana: /^(\d+|[WUBR])$/,       // pips the card face draws: a number, U, R, W or B (stations/_cardface.js pip())
  // The duelling table (stations/table.js), per side over either way the scripted match can go.
  table: { lands: 6, creatures: 5, stack: 8, hand: 10 },
  // The study's grimoire, from stations/about.js FACT_PAGE (the layout factRows() draws), in page
  // units of w / 100: the fact rows' type shrinks to FIT_MIN and no further; a value wraps on
  // spaces in the value column, mono type x advance a character; a row is head + foot and a line
  // each, from top down to bottom. Keys are never shrunk. The headline and first paragraph
  // (proportional type, not measurable here) carry lane-izzet's estimated ceilings, with margin.
  // The ledge stands one to four dogs.
  about: {
    fitMin: FIT_MIN,
    column: 100 - 2 * FACT_PAGE.pad - FACT_PAGE.keyW,
    charW: FACT_PAGE.type * FACT_PAGE.advance,
    row: FACT_PAGE.head + FACT_PAGE.foot,
    line: FACT_PAGE.line,
    top: FACT_PAGE.top,
    bottom: FACT_PAGE.bottom,
    keyChars: Math.floor((FACT_PAGE.keyW - FACT_PAGE.keyGap) / (FACT_PAGE.keyType * (FACT_PAGE.advance + FACT_PAGE.keyTrack))),
    headlineChars: 70,
    paragraphChars: 600,
    dogWords: DOG_WORDS,
  },
  // The proof cabinet (stations/skills.js): one cubby a skill, two across and three high; a board's
  // top line holds the figure (in figShare of lineRoom) and its unit beside it, both mono, at
  // figMin and unitMin metres at least; the proof made as things within src/lib/skillProof.js
  // PROOF. The names are the page's, never the room's.
  skills: {
    rows: MAX_ROWS,
    lineRoom: BOARD.lineRoom, figShare: 0.62, gap: BOARD.gap, figMin: BOARD.figMin, unitMin: BOARD.unitMin,
    ...PROOF,
  },

};
const MONO = 0.6;  // JetBrains Mono's advance, em (every glyph; read from the @fontsource woff)

// A commit's dates as decimal years: "Nov 2025 to present", "Sep 2019 to Mar 2021", "2017 to 2025".
// A year alone starts at its start and ends at its end; "present" is now. Null when unreadable.
const MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];
export function span(time, now = new Date()) {
  const parts = String(time ?? '').split(/\s+to\s+/i);
  if (parts.length !== 2) return null;
  const one = (s, end) => {
    const t = s.trim().toLowerCase();
    if (t === 'present') return now.getFullYear() + now.getMonth() / 12 + 1 / 24;
    let m = t.match(/^([a-z]{3})[a-z]*\.?\s+(\d{4})$/);
    if (m && MONTHS.includes(m[1])) return +m[2] + MONTHS.indexOf(m[1]) / 12 + (end ? 1 / 12 : 0);
    m = t.match(/^(\d{4})$/);
    if (m) return +m[1] + (end ? 1 : 0);
    return null;
  };
  const a = one(parts[0], false);
  const b = one(parts[1], true);
  return a === null || b === null || b <= a ? null : [a, b];
}

// The career graph's lanes: HEAD's line (lane 0) runs back from HEAD through the commit that ends
// latest before each one starts; every other commit takes a lane beside it, below first (-1), then
// above (+1), then further out, the first free one. Returns [{ hash, from, to, lane }] oldest first.
export function graphLanes(experience, now = new Date()) {
  const all = experience.map((e) => ({ e, s: span(e.time, now) })).filter((x) => x.s).map((x) => ({ hash: x.e.hash, from: x.s[0], to: x.s[1], lane: null }));
  const head = all.find((x) => experience.find((e) => e.hash === x.hash)?.current) ?? all[0];
  if (!head) return [];
  const slack = 1.5 / 12;
  for (let at = head; at; ) {
    at.lane = 0;
    const before = all.filter((x) => x.lane === null && x.to <= at.from + slack && x.to > at.from - 1);
    at = before.sort((a, b) => b.to - a.to || (b.to - b.from) - (a.to - a.from))[0];
  }
  const order = [-1, 1, -2, 2, -3, 3];
  for (const x of all.filter((y) => y.lane === null).sort((a, b) => a.from - b.from)) {
    x.lane = order.find((l) => !all.some((y) => y.lane === l && y.from < x.to && x.from < y.to)) ?? 9;
  }
  return all.sort((a, b) => a.from - b.from);
}

// The stretches the career graph lights: where more than one role ran at once, as
// [{ from, to, n }] (decimal years, n roles at once, n of 2 or more), in order, a new entry wherever n
// changes. Counted over the roles before HEAD: a role on HEAD's line ends where the next on that line
// starts (a handoff month is not an overlap), and the count stops where the last of them, the role
// HEAD took over from, ends. A side line dated by year alone ("2017 to 2025") cannot say it ran
// into HEAD's first months, so HEAD is never counted.
export function overlaps(experience, now = new Date()) {
  const lanes = graphLanes(experience, now);
  const isHead = (l) => experience.find((e) => e.hash === l.hash)?.current;
  const head = lanes.find(isHead);
  const trunk = lanes.filter((l) => l.lane === 0 && l !== head).sort((a, b) => a.from - b.from);
  const stop = trunk.length ? Math.max(...trunk.map((l) => l.to)) : (head?.from ?? Infinity);
  const runs = lanes.filter((l) => l !== head).map((l) => {
    const next = l.lane === 0 ? trunk.find((x) => x.from > l.from) : null;
    return [l.from, Math.min(l.to, next ? next.from : Infinity, stop)];
  }).filter(([a, b]) => b > a);
  const cuts = [...new Set(runs.flat())].sort((a, b) => a - b);
  const out = [];
  for (let i = 0; i < cuts.length - 1; i += 1) {
    const [a, b] = [cuts[i], cuts[i + 1]];
    const n = runs.filter(([x, y]) => x <= (a + b) / 2 && (a + b) / 2 < y).length;
    if (n < 2) continue;
    const last = out[out.length - 1];
    if (last && last.n === n && last.to === a) last.to = b;
    else out.push({ from: a, to: b, n });
  }
  return out;
}

// A decimal year as "Mon YYYY"; end: true names the month a stretch's last moment falls in.
export function monthOf(t, end = false) {
  const x = end ? t - 1 / 24 : t + 1 / 24;
  const y = Math.floor(x);
  return MONTHS[Math.floor((x - y) * 12)].replace(/^./, (s) => s.toUpperCase()) + ' ' + y;
}

// How long a stretch ran, in words: "5 months", "2 years", "about 6 years".
export function lengthOf(years) {
  const months = Math.round(years * 12);
  if (months < 12) return months + (months === 1 ? ' month' : ' months');
  const whole = Math.round(months / 12);
  return (months % 12 === 0 ? '' : 'about ') + whole + (whole === 1 ? ' year' : ' years');
}

const blank = (s) => typeof s !== 'string' || s.trim() === '';
const dupes = (list) => [...new Set(list.filter((x, i) => list.indexOf(x) !== i))];

export function check(c) {
  const problems = [];
  const fail = (line) => problems.push(line);

  // Projects: every project sits in exactly one rack, and every rack has a project in it.
  const racks = c.projects.categories;
  const filed = racks.reduce((n, r) => n + r.count, 0);
  if (filed !== c.projects.list.length) fail('the project racks hold ' + filed + ' projects, PROJECTS has ' + c.projects.list.length);
  for (const p of c.projects.list) if (!racks.some((r) => r.id === p.category)) fail('project "' + p.title + '" has category ' + JSON.stringify(p.category) + ', which no rack shows');
  for (const r of racks) if (r.count === 0) fail('the ' + r.id + ' rack would be empty');
  for (const t of dupes(c.projects.list.map((p) => p.title))) fail('two projects are titled "' + t + '"');

  // The git log: one HEAD, at the top of EXPERIENCE; education has none; hashes are unique.
  const heads = c.resume.experience.filter((e) => e.current);
  if (heads.length !== 1 || !c.resume.experience[0]?.current) fail('EXPERIENCE needs exactly one current entry, first; found ' + heads.length + (c.resume.experience[0]?.current ? '' : ', and the first is not current'));
  if (c.resume.education.some((e) => e.current)) fail('an EDUCATION entry is marked current');
  const commits = c.resume.experience.length;
  if (commits > LIMITS.landings) fail('EXPERIENCE (src/content/site.js) has ' + commits + ' entries; the gallery has ' + LIMITS.landings + ' landings, one commit each (fewer is fine: the lowest landings stay bare)');
  const plaques = c.resume.education.length;
  if (plaques === 0 || plaques > LIMITS.educationPlaques) fail('EDUCATION (src/content/site.js) has ' + plaques + ' entries; the education bay holds 1 to ' + LIMITS.educationPlaques + ' plaques');
  for (const h of dupes([...c.resume.experience, ...c.resume.education].map((e) => e.hash))) fail('commit hash ' + h + ' is used twice');

  // Writing: featured posts exist in the catalog, once each; slugs are unique.
  const slugs = c.writing.posts.map((p) => p.slug);
  for (const s of dupes(slugs)) fail('catalog slug ' + s + ' is used twice');
  for (const s of dupes(c.writing.featured)) fail('featured slug ' + s + ' is listed twice');
  for (const s of c.writing.featured) if (!slugs.includes(s)) fail('featured slug ' + s + ' is not in src/lib/catalog.js');
  if (c.writing.posts.length === 0) fail('the catalog has no posts');
  const topical = c.writing.topics.reduce((n, t) => n + t.count, 0);
  if (topical !== c.writing.posts.length) fail('the writing topics hold ' + topical + ' posts, the catalog has ' + c.writing.posts.length);

  // Skills and the engine.
  for (const n of dupes(c.skills.rows.map((r) => r.name))) fail('skill ' + n + ' is listed twice');
  for (const r of c.skills.rows) if (blank(r.name) || blank(r.use) || blank(r.fig) || blank(r.unit)) fail('skill ' + JSON.stringify(r.name) + ' needs a name, a use, a proof figure (fig) and its unit');
  if (c.engine.nodes.length === 0) fail('the MTGBAN pipeline has no nodes');
  for (const n of c.engine.nodes) if (blank(n.nm) || blank(n.ss) || blank(n.glyph)) fail('a pipeline node is missing its glyph, name or subtitle');
  for (const s of c.engine.stats) if (blank(s.v) || blank(s.k)) fail('an MTGBAN stat is missing its value or label');

  // Facts, headlines and the frieze line.
  for (const [where, list] of [['about', c.about.facts], ['contact', c.contact.facts]]) {
    for (const f of list) if (blank(f.k) || blank(f.v)) fail('a ' + where + ' fact is missing its key or value');
  }
  for (const [where, h] of Object.entries({ about: c.about.headline, skills: c.skills.headline, engine: c.engine.headline, projects: c.projects.headline, resume: c.resume.headline, writing: c.writing.headline, contact: c.contact.headline })) {
    if (blank(h.before) || blank(h.pivot)) fail('the ' + where + ' headline is missing its opening words or its pivot');
  }
  if (!c.about.dachshunds) fail('the About paragraphs no longer say how many dachshunds');
  if (!c.contact.motto) fail('the frieze needs a motto after the footer’s · separator');

  // The card and the table.
  if (blank(c.card.name) || c.card.rules.length === 0 || !/^\d+\/\d+$/.test(c.card.pt)) fail('the card needs a name, rules and a power/toughness like 2/3');
  for (const m of c.card.mana) if (!/^(\d+|[WUBRG])$/.test(m)) fail('card mana symbol ' + JSON.stringify(m) + ' is not a number or a colour');
  for (const side of ['you', 'opp']) {
    const s = c.table[side];
    if (blank(s.name) || blank(s.deck) || typeof s.life !== 'number') fail('the table\'s ' + side + ' seat needs a name, a deck and a life total');
  }
  for (const id of dupes(c.table.cards.map((k) => k.id))) fail('table card id ' + id + ' is used twice');

  // What the stations lay out to a fixed size (LIMITS above): each line names the data and the limit.
  const HG = LIMITS.hang;
  if (c.projects.list.length > HG.projects) fail('PROJECTS (src/content/site.js) has ' + c.projects.list.length + ' projects; the exhibit\'s title band numbers ' + HG.projects);
  for (const p of c.projects.list) {
    const shots = (p.shots ?? []).filter((s) => s?.src);
    if (shots.length > HG.shots) fail('project "' + p.title + '" lists ' + shots.length + ' shots; the exhibit wall hangs ' + HG.shots);
    if (shots.length === 0 && !p.cover) fail('project "' + p.title + '" has no shots and no cover; the exhibit wall would be bare');
  }
  // The career graph: every commit's dates parse, and the overlaps fit its lanes.
  const spans = c.resume.experience.map((e) => ({ hash: e.hash, span: span(e.time) }));
  for (const s of spans) if (!s.span) fail('EXPERIENCE (src/content/site.js) ' + s.hash + ' has the dates ' + JSON.stringify(c.resume.experience.find((e) => e.hash === s.hash).time) + ', which the career graph cannot read ("Mon YYYY to Mon YYYY", "YYYY to YYYY", "... to present")');
  if (spans.every((s) => s.span)) {
    const lanes = graphLanes(c.resume.experience);
    const side = lanes.filter((l) => l.lane !== 0).reduce((m, l) => Math.max(m, Math.abs(l.lane)), 0);
    if (side > LIMITS.graph.lanes) fail('EXPERIENCE (src/content/site.js) overlaps itself ' + side + ' deep beside HEAD\'s line; the career graph has ' + LIMITS.graph.lanes + ' lanes beside it');
  }


  // The study, the bench and the MTGBAN case.
  const A = LIMITS.about;
  const perLine = Math.floor(A.column / (A.charW * A.fitMin));
  const lines = (v) => v.split(' ').reduce((ls, w) => {
    const last = ls[ls.length - 1];
    if (last !== undefined && last.length + 1 + w.length <= perLine) ls[ls.length - 1] = last + ' ' + w;
    else ls.push(w);
    return ls;
  }, []).length;
  for (const f of c.about.facts) {
    const long = f.v.split(' ').find((w) => w.length > perLine);
    if (long) fail('ABOUT.facts (src/content/site.js) value "' + f.v + '" has the word "' + long + '", ' + long.length + ' characters; the grimoire\'s fact column holds ' + perLine + ' a line at its smallest type');
    if (f.k.length > A.keyChars) fail('ABOUT.facts (src/content/site.js) key "' + f.k + '" is ' + f.k.length + ' characters; the grimoire\'s key column holds ' + A.keyChars);
  }
  const rowsH = c.about.facts.reduce((n, f) => n + A.row + A.line * lines(f.v), 0);
  const roomH = (A.bottom - A.top) / A.fitMin;
  if (rowsH > roomH) fail('ABOUT.facts (src/content/site.js) need ' + rowsH.toFixed(1) + ' units of the grimoire\'s right page at its smallest type; it has ' + roomH.toFixed(1) + ' (fewer or shorter facts)');
  if (c.about.headline.text.length > A.headlineChars) fail('ABOUT.headline (src/content/site.js) is ' + c.about.headline.text.length + ' characters; the grimoire\'s left page takes about ' + A.headlineChars + ' (an estimate)');
  if ((c.about.paragraphs[0] ?? '').length > A.paragraphChars) fail('ABOUT.paragraphs[0] (src/content/site.js) is ' + c.about.paragraphs[0].length + ' characters; the grimoire\'s left page takes about ' + A.paragraphChars + ' (an estimate)');
  if (!A.dogWords.includes(String(c.about.dachshunds).toLowerCase())) fail('the About copy says "' + c.about.dachshunds + ' dachshunds"; the study\'s ledge stands ' + A.dogWords.join(', ') + ' (as a word)');
  const K2 = LIMITS.skills;
  if (c.skills.rows.length === 0 || c.skills.rows.length > K2.rows) fail('SKILLS.rows (src/content/site.js) has ' + c.skills.rows.length + ' rows; the proof cabinet has ' + K2.rows + ' cubbies');
  for (const r of c.skills.rows) {
    const name = String(r.name ?? '');
    const fig = String(r.fig ?? '');
    const unit = String(r.unit ?? '');
    const figW = fig.length * MONO * K2.figMin;
    if (figW > K2.lineRoom * K2.figShare) fail('skill "' + name + '" has the proof figure "' + fig + '", ' + figW.toFixed(2) + ' m on a cabinet board at its smallest; the figure has ' + (K2.lineRoom * K2.figShare).toFixed(2) + ' m (' + Math.floor(K2.lineRoom * K2.figShare / (MONO * K2.figMin)) + ' characters)');
    const lineW = figW + K2.gap + unit.length * MONO * K2.unitMin;
    if (lineW > K2.lineRoom) fail('skill "' + name + '": "' + fig + '" with the unit "' + unit + '" needs ' + lineW.toFixed(2) + ' m on a cabinet board\'s top line at its smallest; it has ' + K2.lineRoom.toFixed(2) + ' m (a shorter unit)');
    const p = proofOf(r);
    if (p.kind === 'none') fail('skill "' + name + '" has the proof figure "' + fig + '", which the Skills grid and the cabinet cannot draw as marks: a count ("14", "20+", "2.1K") or a version ("v1.0")');
    if (p.kind === 'span' && p.n + (p.open ? 1 : 0) > K2.spanMax) fail('skill "' + name + '": ' + fig + ' ' + unit + ' is ' + p.n + ' year segments; a track holds ' + K2.spanMax);
    if (p.kind === 'field' && p.n > K2.fieldMax) fail('skill "' + name + '": ' + fig + ' ' + unit + ' is ' + p.n + ' marks; a field holds ' + K2.fieldMax + ' (blocks of a hundred, four rows of seven)');
  }

  const T = LIMITS.cardType;
  if (c.card.type.length * MONO * T.em > T.room) fail('CARD.type (src/content/card.js) "' + c.card.type + '" is ' + Math.round(c.card.type.length * MONO * T.em) + ' px on the card face; it has ' + T.room + ' px (' + Math.floor(T.room / (MONO * T.em)) + ' characters)');
  for (const m of c.card.mana) if (!LIMITS.cardMana.test(m)) fail('CARD.mana (src/content/card.js) symbol ' + JSON.stringify(m) + ' has no pip on the card face (a number, U, R, W or B)');

  // The table: every card the match can put down is in the card book, and no side outgrows the
  // table along either path (the counter landed, or the prompt left to expire). Counted as upper
  // bounds: every land played stays, every spell cast stays on the stack or the battlefield.
  const ids = new Set(c.table.cards.map((k) => k.id));
  const opening = c.table.match.opening;
  const instCard = new Map(Object.values(opening).flat().map((h) => [h.instId, h.cardId]));
  for (const [path, events] of Object.entries(c.table.match.paths)) {
    for (const e of events) if (e.cardId) instCard.set(e.instId, e.cardId);
    for (const id of new Set(instCard.values())) if (!ids.has(id)) fail('the match (src/components/ghostmatch/match-script.js) puts down card ' + id + ', which src/components/ghostmatch/cards.js does not have');
    const L = LIMITS.table;
    for (const side of ['you', 'opp']) {
      const mine = events.filter((e) => e.player === side);
      const lands = mine.filter((e) => e.type === 'LAND_DIRECT' || e.type === 'PLAY_LAND').length;
      const spells = mine.filter((e) => e.type === 'CAST' || e.type === 'CAST_DIRECT').length;
      const hand = (opening[side] ?? []).length;
      if (lands > L.lands) fail('the match (' + path + ') plays ' + lands + ' lands for ' + side + '; the table holds ' + L.lands + ' a side');
      if (spells > L.creatures) fail('the match (' + path + ') casts ' + spells + ' spells for ' + side + '; the table holds ' + L.creatures + ' permanents a side');
      if (hand > L.hand) fail('MULLIGAN_OPENING.' + side + ' deals ' + hand + ' cards; the table fans ' + L.hand + ' a side');
    }
    const stack = events.filter((e) => e.type === 'CAST' || e.type === 'CAST_DIRECT').length;
    if (stack > L.stack) fail('the match (' + path + ') casts ' + stack + ' spells; the table\'s stack holds ' + L.stack);
  }

  if (problems.length) throw new Error('FAILED: the room\'s content does not hold together:\n  ' + [...new Set(problems)].join('\n  '));
}

const SITE = 'src/content/site.js';
const art = CARD.art.replace(/^\//, '');

export const content = {
  source: {
    sections: SITE, aboutSkills: SITE, catalog: 'src/lib/catalog.js', cards: 'src/components/ghostmatch/cards.js',
    match: 'src/components/ghostmatch/match-script.js', cardFace: 'src/content/card.js', featuredAt: SITE + ' FEATURED_SLUGS',
  },
  counts: {
    projects: PROJECTS.length, experience: EXPERIENCE.length, education: EDUCATION.length,
    skills: SKILLS.rows.length, pipeline: FEATURE.nodes.length, posts: CATALOG.length,
    stamped: CATALOG.filter((p) => p.stamp).length, featured: FEATURED_SLUGS.length,
  },
  card: {
    name: CARD.name, mana: CARD.mana, type: CARD.type, rules: CARD.rules, flavor: CARD.flavor, pt: CARD.pt,
    art, artPath: 'public/' + art,
  },
  table: {
    you: { name: INITIAL_STATE.you.name, deck: INITIAL_STATE.you.deckName, life: INITIAL_STATE.you.life },
    opp: { name: INITIAL_STATE.opp.name, deck: INITIAL_STATE.opp.deckName, life: INITIAL_STATE.opp.life },
    cards: Object.values(CARDS).map((k) => Object.fromEntries(Object.entries(k).filter(([, v]) => typeof v !== 'function'))),
    // The scripted match, for check(): the opening hands and both ways it can run.
    match: { opening: MULLIGAN_OPENING, paths: { countered: [...SETUP_EVENTS, ...COUNTER_EVENTS], expired: [...SETUP_EVENTS, ...EXPIRE_EVENTS] } },
  },
  about: {
    headline: headline(ABOUT.headline),
    paragraphs: ABOUT.paragraphs,
    facts: ABOUT.facts,
    dachshunds: (ABOUT.paragraphs.join(' ').match(/(\w+) dachshunds/) ?? [])[1] ?? null,
  },
  skills: { headline: headline(SKILLS.headline), label: SKILLS.label, lede: SKILLS.lede, rows: SKILLS.rows },
  engine: {
    tag: FEATURE.tag,
    headline: headline(FEATURE.headline),
    paragraphs: FEATURE.paragraphs,
    evidence: FEATURE.stats.map((s) => s.v + ' ' + s.k).join(' · '),
    stats: FEATURE.stats,
    dag: FEATURE.dag,
    nodes: FEATURE.nodes,
    statuses: FEATURE.statuses,
  },
  projects: {
    headline: headline(PORTFOLIO.headline),
    label: PORTFOLIO.label,
    categories: CATEGORIES.filter((k) => k.id !== 'all').map(({ id, label, filter }) => ({ id, label, count: PROJECTS.filter(filter).length })),
    list: PROJECTS,
  },
  resume: { headline: headline(RESUME.headline), label: RESUME.label, experience: EXPERIENCE, education: EDUCATION },
  writing: {
    headline: headline(WRITING.headline), featured: FEATURED_SLUGS, posts: CATALOG,
    // The page's topic filter, by the rule the reading room's boxes use (src/lib/topics.js).
    topics: topics(CATALOG).map((t) => ({ id: t.id, tags: t.tags, count: t.posts.length })),
  },
  contact: {
    label: CONTACT.label,
    headline: headline(CONTACT.headline),
    lede: CONTACT.lede,
    facts: CONTACT.facts.map(({ k, v }) => ({ k, v })),
    placeholder: CONTACT.form.message.placeholder,
    footer: CONTACT.footer,
    motto: CONTACT.footer.split(' · ')[1]?.trim(),
  },
};

check(content);

export default content;
