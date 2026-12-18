---
title: "Built for the Remote: A Tour of the Emerald Exchange's Apple TV App"
date: 2026-12-13T05:00:00.000Z
excerpt: "The Emerald Exchange is on the Apple TV App Store. A tour from the couch, remote in hand: pairing with a phone, profiles, Home, the sidebar, shows and movies, resume, the player and Settings, then how it's built and what isn't done."
---

# Built for the Remote

The October post ended with *"It's not approved ... I'll write that up when it comes."* It came. Version 1.0 of the Emerald Exchange went live on the [Apple TV App Store](https://apps.apple.com/us/app/the-emerald-exchange/id6775030593) on December 11. It's free, needs tvOS 17 or later, weighs 66 MB, is rated 4+, and is sold under my own name. The iPhone and iPad build went to Apple with it and is still in review as I write this.

How it got there is already written down. [Swift Was the Fourth Binding](/writing/swift-was-the-fourth-binding) covers building it, and [Half a Rejection Is a Month](/writing/half-a-rejection-is-a-month) covers the rejection. This post is the app itself: what it is, what it's like to use from a couch, how it's put together, and what's still open.

## What it is

The store listing opens with *"Your media. Your server. Your screen."* It's a native client for a self-hosted media server you own and operate. It ships with no media, no ads, no tracking and no subscription. You point it at a server, and it plays what's on that server.

I built it because the Emerald Exchange started as a web app for [one household](/writing/emerald-exchange-household), and the TV is where that household actually watches things. tvOS has no web browser, so the only way onto the living room screen is Swift. `PRODUCT.md` names the user in one line: *"Household viewers using a self-hosted Emerald Exchange library from a sofa, primarily through the Apple TV remote at ten-foot distance."*

## The take, first

The first design principle in that file is *"Remote reachability is correctness, not polish."* That's the app.

A TV has no cursor and no touch. You move a highlight with a remote, and the focus engine decides where the highlight is allowed to go. If it can't reach a button, the button doesn't exist. If a screen has nothing it can land on, `DESIGN.md` spells out what happens: *"the remote goes dead and Menu leaves the app."* Most of what follows is that rule applied one screen at a time.

## Setup and pairing

![The first-run screen under the caption "Connect to your own server": the heading "Your Emerald server", the line "Pick a server on this network, or enter its address.", a focused field reading "Server address or invite link", a Continue button, and a short note that Emerald is a companion app.](/img/writing/built-for-the-remote/setup.webp)

*The first screen. This picture, the sidebar and the player are the captioned simulator shots made for the next listing update, on an illustrated sample library. The Home, library and movie-page pictures are the app signed in to our own server.*

First launch asks for a server. A server on the same network advertises itself over Bonjour, so at home it's usually already in the list and you never type anything. Otherwise you type its address or paste an invite link. The small print says what the app is: *"Emerald is a companion app: it plays the movies and shows on an Emerald server. Don't run a server? Ask its owner for the address and an invite."*

Then sign-in, and this is the part I'm happiest with. Typing a password with a TV remote is miserable, so the TV doesn't ask for one. Since November it opens on a QR code that says *"Scan with your phone."* The iPhone camera opens the Emerald app, which asks *"Sign in your TV?"* and tells you *"The TV showing this code signs in as"* whoever is signed in on the phone. One tap. The phone then says *"It opens in a moment. You can put your phone down."* The iPhone app is the half still in review, so today most people take the other path: the same code can be typed on the server's website under *"Link a TV or phone."* An expired code refreshes itself, and *"More ways to sign in"* sits under the QR for everything else the server offers.

## Profiles

The rewritten listing copy, not live yet, puts it plainly: *"Sharing an Apple TV? Switch between profiles signed in on that device. Your server and account determine what each person can watch."*

*"Who's watching?"* shows everyone signed in on that Apple TV for that server, plus *"Add someone."* Picking a tile switches to that person's stored session, so there's no second sign-in. A profile can carry a four-digit PIN, and then the tile asks for it first. The picker comes up at launch when there are two or more profiles, and from Account any other time. What a profile is allowed to see is decided on the server, not on the TV.

## Home

![Home on Apple TV, signed in to our own server: For You selected beside Trending and Activity, the band showing The Rookie, the episode "The Con", S5 E15, 44 minutes, with its synopsis and cast, over a Continue Watching shelf of posters with progress bars, the first ringed in white.](/img/writing/built-for-the-remote/home-server.webp)

*Home, on our own server. The band at the top follows whichever poster has focus.*

Home is a spotlight page. A fixed band at the top shows the focused card's title, year and synopsis over its backdrop, the shelves below are posters only, and the shelf you're on pins under the band as you move down. For You and Activity sit at the top. For You has Continue Watching, Recently Added Movies, Recently Added Shows and a Watchlist. Activity is what this profile watched lately, and until something has been played it says *"Nothing watched yet."*

Two small things I care about more than they deserve. When the player closes, focus goes back to the card that started it, so you aren't hunting for your place. And the app's row on the Apple TV home screen, the Top Shelf, is your Continue Watching row, so a show can be resumed before the app is even open. With no history it falls back to the plain brand image.

## The sidebar

![The tvOS sidebar under the caption "Switch between movies and shows", open over a grid of illustrated posters: Account, Home and Search, then a Libraries section with Movies highlighted and TV Shows below it.](/img/writing/built-for-the-remote/sidebar.webp)

*The sidebar on tvOS 18 and later.*

On tvOS 18 and later, navigation is the system sidebar. Account sits at the top (it shows the profile's name when more than one person is signed in), then Home and Search, then a Libraries section with Movies and TV Shows, and Music when the server has a music library.
tvOS 17 is the floor, and it gets a text-only tab bar across the top. The icons came off because, with every tab present, icon plus title made the bar wider than the screen and it scrolled *"Home"* off the edge. The focus rule applies here too: every tab has something focusable in every state, empty included.

## Shows and movies

Both libraries open on two views, Recommended and Library. Recommended is the same spotlight layout as Home, with shelves like Continue Watching, Recently Added and, for shows, Start Watching. Library is the whole collection as a grid with a count, a search field, a Sort menu (Title, Year, Rating) and a Show filter (All, Unwatched, Watched). Libraries of 30 or more titles get an A to Z rail.

![The TV Shows library on Apple TV, on our own server: Library selected with a count of 368, a row reading All, by Title, 368 shows and a "Search your library" field, an A to Z rail on the right, and a row of posters with episode counts from 3 Body Problem to The Adventures of Jimmy Neutron.](/img/writing/built-for-the-remote/tv-library-server.webp)

*The TV library on our own server: the count, the search field and the A to Z rail.*

The search field reads *"Search your library"* and drops to *"Search"* when that doesn't fit, a December fix after the long prompt showed up cut off on a real Apple TV. A show's page has a button for the next episode, as *"Resume S2E4"* or *"Play S1E1."*

## Resume

![A movie page on Apple TV, on our own server: The Count of Monte Cristo with its year, running time, rating and scores, a green Play button beside watchlist, thumbs up, thumbs down, watched and more buttons, badges reading 1080p (H.264), eng (DTS 5.1) and eng, and a Cast and crew row.](/img/writing/built-for-the-remote/movie-page-server.webp)

*A movie's page on our own server. This one hasn't been started, so the button reads Play.*

A movie you've started opens with its main button reading *"Resume · 3 min left."* It counts what's left instead of showing a timestamp. Beside it are Play from Beginning, Mark as Watched and More Actions. While you watch, the app reports your position to your own server, at most once every five seconds.

## Playback

![The player under the caption "Play videos from your server": an illustrated lighthouse at sunset, the title "The Lantern Tide" with "2026 · 6 minutes" and an HD badge, "Ends at 1:43 PM" at top right, and a progress bar over pause, back 10, forward 30, subtitles, settings and AirPlay buttons.](/img/writing/built-for-the-remote/playback.webp)

*The player, on the illustrated sample film.*

On Apple TV, video plays under the app's own controls, on a bare `AVPlayerLayer`. The top carries the title, year, running time and a quality badge on one side, the clock and *"Ends at"* on the other. The bottom row has play and pause, previous and next episode for shows, back 10 seconds, forward 30, subtitles, playback settings (Quality, Subtitles, Audio), chapters when the file has them, the play queue and AirPlay. Skip Intro and Skip Credits show up as a native contextual button when the server knows where they are, and the next episode can autoplay.

The design notes say *"Prefer native platform behavior when it works; own the complete interaction when it does not."* The player is where I took the second half. There's also a quiet fallback the [Swift post](/writing/swift-was-the-fourth-binding) describes: if direct play fails on hardware that can't decode the file, the app asks the server once for a compatible version and keeps going.

## Settings

On Apple TV, Settings lives inside Account, because two tabs doing similar work had pushed the top bar toward nine entries. Playback defaults come first: audio and subtitle language, auto-select subtitles (Off, Always, or *"On foreign audio,"* which *"shows subtitles only when a title can't play in your audio language"*), home network quality, subtitle appearance with a preview line, and autoplay next episode. Then an accent color, posters or backdrops for artwork, and Reduce Motion. Crash reports are a switch, and they *"go only to the error service your server names, and never include your token, server address, or identity."* The privacy policy and Delete Account are at the bottom.

## How it's built

One universal SwiftUI app for iPhone, iPad and Apple TV under one bundle ID, plus the Top Shelf extension. Under it sits the Swift package from the Swift post, still in three layers: `EmeraldContracts` (494 lines), `EmeraldDomain` (855) and `EmeraldKit` (20,677), with no third-party dependencies in the package. The domain layer still can't import the SDK, and a test still fails the build if it imports a UI framework. The contract the app shares with the server is now five vector files, compared against the server repository in CI, and 104 parity checks.

The screens live in `Apps/Shared`, 31,030 lines used by both apps; each app's own entry point is 23 lines. `DESIGN.md` is the rulebook, and a few of its rules are lint tests, the only kind of rule that survives me. Focus on tvOS is *"a crisp white ring that hugs the control's own shape, plus a small lift. No blur and no glow: a blurred white halo reads as a white box on a real TV."* Small text has a floor of 23 points on tvOS. Motion has to respect Reduce Motion, and a test checks it.

CI runs every job under a two-minute limit, and the tvOS UI suite drives simulated Apple TVs with a remote. The scale tests load 100 titles and time each press until SwiftUI reports focus on the expected card. The app ships no analytics, ad or tracking SDK, and its App Store privacy answer is Data Not Collected.

## The numbers

- **1,065 commits** on main since May 30, on 79 different days.
- **94,040 lines of Swift** in 472 files: 53,411 in the app and SDK, 40,511 in tests, and 118 in the package manifest and one script.
- **1,987 test declarations** (1,889 Swift Testing, 98 XCTest). The last full package run on record passed 1,726 tests in 220 suites. The last full tvOS UI run had 89 cases: 86 passed, 3 were opt-in skips, none failed.
- **Build 124** is the one Apple approved. The Swift post had builds 6 to 31, the October one 68 to 99.
- **66 MB**, tvOS 17 or later, rated 4+.

## What's not done

- **The iPhone and iPad app is in review.** Same build. It isn't on the store until Apple says so.
- **The new listing isn't live.** I made nine captioned screenshots (the four here are from that set) and a rewritten Apple TV description. Apple takes screenshot and description changes only with a new version, so the live page shows the original three screenshots until I ship one.
- **Build 124 didn't get its own walk on a real Apple TV.** I walked 122 on one, fixed the two things it found in 123, and checked those on the TV. 124 got simulator walks and went in. It still owes me a full pass on a real TV.
- **One focus miss isn't explained.** A full tvOS run missed focus on Home once. With a guard added, the focused test passed 8 of 8 repeats, but it had passed 5 of 5 without it too, so in the notes' words the miss *"alone does not prove a single cause."*
- **Main is ahead of the store.** A round of pairing, focus and CI fixes landed on main after build 124. Nobody has it yet.

## The shape of it

The test I keep for this app is the one in `PRODUCT.md`: every action and every item stays *"discoverable, readable, focusable, and operable"* from a remote, at ten feet, deep into a big library. The pairing QR, the Top Shelf row and the time-left button are the parts people notice. The part that took the work is that the highlight can always get somewhere, and Menu always takes you back.

Cheers,
Chris
