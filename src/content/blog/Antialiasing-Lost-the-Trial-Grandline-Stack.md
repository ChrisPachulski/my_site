---
title: "Antialiasing Lost the Trial: Picking Grandline's Stack by Frame Time"
date: 2026-11-27T05:00:00.000Z
excerpt: "I wanted smoothness and \"the most performative stack,\" so both candidates got built and timed instead of argued about. The web one missed its frame budget hundreds of times under stress, right up until a diagnostic run turned antialiasing off."
---

# Antialiasing Lost the Trial

Grandline is a One Piece card game client I'm building for myself. It's personal, it isn't distributed, and it's written from scratch. On November 25 it needed a rendering stack, and I gave exactly two criteria, which my notes record as smoothness and "the most performative stack."

"Performative" is the kind of word two engineers can argue about until the sun burns out, so nobody argued. The recommendation I approved that day was a measured side-by-side trial: a Tauri 2 shell with TypeScript screens against all-Rust Bevy (the web trial app drew through PixiJS on WebGPU). Build a small trial app in each stack, run both through the same bench on a 120 Hz display, and read the files.

## The take, first

The web stack won, with one change: no antialiasing. The recorded decision is Tauri 2, TypeScript (type-checked with tsc-rs), and PixiJS on WebGPU with MSAA off.

It came close to losing. In its two clean runs the web candidate went over its frame budget on **596 of 636** and **713 of 758** stress frames. One diagnostic run with antialiasing off took that to **0 of 1,802**, and the GPU's median time to finish a stress frame went from **350 ms to 2 ms**. Meanwhile Bevy's first run posted 0.6 ms frames, which looked like a knockout and was a broken run. Its own file says vsync wasn't in effect.

One thing this post won't do. The written argument for the final pick lives in a notes file on deathstar, and I'm writing this from holocron without it. So what follows is the measurements and the decision that got recorded. I'm not reconstructing the argument from memory.

## How the bench works

The harness is `measure.py`. `measure.py run <app bundle> <candidate> <label>` opens the app the way a double click does (`open -n`, so its window comes to the front) with `GL_BENCH=1` set. The app runs its own bench and writes its own JSON. From the outside, the script samples every process the launch brought up twice a second, meaning the app's process tree plus any WebKit helper that wasn't already running, and kills the app if it's still running after 90 seconds.

The phases are counted from the first frame: idle from 0 to 5 s, interact from 5 to 15 s, stress from 15 to 30 s. For each phase the script records average CPU as a percent of one core and peak memory in MB, plus the bundle's size on disk. Every run that produced a result reported a 120 Hz display and a 2880 × 1800 window at scale 2, all on holocron, my personal Mac (the fleet is introduced in [/writing/my-computers-talk-behind-my-back](/writing/my-computers-talk-behind-my-back)). At 120 Hz a 15-second stress phase tops out at 1,800 frames, which is the number to hold in your head for the tables.

### What "over budget" means

Honest answer: `measure.py` doesn't define it. It never looks at a single frame. It copies the `over_budget` count each app writes about itself. The rule lives in the trial apps' own source, and neither that source nor the trial's SPEC.md is on the Mac I'm writing from, so I can't quote it.

What the files do show, for the web candidate: each web run also writes a list of every over-budget frame, and the lists match the counts exactly (run 2 lists 597 frames, its 596 in stress plus 1 in interact). Every listed frame took 13 ms or more. No web phase whose slowest frame was 12 ms or less counted any. Web frame times are recorded in whole milliseconds, so that's consistent with a cutoff between 12 and 13 ms, which is looser than the 8.33 ms a 120 Hz frame gets. The files don't tell me Bevy's cutoff.

## Every run

Stress phase, from each run's own JSON:

| Run | Stack, as the file describes it | Stress frames | p50 / p99 / max (ms) | Over budget: stress | Over budget: interact |
|---|---|---|---|---|---|
| web-holocron-1 | PixiJS 8.23.0, WebGPU, antialias on | none | none | no result | no result |
| web-holocron-2 | same | 636 | 24 / 47 / 61 | 596 | 1 |
| web-holocron-3 | same | 758 | 20 / 38 / 44 | 713 | 1 |
| diag d1 | same, GPU timing added | 828 | 18 / 33 / 40 | 783 | 1 |
| diag d2 | diag flag `noaa` | 1,802 | 8 / 11 / 11 | 0 | 2 |
| bevy-holocron-1 | Bevy 0.20.1, MSAA 4x, vsync not effective | 25,990 | 0.551 / 0.885 / 2.276 | 0 | 0 |
| bevy-holocron-2 | Bevy 0.20.1, MSAA 4x | 1,795 | 8.396 / 10.906 / 25.111 | 8 | 1 |
| bevy-holocron-3 | same | 1,798 | 8.318 / 10.287 / 20.588 | 5 | 1 |

And the outside figures, which only the five measured runs have (the two diagnostic runs wrote app JSON only):

| Run | Bundle (MB) | CPU % idle / interact / stress | Peak MB, stress | First frame (ms) |
|---|---|---|---|---|
| web-holocron-2 | 6.9 | 17.1 / 29.7 / 9.6 | 468.4 | 611.9 |
| web-holocron-3 | 6.9 | 17.0 / 30.2 / 11.1 | 470.2 | 593.1 |
| bevy-holocron-1 | 49.3 | 4.4 / 213.8 / 332.7 | 309.9 | 1369.9 |
| bevy-holocron-2 | 49.3 | 0.0 / 47.8 / 70.2 | 300.1 | 233.7 |
| bevy-holocron-3 | 49.3 | 0.0 / 47.3 / 70.6 | 311.9 | 238.2 |

Bevy's idle phase shows 0 frames in every run, by design. Its file spells out the rule: "an interval counts when the frame before it asked for a next frame; gaps where the reactive loop sleeps on purpose are not frames." It also means Bevy's idle row can't be compared with the web's 599.

## Two first runs that didn't count

The first web run never produced a number. Its file is one line: `"error":"watchdog: no result after 40 s"`, stuck at stage `"loop"`, `"renders":0`, `"visibility":"hidden"`. The page was hidden and drew nothing.

The first Bevy run produced a number that was too good: 25,990 stress frames in a phase that tops out at 1,800 when vsync is doing its job, with a median of 0.551 ms. The file explains itself. `"window_occluded_seen": true`, `"vsync_effective": false`, 35,880 presents in total. Its frames weren't paced to the display, and the outside numbers agree, with 332.7% CPU in stress against about 70% in the two runs that behaved. It isn't a fair comparison with anything, so it's out.

Both first-run files carry the same minute, 17:28, and both say their window wasn't visible. What covered them isn't recorded, so I'm not going to guess. Runs 2 and 3 of each are the trial.

## Antialiasing on trial

On interact the two stacks were indistinguishable. Web: median 8 ms, one over-budget frame in interact per run. Bevy: median 8.391 and 8.280 ms, one over-budget frame in interact per run.

Stress is where the web candidate fell apart. Median frames of 24 and 20 ms, and more than nine in ten stress frames over budget. If the trial had stopped there, Bevy wins and this is a shorter post.

Five minutes after the last clean run, going by the file timestamps, two diagnostic builds of the web app ran. Each wrote a second file splitting a frame's cost in two, which by their names are `callback_ms` (the frame callback) and `gpu_done_ms` (the GPU finishing the frame).

| Stress phase | d1 (antialias on, GPU timing) | d2 (`noaa`) |
|---|---|---|
| Frames | 828 | 1,802 |
| Frame p50 / max (ms) | 18 / 40 | 8 / 11 |
| Callback p50 (ms) | 0 | 1 |
| GPU done p50 / p95 / p99 / max (ms) | 350 / 370 / 384 / 391 | 2 / 3 / 4 / 7 |
| Over budget | 783 | 0 |

The callback cost almost nothing in both builds. The GPU completion time is the column that moved, from a 350 ms median to 2 ms, and the frame count went from 828 to 1,802, about what 120 Hz allows in 15 seconds. One housekeeping note, because I'd rather point it out than have someone find it: d2's renderer string still says "antialias on" and ends "DIAG noaa". The flag is the part that names what changed in that build, and the decision that came out of the trial (MSAA off) matches it.

That's everything the diag files measured. Why multisampling costs that much inside this WebView (the file names it as WKWebView under Tauri 2) is a question I don't have files for, so I'm not answering it here.

## The decision

Recorded on November 25: the web stack, which is Tauri 2, TypeScript checked with tsc-rs, and PixiJS on WebGPU with MSAA off.

With MSAA off, the web candidate's one stress run had 0 frames over budget, against 8 and 5 for Bevy. Before that change, Bevy was the clear winner on frame time. On the outside numbers, the web bundle was 6.9 MB against Bevy's 49.3 and used less CPU under stress (9.6% and 11.1% against 70.2% and 70.6%), while Bevy held less memory at peak (300.1 and 311.9 MB against 468.4 and 470.2). How those were weighed against each other is in the notes file I said I wouldn't reconstruct, and I'm holding to that.

The first stage, the duel against the AI, was built on that stack and committed the next day.

## What I don't know

- **The over-budget rule.** I inferred the web candidate's cutoff from the frames it listed. The code that defines it isn't on this machine, and Bevy's cutoff isn't recoverable from its files at all.
- **The winning configuration ran once.** Antialiasing off has exactly one run, from a diagnostic build, with no outside CPU or memory figures. The configurations it beat had two clean runs each. One run at 0 of 1,802 is a strong signal and a small sample.
- **Bevy never ran without MSAA.** Every Bevy file says "MSAA 4x." It stayed close to budget anyway (8 and 5 stress frames over), but the two stacks were never compared on equal antialiasing settings.
- **The web CPU figure could be low.** `measure.py` only counts WebKit helpers that weren't running before the launch. A helper already up when the bench started would go uncounted. Note also that the web's stress CPU went down when its frames got slow, which is a reminder that CPU percent measures work done, and a stalled frame does less of it.
- **One machine, one display.** All of it is holocron at 120 Hz. The laptop build is still to come and hasn't been measured.
- **The argument itself.** It's in `~/grandline-game/implementation-notes.md` on deathstar, and it isn't on the machine I'm writing from. This post is the part I can show from files on this desk.

The short version for future me: when the criteria are "smooth" and "fast," build both and read the frame times. The stack that was losing on frame time won once one setting changed, and the run that looked unbeatable was drawing to a covered window.

Cheers,
Chris
