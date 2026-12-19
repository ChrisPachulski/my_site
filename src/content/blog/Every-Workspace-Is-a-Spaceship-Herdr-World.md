---
title: "Every Workspace Is a Spaceship: herdr-world, a 3D Hangar Over Every Coding Agent in My Fleet"
date: 2026-12-01T05:00:00.000Z
excerpt: "herdr-world turns every agent on every machine into one first-person hangar: machines are bays, workspaces are ships, sessions ride aboard, and the one waiting on me raises its question where I can see it."
---

# Every Workspace Is a Spaceship

The README for herdr-world opens with the problem: *"You have agents running on five machines. One of them stopped twenty minutes ago to ask you something, in a pane you have not looked at since. Herdr knows. You do not, until you go hunting through tabs."*

Herdr is the terminal multiplexer my whole fleet runs on (how the machines talk to each other is in [My Computers Talk Behind My Back](/writing/my-computers-talk-behind-my-back)). herdr-world is a first-person Three.js hangar on top of it. Each machine gets a wedge of a round hangar, each Herdr workspace is a ship berthed in that wedge, and each agent is a session aboard its ship. When a session needs me, its question goes up over its ship, and one key walks me there and opens it.

I started it on November 14. The first commit, `9bc808c`, was 91 files, and its product notes already said *"Each other machine is a hangar bay with ships docked, each workspace a console in its bay, each agent a droid."* Seventeen days later it has thirty-two ships with rooms you can walk or beam into, a session window that reads a terminal as a conversation, and a solar system for every workspace. It got out of hand. I'm fine with that.

## The take, first

The sensible version of this is a dashboard: a list of agents, a red dot on the waiting one. herdr-world has to do that job first, and `PRODUCT.md` sets the bar in one sentence: *"the owner sees who needs them within a few seconds of looking, reaches that session in one move, and answers it without opening the terminal."* Everything past that, the orbit, the rooms, the flights, is what I got to build on top.

The fun is held to four rules at the bottom of `PRODUCT.md`, and the first and last carry most of the weight: *"Whoever is waiting on the owner outranks everything else on screen,"* and *"A glance must be enough; walking is for pleasure, not a toll."* Walking around is optional. Finding who needs me isn't.

## The hangar

![The round hangar from above with a demo fleet and a ringed planet behind the glass: a ring board titled "WHO NEEDS YOU" over a lit podium, bays labelled BUILDBOX, TOWER and HOMELAB, the Millennium Falcon, the Bebop, the Milano and the TARDIS on their berths, and a "3 NEED YOU" banner at the top.](/img/herdr-world/ultra-hangar.webp)

*The hangar with a made-up demo fleet, December 19 build. Each bay is a machine, each ship a Herdr space.*

The hall is round, with a ship podium in the middle and each machine's ships berthed nose in around it, under the machine's name. A bay has eight berths. One pool of 32 ships serves every machine, one space to a ship, and the famous ships go out first: a space on one of my original designs moves to a guest ship as soon as one is free. Ships that don't hold a space wait in the stores, and when I start a new space, droids tow its ship out to a berth.

The hangar is in orbit round a ringed gas giant, about eleven minutes a time round, so the sun crosses the glass and sets behind the giant while you work. Twelve service droids roam the floor as scenery, seven astromechs and five protocol droids, and none of them ever wears a state colour.

## When a session needs you

![The hangar floor at the Millennium Falcon, with Han Solo and Chewbacca in front of it: a projection over the ship reads WAITING TOO LONG, "Bring staging up to date", with the question "Do you want to proceed?" and its three answers, and LOOK HERE, PRESS N TO ANSWER at the foot.](/img/herdr-world/ultra-needs-you.webp)

*A waiting session projects its question over its ship. N walks you to it and opens it.*

A waiting session raises a projection over its ship's nose with its question and answers. After ten minutes it says *"WAITING TOO LONG."* A compass at the top of the screen points to whoever needs me and shows only while someone does. N walks me to the faced one, or to the next one waiting; Tab always goes to the next one waiting. A machine that stops answering goes dark with the time it was last seen, because the second rule in `PRODUCT.md` is that *"the world never lies about state."*

There's a rule in there with a scar on it. On the first night, minutes after number keys were wired to an agent's answers, I pressed 1 with a question open, and it approved a command to open a pull request and merge it (a merge conflict stopped the second half). The binding rule since then: *"one key must never approve anything."* A number picks an answer, Enter sends it, and any other key drops it.

## The session window

![The session window on a waiting Claude Code session in the demo space "shipyard", framed in the Falcon's steel: the request, the agent's note that two migrations are pending, then "Do you want to proceed?" with the Bash command and its three answers as buttons.](/img/herdr-world/ultra-session-permission.webp)

*A permission prompt: the command, what it's for, and Claude Code's three answers as buttons.*

Everything else is a way to get here. The window reads the agent's terminal and lays it out as a conversation: what I last asked, what the agent said, the tools it ran, with the terminal's furniture left out. A permission prompt shows the command and its answers as buttons. A question with several answers keeps each one's description. As of today the window keeps the agent's own layout too, tables as tables and headings as headings, because I asked that it *"should mirror this viewport."*

![A working session in the same window: the request about retrying uploads, the agent's plan, the files it read, updated and wrote, a status line "Working for 2m 41s", and a reply box at the bottom.](/img/herdr-world/ultra-session-working.webp)

*A working session, with a box at the bottom to talk to it while it works.*

The reply box names where a reply goes before anything is sent. I can paste up to four images into it. Sessions and spaces name themselves: Claude Haiku reads what a session has been doing and writes a two- or three-word name back into Herdr, at most 40 times an hour, and never touches a name I gave.

## The helm and the system

![The Enterprise in orbit at the edge of a dark planet with the sunrise along its rim, and a card on the right listing the demo space "SHIPYARD" and its three sessions as planet, moon 1 and moon 2.](/img/herdr-world/ultra-enterprise-orbit.webp)

*In orbit: the card lists the planet and its moons, one per session. This one is staged with a second demo fleet, so "shipyard" has changed ships.*

F boards a ship, with a dip to dark of under half a second. H, or N once aboard, puts me straight in the pilot's seat with the space's sessions open. T takes off. Every flight is a short film, about twenty seconds from spool-up to the jump, with a Skip on Space. Every space has its own solar system, worked out by rule from the space's name, so every machine shows the same sky. The first session is the planet and the rest are moons, a waiting one pulses red, and 1 to 9 fly to a session and open its window. The TARDIS flies from its console and goes through the time vortex instead, because of course it does.

## How it's built

No build step, and no dependencies in the bridge. `bridge/server.mjs` is 2,167 lines of plain Node. It runs the `herdr` command for everything: `api snapshot` for the state of every agent, `agent read` for a screen, `agent prompt` and `agent send-keys` to answer. Other machines are reached through Herdr's own saved machine profiles. Herdr reports each agent as `idle`, `working`, `blocked`, `done` or `unknown` with no timestamps, so the bridge keeps its own clock on how long anyone has waited. It streams one picture of the fleet to the page as server-sent events and serves the page on localhost only.

The page is ES modules with three.js kept in `vendor/`. Each machine that runs a bridge berths its own spaces, and the bridges read each other's `berths.json` over ssh every 20 seconds while a page is open, so a space stands at the same ship on every machine's page. `bridge/service.mjs` installs the bridge as a launchd agent on a Mac or a systemd user service on Linux.

## Thirty-two ships

![The TARDIS console room seen from the console: the glowing green time rotor in the middle, coral struts, roundel walls, two seats on the right, and a monitor on the console reading "TARDIS · DOCKED" with a demo session called "Week 47 summary".](/img/herdr-world/ultra-tardis-console.webp)

*The TARDIS console room. The monitor shows the space's session (a demo one here).*

The README puts it as *"Twelve original designs and twenty guests built as likenesses of the ships they are named for."* The guests are the ones I named: the Falcon, Serenity, the Bebop, the Rocinante, the Planet Express Ship, the Iron Giant and fourteen more. The TARDIS is the easter egg, a police box at twice the size of the show's prop that opens on the console room, corridors, a wardrobe, a library, a pool and the zero room.

On November 20 I wrote *"every spaceship outside of the tardis is subpar - they all need that level of care."* So each ship gets rebuilt by an agent workflow: pull 25 to 45 frames of it from its film or show, streamed from my own media library over ssh (game ships and originals use other references), plan it, build it in parts, then walk it with a scripted test that boards it, reaches every room, works every control, takes off, comes back and walks out. AI judges compare our renders to the frames side by side, a fix round works through what they flag, and it merges. The same day I asked *"why are we playin it safe,"* and a later line in the run log reads *"Launching all 32 at once crashed the laptop."* Four at a time after that.

Today the hulls moved to Blender. `f27042f` merged 31 ships whose hulls are now built by a Blender script into `hull.glb`, with a budget of 40,000 triangles a ship. *"The Millennium Falcon's Blender hull did not beat its coded one and is left out."*

## Judging the judges

That last line follows the one rule I had to learn the hard way: a rebuild has to beat what it replaces. For five days I compared judge scores across campaigns and models as if they sat on one ruler. Naboo, Planet Express, Iron Giant and Hail Mary scored 7-8 at the end of one campaign and 2-3 at the next one's frame-matched audit. A "Sol 4 vs Fable 7" gap between Codex and Claude judges turned out to measure two different prompts.

The fix is one frozen instrument, `sol-score.sh`: a blind prompt whose hash goes on every result, Codex Sol at high effort, two passes averaged, every reading a line in `scores.tsv`. A rebuild merges only when its score beats the live ship's. Of the 19 ships scored both ways by November 28, 18 builds won. The Invisible Jet's scored 6.0 against the live ship's 6.2 and was not merged. Boring, and the only scores I trust.

## How I work on it

`PRODUCT.md` is the source of record for what the world does, with my decisions dated in it. Each run of work adds a section to `implementation-notes.md` with its Deviations and a Faults line; it's 1,439 lines now. Ships are reworked on their own branches, and `fleet.sh` merges one and rolls it out across the fleet. On November 23 I rebuilt the repo with a scrubbed history and a made-up demo fleet for every picture, which is why main has 424 commits and the screenshots here say BUILDBOX and TOWER. The full test suite was 1,648 tests on November 30.

## What's not done

- **The list in `PRODUCT.md`.** The page can't move a space to another ship. Time in a state counts from when the bridge first saw it. A finished session stays marked finished until I look at it in Herdr itself. Work of over thirty minutes isn't flagged.
- **One failing test.** On November 30 the suite ran 1,648 tests: 1,646 passed, one was skipped, and one failed, the second TARDIS's helm seat, which fails on an untouched checkout too.
- **Frame pacing under load.** The notes say it plainly: *"Smooth frame pacing under that load remains unresolved."* The host's one-minute load average was above 140 when it was measured.
- **The Blender hulls aren't scored.** The last line in `scores.tsv` is from November 28. Whether today's 31 hulls beat the ships they replaced on the instrument is not recorded.
- **The instrument agrees with itself.** That doesn't prove a fan would agree with a 6.3.

## The shape of it

The test I set for herdr-world was three things: see who needs me within a few seconds, reach them in one move, answer without opening the terminal. The hangar passes it. The waiting one is red, its question is over its ship, and N takes me there. The orbit, the TARDIS's library and the Falcon's lightspeed are what I got to build on top, and four rules keep them out of the way.

Cheers,
Chris
