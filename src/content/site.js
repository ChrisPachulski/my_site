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

// Only personal builds go here, never career entries (those live in EXPERIENCE). The room's vault
// racks these by category: at most eight 'open' cards on the upper tier, and the other categories'
// racks together within its 4.7 m lower tier (six cards in three racks fill it).
// `shots` (5+ each, { src, alt, caption }) is the row's Proof strip: real captures only.
// npm run build checks it (src/world/content.js LIMITS.lecternRack).
// `href` is the row's Visit button; `links` (optional, { label, href }) adds buttons beside it:
// an https link opens in a new tab, a /writing/<slug> link opens that post.
// `solution` is the Approach paragraph, which the room's lectern card also draws, so keep it short;
// `parts` (optional, { k, v }) are labelled paragraphs the page lists under it.
export const PROJECTS = [
  {
    title: "The Emerald Exchange: Household Streaming Server + Apple TV App",
    tag: "Live on the App Store · 2026",
    stack: ["Swift","tvOS","Rust","React","Python","Docker"],
    desc: "A media server my household runs on our own NAS, and the Apple TV app that plays it. The app is free on the App Store.",
    href: "https://apps.apple.com/us/app/the-emerald-exchange/id6775030593", category: "home",
    links: [{"label":"Server repo","href":"https://github.com/ChrisPachulski/theemeraldexchange"},{"label":"Read the post","href":"/writing/built-for-the-remote"}],
    challenge: "My family had five operator UIs between them and a movie, and asking for a new title meant texting me.",
    solution: "It started as one bookmark that replaced the five. Then the Watch button stopped opening Plex, so I built the server: a Rust library scanner, a Rust transcoder that hardware-encodes on the NAS, and a recommender that never leaves the box. The contract that authorizes a stream exists in Rust, Node, Python and Swift, and all four pass the same test vectors in CI. The Swift binding carries the tvOS and iOS app. Apple rejected it in September 2026, and version 1.0 went live on the Apple TV App Store on December 11. The server repo is public; the app is not.",
    metrics: [{"v":"v1.0","k":"Apple TV App Store"},{"v":"4","k":"Languages, one contract"},{"v":"5","k":"Operator UIs replaced"},{"v":"82K","k":"Lines of Swift (Oct 2026)"}],
    shots: [
      { src: "/img/projects/emerald-exchange/01-appletv-home.webp", w: 1600, h: 900, alt: "Apple TV home screen of The Emerald Exchange. The title The Lantern Tide is shown large above a Continue Watching shelf of illustrated poster cards (The Lantern Tide, A Map of June, Eight Little Orbits, Saffron Heights, Bluewater Waltz, Clouds for Mira, Pine and Paper). The top bar shows a Home tab with For You and Activity switches.", caption: "Apple TV home: Continue Watching shelf with illustrated sample posters, The Lantern Tide in focus." },
      { src: "/img/projects/emerald-exchange/02-appletv-movies.webp", w: 1600, h: 900, alt: "Apple TV Movies library grid showing sixteen illustrated titles in two rows, including Beyond Snowbell, Bluewater Waltz (focused and enlarged), The Citrus Season, Clouds for Mira, The Copper Line, Eight Little Orbits, Half a Sky and Rain at Fern House, each with its year. Search, Sort Title and Show All controls sit along the top.", caption: "The Movies library grid with the focused poster enlarged, sorted by title." },
      { src: "/img/projects/emerald-exchange/03-appletv-tv-shows.webp", w: 1600, h: 900, alt: "Apple TV TV Shows screen. The headline show Astra and Finch is shown with a two-line synopsis above a Recently Added in TV Shows shelf of illustrated posters such as Mossmere, Little Blue Harbor, Skydown Sundays and The Glass Orchard. Recommended and Library tabs sit at the top.", caption: "The TV Shows tab with Astra and Finch in focus and a shelf of recently added illustrated shows." },
      { src: "/img/projects/emerald-exchange/04-appletv-player.webp", w: 1600, h: 900, alt: "Apple TV full-screen player showing an illustrated lighthouse scene at dusk. Top left reads The Lantern Tide, 2026, 6 minutes, HD; top right shows the clock 1:40 PM and Ends at 1:43 PM. At the bottom are a pause button, five control icons, a progress bar at 2:28 and 3:31 remaining.", caption: "The player at 2:28 of a six-minute film with the transport controls and a progress bar." },
      { src: "/img/projects/emerald-exchange/05-app-store-page.webp", w: 1600, h: 1000, alt: "App Store for TV page for The Emerald Exchange, tagline Your self-hosted media, Only for Apple TV, Free. Below are age rating 4+, category Entertainment, language English, size 66 MB, and the first two Apple TV screenshots (a home screen with public-domain films and a Big Buck Bunny detail page), then the start of the description: a native iPhone, iPad and Apple TV client for the media server you own and run.", caption: "The live App Store page: free, Apple TV only, 4+, with the first two Apple TV screenshots." },
      { src: "/img/projects/emerald-exchange/06-iphone-home.webp", w: 737, h: 1600, alt: "iPhone Home screen of The Emerald Exchange: a NASA Explorers resume card (S4 E1) with a Resume button, a Continue Watching row (NASA Explorers, Duck and Cover, Caminandes) and a Recently Added Movies row, with a bottom tab bar of Home, Search, TV Shows, Movies and Settings.", caption: "The iPhone app home: a resume card, Continue Watching and Recently Added Movies shelves." },
    ],
  },
  {
    title: "recask: Apple Silicon Programs, Run on an Intel Mac",
    tag: "Open source · 2026",
    stack: ["Python","C","arm64","x86-64","Mach-O","clang"],
    desc: "A static recompiler. It lifts every arm64 function in a macOS program to C, compiles that for x86-64 and links one native executable. The arm64 code never runs.",
    href: "https://github.com/ChrisPachulski/recask", category: "open",
    links: [{"label":"Read the post","href":"/writing/a-rosetta-in-reverse"}],
    challenge: "Rosetta 2 runs Intel apps on Apple silicon. Nothing runs the other way. Hand my Intel iMac a program built only for arm64 and it answers \"Bad CPU type in executable\".",
    solution: "It translates ahead of time instead of emulating, so the output is an ordinary program I can diff against a native build. Four real programs run today: Hex, LLVM's clang 23 (23.3M instructions lifted, objects byte-identical to the native compiler's), SQLite (byte-identical output, about 1.5 times native time on its test script) and Apple's MLX on CPU. The repo checks itself with 36 test beds, most of them differential against native builds or the Unicorn emulator. The price: code a program writes while it runs, like a JIT, is out of reach, and translating clang takes about 45 minutes.",
    metrics: [{"v":"23.3M","k":"Instructions lifted (clang)"},{"v":"1.5×","k":"Native time on SQLite"},{"v":"36","k":"Test beds"},{"v":"4","k":"Real programs run"}],
    shots: [
      { src: "/img/projects/recask/01-hex-translated.webp", w: 1200, h: 930, alt: "Hex's first-run screen on a black background: the heading Without Hex, a Messages notification from Jay, CEO asking if the investors are ready to ship, and an on-screen keyboard.", caption: "Hex 3.3.0, an Apple-silicon-only app, running translated as an x86-64 program on an Intel iMac." },
      { src: "/img/projects/recask/02-hello-quickstart.webp", w: 1600, h: 812, alt: "Terminal: clang builds hello for arm64; arch -x86_64 ./hello answers Bad CPU type in executable; tools/translate.py reports unsupported instructions 0, build error none; out/translated a b prints hello from arm64, 2 args.", caption: "The README quick start: an arm64-only hello is refused with Bad CPU type, then translated and run." },
      { src: "/img/projects/recask/03-sqlite-byte-identical.webp", w: 1600, h: 896, alt: "Terminal: sqlite3.arm64 is translated with 0 unsupported instructions; examples/sqlite/run.sh prints PASS for suite.sql in memory, suite.sql on disk and mandelbrot.sql; the native and translated suite output both hash to 6b67fdb426a4c4c8.", caption: "SQLite translated from arm64 passes every comparison with a native x86-64 build; output hashes match." },
      { src: "/img/projects/recask/04-github-repo.webp", w: 1600, h: 1000, alt: "GitHub page for ChrisPachulski/recask, public, showing 51 commits, a green check on commit 8a33313 from 2 days ago, folders docs, examples, guestrt, sbt, tests, tools, and the About text: static recompiler turning arm64-only macOS programs into native x86-64 executables.", caption: "The recask GitHub page: 51 commits on main, a passing check on the latest commit, MIT license." },
      { src: "/img/projects/recask/05-ci-green.webp", w: 1600, h: 1000, alt: "GitHub Actions run CI #11 on main, status Success, total duration 59m 10s, with two green jobs: Static, Fast Loop, UBSan and TSan, and ASan Host-Runtime Suite (14 beds).", caption: "A passing CI run on main: the static job and the 14-bed ASan host-runtime suite are both green." },
    ],
  },
  {
    title: "Grandline: A Card Table With Every Card Owned",
    tag: "Personal build · 2026",
    stack: ["Tauri 2","TypeScript","PixiJS","WebGPU","Python","tsc-rs"],
    desc: "A desktop client for the One Piece Card Game that I'm building for myself: a duel against an AI, a deck builder that checks the Comprehensive Rules, and a collection where every card is owned. No store, no packs, no currency.",
    href: null, category: "home",
    links: [{"label":"Read the post","href":"/writing/every-card-owned"}],
    challenge: "I wanted a card table and a deck box. So the scope dropped the store, the packs and the currencies, and kept the duel, the decks and the collection.",
    solution: "The rules engine is 7,419 lines of standard-library Python that the app runs as its own process and talks to in JSON lines. Card behaviour is data, and the AI \"never reads a card number.\" A seat is never sent a card it may not see, and the AI plays by the same rule: it searches over hands redealt from what it could know. I picked the stack by trial instead of argument: Tauri 2 with PixiJS on WebGPU against all-Rust Bevy, timed at 120 Hz. The duel, the deck builder and the 2,969-card collection all run. Network play is next, and the engine already speaks a table protocol for it.",
    metrics: [{"v":"7,419","k":"Lines in the rules engine"},{"v":"2,969","k":"Cards, all owned"},{"v":"~3 s","k":"A fast-AI game, ~110 moves"},{"v":"0","k":"Hidden cards leaked in self-play"}],
    shots: [
      { src: "/img/projects/grandline/01-duel-counter-step.webp", w: 1600, h: 1000, alt: "Duel, turn 6, counter step. The board shows the Computer with Eustass Captain Kid as Leader and two Characters, three life and five cards in hand, and the player with Luffy and two Characters. A banner reads Koby 6000 vs Roronoa Zoro 7000. The side panel is titled Counter step and lists three +1000 Nami counters (to Zoro, to Luffy 101, to Luffy 162) above a No more counters button. The battle log reads You: counter used Franky, You: counter used Nefeltari Vivi, AI: Koby attacks Roronoa Zoro.", caption: "Counter step in a duel: Koby attacks Zoro, three +1000 counters offered, AI attack in the battle log." },
      { src: "/img/projects/grandline/02-duel-main-phase.webp", w: 1600, h: 1000, alt: "Duel, turn 7, main phase. The Computer has five Characters in play and three life; the player has two Luffy cards, four life and three cards in hand (Jinbe, Nico Robin, Brook). The side panel lists Play Jinbe for 3 DON, Play Nico Robin for 3 DON, Play Brook for 2 DON and an End your turn button, with the battle log below.", caption: "Main phase on turn 7: five of the AI's Characters in play, the engine's list of legal plays for the hand." },
      { src: "/img/projects/grandline/03-opening-hand.webp", w: 1600, h: 1000, alt: "Match start screen titled Opening hand: Monkey.D.Luffy (ST-01) against Eustass Captain Kid (ST-02), the text You go first, keep these cards or redraw all five once, five red cards fanned out (Nico Robin, Gum-Gum Jet Pistol, Sanji, Franky, Nami) and Keep hand and Redraw hand buttons.", caption: "The opening hand: keep it or redraw all five once, before the first turn." },
      { src: "/img/projects/grandline/04-deck-builder-rules-check.webp", w: 1600, h: 1000, alt: "Deck builder dialog with a card grid on the left (filters for type, color, set, cost, with Leader colors checked, 651 cards) and the deck on the right: Monkey.D.Luffy crew, Leader Monkey.D.Luffy, a 47 / 50 progress bar and the card list with minus and plus buttons. Below the list the message reads The deck has 47 cards. It needs exactly 50. Save draft is available and Play deck is dimmed.", caption: "The deck builder with 47 of 50 cards: the engine says the deck needs exactly 50 and Play deck is disabled." },
      { src: "/img/projects/grandline/05-card-inspect.webp", w: 1600, h: 1000, alt: "Card detail panel over the opening-hand screen: a large Jinbe card face on the left and on the right ST01-005, number 131, Character, the name Jinbe, Cost 3 Power 5000 Counter 0 and the rules text [DON!! x1] [When Attacking] Up to 1 of your Leader or Character cards other than this card gains +1000 power during this turn.", caption: "One card enlarged with the engine's own rules text: Jinbe, cost 3, power 5000, counter 0." },
      { src: "/img/projects/grandline/06-selfplay-summary.webp", w: 1600, h: 770, alt: "Terminal window with the command python3 engine/selfplay.py 20 fast starter, one seed line, then selfplay: 20/20 starter games finished at AI level fast, turns avg 12.2, wins split 10 and 10, decisions 2048, choices offered and tried 18534, refused 0, hiding or consistency problems 0, crashes 0, server exit 0, 34 s in games, and selfplay: self-check passed.", caption: "Terminal summary of 20 AI-vs-AI games: 2,048 decisions, 18,534 choices tried, 0 hiding problems." },
    ],
  },
  {
    title: "Autonomous Research Loop: Econometrics That Audits Itself",
    tag: "Personal build · 2026",
    stack: ["Claude Code","Python","Subagents","Mermaid"],
    desc: "A loop inside Claude Code that takes an analysis script and a research question, iterates until ten convergence criteria hold at once, then hands the result to a validator whose job is to prove it wrong.",
    href: null, category: "open",
    links: [{"label":"Read the post","href":"/writing/autonomous-research-loop"}],
    challenge: "An agent will stop at the first plausible coefficient. Plausible is not the bar for a causal claim.",
    solution: "Iteration 1 is gated on mandatory diagnostics. At iteration 3 an eight-category referee audit runs, and it runs again near convergence, with a literature check against my paper catalog. The loop stops only when all ten criteria are true together: every referee finding resolved or documented, headline numbers stable across two iterations, every quoted coefficient pulled from a live script run. Then a separate validator extracts every assumption, has another agent try to replicate the result blind, and builds counter-narratives for each headline finding. A declared convergence means the process ran to completion. It does not mean the analysis is right, and the validator marks every run unreviewed until a person signs off. The pictures come from a real run on work data, with the work content redacted.",
    metrics: [{"v":"10","k":"Convergence criteria"},{"v":"8","k":"Referee audit categories"},{"v":"3","k":"Validator phases"},{"v":"12","k":"Referee findings, one real run"}],
    shots: [
      { src: "/img/projects/research-loop/01-loop-diagram.webp", w: 1600, h: 1119, alt: "Dark flowchart in four stacked rows plus a right-hand column. Row 1, SETUP: \"You run /research-loop on one analysis script\" feeds a check \"Can THIS machine open the papers? literature_access_check.py must exit FULL\". CATALOG_ONLY / NONE leads to a red box \"Refuse to generate the loop\"; FULL leads to a script-safety step and ralph_prompt.md, then \"You launch /ralph-loop. From here nobody is watching\". Row 2: /diagnostics at iteration 1 gates the EACH ITERATION box: 1 run the script and log real stdout, 2 interpret, 3 build ONE new analysis section, 4 re-run and update SYNTHESIS and the append-only log. Row 3, ADVERSARIAL LAYERS: skeptic subagent, /referee-report with an 8-category audit, a parallel investigation gate at iteration 5 and a disagreement map, plus /literature-consultation. Right column: OPEN WORK ITEMS, then the decision \"Do all TEN convergence criteria hold, and does convergence_check.py print its passing banner?\", \"any one fails: next iteration, back to step 1\", \"all pass\" leads to CONVERGED and then /research-loop-validator.", caption: "The loop logic as drawn in the skill's own Mermaid file, re-laid out in landscape." },
      { src: "/img/projects/research-loop/02-convergence-criteria.webp", w: 1600, h: 832, alt: "Terminal-style window titled \"iteration_log.md lines 789-816 (iteration 7 of a real run)\". \"Convergence Argument (10 criteria)\" followed by ten numbered criteria names from ITERATION FLOOR to RESEARCH QUESTION FIDELITY, each with its body elided by an ellipsis and ending in SATISFIED (some \"with documented residuals\", partial closures or recurrence). Last line: \"All 10 criteria met. Loop is convergence-ready.\"", caption: "The ten convergence criteria a real run wrote at iteration 7, each ending in SATISFIED." },
      { src: "/img/projects/research-loop/03-parallel-gate.webp", w: 1600, h: 956, alt: "Terminal-style window \"iteration_log.md lines 563-600 (iteration 5 parallel gate)\". Headings for Agent A Alternative Explanation (it self-defeats), Agent B Falsification (\"Falsifying tests RAN, headline survived\", \"Confirmatory:Disconfirmatory ratio = 8:6 = 1.33:1. Below 3:1 threshold. Loop is balanced.\"), Agent C Strongest Objection, then Gate Findings headings for Consensus, Genuine Disagreements and Shared Blind Spots. Bodies elided.", caption: "The iteration-5 gate: an alternative explanation, a falsification pass and a strongest objection, three blind agents." },
      { src: "/img/projects/research-loop/04-validator-summary.webp", w: 1600, h: 914, alt: "Terminal-style window \"post_loop_audit.md lines 6-36 (output of /research-loop-validator)\". Audit date 2026-05-21, Loop iterations 7, Loop verdict CONVERGED (10/10 criteria with documented residuals). In red: \"This analysis has NOT been reviewed by a domain expert.\" followed by four steps to complete the review. Audit Summary counts: 20 assumptions requiring human justification, 7 blind replication gaps, 2 HIGH-fragility findings, 5 cross-finding tensions.", caption: "The validator's audit summary of the converged run, which stays unreviewed until a person signs off." },
      { src: "/img/projects/research-loop/05-referee-triage.webp", w: 1600, h: 914, alt: "Terminal-style window \"iteration_log.md lines 303-321 (iteration 3 referee audit)\". \"Referee triage (12 findings)\". GENUINE GAP (require iter 4+ work): F1, F4, F6, F7, F9, F10, F11, F12, each rated MAJOR or MODERATE with content elided. ALREADY COVERED: F3, F5, F2. STRUCTURALLY-IRRELEVANT: F8.", caption: "Twelve referee findings from iteration 3 sorted into GENUINE GAP, ALREADY COVERED and STRUCTURALLY-IRRELEVANT." },
    ],
  },
  {
    title: "evergreen: Finds the Docs Your Change Just Made False",
    tag: "Open source · 2026",
    stack: ["Claude Code","Codex","GitHub Actions","Bash","LLM evals"],
    desc: "A Claude Code and Codex plugin, plus a GitHub Action. It reads your docs against the source and reports only what it can prove false, citing the exact line. It rewrites nothing unasked.",
    href: "https://github.com/ChrisPachulski/evergreen", category: "open",
    links: [{"label":"Benchmark","href":"https://github.com/ChrisPachulski/evergreen/blob/main/eval/bench/README.md"},{"label":"Read the post","href":"/writing/the-answer-key-was-in-the-id"}],
    challenge: "A README is true the day it is written. Then a flag gets renamed and the docs stay where they were. Most doc checkers fail by being annoying, and an annoying checker gets muted.",
    solution: "One rule: prove it or drop it. If it can't cite the code that makes a doc claim false, it isn't a finding. Then I benchmarked the judge and found that every score I had published was contaminated, because the answer key was in the prompt ID. The corpus grew to about 2,100 pairs across five languages, and the clean screen ran 5,544 votes on 1,848 rows. Rescored at a realistic 10% drift rate, the judge gets F1 0.65 on Rust and 0.52 on Python. The README now says outright that evergreen doesn't publish a trustworthy accuracy number yet.",
    metrics: [{"v":"~2,100","k":"Benchmark pairs"},{"v":"5,544","k":"Clean screening votes"},{"v":"0.65","k":"Rust F1 at 10% drift"},{"v":"0.52","k":"Python F1 at 10% drift"}],
    shots: [
      { src: "/img/projects/evergreen/01-judge-flags-stale-readme.webp", w: 1600, h: 896, alt: "Terminal window. Commands show the README line '--retry N  Retry the request up to N times on failure (default: 3)' and the code line get.add_argument(\"--attempts\", type=int, default=3,. Then evergreen judge --repo . --doc README.md --source cli/cli.py prints one certified verdict and drift verdicts in red, for example 'The --retry N option is supported. -- cli/cli.py:12-15 defines --attempts and --timeout, with no --retry option.' It ends: judge: codex ok, docs 1, certified 4, drift 7, unverified 0.", caption: "Real evergreen judge run: a README that documents --retry gets drift verdicts citing cli.py lines (certified 4, drift 7)." },
      { src: "/img/projects/evergreen/02-rescore-f1-rust-python.webp", w: 1600, h: 688, alt: "Terminal window with two python3 eval/bench/run_bench.py --rescore runs on archived artifacts. Rust: 250/251 completed, NATURAL 10/90 split precision 0.60, recall 0.71, F1 0.65, specificity 0.95, flag-rate 0.12. Python: 266/294 completed, NATURAL 10/90 split precision 0.37, recall 0.89, F1 0.52, specificity 0.83, flag-rate 0.24.", caption: "Offline rescore of the saved judge runs at a 10% drift rate: F1 0.65 on Rust and 0.52 on Python." },
      { src: "/img/projects/evergreen/03-screen-votes.webp", w: 1600, h: 562, alt: "Terminal window running \"python3 count_votes.py\": go rows 623 votes 1869 fleiss_kappa 0.690; python rows 527 votes 1581 fleiss_kappa 0.648; rust rows 439 votes 1317 fleiss_kappa 0.699; typescript rows 259 votes 777 fleiss_kappa 0.522; TOTAL rows 1848 votes 5544.", caption: "The clean three-model screen, counted from its vote ledgers: 5,544 votes on 1,848 rows across four languages." },
      { src: "/img/projects/evergreen/04-github-repo.webp", w: 1600, h: 1000, alt: "GitHub page for ChrisPachulski/evergreen, Public, branch main, 2 branches and 11 tags, latest commit 'merge: GitHub's Macs run only when started by hand' with 608 commits. Folders .claude-plugin, .codex-plugin, .github/workflows, ci, cli, commands, directory, docs, eval, evals. About: 'Finds the docs your code change just made false - cites the exact line or says nothing. A Claude Code and Codex plugin, plus a GitHub Action. Rewrites nothing unasked.' MIT license, 1 star.", caption: "The public evergreen repository on GitHub: plugin folders, 608 commits, and the About line." },
      { src: "/img/projects/evergreen/05-action-pr-comment.webp", w: 1600, h: 1000, alt: "GitHub pull request 18, merged, header bar visible. A github-actions Bot comment dated Jul 2 is headed 'evergreen - doc-drift check' with a green check and 'evergreen: docs still match the code.' Below it, the merge entry reads '3 checks passed'.", caption: "The GitHub Action's comment on a merged pull request: 'evergreen - doc-drift check', docs still match the code." },
    ],
  },
  {
    title: "herdr-world: A 3D Hangar Over Every Coding Agent",
    tag: "Open source · 2026",
    stack: ["Three.js","Node","Herdr","Blender","ES modules"],
    desc: "A first-person hangar on top of Herdr: each machine is a bay, each workspace a ship, each agent a session aboard. The one waiting on me raises its question over its ship.",
    href: "https://github.com/ChrisPachulski/herdr-world", category: "open",
    links: [{"label":"Read the post","href":"/writing/every-workspace-is-a-spaceship"}],
    challenge: "Five machines run coding agents for me at once. A list of terminals does not tell me which one is waiting.",
    solution: "The bridge has no build step and no dependencies: 1,735 lines of plain Node that run the herdr command for everything. There are thirty-two ships with rooms you can walk, and a session window that reads a terminal as a conversation. A ship rebuild merges only when it beats the live one on a frozen, blind scoring instrument. Of 19 scored both ways, 18 won, and the nineteenth was not merged. One test still fails, and it fails on an untouched checkout too.",
    metrics: [{"v":"32","k":"Walkable ships"},{"v":"1,646","k":"Tests passing"},{"v":"0","k":"Bridge dependencies"},{"v":"18/19","k":"Rebuilds that beat the live ship"}],
    shots: [
      { src: "/img/projects/herdr-world/01-hangar.webp", w: 1600, h: 900, alt: "Overview of the round hangar from above with the Millennium Falcon in the foreground, other ships on berths in machine bays labelled Buildbox, Tower and Homelab, and a ring board titled Who Needs You listing waiting sessions. A banner at the top reads 3 Need You, Bring staging up to date, Studio, waiting.", caption: "The round hangar from above: five machines' bays, ships on berths, the Who Needs You board over the podium." },
      { src: "/img/projects/herdr-world/02-needs-you.webp", w: 1600, h: 900, alt: "The Millennium Falcon berthed in the hangar with a projected card above it reading Needs You, Waited over 1 min, Bring staging up to date, Do you want to proceed, with the answers Yes, Yes and do not ask again, and No. Han Solo and Chewbacca figures stand beneath. The top banner reads 3 Need You.", caption: "A waiting session raises its question over its ship, with the pilots standing by the Falcon." },
      { src: "/img/projects/herdr-world/03-session-permission.webp", w: 1600, h: 900, alt: "The session window for the Shipyard space on the Studio machine. The Bring staging up to date tab is marked waiting. It shows the last question, Staging is two migrations behind production, and a prompt Do you want to proceed with a Bash command npm run migrate staging, and three answer buttons: 1 Yes, 2 Yes and do not ask again, 3 No and tell Claude what to do differently.", caption: "The session window on a waiting session: the command it wants to run and its three answers as buttons." },
      { src: "/img/projects/herdr-world/04-session-working.webp", w: 1600, h: 900, alt: "The session window on a working session titled Retry uploads on flaky networks. It shows the request to make the upload client retry with backoff, the agent explaining its plan, the files it read and wrote, a shell command it ran, and a box at the bottom to talk to the agent while it works.", caption: "A working session read as a conversation: the request, the agent's words, the tools it ran, a reply box." },
      { src: "/img/projects/herdr-world/05-falcon-cockpit.webp", w: 1600, h: 900, alt: "The Millennium Falcon cockpit seen from the pilot seat, in orbit. A card on the right titled Shipyard lists three sessions: Retry uploads on flaky networks working, Bring staging up to date needs you, and Release notes for 2.4 standing by. The console screen reads In orbit.", caption: "From the Falcon cockpit in orbit, the console lists the space's three sessions and which one needs you." },
      { src: "/img/projects/herdr-world/06-falcon-orbit.webp", w: 1600, h: 900, alt: "The Millennium Falcon in orbit beside an orange planet with small asteroid moons, seen from outside, with the Shipyard card at lower right listing its three sessions as planet and moons.", caption: "The Falcon in orbit around its space's planet, with the card listing the planet and its moons." },
      { src: "/img/projects/herdr-world/07-tardis-console.webp", w: 1600, h: 900, alt: "The TARDIS console room: a glowing time rotor column over a coral-and-brass console, roundel-lined walls, tree-like coral struts and a monitor at the left reading Docked, 1 session, Week 47 summary.", caption: "Inside the TARDIS, bigger on the inside: the console room, with its monitor showing the space's session." },
    ],
  },
  {
    title: "Raine's Handbook: One Link to Run the House",
    tag: "Live demo · 2026",
    stack: ["React","TypeScript","Vite","Netlify Identity","Offline cache"],
    desc: "A phone-first handbook I built before our second child was born, so the person running our house could do it one-handed. It answers four questions and refuses to do anything else.",
    href: "https://raineshandbook.com/demo", category: "home",
    links: [{"label":"Read the post","href":"/writing/one-link-to-run-the-house"}],
    challenge: "The second baby was due in June, and someone we trust was about to run the house: a three-year-old and three dogs. Everything she needed would fit in a binder, and nobody opens a binder at 5pm with a toddler melting down.",
    solution: "Every screen answers one of four questions: what's happening right now, where is the thing I need, what does the three-year-old mean by that word, and what do I do if something goes wrong. It opens on right now. The Translate page is a searchable dictionary of her private language. The emergency page calms the reader before it instructs, and it loads first, with or without signal. Nothing private is in the code: the address and door codes live in server-side config and reach only an invited, signed-in phone, and every build is scanned for private terms. The link opens a demo on sample data. I built it in three and a half weeks and finished right before the baby arrived.",
    metrics: [{"v":"4","k":"Questions it answers"},{"v":"33","k":"Toddler-isms decoded"},{"v":"0","k":"Private terms in the build"},{"v":"3.5 wks","k":"To build"}],
    shots: [
      { src: "/img/projects/raines-handbook/01-right-now.webp", w: 739, h: 1600, alt: "Phone screenshot of the Raine's Handbook demo home screen. A purple \"Demo · sample data\" badge and a Sign in button sit at the top. Below: \"Right now: play, 2:30–3:00 pm\", a clock reading 17:18, a looping Bluey clip labelled \"bluey · play\", and a card headed \"Now: wake up from nap / end quiet time\" with the note \"Change back into underwear. Usually wants a snack.\" and a countdown. A bottom tab bar reads Now, Day, Meals, Translate, Dogs, Meds, More.", caption: "The demo opens on what should be happening right now, with a countdown to the next thing." },
      { src: "/img/projects/raines-handbook/02-translate.webp", w: 739, h: 1600, alt: "Phone screenshot of the demo Translate page, scrolled to the dictionary. A search box reads \"what did the toddler just say\" with the line \"33 toddler-isms in the dictionary\" under it. Below, \"all toddler-isms\" starts with a red Taboo group holding one entry, \"Wimming: Swimming\", then a Food group of 10 with entries \"Ice cream\", \"Bagel\" and \"Blue Juice\" and their meanings.", caption: "The Translate page: a searchable dictionary of 33 toddler words, with a taboo word flagged." },
      { src: "/img/projects/raines-handbook/03-emergency.webp", w: 739, h: 1600, alt: "Phone screenshot of the demo Medicine page, scrolled to an Emergency card titled \"febrile seizure\". The first line, set apart, reads \"Breathe. It looks worse than it is — you can do this. The medication works.\" Numbered steps follow: 1 get the rescue med, with the location shown as \"[sample location]\"; 2 prep it, \"[sample] Follow the prep steps on the prescription label\"; 3 administer, \"It's easier than you'd think. From experience — just do it.\"", caption: "The emergency card opens with a line to calm the reader, then gives numbered steps; every dose and location is a marked sample." },
      { src: "/img/projects/raines-handbook/04-addresses.webp", w: 739, h: 1600, alt: "Phone screenshot of the demo Addresses page under \"key places\". Three cards: Home, 123 example st, Anytown, ST 00000; Daycare, sunny days pre-k, 456 Sample Ave; Dad's work, example co. hq, 789 Placeholder Blvd. Each card has Copy and Open in maps buttons, and the home and daycare cards end in a locked \"Tap for door code\" strip.", caption: "Every address and door code in the demo is a sample, one tap from copy or maps." },
      { src: "/img/projects/raines-handbook/05-day.webp", w: 739, h: 1600, alt: "Phone screenshot of the demo Day page. A card reads \"Right now: wake up from nap / end quiet time, 8 items today · 2:30–3:00 pm\" with Today, Mon–Fri and Sat–Sun tabs. Below are filter chips All, Morning, Afternoon, Evening and the first timeline rows: \"~7:00 AM, Wake: wake up, 2 if-thens\" and \"After wake, Meal: breakfast, note\".", caption: "The full-day timeline, with a weekday and weekend split and if-then notes on each step." },
      { src: "/img/projects/raines-handbook/06-sign-in.webp", w: 739, h: 1600, alt: "Phone screenshot of the raineshandbook.com root page signed out: a card with a dog emoji, the title \"raine's handbook\", the line \"For caring for the little one + the dogs.\", a Sign in button, the note \"New to this? Check your email for an invite from Netlify.\" and a \"See the demo\" button.", caption: "Signed out, the real handbook shows only a sign-in card and a link to the demo." },
    ],
  },
  {
    title: "A Family Tree Built on Primary Records",
    tag: "Personal build · 2026",
    stack: ["Python","Playwright","Chromium","Research agents"],
    desc: "A research pipeline that goes and gets the actual documents, and a viewer that shows its own confidence. 167 people, 64% of them graded on a primary record.",
    href: null, category: "home",
    links: [{"label":"Read the post","href":"/writing/not-found-beats-a-guess"}],
    challenge: "Most consumer genealogy is a slot machine dressed as research: click a hint, inherit a stranger's guesses. Four generations later none of it is load-bearing.",
    solution: "The records sit behind browsers, not paywalls, so the engine drives a real Chromium through Playwright and keeps its session between runs. Fleets of research agents work on top of it, 109 in the first pass, and a second agent tries to knock down each claim before it counts. Every node gets a grade on the way in: primary record, public, aggregator, inferred, or not yet found. The viewer marks each card with its grade and draws a dashed card where a parent isn't found yet. Living people get public facts only, and the walls I didn't get past are listed in the post.",
    metrics: [{"v":"167","k":"People in the tree"},{"v":"64%","k":"Graded primary record"},{"v":"11","k":"Heritage origins"},{"v":"109","k":"Agents in the first pass"}],
    shots: [
      { src: "/img/projects/family-tree/01-aleksandra-card.webp", w: 1600, h: 1000, alt: "Dark detail panel in the family tree viewer for Aleksandra Dzieciątko, 2x-great-grandmother, tagged Primary record, born Poland. On the left a scan of a two-page handwritten Polish parish register captioned \"Marriage act no. 115, Biała Podlaska (Wola), 8 Sep 1923\", source szukajwarchiwach 35/1645, scan 180, with a 100% Poland heritage donut below. On the right the vitals, a research note saying the act was re-read at full resolution and the village reads Korczówka, and the start of her life story.", caption: "The viewer's card for Aleksandra Dzieciątko, with the 1923 marriage act scan and the note on how it was re-read." },
      { src: "/img/projects/family-tree/02-polish-branch.webp", w: 1600, h: 1147, alt: "Pedigree chart zoomed on six Polish ancestor cards on a dark background: Franciszek Dzieciątko, Apolonia Kulawiec and Józef Pod[f/t]alicki in one row, each with a green Primary dot, a Polish flag and a red top edge; below them a dashed grey card reading \"parents not yet found\" with an unlock note about the Łomazy 1886-1904 books, and cards for Ignacy and Regina. A legend along the bottom lists the five confidence grades and the heritage colors.", caption: "Polish branch cards in the viewer, with the confidence legend and a dashed \"parents not yet found\" placeholder." },
      { src: "/img/projects/family-tree/03-dp2-card.webp", w: 1600, h: 1000, alt: "Viewer detail panel for Stanisław \"Stanley\" Koziej Sr., 2x-great-grandfather, Primary record, born 1 May 1900 in Ruda Różaniecka, Galicia, died 2 Apr 1990 in St. Joseph, Missouri. On the left a scanned A.E.F. D.P. Registration Record card filled in by hand and stamped \"Emigrated to USA\", captioned with Arolsen Archives DocID 67827518.", caption: "A WW2 displaced-person registration card from the Arolsen Archives, attached to the ancestor it documents." },
      { src: "/img/projects/family-tree/04-marriage-1825.webp", w: 1600, h: 1320, alt: "Scan of a handwritten 1825 marriage record on aged paper: William M. Gallishan of the Parish of Lincoln, County of Sunbury, and Phebe Gallishan, married by licence with consent of their parents on 12 March 1825 by Stephen Peabody, Justice of the Peace, witnessed by David Nason and John Morgan.", caption: "A New Brunswick marriage record from 1825, one of the scans the pipeline saved to disk." },
      { src: "/img/projects/family-tree/05-colonial-line.webp", w: 1600, h: 1147, alt: "Pedigree chart section of the New Brunswick and colonial Massachusetts line. William M. Gallison (Gallishan) and Phebe [poss. NASON], 1825 marriage, sit above a card with a purple Inferred dot reading \"Stephen Gullison Jr. [favored] — or James Gullison\" and the note \"THE ONE SOFT RUNG\". Below it Capt. Stephen Gullison and Mary Larkin carry green and amber dots. The confidence legend runs along the bottom.", caption: "The colonial maternal line, with one link marked Inferred between records graded Primary and Aggregator." },
      { src: "/img/projects/family-tree/06-counts-run.webp", w: 1600, h: 728, alt: "Terminal window: node count-nodes.cjs prints people in tree 167; primary 107, agg 52, probable 3, inferred 2, nf 3; primary share 107/167 = 64.1%; heritage origins 11; record images/scans 90.", caption: "Node counts read from the running viewer: 167 people, 107 graded Primary (64.1%), 11 heritage origins." },
    ],
  },
];

export const CATEGORIES = [
  { id: 'all',  label: 'All projects',  filter: () => true },
  { id: 'home', label: 'For the house', filter: p => p.category === 'home' },
  { id: 'open', label: 'For the work',  filter: p => p.category === 'open' },
];

export const PORTFOLIO = {
  headline: { before: "A curated list of the work I'd show you ", pivot: 'over coffee.', after: '' },
  label: 'what I built, and the pictures to prove it',
  lede: "Things I built on my own time and still run. Click any row for the problem, how it works, the numbers, and screenshots of the real thing.",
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
