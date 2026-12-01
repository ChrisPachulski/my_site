---
title: "Press Space Like a Person: The Hard Part of My YouTube Summarizer Was Installing It"
date: 2026-11-29T05:00:00.000Z
excerpt: "The summarizer took an afternoon. Getting a script to install it into Brave took two days, three reserved AppleScript words, 53 stray Terminal windows, and a button that only counts when you press space."
---

# Press Space Like a Person

The summarizer itself took an afternoon. The first commit, `42efed2`, landed at 13:51 on November 23: 2,107 lines across 23 files, covering a Chrome and Brave extension, a native helper, an installer for Windows, macOS and Linux, and the tests. Twenty-six minutes later I committed the first version of the part that took the longest: a script to get that extension *into* the browser without me clicking through the extensions page on every Mac I own.

That script still hasn't finished the job on one of them. This post covers what the tool does, then the loader, because the loader is where the story is.

## The take, first

A Chromium browser will happily run an unpacked extension out of a folder. Getting it installed there is another matter. The loader's own header puts it plainly: *"Chrome and Brave only install unpacked extensions this way,"* meaning by a person turning on Developer mode, clicking **Load unpacked** and picking a folder. Every programmatic route I tried, Brave refused.

So the installer pretends to be a person and drives the real extensions page with the keyboard. Software that does that inherits every check the browser uses to tell a person from a program, and finds them one at a time. The last one: a button press from the macOS accessibility API doesn't count as a user gesture. The first draft had it right by accident (focus the button, type a space), a reserved word broke that, the hand probes switched to the accessibility press, and the rewrite went back to the space bar.

## What it does

Open a YouTube video, click the icon, pick **5**, **10** or **Custom**, pick where it opens, click **Summarize**. As of build 1.2.0 on November 28, "where" is a four-way toggle:

- **Herdr:** a new tab named `YT: <video title>` running Claude Code, in one shared workspace called `YouTube summaries`.
- **Code:** a new terminal window running Claude Code.
- **App:** a new chat in the Claude desktop app with the message already filled in.
- **Web:** a new claude.ai conversation.

Choices a machine can't use are greyed out. Any route that fails falls back to claude.ai.

Here's how the pieces talk. A content script on youtube.com fetches the captions by asking YouTube's player API as the iOS app, then as the Android VR app. The web player's own caption links were useless: in a probe on November 23 they returned empty bodies, and the web transcript call returned `FAILED_PRECONDITION`. If both app clients fail, it reads the video's own **Show transcript** panel off the page. On a one-hour talk, the player API gave 65,280 characters and the panel 65,248.

An extension can't see what's installed on the machine, so `install.py` registers a native messaging helper (standard-library Python) with every Chromium browser it finds. On each request the extension asks it whether `claude` exists and whether `herdr status` reports a running server. The helper also searches the usual install folders, because a browser-launched process can have a shorter `PATH` than your terminal.

For the two Claude Code routes, the helper writes the transcript to a markdown file under `~/.yt-claude-summary/transcripts/` and starts Claude Code there with a one-line prompt pointing at it. Same folder every time, so the trust prompt shows up once per machine. The App route opens `claude://claude.ai/new?q=...`. The app keeps at most 14,336 characters of `q`, so anything over about 14,000 goes in two parts: instructions in the link, transcript on the clipboard. The Web route types the instructions into claude.ai and pastes the transcript, holding the job for 10 minutes in case Cloudflare or a login gets in the way.

The default prompt is short on purpose: *"Each bullet: at most 12 words, one idea, plain words. Keep names and numbers; drop filler."*

If that sounds like the YouTube intake from the [Obsidian wiki post](/writing/opinionated-obsidian-wiki), it's the opposite end. That pipeline backfills whole channels with yt-dlp and NotebookLM, keeps every transcript forever and folds them into a wiki article. This one handles the single video I'm watching right now, and the output is disposable: transcripts and the Herdr tabs it opened are cleaned up after 14 days.

## Four ways Brave said no

The rollout notes from later on November 23 list what Brave refused:

- CDP `Extensions.loadUnpacked`: removed on restart.
- `--load-extension`: not loaded after restart.
- CDP drop: no-op.
- A packed CRX through External Extensions: disabled, *"cannot be modified by user."*

The next line in those notes is the one I'd rather not have: Claude, doing the build, *"Told the user the browser load could not be automated before trying UI scripting."* The notes book it as a model fault, under-initiative. UI scripting of the real extensions page was the thing that worked.

## The loader, one wrong assumption at a time

The first loader, `2fcc457`, is an AppleScript that does what I'd do. Open a tab to `brave://extensions`. Find the Developer mode switch by locating the text "Developer mode" and taking whatever checkbox sits within 20 pixels of it vertically. Press it. Find **Load unpacked**, press it, hit Cmd+Shift+G, type the folder path, press Return. Then return `"loaded"`, unconditionally. The shell wrapper around it doesn't take its word for that: it reads the browser's own `Secure Preferences` file to check whether the extension is actually there and on, and logs both. That wrapper turned out to be the most honest part of the first draft.

Eighty-five seconds after that commit came `1a39195`, *"macOS loader: rename reserved AppleScript variable."* `scheme` became `urlScheme`. That's the first reserved word.

`f0c1b91` made setup finish itself. A launchd job runs every two minutes, waits while the screen is locked (the script's comment: *"keystrokes would land in the password field"*), and opens the loader in Terminal at most every 10 minutes. It removes itself once every browser has the extension, or after 14 days. What it didn't account for: when Terminal lacks the Accessibility permission, every try fails and leaves a Terminal window open. The fix, which landed later, carries the receipt in its comment: *"53 piled up in nine hours on 2026-11-23."* Now a failure for want of Accessibility makes the next try wait a day.

Two more from that day. Deathstar's system Python is 3.9, and the installer used a `write_text` argument that only exists from 3.10 (`a1bd09a`). And the first UI-scripted reload of Brave on starforge ran while I was in PowerPoint. Terminal took focus, and the script died without pressing Update. The notes say it now waits for three idle minutes and checks the front app before each keystroke.

Last, `0046a9b`: the extension reloads itself after a `git pull`. An unpacked extension reads its files from the repo, but the browser keeps running the background script it already loaded, so every five minutes the extension hashes its own files with SHA-256 and reloads if they've changed and no summary is in flight. It skips Linux, because a headless test caught that `chrome.runtime.reload()` *disables* an extension loaded with `--load-extension` when Developer mode is off. That one was caught before shipping.

## Fourteen minutes on November 28

The loader log on holocron has nine entries between 15:37:58 and 15:51:58. The first is the full loader, and it gets nowhere:

```
Brave Browser: ... execution error: Developer mode switch not found (-2700) -> missing
Google Chrome: ... execution error: Unable to find application named 'Google Chrome' (1) -> no-profile
```

The Chrome line has a dull explanation: `/Applications/Google Chrome.app` on holocron is a 33 KB Chrome for Testing stub with no profile. Not a browser to load. The Brave line took the other eight runs, done by hand, one step at a time (error and result lines only; the log's header and "tab open" lines are left out):

```
phase2: ... Can’t set focused of control to true. (-10006)
phase2: ... System Events got an error: Can’t make control into type UI element. (-1700)
phase2: ... Load unpacked button not found (-2700)
phase2: ... Load unpacked button not found (-2700)
phase3: ... Load unpacked button not found (-2700)
phase3: loaded
phase3: ... script error: Expected expression but found “to”. (-2741)
phase3: loaded (sheets=1, windows: Find in page
    Extensions; )
```

The notes trace those to separate causes:

- **The tab the loader opened had an empty accessibility tree for the rest of that run.**
- **`control` inside a System Events block compiles as a System Events term**, not as my variable. Reserved word number two.
- **`findButton`'s `contents of e` failed inside a silent `try`**, so "button not found" really meant "lookup crashed and nobody said so."
- **Each failed Developer mode attempt flipped the switch,** so for two runs nobody knew whether it was on. That got settled by dumping the page's whole tree.
- **An AXPress on Load unpacked is no user gesture.** The folder picker never opened, so the path the script typed went into Brave's find bar instead.
- **`set before to` doesn't compile,** because `before` is reserved. Reserved word number three, and at least the compiler caught it before any keystrokes went out.

The rewrite, `57bb42b`, splits the loader into three separate `osascript` runs (`open`, `devmode`, `load`), because *"the tree a step reads is stale in the run that changed it."* It presses web buttons by focusing them and typing a space, as the first draft did before `control` broke it, checks for **Load unpacked** before touching the switch, and throws `"folder picker did not open"` instead of typing into whatever has focus. And the header now carries the warning I needed on day one: *"Variable names avoid System Events terms (control, before, contents), which compile into something else."*

The fault tally under that day's Deviations reads `model 5 / harness 0 / owner 0 / environment 0`. None of it is booked to the environment, and three of the five are filed as domain knowledge deficits: things about AppleScript and Chromium that were knowable before the first keystroke.

## Build 1.2.0 had a milder case

The route toggle shipped in `26f01e1`, seven seconds after the loader rewrite, with the same pattern on a smaller scale. The first App design put the whole transcript on the clipboard, on the claim that the desktop app can't take text from a link. Reading the app's 100 MB `app.asar` (Claude 7.37095.0) turned up the handler that reads `q`, and its cap, `DM=14336`. Day one had a Herdr version of it too: `herdr agent start` waits for the agent to be ready, Claude goes straight to work instead, so a slow start timed out and left a workspace orphaned. Now a timeout counts as success if Herdr sees Claude in the pane within a few seconds. (More on Herdr in [the hive post](/writing/my-computers-talk-behind-my-back).)

The tests went from 38 pytest and 11 node at the first build to 66 and 34 at 1.2.0.

## What I don't know

- **Deathstar still doesn't have it.** At the November 28 check the extension was absent from both browsers, the screen was at the login window, and Terminal was off in Accessibility: *"blocked on a person at deathstar."* The launchd job is installed again and stays unverified until it runs.
- **The rewritten loader has never run end to end.** The same steps run by hand loaded Brave on holocron. The composed script itself is listed as not yet run.
- **Several routes are unverified live.** The claude.ai route stops at Cloudflare, which blocks the automated browser. The App route opening a real chat and the clipboard write were only unit-tested. Windows and Linux are simulated with patched platform flags, never run on those systems.
- **Use is light so far.** The transcripts folder on holocron holds four files, all from November 28 and 29. `host.log`, where the helper writes its errors, is zero bytes, which is nice and proves little.

## The shape of it

The useful part of the summarizer is the plumbing between a YouTube tab and a Claude session, and the Herdr route was verified end to end on day one. The expensive part was one checkbox and one button on a settings page, guarded by a browser that wants a human there, driven from a language where `before`, `control` and `scheme` can't be variable names.

The lesson I'm keeping is the wrapper's. It never trusted the script's `"loaded"`; it read the browser's own profile. When you automate something built to resist automation, the only report worth logging comes from the thing you were trying to change.

Cheers,
Chris
