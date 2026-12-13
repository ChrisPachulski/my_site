// The site's words and data as plain ESM, read by the page's components and by the room
// (src/world/content.js). Every string here lives only here; no JSX, so plain node can import it.
// Headlines are in the Italic Pivot form { before, pivot, after }; a newline in a headline is a
// line break on the page.

// The role line: the hero's sub-head and the About card's first fact.
export const ROLE = 'Sr Economic Analyst · Analytics Engineer';

export const HERO = {
  // Three lines; a line's pivot is the ignited italic word.
  headline: [
    { before: 'Turning messy ', pivot: 'data' },
    { before: 'into decisions' },
    { before: 'worth ', pivot: 'shipping', after: '.' },
  ],
  // Plain strings, and { strong } for the bold runs.
  lede: [
    "I'm ",
    { strong: 'Chris Pachulski' },
    ": I turned a hobby into a career. Co-founded MTGBAN, a Magic: The Gathering arbitrage engine that grew to 500+ subscribers, while spending 7+ years shipping analytics pipelines across 5 industries for Consumer Edge, SPINS, Ad.Net, Mozilla, and Providencia. Now I'm a ",
    { strong: 'Senior Economic Analyst at Wizards of the Coast' },
    ', working on the game I built a business around.',
  ],
};

export const ABOUT = {
  headline: { before: 'Data ', pivot: 'done right', after: ' feels like the lights\nfinally coming on.' },
  // The room's grimoire sets the headline and the first paragraph on one page (about 70 and 600
  // characters), and stands as many dachshund figurines as the "<word> dachshunds" here names (one
  // to four). npm run build checks it (src/world/content.js LIMITS.about).
  paragraphs: [
    "Seven years keeping data layers honest. Pipelines that don't silently drop rows, warehouses that still compose six months in, models that survive past the second production deploy. SQL and Python daily; R when the problem actually needs a statistician.",
    "Five industries before this: government contracting, adtech, browser telemetry, CPG retail panel, equity research. Now collectibles economics at Wizards. Stack rotates. Discipline doesn't.",
    'Outside of it: my daughter, my son, three dachshunds, the perennial heartbreak of the Toronto Maple Leafs, and tinkering with Magic: The Gathering collections. Also The Emerald Exchange, the Apple TV app I built solo for my household media server. It went live on the App Store in December 2026.',
  ],
  // The grimoire's right page: keys of 10 characters or fewer, no word over 35, and only as many
  // rows as fit at its smallest type. npm run build checks it (src/world/content.js LIMITS.about).
  facts: [
    { k: 'role', v: ROLE },
    { k: 'current', v: 'Wizards of the Coast, Magic: The Gathering' },
    { k: 'experience', v: '7+ yrs shipping data systems · 5 industries' },
    { k: 'previously', v: 'The Providencia Group · Ad.Net · Mozilla · SPINS LLC · Consumer Edge Research' },
    { k: 'education', v: 'MBA, Hofstra · BS – Biological Sciences & Classical Studies, Creighton University' },
    { k: 'location', v: 'Seattle, WA · Remote' },
  ],
};

export const SKILLS = {
  headline: { before: "Here's ", pivot: 'where', after: ' I can help.' },
  label: 'SELECT * FROM tools ORDER BY depth DESC;',
  lede: "SQL and Python every day, and I mentor both. The warehouse changes with the job: Snowflake at Wizards, Azure at Providencia, BigQuery at Mozilla, ClickHouse at Ad.Net. Wizards runs on Tableau, but given the choice I build a Dash or Streamlit app over another dashboard. R is my first love, from the years before AI, and I don't get to write it much anymore.",
  // One vessel each on the room's bench, which holds six; names of about 10 characters stay
  // readable. npm run build checks it (src/world/content.js LIMITS.skills).
  rows: [
  { name: 'SQL',       use: 'Snowflake, BigQuery, ClickHouse, Azure', yrs: '7y', depth: 95, daily: true },
  { name: 'Python',    use: 'pipelines, libraries, Dash + Streamlit apps', yrs: '7y', depth: 92, daily: true },
  { name: 'BigQuery',  use: 'warehouse design, cost controls',      yrs: '5y', depth: 90 },
  { name: 'R',         use: 'forecasting, statistical analysis',    yrs: '7y', depth: 85 },
  { name: 'Looker',    use: 'LookML modeling, exec dashboards',     yrs: '5y', depth: 82 },
  { name: 'Docker',    use: 'reproducible reporting, CI',           yrs: '5y', depth: 75 },
],
};

// The MTGBAN feature: history, not a live system.
export const FEATURE = {
  tag: 'featured',
  headline: { before: 'MTGBAN. I co-founded a ', pivot: '$1.2M', after: ' arbitrage engine for Magic: The Gathering.' },
  paragraphs: [
    '500+ paying customers used our aggregated pricing to buy, sell, and hedge across a fragmented collectibles market. I designed the BigQuery warehouse from scratch, and the entire pipeline ran on Digital Ocean droplets + the R tidyverse.',
    'Time-series ML forecast price movements. A Go dashboard surfaced it all.',
  ],
  // At most three: one plate each on the MTGBAN plinth. npm run build checks it (LIMITS.engine).
  stats: [
    { v: '$1.2M', k: 'annual revenue' },
    { v: '500+', k: 'paying subs' },
    { v: '24/7', k: 'from 2017 to 2025' },
  ],
  dag: 'dag: mtgban_daily_pricing · 03:00 UTC',
  // One to five: one stage each in the MTGBAN case. npm run build checks it (src/world/content.js LIMITS.engine).
  nodes: [
  { glyph: '◉', nm: 'scrape.tcgplayer',     ss: 'r · tidyverse · rvest' },
  { glyph: '◎', nm: 'scrape.cardkingdom',   ss: 'r · async http' },
  { glyph: '◈', nm: 'bigquery.stage',       ss: 'sql · partition by dt' },
  { glyph: '◆', nm: 'forecast.prophet',     ss: 'r · time series ml' },
  { glyph: '✦', nm: 'notify.subscribers',   ss: '500+ paying users' },
],
  statuses: { done: 'ok', active: 'run', waiting: 'queued' },
};

// The room's vault racks these by category: at most eight Personal builds on the upper tier, and the
// other categories' racks together within its 4.7 m lower tier (six cards in three racks fill it).
// npm run build checks it (src/world/content.js LIMITS.lecternRack).
// `href` is the row's Visit button; `links` (optional, { label, href }) adds buttons beside it:
// an https link opens in a new tab, a /writing/<slug> link opens that post.
// `solution` is the Approach paragraph, which the room's lectern card also draws, so keep it short;
// `parts` (optional, { k, v }) are labelled paragraphs the page lists under it.
export const PROJECTS = [
  {
    title: 'Wizards of the Coast: MTG Economics & Analytics Platform',
    tag: 'Sr Economic Analyst · Nov 2025 to present',
    stack: ['Python', 'Snowflake', 'Databricks', 'DuckDB', 'pyfixest', 'XGBoost', 'FastAPI', 'React', 'MCP', 'Claude Code'],
    desc: 'Econometrics and internal tooling for Magic: The Gathering: causal studies, launch forecasting, the Square POS pipeline for Magic and its competitors, and a weekly-business-review console that fills its own deck.',
    href: null, category: 'ic',
    challenge: 'MTG spans channels, regions, and set cycles at billion-dollar scale. Decisions about pricing, inventory, mass-market expansion, and product mix need econometric rigor, not dashboards that say "line go up". The next analyst also needs to reproduce the work.',
    solution: "Built 14 installable Python packages and 7 MCP servers that power the long-running analyses, with 6,400+ tests across the repo. On top of them: the Square POS pipeline for Magic and competing card games, a weekly-business-review console that fills its own deck, distributor monitoring, a launch-forecast pipeline that never trains on the future, and causal studies run 28+ ways. Around all of it, about 350 ad hoc analysis scripts in 13 months. Partners: product strategy, sales, finance, and economists.",
    parts: [
      { k: 'Platform', v: 'Snowflake with role-based warehouse routing, an MTGJSON wrapper on a DuckDB cache, Smartsheet and Microsoft 365 sync, and MCP servers so AI agents can query the warehouse safely.' },
      { k: 'Square POS', v: 'Mine end to end, for Magic and for competing card games: ingestion of hobby-store sales with quality gates on the raw lines, SKU tagging (XGBoost on product-name embeddings, LLM labelling with a judge step, a Dash review app where a person certifies the labels), accuracy scored on blind samples and out-of-fold predictions, IPF weights that rake the store sample to the full store universe, velocity and sell-through indices, and the reporting on top.' },
      { k: 'WBR console', v: 'FastAPI and React on Databricks Apps. It reads a parquet mirror of the warehouse through DuckDB, ties every surface out to the published numbers, and fills the weekly review deck from the same reads.' },
      { k: 'Distributors', v: 'Sell-in, stock and sell-through monitored every week, fed by a retail POS ingest that reads the mailed workbooks and never replaces a week it has already loaded.' },
      { k: 'Launch forecast', v: "Audited, extended and scheduled an existing pipeline: cross-validation splits by release order so no model trains on the future, and an as-of replay so a launched set's published forecast is never an in-sample fit." },
      { k: 'Causal studies', v: "Mass-market vs. core-hobby cannibalization across 28+ identification strategies (TWFE, first-differenced, Bartik IV, distance IV, Oster bounds, synthetic control, causal forest, Bayesian); the effect of in-store events on store sales with imputation difference-in-differences, Callaway-Sant'Anna, honest-DiD bounds, and interval coverage checked by simulation; a price-elasticity model with clustered standard errors feeding planning scenarios." },
      { k: 'Pre-registration', v: 'One study registered end to end: criteria and decision rule checksummed before the data, and a ledger that reconciles every written number to its evidence.' },
    ],
    metrics: [
      { v: '14', k: 'Internal Python packages' }, { v: '7', k: 'MCP servers' },
      { v: '6,400+', k: 'Test functions' }, { v: '28+', k: 'Econometric strategies' },
    ],
  },
  {
    title: 'The Providencia Group: ORR National Call Center Platform',
    tag: 'Sr Data Analyst · Sep 2024 to Nov 2025',
    stack: ['Python', 'R', 'Genesys Cloud', 'Salesforce', 'SharePoint', 'Microsoft 365', 'Unanet', 'SuccessKPI', 'PowerShell'],
    desc: "Data + reporting platform for a federal children's-safety hotline: trafficking, abuse, runaway, and safety case reporting for the Office of Refugee Resettlement.",
    href: null, category: 'ic',
    challenge: 'The ORR National Call Center ran on undocumented scripts and brittle spreadsheets. Trafficking, abuse, and runaway reports, plus the staffing decisions behind them, were being made on stale numbers, with no reproducibility and no clean handoff path for the next analyst.',
    solution: 'Designed and shipped two internal Python packages (tpg_functions + tpg_reporting) plus a parallel R mirror, covering Genesys, Salesforce, SharePoint, Outlook/Teams, and Unanet. Wrote 19 production ETL scripts on 20 scheduled jobs spanning daily, weekly, and monthly cadences. Built agent performance bucketing (occupancy + idle/interacting/not-responding components), cross-system ID validation, and missing-data monitoring. A single PowerShell installer bootstraps the full stack end-to-end for the next analyst: Python, VS Code, 270+ deps, isolated venv.',
    metrics: [
      { v: '168', k: 'Utility functions authored' }, { v: '19', k: 'Production ETL scripts' },
      { v: '20', k: 'Scheduled jobs (24/7)' }, { v: '6', k: 'External systems integrated' },
    ],
  },
  {
    title: 'MTGBAN: Collectibles Pricing & Forecasting Platform',
    tag: 'Co-founder · 2017 to 2025',
    stack: ['R', 'tidyverse', 'BigQuery', 'H2O AutoML', 'Prophet', 'RSelenium', 'Docker', 'Digital Ocean', 'Go'],
    desc: 'Eight years of continuous shipping. 38+ production R scripts (~26K LOC) that ran a multi-TCG pricing, forecasting, and distribution platform for 500+ paying subscribers.',
    href: null, category: 'founded',
    challenge: 'Collectibles markets fragment across 20+ marketplaces, six different trading-card games, and multiple grading authorities (PSA, Beckett). Pricing data is dirty, latent, and sold piecemeal. Serious traders, stores, and speculators lose spread to information asymmetry.',
    solution: "Built the full stack from scratch. A BigQuery warehouse (gaeas-cradle) anchored the data layer. RSelenium + httr/rvest scrapers pulled every major vendor: TCGplayer, Card Kingdom, Cardsphere, CK Buylist, MTGJSON, Scryfall. They covered MTG, Pokemon, Yu-Gi-Oh, One Piece, Lorcana, and Flesh and Blood, plus PSA and Beckett for graded cards. Forecasting was an H2O AutoML ensemble (GBM + Deep Learning) alongside Prophet for time-series. Community sentiment on Discord was mined with tidytext + NRC. A Twitter bot auto-distributed signals, MTGBAN's own API fed paying subscribers, and a Go dashboard surfaced it all. Dockerized and ran 24/7 on Digital Ocean from 2017 to 2025.",
    metrics: [
      { v: '$1.2M', k: 'Annual revenue' }, { v: '500+', k: 'Paying subscribers' },
      { v: '8 yrs', k: 'In continuous production' }, { v: '6', k: 'TCGs covered' },
    ],
  },
  {
    title: 'Mozilla Firefox: Ad Performance Analytics',
    tag: 'Consultant · Apr to Aug 2024', stack: ['Looker', 'BigQuery', 'SQL', 'Funnel analysis'],
    desc: 'Looker dashboards on BigQuery for digital ad performance, plus funnel analysis, for a top-5 browser.',
    href: null, category: 'consulting',
    challenge: 'Reporting on digital ad performance was manual work, and the team wanted a current read on campaigns, audience behavior and ad spend.',
    solution: 'Built Looker dashboards on BigQuery that show digital ad performance as it happens. Ran funnel analysis on the ad campaigns, automated the recurring reports, and took the ad hoc questions on audience behavior and ad spend.',
    metrics: [{ v: 'Apr–Aug', k: '2024 engagement' }, { v: 'Looker', k: 'Dashboards' }, { v: 'BigQuery', k: 'Warehouse' }, { v: 'Funnel', k: 'Campaign analysis' }],
  },
  {
    title: 'Ad.Net: Centralized Python Reporting Library',
    tag: 'Sr BI Analyst · 2021 to 2024',
    stack: ['Python', 'Looker', 'ClickHouse', 'PostgreSQL', 'Airflow', 'Docker', 'Jira API'],
    desc: 'A centralized Python library for querying, reporting on and exploring large-scale advertising data.',
    href: null, category: 'ic',
    challenge: 'Large advertising datasets, several source systems, and reporting that had to come out the same way every time.',
    solution: 'Developed and maintained a centralized Python library for querying, reporting and exploration, and ran the pipelines behind it on Python, R, Airflow, Docker and Bash across GCP and internal environments. Integrated Salesforce, SimilarWeb and third-party APIs into warehouse models on ClickHouse and PostgreSQL. Built Looker dashboards and semantic models for campaign and ad group performance, automated Jira report generation through its API, and forecast publisher and advertiser performance with H2O.',
    metrics: [{ v: '1', k: 'Centralized Python library' }, { v: 'Looker', k: 'Dashboards + semantic models' }, { v: 'H2O', k: 'Publisher + advertiser forecasts' }, { v: '2021–24', k: 'Dec 2021 to Sep 2024' }],
  },
  {
    title: 'The Emerald Exchange: Household Streaming Server + Apple TV App',
    tag: 'Personal build · 2026',
    stack: ['Swift', 'tvOS', 'Rust', 'React', 'Python', 'Docker'],
    desc: 'A self-hosted streaming platform my household runs end to end, with a native Apple TV app that is live on the App Store.',
    href: 'https://github.com/ChrisPachulski/theemeraldexchange', category: 'open',
    links: [{ label: 'App Store', href: 'https://apps.apple.com/us/app/the-emerald-exchange/id6775030593' }, { label: 'Read the post', href: '/writing/built-for-the-remote' }],
    challenge: 'Five operator UIs stood between my family and a movie, and a new title got requested by texting me.',
    solution: 'It started as one bookmark that replaced the five. Then the Watch button stopped opening Plex, which meant building the server: a Rust library scanner, a Rust transcoder that hardware-encodes on the NAS, and a recommender that never leaves the box. The contract that authorizes a stream exists in four languages (Rust, Node, Python, Swift), and all four pass the same test vectors in CI. The Swift binding carries the native tvOS and iOS app. Apple rejected it in September 2026. Version 1.0 went live on the Apple TV App Store on December 11, 2026. The server repo is public; the app is proprietary.',
    metrics: [
      { v: 'v1.0', k: 'Apple TV App Store' }, { v: '4', k: 'Languages, one contract' },
      { v: '5', k: 'Operator UIs replaced' }, { v: '82K', k: 'Lines of Swift (Oct 2026)' },
    ],
  },
  {
    title: "Raine's Handbook: One Link to Run the House",
    tag: 'Personal build · 2026',
    stack: ['React', 'TypeScript', 'Vite', 'Netlify Identity', 'Offline cache'],
    desc: "A phone-first handbook I built before our second child was born, so the person running our house could do it one-handed. It answers four questions and refuses to do anything else.",
    href: 'https://raineshandbook.com/demo', category: 'open',
    links: [{ label: 'Read the post', href: '/writing/one-link-to-run-the-house' }],
    challenge: "The second baby was due in June, and someone we trust was about to run the house: a three-year-old and three dogs. Everything she needed would fit in a binder, and nobody opens a binder at 5pm with a toddler melting down.",
    solution: "Every screen answers one of four questions: what is happening right now, where is the thing I need, what does the three-year-old mean by that word, and what do I do if something goes wrong. It opens on right now. The Translate page is a searchable dictionary of her private language. The emergency page calms the reader before it instructs, and it loads first, with or without signal. Nothing private is in the code: the address and door codes live in server-side config and reach only an invited, signed-in phone. The link here opens a demo on sample data. It is about 10,400 lines across 95 files, built in three and a half weeks and finished right before the baby arrived.",
    metrics: [
      { v: '4', k: 'Questions it answers' }, { v: '33', k: 'Toddler-isms decoded' },
      { v: '~10.4K', k: 'Lines across 95 files' }, { v: '3.5 wks', k: 'To build' },
    ],
  },
  {
    title: "A Family Tree Built on Primary Records",
    tag: 'Personal build · 2026',
    stack: ['Python', 'Playwright', 'Chromium', 'Research agents'],
    desc: "A research pipeline that goes and gets the actual documents, and a viewer that shows its own confidence. 167 ancestors, about 64% of them resting on a scan of the certificate or act.",
    href: null, category: 'open',
    links: [{ label: 'Read the post', href: '/writing/not-found-beats-a-guess' }],
    challenge: "Most consumer genealogy is a slot machine dressed as research: click a hint, inherit a stranger's guesses. Four generations later none of it is load-bearing.",
    solution: "The records sit behind browsers, not paywalls, so the engine drives a real Chromium through Playwright and keeps its session between runs. Fleets of research agents work on top of it, more than a hundred in the first push, and a second agent tries to knock down each claim before it counts. Every node gets a grade on the way in: primary record, public, aggregator, inferred, or not yet found. A guess renders dashed and a primary record renders solid. The viewer is 118 lines of standard-library Python. Living people get public facts only, and the walls I did not get past are listed in the post.",
    metrics: [
      { v: '167', k: 'Ancestor nodes' }, { v: '~64%', k: 'On a primary record image' },
      { v: '11', k: 'Heritage origins' }, { v: '118', k: 'Lines in the viewer' },
    ],
  },
  {
    title: "herdr-world: A 3D Hangar Over Every Coding Agent",
    tag: 'Open source · 2026',
    stack: ['Three.js', 'Node', 'Herdr', 'Blender', 'ES modules'],
    desc: "A first-person hangar on top of Herdr: each machine is a bay, each workspace a ship, each agent a session aboard. The one waiting on me raises its question over its ship.",
    href: 'https://github.com/ChrisPachulski/herdr-world', category: 'open',
    links: [{ label: 'Read the post', href: '/writing/every-workspace-is-a-spaceship' }],
    challenge: "Five machines run coding agents for me at once. A list of terminals does not tell me which one is waiting.",
    solution: "No build step and no dependencies in the bridge: 1,735 lines of plain Node that run the herdr command for everything. Thirty-two ships with rooms you can walk, and a session window that reads a terminal as a conversation. A ship rebuild merges only when it beats the live one on a frozen, blind scoring instrument. Of 19 scored both ways, 18 won, and the nineteenth was not merged. One test still fails, and it fails on an untouched checkout too.",
    metrics: [
      { v: '32', k: 'Walkable ships' }, { v: '1,646', k: 'Tests passing' },
      { v: '0', k: 'Bridge dependencies' }, { v: '18/19', k: 'Rebuilds that beat the live ship' },
    ],
  },
  {
    title: "recask: Apple Silicon Programs, Run on an Intel Mac",
    tag: 'Open source · 2026',
    stack: ['Python', 'C', 'arm64', 'x86-64', 'Mach-O', 'clang'],
    desc: "A static recompiler. It lifts every arm64 function in a macOS program to C, compiles that for x86-64, and links one native executable. The arm64 code never runs.",
    href: 'https://github.com/ChrisPachulski/recask', category: 'open',
    links: [{ label: 'Read the post', href: '/writing/a-rosetta-in-reverse' }],
    challenge: "Rosetta 2 lets Apple silicon run Intel apps. It does not run the other way. Hand my Intel iMac a program built only for arm64 and it answers \"Bad CPU type in executable\".",
    solution: "It translates ahead of time and does not emulate, so the output is an ordinary program I can diff against a native build. Most of the 26 test beds do exactly that. It runs four real programs today: Hex, LLVM's clang 23 (23.3M instructions lifted, objects byte-identical to the native compiler's), SQLite (byte-identical output), and Apple's MLX on CPU. SQLite's test script takes about 1.5 times its native time. The price: code a program writes while it runs, like a JIT, is out of reach, and translating a large program takes the better part of an hour.",
    metrics: [
      { v: '23.3M', k: 'Instructions lifted (clang)' }, { v: '1.5×', k: 'Native time on SQLite' },
      { v: '26', k: 'Test beds' }, { v: '4', k: 'Real programs run' },
    ],
  },
  {
    title: "Grandline: A Card Table With Every Card Owned",
    tag: 'Personal build · 2026',
    stack: ['Tauri 2', 'TypeScript', 'PixiJS', 'WebGPU', 'Python', 'tsc-rs'],
    desc: "A desktop client for the One Piece Card Game that I am building for myself: a duel against an AI, a deck builder that checks the Comprehensive Rules, and a collection where every card is owned. No store, no packs, no currency.",
    href: null, category: 'open',
    links: [{ label: 'Read the post', href: '/writing/every-card-owned' }],
    challenge: "I wanted a card table and a deck box. So the scope dropped the store, the packs and the currencies, and kept the duel, the decks and the collection.",
    solution: "The rules engine is 7,419 lines of standard-library Python that the app runs as its own process and talks to in JSON lines, under a 1,043-line protocol. Card behaviour is data, and the AI \"never reads a card number.\" A seat is never sent a card it may not see, and the AI is held to the same rule: it searches over hands redealt from what it could know. The stack was picked by a trial instead of an argument: Tauri 2 with PixiJS on WebGPU against all-Rust Bevy, timed at 120 Hz. Two stages are built: the duel against the AI, then deck pick, the builder and the collection. Network play and a Rust port of the engine are still ahead.",
    metrics: [
      { v: '7,419', k: 'Lines in the rules engine' }, { v: '1,043', k: 'Lines of protocol' },
      { v: '2', k: 'Stages built' }, { v: '112', k: 'Decisions in 2.5 s, fast AI' },
    ],
  },
  {
    title: "Autonomous Research Loop: Econometrics That Audits Itself",
    tag: 'Personal build · 2026',
    stack: ['Claude Code', 'Python', 'Zotero', 'Subagents'],
    desc: "A loop inside Claude Code that takes an analysis script and a research question, iterates until ten convergence criteria hold at once, then hands the result to a validator whose job is to prove it wrong.",
    href: null, category: 'open',
    links: [{ label: 'Read the post', href: '/writing/autonomous-research-loop' }],
    challenge: "An agent will stop at the first plausible coefficient. Plausible is not the bar for a causal claim.",
    solution: "Iteration 1 is gated on mandatory diagnostics. From iteration 3, roughly every two iterations, an eight-category referee audit runs with a literature check against my Zotero library. The loop stops only when all ten criteria are true together: every referee finding resolved or documented, headline numbers stable across two iterations, every quoted coefficient pulled from a live script run. Then a separate validator runs three phases in parallel: assumption extraction, a blind replication by an agent with restricted tools, and counter-narratives for each headline finding. A declared convergence means the process ran to completion. It does not mean the analysis is right.",
    metrics: [
      { v: '10', k: 'Convergence criteria' }, { v: '8', k: 'Referee audit categories' },
      { v: '3', k: 'Validator phases' }, { v: '6 wks', k: 'Of iterative building' },
    ],
  },
  {
    title: "mortgage-ops: The LLM Never Owns a Number",
    tag: 'Personal build · 2026',
    stack: ['Python', 'Decimal', 'Pydantic', 'numpy_financial', 'Claude Code'],
    desc: "A mortgage analyzer where Claude routes the question and narrates the answer, and deterministic Python computes every dollar, rate and breakeven.",
    href: null, category: 'open',
    links: [{ label: 'Read the post', href: '/writing/math-correctness-first-mortgage-ops' }],
    challenge: "Ask an LLM for a mortgage payment and it gives one that is roughly right. Roughly right is the failure: the answer reads fine and is off by enough to change the decision.",
    solution: "The skill opens with one rule and zero exceptions: every figure comes from a script invocation, never from the model. Nine modes route to seven engines, ARM simulation and estimated APR under Reg Z Appendix J among them: Decimal everywhere, a Pydantic boundary, tests pinned to oracles. Eleven rule modules each cite the regulation they implement, from ATR/QM to the VA funding fee.",
    metrics: [
      { v: '7', k: 'Math engines' }, { v: '9', k: 'Routed modes' },
      { v: '11', k: 'Cited rule modules' }, { v: '0', k: 'Numbers the LLM computes' },
    ],
  },
  {
    title: 'Consumer Edge: Brand / NAICS Auto-Tagging Pipeline',
    tag: 'Data Analyst · Sep 2019 to Mar 2021',
    stack: ['R', 'tidyverse', 'RSelenium', 'BigQuery', 'Google Sheets API', 'Digital Ocean', 'rvest', 'Looker'],
    desc: 'Automated my own job. 23 R scripts, ~33K LOC, replacing manual brand classification with a scraping + rule-based NLP pipeline feeding a credit-card transaction panel used by banks.',
    href: null, category: 'ic',
    challenge: "Consumer Edge sold credit-card transaction analytics to financial institutions. The bottleneck was humans. Every new brand had to be looked up, NAICS-classified, and channel-assigned by hand before it could enter a client dashboard. Onboarding lagged, accuracy varied by analyst, and I was the constraint.",
    solution: "Built a full R/tidyverse pipeline: RSelenium on a remote Docker chromedriver farm (Digital Ocean) scrapes Google results and company \"About Us\" pages; a large rule-based NLP classifier runs against the scraped text to assign NAICS codes and channels; Selenium form-fills auto-submit the resulting brand entries back into CEI's internal platform. BigQuery and Google Sheets as the data layer, a Friday publishment bot for weekly deliverables, and an ARIMA model for forward-looking brand demand signals. 48 industry verticals covered. Repo is literally named \"Automating_My_Position.\"",
    metrics: [{ v: '20×', k: 'Brand entries / week' }, { v: '+20%', k: 'Tagging accuracy' }, { v: '33K', k: 'LOC of R authored' }, { v: '48', k: 'Industry verticals' }],
  },
];

export const CATEGORIES = [
  { id: 'all',        label: 'All projects',  filter: () => true },
  { id: 'founded',    label: 'Founded',       filter: p => p.category === 'founded' },
  { id: 'ic',         label: 'IC work',       filter: p => p.category === 'ic' },
  { id: 'consulting', label: 'Consulting',    filter: p => p.category === 'consulting' },
  { id: 'open',       label: 'Personal builds', filter: p => p.category === 'open' },
];

export const PORTFOLIO = {
  headline: { before: "A curated list of the work I'd show you ", pivot: 'over coffee.', after: '' },
  label: 'what shipped, and what it moved',
  lede: "Projects where I've built something that outlasted me, or moved a number that mattered. Click any row for the challenge, the shape of the solution, and the numbers.",
};

// The room's gallery has seven landings, one commit each, HEAD at the top: at most seven entries
// (fewer leave the lowest landings bare). npm run build checks it (src/world/content.js LIMITS).
export const EXPERIENCE = [
  { hash:'c0ffee1', role:'Senior Economic Analyst', company:'Wizards of the Coast', time:'Nov 2025 to present', current: true, bullets:[
    {t:'Built the platform the analysis runs on: 14 installable Python packages and 7 MCP servers over Snowflake and Databricks', k:'14'},
    {t:'Own the Square POS pipeline end to end for Magic and competing card games: ingestion, SKU tagging, ML models, weighting and reporting'},
    {t:'Shipped a weekly-business-review console that reads a parquet mirror of the warehouse, ties out to the published numbers, and fills the weekly review deck from the same reads'},
    {t:'Causal studies on channels, pricing and in-store events: difference-in-differences, IV, synthetic control, 28+ identification strategies on one question', k:'28+'},
    {t:'Audited, extended and scheduled a launch-forecast pipeline where no model trains on the future and no published forecast is an in-sample fit'},
    {t:'Partner with product strategy, sales, finance, and economists; about 350 ad hoc analysis scripts in 13 months', k:'350'},
  ]},
  { hash:'b92d81a', role:'Senior Data Analyst', company:'The Providencia Group', time:'Sep 2024 to Nov 2025', bullets:[
    {t:'End-to-end reporting pipelines for the National Call Center across Genesys, Salesforce, SharePoint, SuccessKPI'},
    {t:'Rebuilt NCC reporting into a modular, version-controlled Python pipeline'},
    {t:'Dynamic staffing models using occupancy, shrinkage, and contact pacing'},
  ]},
  { hash:'7ec4a09', role:'Senior Business Intelligence Analyst', company:'Ad.Net', time:'Dec 2021 to Sep 2024', bullets:[
    {t:'Looker dashboards for campaign + ad group performance'},
    {t:'Centralized Python library for reporting, querying, and exploration'},
    {t:'Jira API templates and scripts for automated report generation'},
    {t:'Salesforce + SimilarWeb integrated to uncover opportunities'},
    {t:'Docker, Anaconda, ClickHouse, PostgreSQL, R/H2O for forecasting'},
  ]},
  { hash:'3a1b7d2', role:'Senior BI Reporting Specialist (Consultant)', company:'Mozilla Firefox', time:'Apr 2024 to Aug 2024', bullets:[
    {t:'Looker dashboards for real-time digital ad performance'},
    {t:'Funnel analysis optimizing conversion rates'},
    {t:'Automated reporting, reducing manual effort significantly'},
    {t:'Ad-hoc analyses on audience behavior and ad spend'},
  ]},
  { hash:'f0c2ec1', role:'Data Engineer', company:'SPINS LLC', time:'Mar 2021 to Dec 2021', bullets:[
    {t:'Automated testing scripts ensuring data accuracy across platforms'},
    {t:'Optimized data operations, sourcing, and software performance'},
    {t:'Enhanced QA processes through automated test frameworks'},
  ]},
  { hash:'84e917b', role:'Data Analyst', company:'Consumer Edge Research', time:'Sep 2019 to Mar 2021', bullets:[
    {t:'Credit card transaction data: automated brand entry from 15→300 / week', k:'20×'},
    {t:'Daily calls with financial institutions for onboarding and reviews'},
    {t:'Custom Looker dashboards for external client presentations'},
    {t:'Improved NLP brand tagging: model accuracy up 20%', k:'+20%'},
  ]},
  { hash:'a1f3e4c', role:'Co-Founder', company:'MTGBAN', time:'2017 to 2025', bullets:[
    {t:'Hobby-turned-business: built a Magic: The Gathering arbitrage engine while working day-jobs'},
    {t:'500+ paying customers using aggregated pricing', k:'500+'},
    {t:'Drove over $1.2M annual revenue for Magic: The Gathering products', k:'$1.2M'},
    {t:'Designed and implemented BigQuery warehouse from the ground up'},
  ]},
];

// One plaque each on the room's education bay wall, which holds one to five. npm run build checks
// it (src/world/content.js LIMITS).
export const EDUCATION = [
  { hash:'edu25b', role:'Google Advanced Data Analytics Certification', company:'Google', time:'2025', bullets:[{t:'Capstone: portfolio-ready ML case study'}] },
  { hash:'edu25a', role:'Google Data Analytics Certification', company:'Google', time:'2025', bullets:[{t:'Foundations of data analysis and BI tooling'}] },
  { hash:'edu22a', role:'Full R Track Certifications', company:'Business Science University', time:'2022', bullets:[{t:'Shiny apps, time-series forecasting, tidymodels'}] },
  { hash:'edu19a', role:'Master of Business Administration (MBA)', company:'Hofstra University', time:'2019', bullets:[] },
  { hash:'edu17a', role:'BS – Biological Sciences & Classical Studies', company:'Creighton University', time:'2017', bullets:[{t:'Yes, really: Latin, Greek, and biochem.'}] },
];

export const RESUME = {
  headline: { before: 'Seven years of ', pivot: 'shipping', after: '.' },
  label: 'git log --oneline --graph career',
  lede: 'A git log of the work. Most recent at top, HEAD marked. Government contracting, adtech, browser telemetry, CPG retail panel, and equity research, plus the startup I co-founded and ran from 2017 to 2025.',
};

// The posts that get their own card on the page (the components map each slug to its card).
// Exactly four: the room's lower reading ledge holds four covers. npm run build checks it
// (src/world/content.js LIMITS.writingLedge).
export const FEATURED_SLUGS = [
  'the-gate-wins',
  'autonomous-research-loop',
  'the-model-was-a-coin-flip',
  'built-for-the-remote',
];

export const WRITING = {
  headline: { before: 'Field notes from the ', pivot: 'warehouse.', after: '' },
  lede: 'Practical write-ups, mostly Python and SQL, lately with a coding agent in the loop. The older ones are in R. I write them as I solve them.',
};

const EMAIL = 'pachun95@gmail.com';

export const CONTACT = {
  label: 'contact',
  headline: { before: "Let's ", pivot: 'go.', after: '' },
  lede: "Hiring for analytics, BI, or data-engineering work? Need help designing a warehouse from scratch, or rescuing one that's on fire? I answer every genuine email.",
  // The room's contact wall holds three of these, the email first (the mail slot cuts it, 36
  // characters at most); a value fits in 51 characters. npm run build checks it (src/world/content.js LIMITS.contact).
  facts: [
    { k: 'email', v: EMAIL, href: 'mailto:' + EMAIL },
    { k: 'linkedin', v: 'in/chris-pachulski', href: 'https://www.linkedin.com/in/chris-pachulski/' },
    { k: 'github', v: 'github.com/ChrisPachulski', href: 'https://github.com/ChrisPachulski' },
  ],
  form: {
    name: { label: 'Name', placeholder: 'Ada Lovelace' },
    email: { label: 'Email', placeholder: 'you@company.com' },
    message: { label: "What's on your mind?", placeholder: 'A warehouse on fire, a dashboard to rescue, a coffee chat...' },
    send: 'Send message',
    sending: 'Sending…',
  },
  sent: { title: 'Message received.', body: "I'll reply within 48 hours, usually faster." },
  errors: {
    failed: 'Something went wrong. Email ' + EMAIL + ' directly.',
    network: 'Network error. Email ' + EMAIL + ' directly.',
  },
  footer: '© Chris Pachulski 2026 · Built by hand, no frameworks harmed.',
};
