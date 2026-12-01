---
title: "The Judge Was the Instrument: Why My Ship Scores Meant Nothing Until I Froze the Prompt"
date: 2026-12-01T05:00:00.000Z
excerpt: "For a week I read AI judges' ship scores across models and campaigns as if they sat on one ruler. They didn't. One frozen prompt, one model, two passes and a merge rule fixed it."
---

# The Judge Was the Instrument

The README for herdr-world opens with the problem: *"You have agents running on five machines. One of them stopped twenty minutes ago to ask you something, in a pane you have not looked at since. Herdr knows. You do not, until you go hunting through tabs."*

herdr-world is my answer, and it got out of hand. It's a first-person Three.js hangar over Herdr, the terminal multiplexer my fleet runs on (the mesh underneath is in [My Computers Talk Behind My Back](/writing/my-computers-talk-behind-my-back)). Each machine is a wedge of a round hangar, each Herdr workspace a ship berthed there, each agent a session aboard it. A waiting session raises its question over its ship and N walks you to it. You answer from a window that reads the terminal as a conversation, or sit at the helm and fly to the space's own solar system, where each session is a planet or a moon. Underneath: a Node bridge with no dependencies, a page of ES modules, no build step.

The first commit, `9bc808c`, landed on November 14. Its product notes described the look as *"Each other machine is a hangar bay with ships docked, each workspace a console in its bay, each agent a droid,"* and already planned twelve default ships and twenty guests. The README lists them now as *"Twelve original designs and twenty guests built as likenesses of the ships they are named for."* The TARDIS is bigger on the inside (it would be rude otherwise).

![The round hangar from above with a demo fleet: three machine bays labelled BUILDBOX, TOWER and HOMELAB around a lit podium, with the Millennium Falcon, the Bebop, the Endurance, the Enterprise and the TARDIS on their berths, and a "3 NEED YOU" banner at the top.](/img/herdr-world/hangar.webp)

*The hangar, rendered for the README with a made-up demo fleet. Each bay is a machine, each ship a Herdr space.*

The ships are where it really got out of hand. On November 20 I wrote *"every spaceship outside of the tardis is subpar - they all need that level of care."* So every ship gets rebuilt by an agent workflow: pull 25 to 45 frames of the ship from its film or show in my own media library (game ships and originals use other references), plan it, build it in parts, walk it with a scripted test, have AI judges compare our renders to the frames side by side, fix what they flag, and merge. The same day I added *"we have 30+ ships ... why are we playin it safe and how have we not DRY on this process,"* and a later line in the run log reads *"Launching all 32 at once crashed the laptop."* Four at a time after that.

This post is about the judges, because for about a week their numbers meant a lot less than I treated them as meaning.

## The take, first

A judge's score is a reading from an instrument, and the instrument is the model, the prompt and the pictures together. Change any one of them and you're reading a different ruler. I compared scores across campaigns and across models as if they were one scale, and made decisions on the differences.

The fix was boring on purpose. One frozen scoring setup, which the notes call the fleet instrument: a blind prompt whose hash is stamped on every result, one model at one effort, two passes averaged, every reading appended to one file. On top of it, a merge rule: a rebuilt ship merges only if it beats the live ship on that instrument. The judges inside a run still steer the fixes. Their scores never get compared across runs again.

## Same ships, different rulers

The first crack showed on November 22, when the reference rework campaign's opening audit judged every ship against frames from its source. From the notes, verbatim: *"Naboo, Planet Express, Iron Giant and Hail Mary scored 7-8 at the end of the previous campaign and 2-3 at this one's frame-matched audit."*

Nothing about those ships changed between the two readings except the question. The 7s and 8s came from the previous campaign's judges; the 2s and 3s came from a judge looking at our ship beside the movie. I'd been reading progress across exactly that gap.

Then I did it again with models. On November 25 I moved the judges from Fable, Claude's model, to Codex Sol, to stop the fleet eating Claude's weekly limit (the usage read that day had Claude's week at 80%, and the run log has three ships whose judges were *"lost to the Fable limit"*). Sol scored the Mule, an original cargo hauler, 4 and 4.5 from its 40 pairs. Fable's last rejudge of the Mule had been 7. My session wrote that Sol "judges much harder," and my next question was why Sol judged harder, as if that part were settled.

It wasn't. The "Sol 4 vs Fable 7" comparison measured two prompts. Fable's 7 came from a rejudge run after both of Fable's main judges failed, and that rejudge's prompt read *"The last findings were: []"* and *"anything you notice for the first time is a should."* That's a prompt leaning toward a pass. Given that exact 18,414-character prompt, Sol scored the Mule 6.5, with 10 musts to Fable's 3. Most of the "harder judge" was a softer prompt. The notes log it as a fault, a Verification Gap: *"the last reply said Sol 'judges much harder' from a comparison of two different prompts."* I'd have written the same sentence, which is the problem.

![The TARDIS console room seen from the console: the glowing green time rotor in the middle, coral struts, roundel walls, two seats on the right, and a monitor on the console reading "TARDIS · DOCKED" with a demo session called "Week 47 summary".](/img/herdr-world/tardis-console.webp)

*The TARDIS console room. The monitor shows the space's session (a demo one here).*

## The fleet instrument

The same day, `sol-score.sh` and `score-prompt.md` went in. The script's header is the whole idea: *"Scores from it compare with each other across runs and ships; a judge inside a run (audit, rejudge) does not."*

The prompt is blind on purpose. It gives the judge the pairs (reference on the left, our ship on the right) and says *"Judge blind and from the pictures: you have no earlier findings and no history."* It defines the scale in words a fan would use: 8 is *"a fan would accept it at a glance, details off on a close look,"* 6 is *"clearly this ship, with several wrong or missing signature elements,"* 2 is *"a placeholder in the right shape."* Each reading becomes one line in `scores.tsv` with the commit, the number of uncommitted files, and the instrument's own name: `sol-score gpt-6.2-sol high prompt 3f5efcc8`. Edit the prompt and the hash changes, so the break is visible.

Commit `ee98fd7` on November 27 wired it into every run, *"score every run on the fleet instrument."* The workflow scores the live ship before any change and the build at the end, and the ship-rework skill carries the merge rule: merge *"when the walk, check and tests pass and the build's fleet-instrument score beats the live ship's,"* even with musts left over.

By November 28 the file had 42 lines across 20 ships. Nineteen ships have both a live and a build score, and 18 of those builds came out ahead. The biggest gain was the Ranger from *Interstellar*, 4.5 to 6.3, and 15 of the 18 gains were under a full point. Duller than the run log's *"rejudge 7/10 (from 1.5)"* for the Mule, and more believable.

The ship that lost is the reason the rule exists. The Invisible Jet's rebuild scored 6.0 against the live ship's 6.2, with both passes agreeing on each. The notes give it one line: *"Invisible Jet not merged: live 6.2 over build 6.0."* A full workflow run, left unmerged over two tenths of a point. That's the rule working.

The Arwing taught me the pictures are part of the ruler too. Its live score covered 30 frames, because main's pairs script stops at 35 and frames 36 to 50 were new. On all of its own frames the build scored 6.05 against the live 6.0. Rescored on the same 30, it scored 6.25. I'd frozen two legs of three.

![The Millennium Falcon in orbit beside an orange gas giant, with a small red moon above it and a card on the right listing the demo space "SHIPYARD" and its three sessions as planet, moon 1 and moon 2.](/img/herdr-world/falcon-orbit.webp)

*The Falcon in orbit from the README, demo fleet. The card lists the planet and its moons, one per session.*

## The second fix round

The fix rounds had the same disease, at a higher price. On the 11 ships merged from the frame-matched run, the second fix round *"took 2 to 3 hours a ship and moved the rejudge by a median of +0.5."* The Arwing (+4) and Naboo (+1.5) were the exceptions; the Bebop, the Razor Crest and Serenity gained nothing.

Planet Express showed why. Its rounds 2 and 3 took 2.7 hours and *"chased findings the rejudge saw for the first time, not regressions."* The last two musts, an 8 cm floor slit under two doorways and the bridge door's pockets open to the void, took 20 minutes by hand. A rejudge that finds something new every round always has a reason for one more.
So on November 22 I cut it to one fix round for the 15 ships not yet started. The four already running finished with two. What the judges still want goes to a follow-up file, and the queue estimate dropped from about 14-15 hours to about 8.

The TARDIS made the same point a day later. Its run merged on November 23 after seven fix rounds; its rejudge said 7, and a blind test with one judge scoring both on 43 frames said build 6, live ship 5.

## WALK PASSED was a string

Every ship gets a scripted walk: board it, reach every area, work every control, take off, come back, walk out. The workflow asked its agents for two strings, `WALK PASSED` and `AREAS MISSED: none`. But the walk rig fails a run with a `FAILED:` line when a shader doesn't compile or the page logs a console error, and a shader that doesn't compile simply draws nothing, so no walk leg notices.

Commit `5b3916b` says the rest: *"The ship workflow asked its agents only for WALK PASSED and AREAS MISSED: none, so a walk could still be reported green over a broken shader."* Merged as `4caf9df` on November 29, a green walk now also needs no `FAILED:` line plus the test runner's exit 0 and pass verdict, and the agent is told never to change the walk to hide one. If you check for a string, you get the string.

## What I don't know

- **The +0.5 isn't on the instrument.** It came from in-run rejudges on November 22, three days before the instrument existed. By this post's own argument that's a soft ruler. I'd make the same call, but the number comes from the old lens.
- **Two passes is thin.** The widest gap between passes on any line in `scores.tsv` is 0.5 (the Mule's baseline), and the Invisible Jet's passes matched exactly. I haven't measured how often a third pass would flip a closer call.
- **Consistent isn't the same as right.** The instrument makes Sol agree with itself. Whether a fan agrees with a 6.3 is unmeasured.
- **Not everything goes through it.** The Bebop's November 30 changes were never rescored on the instrument. Today's merge, `f27042f`, redrew 31 ships' hulls from Blender models (the Falcon kept as coded), and the last line in `scores.tsv` is from November 28. Whether those hulls beat the live ships is not recorded.

## The shape of it

The last time I wrote about a judge, [the answer key was in the ID](/writing/the-answer-key-was-in-the-id) and the judge was reading it. This time nothing leaked. Every number was honest about what it measured, and I kept moving the ruler underneath it: a new campaign, a new model, a rejudge prompt that forgave in advance, a frame count that drifted.

A score only means something next to another score taken the same way. The same way is now a file with a hash on every line, and a rebuild that can't beat the ship it replaces on that file doesn't merge.

Cheers,
Chris
