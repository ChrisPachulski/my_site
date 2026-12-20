import { CLAIMS } from './claims.js';

// The site's words and data as plain ESM, read by the page's components and by the room
// (src/world/content.js). Every string here lives only here; no JSX, so plain node can import it.
// Headlines are in the Italic Pivot form { before, pivot, after }; a newline in a headline is a
// line break on the page.

// The role line: the hero's sub-head and the About card's first fact.
export const ROLE = 'Agent Systems · Data Platforms';

export const HERO = {
  // Three lines; a line's pivot is the ignited italic word.
  headline: [
    { before: 'Pipelines and ', pivot: 'agents' },
    { before: 'that have to' },
    { before: '', pivot: 'prove it', after: '.' },
  ],
  // Plain strings, and { strong } for the bold runs.
  lede: [
    "I'm ",
    { strong: 'Chris Pachulski' },
    ', ',
    { strong: 'Senior Economic Analyst at Wizards of the Coast' },
    ". Since December 2025, I’ve worked exclusively through AI agents. I asked Codex to audit a benchmark I’d already published. Turns out the IDs I’d given the judge told it which answers were right.",
  ],
};

export const ABOUT = {
  headline: { before: "A number you can't recompute is an ", pivot: 'opinion', after: '\nwith decimal places.' },
  // The room's grimoire sets the headline and the first paragraph on one page (about 70 and 600
  // characters), and stands as many dachshund figurines as the "<word> dachshunds" here names (one
  // to four). npm run build checks it (src/world/content.js LIMITS.about).
  paragraphs: [
    "If two reports disagree, I want to know which number I can reproduce. That habit followed me from equity research through retail data, advertising, browser telemetry and government contracting to Magic: The Gathering.",
    "Now I ask a similar question about agents. What would convince me to trust this result? In my research loop, one agent does the analysis and a separate validator tries to break it. The result waits for a human to sign off. My coding loop, Starforge, can open a pull request. Only a person can merge it.",
    "Off the clock, there’s my daughter, my son, three dachshunds, a Magic collection and another Toronto Maple Leafs season I’ve somehow convinced myself will be different.",
  ],
  // The grimoire's right page: keys of 10 characters or fewer, no word over 35, and only as many
  // rows as fit at its smallest type. npm run build checks it (src/world/content.js LIMITS.about).
  facts: [
    { k: 'role', v: ROLE },
    { k: 'current', v: 'Wizards of the Coast, Magic: The Gathering' },
    { k: 'experience', v: '7+ years shipping data systems' },
    { k: 'previously', v: 'The Providencia Group · Ad.Net · Mozilla · SPINS LLC · Consumer Edge Research' },
    { k: 'education', v: 'MBA, Hofstra · BS, Biological Sciences & Classical Studies, Creighton' },
    { k: 'location', v: 'Seattle, WA · Remote' },
  ],
};

export const SKILLS = {
  headline: { before: "Here's ", pivot: 'where', after: ' I can help.' },
  label: 'SELECT skill, proof FROM work;',
  lede: "Before I let a coding agent loose on a repo, I want to know whether the tests would catch a bad change. Starforge takes a fix out of a throwaway copy and runs the tests. If they still pass, we have a problem.",
  // One vessel each on the room's bench, which holds six; names of about 10 characters stay
  // readable. Each row's proof is a public figure (fig) and its unit: the table's Proof column and
  // the bench plate's number, never a score; every vessel stands at the same level. A fig of 5
  // characters at most, with its unit beside it on the plate. npm run build checks it
  // (src/world/content.js LIMITS.skills).
  rows: [
    { name: 'Agent ops', use: 'Find the coding agent waiting for a decision in Herdr.', fig: CLAIMS.machines.value, unit: 'machines', href: CLAIMS.machines.href },
    { name: 'Validation', use: 'Trace how a Codex audit caught answer leakage in Evergreen.', fig: CLAIMS.pairs.compact, unit: 'bench pairs', href: CLAIMS.pairs.href },
    { name: 'Platforms', use: 'Connect analytics workflows to Snowflake and Databricks at Wizards.', fig: CLAIMS.packages.value, unit: 'packages', href: CLAIMS.packages.href },
    { name: 'Audit loop', use: 'Set the conditions for stopping a research run and handing it to a validator.', fig: CLAIMS.criteria.value, unit: 'criteria', href: CLAIMS.criteria.href },
    { name: 'Game rules', use: 'Check whether either player can see cards in the other hand.', fig: '20', unit: 'games', href: '/work/grandline/' },
    { name: 'Apps', use: 'Take a household Apple TV app from rejection through resubmission.', fig: 'v1.0', unit: 'App Store', href: '/work/emerald-exchange/' },
  ],
};

// The MTGBAN feature: history, not a live system.
export const FEATURE = {
  tag: 'featured',
  headline: { before: 'MTGBAN. We built a business on the difference between two ', pivot: 'prices', after: '.' },
  paragraphs: [
    'I co-founded MTGBAN in 2017. If you wanted to buy a card from one store and sell it to another, you could check both prices before spending a dime.',
    'I designed the BigQuery warehouse from scratch. Our R pipelines collected prices, time-series models forecast movements, and a Go dashboard put the results in front of customers.',
  ],
  // At most three: one plate each on the MTGBAN plinth. npm run build checks it (LIMITS.engine).
  stats: [
    { v: CLAIMS.revenue.value, k: 'annual revenue' },
    { v: CLAIMS.customers.value, k: 'paying subs' },
    { v: '24/7', k: 'from 2017 to 2025' },
  ],
  dag: 'dag: mtgban_daily_pricing · 03:00 UTC',
  // One to five: one stage each in the MTGBAN case. npm run build checks it (src/world/content.js LIMITS.engine).
  nodes: [
  { glyph: '◉', nm: 'prices.tcgplayer',     ss: 'r · tidyverse · rvest' },
  { glyph: '◎', nm: 'prices.cardkingdom',   ss: 'r · async http' },
  { glyph: '◈', nm: 'bigquery.stage',       ss: 'sql · partition by dt' },
  { glyph: '◆', nm: 'forecast.prophet',     ss: 'r · time series ml' },
  { glyph: '◇', nm: 'notify.subscribers',   ss: 'price alerts' },
],
  statuses: { done: 'ok', active: 'run', waiting: 'queued' },
};

export { PROJECTS } from './projects.js';

export const CATEGORIES = [
  { id: 'all',  label: 'All projects',    filter: () => true },
  { id: 'open', label: 'Agent & systems', filter: p => p.category === 'open' },
  { id: 'home', label: 'For the house',   filter: p => p.category === 'home' },
];

export const PORTFOLIO = {
  headline: { before: "What I’d show you ", pivot: 'over coffee.', after: '' },
  label: 'the assignments, the checks and the results',
  lede: "These are my personal projects. If you’re curious how I work with agents, start with the reading list. I had to go back through the transcripts to find out what they’d actually read.",
};

// The room's gallery has seven landings, one commit each, HEAD at the top: at most seven entries
// (fewer leave the lowest landings bare). npm run build checks it (src/world/content.js LIMITS).
export const EXPERIENCE = [
  { hash:'c0ffee1', role:'Senior Economic Analyst', company:'Wizards of the Coast', time:'Nov 2025 to present', current: true, bullets:[
    {t:'I own the Square POS pipeline for Magic and competing card games, from tagging SKUs and weighting transactions through reporting.'},
    {t:'For the weekly business review, I check the numbers against published actuals. The console reads a Parquet copy of the warehouse and uses those same figures to fill the deck.'},
    {t:`The analysis runs on ${CLAIMS.packages.value} Python packages and ${CLAIMS.servers.value} MCP servers across Snowflake and Databricks. I use them for POS weighting, warehouse queries and the MTGJSON cache in DuckDB.`, k:CLAIMS.packages.value},
    {t:`Did mass-market sales come at the expense of hobby stores? I had an agent analyze a panel of ${CLAIMS.metros.value} metro areas and a separate validator challenge the results before human review.`, k:CLAIMS.metros.value},
    {t:'I audited, extended and scheduled the launch forecast pipeline. Training stops at the forecast date, and the published results exclude in-sample fits.'},
    {t:'I work with sales, finance, product strategy and economists on pricing, inventory and revenue reconciliation.'},
  ]},
  { hash:'b92d81a', role:'Senior Data Analyst', company:'The Providencia Group', time:'Sep 2024 to Nov 2025', bullets:[
    {t:'National Call Center reporting came to me as a set of undocumented files. I rebuilt the reports in Python and reconciled the Genesys, Salesforce, SharePoint and SuccessKPI feeds.'},
    {t:'I modeled how many people the call center needed each hour to meet its service commitments, given occupancy, shrinkage and the pace of incoming contacts.'},
  ]},
  { hash:'7ec4a09', role:'Senior Business Intelligence Analyst', company:'Ad.Net', time:'Dec 2021 to Sep 2024', bullets:[
    {t:'I wrote and maintained the Python library we used to query ClickHouse and PostgreSQL for ad reporting.'},
    {t:'Our Python and R pipelines ran on GCP and our own servers. I worked with engineering to deploy them with Airflow and Docker.'},
    {t:'I brought Salesforce and SimilarWeb data into the warehouse and Looker models and automated reporting from Jira tickets.'},
  ]},
  { hash:'3a1b7d2', role:'Senior BI Reporting Specialist (Consultant)', company:'Mozilla Firefox', time:'Apr 2024 to Aug 2024', bullets:[
    {t:'I built real-time Looker reports for digital ads, analyzed where people dropped out of the conversion funnel and automated recurring reports.'},
  ]},
  { hash:'f0c2ec1', role:'Data Engineer', company:'SPINS LLC', time:'Mar 2021 to Dec 2021', bullets:[
    {t:'I automated tests for the transformations behind client reports and worked with engineering to fix schema mismatches and speed up the ETL jobs.'},
  ]},
  { hash:'84e917b', role:'Data Analyst', company:'Consumer Edge Research', time:'Sep 2019 to Mar 2021', bullets:[
    {t:'We went from adding 15 brands a week to 300+ after I automated ingestion with Python, Selenium and BigQuery.'},
    {t:'Fuzzy and trigram matching improved brand tagging accuracy by 20%. I reported on credit card transactions in Looker for hedge funds, private equity and venture capital clients.', k:'+20%'},
  ]},
  { hash:'a1f3e4c', role:'Junior Pricing Analyst', company:'Arizona Beverages', time:'Sep 2018 to Sep 2019', bullets:[
    {t:'I compared IRI and Nielsen retail data with our costs to evaluate pricing and work out what we earned on promotions.'},
  ]},
];

// One plaque each on the room's education bay wall, which holds one to five. npm run build checks
// it (src/world/content.js LIMITS).
export const EDUCATION = [
  { hash:'edu19a', role:'Master of Business Administration (MBA)', company:'Hofstra University', time:'2019', bullets:[{t:'Data Analytics concentration, Frank G. Zarb School of Business.'}] },
  { hash:'edu17a', role:'BS, Biological Sciences & Classical Studies', company:'Creighton University', time:'2017', bullets:[{t:'Yes, really: Latin, Greek, and biochem.'}] },
];

export const RESUME = {
  headline: { before: 'Where I’ve ', pivot: 'worked', after: '.' },
  label: 'git log --oneline --graph career',
  lede: 'My first pricing job was figuring out whether a promotion paid for itself. These days I’m asking how much of a sale would have happened anyway.',
};

// The posts that get their own card on the page (the components map each slug to its card).
// Four posts lead the Writing section's featured grid.
export const FEATURED_SLUGS = [
  'the-gate-wins',
  'autonomous-research-loop',
  'the-answer-key-was-in-the-id',
  'built-for-the-remote',
];

export const WRITING = {
  headline: { before: 'Field notes from the ', pivot: 'warehouse.', after: '' },
  lede: "I’ve been writing about the things I work on since 2017. The older posts have a lot more R in them.",
};

const EMAIL = 'pachun95@gmail.com';

export const CONTACT = {
  label: 'contact',
  headline: { before: 'What needs to hold up under ', pivot: 'scrutiny?', after: '' },
  lede: "I’m interested in Staff roles leading work on agent systems and data platforms. Want a second opinion on an evaluation, a reporting discrepancy or the permissions you’ve given your agents? Send me the problem in a couple of sentences. Magic talk goes to the same inbox.",
  // The contact rows on the page, the email first.
  facts: [
    { k: 'email', v: EMAIL, href: 'mailto:' + EMAIL },
    { k: 'linkedin', v: 'in/chris-pachulski', href: 'https://www.linkedin.com/in/chris-pachulski/' },
    { k: 'github', v: 'github.com/ChrisPachulski', href: 'https://github.com/ChrisPachulski' },
  ],
  form: {
    name: { label: 'Name', placeholder: 'Ada Lovelace' },
    email: { label: 'Email', placeholder: 'you@company.com' },
    message: { label: "What's on your mind?", placeholder: 'Our agent passed the benchmark. How do we check what it actually learned?' },
    send: 'Send message',
    sending: 'Sending…',
  },
  sent: { title: 'Message received.', body: "I'll reply within 48 hours, usually faster." },
  errors: {
    failed: 'Something went wrong. Email ' + EMAIL + ' directly.',
    network: 'Network error. Email ' + EMAIL + ' directly.',
  },
  footer: '© Chris Pachulski 2026 · Built with AI agents, supervised by a wizard.',
};

// The page's chapters, in page order: each section's opening plate (src/components/Chapter.jsx)
// reads its number and label from here. MTGBAN is the one chapter
// without a number: it is the feature between Skills and Work.
export const CHAPTERS = [
  { id: 'about',     num: '01', name: 'About',   label: 'about' },
  { id: 'skills',    num: '02', name: 'Skills',  label: 'skills' },
  { id: 'feature',   num: null, name: 'MTGBAN',  label: FEATURE.tag },
  { id: 'portfolio', num: '03', name: 'Work',    label: 'case studies' },
  { id: 'resume',    num: '04', name: 'Resume',  label: 'resume' },
  { id: 'writing',   num: '05', name: 'Writing', label: 'writing' },
  { id: 'contact',   num: '06', name: 'Contact', label: CONTACT.label },
];
