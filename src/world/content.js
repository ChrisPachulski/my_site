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
import { MAX_ROWS } from './stations/skills.js';
import { LIMITS as ENGINE } from './stations/engine.js';

// A headline as the stations read it: line breaks become spaces, plus the whole line as text.
function headline({ before, pivot, after = '' }) {
  const flat = after.replace(/\s*\n\s*/g, ' ');
  return { before, pivot, after: flat, text: (before + pivot + flat).replace(/\s+/g, ' ').trim() };
}

// What the room can hold. The stations draw to these and check() holds the data to them, so a
// content edit that would not fit fails `npm run build` (scripts/check-world-content.mjs) instead of
// dropping the room in every visitor's browser. Each names where the room fixes it.
export const LIMITS = {
  landings: 7,                      // the gallery's landings, one commit each (src/world/shell.js anchors(), galleryY)
  educationPlaques: 5,              // plaques 0.95 m apart on the education bay's 5 m back wall (stations/education.js)
  // The projects vault (stations/projects.js): Open source on the upper tier, every other category
  // on the lower, each tier as wide as the 4.7 m panel. A rack is n cards and n - 1 gaps plus a pad
  // each end; racks on one tier stand `between` apart. Eight Open source cards fill the upper tier.
  lecternRack: { openCards: 8, lowTierWidth: 4.7, card: 0.5, gap: 0.06, pad: 0.08, between: 0.34 },
  writingLedge: 4,                  // covers a reading-room ledge holds: four featured below, the four newest others above (stations/writing.js)
  // The contact wall sign (stations/contact.js), 3.3 x 1.85 m: with today's three-line lede three
  // fact lines fit (the last baseline at 1.73 m); a value is mono 0.085 m type in 2.68 m; the first
  // fact is the email, cut again under the mail slot in mono 0.1 m type (62% of its 0.16 m strip)
  // with 6 px of tracking at 500 px a metre, in 2.6 m.
  contact: { facts: 3, valueEm: 0.086, valueRoom: 2.68, slotEm: 0.1, slotTrack: 6 / 500, slotRoom: 2.6 },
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
  // The bench (stations/skills.js MAX_ROWS) and the MTGBAN case (stations/engine.js LIMITS); the
  // text lengths are lane-izzet's estimated legibility floors at the close camera.
  skills: { rows: MAX_ROWS, nameChars: 10 },
  engine: { stages: ENGINE.stages, stats: ENGINE.stats, nodeChars: 30, valueChars: 8, keyChars: 34, dagChars: 100 },
};
const MONO = 0.6;  // JetBrains Mono's advance, em (every glyph; read from the @fontsource woff)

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
  for (const r of c.skills.rows) if (!(r.depth >= 0 && r.depth <= 100)) fail('skill ' + r.name + ' has depth ' + r.depth + ', outside 0 to 100');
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
  if (!/Built by hand/.test(c.contact.footer)) fail('the footer line no longer reads "Built by hand, ..."; the frieze carries it');

  // The card and the table.
  if (blank(c.card.name) || c.card.rules.length === 0 || !/^\d+\/\d+$/.test(c.card.pt)) fail('the card needs a name, rules and a power/toughness like 2/3');
  for (const m of c.card.mana) if (!/^(\d+|[WUBRG])$/.test(m)) fail('card mana symbol ' + JSON.stringify(m) + ' is not a number or a colour');
  for (const side of ['you', 'opp']) {
    const s = c.table[side];
    if (blank(s.name) || blank(s.deck) || typeof s.life !== 'number') fail('the table\'s ' + side + ' seat needs a name, a deck and a life total');
  }
  for (const id of dupes(c.table.cards.map((k) => k.id))) fail('table card id ' + id + ' is used twice');

  // What the stations lay out to a fixed size (LIMITS above): each line names the data and the limit.
  const R = LIMITS.lecternRack;
  const rackW = (n) => n * R.card + (n - 1) * R.gap + 2 * R.pad;
  const tier = (list) => list.reduce((w, r) => w + rackW(r.count), 0) + R.between * Math.max(0, list.length - 1);
  const open = racks.filter((r) => r.id === 'open');
  const low = racks.filter((r) => r.id !== 'open');
  if (open.length && open[0].count > R.openCards) fail('PROJECTS (src/content/site.js) puts ' + open[0].count + ' projects in Open source; its rack on the vault\'s upper tier holds ' + R.openCards);
  if (tier(low) > R.lowTierWidth + 1e-9) fail('PROJECTS (src/content/site.js): the racks ' + low.map((r) => r.id + ' (' + r.count + ')').join(', ') + ' need ' + tier(low).toFixed(2) + ' m on the vault\'s lower tier, which is ' + R.lowTierWidth + ' m (a card is ' + R.card + ' m)');
  const featured = c.writing.featured.length;
  const others = c.writing.posts.filter((p) => !c.writing.featured.includes(p.slug)).length;
  if (featured !== LIMITS.writingLedge) fail('FEATURED_SLUGS (src/content/site.js) has ' + featured + ' slugs; the reading room\'s lower ledge holds exactly ' + LIMITS.writingLedge);
  if (others < LIMITS.writingLedge) fail('the catalog has ' + others + ' posts that are not featured; the reading room\'s upper ledge needs ' + LIMITS.writingLedge);

  const K = LIMITS.contact;
  if (c.contact.facts.length > K.facts) fail('CONTACT.facts (src/content/site.js) has ' + c.contact.facts.length + ' lines; the contact wall sign holds ' + K.facts + ' under today\'s lede');
  for (const f of c.contact.facts) if (f.v.length * MONO * K.valueEm > K.valueRoom) fail('CONTACT.facts (src/content/site.js) value "' + f.v + '" is ' + (f.v.length * MONO * K.valueEm).toFixed(2) + ' m on the contact wall sign; it has ' + K.valueRoom + ' m (' + Math.floor(K.valueRoom / (MONO * K.valueEm)) + ' characters)');
  const email = c.contact.facts[0];
  if (!email || email.k !== 'email') fail('CONTACT.facts (src/content/site.js) must start with the email (k "email"); the mail slot cuts facts[0]');
  else if (email.v.length * (MONO * K.slotEm + K.slotTrack) > K.slotRoom) fail('the email "' + email.v + '" is ' + (email.v.length * (MONO * K.slotEm + K.slotTrack)).toFixed(2) + ' m under the contact mail slot; it has ' + K.slotRoom + ' m (' + Math.floor(K.slotRoom / (MONO * K.slotEm + K.slotTrack)) + ' characters)');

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
  if (c.skills.rows.length === 0 || c.skills.rows.length > K2.rows) fail('SKILLS.rows (src/content/site.js) has ' + c.skills.rows.length + ' rows; the bench holds 1 to ' + K2.rows + ' vessels');
  for (const r of c.skills.rows) if (r.name.length > K2.nameChars) fail('skill "' + r.name + '" is ' + r.name.length + ' characters; a bench plate stays readable to about ' + K2.nameChars + ' (an estimate)');
  const E = LIMITS.engine;
  if (c.engine.nodes.length > E.stages) fail('FEATURE.nodes (src/content/site.js) has ' + c.engine.nodes.length + ' stages; the MTGBAN case holds 1 to ' + E.stages);
  if (c.engine.stats.length > E.stats) fail('FEATURE.stats (src/content/site.js) has ' + c.engine.stats.length + ' stats; the MTGBAN plinth holds ' + E.stats + ' plates');
  for (const n of c.engine.nodes) for (const s of [n.nm, n.ss]) if (s.length > E.nodeChars) fail('pipeline stage text "' + s + '" is ' + s.length + ' characters; a stage stays readable to about ' + E.nodeChars + ' (an estimate)');
  for (const s of c.engine.stats) {
    if (s.v.length > E.valueChars) fail('MTGBAN stat value "' + s.v + '" is ' + s.v.length + ' characters; a plate stays readable to about ' + E.valueChars + ' (an estimate)');
    if (s.k.length > E.keyChars) fail('MTGBAN stat label "' + s.k + '" is ' + s.k.length + ' characters; a plate stays readable to about ' + E.keyChars + ' (an estimate)');
  }
  if (String(c.engine.dag ?? '').length > E.dagChars) fail('FEATURE.dag (src/content/site.js) is ' + String(c.engine.dag).length + ' characters; the case\'s line stays readable to about ' + E.dagChars + ' (an estimate)');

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
  },
};

check(content);

export default content;
