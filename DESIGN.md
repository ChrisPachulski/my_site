---
name: Chris Pachulski Portfolio
description: A senior economic analyst's portfolio that signals taste, range, and craft — staged as a grimoire and a git log.
colors:
  bg-deep: "oklch(0.10 0.04 280)"
  bg-elev: "oklch(0.16 0.05 280)"   # intent; ships as #0d0b18 = oklch(0.160 0.027 290)
  bg-card: "oklch(0.18 0.07 280)"
  ink-cool: "oklch(0.92 0.04 270)"
  ink-dim: "oklch(0.65 0.08 270)"
  ink-mute: "oklch(0.60 0.07 275)"
  ink-mute-office: "#6a6357"           # Office hours (data-theme="light") register
  line-quiet: "oklch(0.22 0.06 280)"  # intent; ships as #141128 = oklch(0.195 0.045 287)
  line-bright: "oklch(0.30 0.08 280)"
  plasma-violet: "oklch(0.70 0.26 300)"
  plasma-violet-soft: "oklch(0.70 0.26 300 / 0.22)"
  cryo-blue: "oklch(0.82 0.21 195)"
  cryo-blue-soft: "oklch(0.82 0.21 195 / 0.22)"
  solar-red: "oklch(0.82 0.21 28)"
  solar-red-soft: "oklch(0.68 0.25 28 / 0.22)"
  izzet-sapphire: "oklch(0.72 0.22 250)"
  izzet-fire: "oklch(0.68 0.25 28)"
  chartreuse-spark: "oklch(0.88 0.20 125)"
  success: "oklch(0.72 0.13 150)"
  warn: "oklch(0.72 0.13 65)"
  danger: "oklch(0.68 0.18 25)"
  danger-office: "oklch(0.50 0.18 25)"  # Office hours (data-theme="light") register
typography:
  display:
    fontFamily: "Orbitron, sans-serif"
    fontSize: "clamp(26px, 3.2vw, 42px)"
    fontWeight: 600
    lineHeight: 1.08
    letterSpacing: "-0.005em"
  headline:
    fontFamily: "Instrument Serif, Source Serif Pro, Georgia, serif"
    fontSize: "clamp(48px, 14.2cqi, 128px)"   # sized to the hero's own column; 19.4cqi on a phone
    fontWeight: 400
    lineHeight: 0.88
    letterSpacing: "-0.035em"
  chapter-title:
    fontFamily: "Instrument Serif, Source Serif Pro, Georgia, serif"
    fontSize: "clamp(40px, 10.6cqi, 92px)"    # sized to the section's column
    fontWeight: 400
    lineHeight: 0.95
    letterSpacing: "-0.03em"
  title:
    fontFamily: "Instrument Serif, Source Serif Pro, Georgia, serif"
    fontSize: "22px"
    fontWeight: 400
    lineHeight: 1.15
    letterSpacing: "-0.015em"
  body:
    fontFamily: "Inter Tight, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, monospace"
    fontSize: "11px"
    fontWeight: 500
    lineHeight: 1.4
    letterSpacing: "0.08em"
rounded:
  none: "0px"
  sm: "2px"
  md: "4px"
  lg: "6px"
  xl: "8px"
  card: "14px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
  2xl: "48px"
  3xl: "64px"
  4xl: "80px"
  5xl: "120px"
components:
  button-primary:
    backgroundColor: "{colors.plasma-violet}"
    textColor: "{colors.bg-deep}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "14px 22px"
  button-primary-hover:
    backgroundColor: "{colors.bg-deep}"
    textColor: "{colors.plasma-violet}"
    rounded: "{rounded.none}"
    padding: "14px 22px"
  button-ghost:
    backgroundColor: "{colors.bg-elev}"
    textColor: "{colors.ink-cool}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "14px 22px"
  button-ghost-hover:
    backgroundColor: "{colors.bg-elev}"
    textColor: "{colors.plasma-violet}"
    rounded: "{rounded.none}"
    padding: "14px 22px"
  nav-cta:
    backgroundColor: "transparent"
    textColor: "{colors.ink-cool}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "8px 14px"
  nav-cta-hover:
    backgroundColor: "{colors.plasma-violet}"
    textColor: "{colors.bg-deep}"
    rounded: "{rounded.sm}"
    padding: "8px 14px"
  chip:
    backgroundColor: "{colors.bg-elev}"
    textColor: "{colors.ink-dim}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "4px 10px"
  chip-accent:
    backgroundColor: "{colors.plasma-violet-soft}"
    textColor: "{colors.plasma-violet}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "4px 10px"
  input-field:
    backgroundColor: "{colors.bg-deep}"
    textColor: "{colors.ink-cool}"
    typography: "{typography.body}"
    rounded: "{rounded.sm}"
    padding: "12px 14px"
  input-field-focus:
    backgroundColor: "{colors.bg-deep}"
    textColor: "{colors.ink-cool}"
    rounded: "{rounded.sm}"
    padding: "12px 14px"
  panel-card:
    backgroundColor: "{colors.bg-card}"
    textColor: "{colors.ink-cool}"
    rounded: "{rounded.md}"
    padding: "28px"
  project-row:                        # the case card (Wayfinding); padding is the body's, under the cover
    backgroundColor: "{colors.bg-card}"
    textColor: "{colors.ink-cool}"
    typography: "{typography.title}"
    rounded: "{rounded.lg}"
    padding: "18px 20px"
  project-row-expanded:
    backgroundColor: "{colors.bg-elev}"
    textColor: "{colors.plasma-violet}"
    rounded: "{rounded.lg}"
    padding: "18px 20px"
---

# Design System: Chris Pachulski Portfolio

## 1. Overview

**Creative North Star: "The Grimoire and the Git Log."**

This is a senior economic analyst's portfolio staged as two registers in one frame: the arcane (Magic: The Gathering, Izzet guild colors, summoning seals, "Legendary Creature, Human Wizard") and the version-controlled (git log resume, commit hashes, DAG flow, hand-coded everything). Every page element answers to one of those two registers, often both. The MTG card in the hero IS the resume. The git-log layout IS the career timeline. The Izzet aura around the About card IS the visual signature for "intellect plus impulse, applied to data."

The system is dark, cool, and wide-spaced. The base layer is a deep aurora-painted purple; content panels float in front, lit from underneath by violet halos that breathe on a 7-second cycle. Surfaces are quiet at rest. Color, glow, and motion arrive on cue, when the user does something to earn them. Nothing performs on its own. Cyberpunk is an undertone, not a costume — the data-attribute is `data-vibe="cyberpunk"`, the display font is Orbitron, the violet accent is electric — but there are no scanlines pretending to be a CRT, no neon green-on-black, no synthwave gradients. The mood is *sorcerer's workshop at 2am*, not Tron.

This system explicitly rejects the category-reflex aesthetic. It is not a Vercel/Linear-clone tech-bro portfolio (centered hero, gradient-text headline, glassmorphism cards, three-feature grid). It is not a recruiter-baiting buzzword surface. It is not a cinematic auto-trailer. It is not a cyberpunk LARP. If a viewer cannot identify whose site this is from a single screenshot, the design has failed.

**Key Characteristics:**
- Dark + cool: deep purple base, cool-white ink, violet primary accent.
- Aurora-layered: continuous color field underneath, translucent panels in front. No hard drop-shadows.
- Editorial typography: Instrument Serif headlines (italic accents on the operative word) over Inter Tight body, with JetBrains Mono carrying every label, hash, and code fragment. Orbitron arrives for cyberpunk-mode display numerals.
- Izzet duality: sapphire + fire as a paired signature on the two largest content cards (About = blue-dominant, Skills = red-dominant), with violet as the permanent base hue between them.
- Sharp geometry: cards are flat panels with 0–8px radii. No bevels, no embossment, no glassmorphism in the macOS sense — just translucency + halo.
- Evidence on the face: the home page reads as a book whose pages show what is behind them before anything is pressed. A poster-scale headline over a three-picture page index; each section opening on a numbered plate whose numeral faces the room; the work as a wall of case cards with their own screenshots and numbers; the writing as four featured tiles over an archive by year. Opening, finding and folding back all move with one list helper, so the parts read as one hand (§5, Chapters, Wayfinding, and Opening, finding and following).
- Motion is agency-bound: every animation responds to mouse, scroll, click, or focus. The three breathing auras — both Izzet cards and the hero MTG card — are the only autoplay, and they are deliberately slow and color-only.

## 2. Colors: The Plasma Palette

The palette runs cool by default, with two warm signal flares (Solar Red, Solar Red on the Skills card aura) that exist precisely to show contrast can pierce the violet field when the design needs it.

### Primary
- **Plasma Violet** (`oklch(0.70 0.26 300)`): The site's voice. Used on links, active nav, primary CTA fills, hover borders, the hero card's outer halo, the contact form's focus glow, and as the source of every soft alpha-wash. If a screen has only one accent color, it is this one.

### Secondary
- **Cryo Blue** (`oklch(0.82 0.21 195)`): The cool counterpoint. Used as the cyberpunk-mode `--accent-2`, on the parallax grid layer, on the hero card's secondary glow band, on stat unit suffixes, and on commit-card "current" glow. Reads as "data layer" in the page's metaphor.
- **Solar Red** (`oklch(0.82 0.21 28)`): The fire. Used as the dominant hue on the Skills card's Izzet aura, on the Skills table's proof figures, and on the MTG card mana pip. Reads as "build / impulse / shipping" in the page's metaphor.

### Tertiary
- **Chartreuse Spark** (`oklch(0.88 0.20 125)`): A high-energy accent reserved for two specific roles — the featured-tag chip and the git-flow trace pulse animation on the resume connectors. Used for ≤3% of any screen.
- **Izzet Sapphire** (`oklch(0.72 0.22 250)`) + **Izzet Fire** (`oklch(0.68 0.25 28)`): A paired aura color set, used only on the two large editorial cards (About = sapphire-dominant, Skills = fire-dominant) and on the hero MTG card. These are not generic accent colors — they are the Izzet guild signature and only appear together.

### Neutral
- **Bg Deep** (`oklch(0.10 0.04 280)`): The page background. Tinted toward 280° (deep blue-violet) so it never reads as black.
- **Bg Elev** (`oklch(0.16 0.05 280)` as intent; the cyberpunk register ships `#0d0b18` = `oklch(0.160 0.027 290)`, and the base register ships a warm `#1a1815`): Hover state for project rows, secondary panel surface, the elevated zone behind cards.
- **Bg Card** (`oklch(0.18 0.07 280)`): The translucent base for every floating panel (commit, project-row, skills-table, contact-form). Always combined with backdrop-filter blur and a `color-mix` alpha (typically 55–60%) so the aurora bleeds through.
- **Ink Cool** (`oklch(0.92 0.04 270)`): Primary text. A cool white tinted toward periwinkle.
- **Ink Dim** (`oklch(0.65 0.08 270)`): Secondary text — body paragraphs, fact-list values, project descriptions.
- **Ink Mute** (`oklch(0.60 0.07 275)`): Tertiary text — labels, hashes, captions, idle states. Lightness holds ≥4.5:1 (WCAG AA) on bg-card; it also carries the archive's tags and the case cards' labels, so it can never drop below AA.
  Office hours (`data-theme="light"`) ships `#6a6357`: 5.18:1 on the `#f4efe4` paper and 4.73:1 on the `#ebe5d6` elevated surface. The earlier `#8c8476` measured 3.23:1 and failed AA, and `#6f685c` still falls to 4.39:1 on the elevated surface. The same register darkens Danger to `oklch(0.50 0.18 25)` (5.75:1 on paper) for the contact-form error text.
- **Line Quiet** (`oklch(0.22 0.06 280)` as intent; the cyberpunk register ships `#141128` = `oklch(0.195 0.045 287)`, and the base register ships a warm `#221f1a`): Default divider.
- **Line Bright** (`oklch(0.30 0.08 280)`): Strong divider, default border on flat surfaces, idle button border.

### Named Rules

**The One Voice Rule.** Plasma Violet is the page's voice. Every other accent (Cryo Blue, Solar Red, Chartreuse) earns its place by carrying a specific role the violet cannot. Never use two accents of equal weight on the same screen — pick one to lead.

**The Izzet Pair Is Sacred.** Sapphire + Fire only appear together, only on the two large editorial cards and the hero MTG card. Never use sapphire alone, never use fire alone. The pair is the signature; splitting it dissolves it.

**The Tinted-Black Rule.** No `#000`. Every dark surface is tinted toward 280° (deep violet). The page background reads as charcoal-with-aurora, never as void.

**The Muted-Ink AA Floor.** Ink Mute carries project descriptions, form labels and article metadata, so it holds WCAG AA (4.5:1) in both registers: `oklch(0.60 0.07 275)` after hours, `#6a6357` in office hours.

## 3. Typography

**Display Font:** Orbitron (with sans-serif fallback). Used only in cyberpunk mode, and only on display numerals (KPI and metric values, the GhostMatch life totals) — weight 600, letter-spacing tightish. Headlines never switch to it.
**Headline / Title Font:** Instrument Serif (with Source Serif Pro, Georgia, serif fallback). The page's primary voice.
**Body Font:** Inter Tight (with system-sans fallback).
**Label / Mono Font:** JetBrains Mono (with ui-monospace, SFMono-Regular, Menlo fallback).

**Character.** A serif/sans/mono trio with strict role separation. Serif is for argument (headlines, project titles, commit roles, blog content). Sans is for prose (body paragraphs, lede). Mono is for evidence (hashes, labels, code, stack tags, navigation indices). Orbitron arrives only in cyberpunk mode and only on display numerals, signaling "this is a readout, not a document." The trio is the site's tone of voice — playful seriousness, technical confidence, editorial restraint.

### Hierarchy
- **Display** (Orbitron 600, letter-spacing −0.01em): Cyberpunk-mode display numerals only: the MTGBAN KPI values and the project-detail metric values (`.feature .kpi .v`, `.project-detail .metrics .v`). Section titles, including the h2 inside `.izzet-card`, stay Instrument Serif in every mode (see the headline note in `src/styles.css`).
- **Headline** (Instrument Serif 400, `clamp(48px, 14.2cqi, 128px)` of the hero's own column, line-height 0.88, letter-spacing −0.035em): Hero only, poster scale. The longest line fills the column; on a phone it sets as four lines at 19.4cqi, `data` on a line of its own. Italic span on the operative word (e.g. *data*, *shipping*). Never repeated on the page.
- **Chapter title** (Instrument Serif 400, `clamp(40px, 10.6cqi, 92px)` of the section's column, line-height 0.95): every section's h2 (MTGBAN's h3, at 7.6cqi since its line is long), on the section's opening plate. One step under the hero headline, two to three times the body's largest title, so a visitor scrolling past reads each section's claim without stopping.
- **Title** (Instrument Serif 400, 22–28px, line-height 1.15, letter-spacing −0.015em): Case-card titles, archive lines, commit roles, blog modal h1, feature h3.
- **Body** (Inter Tight 400, 16px, line-height 1.55, max-width 65–75ch via 520–560px container caps): Paragraph prose, hero lede, about copy, project descriptions.
- **Reading** (Inter Tight 400, `--text-read`; line-height 1.72): the article body. On the article page it is 17px up to a 1040px window, then grows with it to 22.5px at 1709 and 29.8px at 2560, and its column is 36 of that size, about 80 characters a line. From 1040px the page fills the window, padding to padding: the title block runs across the top, a sticky contents rail (three or more h2 sections, each with its minutes, and the minutes left) takes the left column from 1200px, and a sticky Keep reading list of related posts takes the right. The columns are sized from the window, so no outer margin is left empty. The pop-up reader uses the root `--text-read` (21.5px at 1717) and `--measure` (33 of it) in its own panel.
- **Body Small** (Inter Tight 400, 13–15px, line-height 1.5): The `.dim` class. Project metadata, fact-list values, card supporting copy.
- **Label** (JetBrains Mono 500, 11–13px, letter-spacing 0.08em, uppercase): Section labels, tab buttons, form labels, fact-list keys, KPI captions, stack chip text, commit hashes.
- **Caps** (Inter Tight 500, 11px, letter-spacing 0.12em, uppercase): Reserved alternate label style — used sparingly for sub-section badges.

### Named Rules

**The Italic Pivot Rule.** In every serif headline and h2, each line carries at most one pivot: a single word or one short phrase (two words at most), set in italic and tinted Plasma Violet. The pivot IS the meaning of the line. *"Turning messy data into decisions worth shipping."* — the three-line hero pivots on `data` in its first line and `shipping` in its last, the verbs/nouns that carry the claim; *"done right"* and *"over coffee."* are one pivot each. Never two pivots in one line. Never a headline with none. The pivot does the work the rest of the line supports.

**The Mono-Carries-Evidence Rule.** Anything that needs to read as machine-recorded — git hashes, file paths, stack tags, schedule cadences, line numbers, indices — is JetBrains Mono. Anything written by a person is sans (body) or serif (headline). The font is the truth-claim.

**The Display Font Is Cyberpunk-Only.** Orbitron only fires under `data-vibe="cyberpunk"`, and only on display numerals. Headlines stay in Instrument Serif in every mode. The display font is a costume the site wears when it's in cyberpunk register, not a baseline.

## 4. Elevation: Aurora Layering

This system does not use drop-shadows in the conventional sense. It uses **aurora layering** — a continuous color field underneath, content panels floating in front, depth communicated through halo glow rather than hard shadow.

The base layer is a fixed-position radial gradient field tinted with violet, magenta, and cyan ellipses. It animates on a 72–95s loop (slow). On top of that, every content panel is a translucent surface using `backdrop-filter: blur(18–22px) saturate(140%)` plus a `color-mix` alpha background — so the aurora visibly bleeds through. Important elements (the two Izzet cards, the hero MTG card) get an additional **breathing halo aura** — a blurred radial gradient that pulses on a 7-second cycle, color only, 1.012–1.035x scale at most. Other elements (commit cards, contact-form on focus) get a contained glow on hover/focus.

There are exactly three drop-shadow uses in the system, all on the literal MTG card (`box-shadow: 0 40px 80px -20px rgba(0,0,0,0.6)` etc.). They exist because that card is meant to read as a physical Magic: The Gathering card lifted off the page. Everywhere else, depth is halo.

### Halo Vocabulary
- **Ambient halo** (`box-shadow: 0 0 60px -20px var(--accent-soft)`): Idle state on hero card and feature card. Soft, always-on, very low intensity.
- **Hover halo** (`box-shadow: 0 0 0 1px var(--accent), 0 0 40px var(--accent-soft)`): Commit cards, case cards, pipe nodes. The 1px ring is the affordance; the 40px wash is the warmth.
- **Focus halo** (`box-shadow: 0 0 0 1px var(--accent), 0 0 56px var(--accent-soft)`): Contact form on `:focus-within`. A larger, longer wash than hover — focus is more committed than hover.
- **Breathing halo** (Izzet cards' `::before` + `::after` with `filter: blur(46px)` and `animation: izzetBreath 7s`): Color-only pulse. Scale stays ≈1.0 with a brief 1.012x hiccup mid-cycle. The page's signature ambient motion. In the light register the same halo is pulled in and tightened (`inset: -16px`, `blur(20px)`/`blur(14px)`, `isolation: auto`) so it reads as a rim glow on cream instead of washing across the card face.
- **Pulse trace** (git-log connectors, conic-gradient shimmer borders): Used on hover or scroll-in. Reads as "the data is flowing through this."

### Named Rules

**The No-Shadow Rule.** Drop-shadows are forbidden except on the literal MTG card. Depth is communicated through halo glow, backdrop-filter, and translucent layering — never through `box-shadow: 0 4px 12px rgba(0,0,0,...)`. If a panel needs to feel elevated, it floats over the aurora; if it needs to feel pressable, it gets a halo.

**The Breathing Is Color-Only.** The two Izzet auras and the hero MTG aura breathe on a 7-second cycle. The breath is opacity-and-color, almost no scale (max 1.035x). Never animate width, height, padding, or any layout property — only opacity and `transform: scale()` within ±3.5%. Reduced motion freezes the breath entirely.

**The Halo Earns Hover, Not Idle.** Cards have no permanent ring. The 1px accent border arrives on `:hover` or `:focus-within` and disappears when the user moves on. Permanent rings would clutter the aurora; affordance-on-demand keeps the page quiet at rest.

## 5. Components

### Buttons
- **Shape:** Sharp. Cyberpunk mode flattens to 0px radius with an 8px clipped notch on top-left and bottom-right corners (`clip-path: polygon(...)`). Default mode uses 2px radius. Never rounded pills.
- **Primary:** Plasma Violet fill, deep-bg ink, mono-font label, 14×22px padding. Hover swaps to transparent fill with violet ink and violet 1px ring at 32px wash. A `linear-gradient` sweep moves left-to-right across the surface on hover (decorative, 600ms).
- **Ghost:** Bg-elev fill (clipped corners in cyberpunk), ink-cool text, line-bright 1px border. Hover: violet border, violet ink, 28px violet wash.
- **Arrow affordance:** Trailing arrow `→` translates 4px right on hover. Mandatory on every CTA — the arrow is the signal.

### Chips / Tags
- **Style:** No radius (cyberpunk) or 2px (default). Bg-elev fill, mono label, 4×10px padding, line-bright 1px border. Used on project metadata, stack list, featured tag.
- **Accent variant:** Plasma-Violet-Soft fill (alpha-wash), Plasma Violet text, no border. Used on the featured "FEATURED" tag and active tab indicators.

### Cards / Panels (the Aurora pattern)
- **Corner Style:** 4px (commit, skills-table) to 8px (izzet-card). The literal MTG card is 14px (outlier — the only "physical object" in the system).
- **Background:** `color-mix(in oklab, var(--bg-card) 55%, transparent)` plus `backdrop-filter: blur(18–22px) saturate(140%)`. Always translucent. Aurora bleeds through.
- **Border:** `color-mix(in oklab, var(--line-bright) 45%, transparent) 1px solid` at idle. Plasma Violet 1px on hover/focus.
- **Internal padding:** 28–36px on standard cards, `56px clamp(28px, 4vw, 64px)` on izzet-cards (the editorial showpieces).
- **Inset highlight:** `box-shadow: inset 0 1px 0 rgba(255,255,255,0.05)` — a 1px hairline along the top edge that suggests light catching the panel's lip. Always there, always subtle.

### Izzet Cards (signature, only used on About + Skills)
- **Two variants:** `.izzet-blue` (About — sapphire-dominant aura) and `.izzet-red` (Skills — fire-dominant aura).
- **Aura:** Two stacked pseudo-elements (`::before`, `::after`) with linear/radial gradients and `filter: blur(46px)`. Outer band is violet-dominant — the bleed continues into the page's purple aurora so the two palettes never meet abruptly.
- **Breathing:** 7s cycle, offset −3.5s between blue and red so they never peak together.
- **Summoning seal:** A 1px rectangular outline drawn-in via `stroke-dashoffset` over 2.2s when the card scrolls into view. Sapphire on blue, fire on red.
- **Corner filigrees:** Four 14×14px corner brackets that fade in 1.8s after the seal completes.
- **Headline:** the card no longer holds its headline. About's and Skills' h2s moved onto their chapter plates above the card (see Chapters), in solid ink with the violet pivot like every other headline, so the gradient h2 split is retired. The card keeps its aura, seal and corners.

### Selection, switching and sending
- **Gliding mark:** The mode switch, the resume toggle and the filter tabs share one selection mark (`src/lib/useGlide.js`). On a click its leading edge moves in 190ms and its trailing edge catches up in 340ms, so it stretches toward the choice. A key press lands at once.
- **Mode wipe:** Without the live room, the new register spreads from the switch as a circle (560ms, `src/lib/modeWipe.js`). With the live room up, the page and the room keep their shared colour crossfade.
- **Proof images:** The dialog grows out of its thumbnail and shrinks back into the one it ended on (`src/lib/growFrom.js`).
- **Send button:** The fill folds into a progress bar while the message is sent, and unfolds again on failure. On success a circle and tick draw once, with one ring.
- **Copy the address:** beside the email in the contact list, one press copies it. The copy icon blurs out as a tick sharpens in the same cell, the button gives one ring, a status line announces it, and it turns back after a moment. Script only.

### Opening, finding and following
Where a visitor decides (the case cards, the 59 posts, a dead link), the page keeps their place
and puts the next move where they already are. One list-motion helper (`src/lib/flip.js`) moves
every list, and one reader helper (`src/lib/growPanel.js`) opens every post from the writing list.
- **Lists that change shape** (`src/lib/flip.js`): the case cards, the featured tiles, the archive and the 404's suggestions never jump. Items that stay glide to their new places; a case study unrolls from the lower edge of its card's row while the cards under it make room, and rolls back up into that row on close (a copy of the panel rolls up, so nothing vanishes); posts a filter, a search or an opened year brings in rise in once the movers have passed. One clock per move (380 ms, up to 560 ms for a tall panel, `cubic-bezier(.4,0,.2,1)`), so a panel's edge and the row riding it stay together. The pressed card, tab, year or field stays where it is on screen. A press or a keystroke during a move starts from the frame it interrupts, and a post still rising in finishes from where it got to. Arrow keys on the tabs, and Back/Forward on the topic filter, land at once. While a list shrinks it holds its old height (a static `min-height`, not animated) and clips back to the new one, so rows never slide out from under its border.
- **A case study opened low on the screen** (its card's foot in the last 180 px) comes up with its card under the nav while it unrolls, so it is seen opening rather than below the fold. The page's own glide (`scrollGlide` in `flip.js`), not the browser's smooth scroll: any later press, key, wheel, touch or scroll stops it where it is, so a second move never starts from a page that is still sliding.
- **A case study's foot.** The end of an open case study carries the next move. *Close* brings its card back under the nav and the panel rolls up into it; *Next case study* (absent on the last) lands the next one at the top of the screen and unrolls it, with nothing gliding past on the way. Focus goes to the card either way.
- **Finding a post** (`src/components/PostSearch.jsx`, `src/lib/findPosts.js`). At rest one quiet mono line above the topic filter, "Search 59 posts". A press unrolls the field out of its own magnifier (`clip-path`, the field never resizes) with the caret in it; Escape clears it and rolls it back up. It narrows the topic in view, featured tiles and archive alike, and with words in it every year with a match opens. The count beside the field rolls digit by digit to the real number of matches, and a status line tells a screen reader once typing pauses. When nothing matches, the tiles and the archive go and the page offers the way out: all posts (when another topic has matches), or clear. Script only: without it every post is listed.
- **The reader grows out of what was pressed** (`src/lib/growPanel.js`): a post opened from the writing list starts as the tile or archive line it was opened from and opens into the reader (moved and clipped, never scaled, so the text never stretches); Escape, the close button and a click outside fold it back, and a close during the opening runs it backwards. The scrim thins rather than fading as a whole. The browser's Back and a direct visit keep the plain rise.
- **The 404 reads the address.** The words of the missing slug fill an open search, and the suggestions are the posts closest to them (up to five). With no words that find anything, and with no script, they are the three newest.
- **Reduced motion** keeps every one of these as a state change: cards open and close at once, a card opened low jumps rather than glides, the field fades in place, the count is set, the reader opens with no growth.

### Chapters (signature: the page as a book)
The home page reads as a grimoire's chapters (`src/components/Chapter.jsx`, `chapters.css`), so a visitor knows where they are at every section and reads each section's claim without stopping.
- **Title page:** the hero. The headline at poster scale (see Typography), the lede and actions under it, then the page index (see Wayfinding), whose three numbers are the plates' numbers.
- **Plates:** each section opens on its chapter's plate: the number at display size (Instrument Serif, `clamp(88px, 24cqi, 168px)`, `aria-hidden`), the section's mono label beside it (name in caps, its `// comment` line under it), a 1 px rule across the column, then the chapter title. Numbers and labels come from `CHAPTERS` in `src/content/site.js`, which the page index reads too. MTGBAN, the feature between Skills and Work, has no number: its plate carries the label alone.
- **The numeral faces the room.** It stands at the column's outer edge, toward the side the room is on (see The page over the room): at the right end of the rule for Skills, Work and Writing, whose column sits left, and at the left for About, MTGBAN, Resume and Contact. The plates alternate down the page as the split does, on a phone too, so seven of them never read as one stamp.
- **The numeral is drawn, not ghosted:** a 1.25 px Plasma Violet outline over an 8% wash of the same violet after hours; by day a 1.75 px outline over a 13% wash, so it holds on cream. It is the one use of `-webkit-text-stroke`; forced colours and print draw it solid.
- **Arrival:** once, as a plate scrolls in: the rule draws left to right (900 ms), the number and label rise (600 ms), and the title is uncovered left to right along the line it reads (`clip-path`, 800 ms, ease-out-expo). With reduced motion, or no script, the plate is simply there.
- **Rhythm:** every section that opens on a plate starts the same distance under the one before (80 px, 60 px on a phone); the plate is 36 px above the section's own content.

### Inputs
- **Style:** Bg-deep fill, line-bright 1px border, 2px radius (0 in cyberpunk). 12×14px padding.
- **Focus:** Plasma Violet 1px border + Plasma-Violet-Soft 1px outer ring (`box-shadow: 0 0 0 1px var(--accent-soft)`). Never an OS-default focus glow — always our accent.
- **Form-level focus:** When `:focus-within`, the surrounding card gets the full Plasma Violet halo at 56px wash. The whole form lights up, not just the input.

### Navigation
- **Style:** Fixed top nav, full-width, 18×32px padding. `backdrop-filter: blur(22px) saturate(160%)` over a `color-mix(in oklab, var(--bg) 62%, transparent)` background.
- **Brand:** `chris@home` mono lockup with a 8px Plasma Violet pulse-dot to the left. The brand string deliberately stays employer-agnostic; the portfolio is personal property and must read as separate from any current employer (Wizards of the Coast) or prior venture (MTGBAN). Updating it on a job change would also re-tie the surface to a single role, which the page's three-audience IA explicitly resists.
- **Links:** Mono 12px, ink-dim. Active state: ink-cool text + Plasma Violet underline (`scaleX` from 0 to 1 on `transform-origin: left`, 300ms). No leading index numeral. The `git log` editorial frame is already carried by section labels, commit hashes on the resume, and the `// SELECT * FROM` taglines, so the nav stays quiet.
- **Narrow screens:** Below 62.5em (1000px) the section links leave the bar and sit behind a `Menu` button, beside the mode switch and the CTA. The list grows out of the button's corner (190ms in, 110ms out), numbers each section as its label does (`~` for home), marks the current one, and closes on a choice, Escape, a press outside or focus leaving it. It is a disclosure of plain links, not a menu widget, and it is absent without JavaScript. The CTA stays as the always-present action.
- **Current section:** the marked link is the last section whose top has reached the line under the bar (80px, the page's `scroll-padding-top`), with 2px of give, so a section just jumped to is the one marked rather than the one before it.
- **Jumps from another page:** a section chosen from an article or the 404 is aimed at once the home page is on screen, and the aim is held while the page above it finishes laying out (the game's tile arrives a few frames late), until the visitor scrolls, presses or types, or for 1.5 s.

### Wayfinding (signature: every way in shows what is behind it)
A visitor has about 90 seconds (PRODUCT.md), so nothing that answers "is this worth it" waits behind a click. Each way into the site shows its contents before it is opened, in the content's own pictures and numbers.

- **The page index** (`src/components/PageIndex.jsx`): at the hero's foot, under the actions, three plain links to the evidence: Work, Resume, Writing, in page order, each with its section number. Each shows a picture made of its own data: the case studies as a hand of their cover cards, the resume as a git log (one line per commit, as long as its bullet list, HEAD lit), the writing as posts per year with the latest year lit. Hover or focus fans the hand out from a point under it (the one under the pointer lifts); the log and bars light in Plasma Violet. The fan's width is held by the cell, so nothing beside it moves. It shows on the first screen at 1440 and at 390.
- **Case cards** (Work, `src/components/wayfinding.css`): each case study is a card with its cover, its tag, its title, its description and its first two numbers (three on a wide card), so the grid reads as a wall of evidence before anything is opened. Two columns; the first card leads across the width with its cover on the left, and so does the last when it would stand alone; one column under 760 px or a 660 px document column. The whole card is the control (`role="button"`, its name the title, the rest its description). The open case study takes the grid's width under its card's row and ends in its foot (Close, Next case study; see Opening, finding and following); the open card keeps its violet ring, and the other cards step back to half opacity while one is open. On a phone the cover is a 5:2 strip and the card's foot tightens; every word stays.
- **Covers** (`public/img/projects/covers/`): a 960×600 crop of one of the project's own proof images, chosen to read at card size: a picture of the thing working, not a terminal. The Emerald Exchange shows its player (the lighthouse frame, no overlaid title or controls), recask the Hex app running translated, the research loop its own loop diagram, evergreen its bot's "docs still match the code" check on a merged pull request. A cover is drawn from its middle on the wide card's squarer frame and from the top elsewhere. Each has a 120×168 card for the page index's hand. This is the one place a proof image is cropped; the case study's proof grid and dialog still show every image whole.
- **The archive** (Writing): the four featured tiles first, two across (one column under 780 px, each as tall as its words), then every other post as one line (month, title, tags, length), grouped under its year, so no post is listed twice. The year numerals are serif, Orbitron after hours. A year chart beside the archive's title draws a bar per year from the first post to now, empty years included, counting every post in view, tiles too; the filled part is what the topic or search in view keeps, the outline the year's whole, and each bar is a link to its year. The newest years open until they hold 12 lines; older years show their count and open on a press or from the chart. A topic or a search opens every year it matches. A shut year's lines stay in the markup and hide only while script runs, so without JavaScript every post shows.

### Git-Log Resume (signature: serpentine commit graph)
- **Cards:** Commit-style cards alternating left/right, 500px max-width, with a left-edge dot indicator outside the card. The current role's dot pulses Plasma Violet at 2.4s.
- **Connectors:** SVG path between every consecutive pair of cards, with three stacked stroke layers (core / mid / outer) that animate a glow-trace via `stroke-dashoffset`. Color: Chartreuse Spark on the core, Chartreuse alpha on the outer wash. The trace fires at 14s intervals, staggered by `--i` index. This is the only place Chartreuse gets full intensity.
- **Mobile:** Connectors hide (`display: none`); commits stack and align left.

### MTG Card (signature: the hero)
- **Frame:** 2.5:3.5 aspect ratio (real Magic: The Gathering proportions), 14px radius, 1px line-bright border, `backdrop-filter`-free since the card is meant to read as an opaque object.
- **Layout:** Title bar (name + mana cost) → art window → type bar (creature type + set symbol) → text box (rules text + flavor) → P/T box. Each block reveals on a staggered 0.10s–2.05s delay sequence on first paint.
- **Cursor tilt:** `perspective(1100px) rotateX(±10°) rotateY(±12°)` based on cursor position relative to card. Reverts on `mouseleave`.
- **Aura:** Two stacked pseudo-elements blurred at 18–40px, animated on `mtgAuraA` (7s color breath) and `mtgRipple` (9s opacity fade). Hover collapses to a static violet glow.
- **Reduced motion:** All animations halt. Card stops tilting, aura stops breathing, ripple stops.

## 6. Do's and Don'ts

### Do:
- **Do** anchor every screen on Plasma Violet as the single voice color. Use Cryo Blue / Solar Red / Chartreuse only for the specific roles named in §2.
- **Do** italicize exactly one pivot (a word, or a phrase of two words at most) per headline line and tint it Plasma Violet — the italic pivot IS the claim.
- **Do** make every animation respond to a user input — mouse, scroll, click, focus. The three breathing halo auras (both Izzet cards, the hero MTG card) are the only autoplay; all are color-only and slow.
- **Do** respect `prefers-reduced-motion: reduce`. Halt aurora drift, breathing halos, hero card tilt, particle drift, scroll reveals. Reduce all animation durations to 1ms. New components must follow.
- **Do** translucent panels with `backdrop-filter` blur and a `color-mix` alpha background. The aurora is part of the component — let it bleed through.
- **Do** use Instrument Serif for argument, Inter Tight for prose, JetBrains Mono for evidence. Orbitron only on cyberpunk-mode display numerals.
- **Do** keep cards flat at rest. Affordance arrives on `:hover` or `:focus-within` as a 1px violet ring + violet wash, not as a permanent border-or-shadow.
- **Do** preserve the Izzet pair (Sapphire + Fire) as a single signature on About + Skills + the hero card only. Never separate them, never extend them.

### Don't:
- **Don't** ship a generic Vercel/Linear-clone tech-bro portfolio: centered hero, gradient-text headline, glassmorphism cards, three-feature grid of identical icons-with-headings, dark-mode-violet-accent template. *(PRODUCT.md anti-reference, propagated.)*
- **Don't** use recruiter-baiting buzzword voice: "passionate," "data-driven storyteller," "unicorn," "I love coffee and impact." LinkedIn-bio voice. Linktree-style one-page reduction. *(PRODUCT.md anti-reference, propagated.)*
- **Don't** ship cinematic autoplay or scroll-jacking: Lottie sequences that play themselves, big effects that perform without user input, trailer energy. Interactivity must respond to input. *(PRODUCT.md anti-reference, propagated.)*
- **Don't** descend into cyberpunk LARP: heavy synthwave gradients, scanlines used as ornament, fake-terminal hero with Matrix rain, neon-on-black gamer aesthetic. Cyberpunk is the undertone, not the costume. *(PRODUCT.md anti-reference, propagated.)*
- **Don't** use `border-left` greater than 1px as a colored stripe on cards or list items. The old project row's 2px edge went with the row; a case card's affordance is its 1px ring and wash.
- **Don't** use `background-clip: text` with a gradient on any text. The Izzet h2-split was the one sanctioned use and is retired (its headlines are on the chapter plates now). Headlines use a single solid color (`var(--ink)` or `var(--accent)` for the italic pivot).
- **Don't** use macOS-style glassmorphism (heavy blur + bright bg + chunky shadow). The system already uses `backdrop-filter` blur structurally; adding white-tinted glass cards on top reads as clutter, not depth.
- **Don't** add hard `box-shadow: 0 4px 12px rgba(0,0,0,...)` drop-shadows. Depth is halo. The only exception is the literal MTG card.
- **Don't** use `#000` or `#fff`. Every dark surface is tinted toward 280° (violet); every cool-white is tinted toward 270°. Never neutral black, never neutral white.
- **Don't** introduce a new accent color "for variety." The palette has roles. New colors dilute the One Voice.
- **Don't** rebuild the hero around a centered profile photo + name + role triad. The MTG card IS the hero. Replacing it with a generic portfolio template is the failure mode this site exists to refuse.
- **Don't** wire MTGBAN stats live. The `$1.2M`, `500+ subs`, `8 yrs` numbers are historical and frozen by design — divestiture compliance, not a placeholder. *(PRODUCT.md design principle 5, propagated.)*
- **Don't** animate `width`, `height`, `padding`, `margin`, or any layout property. Animate `transform`, `opacity`, `filter`, `box-shadow`, and `background-color` only. Layout animations cause jank and reflow.
- **Don't** wrap every component in a card. Most things don't need one. The aurora itself provides the visual frame; cards are reserved for editorial content (About, Skills, case cards, blog modal, contact form, commit history). The archive's posts are lines, not cards.

## 7. The Room

Behind the page stands a real-time 3D room: a rotunda in plain three.js, with a station for
each section. It is the same grimoire and git log made into a place, and it works under the same
rules as the page.

- The page stays the product. The room is `aria-hidden` decoration, plus an opt-in walk mode.
- The room loads only on a wide screen with a fine pointer and fast WebGL2.
- Every other visitor gets a still frame of it under a scrim, or the page alone.

`src/world/README.md` has the mechanics. This section is the look.

### Layout
- **The rotunda.** A drum with eight slots, clockwise from north:
  - the exhibit (projects), the spread (MTGBAN), the proof cabinet (skills), the signature card (contact)
  - the door at south
  - the education bay, the study (about), the broadside (writing)

  The card stands at the centre under an open oculus. The duelling table stands off the
  door-to-card axis.
- **What each bay shows.** The room shows what the page beside it cannot, never the page's own
  list again:
  - the study: the open grimoire, the About headline and facts on its pages, and the dachshunds;
  - the proof cabinet: six cubbies, each a proof figure and its unit with the counted things made
    as objects (crates, monitors, ticked tiles, year blocks, a field of pairs, a release flag);
    the skills' names stay on the page;
  - the spread: a steel balance on a dais, the arbitrage example from the 2021 primer ($20 on
    TCGplayer against EUR 30 on MKM), the primer's definition cut into the dais;
  - the exhibit: one case study's own screenshots hung, framed and lit on the back wall, with no
    words;
  - the career graph over the door: every job a bar to scale in time, the jobs that ran at the
    same time side by side, and the stretches with two or three at once lit and labelled;
  - the broadside: one post set as a printed front page under a picture lamp; the page's pointer
    chooses which;
  - the signature card: the owner's card, large and lit over a violet ring; the contact form
    answers it (focus brings it closer, typing warms the ring as the message grows, sending turns
    it once). What is typed is never drawn.
- **The gallery is the git log.** A helical gallery climbs the wall from SW to SE, from 5.0 m to
  8.6 m. Each of its seven landings carries one commit's plaque, oldest first, and a trace
  (chartreuse by day, Cryo Blue after hours) runs the rail between the commit nodes. The SSW stair leads up to it. Fewer than seven
  commits leave the lowest landings bare.
- **Fixed capacities.** The room's places are counted: seven landings, one to five education
  plaques, six cubbies, nine pictures to an exhibit, two lanes beside HEAD on the career graph.
  Content that would not fit fails `npm run build`; it never reaches a visitor
  (`src/world/README.md`, The checks).
- **The order.** The architecture is after the Pantheon, drawn as crisp stepped planes: coffered
  dome, oculus collar, cornice, attic panels, bay portals, paved floor. Its few words come from
  the site:
  - the bay lintels carry the site's own section labels
  - the frieze carries the footer line, "Built by hand, no frameworks harmed."

### Registers
- **After hours** is the room at 2am. A violet-tinted base light, the page's aurora as curtains
  in the sky beyond the oculus, and one hero light per station in the colour its role owns.
- **Office hours** is the same room by day. A pale sky, warm paper light, and the sun through the
  oculus: a disc on the floor and the card, the card's shadow, and the coffers, reveals and
  portals shading themselves. By night the only shadows are the card's.
- **The card's day register.** By day the card is a printed, white-bordered card with
  `public/hero-art-light.webp`: warm-white stock, light panels, dark ink, the sapphire and fire
  pair as pinlines, and nothing that glows. The page's own card takes the same register in the
  light theme (`src/styles.css`).
- **Same colours, same switch.** The room's page colours and accents are the CSS strings
  `src/styles.css` ships (`src/world/palette.js`). The room adds its own stone, sky and light
  tones in the same violet-leaning family. The Office hours / After hours switch drives both, on
  the page's own colour transition.

### Surfaces and text
- **Stone and light.** Surfaces are matte stone in the palette's stone tones, with occlusion
  baked into vertex colour, plus a few lit strips in the role colours.
- **What glows.** The bloom keeps only bright, strongly coloured light: the violet slot round the
  wall's foot, the seal, the card's aura, the trace. Grey stone, ink and paper never bloom, however
  bright: the bloom tests colour, not brightness.
- **Words.** Every word in the room is drawn on a canvas texture from the site's own content, in
  the site's type families. Serif argues, sans explains, mono carries the evidence, as on the
  page.
- **Signs light themselves.** By night a sign takes its light from its own face, never from a
  second glow layer. Where only the letters should light, the further the ink sits from its stone
  the more it lights, so secondary ink reads a step under the primary. The commit plaques add a
  low violet rise from their foot.
- **Drawn as fine as it is seen.** A face is drawn at the density its closest camera needs and no
  finer, so a plaque across the floor is coarser than the one beside the camera.
- **Modelled props.** Props modelled in Blender keep the room's vocabulary: closed stepped solids,
  chamfers of a few millimetres, no curves, no ornament and no text. They replace a code-built
  piece only where a side-by-side render shows them plainly better (`world-models/`).

### The page over the room
- At 1040 px and wider, each home section takes the hero's split. The document sits in a column,
  over a side scrim, and the station shows on the other side. The station takes everything beside
  the column: its props fill that side, and their words are set to be read there, not seen.
- Past 1600 px the page side grows with the window: the root type runs from 100% at 1600 px to
  112.5% at 2560 (body 15 px to about 17), and the column's width grows with it. Under 1600 px
  nothing changes.
- The sides alternate:
  - document on the left: hero, skills, projects, writing
  - document on the right: about, MTGBAN, resume, contact
- The scrims hold WCAG AA:
  - at night, 72% of the page colour on document sides and 86% on the hero
  - by day, 92% everywhere
  - the header bar, 97% in both registers
- The page's hero and contact cards hand over to the room's own. They stay in the accessibility
  tree, and the contact showcase returns to view while it holds focus.

### Motion
- **Frames on input.** The room draws a frame only when something asks: scroll, resize, a mode
  change, a control on the page.
- **Easing.** The document camera eases between stations on native scroll, with no snapping and
  no scroll-jacking. A station's answer to a control eases over 180 to 320 ms.
- **The breath.** The one self-running motion is the halo breath. The wall's violet slot and, by
  night, the card's aura breathe on the page's 7-second cycle. The breath is colour only, drawn
  at 10 fps, and paused when the tab is hidden or the canvas is off screen.
- **The mode switch.** The room crossfades on the page's own colour transition. Only one register
  is ever held, so the other is built at the switch and the fade starts about half a second
  after the page's colours begin to turn.
- **Reduced motion** never reaches the live room: it gets the still.

### Named Rules

**The Page Is the Product.** Nothing in the room is the only place a word, a link or a control
lives. Every change in the room answers a real control on the page, and every control works
with no room.

**The Room Speaks the Page's Colours.** Accents keep the roles they have on the page: violet is
the voice, chartreuse is the git log's trace, and sapphire and fire belong to the card, the
study and the proof cabinet. One exception, the owner's: after hours the trace on the gallery's top rail
is Cryo Blue, the page's commit-card "current" glow; by day it is chartreuse, and the page's own
resume rail is chartreuse in both. The room's own tones are stone, sky and light, never a new
accent.

**The Room Waits Too.** The room renders on input and otherwise holds still. The breath is the
one exception, as it is on the page.
