---
date: 2026-11-29T05:00:00.000Z
---

# Five Bullets, Four Routes

YouTube to Claude Summary is a Chrome and Brave extension plus a small Python helper. You're watching a video, you click the icon, and a Claude session opens somewhere useful with the transcript loaded and instructions to summarize it in 5 bullets, 10, or whatever you wrote yourself.

It went from first commit (`42efed2`, November 23) to build 1.2.0 (`26f01e1`, November 28) in eight commits. At that point the code is 3,436 lines, tests included, and runs, on paper, on Windows, macOS and Linux in any Chromium browser. This post is the tour: what using it is like, how each piece talks to the next, how I work on it, and what's still unproven.

## The take, first

The extension never summarizes anything itself. Its whole job is to get the words out of YouTube reliably and put them in front of Claude *where I already work*: a tab in my terminal multiplexer, a terminal window, the desktop app, or the browser. All of the interesting code is in the handoff, and most of that is fallbacks, because every route has a way to fail and every failure should still end in a summary.

That's also the difference from the YouTube intake I wrote about in [the Obsidian wiki post](/writing/opinionated-obsidian-wiki). That pipeline backfills whole channels with yt-dlp and NotebookLM, keeps every transcript forever and folds them into a wiki article. This one is for the single video I'm watching right now, and its output is disposable. After two weeks the next summary sweeps the transcript and, usually, the tab away.

## What using it looks like

![The extension popup: the video title at the top, a Bullets toggle set to 5 with 10 and Custom beside it, an "Opens in" toggle with Web, App, Code and Herdr, Herdr selected, the line "Claude Code in a new tab of the Herdr workspace YouTube summaries", an orange Summarize button, and the shortcut Alt+Shift+Y.](/img/yt-summarizer/popup.png)

(That's the real `popup.html` and `popup.css` from the repo, rendered in headless Chromium with the browser APIs stubbed out. The video title is the one the tests use.)

The popup has two toggles and one button. **Bullets** is 5, 10 or Custom. Custom opens a text box pre-filled with the default instructions. Whatever you type there replaces them on every route, and it saves as you type, capped at 2,500 characters so it fits the browser's 8 KB per-item sync quota. **Opens in** is the route:

- **Herdr** needs Claude Code and a running Herdr server. It's first in the automatic order.
- **Code** needs only Claude Code. It opens a new terminal window.
- **App** needs the Claude desktop app. It opens a new chat with the message filled in, and you press Enter.
- **Web** needs nothing. It opens a new claude.ai conversation.

Routes a machine can't use are greyed out, with the reason on hover. Until you pick one, it uses the first of Herdr, Code, Web that works. The choice is stored per machine, since what's installed differs. Any route that fails falls back to claude.ai. Alt+Shift+Y skips the popup and uses the last choices.

## Getting the words out of YouTube

A content script on youtube.com asks YouTube's player API for the caption tracks, posing first as the iOS app, then as the Android VR app. The web player's own caption links were no help: in a probe on November 23 they came back as empty bodies, and the web transcript call returned `FAILED_PRECONDITION`. The content script's header says why the app clients work: their caption URLs *"work without the proof-of-origin token the web player's URLs now require."* If both fail, it opens the video's own **Show transcript** panel and reads it off the page.

It prefers manual captions in the browser's language, then auto-generated ones, then any language, and Claude writes in English either way. On a one-hour talk, the player API returned 65,280 characters and the panel fallback 65,248.

## Why there's a Python helper

A browser extension can't see what's installed on your computer. It can't tell whether `claude` exists, and it certainly can't start a terminal. Chrome's native messaging is the supported bridge on all three operating systems, so `install.py` copies a small standard-library Python helper into `~/.yt-claude-summary/host/` and registers it with every Chromium browser it finds: manifest files on macOS and Linux, `HKEY_CURRENT_USER` registry keys on Windows. The manifest carries a fixed `key`, so the extension ID is the same on every machine and the registration needs no editing.

On each request the extension asks the helper what's there: `claude`, a running Herdr server (`herdr status`), the desktop app. The helper also searches the usual install folders, because a process the browser starts can have a shorter `PATH` than your terminal. That detection is what greys out the toggle.

## How each route hands it over

**Herdr and Code.** The helper writes a markdown file to `~/.yt-claude-summary/transcripts/` with the task, the video details and the transcript, then starts Claude Code in that folder with a one-line prompt: *"Summarize the YouTube video in {file} in exactly {n} bullet points. Read that file first..."* The prompt has to match a pattern with nothing a shell or `cmd.exe` would expand, which keeps the command line short and safe on every OS. One fixed folder means Claude Code's trust prompt appears once per machine.

For Herdr, the helper finds the workspace labelled `YouTube summaries` and adds a focused tab named `YT: <title>`. It creates the workspace only when none exists. Then `herdr agent start --kind claude` runs in the new tab's pane. (More on Herdr in [the hive post](/writing/my-computers-talk-behind-my-back).) The Code route opens Terminal.app on macOS, Windows Terminal or Command Prompt on Windows, and on Linux `$TERMINAL` or the first of a list of eleven emulators.

**App.** The helper opens `claude://claude.ai/new?q=<message>&surface=chat`, the same link the app's own macOS "Ask Claude" service builds. The app keeps at most 14,336 characters of `q`. So a message up to 14,000 characters whose encoded link stays under 30,000 (the README puts that at roughly 15 minutes of talk) goes whole into the link. A longer one puts the instructions in the link and the transcript on the clipboard, and you paste it.

**Web.** The extension opens `claude.ai/new`, a content script types the instructions into the message box, pastes the transcript (claude.ai turns a long paste into an attachment) and sends it. The job is held for 10 minutes, keyed by both URL token and tab, so a login or a Cloudflare check in the same tab doesn't lose it.

## The prompt

The default instructions are short and strict:

```
Summarize this YouTube video in exactly 5 bullet points.

- Line 1: the video title and channel, nothing else.
- Then exactly 5 bullets, in the order the video covers them. Bullet 1 is the main point.
- Each bullet: at most 12 words, one idea, plain words. Keep names and numbers; drop filler.
- Use only the transcript. Write in English.
- Output only the title line and the bullets. No intro, no notes, no closing line.
```

One file, `prompt.js`, builds this text for every route, so the Herdr file, the claude.ai message and the app link can't drift apart.

## Housekeeping: 14 days, and an extension that updates itself

Transcripts older than 14 days get deleted, and Herdr tabs the tool opened get closed after 14 days. A tab only closes if it still carries the label it was given and isn't on screen. If I've renamed it or I'm looking at it, it stays. The sweep runs at most once an hour, piggybacking on a request, and can never fail the request it rides on.

The extension also reloads itself after a `git pull`. An unpacked extension reads its files from the repo, but the browser keeps running the background script it already loaded. So every five minutes the extension hashes its own files with SHA-256 and reloads if they've changed and no summary is in flight. It skips Linux: a headless test caught that `chrome.runtime.reload()` disables an extension loaded with `--load-extension` when Developer mode is off.

## How I work on it

Claude Code writes the code. I write the requests and read `implementation-notes.md`, which grows with each build: **Decisions**, a **Verification** table whose status column says *verified*, *unverified* or *simulated*, and **Deviations**, where every mistake is tagged with a fault category and tallied. The first build's line reads `Faults: model 4 / harness 0 / owner 0 / environment 3`.

Build 1.2.0 started from one message, at 17:59 on November 28:

> I want the user to be able to toggle between web/app/code/herdr. web and app and code follow existing logic. If herdr selected - ensure it opens up a single space and then multiple tabs in that space and not just multiple spaces. Also - I want the user to have the option to alter the prompt as an addition custom toggle next to the 5 and 10 options

The tool's own state file shows the "before": summaries at 17:48 and 17:51 that day each got a workspace of their own. Just under four hours after the request, I sent *"commit push and let me test in browser!"*, and the next morning two summaries landed as tabs `w4T:t1` and `w4T:t2` of one workspace.

The checks are mostly unglamorous. Herdr 0.9.5's behavior was probed in an isolated session (`ytprobe`) rather than my real one. The popup was screenshotted in headless Chromium to confirm no overflow at 320 px. The App route's 14,336-character limit came from reading the desktop app's 100 MB `app.asar`. The first App design had put everything on the clipboard *"on the claim that the app cannot take text."* A Stop hook in my setup flagged that claim and asked for *"a `Routes tried:` list of 3 or more routes with outcomes"*, and the fix came after reading `app.asar`. By 1.2.0, the tests stood at 66 pytest cases for the helper and installer and 34 node tests that run `background.js` *"through its real message listener with an in-memory chrome mock."*

## Installing it is the ugly part

Step two of the install is a person clicking through `brave://extensions`. Brave refused all four programmatic alternatives: CDP `Extensions.loadUnpacked` (removed on restart), `--load-extension` (not loaded after restart), a CDP drop (no-op), and a packed CRX (disabled, *"cannot be modified by user"*). So the macOS loader is an AppleScript that does the clicking. A launchd job retries it while the screen is unlocked, and it left 53 Terminal windows open in nine hours on November 23 while Terminal lacked Accessibility permission.

The first loader pressed buttons the right way, by focusing them and typing a space. `control` turned out to be a System Events term, which broke that function. The hand probes on November 28 switched to an accessibility press, which isn't a user gesture, so the folder picker stayed shut and the typed path went into Brave's find bar. The rewrite, `57bb42b`, went back to the space bar, runs each step as a separate `osascript`, and stops if no picker opens. Three AppleScript words (`scheme`, `control`, `before`) broke it along the way.

## What isn't done

- **Deathstar doesn't have it.** At the November 28 check the extension was missing from both browsers, the screen sat at the login window and Terminal was off in Accessibility: *"blocked on a person at deathstar."*
- **The rewritten loader has never run end to end.** Its steps, run by hand, loaded Brave on holocron. Chrome on holocron is a 33 KB Chrome for Testing stub, not a browser to load.
- **Two routes are unverified live.** claude.ai blocks the automated test browser at Cloudflare, so the Web route is verified only on a local fixture of the editor. The App route opening a real chat, and the clipboard write in a real browser, were not run.
- **Windows and Linux are simulated.** Unit tests patch the platform flags and fake `winreg`. Nothing has run on either OS.
- **Use is light.** The transcripts folder on holocron holds four files, from November 28 and 29. `host.log`, where the helper writes errors, is zero bytes, which is nice and proves little.

## The shape of it

Five bullets of twelve words is a small output, and that's the point. The value is in the plumbing: a transcript fetch that doesn't depend on the web player, a helper that knows what the machine has, and four ways into Claude that all fall back to the one that always works. Clicking the button is the easy part. Installing it is still the part that needs a person.

Cheers,
Chris
