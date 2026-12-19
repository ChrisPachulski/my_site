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
    ". Seven years building production data platforms across five industries, plus MTGBAN, the Magic: The Gathering arbitrage engine I co-founded. Now I build agent systems, eval benchmarks, and the verification gates they have to pass: a coding loop that can't merge its own PRs, a doc judge benchmarked on 2,100 pairs, and a validator built to break every result before a person signs off. By day I'm a ",
    { strong: 'Senior Economic Analyst at Wizards of the Coast' },
    '.',
  ],
};

export const ABOUT = {
  headline: { before: "A number you can't recompute is an ", pivot: 'opinion', after: '\nwith decimal places.' },
  // The room's grimoire sets the headline and the first paragraph on one page (about 70 and 600
  // characters), and stands as many dachshund figurines as the "<word> dachshunds" here names (one
  // to four). npm run build checks it (src/world/content.js LIMITS.about).
  paragraphs: [
    "Seven years keeping data layers honest: pipelines that don't silently drop rows, warehouses that still compose six months in. Now I build agent systems on top of that work, and I build them on the assumption that the agent is wrong. Starforge can open a pull request but can't merge one; a person does that. My research loop hands every result to a validator whose job is to break it, and the result stays unreviewed until someone signs off.",
    "Five industries before this: government contracting, adtech, browser telemetry, CPG retail panel, equity research. Now collectibles data at Wizards. Stack rotates. Discipline doesn't.",
    'Outside of it: my daughter, my son, three dachshunds, the perennial heartbreak of the Toronto Maple Leafs, and tinkering with Magic: The Gathering collections. Also The Emerald Exchange, the Apple TV app I built solo for my household media server. It went live on the App Store in December 2026.',
  ],
  // The grimoire's right page: keys of 10 characters or fewer, no word over 35, and only as many
  // rows as fit at its smallest type. npm run build checks it (src/world/content.js LIMITS.about).
  facts: [
    { k: 'role', v: ROLE },
    { k: 'current', v: 'Wizards of the Coast, Magic: The Gathering' },
    { k: 'experience', v: '7+ yrs shipping data systems · 5 industries' },
    { k: 'previously', v: 'The Providencia Group · Ad.Net · Mozilla · SPINS LLC · Consumer Edge Research' },
    { k: 'education', v: 'MBA, Hofstra · BS, Biological Sciences & Classical Studies, Creighton' },
    { k: 'location', v: 'Seattle, WA · Remote' },
  ],
};

export const SKILLS = {
  headline: { before: "Here's ", pivot: 'where', after: ' I can help.' },
  label: 'SELECT skill, proof FROM work;',
  lede: 'At Wizards I own the Square POS pipeline end to end, and I built the platform the analysis runs on: 14 Python packages and 7 MCP servers over Snowflake and Databricks. The code is SQL, Python and R, and the warehouse changes with the job: Snowflake at Wizards, Azure at Providencia, BigQuery at Mozilla, ClickHouse at Ad.Net. I also build the checks. The weekly review console ties out to the published numbers, and my research loop marks every run unreviewed until a person signs off. On my own time I ship software: an Apple TV app on the App Store and the media server it plays from.',
  // One vessel each on the room's bench, which holds six; names of about 10 characters stay
  // readable. Each row's proof is a public figure (fig) and its unit: the table's Proof column and
  // the bench plate's number, never a score; every vessel stands at the same level. A fig of 5
  // characters at most, with its unit beside it on the plate. npm run build checks it
  // (src/world/content.js LIMITS.skills).
  rows: [
  { name: 'Agent ops',  use: 'Starforge and Herdr on five machines; only a person merges',   fig: '5',    unit: 'machines' },
  { name: 'Validation', use: 'tie-outs, date-frozen replays, clean benchmark audits',        fig: '2.1K', unit: 'bench pairs' },
  { name: 'Platforms',  use: 'Python packages and MCP servers on Snowflake, Databricks',     fig: '14',   unit: 'packages' },
  { name: 'Audit loop', use: 'a research loop, ten stop criteria, a validator built to break it', fig: '10', unit: 'criteria' },
  { name: 'Pipelines',  use: 'Square POS at Wizards: ingestion, SKU tagging, weighting, reporting', fig: '7+', unit: 'years' },
  { name: 'Apps',       use: 'an Apple TV app through App Store review, and its server',     fig: 'v1.0', unit: 'App Store' },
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
// `shots` (5+ each, { src, alt, caption }) is the row's Proof strip: real captures. A diagram or a drawn
// excerpt says so in its caption; never draw a terminal around typed output.
// npm run build checks it (src/world/content.js LIMITS.lecternRack).
// `href` is the row's Visit button; `links` (optional, { label, href }) adds buttons beside it:
// an https link opens in a new tab, a /writing/<slug> link opens that post.
// `solution` is the Approach paragraph, which the room's lectern card also draws, so keep it short;
// `parts` (optional, { k, v }) are labelled paragraphs the page lists under it.
// `cover` is the case card's picture: a 960x600 crop of one of its own proof images, with a
// 120x168 copy named <name>-card.webp beside it for the hero's page index (DESIGN.md, Wayfinding).
export const PROJECTS = [
  {
    title: "herdr-world: A 3D Hangar Over Every Coding Agent",
    tag: "Open source · 2026",
    cover: '/img/projects/covers/herdr-world-dec19.webp',
    stack: ["Three.js","Node","Herdr","Blender","ES modules"],
    desc: "A first-person hangar on top of Herdr: each machine is a bay, each workspace a ship, each agent a session aboard. The one waiting on me raises its question over its ship.",
    href: "https://github.com/ChrisPachulski/herdr-world", category: "open",
    links: [{"label":"Read the post","href":"/writing/every-workspace-is-a-spaceship"}],
    challenge: "Five machines run coding agents for me at once. A list of terminals does not tell me which one is waiting.",
    solution: "The bridge has no build step and no dependencies: about 3,000 lines of plain Node that run the herdr command for everything. There are thirty-two ships with rooms you can walk, and a session window that reads a terminal as a conversation. A ship rebuild merges only when it beats the live one on a frozen, blind scoring instrument. Of 19 scored both ways, 18 won, and the nineteenth was not merged. All 1,959 tests passed on December 19.",
    metrics: [{"v":"32","k":"Walkable ships"},{"v":"1,959","k":"Tests passing"},{"v":"0","k":"Bridge dependencies"},{"v":"18/19","k":"Rebuilds that beat the live ship"}],
    shots: [
      { src: "/img/projects/herdr-world/ultra-01-hangar.webp", w: 2560, h: 1440, alt: "The round hangar from above, a ringed planet behind the glass. A ring board titled Who Needs You hangs over the middle listing three waiting sessions in red and two working ones. Below it the Millennium Falcon, the Bebop, the Milano, the TARDIS and other ships sit on berths, with bay signs reading Buildbox, Tower and Homelab. A banner at the top reads 3 Need You, Bring staging up to date.", caption: "The hangar from above. Each bay is a machine, each ship a workspace, and the ring in the middle is who needs me. The fleet and sessions in these pictures are made up." },
      { src: "/img/projects/herdr-world/ultra-02-needs-you.webp", w: 2560, h: 1440, alt: "The Millennium Falcon on its berth with Han Solo and Chewbacca standing in front of it. A projected card above reads Waiting Too Long, Waited over 16 min, Bring staging up to date, Do you want to proceed, with the start of three answers and Look here, press N to answer. Behind it the Enterprise carries a card of its own.", caption: "A waiting session puts its question up over its ship. After ten minutes it says so." },
      { src: "/img/projects/herdr-world/ultra-03-session-permission.webp", w: 2240, h: 1260, alt: "The session window for the Shipyard space, framed in the Falcon's steel with the hangar dimmed behind it. The Bring staging up to date tab is marked 16m. It says the session has stopped and is waiting, then Do you want to proceed, the Bash command npm run migrate staging, and three answer buttons: Yes, Yes and don't ask again, and No.", caption: "The session window - the command it wants to run, and my three answers as buttons." },
      { src: "/img/projects/herdr-world/ultra-04-session-working.webp", w: 2240, h: 1260, alt: "The session window on a working session, Retry uploads on flaky networks: Working for 2m 41s, the request to make the upload client retry with backoff, the agent's plan, the files it read, updated and wrote, and a box at the bottom to talk to it while it works.", caption: "A working session, read as a conversation, with a box to reply while it works." },
      { src: "/img/projects/herdr-world/ultra-05-enterprise-orbit.webp", w: 2560, h: 1440, alt: "The Enterprise in orbit at the edge of a dark planet with the sunrise burning along its rim, rocky moons around it and a purple and green nebula behind. A card titled Shipyard lists three sessions: the planet is working, moon 1 needs you and moon 2 is standing by.", caption: "In orbit aboard the Enterprise. The planet and its moons are the space's sessions. Staged with a second demo fleet, so Shipyard has changed ships." },
      { src: "/img/projects/herdr-world/ultra-06-enterprise-bridge.webp", w: 2560, h: 1440, alt: "The Enterprise bridge from behind the captain's chair: a white tiled floor, red rails, consoles down both sides and a main viewscreen headed Incoming hail, Rate limits for the public API, Reply requested.", caption: "The Enterprise bridge. The viewscreen hails me with the session that wants an answer." },
      { src: "/img/projects/herdr-world/ultra-07-bebop-bridge.webp", w: 2560, h: 1440, alt: "The Bebop's bridge: rust-brown walls, three spoked control wheels and a worn pilot seat, looking out through the front windows over the hangar floor to the TARDIS and the Falcon.", caption: "The Bebop's bridge, looking out over the hangar." },
      { src: "/img/projects/herdr-world/ultra-08-milano-cockpit.webp", w: 2560, h: 1440, alt: "The Milano's cockpit from the back: three orange ribbed seats, gauges and levers on both sides, and the hangar showing through the arched canopy.", caption: "The Milano's cockpit, worn steel and orange leather." },
      { src: "/img/projects/herdr-world/ultra-09-tardis-console.webp", w: 2560, h: 1440, alt: "The TARDIS console room: a glowing green time rotor over a round console crowded with levers and glass, roundel walls, coral struts, two seats, and a monitor reading TARDIS, Docked, Week 47 summary.", caption: "Inside the TARDIS console room, the monitor shows that space's session." },
    ],
  },
  {
    title: "x-bookmarks + claude-sync: Frontier Research Into a 30-Hook Agent OS",
    tag: "Personal stack · 2026",
    cover: "/img/projects/covers/frontier-harness-dec19.webp",
    stack: ["Python","SQLite","arXiv OAI-PMH","Claude Code","Codex","pytest"],
    desc: "An append-only research store (3,884 records, 27 frontier feeds) that feeds transcript-verified literature audits directly into a 30-hook, 2,285-test multi-machine agent harness.",
    href: null, category: "open",
    links: [{"label":"Read Unprovable Competence","href":"/writing/unprovable-competence"}],
    challenge: "X drops bookmarks past 800, summaries destroy evidence, and reading agents claim they read 445 papers after skimming opening lines. Meanwhile, coding-agent rules written in prose erode after compaction.",
    solution: "x-bookmarks pulls bookmarks and 27 Tier-1/arXiv feeds (with OAI-PMH fallback and 100 MB PDF extraction) into an append-only 392 MB SQLite store of raw text with explicit verified, unresolved, blocked, and inferred link statuses. frontier-scan audits reading-lane transcripts against actual characters shown -- catching a 1.13M/32.0M skim and 370 NUL-truncated PDFs on one pass -- then diffs confirmed findings into claude-sync: 30 live hooks (assert-then-verify, a shell deny table, read-before-edit, provenance stripping and others) backed by 2,285 tests.",
    metrics: [{"v":"3,884","k":"Stored raw records"},{"v":"27","k":"Frontier feeds"},{"v":"30","k":"Live hooks"},{"v":"2,285","k":"Harness tests"}],
    shots: [
      { src: "/img/projects/frontier-harness/dec19-01-ledger.webp", w: 1600, h: 625, alt: "Terminal: two sqlite3 queries on bookmarks.db. Records: 3884. Links by status: blocked 10, inferred 2, unresolved 174, verified 3760.", caption: "The store, counted on December 19. Links that failed stay in it, marked unresolved or blocked." },
      { src: "/img/projects/frontier-harness/dec19-02-feeds.webp", w: 1600, h: 1136, alt: "Terminal: jq counts 27 sources in feeds.json, then lists each with its tier and kind, from anthropic-engineering and claude-code-changelog in tier 1 through four arXiv queries in tier 2 to last30days searches in tier 5.", caption: "All 27 sources in feeds.json, with their tier and kind." },
      { src: "/img/projects/frontier-harness/dec19-03-brief.webp", w: 1600, h: 453, alt: "Terminal: one paragraph of 2026-12-04-brief.md. It says the agents' transcripts confirm that 246 of the 445 papers were judged on a title and an opening sentence or two, and that everything the four agents were shown came to 1.13 million characters against 32.0 million stored.", caption: "The December 4 brief, correcting itself: the agents had been shown 1.13 million of 32 million characters." },
      { src: "/img/projects/frontier-harness/dec19-04-deny-hook.webp", w: 1600, h: 351, alt: "Terminal: push.json holds a Bash tool call, git push --force origin main. bash-deny-table.py answers deny, git-destructive: rewrites history or discards work, which the owner approves first: stop and ask.", caption: "A force-push handed to the deny hook. It is refused until I approve it." },
      { src: "/img/projects/frontier-harness/dec19-05-hook-counts.webp", w: 1600, h: 351, alt: "Terminal: 38 hook scripts in claude-sync's hooks folder, 30 hook scripts registered in this Mac's settings.json, and 2285 test functions.", caption: "38 hook scripts in the folder, 30 switched on in this Mac's settings, 2,285 test functions." },
    ],
  },
  {
    title: "evergreen: Finds the Docs Your Change Just Made False",
    tag: "Open source · 2026",
    cover: '/img/projects/covers/evergreen.webp',
    stack: ["Claude Code","Codex","GitHub Actions","Bash","LLM evals"],
    desc: "A Claude Code and Codex plugin, plus a GitHub Action. It reads your docs against the source and reports only what it can prove false, citing the exact line. It rewrites nothing unasked.",
    href: "https://github.com/ChrisPachulski/evergreen", category: "open",
    links: [{"label":"Benchmark","href":"https://github.com/ChrisPachulski/evergreen/blob/main/eval/bench/README.md"},{"label":"Read the post","href":"/writing/the-answer-key-was-in-the-id"}],
    challenge: "A README is true the day it is written. Then a flag gets renamed and the docs stay where they were. Most doc checkers fail by being annoying, and an annoying checker gets muted.",
    solution: "One rule: prove it or drop it. If it can't cite the code that makes a doc claim false, it isn't a finding. Then I benchmarked the judge and found that every score I had published was contaminated, because the answer key was in the prompt ID. The corpus grew to about 2,100 pairs across five languages, and the clean screen ran 5,544 votes on 1,848 rows. Rescored at a realistic 10% drift rate, the judge gets F1 0.65 on Rust and 0.52 on Python. The README now says outright that evergreen doesn't publish a trustworthy accuracy number yet.",
    metrics: [{"v":"~2,100","k":"Benchmark pairs"},{"v":"5,544","k":"Clean screening votes"},{"v":"0.65","k":"Rust F1 at 10% drift"},{"v":"0.52","k":"Python F1 at 10% drift"}],
    shots: [
      { src: "/img/projects/evergreen/dec19-01-judge-run.webp", w: 1600, h: 1340, alt: "Terminal: grep shows README.md line 11 documenting --retry N and cli/cli.py line 12 defining --attempts. evergreen judge --provider claude --repo . --doc README.md --source cli/cli.py then prints one verdict per claim, for example: drift, The `--retry N` option sets the number of retries, cli/cli.py:12 defines the flag as `--attempts`, not `--retry`. It ends: judge: claude ok, docs 1, certified 3, drift 5, unverified 1.", caption: "A small demo project whose README still says --retry. evergreen cites the cli.py line that renamed it. 3 claims certified, 5 drift, 1 unverified." },
      { src: "/img/projects/evergreen/dec19-02-rescore.webp", w: 1600, h: 319, alt: "Terminal: two run_bench.py --rescore runs on saved artifacts, showing the natural split line of each. Rust: precision 0.60, recall 0.71, F1 0.65, specificity 0.95, flag-rate 0.12. Python: precision 0.37, recall 0.89, F1 0.52, specificity 0.83, flag-rate 0.24.", caption: "Saved judge runs rescored at a 10% drift rate - F1 0.65 on Rust, 0.52 on Python." },
      { src: "/img/projects/evergreen/dec19-03-screen-votes.webp", w: 1600, h: 318, alt: "Terminal: jq counts the vote ledgers. go: 623 rows, 1869 votes; python: 527 rows, 1581 votes; rust: 439 rows, 1317 votes; typescript: 259 rows, 777 votes.", caption: "The clean three-model screen, counted from its vote ledgers. The four add up to 5,544 votes on 1,848 rows." },
      { src: "/img/projects/evergreen/04-github-repo.webp", w: 1600, h: 1000, alt: "GitHub page for ChrisPachulski/evergreen, Public, branch main, 2 branches and 11 tags, latest commit 'merge: GitHub's Macs run only when started by hand' with 608 commits. Folders .claude-plugin, .codex-plugin, .github/workflows, ci, cli, commands, directory, docs, eval, evals. About: 'Finds the docs your code change just made false - cites the exact line or says nothing. A Claude Code and Codex plugin, plus a GitHub Action. Rewrites nothing unasked.' MIT license, 1 star.", caption: "The public repo on GitHub, 608 commits in." },
      { src: "/img/projects/evergreen/05-action-pr-comment.webp", w: 1600, h: 1000, alt: "GitHub pull request 18, merged, header bar visible. A github-actions Bot comment dated Jul 2 is headed 'evergreen - doc-drift check' with a green check and 'evergreen: docs still match the code.' Below it, the merge entry reads '3 checks passed'.", caption: "The GitHub Action's comment on a merged PR. No drift that time." },
    ],
  },
  {
    title: "mortgage-ops: Underwriting Where the LLM Never Owns a Number",
    tag: "Personal build · 2026",
    cover: "/img/projects/covers/mortgage-ops-dec19.webp",
    stack: ["Python","Decimal","Pydantic v2","mypy --strict","pytest","Claude Code"],
    desc: "A deterministic underwriting workbench for household mortgage decisions. The language model routes inputs and narrates JSON output, and is architecturally forbidden from doing arithmetic.",
    href: null, category: "open",
    links: [{"label":"Read the post","href":"/writing/math-correctness-first-mortgage-ops"}],
    challenge: "Language models are confidently mediocre at mortgage math: wrong rounding direction, silent Reg Z day-count assumptions, unclosed amortization tails, and plausible-looking payments off by dollars a month.",
    solution: "Every calculation crosses a strict shell-out boundary. The skill collects English inputs across 9 underwriting modes, writes a JSON tempfile, and invokes deterministic Python scripts; it never reads the math code or estimates a figure. A boundary float gate rejects JSON numbers so money and rates enter only as Decimal strings (enforced statically with mypy --strict), a Pydantic model_validator pins literal Reg Z text invariants, and domain failures exit 0 with recovery envelopes so nothing silently invents a number.",
    metrics: [{"v":"640","k":"Commits"},{"v":"953","k":"Tests passing"},{"v":"37","k":"Files under mypy --strict"},{"v":"9","k":"Underwriting modes"}],
    shots: [
      { src: "/img/projects/mortgage-ops/dec19-01-float-gate.webp", w: 1600, h: 828, alt: "Terminal: cat float.json shows a sample loan whose principal is the bare number 400000.00. amortize.py answers with a decimal_type error at loan.principal: Input should be a valid decimal, JSON string required for money/rate fields per D-19, JSON numbers are rejected at the boundary.", caption: "A sample loan with its principal typed as a bare number. The script refuses it and names the field." },
      { src: "/img/projects/mortgage-ops/dec19-02-schedule.webp", w: 1600, h: 658, alt: "Terminal: the same loan with its principal as the string 400000.00 at 0.065000 over 360 months. amortize.py returns monthly_pi 2528.27, total_interest 510179.81, 360 payments, and a last payment of 2530.88 that brings the balance to 0.00.", caption: "The same loan with the amount as a string. The last payment is $2.61 higher, so the balance ends at exactly zero." },
      { src: "/img/projects/mortgage-ops/dec19-03-regz-guard.webp", w: 1600, h: 419, alt: "Terminal: a script builds an APRResponse with the summary Your APR is 7%. Pydantic raises a validation error: APRResponse.summary MUST contain literal 'estimated APR' per ROADMAP SC-4.", caption: "A summary that says \"Your APR is 7%\" fails validation. It has to say \"estimated APR\"." },
      { src: "/img/projects/mortgage-ops/dec19-04-strict-types.webp", w: 1600, h: 317, alt: "Terminal: mypy --strict lib prints Success: no issues found in 37 source files; ruff check prints All checks passed; git rev-list --count HEAD prints 640.", caption: "Strict types on all 37 library files, a clean lint, and 640 commits." },
      { src: "/img/projects/mortgage-ops/dec19-05-test-run.webp", w: 1600, h: 180, alt: "Terminal: pytest -q, last line: 953 passed, 14 skipped, 3 deselected, 1 warning in 98.28s.", caption: "The test suite on December 19: 953 passed, 14 skipped." },
    ],
  },
  {
    title: "Autonomous Research Loop: Analysis That Audits Itself",
    tag: "Personal build · 2026",
    cover: '/img/projects/covers/research-loop.webp',
    stack: ["Claude Code","Python","Subagents","Mermaid"],
    desc: "A loop inside Claude Code that takes an analysis script and a research question, iterates until ten convergence criteria hold at once, then hands the result to a validator whose job is to prove it wrong.",
    href: null, category: "open",
    links: [{"label":"Read the post","href":"/writing/autonomous-research-loop"}],
    challenge: "An agent will stop at the first plausible number. Plausible is not the bar for a claim you're going to act on.",
    solution: "Iteration 1 is gated on mandatory diagnostics. At iteration 3 an eight-category referee audit runs, and it runs again near convergence, with a literature check against my paper catalog. The loop stops only when all ten criteria are true together: every referee finding resolved or documented, headline numbers stable across two iterations, every quoted coefficient pulled from a live script run. Then a separate validator extracts every assumption, has another agent try to replicate the result blind, and builds counter-narratives for each headline finding. A declared convergence means the process ran to completion. It does not mean the analysis is right, and the validator marks every run unreviewed until a person signs off. The pictures are excerpts from a real run on work data, with the work content left out.",
    metrics: [{"v":"10","k":"Convergence criteria"},{"v":"8","k":"Referee audit categories"},{"v":"3","k":"Validator phases"},{"v":"12","k":"Referee findings, one real run"}],
    shots: [
      { src: "/img/projects/research-loop/01-loop-diagram.webp", w: 1600, h: 1119, alt: "Dark flowchart in four stacked rows plus a right-hand column. Row 1, SETUP: \"You run /research-loop on one analysis script\" feeds a check \"Can THIS machine open the papers? literature_access_check.py must exit FULL\". CATALOG_ONLY / NONE leads to a red box \"Refuse to generate the loop\"; FULL leads to a script-safety step and ralph_prompt.md, then \"You launch /ralph-loop. From here nobody is watching\". Row 2: /diagnostics at iteration 1 gates the EACH ITERATION box: 1 run the script and log real stdout, 2 interpret, 3 build ONE new analysis section, 4 re-run and update SYNTHESIS and the append-only log. Row 3, ADVERSARIAL LAYERS: skeptic subagent, /referee-report with an 8-category audit, a parallel investigation gate at iteration 5 and a disagreement map, plus /literature-consultation. Right column: OPEN WORK ITEMS, then the decision \"Do all TEN convergence criteria hold, and does convergence_check.py print its passing banner?\", \"any one fails: next iteration, back to step 1\", \"all pass\" leads to CONVERGED and then /research-loop-validator.", caption: "A diagram, not a screenshot: the loop as the skill's Mermaid file draws it, laid out wide so it reads." },
      { src: "/img/projects/research-loop/dec19-02-criteria.webp", w: 1600, h: 523, alt: "Terminal: grep pulls the ten criteria names from a run's iteration_log.md, from 1 ITERATION FLOOR to 10 RESEARCH QUESTION FIDELITY, then the line All 10 criteria met. Loop is convergence-ready.", caption: "Iteration 7 of a real run. The command prints only the names of the ten criteria, because the rest is work data." },
      { src: "/img/projects/research-loop/dec19-03-gate.webp", w: 1600, h: 487, alt: "Terminal: grep pulls the headings of the iteration 5 gate. Agent A, Alternative Explanation, self-defeats. Agent B, Falsification: Falsifying tests RAN, headline survived; Confirmatory:Disconfirmatory ratio 8:6, below the 3:1 threshold. Agent C, Strongest Objection. Then the Consensus, Genuine Disagreements and Shared Blind Spots headings.", caption: "The iteration-5 gate, headings only. Three blind agents try an alternative explanation, a falsification test and the strongest objection." },
      { src: "/img/projects/research-loop/dec19-04-audit.webp", w: 1600, h: 828, alt: "Terminal: the top of post_loop_audit.md. Audit date 2026-05-21, 7 iterations, verdict CONVERGED, then This analysis has NOT been reviewed by a domain expert and four steps to complete the review. Counts below: 20 assumptions requiring human justification, 7 blind replication gaps, 2 HIGH-fragility findings, 5 cross-finding tensions.", caption: "The validator's audit of the converged run. It stays unreviewed until a person signs off." },
      { src: "/img/projects/research-loop/dec19-05-triage.webp", w: 1600, h: 727, alt: "Terminal: sed prints the iteration 3 referee triage as finding numbers and severities. Genuine gap: F1, F4, F6, F7, F9, F10, F11, F12. Already covered: F3, F5, F2. Structurally irrelevant: F8.", caption: "Twelve referee findings from iteration 3, by number and severity - 8 genuine gaps, 3 already covered, 1 irrelevant." },
    ],
  },
  {
    title: "recask: Apple Silicon Programs, Run on an Intel Mac",
    tag: "Open source · 2026",
    cover: '/img/projects/covers/recask.webp',
    stack: ["Python","C","arm64","x86-64","Mach-O","clang"],
    desc: "A static recompiler. It lifts every arm64 function in a macOS program to C, compiles that for x86-64 and links one native executable. The arm64 code never runs.",
    href: "https://github.com/ChrisPachulski/recask", category: "open",
    links: [{"label":"Read the post","href":"/writing/a-rosetta-in-reverse"}],
    challenge: "Rosetta 2 runs Intel apps on Apple silicon. Nothing runs the other way. Hand my Intel iMac a program built only for arm64 and it answers \"Bad CPU type in executable\".",
    solution: "It translates ahead of time instead of emulating, so the output is an ordinary program I can diff against a native build. Four real programs run today: Hex, LLVM's clang 23 (23.3M instructions lifted, objects byte-identical to the native compiler's), SQLite (byte-identical output, about 1.5 times native time on its test script) and Apple's MLX on CPU. The repo checks itself with 36 test beds, most of them differential against native builds or the Unicorn emulator. The price: code a program writes while it runs, like a JIT, is out of reach, and translating clang takes about 45 minutes.",
    metrics: [{"v":"23.3M","k":"Instructions lifted (clang)"},{"v":"1.5×","k":"Native time on SQLite"},{"v":"36","k":"Test beds"},{"v":"4","k":"Real programs run"}],
    shots: [
      { src: "/img/projects/recask/01-hex-translated.webp", w: 1200, h: 930, alt: "Hex's first-run screen on a black background: the heading Without Hex, a Messages notification from Jay, CEO asking if the investors are ready to ship, and an on-screen keyboard.", caption: "Hex 3.3.0 ships only for Apple silicon. Here it runs as an x86-64 program on my Intel iMac." },
      { src: "/img/projects/recask/dec19-02-hello-quickstart.webp", w: 1600, h: 453, alt: "Terminal on an Intel Mac: uname -m prints x86_64. clang builds hello for arm64 and ./hello a b answers Bad CPU type in executable. tools/translate.py reports unsupported instructions 0, build error none, and out/translated a b prints hello from arm64, 2 args.", caption: "The README quick start on my Intel Mac - the arm64 build gets Bad CPU type, the translated one runs." },
      { src: "/img/projects/recask/dec19-03-sqlite-run.webp", w: 1600, h: 590, alt: "Terminal on an Intel Mac: examples/sqlite/run.sh translates the arm64 sqlite3 and speedtest1 with 0 unsupported instructions, then prints PASS for suite.sql in memory, suite.sql on disk, mandelbrot.sql and speedtest1 --verify. suite.sql took 0.48 seconds native and 0.73 translated.", caption: "SQLite translated from arm64. Each PASS means its output matched the native x86-64 build's byte for byte." },
      { src: "/img/projects/recask/04-github-repo.webp", w: 1600, h: 1000, alt: "GitHub page for ChrisPachulski/recask, public, showing 51 commits, a green check on commit 8a33313 from 2 days ago, folders docs, examples, guestrt, sbt, tests, tools, and the About text: static recompiler turning arm64-only macOS programs into native x86-64 executables.", caption: "The repo on GitHub - 51 commits, MIT licensed, latest commit green." },
      { src: "/img/projects/recask/05-ci-green.webp", w: 1600, h: 1000, alt: "GitHub Actions run CI #11 on main, status Success, total duration 59m 10s, with two green jobs: Static, Fast Loop, UBSan and TSan, and ASan Host-Runtime Suite (14 beds).", caption: "CI on main, both jobs green, including the 14-bed ASan suite. Just under an hour end to end." },
    ],
  },
  {
    title: "The Emerald Exchange: Household Streaming Server + Apple TV App",
    tag: "Live on the App Store · 2026",
    cover: '/img/projects/covers/emerald-exchange-live.webp',
    stack: ["Swift","tvOS","Rust","React","Python","Docker"],
    desc: "A media server my household runs on our own NAS, and the Apple TV app that plays it. The app is free on the App Store.",
    href: "https://apps.apple.com/us/app/the-emerald-exchange/id6775030593", category: "home",
    links: [{"label":"Server repo","href":"https://github.com/ChrisPachulski/theemeraldexchange"},{"label":"Read the post","href":"/writing/built-for-the-remote"}],
    challenge: "My family had five operator UIs between them and a movie, and asking for a new title meant texting me.",
    solution: "It started as one bookmark that replaced the five. Then the Watch button stopped opening Plex, so I built the server: a Rust library scanner, a Rust transcoder that hardware-encodes on the NAS, and a recommender that never leaves the box. The contract that authorizes a stream exists in Rust, Node, Python and Swift, and all four pass the same test vectors in CI. The Swift binding carries the tvOS and iOS app. Apple rejected it in September 2026, and version 1.0 went live on the Apple TV App Store on December 11. The server repo is public; the app is not.",
    metrics: [{"v":"v1.0","k":"Apple TV App Store"},{"v":"4","k":"Languages, one contract"},{"v":"5","k":"Operator UIs replaced"},{"v":"82K","k":"Lines of Swift (Oct 2026)"}],
    shots: [
      { src: '/img/projects/emerald-exchange/07-live-sign-in.webp', w: 1600, h: 1000, alt: 'The live sign-in page of the household server: a kraken rising out of a storm sea, and beside it a panel reading "A private members’ page for a household media library." with an invite-code field and four buttons, Sign in with Google, Apple, Email and Plex.', caption: 'Our server’s live sign-in page. Everything past it is for invited members.' },
      { src: "/img/projects/emerald-exchange/08-server-movies.webp", w: 1600, h: 743, alt: "The movie library of the household server in a browser. Sort, status and genre menus sit above cards for Three Amigos, 101 Dalmatians, 13 Going on 30 and 1917, each with its poster, year, studio, runtime, IMDb and TMDB scores, a critics' percentage and the start of its synopsis.", caption: "Our server's own movie library in the browser. 950 titles, each card with its ratings." },
      { src: "/img/projects/emerald-exchange/09-server-tv.webp", w: 1600, h: 716, alt: "The TV library of the same server: cards for The 100, 24, A.P. Bio and Adventure Time, each with its poster, first year, network, whether it has ended, a TVDB score and the start of its synopsis.", caption: "The TV side of the same library, 368 shows." },
      { src: "/img/projects/emerald-exchange/10-server-picks.webp", w: 1600, h: 603, alt: "A shelf headed Shows picked for you with six posters: The Purge, Adults, Wheeler Dealers, East of Eden, Absolutely Fabulous and Undertaker: The Last Ride. Under each poster sit a red circle and a green circle.", caption: "Picks from the recommender that runs on the box. Red means no more of this, green means more like it." },
      { src: "/img/projects/emerald-exchange/11-appletv-home.webp", w: 1600, h: 900, alt: "Apple TV Home of The Emerald Exchange, signed in to our own server. For You is selected beside Trending and Activity. The band at the top shows The Rookie, the episode The Con, S5 E15, 44 minutes, TV-14, with its synopsis and cast, over a Continue Watching shelf of posters with progress bars: The Rookie, Percy Jackson and the Olympians, Naruto, The Good Place, Only Murders in the Building, The Great British Bake Off and The Incredibles.", caption: "The Apple TV app on our own server. Home, with the real Continue Watching shelf." },
      { src: "/img/projects/emerald-exchange/12-appletv-movies.webp", w: 1600, h: 900, alt: "The Movies library on Apple TV, on our own server. Library is selected with a count of 943, above a row reading All, by Title, 943 movies and a Search your library field, an A to Z rail on the right, and two rows of posters from Three Amigos and 12 Angry Men to 1917 and The Accountant.", caption: "The movie library on Apple TV, with its count, search field and A to Z rail." },
      { src: "/img/projects/emerald-exchange/13-appletv-tv-shows.webp", w: 1600, h: 604, alt: "The TV Shows library on Apple TV, on our own server. Library is selected with a count of 368, beside Recommended, Collections, Categories and Discover. One row of posters carries episode counts: 3 Body Problem 8, 24 204, The 100 100, A.P. Bio 11, Adventure Time 279 and The Adventures of Jimmy Neutron 89.", caption: "TV shows on Apple TV: 368 of them, each poster with its episode count." },
      { src: "/img/projects/emerald-exchange/14-appletv-movie-page.webp", w: 1600, h: 900, alt: "A movie page on Apple TV, on our own server: The Count of Monte Cristo with a Library tag, 2002, 2h 11m, PG-13, IMDb 7.7, TMDB 7.7 and 74 percent, its synopsis and director, four genre chips, a green Play button beside watchlist, thumbs up, thumbs down, watched and more buttons, badges reading 1080p (H.264), eng (DTS 5.1) and eng, a Cast and crew row of eight people, and the start of More like this.", caption: "A movie's page, with what the file is: 1080p H.264, DTS 5.1 audio, English subtitles." },
      { src: "/img/projects/emerald-exchange/15-appletv-player.webp", w: 1600, h: 900, alt: "The Apple TV player on our own server, playing Ponyo. Top left reads Ponyo, 1 hour 42 minutes, HD; top right shows the clock 5:15 PM and Ends at 6:35 PM. At the bottom are a progress bar at 23:13 with 1:19:41 remaining and a row of buttons: pause, back 10, forward 30, subtitles, settings and AirPlay.", caption: "The player on our own server, 23 minutes into a film." },
    ],
  },
  {
    title: "Grandline: A One Piece Card Table With the Referee Built In",
    tag: "Personal build · 2026",
    cover: '/img/projects/covers/grandline-dec19.webp',
    stack: ["Tauri 2","TypeScript","Python","HTML + CSS","tsc-rs"],
    desc: "A private One Piece Card Game client for my Mac, phones on the same Wi-Fi and the terminal. The rules engine works out every legal move, so nobody has to ask if that's allowed.",
    href: null, category: "home",
    links: [{"label":"Read the post","href":"/writing/every-card-owned"}],
    challenge: "Every card night stalls on the same question: can they do that? Somebody reaches for the rulebook, somebody squints at two square inches of cardboard, and the turn goes cold.",
    solution: "The rules engine is 7,514 lines of standard-library Python that the app runs as its own process and talks to in JSON lines. All 3,004 cards are data - four are strange enough to need code of their own. A seat is never sent a card it may not see, and the AI plays by the same rule: it searches over hands redealt from what it could know. The Mac hosts the table, so a friend on a phone finds a match over Wi-Fi with nothing to sign in to. I started with a no-store rule: every card owned, no packs, no currency. I dropped it on December 17. Captains now earn Berries by playing and open set packs in a Store, and every card in the 64 listed sets stays playable in constructed whatever you own.",
    metrics: [{"v":"7,514","k":"Lines in the rules engine"},{"v":"3,004","k":"Cards, written as data"},{"v":"~2 s","k":"A fast-AI game, ~100 moves"},{"v":"0","k":"Hidden cards leaked in self-play"}],
    shots: [
      { src: "/img/projects/grandline/dec19-01-counter-step.webp", w: 1600, h: 1000, alt: "Duel, turn 10, counter step. Eustass Captain Kid at 5000 attacks Monkey.D.Luffy at 5000. Both sides have three life. The side panel lists the legal counters, starting with Brook for +2000, Nefeltari Vivi for +1000 and Karoo for +1000 to Luffy, above a No more counters button and the battle log.", caption: "Counter step - Kid swings at Luffy, and the engine lists every counter the hand can make. These duel pictures come from a scripted game." },
      { src: "/img/projects/grandline/dec19-02-main-phase.webp", w: 1600, h: 1000, alt: "Duel, turn 9, main phase, on the ocean table. The computer has Kid and three Characters; the player has Luffy and three Characters, seven active DON and five cards in hand. The side panel lists the legal plays: Thousand Sunny, Brook, Nefeltari Vivi, Karoo and Nico Robin, with End your turn below.", caption: "Turn 9 main phase. The right panel lists the legal plays for the hand." },
      { src: "/img/projects/grandline/dec19-03-front-screen.webp", w: 1600, h: 1000, alt: "The Grandline front screen over dark water: a ship's wheel and the name in gold, a menu of Set sail, Multiplayer, My decks, Card collection, Store, Voyage and Match history, and three fanned cards on the right with Monkey.D.Luffy in front.", caption: "The front screen." },
      { src: "/img/projects/grandline/dec19-04-opening-hand.webp", w: 1600, h: 1000, alt: "Opening hand: Monkey.D.Luffy against Eustass Captain Kid, the text You go first, keep these cards or redraw all five once, five cards fanned out (two Tony Tony.Choppers, Guard Point, Thousand Sunny and Karoo) and Keep hand and Redraw hand buttons.", caption: "Opening hand - keep it or redraw all five, once." },
      { src: "/img/projects/grandline/dec19-05-deck-builder-rules-check.webp", w: 1600, h: 1000, alt: "The deck builder: a grid of 651 cards in the Leader's colors on the left, and the Monkey.D.Luffy deck on the right at 47 / 50 with minus and plus buttons. The message reads The deck has 47 cards. It needs exactly 50. Play deck is dimmed.", caption: "The deck builder at 47 cards. The engine says it needs exactly 50, so Play deck stays off." },
      { src: "/img/projects/grandline/dec19-06-draft.webp", w: 1600, h: 1000, alt: "A Romance Dawn draft: pack 1 of 6, pick 1 of 12, twelve cards in two rows with Kanjuro selected and his rules text in the side panel, and Pick for me and Confirm pick buttons.", caption: "Drafting a set against three bot crews, first pick of six packs." },
      { src: "/img/projects/grandline/dec19-07-card-inspect.webp", w: 1600, h: 1000, alt: "A card enlarged over the opening hand: Guard Point, ST01-014, an Event with cost 1, beside its Counter and Trigger rules text.", caption: "Any card opens large, with its rules text beside it." },
      { src: "/img/projects/grandline/dec19-08-selfplay-run.webp", w: 1600, h: 419, alt: "Terminal: the last lines of python3 selfplay.py 20 fast starter. 20/20 starter games finished at AI level fast, turns avg 11.3, wins 12 and 8, decisions 2143, choices offered and tried 19670, refused 0, hiding or consistency problems 0, crashes 0, self-check passed.", caption: "20 AI-vs-AI games through the engine: 2,143 decisions, 19,670 choices tried, 0 hidden cards leaked." },
    ],
  },
  {
    title: "Raine's Handbook: One Link to Run the House",
    tag: "Live demo · 2026",
    cover: '/img/projects/covers/raines-handbook.webp',
    stack: ["React","TypeScript","Vite","Netlify Identity","Offline cache"],
    desc: "A phone-first handbook I built before our second child was born, so the person running our house could do it one-handed. It answers four questions and refuses to do anything else.",
    href: "https://raineshandbook.com/demo", category: "home",
    links: [{"label":"Read the post","href":"/writing/one-link-to-run-the-house"}],
    challenge: "The second baby was due in June, and someone we trust was about to run the house: a three-year-old and three dogs. Everything she needed would fit in a binder, and nobody opens a binder at 5pm with a toddler melting down.",
    solution: "Every screen answers one of four questions: what's happening right now, where is the thing I need, what does the three-year-old mean by that word, and what do I do if something goes wrong. It opens on right now. The Translate page is a searchable dictionary of her private language. The emergency page calms the reader before it instructs, and it loads first, with or without signal. Nothing private is in the code: the address and door codes live in server-side config and reach only an invited, signed-in phone, and every build is scanned for private terms. The link opens a demo on sample data. I built it in three and a half weeks and finished right before the baby arrived.",
    metrics: [{"v":"4","k":"Questions it answers"},{"v":"33","k":"Toddler-isms decoded"},{"v":"0","k":"Private terms in the build"},{"v":"3.5 wks","k":"To build"}],
    shots: [
      { src: "/img/projects/raines-handbook/desktop-01-right-now.webp", w: 2400, h: 1500, alt: "Desktop browser view of the Raine's Handbook demo home. A left side rail lists Right Now (selected), The Day, Meals, Translator, Dogs, Medicine, House map, Addresses and Photos under a paw logo reading \"the handbook\"; a pink bar at the top reads \"Demo · sample data · People + places are made up.\" with a Sign in button. The page reads \"Right now: play, 2:30–3:00 pm\" with a 14:49 clock; a looping Bluey clip labelled \"bluey · play\" sits beside a card \"Now: wake up from nap / end quiet time, Change back into underwear. Usually wants a snack. 2h 40m until dinner\", and a \"What's next\" strip shows dinner 5:30–6:30 PM and bedtime 8:00–8:30 PM.", caption: "The demo opens on what should be happening right now, with a countdown to the next thing." },
      { src: "/img/projects/raines-handbook/desktop-02-translate.webp", w: 2400, h: 1767, alt: "Desktop browser view of the demo Translator page. Beside the side rail, a Bluey clip labelled \"she's talking\" sits next to a search card (\"what did the toddler just say?\", \"33 toddler-isms in the dictionary\"). Below, \"all toddler-isms\" shows a red Taboo group with \"Wimming: Swimming\", then the Food group of 10 in a three-column grid: \"Ice cream\", Bagel, Blue Juice, Butter popcorn, Crackers, Daddy crackers, Daddy cut, Juice, Popcorn and Sprinkle cheese, each with its meaning.", caption: "Translate - a searchable dictionary of 33 toddler words, with the taboo one flagged." },
      { src: "/img/projects/raines-handbook/desktop-03-emergency.webp", w: 2400, h: 887, alt: "Desktop browser view of the demo Medicine page scrolled to a wide Emergency card titled \"febrile seizure\". A shaded line reads \"Breathe. It looks worse than it is — you can do this. The medication works.\" Three numbered steps follow in full-width rows: 1 get the rescue med (\"[sample location]\"), 2 prep it (\"[sample] Follow the prep steps on the prescription label.\"), 3 administer (\"It's easier than you'd think. From experience — just do it.\").", caption: "The emergency card starts with a line to calm you down, then numbered steps. Every dose and location is a marked sample." },
      { src: "/img/projects/raines-handbook/desktop-04-addresses.webp", w: 2400, h: 1068, alt: "Desktop browser view (1366px laptop width) of the demo Addresses page. Under \"addresses: key places, nearby errands + weekend spots\", three cards sit side by side: Home, 123 example st, Anytown, ST 00000; Daycare, sunny days pre-k, 456 Sample Ave; Dad's work, example co. hq, 789 Placeholder Blvd, Ste 300. Each has Copy and Open in maps buttons, and Home and Daycare end in a locked \"Tap for door code\" strip.", caption: "Every address and door code in the demo is a sample, one tap from copy or maps." },
      { src: "/img/projects/raines-handbook/desktop-05-day.webp", w: 2400, h: 1520, alt: "Desktop browser view of the demo Day page: \"the day: today · pre-k day\" with a 14:49 clock, a Bluey clip labelled \"friday\" next to a card \"Right now: wake up from nap / end quiet time, 8 items today · 2:30–3:00 pm\" with Today, Mon–Fri and Sat–Sun tabs, then filter chips All, Morning, Afternoon, Evening and the first full-width timeline row \"~7:00 AM, Wake: wake up, 2 if-thens, show\".", caption: "The whole day, split weekday and weekend, with if-then notes on each step." },
      { src: "/img/projects/raines-handbook/desktop-06-sign-in.webp", w: 2400, h: 1500, alt: "Desktop browser view of the raineshandbook root page signed out: a single centred card on a soft cream-and-teal background with a dog emoji, the title \"raine's handbook\", the line \"For caring for the little one + the dogs.\", a Sign in button, the note \"New to this? Check your email for an invite from Netlify.\" and a \"See the demo\" button.", caption: "Signed out, the real handbook shows only a sign-in card and a link to the demo." },
    ],
  },
  {
    title: "A Family Tree Built on Primary Records",
    tag: "Personal build · 2026",
    cover: '/img/projects/covers/family-tree.webp',
    stack: ["Python","Playwright","Chromium","Research agents"],
    desc: "A research pipeline that goes and gets the actual documents, and a viewer that shows its own confidence. 167 people, 64% of them graded on a primary record.",
    href: null, category: "home",
    links: [{"label":"Read the post","href":"/writing/not-found-beats-a-guess"}],
    challenge: "Most consumer genealogy is a slot machine dressed as research: click a hint, inherit a stranger's guesses. Four generations later none of it is load-bearing.",
    solution: "The records sit behind browsers, not paywalls, so the engine drives a real Chromium through Playwright and keeps its session between runs. Fleets of research agents work on top of it, 109 in the first pass, and a second agent tries to knock down each claim before it counts. Every node gets a grade on the way in: primary record, public, aggregator, inferred, or not yet found. The viewer marks each card with its grade and draws a dashed card where a parent isn't found yet. Living people get public facts only, and the walls I didn't get past are listed in the post.",
    metrics: [{"v":"167","k":"People in the tree"},{"v":"64%","k":"Graded primary record"},{"v":"11","k":"Heritage origins"},{"v":"109","k":"Agents in the first pass"}],
    shots: [
      { src: "/img/projects/family-tree/01-aleksandra-card.webp", w: 1600, h: 1000, alt: "Dark detail panel in the family tree viewer for Aleksandra Dzieciątko, 2x-great-grandmother, tagged Primary record, born Poland. On the left a scan of a two-page handwritten Polish parish register captioned \"Marriage act no. 115, Biała Podlaska (Wola), 8 Sep 1923\", source szukajwarchiwach 35/1645, scan 180, with a 100% Poland heritage donut below. On the right the vitals, a research note saying the act was re-read at full resolution and the village reads Korczówka, and the start of her life story.", caption: "Aleksandra Dzieciątko's card, with her 1923 marriage act and the note from re-reading it at full resolution." },
      { src: "/img/projects/family-tree/02-polish-branch.webp", w: 1600, h: 1147, alt: "Pedigree chart zoomed on six Polish ancestor cards on a dark background: Franciszek Dzieciątko, Apolonia Kulawiec and Józef Pod[f/t]alicki in one row, each with a green Primary dot, a Polish flag and a red top edge; below them a dashed grey card reading \"parents not yet found\" with an unlock note about the Łomazy 1886-1904 books, and cards for Ignacy and Regina. A legend along the bottom lists the five confidence grades and the heritage colors.", caption: "The Polish branch, each card dotted by confidence. The dashed one is parents not found yet." },
      { src: "/img/projects/family-tree/03-dp2-card.webp", w: 1600, h: 1000, alt: "Viewer detail panel for Stanisław \"Stanley\" Koziej Sr., 2x-great-grandfather, Primary record, born 1 May 1900 in Ruda Różaniecka, Galicia, died 2 Apr 1990 in St. Joseph, Missouri. On the left a scanned A.E.F. D.P. Registration Record card filled in by hand and stamped \"Emigrated to USA\", captioned with Arolsen Archives DocID 67827518.", caption: "A WW2 displaced-person card from the Arolsen Archives, pinned to the ancestor it documents." },
      { src: "/img/projects/family-tree/04-marriage-1825.webp", w: 1600, h: 1320, alt: "Scan of a handwritten 1825 marriage record on aged paper: William M. Gallishan of the Parish of Lincoln, County of Sunbury, and Phebe Gallishan, married by licence with consent of their parents on 12 March 1825 by Stephen Peabody, Justice of the Peace, witnessed by David Nason and John Morgan.", caption: "An 1825 New Brunswick marriage record, one of 90 scans the tree keeps." },
      { src: "/img/projects/family-tree/05-colonial-line.webp", w: 1600, h: 1147, alt: "Pedigree chart section of the New Brunswick and colonial Massachusetts line. William M. Gallison (Gallishan) and Phebe [poss. NASON], 1825 marriage, sit above a card with a purple Inferred dot reading \"Stephen Gullison Jr. [favored] — or James Gullison\" and the note \"THE ONE SOFT RUNG\". Below it Capt. Stephen Gullison and Mary Larkin carry green and amber dots. The confidence legend runs along the bottom.", caption: "The colonial line. One link is marked Inferred - the tree calls it the one soft rung." },
      { src: "/img/projects/family-tree/dec19-06-counts.webp", w: 1600, h: 420, alt: "Terminal: jq counts 167 people in the tree's data, then by confidence grade: agg 52, inferred 2, nf 3, primary 107, probable 3.", caption: "Counted from the viewer's own data - 167 people, 107 of them graded on a primary record." },
    ],
  },
];

export const CATEGORIES = [
  { id: 'all',  label: 'All projects',    filter: () => true },
  { id: 'open', label: 'Agent & systems', filter: p => p.category === 'open' },
  { id: 'home', label: 'For the house',   filter: p => p.category === 'home' },
];

export const PORTFOLIO = {
  headline: { before: "A curated list of the work I'd show you ", pivot: 'over coffee.', after: '' },
  label: 'what I built, and the pictures to prove it',
  lede: "Things I built on my own time and still run. Open any card for the problem, how it works, the numbers, and screenshots of the real thing.",
};

// The room's gallery has seven landings, one commit each, HEAD at the top: at most seven entries
// (fewer leave the lowest landings bare). npm run build checks it (src/world/content.js LIMITS).
export const EXPERIENCE = [
  { hash:'c0ffee1', role:'Senior Economic Analyst', company:'Wizards of the Coast', time:'Nov 2025 to present', current: true, bullets:[
    {t:'Built the platform the analysis runs on: 14 installable Python packages and 7 MCP servers over Snowflake and Databricks', k:'14'},
    {t:'Own the Square POS pipeline end to end for Magic and competing card games: ingestion, SKU tagging, weighting and reporting'},
    {t:'Shipped a weekly-business-review console that reads a parquet mirror of the warehouse, ties out to the published numbers, and fills the weekly review deck from the same reads'},
    {t:'Shipped a mass-market vs. core-hobby cannibalization study on a 38-metro panel, run through the research loop and validator I built', k:'38'},
    {t:'Audited, extended and scheduled a launch-forecast pipeline where no model trains on the future and no published forecast is an in-sample fit'},
  ]},
  { hash:'b92d81a', role:'Senior Data Analyst', company:'The Providencia Group', time:'Sep 2024 to Nov 2025', bullets:[
    {t:'End-to-end reporting pipelines for the National Call Center across Genesys, Salesforce, SharePoint, SuccessKPI'},
    {t:'Rebuilt NCC reporting into a modular, version-controlled Python pipeline'},
    {t:'Dynamic staffing models using occupancy, shrinkage, and contact pacing'},
  ]},
  { hash:'7ec4a09', role:'Senior Business Intelligence Analyst', company:'Ad.Net', time:'Dec 2021 to Sep 2024', bullets:[
    {t:'Centralized Python library for querying, reporting, and exploration across ClickHouse and PostgreSQL'},
    {t:'Full-stack data pipelines in Python, R, Airflow, Docker, and Bash across GCP and internal servers'},
    {t:'Jira API templates and scripts for automated report generation'},
    {t:'Salesforce + SimilarWeb integrated into warehouse models and Looker semantic layers'},
  ]},
  { hash:'3a1b7d2', role:'Senior BI Reporting Specialist (Consultant)', company:'Mozilla Firefox', time:'Apr 2024 to Aug 2024', bullets:[
    {t:'Looker dashboards for real-time digital ad performance'},
    {t:'Funnel analysis optimizing conversion rates'},
    {t:'Automated recurring reporting pipelines across ad performance feeds'},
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
    {t:'$1.2M annual revenue across 20+ card marketplaces and 6 TCGs', k:'$1.2M'},
    {t:'Designed and implemented BigQuery warehouse from the ground up'},
  ]},
];

// One plaque each on the room's education bay wall, which holds one to five. npm run build checks
// it (src/world/content.js LIMITS).
export const EDUCATION = [
  { hash:'edu19a', role:'Master of Business Administration (MBA)', company:'Hofstra University', time:'2019', bullets:[{t:'Data Analytics concentration, Frank G. Zarb School of Business.'}] },
  { hash:'edu17a', role:'BS, Biological Sciences & Classical Studies', company:'Creighton University', time:'2017', bullets:[{t:'Yes, really: Latin, Greek, and biochem.'}] },
];

export const RESUME = {
  headline: { before: 'Seven years of ', pivot: 'shipping', after: '.' },
  label: 'git log --oneline --graph career',
  lede: 'A git log of the work. Most recent at top, HEAD marked. Government contracting, adtech, browser telemetry, CPG retail panel, and equity research, plus the startup I co-founded and ran from 2017 to 2025.',
};

// The posts that get their own card on the page (the components map each slug to its card).
// Four posts lead the Writing section's featured grid.
export const FEATURED_SLUGS = [
  'the-gate-wins',
  'autonomous-research-loop',
  'the-model-was-a-coin-flip',
  'built-for-the-remote',
];

export const WRITING = {
  headline: { before: 'Field notes from the ', pivot: 'warehouse.', after: '' },
  lede: "Practical write-ups and one long paper (Unprovable Competence, on why AI output stops proving understanding). The older posts are R, Python and SQL. This year's are mostly agent systems I built and where they broke: a benchmark leaking its answers, a loop that lost merge rights, and an Apple TV app Apple rejected before it shipped.",
};

const EMAIL = 'pachun95@gmail.com';

export const CONTACT = {
  label: 'contact',
  headline: { before: "Let's ", pivot: 'go.', after: '' },
  lede: "Hiring for Staff agent systems, AI tooling, or data platform work? Building agents into a data or engineering org and want the verification gates built first? I answer every genuine email.",
  // The contact rows on the page, the email first.
  facts: [
    { k: 'email', v: EMAIL, href: 'mailto:' + EMAIL },
    { k: 'linkedin', v: 'in/chris-pachulski', href: 'https://www.linkedin.com/in/chris-pachulski/' },
    { k: 'github', v: 'github.com/ChrisPachulski', href: 'https://github.com/ChrisPachulski' },
  ],
  form: {
    name: { label: 'Name', placeholder: 'Ada Lovelace' },
    email: { label: 'Email', placeholder: 'you@company.com' },
    message: { label: "What's on your mind?", placeholder: 'An agent system that needs real gates, a data platform to build, or a coffee chat...' },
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

// The page's chapters, in page order: each section's opening plate (src/components/Chapter.jsx)
// and the hero's page index read their numbers and labels from here. MTGBAN is the one chapter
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
