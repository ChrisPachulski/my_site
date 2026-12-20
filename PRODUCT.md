# Product

## Register

brand

## Users

Design for three audiences. Their actual traffic shares are unknown.

1. **Hiring managers and engineering/data leads at top-tier orgs.** Reading peer-to-peer, looking for a Staff-level Agent Systems & Data Platform builder who has actually shipped verification harnesses, internal Python/MCP platforms, and production pipelines at scale. They scan the proof-backed skills, click case studies for real evidence, and judge taste from how the page is built.
2. **Founders and technical leaders adopting agents.** Teams bringing coding or research agents into data and engineering workflows who want real eval benchmarks, authority gates, and tie-out checks built first. They look for proof that the gates actually catch failures, and want a low-friction way to start a conversation.
3. **Technical peers and the open-source community.** Builders who landed here from a blog post or a GitHub repo. They want the writing, the code, and the metaphors that actually hold (MTG, git, cyberpunk) to be load-bearing, not decorative.

The job-to-be-done is the same across all three: *decide whether this person is worth a conversation in the next 90 seconds.* No one is reading the whole page. The hero card, the case-study list, the resume git-log, and the verification-first copywriting all need to do that job alone, in any order.

## Product Purpose

Show how Chris directs AI agents and takes responsibility for what ships. Since December 2025 he has worked exclusively through agents. Give the reader one concrete decision to remember. For example, Chris assigned a provenance audit to Codex. The agent found the answer key in an evaluation prompt. The corrected benchmark changed what Chris could claim about the judge.

The site should start conversations about Staff or Principal roles, advisory work and technical collaboration. Keep the Magic card, Izzet palette, git-log résumé and workshop. They connect Chris’s collectibles background to the way he works today.

### Attribution and evidence

- Separate the question Chris chose, the work delegated to agents, the evidence they returned and the decision that followed. Credit the agent that made a discovery when the record identifies it.
- Describe implementation details as properties of the system. A stack list alone tells us little about Chris’s personal expertise.
- Keep the pricing venture on its own. Keep the job timeline, employer stories and professional figures separate. Do not put the two kinds of work in the same row, figure or sentence, or associate employer work with scraping.
- Keep unreleased game references out of the portfolio unless Chris approves them. Preserve the tour’s setup and sidebar samples alongside the Apple TV captures.
- Avoid em dashes in site prose. Keep code samples literal. Check for repeated labels and claims within the same screen.
- Preserve the historical context of earlier work such as MTGBAN. Date changing totals and distinguish reported figures from reproducible measurements.
- Keep internal work private. Mark hypothetical examples and diagrams clearly. Avoid claims of savings, adoption or business impact without supporting evidence.

### Reader check

Give readers from each audience 90 seconds. Ask what Chris does, what he owned, what an agent did, what evidence they remember, what they would hire him for and how they would reach him. The proposed target is five correct answers including one concrete accomplishment from at least 80% of readers. Record the sample and answers before reporting any outcome.

## Brand Personality

**Senior, playful, candid.**

- **Senior.** Show the judgment behind an approval, rejection or correction.
- **Playful.** Keep the Human Wizard type line and the footer “Built with AI agents, supervised by a wizard.”
- **Candid.** Show a failure with enough context to understand what changed. Say when a result remains unverified.

## Anti-references

What this should explicitly NOT look or feel like. These stay verbatim in DESIGN.md's Don'ts.

- **Generic Vercel/Linear-clone tech-bro portfolio.** Centered hero, gradient-text headline, glassmorphism cards, three-feature grid of identical icons-with-headings, dark-mode-violet-accent template. The category-reflex aesthetic. If a viewer can't tell whose site this is from a screenshot, the design failed.
- **Recruiter-baiting buzzword soup.** "Passionate." "Data-driven storyteller." "Unicorn." "I love coffee and impact." LinkedIn-bio voice. Linktree-style one-page-bio reduction. The site's voice is peer-to-peer, not job-board-applicant-to-recruiter.
- **Cinematic autoplay / scroll-jacking.** Lottie sequences that play themselves, big effects that perform without user input, trailer energy instead of engagement. Interactive features must respond to mouse, scroll, or keyboard input. They earn their motion by being agency-bound.
- **Cyberpunk LARP.** Heavy synthwave gradients, scanlines, fake-terminal hero with Matrix rain, neon-on-black gamer aesthetic. The cyberpunk vibe is a cool-mature undertone (the data-attribute, the Orbitron display font, the violet accent), not a Tron costume.

## Design Principles

1. **Commit to the metaphor.** MTG, git, cyberpunk, Izzet color identity. These aren't garnish. The whole page reads as "what would this look like if an Agent Systems & Data Platforms builder who cares about MTG actually built their portfolio?" Don't water them down. A single committed metaphor beats five hedged ones.

2. **Show, don't tell.** Connect each skill to a case study. Let the reader trace a claim to a capture, a published method or a clearly identified first-person account.

3. **Agency over autoplay.** Interactive features need user input AND response, not scripted cinematics. The cursor-tracking MTG-card tilt, the parallax aurora, the Izzet aura on hover, the project-row expand-on-click. All of these reward action. A trailer isn't engagement.

4. **Practice what you preach.** A data person's portfolio should be data-shaped. Performance, accessibility (reduced-motion respected throughout), responsive behavior, and crawler-readability are not optional polish, they ARE the work sample.

5. **MTGBAN history, not MTGBAN live wire.** The MTGBAN era is a load-bearing piece of the story (8 years, $1.2M, 500+ subs) and stays as historical-stat showpieces. Stats stay frozen, never live-wire, never link out to active feeds. Compliance line drawn from divestiture.

## Accessibility & Inclusion

- **WCAG AA color contrast** across both dark (default) and light themes for body text and interactive elements.
- **Reduced motion is a first-class state, not a fallback.** Every animation in the codebase respects `prefers-reduced-motion: reduce`: aurora layers freeze, scroll-reveals pop in instantly, the MTG card stops tilting, particles disappear, animation durations clamp to 1ms. New components must follow the same pattern.
- **Keyboard navigation.** Article cards are focusable, blog modal closes on Escape, focus order follows visual order, focus rings are visible (not just removed).
- **Screen-reader semantics.** SVG flourishes carry `aria-hidden="true"`. Decorative spans (Izzet corners, particle field, mana symbols, set symbol) don't enter the accessibility tree. The MTG card has a meaningful `role="img"` + `aria-label` so its content is summarized.
- **Color is never the sole signal.** Skill rows carry a proof figure as text, the active-nav indicator pairs with an underline (not just color), the project-row expand state pairs chevron + class change.
