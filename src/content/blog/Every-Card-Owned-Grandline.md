---
title: "Every Card Owned: Grandline, the One Piece Card Game Client I'm Building for Myself"
date: 2026-11-27T05:00:00.000Z
excerpt: "A desktop client for the One Piece Card Game with a duel against an AI, a deck builder that checks the Comprehensive Rules and, as of November, a collection where I own every card and no store. Two stages built then. The December update covers the store and network play."
---

# Every Card Owned

*Update, Dec 2026: the scope below changed. On December 17 I dropped the no-store rule. Version 0.4.0 has a Store, set packs and Berries you earn by playing, and every card in the 64 listed sets stays playable in constructed whatever you own. The duel table is HTML and CSS now, not PixiJS on WebGPU, and network play landed: a friend on a phone finds a match over Wi-Fi. The engine still never shows a seat a card it may not see.*

Grandline is a desktop client for the One Piece Card Game that I'm building for myself. It's a personal project, [the code is on GitHub](https://github.com/ChrisPachulski/grandline-tcg) under the MIT license, and it's a standalone desktop program: a Tauri 2 app with TypeScript screens drawn through PixiJS on WebGPU, talking to a rules engine and an AI that run as their own process. Today it plays a duel against the AI, and it has a front screen, deck pick, a deck builder, and a collection.

The scope fits in two lines of my project notes. In: the duel, decks and the deck builder, a collection with every card owned, the Guided First Game, Options. Dropped: store, packs, currencies, Voyage, bounties, Wanted Posters.

## The take, first

Grandline is a card table and a deck box. With every card owned there's no store, no packs and no currency in it. What's in it instead: a rules engine that never shows a seat a card it isn't allowed to see, an AI held to the same rule, a deck builder that checks decks the way the game's Comprehensive Rules say, and screens on a stack picked by measuring frame times instead of arguing.

It's built in stages, and I look at each stage before the next one starts. Two stages were built and committed on November 26.

One plain note on sources. The repository and its run log live on deathstar, which I can't reach from the machine I'm writing on. This post comes from the synced project notes, the stack trial's result files, a copy of the rules engine that sits on this Mac, and the installed app. Where those don't say something, I don't either.

## A tour

I'm not putting screenshots in this post, so the tour is what each piece does.

**The duel.** By default you sit in seat 1, the AI sits in seat 2, and the engine ships two starter decks, ST-01 and ST-02. At every decision the engine sends a numbered list of choices, and the client answers with the decision number and the choice. The protocol has the client read, after every action, the events since the last one it handled, because the AI's moves land there too. The AI on its normal setting takes up to about 1.5 seconds on a Main Phase decision.

**The deck builder.** It gets every card's printed record in one request (about 2 MB in one line, so the protocol says to ask once), with two extra fields: whether the card is on the official banned list and how many copies a deck may hold. Then it asks the engine to check the deck. The problems come back in plain words, like these from the protocol's examples:

> The deck has 10 cards. It needs exactly 50.
> Not a colour of the Leader (Green).
> More than 4 copies of one card number.

**The collection.** Every card, owned. No packs to open, no currency to earn.

**The look.** The One Piece world is the look: a design document (DESIGN.md), painted pieces, three typefaces under the SIL Open Font License, and sounds. Every screen is laid out for this app. The app refers to painted pieces by names like `wall_timber`, `cloth_sheet` and `pennant_red`. Sound is on the not-done list.

## The engine and the AI

The rules engine is Python 3.11 on the standard library only. The app starts it as a child process and talks to it in JSON lines: one request per line on stdin, exactly one reply per request on stdout, answered in order, logs on stderr. One process holds any number of games. The contract is a 1,043-line PROTOCOL.md, and every example in it is a line captured from a real run on November 25, a few trimmed.

The copy of the engine on this Mac is 7,419 lines of Python across 13 files in the engine package, plus an 830-line `serve.py` that speaks the protocol. Two rules from its own docstrings say a lot about how it's built:

- "Card behaviour is data: no card number is in this file." Cards are effect records the engine reads, not special cases in code.
- The AI "never reads a card number." At a Main Phase decision it runs a time-boxed beam search over its own turn on determinized samples, where hidden cards are redealt from what the AI could know, never read.

The hidden-information rule goes all the way down. A card a seat may not see is never sent as data. The other seat's hand, every deck's order and face-down Life (your own too) stay hidden, and a self-play script plays seeded AI-against-AI games through the protocol, checking at every decision that each seat's view hides what it should. On the fast setting, one of the protocol's captured examples played 112 decisions to the end of a game in 2.513 seconds.

Deck checks follow Comprehensive Rules 5-1-2: exactly one Leader, exactly 50 cards, only Character, Event and Stage cards, only the Leader's colours, no more than 4 of a card number unless the card's own text allows any number, the Leader's own deck rule, and the banned list.

The plan is to port the engine from Python to Rust so the app needs no local servers. The protocol was written for that day. It says a later engine in another language must answer the same lines, and it points out that a Rust client can read the messages as tagged enums.

## The shell

The Tauri side is small. The copy installed on this Mac is version 0.1.0, an 8.2 MB bundle with a single binary. Some of its command names spell out its job: `engine_attach`, `engine_send`, `engine_restart`, `decks_load`, `decks_save`, `settings_get`, `settings_set`. It looks for a `python3` to run the engine (with a `GRANDLINE_PYTHON` override), keeps an `engine.log`, and has errors ready for "the engine is not running" and "the engine has no stdout." That Python dependency is the local server the Rust port is meant to remove.

The TypeScript is type-checked with tsc-rs, a Rust port of the TypeScript compiler. Its README warns it's an early release written by LLM agents, and its author writes, "I've never read a line of this code." I approved using it anyway on November 25. It checks types and doesn't change how the built app runs, so it can't break the built app.

## How the stack got picked

My criteria were smoothness and "the most performative stack," so instead of an argument there was a trial: a small app in each candidate, Tauri 2 (the web trial app drawing through PixiJS on WebGPU) against all-Rust Bevy, timed through idle, interact and stress phases at 120 Hz on holocron.

| 15-second stress phase | Web, antialias on (2 runs) | Web, `noaa` diagnostic (1 run) | Bevy, MSAA 4x (2 runs) |
|---|---|---|---|
| Frames | 636, 758 | 1,802 | 1,795, 1,798 |
| Over budget | 596, 713 | 0 | 8, 5 |

In one diagnostic run with antialiasing off, the web candidate's stress phase had no frames over budget, and the GPU's median time to finish a stress frame went from 350 ms to 2 ms. A first Bevy run posted 0.6 ms frames, and its own file says vsync wasn't in effect, so I'm leaving it out. "Over budget" is counted by each trial app itself, and that code isn't on this machine. The decision was Tauri 2, TypeScript with tsc-rs, PixiJS on WebGPU with MSAA off. The written reasoning is in the run log on deathstar, and I'm not reconstructing it from memory.

## How I work on it

The decisions behind Grandline were settled on November 25: stack, contents, order, look. I approved every recommendation. The order is the duel against the AI, then deck pick, the builder and the collection, then play against another person on my network, then the Rust engine port. I look at each stage before the next starts.

The agent sessions that build it work under two standing rules from me. They state a stage's cost before starting it. And before any step that will take more than about an hour, they say what it is, why it's needed and how long it'll take, then give a one-line status at each milestone and keep going unless I say stop.

The rule about looking at each stage bent on November 26, on purpose. Stage 2 was built, reviewed by Codex Sol, fixed, committed and installed on November 26 without waiting for my look at stage 1, because I'd said "leave nothing blocked on you." The run log is git-ignored, since a commit gate refuses planning files.

## Where it stands

As of November 26, stage 1 (the duel against the AI) and stage 2 (front screen, deck pick, deck builder, collection) are built and committed, the first commits landing that day. A playable copy sits on my Desktop, and it passed a scripted tour of the real app (`GL_TOUR=1`). The engine lists every card and checks decks by Comprehensive Rules 5-1-2.

## What isn't done

- **Most of the list.** The Guided First Game, Options, sound, the laptop build, network play, and the Rust engine port are all still to come.
- **The engine's own gaps.** Its protocol lists what it doesn't do yet: saving, loading or replaying a game, undo, concede, rematch, time limits. Two clients on separate machines isn't covered either. Today one process serves both seats, with no authentication.
- **Network play has a known trap.** Anyone holding a game's seed and the engine can recompute every deck order, so a host that seats two people has to keep the seed from both clients. It's written down, and it isn't built.
- **My look at stages 1 and 2.** The notes I have record that the stages were built. They don't record my verdict.
- **The engine wait.** The engine's startup self-checks take about 6 seconds before the first reply, on every launch.
- **The reasons file.** Why the web stack won over Bevy once the numbers were in is written down on deathstar, not here.

Cheers,
Chris
