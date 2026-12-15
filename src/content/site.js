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
      { src: '/img/projects/emerald-exchange/01-app-store.webp', alt: 'The Emerald Exchange on the App Store: "Your self-hosted media", Only for Apple TV, Free, age rating 4+, Entertainment, 66 MB, three Apple TV screenshots and the description "A native iPhone, iPad, and Apple TV client for the media server you own and run."', caption: 'The live App Store listing. Free, Apple TV, 66 MB.' },
      { src: '/img/writing/built-for-the-remote/setup.webp', alt: 'The first-run screen: the heading "Your Emerald server", a field reading "Server address or invite link", and a Continue button.', caption: 'First launch asks for your own server. Nothing is bundled.' },
      { src: '/img/writing/built-for-the-remote/home.webp', alt: 'Home on Apple TV: For You selected, the focused title "The Lantern Tide" and a Continue Watching shelf of illustrated posters with progress bars.', caption: 'Home on Apple TV, on the illustrated sample library.' },
      { src: '/img/writing/built-for-the-remote/sidebar.webp', alt: 'The tvOS sidebar open over a poster grid: Account, Home, Search, then Movies highlighted and TV Shows.', caption: 'The tvOS sidebar, Movies and TV Shows.' },
      { src: '/img/writing/built-for-the-remote/playback.webp', alt: 'The player over an illustrated lighthouse at sunset: title, "Ends at 1:43 PM", a progress bar and the transport buttons.', caption: 'The player, streaming from the server.' },
      { src: '/img/projects/emerald-exchange/06-iphone-home.webp', alt: 'The iPhone app home screen: NASA Explorers with a Resume button, a Continue Watching row and Recently Added Movies with public-domain films.', caption: 'The same app on iPhone, on a public-domain library.' },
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
    solution: "It translates ahead of time instead of emulating, so the output is an ordinary program I can diff against a native build. Four real programs run today: Hex, LLVM's clang 23 (23.3M instructions lifted, objects byte-identical to the native compiler's), SQLite (byte-identical output, about 1.5 times native time on its test script) and Apple's MLX on CPU. The repo checks itself with 35 test beds, most of them differential against native builds or the Unicorn emulator. The price: code a program writes while it runs, like a JIT, is out of reach, and translating clang takes about 45 minutes.",
    metrics: [{"v":"23.3M","k":"Instructions lifted (clang)"},{"v":"1.5×","k":"Native time on SQLite"},{"v":"35","k":"Test beds"},{"v":"4","k":"Real programs run"}],
    shots: [
      { src: "/img/projects/recask/01-hex-translated.webp", alt: "Hex's first-run screen: the heading 'Without Hex', a sample Messages notification, and an on-screen keyboard, drawn on a black background.", caption: "Hex 3.3.0, an app released only for Apple silicon, drawing its first window after translation on an Intel iMac." },
      { src: "/img/projects/recask/02-sqlite-refused-translated.webp", alt: "Animated terminal recording on an Intel iMac: sysctl shows an Intel Core i9-10910, file shows sqlite3 is arm64, running it prints Bad CPU type in executable, translate.py reports unsupported instructions 0, file shows out/translated is x86_64, and it prints an ASCII Mandelbrot set.", caption: "On an Intel iMac, an arm64-only sqlite3 is refused, translated, then runs a Mandelbrot query." },
      { src: "/img/projects/recask/03-sqlite-byte-identical.webp", alt: "Terminal output: examples/sqlite/run.sh prints PASS for suite.sql in memory, suite.sql on disk, mandelbrot.sql and speedtest1, then shasum shows the translated and native outputs have identical SHA-256 hashes and identical speedtest1 verification hashes.", caption: "SQLite 3.54.1's translated build gives the same output hashes as a native x86-64 build." },
      { src: "/img/projects/recask/04-ci-intel-beds.webp", alt: "Terminal-style log: GitHub Actions runner image macos-15 with an X64 cache key, then run_beds.py --fast listing 15 beds, each exit 0, with pass counts such as ALL 1566 microtests pass and fuzz_lift 256/256 match Unicorn, ending in nonzero exits: none.", caption: "The project's fast bed set passing on GitHub's Intel macOS runner." },
      { src: "/img/projects/recask/05-clang-commit.webp", alt: "Terminal output of git show for commit 8e9f577 dated 2026-11-02, titled Translate LLVM clang and Apple MLX, stating the LLVM 23.1.4 clang release translated with 23.3M instructions and 0 unsupported, and Gates: 26/26 beds.", caption: "The commit that recorded clang 23.1.4 translating with 23.3M instructions and none unsupported." },
      { src: "/img/projects/recask/06-hello-quickstart.webp", alt: "Terminal output: on an Apple M4 Pro, hello.c is built for arm64, running it as x86-64 prints Bad CPU type in executable, translate.py reports 12 instructions lifted and 0 unsupported, file shows out/translated is x86_64, and it prints hello from arm64, 2 args.", caption: "The README's quick start: an arm64-only program becomes an x86-64 executable that runs." },
      { src: "/img/projects/recask/07-github-repo.webp", alt: "GitHub page for ChrisPachulski/recask, marked Public, showing folders docs, examples, guestrt, sbt, tests and tools, 41 commits, an MIT license, and the description Static recompiler: turns arm64-only macOS programs into native x86-64 executables for Intel Macs.", caption: "The public repo on GitHub." },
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
      { src: "/img/projects/grandline/01-duel.webp", alt: "Grandline duel window, turn 6 main phase. The opponent side shows Eustass Captain Kid as Leader, Basil Hawkins and Vito, and a face-down hand of 6. The player side shows Monkey D. Luffy as Leader with Nami, two Roronoa Zoro and Sanji. A prompt reads \"Your Main Phase\" with an End turn button, and a log on the right lists the AI opponent's attacks, a counter with Karoo and Life cards lost.", caption: "A duel against the AI on turn 6, with the game log on the right." },
      { src: "/img/projects/grandline/02-deck-builder.webp", alt: "Grandline deck builder screen. Left panel: deck \"New deck\" with Leader Monkey D. Luffy, Red, Life 5, a line reading \"Checking 50 cards\", a card list with counts and a cost curve chart. Right: the ST-01 cards with minus and plus buttons and copy counts such as 4/4 and 2/4.", caption: "The deck builder with a 50-card Luffy deck being sent to the engine for its rules check." },
      { src: "/img/projects/grandline/03-collection.webp", alt: "Grandline collection screen. A counter reads \"Cards 2,969 of 2,969\". A grid of card faces from EB01-001 to EB01-036 with their numbers, and a detail panel for Kid & Killer, EB01-003, Character, Red, cost 4, power 5000, with its rules text and \"Up to 4 copies\".", caption: "The collection: all 2,969 cards, each one owned, with no store or packs." },
      { src: "/img/projects/grandline/04-engine-deck-check.webp", alt: "Terminal-style text of JSON lines. A hello reply reports protocol 1, engine2, 2969 cards. check_deck on ST-01 returns legal true. check_deck on an 11-card deck with Leader ST02-001 returns legal false with four problems: \"The deck has 11 cards. It needs exactly 50.\", \"Only Character, Event and Stage cards go in the deck.\", \"Not a colour of the Leader (Green).\", \"More than 4 copies of one card number.\"", caption: "The rules engine rejecting a deck and saying why in plain words." },
      { src: "/img/projects/grandline/05-engine-ai-hidden-hand.webp", alt: "Terminal-style text of JSON lines. An AI-against-AI game at fast level replies played 111, seconds 2.932. A full-level game replies played 97, seconds 18.474. A human-against-AI game offers a mulligan decision with choices keep_hand and redraw_hand. Seat 1's view shows the opponent object with \"hand\":null and \"hand_count\":5.", caption: "The AI finishing a game in 111 decisions, and seat 1's view showing the opponent's hand only as a count." },
      { src: "/img/projects/grandline/06-selfplay.webp", alt: "Terminal output of selfplay.py: five seeded AI-against-AI games, each finished with refused 0 and problems 0. Summary: 529 decisions, 4388 choices offered and tried, refused 0, hiding or consistency problems 0, crashes 0, server exit 0, and \"selfplay: self-check passed\".", caption: "Five AI-against-AI games through the protocol, with zero hidden-card leaks found." },
      { src: "/img/projects/grandline/07-front-screen.webp", alt: "Grandline front screen on a wooden background with three canvas panels: Play with an Eustass Captain Kid Leader card, Decks reading \"No saved decks yet\", and Collection with three fanned cards reading \"2,969 cards, all owned\". Settings and Quit buttons at top right.", caption: "The front screen: Play, Decks and Collection, with 2,969 cards all owned." },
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
      { src: "/img/projects/research-loop/01-convergence-argument.webp", alt: "Dark code view of lines 744 to 816 of iteration_log.md. Iteration 7, category REFINEMENT plus CONVERGENCE-AUDIT. Deep skeptic verdict DRIFT, final referee verdict CLEAN. A convergence argument lists ten numbered criteria, from ITERATION FLOOR to RESEARCH QUESTION FIDELITY, each ending in SATISFIED, and closes with \"All 10 criteria met. Loop is convergence-ready.\" Domain details are covered by grey bars.", caption: "The convergence argument a real run wrote at iteration 7, one entry per criterion. Work content is redacted." },
      { src: "/img/projects/research-loop/02-loop-diagram.webp", alt: "Dark flowchart of the research loop. A setup stage refuses to start unless the literature is reachable. Then /diagnostics at iteration 1, a four-step iteration (run, interpret, build one section, re-run and log), adversarial layers (a skeptic every iteration, /referee-report, a parallel gate at iteration 5 with a disagreement map), a queue of open work items, a decision on whether all ten convergence criteria hold and the convergence_check.py banner passes, and finally CONVERGED followed by /research-loop-validator.", caption: "The loop logic as drawn in the skill's own Mermaid file." },
      { src: "/img/projects/research-loop/03-convergence-instrument.webp", alt: "Terminal output headed RESEARCH LOOP -- CONVERGENCE INSTRUMENT. Iterations 1 to 7 found. PASS on iteration floor, output excerpts, threshold language, recurring concerns and parallel gate. FAIL on line reference integrity, output files committed, own-iteration citation density and correctness challenge. Five criteria listed as needing human judgement. The banner ends \"DO NOT CONVERGE. These mechanical checks failed\". The directory path is covered by a grey bar.", caption: "The convergence probe, added after that run, fails four checks the run's own log called satisfied." },
      { src: "/img/projects/research-loop/04-referee-triage.webp", alt: "Dark code view of iteration_log.md. \"Referee triage (12 findings)\" sorts findings F1 to F12 into GENUINE GAP, ALREADY COVERED and STRUCTURALLY-IRRELEVANT, each rated MAJOR or MODERATE. A later block, \"cumulative status\", marks them RESOLVED, PARTIAL or still OPEN. Finding details are covered by grey bars.", caption: "Twelve referee findings from iteration 3, sorted into buckets and tracked to closure." },
      { src: "/img/projects/research-loop/05-gate-and-skeptic.webp", alt: "Dark code view of iteration_log.md. A skeptic tracking table with columns Iter, Chain, Category tag, Concern summary and Status: chains A to F tagged attribution-validity, data-coverage, confound, external-validity and measurement-quality, marked RESOLVED or OPEN. Below it, the iteration-5 parallel gate: Agent A alternative explanation, Agent B falsification (\"Falsifying tests RAN, headline survived\", confirmatory to disconfirmatory ratio 8:6 = 1.33:1, below the 3:1 threshold), Agent C strongest objection, then headings for consensus, genuine disagreements and shared blind spots.", caption: "A skeptic concern log and the three-agent gate that attacked the headline at iteration 5." },
      { src: "/img/projects/research-loop/06-validator-summary.webp", alt: "Dark code view of post_loop_audit.md. Audit date 2026-05-21, loop iterations 7, loop verdict CONVERGED with 10 of 10 criteria and documented residuals. A Review Status block says the analysis has NOT been reviewed by a domain expert and lists four steps to complete review. The Audit Summary table counts 20 assumptions requiring human justification, 7 blind replication gaps, 2 high-fragility findings and 5 cross-finding tensions. The research question, script name and row details are covered by grey bars.", caption: "The validator's audit of the converged run, which marks it unreviewed until a person signs off." },
      { src: "/img/projects/research-loop/07-counter-narrative.webp", alt: "Dark code view of post_loop_audit.md Part 3, Counter-Narrative Analysis. Finding 1 has two alternative interpretations, one labelled researcher degrees of freedom and one labelled endogeneity, each with a \"What would distinguish\" test, and a Narrative Fragility of MEDIUM. Another finding is rated HIGH. A Cross-Finding Consistency Check ends with overall coherence MEDIUM-LOW. Details are covered by grey bars.", caption: "Counter-narratives the validator built against the run's own findings, each with a fragility rating." },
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
      { src: "/img/projects/evergreen/01-judge-finds-drift.webp", alt: "Terminal window. sed prints a README Options block documenting --retry N (default 3) and --timeout S; sed prints cli/cli.py lines 10 to 15, which define --attempts and --timeout. Then \"evergreen judge --repo . --doc README.md --source cli/cli.py\" prints eleven verdict lines, each citing cli/cli.py line numbers, for example \"drift The --retry N option is supported. -- cli/cli.py:12-15 defines --attempts and --timeout, with no --retry option\", and ends \"judge: codex ok — docs 1, certified 4, drift 7, unverified 0\".", caption: "evergreen judge reads a stale README against the code and marks each claim certified or drift, citing the code line." },
      { src: "/img/projects/evergreen/02-github-repo.webp", alt: "GitHub page for ChrisPachulski/evergreen marked Public, main branch at commit ecc7aff with 596 commits, folders .claude-plugin, .codex-plugin, .github/workflows, ci, cli, commands, directory, docs, eval, evals, evergreen, examples, hooks; About panel reads \"Finds the docs your code change just made false - cites the exact line or says nothing. A Claude Code and Codex plugin, plus a GitHub Action. Rewrites nothing unasked.\"", caption: "The public evergreen repository on GitHub, with its Claude Code and Codex plugin folders." },
      { src: "/img/projects/evergreen/03-rescore-f1.webp", alt: "Terminal window with two runs of \"python3 eval/bench/run_bench.py --rescore\" on archived judge artifacts. Rust: 250/251 completed; NATURAL 10/90 split precision 0.60 recall 0.71 F1 0.65; raw full set precision 0.71 recall 0.71, TP 27 FP 11 FN 11 TN 201. Python: 266/294 completed; NATURAL 10/90 split precision 0.37 recall 0.89 F1 0.52; raw full set precision 0.58 recall 0.89, TP 49 FP 36 FN 6 TN 175.", caption: "Rescoring the saved Rust and Python judge runs offline gives F1 0.65 and 0.52 at a 10% drift rate." },
      { src: "/img/projects/evergreen/04-screen-votes.webp", alt: "Terminal window running \"python3 count_votes.py\": go rows 623 votes 1869 fleiss_kappa 0.690; python rows 527 votes 1581 fleiss_kappa 0.648; rust rows 439 votes 1317 fleiss_kappa 0.699; typescript rows 259 votes 777 fleiss_kappa 0.522; TOTAL rows 1848 votes 5544.", caption: "The clean label screen's vote ledgers hold 5,544 votes on 1,848 rows, three models per row." },
      { src: "/img/projects/evergreen/05-bench-readme-tables.webp", alt: "GitHub view of eval/bench/README.md. A table of candidates and eligible development rows per language (Python 900/527, TypeScript 600/259, Rust 800/439, Go 800/623), a paragraph on rows the clean three-model screen kept, then the heading \"v2 development-lane judge results (nominal labels, not holdout)\" and a table: TypeScript F1 0.542, Rust F1 0.711, Python F1 0.700, with precision, recall and specificity.", caption: "The benchmark README on GitHub publishes the dev-set split and the raw per-language judge scores." },
      { src: "/img/projects/evergreen/06-action-pr-comment.webp", alt: "GitHub pull request #18 \"Rebuild the judge as a trial; pull unvalidated metrics\", merged. A github-actions bot comment dated Jul 2 is headed \"evergreen — doc-drift check\" and says \"evergreen: docs still match the code.\" Below, the merge commit shows \"3 checks passed\".", caption: "The evergreen GitHub Action reporting on a real pull request." },
      { src: "/img/projects/evergreen/07-action-run.webp", alt: "GitHub Actions run page: \"Rebuild the judge as a trial; pull unvalidated metrics #10\", triggered by pull request #18 on branch fix-judge-architecture, Status Success, total duration 15s, workflow evergreen-pr.yml with one job doc-drift (12s). A yellow notice says the run is archived and scheduled for deletion.", caption: "The evergreen-pr workflow run that produced that comment: one doc-drift job, passed." },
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
      { src: '/img/herdr-world/hangar.webp', alt: 'The herdr-world hangar: a circular deck with docked ships, each a workspace, and a "3 NEED YOU" banner at the top.', caption: 'The hangar. Each ship is a workspace.' },
      { src: '/img/herdr-world/needs-you.webp', alt: 'A ship raising its waiting question in a callout over the deck, with session labels on nearby ships.', caption: 'The agent that is waiting on me raises its question over its ship.' },
      { src: '/img/herdr-world/session-permission.webp', alt: 'A session window reading a terminal as a conversation, ending in "Do you want to proceed?" with numbered options.', caption: 'A session window, stopped on a permission prompt.' },
      { src: '/img/herdr-world/session-working.webp', alt: 'A session window showing an agent working: the request, its reads and edits, and a running shell command.', caption: 'The same window while an agent works.' },
      { src: '/img/herdr-world/falcon-orbit.webp', alt: 'A ship orbiting an orange planet with a SHIPYARD panel listing three sessions and their states.', caption: 'A workspace in orbit, its sessions listed beside it.' },
      { src: '/img/herdr-world/tardis-console.webp', alt: 'The inside of a walkable ship: a round console room with a glowing central column.', caption: 'Inside one of the 32 walkable ships.' },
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
      { src: "/img/projects/raines-handbook/01-right-now.webp", alt: "Phone screenshot of the Raine's Handbook demo home screen. A purple \"Demo · sample data\" badge and a Sign in button sit at the top. Below: \"Right now: play, 2:30–3:00 pm\", a clock reading 17:18, a looping Bluey clip labelled \"bluey · play\", and a card headed \"Now: wake up from nap / end quiet time\" with the note \"Change back into underwear. Usually wants a snack.\" and a countdown. A bottom tab bar reads Now, Day, Meals, Translate, Dogs, Meds, More.", caption: "The demo opens on what should be happening right now, with a countdown to the next thing." },
      { src: "/img/projects/raines-handbook/02-translate.webp", alt: "Phone screenshot of the demo Translate page, scrolled to the dictionary. A search box reads \"what did the toddler just say\" with the line \"33 toddler-isms in the dictionary\" under it. Below, \"all toddler-isms\" starts with a red Taboo group holding one entry, \"Wimming: Swimming\", then a Food group of 10 with entries \"Ice cream\", \"Bagel\" and \"Blue Juice\" and their meanings.", caption: "The Translate page: a searchable dictionary of 33 toddler words, with a taboo word flagged." },
      { src: "/img/projects/raines-handbook/03-emergency.webp", alt: "Phone screenshot of the demo Medicine page, scrolled to an Emergency card titled \"febrile seizure\". The first line, set apart, reads \"Breathe. It looks worse than it is — you can do this. The medication works.\" Numbered steps follow: 1 get the rescue med, with the location shown as \"[sample location]\"; 2 prep it, \"[sample] Follow the prep steps on the prescription label\"; 3 administer, \"It's easier than you'd think. From experience — just do it.\"", caption: "The emergency card opens with a line to calm the reader, then gives numbered steps; every dose and location is a marked sample." },
      { src: "/img/projects/raines-handbook/04-addresses.webp", alt: "Phone screenshot of the demo Addresses page under \"key places\". Three cards: Home, 123 example st, Anytown, ST 00000; Daycare, sunny days pre-k, 456 Sample Ave; Dad's work, example co. hq, 789 Placeholder Blvd. Each card has Copy and Open in maps buttons, and the home and daycare cards end in a locked \"Tap for door code\" strip.", caption: "Every address and door code in the demo is a sample, one tap from copy or maps." },
      { src: "/img/projects/raines-handbook/05-day.webp", alt: "Phone screenshot of the demo Day page. A card reads \"Right now: wake up from nap / end quiet time, 8 items today · 2:30–3:00 pm\" with Today, Mon–Fri and Sat–Sun tabs. Below are filter chips All, Morning, Afternoon, Evening and the first timeline rows: \"~7:00 AM, Wake: wake up, 2 if-thens\" and \"After wake, Meal: breakfast, note\".", caption: "The full-day timeline, with a weekday and weekend split and if-then notes on each step." },
      { src: "/img/projects/raines-handbook/06-sign-in.webp", alt: "Phone screenshot of the raineshandbook.com root page signed out: a card with a dog emoji, the title \"raine's handbook\", the line \"For caring for the little one + the dogs.\", a Sign in button, the note \"New to this? Check your email for an invite from Netlify.\" and a \"See the demo\" button.", caption: "Signed out, the real handbook shows only a sign-in card and a link to the demo." },
      { src: "/img/projects/raines-handbook/07-privacy-checks.webp", alt: "Dark terminal-style text. It shows \"npm run build && npm run check:public\" ending in \"[check:public] 45 terms (45 listed + 0 from env), 53 text files scanned in dist, 1014 binary skipped, 0 hits\"; then a verbose vitest run of tests/demo.test.ts and tests/demoVsReal.test.ts with 15 passing tests such as \"demo payload > carries no denylisted private string\" and \"demo data path > never fetches the handbook function and never touches the real cache\", ending \"Tests 15 passed (15)\"; then a full \"npx vitest run\" ending \"Test Files 9 passed (9), Tests 140 passed (140)\".", caption: "The privacy scan of the built site finds 0 private terms, and all 140 tests pass, including 15 that check the demo." },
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
      { src: "/img/projects/family-tree/01-record-on-node.webp", alt: "Dark detail panel in the family tree viewer for Aleksandra Dzieciątko, 2x-great-grandmother, tagged Primary record, born Poland. On the left a scanned two-page handwritten Polish parish register with the caption \"Marriage act no. 115, Biała Podlaska (Wola), 8 Sep 1923\", source szukajwarchiwach 35/1645, scan 180. On the right vitals, a research note saying the act was re-read at full resolution and the village reads Korczówka, not Horeszówka, and a life story.", caption: "The viewer's card for one ancestor, with the 1923 marriage act scan attached and the note on how it was re-read." },
      { src: "/img/projects/family-tree/02-viewer-confidence.webp", alt: "Pan-and-zoom pedigree chart on a dark background titled \"The Pachulski Family Tree\". Polish ancestor cards with a green confidence dot each, joined by connector lines; one faded card with a dashed border reads \"parents not yet found\" and names the unscanned 1886-1904 Łomazy books. A legend along the bottom lists the five confidence grades (Primary, Public record, Aggregator, Inferred, Not yet found) and eleven heritage colors. A black box at top right covers a sibling name.", caption: "The Polish branch in the viewer, with the confidence legend and a dashed \"not yet found\" placeholder." },
      { src: "/img/projects/family-tree/03-dp2-card.webp", alt: "Viewer detail panel for Stanisław \"Stanley\" Koziej Sr., 2x-great-grandfather, Primary record, born 1 May 1900 in Galicia, died 2 Apr 1990 in St. Joseph, Missouri. On the left a scanned A.E.F. D.P. Registration Record card filled in by hand, stamped \"Emigrated to USA\", captioned with Arolsen Archives document ID 67827518.", caption: "A WW2 displaced-person registration card from the Arolsen Archives, attached to the ancestor it documents." },
      { src: "/img/projects/family-tree/04-marriage-1825.webp", alt: "Scan of a handwritten 1825 marriage record on aged paper: William M. Gallishan of the Parish of Lincoln, County of Sunbury, and Phebe Gallishan, married by licence with consent of their parents on 12 March 1825 by Stephen Peabody, Justice of the Peace, witnessed by David Nason and John Morgan.", caption: "A New Brunswick marriage record from 1825, one of the scans the pipeline saved to disk." },
      { src: "/img/projects/family-tree/05-colonial-line.webp", alt: "Pedigree chart section of the maternal line in New Brunswick and colonial Massachusetts. Most cards carry a green Primary dot; one card with a purple Inferred dot reads \"Stephen Gullison Jr. [favored] — or James Gullison\" with the note \"THE ONE SOFT RUNG\"; a card with an amber Aggregator dot shows the Larkin line to Charlestown 1638. The confidence legend runs along the bottom.", caption: "The colonial maternal line, with one inferred link marked as inferred among primary records." },
      { src: "/img/projects/family-tree/06-research-log.webp", alt: "Four monospace text excerpts on a dark background, each headed by a file path and line range. The first reads \"Pass 1 — 2026-06-05 (109 agents, adversarially verified)\" and diagnoses the records as browser walls, not paywalls, so Pass 2 must be Playwright-driven. The second is an agent's note ranking Korczówka as a weaker secondary candidate. The third is \"Pass 24 ... HORESZÓWKA SOLVED: the act says KORCZÓWKA\". The fourth is a Deviations entry saying an agent was stood down within the hour when the re-read falsified its premise.", caption: "Excerpts from the research log: the 109-agent first pass, and a claim being overturned by a re-read of the record." },
      { src: "/img/projects/family-tree/07-counts-run.webp", alt: "Terminal output in a dark box. python3 stats.py prints: author's side 136 nodes, spouse's side 29 nodes, children at the root 2, total nodes 167, confidence primary 107, agg 52, nf 3, probable 3, inferred 2, primary share 107/167 = 64.1%, heritage origins (11) with counts from scotland 46 to tahiti 3, PHOTOS entries 59. Then wc -l on serve.py prints 117.", caption: "A count of the tree the viewer serves: 167 nodes, 64.1% graded primary, 11 origins." },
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
